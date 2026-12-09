"""Canvas backends for :mod:`cprdspy.move`.

Three backends are shipped:

``matplotlib``
    Static/notebook friendly.  Can reuse an existing ``Figure``/``Axes``.
``qt``
    Interactive desktop canvas built on ``QGraphicsView`` (PySide6/PyQt6).
``web``
    自包含的 HTML5 Canvas 运行时，由本地 HTTP + SSE 服务驱动；支持导出
    独立 HTML 与浏览器内交互。

Use :func:`create_painter` to instantiate one, or pass ``backend="qt"`` /
``backend="web"`` to ``MoveScreen`` / ``Move``.
"""

from __future__ import annotations

import importlib.util
import os

from .base import (
    BackendError,
    BasePainter,
    CanvasItem,
    as_color,
    color_to_rgb,
    image_to_data_url,
    is_color_string,
    load_image_array,
    norm_color,
    to_hex,
)

_ALIASES = {
    "mpl": "matplotlib",
    "matplotlib": "matplotlib",
    "agg": "matplotlib",
    "qt": "qt",
    "pyside": "qt",
    "pyside6": "qt",
    "pyqt": "qt",
    "pyqt6": "qt",
    "qta": "qt",
    "qtagg": "qt",
    "web": "web",
    "js": "web",
    "browser": "web",
    "html": "web",
    "canvas": "web",
}

_SUPPORTED = ("matplotlib", "qt", "web")

#: Default backend used when none is requested.  Can be overridden with the
#: ``CPRDSPY_MOVE_BACKEND`` environment variable or :func:`set_default_backend`.
_default_backend = os.environ.get("CPRDSPY_MOVE_BACKEND", "matplotlib")


def backend_name(name=None):
    """Normalise a backend name/alias; ``None`` means the current default."""
    if name is None:
        name = _default_backend
    key = str(name).strip().lower()
    if key == "auto":
        return "qt" if qt_available() else "matplotlib"
    resolved = _ALIASES.get(key)
    if resolved is None:
        raise BackendError(
            "未知的 move 后端 %r；可选：%s" % (name, ", ".join(_SUPPORTED))
        )
    return resolved


def get_default_backend():
    return backend_name(_default_backend)


def set_default_backend(name):
    """Set the module-wide default backend (``matplotlib``/``qt``/``web``)."""
    global _default_backend
    _default_backend = backend_name(name)
    return _default_backend


def _module_available(name):
    return importlib.util.find_spec(name) is not None


_qt_state = None  # None=尚未探测；True/False=已探测
_qt_probe_error = None


def qt_available():
    """PySide6/PyQt6 是否真正可用。

    除了检查模块是否安装，还会真实导入一次 ``cprdspy.move.backends.qt``：
    某些环境里包虽然装着，但 Qt 的 DLL（如 vcruntime）版本不匹配，
    导入会以 ``DLL load failed`` 失败，这种情况同样视为不可用。
    结果会缓存，安装/修复后需重启解释器。
    """
    global _qt_state, _qt_probe_error
    if _qt_state is None:
        if not (_module_available("PySide6") or _module_available("PyQt6")):
            _qt_state, _qt_probe_error = False, None
        else:
            try:
                from .qt import QtPainter  # noqa: F401
            except Exception as exc:  # BackendError / ImportError(DLL)
                _qt_state, _qt_probe_error = False, exc
            else:
                _qt_state, _qt_probe_error = True, None
    return _qt_state


def qt_unavailable_reason():
    """Qt 不可用的底层原因（异常对象，未安装时为 ``None``）。"""
    qt_available()
    return _qt_probe_error


def web_available():
    return True


def available_backends():
    """Return ``{name: bool}`` describing the usable backends."""
    return {
        "matplotlib": _module_available("matplotlib"),
        "qt": qt_available(),
        "web": web_available(),
    }


def create_painter(backend=None, fig=None, ax=None, canvwidth=640, canvheight=480, **options):
    """Create a painter for *backend*.

    ``fig``/``ax`` imply the matplotlib backend (the only one that can draw
    into an existing matplotlib figure).
    """
    if fig is not None or ax is not None:
        backend = "matplotlib"
    name = backend_name(backend)

    if name == "matplotlib":
        from .matplotlib import MatplotlibPainter

        return MatplotlibPainter(
            fig=fig,
            ax=ax,
            canvwidth=canvwidth,
            canvheight=canvheight,
            **options,
        )

    if name == "qt":
        if not qt_available():
            reason = qt_unavailable_reason()
            detail = ("\n底层错误：%s" % (reason,)) if reason is not None else ""
            raise BackendError(
                "Qt 后端不可用：需要 PySide6（或 PyQt6），pip install cprdspy[qt]。%s\n"
                "也可以改用 backend='matplotlib' 或 backend='web'。" % detail
            )
        from .qt import QtPainter

        return QtPainter(
            canvwidth=canvwidth,
            canvheight=canvheight,
            **options,
        )

    if name == "web":
        from .web import WebPainter

        return WebPainter(
            canvwidth=canvwidth,
            canvheight=canvheight,
            **options,
        )

    raise BackendError("未实现的后端：%r" % (backend,))


__all__ = [
    "BackendError",
    "BasePainter",
    "CanvasItem",
    "as_color",
    "available_backends",
    "backend_name",
    "color_to_rgb",
    "create_painter",
    "get_default_backend",
    "image_to_data_url",
    "is_color_string",
    "load_image_array",
    "norm_color",
    "qt_available",
    "qt_unavailable_reason",
    "set_default_backend",
    "to_hex",
    "web_available",
]
