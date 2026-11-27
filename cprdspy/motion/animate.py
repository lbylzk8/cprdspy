"""animate.py —— 动画层：本轮链 / 沿曲线运动 / 逐原子逼近 / 旋转曲面。

全部输出 GIF（PillowWriter），不依赖 ffmpeg。
每个函数返回保存路径，并保证：
    · 有暗色背景与固定视野（不会随帧抖动）；
    · 帧率、尺寸可调，默认足够小（< 6 MB）以便直接塞进 notebook 或聊天窗口。
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D

from .plot import THEME, _WARM, style_axes_2d, style_axes_3d


__all__ = ["animate_chain", "animate_curve", "animate_decompose", "animate_surface"]


def _prepare(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _save(anim, path, fps, dpi):
    anim.save(str(path), writer=PillowWriter(fps=fps), dpi=dpi)
    plt.close(anim._fig)
    return path


def _curve_domain(comp):
    if getattr(comp, "param_dim", 1) != 1:
        raise ValueError("动画只处理 d = 1 的曲线")
    period_fn = getattr(comp, "period", None)
    T = period_fn() if period_fn is not None else 2 * np.pi / abs(float(comp.w[0]))
    return 2 * np.pi if T is None else T


def _common_period(*periods):
    """多个周期的公共周期（按 2π 的有理倍数近似，用来把对角切片画成闭合纽结）。"""
    from fractions import Fraction
    from math import gcd

    fr = [Fraction(float(p) / (2 * np.pi)).limit_denominator(64) for p in periods]
    num = 1
    for f in fr:
        num = num * f.numerator // gcd(num, f.numerator)
    den = fr[0].denominator
    for f in fr[1:]:
        den = gcd(den, f.denominator)
    return 2 * np.pi * num / den


# ----------------------------------------------------------------------
def animate_chain(comp, frames=110, fps=25, path="chain.gif", dpi=95, tips=280):
    """经典"本轮链"动画：椭圆逐个套娃，笔尖画出整条曲线。"""
    if comp.dim != 2:
        raise ValueError("animate_chain 只处理 2D")

    path = _prepare(path)
    T = _curve_domain(comp)

    t_full = np.linspace(0.0, T, 1400)
    pos_full = np.asarray(comp(t_full))
    pad = 0.10 * max(np.ptp(pos_full[:, 0]), np.ptp(pos_full[:, 1]))
    xmid = 0.5 * (pos_full[:, 0].min() + pos_full[:, 0].max())
    ymid = 0.5 * (pos_full[:, 1].min() + pos_full[:, 1].max())
    half = 0.5 * max(np.ptp(pos_full[:, 0]), np.ptp(pos_full[:, 1])) + pad

    fig, ax = plt.subplots(figsize=(5.8, 5.8), dpi=dpi)
    style_axes_2d(ax)
    ax.set_xlim(xmid - half, xmid + half)
    ax.set_ylim(ymid - half, ymid + half)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)

    rotors = sorted(comp.rotors, key=lambda r: -r.amplitude())
    theta = np.linspace(0.0, 2 * np.pi, tips)
    ellipses, spokes = [], []
    for i, r in enumerate(rotors):
        color = THEME["warm"][i % len(THEME["warm"])]
        ellipses.append(Line2D([], [], color=color, lw=1.0, alpha=0.55))
        spokes.append(Line2D([], [], color=color, lw=1.5, alpha=0.95))
        ax.add_line(ellipses[-1])
        ax.add_line(spokes[-1])

    trail = Line2D([], [], color=THEME["accent"], lw=2.2)
    ax.add_line(trail)
    spot = Line2D([], [], color=THEME["fg"], marker="o", ms=6, ls="")
    ax.add_line(spot)
    halo = Line2D([], [], color=THEME["accent"], marker="o", ms=13, ls="", alpha=0.28)
    ax.add_line(halo)
    label = ax.text(0.02, 0.98, "", transform=ax.transAxes, color=THEME["muted"],
                    fontsize=8, va="top")

    def update(i):
        t = t_full[int(i * (len(t_full) - 1) / (frames - 1))]
        pos = comp.offset.copy()
        for r, ell, spk in zip(rotors, ellipses, spokes):
            loop = np.outer(np.cos(theta), r.u) + np.outer(np.sin(theta), r.v)
            ell.set_data(pos[0] + loop[:, 0], pos[1] + loop[:, 1])
            tip = pos + r(t)
            spk.set_data([pos[0], tip[0]], [pos[1], tip[1]])
            pos = tip
        k = int(i * (len(t_full) - 1) / (frames - 1)) + 1
        trail.set_data(pos_full[:k, 0], pos_full[:k, 1])
        spot.set_data([pos[0]], [pos[1]])
        halo.set_data([pos[0]], [pos[1]])
        label.set_text(f"t = {t:6.3f}    n = {len(rotors)}")
        return ellipses + spokes + [trail, spot, halo, label]

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps, blit=False)
    return _save(anim, path, fps, dpi)


# ----------------------------------------------------------------------
def animate_curve(comp, frames=110, fps=25, path="curve.gif", dpi=95, trail=True):
    """沿曲线运动的点：亮点 + 拖尾 + 速度方向。"""
    if comp.dim != 2:
        raise ValueError("animate_curve 只处理 2D")

    path = _prepare(path)
    T = _curve_domain(comp)

    t_full = np.linspace(0.0, T, 1600)
    pos_full = np.asarray(comp(t_full))
    v_full = np.asarray(comp.velocity(t_full))
    pad = 0.12 * max(np.ptp(pos_full[:, 0]), np.ptp(pos_full[:, 1]))
    xmid = 0.5 * (pos_full[:, 0].min() + pos_full[:, 0].max())
    ymid = 0.5 * (pos_full[:, 1].min() + pos_full[:, 1].max())
    half = 0.5 * max(np.ptp(pos_full[:, 0]), np.ptp(pos_full[:, 1])) + pad

    fig, ax = plt.subplots(figsize=(5.8, 5.8), dpi=dpi)
    style_axes_2d(ax)
    ax.set_xlim(xmid - half, xmid + half)
    ax.set_ylim(ymid - half, ymid + half)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)

    ax.plot(pos_full[:, 0], pos_full[:, 1], color=THEME["grid"], lw=1.0)
    trace = Line2D([], [], color=THEME["warm"][2], lw=2.4)
    ax.add_line(trace)
    dot = Line2D([], [], color=THEME["fg"], marker="o", ms=7, ls="")
    ax.add_line(dot)
    arrow = ax.annotate("", xy=(0, 0), xytext=(0, 0),
                        arrowprops=dict(arrowstyle="-|>", color=THEME["accent"], lw=1.8))

    def update(i):
        k = int(i * (len(t_full) - 1) / (frames - 1))
        if trail:
            trace.set_data(pos_full[: k + 1, 0], pos_full[: k + 1, 1])
        dot.set_data([pos_full[k, 0]], [pos_full[k, 1]])
        v = v_full[k]
        nv = np.linalg.norm(v)
        if nv > 1e-12:
            arrow.set_position((pos_full[k, 0], pos_full[k, 1]))
            arrow.xy = (pos_full[k, 0] + 0.35 * v[0] / nv, pos_full[k, 1] + 0.35 * v[1] / nv)
        return [trace, dot]

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps, blit=False)
    return _save(anim, path, fps, dpi)


# ----------------------------------------------------------------------
def animate_decompose(samples, comp=None, frames=40, fps=12, path="decompose.gif", dpi=95):
    """逐原子逼近：N 从 1 涨到全量，目标形状用虚线做参照。"""
    from .decompose import decompose

    path = _prepare(path)
    samples = np.asarray(samples)
    if np.iscomplexobj(samples):
        target = np.column_stack([samples.real, samples.imag])
    else:
        target = samples

    if comp is None:
        comp = decompose(samples)
    rotors = sorted(comp.rotors, key=lambda r: -r.amplitude())
    n_total = len(rotors)

    # 目标采样时刻：均匀一个周期
    M = target.shape[0]
    t = np.arange(M) * 2 * np.pi / M

    pad = 0.10 * max(np.ptp(target[:, 0]), np.ptp(target[:, 1]))
    xmid = 0.5 * (target[:, 0].min() + target[:, 0].max())
    ymid = 0.5 * (target[:, 1].min() + target[:, 1].max())
    half = 0.5 * max(np.ptp(target[:, 0]), np.ptp(target[:, 1])) + pad

    fig, ax = plt.subplots(figsize=(5.8, 5.8), dpi=dpi)
    style_axes_2d(ax)
    ax.set_xlim(xmid - half, xmid + half)
    ax.set_ylim(ymid - half, ymid + half)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)
    ax.plot(target[:, 0], target[:, 1], color=THEME["muted"], lw=1.0, ls="--", alpha=0.6)

    line = Line2D([], [], color=THEME["accent"], lw=2.2)
    ax.add_line(line)
    head = Line2D([], [], color=THEME["fg"], marker="o", ms=6, ls="")
    ax.add_line(head)
    label = ax.text(0.02, 0.98, "", transform=ax.transAxes, color=THEME["fg"],
                    fontsize=9, va="top")

    ks = np.unique(np.clip(np.round(np.geomspace(1, n_total, frames)).astype(int), 1, n_total))
    frames = len(ks)

    def update(i):
        k = int(ks[i])
        partial = rotors[:k]
        pos = comp.offset.copy()
        for r in partial:
            pos = pos + np.asarray(r(t))
        line.set_data(pos[:, 0], pos[:, 1])
        head.set_data([pos[0, 0]], [pos[0, 1]])
        label.set_text(f"N = {k} / {n_total}")
        return [line, head, label]

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps, blit=False)
    return _save(anim, path, fps, dpi)


# ----------------------------------------------------------------------
def animate_surface(comp, frames=60, fps=18, path="surface.gif", dpi=90, elev=26):
    """旋转的 3D 曲面（一次建面，只转视角）。"""
    if comp.dim != 3 or comp.param_dim != 2:
        raise ValueError("animate_surface 需要 dim = 3、param_dim = 2")

    path = _prepare(path)
    from .plot import _MIXED

    T = comp.period_lattice()
    u0, u1 = (0.0, T[0]) if T is not None else (0.0, 2 * np.pi)
    v0, v1 = (0.0, T[1]) if T is not None else (0.0, 2 * np.pi)
    nu, nv = 96, 60
    U, V = np.meshgrid(np.linspace(u0, u1, nu), np.linspace(v0, v1, nv), indexing="ij")
    grid = np.stack([U, V], axis=-1)
    pos = np.asarray(comp(grid))

    # 按"高度"着色：低处深蓝、高处暖金，转动时能看清管的上下两侧
    z = pos[..., 2]
    lo, hi = float(np.nanpercentile(z, 1)), float(np.nanpercentile(z, 99))
    if hi <= lo:
        hi = lo + 1e-12
    face = _MIXED(Normalize(lo, hi, clip=True)(z))
    face[..., 3] = 1.0

    fig = plt.figure(figsize=(6.0, 5.6), dpi=dpi)
    ax = fig.add_subplot(111, projection="3d")
    ax.computed_zorder = False          # 手动定序，免得曲面把纽结线盖掉
    style_axes_3d(ax)
    ax.plot_surface(pos[..., 0], pos[..., 1], pos[..., 2], facecolors=face,
                    rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False,
                    zorder=0)
    t = np.linspace(0.0, _common_period(u1, v1), 1600)
    diag = np.asarray(comp(np.column_stack([t, t])))
    ax.plot(diag[:, 0], diag[:, 1], diag[:, 2], color=THEME["accent"], lw=1.5, zorder=6)
    ax.set_box_aspect((1, 1, 0.55))
    ax.set_proj_type("ortho")
    ax.set_axis_off()

    def update(i):
        ax.view_init(elev=elev, azim=-60 + 360.0 * i / frames)
        return []

    anim = FuncAnimation(fig, update, frames=frames, interval=1000 / fps, blit=False)
    return _save(anim, path, fps, dpi)
