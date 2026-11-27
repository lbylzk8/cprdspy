# cprdspy.motion —— 运动内核 V0.3（从 0 重建）

与旧 `cprdspy.rotor` 并存：两者通过 `bridge.py` **精确互转**（一个圆 ↔ 一个原子，
一个椭圆 ↔ 两个反向圆），闭合判据也统一到本模块。旧模块保留作对照与回归基准。

## 一、一句话

**原子不是"圆"，而是常系数线性 ODE 的解。**

```
R''(t) = -ω² R(t)   ⟹   R(t) = u cos(ωt) + v sin(ωt)
```

- `u = R(0)`：初始位置
- `v = Ṙ(0)/ω`：初始速度 / 角频率
- 圆 ⟺ `|u| = |v|` 且 `u ⟂ v`（退化特例）
- 线段 ⟺ `u ∥ v`（一维振动）
- 椭圆 ⟺ 其余（一般情形）

相位不进原子：`(u, v)` 已含全部自由度，`t = 0` 构型就是 `(u, 0)`。
这也是为什么旧 `Rotor2D(r, ω, φ)` 的三元组是冗余的。

**频率是向量**：`ω ∈ R^d`，`θ = ω·t`
- `d = 1` → 曲线
- `d = 2` → 参数曲面（环面 = 4 个多频原子）
- `d = 3` → 体映射

## 二、目录

```
motion/
  rotor.py        MotionRotor        原子：闭式求值、速度、加速度、曲率、半轴、面积
  composition.py  MotionComposition  叠加：γ = offset + ΣR，闭式曲率，周期/周期格
  analysis.py     snap / closure / period_lattice / rational_rank / closure_dimension
  decompose.py    decompose / complexity / decomposition_error
  construct.py    circle / ellipse / from_complex / torus / torus_knot
                 rose / lima_con / epitrochoid / lissajous / trefoil / gallery
  curve.py        Curve / Arc（V0.2 类型系统的最小落地）
  bridge.py       to_motion / to_rotor（与旧 rotor 模块精确互转）
  ndview.py       高维：Jacobian / Gram / 切片 / 投影报告 / nD 绘图
  plot.py         2D/3D 静态绘图        animate.py  GIF 动画
```

## 三、用法

```python
import numpy as np
from cprdspy.motion import MotionRotor, circle, ellipse, torus, decompose

# 原子：等价于旧 Rotor2D(3, 1, 0.4) 的圆
c = circle(3.0, 1.0, 0.4)
c(0.0)                      # array([2.76, 1.17])
c.velocity(0.0)             # 解析切向
c.curvature(0.0)            # 1/3（精确，无 gradient 噪声）

# 椭圆：一般情形；半轴闭式
e = ellipse(2.0, 0.5)
e.semi_axes()               # (2.0, 0.5)
e.area()                    # π·a·b

# 曲面：t 的最后一维 = d
surf = torus(R=3, r=1, p=5, q=7)
surf.period_lattice()       # (2π/5, 2π/7)
surf(np.array([[0.0, 0.0], [0.5, 0.5]]))

# 反编译：一个谐波 = 一个椭圆原子
M = 128
t = np.arange(M) * 2 * np.pi / M
z = e(t)
samples = z[:, 0] + 1j * z[:, 1]
comp = decompose(samples)   # 1 个椭圆原子（不是 2 个圆）

# 切段
arc = c.trim(0.0, np.pi / 2)
arc(0.5), arc.length()

# 花 = 两个圆：整张经典曲线的表
from cprdspy.motion import rose, gallery
rose(4)                     # cos(4θ)e^{iθ} = ½e^{5iθ} + ½e^{−3iθ}，2 个原子，周期 2π
gallery()["cardioid"]       # 心形线：2 个原子 + offset
for name, comp in gallery().items():
    print(name, len(comp), comp.period())
```

## 四、关键判据

**闭合 / 周期**（`analysis.closure_period`）

闭合 ⟺ 所有频率比互为有理数。实现是两段式：
1. 先把 `ω_k / max ω` snap 到有理数（相对容差 + 分母上限）；
2. 失败则分别 snap 频率本身再相除（处理 `7000.0000001` 这类比值分母超上限的整数）；
3. 之后全部用精确 `Fraction` 计算，`T = 2π / gcd(ω)`。

这取代了旧实现里 `limit_denominator(1000)` + `lcm < 10000` 的经验阈值：
旧实现对 `1` 与 `7000.0000001` 判为"不闭合"，对 `997` 与 `991` 判为"闭合"，
都是绝对容差造成的误判。

**周期格**（`period_lattice`）

`Λ = {T ∈ R^d : ω_k·T ∈ 2πZ, ∀k}`。d = 1 时退化为一个数。
当前实现给出可分离的矩形格候选并逐项验证；非矩形格（需 Smith 标准形）尚未实现，
验证失败时返回 `None` 而不是给错答案。

**Q-rank**（`rational_rank`）与**闭包维数**（`closure_dimension`）

`rational_rank` 与 `closure_period` **共用同一套判据**：把频率按 `max|ω|` 归一化后 snap 成有理数
（所以 π 与 2π → 1/2 与 1 → 秩 1，闭合；旧版逐项 snap 会误返回 `None`）。
`closure_dimension` 把它升级成维数：

```
dim = rank_Q(V)                 可共度 —— 一条闭曲线(d=1) / 二维环面(d=2)
dim = K（原子个数）              不可共度 —— 在 T^K 稠密（概周期）
```

注意：这是**参数环面**的闭包维数，不是像集的拓扑维数；名字要和 `rank` 分开，别混用。

## 五、几何闭式

对 `R(t) = u cos θ + v sin θ`：

```
半轴      a, b = √λ±(MᵀM)，M = [u v]
面积      π|u∧v| = πab
速度      ω(−u sin θ + v cos θ)
加速度    −ω²(u cos θ + v sin θ)
曲率      |v × a| / |v|³ = |u∧v| / |u cos θ − v sin θ|³   （ω 抵消）
```

组合的曲率用 `√(|v|²|a|² − (v·a)²) / |v|³`，全闭式，不用 `np.gradient`。

## 六、反编译公式

```
2D（复采样 z = x + iy）
  c_k = FFT(z)/M
  u_k = c_k + c_(−k),   v_k = i(c_k − c_(−k)),   k = 1..K

3D/nD（每个坐标一路实 FFT）
  a_k = 2Re c_k,   b_k = −2Im c_k
  u_k = (a_k^x, a_k^y, a_k^z),   v_k = (b_k^x, b_k^y, b_k^z)
```

- Nyquist 项（`k = K`、`M` 偶数）自共轭，系数只算一次，不能乘 2；
- 排序键用几何振幅 σ₁（半长轴），不是 `max|c_k|`；
- 振幅在浮点噪声量级的空原子直接丢弃。

## 七、测试

```
python -m unittest tests.test_motion -v        # 35 项
python -m unittest tests.test_ndview -v        # 21 项（高维层 + 高维反编译）
python -m unittest tests.test_bridge -v        # 35 项（互转 + 判据统一 + gallery）
```

覆盖：圆 ↔ 旧 `Rotor2D` 等价、椭圆 = 两个反向圆、线段退化、闭式导数/曲率对拍、
环面 = 4 原子（1e-12）、曲面面积 4π²Rr、纽结 = 曲面对角切片、FFT 往返（2D/3D）、
相对容差闭合判据、周期格、Q-rank / 闭包维数、Curve/Arc 切段、
rotor ↔ motion 双向往返（2D/3D，1e-12）、π/2π 闭合委托、增量截断对拍。

## 八、可视化与动画（`plot.py` / `animate.py`）

刻意不放进 `__init__` 的默认导出：`import cprdspy.motion` 不引入 matplotlib，画图时再显式导入。

```python
from cprdspy.motion import circle, ellipse, torus, torus_knot
from cprdspy.motion.plot import (plot_curve, plot_epicycles, plot_atoms,
                                 plot_spectrum, plot_surface, plot_knot_3d,
                                 plot_error, preview)
from cprdspy.motion.animate import (animate_chain, animate_curve,
                                    animate_decompose, animate_surface)

comp = circle(2.2, 1.0) + circle(0.85, 7.0, 0.40) + circle(0.32, 13.0, 1.70)

fig, ax = plot_curve(comp, n=2000, color_by="curvature")   # speed / curvature / None
animate_chain(comp, frames=120, fps=25, path="chain.gif")  # 本轮链套娃
plot_surface(torus(3, 1, 5, 7), show_diagonal=True)        # 三维平面转子
animate_surface(torus(3, 1, 5, 7), path="torus.gif")       # 旋转环面 + (5,7) 纽结
```

| 函数 | 作用 |
| --- | --- |
| `plot_curve` | 2D 曲线，按 `\|γ′\|` 或 `κ` 逐段着色（`LineCollection`，不用 `plt.plot` 的虚线断点） |
| `plot_epicycles` | 本轮链特写：多级椭圆 + 笔尖 |
| `plot_atoms` | 原子表：半轴 σ₁/σ₂、面积、圆形/线段判定 |
| `plot_spectrum` | 左：复平面 C/D 圆；右：σ₁ 按 ω 的谱线 |
| `plot_surface` | `d = 2` 平面转子铺成的曲面，按面积元 `\|∂u × ∂v\|` 着色；`show_diagonal` 另开一栏画对角纽结 |
| `plot_knot_3d` | 单条 3D 纽结，逐段按速度着色 |
| `plot_error` | 反编译误差随原子数的收敛曲线 |
| `preview` | 从 GIF 抽一帧做静态预览 |

实现注记：

- 3D 用 `proj_type="ortho"` + `Line3DCollection` 逐段绘制，避免单条折线在自交处出现"飞线"弦；
- 曲面为 `plot_surface` 单张四边形网格，深度按面元排序——贴近相机处的内缘会有一小段被遮蔽，属 matplotlib 的固有极限，换成 plotly / VTK 才能根治；
- 动画全部 `PillowWriter` 存 GIF（不依赖 ffmpeg），配色沿用 `THEME`（深色观星台）。

配套教程：`notebooks/motion_kernel_tour.ipynb`（29 个 cell，含 LaTeX 推导、图、GIF 与 API 速查），
生成脚本 `notebooks/build_motion_notebook.py` 可一键重建（`python notebooks/build_motion_notebook.py`）。

## 九、高维（nD）流形：`ndview.py`

三层维度互不相干：`d`（参数维，ω 的维数）、`n`（环境维，u/v 的维数）、`k`（可视化维，屏幕 2~3）。

```python
from cprdspy.motion.ndview import (
    jacobian, gram_matrix, volume_element, intrinsic_rank, ambient_volume,
    stratified_params, sample_manifold, slice_composition,
    project, projection_report, intrinsic_dimension,
    plot_nd_curve, plot_nd_manifold, plot_nd_cloud,
    plot_projection_panel, plot_intrinsic_spectrum, plot_slice_panels,
    animate_nd_rotation,
)

J   = jacobian(comp, t)            # (B, n, d)，闭式
G   = gram_matrix(comp, t)         # (B, d, d) = JᵀJ
dA  = volume_element(comp, t)      # (B,) = √det G

sub = slice_composition(torus5, {1: 0.7})          # 固定 v，仍在同一类型里
pr  = project(points, method="pca")                # coords / basis / energy
rep = projection_report(points, "pca")             # 能量 + 距离失真 ρ 分布

X   = sample_manifold_grid(torus5, (16, 16))       # (*shape, n) 网格采样
dec = decompose_manifold(X)                        # d 维 FFT → 多频原子，ω = k
print(decomposition_error_manifold(dec, X))        # 往返误差（≈1e-16 说明精确）
print(complexity_manifold(X, 1e-8))                # 高维 C_ε
```

要点：

- **生成不受限**：`MotionRotor(u, v, ω)` 的 `u,v ∈ R^n`、`ω ∈ R^d` 彼此独立，n = 7 也好算；
- **内蕴量不受投影影响**：`√det G` 是流形自己的度量，画不画得出都精确；
- **切片是解析的**：固定参数 ⟺ `(u, v)` 在自身平面内旋转 φ，所以切片结果仍是 `MotionComposition`；
- **投影必失真**：任何 `R^n → R^3` 都不可逆，`projection_report` 给出能量保持率与距离压缩比，图表不能只看形状；
- **`intrinsic_rank(J)` 才是内蕴维数**，PCA 谱给的是"线性维数"（平环面会被抬到 3~4）。

配套：`docs/CPR_Math/nD_manifold_and_projection.md`（推导）、`notebooks/nd_manifold_tour.ipynb`（23 cell 教程）。

## 十、与旧 `cprdspy.rotor` 的桥（`bridge.py`）

两个原子空间是**精确互转**的，不是"两套实现"：

```
rotor → motion   一个圆换一个原子： u = r(cosφ, sinφ),  v = r(−sinφ, cosφ)
motion → rotor   一个椭圆换两个反向圆： C = (u_c − i v_c)/2 (+ω)，D = (u_c + i v_c)/2 (−ω)
```

```python
from cprdspy.motion import to_motion, to_rotor, circle

mc = to_motion(old_rotor_composition)     # → MotionComposition（获得闭式曲率/半轴）
rc = to_rotor(mc)                         # → RotorComposition（n≤3, d=1）
```

`RotorComposition.is_closed() / period()` 现已**委托** `motion.analysis`，
全库只剩一个闭合真相源（顺带修掉 π 与 2π 周期算错的那个缺陷）。

推导见 `docs/CPR_Math/rotor_motion_bridge.md`。

## 十一、还没做的（刻意留白）

- 非矩形周期格（Smith 标准形）；
- `decompose_manifold` 只吃**矩形网格**采样；散点/非均匀采样需要先做参数化拟合；
- 非整数频率的稀疏拟合（variable projection / ESPRIT）——那是 `C_ε` 的研究路线；
- gauge 层（chirp、复频率螺线、超椭圆）——等 `C_ε` 能算之后再决定要不要进原子层。
