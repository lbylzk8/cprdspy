"""摆线 / 环面螺旋 / 傅里叶外摆线（matplotlib）

数学来源：``docs/CPR_Math/cpr_math1.md``。本模块把该文档里的曲线族落成
可直接调用的绘图函数：

* 摆线族：直摆线、中心摆线、圆环摆线（统一形式 ``R cosθ + r cos(nθ)``）、
  内/外摆线（含短摆线 ``h<r`` 与长摆线 ``h>r``）
* 环面族：环面曲面、环面螺旋线（左/右旋、轴向漂移）、``(p,q)`` 环面纽结、
  罗丹线圈
* 三维推广：圆圈上的球面运动（三维摆线）、三维/球面傅里叶级数
* 计算外摆线：用 DFT 提取系数后重建任意闭合曲线
* 几何诊断：曲率 ``κ`` 与挠率 ``τ``，以及按 ``κ`` 给曲线着色

约定：
    - 所有函数返回所绘坐标数组，便于二次处理；同时把曲线画到 ``ax`` 上。
    - ``ax`` 省略时二维曲线画在 ``plt.gca()``，三维曲线新建一张 3D 图。
    - 角度一律使用弧度。
"""

import math

import matplotlib.pyplot as plt
import numpy as np

__all__ = [
    "cycloid",
    "trochoid",
    "cycloid_ring",
    "cycliod_ring",
    "epicycloid",
    "hypocycloid",
    "torus",
    "torus_helix",
    "torus_knot",
    "torus_knot_link_count",
    "rodin_coil",
    "sphere_cycloid",
    "func",
    "fourier",
    "fourier_r",
    "fourier_epicycles",
    "fourier_copilot",
    "fourier_3d",
    "hyper_fourier",
    "fourier_coefficients",
    "fourier_reconstruct",
    "curvature_torsion",
    "plot_curvature",
]


# ---------------------------------------------------------------------------
# 通用小工具
# ---------------------------------------------------------------------------
def _check_points(points):
    """校验采样点数并转成 int。"""
    if isinstance(points, bool) or not isinstance(points, (int, np.integer)):
        raise ValueError("points 必须是整数")
    if points < 2:
        raise ValueError("points 必须至少为 2")
    return int(points)


def _axes2d(ax):
    """取得二维坐标轴并设为等比例。"""
    ax = plt.gca() if ax is None else ax
    ax.set_aspect("equal")
    return ax


def _axes3d(ax):
    """取得三维坐标轴；不提供时新建一张 3D 图。"""
    if ax is None:
        ax = plt.figure().add_subplot(projection="3d")
    return ax


def _plot_xy(x, y, color, linewidth, alpha, label, ax):
    """画二维曲线并返回坐标轴。"""
    ax = _axes2d(ax)
    ax.plot(x, y, color=color, linewidth=linewidth, alpha=alpha, label=label)
    return ax


def _plot_xyz(x, y, z, color, linewidth, alpha, label, ax):
    """画三维曲线并返回坐标轴。"""
    ax = _axes3d(ax)
    ax.plot(x, y, z, color=color, linewidth=linewidth, alpha=alpha, label=label)
    return ax


def _as_1d(name, value):
    """转成一维 float 数组并校验非空。"""
    arr = np.asarray(value, dtype=float)
    if arr.ndim != 1:
        raise ValueError(f"{name} 必须是一维数组")
    if arr.size == 0:
        raise ValueError(f"{name} 不能为空")
    return arr


# ---------------------------------------------------------------------------
# 摆线族
# ---------------------------------------------------------------------------
def cycloid(
    r=1.0,
    n=1.0,
    h=None,
    points=1000,
    color="b",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """直摆线 / 短摆线 / 长摆线（直摆线的一般形式）。

    .. math::

        x = r t - h \\sin t,\\qquad y = r - h \\cos t,
        \\qquad t \\in [0, 2\\pi n]

    参数:
        r: 滚动圆半径（必须为正）。
        n: 拱数，即滚动圆转过的整圈数（``t`` 的上界为 ``2πn``）。
        h: 描迹点到圆心的距离。``h=None`` 取 ``h=r``，即标准直摆线
           ``x=r(t-sin t), y=r(1-cos t)``；``h<r`` 为短摆线，
           ``h>r`` 为长摆线（如 ``h=r/2`` 对应旧的硬编码曲线）。
        points: 采样点数。
        color, linewidth, alpha, label: 传给 ``ax.plot`` 的样式。
        ax: 二维坐标轴，省略时用 ``plt.gca()``。

    返回:
        ``(x, y)`` 数组。
    """
    points = _check_points(points)
    if r <= 0:
        raise ValueError("r 必须为正")
    h = float(r) if h is None else float(h)
    if n <= 0:
        raise ValueError("n 必须为正")

    t = np.linspace(0.0, 2.0 * np.pi * n, points)
    x = r * t - h * np.sin(t)
    y = r - h * np.cos(t)
    _plot_xy(x, y, color, linewidth, alpha, label, ax)
    return x, y


def trochoid(
    r1=2.0,
    w1=3.0,
    r2=1.0,
    w2=5.0,
    points=2000,
    color="purple",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """中心摆线（两个圆周运动的叠加）。

    .. math::

        x = r_1\\cos(\\omega_1 t) + r_2\\cos(\\omega_2 t)

        y = r_1\\sin(\\omega_1 t) + r_2\\sin(\\omega_2 t),
        \\quad t \\in [0, 2\\pi]

    ``ω1 = ω2`` 时退化为一个圆；``ω1 ≠ ω2`` 时得到外摆线/内摆线类图形，
    曲线闭合的条件是 ``ω1/ω2`` 有理。
    """
    points = _check_points(points)
    if w1 == 0 or w2 == 0:
        raise ValueError("w1、w2 不能为 0")
    t = np.linspace(0.0, 2.0 * np.pi, points)
    x = r1 * np.cos(w1 * t) + r2 * np.cos(w2 * t)
    y = r1 * np.sin(w1 * t) + r2 * np.sin(w2 * t)
    _plot_xy(x, y, color, linewidth, alpha, label, ax)
    return x, y


def cycloid_ring(
    R=12.0,
    r=5.0,
    T=1.0,
    points=1000,
    color="b",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """圆环摆线（内/外摆线统一形式）。

    .. math::

        x = R\\cos t + r\\cos\\!\\left(\\frac{R}{r}t\\right)

        y = R\\sin t + r\\sin\\!\\left(\\frac{R}{r}t\\right),
        \\quad t \\in [0, 2\\pi T]

    这正是文档“变换”一节里内外摆线统一后的 ``x=Rcosθ+rcos(nθ)`` 形式，
    ``n = R/r``。``R/r`` 为整数时曲线闭合（例如 ``R=12, r=5`` 不闭合，
    ``R=12, r=4`` 闭合）。
    """
    points = _check_points(points)
    if R == 0 or r == 0:
        raise ValueError("R、r 不能为 0")
    t = np.linspace(0.0, 2.0 * np.pi * T, points)
    x = R * np.cos(t) + r * np.cos((R / r) * t)
    y = R * np.sin(t) + r * np.sin((R / r) * t)
    _plot_xy(x, y, color, linewidth, alpha, label, ax)
    return x, y


def cycliod_ring(*args, **kwargs):
    """兼容旧拼写：请改用 :func:`cycloid_ring`。"""
    return cycloid_ring(*args, **kwargs)


def epicycloid(
    R=4.0,
    r=1.0,
    h=None,
    turns=1.0,
    points=2000,
    color="b",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """圆外摆线（含短/长外摆线）。

    .. math::

        x = (R+r)\\cos t - h\\cos\\!\\left(\\frac{R+r}{r}t\\right)

        y = (R+r)\\sin t - h\\sin\\!\\left(\\frac{R+r}{r}t\\right),
        \\quad t \\in [0, 2\\pi r\\,\\text{turns}]

    ``h=None`` 取 ``h=r`` 得到标准外摆线；``h<r`` 为短外摆线，
    ``h>r`` 为长外摆线。整数半径下默认区间 ``[0, 2πr]`` 恰好闭合。
    """
    points = _check_points(points)
    if R <= 0 or r <= 0:
        raise ValueError("R、r 必须为正")
    h = float(r) if h is None else float(h)
    t = np.linspace(0.0, 2.0 * np.pi * r * turns, points)
    x = (R + r) * np.cos(t) - h * np.cos((R + r) / r * t)
    y = (R + r) * np.sin(t) - h * np.sin((R + r) / r * t)
    _plot_xy(x, y, color, linewidth, alpha, label, ax)
    return x, y


def hypocycloid(
    R=5.0,
    r=2.0,
    h=None,
    turns=1.0,
    points=2000,
    color="b",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """圆内摆线（含短/长内摆线）。

    .. math::

        x = (R-r)\\cos t + h\\cos\\!\\left(\\frac{R-r}{r}t\\right)

        y = (R-r)\\sin t - h\\sin\\!\\left(\\frac{R-r}{r}t\\right),
        \\quad t \\in [0, 2\\pi r\\,\\text{turns}]

    ``h=None`` 取 ``h=r`` 得到标准内摆线；``h<r`` 为短内摆线，
    ``h>r`` 为长内摆线。``R=2r`` 时退化为一条直线（Tusi 对偶）。
    """
    points = _check_points(points)
    if R <= 0 or r <= 0:
        raise ValueError("R、r 必须为正")
    h = float(r) if h is None else float(h)
    t = np.linspace(0.0, 2.0 * np.pi * r * turns, points)
    x = (R - r) * np.cos(t) + h * np.cos((R - r) / r * t)
    y = (R - r) * np.sin(t) - h * np.sin((R - r) / r * t)
    _plot_xy(x, y, color, linewidth, alpha, label, ax)
    return x, y


# ---------------------------------------------------------------------------
# 环面族
# ---------------------------------------------------------------------------
def torus(
    R=2.0,
    r=1.0,
    u_points=80,
    v_points=40,
    ax=None,
    cmap="viridis",
    color=None,
    alpha=0.85,
):
    """绘制环面参数曲面。

    .. math::

        x=(R+r\\cos v)\\cos u,\\quad
        y=(R+r\\cos v)\\sin u,\\quad
        z=r\\sin v

    参数:
        R: 环心半径；``r``: 管半径（``r>R`` 时为自交的纺锤环面）。
        u_points, v_points: ``u``、``v`` 方向采样数。
        ax: 三维坐标轴，省略时新建。
        cmap: 曲面配色；提供 ``color`` 时改用单色。

    返回:
        ``(X, Y, Z)`` 网格数组。
    """
    if R <= 0 or r <= 0:
        raise ValueError("R、r 必须为正")
    u_points = _check_points(u_points)
    v_points = _check_points(v_points)

    u = np.linspace(0.0, 2.0 * np.pi, u_points)
    v = np.linspace(0.0, 2.0 * np.pi, v_points)
    U, V = np.meshgrid(u, v)
    X = (R + r * np.cos(V)) * np.cos(U)
    Y = (R + r * np.cos(V)) * np.sin(U)
    Z = r * np.sin(V)

    ax = _axes3d(ax)
    surface_kwargs = {"alpha": alpha, "edgecolor": "none"}
    if color is None:
        surface_kwargs["cmap"] = cmap
    else:
        surface_kwargs["color"] = color
    ax.plot_surface(X, Y, Z, **surface_kwargs)
    return X, Y, Z


def torus_helix(
    R=2.0,
    r=1.0,
    omega=12.0,
    phi=1.0,
    turns=1.0,
    handedness="right",
    axial=0.0,
    points=2000,
    color="darkorange",
    linewidth=0.8,
    alpha=1.0,
    label=None,
    ax=None,
):
    """环面螺旋线 / 环形螺旋线（可带轴向漂移）。

    .. math::

        x=(R\\pm r\\cos\\omega t)\\cos\\phi t

        y=(R\\pm r\\cos\\omega t)\\sin\\phi t

        z=r\\sin\\omega t + a t

    右旋取 ``+``，左旋取 ``-``；``a=0`` 时曲线留在环面上，``a≠0`` 时沿
    轴向漂移（文档中的环形螺旋线一般方程）。``phi`` 是大圆绕行频率，
    ``t ∈ [0, 2π·turns]``。

    参数:
        handedness: ``"right"`` 或 ``"left"``。
        axial: 轴向漂移系数 ``a``。
        turns: 绕大圆的圈数倍数。

    返回:
        ``(x, y, z)`` 数组。
    """
    points = _check_points(points)
    if R <= 0 or r <= 0:
        raise ValueError("R、r 必须为正")
    if omega == 0 or phi == 0:
        raise ValueError("omega、phi 不能为 0")
    if handedness not in ("right", "left"):
        raise ValueError("handedness 必须是 'right' 或 'left'")
    if turns <= 0:
        raise ValueError("turns 必须为正")

    sign = 1.0 if handedness == "right" else -1.0
    t = np.linspace(0.0, 2.0 * np.pi * turns, points)
    rho = R + sign * r * np.cos(omega * t)
    x = rho * np.cos(phi * t)
    y = rho * np.sin(phi * t)
    z = r * np.sin(omega * t) + axial * t
    _plot_xyz(x, y, z, color, linewidth, alpha, label, ax)
    return x, y, z


def torus_knot_link_count(p, q):
    """``(p, q)`` 环面纽结的分支数。

    返回 ``gcd(p, q)``：等于 1 时是单纽结，大于 1 时是同样多个纽结的链环。
    """
    if int(p) != p or int(q) != q:
        raise ValueError("p、q 必须是整数")
    return math.gcd(abs(int(p)), abs(int(q)))


def torus_knot(
    p=2,
    q=3,
    R=2.0,
    r=1.0,
    points=2000,
    color="b",
    linewidth=0.8,
    alpha=1.0,
    label=None,
    ax=None,
):
    """``(p, q)`` 环面纽结。

    .. math::

        x=(R+r\\cos qt)\\cos pt,\\quad
        y=(R+r\\cos qt)\\sin pt,\\quad
        z=r\\sin qt,\\quad t\\in[0,2\\pi]

    即 ``torus_helix(R, r, omega=q, phi=p)``。``gcd(p,q)=1`` 时为单纽结，
    ``gcd(p,q)>1`` 时为链环；罗丹线圈即 ``(13, 12)`` 纽结。
    """
    if int(p) != p or int(q) != q:
        raise ValueError("p、q 必须是整数")
    if p == 0 or q == 0:
        raise ValueError("p、q 不能为 0")
    p, q = int(p), int(q)
    return torus_helix(
        R=R,
        r=r,
        omega=q,
        phi=p,
        turns=1.0,
        handedness="right",
        points=points,
        color=color,
        linewidth=linewidth,
        alpha=alpha,
        label=label,
        ax=ax,
    )


def rodin_coil(
    points=2000,
    color="darkorange",
    linewidth=0.8,
    alpha=1.0,
    label=None,
    ax=None,
):
    """罗丹线圈：``torus_helix(2, 1, ω=12, φ=13)`` 的预设。"""
    return torus_helix(
        R=2.0,
        r=1.0,
        omega=12.0,
        phi=13.0,
        points=points,
        color=color,
        linewidth=linewidth,
        alpha=alpha,
        label=label,
        ax=ax,
    )


def sphere_cycloid(
    R=3.0,
    r=1.0,
    n=5.0,
    latitude=0.0,
    points=1000,
    color="#0f0",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
    base_color=None,
):
    """圆圈上的球面运动（三维摆线）。

    .. math::

        x = R\\cos t + r\\cos(n t)\\cos\\varphi

        y = R\\sin t + r\\sin(n t)\\cos\\varphi

        z = r\\sin\\varphi

    动点圆心在半径 ``R`` 的圆周上运动，同时在小球面上沿纬线转圈。

    参数:
        latitude: 球面纬度 ``φ``，可为标量或序列（画多条纬线）。
        base_color: 不为 ``None`` 时额外画出半径 ``R`` 的基准圆。

    返回:
        ``(X, Y, Z)``，形状 ``(len(latitude), points)``。
    """
    points = _check_points(points)
    if R <= 0 or r <= 0:
        raise ValueError("R、r 必须为正")
    lat = np.atleast_1d(np.asarray(latitude, dtype=float))
    if lat.ndim != 1:
        raise ValueError("latitude 必须是标量或一维序列")

    t = np.linspace(0.0, 2.0 * np.pi, points)
    base_x = R * np.cos(t)
    base_y = R * np.sin(t)

    X = base_x[None, :] + r * np.cos(n * t)[None, :] * np.cos(lat)[:, None]
    Y = base_y[None, :] + r * np.sin(n * t)[None, :] * np.cos(lat)[:, None]
    Z = r * np.sin(lat)[:, None] * np.ones_like(t)[None, :]

    ax = _axes3d(ax)
    if base_color is not None:
        ax.plot(base_x, base_y, np.zeros_like(t), color=base_color, linewidth=0.8)
    for i, phi in enumerate(lat):
        curve_label = None if label is None else f"{label} φ={phi:.2f}"
        ax.plot(
            X[i],
            Y[i],
            Z[i],
            color=color,
            linewidth=linewidth,
            alpha=alpha,
            label=curve_label,
        )
    return X, Y, Z


# ---------------------------------------------------------------------------
# 傅里叶外摆线
# ---------------------------------------------------------------------------
# 公式字符串里可以直接用到的名字
_FORMULA_NAMES = {
    "np": np,
    "pi": np.pi,
    "e": np.e,
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "sqrt": np.sqrt,
    "exp": np.exp,
    "log": np.log,
    "abs": np.abs,
}


def func(i, r, formula="r"):
    """把公式字符串求值成第 ``i`` 项的频率系数。

    公式里可用 ``i``（项序号）和 ``r``（该项振幅或整个振幅数组），例如::

        "r"            -> r           "i + 1"        -> 谐波序号
        "r**i"         -> 幂次增长     "r[i-1]/r[i]" -> 相邻半径比

    求值环境只暴露 ``i``、``r`` 与常见数学函数，不含 ``__builtins__``。
    """
    return eval(formula, {"__builtins__": {}}, {"i": i, "r": r, **_FORMULA_NAMES})


def fourier_epicycles(
    R,
    A,
    phi=None,
    T=1.0,
    color="#0f0",
    points=1000,
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """按 ``x=Σrᵢcos(aᵢθ+φᵢ)``、``y=Σrᵢsin(aᵢθ+φᵢ)`` 绘制曲线。

    参数:
        R: 各项半径数组。
        A: 各项角频率数组（与 ``R`` 等长）。
        phi: 各项初相（弧度），省略时全为 0。
        T: 周期倍数，``θ ∈ [0, 2πT]``。

    返回:
        ``(x, y)`` 数组。
    """
    points = _check_points(points)
    R = _as_1d("R", R)
    A = _as_1d("A", A)
    if R.size != A.size:
        raise ValueError("R 和 A 必须长度相同")
    phi = np.zeros_like(R) if phi is None else _as_1d("phi", phi)
    if phi.size != R.size:
        raise ValueError("R 和 phi 必须长度相同")

    theta = np.linspace(0.0, 2.0 * np.pi * T, points)
    angles = A[:, None] * theta[None, :] + phi[:, None]
    x = np.sum(R[:, None] * np.cos(angles), axis=0)
    y = np.sum(R[:, None] * np.sin(angles), axis=0)
    _plot_xy(x, y, color, linewidth, alpha, label, ax)
    return x, y


def fourier_copilot(R, A, phi, T=1.0, color="#0f0", points=1000, **kwargs):
    """兼容旧名：等价于 :func:`fourier_epicycles`。"""
    return fourier_epicycles(R, A, phi=phi, T=T, color=color, points=points, **kwargs)


def fourier_copilot_3d(
    R,
    A,
    delta,
    T=1.0,
    B=None,
    gamma=None,
    color="#0f0",
    points=1000,
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """球面本轮（3D 版 copilot）：每一项是一段"经度 + 纬度"的双重旋转。

    .. math::

        x=\\sum_i r_i\\cos\\theta_i\\cos\\varphi_i,\\quad
        y=\\sum_i r_i\\cos\\theta_i\\sin\\varphi_i,\\quad
        z=\\sum_i r_i\\sin\\theta_i

    其中 :math:`\\theta_i=A_i t+\\delta_i` 是纬度角（写入 :math:`z`），
    :math:`\\varphi_i=B_i t+\\gamma_i` 是经度角。省略 ``B`` / ``gamma`` 时
    取 :math:`B_i=A_i`、:math:`\\gamma_i=0`。

    与 :func:`fourier_epicycles` 的关系：后者是"平面内一串圆"，这里每一项
    是"球面上一串大圆"，两者在 :math:`z=0` 且 :math:`B=0` 时退化一致。
    返回 ``(x, y, z)``；给了 ``ax`` 时同时在该轴画出这条 3D 曲线。
    """
    points = _check_points(points)
    R = _as_1d("R", R)
    A = _as_1d("A", A)
    delta = np.zeros_like(R) if delta is None else _as_1d("delta", delta)
    B = A.copy() if B is None else _as_1d("B", B)
    gamma = np.zeros_like(R) if gamma is None else _as_1d("gamma", gamma)
    for name, arr in (("delta", delta), ("B", B), ("gamma", gamma)):
        if arr.size != R.size:
            raise ValueError(f"R 和 {name} 必须长度相同")

    t = np.linspace(0.0, 2.0 * np.pi * T, points)
    theta = A[:, None] * t[None, :] + delta[:, None]
    phi = B[:, None] * t[None, :] + gamma[:, None]
    x = np.sum(R[:, None] * np.cos(theta) * np.cos(phi), axis=0)
    y = np.sum(R[:, None] * np.cos(theta) * np.sin(phi), axis=0)
    z = np.sum(R[:, None] * np.sin(theta), axis=0)
    _plot_xyz(x, y, z, color, linewidth, alpha, label, ax)
    return x, y, z


def fourier_r(
    R,
    T=1.0,
    color="#0f0",
    points=1000,
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """按相邻半径比递推频率的外摆线。

    .. math::

        a_0 = 1,\\qquad a_i = \\frac{R_{i-1}}{R_i}

    即 ``fourier_epicycles(R, A)``，其中 ``A`` 由半径比给出；等价于
    ``fourier(R, zeros, T, formula="r[i-1]/r[i]")`` 但不含首项回绕。
    """
    R = _as_1d("R", R)
    if np.any(R[1:] == 0):
        raise ValueError("R 中除首项外不能为 0（需要作除数）")
    A = np.empty_like(R)
    A[0] = 1.0
    A[1:] = R[:-1] / R[1:]
    return fourier_epicycles(
        R,
        A,
        None,
        T=T,
        color=color,
        points=points,
        linewidth=linewidth,
        alpha=alpha,
        label=label,
        ax=ax,
    )


def fourier(
    R,
    P=None,
    T=1.0,
    formula="i + 1",
    color="#0f0",
    points=1000,
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """按频率公式绘制二维傅里叶外摆线。

    .. math::

        x=\\sum_i R_i\\cos(a_i t+\\varphi_i\\pi),\\qquad
        y=\\sum_i R_i\\sin(a_i t+\\varphi_i\\pi)

    其中 ``a_i = func(i, R, formula)``，``φ_i = P[i]``（以 π 为单位）。
    ``formula`` 里可用 ``i`` 与整个振幅数组 ``r``，例如 ``"i + 1"``、
    ``"r[i-1]/r[i]"``。

    参数:
        P: 各项初相（单位 π），省略时全为 0。
    """
    R = _as_1d("R", R)
    P = np.zeros_like(R) if P is None else _as_1d("P", P)
    if P.size != R.size:
        raise ValueError("R 和 P 必须长度相同")

    A = np.array([func(i, R, formula) for i in range(R.size)], dtype=float)
    return fourier_epicycles(
        R,
        A,
        P * np.pi,
        T=T,
        color=color,
        points=points,
        linewidth=linewidth,
        alpha=alpha,
        label=label,
        ax=ax,
    )


def fourier_3d(
    R,
    A,
    delta,
    T=1.0,
    B=None,
    gamma=None,
    color="#0f0",
    points=1000,
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """按球坐标形式绘制三维傅里叶曲线。

    .. math::

        x=\\sum_i r_i\\cos\\theta_i\\cos\\varphi_i,\\quad
        y=\\sum_i r_i\\cos\\theta_i\\sin\\varphi_i,\\quad
        z=\\sum_i r_i\\sin\\theta_i

    其中 ``θᵢ(t)=Aᵢt+δᵢ``、``φᵢ(t)=Bᵢt+γᵢ``。``B`` 省略时取 ``A``，
    ``gamma`` 省略时取 0。每个求和项是半径 ``rᵢ`` 球面上的一个点。

    返回:
        ``(x, y, z)`` 数组。
    """
    points = _check_points(points)
    R = _as_1d("R", R)
    A = _as_1d("A", A)
    delta = _as_1d("delta", delta)
    B = A if B is None else _as_1d("B", B)
    gamma = np.zeros_like(R) if gamma is None else _as_1d("gamma", gamma)
    arrays = {"R": R, "A": A, "delta": delta, "B": B, "gamma": gamma}
    sizes = {name: arr.size for name, arr in arrays.items()}
    if len(set(sizes.values())) != 1:
        raise ValueError(f"R、A、delta、B、gamma 必须长度相同，当前为 {sizes}")

    t = np.linspace(0.0, 2.0 * np.pi * T, points)
    theta = A[:, None] * t[None, :] + delta[:, None]
    phi = B[:, None] * t[None, :] + gamma[:, None]

    x = np.sum(R[:, None] * np.cos(theta) * np.cos(phi), axis=0)
    y = np.sum(R[:, None] * np.cos(theta) * np.sin(phi), axis=0)
    z = np.sum(R[:, None] * np.sin(theta), axis=0)
    _plot_xyz(x, y, z, color, linewidth, alpha, label, ax)
    return x, y, z


def hyper_fourier(
    R,
    T=1.0,
    formula="r",
    formula_phi=None,
    color="#0f0",
    points=1000,
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """公式驱动的三维球面傅里叶曲线。

    与 :func:`fourier_3d` 的区别是频率逐项由公式生成：

    .. math::

        \\theta_i(t)=a_i t,\\qquad \\varphi_i(t)=b_i t

    其中 ``a_i = func(i, R[i], formula)``，``b_i = func(i, R[i], formula_phi)``，
    再用球坐标公式求和。相位由公式本身给出（例如 ``"i + 1"``）。

    返回:
        ``(x, y, z)`` 数组。
    """
    points = _check_points(points)
    R = _as_1d("R", R)
    formula_phi = formula if formula_phi is None else formula_phi

    t = np.linspace(0.0, 2.0 * np.pi * T, points)
    x = np.zeros_like(t)
    y = np.zeros_like(t)
    z = np.zeros_like(t)
    for i in range(R.size):
        theta = func(i, R[i], formula) * t
        phi = func(i, R[i], formula_phi) * t
        x = x + R[i] * np.cos(theta) * np.cos(phi)
        y = y + R[i] * np.sin(theta) * np.cos(phi)
        z = z + R[i] * np.sin(phi)
    _plot_xyz(x, y, z, color, linewidth, alpha, label, ax)
    return x, y, z


# ---------------------------------------------------------------------------
# 计算外摆线：DFT 提取系数并重建
# ---------------------------------------------------------------------------
def fourier_coefficients(x, y=None):
    """计算闭合曲线采样点的复傅里叶系数 ``c_k``。

    ``c_k = FFT(z)/N``，其中 ``z = x + iy``（``x`` 亦可直接传复数序列）。
    采样点应在一个周期 ``[0, 2π)`` 上均匀分布；频率 ``k`` 对应的角速度为 ``k``。

    返回:
        长度 ``N`` 的复数数组。
    """
    x = np.asarray(x)
    z = (
        x.astype(complex)
        if y is None
        else (np.asarray(x, dtype=float) + 1j * np.asarray(y, dtype=float))
    )
    z = z.ravel()
    if z.size < 4:
        raise ValueError("至少需要 4 个采样点")
    return np.fft.fft(z) / z.size


def fourier_reconstruct(
    x,
    y=None,
    harmonics=12,
    points=1000,
    color="#0f0",
    linewidth=1.0,
    alpha=1.0,
    label=None,
    ax=None,
):
    """用最强的若干傅里叶分量重建曲线（计算外摆线）。

    对输入采样点做 DFT，保留振幅最大的 ``harmonics`` 对共轭频率分量
    （保证重建结果是实曲线），再用这些分量在 ``[0, 2π]`` 上插值重建。

    参数:
        x: 采样点的 x 坐标，或直接给复数序列 ``x+iy``。
        y: 采样点的 y 坐标；``x`` 为复数时省略。
        harmonics: 保留的频率分量对数（不含直流分量）。

    返回:
        ``(xr, yr, coeffs)``，其中 ``coeffs`` 为完整 ``c_k`` 数组。
    """
    coeffs = fourier_coefficients(x, y)
    n = coeffs.size
    points = _check_points(points)
    if isinstance(harmonics, bool) or not isinstance(harmonics, (int, np.integer)):
        raise ValueError("harmonics 必须是整数")
    if harmonics < 1:
        raise ValueError("harmonics 必须至少为 1")

    # 按振幅从大到小取共轭成对的频率（±k），避免重建出复曲线
    order = np.argsort(-np.abs(coeffs))
    keep = {0}
    for k in order:
        k = int(k)
        if k == 0:
            continue
        keep.add(k)
        keep.add((-k) % n)
        if len(keep) >= 2 * int(harmonics) + 1:
            break

    t = np.linspace(0.0, 2.0 * np.pi, points)
    freqs = np.fft.fftfreq(n, d=1.0 / n)
    z = np.zeros_like(t, dtype=complex)
    for k in keep:
        z += coeffs[k] * np.exp(1j * freqs[k] * t)

    xr = np.real(z)
    yr = np.imag(z)
    _plot_xy(xr, yr, color, linewidth, alpha, label, ax)
    return xr, yr, coeffs


# ---------------------------------------------------------------------------
# 几何诊断：曲率 / 挠率
# ---------------------------------------------------------------------------
def curvature_torsion(x, y, z=None, t=None):
    """计算曲线的曲率 ``κ`` 与挠率 ``τ``（纯 NumPy，坐标版）。

    .. math::

        \\kappa = \\frac{|v\\times a|}{|v|^3},\\qquad
        \\tau = \\frac{(v\\times a)\\cdot \\dot a}{|v\\times a|^2}

    参数:
        x, y: 曲线坐标。
        z: 第三坐标，省略时按平面曲线处理（此时 ``τ ≡ 0``）。
        t: 参数采样值（可非均匀），省略时按等间隔采样用 ``np.gradient``。

    返回:
        ``(kappa, tau)`` 两个与输入等长的数组；导数退化处为 ``nan``。
    """
    x = np.asarray(x, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    z = np.zeros_like(x) if z is None else np.asarray(z, dtype=float).ravel()
    if not (x.size == y.size == z.size):
        raise ValueError("x、y、z 必须长度相同")
    if x.size < 2:
        raise ValueError("至少需要 2 个采样点")

    if t is None:
        dt_kwargs = {}
    else:
        t = np.asarray(t, dtype=float).ravel()
        if t.size != x.size:
            raise ValueError("t 必须与 x、y、z 长度相同")
        dt_kwargs = {"x": t}

    def grad(q):
        return np.gradient(q, **dt_kwargs)

    v = np.stack([grad(x), grad(y), grad(z)], axis=-1)
    a = np.stack([grad(v[:, 0]), grad(v[:, 1]), grad(v[:, 2])], axis=-1)
    jerk = np.stack([grad(a[:, 0]), grad(a[:, 1]), grad(a[:, 2])], axis=-1)

    cross = np.cross(v, a)
    speed = np.linalg.norm(v, axis=-1)
    cross_norm = np.linalg.norm(cross, axis=-1)
    jerk_dot = np.einsum("ij,ij->i", cross, jerk)

    with np.errstate(divide="ignore", invalid="ignore"):
        kappa = np.where(speed > 0, cross_norm / speed**3, np.nan)
        tau = np.where(cross_norm > 0, jerk_dot / cross_norm**2, np.nan)
    return kappa, tau


def plot_curvature(
    x,
    y,
    z=None,
    t=None,
    ax=None,
    cmap="plasma",
    size=6,
    colorbar=True,
):
    """按曲率 ``κ`` 给曲线着色（曲线点散点图）。

    这正是文档“若只做一件事”推荐的几何诊断可视化：用颜色编码曲率，
    ``κ`` 越大表示弯得越急。``z`` 省略时画二维散点。

    返回:
        ``(ax, kappa, tau)``。
    """
    kappa, tau = curvature_torsion(x, y, z, t)
    x = np.asarray(x, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    if z is None:
        ax = _axes2d(ax)
        mappable = ax.scatter(x, y, c=kappa, cmap=cmap, s=size)
    else:
        z = np.asarray(z, dtype=float).ravel()
        ax = _axes3d(ax)
        mappable = ax.scatter(x, y, z, c=kappa, cmap=cmap, s=size)
    if colorbar:
        plt.colorbar(mappable, ax=ax, shrink=0.6, label="κ")
    return ax, kappa, tau


# ---------------------------------------------------------------------------
# 示例（仅在直接运行本文件时执行，导入模块不会弹窗）
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # fig = plt.figure(figsize=(15, 8))

    # ax = fig.add_subplot(2, 3, 1)
    # cycloid(r=1, n=3, color="#1f77b4")
    # ax.set_title("直摆线 r=1, n=3")

    # ax = fig.add_subplot(2, 3, 2)
    # cycloid(r=1, n=1, h=0.5, color="#ff7f0e")
    # ax.set_title("短摆线 h=r/2")

    # ax = fig.add_subplot(2, 3, 3)
    # epicycloid(R=4, r=1, color="#2ca02c")
    # hypocycloid(R=5, r=2, color="#d62728")
    # ax.set_title("外摆线 (绿) / 内摆线 (红)")

    # ax = fig.add_subplot(2, 3, 4)
    # trochoid(r1=2, w1=3, r2=1, w2=5)
    # ax.set_title("中心摆线 ω=3:5")

    # ax = fig.add_subplot(2, 3, 5)
    # cycloid_ring(R=12, r=4, color="#9467bd")
    # ax.set_title("圆环摆线 R=12, r=4")

    # ax = fig.add_subplot(2, 3, 6)
    # R = np.array([3.0, 2.0, 1.0, 0.5])
    # A = np.array([1.0, 5.0, 13.0, 21.0])
    # fourier_epicycles(R, A, phi=[0, np.pi / 3, np.pi / 2, 0])
    # ax.set_title("傅里叶外摆线")

    # fig3 = plt.figure(figsize=(15, 5))
    # ax3 = fig3.add_subplot(1, 3, 1, projection="3d")
    # torus(R=2, r=1)
    # ax3.set_title("环面")
    # ax3.set_box_aspect((1, 1, 1))

    # ax3 = fig3.add_subplot(1, 3, 2, projection="3d")
    # torus_helix(R=2, r=1, omega=12, phi=1)
    # ax3.set_title("环面螺旋线 ω=12")
    # ax3.set_box_aspect((1, 1, 1))

    # ax3 = fig3.add_subplot(1, 3, 3, projection="3d")
    # rodin_coil()
    # ax3.set_title("罗丹线圈 (13,12)")
    # ax3.set_box_aspect((1, 1, 1))

    plt.axis("equal")
    plt.show()
