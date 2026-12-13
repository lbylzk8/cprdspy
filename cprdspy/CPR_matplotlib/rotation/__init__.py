"""rotation — 任意图形的变换、旋转与叠层成花。

这个包把"画一朵花"拆成三段互不耦合的纯变换，只有最后一步碰 matplotlib：

    P1  shape_petal      任意图形 → Shape（闭合、逆时针、定心、定轴、单位化）
    P2  shape_orbit      一片花瓣 → 绕原点均布的 N 片
    P3  shape_flowers    N 片 × M 层的整花（层间缩放 + 错位）

海龟绘图（``cprdspy.CPR_matplotlib.Move``）画出的轨迹也能直接接进来：
:func:`shape_from_move` 用 turtle 命令画轮廓，返回同一套 ``Shape``。

外加四个"方便工具"，可以作用在 :class:`Shape` 上，也可以直接作用在
``(K, 2)`` 点集上（点集进、点集出，不画图）：::

    shape_translate(sh, dx, dy)          平移
    shape_rotate(sh, angle)              旋转（逆时针为正，默认绕原点）
    shape_reflect(sh, "x" / "y" / 角度)  对称（关于直线镜像）
    shape_scale(sh, sx, sy)              拉伸（sy 省略即等比缩放）

底层还有 :func:`rotate_points` / :func:`reflect_points` / :func:`scale_points` /
:func:`translate_points` / :func:`apply_matrix`，它们只吃 ``(K, 2)`` 数组，
并且都支持任意 ``center``（默认原点）。

快速开始::

    import numpy as np
    import matplotlib.pyplot as plt
    from cprdspy.CPR_matplotlib.rotation import shape_petal, shape_flowers

    # 一条任意开放曲线（半叶），对称后成为花瓣
    petal = shape_petal(lambda t: np.stack([t, 0.45 * np.sin(1.6 * t)], -1),
                        t_range=(0.0, np.pi), symmetrize=True, center="bbox")

    shape_flowers(petal, N=8, M=3)          # ratio 自动取"咬合"值
    plt.gca().set_aspect("equal")
    plt.show()

数学见 ``docs/flower-petal-mathematics.md``（椭圆族的闭式）与
``docs/flower-generalization-map.md``（推广骨架 P1/P2/P3）。
"""

from .from_move import move_strokes, shape_from_move
from .layers import layer_scales, shape_flowers
from .orbit import shape_orbit
from .points import (
    apply_matrix,
    as_points,
    centroid,
    close_points,
    reflect_points,
    resample_points,
    rotate_points,
    rotation_matrix,
    scale_points,
    signed_area,
    translate_points,
)
from .ratio import boundary_radius, shape_reg_ratio
from .shape import (
    Shape,
    as_shape,
    shape_petal,
    shape_reflect,
    shape_rotate,
    shape_scale,
    shape_translate,
)

__all__ = [
    # P1 —— 任意图形 → Shape
    "Shape",
    "shape_petal",
    "as_shape",
    # 变换工具（Shape 或点集）
    "shape_translate",
    "shape_rotate",
    "shape_reflect",
    "shape_scale",
    # P2 / P3
    "shape_orbit",
    "shape_flowers",
    "shape_reg_ratio",
    "layer_scales",
    # 与海龟绘图（Move）互通
    "shape_from_move",
    "move_strokes",
    # 底层点集工具
    "as_points",
    "rotation_matrix",
    "translate_points",
    "rotate_points",
    "reflect_points",
    "scale_points",
    "apply_matrix",
    "signed_area",
    "centroid",
    "close_points",
    "resample_points",
    "boundary_radius",
]
