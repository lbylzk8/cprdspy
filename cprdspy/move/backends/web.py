"""Web（HTML5 Canvas）绘制后端（move 模块内部实现）。

把画布搬进浏览器：本地起一个极小的 HTTP 服务（仅绑定 127.0.0.1），
Python 通过 SSE（Server-Sent Events）把绘图指令推给页面，页面把
指针 / 键盘事件 POST 回来。不依赖 aiohttp / Flask / websocket，
只用标准库 + 前端一个 Canvas 运行时：

* 浏览器端 60fps：所有图元都画在一张 ``<canvas>`` 上，用
  ``requestAnimationFrame`` 合并重绘，抗锯齿、``devicePixelRatio``
  高清适配；
* Python 端保留完整图元状态（坐标 / 颜色 / 文字 / 图片），
  新打开的页面会收到一份快照，晚连接也不会白屏；
* 支持 ``save_html()``：把当前画面 + 运行时打包成单个 HTML 文件，
  不联网、不开服务也能打开播放；
* 鼠标 / 键盘事件映射成与 Qt / matplotlib 后端一致的中立事件。

画布坐标与其它后端一致：x 向右、y 向下，原点在画布中心。
页面画布铺满浏览器窗口，窗口大小变化会同步回 Python
（``window_width()/window_height()``），标准模式下画面自动居中。
"""

from __future__ import annotations

import json
import os
import queue
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np

from .base import (
    BackendError,
    BasePainter,
    CanvasItem,
    clamp as _clamp,
    image_to_data_url,
    load_image_array,
    norm_color as _norm_color,
    simplify as _simplify,
    to_hex,
)

ASSET_DIR = Path(__file__).resolve().parent.parent / "web"


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------


def _num(value):
    """规范化为 JSON 友好的数字（两位小数以内）。"""
    value = round(float(value), 2)
    if value == int(value):
        return int(value)
    return value


def _flat(points):
    out = []
    for x, y in points:
        out.append(_num(_clamp(x, 1e8)))
        out.append(_num(_clamp(y, 1e8)))
    return out


def _text_width(txt, size):
    """估算文字像素宽度（用于 ``write(move=True)`` 的光标位置）。"""
    try:
        from PIL import ImageFont

        try:
            font = ImageFont.truetype("arial.ttf", int(size))
        except Exception:
            font = ImageFont.load_default(size=size)
        return float(font.getlength(str(txt)))
    except Exception:
        return 0.6 * float(size) * len(str(txt))


def _asset(name):
    path = ASSET_DIR / name
    if not path.is_file():
        raise FileNotFoundError("move web 资源缺失：%s" % path)
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# HTTP 服务
# ---------------------------------------------------------------------------


class _MoveHandler(BaseHTTPRequestHandler):
    server_version = "cprdspy-move/1.0"

    def log_message(self, *args):  # 静音访问日志
        pass

    @property
    def painter(self):
        return self.server.painter

    def _send_bytes(self, data, content_type, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        try:
            if path == "/" or path == "/index.html":
                self._send_bytes(
                    _asset("index.html").encode("utf-8"), "text/html; charset=utf-8"
                )
            elif path == "/move_runtime.js":
                self._send_bytes(
                    _asset("move_runtime.js").encode("utf-8"),
                    "application/javascript; charset=utf-8",
                )
            elif path == "/style.css":
                self._send_bytes(
                    _asset("style.css").encode("utf-8"), "text/css; charset=utf-8"
                )
            elif path == "/events":
                self._sse()
            elif path == "/favicon.ico":
                self._send_bytes(b"", "image/x-icon", status=204)
            else:
                self._send_bytes(b"not found", "text/plain; charset=utf-8", status=404)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _sse(self):
        painter = self.painter
        client = painter._register_client()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        try:
            self.wfile.write(b"retry: 500\n\n")
            # 先发一份完整快照，晚连接 / 重连都从当前状态继续
            for op in painter._snapshot_ops():
                payload = json.dumps(op, ensure_ascii=False, separators=(",", ":"))
                self.wfile.write(("data: " + payload + "\n\n").encode("utf-8"))
            self.wfile.flush()
            while True:
                try:
                    op = client.get(timeout=10)
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                    continue
                if op is None:
                    break
                payload = json.dumps(op, ensure_ascii=False, separators=(",", ":"))
                self.wfile.write(("data: " + payload + "\n\n").encode("utf-8"))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass
        finally:
            painter._unregister_client(client)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length) if length else b"{}"
            try:
                data = json.loads(body or b"{}")
            except Exception:
                data = None
            path = urlsplit(self.path).path
            if path == "/event" and isinstance(data, dict):
                self.painter._enqueue_event(data)
            elif path == "/bye":
                self.painter._remote_close()
            self._send_bytes(b'{"ok":true}', "application/json")
        except (BrokenPipeError, ConnectionResetError):
            pass


# ---------------------------------------------------------------------------
# WebPainter
# ---------------------------------------------------------------------------


class WebPainter(BasePainter):
    """HTML5 Canvas 后端：本地 HTTP + SSE 驱动浏览器里的画布。"""

    name = "web"

    def __init__(
        self,
        canvwidth=640,
        canvheight=480,
        open_browser=True,
        port=0,
        title="Move",
    ):
        super().__init__(canvwidth, canvheight, dpi=96)

        self._items = {}  # id -> CanvasItem
        self._seq = 0
        self._bgpic = None
        self._title = str(title)

        # 页面画布与浏览器窗口同大；标准模式自动居中
        self._region = (
            -self.canvwidth / 2.0,
            -self.canvheight / 2.0,
            self.canvwidth / 2.0,
            self.canvheight / 2.0,
        )
        self._auto_region = True

        self._clients = []
        self._clients_lock = threading.Lock()
        self._events = queue.Queue()
        self._draining = False
        self._remote_closed = False

        self._server = ThreadingHTTPServer(("127.0.0.1", int(port)), _MoveHandler)
        self._server.daemon_threads = True
        self._server.painter = self
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            name="cprdspy-move-web",
            daemon=True,
        )
        self._thread.start()

        host, real_port = self._server.server_address[:2]
        self.url = "http://%s:%d/" % (host, real_port)

        if open_browser and not os.environ.get("CPRDSPY_MOVE_NO_BROWSER"):
            try:
                webbrowser.open(self.url)
            except Exception:
                pass

    # -- SSE / 事件 --------------------------------------------------------

    def _register_client(self):
        client = queue.Queue()
        with self._clients_lock:
            self._clients.append(client)
        return client

    def _unregister_client(self, client):
        with self._clients_lock:
            if client in self._clients:
                self._clients.remove(client)

    def _broadcast(self, op):
        if self._closed:
            return
        with self._clients_lock:
            clients = list(self._clients)
        for client in clients:
            try:
                client.put_nowait(op)
            except Exception:
                pass

    def _enqueue_event(self, data):
        self._events.put(data)

    def _remote_close(self):
        """浏览器标签页关闭时结束画布。"""
        self._remote_closed = True
        self._closed = True
        self.cancel_timers()

    def _drain_events(self):
        if self._draining:
            return
        self._draining = True
        try:
            screen = self._screen
            while True:
                try:
                    data = self._events.get_nowait()
                except queue.Empty:
                    break
                kind = data.get("type")
                if kind == "pointer" and screen is not None:
                    screen._dispatch_pointer(
                        data.get("kind", "press"),
                        data.get("x", 0.0),
                        data.get("y", 0.0),
                        data.get("button", 1),
                    )
                elif kind == "key" and screen is not None:
                    screen._dispatch_key_event(
                        data.get("kind", "press"), data.get("key")
                    )
                elif kind == "resize":
                    self._on_browser_resize(
                        float(data.get("w") or self.canvwidth),
                        float(data.get("h") or self.canvheight),
                    )
                elif kind == "bye":
                    self._remote_close()
        finally:
            self._draining = False

    def _on_browser_resize(self, w, h):
        w = max(50.0, float(w))
        h = max(50.0, float(h))
        self.canvwidth, self.canvheight = w, h
        screen = self._screen
        if screen is not None:
            try:
                screen.canvwidth = w
                screen.canvheight = h
            except Exception:
                pass
        if self._auto_region:
            self._region = (-w / 2.0, -h / 2.0, w / 2.0, h / 2.0)
            self._broadcast({"op": "scroll", "auto": True})

    # -- 帧调度 ------------------------------------------------------------

    def process_timers(self):
        """顺带把浏览器队列里的指针/键盘/尺寸事件分发掉。

        这样即使宿主脚本用 ``while True: painter.process_timers()`` 的
        方式驱动，交互事件也不会被饿死。
        """
        self._drain_events()
        return super().process_timers()

    def _present(self):
        if self._closed:
            return False
        self._drain_events()
        return True

    def flush(self):
        if self._closed:
            return
        self._repaint_pending = False
        self.process_timers()
        self._present()

    # -- 背景 --------------------------------------------------------------

    def background(self, color=None):
        if color is None:
            return self._bgcolor
        color = _norm_color(color) or "white"
        self._bgcolor = color
        self._broadcast({"op": "bg", "color": to_hex(color, "#ffffff")})
        return color

    def is_color_string(self, color):
        from .base import is_color_string as _is_color

        return _is_color(color)

    # -- 图元 --------------------------------------------------------------

    def _new_item(self, kind, z):
        self._seq += 1
        item = CanvasItem(kind, self._seq)
        item.z = z
        self._items[self._seq] = item
        return item

    def _line_op(self, item):
        return {
            "op": "line",
            "id": item.handle,
            "pts": _flat(item.points) if len(item.points) > 1 else [],
            "color": to_hex(item.color, "#000000"),
            "width": _num(item.width),
            "z": item.z,
        }

    def _poly_op(self, item):
        fill_none = item.fill in (None, "", "none")
        outline_none = item.outline in (None, "", "none")
        return {
            "op": "poly",
            "id": item.handle,
            "pts": _flat(item.points) if len(item.points) >= 3 else [],
            "fill": "none" if fill_none else to_hex(item.fill, "#000000"),
            "outline": "none" if outline_none else to_hex(item.outline, "#000000"),
            "width": _num(item.width),
            "z": item.z,
        }

    def create_line(self):
        item = self._new_item("line", self._z["line"])
        item.color = "black"
        item.width = 1.0
        return item

    def set_line(self, line, coords, color=None, width=None, top=False):
        if line is None or line.kind != "line":
            return
        if coords is not None:
            coords = _simplify(coords)
            line.set_points(coords if len(coords) > 1 else [])
        if color is not None:
            line.color = color
        if width is not None:
            line.width = width
        self._broadcast(self._line_op(line))

    def set_path(self, item, coords, color=None, width=None):
        self.set_line(item, coords, color, width)

    def create_poly(self, stamp=False):
        return self._new_item("polygon", self._z["stamp"] if stamp else self._z["fill"])

    def set_poly(
        self, item, coords, fill=None, outline=None, width=None, top=False, alpha=None
    ):
        if item is None:
            return
        if item.kind == "image":
            if coords:
                self.set_image(item, coords[0], item.image)
            return
        if item.kind != "polygon":
            return
        if coords is not None:
            coords = [(float(x), float(y)) for x, y in coords]
            item.set_points(coords if len(coords) >= 3 else [])
        if fill is not None:
            item.fill = fill
        if outline is not None:
            item.outline = outline
        if width is not None:
            item.width = width
        if not item.width:
            item.width = 1.0
        item.z = self._z["top"] if top else item.z
        self._broadcast(self._poly_op(item))

    def write_text(self, pos, txt, align, font, color):
        x, y = float(pos[0]), float(pos[1])
        fontname, fontsize, fontstyle = ("Arial", 8, "normal")
        if isinstance(font, (tuple, list)):
            if len(font) > 0 and font[0]:
                fontname = font[0]
            if len(font) > 1 and font[1]:
                fontsize = font[1]
            if len(font) > 2 and font[2]:
                fontstyle = font[2]

        item = self._new_item("text", self._z["text"])
        item.text = str(txt)
        item.align = align
        item.font = (fontname, fontsize, fontstyle)
        item.color = color
        item.pos = (x, y)
        item.set_points([(x, y)])

        self._broadcast(
            {
                "op": "text",
                "id": item.handle,
                "x": _num(x),
                "y": _num(y),
                "text": item.text,
                "align": align,
                "font": [str(fontname), float(fontsize), str(fontstyle)],
                "color": to_hex(color, "#000000"),
                "z": item.z,
            }
        )

        width = _text_width(item.text, float(fontsize))
        if align == "center":
            x_right = x + width / 2.0
        elif align == "right":
            x_right = x
        else:
            x_right = x + width
        return item, x_right

    def create_image(self, image=None, kind="stamp"):
        item = self._new_item("image", self._z.get(kind, self._z["stamp"]))
        if image is not None:
            self.set_image(item, (0.0, 0.0), image)
        return item

    def set_image(self, item, pos, image):
        if item is None or item.kind != "image":
            return
        array = image
        if isinstance(image, str):
            array = load_image_array(image) if image else None
        if array is None:
            item.image = None
            item.visible = False
            self._broadcast({"op": "image", "id": item.handle, "src": None})
            return
        src = image_to_data_url(array)
        if src is None:
            item.visible = False
            self._broadcast({"op": "image", "id": item.handle, "src": None})
            return
        item.image = src
        x, y = float(pos[0]), float(pos[1])
        item.pos = (x, y)
        arr = np.asarray(array)
        h, w = float(arr.shape[0]), float(arr.shape[1])
        item.bbox = (x - w / 2.0, y - h / 2.0, x + w / 2.0, y + h / 2.0)
        item.set_points([(x, y)])
        self._broadcast(
            {
                "op": "image",
                "id": item.handle,
                "src": src,
                "x": _num(x),
                "y": _num(y),
                "w": _num(w),
                "h": _num(h),
                "z": item.z,
            }
        )

    def set_background_image(self, image, canvwidth=None, canvheight=None):
        array = load_image_array(image) if isinstance(image, str) else image
        if array is None:
            return False
        src = image_to_data_url(array)
        if src is None:
            return False
        self._bgpic = src
        self._broadcast({"op": "bgpic", "src": src})
        return True

    def clear_background_image(self):
        self._bgpic = None
        self._broadcast({"op": "bgpic", "src": None})

    # -- turtle 外形 -------------------------------------------------------

    def set_turtle(
        self, item, coords, fill=None, outline=None, width=None, visible=True, alpha=None
    ):
        if item is None:
            return
        if item.kind == "image":
            if coords:
                pos = coords[0] if isinstance(coords[0], (tuple, list)) else coords
                self.set_image(item, pos, item.image)
            if not visible:
                self._broadcast({"op": "image", "id": item.handle, "src": None})
            return
        if item.kind != "polygon":
            return
        if coords is not None:
            coords = [(float(x), float(y)) for x, y in coords]
            item.set_points(coords if len(coords) >= 3 and visible else [])
        if fill is not None:
            item.fill = fill
        if outline is not None:
            item.outline = outline
        if width is not None:
            item.width = width
        if not item.width:
            item.width = 1.0
        item.z = self._z["turtle"]
        self._broadcast(self._poly_op(item))

    # -- 坐标范围 ----------------------------------------------------------

    def set_scroll_region(self, x1, y1, x2, y2):
        limit = 1e8
        try:
            xa, xb = sorted((_clamp(x1, limit), _clamp(x2, limit)))
            ya, yb = sorted((_clamp(y1, limit), _clamp(y2, limit)))
            if xa == xb or ya == yb:
                return
            self._region = (xa, ya, xb, yb)
            self._auto_region = False
            self._broadcast(
                {
                    "op": "scroll",
                    "auto": False,
                    "x1": _num(xa),
                    "y1": _num(ya),
                    "x2": _num(xb),
                    "y2": _num(yb),
                }
            )
        except Exception:
            pass

    def get_scroll_region(self):
        return self._region

    def rescale(self, xfactor, yfactor):
        for item in list(self._items.values()):
            if item.kind in ("text", "image") or not item.points:
                continue
            item.set_points([(x * xfactor, y * yfactor) for x, y in item.points])
            self._broadcast(
                self._line_op(item) if item.kind == "line" else self._poly_op(item)
            )

    # -- 尺寸 --------------------------------------------------------------

    def resize_canvas(self, canvwidth=None, canvheight=None):
        """浏览器画布始终铺满窗口；这里只同步逻辑尺寸。"""
        if canvwidth is not None and canvheight is not None:
            # 用户显式 setupsize：仅更新逻辑画布尺寸，页面仍以窗口为准
            self.canvwidth = max(50.0, float(canvwidth))
            self.canvheight = max(50.0, float(canvheight))
        self.request_repaint()
        return self.canvwidth, self.canvheight

    # -- 通用图元操作 ------------------------------------------------------

    def item_type(self, item):
        return getattr(item, "kind", "line")

    def pointlist(self, item):
        return list(getattr(item, "points", []))

    def contains_point(self, item, point):
        try:
            return bool(item.contains_point(point))
        except Exception:
            return False

    def delete(self, item):
        if item == "all":
            self._items.clear()
            self._broadcast({"op": "clear"})
            return
        if item is None:
            return
        self._items.pop(getattr(item, "handle", None), None)
        self._broadcast({"op": "delete", "id": item.handle})

    # -- 事件绑定 ----------------------------------------------------------

    def bind_events(self, pointer, key):
        self._pointer_cb = pointer
        self._key_cb = key
        return []

    def unbind_events(self):
        self._pointer_cb = None
        self._key_cb = None

    # -- 快照 / 导出 -------------------------------------------------------

    def _snapshot_ops(self):
        ops = [
            {
                "op": "init",
                "bg": to_hex(self._bgcolor, "#ffffff"),
                "title": self._title,
            }
        ]
        if self._bgpic:
            ops.append({"op": "bgpic", "src": self._bgpic})
        if self._auto_region:
            ops.append({"op": "scroll", "auto": True})
        else:
            x1, y1, x2, y2 = self._region
            ops.append(
                {
                    "op": "scroll",
                    "auto": False,
                    "x1": _num(x1),
                    "y1": _num(y1),
                    "x2": _num(x2),
                    "y2": _num(y2),
                }
            )
        for key in sorted(self._items):
            item = self._items[key]
            if item.kind == "line":
                ops.append(self._line_op(item))
            elif item.kind == "polygon":
                if item.points and len(item.points) >= 3:
                    ops.append(self._poly_op(item))
            elif item.kind == "text":
                ops.append(
                    {
                        "op": "text",
                        "id": item.handle,
                        "x": _num(item.pos[0]),
                        "y": _num(item.pos[1]),
                        "text": item.text or "",
                        "align": item.align,
                        "font": [
                            str(item.font[0]),
                            float(item.font[1]),
                            str(item.font[2]),
                        ],
                        "color": to_hex(item.color, "#000000"),
                        "z": item.z,
                    }
                )
            elif item.kind == "image" and item.image:
                x, y = item.pos or (0.0, 0.0)
                bbox = item.bbox or (0, 0, 0, 0)
                ops.append(
                    {
                        "op": "image",
                        "id": item.handle,
                        "src": item.image,
                        "x": _num(x),
                        "y": _num(y),
                        "w": _num(bbox[2] - bbox[0]),
                        "h": _num(bbox[3] - bbox[1]),
                        "z": item.z,
                    }
                )
        return ops

    def save_html(self, filename=None):
        """导出单文件 HTML（内联运行时 + 当前画面快照）。"""
        filename = filename or "move_canvas.html"
        html = _build_standalone_html(self._snapshot_ops(), self._title)
        path = Path(filename)
        if not path.suffix:
            path = path.with_suffix(".html")
        path.write_text(html, encoding="utf-8")
        return str(path)

    # -- 窗口与生命周期 ----------------------------------------------------

    def set_title(self, title):
        self._title = str(title)
        self._broadcast({"op": "title", "text": self._title})

    def focus(self):
        pass

    def raise_window(self):
        pass

    def move_window(self, x, y):
        pass

    def mainloop(self):
        """保持服务运行，直到浏览器标签页关闭（``bye``）或进程退出。"""
        if self._closed:
            return
        self._present()
        while not self._closed:
            self.process_timers()
            self._drain_events()
            time.sleep(0.01)

    def savefig(self, filename, **kwargs):
        raise BackendError(
            "web 后端没有静帧图像；请用 save_html() 导出可交互页面，"
            "或改用 matplotlib 后端 savefig()。"
        )

    def destroy(self):
        if self._closed and self._remote_closed:
            self._shutdown_server()
            return
        if not self._closed:
            self._broadcast({"op": "close"})
            time.sleep(0.05)
        self._closed = True
        self._shutdown_server()

    def _shutdown_server(self):
        with self._clients_lock:
            clients = list(self._clients)
            self._clients.clear()
        for client in clients:
            try:
                client.put_nowait(None)
            except Exception:
                pass
        try:
            self._server.shutdown()
        except Exception:
            pass
        try:
            self._server.server_close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# 单文件导出
# ---------------------------------------------------------------------------


def _build_standalone_html(ops, title="Move"):
    css = _asset("style.css")
    js = _asset("move_runtime.js")
    data = json.dumps(ops, ensure_ascii=False, separators=(",", ":"))
    # 防止 ``</script>`` 提前闭合
    data = data.replace("</", "<\\/")
    title_html = (
        str(title)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return """<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<style>
%(css)s
</style>
</head>
<body class="move-static">
<canvas id="move-canvas"></canvas>
<div id="move-badge" hidden><span class="dot"></span><span id="move-status">离线回放</span></div>
<div id="move-closed" hidden><div class="card">会话已结束<br><small>可以关闭这个标签页了</small></div></div>
<script>
window.__MOVE_STATIC__ = true;
window.__MOVE_SNAPSHOT__ = %(data)s;
</script>
<script>
%(js)s
</script>
<script>window.moveRuntime = MoveRuntime.start();</script>
</body>
</html>
""" % {
        "title": title_html,
        "css": css,
        "data": data,
        "js": js,
    }


__all__ = ["WebPainter", "ASSET_DIR"]
