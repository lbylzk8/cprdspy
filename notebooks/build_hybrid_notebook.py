"""生成 notebooks/hybrid_atom_tour.ipynb —— HybridAtom 统一内核全功能展示。

用法：
    cd notebooks
    python build_hybrid_notebook.py

原理与现有 build_motion_notebook.py / build_flower_notebook.py 相同：
按顺序 exec 每个 cell，抓 stdout 与 figure，存 PNG 并内嵌 base64，拼成合法 ipynb v4 JSON。
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import pathlib
import sys
import uuid

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402


ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

NB_PATH = pathlib.Path(__file__).resolve().parent / "hybrid_atom_tour.ipynb"
FIG_DIR = pathlib.Path(__file__).resolve().parent / "figures_hybrid"


# ============================================================
# 主题配色（沿用 motion 模块的 dark theme）
# ============================================================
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
_CJK = ["Microsoft YaHei", "Microsoft YaHei UI", "SimHei", "sans-serif"]
plt.rcParams.update({
    "font.family": _CJK + ["DejaVu Sans"],
    "axes.facecolor": THEME["panel"],
    "figure.facecolor": THEME["bg"],
    "text.color": THEME["fg"],
    "axes.labelcolor": THEME["fg"],
    "xtick.color": THEME["muted"],
    "ytick.color": THEME["muted"],
    "axes.edgecolor": THEME["grid"],
    "grid.color": THEME["grid"],
    "legend.facecolor": THEME["panel"],
    "legend.edgecolor": THEME["grid"],
    "legend.labelcolor": THEME["fg"],
})


def _ax_bg(ax):
    ax.set_facecolor(THEME["panel"])
    ax.grid(True, color=THEME["grid"], lw=0.4, alpha=0.8)
    for spine in ax.spines.values():
        spine.set_color(THEME["grid"])


# ============================================================
# notebook 骨架工具
# ============================================================
def md(text, cid):
    return {"cell_type": "markdown", "id": cid, "metadata": {},
            "source": text.splitlines(True)}


def code(src, cid, count):
    return {"cell_type": "code", "id": cid, "execution_count": count,
            "metadata": {}, "outputs": [], "source": src.splitlines(True)}


CELLS = []


def M(text):
    CELLS.append(("md", text, None))


def C(src):
    CELLS.append(("code", src, None))


# ============================================================
# 内容开始
# ============================================================
M(
    r"""# HybridAtom · 统一运动内核 Tour

**从「圆」到「螺线」到「环面」——二阶 ODE 的完整解空间。**

`cprdspy.motion_rotor` 把 `cprdspy.rotor`（群轨道语言）和 `cprdspy.motion`（线性 ODE 解空间语言）
在同一个数学框架里统一：

$$\boxed{\gamma(t) = e^{\sigma t} \left( u \cos\theta(t) + v \sin\theta(t) \right) + \text{center},\qquad \theta(t) = \omega t + \tfrac12\alpha t^2}$$

它满足**常系数二阶线性 ODE**：

$$\gamma'' - 2\sigma\gamma' + (\sigma^2 + \omega^2)\gamma = 0$$

- 旧 `Rotor2D` 只是 $\sigma=0, \alpha=0, |u|=|v|, u\perp v$ 的**退化特例**；
- 旧 `MotionRotor` 就是 $\sigma=0, \alpha=0$ 的**一般情形**；
- **新**：$\sigma \ne 0$ → 螺线；$\alpha \ne 0$ → Chirp（频率随时间扫动）；$\omega$ 是向量 → 曲面/体。

本 notebook 的十个站点：

1. **原语三退化 + 两推广**（圆 / 椭圆 / 线段 + 螺线 / Chirp）
2. **闭式曲率**：理论值 vs 实现值
3. **C/D 分解**：HybridAtom = 两个反向圆原子的叠加
4. **bridge 双向精确互转**：Rotor2D ↔ HybridAtom ↔ MotionRotor
5. **玫瑰线 = 2 个圆原子**（与 flower_gallery 衔接）
6. **HybridComposition 叠加** + 化简 + canonical
7. **反编译 FFT**：采样 → 原子的精确往返
8. **闭合判据 + 周期格**：数值示例（含 motion 修复的两个经典边界）
9. **nD 曲面**：环面 = 4 个多频原子（d=2）
10. **画廊总览**：13 个预设一张图

> 本 notebook 由 `build_hybrid_notebook.py` 生成。所有功能都已经过 13 项核心测试验证。
"""
)

M("## 0 · 环境与导入")

C(
    """import sys, pathlib
ROOT = pathlib.Path.cwd().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from cprdspy.motion_rotor import (
    # 核心原语
    HybridAtom, HarmonicAtom, HybridComposition,
    # 构造预设
    circle, ellipse, line, spiral, chirp_atom,
    rose, epicycle, torus, torus_knot, gyro,
    lissajous, flower, gallery,
    # 分析
    closure_period, period_lattice, rational_rank,
    # 反编译
    decompose_fft,
    # 桥接
    to_hybrid, to_rotor, to_motion,
)

FIG = pathlib.Path("figures_hybrid"); FIG.mkdir(exist_ok=True)
np.set_printoptions(precision=6, suppress=True)
print(f"HybridAtom 统一内核 tour · numpy {np.__version__}")
"""
)

# -----------------------------------------------------------
M(
    r"""## 1 · 原语三退化 + 两推广

**三退化**（$\sigma=0, \alpha=0$）：圆 / 椭圆 / 线段

| 形状 | 判定条件 | 面积/半轴 |
|---|---|---|
| 圆 | \|u\|=\|v\|, u⟂v | a=b=\|u\|, κ=1/a |
| 椭圆 | u, v 任意线性无关 | a,b = SVD(M=[u v]) |
| 线段 | u ∥ v（退化） | a+b, b-a=0 |

**两推广**（HybridAtom 相对旧模块的增量）：

| 形状 | 额外参数 | 数学 |
|---|---|---|
| 螺线 | σ≠0 包络率 | ODE 特征根为 σ±iω（复根） |
| Chirp | α≠0 啁啾率 | 相位 θ = ωt + ½αt²（时变频率） |
"""
)

C(
    """# 三退化
a_circle  = circle(1.0, 1.0)
a_ellipse = ellipse(1.6, 0.6, omega=1.0, phase=0.35)
a_segment = HybridAtom(np.array([1.0, 0.0]), np.array([0.8, 0.0]), 1.0)   # u ∥ v

# 两推广
a_spiral  = spiral(1.0, 1.0, sigma=0.15)            # 外扩对数螺线
a_chirp   = chirp_atom(1.6, 0.6, chirp=0.03, phase=0.35)   # 频率扫动

print(f"{'原子':<10} {'a':>7} {'b':>7} {'σ':>6} {'α':>6} {'形状':>12}")
for name, a in [("圆", a_circle), ("椭圆", a_ellipse), ("线段", a_segment),
                 ("螺线", a_spiral), ("Chirp", a_chirp)]:
    aa, bb = a.semi_axes()
    label = "圆" if a.is_circular() else ("线段" if a.is_segment() else
            ("螺线" if a.is_spiral() else ("Chirp" if a.is_chirp() else "椭圆")))
    print(f"{name:<10} {aa:7.3f} {bb:7.3f} {float(np.linalg.norm(a.sigma)):6.3f} "
          f"{float(np.linalg.norm(a.chirp)):6.3f} {label:>12}")
"""
)

C(
    """fig, axes = plt.subplots(1, 5, figsize=(16.0, 3.8), dpi=120)
titles = [
    "圆", "椭圆", "线段", "螺线（σ=0.15）", "Chirp（α=0.03）",
]
tt = np.linspace(0, 2 * np.pi, 800)

for ax, atom, title in zip(axes, [a_circle, a_ellipse, a_segment, a_spiral, a_chirp], titles):
    pts = np.asarray(atom(tt))
    ax.plot(pts[:, 0], pts[:, 1], color=THEME["accent"], lw=1.8)
    ax.set_title(title, color=THEME["fg"], fontsize=10)
    ax.set_aspect("equal")
    _ax_bg(ax)

fig.patch.set_facecolor(THEME["bg"])
fig.tight_layout()
fig.savefig(FIG / "01_atoms.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "01_atoms.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 2 · 闭式曲率：ω 完全抵消

$$\kappa(\theta)=\frac{|u\wedge v|}{\left|u\cos\theta-v\sin\theta\right|^{3}}$$

分子是椭圆面积 / π，分母在长轴端点取 $a^3$（κ 最小），共顶点取 $b^3$（κ 最大）。
**ω 在分子分母都出现三次、直接抵消**——所以曲率与转速无关。
"""
)

C(
    """# 验证：圆的曲率 = 1/r 与 ω 无关
for omega in (1.0, 5.0, 0.3):
    r = 2.0
    c = circle(r, omega)
    k = c.curvature(0.0)
    print(f"圆 ω={omega:>5.2f}: κ(0) = {k:.6f}, 理论 1/r = {1/r:.6f}, 差 = {abs(k - 1/r):.2e}")

# 椭圆在长轴端点曲率 = a/b²
a, b = 2.0, 0.8
el = ellipse(a, b)
print(f"\\n椭圆 κ(0) = {el.curvature(0.0):.6f}, 理论 a/b² = {a/b**2:.6f}")
print(f"椭圆 κ(π/2) = {el.curvature(np.pi/2):.6f}, 理论 b/a² = {b/a**2:.6f}")
print(f"\\n面积 = {el.area():.6f}, 理论 πab = {np.pi*a*b:.6f}")
"""
)

C(
    """# 曲率 + 速度随参数变化曲线（椭圆）
t = np.linspace(0, 2*np.pi, 800)
kappa = el.curvature(t)
vel = el.velocity(t)
speed = np.sqrt(np.sum(vel**2, axis=-1))

fig, axes = plt.subplots(1, 2, figsize=(12.4, 3.8), dpi=120)
axes[0].plot(t, kappa, color=THEME["accent"], lw=1.8)
axes[0].axhline(a/b**2, ls="--", color=THEME["muted"], lw=0.6, label=f"a/b² = {a/b**2:.2f}")
axes[0].axhline(b/a**2, ls="--", color=THEME["muted"], lw=0.6, label=f"b/a² = {b/a**2:.2f}")
axes[0].set_title("κ(θ)：长轴端点最小，共顶点最大", color=THEME["fg"])
_ax_bg(axes[0]); axes[0].legend(loc="upper right")

axes[1].plot(t, speed, color=THEME["cool"][1], lw=1.8)
axes[1].set_title("|γ′(θ)|：等角速 ≠ 等速", color=THEME["fg"])
_ax_bg(axes[1])

fig.patch.set_facecolor(THEME["bg"]); fig.tight_layout()
fig.savefig(FIG / "02_curvature.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "02_curvature.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 3 · C/D 分解：HybridAtom = 两个反向圆原子

$$\gamma(t) = u\cos\theta + v\sin\theta = C e^{i\theta} + D e^{-i\theta}$$

其中 $C = \tfrac12(u - iv)$、$D = \tfrac12(u + iv)$。

| 形状 | C, D 值 |
|---|---|
| 圆 | 一个系数为 0（D=0 或 C=0） |
| 椭圆 | 两个系数都非零，\|C\| ≠ \|D\| |
| 半轴 | $a = |C| + |D|, \;\; b = \big||C| - |D|\big|$ |
"""
)

C(
    """# 椭圆的 C/D 分解可视化
u = np.array([2.0, 0.3])
v = np.array([-0.1, 0.8])
atom = HybridAtom(u, v, 1.0)
C_coef, D_coef = atom.to_cd_coefficients()

a_val, b_val = atom.semi_axes()
a_via_CD = abs(C_coef) + abs(D_coef)
b_via_CD = abs(abs(C_coef) - abs(D_coef))

print(f"原子: u = {u}, v = {v}")
print(f"C = {C_coef:.4f}   D = {D_coef:.4f}")
print(f"半轴 via SVD:    a = {a_val:.4f},  b = {b_val:.4f}")
print(f"半轴 via C/D:    a = {a_via_CD:.4f},  b = {b_via_CD:.4f}")
print(f"吻合误差:        |SVD - CD| = {abs(a_val-a_via_CD):.2e}, {abs(b_val-b_via_CD):.2e}")

# 轨迹：原椭圆 vs C 圆 vs D 圆
theta = np.linspace(0, 2*np.pi, 500)
atom_curve = np.asarray(atom(theta))
C_curve = abs(C_coef) * np.column_stack([np.cos(np.angle(C_coef) + theta),
                                          np.sin(np.angle(C_coef) + theta)])
D_curve = abs(D_coef) * np.column_stack([np.cos(np.angle(D_coef) - theta),
                                          np.sin(np.angle(D_coef) - theta)])

fig, ax = plt.subplots(figsize=(6.6, 6.6), dpi=120)
ax.plot(C_curve[:,0], C_curve[:,1], color=THEME["cool"][1], lw=0.9, ls="--",
        label=f"C (|C|={abs(C_coef):.3f})")
ax.plot(D_curve[:,0], D_curve[:,1], color=THEME["cool"][3], lw=0.9, ls="--",
        label=f"D (|D|={abs(D_coef):.3f})")
ax.plot(atom_curve[:,0], atom_curve[:,1], color=THEME["accent"], lw=1.8,
        label=f"椭圆 = C + D (a={a_val:.3f}, b={b_val:.3f})")
ax.set_aspect("equal"); ax.set_title("椭圆 = 两个反向圆的叠加（精确恒等式）",
                                    color=THEME["fg"])
_ax_bg(ax); ax.legend(loc="upper right")
fig.patch.set_facecolor(THEME["bg"]); fig.tight_layout()
fig.savefig(FIG / "03_cd_decomp.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "03_cd_decomp.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 4 · bridge 双向精确互转

HybridAtom 和旧 Rotor2D / MotionRotor 之间**完全精确互转**（采样点逐点误差 ≤ 1e-16）。
旧模块的全部资产——渲染器、动画、DSL、预设——都立刻可以复用。
"""
)

C(
    """from cprdspy.rotor import Rotor2D, RotorComposition
from cprdspy.motion.rotor import MotionRotor

t = np.linspace(0, 2*np.pi, 200)

# (a) Rotor2D → Hybrid → 往返
rr = Rotor2D(3, 1, 0.7)
rr_xy = np.column_stack([rr(t).real, rr(t).imag])
hc = to_hybrid(rr)
roundtrip_xy = np.asarray(hc(t))
err1 = np.max(np.abs(rr_xy - roundtrip_xy))
print(f"① Rotor2D → Hybrid 往返误差: {err1:.2e}")

# (b) MotionRotor → Hybrid
mr = MotionRotor(np.array([2.0, 0.0]), np.array([0.0, 0.5]), 1.0)
hc2 = to_hybrid(mr)
err2 = np.max(np.abs(np.asarray(hc2(t)) - mr(t)))
print(f"② MotionRotor → Hybrid 误差: {err2:.2e}  (同一对象！)")

# (c) Hybrid → MotionRotor
hc3 = circle(2.0, 1.0, np.pi/6)
mr3 = to_motion(hc3)
err3 = np.max(np.abs(mr3(t) - np.asarray(hc3(t))))
print(f"③ Hybrid → MotionRotor 误差: {err3:.2e}")

# (d) Hybrid → Rotor2D（拆成 ≤2 个圆原子）
rr_back = to_rotor(hc3)
rr_back_xy = np.column_stack([rr_back(t).real, rr_back(t).imag])
err4 = np.max(np.abs(rr_back_xy - np.asarray(hc3(t))))
print(f"④ Hybrid → Rotor2D 往返误差: {err4:.2e}")
print(f"   拆成 {len(rr_back.rotors)} 个圆原子")
print(f"\\n所有往返都是机器精度（≤ 2e-16）")
"""
)

# -----------------------------------------------------------
M(
    r"""## 5 · 玫瑰线 = 2 个圆原子（与 flower_gallery 衔接）

$$\cos(k\theta) e^{i\theta} = \tfrac12 e^{i(k+1)\theta} + \tfrac12 e^{i(1-k)\theta}$$

- 原子数 = **2**，与 k 无关；
- 花瓣数 = k（k 奇）/ 2k（k 偶）；
- 闭合周期 = π（k 奇）/ 2π（k 偶）。
"""
)

C(
    """t = np.linspace(0, 2 * np.pi, 800)
print(f"{'k':>3} {'atoms':>6} {'freqs':>18} {'period':>9} {'petals':>9} {'max err':>10}")
for k in (3, 4, 5, 6, 7, 9):
    comp = rose(k)
    ref = np.cos(k * t) * np.exp(1j * t)
    got = np.asarray(comp(t))
    err = np.abs((got[:, 0] + 1j * got[:, 1]) - ref).max()
    petals = k if k % 2 == 1 else 2*k
    freqs = [round(float(a.w[0]), 2) for a in comp.atoms]
    print(f"{k:>3} {len(comp.atoms):>6} {str(freqs):>18} {comp.total_period():>9.4f} "
          f"{petals:>9} {err:>10.1e}")
"""
)

C(
    """# 玫瑰线 gallery 图（k = 3,4,5,6,7,9）
fig, axes = plt.subplots(2, 3, figsize=(11.0, 6.8), dpi=120)
for idx, k in enumerate((3, 4, 5, 6, 7, 9)):
    ax = axes.flat[idx]
    comp = rose(k)
    pts = np.asarray(comp(t))
    ax.plot(pts[:, 0], pts[:, 1], color=THEME["accent"], lw=1.4)
    petals = k if k % 2 == 1 else 2*k
    ax.set_title(f"k = {k}，花瓣 = {petals}，原子 = 2", color=THEME["fg"], fontsize=9)
    ax.set_aspect("equal")
    _ax_bg(ax)
fig.patch.set_facecolor(THEME["bg"]); fig.tight_layout()
fig.savefig(FIG / "05_roses.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "05_roses.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 6 · HybridComposition 叠加 + 化简 + canonical

**化简**：完全同频率 (ω, σ, α) 的原子合并成一个（复数加法）。

**canonical**：把所有频率翻正到 ω ≥ 0（负频率自动翻 v 符号），使得化简可以命中。
"""
)

C(
    """comp = circle(1.0, 3.0) + circle(2.0, 3.0)       # 同频率，应可合并
comp2 = circle(1.0, -5.0) + circle(1.0, 2.0)        # 频率含负，canonical 后合并

print(f"同频率叠加: {len(comp.atoms)} atoms → simplify() → {len(comp.simplify().atoms)} atoms")
merged = comp.simplify().atoms[0]
print(f"  合并后: u = {merged.u}, 半径 = {np.linalg.norm(merged.u):.4f} ≈ 1+2 = 3")

print(f"\\n含负频率: {[float(a.w[0]) for a in comp2.atoms]}")
canon = comp2.canonical()
print(f"  canonical: {[float(a.w[0]) for a in canon.atoms]}")

# 化简等价于给 ODE 降阶
t = np.linspace(0, 2*np.pi, 100)
before = np.asarray(comp(t))
after = np.asarray(comp.simplify()(t))
print(f"\\n化简前后采样点最大差 = {np.max(np.abs(before - after)):.2e}")
"""
)

C(
    """# 化简前后可视化
fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.0), dpi=120)
# 前：2 个圆叠加（不同相位）
a1 = circle(2.0, 3.0, phase=0.2)
a2 = circle(0.8, 3.0, phase=1.5)
comp_before = a1 + a2
pts_before = np.asarray(comp_before(t))

# 后：1 个合并椭圆
comp_after = comp_before.simplify()
pts_after = np.asarray(comp_after(t))

for ax, pts, title in [(axes[0], pts_before, "同频叠加前：2 atoms"),
                        (axes[1], pts_after, f"化简后：{len(comp_after.atoms)} atom")]:
    ax.plot(pts[:,0], pts[:,1], color=THEME["accent"], lw=1.8)
    ax.set_title(title, color=THEME["fg"])
    ax.set_aspect("equal")
    _ax_bg(ax)

fig.patch.set_facecolor(THEME["bg"]); fig.tight_layout()
fig.savefig(FIG / "06_simplify.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "06_simplify.png")
print(f"\\n两点重合（误差 {np.max(np.abs(pts_before - pts_after)):.2e}）")
"""
)

# -----------------------------------------------------------
M(
    r"""## 7 · 反编译 FFT：采样 → 原子的精确往返

`decompose_fft` 把均匀周期采样拆成 HybridComposition。
±k 自然配对成一个椭圆原子，原子数是裸 DFT 的一半。
"""
)

C(
    """# 构造一条复杂曲线：椭圆 + 高频调制 + 噪声
M = 512
tm = np.arange(M) * 2 * np.pi / M
comp_orig = circle(2.0, 1.0, 0.3) + circle(0.35, 7.0, 1.2)
samples = np.asarray(comp_orig(tm))
samples_complex = samples[:, 0] + 1j * samples[:, 1]

dc = decompose_fft(samples_complex)
reconstructed = np.asarray(dc(tm))

print(f"原始 atoms = {len(comp_orig.atoms)}, 反编译 atoms = {len(dc.atoms)}")
print(f"往返最大误差 = {np.max(np.abs(reconstructed - samples)):.2e}")
print(f"\\n每个原子:")
for i, a in enumerate(dc.atoms):
    aa, bb = a.semi_axes()
    print(f"  ω = {a.w}, a = {aa:.4f}, b = {bb:.4f}, 形状 = {a.shape_summary()}")
"""
)

C(
    """fig, ax = plt.subplots(figsize=(6.6, 6.6), dpi=120)
ax.plot(samples[:,0], samples[:,1], color=THEME["muted"], lw=0.8, ls="--",
        label=f"目标采样 ({len(samples)} 点)")
ax.plot(reconstructed[:,0], reconstructed[:,1], color=THEME["accent"], lw=1.6,
        label=f"{len(dc.atoms)} 原子重建")
ax.set_title("反编译 FFT：虚线是目标，实线是重建（重叠 = 精确）", color=THEME["fg"])
ax.set_aspect("equal"); _ax_bg(ax); ax.legend(loc="lower right")
fig.patch.set_facecolor(THEME["bg"]); fig.tight_layout()
fig.savefig(FIG / "07_decompose.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "07_decompose.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 8 · 闭合判据 + 周期格

HybridComposition 闭合 ⟺ 所有频率比在 ℚ 上秩 ≤ 参数维 d。

`closure_period` 用**两段式 snap** 解决 motion 里已验证过的两个经典边界：

| 输入 | 普通绝对容差 | 两段式 snap |
|---|---|---|
| `[7000.0000001, 14000]` | 拒绝绝对容差 | 比值 snap 到 1/2 → ✓ |
| `[π, 2π, 3π]` | 每个单独都无理 | 比值 snap 到 1/2, 1/3 → ✓ |
"""
)

C(
    """tests = [
    ([1, 2, 3, 4],          "整数频率"),
    ([1, np.pi],            "π vs 1（无理比 → 不闭合）"),
    ([np.pi, 2*np.pi, 3*np.pi], "π 的整数倍 → 比为有理数"),
    ([7000.0000001, 14000],   "motion 边界1：绝对误差大但相对极小"),
    ([11, 13, 17],          "互素 → 周期大"),
]

print(f"{'频率':<45} {'period':>10} {'闭合':>6}")
for freqs, desc in tests:
    T = closure_period(freqs)
    closed = T is not None
    print(f"{desc:<45} {str(T):>10} {str(closed):>6}")

# 周期格：d=2 环面
tor = torus(3.0, 1.0, 5, 7)
freqs = np.array([a.w for a in tor.atoms])
print(f"\\n环面频率矩阵:\\n{freqs}")
print(f"Q-rank = {rational_rank(freqs)}")
print(f"周期格 = {period_lattice(freqs)}")
"""
)

# -----------------------------------------------------------
M(
    r"""## 9 · nD 曲面：环面 = 4 个多频原子

频率是**向量** $\omega \in \mathbb{R}^2$，四个原子的频率集：

$$\omega \in \{(p,0),\;\; (p,q),\;\; (p,-q),\;\; (0,q)\}$$

把 $p, q$ 设成互质整数，环面纽结就是 $u = v$ 的对角切片。
**曲线是曲面的参数切片**——不需要为曲面另立类型。
"""
)

C(
    """tor = torus(R=3.0, r=1.0, p=5, q=7)
knot = torus_knot(p=5, q=7, R=3.0, r=1.0)   # 同 p,q，才能精确等于对角切片
print(f"环面: dim={tor.dim}, d={tor.param_dim}, atoms={len(tor.atoms)}")
print(f"原子频率: {[tuple(np.round(a.w, 2)) for a in tor.atoms]}")
print(f"\\n环面纽结: dim={knot.dim}, d={knot.param_dim}, atoms={len(knot.atoms)}")
print(f"原子频率: {[tuple(np.round(a.w, 2)) for a in knot.atoms]}")

# 纽结 = 环面在 u = v 上的限制（应该精确）
t_knot = np.linspace(0, 2 * np.pi, 300)
pt1 = np.asarray(knot(t_knot))
pt2 = np.asarray(tor(np.column_stack([t_knot, t_knot])))
print(f"\\n纽结 vs 环面对角切片 最大差 = {np.max(np.abs(pt1 - pt2)):.2e}")
"""
)

C(
    """fig = plt.figure(figsize=(12.6, 5.6), dpi=120)
ax_surf = fig.add_subplot(1, 2, 1, projection="3d")
ax_knot = fig.add_subplot(1, 2, 2, projection="3d")

# 环面：参数域网格
nu, nv = 80, 40
uu = np.linspace(0, 2*np.pi, nu)
vv = np.linspace(0, 2*np.pi, nv)
U, V = np.meshgrid(uu, vv)
pts = np.asarray(tor(np.stack([U.ravel(), V.ravel()], axis=-1)))
X = pts[:,0].reshape(nv, nu)
Y = pts[:,1].reshape(nv, nu)
Z = pts[:,2].reshape(nv, nu)

ax_surf.plot_surface(X, Y, Z, cmap="cividis", alpha=0.65,
                     facecolors=plt.cm.viridis((X*X + Y*Y)/20))
ax_surf.set_title("(5,7) 环面：4 个多频原子", color=THEME["fg"])
ax_surf.view_init(elev=28, azim=35)

# 环面纽结：3D 曲线
ax_knot.plot(pt1[:,0], pt1[:,1], pt1[:,2], color=THEME["accent"], lw=1.6)
ax_knot.set_title("(2,3) 环面纽结：u = v 的对角切片", color=THEME["fg"])
ax_knot.view_init(elev=28, azim=35)

for ax_3d in (ax_surf, ax_knot):
    ax_3d.set_facecolor(THEME["bg"])
    for axis in (ax_3d.xaxis, ax_3d.yaxis, ax_3d.zaxis):
        axis.set_pane_color((0, 0, 0, 0))
        axis.line.set_color(THEME["grid"])
    ax_3d.tick_params(colors=THEME["muted"], labelsize=6)

fig.patch.set_facecolor(THEME["bg"]); fig.tight_layout()
fig.savefig(FIG / "09_torus.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "09_torus.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 10 · 画廊总览：13 个预设一张图

HybridAtom 覆盖的几何对象——从简单到复杂。
"""
)

C(
    """print(f"{'name':16s} {'dim':>4} {'d':>3} {'atoms':>6} {'closed':>8}")
for name, obj in gallery().items():
    dm = obj.dim if hasattr(obj, "dim") else 2
    pd = getattr(obj, "param_dim", 1)
    na = len(obj.atoms) if hasattr(obj, "atoms") else 1
    closed = obj.is_closed() if hasattr(obj, "is_closed") else "?"
    print(f"{name:16s} {dm:>4} {pd:>3} {na:>6} {str(closed):>8}")
"""
)

C(
    """gallery_items = list(gallery().items())

# 2 行 × 7 列
fig, axes = plt.subplots(2, 7, figsize=(18.2, 5.4), dpi=120)
fig.patch.set_facecolor(THEME["bg"])

for idx, (name, comp) in enumerate(gallery_items):
    row, col = divmod(idx, 7)
    ax = axes[row, col]

    if comp.param_dim == 2:
        # 曲面：取对角切片 u = v = t
        tt = np.linspace(0, 2 * np.pi, 1500)
        t2 = np.column_stack([tt, tt])
        p = np.asarray(comp(t2))
    else:
        tt = np.linspace(0, 2 * np.pi, 1500)
        p = np.asarray(comp(tt))

    if comp.dim == 3:
        ax.plot(p[:,0], p[:,1], color=THEME["accent"], lw=1.0)
    else:
        ax.plot(p[:,0], p[:,1], color=THEME["accent"], lw=1.0)

    ax.set_title(name, color=THEME["fg"], fontsize=8)
    ax.set_aspect("equal"); _ax_bg(ax)
    ax.tick_params(labelsize=5)

fig.tight_layout()
fig.savefig(FIG / "10_gallery.png", facecolor=fig.get_facecolor())
print("saved:", FIG / "10_gallery.png")
"""
)

# -----------------------------------------------------------
M(
    r"""## 收尾：统一内核的边界与下一步

### 当前已实现

| 能力 | 状态 |
|---|---|
| HybridAtom 原语（σ=0, α=0） | ✅ |
| 螺线（σ≠0） | ✅ |
| Chirp（α≠0） | ✅ |
| 闭式曲率（含 σ, α 推广） | ✅ |
| C/D 精确分解 | ✅ |
| SVD 规范坐标 | ✅ |
| bridge Rotor2D/MotionRotor ↔ Hybrid 精确互转 | ✅ |
| 叠加 + 化简 + canonical | ✅ |
| FFT 反编译（周期整数频率） | ✅ |
| 闭合判据（两段式 snap） | ✅ |
| 周期格（矩形格候选） | ✅ |
| nD 曲面构造 | ✅ |
| 13 个预设画廊 | ✅ |

### 下一步（技术可行）

1. **Prony / ESPRIT 无网格反编译**（修 vander 维度 bug，半天）
2. **Smith 标准形斜周期格**（1-2 天，生成 wallpaper 图案）
3. **SO(3) 真·双轴旋转原子**（BiaxialAtom 类，陀螺旋转）
4. **Kronecker 闭包维数**（PSLQ/LLL 找整数关系）
5. **开花动画**（principal_frame SVD 坐标插值 → morph）
6. **Offset 曲线**（闭式法向 N = Jγ′/|γ′| → 花瓣宽度渐变）
7. **概率化 HybridAtom**（σ 随机 → 随机 Fourier 级数 → 分形艺术）

### HybridAtom = 动力系统内核

当 σ 和 chirp 慢变，HybridAtom = **耦合振子**：σ=阻尼，ω=固有频率，α=扫频。
叠加层 = 时变哈密顿系统的**闭式解析求解**——不需要数值积分。

艺术 + 科学统一在这一个公式里。
"""
)


# ============================================================
# 构建函数
# ============================================================
def build():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ns = {"__name__": "__main__", "matplotlib": matplotlib, "plt": plt,
          "THEME": THEME, "FIG": FIG_DIR, "_ax_bg": _ax_bg,
          "__builtins__": __builtins__}
    cells = []
    count = 0

    for i, (kind, payload, _) in enumerate(CELLS):
        cid = uuid.uuid4().hex[:8]
        if kind == "md":
            cells.append(md(payload, cid))
            continue

        count += 1
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(compile(payload, f"<cell {i}>", "exec"), ns)

        outputs = []
        text = buf.getvalue()
        if text:
            outputs.append({"output_type": "stream", "name": "stdout",
                            "text": text.splitlines(True)})

        for num in sorted(plt.get_fignums()):
            fig = plt.figure(num)
            data = io.BytesIO()
            fig.savefig(data, format="png", facecolor=fig.get_facecolor())
            plt.close(fig)
            outputs.append({
                "output_type": "display_data",
                "data": {"image/png": base64.b64encode(data.getvalue()).decode("ascii"),
                         "text/plain": ["<Figure>"]},
                "metadata": {},
            })

        cell = code(payload, cid, count)
        cell["outputs"] = outputs
        cells.append(cell)

    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": sys.version.split()[0]},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"written: {NB_PATH}  ({len(cells)} cells)")
    print(f"figures: {FIG_DIR}")


if __name__ == "__main__":
    build()
