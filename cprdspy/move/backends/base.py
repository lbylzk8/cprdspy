"""Backend-neutral helpers for :mod:`cprdspy.move`.

The turtle semantics live in ``cprdspy.move.move`` and only talk to a
*canvas painter*.  This module contains the small shared layer used by the
matplotlib / Qt / web painters:

* colour parsing (Pillow first, matplotlib as a fallback),
* image loading and data-URL encoding,
* polyline simplification,
* a ``BasePainter`` with frame pacing and a timer queue,
* a ``CanvasItem`` wrapper used by the retained-mode backends.
"""

from __future__ import annotations

import base64
import io
import math
import time
from pathlib import Path

import numpy as np


class BackendError(RuntimeError):
    """Raised when a requested move backend is missing or misconfigured."""


# ---------------------------------------------------------------------------
# colour helpers
# ---------------------------------------------------------------------------

_COLOR_ALIASES = {
    "": "none",
    "None": "none",
    "transparent": "none",
}


def norm_color(color):
    """Normalise turtle colour aliases to a backend-friendly value."""
    if color is None:
        return None
    if isinstance(color, str):
        return _COLOR_ALIASES.get(color.strip(), color)
    return color


def as_color(color):
    """Return ``(normalised_colour, is_transparent)``."""
    color = norm_color(color)
    return color, color in (None, "none", "")


def color_to_rgb(color):
    """Convert a CSS/matplotlib colour to an ``(r, g, b)`` tuple in 0..1.

    Pillow understands the full CSS named-colour table, which is exactly
    what the browser/Qt backends accept, so it is tried first.  matplotlib
    is used as a fallback so the function also works in a pure mpl install.
    """
    if color is None or color == "" or color == "none":
        return None
    if isinstance(color, str):
        try:
            from PIL import ImageColor

            r, g, b = ImageColor.getrgb(color.strip())[:3]
            return (r / 255.0, g / 255.0, b / 255.0)
        except Exception:
            pass
        try:
            from matplotlib.colors import to_rgb

            return tuple(float(c) for c in to_rgb(color))
        except Exception:
            return None
    try:
        r, g, b = color[:3]
    except Exception:
        return None
    # Already-normalised 0..1 sequences pass through; 0..255 sequences are
    # converted.  This mirrors what turtle accepts for pencolor().
    if max(r, g, b) > 1.0:
        return (r / 255.0, g / 255.0, b / 255.0)
    return (float(r), float(g), float(b))


def is_color_string(color):
    """Return True when *color* is a string the backends can render."""
    if not isinstance(color, str):
        return False
    if color == "":
        return True
    if color.lower() in ("none", "transparent"):
        return True
    return color_to_rgb(color) is not None


def to_hex(color, default="#000000"):
    """Convert any accepted colour to ``#rrggbb`` (or ``none``)."""
    color = norm_color(color)
    if color in (None, "", "none"):
        return "none"
    rgb = color_to_rgb(color)
    if rgb is None:
        return default
    r, g, b = (max(0, min(255, int(round(c * 255.0)))) for c in rgb)
    return "#%02x%02x%02x" % (r, g, b)


# ---------------------------------------------------------------------------
# images
# ---------------------------------------------------------------------------


def load_image_array(filename):
    """Read a bitmap into an ``(h, w, 4)`` uint8 RGBA array.

    Returns ``None`` when Pillow is unavailable or the file cannot be read.
    """
    if filename is None:
        return None
    try:
        from PIL import Image

        with Image.open(filename) as img:
            return np.asarray(img.convert("RGBA"), dtype=np.uint8)
    except Exception:
        pass
    try:  # matplotlib can read PNG without Pillow on some builds
        import matplotlib.image as mpimg

        array = mpimg.imread(str(filename))
        if array.ndim == 2:
            array = np.stack([array] * 3, axis=-1)
        if array.shape[2] == 3:
            alpha = np.ones(array.shape[:2] + (1,), dtype=array.dtype)
            array = np.concatenate([array, alpha], axis=-1)
        if array.dtype != np.uint8:
            array = (np.clip(array, 0, 1) * 255).astype(np.uint8)
        return array
    except Exception:
        return None


def image_to_data_url(image):
    """Encode an RGBA array (or a path) as a PNG data URL."""
    array = image
    if isinstance(image, (str, Path)):
        array = load_image_array(image)
    if array is None:
        return None
    try:
        from PIL import Image

        array = np.asarray(array)
        if array.dtype != np.uint8:
            array = np.clip(array, 0, 255).astype(np.uint8)
        if array.ndim == 2:
            array = np.stack([array] * 3 + [np.full_like(array, 255)], axis=-1)
        if array.shape[2] == 3:
            alpha = np.full(array.shape[:2] + (1,), 255, dtype=np.uint8)
            array = np.concatenate([array, alpha], axis=-1)
        buf = io.BytesIO()
        Image.fromarray(array, "RGBA").save(buf, format="PNG")
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
        return "data:image/png;base64," + encoded
    except Exception:
        return None


# ---------------------------------------------------------------------------
# geometry
# ---------------------------------------------------------------------------


def clamp(value, limit):
    """Clamp a possibly non-finite coordinate to ``[-limit, limit]``."""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return -limit
    if not math.isfinite(value):
        return math.copysign(limit, value if value == value else 1.0)
    return max(-limit, min(limit, value))


def simplify(coords, max_points=4000):
    """Decimate very long polylines (mainly a matplotlib safety valve)."""
    n = len(coords)
    if n <= max_points:
        return list(coords)
    step = int(math.ceil(n / float(max_points)))
    return list(coords[::step])


def point_in_polygon(point, polygon):
    """Even-odd point-in-polygon test (used for turtle hit testing)."""
    x, y = point
    inside = False
    n = len(polygon)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > y) != (yj > y)) and (
            x < (xj - xi) * (y - yi) / (yj - yi + 1e-300) + xi
        ):
            inside = not inside
        j = i
    return inside


def bbox_of(points):
    """Axis-aligned bounding box of a point list, or ``None``."""
    if not points:
        return None
    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def union_bbox(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


# ---------------------------------------------------------------------------
# canvas item wrapper
# ---------------------------------------------------------------------------


class CanvasItem:
    """Small wrapper shared by the retained-mode (Qt/web) painters.

    ``handle`` is the native object (QGraphicsItem or a JS id).  Keeping the
    geometry on the Python side makes ``pointlist``/``rescale``/hit testing
    behaviour identical across backends.
    """

    __slots__ = (
        "kind",
        "handle",
        "points",
        "color",
        "width",
        "fill",
        "outline",
        "visible",
        "z",
        "closed",
        "text",
        "align",
        "font",
        "pos",
        "image",
        "bbox",
    )

    def __init__(self, kind, handle=None):
        self.kind = kind
        self.handle = handle
        self.points = []
        self.color = None
        self.width = 1.0
        self.fill = None
        self.outline = None
        self.visible = True
        self.z = 0
        self.closed = False
        self.text = None
        self.align = "left"
        self.font = None
        self.pos = None
        self.image = None
        self.bbox = None

    def set_points(self, points):
        self.points = [(float(p[0]), float(p[1])) for p in (points or [])]
        self.bbox = bbox_of(self.points)
        return self

    def contains_point(self, point):
        if self.bbox is not None:
            x, y = point
            x0, y0, x1, y1 = self.bbox
            if x < x0 or x > x1 or y < y0 or y > y1:
                return False
        return point_in_polygon(point, self.points)

    def __repr__(self):  # pragma: no cover - debugging aid
        return "<CanvasItem %s %r>" % (self.kind, self.handle)


# ---------------------------------------------------------------------------
# base painter
# ---------------------------------------------------------------------------


class BasePainter:
    """Common frame pacing, timers and small state for all backends."""

    name = "base"

    #: 每帧最长等待时间（秒）：即使 delay 很大也不会把脚本卡住
    MAX_FRAME_SLEEP = 0.1

    def __init__(self, canvwidth=640, canvheight=480, dpi=100):
        self.canvwidth = float(canvwidth or 640)
        self.canvheight = float(canvheight or 480)
        self._dpi = float(dpi or 100)

        self._closed = False
        self._screen = None
        self.interactive = True

        self._repaint_pending = False
        self._timer_seq = 0
        self._timers = {}
        self._min_frame_interval = 0.010
        self._last_frame = time.monotonic()
        self._frames = 0

        self._bgcolor = "white"

        # 图元层级：背景图 < 填充 < 画笔 < 印章/置顶 < 文字 < move 外形
        self._z = {
            "bg": 0,
            "fill": 1,
            "line": 2,
            "stamp": 3,
            "top": 4,
            "text": 5,
            "turtle": 6,
        }

    # -- basic properties --------------------------------------------------

    @property
    def dpi(self):
        return self._dpi

    @property
    def canvas(self):
        return None

    @property
    def figure(self):
        return None

    @property
    def fig(self):
        return self.figure

    @property
    def axes(self):
        return None

    @property
    def ax(self):
        return self.axes

    @property
    def pixel_width(self):
        return self.window_size()[0]

    @property
    def pixel_height(self):
        return self.window_size()[1]

    def window_size(self):
        return (self.canvwidth, self.canvheight)

    def resize_canvas(self, canvwidth=None, canvheight=None):
        if canvwidth is not None:
            self.canvwidth = max(1.0, float(canvwidth))
        if canvheight is not None:
            self.canvheight = max(1.0, float(canvheight))
        self.request_repaint()
        return self.canvwidth, self.canvheight

    # -- frame pacing ------------------------------------------------------

    def set_delay(self, delay_ms):
        try:
            self._min_frame_interval = max(0.0, float(delay_ms) / 1000.0)
        except (TypeError, ValueError):
            self._min_frame_interval = 0.0

    def request_repaint(self, delay=0.0):
        if self._closed:
            return
        self._repaint_pending = True
        if delay and delay > 0:
            self.after(int(delay), self.flush)
        else:
            self._schedule_idle()

    def _schedule_idle(self):
        """Ask the backend to redraw when convenient (default: do nothing)."""

    def frame(self, delay_ms=None, force=False):
        """Present one animation frame, throttled by ``delay_ms``."""
        if self._closed:
            return False
        if delay_ms is not None:
            self.set_delay(delay_ms)

        now = time.monotonic()
        wait = self._min_frame_interval - (now - self._last_frame)
        if wait > 0:
            if not force and wait > self.MAX_FRAME_SLEEP:
                self._repaint_pending = True
                return False
            time.sleep(min(wait, self.MAX_FRAME_SLEEP))

        self.process_timers()
        if not self._present():
            return False
        self._repaint_pending = False
        self._last_frame = time.monotonic()
        self._frames += 1
        return True

    def flush(self):
        if self._closed:
            return
        self._repaint_pending = False
        self.process_timers()
        self._present()

    def _present(self):
        """Draw/send the current state; implemented by each backend."""
        return True

    # -- timers ------------------------------------------------------------

    def after(self, delay_ms, func):
        if self._closed:
            return None
        self._timer_seq += 1
        key = self._timer_seq
        self._timers[key] = (
            time.monotonic() + max(0, int(delay_ms)) / 1000.0,
            func,
        )
        return key

    def after_idle(self, func):
        return self.after(0, func)

    def process_timers(self):
        if not self._timers:
            return 0
        now = time.monotonic()
        due = [key for key, (when, _) in self._timers.items() if when <= now]
        for key in due:
            entry = self._timers.pop(key, None)
            if entry is None:
                continue
            try:
                entry[1]()
            except Exception:
                import sys

                if not sys.is_finalizing():
                    raise
        return len(self._timers)

    def cancel_timers(self):
        for _, func in self._timers.values():
            del func
        self._timers.clear()

    # -- colours -----------------------------------------------------------

    def is_color_string(self, color):
        return is_color_string(color)

    def background(self, color=None):
        if color is None:
            return self._bgcolor
        color = norm_color(color) or "white"
        self._bgcolor = color
        self._apply_background(color)
        self.request_repaint()
        return color

    def _apply_background(self, color):
        """Apply the background colour; subclasses override."""

    # -- window / lifecycle ------------------------------------------------

    def set_title(self, title):
        """Set the window/page title; optional."""

    def focus(self):
        """Give the canvas keyboard focus; optional."""

    def raise_window(self):
        """Bring the window to the front; optional."""

    def move_window(self, x, y):
        """Move the window to screen position (x, y); optional."""

    def bind_events(self, pointer, key):
        """Connect native events to the neutral dispatch callbacks."""
        return []

    def unbind_events(self):
        """Disconnect native events (idempotent)."""

    def contains_point(self, item, point):
        if item is None:
            return False
        try:
            return bool(item.contains_point(point))
        except Exception:
            return False

    def mainloop(self):
        """Run the backend event loop until the window is closed."""

    def savefig(self, filename, **kwargs):
        raise BackendError("%s 后端不支持 savefig；请使用 matplotlib 后端或 save_html" % self.name)

    def destroy(self):
        self.cancel_timers()
        self.delete("all")
        if self._closed:
            return
        self._closed = True
        self._screen = None

    # -- item protocol (implemented by backends) ---------------------------

    def create_line(self):
        raise NotImplementedError

    def set_line(self, item, coords, color=None, width=None, top=False):
        raise NotImplementedError

    def set_path(self, item, coords, color=None, width=None):
        raise NotImplementedError

    def create_poly(self, stamp=False):
        raise NotImplementedError

    def set_poly(
        self, item, coords, fill=None, outline=None, width=None, top=False, alpha=None
    ):
        raise NotImplementedError

    def write_text(self, pos, txt, align, font, color):
        raise NotImplementedError

    def create_image(self, image=None, kind="stamp"):
        raise NotImplementedError

    def set_image(self, item, pos, image):
        raise NotImplementedError

    def destroy_image(self, item):
        raise NotImplementedError

    def set_background_image(self, image, canvwidth=None, canvheight=None):
        raise NotImplementedError

    def clear_background_image(self):
        raise NotImplementedError

    def set_turtle(
        self, item, coords, fill=None, outline=None, width=None, visible=True, alpha=None
    ):
        raise NotImplementedError

    def delete(self, item):
        raise NotImplementedError

    def pointlist(self, item):
        if item is None:
            return []
        return list(getattr(item, "points", []) or [])

    def item_type(self, item):
        return getattr(item, "kind", "line")

    def rescale(self, xfactor, yfactor):
        raise NotImplementedError

    def set_scroll_region(self, x1, y1, x2, y2):
        self._scroll = (x1, y1, x2, y2)

    def get_scroll_region(self):
        return getattr(self, "_scroll", (-self.canvwidth / 2, -self.canvheight / 2,
                                         self.canvwidth / 2, self.canvheight / 2))


__all__ = [
    "BackendError",
    "BasePainter",
    "CanvasItem",
    "as_color",
    "bbox_of",
    "clamp",
    "color_to_rgb",
    "image_to_data_url",
    "is_color_string",
    "load_image_array",
    "norm_color",
    "point_in_polygon",
    "simplify",
    "to_hex",
    "union_bbox",
]
