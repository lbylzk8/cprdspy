"""move 后端演示：同一段绘图代码跑在 matplotlib / qt / web 三个后端上。

用法::

    python -m cprdspy.move.demo                  # 默认后端（环境变量或 matplotlib）
    python -m cprdspy.move.demo --backend web    # 浏览器
    python -m cprdspy.move.demo --backend qt     # PySide6 窗口
    python -m cprdspy.move.demo --backend web --save-html move_demo.html

绘制内容：带填充的五角星、青色螺旋、标题文字；并绑定
鼠标点击（同心圆环）、拖拽（浅蓝点）、空格（小星形）。
"""

from __future__ import annotations

import argparse
import itertools
import os
import random

from . import Move, available_backends, current_backend, use_backend

_PALETTE = itertools.cycle(
    ["#ffd166", "#ef476f", "#06d6a0", "#118ab2", "#e07be0", "#7bdff2"]
)


def draw_scene(t: Move, width: int = 900, height: int = 640) -> None:
    """在给定 Move 对象上画演示画面并绑定交互。"""
    screen = t.screen
    screen.setup(width=width, height=height)
    screen.title("cprdspy.move 演示")
    screen.bgcolor("#10131a")
    screen.tracer(1)
    random.seed(7)

    t.hideturtle()
    t.speed(0)

    # 五角星（填充）
    t.pensize(4)
    t.pencolor("#ff6b6b")
    t.fillcolor("#feca57")
    t.begin_fill()
    for _ in range(5):
        t.forward(200)
        t.right(144)
    t.end_fill()

    # 青色螺旋
    t.penup()
    t.goto(-360, -230)
    t.pendown()
    t.pencolor("#4ecdc4")
    t.pensize(2)
    for i in range(90):
        t.forward(i * 1.5)
        t.left(29)

    # 标题
    t.penup()
    t.goto(0, 260)
    t.pencolor("#e8ecf1")
    t.write(
        "cprdspy.move · %s 后端" % current_backend(),
        align="center",
        font=("Microsoft YaHei", 22, "bold"),
    )

    # -- 交互 --------------------------------------------------------------

    def on_click(x, y):
        t.penup()
        t.goto(x, y)
        t.setheading(0)
        t.pendown()
        t.pencolor(next(_PALETTE))
        t.pensize(2)
        for r in (10, 18):
            t.circle(r)
        t.penup()
        screen.update()

    def on_drag(x, y):
        t.penup()
        t.goto(x, y)
        t.pendown()
        t.dot(8, "#7bdff2")
        t.penup()

    def on_space():
        x = random.randint(-380, 380)
        y = random.randint(-260, 260)
        t.penup()
        t.goto(x, y)
        t.setheading(random.randint(0, 359))
        t.pendown()
        t.pencolor(next(_PALETTE))
        t.pensize(2)
        for _ in range(5):
            t.forward(34)
            t.right(144)
        t.penup()
        screen.update()

    screen.onclick(on_click)
    screen.ondrag(on_drag)
    screen.onkey(on_space, "space")
    try:
        screen.listen()
    except Exception:
        pass


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(
        prog="python -m cprdspy.move.demo",
        description="cprdspy.move 三后端演示",
    )
    parser.add_argument(
        "--backend",
        choices=sorted(available_backends()),
        default=None,
        help="画布后端，默认取 CPRDSPY_MOVE_BACKEND 或 matplotlib",
    )
    parser.add_argument(
        "--size", default="900x640", help="画布尺寸，形如 900x640"
    )
    parser.add_argument(
        "--save-html",
        metavar="PATH",
        help="（web 后端）把当前画面导出为独立 HTML 后退出",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="（web 后端）不自动打开浏览器",
    )
    args = parser.parse_args(argv)

    if args.no_browser:
        os.environ["CPRDSPY_MOVE_NO_BROWSER"] = "1"

    if args.backend:
        use_backend(args.backend)

    width, height = (int(v) for v in args.size.lower().split("x", 1))
    t = Move()
    draw_scene(t, width, height)
    painter = t.screen.painter
    print("backend:", current_backend())

    url = getattr(painter, "url", None)
    if url:
        print("url:", url)

    if args.save_html:
        from . import save_html

        save_html(args.save_html)
        print("html:", args.save_html)
        t.screen.bye()
        return

    t.screen.mainloop()


if __name__ == "__main__":
    main()
