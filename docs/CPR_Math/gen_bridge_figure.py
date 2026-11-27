"""gen_bridge_figure.py —— 出一张"椭圆 = 两个反向圆"的对照图。

    z(θ) = C e^{iθ} + D e^{−iθ}
    a = |C| + |D|,  b = ||C| − |D||
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).with_name("images") / "ellipse_two_circles.png"
OUT.parent.mkdir(exist_ok=True)

BG, FG, GRID = "#0e1117", "#e6edf3", "#2a3140"
C1, C2, C3 = "#ffb454", "#4cc9f0", "#f72585"

theta = np.linspace(0, 2 * np.pi, 400)


def curve(C, D):
    z = C * np.exp(1j * theta) + D * np.exp(-1j * theta)
    return z.real, z.imag


fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6), dpi=130, facecolor=BG)

# ---- A：椭圆与半轴 -----------------------------------------------------
C, D = 2.0 + 0.35j, 0.55 - 0.25j
ax = axes[0]
ax.set_facecolor(BG)
x, y = curve(C, D)
ax.plot(x, y, color=C1, lw=1.6)
a, b = abs(C) + abs(D), abs(abs(C) - abs(D))
# 半轴：M = [u v] 的主方向
u = np.array([(C + D).real, (C + D).imag])
v = np.array([(1j * (C - D)).real, (1j * (C - D)).imag])
M = np.column_stack([u, v])
_, S, Vt = np.linalg.svd(M)
ax.arrow(0, 0, *(S[0] * Vt[0]), color=C2, lw=1.2, head_width=0.08, length_includes_head=True)
ax.arrow(0, 0, *(S[1] * Vt[1]), color=C3, lw=1.2, head_width=0.08, length_includes_head=True)
ax.set_title(f"ellipse:  a={a:.2f}  b={b:.2f}", color=FG, fontsize=11)

# ---- B：两个反向圆如何拼出它 -------------------------------------------
ax = axes[1]
ax.set_facecolor(BG)
for R, col in ((abs(C), C2), (abs(D), C3)):
    ax.plot(R * np.cos(theta), R * np.sin(theta), color=col, lw=0.9, alpha=0.6, ls="--")
for th in np.linspace(0, 2 * np.pi, 9)[:-1]:
    p1 = C * np.exp(1j * th)
    p2 = D * np.exp(-1j * th)
    ax.plot([0, p1.real], [0, p1.imag], color=C2, lw=0.8, alpha=0.8)
    ax.plot([p1.real, (p1 + p2).real], [p1.imag, (p1 + p2).imag], color=C3, lw=0.8, alpha=0.8)
x, y = curve(C, D)
ax.plot(x, y, color=C1, lw=1.4)
ax.set_title("z = C e^{iwt} + D e^{-iwt}  (two counter-rotating circles)", color=FG, fontsize=11)

# ---- C：退化线段 -------------------------------------------------------
ax = axes[2]
ax.set_facecolor(BG)
u_seg, v_seg = np.array([0.0, 1.5]), np.zeros(2)
Cs, Ds = (u_seg[0] + 1j * u_seg[1] + 1j * (v_seg[0] + 1j * v_seg[1])) / 2, None
Cs = (complex(u_seg[0], u_seg[1]) - 1j * complex(v_seg[0], v_seg[1])) / 2
Ds = (complex(u_seg[0], u_seg[1]) + 1j * complex(v_seg[0], v_seg[1])) / 2
x, y = curve(Cs, Ds)
ax.plot(x, y, color=C1, lw=1.6)
for R, col in ((abs(Cs), C2), (abs(Ds), C3)):
    ax.plot(R * np.cos(theta), R * np.sin(theta), color=col, lw=0.9, alpha=0.55, ls="--")
ax.set_title(f"degenerate:  v = 0  ->  segment, |C|=|D|={abs(Cs):.2f}", color=FG, fontsize=11)

for ax in axes:
    ax.set_aspect("equal")
    ax.grid(True, color=GRID, lw=0.6, alpha=0.7)
    ax.axhline(0, color=GRID, lw=0.8)
    ax.axvline(0, color=GRID, lw=0.8)
    ax.tick_params(colors=FG, labelsize=8)
    for s in ax.spines.values():
        s.set_color(GRID)

fig.tight_layout()
fig.savefig(OUT, facecolor=BG, bbox_inches="tight")
print("written:", OUT)
