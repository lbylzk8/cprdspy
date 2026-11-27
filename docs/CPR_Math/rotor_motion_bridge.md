# rotor ⟷ motion：两个原子空间的精确映射

> 配套代码：`cprdspy/motion/bridge.py`、`cprdspy/motion/analysis.py`（`rational_rank` / `closure_dimension`）
> 配套测试：`tests/test_bridge.py`（27 项）

## 1 · 两个模块不是 v1 / v2

```
rotor   的原子：R(t) = r e^{i(ωt+φ)}            —— 旋转群 S¹ 上的一条轨道
motion  的原子：γ(t) = u cos θ + v sin θ, θ=ωt  —— 常系数线性 ODE 的解
```

前者是**群语言**（一个参数跑遍一个群轨道），后者是**解空间语言**（一个向量空间的元素）。
差别不是"圆 vs 椭圆"这种外观差别，而是**代数结构**：

- 固定 ω 的 motion 原子集合 $A_\omega=\{(u,v)\in\mathbb R^n\times\mathbb R^n\}$ 是一个**向量空间**（$2n$ 维）；
- 固定 ω 的 rotor 原子集合 $\{(r,\varphi)\}$ 不是 —— 两个圆相加不再是圆。

所以叠加、SVD、FFT、最小二乘、PCA 投影这些"线性"工具只有在 motion 语言里才成立。
rotor 的优势在另一侧：姿态/旋转语义天然是群，`plane` 语法和广播工厂更贴近"画一个圆"这个动作。

## 2 · 包含关系的精确刻画

### 2.1 正向映射：相位不是形状

$$
r\cos(\omega t+\varphi)=r\cos\varphi\cdot\cos\theta-r\sin\varphi\cdot\sin\theta
$$

$$
r\sin(\omega t+\varphi)=r\sin\varphi\cdot\cos\theta+r\cos\varphi\cdot\sin\theta
$$

于是映射 $\Phi:\ (r,\omega,\varphi)\mapsto(u,v,\omega)$ 为

$$
\Phi:\quad u=r(\cos\varphi,\sin\varphi),\qquad v=r(-\sin\varphi,\cos\varphi)
$$

$u,v$ 满足

$$
|u|=|v|=r,\qquad u\cdot v=0,\qquad \det[u\ v]=r^2>0
$$

即 $v=Ju$（$J$ 是平面上 +90° 旋转），这就是"圆"的充要条件。于是

$$
\boxed{\ \text{rotor 原子空间}\cong\{v=Ju\}\subset A_\omega\ }
$$

**这是一个真嵌入，不是近似**：$\Phi$ 在 $(u,v)$ 上是单射，逆映射 $r=|u|,\ \varphi=\operatorname{atan2}(u_2,u_1)$ 唯一（$\varphi$ 取模 $2\pi$）。

### 2.2 相位被商掉的含义

$\varphi$ 描述的是"$t=0$ 时点落在圆周的哪个位置"，改变它等于平移时间轴 $t\mapsto t-\varphi/\omega$。
所以对**同一条几何轨迹**而言 $\varphi$ 不是自由度，是参数化规范。motion 用初值代替它：

$$
u=\gamma(0),\qquad v=\frac{\dot\gamma(0)}{\omega}
$$

这不是"丢信息"，是把"形状"与"时间原点"分开（下面 §6 会看到这个规范在退化处必然重新出现）。

### 2.3 反向映射：一个椭圆 = 两个反向圆

在平面内用复坐标 $z=x+iy$，把 $\cos,\sin$ 换成指数：

$$
z(\theta)=u_c\cos\theta+v_c\sin\theta
=\underbrace{\tfrac12(u_c-iv_c)}_{C}e^{i\theta}+\underbrace{\tfrac12(u_c+iv_c)}_{D}e^{-i\theta}
$$

$$
\Rightarrow\quad
C=\frac{u_c-iv_c}{2},\qquad D=\frac{u_c+iv_c}{2}
$$

而

$$
C e^{i\omega t}+D e^{-i\omega t}
$$

正好就是**两个反向旋转的圆转子**：半径 $|C|$、频率 $+\omega$、相位 $\arg C$，以及半径 $|D|$、频率 $-\omega$、相位 $\arg D$。

**半轴恒等式**：沿这条曲线 $|z(\theta)|$ 的最大值与最小值分别是两条半轴（椭圆中心在原点），而

$$
\max_\theta|Ce^{i\theta}+De^{-i\theta}|=|C|+|D|,\qquad
\min_\theta|\cdot|=\big||C|-|D|\big|
$$

（相位对齐/反对齐时取得）。所以

$$
a=|C|+|D|,\qquad b=\big||C|-|D|\big|
$$

**因此任意椭圆（包括 $\det=0$ 的退化线段）都能精确拆成至多两个圆转子**，且不是拟合，是恒等式：

$$
\boxed{\ \text{motion 原子}=1\text{ 个椭圆}=2\text{ 个反向圆转子}\ }
$$

- `rotor → motion`：一个原子换一个原子；
- `motion → rotor`：一个原子换两个（$|D|=0$ 时退化为一个，正是圆的情形）。

退化例：$u=(0,1.5),v=0$（沿 $y$ 轴来回的线段）。此时 $u_c=1.5i,\ v_c=0$，得 $C=0.75i,\ D=-0.75i$：两个半径 $0.75$ 的圆反向旋转，相位差 $\pi$，和恰好是线段，$a=1.5$ ✓ 与 $\|u\|$ 一致。

![椭圆 = 两个反向圆](images/ellipse_two_circles.png)

（左：椭圆与 SVD 半轴；中：两个反向圆及其向量合成；右：$v=0$ 的退化线段。）

## 3 · 椭圆 = 单位圆在 $M$ 下的像

把 $M=[u\ v]\in\mathbb R^{n\times2}$ 看成线性映射，$\gamma(\theta)=M z(\theta)$，$z(\theta)=(\cos\theta,\sin\theta)$。
于是全部几何量都是 $M$ 的线性代数：

$$
M^\top M=\begin{pmatrix}p&q\\q&r\end{pmatrix},\quad p=|u|^2,\ q=u\cdot v,\ r=|v|^2
$$

$$
\lambda_\pm=\frac{(p+r)\pm\sqrt{(p-r)^2+4q^2}}{2},\qquad
\sigma_1=\sqrt{\lambda_+},\ \sigma_2=\sqrt{\lambda_-}
$$

$$
a=\sigma_1,\quad b=\sigma_2,\quad \text{面积}=\pi\sigma_1\sigma_2=\pi\sqrt{pr-q^2}=\pi|u\wedge v|
$$

曲率（与 $\omega$ 无关，$\omega$ 只是时间尺度）：

$$
\gamma'=-u\sin\theta+v\cos\theta,\qquad \gamma''=-u\cos\theta-v\sin\theta
$$

$$
\gamma'\wedge\gamma''=(u\wedge v)(\sin^2\theta+\cos^2\theta)=u\wedge v
$$

$$
\kappa(\theta)=\frac{|u\wedge v|}{|v\cos\theta-u\sin\theta|^{3}}
$$

这就是"闭式曲率"的来源：不需要差分，也不需要知道 $\omega$。**椭圆率** $e=\sigma_2/\sigma_1\in[0,1]$ 是一个纯粹的形状量，$e=1$ 当且仅当是圆（此时 $\lambda_+=\lambda_-$）。

## 4 · 双向往返的实现细节（两个容易踩的坑）

### 4.1 2D 不能用"把 $u$ 归一化成 $e_1$"的平面基

第一版实现对 2D 也套用了平面基 $(e_1,e_2)=(u/|u|,\ \perp v)$，结果相位全变成 0、重建误差 O(1)。原因很直接：在这个基里

$$
u_c=u\cdot e_1+i\,u\cdot e_2=|u|+0i
$$

虚部被 $e_2\perp u$ 杀掉了。**相位没有被"商掉"，是被基吃掉了**。正确的 2D 做法是直接用全局复坐标 $u_c=u_x+iu_y$、$v_c=v_x+iv_y$，不引入平面基。

### 4.2 3D 必须在每个原子自己的平面里做

$$
e_1=\frac{u}{|u|}\ (\text{若 }u\approx0\text{ 则取 }v/|v|),\qquad
e_2=\frac{v-(v\cdot e_1)e_1}{\|\cdot\|}
$$

$$
u_c=u\cdot e_1+i\,u\cdot e_2,\qquad v_c=v\cdot e_1+i\,v\cdot e_2
$$

$v\cdot e_1\neq0$（$u,v$ 不正交）时这个分量会被保留，结果依然精确 —— 因为 $u,v$ 张成的平面就是原子所在的平面，而 $\{e^{i\theta},e^{-i\theta}\}$ 是 $\{\cos\theta,\sin\theta\}$ 的等价基。

**边界**：$n>3$ 或 $d>1$ 时拒绝转换并报错。高维原子没有"一个平面 + 一个标量频率"的结构，那不是待补的 bug，是 rotor 语言的表达上界。

### 4.3 中心 / offset 的合并

rotor 允许每个原子自带 `center`，motion 只有组合级 `offset`。两者是同一件事的不同存储位置：

$$
\text{offset}=\text{comp.center}+\sum_k\text{atom}_k.\text{center}
$$

反向转换时全部并进 `RotorComposition.center`，因此往返后**采样值精确一致**（实测 $10^{-15}$ 量级），但"哪个原子的 center 在哪"这个存储细节不可逆 —— 这在几何上无关紧要（$t=0$ 的分解不唯一）。

## 5 · 闭合判据：从"看起来整"到"可证明"，以及这次修掉的 bug

### 5.1 判据

$$
\gamma \text{ 闭合}\iff \exists T>0:\ \omega_kT\in 2\pi\mathbb Z\ \ \forall k
\iff \frac{\omega_k}{\omega_{\max}}\in\mathbb Q\ \ \forall k
$$

$$
T=\frac{2\pi}{\omega_{\max}\cdot g},\qquad g=\gcd_{\mathbb Q}\Big(\frac{\omega_k}{\omega_{\max}}\Big)
$$

“$\gcd$ 分数意义”指 $\gcd(a/b,\,c/d)=\gcd(a,c)/\operatorname{lcm}(b,d)$。

### 5.2 修掉的三个缺陷

1. **`rational_rank` 与 `closure_period` 判据不一致**。旧 `rational_rank` 逐个 snap 频率本身：$\pi$ 无法 snap 成有理数 → 返回 `None`（"不可闭合"），而 `closure_period` 用**比值** snap，$\pi/2\pi=1/2$ → 正常给出 $T=2$。现在 `rational_rank` 与 `closure_period` 共用同一套**比值归一化**：

$$
\frac{\omega}{\omega_{\max}}\ \xrightarrow{\text{snap}}\ \mathbb Q,\qquad \text{再求整数秩}
$$

   实测 $\texttt{rational\_rank}([\pi,2\pi])=1$、$\texttt{closure\_period}=2.0$，两者一致。
2. **旧 rotor 的 `period` 用 `limit_denominator(10000)` 分别逼近每个频率**，遇到 $\pi$ 得到 $355/113$，周期算成 $2\pi/\gcd(355/113,\dots)$ —— 数值上完全错。现在 `RotorComposition.period()` 与 `Rotor3DComposition.period()` 直接**委托** `motion.analysis.closure_period`，全库只剩一个真相源。
3. **绝对阈值 vs 相对容差**：$7000.0000001$ 与 $1$ 的相对误差 $1.4\times10^{-11}$，旧判据用绝对容差拒绝它；现在用相对容差接受。

### 5.3 从"闭合 / 不闭合"升级成维数

设 $K$ 个原子频率张成 $V\subset\mathbb R^K$（$d=1$ 时 $K$ 个标量），参数流是环面 $\mathbb T^K$ 上的线性流

$$
t\mapsto (\omega_1t,\dots,\omega_Kt)\ \ (\mathrm{mod}\ 2\pi)
$$

它的闭包由一个子环面给出，刻画方式是**特征标**：$\chi_s(t)=e^{i\,s\cdot\omega\,t}$ 恒定 $\iff s\cdot\omega\in2\pi\mathbb Z$。于是

$$
L=\{s\in\mathbb Z^K:\ s\cdot\omega\in2\pi\mathbb Z\},\qquad
\dim\overline{\{\cdot\}}=K-\operatorname{rank}_{\mathbb Z}L
$$

而 $\operatorname{rank}_{\mathbb Z}L=K-\operatorname{rank}_{\mathbb Q}V$，所以

$$
\boxed{\ \dim=\operatorname{rank}_{\mathbb Q}V\ \ (\text{可共度});\qquad \dim=K\ \ (\text{不可共度，稠密})\ }
$$

实测（`closure_dimension`）：

| 频率 | 维数 | 含义 |
|---|---|---|
| $(1,2,3)$ | 1 | 共度闭合，闭曲线 |
| $(1,\sqrt2)$ | 2 | 稠密于 $\mathbb T^2$ |
| $(2,0),(2,3),(2,-3),(0,3)$ | 2 | 环面曲面 |
| $(0,0)$ | 0 | 静止 |

**两点必须说清**：

- 这是**参数环面**的闭包维数，不是 $\mathbb R^n$ 里像集的拓扑维数。像可能塌缩（例如 $u,v$ 全退化成同一方向时，闭包维数仍是 1 但像是一条线段）；
- 所以它精确继承了 review 里那句"$r$ 是维数不是秩"的意思：**别用同一个名字同时表示秩和维数**，这就是 `rational_rank` 与 `closure_dimension` 分开的原因。

## 6 · SVD 规范：相位在退化处必然回来

$$
M=U\Sigma V^\top\ \Rightarrow\ \gamma(\theta)=U\Sigma z(\theta-\delta),\qquad
V^\top=\begin{pmatrix}\cos\delta&\sin\delta\\-\sin\delta&\cos\delta\end{pmatrix}
$$

- $U$ 的两条正交轴 + $\sigma_1,\sigma_2$：纯几何（朝向、半轴）；
- $\delta$：$t=0$ 落在椭圆的哪个位置 —— **正是被 motion 从原子里赶走的那个相位**，它以"参数化规范"的身份重新出现。

并且当 $\sigma_1=\sigma_2$（圆）时特征值重根，$V$ 不唯一、$\delta$ **无定义**。这不是数值问题：**圆恰好是相位不可定义的那种形状**，也正是 rotor 需要显式 $\varphi$ 的唯一情形（其余形状 $\varphi$ 只是"从椭圆的哪一点开始画"）。

## 7 · 统一图景：乘积算子 + Kronecker 流

$d=1$ 时，任何 `MotionComposition` 都是同一个常系数线性 ODE 的解：

$$
\prod_{k}\big(D^2+|\omega_k|^2\big)\big(\gamma-\text{offset}\big)=0
$$

对应关系：

| 操作 | 在 ODE 里的含义 |
|---|---|
| `simplify()` 合并同频 | 给 ODE **降阶**（重根合并） |
| `canonical()` 翻正负频率 | 特征根的共轭约定 |
| `decompose`（FFT 配对） | 从均匀采样恢复特征根，栅格版 |
| ESPRIT / Prony | 同一件事的无网格版 |
| `closure_period` | 流线的周期 |
| `closure_dimension` | 流闭包的维数 = 概周期性的量化 |

几何上：$\gamma$ 是 $\mathbb T^K$ 上线性流在 $\mathbb R^n$ 的像。环面、纽结、利萨如、万花尺、玫瑰线、曼陀罗，全是这一张图的不同切片。所以 motion 不是"更好的 rotor"，是**动力系统内核**；rotor 是它上面"只取圆"的那层 DSL。

## 8 · 增量截断：O(K²M) → O(K·M)

`decompose(samples, tol=...)` 与 `complexity(samples, tol)` 都要回答"加到第几个原子误差才达标"。旧实现每加一个原子就重建组合、全量求值，总代价 $O(K^2M)$。现在先算一遍每个原子在各采样点的位移 $P_k\in\mathbb R^{M\times n}$，再累加残差：

$$
R_N=\text{samples}-\text{offset}-\sum_{k\le N}P_k,\qquad \varepsilon_N=\max_m\|R_N(m)\|
$$

单次减法 $O(M)$，总计 $O(KM)$。因为浮点累加顺序未变（都是从第 1 个原子起加），结果与暴力法**逐位等价**，`tests/test_bridge.py::TestIncrementalTruncation` 用"暴力参考实现"对拍验证。

## 9 · API 与边界

| 函数 | 作用 |
|---|---|
| `to_motion(rotor)` | Rotor2D / Rotor3D / 组合 → `MotionComposition`（精确） |
| `to_rotor(comp)` | `MotionComposition`（$d=1$, $n\le3$）→ `RotorComposition` / `Rotor3DComposition` |
| `rational_rank(ω)` | 频率矩阵的 Q-秩；不可共度 → `None` |
| `closure_dimension(ω)` | 闭包维数（0..K），不可共度 → K |
| `torus_knot(R, r, *, p, q)` | `p, q` 改成关键字参数 |

边界：

- `to_rotor` 拒绝 $n>3$ 与 $d>1$；
- 往返不保留"每个原子各自的 `center`"这个存储细节（全部并入 offset / 组合 center）；
- `closure_dimension` 是参数流的闭包维数，不是像集的拓扑维数；
- `torus_knot(2, 3)` 会被读成 $R=2,r=3$ —— 已改成关键字参数，位置传参会直接 `TypeError`，`p==q` 时抛 `ValueError`（频率 $p-q=0$，退化成单圈）。

## 10 · 附录：花 = 两个圆（`construct.gallery`）

玫瑰线的恒等式

$$
\cos(k\theta)e^{i\theta}=\tfrac12\big(e^{i(k+1)\theta}+e^{i(1-k)\theta}\big)
$$

把"一朵花"写成**两个等半径圆转子**（频率 $k+1$ 与 $1-k$，方向相反）。由此：

- 原子数恒为 2，与 $k$ 无关；
- 花瓣数 $=k$（$k$ 奇）或 $2k$（$k$ 偶）；
- 闭合周期 $T=\pi$（$k$ 奇）/ $2\pi$（$k$ 偶），可直接由 `closure_period` 给出（实测 $k=3\to\pi$、$k=4\to2\pi$）；
- 反编译回验：对 $\cos(k\theta)e^{i\theta}$ 采样 2000 点喂 `decompose`，恰好回到 2 个原子（$\omega=k\pm1$），误差 $4\times10^{-15}$ —— 即 $C_\varepsilon=2$。

同族的其它曲线（`gallery()` 全部收录）：

| 曲线 | 表达式 | 原子 |
|---|---|---|
| 玫瑰线 | $\cos(k\theta)e^{i\theta}$ | 2 圆 |
| 蜗线 / 心形 | $(a+b\cos\theta)e^{i\theta}$ | 2 圆 + offset $b/2$ |
| 万花尺 | $(R-r)e^{i\omega t}+d\,e^{-i\frac{R-r}{r}\omega t}$ | 2 反向圆 |
| 利萨如 | $x=A\sin(at+\delta),\ y=B\sin(bt+\varepsilon)$ | 2 线段（$u\parallel v$ 的退化椭圆） |
| 三叶结 | $(\sin t+2\sin2t,\ \cos t-2\cos2t,\ -\sin3t)$ | 3 |

**一个必须强调的反例**：同一个三叶结，用环面纽结 `torus_knot(R,r,p=2,q=3)` 写是 **4** 个原子（频率 $p,\ p\pm q,\ q$），用上面的三角参数化是 **3** 个。
所以 $C_\varepsilon$ **不是拓扑不变量**，它依赖参数化 —— 这也是"原子数少 ≠ 曲线简单"的具体证据。

配套：`notebooks/flower_gallery.ipynb`（13 cell，3 图）。
