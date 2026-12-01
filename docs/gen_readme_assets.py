"""Generate README assets for cprdspy — dark observatory theme.

Run:  python docs/gen_readme_assets.py
Output: docs/images/readme/*.png
"""

import os
import sys

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from cprdspy import (  # noqa: E402
    make_rotor,
    rotor_plot_mpl,
    rotor_trace,
    rotor_trace_nd,
)
from cprdspy.motion_rotor import HybridAtom, rose as hybrid_rose, spiral as hybrid_spiral  # noqa: E402
from cprdspy.CPR_matplotlib import (  # noqa: E402
    arc_rotate,
    concentric_ellipse,
    draw_dots,
    draw_metatron_cube,
    flowers,
    flowers_any,
    flowers_any_fill,
    flowers_any_rot,
    flowers_fill,
    n_dots,
    nSpiral,
    stars,
    wave_ari,
)
from cprdspy.motion import epitrochoid, lima_con, lissajous, rose, torus_knot  # noqa: E402
from cprdspy.motion.plot import plot_curve, plot_knot_3d, style_axes_3d  # noqa: E402

BG = "#0b0e14"
PANEL = "#11151d"
FG = "#e8eef7"
MUTED = "#8b98a9"
GRID = "#1b2330"
ACCENT = "#ffd166"

WARM = ["#ffd166", "#ff9f43", "#ff6b6b", "#c44569"]
COOL = ["#7ee0ff", "#4dabf7", "#748ffc", "#b197fc"]
MIX = ["#7ee0ff", "#4dabf7", "#b197fc", "#ffd166", "#ff9f43", "#ff6b6b"]

OUT = os.path.join(ROOT, "docs", "images", "readme")
os.makedirs(OUT, exist_ok=True)

CJK = "Microsoft YaHei"


def save(fig, name, dpi=120):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=dpi, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("saved", path)


def dark_axes(ax, title=None):
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(True, color=GRID, linewidth=0.7, alpha=0.9)
    ax.set_axisbelow(True)
    if title:
        ax.set_title(title, color=FG, fontsize=12, pad=10)


# ----------------------------------------------------------------------
# 1. hero banner
# ----------------------------------------------------------------------
def make_hero():
    W, H = 1920, 760
    fig = plt.figure(figsize=(W / 120, H / 120), dpi=120)
    fig.patch.set_facecolor(BG)

    # radial glow behind the mandala
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    cx, cy = 0.74 * W, 0.52 * H
    rr = np.sqrt(((xx - cx) / (0.55 * W)) ** 2 + ((yy - cy) / (0.55 * H)) ** 2)
    glow = np.exp(-(rr**2) * 2.2)[..., None]
    base = np.array([11, 14, 20], dtype=float)
    tint = np.array([26, 40, 66], dtype=float)
    img = base + glow * (tint - base)
    fig.figimage(np.clip(img, 0, 255).astype(np.uint8), xo=0, yo=0, zorder=0)

    # mandala
    ax = fig.add_axes([0.55, 0.10, 0.42, 0.80], zorder=1)
    ax.set_facecolor("none")
    ax.set_xlim(-2.75, 2.75)
    ax.set_ylim(-2.75, 2.75)
    ax.set_aspect("equal")
    ax.axis("off")

    # faint orbit rings
    for radius, alpha in ((2.55, 0.16), (2.72, 0.08)):
        t = np.linspace(0, 2 * np.pi, 720)
        ax.plot(radius * np.cos(t), radius * np.sin(t), color=MUTED,
                lw=0.6, alpha=alpha)

    flowers_fill(
        R=1, r=1, n=6, ratio=1.2, M=2, N=6,
        colors=["#ff6b6b", "#ffd166"],
        fill_colors=["#ff6b6b", "#ffd166"],
        fill_alpha=0.10, linewidth=1.0, alpha=0.95, ax=ax,
    )

    layer_colors = ["#ffd166", "#ff9f43", "#ff6b6b", "#b197fc", "#7ee0ff"]
    for j, color in enumerate(layer_colors):
        scale = 1.2 ** j
        flowers(R=scale, r=scale, n=6, ratio=1.0, M=1, N=16,
                theta=j * np.pi / 16, color=color, alpha=0.95,
                linewidth=0.9, ax=ax)

    # center dot
    ax.scatter([0], [0], s=26, color=ACCENT, edgecolors="none", zorder=5)
    ax.scatter([0], [0], s=120, color=ACCENT, alpha=0.12, edgecolors="none", zorder=4)

    # text block
    fig.text(0.065, 0.60, "cprdspy", color=FG, fontsize=62,
             family="DejaVu Sans", fontweight="bold")
    fig.text(0.068, 0.50, "圈 · 点 · 圆", color=ACCENT, fontsize=26, family=CJK)
    fig.text(0.068, 0.415, "用旋转，生成几何；用公式，点亮艺术", color=MUTED,
             fontsize=15, family=CJK)
    fig.text(0.068, 0.335, "v0.3.5    rotor · motion · flowers", color="#5b6b80",
             fontsize=11, family="DejaVu Sans")

    # accent rule
    fig.lines.append(plt.Line2D([0.068, 0.20], [0.555, 0.555],
                                transform=fig.transFigure, color=ACCENT,
                                lw=1.2, alpha=0.8))
    save(fig, "hero.png")


# ----------------------------------------------------------------------
# 2. rotor 2D triptych
# ----------------------------------------------------------------------
def make_rotor2d():
    fig = plt.figure(figsize=(15, 5.6), dpi=120)
    fig.patch.set_facecolor(BG)

    panels = [
        (make_rotor(1, 1), "rotor(1, 1)", "arc_length", "cool"),
        (make_rotor([1, 0.5, 0.3], [5, -7, 11]),
         "rotor([5, -7, 11])", "arc_length", "plasma"),
        (make_rotor([1, 0.6], [1, 7]), "rotor([1, 7])", "arc_length", "viridis"),
    ]

    boxes = [0.035, 0.36, 0.685]
    centers = [0.035 + 0.14, 0.36 + 0.14, 0.685 + 0.14]

    for left, (comp, title, color_by, cmap) in zip(boxes, panels):
        ax = fig.add_axes([left, 0.06, 0.28, 0.78])
        ax.set_facecolor(BG)
        t, x, y = rotor_trace(comp, n_points=3200)
        ax.plot(x, y, color=MIX[0], lw=11, alpha=0.05, solid_capstyle="round")
        rotor_plot_mpl(comp, ax=ax, color_by=color_by, cmap=cmap,
                       linewidth=1.9, plot=False, title=None)
        ax.set_facecolor(BG)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        ax.set_xlabel("")
        ax.set_ylabel("")

    for center, (_, title, _, _) in zip(centers, panels):
        fig.text(center, 0.93, title, color=FG, fontsize=13,
                 ha="center", family="DejaVu Sans")

    fig.text(0.5, 0.02,
             r"同一条公式  $\gamma(t)=\sum_k r_k\,e^{i(\omega_k t+\varphi_k)}$",
             color=MUTED, fontsize=11, ha="center", family=CJK)

    save(fig, "rotor2d.png")


# ----------------------------------------------------------------------
# 3. rotor 3D
# ----------------------------------------------------------------------
def gradient_plot_3d(ax, pos, values, colors, lw=2.0, glow=8.0):
    """3D 空间曲线：按弧长着色，并在底层铺一层柔光。"""
    from matplotlib import colormaps
    from mpl_toolkits.mplot3d.art3d import Line3DCollection

    segs = np.stack([pos[:-1], pos[1:]], axis=1)
    cmap = colormaps[colors] if isinstance(colors, str) else colors
    lo, hi = np.nanpercentile(values, 1), np.nanpercentile(values, 99)
    norm = Normalize(lo, max(hi, lo + 1e-12))
    halo = Line3DCollection(segs, cmap=cmap, norm=norm, lw=glow, alpha=0.05)
    halo.set_array(values[:-1])
    ax.add_collection3d(halo)
    lc = Line3DCollection(segs, cmap=cmap, norm=norm, lw=lw)
    lc.set_array(values[:-1])
    ax.add_collection3d(lc)
    return lc


def make_rotor3d():
    comp = make_rotor([0.7, 0.65, 0.6], [4, 5, -7],
                      plane=["xy", "yz", "zx"])
    t, x, y, z = rotor_trace_nd(comp, n_points=3200)
    pos = np.column_stack([x, y, z])
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pos, axis=0), axis=1))])

    fig = plt.figure(figsize=(9, 8.4), dpi=120)
    fig.patch.set_facecolor(BG)
    ax = fig.add_subplot(111, projection="3d")
    gradient_plot_3d(ax, pos, arc, "viridis", lw=1.9, glow=10.0)

    style_axes_3d(ax)
    ax.grid(False)
    ax.set_box_aspect((1, 1, 1), zoom=1.3)
    ax.view_init(elev=26, azim=-52)
    ax.set_axis_off()

    fig.text(0.5, 0.94, "Rotor3D — 频率 4 · 5 · -7", color=FG,
             fontsize=14, ha="center", family=CJK)
    fig.text(0.5, 0.055,
             r"三维旋转器叠加：$\gamma(t)=\sum_k r_k\,[\,\cos(\omega_k t)\,e_1+\sin(\omega_k t)\,e_2\,]$",
             color=MUTED, fontsize=11, ha="center", family=CJK)
    fig.tight_layout()
    save(fig, "rotor3d.png")


# ----------------------------------------------------------------------
# 4. motion gallery
# ----------------------------------------------------------------------
def make_motion_gallery():
    items = [
        (rose(5), "rose(5) — 两个圆"),
        (lima_con(1.0, 0.6), "lima_con(1, 0.6) — 蜗线"),
        (epitrochoid(3.0, 1.0, 0.9), "epitrochoid(3, 1, 0.9)"),
        (lissajous(1.0, 1.0, 3, 2), "lissajous(3, 2)"),
        (epitrochoid(5.0, 2.0, 1.4), "epitrochoid(5, 2, 1.4)"),
        (rose(7), "rose(7) — 拍频的花"),
    ]

    fig, axes = plt.subplots(2, 3, figsize=(15, 9.6), dpi=120)
    fig.patch.set_facecolor(BG)

    for ax, (comp, title) in zip(axes.flat, items):
        plot_curve(comp, n=2400, color_by="speed", lw=1.8, ax=ax,
                   title=title, cbar=False)

    fig.tight_layout(pad=1.0)
    save(fig, "motion_gallery.png")


# ----------------------------------------------------------------------
# 5. hybrid / motion_rotor showcase (2D + 3D knot)
# ----------------------------------------------------------------------
from matplotlib.collections import LineCollection  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, Normalize  # noqa: E402


def gradient_plot(ax, pos, values, colors, lw=1.8):
    """在暗色背景上按标量值给曲线着色。"""
    cmap = LinearSegmentedColormap.from_list("cpr_readme", colors)
    segs = np.stack([pos[:-1], pos[1:]], axis=1)
    lo, hi = np.nanpercentile(values, 2), np.nanpercentile(values, 98)
    lc = LineCollection(segs, cmap=cmap, norm=Normalize(lo, max(hi, lo + 1e-12)),
                        linewidths=lw, capstyle="round")
    lc.set_array(values[:-1])
    ax.add_collection(lc)
    ax.autoscale_view()
    return lc


def make_hybrid():
    fig = plt.figure(figsize=(16, 5.8), dpi=120)
    fig.patch.set_facecolor(BG)

    # (a) HybridAtom：带 σ 的螺线原子
    ax1 = fig.add_axes([0.02, 0.08, 0.30, 0.80])
    dark_axes(ax1)
    ax1.set_aspect("equal")
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.grid(False)
    atom = hybrid_spiral(radius=0.4, omega=2.0, sigma=0.09)
    t = np.linspace(0, 6 * np.pi, 2200)
    pos = atom.evaluate(t)
    gradient_plot(ax1, pos, t, ["#7ee0ff", "#b197fc", "#ff6b6b", "#ffd166"], lw=2.0)
    ax1.set_title("HybridAtom — 螺线原子 σ≠0", color=FG, fontsize=12, pad=10,
                  family=CJK)

    # (b) HybridComposition：两圆叠出玫瑰线
    ax2 = fig.add_axes([0.34, 0.08, 0.30, 0.80])
    ax2.set_facecolor(BG)
    comp = hybrid_rose(6)
    t = np.linspace(0, 2 * np.pi, 2400)
    pos = comp.evaluate(t)
    speed = np.linalg.norm(np.gradient(pos, t, axis=0), axis=1)
    gradient_plot(ax2, pos, speed, ["#ffd166", "#ff9f43", "#ff6b6b", "#c44569"], lw=2.0)
    dark_axes(ax2, "HybridComposition — rose(6)")
    ax2.title.set_family(CJK)
    ax2.set_aspect("equal")
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.grid(False)

    # (c) 3D 三叶结
    ax3 = fig.add_axes([0.66, 0.02, 0.32, 0.92], projection="3d")
    knot = torus_knot(R=3.0, r=1.2, p=2, q=3)
    plot_knot_3d(knot, n=1800, ax=ax3, title=None)
    ax3.set_box_aspect((1, 1, 1), zoom=1.2)
    ax3.set_axis_off()
    fig.text(0.82, 0.90, "torus_knot(2, 3)", color=FG, fontsize=12,
             ha="center", family="DejaVu Sans")

    save(fig, "hybrid.png")


# ----------------------------------------------------------------------
# 6. arbitrary-width petals
# ----------------------------------------------------------------------
def make_flowers_any():
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.4), dpi=120)
    fig.patch.set_facecolor(BG)

    plt.sca(axes[0])
    flowers_any(r=1, d=1.1, ratio=1.24, M=4, N=14, color="#7ee0ff",
                linewidth=0.9, ax=axes[0])

    plt.sca(axes[1])
    flowers_any_fill(
        r=1, d=1.1, ratio=1.24, M=4, N=14,
        colors=["#ffd166", "#ff9f43", "#ff6b6b", "#b197fc"],
        fill_colors=["#ffd166", "#ff9f43", "#ff6b6b", "#b197fc"],
        fill_alpha=0.12, linewidth=0.9, ax=axes[1],
    )

    plt.sca(axes[2])
    flowers_any_rot(r=1, d=0.9, ratio=1.22, M=4, N=16, theta=np.deg2rad(21.5),
                    color="#b197fc", linewidth=0.9, ax=axes[2])

    for ax, title in zip(axes, ["flowers_any — 任意宽度", "flowers_any_fill — 逐瓣填充",
                                "flowers_any_rot — 角度步长"]):
        dark_axes(ax, title)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)

    fig.tight_layout(pad=1.2)
    save(fig, "flowers_any.png")


# ----------------------------------------------------------------------
# 7. classic modules grid
# ----------------------------------------------------------------------
def make_modules_grid():
    fig, axes = plt.subplots(2, 4, figsize=(16, 8.4), dpi=120)
    fig.patch.set_facecolor(BG)
    axes = axes.flat

    for ax in axes:
        dark_axes(ax)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)

    titles = ["Flowers", "Circles", "Arcs", "Spirals",
              "Waves", "Stars", "Dots", "Lines"]
    colors = ["#ff6b6b", "#ffd166", "#7ee0ff", "#b197fc",
              "#4dabf7", "#ff9f43", "#38d9a9", "#748ffc"]

    plt.sca(axes[0])
    flowers_fill(R=1, r=1, n=4, ratio=1.28, M=2, N=12,
                 colors=["#ff6b6b", "#ff9f43"],
                 fill_alpha=0.12, linewidth=0.9, ax=axes[0])

    plt.sca(axes[1])
    concentric_ellipse(n=4, a=1.5, b=0.7, param=0.4, color=colors[1], ax=axes[1])

    plt.sca(axes[2])
    for i in range(8):
        arc_rotate(center=(0, 0), angle1=30, angle2=150, rotation=i * 45,
                   color=colors[2], linewidth=1.6, ax=axes[2])

    plt.sca(axes[3])
    nSpiral(4, 1, 4, 1, color=colors[3])

    plt.sca(axes[4])
    wave_ari(A=0.2, F=4, P=12, color=colors[4], show_center=False, ax=axes[4])

    plt.sca(axes[5])
    stars(1, 1, 5, ratio=1.3, M=3, N=12, color=colors[5], ax=axes[5])

    plt.sca(axes[6])
    draw_dots(n_dots(4, 1) + n_dots(6, 1.5) + n_dots(12, 2),
              color=colors[6], ax=axes[6])

    plt.sca(axes[7])
    draw_metatron_cube(6, 3, color=colors[7], ax=axes[7])

    for ax, title in zip(axes, titles):
        ax.set_title(title, color=FG, fontsize=13, pad=10)

    fig.tight_layout(pad=0.8)
    save(fig, "modules_grid.png")


if __name__ == "__main__":
    make_hero()
    make_rotor2d()
    make_rotor3d()
    make_motion_gallery()
    make_hybrid()
    make_flowers_any()
    make_modules_grid()
    print("done ->", OUT)
