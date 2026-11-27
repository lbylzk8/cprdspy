"""生成 notebooks/motion_kernel_tour.ipynb（自包含：运行本脚本会把所有图与动画写好）。

用法：
    cd notebooks
    python build_motion_notebook.py

依赖：matplotlib + pillow（不需要 nbconvert / nbformat / jupyter）。
原理：按顺序 exec 每个 cell，抓取 stdout 与所有打开的 figure（存成 PNG 并内嵌
base64），拼成合法的 ipynb v4 JSON。这样 notebook 打开即带全部输出，
同时本脚本也能在环境里重新生成。
"""

from __future__ import annotations

import base64
import contextlib
import io
import json
import sys
import uuid
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

NB_PATH = Path(__file__).resolve().parent / "motion_kernel_tour.ipynb"
FIG_DIR = Path(__file__).resolve().parent / "figures"


def md(text, cid):
    return {
        "cell_type": "markdown",
        "id": cid,
        "metadata": {},
        "source": text.splitlines(True),
    }


def code(src, cid, count):
    return {
        "cell_type": "code",
        "id": cid,
        "execution_count": count,
        "metadata": {},
        "outputs": [],
        "source": src.splitlines(True),
    }


# ----------------------------------------------------------------------
CELLS = []


def M(text):
    CELLS.append(("md", text, None))


def C(src, save=None):
    CELLS.append(("code", src, save))


# ======================================================================
M(
    r"""# CPR Motion Kernel · 观星台

**从「圆」到「椭圆原子」，从曲线到曲面。**

`cprdspy/motion` 的内核只有一条公式：

$$R''(t)=-\omega^2R(t)\quad\Longrightarrow\quad R(t)=u\cos\theta+v\sin\theta,\qquad \theta=\omega\cdot t$$

其中 $u=R(0)$ 是初始位置，$v=\dot R(0)/\omega$ 是初始速度除以角频率。
圆不是基本对象，而是 $|u|=|v|$、$u\perp v$ 的**退化特例**；线段是 $u\parallel v$ 的退化；
一般情形就是椭圆。频率 $\omega$ 还是一个**向量**——$d=1$ 给曲线，$d=2$ 直接给曲面。

本 notebook 的十个站点：

1. 原子：圆 / 椭圆 / 线段
2. 闭式几何量（曲率与速度）
3. 叠加，以及解析曲率对拍数值曲率
4. 频谱：复平面上的两组反向圆
5. 反编译：几何 → 程序，$C_\varepsilon$
6. 动画：本轮链
7. 多一维：环面曲面与它的对角切片
8. 动画：旋转环面
9. 动画：逐原子逼近
10. 收尾：API 与下一步

> 本 notebook 由 `build_motion_notebook.py` 生成，所有图与 GIF 都在 `figures/` 里。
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

from cprdspy.motion import (
    MotionRotor, MotionComposition, circle, ellipse, from_complex,
    torus, torus_knot, decompose, decomposition_error, complexity,
)
from cprdspy.motion.plot import (
    THEME, style_axes_2d, plot_curve, plot_epicycles, plot_atoms,
    plot_spectrum, plot_surface, plot_knot_3d, plot_error, preview,
)
from cprdspy.motion.animate import (
    animate_chain, animate_curve, animate_decompose, animate_surface,
)

FIG = pathlib.Path("figures"); FIG.mkdir(exist_ok=True)

print("matplotlib", matplotlib.__version__, "| numpy", np.__version__)
print("原子：R(t) = u cos θ + v sin θ,  θ = ω·t；频率是向量，曲面只是 t 多一维。")
"""
)

# ----------------------------------------------------------------------
M(
    r"""## 1 · 原子：一个 ODE 的解

三行构造，三种退化：

| 构造 | 含义 | 判定 |
|---|---|---|
| `circle(r, ω, φ)` | $u=r e^{i\varphi}$、$v=ir e^{i\varphi}$ | `is_circular()` |
| `ellipse(a, b, angle=θ)` | $u,v$ 任意线性无关 | 一般椭圆 |
| `MotionRotor(u, v)`，`u∥v` | 一维振动 | `is_segment()` |

半轴来自 $M^\top M$（$M=[\,u\;\;v\,]$）的特征值，面积是 $\pi|u\wedge v|$ —— 都是闭式，没有采样近似。
"""
)

C(
    """a_circle  = circle(1.0, 1.0)
a_ellipse = ellipse(1.6, 0.6, frequency=1.0, angle=0.35)
a_segment = MotionRotor([1.0, 0.0], [0.8, 0.0], 1.0)     # u ∥ v → 线段

print(f"{'原子':<9}{'a':>7}{'b':>7}{'面积':>10}{'κ(0)':>9}    判定")
for name, a in [("circle", a_circle), ("ellipse", a_ellipse), ("segment", a_segment)]:
    aa, bb = a.semi_axes()
    kind = "圆" if a.is_circular() else ("线段" if a.is_segment() else "椭圆")
    print(f"{name:<9}{aa:7.3f}{bb:7.3f}{a.area():10.3f}{float(a.curvature(0.0)):9.3f}    {kind}")

print("\\n半轴 = √λ±(MᵀM)；面积 = π|u∧v|；κ = |u∧v| / |u cosθ − v sinθ|³")
"""
)

C(
    """fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6), dpi=120)
titles = ["圆：|u|=|v| 且 u⊥v", "椭圆：u, v 任意线性无关", "线段：u∥v（一维振动）"]
for ax, atom, title in zip(axes, [a_circle, a_ellipse, a_segment], titles):
    plot_curve(atom, n=700, color_by="speed", lw=2.4, ax=ax, title=title, cbar=False)
fig.patch.set_facecolor(THEME["bg"])
fig.tight_layout()
""",
    "01_atoms.png",
)

# ----------------------------------------------------------------------
M(
    r"""## 2 · 闭式几何量

椭圆 $R(t)=u\cos\theta+v\sin\theta$ 的曲率有闭式：

$$\kappa(t)=\frac{|u\wedge v|}{\left|u\cos\theta-v\sin\theta\right|^{3}}$$

$\omega$ 在分子分母同时出现三次，直接抵消——所以曲率与转速无关。顶点处 $\kappa=a/b^2$，共顶点处 $\kappa=b/a^2$。

顺便看一个常被误解的点：**等角速参数化不等于等速运动**，$|\dot\gamma|$ 在椭圆上是变化的。
"""
)

C(
    """t = np.linspace(0, 2 * np.pi, 900)
kappa = a_ellipse.curvature(t)
speed = a_ellipse.speed(t)
a_maj, b_min = a_ellipse.semi_axes()

fig, axes = plt.subplots(1, 2, figsize=(12.4, 3.8), dpi=120)
axes[0].plot(t, kappa, color=THEME["accent"], lw=1.8)
style_axes_2d(axes[0], "κ(t)：顶点 a/b²，共顶点 b/a²")
axes[0].set_aspect("auto")
axes[0].annotate(f"a/b² = {a_maj / b_min**2:.2f}",
                 xy=(0, kappa[0]), xytext=(10, -6), textcoords="offset points",
                 color=THEME["muted"], fontsize=9)
axes[0].annotate(f"b/a² = {b_min / a_maj**2:.2f}",
                 xy=(np.pi / 2, kappa[len(kappa)//4]), xytext=(-46, 8),
                 textcoords="offset points", color=THEME["muted"], fontsize=9)

axes[1].plot(t, speed, color=THEME["cool"][2], lw=1.8)
style_axes_2d(axes[1], "|γ′(t)|：等角速 ≠ 等速")
axes[1].set_aspect("auto")
fig.patch.set_facecolor(THEME["bg"])
fig.tight_layout()
""",
    "02_geometry.png",
)

# ----------------------------------------------------------------------
M(
    r"""## 3 · 叠加：仍然是加法

$$\gamma(t)=\text{offset}+\sum_k\left(u_k\cos\theta_k+v_k\sin\theta_k\right)$$

三个圆叠成一个"花"。着色用的是**解析曲率**——不是数值差分。下面第二个图把解析值与中心差分对比，
误差在 $10^{-6}$ 量级，说明闭式公式和数值实现是一致的（而不是两套各自为政的代码）。
"""
)

C(
    """comp = circle(2.2, 1.0) + circle(0.85, 7.0, 0.40) + circle(0.32, 13.0, 1.70)
print(comp)
print(f"周期 T = {comp.period():.6f}   闭合 = {comp.is_closed()}   rank_Q = {comp.frequency_rank()}")

fig, ax = plt.subplots(figsize=(6.6, 6.6), dpi=120)
plot_curve(comp, n=4000, color_by="curvature", lw=1.9, ax=ax, title="三重叠加，按曲率 κ 着色")
""",
    "03_composition.png",
)

C(
    """t = np.linspace(0.05, 6.2, 400)
h = 1e-5
v = (comp(t + h) - comp(t - h)) / (2 * h)
acc = (comp(t + h) - 2 * comp(t) + comp(t - h)) / h**2
s2 = np.sum(v * v, axis=-1); a2 = np.sum(acc * acc, axis=-1); va = np.sum(v * acc, axis=-1)
kappa_num = np.sqrt(np.maximum(s2 * a2 - va * va, 0)) / np.sqrt(s2) ** 3
err = np.abs(comp.curvature(t) - kappa_num) / np.maximum(kappa_num, 1e-12)

fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=120)
ax.semilogy(t, err, color=THEME["cool"][1], lw=1.4)
style_axes_2d(ax, "解析曲率 vs 中心差分数值曲率：相对误差")
ax.set_aspect("auto")
ax.set_xlabel("t", color=THEME["muted"])
ax.set_ylabel("相对误差", color=THEME["muted"])
""",
    "04_curvature_error.png",
)

# ----------------------------------------------------------------------
M(
    r"""## 4 · 频谱：复平面上的两组反向圆

2D 里每个原子对应一对反向旋转的圆：

$$C e^{ik\theta}+D e^{-ik\theta},\qquad u=C+D,\quad v=i(C-D)$$

- 圆 $\iff D=0$（只需一个方向）
- 椭圆 $\iff$ 两个方向都有，半径 $|C|$、$|D|$ 一般不相等，半轴 $|C|+|D|$ 与 $\big||C|-|D|\big|$
"""
)

C(
    """fig, axes = plot_spectrum(comp, title="频谱：实线 = C（正频率），虚线 = D（负频率）")
""",
    "05_spectrum.png",
)

# ----------------------------------------------------------------------
M(
    r"""## 5 · 反编译：几何 → 程序

一个谐波 = 一个椭圆原子。所以 `decompose` 把一条采样曲线拆成 $N$ 个原子，
原子数就是这段程序的行数，误差就是它的运行时精度：

$$C_\varepsilon(\gamma)=\min\{\,N:\ \varepsilon(N)<\varepsilon\,\}$$

下面这条曲线（一个带五瓣调制的圆 + 一个高频分量）在频域里只有少数几项，
所以 $N=1,2,3,\dots$ 的误差会断崖式下降——这正是 $C_\varepsilon$ 的直观含义。
"""
)

C(
    """tt = np.linspace(0, 2 * np.pi, 512, endpoint=False)
z = np.exp(1j * tt) * (1.0 + 0.55 * np.cos(5 * tt)) + 0.18 * np.exp(1j * 9 * tt)
samples = z

rose = decompose(samples)
print(f"采样 {len(samples)} 点 → 分解出 {len(rose)} 个原子")
print(rose)
for n in range(1, len(rose) + 1):
    sub = MotionComposition(rose.rotors[:n], rose.offset)
    ws = ", ".join(str(tuple(np.round(r.w, 2))) for r in sub.rotors)
    print(f"N = {n:2d}   ε = {decomposition_error(sub, samples):.3e}   ω = {ws}")
"""
)

C(
    """t = np.arange(len(samples)) * 2 * np.pi / len(samples)
pos = np.asarray(rose(t))

fig, ax = plt.subplots(figsize=(6.6, 6.6), dpi=120)
ax.plot(samples.real, samples.imag, color=THEME["muted"], lw=1.0, ls="--", alpha=0.75, label="目标采样")
ax.plot(pos[:, 0], pos[:, 1], color=THEME["accent"], lw=1.7, label=f"{len(rose)} 原子重建")
style_axes_2d(ax, "反编译：虚线是目标，实线是重建")
ax.legend(loc="lower right", facecolor=THEME["panel"], edgecolor=THEME["grid"],
          labelcolor=THEME["fg"], framealpha=0.9)
""",
    "06_decompose.png",
)

C(
    """ns = np.arange(1, len(rose) + 1)
errs = [decomposition_error(MotionComposition(rose.rotors[:n], rose.offset), samples) for n in ns]

fig, ax = plt.subplots(figsize=(7.2, 3.8), dpi=120)
plot_error(ns, errs, ax=ax, title="C_ε：每加一个原子，误差掉一个数量级以上")
ax.set_aspect("auto")
""",
    "07_error.png",
)

# ----------------------------------------------------------------------
M(
    r"""## 6 · 动画：本轮链

把每个原子自己的椭圆按振幅从大到小串起来：花臂由外向内传递位置，笔尖描出整条曲线。

观感上像托勒密的本轮体系——但它其实是傅里叶级数的几何化，
每一个椭圆都是一个精确的二次型轨道，不是近似。
"""
)

C(
    """gif_chain = animate_chain(rose, frames=100, fps=25, path=str(FIG / "chain.gif"))
print("saved:", gif_chain, f"{pathlib.Path(gif_chain).stat().st_size/1e6:.2f} MB")
preview(gif_chain)
""",
    "08_chain_preview.png",
)

M(
    """<img src="figures/chain.gif" width="520" alt="epicycle chain">

*本轮链：椭圆套娃 → 笔尖轨迹。*
"""
)

# ----------------------------------------------------------------------
M(
    r"""## 7 · 多一维：环面 = 4 个多频原子

$$x+iy=Re^{ipu}+\tfrac r2 e^{i(pu+qv)}+\tfrac r2 e^{i(pu-qv)},\qquad z=\operatorname{Im}\!\big(re^{iqv}\big)$$

频率是**向量** $(p,0)$、$(p,q)$、$(p,-q)$、$(0,q)$。把 $u=v=t$ 代入，同一个表达式给出 $(p,q)$ 环面纽结——
**曲线是曲面的对角切片**，这也是不需要为曲面另立类型的根本原因。

面片颜色是面积元 $|\partial_u\times\partial_v|$；亮黄线就是对角切片。
"""
)

C(
    """surf = torus(R=3.0, r=1.0, p=5, q=7)
knot = torus_knot(R=3.0, r=1.0, p=5, q=7)
print(surf)
print("周期格 T =", tuple(round(x, 6) for x in surf.period_lattice()), "  rank_Q =", surf.frequency_rank())
print("纽结 = 曲面在 u = v 上的限制：", np.allclose(knot(np.linspace(0, 2*np.pi, 250)),
      surf(np.column_stack([np.linspace(0, 2*np.pi, 250)] * 2)), atol=1e-12))

fig = plt.figure(figsize=(12.6, 6.0), dpi=120)
ax_left = fig.add_subplot(1, 2, 1, projection="3d")
ax_right = fig.add_subplot(1, 2, 2, projection="3d")
plot_surface(surf, nu=150, nv=96, ax=ax_left, title="环面曲面：4 个多频原子，颜色 = |∂u × ∂v|")
plot_knot_3d(knot, ax=ax_right, title="(5,7) 环面纽结：u = v 的对角切片")
fig.patch.set_facecolor(THEME["bg"])
fig.tight_layout()
""",
    "09_torus.png",
)

# ----------------------------------------------------------------------
M(
    r"""## 8 · 动画：旋转环面

固定曲面、只转视角——顺便看清它确实是 4 个原子叠出来的，而不是一个公式画出来的。
"""
)

C(
    """gif_torus = animate_surface(surf, frames=56, fps=18, path=str(FIG / "torus.gif"))
print("saved:", gif_torus, f"{pathlib.Path(gif_torus).stat().st_size/1e6:.2f} MB")
preview(gif_torus)
""",
    "10_torus_preview.png",
)

M(
    """<img src="figures/torus.gif" width="480" alt="rotating torus">

*只转视角，不重建面。*
"""
)

# ----------------------------------------------------------------------
M(
    r"""## 9 · 动画：逐原子逼近

同一组原子按振幅顺序逐个加入：$N=1$ 是一个圆，$N=2$ 开始出尖角，最后贴合目标。
这张图就是 $C_\varepsilon$ 的可视化版本。
"""
)

C(
    """gif_grow = animate_decompose(samples, comp=rose, frames=32, fps=8, path=str(FIG / "grow.gif"))
print("saved:", gif_grow, f"{pathlib.Path(gif_grow).stat().st_size/1e6:.2f} MB")
preview(gif_grow)
""",
    "11_grow_preview.png",
)

M(
    """<img src="figures/grow.gif" width="480" alt="grow atoms">

*N 递增：虚线是目标，实线是当前重建。*
"""
)

# ----------------------------------------------------------------------
M(
    r"""## 10 · 收尾

### API 速查

| 需要 | 调用 |
|---|---|
| 造原子 | `circle(r, ω, φ)` / `ellipse(a, b, angle=θ)` / `MotionRotor(u, v, ω)` |
| 叠加 | `r1 + r2`，闭式 `velocity / acceleration / curvature` |
| 周期 | `comp.period()` / `comp.period_lattice()` / `comp.frequency_rank()` |
| 反编译 | `decompose(samples, n_harmonics=…)` / `complexity(samples, tol)` |
| 切段 | `comp.trim(t0, t1)` → `Arc`，再 `arc(0.5)`、`arc.length()` |
| 画 | `plot_curve / plot_epicycles / plot_spectrum / plot_surface` |
| 动 | `animate_chain / animate_curve / animate_decompose / animate_surface` |

### 这一层的边界

- 原子 = **常系数线性 ODE 的解**；超椭圆、chirp、球面转子不是原子，是 gauge / Curve 层的东西。
- 周期格目前只实现可分离矩形格（Smith 标准形留给后续）。
- 非整数频率的稀疏拟合（variable projection / ESPRIT）是 $C_\varepsilon$ 的研究路线，不是工程活。

### 下一步候选

1. `plot_phases`：相位-振幅的极坐标谱（看清"每瓣属于哪个原子"）。
2. 曲面交互：plotly 版本的环面 + 纽结，可拖拽。
3. 把 `trim` 接进旧 `flowers`/`stars` 的绘图，验证旧 API 能否全部由 `motion` 复现。
"""
)


# ======================================================================
def build():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ns = {"__name__": "__main__", "matplotlib": matplotlib, "plt": plt, "__builtins__": __builtins__}
    cells = []
    count = 0

    for i, (kind, payload, save) in enumerate(CELLS):
        cid = uuid.uuid4().hex[:8]
        if kind == "md":
            cells.append(md(payload, cid))
            continue

        count += 1
        buf_out = io.StringIO()
        with contextlib.redirect_stdout(buf_out):
            exec(compile(payload, f"<cell {i}>", "exec"), ns)

        outputs = []
        text = buf_out.getvalue()
        if text:
            outputs.append(
                {"output_type": "stream", "name": "stdout", "text": text.splitlines(True)}
            )

        figs = []
        for num in sorted(plt.get_fignums()):
            fig = plt.figure(num)
            data = io.BytesIO()
            fig.savefig(data, format="png", facecolor=fig.get_facecolor())
            figs.append(data.getvalue())
            plt.close(fig)

        if save and figs:
            (FIG_DIR / save).write_bytes(figs[0])

        for png in figs:
            outputs.append(
                {
                    "output_type": "display_data",
                    "data": {
                        "image/png": base64.b64encode(png).decode("ascii"),
                        "text/plain": ["<Figure>"],
                    },
                    "metadata": {},
                }
            )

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
