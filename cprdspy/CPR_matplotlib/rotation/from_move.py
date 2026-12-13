"""把 Move（海龟绘图）画出来的轨迹变成 :class:`Shape`。

为什么要桥接
------------
Move 的坐标本来就是**数学坐标**（y 向上），和 rotation 完全一致，差的只是
最后一步：Move 把轨迹画到画布上，rotation 需要一串点。

公开的 ``begin_poly()/get_poly()`` 能取到整条笔画，但实测**抬笔跳转也会被记成
一个顶点**——``penup(); goto(80, 80)`` 之后多边形里会多出 ``(80, 80)``，旋转
出来就是一条凭空多出的直线。所以这里用一个极薄的 ``Move`` 子类，在 ``_goto``
处按"落笔/抬笔"分段录点。

为什么不走过程式接口
--------------------
``fd()/lt()/done()`` 操作的是**全局默认海龟**，既不能只录一段，也不好把绘制
限制在局部；``Move(fig=fig, ax=ax)`` 可以指定坐标轴、可以子类化、不会阻塞。

用法
----
只写"一片花瓣怎么画"，花交给 rotation::

    def leaf(m):
        m.forward(120)
        m.left(90)
        m.circle(40, 120)

    petal = shape_from_move(leaf, closed=True)
    shape_flowers(petal, N=8, M=3)
"""

from __future__ import annotations

import numpy as np

from .shape import shape_petal

__all__ = ["move_strokes", "shape_from_move"]

_RECORDERS = {}
_DEFAULT = object()


def _recorder_class(move_class=None):
    """惰性构造 ``Move`` 子类（按实现类缓存）。

    rotation 不该在 import 时就把整个海龟模块拖进来，所以第一次用到才导入。
    ``move_class=None`` 用 :mod:`cprdspy.CPR_matplotlib.Move`（matplotlib 专用）；
    想用三后端的 :mod:`cprdspy.move` 就把它自己的 ``Move`` 传进来。
    """
    key = _DEFAULT if move_class is None else move_class
    cached = _RECORDERS.get(key)
    if cached is not None:
        return cached

    if move_class is None:
        from ..Move.move import Move
    else:
        Move = move_class

    class _RecordingMove(Move):
        """把每次落笔移动都记下来；抬笔则开新的一笔。"""

        def __init__(self, *args, **kwargs):
            self._strokes = []
            self._ready = False
            super().__init__(*args, **kwargs)
            self._strokes = [[tuple(self._position)]]
            self._ready = True

        def _goto(self, end):
            down = self.isdown()
            super()._goto(end)
            if self._ready and down:
                self._strokes[-1].append(tuple(self._position))

        def _newLine(self):
            super()._newLine()
            if self._ready:
                self._strokes.append([tuple(self._position)])

    _RECORDERS[key] = _RecordingMove
    return _RecordingMove


def move_strokes(draw, *, fig=None, ax=None, move_class=None):
    """执行一段海龟绘制，返回它画出的所有**笔画**。

    参数:
        draw: 回调 ``draw(m)``，里面用 ``m.forward`` / ``m.left`` /
            ``m.circle`` 等命令画图。
        fig, ax: 可选的画布；都不给时用一个临时画布，画完即销毁（只取几何，
            不在任何地方留痕）。
        move_class: 用哪一份 Move 实现。默认 ``None`` = ``CPR_matplotlib.Move``
            （matplotlib 专用）；传 ``cprdspy.move.Move`` 则走三后端那套。

    返回:
        list[numpy.ndarray]: 每笔一个 ``(k, 2)`` 数组，已丢掉不足两点的空笔。

    异常:
        ValueError: 回调里一次都没落笔（没画东西）。
    """
    import matplotlib.pyplot as plt

    own = fig is None and ax is None
    if own:
        fig, ax = plt.subplots()
    elif fig is None:
        fig = ax.figure

    cls = _recorder_class(move_class)
    m = cls(fig=fig, ax=ax)
    m.speed(0)
    draw(m)

    strokes = [np.asarray(s, dtype=float) for s in m._strokes if len(s) >= 2]
    if own:
        plt.close(fig)
    if not strokes:
        raise ValueError(
            "这段绘制一笔都没画出来：确认 draw 里调用过 forward/back/circle/goto 等移动命令，"
            "且没有一直处于抬笔状态"
        )
    return strokes


def shape_from_move(
    draw,
    *,
    n=900,
    stroke=None,
    closed=True,
    center="anchor",
    tip="auto",
    normalize=True,
    symmetrize=False,
    fig=None,
    ax=None,
    move_class=None,
):
    """用海龟命令画一条线，直接变成一片 :class:`Shape`（P1 的现成入口）。

    参数:
        draw: 回调 ``draw(m)``，用 ``m`` 的海龟命令画花瓣轮廓。
        n (int): 重采样点数。
        stroke (int | None): 用第几笔。``None``（默认）取**最长的一笔**——
            抬笔换地方画辅助线时不用数下标。
        closed (bool): ``True``（默认）把首尾连起来当多边形；``False`` 保留开口
            （旋转出来是风车）。海龟一笔画通常不回到起点，所以想要闭合花瓣就用
            默认值，或干脆 ``symmetrize=True`` 让它关于弦镜像。
        center, tip, normalize, symmetrize: 透传给 :func:`shape.shape_petal`。
        fig, ax: 可选的画布；不给则用临时画布，只取几何。
        move_class: 同 :func:`move_strokes`。

    返回:
        Shape: 规范化后的花瓣。
    """
    strokes = move_strokes(draw, fig=fig, ax=ax, move_class=move_class)
    pts = max(strokes, key=len) if stroke is None else strokes[int(stroke)]
    return shape_petal(
        pts,
        n=n,
        closed=closed,
        center=center,
        tip=tip,
        normalize=normalize,
        symmetrize=symmetrize,
    )
