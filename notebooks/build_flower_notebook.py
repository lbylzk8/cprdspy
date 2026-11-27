"""生成 notebooks/flower_gallery.ipynb（"花 = 两个圆"）。

用法：
    cd notebooks
    python build_flower_notebook.py

原理与 build_nd_notebook.py 相同：按顺序 exec 每个 cell，抓 stdout 与 figure，
存 PNG 并内嵌 base64，拼成合法 ipynb v4 JSON。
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


ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

NB_PATH = pathlib.Path(__file__).resolve().parent / "flower_gallery.ipynb"
FIG_DIR = pathlib.Path(__file__).resolve().parent / "figures_flower"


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


# ======================================================================
M(
    r"""# CPR · 花 = 两个圆

**一朵玫瑰线，是几段运动？**

答案是 **2**。

$$\cos(k\theta)\,e^{i\theta}=\tfrac12 e^{i(k+1)\theta}+\tfrac12 e^{i(1-k)\theta}$$

两个圆、等半径 $\tfrac12$、频率 $k+1$ 与 $1-k$（反向）。花瓣的"复杂"来自两个频率**接近**（拍频），
不来自原子数量。所以"采样 2000 个点画花"与"两个原子写花"是同一朵花的两种**参数化**，
但后者可以求导、求曲率、求周期、反编译回来 —— 前者只是一堆点。

本 notebook 的站点：

1. 玫瑰线的两个原子（含 $k$ 奇偶与周期的关系）
2. 两个圆如何"滚"出花瓣（本轮合成图）
3. 2000 个点 vs 2 个原子：$C_\varepsilon=2$
4. 整张 gallery 表：心形线、万花尺、利萨如、三叶结
5. 边界：什么时候"两个圆"不够用
"""
)

C(
    """import numpy as np
import matplotlib.pyplot as plt

from cprdspy.motion import (
    rose, lima_con, epitrochoid, lissajous, trefoil, gallery,
    decompose, decomposition_error, closure_period,
)
from cprdspy.motion.plot import THEME, style_axes_2d, plot_error

FIG = FIG_DIR
FIG.mkdir(parents=True, exist_ok=True)
np.set_printoptions(precision=6, suppress=True)
"""
)

M(
    r"""## 1 · 玫瑰线：两个圆的恒等式

$$
\cos(k\theta)e^{i\theta}=\tfrac12\big(e^{i(k+1)\theta}+e^{i(1-k)\theta}\big)
$$

右端每一项是**一个圆转子**（$u\perp v$、$|u|=|v|=\tfrac12$）。于是

- **原子数 = 2**，与 $k$ 无关；
- **花瓣数** $=k$（$k$ 奇）/ $2k$（$k$ 偶）—— 由频率差 $\gcd(k+1,\\,k-1)$ 决定；
- **闭合周期**：$T=\pi$（$k$ 奇）/ $2\pi$（$k$ 偶）。

最后一条可以直接由 `closure_period` 算出，不需要数花瓣。
"""
)

C(
    """t = np.linspace(0, 2 * np.pi, 600)
print(f"{'k':>3} {'atoms':>6} {'freqs':>14} {'period':>9} {'max err':>10}")
for k in (3, 4, 5, 6, 7):
    comp = rose(k)
    z = np.cos(k * t) * np.exp(1j * t)          # 教科书写法：采 600 点
    got = np.asarray(comp(t))
    err = np.abs((got[:, 0] + 1j * got[:, 1]) - z).max()
    print(f"{k:>3} {len(comp):>6} {str(sorted(r.frequency for r in comp.rotors)):>14}"
          f" {comp.period():>9.4f} {err:>10.1e}")
"""
)

M(
    r"""## 2 · 两个圆怎么"滚"出花瓣

把每个原子看成一个贴在原点的向量：$\vec p_1=\tfrac12 e^{i(k+1)\theta}$、$\vec p_2=\tfrac12 e^{i(1-k)\theta}$。
首尾相接，末端就是花上的点 —— 这就是托勒密的本轮，只不过两轮都半径为 $\tfrac12$、方向相反。

下面的图：虚线是两个圆各自的轨道，折线是每一时刻的两段向量，橙线是它们的和（花本身）。
"""
)

C(
    """ks = (3, 4, 5)
fig = plt.figure(figsize=(13.0, 4.4), dpi=120)

for idx, k in enumerate(ks, start=1):
    ax = fig.add_subplot(1, 3, idx)
    style_axes_2d(ax, f"k = {k}   petals = {k if k % 2 else 2 * k}   atoms = 2")

    th = np.linspace(0, 2 * np.pi, 900)
    for kk, col in (((k + 1), THEME["cool"][1]), ((1 - k), THEME["cool"][3])):
        ax.plot(0.5 * np.cos(kk * th), 0.5 * np.sin(kk * th), color=col,
                lw=0.9, ls="--", alpha=0.65)

    for theta in np.linspace(0, 2 * np.pi, 7)[:-1]:
        p1 = 0.5 * np.exp(1j * (k + 1) * theta)
        p2 = 0.5 * np.exp(1j * (1 - k) * theta)
        ax.plot([0, p1.real], [0, p1.imag], color=THEME["cool"][1],
                lw=1.15, alpha=1.0, zorder=3)
        ax.plot([p1.real, (p1 + p2).real], [p1.imag, (p1 + p2).imag],
                color=THEME["cool"][3], lw=1.15, alpha=1.0, zorder=3)
        ax.plot([(p1 + p2).real], [(p1 + p2).imag], "o", ms=3.0,
                color=THEME["fg"], zorder=4)

    z = np.asarray(rose(k)(t))
    ax.plot(z[:, 0], z[:, 1], color=THEME["accent"], lw=1.5)
    ax.set_aspect("equal")
    ax.set_xlim(-1.05, 1.05), ax.set_ylim(-1.05, 1.05)

fig.tight_layout()
fig.savefig(FIG / "01_rose_two_circles.png")
"""
)

M(
    r"""## 3 · 2000 个点 vs 2 个原子：$C_\varepsilon = 2$

反过来做一次闭合检验：把花**当成一堆采样点**喂给 `decompose`，看它能不能只认出两个原子。
如果能、且误差在浮点噪声量级，就说明"两个原子"不是我们手挑的参数化，而是这条曲线**在椭圆原子字典下的本来稀疏度**。

$$\text{samples}(t_m)=\cos(k t_m)e^{it_m},\quad t_m=\frac{2\pi m}{M}$$
"""
)

C(
    """M = 2000
tm = np.arange(M) * 2 * np.pi / M

print(f"{'k':>3} {'atoms':>6} {'recovered omega':>26} {'max err':>10}")
for k in (3, 4):
    zs = np.cos(k * tm) * np.exp(1j * tm)
    dec = decompose(zs)
    om = sorted(r.frequency for r in dec.rotors)
    err = decomposition_error(dec, zs)
    print(f"{k:>3} {len(dec):>6} {str(om):>26} {err:>10.1e}")

# 同样的花，用两种表示各存一次：点数 / 原子数
k = 4
zs = np.cos(k * tm) * np.exp(1j * tm)
print("\\n存储对比： 2000 点 =", zs.nbytes, "bytes;   2 原子 = 2*(4+4+8+8) ≈ 48 bytes")
"""
)

C(
    """k = 4
zs = np.cos(k * tm) * np.exp(1j * tm)
dec = decompose(zs)

fig = plt.figure(figsize=(11.6, 4.3), dpi=120)

ax1 = fig.add_subplot(1, 2, 1)
ax1.scatter(zs.real, zs.imag, s=2.0, color=THEME["muted"], alpha=0.75,
            label="2000 samples", edgecolors="none")
ax1.plot(zs.real, zs.imag, color=THEME["accent"], lw=1.3, label="2 atoms")
style_axes_2d(ax1, "samples vs two-atom reconstruction (overlap = exact)")
ax1.set_aspect("equal")
ax1.legend(facecolor=THEME["panel"], edgecolor=THEME["grid"],
           labelcolor=THEME["fg"], fontsize=8, loc="upper right")

ax2 = fig.add_subplot(1, 2, 2)
ns = np.arange(1, 4)
errs = [decomposition_error(decompose(zs, n_harmonics=n), zs) for n in ns]
plot_error(ns, errs, ax=ax2, title="C_eps: atoms -> max position error",
           label="max|gamma - samples|")

fig.tight_layout()
fig.savefig(FIG / "02_two_atoms_vs_samples.png")
"""
)

M(
    r"""## 4 · 整张表：看起来复杂的花，原子数都是个位数

| 曲线 | 表达式 | 原子 |
|---|---|---|
| 玫瑰线 | $\cos(k\theta)e^{i\theta}$ | 2 个圆 |
| 蜗线 / 心形线 | $(a+b\cos\theta)e^{i\theta}$ | 2 个圆 + offset |
| 万花尺 | $(R-r)e^{i\omega t}+d\,e^{-i\frac{R-r}{r}\omega t}$ | 2 个反向圆 |
| 利萨如 | $x=A\sin(at+\delta),\ y=B\sin(bt+\varepsilon)$ | 2 个线段 |
| 三叶结 | $(\sin t+2\sin 2t,\ \cos t-2\cos 2t,\ -\sin 3t)$ | 3 个原子 |

注意最后一行：同一结型用 `torus_knot(R,r,p=2,q=3)` 写要 **4** 个原子（$p,p\pm q,q$），
而三角参数化只要 **3** 个 —— 说明 $C_\varepsilon$ **不是拓扑不变量**，它依赖参数化。
"""
)

C(
    """rows = []
for name, comp in gallery().items():
    rows.append((name, len(comp), comp.dim, comp.param_dim,
                 comp.period(), comp.is_closed()))
print(f"{'name':12s} {'atoms':>6} {'dim':>4} {'d':>3} {'period':>9} closed")
for r in rows:
    print(f"{r[0]:12s} {r[1]:>6} {r[2]:>4} {r[3]:>3} {r[4]:>9.4f} {r[5]}")
"""
)

C(
    """fig = plt.figure(figsize=(13.2, 6.4), dpi=120)
for i, (name, comp) in enumerate(gallery().items(), start=1):
    if comp.dim == 3:
        ax = fig.add_subplot(2, 4, i, projection="3d")
    else:
        ax = fig.add_subplot(2, 4, i)
    tt = np.linspace(0, 2 * np.pi, 1200)
    p = np.asarray(comp(tt))
    if comp.dim == 3:
        ax.plot(p[:, 0], p[:, 1], p[:, 2], color=THEME["accent"], lw=1.0)
        ax.set_facecolor(THEME["bg"])
        for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
            axis.set_pane_color((0, 0, 0, 0))
            axis.line.set_color(THEME["grid"])
        ax.tick_params(colors=THEME["muted"], labelsize=6)
        ax.set_box_aspect(None)
        ax.set_title(f"{name}  ({len(comp)} atoms)", color=THEME["fg"], fontsize=9)
        ax.view_init(elev=32, azim=38)
    else:
        ax.plot(p[:, 0], p[:, 1], color=THEME["accent"], lw=1.0)
        style_axes_2d(ax, f"{name}  ({len(comp)} atoms)")
        ax.set_aspect("equal")
        ax.set_xticks([]), ax.set_yticks([])
fig.tight_layout()
fig.savefig(FIG / "03_gallery.png")
"""
)

M(
    r"""## 5 · 这张表的边界

1. **gallery 只覆盖"闭式可写成 2~3 个圆"的家族**。真正的任意形状（比如手绘的花瓣轮廓）
   仍然需要 `decompose` 给几十上百个原子 —— 那时 $C_\varepsilon$ 才是要关心的量。
2. **参数化改 → 原子数改**。三叶结 3 vs 4 就是活例；"原子数少"不等于"曲线简单"。
3. **两个圆只能画闭曲线**：两频率必定共度（都是整数），所以玫瑰线永远闭合。
   想要"不闭合的花"，得让频率变成无理比 —— 那就不再是花，而是稠密填满环面的概周期图案
   （`closure_dimension` 会说它是 2 维）。

### 下一步

- `principal_frame()`：把原子表示成 `(σ1, σ2/σ1, U, δ)`，于是"开花"= 椭圆率 `σ2/σ1` 从 0 连续变到 1；
- 用闭式法向做真正的 offset 曲线：`γ_w = γ + w(t)·N`，`N = Jγ'/|γ'|`，花瓣宽度随曲率变化；
- 把 gallery 接到 `CPR_matplotlib` 的花函数做同形态对照（同形状、两种实现、原子数对比）。
"""
)


# ======================================================================
def build():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ns = {"__name__": "__main__", "matplotlib": matplotlib, "plt": plt,
          "FIG_DIR": FIG_DIR, "__builtins__": __builtins__}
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
