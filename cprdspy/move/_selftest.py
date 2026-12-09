"""cprdspy.move 自测：三后端冒烟 + 核心事件语义。

直接运行::

    python -m cprdspy.move._selftest            # offscreen / 无浏览器
    python -m cprdspy.move._selftest --keep     # 保留临时输出文件

覆盖：
- 后端注册表 / 别名 / 默认后端切换
- matplotlib（Agg）：绘制、填充、文字、savefig 像素检查、事件分发
- web：HTTP 页面、SSE 快照、事件 POST、尺寸上报、save_html 导出
- qt（offscreen，装 PySide6 时）：绘制、savefig、事件分发
- 过程式接口（fd/lt/circle/write/done）冒烟
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import sys
import tempfile
import time
from urllib.parse import urlparse

# matplotlib 必须最先固定为 Agg（在导入 cprdspy 之前）
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("CPRDSPY_MOVE_NO_BROWSER", "1")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

FAILURES = []
TEMP_DIR = None


def check(name, cond, extra=""):
    if cond:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name} {extra}".rstrip())
        FAILURES.append(name)


def _temp(name):
    return os.path.join(TEMP_DIR, name)


def _close(m):
    from cprdspy.move.move import MoveScreen

    try:
        m.screen.bye()
    except Exception:
        pass
    # 与 turtle 相同：bye() 后下一条过程式调用会抛一次 Terminator
    # 来终止脚本；自测里要接着跑后面的小节，这里手动复位。
    MoveScreen._RUNNING = True


def _reset():
    from cprdspy.move import reset_screen
    from cprdspy.move.move import MoveScreen
    import matplotlib.pyplot as plt

    plt.close("all")
    reset_screen()
    MoveScreen._RUNNING = True


# ---------------------------------------------------------------------------
# 1. 注册表
# ---------------------------------------------------------------------------


def test_registry():
    print("[registry] 后端注册表")
    from cprdspy.move import (
        available_backends,
        backend_name,
        current_backend,
        use_backend,
    )

    backends = available_backends()
    check("matplotlib 可用", backends.get("matplotlib") is True)
    check("web 可用", backends.get("web") is True)
    check("qt 键存在", "qt" in backends)

    check("别名 mpl -> matplotlib", backend_name("mpl") == "matplotlib")
    check("别名 agg -> matplotlib", backend_name("agg") == "matplotlib")
    check("别名 js -> web", backend_name("js") == "web")
    check("别名 html -> web", backend_name("html") == "web")
    check("别名 pyside6 -> qt", backend_name("pyside6") == "qt")
    check("别名 pyqt6 -> qt", backend_name("pyqt6") == "qt")

    use_backend("matplotlib")
    check("current_backend 生效", current_backend() == "matplotlib")

    # 未知后端给出明确错误
    from cprdspy.move import BackendError

    try:
        backend_name("plotly")
        check("未知后端报错", False)
    except BackendError:
        check("未知后端报错", True)

    # qt 未安装时 Move(backend="qt") 应给安装提示
    if not backends.get("qt"):
        from cprdspy.move import Move

        try:
            Move(backend="qt")
            check("qt 缺失报错", False)
        except BackendError as exc:
            check("qt 缺失报错", "PySide6" in str(exc))
    _reset()


# ---------------------------------------------------------------------------
# 2. matplotlib
# ---------------------------------------------------------------------------


def _pixel_count(png_path, rgb, tol=0.05):
    """统计 PNG 中与目标颜色接近的像素数。"""
    import matplotlib.image as mpimg
    import numpy as np

    img = mpimg.imread(png_path)
    if img.ndim == 3 and img.shape[2] >= 3:
        img = img[:, :, :3]
    target = np.asarray(rgb, dtype=float)
    diff = np.abs(img - target).max(axis=-1)
    return int((diff <= tol).sum())


def test_matplotlib():
    print("[matplotlib] 绘制 / 文字 / savefig / 事件")
    from cprdspy.move import Move, savefig, use_backend

    use_backend("matplotlib")
    m = Move()
    screen = m.screen
    screen.setup(width=320, height=240)
    screen.tracer(0)
    screen.bgcolor("white")

    m.pensize(3)
    m.pencolor("#ff0000")
    m.fillcolor("#feca57")
    m.begin_fill()
    for _ in range(5):
        m.forward(70)
        m.right(144)
    m.end_fill()

    m.penup()
    m.goto(0, -90)
    m.pencolor("black")
    m.write("move", align="center", font=("Arial", 14, "bold"))

    m.penup()
    m.goto(60, 60)
    m.pendown()
    m.dot(16, "#4ecdc4")
    m.stamp()

    screen.update()
    png = _temp("mpl.png")
    savefig(png)
    check("savefig 落盘", os.path.isfile(png) and os.path.getsize(png) > 2000)

    yellow = _pixel_count(png, (254 / 255, 202 / 255, 87 / 255))
    check("星形填充可见", yellow > 300, f"yellow={yellow}")
    dark = _pixel_count(png, (0, 0, 0), tol=0.2)
    check("文字像素存在", dark > 10, f"dark={dark}")
    teal = _pixel_count(png, (78 / 255, 205 / 255, 196 / 255))
    check("dot 像素存在", teal > 20, f"teal={teal}")

    # 屏幕级 click：回调收到世界坐标（y 向上）
    seen = {}

    def onclick(x, y):
        seen["xy"] = (x, y)

    screen.onclick(onclick)
    screen._dispatch_pointer("press", 10.0, -20.0, 1)
    check("screen onclick 触发", "xy" in seen)
    check(
        "回调 y 轴向上",
        seen.get("xy") == (10.0, 20.0),
        f"got={seen.get('xy')}",
    )

    # turtle 级 click：在 turtle 轮廓内找一个点再派发
    # （turtle 位置正好在多边形顶点上，点顶点属于边界，不能算命中）
    hit = {}

    def on_turtle(x, y):
        hit["xy"] = (x, y)

    m.onclick(on_turtle)
    pos = m.pos()
    item = m.turtle._item
    target = None
    for dx, dy in ((0, -4), (0, -2), (2, 0), (-2, 0), (0, 2), (0, 6)):
        px, py = float(pos[0] + dx), float(-(pos[1] + dy))
        if screen.painter.contains_point(item, (px, py)):
            target = (px, py)
            break
    check("轮廓内找到命中点", target is not None)
    if target is not None:
        screen._dispatch_pointer("press", target[0], target[1], 1)
        check("turtle onclick 命中", "xy" in hit, f"target={target}")

    # 键盘：onkey 绑 release，onkeypress 绑 press
    keyed = []
    screen.onkey(lambda: keyed.append("release"), "space")
    screen.onkeypress(lambda: keyed.append("press"), "space")
    screen._dispatch_key_event("press", "space")
    screen._dispatch_key_event("release", "space")
    check("键盘 press/release", keyed == ["press", "release"], f"got={keyed}")

    _close(m)
    _reset()


# ---------------------------------------------------------------------------
# 3. web
# ---------------------------------------------------------------------------


def _post(url, path, data):
    parsed = urlparse(url)
    conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=3.0)
    try:
        body = json.dumps(data).encode("utf-8")
        conn.request(
            "POST", path, body, {"Content-Type": "application/json"}
        )
        resp = conn.getresponse()
        resp.read()
        return resp.status
    finally:
        conn.close()


def _get(url, path):
    parsed = urlparse(url)
    conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=3.0)
    try:
        conn.request("GET", path)
        resp = conn.getresponse()
        return resp.status, resp.read().decode("utf-8", "replace")
    finally:
        conn.close()


def _collect_sse(url, limit=40, timeout=1.5):
    """读 SSE 直到超时；返回已解析的 JSON 指令列表。"""
    parsed = urlparse(url)
    conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=timeout)
    ops = []
    try:
        conn.request("GET", "/events")
        resp = conn.getresponse()
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline and len(ops) < limit:
            line = resp.fp.readline()
            if not line:
                break
            text = line.decode("utf-8", "replace").strip()
            if not text.startswith("data:"):
                continue
            try:
                ops.append(json.loads(text[5:].strip()))
            except ValueError:
                break
    except Exception:
        pass
    finally:
        conn.close()
    return ops


def _pump(painter, predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        painter.process_timers()
        if predicate():
            return True
        time.sleep(0.01)
    return False


def test_web():
    print("[web] HTTP / SSE / 事件 / save_html")
    from cprdspy.move import Move

    m = Move(backend="web")
    screen = m.screen
    screen.setup(width=400, height=300)
    screen.bgcolor("#10131a")
    m.pencolor("#ff6b6b")
    m.pensize(3)
    for _ in range(5):
        m.forward(60)
        m.right(144)
    m.penup()
    m.goto(0, -100)
    m.pencolor("#e8ecf1")
    m.write("web", align="center", font=("Arial", 16, "bold"))

    painter = screen.painter
    url = painter.url
    check("painter 有 URL", isinstance(url, str) and url.startswith("http://"))

    status, html = _get(url, "/")
    check("GET / 200", status == 200)
    check("页面含画布", "move-canvas" in html)
    status, _ = _get(url, "/move_runtime.js")
    check("运行时 JS 200", status == 200)
    status, _ = _get(url, "/style.css")
    check("样式 200", status == 200)

    ops = _collect_sse(url)
    kinds = [op.get("op") for op in ops]
    check("SSE 有 init", "init" in kinds)
    check("SSE 有图元", any(k in ("line", "poly", "text") for k in kinds), f"{kinds}")

    # 点击：POST -> 队列 -> process_timers 分发 -> 回调收世界坐标
    seen = {}

    def onclick(x, y):
        seen["xy"] = (x, y)

    screen.onclick(onclick)
    _post(url, "/event", {"type": "pointer", "kind": "press",
                          "x": 24.0, "y": -36.0, "button": 1})
    _post(url, "/event", {"type": "pointer", "kind": "release",
                          "x": 24.0, "y": -36.0, "button": 1})
    fired = _pump(painter, lambda: "xy" in seen)
    check("web 点击分发", fired and seen.get("xy") == (24.0, 36.0), f"got={seen}")

    # turtle 图元级命中（CanvasItem 路径）
    item = m.turtle._item
    pos = m.pos()
    target = None
    for dx, dy in ((0, -4), (0, -2), (2, 0), (-2, 0), (0, 2), (0, 6)):
        px, py = float(pos[0] + dx), float(-(pos[1] + dy))
        if painter.contains_point(item, (px, py)):
            target = (px, py)
            break
    if target is None:
        check("web 图元命中点", False)
    else:
        hit = {}
        m.onclick(lambda x, y: hit.setdefault("xy", (x, y)))
        _post(url, "/event", {"type": "pointer", "kind": "press",
                              "x": target[0], "y": target[1], "button": 1})
        fired = _pump(painter, lambda: "xy" in hit)
        check(
            "web 图元点击",
            fired and hit.get("xy") == (target[0], -target[1]),
            f"got={hit}",
        )

    # 键盘
    keyed = []
    screen.onkey(lambda: keyed.append("space"), "space")
    _post(url, "/event", {"type": "key", "kind": "release", "key": "space"})
    fired = _pump(painter, lambda: bool(keyed))
    check("web 键盘分发", fired, f"got={keyed}")

    # 尺寸上报
    _post(url, "/event", {"type": "resize", "w": 1000, "h": 700})
    fired = _pump(painter, lambda: float(painter.canvwidth) == 1000.0)
    check("web resize 同步", fired, f"canvwidth={painter.canvwidth}")
    check("screen 尺寸同步", float(screen.canvwidth) == 1000.0)

    # 独立 HTML 导出
    html_path = _temp("export.html")
    painter.save_html(html_path)
    check("save_html 落盘", os.path.isfile(html_path))
    content = open(html_path, encoding="utf-8").read()
    check("导出含快照", "__MOVE_SNAPSHOT__" in content)
    check("导出无外链 JS", '/move_runtime.js"' not in content)
    check("导出含画布", "move-canvas" in content)

    _close(m)
    _reset()


# ---------------------------------------------------------------------------
# 4. qt
# ---------------------------------------------------------------------------


def test_qt():
    print("[qt] offscreen 绘制 / savefig / 事件")
    from cprdspy.move import Move, qt_available, qt_unavailable_reason

    if not qt_available():
        reason = qt_unavailable_reason()
        if reason is not None:
            print("  skip  Qt 导入失败：%s" % (reason,))
        else:
            print("  skip  未安装 PySide6/PyQt6")
        return

    from cprdspy.move import savefig

    m = Move(backend="qt")
    screen = m.screen
    screen.setup(width=320, height=240)
    screen.tracer(0)
    screen.bgcolor("white")
    m.pencolor("#e4572e")
    m.pensize(3)
    m.fillcolor("#f3a712")
    m.begin_fill()
    for _ in range(5):
        m.forward(70)
        m.right(144)
    m.end_fill()
    m.penup()
    m.goto(0, -90)
    m.pencolor("black")
    m.write("qt", align="center", font=("Arial", 14, "bold"))
    screen.update()

    png = _temp("qt.png")
    savefig(png)
    check("qt savefig 落盘", os.path.isfile(png) and os.path.getsize(png) > 1000)
    if os.path.isfile(png):
        orange = _pixel_count(png, (243 / 255, 167 / 255, 18 / 255))
        check("qt 填充可见", orange > 200, f"orange={orange}")

    seen = {}

    def onclick(x, y):
        seen["xy"] = (x, y)

    screen.onclick(onclick)
    painter = screen.painter
    painter._emit_pointer("press", 12.0, -8.0, 1)
    check("qt 事件分发", seen.get("xy") == (12.0, 8.0), f"got={seen}")

    _close(m)
    _reset()


# ---------------------------------------------------------------------------
# 5. 嵌入已有 Figure / Axes
# ---------------------------------------------------------------------------


def test_embed_figure():
    print("[embed] 复用已有 Figure/Axes")
    import matplotlib.pyplot as plt

    from cprdspy.move import Move

    fig, ax = plt.subplots(figsize=(4, 3))
    m = Move(fig=fig, ax=ax)
    m.penup()
    m.goto(-30, 0)
    m.pendown()
    m.pencolor("red")
    m.circle(20)
    check("screen.getfigure", m.screen.getfigure() is fig)
    check("screen.getaxes", m.screen.getaxes() is ax)
    png = _temp("embed.png")
    fig.savefig(png)
    check("嵌入图落盘", os.path.isfile(png) and os.path.getsize(png) > 800)
    red = _pixel_count(png, (1, 0, 0), tol=0.25)
    check("嵌入图画笔可见", red > 50, f"red={red}")
    _close(m)
    plt.close(fig)
    _reset()


# ---------------------------------------------------------------------------
# 6. 过程式接口
# ---------------------------------------------------------------------------


def test_process_api():
    print("[process] 过程式接口冒烟")
    import cprdspy.move as move
    from cprdspy.move import reset_screen, use_backend

    use_backend("matplotlib")
    reset_screen()
    move.setup(width=200, height=160)
    move.tracer(0)
    t = move.Move()
    move.fd(40)
    move.lt(90)
    move.fd(40)
    move.penup()
    move.goto(0, 0)
    move.pendown()
    move.circle(20, steps=8)
    move.write("hi")
    move.update()
    check("过程式绘图无异常", True)
    # 与 turtle 一致：过程式函数使用自己的默认笔（Move._pen），
    # 直接构造的 Move() 不会顶替它。
    pen = move.getturtle()
    check("getturtle 存在", pen is not None and isinstance(pen, type(t)))
    check("getturtle 稳定", move.getturtle() is pen)
    move.bye()
    reset_screen()


def main(argv=None):
    global TEMP_DIR
    parser = argparse.ArgumentParser(prog="python -m cprdspy.move._selftest")
    parser.add_argument("--keep", action="store_true", help="保留临时输出文件")
    args = parser.parse_args(argv)

    print("python:", sys.version.split()[0])
    TEMP_DIR = tempfile.mkdtemp(prefix="move_selftest_")
    print("temp:", TEMP_DIR)

    for fn in (
        test_registry,
        test_matplotlib,
        test_embed_figure,
        test_web,
        test_qt,
        test_process_api,
    ):
        try:
            fn()
        except Exception as exc:  # 单节失败不阻断后续
            import traceback

            traceback.print_exc()
            check(f"{fn.__name__} 未抛异常", False, repr(exc))

    print()
    if FAILURES:
        print(f"FAILED: {len(FAILURES)} 项：{FAILURES}")
        return 1
    print("ALL OK")
    if not args.keep:
        import shutil

        shutil.rmtree(TEMP_DIR, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
