# 高维流形、切片与投影

> 配套代码：`cprdspy/motion/ndview.py`；配套教程：`notebooks/nd_manifold_tour.ipynb`
> 前置阅读：`docs/CPR_Math/motion_math_notes.md`（原子 = 常系数线性 ODE 的解）

本文回答一个具体问题：**CPR 的转子体系能不能生成 n 维流形，又能不能把它画出来？**

答案分两半：
- **生成：可以，而且不用改内核**。`MotionRotor` 的 `u, v` 是 R^n 的向量，`ω` 是 R^d 的向量，n 与 d 彼此独立；
- **画出来：只能画"影子"**。R^n (n > 3) 没有任何忠实的人类可视图，只有投影、切片与标量编码，且必须同时报告丢了多少信息。

---

## 1 · 三层维度必须分开

| 记号 | 名称 | 含义 | 例子 |
|---|---|---|---|
| d | 参数维数 | `ω` 的维数，流形自身的维数 | d=1 曲线，d=2 曲面，d=3 体 |
| n | 环境维数 | `u, v` 的维数，点落在哪个空间 | n=3 立体，n=6 高维嵌入 |
| k | 可视化维数 | 屏幕能给几个坐标轴 | k=2 平面图，k=3 透视（含阴影/遮挡） |

三者独立。常见混淆是把"四维时空"当成限制：物理上的 4D 时空（3+1）只是 n=4 的一个特例，和 d 无关。CPR 这里的 n 可以是 7、11，算得照样精确，只是看不见。

生成的 5D 曲面最小例子（三个原子）：

```python
import numpy as np
from cprdspy.motion import MotionComposition, MotionRotor

torus5 = MotionComposition([
    MotionRotor(np.array([3,0,0,0,0.]), np.array([0,3,0,0,0.]), (1., 0.)),  # x1,x2 上的圆
    MotionRotor(np.array([0,0,1,0,0.]), np.array([0,0,0,1,0.]), (0., 1.)),  # x3,x4 上的圆
    MotionRotor(np.zeros(5),            np.array([0,0,0,0,1.]), (0., 1.)),  # x5 上的振动
])
```

它的面积元不是常数：$\sqrt{\det G}=R\sqrt{r^2+h^2\cos^2 v}$（$\partial_u\perp\partial_v$，$G$ 对角）。

---

## 2 · 内蕴量：与"画不画得出"无关

映射
$$
\gamma:\mathbb R^d\to\mathbb R^n,\qquad \gamma(t)=c+\sum_k u_k\cos(\omega_k\cdot t)+v_k\sin(\omega_k\cdot t)
$$

**Jacobian**（全部闭式，逐项求导）：

$$
J(t)=\frac{\partial\gamma}{\partial t}\in\mathbb R^{n\times d},\qquad
J_{ij}=\sum_k \omega_{k,j}\big(-u_{k,i}\sin\theta_k+v_{k,i}\cos\theta_k\big)
$$

**第一基本形式**（度量张量）：

$$
G(t)=J^\top J\in\mathbb R^{d\times d}
$$

**体积元**：

$$
\mathrm dV=\sqrt{\det G(t)}\;\mathrm dt_1\cdots \mathrm dt_d
$$

d=2 时它退化成熟悉的面积元 $\sqrt{\det G}=|\partial_u\gamma\times\partial_v\gamma|$，与 `plot_surface` 上色用的量完全一致；d=3 时就是体元。

对平环面 $\gamma(u,v)=(R\cos u,R\sin u,r\cos v,r\sin v)$：

$$
J=\begin{pmatrix}-R\sin u&0\\R\cos u&0\\0&-r\sin v\\0&r\cos v\end{pmatrix},\quad
G=\begin{pmatrix}R^2&0\\0&r^2\end{pmatrix},\quad
\sqrt{\det G}=Rr
$$

常数 —— 所以总"面积"是 $4\pi^2Rr$，这也是 `tests/test_ndview.py` 里的解析对拍。

**退化判据**：$\operatorname{rank}J<d$ 时 $\det G=0$、体积元归零。它精确刻画"参数方向冗余"：
两个原子若同频且同向，它们的贡献落在同一条直线上，d 说 2 维、实际只有 1 维。这条判据比看 PCA 谱可靠得多（见第 5 节）。

---

## 3 · 切片 = 把固定相位折进 (u, v)

固定一部分参数 $t_j=a_j$（$j\in F$），剩下的记 $t'$。因为

$$
\theta=\omega\cdot t=\underbrace{\sum_{j\notin F}\omega_jt_j}_{\theta'}+\underbrace{\sum_{j\in F}\omega_ja_j}_{\varphi}
$$

而

$$
u\cos(\theta'+\varphi)+v\sin(\theta'+\varphi)
=(u\cos\varphi+v\sin\varphi)\cos\theta'+(v\cos\varphi-u\sin\varphi)\sin\theta'
$$

所以**切片完全是解析操作**：

$$
\boxed{u'=u\cos\varphi+v\sin\varphi,\qquad v'=v\cos\varphi-u\sin\varphi,\qquad \omega'=\omega|_{F^c}}
$$

几何意义：$u,v$ 在它们自己张成的平面里被旋转了 $\varphi$；振幅、半轴都不变。于是"高维流形的一个切片"仍是一个（维数更低的）**同类对象**，可以继续求值、求导、求体积元 —— 这条封闭性是 `slice_composition` 的实现依据，也是类型系统里"切片后还是 mot"的原因。

若某个原子只依赖被固定的参数（$\omega'=0$），它折叠后是常向量 $u'$，直接并进 offset。全部原子都这样，切片就退化成单点。

---

## 4 · 投影：正交投影、PCA、随机基

把 $x\in\mathbb R^n$ 压到 $\mathbb R^k$（k=2 或 3），只需一个 $k\times n$ 的行正交矩阵 $P$（$PP^\top=I_k$）：

$$
\hat x=P(x-\bar x),\qquad x-\bar x=\hat xP+\underbrace{r}_{\text{被丢掉}}
$$

**三种基**

| 方法 | 定义 | 性质 | 陷阱 |
|---|---|---|---|
| first | $P=[e_1;\dots;e_k]$ | 最省事 | 完全被坐标轴顺序决定，换个坐标顺序就换个形状 |
| random | 随机正交 | Johnson–Lindenstrauss：$N$ 个点、误差 $\varepsilon$ 时 $k=O(\varepsilon^{-2}\log N)$ 足够保距 | 每次不一样，不可复现地"好看" |
| pca | 中心化后取前 k 个主成分 | Eckart–Young：在所有秩 k 投影里 $\|X-\hat X\|_F$ 最小 | 只对**线性**结构最优 |

**诚实指标**

- 能量保持率 $E=\dfrac{\|P(x-\bar x)\|^2}{\|x-\bar x\|^2}$：本例 T⁵⊂R⁶ 只保留 50%；
- 距离压缩比 $\rho_{ij}=\dfrac{\|\hat x_i-\hat x_j\|}{\|x_i-x_j\|}\in[0,1]$：$\rho\to0$ 表示两点在图上重合。**图上相交 ≠ 高维相交**，这是投影最常骗人的地方；
- 若 $E$ 接近 1 且 $\rho$ 的下分位数不低，投影才是"可读"的。

---

## 5 · 内蕴维数 vs 线性维数

两个概念经常混：

- **rank(J)**：逐点看切空间张开的维数，这才是内蕴维数。平环面 d=2 恒为 2；
- **PCA 谱**：把点云当欧氏点集做线性降维。平环面嵌进 R⁴ 后 $\cos u,\sin u,\cos v,\sin v$ 四个函数线性无关，PCA 会给出 3～4。它不是错，只是回答了另一个问题："用几个线性方向能近似这批点"。

所以代码里 `intrinsic_rank()` 给内蕴维数，`intrinsic_dimension()` 明确标注为**线性**维数。文档与图注都要区分，否则会得出"环面是 3 维"这类假结论。

---

## 6 · 为什么"看不见"不是技术问题，是数学问题

对 $n>3$，任何 $P:\mathbb R^n\to\mathbb R^3$ 都不可逆（维数不够），必存在 $x\ne y$ 使 $Px=Py$。因此：

1. **投影必然产生假交点**：图上两条线相交，可能只是"前后遮挡"；
2. **切片只降一维**：固定 1 个参数把 d 降到 d−1，仍然可能 >3；
3. **颜色/大小/透明度是编码，不是维度**：一个标量通道只能承载 1 维信息，且非线性映射不可逆；
4. **动画是把一维变成时间**：这是唯一能"多给一维"的手段，代价是一次只能看一帧。

于是"看见 4D"的标准做法是组合：**3D 投影 + 1 个颜色通道 + 时间轴**，共 5 个自由度，但每个都带自己的失真。

四维旋转动画（`animate_nd_rotation`）演示的是更本征的一件事：4D 刚体旋转固定住一个 2-平面，其余方向被拧；投影后的影子随之变形。影子的每一帧都是真的，但影子本身不是 4D 物体。

---

## 7 · 与 CPR 主线（$C_\varepsilon$）的关系

这套工具是**实验台**，不是装饰：

1. 取一个已知的高维流形（例如 T³⊂R⁶），采样；
2. `decompose` 反求原子（要求采样点按参数顺序排列，或先做参数化拟合）；
3. 比较"原子重建流形"与"原流形"的内蕴量：体积元、rank、主曲率；
4. 统计达到容差 $\varepsilon$ 所需原子数，得到 $C_\varepsilon$ 的经验分布。

注意一个限制：`decompose` 针对 d=1 的周期采样；高维要按参数网格分块反编译，再把频率拼回 d 维。这一点在 `README` 的"还没做的"里列着。

---

## 8 · API 速查

| 需要 | 调用 |
|---|---|
| 逐点 Jacobian | `jacobian(comp, t)` → (B, n, d) |
| 度量张量 | `gram_matrix(comp, t)` → (B, d, d) |
| 体积元 | `volume_element(comp, t)` → (B,) |
| 内蕴维数 | `intrinsic_rank(comp, t)` → (B,) 整数 |
| 总面积/体积 | `ambient_volume(comp, nu, nv)`（d=2） |
| 切片 | `slice_composition(comp, {1: 0.7})` → 新 `MotionComposition` |
| 网格采样 | `sample_manifold_grid(comp, (16, 16))` → (\*shape, n) |
| 高维反编译 | `decompose_manifold(X, shape=(16,16), n_atoms=4)` |
| 反编译误差 | `decomposition_error_manifold(comp, X)` |
| 高维 $C_\varepsilon$ | `complexity_manifold(X, tol=1e-8)` |
| 投影 | `project(points, method="pca")` → dict（coords/basis/energy/spectrum） |
| 诚实报告 | `projection_report(points, "pca")` → 能量 + 距离比 + 维数 |
| 画曲线 | `plot_nd_curve(comp)`（d=1, n≥3） |
| 画曲面 | `plot_nd_manifold(comp)`（d=2） |
| 画任意 d | `plot_nd_cloud(comp, color_by="volume"|"coord:4")` |
| 比投影 | `plot_projection_panel(comp, methods=("first","pca","random"))` |
| 维数诊断 | `plot_intrinsic_spectrum(comp)` |
| 切片面板 | `plot_slice_panels(comp, [{0:0.0},{1:1.1}])` |
| 4D 旋转动画 | `animate_nd_rotation(points, plane=(0,3))` → GIF |

---

## 9 · 高维反编译：从参数网格回到多频原子

`decompose_manifold` 是 `decompose` 的 d ≥ 2 版本。做法很直接：**在每个参数轴上各做一次 FFT**。

设采样在矩形格上，$t_j=2\pi m_j/M_j$（每个轴正好一个周期，$M_j$ 点），$m_j=0..M_j-1$：

$$
C[k]=\frac{1}{\prod_j M_j}\sum_m \gamma(t_m)\,e^{-i\,k\cdot t_m},\qquad k\in\mathbb Z^{M_1}\times\cdots\times\mathbb Z^{M_d}
$$

反过来

$$
\gamma(t)=\sum_k C[k]\,e^{i\,k\cdot t}
$$

**配对**：信号是实的，所以 $C[-k]=\overline{C[k]}$。把 $k$ 与 $-k$ 合成一项：

$$
C[k]e^{i\theta}+\overline{C[k]}e^{-i\theta}
= 2\operatorname{Re}\!\big(C[k]e^{i\theta}\big)
= u\cos\theta+v\sin\theta
$$

于是

$$
\boxed{u=2\operatorname{Re}C[k],\qquad v=-2\operatorname{Im}C[k],\qquad \omega=k}
$$

**一次配对 = 一个多频原子**。$\omega=k$ 是整数向量，参数周期为 $2\pi$，所以不需要再换算角频率。

**自共轭索引**：当 $k\equiv-k \pmod M$（每个轴的 $k_j$ 要么 0 要么 $M_j/2$）时，$k$ 与 $-k$ 是同一个格点。此时 $C[k]$ 自动是实的，只算一次、不乘 2：$u=\operatorname{Re}C[k]$，$v=0$。
漏掉这条规则会让 Nyquist 项振幅翻倍 —— 这是最常见的实现 bug，测试里专门覆盖了 $M=8$、$k=4$ 的情形。

**精确性**：如果原数据本身就是由有限个整数频率原子生成的（且频率都在 Nyquist 以内），往返误差只到浮点噪声。实测 T²⊂R⁵ 用 16×16 网格：误差 $7\times10^{-16}$；T³⊂R⁶ 用 12³：$7\times10^{-16}$。这也顺带证明了"FFT 配对"与"原子语义"是同一件事。

**排序与截断**：原子的排序键仍是几何振幅 $\sigma_1$（半长轴），不是 $\max|C|$。给定容差 $\varepsilon$：

$$
C_\varepsilon=\min\{N:\ \max_m\|\gamma_N(t_m)-\text{samples}_m\|\le\varepsilon\}
$$

由 `complexity_manifold` 给出。注意这仍是"椭圆原子 + 均匀网格 + 整数频率"下的复杂度，不是几何不变量。

**四个必须知道的限制**

1. **Nyquist 截断**：频率必须低于 $M_j/2$，否则混叠，反编译出来的东西是错的但不是明显错的；
2. **只吃网格采样**：非网格（散点、非均匀）必须先做参数化拟合，这一步没做；
3. **非整数频率**：FFT 只能落在格点频率上，真实频率非整数时会泄漏（leakage）。要处理得用 windowing + ESPRIT / variable projection，属于 $C_\varepsilon$ 的研究路线；
4. **原子数上界**：$\Pi_j M_j$ 个格点最多给出 $(\Pi_j M_j-1)/2$ 个实原子（含自共轭项），这是采样密度决定的分辨率上限，不是方法的缺陷。

## 10 · 边界与坑

- `plot_nd_manifold` 用散点而非 `plot_surface`：投影后的影子常是闭合筒，matplotlib 的四边形网格按面元中心排序，会在内缘开洞。散点没有排序问题，代价是"采样云"观感。
- `_robust_range` 处理近似常数色标（如平环面 √det G ≡ Rr）：否则数值噪声会把整片颜色撕成红蓝斑。
- `project` 的 `first`/`random` 不做中心化（`center=0`），因此坐标就是环境坐标的直接截取；`pca` 会中心化，坐标原点不再是原点。
- `d > n` 时映射必退化，`volume_element` 直接拒绝计算，而不是返回 0。
- 投影是**线性**的；t-SNE/UMAP 是非线性的，不保距离，只能当探索图，不能当几何证据。
- 采样密度决定观感：`plot_nd_cloud` 用分层网格（`m = n^(1/d)`），随机采样会让连续变化的色标变成噪点。
