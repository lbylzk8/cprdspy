"""move —— 可选后端的"海龟绘图"（move graphics）动画包。

由 ``turtle.py``（Tkinter 版）改写而来：画布层与海龟逻辑解耦，
同一套 API 可以跑在三种画布上：

``"matplotlib"``
    默认。静态 / notebook 友好，可与其他 matplotlib 图形组合，
    也能把已有的 ``Figure`` / ``Axes`` 交给 ``Move(fig=..., ax=...)``。
``"qt"``
    PySide6（或 PyQt6）的 ``QGraphicsView``：脏区重绘、抗锯齿、
    HiDPI、原生键鼠事件与定时器，适合桌面实时动画。
``"web"``
    自包含的 HTML5 Canvas 运行时，由本地 HTTP + SSE 驱动；
    浏览器里 60fps，支持交互与 ``save_html()`` 独立导出。

推荐用法::

    from cprdspy.move import Move, done

    m = Move(backend="qt")          # 或 "matplotlib" / "web"
    m.speed(0)
    for _ in range(36):
        m.forward(120)
        m.left(170)
    done()

过程式接口与 turtle 同名::

    from cprdspy.move import *
    use_backend("web")
    fd(100); lt(90); fd(100); done()

后端也可以先用 :func:`use_backend` 全局切换，或设置环境变量
``CPRDSPY_MOVE_BACKEND``。

主要导出:

    - Move / RawMove / Pen / RawPen     Move 对象（等价 turtle 的 Turtle 系列）
    - MoveScreen / MoveScreenBase       屏幕对象（等价 TurtleScreen）
    - MoveCanvas                        画布包装（matplotlib figure + axes）
    - Vec2D / Shape / Tbuffer           基础数据结构
    - TurtleGraphicsError / BackendError
    - 过程式函数：forward/fd、back/bk、left/lt、right/rt、goto/setpos、
      circle、penup/pu、pendown/pd、pensize/width、pencolor、fillcolor、
      begin_fill/end_fill、dot、stamp、write、undo、speed、shape、
      tracer、delay、bgcolor、done/mainloop ...（与 turtle 同名）
    - use_backend / current_backend / available_backends  后端选择
    - save_html                          web 后端导出独立 HTML
"""

from .backends import (  # noqa: F401
    BackendError,
    BasePainter,
    available_backends,
    backend_name,
    get_default_backend,
    qt_available,
    qt_unavailable_reason,
    set_default_backend,
    web_available,
)
from .move import (  # noqa: F401
    Move,
    MoveCanvas,
    MoveScreen,
    MoveScreenBase,
    RawMove,
    RawPen,
    Pen,
    Shape,
    Tbuffer,
    Terminator,
    TNavigator,
    TPen,
    TurtleGraphicsError,
    Vec2D,
    current_backend,
    get_axes,
    get_figure,
    get_screen,
    reset_screen,
    save_html,
    savefig,
    use_backend,
)
from .move import *  # noqa: F401,F403  过程式接口与 turtle 同名
from .move import __all__ as _move_all

__all__ = sorted(
    set(_move_all)
    | {
        "BackendError",
        "BasePainter",
        "Move",
        "MoveCanvas",
        "MoveScreen",
        "MoveScreenBase",
        "RawMove",
        "RawPen",
        "Pen",
        "Shape",
        "Tbuffer",
        "Terminator",
        "TNavigator",
        "TPen",
        "TurtleGraphicsError",
        "Vec2D",
        "available_backends",
        "backend_name",
        "current_backend",
        "get_axes",
        "get_default_backend",
        "get_figure",
        "get_screen",
        "qt_available",
        "qt_unavailable_reason",
        "reset_screen",
        "save_html",
        "savefig",
        "set_default_backend",
        "use_backend",
        "web_available",
    }
)
