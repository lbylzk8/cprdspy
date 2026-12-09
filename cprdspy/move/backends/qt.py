"""Qt 绘制后端（move 模块内部实现）。

用 ``QGraphicsView``/``QGraphicsScene`` 充当"现代 Tk canvas"：

* 场景坐标与画布坐标一致（x 向右、y 向下，原点在画布中心），
  因此海龟世界的坐标变换不需要翻转 y；
* 每个图元（折线 / 多边形 / 文字 / 图片）都是常驻的 ``QGraphicsItem``，
  移动、改色只更新对应 item，窗口重绘由 Qt 做局部脏区刷新
  （``MinimalViewportUpdate``），天然适合实时动画；
* 打开抗锯齿、文字抗锯齿、平滑缩放，支持 HiDPI；
* 鼠标 / 键盘事件通过 ``bind_events`` 暴露为后端中立回调；
* 定时器与逐帧节流复用 :class:`BasePainter`，逐帧时用
  ``QApplication.processEvents()`` 让 Qt 在脚本运行期间保持响应。

依赖 PySide6（或 PyQt6），两者都没有时导入本模块会抛
:class:`BackendError`。
"""

from __future__ import annotations

import sys

import numpy as np

from .base import (
    BackendError,
    BasePainter,
    CanvasItem,
    as_color,
    clamp as _clamp,
    color_to_rgb,
    load_image_array,
    norm_color as _norm_color,
    simplify as _simplify,
)

_pyside_error = None
try:  # Qt6 绑定：优先官方 PySide6，其次 PyQt6
    from PySide6 import QtCore, QtGui, QtWidgets

    QT_BINDING = "PySide6"
except ImportError as exc:  # pragma: no cover - 环境差异
    _pyside_error = exc
    try:
        from PyQt6 import QtCore, QtGui, QtWidgets

        QT_BINDING = "PyQt6"
    except ImportError as exc_pyqt:  # pragma: no cover
        # PySide6 装着但 DLL 加载失败（常见于老旧 vcruntime）时，
        # 把底层原因透出来，避免误报"未安装"。
        detail = ""
        if _pyside_error is not None and "No module named" not in str(_pyside_error):
            detail = "；PySide6 导入失败：%s" % (_pyside_error,)
        raise BackendError(
            "Qt 后端需要 PySide6（或 PyQt6）：pip install PySide6%s" % detail
        ) from exc_pyqt


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------

_Qt = QtCore.Qt

_BUTTONS = {
    1: _Qt.MouseButton.LeftButton,
    2: _Qt.MouseButton.MiddleButton,
    3: _Qt.MouseButton.RightButton,
}

_QT_BUTTON_NUMS = {
    _Qt.MouseButton.LeftButton: 1,
    _Qt.MouseButton.MiddleButton: 2,
    _Qt.MouseButton.RightButton: 3,
}

_KEY_NAMES = {
    _Qt.Key.Key_Left: "Left",
    _Qt.Key.Key_Right: "Right",
    _Qt.Key.Key_Up: "Up",
    _Qt.Key.Key_Down: "Down",
    _Qt.Key.Key_Space: "space",
    _Qt.Key.Key_Return: "Return",
    _Qt.Key.Key_Enter: "Return",
    _Qt.Key.Key_Backspace: "BackSpace",
    _Qt.Key.Key_Escape: "Escape",
    _Qt.Key.Key_Tab: "Tab",
    _Qt.Key.Key_Delete: "Delete",
    _Qt.Key.Key_Insert: "Insert",
    _Qt.Key.Key_Home: "Home",
    _Qt.Key.Key_End: "End",
    _Qt.Key.Key_PageUp: "Prior",
    _Qt.Key.Key_PageDown: "Next",
    _Qt.Key.Key_Shift: "Shift_L",
    _Qt.Key.Key_Control: "Control_L",
    _Qt.Key.Key_Alt: "Alt_L",
    _Qt.Key.Key_CapsLock: "Caps_Lock",
}
for _i in range(1, 13):
    _KEY_NAMES[getattr(_Qt.Key, "Key_F%d" % _i)] = "F%d" % _i


def _qcolor(color):
    """把 move 颜色转成 ``QColor``（``none`` / 非法颜色返回 None）。"""
    color = _norm_color(color)
    if color in (None, "", "none"):
        return None
    if isinstance(color, QtGui.QColor):
        return color
    if isinstance(color, (tuple, list)):
        rgb = color_to_rgb(color)
        return QtGui.QColor.fromRgbF(*rgb) if rgb else None
    candidate = QtGui.QColor(str(color))
    if candidate.isValid():
        return candidate
    rgb = color_to_rgb(color)
    if rgb is not None:
        return QtGui.QColor.fromRgbF(*rgb)
    return QtGui.QColor(str(color))


def _array_to_qimage(array):
    """numpy 图像数组（RGBA/RGB/灰度，uint8 或浮点）→ ``QImage``。"""
    if array is None:
        return None
    arr = np.asarray(array)
    if arr.dtype != np.uint8:
        arr = np.clip(arr, 0, 255).astype(np.uint8)
    if arr.ndim == 2:
        h, w = arr.shape
        data = np.ascontiguousarray(arr)
        image = QtGui.QImage(data.data, w, h, w, QtGui.QImage.Format.Format_Grayscale8)
        return image.copy()
    if arr.ndim == 3 and arr.shape[2] >= 3:
        h, w = arr.shape[:2]
        if arr.shape[2] == 3:
            alpha = np.full((h, w, 1), 255, dtype=np.uint8)
            arr = np.concatenate([arr, alpha], axis=2)
        data = np.ascontiguousarray(arr[:, :, :4])
        image = QtGui.QImage(
            data.data, w, h, 4 * w, QtGui.QImage.Format.Format_RGBA8888
        )
        return image.copy()
    return None


def _pen_brush(fill, outline, width):
    """由 (填充色, 描边色, 线宽) 生成 (QPen, QBrush, 填充是否透明)。"""
    fill_c, fill_none = as_color(fill)
    out_c, out_none = as_color(outline)

    if out_none:
        pen = QtGui.QPen(_Qt.PenStyle.NoPen)
    else:
        pen = QtGui.QPen(_qcolor(out_c) or QtGui.QColor("black"))
        pen.setWidthF(max(0.0, float(width)) if width is not None else 1.0)
        pen.setJoinStyle(_Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(_Qt.PenCapStyle.RoundCap)

    if fill_none:
        brush = QtGui.QBrush(_Qt.BrushStyle.NoBrush)
    else:
        brush = QtGui.QBrush(_qcolor(fill_c) or QtGui.QColor("black"))
    return pen, brush, fill_none


class _MoveView(QtWidgets.QGraphicsView):
    """承载画面的视图：无边框、无滚动条、场景原点居中。"""

    def __init__(self, painter):
        super().__init__(painter.scene)
        self._painter = painter
        self.setObjectName("moveView")
        self.setHorizontalScrollBarPolicy(_Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(_Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setAlignment(_Qt.AlignmentFlag.AlignLeft | _Qt.AlignmentFlag.AlignTop)
        self.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QtGui.QPainter.RenderHint.TextAntialiasing, True)
        self.setRenderHint(QtGui.QPainter.RenderHint.SmoothPixmapTransform, True)
        self.setViewportUpdateMode(
            QtWidgets.QGraphicsView.ViewportUpdateMode.MinimalViewportUpdate
        )
        self.setOptimizationFlag(
            QtWidgets.QGraphicsView.OptimizationFlag.DontSavePainterState, True
        )
        self.setInteractive(False)
        self.setMouseTracking(True)
        self.setFocusPolicy(_Qt.FocusPolicy.StrongFocus)
        self.setTransformationAnchor(
            QtWidgets.QGraphicsView.ViewportAnchor.NoAnchor
        )
        self.setResizeAnchor(QtWidgets.QGraphicsView.ViewportAnchor.NoAnchor)

    # -- 事件 --------------------------------------------------------------

    def mousePressEvent(self, event):
        pos = self.mapToScene(event.position().toPoint())
        self._painter._emit_pointer(
            "press", pos.x(), pos.y(), _QT_BUTTON_NUMS.get(event.button(), 1)
        )
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        pos = self.mapToScene(event.position().toPoint())
        self._painter._emit_pointer(
            "release", pos.x(), pos.y(), _QT_BUTTON_NUMS.get(event.button(), 1)
        )
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        buttons = event.buttons()
        if not buttons:
            # 悬停不算拖拽（与 web 运行时一致）。
            super().mouseMoveEvent(event)
            return
        pos = self.mapToScene(event.position().toPoint())
        num = 1
        for candidate, value in _QT_BUTTON_NUMS.items():
            if buttons & candidate:
                num = value
                break
        self._painter._emit_pointer("motion", pos.x(), pos.y(), num)
        super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        name = _key_name(event)
        self._painter._emit_key("press", name)
        event.accept()

    def keyReleaseEvent(self, event):
        name = _key_name(event)
        self._painter._emit_key("release", name)
        event.accept()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._painter._on_view_resize()


def _key_name(event):
    name = _KEY_NAMES.get(event.key())
    if name is not None:
        return name
    text = event.text()
    if text:
        return text
    return None


# ---------------------------------------------------------------------------
# QtPainter
# ---------------------------------------------------------------------------


class QtPainter(BasePainter):
    """``QGraphicsView`` 版画布后端。"""

    name = "qt"

    def __init__(self, canvwidth=640, canvheight=480, show=True, title="Move"):
        super().__init__(canvwidth, canvheight, dpi=96)

        self.app = QtWidgets.QApplication.instance()
        self._owns_app = self.app is None
        if self.app is None:
            self.app = QtWidgets.QApplication([])
        try:
            self.app.setApplicationName("cprdspy.move")
        except Exception:
            pass

        self.scene = QtWidgets.QGraphicsScene()
        self.scene.setSceneRect(
            -self.canvwidth / 2.0,
            -self.canvheight / 2.0,
            self.canvwidth,
            self.canvheight,
        )
        self.view = _MoveView(self)
        self.view.setWindowTitle(str(title))
        self.view.setStyleSheet("background: white; border: 0px;")
        self.view.resize(int(self.canvwidth), int(self.canvheight))

        self._region = QtCore.QRectF(
            -self.canvwidth / 2.0,
            -self.canvheight / 2.0,
            self.canvwidth,
            self.canvheight,
        )
        self._auto_region = True

        # 图元登记表
        self._items = set()
        self._bg_items = []
        self._texts = set()

        self._pointer_cb = None
        self._key_cb = None

        self._apply_background(self._bgcolor)

        if show:
            self.view.show()
            try:
                self.view.window().raise_()
                self.view.window().activateWindow()
            except Exception:
                pass

    # -- 基本属性 ----------------------------------------------------------

    @property
    def canvas(self):
        return self.view

    def _viewport_size(self):
        size = self.view.viewport().size()
        w = float(max(1, size.width()))
        h = float(max(1, size.height()))
        return w, h

    def window_size(self):
        return self._viewport_size()

    def resize_canvas(self, canvwidth=None, canvheight=None):
        if self._closed:
            return self.canvwidth, self.canvheight
        if canvwidth is None and canvheight is None:
            w, h = self._viewport_size()
        else:
            w = float(canvwidth or self.canvwidth)
            h = float(canvheight or self.canvheight)
        self.canvwidth, self.canvheight = max(50.0, w), max(50.0, h)
        self.view.resize(int(round(self.canvwidth)), int(round(self.canvheight)))
        if self._auto_region:
            self._set_region(
                -self.canvwidth / 2.0,
                -self.canvheight / 2.0,
                self.canvwidth / 2.0,
                self.canvheight / 2.0,
            )
        self.request_repaint()
        return self.canvwidth, self.canvheight

    def _on_view_resize(self):
        if self._closed:
            return
        w, h = self._viewport_size()
        self.canvwidth, self.canvheight = w, h
        screen = self._screen
        if screen is not None:
            try:
                screen.canvwidth = w
                screen.canvheight = h
            except Exception:
                pass
        if self._auto_region:
            self._set_region(-w / 2.0, -h / 2.0, w / 2.0, h / 2.0)

    # -- 绘制调度 ----------------------------------------------------------

    def _schedule_idle(self):
        try:
            self.view.viewport().update()
        except Exception:
            pass

    def _present(self):
        """把当前状态刷到屏幕，并在脚本运行期间泵一下 Qt 事件。"""
        if self._closed:
            return False
        try:
            self.view.viewport().update()
        except Exception:
            return False
        try:
            self.app.processEvents()
        except Exception:
            pass
        return True

    def flush(self):
        if self._closed:
            return
        self._repaint_pending = False
        self.process_timers()
        self._present()

    # -- 背景 --------------------------------------------------------------

    def _apply_background(self, color):
        qcolor = _qcolor(color) or QtGui.QColor("white")
        try:
            self.scene.setBackgroundBrush(QtGui.QBrush(qcolor))
            self.view.setBackgroundBrush(QtGui.QBrush(qcolor))
        except Exception:
            pass

    def background(self, color=None):
        if color is None:
            return self._bgcolor
        color = _norm_color(color) or "white"
        self._bgcolor = color
        self._apply_background(color)
        self.request_repaint()
        return color

    def is_color_string(self, color):
        from .base import is_color_string as _is_color

        return _is_color(color)

    # -- 图元创建 ----------------------------------------------------------

    def _add(self, kind, handle, z):
        item = CanvasItem(kind, handle)
        item.z = z
        handle.setZValue(z)
        handle.setVisible(False)
        self.scene.addItem(handle)
        self._items.add(item)
        return item

    def create_line(self):
        handle = QtWidgets.QGraphicsPathItem()
        handle.setPen(QtGui.QPen(QtGui.QColor("black"), 1.0))
        return self._add("line", handle, self._z["line"])

    def create_poly(self, stamp=False):
        handle = QtWidgets.QGraphicsPolygonItem()
        handle.setPen(QtGui.QPen(_Qt.PenStyle.NoPen))
        handle.setBrush(QtGui.QBrush(_Qt.BrushStyle.NoBrush))
        z = self._z["stamp"] if stamp else self._z["fill"]
        return self._add("polygon", handle, z)

    def create_image(self, image=None, kind="stamp"):
        handle = QtWidgets.QGraphicsPixmapItem()
        z = self._z.get(kind, self._z["stamp"])
        item = self._add("image", handle, z)
        if image is not None:
            self.set_image(item, (0.0, 0.0), image)
        return item

    # -- 折线 --------------------------------------------------------------

    def set_line(self, line, coords, color=None, width=None, top=False):
        if line is None or line.kind != "line":
            return
        handle = line.handle
        if coords is not None:
            coords = _simplify(coords)
            if len(coords) > 1:
                path = QtGui.QPainterPath()
                path.moveTo(float(coords[0][0]), float(coords[0][1]))
                for x, y in coords[1:]:
                    path.lineTo(float(x), float(y))
                handle.setPath(path)
                line.set_points(coords)
                handle.setVisible(True)
            else:
                handle.setPath(QtGui.QPainterPath())
                line.set_points([])
                handle.setVisible(False)
        pen = handle.pen()
        if color is not None:
            qcolor = _qcolor(color)
            pen = QtGui.QPen(pen)
            if qcolor is None:
                pen.setStyle(_Qt.PenStyle.NoPen)
            else:
                pen.setColor(qcolor)
                if pen.style() == _Qt.PenStyle.NoPen:
                    pen.setStyle(_Qt.PenStyle.SolidLine)
        if width is not None:
            pen = QtGui.QPen(pen)
            try:
                pen.setWidthF(max(0.0, float(width)))
            except Exception:
                pass
        pen.setJoinStyle(_Qt.PenJoinStyle.RoundJoin)
        pen.setCapStyle(_Qt.PenCapStyle.RoundCap)
        handle.setPen(pen)
        handle.setZValue(self._z["line"])

    def set_path(self, item, coords, color=None, width=None):
        self.set_line(item, coords, color, width)

    # -- 多边形 ------------------------------------------------------------

    def set_poly(
        self, item, coords, fill=None, outline=None, width=None, top=False, alpha=None
    ):
        if item is None or item.kind not in ("polygon", "image"):
            return
        if item.kind == "image":
            # turtle 的图片外形由 set_turtle 处理，这里只负责位置
            if coords:
                self.set_image(item, coords[0], item.image)
            return

        handle = item.handle
        if coords is not None:
            coords = [(float(x), float(y)) for x, y in coords]
            if len(coords) >= 3:
                polygon = QtGui.QPolygonF([QtCore.QPointF(x, y) for x, y in coords])
                handle.setPolygon(polygon)
                item.set_points(coords)
                handle.setVisible(True)
            else:
                handle.setPolygon(QtGui.QPolygonF())
                item.set_points([])
                handle.setVisible(False)

        pen = handle.pen()
        brush = handle.brush()
        fill_c, fill_none = as_color(fill)
        out_c, out_none = as_color(outline)
        if fill is not None:
            item.fill = fill
            if fill_none:
                brush = QtGui.QBrush(_Qt.BrushStyle.NoBrush)
            else:
                brush = QtGui.QBrush(_qcolor(fill_c) or QtGui.QColor("black"))
        if outline is not None:
            item.outline = outline
            if out_none:
                pen = QtGui.QPen(_Qt.PenStyle.NoPen)
            else:
                pen = QtGui.QPen(_qcolor(out_c) or QtGui.QColor("black"))
                pen.setWidthF(
                    max(0.0, float(width)) if width is not None else 1.0
                )
        elif width is not None and pen.style() != _Qt.PenStyle.NoPen:
            pen = QtGui.QPen(pen)
            pen.setWidthF(max(0.0, float(width)))
        pen.setJoinStyle(_Qt.PenJoinStyle.RoundJoin)
        handle.setPen(pen)
        handle.setBrush(brush)
        if alpha is not None:
            try:
                handle.setOpacity(float(alpha))
            except Exception:
                pass
        handle.setZValue(self._z["top"] if top else item.z)

    # -- 文字 --------------------------------------------------------------

    def write_text(self, pos, txt, align, font, color):
        x, y = float(pos[0]), float(pos[1])
        handle = QtWidgets.QGraphicsSimpleTextItem(str(txt))

        fontname, fontsize, fontstyle = ("Arial", 8, "normal")
        if isinstance(font, (tuple, list)):
            if len(font) > 0 and font[0]:
                fontname = font[0]
            if len(font) > 1 and font[1]:
                fontsize = font[1]
            if len(font) > 2 and font[2]:
                fontstyle = font[2]

        qfont = QtGui.QFont(str(fontname))
        try:
            qfont.setPointSizeF(float(fontsize))
        except Exception:
            qfont.setPointSizeF(8.0)
        style = str(fontstyle).lower()
        qfont.setBold(style == "bold")
        qfont.setItalic(style in ("italic", "oblique"))
        handle.setFont(qfont)
        handle.setBrush(QtGui.QBrush(_qcolor(color) or QtGui.QColor("black")))

        rect = handle.boundingRect()
        width = float(rect.width())
        if align == "center":
            dx = -width / 2.0
        elif align == "right":
            dx = -width
        else:
            dx = 0.0
        handle.setPos(x + dx, y - float(rect.height()))
        handle.setZValue(self._z["text"])

        self.scene.addItem(handle)
        item = CanvasItem("text", handle)
        item.text = str(txt)
        item.align = align
        item.font = font
        item.pos = (x, y)
        item.set_points([(x, y)])
        self._items.add(item)
        self._texts.add(item)

        x_right = x + width if align == "left" else (x + width / 2.0 if align == "center" else x)
        return item, x_right

    # -- 图片 --------------------------------------------------------------

    def set_image(self, item, pos, image):
        if item is None or item.kind != "image":
            return
        array = image
        if isinstance(image, str):
            array = load_image_array(image) if image else None
        if array is None:
            item.handle.setVisible(False)
            return
        qimage = _array_to_qimage(array)
        if qimage is None:
            item.handle.setVisible(False)
            return
        item.image = array
        pixmap = QtGui.QPixmap.fromImage(qimage)
        item.handle.setPixmap(pixmap)
        x, y = float(pos[0]), float(pos[1])
        w, h = float(pixmap.width()), float(pixmap.height())
        item.handle.setPos(x - w / 2.0, y - h / 2.0)
        item.set_points([(x, y)])
        item.bbox = (x - w / 2.0, y - h / 2.0, x + w / 2.0, y + h / 2.0)
        item.handle.setVisible(True)

    def set_background_image(self, image, canvwidth=None, canvheight=None):
        array = load_image_array(image) if isinstance(image, str) else image
        if array is None:
            return False
        qimage = _array_to_qimage(array)
        if qimage is None:
            return False
        w = float(canvwidth if canvwidth is not None else self.canvwidth)
        h = float(canvheight if canvheight is not None else self.canvheight)
        pixmap = QtGui.QPixmap.fromImage(qimage).scaled(
            int(round(w)),
            int(round(h)),
            _Qt.AspectRatioMode.IgnoreAspectRatio,
            _Qt.TransformationMode.SmoothTransformation,
        )
        handle = QtWidgets.QGraphicsPixmapItem(pixmap)
        handle.setPos(-w / 2.0, -h / 2.0)
        handle.setZValue(self._z["bg"])
        self.scene.addItem(handle)
        self._bg_items.append(handle)
        self.request_repaint()
        return True

    def clear_background_image(self):
        for handle in self._bg_items:
            try:
                self.scene.removeItem(handle)
            except Exception:
                pass
        self._bg_items.clear()
        self.request_repaint()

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
            item.handle.setVisible(bool(visible))
            return
        self.set_poly(item, coords, fill=fill, outline=outline, width=width, alpha=alpha)
        item.handle.setZValue(self._z["turtle"])
        if not visible:
            item.handle.setVisible(False)

    # -- 坐标范围 ----------------------------------------------------------

    def _set_region(self, x1, y1, x2, y2):
        region = QtCore.QRectF(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
        if region.width() <= 0 or region.height() <= 0:
            return
        self._region = region
        self.scene.setSceneRect(region)
        self.view.updateGeometry()

    def set_scroll_region(self, x1, y1, x2, y2):
        limit = 1e8
        try:
            xa, xb = sorted((_clamp(x1, limit), _clamp(x2, limit)))
            ya, yb = sorted((_clamp(y1, limit), _clamp(y2, limit)))
            if xa == xb or ya == yb:
                return
            auto = (
                abs(xa + self.canvwidth / 2.0) < 1e-6
                and abs(ya + self.canvheight / 2.0) < 1e-6
                and abs(xb - self.canvwidth / 2.0) < 1e-6
                and abs(yb - self.canvheight / 2.0) < 1e-6
            )
            self._auto_region = auto
            self._set_region(xa, ya, xb, yb)
        except Exception:
            pass

    def get_scroll_region(self):
        r = self._region
        return r.left(), r.top(), r.right(), r.bottom()

    def rescale(self, xfactor, yfactor):
        """世界坐标切换时按比例缩放已画出的图元。"""
        for item in list(self._items):
            if item.kind == "text" or item.kind == "image" or not item.points:
                continue
            points = [(x * xfactor, y * yfactor) for x, y in item.points]
            item.set_points(points)
            if item.kind == "line":
                path = QtGui.QPainterPath()
                path.moveTo(points[0][0], points[0][1])
                for x, y in points[1:]:
                    path.lineTo(x, y)
                item.handle.setPath(path)
            elif item.kind == "polygon":
                item.handle.setPolygon(
                    QtGui.QPolygonF([QtCore.QPointF(x, y) for x, y in points])
                )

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
            for entry in list(self._items):
                try:
                    self.scene.removeItem(entry.handle)
                except Exception:
                    pass
            self._items.clear()
            self._texts.clear()
            for handle in self._bg_items:
                try:
                    self.scene.removeItem(handle)
                except Exception:
                    pass
            self._bg_items.clear()
            self.request_repaint()
            return
        if item is None:
            return
        try:
            self.scene.removeItem(item.handle)
        except Exception:
            pass
        self._items.discard(item)
        self._texts.discard(item)

    # -- 事件与定时器 ------------------------------------------------------

    def bind_events(self, pointer, key):
        self._pointer_cb = pointer
        self._key_cb = key
        self.view.setFocus()
        return [self.view]

    def unbind_events(self):
        self._pointer_cb = None
        self._key_cb = None

    def _emit_pointer(self, kind, x, y, button=1):
        cb = self._pointer_cb
        if cb is not None:
            cb(kind, float(x), float(y), int(button))

    def _emit_key(self, kind, key):
        cb = self._key_cb
        if cb is not None and key is not None:
            cb(kind, key)

    # -- 窗口与生命周期 ----------------------------------------------------

    def set_title(self, title):
        try:
            self.view.setWindowTitle(str(title))
        except Exception:
            pass

    def focus(self):
        try:
            self.view.setFocus()
            self.view.window().activateWindow()
        except Exception:
            pass

    def raise_window(self):
        try:
            self.view.window().raise_()
            self.view.window().activateWindow()
        except Exception:
            pass

    def move_window(self, x, y):
        try:
            self.view.window().move(int(x), int(y))
        except Exception:
            pass

    def mainloop(self):
        self.process_timers()
        self._present()
        if not self._owns_app:
            return
        try:
            self.app.exec()
        except Exception:
            pass

    def savefig(self, filename, **kwargs):
        """把当前视图截成图片保存（PNG/JPG，由扩展名决定）。"""
        self.flush()
        pixmap = self.view.grab()
        if not pixmap.save(str(filename)):
            raise BackendError("Qt 无法写入图片：%r" % (filename,))
        return str(filename)

    def destroy(self):
        if self._closed:
            return
        self.cancel_timers()
        try:
            self.view.close()
        except Exception:
            pass
        try:
            self.view.deleteLater()
        except Exception:
            pass
        try:
            self.scene.deleteLater()
        except Exception:
            pass
        self._closed = True
        self._screen = None
        self._items.clear()
        self._bg_items.clear()
        self._texts.clear()


__all__ = ["QtPainter", "QT_BINDING"]
