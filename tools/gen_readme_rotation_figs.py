"""生成 README 的 rotation 主题配图（暗色发光风）。

运行：
    python tools/gen_readme_rotation_figs.py

输出（docs/images/readme/）：
    hero.png               首页横幅（替换 0.3.6 旧版，标记 v0.3.8）
    rotation-pipeline.png  P1 花瓣 → P2 一圈 → P3 多层
    rotation-gallery.png   五种任意图形各开一朵
    rotation-mounts.png    offset 一个旋钮：星形 / 放射 / 中心汇聚
    rotation-open.png      开放曲线：风车 / 扇面 / 对称花瓣
    rotation-move.png      海龟笔画 → 花瓣 → 花
"""

from __future__ import annotations

import os
import sys

# 始终优先导入仓库内的 cprdspy，而不是 site-packages 里的旧版
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.colors import to_rgb

from cprdspy.CPR_matplotlib.Flowers.flower import oval_petal_beta
from cprdspy.CPR_matplotlib.rotation import (
    shape_flowers,
    shape_from_move,
    shape_petal,
    shape_reg_ratio,
    move_strokes,
)

plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "figure.dpi": 150,
    }
)

OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "docs",
    "images",
    "readme",
)
os.makedirs(OUT, exist_ok=True)

BG = "#080c14"
INK = "#eaf0f8"
MUTED = "#7f8ea3"
FAINT = "#4a5a70"
ACCENT = "#4cc9f0"


# --------------------------------------------------------------------------
# 绘制小工具
# --------------------------------------------------------------------------


def new_fig(ncols, w, h, **kw):
    fig, axes = plt.subplots(1, ncols, figsize=(w, h), facecolor=BG, **kw)
    if ncols == 1:
        axes = [axes]
    return fig, axes


def style_ax(ax):
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.set_box_aspect(1)
    ax.axis("off")


def backdrop(ax, color="#1d3f74", strength=0.34, radius=1.0):
    """花心背后的一团柔光，让线条"浮"在暗场里。"""
    n = 300
    g = np.linspace(-1.45, 1.45, n)
    X, Y = np.meshgrid(g, g)
    d = np.hypot(X, Y) / (radius * 1.45)
    alpha = np.clip(1.0 - d, 0.0, 1.0) ** 2.4 * strength
    rgba = np.zeros((n, n, 4))
    rgba[..., :3] = to_rgb(color)
    rgba[..., 3] = alpha
    ax.imshow(
        rgba,
        extent=[g[0], g[-1], g[0], g[-1]],
        origin="lower",
        interpolation="bilinear",
        zorder=0,
    )


def _glow(ax, paths, color, lw=1.0, alpha=0.9, z=3):
    """三层光晕 + 一条亮芯。"""
    for mult, a in ((7.0, 0.05), (3.6, 0.09), (1.9, 0.16)):
        ax.add_collection(
            LineCollection(
                paths,
                colors=color,
                linewidths=lw * mult,
                alpha=alpha * a,
                zorder=z - 1,
                capstyle="round",
                joinstyle="round",
            )
        )
    ax.add_collection(
        LineCollection(
            paths,
            colors=color,
            linewidths=lw,
            alpha=alpha,
            zorder=z,
            capstyle="round",
            joinstyle="round",
        )
    )
    ax.add_collection(
        LineCollection(
            paths,
            colors="#ffffff",
            linewidths=max(lw * 0.45, 0.35),
            alpha=alpha * 0.35,
            zorder=z + 1,
            capstyle="round",
            joinstyle="round",
        )
    )


def flower(ax, shape, N, M, colors, *, offset=0.0, ratio=None,
           fill_alpha=0.16, lw=0.9, z=3):
    """按"大层先画、小层叠上"的顺序手绘一朵发光花。"""
    arr = shape_flowers(shape, N=N, M=M, ratio=ratio, offset=offset, plot=False)
    M_, N_, K_, _ = arr.shape
    if not isinstance(colors, (list, tuple)):
        colors = [colors] * M_
    for j in range(M_ - 1, -1, -1):
        polys = arr[j]
        color = colors[j % len(colors)]
        if fill_alpha > 0.0:
            ax.add_collection(
                PolyCollection(
                    polys,
                    facecolors=color,
                    edgecolors="none",
                    alpha=fill_alpha,
                    zorder=z - 2,
                )
            )
        paths = np.concatenate([polys, polys[:, :1]], axis=1)
        _glow(ax, paths, color, lw=lw, z=z + (M_ - 1 - j))
    return arr


def core(ax, color="#fff6d5", size=6.0):
    ax.scatter([0], [0], s=size * 6, c=color, alpha=0.16, linewidths=0, zorder=9)
    ax.scatter([0], [0], s=size * 2.2, c=color, alpha=0.32, linewidths=0, zorder=9)
    ax.scatter([0], [0], s=size, c="#ffffff", alpha=0.95, linewidths=0, zorder=10)


def frame(ax, arr, pad=1.08):
    ext = float(np.abs(arr).max()) * pad
    ax.set_xlim(-ext, ext)
    ax.set_ylim(-ext, ext)


def caption(ax, title, sub=None):
    ax.set_title(title, color=INK, fontsize=10.5, pad=12, fontweight="medium")
    if sub:
        ax.text(
            0.5,
            -0.045,
            sub,
            transform=ax.transAxes,
            ha="center",
            va="top",
            color=MUTED,
            fontsize=8.5,
        )


def save(fig, name, dpi=170):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=dpi, facecolor=BG, bbox_inches="tight", pad_inches=0.28)
    plt.close(fig)
    print("saved", path)
    return path


# --------------------------------------------------------------------------
# 形状工厂
# --------------------------------------------------------------------------


def lens(a=2.0, b=1.0, d=0.5, m=1200):
    """椭圆透镜：两个全等椭圆之交。"""
    beta = oval_petal_beta(b, d)
    t_up = np.linspace(np.pi / 2 - beta, np.pi / 2 + beta, m)
    t_dn = np.linspace(3 * np.pi / 2 - beta, 3 * np.pi / 2 + beta, m)
    up = np.stack([a * np.cos(t_up), b * np.sin(t_up) - d / 2], axis=-1)
    dn = np.stack([a * np.cos(t_dn), b * np.sin(t_dn) + d / 2], axis=-1)
    return np.vstack([up, dn[::-1]])


def superellipse_lens(p=2.5, q=1.5, a=2.0, b=1.0, d=0.5, m=1200):
    t0 = np.arcsin((d / (2 * b)) ** (q / 2))
    t = np.linspace(t0, np.pi - t0, m)
    x = a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / p)
    y = d / 2 - b * np.abs(np.sin(t)) ** (2 / q)
    arc = np.stack([x, y], axis=-1)
    return np.vstack([arc, arc[::-1] * np.array([1.0, -1.0])])


def heart(t):
    x = 16.0 * np.sin(t) ** 3
    y = 13.0 * np.cos(t) - 5.0 * np.cos(2 * t) - 2.0 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x, y], axis=-1) / 16.0


def leaf(t):
    return np.stack([t, 0.95 * np.sin(t) * (1.0 - 0.35 * np.cos(t))], axis=-1)


def rose_curve(k=3, base=0.55, amp=0.45, m=1600):
    t = np.linspace(0.0, 2.0 * np.pi, m, endpoint=False)
    r = base + amp * np.cos(k * t)
    return np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)


def cycloid_arch(m=1600):
    t = np.linspace(0.0, 2.0 * np.pi, m)
    return np.stack([t - np.sin(t), 1.0 - np.cos(t)], axis=-1)


# 海龟花瓣：只用 circle / forward / left 三个命令
def turtle_leaf(m):
    m.circle(45, 90)
    m.forward(30)
    m.left(90)
    m.circle(60, 120)


# --------------------------------------------------------------------------
# 图 0：hero 横幅
# --------------------------------------------------------------------------


def fig_hero():
    fig = plt.figure(figsize=(12.8, 5.0), facecolor=BG)
    ax = fig.add_axes([0.545, 0.04, 0.44, 0.92])
    style_ax(ax)
    backdrop(ax, "#1f4d8f", strength=0.45, radius=1.15)

    t = np.linspace(0.0, 2.0 * np.pi, 2400)
    petal = shape_petal(heart(t), center="centroid", n=900)
    arr = flower(
        ax,
        petal,
        N=11,
        M=4,
        colors=["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"],
        fill_alpha=0.13,
        lw=1.0,
    )
    core(ax, "#ffe8a3", 8.0)
    frame(ax, arr, pad=1.05)

    fig.text(0.075, 0.745, "cprdspy", color=INK, fontsize=58, fontweight="bold",
             va="center", family="DejaVu Sans")
    fig.text(0.078, 0.545, "圈 · 点 · 圆", color=ACCENT, fontsize=23, va="center")
    fig.patches.append(
        plt.Rectangle((0.079, 0.47), 0.115, 0.004, transform=fig.transFigure,
                      color=ACCENT, alpha=0.65, figure=fig)
    )
    fig.text(0.078, 0.405, "用旋转，生成几何；用公式，点亮艺术。",
             color="#a9b8cb", fontsize=13.5, va="center")
    fig.text(0.078, 0.295, "一句话，把任意图形转成一朵花。",
             color=MUTED, fontsize=11.5, va="center")
    fig.text(0.078, 0.175,
             "v0.3.8   ·   rotation   ·   move   ·   rotor   ·   motion",
             color=FAINT, fontsize=9.5, va="center", family="DejaVu Sans")

    save(fig, "hero.png", dpi=170)


# --------------------------------------------------------------------------
# 图 1：管线 P1 → P2 → P3
# --------------------------------------------------------------------------


def fig_pipeline():
    source = leaf(np.linspace(0.0, np.pi, 600))
    petal = shape_petal(source, symmetrize=True, n=900)
    ratio = shape_reg_ratio(petal, N=9)

    fig, axes = new_fig(4, 14.6, 4.0)
    for ax in axes:
        style_ax(ax)

    # ① 原始开放曲线
    ax = axes[0]
    ax.plot(*source.T, color="#ff8c42", lw=2.0, solid_capstyle="round", zorder=3)
    ax.plot(*source.T, color="#ff8c42", lw=6.0, alpha=0.10, zorder=2)
    ax.plot(*source[:1].T, "o", color=BG, ms=5, mec="#ff8c42", mew=1.2, zorder=4)
    ax.set_xlim(-0.7, 3.8)
    ax.set_ylim(-2.25, 2.25)
    caption(ax, "① 任意图形", "一行点集 / 参数曲线 / 海龟轨迹")

    # ② P1：单位花瓣
    ax = axes[1]
    ax.fill(*petal.pts.T, color="#4cc9f0", alpha=0.16, zorder=2)
    _glow(ax, [np.vstack([petal.pts, petal.pts[:1]])], "#4cc9f0", lw=1.4)
    ax.plot(*petal.tip, "o", color="#ffd166", ms=5, zorder=5)
    ax.annotate("tip = (1, 0)", xy=petal.tip, xytext=(0.52, 0.9),
                textcoords="axes fraction", color="#ffd166", fontsize=8.5,
                arrowprops=dict(arrowstyle="->", color="#ffd166", lw=0.9,
                                connectionstyle="arc3,rad=0.25"))
    frame(ax, petal.pts, pad=1.18)
    caption(ax, "② shape_petal", "P1：闭合 · 逆时针 · 定心 · 单位化")

    # ③ P2：一圈
    ax = axes[2]
    arr = flower(ax, petal, N=9, M=1, colors="#4cc9f0", fill_alpha=0.10, lw=0.9)
    core(ax, "#bfe9ff", 4.5)
    frame(ax, arr, pad=1.12)
    caption(ax, "③ shape_orbit", f"P2：绕原点均布 N=9，天然闭合")

    # ④ P3：多层
    ax = axes[3]
    arr = flower(
        ax, petal, N=9, M=4,
        colors=["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"],
        ratio=ratio, fill_alpha=0.12, lw=1.0,
    )
    core(ax, "#ffe8a3", 5.5)
    frame(ax, arr, pad=1.10)
    caption(ax, "④ shape_flowers", f"P3：N=9 × M=4，ratio={ratio:.3f} 自动咬合")

    save(fig, "rotation-pipeline.png")


# --------------------------------------------------------------------------
# 图 2：任意图形画廊
# --------------------------------------------------------------------------


def fig_gallery():
    t = np.linspace(0.0, 2.0 * np.pi, 2400)
    specs = [
        ("心形", shape_petal(heart(t), center="centroid", n=900), 8, 3,
         ["#fff3b0", "#f72585", "#7b2cbf"]),
        ("超椭圆尖瓣", shape_petal(superellipse_lens(4.0, 1.2), n=900), 6, 3,
         ["#fff3b0", "#ff9f1c", "#e76f51"]),
        ("叶子曲线 + 对称", shape_petal(leaf(np.linspace(0.0, np.pi, 1500)),
                                       symmetrize=True, n=900), 9, 3,
         ["#eafff9", "#2ec4b6", "#0f766e"]),
        ("玫瑰曲线（3 瓣）", shape_petal(rose_curve(3), n=900), 6, 3,
         ["#ffe5f1", "#f72585", "#7209b7"]),
        ("摆线拱 + 对称", shape_petal(cycloid_arch(), symmetrize=True, n=900),
         7, 3, ["#e0f0ff", "#4cc9f0", "#2563eb"]),
    ]

    fig, axes = new_fig(5, 16.8, 3.7)
    for ax, (name, sh, N, M, colors) in zip(axes, specs):
        style_ax(ax)
        backdrop(ax, "#24406e", strength=0.26)
        ratio = shape_reg_ratio(sh, N)
        arr = flower(ax, sh, N=N, M=M, colors=colors, ratio=ratio,
                     fill_alpha=0.13, lw=0.85)
        core(ax, colors[0], 4.2)
        frame(ax, arr, pad=1.08)
        caption(ax, name, f"N={N} · M={M} · ratio={ratio:.2f}")

    save(fig, "rotation-gallery.png")


# --------------------------------------------------------------------------
# 图 3：offset 三种挂载
# --------------------------------------------------------------------------


def fig_mounts():
    sh = shape_petal(lens(), n=1200)
    cases = [
        ("星形  offset = 0", 0.0, ["#dff6ff", "#4cc9f0", "#2563eb"]),
        ("放射  offset = 0.5", 0.5, ["#fff3b0", "#ffb703", "#e76f51"]),
        ("中心汇聚  offset = 1.0", 1.0, ["#ffe5f1", "#f72585", "#7209b7"]),
    ]

    fig, axes = new_fig(3, 12.6, 4.4)
    for ax, (title, offset, colors) in zip(axes, cases):
        style_ax(ax)
        backdrop(ax, "#24406e", strength=0.26)
        ratio = shape_reg_ratio(sh, N=6, offset=offset)
        arr = flower(ax, sh, N=6, M=2, colors=colors, offset=offset,
                     ratio=ratio, fill_alpha=0.14, lw=1.0)
        core(ax, colors[0], 5.0)
        frame(ax, arr, pad=1.10)
        caption(ax, title, f"ratio = {ratio:.4f}（自动咬合）")

    save(fig, "rotation-mounts.png")


# --------------------------------------------------------------------------
# 图 4：开放曲线
# --------------------------------------------------------------------------


def fig_open():
    t = np.linspace(0.0, 4.0, 1500)
    r = 0.18 + 0.22 * t
    coil = np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)
    open_sh = shape_petal(coil, closed=False, n=900)
    sym_sh = shape_petal(coil, symmetrize=True, center="bbox", n=900)
    ratio_open = shape_reg_ratio(open_sh, 6)

    fig, axes = new_fig(4, 14.6, 4.0)
    for ax in axes:
        style_ax(ax)

    ax = axes[0]
    ax.plot(*coil.T, color="#ff8c42", lw=1.8, solid_capstyle="round", zorder=3)
    ax.plot(*coil.T, color="#ff8c42", lw=6.0, alpha=0.09, zorder=2)
    ax.plot(*coil[:1].T, "o", color=BG, ms=5, mec="#ff8c42", mew=1.2, zorder=4)
    ax.set_xlim(-1.3, 1.3)
    ax.set_ylim(-1.3, 1.3)
    caption(ax, "① 原始开放螺旋", "空心点 = 起点")

    ax = axes[1]
    arr = flower(ax, open_sh, N=6, M=1, colors="#f4a261", fill_alpha=0.0, lw=1.1)
    frame(ax, arr, pad=1.12)
    caption(ax, "② closed=False → 风车", "不补首尾弦，旋转一圈即扇面")

    ax = axes[2]
    arr = flower(ax, open_sh, N=6, M=2, colors=["#fff3b0", "#e76f51"],
                 ratio=ratio_open, fill_alpha=0.10, lw=1.0)
    core(ax, "#ffd8b0", 3.8)
    frame(ax, arr, pad=1.10)
    caption(ax, "③ 多层风车 + 填充", f"ratio={ratio_open:.3f}（按开放边界求交）")

    ax = axes[3]
    arr = flower(ax, sym_sh, N=6, M=2, colors=["#eafff9", "#2a9d8f"],
                 ratio=shape_reg_ratio(sym_sh, 6), fill_alpha=0.07, lw=1.0)
    core(ax, "#d9fff4", 3.8)
    frame(ax, arr, pad=1.10)
    caption(ax, "④ symmetrize=True → 花瓣", "同一条曲线，镜像成闭合对称花瓣")

    save(fig, "rotation-open.png")


# --------------------------------------------------------------------------
# 图 5：海龟桥接
# --------------------------------------------------------------------------


def fig_move():
    strokes = move_strokes(turtle_leaf)
    stroke = max(strokes, key=len)
    petal = shape_from_move(turtle_leaf, symmetrize=True, n=900)
    ratio = shape_reg_ratio(petal, 8)

    fig, axes = new_fig(3, 12.6, 4.2)
    for ax in axes:
        style_ax(ax)

    ax = axes[0]
    ax.plot(*stroke.T, color="#4cc9f0", lw=1.8, solid_capstyle="round", zorder=3)
    ax.plot(*stroke.T, color="#4cc9f0", lw=6.0, alpha=0.09, zorder=2)
    ax.plot(*stroke[:1].T, "o", color=BG, ms=5, mec="#4cc9f0", mew=1.2, zorder=4)
    ext = float(np.abs(stroke).max()) * 1.12
    ax.set_xlim(-ext, ext)
    ax.set_ylim(-ext, ext)
    caption(ax, "① 海龟命令画的笔画", "forward / left / circle，一笔")

    ax = axes[1]
    ax.fill(*petal.pts.T, color="#2a9d8f", alpha=0.16, zorder=2)
    _glow(ax, [np.vstack([petal.pts, petal.pts[:1]])], "#2a9d8f", lw=1.3)
    frame(ax, petal.pts, pad=1.16)
    caption(ax, "② shape_from_move", "抬笔跳转不会被记成顶点")

    ax = axes[2]
    arr = flower(ax, petal, N=8, M=3, colors=["#eafff9", "#2ec4b6", "#1d6fa5"],
                 ratio=ratio, fill_alpha=0.13, lw=0.95)
    core(ax, "#d9fff4", 4.5)
    frame(ax, arr, pad=1.08)
    caption(ax, "③ 直接开成一朵花", f"N=8 × M=3，ratio={ratio:.3f}")

    save(fig, "rotation-move.png")


if __name__ == "__main__":
    fig_hero()
    fig_pipeline()
    fig_gallery()
    fig_mounts()
    fig_open()
    fig_move()
    print("all figures written to", OUT)
