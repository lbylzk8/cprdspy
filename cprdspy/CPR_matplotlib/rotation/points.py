"""点集几何变换：平移、旋转、对称（镜像）、拉伸（缩放）。

这一层只对 ``(K, 2)`` 的点集做仿射运算：不画图、不认识 ``Shape``、
也不做定心或归一化——那些语义在 :mod:`cprdspy.CPR_matplotlib.rotation.shape` 里。

约定
----
* 点集按行存 ``(x, y)``，行序即轮廓走向；
* 旋转**逆时针为正**；内部统一弧度，对外用 ``use_degree`` 开关；
* 所有函数返回新数组，不原地修改入参。

平面仿射的统一写法是 ``p ↦ p @ M.T + o``：四个工具只是 ``M``、``o`` 的
不同特例，``apply_matrix`` 是它们的公共出口。
"""

from __future__ import annotations

import numpy as np

__all__ = [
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
]


def as_points(obj):
    """把各种"点集"写法统一成 ``(K, 2)`` 的 float 数组。

    接受 ``(K, 2)`` 数组、``(K,)`` 复数数组、``[(x, y), ...]``、
    ``[x1+y1j, x2+y2j]``，以及单个 ``(x, y)``（返回 ``(1, 2)``）。

    参数:
        obj: 待转换的点集。

    返回:
        numpy.ndarray: 形状 ``(K, 2)`` 的 float 数组。
    """
    arr = np.asarray(obj)
    if np.iscomplexobj(arr):
        arr = np.stack([arr.real, arr.imag], axis=-1)
    arr = np.asarray(arr, dtype=float)
    if arr.ndim == 1:
        if arr.size != 2:
            raise ValueError(
                f"单个点必须是 (x, y) 或复数标量，收到 length={arr.size}"
            )
        arr = arr.reshape(1, 2)
    if arr.ndim != 2 or arr.shape[1] != 2 or arr.shape[0] < 1:
        raise ValueError(f"点集必须是 (K, 2) 形状，收到 {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError("点集里含 NaN 或 inf")
    return arr


def rotation_matrix(angle):
    r"""逆时针旋转矩阵 ``R(θ) = [[cosθ, −sinθ], [sinθ, cosθ]]``（弧度）。"""
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s], [s, c]], dtype=float)


def translate_points(pts, dx=0.0, dy=0.0):
    """平移：``(x, y) ↦ (x + dx, y + dy)``。"""
    return as_points(pts) + np.array([float(dx), float(dy)])


def rotate_points(pts, angle, *, center=(0.0, 0.0), use_degree=False):
    """绕 ``center`` 逆时针旋转 ``angle``。

    默认 ``center=(0, 0)``，即绕原点旋转——:class:`Shape` 已经保证花心在原点，
    所以 P2/P3 只需要这一条。

    参数:
        pts: 点集。
        angle (float): 旋转角，逆时针为正。
        center (tuple): 旋转中心，默认原点。
        use_degree (bool): ``angle`` 是否为角度制，默认 ``False``（弧度）。

    返回:
        numpy.ndarray: 旋转后的 ``(K, 2)`` 点集。
    """
    theta = np.deg2rad(angle) if use_degree else float(angle)
    p = as_points(pts)
    c = np.asarray(center, dtype=float).reshape(2)
    return (p - c) @ rotation_matrix(theta).T + c


def reflect_points(pts, axis="x", *, center=(0.0, 0.0), use_degree=False):
    """关于一条过 ``center`` 的直线做镜像（"对称"）。

    参数:
        pts: 点集。
        axis (str | float):
            ``"x"`` 关于水平轴镜像（``y ↦ −y``）；
            ``"y"`` 关于竖直轴镜像（``x ↦ −x``）；
            ``"origin"`` 中心对称（``p ↦ −p``，等价于 180° 旋转）；
            也可以给一个角度，表示关于方向为该角度、过 ``center`` 的直线镜像。
        center (tuple): 直线上的一点，默认原点。
        use_degree (bool): ``axis`` 为角度时是否角度制。

    返回:
        numpy.ndarray: 镜像后的 ``(K, 2)`` 点集（走向会翻转，这是镜面的固有性质）。
    """
    if isinstance(axis, str):
        key = axis.lower()
        if key in ("x", "x-axis", "x轴", "horizontal"):
            m = np.array([[1.0, 0.0], [0.0, -1.0]])
        elif key in ("y", "y-axis", "y轴", "vertical"):
            m = np.array([[-1.0, 0.0], [0.0, 1.0]])
        elif key in ("origin", "o", "point", "中心"):
            m = -np.eye(2)
        else:
            raise ValueError(
                f"axis 只支持 'x' / 'y' / 'origin' 或一个角度，收到 {axis!r}"
            )
    else:
        a = np.deg2rad(axis) if use_degree else float(axis)
        c2, s2 = np.cos(2 * a), np.sin(2 * a)
        # 关于过原点、方向角 a 的直线镜像
        m = np.array([[c2, s2], [s2, -c2]], dtype=float)
    p = as_points(pts)
    c = np.asarray(center, dtype=float).reshape(2)
    return (p - c) @ m.T + c


def scale_points(pts, sx=1.0, sy=None, *, center=(0.0, 0.0)):
    """以 ``center`` 为不动点缩放（"拉伸"）。

    ``sy`` 省略时等于 ``sx``（等比缩放）；``sx ≠ sy`` 就是各向异性拉伸。
    负的缩放系数等价于"缩放 + 关于对应轴的镜像"。

    参数:
        pts: 点集。
        sx (float): x 方向缩放系数。
        sy (float | None): y 方向缩放系数，``None`` 表示与 ``sx`` 相同。
        center (tuple): 不动点，默认原点。

    返回:
        numpy.ndarray: 缩放后的 ``(K, 2)`` 点集。
    """
    sy = sx if sy is None else sy
    p = as_points(pts)
    c = np.asarray(center, dtype=float).reshape(2)
    return (p - c) * np.array([float(sx), float(sy)]) + c


def apply_matrix(pts, matrix, *, offset=(0.0, 0.0)):
    """通用仿射：``p ↦ p @ M.T + offset``。

    四个工具（平移/旋转/镜像/缩放）都能写成它的特例，需要把多个变换
    复合（例如"先拉伸再旋转"）时直接传组合后的 2×2 矩阵。
    """
    p = as_points(pts)
    m = np.asarray(matrix, dtype=float)
    if m.shape != (2, 2):
        raise ValueError(f"matrix 必须是 2×2，收到 {m.shape}")
    o = np.asarray(offset, dtype=float).reshape(2)
    return p @ m.T + o


def signed_area(pts):
    """多边形有符号面积（鞋带公式）。

    逆时针为正、顺时针为负——:class:`Shape` 用它来保证轮廓方向一致，
    否则填充会自消、面积断言也会不稳。
    """
    p = as_points(pts)
    if len(p) < 3:
        return 0.0
    x, y = p[:, 0], p[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    return float(0.5 * np.sum(x * y1 - x1 * y))


def centroid(pts):
    """多边形面积质心；退化（面积≈0）时退回顶点平均。"""
    p = as_points(pts)
    if len(p) < 3:
        return p.mean(axis=0)
    x, y = p[:, 0], p[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    a = 0.5 * cross.sum()
    if abs(a) < 1e-15:
        return p.mean(axis=0)
    return np.array(
        [np.sum((x + x1) * cross), np.sum((y + y1) * cross)], dtype=float
    ) / (6.0 * a)


def close_points(pts, atol=1e-12, closed=True):
    """整理轮廓点：去掉重复的末点与连续重复点。

    ``closed=True``（闭合轮廓）时，闭合由"最后一点连回第一点"隐含，数组里**不再**
    重复首点，且至少需要 3 个点；``closed=False``（开放曲线）时保留末点，
    最少 2 个点即可（一段直线旋转起来就是一把扇子）。
    """
    p = as_points(pts)
    if len(p) > 1 and np.allclose(p[0], p[-1], atol=atol, rtol=0.0):
        p = p[:-1]
    if len(p) >= 2:
        step = np.linalg.norm(np.diff(p, axis=0), axis=1)
        if np.any(step <= atol):
            p = p[np.concatenate([[True], step > atol])]
    need = 3 if closed else 2
    if len(p) < need:
        raise ValueError(
            f"{'闭合轮廓' if closed else '开放曲线'}至少需要 {need} 个互不相同的点，"
            f"收到 {len(p)} 个"
        )
    return p


def resample_points(pts, n, *, closed=True, atol=1e-12):
    """按**弧长**等距重采样 ``n`` 个点。

    参数函数的采样密度天然不均匀（变化快的地方点稀疏、慢的地方堆点），
    而填充、求交、"瓣尖落弧"残差都希望点距均匀，所以入口先重采样。

    参数:
        pts: 点集。
        n (int): 目标点数（``>= 3``）。
        closed (bool): 是否闭合轮廓；闭合时末点不与首点重合。
        atol (float): 总长度下限，低于它视为退化。

    返回:
        numpy.ndarray: ``(n, 2)`` 等弧长点集。
    """
    n = int(n)
    if n < 3:
        raise ValueError(f"重采样点数至少为 3，收到 n={n}")
    p = as_points(pts)
    if closed:
        p = np.vstack([p, p[:1]])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    if s[-1] <= atol:
        raise ValueError("所有点重合，无法按弧长重采样")
    u = np.linspace(0.0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], axis=-1)
