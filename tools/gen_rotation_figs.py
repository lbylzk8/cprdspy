"""生成 docs/rotation-arbitrary-shape.md 的配图。

运行：
    python tools/gen_rotation_figs.py

输出：
    docs/images/rotation/fig1-transforms.png      四个变换工具
    docs/images/rotation/fig2-normalize.png       P1 规范化的三步
    docs/images/rotation/fig3-orbit.png           P2 轨道（N 变化）
    docs/images/rotation/fig4-mounts.png          三种挂载（offset 旋钮）
    docs/images/rotation/fig5-layers.png          P3 叠层与填充
    docs/images/rotation/fig6-shapes.png          换花瓣：同一套参数下的五种图形
    docs/images/rotation/fig7-open-curve.png      开放曲线的两种画法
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

from cprdspy.CPR_matplotlib.Flowers.flower import oval_petal_beta
from cprdspy.CPR_matplotlib.Flowers.flowers_reg import (
    oval_reg_ratio,
    oval_reg_ratio_c,
)
from cprdspy.CPR_matplotlib.rotation import (
    shape_flowers,
    shape_orbit,
    shape_petal,
    shape_reflect,
    shape_reg_ratio,
    shape_rotate,
    shape_scale,
    shape_translate,
)

plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "mathtext.fontset": "dejavusans",
        "figure.dpi": 120,
    }
)

OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "docs",
    "images",
    "rotation",
)
os.makedirs(OUT, exist_ok=True)

BASE = "#1f77b4"
ALT = "#e76f51"
AID = "#8d99ae"
PALETTE = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"]


def save(fig, name, dpi=170):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", path)
    return path


# --------------------------------------------------------------------------
# 形状工厂：全部返回闭合轮廓点集 (K, 2)
# --------------------------------------------------------------------------


def oval_lens(a=2.0, b=1.0, d=0.5, m=1200):
    """椭圆透镜：两个全等椭圆之交（文档 §4.5）。"""
    beta = oval_petal_beta(b, d)
    t_up = np.linspace(np.pi / 2 - beta, np.pi / 2 + beta, m)
    upper = np.stack([a * np.cos(t_up), b * np.sin(t_up) - d / 2], axis=-1)
    t_dn = np.linspace(3 * np.pi / 2 - beta, 3 * np.pi / 2 + beta, m)
    lower = np.stack([a * np.cos(t_dn), b * np.sin(t_dn) + d / 2], axis=-1)
    return np.vstack([upper, lower[::-1]])


def superellipse_lens(p=2.5, q=1.5, a=2.0, b=1.0, d=0.5, m=1200):
    """超椭圆透镜：把椭圆透镜的 (2,2) 次幂换成任意 (p,q)（推广地图 §1.1）。"""
    t0 = np.arcsin((d / (2 * b)) ** (q / 2))
    t = np.linspace(t0, np.pi - t0, m)
    x = a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / p)
    y = d / 2 - b * np.abs(np.sin(t)) ** (2 / q)          # 下边界
    arc = np.stack([x, y], axis=-1)
    return np.vstack([arc, arc[::-1] * np.array([1.0, -1.0])])


def leaf_curve(t):
    """一条任意开放曲线：不对称的叶子轮廓上沿。"""
    return np.stack([t, 0.95 * np.sin(t) * (1.0 - 0.35 * np.cos(t))], axis=-1)


def heart_curve(t):
    """心形线：闭合、非凸、不是花瓣——用来证明"任意图形"四个字。"""
    x = 16.0 * np.sin(t) ** 3
    y = 13.0 * np.cos(t) - 5.0 * np.cos(2 * t) - 2.0 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x, y], axis=-1) / 16.0


# --------------------------------------------------------------------------
# 图 1：四个变换工具
# --------------------------------------------------------------------------


def fig_transforms():
    petal = shape_petal(oval_lens(), n=800)
    fig, axes = plt.subplots(1, 4, figsize=(13.6, 3.9))
    panels = [
        (petal, "原始图形", BASE),
        (shape_rotate(petal, 40), "旋转 40°", ALT),
        (shape_reflect(petal, "y"), "关于 y 轴镜像", "#8338ec"),
        (shape_scale(petal, 0.55, 1.6), "拉伸 (0.55, 1.6)", "#2a9d8f"),
    ]
    for ax, (sh, title, color) in zip(axes, panels):
        ax.fill(*sh.pts.T, color=color, alpha=0.18)
        ax.plot(*sh.pts.T, color=color, lw=1.6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, fontsize=10)
    save(fig, "fig1-transforms.png")


# --------------------------------------------------------------------------
# 图 2：P1 规范化的三步
# --------------------------------------------------------------------------


def fig_normalize():
    raw = leaf_curve(np.linspace(0.0, np.pi, 400))
    closed = shape_petal(raw, symmetrize=True, n=800, normalize=False)
    # 尖端显式指定为最右端：'auto' 对"胖花瓣"会挑到侧面鼓包，这里要演示的是尖
    rightmost = closed.pts[int(np.argmax(closed.pts[:, 0]))]
    sh = shape_petal(raw, symmetrize=True, center="bbox", tip=rightmost, n=800)

    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.2))
    ax = axes[0]
    ax.plot(raw[:, 0], raw[:, 1], color=ALT, lw=1.8)
    ax.plot(raw[:, 0], -raw[:, 1], color=AID, lw=1.0, ls=":")
    ax.set_title("① 原始开放曲线（虚线 = 关于弦的镜像）", fontsize=10)
    ax.set_aspect("equal")

    ax = axes[1]
    ax.plot(*closed.pts.T, color=BASE, lw=1.6)
    ax.fill(*closed.pts.T, color=BASE, alpha=0.15)
    ax.set_title("② 对称闭合（symmetrize=True）", fontsize=10)
    ax.set_aspect("equal")

    ax = axes[2]
    ax.plot(*sh.pts.T, color=BASE, lw=1.6)
    ax.fill(*sh.pts.T, color=BASE, alpha=0.15)
    ax.plot([sh.tip[0]], [sh.tip[1]], "o", color=ALT, ms=6)
    ax.annotate(
        f"tip = ({sh.tip[0]:.2f}, 0),  r_tip = {sh.r_tip:.2f}",
        xy=sh.tip,
        xytext=(0.15, 0.55),
        textcoords="axes fraction",
        fontsize=9,
        color=ALT,
        arrowprops=dict(arrowstyle="->", color=ALT, lw=0.9),
    )
    ax.axhline(0, color=AID, lw=0.6)
    ax.axvline(0, color=AID, lw=0.6)
    ax.set_title("③ 定心 + 定轴 + 归一化", fontsize=10)
    ax.set_aspect("equal")

    for ax in axes:
        ax.tick_params(labelsize=8)
    save(fig, "fig2-normalize.png")


# --------------------------------------------------------------------------
# 图 3：轨道
# --------------------------------------------------------------------------


def fig_orbit():
    petal = shape_petal(oval_lens(), n=800)
    fig, axes = plt.subplots(1, 4, figsize=(14.0, 3.6))
    for ax, N in zip(axes, (4, 6, 8, 12)):
        for pts in shape_orbit(petal, N=N):
            ax.plot(*pts.T, color=BASE, lw=1.1)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"N = {N}", fontsize=10)
    save(fig, "fig3-orbit.png")


# --------------------------------------------------------------------------
# 图 4：三种挂载 = 一个 offset
# --------------------------------------------------------------------------


def fig_mounts():
    a, b, d, N = 2.0, 1.0, 0.5, 6
    sh = shape_petal(oval_lens(a, b, d), n=1200)
    x0 = a * np.sin(oval_petal_beta(b, d))

    cases = [
        ("星形  offset = 0", 0.0, oval_reg_ratio(a=a, b=b, d=d, N=N)),
        ("放射  offset = a/x0", a / x0,
         oval_reg_ratio(a=a, b=b, d=d, N=N, rot_by_center=False)),
        ("中心汇聚  offset = 1", 1.0, oval_reg_ratio_c(a, b, d, N)),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.4))
    for ax, (title, offset, want) in zip(axes, cases):
        got = shape_reg_ratio(sh, N, offset=offset)
        shape_flowers(sh, N=N, M=2, offset=offset, ratio=got, ax=ax)
        ax.set_title(f"{title}\nratio = {got:.4f}   (闭式 {want:.4f})", fontsize=9)
    save(fig, "fig4-mounts.png")


# --------------------------------------------------------------------------
# 图 5：叠层与填充
# --------------------------------------------------------------------------


def fig_layers():
    petal = shape_petal(oval_lens(), n=800)
    fig, axes = plt.subplots(1, 4, figsize=(14.4, 3.9))
    panels = [
        ("描边 M=1", dict(M=1, fill=False, color=BASE)),
        ("描边 M=3", dict(M=3, fill=False, color=BASE)),
        ("填充 M=3（单色）", dict(M=3, fill=True, color="#2a9d8f", alpha=0.45)),
        ("填充 M=4（逐层配色）", dict(M=4, fill=True, color=PALETTE[:4], alpha=0.55)),
    ]
    for ax, (title, kw) in zip(axes, panels):
        shape_flowers(petal, N=8, ax=ax, **kw)
        ax.set_title(title, fontsize=10)
    save(fig, "fig5-layers.png")


# --------------------------------------------------------------------------
# 图 6：换花瓣
# --------------------------------------------------------------------------


def fig_shapes():
    t = np.linspace(0.0, 2.0 * np.pi, 3000)
    specs = [
        ("椭圆透镜", shape_petal(oval_lens(), n=800), 6),
        ("超椭圆（尖瓣 4, 1.2）", shape_petal(superellipse_lens(4.0, 1.2), n=800), 6),
        ("心形（非凸）", shape_petal(heart_curve(t), center="centroid", n=800), 6),
        ("圆（退化：ratio ≡ 1）", shape_petal(
            np.stack([np.cos(t), np.sin(t)], -1), n=800), 6),
        ("任意叶子曲线 + 对称", shape_petal(
            leaf_curve(np.linspace(0.0, np.pi, 1500)),
            symmetrize=True, n=800), 8),
    ]

    fig, axes = plt.subplots(1, 5, figsize=(16.5, 3.5))
    for ax, (name, sh, N) in zip(axes, specs):
        ratio = shape_reg_ratio(sh, N)
        shape_flowers(sh, N=N, M=2, ax=ax, color="#2a9d8f")
        ax.set_title(f"{name}\nN={N}, M=2, ratio={ratio:.3f}", fontsize=9)
    save(fig, "fig6-shapes.png")


def fig_open_curve():
    """不闭合曲线：留着开口 → 风车；镜像闭合 → 花瓣。"""
    t = np.linspace(0.0, 4.0, 1500)
    r = 0.18 + 0.22 * t
    coil = np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)

    open_sh = shape_petal(coil, closed=False, n=900)
    closed_sh = shape_petal(coil, symmetrize=True, center="bbox", n=900)

    fig, axes = plt.subplots(1, 4, figsize=(14.4, 3.9))

    axes[0].plot(*coil.T, color=ALT, lw=1.8)
    axes[0].plot(*coil[:1].T, "o", color=ALT, ms=5, mfc="white")
    axes[0].set_title("① 原始开放曲线（空心点 = 起点）", fontsize=9)

    shape_flowers(open_sh, N=6, M=1, ax=axes[1], color="#f4a261", linewidth=1.4)
    axes[1].set_title("② closed=False → 风车", fontsize=9)

    shape_flowers(open_sh, N=6, M=2, ax=axes[2], color="#e76f51",
                  fill=True, alpha=0.35, linewidth=1.0)
    axes[2].set_title("③ 多层（填充沿首尾连线闭合）", fontsize=9)

    shape_flowers(closed_sh, N=6, M=2, ax=axes[3], color="#2a9d8f", linewidth=1.1)
    axes[3].set_title("④ symmetrize=True → 闭合花瓣", fontsize=9)

    save(fig, "fig7-open-curve.png")


if __name__ == "__main__":
    fig_transforms()
    fig_normalize()
    fig_orbit()
    fig_mounts()
    fig_layers()
    fig_shapes()
    fig_open_curve()
    print("all figures written to", OUT)
