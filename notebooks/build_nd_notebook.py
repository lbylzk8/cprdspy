"""生成 notebooks/nd_manifold_tour.ipynb（高维流形：内蕴量 / 切片 / 投影）。

用法：
    cd notebooks
    python build_nd_notebook.py

原理与 build_motion_notebook.py 相同：按顺序 exec 每个 cell，
抓 stdout 与所有 figure（存 PNG、内嵌 base64），拼成合法 ipynb v4 JSON。
不需要 nbconvert / nbformat / jupyter。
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

NB_PATH = pathlib.Path(__file__).resolve().parent / "nd_manifold_tour.ipynb"
FIG_DIR = pathlib.Path(__file__).resolve().parent / "figures_nd"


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


CELLS = []


def M(text):
    CELLS.append(("md", text, None))


def C(src, save=None):
    CELLS.append(("code", src, save))


# ======================================================================
M(
    r"""# CPR · 高维流形：内蕴量、切片与投影

**能不能生成 n 维流形？能不能把它画出来？**

前者：能，而且不用改内核 —— 原子的 $u,v\in\mathbb R^n$、$\omega\in\mathbb R^d$，$n$ 与 $d$ 彼此独立。
后者：只能画影子，且必须同时报告"丢了多少"。

先把三个维度分清：

| 记号 | 名称 | 含义 |
|---|---|---|
| $d$ | 参数维数 | $\omega$ 的维数，流形自身维数 |
| $n$ | 环境维数 | $u,v$ 的维数，点落在哪个空间 |
| $k$ | 可视化维数 | 屏幕能给几个轴（2 或 3） |

$$\gamma(t)=c+\sum_k u_k\cos(\omega_k\cdot t)+v_k\sin(\omega_k\cdot t),\qquad t\in\mathbb R^d,\ \gamma\in\mathbb R^n$$

本 notebook 的站点：

1. 内蕴量：$J$、$G=J^\top J$、$\sqrt{\det G}$
2. 内蕴维数 vs 线性维数
3. 切片 = 把固定相位折进 $(u,v)$
4. 投影三基（first / pca / random）
5. 投影的失真：图上相交 ≠ 真相交
6. 四维旋转动画
7. 颜色编码：把被丢掉的那一维画出来
8. $d=3$ 的参数立方体投到 3D

> 由 `build_nd_notebook.py` 生成，图与 GIF 在 `figures_nd/`。
"""
)

M("## 0 · 环境与四个示例流形")

C(
    """import sys, pathlib
ROOT = pathlib.Path.cwd().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import matplotlib.pyplot as plt

from cprdspy.motion import MotionRotor, MotionComposition
from cprdspy.motion.ndview import (
    jacobian, gram_matrix, volume_element, intrinsic_rank, ambient_volume,
    sample_manifold, stratified_params, slice_composition,
    project, projection_report, intrinsic_dimension,
    plot_nd_curve, plot_nd_manifold, plot_nd_cloud,
    plot_projection_panel, plot_intrinsic_spectrum, plot_slice_panels,
    animate_nd_rotation,
)
from cprdspy.motion.plot import THEME, style_axes_2d, style_axes_3d, preview

FIG = pathlib.Path("figures_nd")
FIG.mkdir(exist_ok=True)


def torus4(R=3.0, r=1.0):
    \"\"\"平环面 T² ⊂ R⁴：(R cos u, R sin u, r cos v, r sin v)，两个原子。\"\"\"
    e1 = MotionRotor(np.array([R, 0, 0, 0.]), np.array([0, R, 0, 0.]), (1., 0.))
    e2 = MotionRotor(np.array([0, 0, r, 0.]), np.array([0, 0, 0, r]), (0., 1.))
    return MotionComposition([e1, e2])


def torus5(R=3.0, r=1.0, h=1.0):
    \"\"\"R⁵ 里再叠一条第五轴振动：h sin v —— 面积元不再是常数。\"\"\"
    e1 = MotionRotor(np.array([R, 0, 0, 0, 0.]), np.array([0, R, 0, 0, 0.]), (1., 0.))
    e2 = MotionRotor(np.array([0, 0, r, 0, 0.]), np.array([0, 0, 0, r, 0.]), (0., 1.))
    e3 = MotionRotor(np.zeros(5), np.array([0, 0, 0, 0, h]), (0., 1.))
    return MotionComposition([e1, e2, e3])


def torus6():
    \"\"\"三个互相正交的圆：T³ ⊂ R⁶，参数维 d = 3（体）。\"\"\"
    rs = []
    for j in range(3):
        u, v, w = np.zeros(6), np.zeros(6), np.zeros(3)
        u[2 * j] = 1.0
        v[2 * j + 1] = 1.0
        w[j] = 1.0
        rs.append(MotionRotor(u, v, w))
    return MotionComposition(rs)


def helix6(k=(1, 2, 3)):
    \"\"\"R⁶ 里的一条曲线：每个频率占一个正交平面，d = 1。\"\"\"
    rs = []
    for j, w in enumerate(k):
        u, v = np.zeros(6), np.zeros(6)
        u[2 * j] = 1.0
        v[2 * j + 1] = 1.0 / w
        rs.append(MotionRotor(u, v, w))
    return MotionComposition(rs)


t4, t5, t6, h6 = torus4(), torus5(), torus6(), helix6()
print("dim / d :", [(c.dim, c.param_dim) for c in (t4, t5, t6, h6)])
"""
)

M(
    r"""## 1 · 内蕴量：与"画不画得出"无关

$$J(t)=\frac{\partial\gamma}{\partial t},\qquad G(t)=J^\top J,\qquad \mathrm dV=\sqrt{\det G}\,\mathrm dt_1\cdots\mathrm dt_d$$

$d=2$ 时 $\sqrt{\det G}=|\partial_u\gamma\times\partial_v\gamma|$，正是 `plot_surface` 上色用的面积元；$d=3$ 时就是体元。
这些量 $n=7$ 也照样算得精确 —— 计算不需要画面。
"""
)

C(
    """# 平环面：面积元应恒为 Rr，总面积应为 4π²Rr
rng = np.random.default_rng(0)
t = rng.uniform(0, 2 * np.pi, size=(256, 2))
dA = volume_element(t4, t)
print(f"√det G : mean={dA.mean():.10f}  std={dA.std():.2e}   理论 Rr = 3.0")
print(f"环境面积 ambient_volume = {ambient_volume(t4, 240, 240):.6f}   理论 4π²Rr = {4 * np.pi**2 * 3:.6f}")

# 五维版本：面积元随 v 振荡，解析式 3·√(1 + 4h²cos²2v)
v = np.linspace(0, 2 * np.pi, 400)
t5_line = np.stack([np.zeros_like(v), v], axis=-1)
dA5 = volume_element(t5, t5_line)
theo = 3.0 * np.sqrt(1.0 + 1.0**2 * np.cos(v) ** 2)   # R·√(r² + h²cos²v)
print(f"与解析式最大偏差 = {np.max(np.abs(dA5 - theo)):.2e}")

fig, ax = plt.subplots(figsize=(7.6, 3.3), dpi=120)
ax.plot(v, dA5, color=THEME["accent"], lw=2.2, label="闭式 √det G")
ax.plot(v, theo, "--", color=THEME["cool"][1], lw=1.2, label="解析式")
ax.set_xlabel("v", color=THEME["muted"])
ax.set_ylabel("√det G", color=THEME["muted"])
style_axes_2d(ax, "五维环面：面积元随 v 振荡（平环面则是常数）")
ax.set_aspect("auto")
ax.legend(facecolor=THEME["panel"], edgecolor=THEME["grid"], labelcolor=THEME["fg"], fontsize=9)
"""
)

M(
    r"""## 2 · 内蕴维数 vs 线性维数

两个量很容易混：

- $\operatorname{rank}J$：**逐点**看切空间张开的维数 —— 这才是内蕴维数，平环面恒为 2；
- PCA 谱给的"线性维数"：把点云当欧氏点集做线性降维。平环面嵌进 R⁴ 后
  $\cos u,\sin u,\cos v,\sin v$ 四个函数线性无关，于是给出 3～4。

后者不是错，只是回答了另一个问题：**用几个线性方向能近似这批点**。
"""
)

C(
    """flat, pos, _ = sample_manifold(t4, 40, 40)
print("rank(J) 平环面 =", sorted(set(intrinsic_rank(t4, flat).tolist())))
print("线性维数(PCA 95%) =", intrinsic_dimension(pos))
fig, axes = plot_intrinsic_spectrum(t4)
fig.savefig(FIG / "01_intrinsic_dim.png")
"""
)

M(
    r"""## 3 · 切片 = 把固定相位折进 $(u,v)$

固定 $t_j=a_j$，则 $\theta=\theta'+\varphi$，$\varphi=\sum_{j\in F}\omega_ja_j$，于是

$$u\cos(\theta'+\varphi)+v\sin(\theta'+\varphi)
=(u\cos\varphi+v\sin\varphi)\cos\theta'+(v\cos\varphi-u\sin\varphi)\sin\theta'$$

$$\boxed{u'=u\cos\varphi+v\sin\varphi,\quad v'=v\cos\varphi-u\sin\varphi,\quad \omega'=\omega|_{F^c}}$$

几何意义：$(u,v)$ 在自身平面里被旋转 $\varphi$，振幅与半轴不变。
**切片仍是同一类对象**，可以继续求值、求导、求面积元 —— 这就是 `slice_composition` 的合法性来源。
每钉死 $k$ 个参数，维数就降 $k$：$d=3\to d=2\to d=1$。
"""
)

C(
    """sub = slice_composition(t5, {1: 1.1})          # 把 v 钉死在 1.1
u = np.linspace(0, 2 * np.pi, 257)
direct = np.asarray(t5(np.stack([u, np.full_like(u, 1.1)], axis=-1)))
print("切片 vs 直接求值，最大偏差 =", np.abs(np.asarray(sub(u)) - direct).max())
print("切片后：原子数", len(sub), "参数维数", sub.param_dim, "环境维数", sub.dim)
print("切片后的面积元仍是闭式：", volume_element(sub, 0.3).round(6), "（d=1 时退化为速度）")

fig, axes = plot_slice_panels(t6, [{0: 0.0}, {0: 0.0, 1: 0.0}],
                              title="同一个 T3 嵌入 R6：钉死 1 个参数 → 曲面；再钉死 1 个 → 曲线")
fig.savefig(FIG / "02_slices.png")
"""
)

M(
    r"""## 4 · 投影：三种基

$$\hat x=P(x-\bar x),\qquad P\in\mathbb R^{k\times n},\quad PP^\top=I_k$$

| 方法 | 定义 | 性质 |
|---|---|---|
| `first` | 取前 $k$ 个环境坐标 | 最省事，完全被坐标顺序决定 |
| `random` | 随机正交基 | 近似保距（Johnson–Lindenstrauss） |
| `pca` | 中心化后取前 $k$ 个主成分 | Eckart–Young：秩 $k$ 投影中 $\|X-\hat X\|_F$ 最小 |

**同一对象、三种投影，形状完全不同** —— 投影是选择，不是客观事实。
"""
)

C(
    """t = np.linspace(0, 2 * np.pi, 1600)
pos = np.asarray(h6(t))
fig, axes = plot_projection_panel(h6, 1600, title="6D 曲线 → 3D：三种投影基")
fig.savefig(FIG / "03_projection_panel.png")

print(f"{'method':8s} {'能量':>8s} {'ratio_min':>10s} {'median':>8s} {'ratio_max':>10s} {'线性维数':>9s}")
for m in ("first", "pca", "random"):
    rep = projection_report(pos, method=m, seed=7)
    print(f"{m:8s} {rep['energy']:8.1%} {rep['ratio_min']:10.3f} "
          f"{rep['ratio_median']:8.3f} {rep['ratio_max']:10.3f} {rep['intrinsic_dim_95']:9d}")
"""
)

M(
    r"""## 5 · 投影失真：图上相交 ≠ 真相交

$$\rho_{ij}=\frac{\|\hat x_i-\hat x_j\|}{\|x_i-x_j\|}\in[0,1]$$

$\rho\to 0$ 表示那两个点在投影里被压到一起。若直方图有大量接近 0 的比值，
说明这张图"看起来很挤"，它给出的视觉相交不可信。

这也是为什么高维可视化必须附带数值报告，而不是只看图。
"""
)

C(
    """grid, pos5, _ = sample_manifold(t5, 60, 60)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), dpi=120)
for ax, m in zip(axes, ("pca", "random")):
    rep = projection_report(pos5, method=m, seed=11, pairs=1500)
    ax.hist(rep["ratios"], bins=40, color=THEME["cool"][1], alpha=0.9)
    ax.axvline(1.0, color=THEME["accent"], lw=1.2, ls="--")
    style_axes_2d(ax, f"{m}：ρ 分布（能量 {rep['energy']:.0%}）")
    ax.set_aspect("auto")
    ax.set_xlabel("ρ = ‖PΔx‖ / ‖Δx‖", color=THEME["muted"])
axes[0].set_ylabel("对数量", color=THEME["muted"])
fig.tight_layout()
fig.savefig(FIG / "04_distortion.png")
"""
)

M(
    r"""## 6 · 四维旋转：4D 刚体旋转固定住一个 2-平面

在 $(x_1,x_4)$ 平面里旋转，再正交投影到 $(x_1,x_2,x_3)$：

$$x_1'=x_1\cos\theta-x_4\sin\theta,\qquad x_4'=x_1\sin\theta+x_4\cos\theta$$

投影出来的影子会不断变形。**影子的每一帧都是真的，但影子不是 4D 物体**。
颜色固定在原来的 $x_4$ 上，所以即使肉眼看到的是 3D，颜色仍然扛着第四维。
"""
)

C(
    """grid, pos4, _ = sample_manifold(t4, 44, 44)
gif = animate_nd_rotation(pos4, plane=(0, 3), frames=44, fps=15,
                          path=str(FIG / "nd_rotate.gif"), color_axis=3, dpi=82,
                          focus="T² ⊂ R⁴ 在 (x1, x4) 平面里旋转 → 3D 影子")
print("saved:", gif, f"{pathlib.Path(gif).stat().st_size / 1e6:.2f} MB")
preview(gif)
"""
)

M(
    r"""## 7 · 颜色编码：把被丢掉的那一维画出来

3D 坐标 + 1 个标量通道 = 4 个自由度。以五维环面为例，投影后颜色编码 $x_5$：

$$x_5=h\sin v$$

看到的形状是 3D 影子，颜色却在说"这一片在第五维上更高/更低"。
"""
)

C(
    """fig, ax = plot_nd_cloud(t5, n=2500, method="pca", color_by="coord:4",
                        title="d=2, n=5 → 3D：颜色编码 x5 = sin v（第四维被画成颜色）")
fig.savefig(FIG / "05_color_x5.png")

# 投影能量的对照：n 越大，被压掉的越多
for comp, name in ((t4, "T²⊂R⁴"), (t5, "T⁵⊂R⁵"), (t6, "T³⊂R⁶")):
    pp = np.asarray(comp(stratified_params(comp, 4000)))
    print(f"{name:8s} n={comp.dim}  d={comp.param_dim}  能量保持 = {project(pp, 'pca')['energy']:.1%}")
"""
)

M(
    r"""## 8 · $d=3$：参数立方体投到 3D

同一个 API，$d$ 从 1 到 3 都成立 —— 只是"影子"越来越拥挤。
T³ ⊂ R⁶ 的 PCA 投影只能留下约一半能量，说明**投影本身就是一次大规模信息丢弃**。
"""
)

C(
    """fig, ax = plot_nd_cloud(t6, n=4913, method="pca", color_by="coord:5",
                        title="d=3, n=6 → 3D：参数立方体的影子，颜色 = x6（第六维）")
fig.savefig(FIG / "06_torus6.png")

params = stratified_params(t6, 4096)
print("rank(J) T³ =", sorted(set(intrinsic_rank(t6, params).tolist())))
print("线性维数 =", intrinsic_dimension(np.asarray(t6(params))))
"""
)

M(
    r"""## 9 · 高维反编译：把网格采样还原成多频原子

每个参数轴各做一次 FFT，再按 $k$ 与 $-k$ 配对：

$$C[k]=\frac{1}{\prod_j M_j}\sum_m\gamma(t_m)e^{-ik\cdot t_m},\qquad
u=2\operatorname{Re}C[k],\quad v=-2\operatorname{Im}C[k],\quad \omega=k$$

**一次配对 = 一个多频原子**。自共轭索引（每轴 $k_j\in\{0,M_j/2\}$）只算一次、不乘 2 ——
漏了它 Nyquist 项振幅会翻倍。
"""
)

C(
    """from cprdspy.motion import (
    sample_manifold_grid, decompose_manifold,
    decomposition_error_manifold, complexity_manifold,
)

comp_src = MotionComposition([
    MotionRotor(np.array([2., 0, 0, 0]), np.array([0, 2., 0, 0]), (1., 0.)),
    MotionRotor(np.array([0, 0, 1., 0]), np.array([0, 0, 0, 1.]), (1., 1.)),
    MotionRotor(np.array([0, 0, .5, 0]), np.array([0, 0, 0, .5]), (0., 2.)),
    MotionRotor(np.array([0, 0, 0, .3]), np.array([.3, 0, 0, 0]), (2., 1.)),
])                                              # 4 个频率互不相同的多频原子
X = sample_manifold_grid(comp_src, (16, 16))
dec = decompose_manifold(X)

print("采样形状 :", X.shape)
print("原原子数 :", len(comp_src), "→ 反编译得到", len(dec), "个")
print("往返误差 :", f"{decomposition_error_manifold(dec, X):.3e}  （浮点噪声量级说明精确）")
for r, amp in zip(dec.rotors, dec.amplitudes()):
    print(f"  ω={tuple(int(v) for v in r.w)}   σ1={amp:.4f}")
print("C_ε(tol=1e-8) =", complexity_manifold(X, 1e-8))
"""
)

C(
    """from cprdspy.motion.plot import plot_error

# 左：原流形 vs 重建，共用一套投影基，重叠即精确
ts = stratified_params(comp_src, 1600)
A = np.asarray(comp_src(ts))
B = np.asarray(dec(ts))
pr = project(np.vstack([A, B]), method="pca")
ga, gb = pr["coords"][: len(A)], pr["coords"][len(A):]

fig = plt.figure(figsize=(11.4, 4.6), dpi=120)
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
ax1.scatter(ga[:, 0], ga[:, 1], ga[:, 2], s=5, color=THEME["accent"], alpha=0.75,
            label="原流形", depthshade=False, edgecolors="none")
ax1.scatter(gb[:, 0], gb[:, 1], gb[:, 2], s=2.2, color=THEME["cool"][1], alpha=0.9,
            label="重建", depthshade=False, edgecolors="none")
ax1.legend(facecolor=THEME["panel"], edgecolor=THEME["grid"], labelcolor=THEME["fg"], fontsize=8)
style_axes_3d(ax1, "原流形 vs 反编译重建（重合 = 精确）")
ax1.set_xticks([]), ax1.set_yticks([]), ax1.set_zticks([])
ax1.set_proj_type("ortho")
ax1.view_init(elev=26, azim=-54)

# 右：C_ε 曲线（原子数递增）
ns = np.arange(1, len(dec) + 1)
errs = [decomposition_error_manifold(decompose_manifold(X, n_atoms=n), X) for n in ns]
ax2 = fig.add_subplot(1, 2, 2)
plot_error(ns, errs, ax=ax2, title="C_ε：原子数 → 位置误差", label="max|γ−samples|")
fig.tight_layout()
fig.savefig(FIG / "07_roundtrip.png")
"""
)

M(
    r"""## 10 · 边界与速查

### 必读的三条边界

1. **投影必失真**：$n>3$ 时任何 $P:\mathbb R^n\to\mathbb R^3$ 都不可逆，图上交点可能只是遮挡；
2. **颜色不是维度**：一个标量通道承载 1 维，且非线性映射不可逆；
3. **PCA 维数 ≠ 内蕴维数**：平环面是 2 维流形，PCA 会说 3～4 —— 用 $\operatorname{rank}J$ 才准。

### API

| 需要 | 调用 |
|---|---|
| 逐点度量 | `jacobian` / `gram_matrix` / `volume_element` |
| 内蕴维数 | `intrinsic_rank(comp, t)` |
| 总面积 | `ambient_volume(comp, nu, nv)`（d=2） |
| 切片 | `slice_composition(comp, {1: 0.7})` |
| 投影 | `project(points, "pca"|"first"|"random")` |
| 诚实报告 | `projection_report(points)` → 能量 + ρ 分布 |
| 画 | `plot_nd_curve / plot_nd_manifold / plot_nd_cloud` |
| 诊断 | `plot_intrinsic_spectrum` / `plot_slice_panels` |
| 动画 | `animate_nd_rotation(points, plane=(0,3))` |

### 下一步

- 把 `decompose` 扩成"按参数网格分块反编译"，才能对高维流形做 $C_\varepsilon$ 实验；
- 投影加交互（plotly），可拖拽切换平面与颜色通道；
- 加入主曲率与第二基本形式：$d=2$ 嵌入高维时的形状算子。
"""
)


# ======================================================================
def build():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ns = {"__name__": "__main__", "matplotlib": matplotlib, "plt": plt,
          "__builtins__": __builtins__}
    cells = []
    count = 0

    for i, (kind, payload, save) in enumerate(CELLS):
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

        figs = []
        for num in sorted(plt.get_fignums()):
            fig = plt.figure(num)
            data = io.BytesIO()
            fig.savefig(data, format="png", facecolor=fig.get_facecolor())
            figs.append(data.getvalue())
            plt.close(fig)

        for png in figs:
            outputs.append({
                "output_type": "display_data",
                "data": {"image/png": base64.b64encode(png).decode("ascii"),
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
