"""ndview.py —— 高维（nD）几何层：内蕴度量、参数切片、投影与可视化。

三层维度必须分开
----------------
    d   参数维数（ω 所在的空间）     d = 1 曲线、d = 2 曲面、d = 3 体
    n   环境维数（u, v 所在的空间）   n = 2 平面、n = 3 立体、n > 3 高维嵌入
    k   可视化维数                   人眼只有 2D 视网膜，屏幕最多给 3D

本层只做两件事：
    1. 用**内蕴**量（Jacobian、第一基本形式 G = JᵀJ、体积元 √det G）描述流形本身，
       这些量与"画不画得出来"无关，n = 7 照样算得精确；
    2. 提供从 R^n 到 R^3 / R^2 的**投影**与**切片**，并在投影结果上附带
       剩余维度的标量编码（颜色/大小），同时报告"丢了多少信息"。

投影不是等距映射：能量保持率、距离失真比都会一并返回，避免看图说话。
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

from .plot import THEME, _COOL, _MIXED, _WARM, style_axes_2d, style_axes_3d

# 发散色标：环境坐标（可能取 ± 值）用它，比单色渐变对比强
_DIV = mpl.colors.LinearSegmentedColormap.from_list(
    "cpr_div", ["#41648f", "#7ee0ff", "#e8eef7", "#ffd166", "#ff6b6b"]
)


__all__ = [
    "jacobian",
    "gram_matrix",
    "volume_element",
    "intrinsic_rank",
    "sample_manifold",
    "ambient_volume",
    "slice_composition",
    "project",
    "projection_report",
    "intrinsic_dimension",
    "plot_nd_curve",
    "plot_nd_manifold",
    "plot_nd_cloud",
    "stratified_params",
    "plot_projection_panel",
    "plot_intrinsic_spectrum",
    "plot_slice_panels",
    "animate_nd_rotation",
]


# ----------------------------------------------------------------------
# 一、内蕴微分量：与"能不能画"无关
# ----------------------------------------------------------------------
def _as_param(t, d):
    t = np.asarray(t, dtype=float)
    if d == 1:
        return t.reshape(-1, 1)
    if t.ndim == 1:
        return t.reshape(1, d)
    if t.shape[-1] != d:
        raise ValueError(f"参数最后一维必须是 d = {d}，收到 {t.shape}")
    return t.reshape(-1, d)


def jacobian(comp, t):
    """J = ∂γ/∂t，形状 (B, n, d)。全部闭式，不做数值微分。"""
    d = comp.param_dim
    T = _as_param(t, d)
    cols = [np.asarray(comp.partial(T, k), dtype=float).reshape(len(T), comp.dim) for k in range(d)]
    return np.stack(cols, axis=-1)


def gram_matrix(comp, t):
    """第一基本形式 G = JᵀJ，形状 (B, d, d)。"""
    J = jacobian(comp, t)
    return np.einsum("bni,bnj->bij", J, J)


def volume_element(comp, t):
    """体积元 √det G：d = 2 是面积元 |∂u × ∂v|，d = 3 是体元。

    参数映射退化（G 奇异）时返回 0 —— 这正是"该处流形塌了一个维度"的判据。
    """
    G = gram_matrix(comp, t)
    d = G.shape[-1]
    if d > comp.dim:
        raise ValueError(f"参数维数 d = {d} 大于环境维数 n = {comp.dim}：映射必然退化")
    det = np.linalg.det(G)
    return np.sqrt(np.maximum(det, 0.0))


def intrinsic_rank(comp, t, rel_tol=1e-9):
    """逐点计算 rank(J)：该点真正张开的维数（退化点会掉秩）。"""
    J = jacobian(comp, t)
    sv = np.linalg.svd(J, compute_uv=False)          # (B, min(n, d))
    smax = np.maximum(sv[:, :1], 1e-300)
    return (sv > rel_tol * smax).sum(axis=1)


def sample_manifold(comp, nu=40, nv=40):
    """在参数矩形格上采样 d = 2 的流形，返回 (grid_params, positions, area_el)。

    grid_params 形状 (nu*nv, 2)，positions (nu*nv, n)，area_el (nu*nv,)。
    """
    if comp.param_dim != 2:
        raise ValueError("sample_manifold 只处理 d = 2")
    T = comp.period_lattice()
    u0, u1 = (0.0, T[0]) if T is not None else (0.0, 2 * np.pi)
    v0, v1 = (0.0, T[1]) if T is not None else (0.0, 2 * np.pi)
    U, V = np.meshgrid(np.linspace(u0, u1, nu), np.linspace(v0, v1, nv), indexing="ij")
    grid = np.stack([U, V], axis=-1)
    flat = grid.reshape(-1, 2)
    return flat, np.asarray(comp(flat)), volume_element(comp, flat)


def ambient_volume(comp, nu=96, nv=96):
    """环境中的"面积"（d = 2）：∫√det G du dv，矩形格上的中点法。"""
    if comp.param_dim != 2:
        raise ValueError("ambient_volume 只处理 d = 2")
    T = comp.period_lattice()
    u1 = T[0] if T is not None else 2 * np.pi
    v1 = T[1] if T is not None else 2 * np.pi
    # 中点法：避开边界上的退化点
    u = (np.arange(nu) + 0.5) * (u1 / nu)
    v = (np.arange(nv) + 0.5) * (v1 / nv)
    U, V = np.meshgrid(u, v, indexing="ij")
    dA = volume_element(comp, np.stack([U, V], axis=-1).reshape(-1, 2))
    return float(dA.sum() * (u1 / nu) * (v1 / nv))


# ----------------------------------------------------------------------
# 二、切片：把参数维钉死，等价于把固定相位折进 (u, v)
# ----------------------------------------------------------------------
def slice_composition(comp, fixed):
    """固定若干参数坐标，返回降维后的 MotionComposition。

    数学：θ = ω·t 拆成 θ' + φ（φ = Σ_{j∈fixed} ω_j a_j），于是
        u cos(θ'+φ) + v sin(θ'+φ) = u' cos θ' + v' sin θ'
        u' = u cos φ + v sin φ,   v' = v cos φ − u sin φ
    也就是 (u, v) 在自身平面里被旋转了 φ —— 切片完全是解析操作，不是重采样。
    """
    d = comp.param_dim
    fixed = {int(k): float(v) for k, v in dict(fixed).items()}
    bad = [k for k in fixed if k < 0 or k >= d]
    if bad:
        raise ValueError(f"fixed 里的参数下标越界：{bad}（d = {d}）")
    if not fixed:
        return comp

    keep = [j for j in range(d) if j not in fixed]
    if not keep:
        raise ValueError("所有参数都被固定：直接用 comp(t) 求一个点即可")

    from .composition import MotionComposition
    from .rotor import MotionRotor

    const = np.asarray(comp.offset, dtype=float).copy()
    rotors = []
    for r in comp.rotors:
        phi = sum(float(r.w[j]) * fixed[j] for j in fixed)
        c, s = np.cos(phi), np.sin(phi)
        u = r.u * c + r.v * s
        v = r.v * c - r.u * s
        wk = r.w[keep]
        if np.allclose(wk, 0.0):
            # 这个原子只依赖被固定的参数 → 折叠后就是常向量 u'（cos 0 = 1）
            const = const + u + r.center
            continue
        rotors.append(MotionRotor(u, v, wk, r.center))

    if not rotors:
        raise ValueError("该切片退化为一个点：全部原子都只依赖被固定的参数")
    return MotionComposition(rotors, const)


# ----------------------------------------------------------------------
# 三、投影：R^n → R^3，并如实报告信息损失
# ----------------------------------------------------------------------
def project(points, method="pca", dims=3, seed=0):
    """把 R^n 的点投影到 R^dims。

    method:
        "first"   取前 dims 个环境坐标（最省事，最容易被坐标轴骗）
        "random"  随机正交基（Johnson–Lindenstrauss 式，保近似距离）
        "pca"     数据中心化后取前 dims 个主成分（投影后方差最大）

    返回 dict：
        coords    (B, dims)   投影坐标
        basis     (dims, n)   正交基
        center    (n,)        平移中心（first/random 为零）
        residual  (B, n)      被丢掉的成分（原空间里）
        energy    float       保留的能量比 ‖Px‖²/‖x−c‖²
        spectrum  (min(B, n),) 中心化点云的奇异值谱（三种方法都算，便于比较）
    """
    X = np.asarray(points, dtype=float)
    if X.ndim == 1:
        X = X.reshape(-1, 1).T if X.size == 1 else X[None, :]
    n = X.shape[1]
    dims = int(dims)
    if dims < 1 or dims > n:
        raise ValueError(f"dims 必须在 1..{n}，收到 {dims}")

    center = np.zeros(n)
    if method == "first":
        basis = np.zeros((dims, n))
        for i in range(dims):
            basis[i, i] = 1.0
    elif method == "random":
        rng = np.random.default_rng(seed)
        a = rng.normal(size=(n, dims))
        q, _ = np.linalg.qr(a)
        basis = q[:, :dims].T
    elif method == "pca":
        center = X.mean(axis=0)
        _, sv, vt = np.linalg.svd(X - center, full_matrices=False)
        basis = vt[:dims]
    else:
        raise ValueError("method 只能是 'first' | 'random' | 'pca'")

    centered = X - center
    coords = centered @ basis.T
    residual = centered - coords @ basis
    denom = float(np.sum(centered ** 2))
    energy = 1.0 if denom <= 0 else float(1.0 - np.sum(residual ** 2) / denom)

    _, sv_all, _ = np.linalg.svd(X - X.mean(axis=0), full_matrices=False)
    return {
        "coords": coords,
        "basis": basis,
        "center": center,
        "residual": residual,
        "energy": energy,
        "spectrum": sv_all,
    }


def projection_report(points, method="pca", seed=0, pairs=600):
    """投影的诚实报告：能量保持率 + 距离失真比 + 有效维数。

    距离失真比在随机点对上采样，比值 = ‖P(x−y)‖ / ‖x−y‖；
    若全部接近 1，说明这次投影近似等距；若出现趋近 0 的比值，
    表示那两个点在投影里被"压到一起"了 —— 图上看着相交，其实未必相交。
    """
    X = np.asarray(points, dtype=float)
    if X.ndim == 1:
        X = X[None, :]
    pr = project(X, method=method, seed=seed)
    rng = np.random.default_rng(seed + 1)
    B = X.shape[0]
    i = rng.integers(0, B, pairs)
    j = rng.integers(0, B, pairs)
    d3 = np.linalg.norm(pr["coords"][i] - pr["coords"][j], axis=1)
    dn = np.linalg.norm(X[i] - X[j], axis=1)
    good = dn > 1e-12
    ratio = d3[good] / dn[good]
    return {
        "method": method,
        "energy": pr["energy"],
        "ratio_min": float(np.min(ratio)) if ratio.size else float("nan"),
        "ratio_median": float(np.median(ratio)) if ratio.size else float("nan"),
        "ratio_max": float(np.max(ratio)) if ratio.size else float("nan"),
        "ratios": ratio,
        "intrinsic_dim_95": intrinsic_dimension(X, 0.95),
        "spectrum": pr["spectrum"],
    }


def intrinsic_dimension(points, energy=0.95):
    """点云的**线性**维数估计：多少个主成分能占到 energy 的方差。

    注意这不是拓扑内蕴维数：平环面 T² 是 2 维流形，但它嵌进 R⁴ 后
    cos u, sin u, cos v, sin v 四个函数线性无关，PCA 会给出 3~4。
    真正的内蕴维数请看 intrinsic_rank(J)，那是逐点的秩，不受嵌入线性化干扰。
    """
    X = np.asarray(points, dtype=float)
    if X.ndim == 1:
        X = X[None, :]
    X = X - X.mean(axis=0)
    sv = np.linalg.svd(X, compute_uv=False)
    if sv.size == 0 or sv[0] <= 0:
        return 0
    cum = np.cumsum(sv ** 2) / np.sum(sv ** 2)
    return int(np.searchsorted(cum, energy) + 1)


# ----------------------------------------------------------------------
# 四、绘图：投影 + 标量编码
# ----------------------------------------------------------------------
def _robust_range(values, lo_pct=2, hi_pct=98, rel_floor=0.06):
    """色标范围：数据近似常数时（如平环面的 √det G 恒为 Rr）不能被数值噪声撑开。

    做法：若 hi−lo 小于量级的 rel_floor，就以中值为中心手工撑出一条对称带，
    这样整片颜色一致，而不是随机红蓝斑。
    """
    v = np.asarray(values, dtype=float)
    lo = float(np.nanpercentile(v, lo_pct))
    hi = float(np.nanpercentile(v, hi_pct))
    scale = max(abs(lo), abs(hi), 1e-12)
    if hi - lo < rel_floor * scale:
        mid = 0.5 * (lo + hi)
        lo, hi = mid - rel_floor * scale * 0.5, mid + rel_floor * scale * 0.5
    if hi <= lo:
        hi = lo + 1e-12
    return lo, hi


def _new_ax3d(figsize=(6.8, 6.2), dpi=120):
    fig = plt.figure(figsize=figsize, dpi=dpi)
    return fig, fig.add_subplot(111, projection="3d")


def _bare_3d(ax, title=None, box=None, elev=26, azim=-52):
    style_axes_3d(ax, title)
    ax.grid(False)
    ax.set_xticks([]), ax.set_yticks([]), ax.set_zticks([])
    ax.set_box_aspect(box or (1, 1, 0.8))
    ax.set_proj_type("ortho")
    ax.view_init(elev=elev, azim=azim)
    return ax


def _pad_limits(ax, frac=0.06):
    """把范围为 0 的坐标轴撑开一点。

    切片可能落在某个坐标面里（z 恒为 0），matplotlib 遇到退化区间会把整个
    投影压扁成一条线 —— 表现为"锯齿状的粗线"，看着像数据有问题，其实是视野问题。
    """
    for getter, setter in ((ax.get_xlim, ax.set_xlim), (ax.get_ylim, ax.set_ylim),
                           (ax.get_zlim, ax.set_zlim)):
        lo, hi = getter()
        ref = max(abs(lo), abs(hi), 1.0)
        if hi - lo < 1e-6 * ref:
            mid = 0.5 * (lo + hi)
            setter(mid - ref * frac, mid + ref * frac)


def _colorbar(fig, ax, norm, cmap, label):
    sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=ax, fraction=0.024, pad=0.02, shrink=0.7)
    cb.set_label(label, color=THEME["muted"])
    cb.ax.tick_params(colors=THEME["muted"], labelsize=8)
    cb.outline.set_edgecolor(THEME["grid"])
    return cb


def plot_nd_curve(comp, n=1600, method="pca", ax=None, title=None,
                  color_by="speed", lw=1.4, cbar=True):
    """画 d = 1、n 任意维的曲线：投影到 3D，按速度着色。"""
    if getattr(comp, "param_dim", 1) != 1:
        raise ValueError("plot_nd_curve 只处理 d = 1 的曲线")
    if comp.dim < 3:
        raise ValueError("二维曲线请用 plot_curve（本函数用于 n ≥ 3）")

    T = comp.period() if getattr(comp, "period", None) else None
    t = np.linspace(0.0, 2 * np.pi if T is None else T, n)
    pos = np.asarray(comp(t), dtype=float)
    speed = np.linalg.norm(np.asarray(comp.velocity(t), dtype=float), axis=-1)

    pr = project(pos, method=method)
    xy = pr["coords"]

    if ax is None:
        fig, ax = _new_ax3d()
    else:
        fig = ax.figure

    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    segs = np.stack([xy[:-1], xy[1:]], axis=1)
    lo, hi = float(np.percentile(speed, 5)), float(np.percentile(speed, 95))
    if hi <= lo:
        hi = lo + 1e-12
    norm = Normalize(lo, hi, clip=True)
    lc = Line3DCollection(segs, cmap=_WARM, norm=norm, linewidths=lw)
    lc.set_array(speed[:-1])
    ax.add_collection3d(lc)

    _bare_3d(ax, title or f"n={comp.dim} 曲线 → 3D（{method}，保留能量 {pr['energy']:.1%}）",
             elev=22, azim=-50)
    if cbar:
        _colorbar(fig, ax, norm, _WARM, "|γ′|")
    return fig, ax


def plot_nd_manifold(comp, nu=44, nv=44, method="pca", ax=None, title=None,
                     alpha=0.85, cbar=True, elev=28, azim=-56, size=5.0):
    """画 d = 2 的流形（n 任意）：投影到 3D，点云按**内蕴面积元** √det G 着色。

    颜色是内蕴量，不是投影后的假象 —— 投影会变形，颜色不会。

    为什么用点云不用 plot_surface：投影后的"影子"经常是闭合筒状，
    matplotlib 的四边形网格按面元中心深度排序，会在内缘开出真实的洞。
    散点没有这个排序问题，代价是看起来像"采样云"而不是"实心面"。
    """
    if comp.param_dim != 2:
        raise ValueError("plot_nd_manifold 只处理 d = 2 的曲面/体映射")

    grid, pos, dA = sample_manifold(comp, nu, nv)
    pr = project(pos, method=method)
    xy = pr["coords"]

    if ax is None:
        fig, ax = _new_ax3d(figsize=(7.0, 6.4))
    else:
        fig = ax.figure

    norm = Normalize(*_robust_range(dA), clip=True)
    colors = _MIXED(norm(dA))
    colors[:, 3] = alpha
    ax.scatter(xy[:, 0], xy[:, 1], xy[:, 2], s=size, c=colors, depthshade=False,
               edgecolors="none")

    _bare_3d(ax, title or f"d=2, n={comp.dim} → 3D（{method}，保留能量 {pr['energy']:.1%}）",
             elev=elev, azim=azim)
    if cbar:
        _colorbar(fig, ax, norm, _MIXED, "√det G")
    return fig, ax


def stratified_params(comp, n=2400):
    """在参数矩形格里取分层网格点（格心），d 任意。

    比纯随机采样更适合画图：颜色/位置随参数连续变化，不会变成噪点。
    """
    d = comp.param_dim
    T = comp.period_lattice()
    base = np.array(T, dtype=float) if T is not None else np.full(d, 2 * np.pi)
    m = max(2, int(round(n ** (1.0 / d))))
    axes = [np.linspace(0.0, 1.0, m, endpoint=False) * base[k] for k in range(d)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, d)
    return grid + 0.5 * (base / m)      # 平移到格心，避开边界退化点


def plot_nd_cloud(comp, n=2400, method="pca", ax=None, title=None, alpha=0.85,
                  cbar=True, elev=26, azim=-54, size=4.5, seed=0, color_by="volume"):
    """任意 d 的流形：参数域里分层撒点 → 投影 → 按 √det G（或 |γ′|）着色。

    d = 3 的体、d = 4 的参数网格都能进来 —— 只要参数域是矩形格。
    这是"高维流形影子"的通用入口，代价是失去网格拓扑（点云的顺序不存在了）。
    """
    d = comp.param_dim
    ts = stratified_params(comp, n)
    pos = np.asarray(comp(ts), dtype=float)

    if color_by == "volume":
        vals = volume_element(comp, ts)
        cmap, label = _MIXED, "√det G"
    elif color_by == "speed":
        vals = np.linalg.norm(jacobian(comp, ts), axis=(1, 2)) if d > 0 else np.zeros(n)
        cmap, label = _WARM, "‖J‖_F"
    elif isinstance(color_by, str) and color_by.startswith("coord:"):
        k = int(color_by.split(":", 1)[1])
        vals = pos[:, k]
        cmap, label = _DIV, f"x{k + 1}（环境坐标）"
    else:
        raise ValueError("color_by 只能是 'volume' | 'speed' | 'coord:k'")

    pr = project(pos, method=method)
    xy = pr["coords"]

    if ax is None:
        fig, ax = _new_ax3d(figsize=(7.0, 6.4))
    else:
        fig = ax.figure

    norm = Normalize(*_robust_range(vals), clip=True)
    colors = cmap(norm(vals))
    colors[:, 3] = alpha
    ax.scatter(xy[:, 0], xy[:, 1], xy[:, 2], s=size, c=colors, depthshade=False,
               edgecolors="none")

    _bare_3d(ax, title or f"d={d}, n={comp.dim} → 3D（{method}，保留能量 {pr['energy']:.1%}）",
             elev=elev, azim=azim)
    if cbar:
        _colorbar(fig, ax, norm, cmap, label)
    return fig, ax


def plot_projection_panel(comp, n=1200, methods=("first", "pca", "random"), title=None):
    """同一对象、三种投影并排：看清"投影 = 选择"，选择不同，形状不同。"""
    if getattr(comp, "param_dim", 1) != 1:
        raise ValueError("plot_projection_panel 目前只处理 d = 1 的曲线")

    T = comp.period() if getattr(comp, "period", None) else None
    t = np.linspace(0.0, 2 * np.pi if T is None else T, n)
    pos = np.asarray(comp(t), dtype=float)

    fig = plt.figure(figsize=(4.6 * len(methods), 4.4), dpi=120)
    for i, m in enumerate(methods):
        ax = fig.add_subplot(1, len(methods), i + 1, projection="3d")
        pr = project(pos, method=m)
        xy = pr["coords"]
        ax.plot(xy[:, 0], xy[:, 1], xy[:, 2], color=THEME["accent"], lw=1.3, alpha=0.95)
        _bare_3d(ax, f"{m} · 保留 {pr['energy']:.1%}", elev=20, azim=-48)
    if title:
        fig.suptitle(title, color=THEME["fg"], fontsize=13)
    fig.patch.set_facecolor(THEME["bg"])
    return fig, fig.axes


def plot_intrinsic_spectrum(comp, t=None, n=800, ax=None, title=None):
    """内蕴维数诊断：左=Jacobian 奇异值（逐点），右=点云 PCA 奇异值谱。"""
    d = comp.param_dim
    if t is None:
        T = comp.period_lattice()
        if T is not None:
            t = np.array(T) * 0.37
        else:
            t = np.full(d, 0.7)
    J = jacobian(comp, _as_param(t, d))
    sv_j = np.linalg.svd(J[0], compute_uv=False)

    if d == 1:
        T = comp.period() if getattr(comp, "period", None) else None
        tt = np.linspace(0.0, 2 * np.pi if T is None else T, n)
    else:
        T = comp.period_lattice()
        base = np.array(T) if T is not None else np.full(d, 2 * np.pi)
        rng = np.random.default_rng(0)
        tt = rng.uniform(0.0, 1.0, size=(n, d)) * base
    sv_pc = np.linalg.svd(np.asarray(comp(tt)) - np.mean(np.asarray(comp(tt)), axis=0),
                          compute_uv=False)

    if ax is None:
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.8), dpi=120)
    else:
        fig = ax.figure
        a1, a2 = ax

    for a, sv, lab in ((a1, sv_j, "σ(J) 逐点"), (a2, sv_pc, "点云奇异值")):
        xs = np.arange(1, len(sv) + 1)
        a.bar(xs, sv, color=THEME["cool"][1], width=0.6, alpha=0.9)
        a.set_xlabel("index", color=THEME["muted"])
        a.set_ylabel(lab, color=THEME["muted"])
        a.set_xticks(xs)
        a.set_xticklabels([str(int(x)) for x in xs])
        style_axes_2d(a, lab)
        a.set_aspect("auto")
    a1.set_title(f"rank(J) = {int((sv_j > 1e-9 * sv_j[0]).sum())}  ← 真正的内蕴维数",
                 color=THEME["fg"], fontsize=11)
    a2.set_title(f"线性维数(PCA 95%) = {intrinsic_dimension(np.asarray(comp(tt)))}  ← 会被嵌入抬高",
                 color=THEME["fg"], fontsize=11)
    if title:
        fig.suptitle(title, color=THEME["fg"], fontsize=12)
    fig.patch.set_facecolor(THEME["bg"])
    fig.tight_layout()
    return fig, (a1, a2)


def plot_slice_panels(comp, slices, project_method="pca", n=900, title=None, seed=0):
    """按参数切片并排：每一格是"钉死若干参数后"剩下的子流形。

    关键：所有切片共用**同一个投影基与同一副坐标范围**（基由整个流形的采样点算出）。
    否则每个切片各自 PCA 会各自缩放，看着都一样大，比较就失真了。
    """
    ref = np.asarray(comp(stratified_params(comp, 3000)), dtype=float)
    pr = project(ref, method=project_method, seed=seed)
    basis, center = pr["basis"], pr["center"]
    lim = float(np.max(np.abs(pr["coords"])) * 1.06) or 1.0

    fig, axes = plt.subplots(1, len(slices), subplot_kw={"projection": "3d"},
                             figsize=(3.9 * len(slices), 4.0), dpi=120)
    axes = list(np.atleast_1d(axes))

    for i, fixed in enumerate(slices):
        sub = slice_composition(comp, fixed)
        ax = axes[i]
        if sub.param_dim == 1:
            pos = np.asarray(sub(np.linspace(0.0, 2 * np.pi, n)), dtype=float)
        else:
            pos = np.asarray(sub(stratified_params(sub, n)), dtype=float)
        xy = (pos - center) @ basis.T
        if sub.param_dim == 1:
            ax.plot(xy[:, 0], xy[:, 1], xy[:, 2], color=THEME["accent"], lw=1.6)
        else:
            ax.scatter(xy[:, 0], xy[:, 1], xy[:, 2], s=3.2, color=THEME["accent"],
                       alpha=0.85, depthshade=False, edgecolors="none")
        ax.set_xlim(-lim, lim), ax.set_ylim(-lim, lim), ax.set_zlim(-lim, lim)
        lab = ", ".join(f"t{j}={v:g}" for j, v in fixed.items())
        _bare_3d(ax, f"切片 {lab}", elev=20, azim=-48)

    if title:
        fig.suptitle(title, color=THEME["fg"], fontsize=13)
    fig.patch.set_facecolor(THEME["bg"])
    fig.tight_layout()
    return fig, axes


# ----------------------------------------------------------------------
# 五、四维旋转动画：在 4D 平面里转，投影到 3D 看"影子"怎么变形
# ----------------------------------------------------------------------
def _prepare(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def animate_nd_rotation(points, plane=(0, 3), frames=64, fps=18, path="nd_rotate.gif",
                        dpi=88, color_axis=None, elev=22, azim=-52, focus=None):
    """在 R^n 的 plane 平面里做刚体旋转，再正交投影到前 3 个坐标。

    这就是理解 4D 的标准手段：4D 旋转固定住一个 2-平面，其余方向被"拧"，
    投影出来的影子会不断变形 —— 影子的每一步都是真的，但影子本身不是 4D 物体。
    """
    from matplotlib.animation import FuncAnimation, PillowWriter

    X = np.asarray(points, dtype=float)
    if X.ndim != 2 or X.shape[1] < 3:
        raise ValueError("points 至少要是 (B, 3)")
    n = X.shape[1]
    p, q = int(plane[0]), int(plane[1])
    if not (0 <= p < n and 0 <= q < n and p != q):
        raise ValueError(f"plane 必须是不重复的合法下标，收到 {plane}（n = {n}）")

    path = _prepare(path)
    idx = np.arange(n)
    sc = X[:, (n - 1 if color_axis is None else int(color_axis))]
    lo, hi = float(np.percentile(sc, 2)), float(np.percentile(sc, 98))
    if hi <= lo:
        hi = lo + 1e-12
    norm = Normalize(lo, hi, clip=True)
    colors = _MIXED(norm(sc))
    colors[:, 3] = 0.92

    lim = float(np.max(np.abs(X[:, :3]))) * 1.06
    fig = plt.figure(figsize=(6.0, 5.6), dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    _bare_3d(ax, elev=elev, azim=azim, box=(1, 1, 1))
    if focus is not None:
        ax.set_title(focus, color=THEME["fg"], fontsize=11)
    ax.set_xlim(-lim, lim), ax.set_ylim(-lim, lim), ax.set_zlim(-lim, lim)
    scat = ax.scatter(X[:, 0], X[:, 1], X[:, 2], s=9, c=colors, depthshade=False)

    def update(i):
        th = 2 * np.pi * i / frames
        c, s = np.cos(th), np.sin(th)
        Y = X.copy()
        Y[:, p] = c * X[:, p] - s * X[:, q]
        Y[:, q] = s * X[:, p] + c * X[:, q]
        scat._offsets3d = (Y[:, 0], Y[:, 1], Y[:, 2])
        ax.set_title(f"4D 旋转 {i + 1}/{frames} · 平面 (x{p+1}, x{q+1})", color=THEME["fg"], fontsize=11)
        return (scat,)

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps, blit=False)
    anim.save(str(path), writer=PillowWriter(fps=fps), dpi=dpi)
    plt.close(fig)
    return path
