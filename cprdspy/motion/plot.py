"""plot.py —— motion 内核的可视化：曲线、频谱、原子、曲面。

统一"观星台"深色主题：背景近黑、曲线暖色渐变、辅助信息冷色。
所有函数返回 (fig, ax)，不主动 show —— Jupyter 里会自动内联显示，
脚本里由调用方 show/save。

约定：
    · dim = 2 且 param_dim = 1 → plot_curve / plot_epicycles / plot_spectrum
    · dim = 3 且 param_dim = 2 → plot_surface
    · dim 不符时抛 ValueError，并提示应该用哪个函数
"""

from __future__ import annotations

from io import BytesIO

import numpy as np

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize


__all__ = [
    "THEME",
    "plot_curve",
    "plot_epicycles",
    "plot_atoms",
    "plot_spectrum",
    "plot_surface",
    "plot_knot_3d",
    "plot_error",
    "preview",
]

THEME = {
    "bg": "#0b0e14",
    "panel": "#11151d",
    "fg": "#e8eef7",
    "muted": "#8b98a9",
    "grid": "#1b2330",
    "accent": "#ffd166",
    "warm": ["#ffd166", "#ff9f43", "#ff6b6b", "#c44569"],
    "cool": ["#7ee0ff", "#4dabf7", "#748ffc", "#b197fc"],
}

_WARM = LinearSegmentedColormap.from_list("cpr_warm", ["#a34a6a", "#ff6b6b", "#ff9f43", "#ffd166"])
_COOL = LinearSegmentedColormap.from_list("cpr_cool", ["#41648f", "#4dabf7", "#7ee0ff", "#f2fbff"])
_MIXED = LinearSegmentedColormap.from_list(
    "cpr_mixed", ["#2b3a67", "#3b4b8f", "#7ee0ff", "#ffd166", "#ff6b6b"]
)

_FONTS_READY = False
_CJK_CANDIDATES = [
    "Microsoft YaHei",
    "Microsoft YaHei UI",
    "SimHei",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "PingFang SC",
    "WenQuanYi Zen Hei",
]


def _ensure_fonts():
    """让中文标签能正常渲染（找不到 CJK 字体就退回 DejaVu，中文会变方框）。"""
    global _FONTS_READY
    if _FONTS_READY:
        return
    from matplotlib import font_manager

    available = {f.name for f in font_manager.fontManager.ttflist}
    chosen = [name for name in _CJK_CANDIDATES if name in available]
    if chosen:
        mpl.rcParams["font.sans-serif"] = chosen + ["DejaVu Sans"]
        mpl.rcParams["font.family"] = "sans-serif"
        mpl.rcParams["axes.unicode_minus"] = False
    _FONTS_READY = True


# ----------------------------------------------------------------------
# 基础样式
# ----------------------------------------------------------------------
def _pyplot():
    return plt


def style_axes_2d(ax, title=None):
    _ensure_fonts()
    fig = ax.figure
    fig.patch.set_facecolor(THEME["bg"])
    ax.set_facecolor(THEME["bg"])
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_color(THEME["grid"])
    ax.tick_params(colors=THEME["muted"], labelsize=9, length=3)
    ax.grid(True, color=THEME["grid"], linewidth=0.8, alpha=0.9)
    ax.set_axisbelow(True)
    ax.set_aspect("equal", adjustable="datalim")
    if title:
        ax.set_title(title, color=THEME["fg"], fontsize=12, pad=12)
    return ax


def style_axes_3d(ax, title=None):
    _ensure_fonts()
    fig = ax.figure
    fig.patch.set_facecolor(THEME["bg"])
    ax.set_facecolor(THEME["bg"])
    if title:
        ax.set_title(title, color=THEME["fg"], fontsize=12, pad=8)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.set_pane_color((0.05, 0.06, 0.09, 1.0))
        axis.line.set_color(THEME["grid"])
        axis.label.set_color(THEME["muted"])
        axis._axinfo["grid"]["color"] = (0.11, 0.14, 0.19, 1.0)
        axis._axinfo["grid"]["linewidth"] = 0.6
    ax.tick_params(colors=THEME["muted"], labelsize=8)
    return ax


def _gradient_line(ax, pos, values, cmap, lw=2.4, alpha=1.0, lo=None, hi=None, log=False):
    """按标量值给折线着色。"""
    pts = np.asarray(pos, dtype=float)
    segments = np.stack([pts[:-1], pts[1:]], axis=1)
    values = np.asarray(values, dtype=float)[:-1]
    if lo is None:
        lo = float(np.nanpercentile(values, 2))
    if hi is None:
        hi = float(np.nanpercentile(values, 98))
    if log:
        lo = max(lo, 1e-6)
        hi = max(hi, lo * 1.0001)
        norm = mpl.colors.LogNorm(vmin=lo, vmax=hi)
    else:
        if hi <= lo:
            hi = lo + 1e-12
        norm = Normalize(vmin=lo, vmax=hi, clip=True)
    lc = LineCollection(segments, cmap=cmap, norm=norm, linewidths=lw, alpha=alpha,
                        capstyle="round", joinstyle="round")
    lc.set_array(values)
    ax.add_collection(lc)
    ax.autoscale_view()
    return lc


# ----------------------------------------------------------------------
# 2D：曲线 / 原子 / 频谱
# ----------------------------------------------------------------------
def _domain_of(comp, n):
    """取参数网格：Curve 用自身定义域，转子/组合用闭合周期（不回则 2π）。"""
    if hasattr(comp, "t0") and hasattr(comp, "t1"):
        return np.linspace(comp.t0, comp.t1, n)
    if getattr(comp, "param_dim", 1) != 1:
        return np.linspace(0.0, 2 * np.pi, n)
    period_fn = getattr(comp, "period", None)
    T = period_fn() if period_fn is not None else 2 * np.pi / abs(float(comp.w[0]))
    if T is None:
        T = 2 * np.pi
    return np.linspace(0.0, T, n)


def plot_curve(comp, n=1600, color_by="speed", lw=2.6, ax=None, title=None, cbar=True):
    """画一条 2D 曲线，按速度或曲率着色。

    color_by: "speed" | "curvature" | None
    comp 可以是 MotionRotor / MotionComposition / Curve。
    """
    if comp.dim != 2:
        raise ValueError("plot_curve 只处理 2D；3D 曲面请用 plot_surface")
    if getattr(comp, "param_dim", 1) != 1:
        raise ValueError("plot_curve 只处理 d = 1 的曲线")

    t = _domain_of(comp, n)
    pos = np.asarray(comp(t))
    if pos.ndim == 1:
        pos = pos[None, :]
    if pos.shape[1] != 2:
        raise ValueError("曲线维数不是 2")

    if ax is None:
        fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=120)
    else:
        fig = ax.figure

    if color_by == "speed":
        values = np.linalg.norm(np.asarray(comp.velocity(t)), axis=-1)
        cmap = _WARM
        label = "|γ′|"
    elif color_by == "curvature":
        values = np.asarray(comp.curvature(t), dtype=float)
        label = "κ"
        cmap = _MIXED
    elif color_by is None:
        ax.plot(pos[:, 0], pos[:, 1], color=THEME["accent"], lw=lw)
        values = None
        label = None
    else:
        raise ValueError("color_by 只能是 'speed' | 'curvature' | None")

    lc = None
    if values is not None:
        # 底层柔光，让长曲线在深色背景上"发光"而不是生硬的折线
        ax.plot(pos[:, 0], pos[:, 1], color=cmap(0.5), lw=lw * 3.0, alpha=0.10,
                solid_capstyle="round")
        lc = _gradient_line(ax, pos, values, cmap, lw=lw)
        if cbar:
            sm = mpl.cm.ScalarMappable(norm=lc.norm, cmap=cmap)
            cb = fig.colorbar(sm, ax=ax, fraction=0.04, pad=0.02)
            cb.set_label(label, color=THEME["muted"])
            cb.ax.tick_params(colors=THEME["muted"], labelsize=8)
            if color_by == "curvature":
                cb.ax.yaxis.set_major_formatter(
                    mpl.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
            cb.outline.set_edgecolor(THEME["grid"])

    style_axes_2d(ax, title)
    return fig, ax


def plot_epicycles(comp, t=0.0, n=220, ax=None, title=None, alpha=0.55):
    """在参数 t 处画出整条"本轮链"：每个原子一个椭圆，串起来指向当前点。"""
    if comp.dim != 2 or comp.param_dim != 1:
        raise ValueError("plot_epicycles 需要 2D、d = 1 的组合")

    if ax is None:
        fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=120)
    else:
        fig = ax.figure

    rotors = sorted(comp.rotors, key=lambda r: -r.amplitude())
    theta = np.linspace(0.0, 2 * np.pi, n)

    pos = comp.offset.copy()
    for i, r in enumerate(rotors):
        loop = np.outer(np.cos(theta), r.u) + np.outer(np.sin(theta), r.v)
        color = THEME["warm"][i % len(THEME["warm"])]
        ax.plot(pos[0] + loop[:, 0], pos[1] + loop[:, 1], color=color, lw=1.0, alpha=alpha)
        tip = pos + r(t)
        ax.plot([pos[0], tip[0]], [pos[1], tip[1]], color=color, lw=1.6, alpha=0.95)
        pos = tip

    total = comp(t)
    ax.plot(total[0], total[1], "o", ms=9, color=THEME["fg"], zorder=5)
    ax.plot(total[0], total[1], "o", ms=17, color=THEME["accent"], alpha=0.25, zorder=4)

    style_axes_2d(ax, title)
    return fig, ax


def plot_atoms(comp, n=256, ax=None, title=None, labels=True):
    """把每个原子自己的椭圆轨迹（都以原点为心）画在一张图上。"""
    if comp.dim != 2:
        raise ValueError("plot_atoms 只处理 2D")

    if ax is None:
        fig, ax = plt.subplots(figsize=(6.4, 6.4), dpi=120)
    else:
        fig = ax.figure

    theta = np.linspace(0.0, 2 * np.pi, n)
    for i, r in enumerate(sorted(comp.rotors, key=lambda r: -r.amplitude())):
        loop = np.outer(np.cos(theta), r.u) + np.outer(np.sin(theta), r.v)
        color = THEME["cool"][i % len(THEME["cool"])]
        ax.plot(loop[:, 0], loop[:, 1], color=color, lw=1.8, alpha=0.9)
        a, b = r.semi_axes()
        if labels and i < 6:
            ax.annotate(
                f"ω={tuple(np.round(r.w, 3))}  a={a:.2f} b={b:.2f}",
                xy=(loop[-1, 0], loop[-1, 1]),
                color=THEME["muted"],
                fontsize=8,
                xytext=(4, 4),
                textcoords="offset points",
            )

    style_axes_2d(ax, title)
    return fig, ax


def plot_spectrum(comp, title=None, annotate=True):
    """频谱：左图为复平面上的两个反向圆（C, D），右图为振幅-频率条图。"""
    if comp.param_dim != 1:
        raise ValueError("plot_spectrum 只处理 d = 1")

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.8), dpi=120)

    # 左：复系数圆（仅 2D 有意义）
    if comp.dim == 2:
        theta = np.linspace(0.0, 2 * np.pi, 240)
        for i, r in enumerate(comp.rotors):
            u_c = r.u[0] + 1j * r.u[1]
            v_c = r.v[0] + 1j * r.v[1]
            C = (u_c - 1j * v_c) / 2.0
            D = (u_c + 1j * v_c) / 2.0
            color = THEME["warm"][i % len(THEME["warm"])]
            for amp, ls in ((C, "-"), (D, "--")):
                if abs(amp) < 1e-15:
                    continue
                circ = amp * np.exp(1j * theta)
                left.plot(circ.real, circ.imag, color=color, lw=1.2, ls=ls, alpha=0.85)
                left.plot([amp.real], [amp.imag], "o", ms=4, color=color)
        left.set_aspect("equal", adjustable="datalim")
    else:
        left.text(0.5, 0.5, "non-2D", ha="center", va="center", color=THEME["muted"], transform=left.transAxes)

    style_axes_2d(left, "复平面上的 C / D 圆")
    left.grid(True, color=THEME["grid"], lw=0.7)

    # 右：振幅-频率
    rotors = sorted(comp.rotors, key=lambda r: r.w[0])
    ws = np.array([float(r.w[0]) for r in rotors])
    amps = np.array([r.amplitude() for r in rotors])
    colors = [THEME["accent"] if r.is_circular() else THEME["cool"][1] for r in rotors]
    right.vlines(ws, 0, amps, color=colors, lw=1.4, alpha=0.9)
    right.plot(ws, amps, "o", ms=4, color=THEME["fg"])
    style_axes_2d(right, "σ1（半长轴）按 ω")
    right.set_aspect("auto")
    right.grid(True, axis="y", color=THEME["grid"], lw=0.7)
    right.set_xlabel("ω", color=THEME["muted"])
    right.set_ylabel("σ1", color=THEME["muted"])
    right.set_ylim(0.0, float(amps.max()) * 1.18 if len(amps) else 1.0)

    if annotate:
        for w, a in zip(ws, amps):
            if a > 1e-6:
                right.annotate(f"{a:.2f}", xy=(w, a), xytext=(0, 4), textcoords="offset points",
                               fontsize=8, color=THEME["muted"], ha="center")

    if title:
        fig.suptitle(title, color=THEME["fg"], fontsize=13, y=0.99)
    fig.patch.set_facecolor(THEME["bg"])
    fig.tight_layout()
    return fig, (left, right)


# ----------------------------------------------------------------------
# 3D：曲面
# ----------------------------------------------------------------------
def plot_surface(comp, nu=72, nv=48, ax=None, title=None, cmap=None, show_diagonal=False,
                 alpha=0.98, cbar=True):
    """画 d = 2 的 3D 曲面，面片按面积元 |∂u × ∂v| 着色。"""
    if comp.dim != 3 or comp.param_dim != 2:
        raise ValueError("plot_surface 需要 dim = 3、param_dim = 2 的组合（如 torus）")

    if ax is None:
        fig = plt.figure(figsize=(7.2, 6.6), dpi=120)
        ax = fig.add_subplot(111, projection="3d")
    else:
        fig = ax.figure

    T = comp.period_lattice()
    u0, u1 = (0.0, T[0]) if T is not None else (0.0, 2 * np.pi)
    v0, v1 = (0.0, T[1]) if T is not None else (0.0, 2 * np.pi)
    u = np.linspace(u0, u1, nu)
    v = np.linspace(v0, v1, nv)
    U, V = np.meshgrid(u, v, indexing="ij")
    grid = np.stack([U, V], axis=-1)

    pos = np.asarray(comp(grid))
    tu = np.asarray(comp.partial(grid, 0))
    tv = np.asarray(comp.partial(grid, 1))
    dA = np.linalg.norm(np.cross(tu, tv), axis=-1)

    cmap = cmap or _MIXED
    norm = Normalize(vmin=float(np.nanpercentile(dA, 2)), vmax=float(np.nanpercentile(dA, 98)), clip=True)
    face = cmap(norm(dA))
    face[..., 3] = alpha

    if show_diagonal:
        # 把对角切片（u = v）直接"染"在面片上（仅当参数域正好覆盖一个完整对角时才有意义）
        su = (U - u0) / max(u1 - u0, 1e-12)
        sv = (V - v0) / max(v1 - v0, 1e-12)
        mask = np.abs(su - sv) < 0.012
        face[mask] = mpl.colors.to_rgba(THEME["accent"], alpha)

    ax.plot_surface(
        pos[..., 0], pos[..., 1], pos[..., 2],
        facecolors=face, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False,
    )

    style_axes_3d(ax, title)
    ax.grid(False)
    ax.set_xticks([]), ax.set_yticks([]), ax.set_zticks([])
    ax.set_box_aspect((1, 1, 0.48))
    ax.set_proj_type("ortho")
    ax.view_init(elev=62, azim=-50)
    if cbar:
        sm = mpl.cm.ScalarMappable(norm=norm, cmap=cmap)
        cb = fig.colorbar(sm, ax=ax, fraction=0.022, pad=0.02, shrink=0.62)
        cb.set_label("|∂u × ∂v|", color=THEME["muted"])
        cb.ax.tick_params(colors=THEME["muted"], labelsize=8)
        cb.outline.set_edgecolor(THEME["grid"])
    return fig, ax


def plot_knot_3d(comp, n=1400, ax=None, title=None, shadow=False):
    """画一条 3D 闭曲线（例如环面纽结）。"""
    if comp.dim != 3 or comp.param_dim != 1:
        raise ValueError("plot_knot_3d 需要 dim = 3、param_dim = 1 的曲线")

    if ax is None:
        fig = plt.figure(figsize=(7.2, 6.6), dpi=120)
        ax = fig.add_subplot(111, projection="3d")
    else:
        fig = ax.figure

    pos = np.asarray(comp(_domain_of(comp, n)))
    speed = np.linalg.norm(np.asarray(comp.velocity(_domain_of(comp, n))), axis=-1)

    # 逐段画：3D 的单条折线在自交/贴近相机时会出现"飞线"，分段后由深度排序处理
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    segs = np.stack([pos[:-1], pos[1:]], axis=1)
    lo, hi = float(np.percentile(speed, 5)), float(np.percentile(speed, 95))
    if hi <= lo:
        hi = lo + 1e-12
    lc = Line3DCollection(segs, cmap=_WARM, norm=Normalize(lo, hi, clip=True), linewidths=1.2)
    lc.set_array(speed[:-1])
    ax.add_collection3d(lc)

    if shadow:
        ax.plot(pos[:, 0], pos[:, 1], zdir="z", zs=pos[:, 2].min(),
                color=THEME["grid"], lw=0.8, alpha=0.9)

    style_axes_3d(ax, title)
    ax.grid(False)
    ax.set_xticks([]), ax.set_yticks([]), ax.set_zticks([])
    ax.set_box_aspect((1, 1, 1))
    ax.set_proj_type("ortho")
    # 给相机留出余量：透视投影下贴脸的点会投影出"飞线"
    for getter, setter in ((ax.get_xlim, ax.set_xlim), (ax.get_ylim, ax.set_ylim), (ax.get_zlim, ax.set_zlim)):
        lo, hi = getter()
        span = hi - lo
        setter(lo - 0.08 * span, hi + 0.08 * span)
    ax.view_init(elev=38, azim=-52)
    return fig, ax


# ----------------------------------------------------------------------
# 误差曲线 / GIF 预览
# ----------------------------------------------------------------------
def plot_error(ns, errs, ax=None, title=None, label="ε(N)"):
    """半对数误差曲线：看见指数衰减的"台阶"。"""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6.0, 3.8), dpi=120)
    else:
        fig = ax.figure

    ns = np.asarray(ns, dtype=float)
    errs = np.maximum(np.asarray(errs, dtype=float), 1e-16)
    ax.semilogy(ns, errs, "-o", color=THEME["accent"], lw=1.6, ms=5, mfc=THEME["bg"], mec=THEME["accent"])
    ax.set_xlabel("原子数 N", color=THEME["muted"])
    ax.set_ylabel(label, color=THEME["muted"])
    style_axes_2d(ax, title)
    ax.set_aspect("auto")
    return fig, ax


def preview(gif_path, frame=None):
    """从 GIF 里取一帧静态显示（用于 notebook 里给动画配预览）。"""
    from PIL import Image

    im = Image.open(str(gif_path))
    n = getattr(im, "n_frames", 1)
    idx = n // 2 if frame is None else int(frame)
    im.seek(idx % n)
    rgb = np.asarray(im.convert("RGB"))
    h, w = rgb.shape[:2]
    dpi = 110.0
    fig, ax = plt.subplots(figsize=(w / dpi, h / dpi), dpi=int(dpi))
    ax.imshow(rgb)
    ax.axis("off")
    ax.set_position((0.0, 0.0, 1.0, 1.0))  # 让帧铺满画布，避免四周大片留白
    fig.subplots_adjust(0, 0, 1, 1)
    fig.patch.set_facecolor(THEME["bg"])
    return fig, ax
