"""生成 docs/flower-petal-mathematics.md 的配图。

运行：python tools/gen_flower_math_figs.py
输出：docs/images/flower-math/fig*.png
"""

from __future__ import annotations

import math
import os
import sys

# 始终优先导入仓库内的 cprdspy，而不是 site-packages 里的旧版
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Arc, FancyArrowPatch

plt.rcParams.update(
    {
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
        "mathtext.fontset": "dejavusans",
        "figure.dpi": 120,
    }
)

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "images", "flower-math")
os.makedirs(OUT, exist_ok=True)

C1_COLOR = "#1f77b4"
C2_COLOR = "#ff7f0e"
PETAL_COLOR = "#2a9d8f"
AUX = "#9aa0a6"


def save(fig, name, dpi=170):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", path)
    return path


def crop_white(path, pad=26, thresh=250):
    """把 PNG 四周的纯白边裁掉（3D 图有效内容常小于画布）。"""
    from PIL import Image

    im = Image.open(path).convert("RGB")
    arr = np.asarray(im)
    mask = (arr < thresh).any(axis=2)
    ys, xs = np.nonzero(mask)
    box = (
        max(int(xs.min()) - pad, 0),
        max(int(ys.min()) - pad, 0),
        min(int(xs.max()) + pad, im.width),
        min(int(ys.max()) + pad, im.height),
    )
    im.crop(box).save(path)


# ---------------------------------------------------------------------------
# 共用：项目 flower_petal 的两段圆弧（弧度版，rotation=0 时花瓣轴指向 +x）
# ---------------------------------------------------------------------------
def petal_arcs(R, r, n, rotation=0.0, points=1200):
    alpha = 2 * np.pi / n
    a = R * np.sin(np.pi / n)
    beta = np.arccos(np.clip(a / r, -1.0, 1.0))
    theta_arc = np.pi / 2 - np.pi / n + beta

    c1 = R * np.array([np.cos(rotation + alpha / 2), np.sin(rotation + alpha / 2)])
    c2 = R * np.array([np.cos(rotation - alpha / 2), np.sin(rotation - alpha / 2)])

    t1 = np.linspace(np.pi + alpha / 2 + rotation, np.pi + alpha / 2 + rotation + theta_arc, points)
    t2 = np.linspace(np.pi / 2 - beta + rotation, np.pi / 2 - beta + rotation + theta_arc, points)

    arc1 = np.vstack([c1[0] + r * np.cos(t1), c1[1] + r * np.sin(t1)])
    arc2 = np.vstack([c2[0] + r * np.cos(t2), c2[1] + r * np.sin(t2)])
    return dict(
        c1=c1,
        c2=c2,
        arc1=arc1,
        arc2=arc2,
        a=a,
        beta=beta,
        theta_arc=theta_arc,
        alpha=alpha,
        tip=R * np.array([np.cos(alpha / 2) * 1.0, 0.0]) * 0 + np.array(
            [R * np.cos(alpha / 2) + r * np.cos(np.pi / 2 - beta + theta_arc),
             R * np.sin(alpha / 2) + r * np.sin(np.pi / 2 - beta + theta_arc)]
        ),
    )


def arrow(ax, p, q, text, color="k", rad=0.0, xytext=None, fontsize=10):
    ax.annotate(
        text,
        xy=q,
        xytext=xytext if xytext is not None else (p + q) / 2,
        fontsize=fontsize,
        color=color,
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=color, lw=1.0, shrinkA=0, shrinkB=0,
                        connectionstyle=f"arc3,rad={rad}"),
    )


# ---------------------------------------------------------------------------
# 图 1：经典 n 圆弧花瓣解剖（r = R，闭合）
# ---------------------------------------------------------------------------
def fig1_arc_anatomy():
    n, R, r = 5, 1.0, 1.0
    d = petal_arcs(R, r, n)
    c1, c2 = d["c1"], d["c2"]
    a, theta_arc = d["a"], d["theta_arc"]

    fig, ax = plt.subplots(figsize=(8.8, 7.4))

    th = np.linspace(0, 2 * np.pi, 600)
    ax.plot(R * np.cos(th), R * np.sin(th), "--", color=AUX, lw=1.1)
    ax.plot(c1[0] + r * np.cos(th), c1[1] + r * np.sin(th), ":", color=C1_COLOR, lw=1.0, alpha=0.30)
    ax.plot(c2[0] + r * np.cos(th), c2[1] + r * np.sin(th), ":", color=C2_COLOR, lw=1.0, alpha=0.30)

    # 下边界弧以 C1 为心（蓝），上边界弧以 C2 为心（橙）
    ax.plot(d["arc1"][0], d["arc1"][1], color=C1_COLOR, lw=2.8, solid_capstyle="round")
    ax.plot(d["arc2"][0], d["arc2"][1], color=C2_COLOR, lw=2.8, solid_capstyle="round")

    O = np.array([0.0, 0.0])
    M = np.array([R * math.cos(math.pi / n), 0.0])
    T = np.array([2 * R * math.cos(math.pi / n), 0.0])

    # a = MC1，竖直线段；整条竖直半径 C1 → 下边界弧（长度 r）
    rpt = np.array([c1[0], c1[1] - r])
    ax.annotate("", xy=rpt, xytext=c1,
                arrowprops=dict(arrowstyle="->", color="k", lw=1.1, shrinkA=0, shrinkB=0))
    ax.text(c1[0] + 0.055, -0.23, r"$r$", fontsize=10, ha="left", va="center")

    # 指向瓣尖 T 的半径方向（虚线），是 beta / theta_arc 的共同边
    ax.plot([c1[0], T[0]], [c1[1], T[1]], ":", color="#555", lw=0.9, alpha=0.75)

    # 半径 R
    arrow(ax, O, c1, r"$R$", color="k", xytext=(0.24, 0.40))

    # alpha（O 处）
    ax.add_patch(Arc(O, 0.52, 0.52, theta1=-180 / n, theta2=180 / n, color="k", lw=1.0))
    ax.plot([0, 0.34 * math.cos(-math.pi / n)], [0, 0.34 * math.sin(-math.pi / n)],
            ":", color="#555", lw=0.9, alpha=0.75)
    ax.text(0.33, 0.13, r"$\alpha=\frac{2\pi}{n}$", fontsize=10, ha="left", va="bottom")

    ang_m = math.degrees(math.atan2(M[1] - c1[1], M[0] - c1[0]))   # 270°
    ang_t = math.degrees(math.atan2(T[1] - c1[1], T[0] - c1[0]))   # 324°
    ang_o = math.degrees(math.atan2(O[1] - c1[1], O[0] - c1[0]))   # 216°

    # beta：C1M 与 C1T 的夹角
    ax.add_patch(Arc(c1, 0.30, 0.30, theta1=ang_m, theta2=ang_t, color=C1_COLOR, lw=1.2))
    ax.text(0.99, 0.41, r"$\beta$", fontsize=11, color=C1_COLOR, ha="left")

    # theta_arc：C1O 与 C1T 的夹角
    ax.add_patch(Arc(c1, 0.56, 0.56, theta1=ang_o, theta2=ang_t, color="k", lw=1.0, ls="--"))
    ax.text(0.70, 0.22, r"$\theta_{arc}$", fontsize=10, ha="right")

    # 花瓣长度 L = 2R cos(pi/n)
    ax.annotate("", xy=(T[0], -0.68), xytext=(0, -0.68),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax.text(T[0] / 2, -0.83, r"$L=2R\cos\frac{\pi}{n}$", ha="center", fontsize=10)

    # 点
    for p, name, off, ha, va, col in [
        (O, "O（花心）", (-0.07, -0.05), "right", "top", "k"),
        (M, "M", (0.0, -0.07), "center", "top", "k"),
        (T, "T（瓣尖）", (0.0, -0.07), "center", "top", "k"),
        (c1, r"$C_1$", (0.07, 0.02), "left", "center", C1_COLOR),
        (c2, r"$C_2$", (0.07, -0.02), "left", "center", C2_COLOR),
    ]:
        ax.plot(*p, "o", ms=5, color=col, zorder=6)
        ax.text(p[0] + off[0], p[1] + off[1], name, fontsize=10, color=col,
                ha=ha, va=va, zorder=7,
                bbox=dict(fc="white", ec="none", pad=1) if name == "M" else None)

    ax.text(0.02, 0.985,
            "弧属于对侧圆心：上边界弧以 $C_2$ 为心，下边界弧以 $C_1$ 为心\n"
            r"两圆同过 O、T；$a=MC_1=R\sin\frac{\pi}{n}$，$L=2R\cos\frac{\pi}{n}$",
            transform=ax.transAxes, ha="left", va="top", fontsize=9.5, linespacing=1.5,
            color="#444", bbox=dict(fc="#fff8e1", ec="none", pad=3))

    ax.set_aspect("equal")
    ax.set_xlim(-0.62, 1.92)
    ax.set_ylim(-0.98, 1.30)
    ax.axis("off")
    ax.set_title(r"圆弧花瓣解剖（$n=5,\ R=r=1$：两圆交点 O、T 就是花瓣两端）", fontsize=12)
    save(fig, "fig1-arc-petal-anatomy.png")


# ---------------------------------------------------------------------------
# 图 2：r 的四种状态
# ---------------------------------------------------------------------------
def fig2_arc_regimes():
    n, R = 6, 1.0
    a = R * math.sin(math.pi / n)
    alpha = 2 * math.pi / n
    cases = [
        (0.42, r"$r<a$：相离", "两支撑圆无公共点，画不出花瓣", "none"),
        (a, r"$r=a$：外切", "两弧只在 M 汇合，基部敞开", "tangent"),
        (0.82, r"$a<r<R$：相交", "两弧只在瓣尖汇合，基部敞开", "lens"),
        (R, r"$r=R$：经典特例", "两弧起点重合于 O：两端都闭合", "classic"),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(15.4, 5.6))
    th = np.linspace(0, 2 * np.pi, 700)
    c1 = R * np.array([math.cos(alpha / 2), math.sin(alpha / 2)])
    c2 = R * np.array([math.cos(-alpha / 2), math.sin(-alpha / 2)])
    for ax, (r, title, note, kind) in zip(axes, cases):
        ax.plot(R * np.cos(th), R * np.sin(th), "--", color=AUX, lw=1.0)
        ax.plot(c1[0] + r * np.cos(th), c1[1] + r * np.sin(th), ":", color=C1_COLOR, lw=1.1)
        ax.plot(c2[0] + r * np.cos(th), c2[1] + r * np.sin(th), ":", color=C2_COLOR, lw=1.1)
        ax.plot(*c1, "o", color=C1_COLOR, ms=4)
        ax.plot(*c2, "o", color=C2_COLOR, ms=4)
        ax.plot(0, 0, "o", color="k", ms=4, zorder=6)
        ax.text(-0.07, -0.06, "O", fontsize=9, ha="right", va="top")

        if kind == "none":
            ax.text(0.30, 0.0, "无公共点", color="#b23a3a", fontsize=10, ha="left", va="center")
        else:
            d = petal_arcs(R, r, n)
            ax.plot(d["arc1"][0], d["arc1"][1], color=C1_COLOR, lw=2.6)
            ax.plot(d["arc2"][0], d["arc2"][1], color=C2_COLOR, lw=2.6)
            b = math.sqrt(max(r * r - a * a, 0.0))
            far = R * math.cos(math.pi / n) + b

            # 两段弧的自由端 A+、A-：基部缺口（仅 r = R 时收缩为 O）
            gx = (R - r) * math.cos(math.pi / n)
            gy = (R - r) * math.sin(math.pi / n)
            if abs(gy) > 1e-9:
                ax.plot([gx, gx], [gy, -gy], ls=(0, (2.2, 2.2)), color="#c1121f", lw=1.6, zorder=4)
                ax.plot([gx, gx], [gy, -gy], "o", color="#c1121f", ms=4.2, zorder=6)
                ax.annotate("基缺口", xy=(gx, -0.03), xytext=(gx, -0.52),
                            fontsize=9, color="#c1121f", ha="center", va="top",
                            arrowprops=dict(arrowstyle="->", color="#c1121f", lw=0.9,
                                            shrinkA=0, shrinkB=2))

            if kind == "tangent":
                ax.plot(far, 0, "o", color="k", ms=5, zorder=6)
                ax.text(far + 0.06, 0.05, "M", ha="left", va="bottom", fontsize=10.5)
            elif kind == "lens":
                ax.plot(far, 0, "o", color="k", ms=5, zorder=6)
                ax.text(far + 0.06, 0.05, "F", ha="left", va="bottom", fontsize=10.5)
            else:
                ax.plot(far, 0, "o", color="k", ms=5, zorder=6)
                ax.text(far, 0.24, "T（瓣尖）", ha="center", va="bottom", fontsize=9.5)

        ax.set_aspect("equal")
        ax.set_xlim(-0.28, 2.0)
        ax.set_ylim(-1.62, 1.62)
        ax.axis("off")
        ax.set_title(f"{title}\n{note}", fontsize=10)
    fig.suptitle(r"圆弧花瓣的存在条件与闭合（$n=6,\ R=1,\ a=R\sin\frac{\pi}{n}=0.5$）", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, "fig2-arc-petal-regimes.png")


# ---------------------------------------------------------------------------
# 图 4：相邻花瓣的交叠比 R/r（n=5 黄金比）
# ---------------------------------------------------------------------------
def fig4_overlap_ratio():
    n, Rc = 5, 1.0
    alpha = 2 * math.pi / n
    gamma = alpha / 2
    big = 2 * math.cos(math.pi / n)               # φ
    small = 2 * math.cos(2 * math.pi / n)         # φ⁻¹

    fig, ax = plt.subplots(figsize=(9.2, 7.2))

    # 两片相邻大花瓣（轴线 ±36°，相差 72°）
    for rot_ang, col in [(-gamma, "#2a9d8f"), (gamma, "#457b9d")]:
        d = petal_arcs(Rc, Rc, n, rotation=rot_ang)
        ax.plot(d["arc1"][0], d["arc1"][1], color=col, lw=2.3)
        ax.plot(d["arc2"][0], d["arc2"][1], color=col, lw=2.3)

    # 交叠小花瓣 = 两个支撑圆（心在 ±72°，半径 1）的交
    cin1 = np.array([math.cos(-2 * math.pi / n), math.sin(-2 * math.pi / n)])
    cin2 = np.array([math.cos(2 * math.pi / n), math.sin(2 * math.pi / n)])
    t_up = np.linspace(math.radians(108), math.radians(72), 400)
    t_lo = np.linspace(math.radians(252), math.radians(288), 400)
    up = np.vstack([cin1[0] + np.cos(t_up), cin1[1] + np.sin(t_up)])
    lo = np.vstack([cin2[0] + np.cos(t_lo), cin2[1] + np.sin(t_lo)])
    poly = np.hstack([up, lo])
    ax.fill(poly[0], poly[1], color="#ffb3b3", alpha=0.95, zorder=2)
    ax.plot(poly[0], poly[1], color="#c1121f", lw=1.6, zorder=3)

    # 关键点
    A1 = big * np.array([math.cos(-gamma), math.sin(-gamma)])
    Ctip = np.array([small, 0.0])
    ax.plot(0, 0, "o", color="k", ms=5, zorder=6)
    ax.text(-0.05, -0.05, "O", fontsize=11, ha="right", va="top")
    ax.plot(*Ctip, "o", color="#c1121f", ms=5, zorder=6)
    ax.text(Ctip[0], -0.10, "C", fontsize=10, color="#c1121f", ha="center", va="top")
    ax.plot(*cin1, "o", color="#c1121f", ms=4)
    ax.plot(*cin2, "o", color="#c1121f", ms=4)
    ax.text(cin1[0] + 0.03, cin1[1] - 0.03, r"$C_1$", fontsize=9, color="#c1121f", ha="left", va="top")
    ax.text(cin2[0] + 0.03, cin2[1] + 0.03, r"$C_2$", fontsize=9, color="#c1121f", ha="left", va="bottom")

    # R = |OA| 与 r = |OC|
    ax.annotate("", xy=A1, xytext=(0, 0),
                arrowprops=dict(arrowstyle="<->", color="#2a9d8f", lw=1.4))
    ax.text(0.78, -0.72, r"$R=|OA|=\varphi$", color="#2a9d8f", ha="center", fontsize=10)
    ax.annotate("", xy=(Ctip[0], 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="<->", color="#c1121f", lw=1.4))
    ax.text(0.24, -0.09, r"$r=\varphi^{-1}$", color="#c1121f", ha="center", va="top", fontsize=10)

    # 轴线夹角 theta
    ax.add_patch(Arc((0, 0), 0.84, 0.84, theta1=-36, theta2=36, color="k", lw=1.0))
    ax.text(0.51, 0.11, r"$\theta=72^\circ$", fontsize=10, ha="left", va="bottom")

    ax.set_aspect("equal")
    ax.set_xlim(-0.22, 1.55)
    ax.set_ylim(-1.16, 1.16)
    ax.axis("off")
    ax.set_title(r"相邻花瓣的交叠 = 一个更小的圆弧透镜（$n=5$：$R/r=\varphi^2$）", fontsize=12)
    fig.text(0.5, 0.015,
             "交叠区由两片花瓣各自的另一支撑圆（半径 1，圆心 $C_1,C_2$）围成：\n"
             r"$R/r=\dfrac{\sin(\theta_p/2)}{\sin((\theta_p-\theta)/2)}"
             r"=\dfrac{\cos(\pi/5)}{\cos(2\pi/5)}=\varphi^2\approx 2.618$",
             ha="center", va="bottom", fontsize=10.5, linespacing=1.6,
             bbox=dict(fc="#fff8e1", ec="none", pad=4))
    fig.tight_layout(rect=[0, 0.13, 1, 1])
    save(fig, "fig4-overlap-golden.png")


# ---------------------------------------------------------------------------
# 图 5：椭圆花瓣
# ---------------------------------------------------------------------------
def fig5_oval_anatomy():
    a, b, dd = 3.0, 1.15, 1.4
    beta = math.acos(dd / (2 * b))
    x0 = a * math.sin(beta)

    t = np.linspace(0, 2 * np.pi, 900)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.4, 5.0),
                                  gridspec_kw={"width_ratios": [1.45, 1]})

    # 完整支撑椭圆（淡）与保留弧
    ax.plot(a * np.cos(t), b * np.sin(t) - dd / 2, "--", color=C1_COLOR, lw=1.0, alpha=0.35)
    ax.plot(a * np.cos(t), b * np.sin(t) + dd / 2, "--", color=C2_COLOR, lw=1.0, alpha=0.35)
    t1 = np.linspace(np.pi / 2 - beta, np.pi / 2 + beta, 600)
    t2 = np.linspace(3 * np.pi / 2 - beta, 3 * np.pi / 2 + beta, 600)
    ax.plot(a * np.cos(t1), b * np.sin(t1) - dd / 2, color=C1_COLOR, lw=2.8)
    ax.plot(a * np.cos(t2), b * np.sin(t2) + dd / 2, color=C2_COLOR, lw=2.8)

    # 两椭圆中心与 d
    ax.plot([0, 0], [-dd / 2, dd / 2], "o-", color="k", ms=4, lw=1.0)
    ax.text(0.10, 0.0, r"$d$", fontsize=11, va="center")
    ax.text(-0.10, -dd / 2, r"$-\frac{d}{2}$", ha="right", va="center", fontsize=9.5, color=C1_COLOR)
    ax.text(-0.10, dd / 2, r"$+\frac{d}{2}$", ha="right", va="center", fontsize=9.5, color=C2_COLOR)

    # 交点与 x0
    for sx in (-1, 1):
        ax.plot(sx * x0, 0, "o", color="k", ms=5, zorder=6)
    ax.text(x0, 0.12, r"$(x_0,0)$", ha="center", fontsize=9.5)
    ax.annotate("", xy=(-x0, -0.72), xytext=(x0, -0.72),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax.text(0, -0.90, r"$2x_0=2a\sin\beta=\frac{a}{b}\sqrt{4b^2-d^2}$",
            ha="center", fontsize=10.5)

    # 端点闭合条件
    ax.text(-3.32, 1.90,
            r"端点 $y=b\cos\beta-\frac{d}{2}=0$" "\n"
            r"$\Rightarrow\ \cos\beta=\frac{d}{2b},\quad x_0=a\sin\beta$",
            ha="left", va="top", fontsize=10, linespacing=1.6,
            bbox=dict(fc="#fff8e1", ec="none", pad=4))

    ax.set_aspect("equal")
    ax.set_xlim(-3.45, 3.45)
    ax.set_ylim(-1.95, 1.95)
    ax.axis("off")
    ax.set_title(r"椭圆花瓣 = 两椭圆的交（$a=3,\ b=1.15,\ d=1.4$）", fontsize=11.5)

    # 右图：参数角 vs 方位角
    aa, bb = 3.0, 1.15
    th = math.radians(60)
    P = np.array([aa * math.cos(th), bb * math.sin(th)])
    Q = np.array([aa * math.cos(th), aa * math.sin(th)])
    ax2.plot(aa * np.cos(t), bb * np.sin(t), color="k", lw=1.6)
    ax2.plot(aa * np.cos(t), aa * np.sin(t), "--", color=AUX, lw=1.0)
    ax2.plot([0, P[0]], [0, P[1]], color="#c1121f", lw=1.3)
    ax2.plot([0, Q[0]], [0, Q[1]], color="#2a9d8f", lw=1.3)
    ax2.plot([Q[0], P[0]], [Q[1], P[1]], ":", color="#555", lw=1.0)
    ax2.plot([Q[0], Q[0]], [0, Q[1]], ":", color=AUX, lw=0.8)
    ax2.plot(*P, "o", color="#c1121f", ms=5)
    ax2.plot(*Q, "o", color="#2a9d8f", ms=5)
    ax2.text(P[0] + 0.10, P[1] - 0.26, r"$P=(a\cos\theta,b\sin\theta)$", color="#c1121f", fontsize=9.5)
    ax2.text(Q[0] + 0.10, Q[1] + 0.06, r"$Q=(a\cos\theta,a\sin\theta)$", color="#2a9d8f", fontsize=9.5)
    ax2.add_patch(Arc((0, 0), 1.4, 1.4, theta1=0, theta2=60, color="#2a9d8f", lw=1.0))
    ax2.text(0.80, 0.22, r"$\theta$", color="#2a9d8f", fontsize=11)
    phi = math.degrees(math.atan2(P[1], P[0]))
    ax2.add_patch(Arc((0, 0), 2.2, 2.2, theta1=0, theta2=phi, color="#c1121f", lw=1.0))
    ax2.text(1.10, 0.10, r"$\varphi$", color="#c1121f", fontsize=11)
    ax2.text(0.97, 0.10,
             r"参数角 $\theta$ 与方位角 $\varphi$：" "\n"
             r"$\tan\varphi=\dfrac{b}{a}\tan\theta$，仅 $a=b$ 时相等",
             transform=ax2.transAxes, va="bottom", ha="right", fontsize=9.5,
             bbox=dict(fc="#fff8e1", ec="none", pad=4), multialignment="right")
    ax2.set_aspect("equal")
    ax2.set_xlim(-0.45, 3.5)
    ax2.set_ylim(-0.45, 3.35)
    ax2.axis("off")
    ax2.set_title(r"截断必须用参数角 $\beta$，不能用方位角 $\varphi$", fontsize=11.5)

    fig.tight_layout()
    save(fig, "fig5-oval-petal-anatomy.png")


# ---------------------------------------------------------------------------
# 图 6：三种组装方式
# ---------------------------------------------------------------------------
def fig6_assembly_modes():
    from cprdspy.CPR_matplotlib.Flowers.flower import flowers, oval_flower, oval_flower_a

    fig, axes = plt.subplots(1, 3, figsize=(15, 5.2))

    plt.sca(axes[0])
    oval_flower_a(a=2, b=0.9, d=0.2, n=6, rotation=0, color="#2a6fdb")
    axes[0].set_title("oval_flower_a（rot_by_center=False）\n中心沿径向，瓣尖朝外", fontsize=10.5)

    plt.sca(axes[1])
    oval_flower(a=2, b=0.9, d=0.2, n=6, rotation=0, color="#7b2cbf")
    axes[1].set_title("oval_flower（rot_by_center=True）\n整瓣绕花心旋转，交叠成星形", fontsize=10.5)

    flowers(R=1, r=1.1, n=6, ratio=math.sqrt(2), M=3, N=12,
            color="#e09f3e", alpha=0.9, theta=0, ax=axes[2])
    axes[2].set_title(r"flowers（$M=3,\ N=12,\ \mathrm{ratio}=\sqrt{2}$）" "\n等比缩放 + 层间错位", fontsize=10.5)

    for ax in axes:
        ax.set_aspect("equal")
        ax.axis("off")
    fig.tight_layout()
    save(fig, "fig6-assembly-modes.png")


# ---------------------------------------------------------------------------
# 图 7：3D 椭球冠花瓣
# ---------------------------------------------------------------------------
def petal3d(a=2.0, b=0.55, c=2.0, n=4, nu=48, nv=24):
    th = math.pi / 2 - math.pi / n
    x_d = a * math.sin(th)
    u = np.linspace(0.0, math.pi, nu)
    v = np.linspace(0.0, th, nv)
    U, V = np.meshgrid(u, v)
    px = a * np.cos(U) * np.sin(V) + x_d
    py = c * np.cos(V) - c * math.cos(th)
    pz = -b * np.sin(U) * np.sin(V)
    right = np.stack([px, py, pz])
    left = np.stack([2 * x_d - px, -py, pz])
    return right, left, th, x_d


def fig7_petal_3d():
    a, b, c, n = 2.0, 0.55, 2.0, 4
    th = math.pi / 2 - math.pi / n
    x_d, y_d = a * math.sin(th), c * math.cos(th)

    fig = plt.figure(figsize=(16.5, 5.6))

    # (a) 原椭球 + 帽子
    ax = fig.add_subplot(1, 3, 1, projection="3d")
    u = np.linspace(0, 2 * np.pi, 70)
    v = np.linspace(0, np.pi, 40)
    U, V = np.meshgrid(u, v)
    X = a * np.cos(U) * np.sin(V)
    Y = b * np.sin(U) * np.sin(V)
    Z = c * np.cos(V)
    ax.plot_wireframe(X, Y, Z, rstride=5, cstride=5, color="#cfd4da", lw=0.5)

    uc = np.linspace(0, np.pi, 70)
    vc = np.linspace(0, th, 40)
    Uc, Vc = np.meshgrid(uc, vc)
    Xc = a * np.cos(Uc) * np.sin(Vc)
    Yc = b * np.sin(Uc) * np.sin(Vc)
    Zc = c * np.cos(Vc)
    ax.plot_surface(Xc, Yc, Zc, color="#ff8fab", alpha=0.9, linewidth=0)

    # 帽口平面 z = c cos(th)
    gp = np.linspace(-a * 1.05, a * 1.05, 2)
    GX, GY = np.meshgrid(gp, gp)
    ax.plot_surface(GX, GY, np.full_like(GX, y_d), color="#90caf9", alpha=0.28, linewidth=0)

    # 帽口边缘 v=th
    ax.plot(a * np.cos(uc) * math.sin(th), b * np.sin(uc) * math.sin(th),
            np.full_like(uc, y_d), color="#c1121f", lw=2.2)

    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.set_title(r"(a) 椭球帽：$u\in[0,\pi],\ v\in[0,\theta]$" "\n"
                 r"$\theta=\frac{\pi}{2}-\frac{\pi}{n}$", fontsize=10.5)
    ax.view_init(elev=22, azim=-58)
    ax.set_box_aspect((1, 0.5, 1))

    # (b) 两半拼接
    ax = fig.add_subplot(1, 3, 2, projection="3d")
    right, left, _, _ = petal3d(a, b, c, n)
    ax.plot_surface(right[0], right[1], right[2], color="#ff8fab", alpha=0.95, linewidth=0)
    ax.plot_surface(left[0], left[1], left[2], color="#8ecae6", alpha=0.95, linewidth=0)

    # 铰链平面 y=0
    gx = np.linspace(0, 2 * x_d, 2)
    gz = np.linspace(-b, b, 2)
    GX, GZ = np.meshgrid(gx, gz)
    ax.plot_surface(GX, np.zeros_like(GX), GZ, color="#cfd4da", alpha=0.25, linewidth=0)

    # 帽口（两半共享的缝）
    uu = np.linspace(0, np.pi, 200)
    ax.plot(a * np.cos(uu) * math.sin(th) + x_d, np.zeros_like(uu),
            -b * np.sin(uu) * math.sin(th), color="#c1121f", lw=2.4)

    ax.text(0, 0, 0, "  尖端 O", color="#c1121f", fontsize=9)
    ax.text(2 * x_d, 0, 0, "  尖端 T", color="#c1121f", fontsize=9)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.set_title("(b) 两半沿缝拼接：左 = 右绕竖直线转 180°", fontsize=10.5)
    ax.view_init(elev=24, azim=-62)
    ax.set_box_aspect((1, 0.55, 0.75))

    # (c) 俯视轮廓 = 2D 花瓣仿射拉伸
    ax = fig.add_subplot(1, 3, 3)
    vv = np.linspace(0, th, 300)
    xr = a * math.cos(0) * np.sin(vv) + x_d
    xr = a * np.sin(vv) + x_d
    yr = c * np.cos(vv) - c * math.cos(th)
    xl = a * math.sin(th) - a * np.sin(vv)
    ax.plot(xr, yr, color="#c1121f", lw=2.4, label="3D 花瓣俯视轮廓")
    ax.plot(xl, -yr, color="#c1121f", lw=2.4)

    # 2D 经典花瓣（R=r=c）在 x 方向拉伸 a/c
    d2 = petal_arcs(c, c, n)
    for arc in (d2["arc1"], d2["arc2"]):
        ax.plot(arc[0] * (a / c), arc[1], "--", color="#1f7a5a", lw=1.6)
    ax.plot([], [], "--", color="#1f7a5a", lw=1.6, label=r"2D 花瓣（$R=r=c$）按 $a/c$ 拉伸")

    ax.plot([0, 2 * a * math.cos(math.pi / n)], [0, 0], ":", color="k", lw=1.0)
    ax.text(2 * a * math.cos(math.pi / n), -0.12, r"$2a\cos\frac{\pi}{n}$", ha="right", fontsize=9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    ax.set_title("(c) 俯视：两椭圆透镜 = 2D 花瓣的仿射像", fontsize=10.5)

    fig.tight_layout()
    save(fig, "fig7-petal-3d.png")


# ---------------------------------------------------------------------------
# 图 8：3D 成花
# ---------------------------------------------------------------------------
def fig8_flower_3d():
    from cprdspy.CPR_3D.ellipsoid_flower import draw_matplotlib, flower, rose_layers

    layers = rose_layers(5, 12)
    batches = flower(n=4, N=12, layers=layers, nu=28, nv=14)
    fig = draw_matplotlib(batches, title="")
    ax = fig.axes[0]
    fig.set_size_inches(11.5, 6.4)
    ax.set_box_aspect((1, 1, 0.62))
    ax.set_position([0.0, 0.0, 1.0, 0.94])
    ax.set_title("3D 椭球花瓣花：5 层 × 12 瓣", fontsize=12, y=0.74)
    ax.view_init(elev=26, azim=-62)
    path = save(fig, "fig8-flower-3d.png")
    crop_white(path)


# ---------------------------------------------------------------------------
# 图 3：等圆透镜（petal_any）解剖与族
# ---------------------------------------------------------------------------
def lens_arcs(rho, dd, points=500):
    """两等圆（半径 rho，圆心距 dd）相交透镜的上下边界弧。"""
    aa = math.sqrt(max(rho * rho - dd * dd / 4, 0.0))
    half = math.atan2(2 * aa, dd)  # theta_p / 2
    t_up = np.linspace(math.pi / 2 - half, math.pi / 2 + half, points)
    up = np.vstack([aa + rho * np.cos(t_up), -dd / 2 + rho * np.sin(t_up)])
    t_dn = np.linspace(3 * math.pi / 2 - half, 3 * math.pi / 2 + half, points)
    dn = np.vstack([aa + rho * np.cos(t_dn), dd / 2 + rho * np.sin(t_dn)])
    return up, dn, aa, 2 * half


def fig3_lens_anatomy():
    rho, dd = 1.0, 0.9
    up, dn, aa, theta_p = lens_arcs(rho, dd)
    c_lo = np.array([aa, -dd / 2])   # 上边界的圆心
    c_hi = np.array([aa, dd / 2])    # 下边界的圆心
    L = 2 * aa
    w = 2 * rho - dd

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.8),
                                  gridspec_kw={"width_ratios": [1.35, 1]})

    # ---- (a) 解剖 ----
    th = np.linspace(0, 2 * np.pi, 700)
    ax.plot(c_lo[0] + rho * np.cos(th), c_lo[1] + rho * np.sin(th), ":", color=C2_COLOR, lw=1.1, alpha=0.55)
    ax.plot(c_hi[0] + rho * np.cos(th), c_hi[1] + rho * np.sin(th), ":", color=C1_COLOR, lw=1.1, alpha=0.55)

    poly = np.hstack([up, dn])
    ax.fill(poly[0], poly[1], color="#ffe0b3", alpha=0.95, zorder=2)
    ax.plot(up[0], up[1], color=C2_COLOR, lw=2.6)
    ax.plot(dn[0], dn[1], color=C1_COLOR, lw=2.6)

    for c, col, lab, off in [(c_lo, C2_COLOR, r"$C_-$", (0.05, -0.06)),
                             (c_hi, C1_COLOR, r"$C_+$", (0.05, 0.06))]:
        ax.plot(*c, "o", color=col, ms=5, zorder=6)
        ax.text(c[0] + off[0], c[1] + off[1], lab, color=col, fontsize=10, ha="left")

    # d：圆心距（画在右侧外部，避免与 w 重叠）
    xd = 2 * aa + 0.30
    ax.plot([c_lo[0], xd], [c_lo[1], c_lo[1]], ":", color="#777", lw=0.9)
    ax.plot([c_hi[0], xd], [c_hi[1], c_hi[1]], ":", color="#777", lw=0.9)
    ax.annotate("", xy=(xd, c_hi[1]), xytext=(xd, c_lo[1]),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))
    ax.text(xd + 0.06, 0.0, r"$d$", fontsize=11, va="center", ha="left")

    # rho 与 theta_p：以 C_- 为心
    O = np.array([0.0, 0.0])
    T = np.array([L, 0.0])
    for tip in (O, T):
        ax.plot([c_lo[0], tip[0]], [c_lo[1], tip[1]], "-", color=C2_COLOR, lw=1.2, alpha=0.85)
    ax.text((c_lo[0] + T[0]) / 2 + 0.03, (c_lo[1] + T[1]) / 2 - 0.06, r"$\rho$",
            color=C2_COLOR, fontsize=11, ha="left", va="top")
    ang_o = math.degrees(math.atan2(-c_lo[1], -c_lo[0]))
    ang_t = math.degrees(math.atan2(-c_lo[1], T[0] - c_lo[0]))
    ax.add_patch(Arc(c_lo, 0.52, 0.52, theta1=ang_o, theta2=ang_t, color=C2_COLOR, lw=1.2))
    ax.text(aa - 0.06, c_lo[1] + 0.30, r"$\theta_p$", color=C2_COLOR, fontsize=11, ha="right")

    # w：x=aa 处的总高度
    ax.annotate("", xy=(aa, w / 2), xytext=(aa, -w / 2),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.1))
    ax.text(aa + 0.07, 0.0, r"$w=2\rho-d$", fontsize=10.5, va="center", ha="left",
            bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.85))

    # L：O → T
    ax.annotate("", xy=(T[0], -1.18), xytext=(0, -1.18),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.0))
    ax.text(L / 2, -1.32, r"$L=2a=\sqrt{4\rho^2-d^2}$", ha="center", fontsize=10.5)

    for p, name, off, ha, va in [(O, "O", (-0.07, -0.05), "right", "top"),
                                 (T, "T", (0.07, -0.05), "left", "top")]:
        ax.plot(*p, "o", color="k", ms=5, zorder=6)
        ax.text(p[0] + off[0], p[1] + off[1], name, fontsize=10.5, ha=ha, va=va)

    ax.text(0.02, 0.985,
            r"$\rho^2=a^2+\frac{d^2}{4}$，$L=2a$，$\theta_p=2\arctan\frac{L}{d}$" "\n"
            r"$w=2\rho-d=L\tan\frac{\theta_p}{4}$（见文中证明）",
            transform=ax.transAxes, ha="left", va="top", fontsize=9.5, linespacing=1.6,
            color="#444", bbox=dict(fc="#fff8e1", ec="none", pad=3))

    ax.set_aspect("equal")
    ax.set_xlim(-0.35, 2.85)
    ax.set_ylim(-1.48, 1.42)
    ax.axis("off")
    ax.set_title(r"等圆透镜（petal_any）：两圆半径 $\rho$，圆心距 $d$", fontsize=11.5)

    # ---- (b) 族：d 越大越细长 ----
    family = [(0.35, "#2a9d8f", r"$d=0.35$（近圆）"),
              (1.1, "#457b9d", r"$d=1.1$"),
              (1.7, "#c1121f", r"$d=1.7$（近针）")]
    for dk, col, lab in family:
        upk, dnk, aak, _ = lens_arcs(rho, dk)
        ax2.plot(upk[0], upk[1], color=col, lw=2.0, label=lab)
        ax2.plot(dnk[0], dnk[1], color=col, lw=2.0)
    ax2.plot(0, 0, "o", color="k", ms=4, zorder=6)
    ax2.text(-0.05, -0.08, "O", ha="right", va="top", fontsize=10)
    ax2.legend(loc="upper left", fontsize=9.5, frameon=False, handlelength=1.6)

    ax2.set_aspect("equal")
    ax2.set_xlim(-0.25, 2.15)
    ax2.set_ylim(-1.25, 1.25)
    ax2.axis("off")
    ax2.set_title(r"$d$ 越大越细长：$d=0$ 为整圆，$d\to 2\rho$ 退化为针", fontsize=11.5)

    fig.tight_layout()
    save(fig, "fig3-lens-anatomy.png")


# ---------------------------------------------------------------------------
# 图 9：椭圆多层花的规整 ratio（星形 / 放射）与整花
# ---------------------------------------------------------------------------
def oval_petal_pts(a, b, dd, rot=0.0, cx=0.0, points=500):
    """椭圆花瓣的上/下边界弧（支撑椭圆心横坐标 cx，整体绕原点旋转 rot）。"""
    beta = math.acos(dd / (2 * b))
    t1 = np.linspace(math.pi / 2 - beta, math.pi / 2 + beta, points)
    up = np.vstack([cx + a * np.cos(t1), -dd / 2 + b * np.sin(t1)])
    t2 = np.linspace(3 * math.pi / 2 - beta, 3 * math.pi / 2 + beta, points)
    dn = np.vstack([cx + a * np.cos(t2), dd / 2 + b * np.sin(t2)])
    R = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]])
    return R @ up, R @ dn


def fig9_oval_multilayer():
    import importlib

    fr = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flowers_reg")
    oval_reg_ratio, oval_flowers_reg = fr.oval_reg_ratio, fr.oval_flowers_reg

    a0, b0, d0, N = 2.0, 1.0, 0.5, 6
    delta = math.pi / N
    beta = math.acos(d0 / (2 * b0))
    x0 = a0 * math.sin(beta)

    fig, axes = plt.subplots(1, 3, figsize=(15.6, 5.6))

    # ---- (a) 星形吻合：小瓣尖落在大瓣下弧上 ----
    for ax, rot_by_center, title in [
        (axes[0], True, "(a) 星形：ratio = 1.606"),
        (axes[1], False, "(b) 放射：ratio = 3.033"),
    ]:
        rho = oval_reg_ratio(a0, b0, d0, N, rot_by_center)
        cx = 0.0 if rot_by_center else a0

        up1, dn1 = oval_petal_pts(a0, b0, d0, 0.0, cx)
        up2, dn2 = oval_petal_pts(a0 * rho, b0 * rho, d0 * rho, delta, cx * rho)

        poly1 = np.hstack([up1, dn1[:, ::-1]])
        ax.fill(poly1[0], poly1[1], color="#cfe3ff", alpha=0.9, zorder=2)
        ax.plot(up1[0], up1[1], color="#2a6fdb", lw=1.8, zorder=3)
        ax.plot(dn1[0], dn1[1], color="#2a6fdb", lw=1.8, zorder=3)
        ax.plot(up2[0], up2[1], color="#b0b7c3", lw=1.4, ls="--", zorder=2)
        ax.plot(dn2[0], dn2[1], color="#c1121f", lw=2.6, zorder=4)  # 大瓣下弧高亮

        # 小瓣外端顶点 P（星形 x0；放射 a+x0）
        P = np.array([x0, 0.0]) if rot_by_center else np.array([a0 + x0, 0.0])
        ax.plot(*P, "o", color="k", ms=6, zorder=7)
        ax.annotate("P（本层瓣尖）", xy=P, xytext=P + np.array([-0.1, 0.42]),
                    fontsize=9.5, ha="center",
                    arrowprops=dict(arrowstyle="->", lw=0.9, shrinkA=1, shrinkB=3))
        ax.plot([0, P[0]], [0, P[1]], ":", color="#555", lw=0.9)

        # δ：两片花瓣轴线的夹角
        ax.add_patch(Arc((0, 0), 1.1, 1.1, theta1=0, theta2=math.degrees(delta),
                         color="k", lw=1.0))
        ax.text(0.62, 0.14, r"$\delta=\frac{\pi}{N}$", fontsize=10, ha="left")
        ax.text(0.02, 0.98,
                f"ratio = {rho:.6f}\n" + r"$\mathrm{ratio}=\dfrac{R_{\rm tip}}{u_*}$",
                transform=ax.transAxes, va="top", fontsize=9.5, linespacing=1.6,
                bbox=dict(fc="#fff8e1", ec="none", pad=3))
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title + f"（$N={N}$，蓝=本层，红=上层下弧）", fontsize=10.5)

    axes[0].set_xlim(-3.6, 3.7)
    axes[0].set_ylim(-2.3, 2.4)
    axes[1].set_xlim(-1.2, 12.9)
    axes[1].set_ylim(-5.2, 7.1)

    # ---- (c) 完整三层规整花 ----
    plt.sca(axes[2])
    oval_flowers_reg(a=a0, b=b0, d=d0, M=3, N=N, rot_by_center=True,
                     color="#7b2cbf", alpha=0.95, ax=axes[2])
    axes[2].set_aspect("equal")
    axes[2].axis("off")
    axes[2].set_xlim(-5.6, 5.6)
    axes[2].set_ylim(-5.6, 5.6)
    axes[2].set_title("(c) oval_flowers_reg（M=3, N=6）\n三层自动咬合，ratio 逐层相同", fontsize=10.5)

    fig.tight_layout()
    save(fig, "fig9-oval-multilayer-reg.png")


# ---------------------------------------------------------------------------
# 图 10：中心汇聚模式 _c —— 放射模式为何留洞、_c 如何补上
# ---------------------------------------------------------------------------
def fig10_oval_center_mode():
    import importlib

    fr = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flowers_reg")
    a0, b0, d0, N = 1.0, 1.0, 1.53, 12
    beta = math.acos(d0 / (2 * b0))
    x0 = a0 * math.sin(beta)
    hole = a0 - x0

    fig, axes = plt.subplots(1, 3, figsize=(15.6, 5.8))

    # ---- (a) 放射模式：内瓣尖 a−x0，中心留洞 ----
    ax = axes[0]
    fr.oval_flowers_a_reg(a=a0, b=b0, d=d0, M=3, N=N,
                          color="#2a6fdb", alpha=0.85, ax=ax)
    th = np.linspace(0.0, 2 * math.pi, 400)
    ax.plot(hole * np.cos(th), hole * np.sin(th), "--", color="#c1121f", lw=1.6)
    ax.plot([0, hole], [0, 0], color="#c1121f", lw=1.2)
    ax.annotate(f"中心洞半径\n$a-x_0$ = {hole:.4f}", xy=(hole * 0.5, 0.0),
                xytext=(1.9, 1.9), fontsize=10, ha="left",
                arrowprops=dict(arrowstyle="->", lw=0.9, color="#c1121f"))
    lim = (a0 + x0) * fr.oval_reg_ratio(a0, b0, d0, N, rot_by_center=False) ** 2 + 0.6
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"(a) 放射模式 _a：内尖 $a-x_0$，中心留洞（$N={N}$）", fontsize=10.5)

    # ---- (b) 中心模式：内瓣尖全部落在原点 ----
    ax = axes[1]
    fr.oval_flowers_c_reg(a=a0, b=b0, d=d0, M=3, N=N,
                          color="#2a9d8f", alpha=0.9, ax=ax)
    ax.plot(0, 0, "o", color="#c1121f", ms=7, zorder=10)
    ax.annotate("内瓣尖 = 原点", xy=(0, 0), xytext=(0.55, -2.35), fontsize=10,
                arrowprops=dict(arrowstyle="->", lw=0.9, color="#c1121f"))
    limc = 2 * x0 * fr.oval_reg_ratio_c(a0, b0, d0, N) ** 2 + 0.5
    ax.set_xlim(-limc, limc)
    ax.set_ylim(-limc, limc)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"(b) 中心模式 _c：所有层汇聚原点（$N={N}$）", fontsize=10.5)

    # ---- (c) 落弧条件的几何：外尖 P′ 落在大层下弧上 ----
    ax = axes[2]
    rho = fr.oval_reg_ratio_c(a0, b0, d0, N)
    delta = math.pi / N
    u = 2 * x0 / rho

    up, dn = oval_petal_pts(a0, b0, d0, 0.0, x0)
    poly = np.hstack([up, dn[:, ::-1]])
    ax.fill(poly[0], poly[1], color="#fff3cd", alpha=0.95, zorder=1)
    ax.plot(up[0], up[1], color="#b0b7c3", lw=1.5, ls="--", zorder=2)
    ax.plot(dn[0], dn[1], color="#c1121f", lw=2.6, zorder=3)

    up_s, dn_s = oval_petal_pts(a0 / rho, b0 / rho, d0 / rho, -delta, x0 / rho)
    ax.plot(up_s[0], up_s[1], color="#2a6fdb", lw=1.5, zorder=4)
    ax.plot(dn_s[0], dn_s[1], color="#2a6fdb", lw=1.5, zorder=4)

    P = np.array([u * math.cos(delta), -u * math.sin(delta)])
    ax.plot(*P, "o", color="k", ms=6.5, zorder=7)
    ax.annotate(r"$P'=u(\cos\delta,-\sin\delta)$", xy=P,
                xytext=P + np.array([-0.02, 0.42]), fontsize=9.5, ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.9, shrinkA=1, shrinkB=3))
    ax.plot([0, x0], [0, 0], ":", color="#555", lw=0.9)
    ax.text(x0 * 0.5, 0.05, r"$x_0$", fontsize=10, ha="center")
    ax.text(0.02, -0.42,
            f"ratio = {rho:.6f}\n" + r"$u=2x_0/\mathrm{ratio}$",
            transform=ax.transData, fontsize=9.5, linespacing=1.6,
            bbox=dict(fc="#fff8e1", ec="none", pad=3))
    ax.set_xlim(-0.15, 1.45)
    ax.set_ylim(-0.55, 0.55)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(r"(c) _c 落弧：大层下弧（红）上找到外尖 $P'$", fontsize=10.5)

    fig.tight_layout()
    save(fig, "fig10-oval-center-mode.png")


if __name__ == "__main__":
    fig1_arc_anatomy()
    fig2_arc_regimes()
    fig4_overlap_ratio()
    fig5_oval_anatomy()
    fig6_assembly_modes()
    fig7_petal_3d()
    fig8_flower_3d()
    fig3_lens_anatomy()
    fig9_oval_multilayer()
    fig10_oval_center_mode()
