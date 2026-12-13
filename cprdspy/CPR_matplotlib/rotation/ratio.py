"""P3 的配套：边界半径 ``r_b`` 与"咬合"的规整层间比值。

为什么不解方程
--------------
``docs/flower-petal-mathematics.md`` §5.4 里，星形/放射/中心三种模式的规整
比值各是一个二次方程的根——它们依赖"花瓣是椭圆透镜"这个闭式。换一种花瓣
（超椭圆、摆线拱、渐开线齿、用户自己的任意曲线）就得重推一遍。

这里换一个只依赖**边界点集**的等价提法。设单位花瓣尖端在 ``T``（``|T|=R_tip``），
上一层是本层放大 ``s`` 倍、多转 ``δ`` 后的同一片花瓣。要求本层瓣尖恰好落在
上一层边界上：

    T ∈ s·R(δ)·∂P   ⇔   R(−δ)·T / s ∈ ∂P

右边那个点方向固定是 ``θ_tip − δ``、长度是 ``R_tip/s``，所以只要量出边界在
该方向上离花心多远 ``r_b``，立刻有

    ratio = s = R_tip / r_b(θ_tip − δ)

于是"解方程"变成"打一条射线"：对任意轮廓都成立，`p=q=2` 时与旧的
``oval_reg_ratio`` 逐位一致（误差只来自点集离散化）。
"""

from __future__ import annotations

import numpy as np

from .points import as_points
from .shape import as_shape

__all__ = ["boundary_radius", "shape_reg_ratio"]


def boundary_radius(pts, angle, *, closed=True, atol=1e-12):
    """从原点沿方向 ``angle`` 打一条射线，返回它离开轮廓时最远的半径。

    参数:
        pts: 轮廓点集 ``(K, 2)``。
        angle (float): 射线方向（弧度）。
        closed (bool): ``True`` 时把末点与首点之间也算作一条边（多边形）；
            ``False`` 时只算相邻点之间的线段（开放曲线）。
        atol (float): 数值零。

    返回:
        float | None: 最远的交点半径；射线打不到轮廓时返回 ``None``。

    说明:
        取**最远**的交点（"远侧穿出点"）而不是最近的那一个，是为了同时覆盖
        两种挂载方式：花瓣跨过花心时（星形）射线只穿出一次，最近=最远；
        花瓣整体在外侧时（放射）射线先入后出，取远侧正好是旧文里的"大根"。
        实现用射线-线段求交，因此不要求轮廓关于原点"星形"（凹瓣、C 形都行）。
    """
    p = as_points(pts)
    if len(p) < (3 if closed else 2):
        raise ValueError(f"轮廓至少需要 {3 if closed else 2} 个点，收到 {len(p)} 个")

    d = np.array([np.cos(angle), np.sin(angle)], dtype=float)
    if closed:
        a = p
        e = np.roll(p, -1, axis=0) - p
    else:
        a = p[:-1]
        e = np.diff(p, axis=0)

    # a + t·e = r·d  (r > 0)  ⇒  t = −cross(a, d) / cross(e, d)
    den = e[:, 0] * d[1] - e[:, 1] * d[0]
    num = -(a[:, 0] * d[1] - a[:, 1] * d[0])
    ok = np.abs(den) > atol
    if not np.any(ok):
        return None

    t = np.zeros(len(a), dtype=float)
    t[ok] = num[ok] / den[ok]
    hit = ok & (t >= -1e-9) & (t <= 1.0 + 1e-9)
    if not np.any(hit):
        return None

    q = a[hit] + t[hit, None] * e[hit]
    r = q @ d
    r = r[r > atol]
    if r.size == 0:
        return None
    return float(np.max(r))


def shape_reg_ratio(shape, N=6, *, twist=None, offset=0.0, overlap=0.0):
    """自动算出"咬合"的层间缩放比（本层瓣尖落在上一层边界上）。

    参数:
        shape: :class:`Shape` 或点集。
        N (int): 每层瓣数，``>= 2``。层间错位角默认 ``δ = π/N``（半步错位）。
        twist (float | None): 自定义层间错位角（弧度）；``None`` 取 ``π/N``。
        offset (float): 每层沿花瓣轴的径向平移（单位花瓣尺度）。``0`` 表示
            花瓣跨过花心（星形）；正值把花瓣往外推（放射，中心留空）；
            负值往里拉（中心汇聚）。
        overlap (float): ``0`` 是严格咬合；正值让层与层压得更深（更密），
            负值留缝。实现为 ``ratio × (1 − overlap)``。

    返回:
        float: 层间缩放比 ``ratio``。第 ``j`` 层整体缩放 ``ratio**(j-1)``。

    与旧函数的对应：``offset`` 一个旋钮覆盖旧的三种挂载方式（以椭圆花瓣
    ``a, b, d`` 为例，归一化后 ``x0 = a·sinβ``）::

        offset = 0        ≈ oval_reg_ratio(..., rot_by_center=True)   星形
        offset = a/x0     ≈ oval_reg_ratio(..., rot_by_center=False)  放射
        offset = 1        ≈ oval_reg_ratio_c(...)                    中心汇聚

    异常:
        ValueError: 射线打不到花瓣（``twist`` 太大 / ``N`` 太小 / ``offset``
        不合适），此时"咬合"在几何上不存在。
    """
    sh = as_shape(shape)
    N = int(N)
    if N < 2:
        raise ValueError(f"N 至少为 2，否则层间错位角 δ=π/N 不构成咬合，收到 N={N}")
    delta = np.pi / N if twist is None else float(twist)
    if delta <= 0.0:
        raise ValueError(f"twist（层间错位角）必须为正，收到 {delta}")

    off = np.array([float(offset), 0.0])
    local = sh.pts + off
    tip = sh.tip + off
    r_tip = float(np.linalg.norm(tip))
    if r_tip < 1e-12:
        raise ValueError("尖端落在花心（r_tip≈0），无法定义层间比值")
    tip_angle = float(np.arctan2(tip[1], tip[0]))

    r_b = boundary_radius(local, tip_angle - delta, closed=sh.closed)
    if r_b is None or r_b < 1e-12:
        raise ValueError(
            f"层间错位角 δ={delta:.4f} 的射线打不到花瓣（offset={offset}）："
            "减小 twist、增大 N，或调整 offset（改用中心汇聚/星形挂载）"
        )
    return float((1.0 - overlap) * r_tip / r_b)
