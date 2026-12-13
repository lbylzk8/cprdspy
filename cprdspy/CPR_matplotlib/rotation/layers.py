"""P3：叠层成花（缩放 + 层间错位）。

第 ``j`` 层（``j = 0…M-1``）、第 ``i`` 片的花瓣点集是

    P[i, j] = s_j · R(θ0 + i·2π/N + j·δ) · (P + (offset, 0))

其中 ``s_j = ratio**j``（``geometry="geo"``）或 ``1 + (ratio−1)·j``
（``geometry="lin"``），``δ`` 是层间错位角（默认半步 ``π/N``）。

``offset`` 是一个旋转对称之外的**径向平移**，它把旧文里的三种挂载方式
统一成一个连续旋钮：``0`` 星形（花瓣跨过花心）、正值放射（中心留空）、
负值中心汇聚（内尖落在原点附近）。
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.colors import is_color_like

from .points import rotation_matrix
from .ratio import shape_reg_ratio
from .shape import as_shape

__all__ = ["layer_scales", "shape_flowers"]


def layer_scales(M=3, ratio=1.3, *, geometry="geo"):
    """第 ``j`` 层（``j = 0…M-1``）的缩放系数数组。

    ``geometry="geo"``：``s_j = ratio**j``（等比，外层间距越来越大，
    与 ``flowers`` / ``oval_flowers`` 一致）；
    ``geometry="lin"``：``s_j = 1 + (ratio−1)·j``（等差，环距均匀，
    层数多时视觉更"稳"）。
    """
    M = int(M)
    if M < 1:
        raise ValueError(f"M 必须是正整数，收到 M={M}")
    ratio = float(ratio)
    if ratio <= 0.0:
        raise ValueError(f"ratio 必须为正数，收到 ratio={ratio}")
    j = np.arange(M, dtype=float)
    if geometry == "geo":
        return ratio**j
    if geometry == "lin":
        return 1.0 + (ratio - 1.0) * j
    raise ValueError(f"geometry 只支持 'geo' / 'lin'，收到 {geometry!r}")


def shape_flowers(
    shape,
    N=6,
    M=3,
    *,
    ratio=None,
    twist=None,
    rotation=0.0,
    offset=0.0,
    overlap=0.0,
    geometry="geo",
    closed=True,
    use_degree=True,
    color="#0f0",
    alpha=1.0,
    fill=False,
    linewidth=1.0,
    center=(0.0, 0.0),
    ax=None,
    plot=True,
):
    """把任意图形叠成多层花。

    参数:
        shape: :class:`Shape` 或点集（自动包装，不做归一化）。
        N (int): 每层瓣数。
        M (int): 层数。
        ratio (float | None): 层间缩放比。``None``（默认）用
            :func:`ratio.shape_reg_ratio` 自动算"咬合"值——本层瓣尖正好
            落在上一层相邻花瓣的边界上。
        twist (float | None): 层间错位角（弧度），``None`` 取半步 ``π/N``。
            ``0`` 时层与层完全对齐（此时自动 ratio 退化为 1）。
        rotation (float): 整体起始角（度或弧度取决于 ``use_degree``）。
        offset (float): 每层沿花瓣轴的径向平移：``0`` 星形、正值放射、
            负值中心汇聚。参与缩放，所以层间形状保持相似。椭圆花瓣的对应
            关系见 :func:`ratio.shape_reg_ratio`（``0`` / ``a/x0`` / ``1``）。
        overlap (float): 只对自动 ratio 生效，``0`` 严格咬合；正值更密、
            负值留缝。
        geometry (str): ``"geo"`` 等比层距 / ``"lin"`` 等差层距。
        closed (bool): 只在 ``shape`` 是裸点集时生效。``False`` 表示按开放曲线画
            （不补弦，得到风车/扇面）。传 :class:`Shape` 时以 Shape 自己的
            ``closed`` 为准。
        use_degree (bool): ``rotation`` 是否为角度制，默认 ``True``。
        color: 颜色。可以是单个颜色，也可以是长度 ``M`` 的序列（逐层配色）
            或长度 ``M*N`` 的序列（逐片配色）。
        alpha (float): 透明度。
        fill (bool): ``True`` 用填充（``PolyCollection``），``False`` 用描边
            （``LineCollection``）。两者都是**一个** matplotlib 集合对象，
            所以 M×N 片花瓣只有一次 draw call。开放曲线填充时会沿首尾连线
            自动闭合成扇面。
        linewidth (float): 线宽。
        center (tuple): 整朵花的平移量。
        ax (matplotlib.axes.Axes | None): 目标坐标轴，``None`` 用当前坐标轴。
        plot (bool): 是否绘制；``False`` 时只算不画。

    返回:
        numpy.ndarray, shape ``(M, N, K, 2)``: ``out[j, i]`` 是第 ``j`` 层
        第 ``i`` 片的点集。即使 ``plot=False`` 也返回它，便于数值断言。

    说明:
        绘制时按缩放系数**从大到小**落笔（大层先画），小的叠在上面；
        M×N 片花瓣合成一个集合对象，只有一次 draw call。绘制会把坐标轴
        的纵横比设为 ``"equal"``——花必须等比例看，否则会被压扁。
    """
    sh = as_shape(shape, closed=closed)
    N = int(N)
    M = int(M)
    if N < 1 or M < 1:
        raise ValueError(f"N、M 必须为正整数，收到 N={N}, M={M}")

    delta = np.pi / N if twist is None else float(twist)
    if ratio is None:
        # 只有一层时不存在"层间咬合"，不必（也不该）去打射线
        if M == 1:
            ratio = 1.0
        else:
            ratio = shape_reg_ratio(sh, N, twist=delta, offset=offset, overlap=overlap)
    scales = layer_scales(M, ratio, geometry=geometry)

    theta0 = np.deg2rad(rotation) if use_degree else float(rotation)
    K = len(sh.pts)
    local = sh.pts + np.array([float(offset), 0.0], dtype=float)
    step = 2.0 * np.pi / N

    out = np.empty((M, N, K, 2), dtype=float)
    for j in range(M):
        s = scales[j]
        for i in range(N):
            theta = theta0 + i * step + j * delta
            out[j, i] = s * (local @ rotation_matrix(theta).T)

    if plot:
        _draw(out, scales, color, alpha, fill, linewidth, center, ax, sh.closed)
    return out


def _expand_colors(color, M, N):
    """把 color 规范成"每片一份"的列表；单色时返回 None（交给集合统一上色）。

    ``color`` 可以是任意 matplotlib 颜色，也可以是长度 ``M``（逐层配色）
    或 ``M*N``（逐片配色）的序列。
    """
    if is_color_like(color):
        return None
    seq = list(color)
    if len(seq) == M:
        return [c for c in seq for _ in range(N)]
    if len(seq) == M * N:
        return seq
    raise ValueError(
        f"color 只能是单个颜色、长度 M={M}（逐层）或长度 M*N={M * N}（逐片）的序列，"
        f"收到长度 {len(seq)}"
    )


def _draw(out, scales, color, alpha, fill, linewidth, center, ax, closed=True):
    """一次 add_collection 画完 M×N 片花瓣（大层先画）。

    ``closed=False`` 时不补"末点连回首点"的那一段——开放曲线旋转出来是风车，
    补上弦就成了一堆扇形。
    """
    if ax is None:
        ax = plt.gca()
    M, N, K, _ = out.shape
    polys = out.reshape(M * N, K, 2) + np.asarray(center, dtype=float).reshape(2)
    order = np.argsort(-np.asarray(scales, dtype=float), kind="stable")
    index = np.concatenate([np.arange(j * N, (j + 1) * N) for j in order])
    polys = polys[index]

    palette = _expand_colors(color, M, N)
    if palette is not None:
        palette = [palette[int(i)] for i in index]

    if fill:
        coll = PolyCollection(
            polys,
            facecolors=color if palette is None else palette,
            edgecolors=color if palette is None else palette,
            linewidths=linewidth,
            alpha=alpha,
        )
    else:
        paths = np.concatenate([polys, polys[:, :1]], axis=1) if closed else polys
        coll = LineCollection(
            paths,
            colors=color if palette is None else palette,
            linewidths=linewidth,
            alpha=alpha,
        )

    ax.add_collection(coll)
    ax.autoscale_view()
    ax.set_aspect("equal")
