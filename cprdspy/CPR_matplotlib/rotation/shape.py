"""``Shape``：任意图形的规范化容器（管线里的 P1）。

P1 只做一件事：把"任意图形"变成后续两步可以直接吃的**单位花瓣**——
闭合、逆时针、绕花心居中、尖端指向 +x、半径 1。

这样 P2（:mod:`orbit`）和 P3（:mod:`layers`）只需要"绕原点旋转"和
"绕原点缩放"，永远不出现 ``T(c)·R·T(−c)`` 这种隐式平移，也就不会出现
"明明绕原点转了、图形却整体跑偏"的错位。

规范化的顺序（每一步都会影响最终形态，顺序不能乱）::

    source ─► 采样 ─► 对称闭合 ─► 弧长重采样 ─► 定心 ─► 定轴 ─► 单位化 ─► 逆时针

其中"定心"是唯一有歧义的一步：对任意图形，"中心"可以是原坐标系原点
（``"anchor"``，默认）、包围盒中心（``"bbox"``）、面积质心（``"centroid"``），
或者用户显式给的一个点。**不做自动猜测**，因为三种选择画出来的花完全不同。
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .points import (
    as_points,
    centroid,
    close_points,
    resample_points,
    rotate_points,
    signed_area,
    translate_points,
    reflect_points,
    scale_points,
)

__all__ = [
    "Shape",
    "as_shape",
    "shape_petal",
    "shape_translate",
    "shape_rotate",
    "shape_reflect",
    "shape_scale",
]


@dataclass
class Shape:
    """一片"单位花瓣"：闭合、逆时针、绕原点居中的点集。

    Attributes
    ----------
    pts : numpy.ndarray, shape (K, 2)
        轮廓点，逆时针，**首尾不重复**（闭合由"最后一点连回第一点"隐含）。
    tip : numpy.ndarray, shape (2,)
        花瓣尖端坐标。``shape_petal(..., normalize=True)`` 之后恒为 ``(r_tip, 0)``。
    r_tip : float
        尖端到花心的距离。规整比值公式 ``ratio = R_tip / r_b(δ)`` 里的
        ``R_tip`` 就是它。
    closed : bool
        ``True`` 是多边形轮廓（末点连回首点）；``False`` 是开放曲线（不连线）。
        开放曲线旋转出来的是"风车/扇面"，图层渲染时不会自动补弦。
    """

    pts: np.ndarray = field(repr=False)
    tip: np.ndarray = field(repr=False)
    r_tip: float
    closed: bool = True

    def __post_init__(self):
        pts = as_points(self.pts)
        need = 3 if self.closed else 2
        if len(pts) < need:
            raise ValueError(
                f"{'闭合轮廓' if self.closed else '开放曲线'}至少需要 {need} 个点，"
                f"收到 {len(pts)} 个"
            )
        tip = as_points(self.tip).reshape(2)
        r_tip = float(np.linalg.norm(tip))
        if r_tip <= 0.0:
            raise ValueError("尖端落在花心（r_tip=0），图形退化")
        self.pts = pts
        self.tip = tip
        self.r_tip = r_tip

    def __len__(self):
        return len(self.pts)


def _ensure_ccw(pts, closed=True):
    """保证闭合轮廓逆时针：填充不自消、面积为正。

    开放曲线没有"方向"可言（反转会让起点与终点对调），原样返回。
    """
    if not closed:
        return pts
    return pts if signed_area(pts) >= 0 else pts[::-1].copy()


def _auto_tip(pts, closed):
    """自动挑尖端。

    闭合轮廓取"离花心最远的点"；开放曲线取**较远的那个端点**——曲线另一端
    才是花瓣的尖，沿曲线找全局最远点容易挑到半山腰的鼓包。
    """
    if closed:
        return pts[int(np.argmax(np.linalg.norm(pts, axis=1)))].copy()
    r = np.linalg.norm(pts, axis=1)
    return (pts[-1] if r[-1] >= r[0] else pts[0]).copy()


def _symmetrize(pts):
    """把一条开放曲线关于"首尾连线"镜像成闭合花瓣。

    这是"任意图形"能好看的关键：一条摆线、一段贝塞尔、一条螺线本身是
    开放曲线，直接绕原点复制会是一团乱线；关于弦镜像之后才是一片对称花瓣。

    设弦所在直线过 ``p0``、方向 ``u``，则点 ``p`` 的镜像为
    ``p0 + 2·proj_u(p−p0) − (p−p0)``（投影翻到另一侧），首尾点天然不动。
    """
    p = as_points(pts)
    if len(p) >= 2 and np.allclose(p[0], p[-1], atol=1e-12, rtol=0.0):
        raise ValueError("曲线首尾重合（已经闭合），symmetrize 没有意义")
    d = p[-1] - p[0]
    length = float(np.hypot(d[0], d[1]))
    if length < 1e-12:
        raise ValueError("首尾重合，无法确定对称轴")
    u = d / length
    v = p - p[0]
    proj = np.outer(v @ u, u)
    mirrored = p[0] + proj - (v - proj)
    # 去掉镜像的起点（与 p[-1] 重合），把 p0 留作闭合点交给 close_points 去重
    return np.vstack([p, mirrored[-2::-1]])


def shape_petal(
    source,
    *,
    n=1000,
    t_range=(0.0, 2.0 * np.pi),
    center="anchor",
    tip="auto",
    normalize=True,
    symmetrize=False,
    closed=True,
):
    """把任意图形规范成一片 :class:`Shape`（管线里的 P1）。

    参数:
        source:
            四种输入之一：参数曲线 ``f(t) -> (x, y)``（返回 ``(K,2)`` 或复数）、
            ``(K, 2)`` / ``(K,)`` 复数点集、``[(x, y), ...]``、或者一个已有的
            :class:`Shape`（原样返回，函数幂等）。
        n (int): 最终轮廓点数，默认 1000（按弧长等距重采样）。
        t_range (tuple): ``source`` 是可调用对象时的参数区间，默认 ``[0, 2π]``。
        center (str | tuple):
            定心方式。``"anchor"``（默认）不平移，即认为图形已经在"花心为原点"
            的坐标系里；``"bbox"`` 移到包围盒中心；``"centroid"`` 移到面积质心；
            也可以直接给 ``(x, y)``。
        tip (str | tuple): ``"auto"`` 取离花心最远的点作尖端；也可以显式指定一个点。
        normalize (bool): 是否缩放到 ``r_tip = 1``。归一化是**尺度无关**的，
            规整比值不受影响，但层与层、不同花瓣之间才可比。
        symmetrize (bool): 是否先把开放曲线关于首尾连线镜像成闭合花瓣。
        closed (bool): ``True`` 把输入当成闭合轮廓（末点连回首点）；``False`` 保留
            开放曲线，旋转出来是风车/扇面而不是花瓣。与 ``symmetrize=True`` 互斥。

    返回:
        Shape: 规范化后的花瓣（或开放曲线）。

    说明:
        规范化后的保证是：``|tip| = r_tip``、尖端方向被转到 +x
        （``normalize=True`` 时 ``tip == (1, 0)``）；``closed=True`` 时另外保证
        闭合与逆时针。开放曲线的 ``tip="auto"`` 取**较远的端点**。
    """
    if isinstance(source, Shape):
        return source

    if callable(source):
        m = max(int(n), 2001)
        t = np.linspace(float(t_range[0]), float(t_range[1]), m)
        pts = as_points(source(t))
    else:
        pts = as_points(source)

    if symmetrize:
        if not closed:
            raise ValueError(
                "symmetrize 的作用就是把曲线闭合，与 closed=False 冲突；"
                "想要闭合花瓣就删掉 closed=False，想要开放曲线就删掉 symmetrize"
            )
        pts = _symmetrize(pts)

    pts = close_points(pts, closed=closed)
    pts = resample_points(pts, int(n), closed=closed)

    # ---- 定心 ----
    if isinstance(center, str):
        key = center.lower()
        if key in ("anchor", "none", "origin"):
            shift = np.zeros(2)
        elif key in ("bbox", "box"):
            shift = 0.5 * (pts.min(axis=0) + pts.max(axis=0))
        elif key in ("centroid", "center-of-mass"):
            shift = centroid(pts)
        else:
            raise ValueError(
                f"center 只支持 'anchor' / 'bbox' / 'centroid' 或 (x, y)，收到 {center!r}"
            )
    else:
        shift = np.asarray(center, dtype=float).reshape(2)
    pts = pts - shift

    # ---- 定轴：把尖端转到 +x ----
    if isinstance(tip, str):
        if tip.lower() != "auto":
            raise ValueError(f"tip 只支持 'auto' 或 (x, y)，收到 {tip!r}")
        tip_pt = _auto_tip(pts, closed)
    else:
        tip_pt = as_points(tip).reshape(2) - shift
    angle = float(np.arctan2(tip_pt[1], tip_pt[0]))
    pts = rotate_points(pts, -angle)
    r_tip = float(np.hypot(*tip_pt))
    if r_tip < 1e-12:
        raise ValueError("尖端落在花心（r_tip≈0），请检查 center / tip 的设置")

    # ---- 单位化 ----
    if normalize:
        pts = pts / r_tip
        r_tip = 1.0

    return Shape(
        pts=_ensure_ccw(pts, closed), tip=np.array([r_tip, 0.0]), r_tip=r_tip, closed=closed
    )


def as_shape(obj, n=None, closed=True):
    """把点集包装成 :class:`Shape`，**不做**定心/定轴/归一化。

    只补三件必须的事：闭合去重、逆时针、（可选）弧长重采样。用于把任意
    点集直接喂给 :func:`orbit.shape_orbit` / :func:`layers.shape_flowers`。

    ``closed=False`` 时保留为首尾不连的开放曲线（旋转出来是风车/扇面）。
    """
    if isinstance(obj, Shape):
        return obj
    p = close_points(as_points(obj), closed=closed)
    if n is not None:
        p = resample_points(p, int(n), closed=closed)
    p = _ensure_ccw(p, closed)
    tip = _auto_tip(p, closed)
    return Shape(pts=p, tip=tip, r_tip=float(np.linalg.norm(tip)), closed=closed)


# --------------------------------------------------------------------------
# 四个"方便工具"：Shape 进、Shape 出；点集进、点集出。
# --------------------------------------------------------------------------


def _map_shape(sh, fn):
    """对 Shape 的轮廓与尖端施加同一个变换，并重建 Shape。

    镜像 / 负缩放会翻转闭合轮廓的走向，这里统一翻回逆时针；开放曲线没有
    方向语义，原样返回（否则 `shape_reflect` 会把起点和终点对调）。
    """
    pts = as_points(fn(sh.pts))
    tip = as_points(fn(sh.tip.reshape(1, 2))).reshape(2)
    return Shape(
        pts=_ensure_ccw(pts, sh.closed),
        tip=tip,
        r_tip=float(np.linalg.norm(tip)),
        closed=sh.closed,
    )


def shape_translate(obj, dx=0.0, dy=0.0):
    """平移。``obj`` 是 :class:`Shape` 就返回 Shape，是点集就返回点集。"""
    fn = lambda p: translate_points(p, dx, dy)  # noqa: E731
    return _map_shape(obj, fn) if isinstance(obj, Shape) else fn(obj)


def shape_rotate(obj, angle, *, center=(0.0, 0.0), use_degree=True):
    """旋转（逆时针为正，默认绕原点、默认角度制）。类型同 :func:`shape_translate`。"""
    fn = lambda p: rotate_points(p, angle, center=center, use_degree=use_degree)  # noqa: E731
    return _map_shape(obj, fn) if isinstance(obj, Shape) else fn(obj)


def shape_reflect(obj, axis="x", *, center=(0.0, 0.0), use_degree=True):
    """对称（关于 ``axis`` 镜像，``axis`` 为角度时默认角度制）。类型同 :func:`shape_translate`。"""
    fn = lambda p: reflect_points(p, axis, center=center, use_degree=use_degree)  # noqa: E731
    return _map_shape(obj, fn) if isinstance(obj, Shape) else fn(obj)


def shape_scale(obj, sx=1.0, sy=None, *, center=(0.0, 0.0)):
    """拉伸（``sy`` 省略即等比缩放）。类型同 :func:`shape_translate`。"""
    fn = lambda p: scale_points(p, sx, sy, center=center)  # noqa: E731
    return _map_shape(obj, fn) if isinstance(obj, Shape) else fn(obj)
