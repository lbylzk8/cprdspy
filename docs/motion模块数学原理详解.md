# cprdspy.motion 运动内核 —— 数学技术原理详解

> **对应代码**：`C:\CPR\cprdspy\cprdspy\motion\` 全部 11 个文件
> （`rotor.py` / `composition.py` / `analysis.py` / `decompose.py` / `construct.py` / `curve.py` / `ndview.py` / `plot.py` / `animate.py` / `__init__.py` / `README.md`）
> **版本**：V0.3 内核（从 0 重建，与旧 `cprdspy.rotor` 并存、互不依赖）
> **配套测试**：`tests/test_motion.py`（35 项）、`tests/test_ndview.py`（15 项）
>
> **本文档的可靠性约定**：
> 1. 所有公式均给出完整推导，并标注对应的源码位置（`文件:行号`）。
> 2. 所有关键结论都用项目虚拟环境实际运行数值实验核验过（见第十一章验证记录）。
> 3. 源码注释与旧笔记 `docs/motion_math_notes.md` 中存在几处**数学表述错误**（代码本身正确），
>    本文以代码实际行为 + 数值验证为准，并在第十一章逐条勘误。
> 4. 记号：$\theta=\omega t$，简写 $c=\cos\theta,\ s=\sin\theta$；
>    $p=|u|^2,\ q=u\cdot v,\ r=|v|^2$；$\hat{}$ 表示单位向量；$\wedge$ 表示外积（楔积）。

---

## 目录

- **一、总体架构**：设计哲学、三层维度、模块依赖、数据流
- **二、原子 MotionRotor**（rotor.py）：ODE、相位吸收、轨迹分类、闭式几何、守恒律
- **三、叠加 MotionComposition**（composition.py）：线性叠加、组合曲率、谱、规范化
- **四、频率结构 analysis**（analysis.py）：闭合定理、snap、周期格、Q-rank
- **五、构造器 construct**（construct.py）：圆、椭圆、双圆合成、环面、纽结
- **六、反编译 decompose**（decompose.py）：DFT、±k 配对、Nyquist、复杂度 C_ε、高维 FFT
- **七、类型系统 Curve / Arc**（curve.py）：参数域、切段、数值微分兜底
- **八、高维几何 ndview**（ndview.py）：Jacobian、第一基本形式、切片、投影、内蕴维数
- **九、可视化 plot**（plot.py）：逐段着色、频谱图、曲面面积元着色
- **十、动画 animate**（animate.py）：本轮链、逐原子逼近、公共周期、4D 旋转
- **十一、测试、数值验证与已知不一致**（含对旧笔记的勘误）
- **十二、与旧 rotor 对照及刻意留白**
- **附录**：一页速查 / 符号表 / 文件-API 索引 / 知识图谱

---

# 一、总体架构

## 1.1 一句话核心

**原子不是"圆"，而是常系数线性 ODE 的解。**

$$
R''(t)=-\omega^2 R(t)\quad\Longrightarrow\quad R(t)=u\cos(\omega t)+v\sin(\omega t)
$$

旧模块 `cprdspy.rotor` 把原子定义为复指数 $r e^{i(\omega t+\varphi)}$（圆）；
motion 把定义上移一层：圆只是 $|u|=|v|$ 且 $u\perp v$ 的**退化特例**，
线段（一维振动）是 $u\parallel v$ 的另一个退化特例，椭圆才是一般情形。
这样"圆 / 椭圆 / 线段"三种形状被**同一个公式、同一套代码**统一覆盖，无需特判。

## 1.2 三层维度互不相干

这是理解整个模块（尤其是 `ndview.py`）的钥匙：

| 记号 | 名称 | 含义 | 载体 |
|---|---|---|---|
| $d$ | **参数维数** | 时间/参数空间 $\mathbb{R}^d$ 的维数 | 频率向量 $\omega\in\mathbb{R}^d$ 的长度 |
| $n$ | **环境维数** | 曲线取值空间 $\mathbb{R}^n$ 的维数 | 向量 $u,v\in\mathbb{R}^n$ 的长度 |
| $k$ | **可视化维数** | 屏幕能呈现的维数 | 人眼 2D 视网膜，屏幕最多 3D |

- $d=1$：曲线；$d=2$：参数曲面（环面 = 4 个多频原子）；$d=3$：体映射。
- $n=2$：平面；$n=3$：立体；$n>3$：高维嵌入（$n=7$ 照样精确计算）。
- $d$ 与 $n$ **彼此独立**：`MotionRotor(u, v, ω)` 中 `u,v ∈ R^n`、`ω ∈ R^d` 没有任何耦合约束。
- 内蕴几何量（Jacobian、度量、体积元）只依赖 $d,n$，与"画不画得出来"（$k$）无关；
  投影到 $\mathbb{R}^3$ 必然失真，`ndview` 会如实报告失了多少（见第八章）。

## 1.3 模块依赖与文件职责

```
                    ┌────────────────────────────────────────┐
   construct.py ──► │  MotionRotor (rotor.py)                │
   circle/ellipse   │  原子：闭式求值/速度/加速度/曲率/半轴/面积 │
   from_complex     └───────────────┬────────────────────────┘
   torus/torus_knot                 │ 加法叠加
                    ┌───────────────▼────────────────────────┐
                    │  MotionComposition (composition.py)    │
                    │  γ = offset + Σ R_k；组合曲率；谱       │
                    └───┬───────────────┬───────────────┬────┘
        analysis.py ◄───┘               │               └───► curve.py
        闭合/周期格/Q-rank               │                     Curve / Arc
                    ┌───────────────────▼────────────────────┐
                    │  decompose.py  反编译（几何 → 程序）     │
                    │  FFT → 椭圆原子；C_ε；d 维 FFT 流形版    │
                    └────────────────────────────────────────┘
   ndview.py：内蕴微分几何 + 切片 + 投影（依赖 rotor/composition/plot）
   plot.py / animate.py：可视化与动画（刻意不进 __init__ 默认导出，
                        import cprdspy.motion 不引入 matplotlib）
```

| 文件 | 核心对象/函数 | 数学内容 |
|---|---|---|
| `rotor.py` | `MotionRotor` | 二阶线性 ODE、SVD 半轴、Gram 行列式面积、闭式曲率 |
| `composition.py` | `MotionComposition` | Fourier 线性叠加、Lagrange 恒等式曲率、频率矩阵、规范形 |
| `analysis.py` | `snap / fraction_gcd / closure_period / period_lattice / rational_rank` | 连分数有理逼近、分数 gcd、周期格、Q-线性秩 |
| `decompose.py` | `decompose / complexity / decompose_manifold / …` | DFT、共轭配对、Nyquist、贪心截断、d 维 FFT |
| `construct.py` | `circle / ellipse / from_complex / torus / torus_knot` | 相位吸收、双圆合成、积化和差、环面参数化 |
| `curve.py` | `Curve / Arc` | 参数域限制、归一化重参数、中心差分、梯形积分 |
| `ndview.py` | `jacobian / gram_matrix / volume_element / slice_composition / project / …` | 第一基本形式、解析切片、正交投影、PCA、JL、Givens 旋转 |
| `plot.py` | `plot_curve / plot_epicycles / plot_spectrum / plot_surface / …` | 逐段标量着色、面积元着色、C/D 复圆 |
| `animate.py` | `animate_chain / animate_curve / animate_decompose / animate_surface` | 本轮链运动学、分数 lcm 公共周期 |

## 1.4 数据流：几何 ⇄ 程序的双向编译

- **正编译（程序 → 几何）**：`construct` 造原子 → `+` 叠加 → `evaluate(t)` 求值 → `plot/animate` 呈现。
- **反编译（几何 → 程序）**：周期均匀采样 → `decompose`（FFT + ±k 配对）→ 椭圆原子组合 →
  `decomposition_error` 验证往返精度 → `complexity` 度量最少原子数。
- **频率结构分析**：`omega_matrix()` → `analysis` 层判定闭合性、最小周期、周期格、Q-rank。
- **高维几何**：`ndview` 对任意 $(d,n)$ 计算内蕴量、解析切片、诚实投影。

## 1.5 四条设计原则（贯穿全部代码）

1. **一切几何量闭式**：速度、加速度、曲率、半轴、面积全部解析公式，
   组合曲率也不用 `np.gradient`（数值微分只作为 `Curve` 的兜底，见第七章）。
2. **精确算术优先**：频率判定一旦 snap 成 `Fraction`，后续 gcd / lcm / 秩全用
   Python 大整数精确运算，不再有浮点阈值（第四章）。
3. **叠加是加法，不是变换复合**：$\gamma=\text{offset}+\sum_k R_k$，
   微分算子对加法可分配，所以组合的导数仍是闭式（第三章）。
4. **退化是合法公民**：$u=0$、$v=0$、$u\parallel v$、负频率、零频率分量都被统一表示接纳，
   只拒绝"零运动"（$u,v$ 同时为零）与"静止"（$\omega$ 全零）——它们不是原子。

---

# 二、原子 MotionRotor（rotor.py）

## 2.1 从 ODE 到通解：为什么原子长这样

### 2.1.1 特征方程法

考虑 $\mathbb{R}^n$ 中的二阶常系数线性 ODE（逐分量成立）：

$$
R''(t)=-\omega^2 R(t),\qquad \omega\neq 0.
$$

设试探解 $R=e^{\lambda t}w$（$w$ 为常向量），代入得特征方程

$$
\lambda^2=-\omega^2\quad\Longrightarrow\quad \lambda=\pm i\omega.
$$

复形式通解 $R(t)=A e^{i\omega t}+B e^{-i\omega t}$。利用 Euler 公式
$e^{\pm i\theta}=\cos\theta\pm i\sin\theta$ 取实部基，得到**实形式通解**：

$$
\boxed{\ R(t)=u\cos(\omega t)+v\sin(\omega t)\ },\qquad u,v\in\mathbb{R}^n.
$$

### 2.1.2 初值唯一性：(u, v) 恰好是全部自由度

不必依赖复数推导，直接用**解的存在唯一性定理**验证：

- 令 $S(t)=u\cos\omega t+v\sin\omega t$，则
  $S(0)=u$，$S'(t)=\omega(-u\sin\omega t+v\cos\omega t)$，$S'(0)=\omega v$；
- $S''(t)=-\omega^2(u\cos\omega t+v\sin\omega t)=-\omega^2 S(t)$，满足 ODE。

二阶线性 ODE 的解由 $(R(0),R'(0))$ 唯一确定，故任何解都可写成此形式，且

$$
\boxed{\ u=R(0)\ \text{（初始位置）},\qquad v=\frac{R'(0)}{\omega}\ \text{（初始速度/角频率）}\ }.
$$

**自由度计数**：$n$ 维中二阶 ODE 的解空间维数 = $2n$（位置 $n$ + 速度 $n$），
恰好等于 $(u,v)$ 两个 $n$ 维向量的自由度。没有冗余、没有遗漏。
对比旧接口 `Rotor2D(r, ω, φ)`：3 个标量里相位 $\varphi$ 是冗余的（见 2.2），
而且旧形式根本写不出 $n>2$ 的椭圆。

### 2.1.3 代码对应

`rotor.py:53-83` 构造函数只做合法性检查，不做任何归一化：

- `u, v` 必须是一维、同形状、有限实数，且**不能同时为零**（`rotor.py:62`，"零运动不是原子"）；
- `frequency` 经 `np.atleast_1d` 统一成向量 `w`（标量即 $d=1$），不能全零（`rotor.py:70`，"静止不是原子"）；
- `center` 可选，默认零向量，形状必须与 `u` 一致。

求值（`rotor.py:119-130`）：

```python
theta = self._angles(t)          # θ = ω·t（d=1 是数乘，d>1 是点积 t @ w）
pos = cos(theta)[...,None]*u + sin(theta)[...,None]*v
return pos + self.center
```

广播规则：`t` 标量 → 返回 `(n,)`；`t` 形状 `(B,)`（$d=1$）或 `(B,d)`（多频）→ 返回 `(B,n)`。
`_angles`（`rotor.py:108-117`）对多频原子强制要求 `t.shape[-1] == d`，否则报错——
这是"参数维数"在类型层面的第一道守卫。

## 2.2 相位为什么消失了

旧接口 $r e^{i(\omega t+\varphi)}$ 的三元组 $(r,\omega,\varphi)$ 中，
相位 $\varphi$ 只是时间轴平移，可以被 $(u,v)$ **完全吸收**。

**推导**（和角公式）：

$$
\begin{aligned}
r\big(\cos(\omega t+\varphi),\ \sin(\omega t+\varphi)\big)
&= r\big(\cos\omega t\cos\varphi-\sin\omega t\sin\varphi,\
        \sin\omega t\cos\varphi+\cos\omega t\sin\varphi\big)\\
&= \underbrace{r(\cos\varphi,\sin\varphi)}_{u}\cos\omega t
 + \underbrace{r(-\sin\varphi,\cos\varphi)}_{v}\sin\omega t.
\end{aligned}
$$

注意 $v$ 恰是 $u$ 逆时针旋转 $90^\circ$：在复平面同构 $\mathbb{R}^2\cong\mathbb{C}$ 下即 $v=iu$
（乘以 $i$ = 旋转 $90^\circ$）。这正是 `construct.circle` 的实现（`construct.py:22-23`）。

**结论**：任何带相位的圆都等价于某个无相位原子 $(u,v)$；
$t=0$ 的构型 $(R(0),R'(0))=(u,\omega v)$ 已编码全部信息。
相位不进原子，不是"丢掉了相位"，而是"相位本来就住在 $u,v$ 里"。

## 2.3 轨迹的完整分类（圆 / 椭圆 / 线段）

记 Gram 矩阵（`rotor.py:198-202` 的 `gram()`）：

$$
G=M^{\mathsf T}M=\begin{pmatrix}u\cdot u & u\cdot v\\ u\cdot v & v\cdot v\end{pmatrix}
=\begin{pmatrix}p&q\\q&r\end{pmatrix},\qquad M=[\,u\ \ v\,]\in\mathbb{R}^{n\times 2}.
$$

**分类定理**：

$$
\begin{aligned}
\textbf{圆}&\iff |u|=|v|\ \text{且}\ u\perp v
          &&\iff G=\sigma^2 I\ (\sigma>0);\\
\textbf{线段（一维振动）}&\iff u\parallel v\ \text{（含 }u=0\text{ 或 }v=0\text{）}
          &&\iff \det G=0;\\
\textbf{椭圆（一般情形）}&\iff \text{其余} &&\iff 0<\sigma_2<\sigma_1.
\end{aligned}
$$

**证明**：

- **圆**：由 2.5 的半轴公式，$a=b=\sigma$ 当且仅当 $G$ 的两个特征值都等于 $\sigma^2$，
  即 $G=\sigma^2 I$。展开：$p=r=\sigma^2$ 且 $q=0$，也就是 $|u|=|v|$ 且 $u\cdot v=0$。∎
- **线段**：$\det G=pr-q^2=|u|^2|v|^2-(u\cdot v)^2=0$ 当且仅当
  Cauchy–Schwarz 不等式 $|u\cdot v|\le|u||v|$ 取等号，即 $u\parallel v$
  （零向量与任何向量平行，故 $u=0$ 或 $v=0$ 也落入此类）。
  此时 $R(t)$ 始终在 $\mathrm{span}\{u,v\}$（一条直线）内，是简谐振动。∎
- **椭圆**：$0<\sigma_2<\sigma_1$ 时轨迹是真正的椭圆（2.5 给出半轴）。∎

**代码判定用相对容差**（`rotor.py:226-237`）：

```python
is_circular:  |p−r| ≤ rtol·max(p,r)  且  |q| ≤ rtol·max(p,r)     # rtol=1e-9
is_segment:   |u∧v| ≤ rtol·|u|·|v|
```

按数量级缩放而不是绝对阈值——半径 $10^6$ 的圆和半径 $10^{-6}$ 的圆得到同等对待。

**平面基 `plane_basis()`**（`rotor.py:239-253`）：对 $u\neq 0$ 取 $e_1=u/|u|$，
再对 $v$ 做 Gram–Schmidt 正交化 $w=v-(v\cdot e_1)e_1$；
若 $|w|$ 在相对容差内为零则返回 `(e1, None)`（线段只占一条线）；
$u=0$ 时运动完全由 $v$ 张成，返回 `(v/|v|, None)`。
这说明：**任何原子的轨迹都落在至多二维的仿射平面内**——即使 $n=100$。

## 2.4 频率是向量：θ = ω·t 的几何意义

$\omega\in\mathbb{R}^d$，相位是**线性泛函** $\theta(t)=\omega\cdot t=\sum_j\omega_j t_j$。

- $d=1$：$\theta=\omega t$，普通单频振动。
- $d=2$：$\theta=\omega_1 u+\omega_2 v$，等相位线是参数平面上的平行直线族，
  原子沿垂直于 $\omega$ 的方向"行波"。多个不同 $\omega$ 的原子叠加 = 多方向行波叠加，
  张成曲面（环面就是 4 个这样的原子，见第五章）。
- $d=3$：体映射。

**关键约束**：同一个 `MotionComposition` 里所有原子必须同 $n$ 同 $d$
（`composition.py:33-39`），但**各原子的 $\omega$ 向量可以完全不同**——
这正是"多频"的来源。$\omega$ 的某个分量可以为 0（如 $(p,0)$ 表示只依赖第一个参数），
只要不全零。负频率合法：$\omega<0$ 反转旋转方向（见 3.6 规范形）。

## 2.5 闭式半轴：SVD 的几何定义

### 2.5.1 轨迹 = 单位圆的线性像

令 $z=(\cos\theta,\sin\theta)^{\mathsf T}$，则 $|z|=1$ 且

$$
R(t)-\text{center}=Mz,\qquad M=[\,u\ \ v\,].
$$

**轨迹是单位圆在线性映射 $M$ 下的像**。对 $M$ 做奇异值分解 $M=U\Sigma V^{\mathsf T}$：

- $V^{\mathsf T}$ 是 $\mathbb{R}^2$ 中的旋转/反射，把单位圆映成自身；
- $\Sigma=\mathrm{diag}(\sigma_1,\sigma_2)$ 把圆拉成半轴 $\sigma_1\ge\sigma_2$ 的椭圆；
- $U$ 把椭圆旋转/嵌入到 $\mathbb{R}^n$ 的运动平面里。

所以**半轴 = $M$ 的奇异值**：$a=\sigma_1,\ b=\sigma_2$，且 $\sigma_i^2=\lambda_i(M^{\mathsf T}M)$。

### 2.5.2 2×2 特征值闭式

$G=\begin{pmatrix}p&q\\q&r\end{pmatrix}$ 的特征方程：

$$
\lambda^2-(p+r)\lambda+(pr-q^2)=0
\ \Longrightarrow\
\lambda_\pm=\frac{p+r\pm\sqrt{(p-r)^2+4q^2}}{2}.
$$

（判别式 $(p+r)^2-4(pr-q^2)=(p-r)^2+4q^2\ge 0$，保证实特征值——对称矩阵必然如此。）

$$
\boxed{\ a=\sqrt{\lambda_+},\qquad b=\sqrt{\lambda_-}\ }
$$

代码 `semi_axes()`（`rotor.py:208-216`）逐项实现，并对浮点噪声导致的
$b^2<0$ 截断为 0（退化线段）。`amplitude()` 返回 $a=\sigma_1$，
它是反编译排序键（第六章）：椭圆上任意点到中心距离 $\le a$，长轴端点取等。

**径向极值视角**（测试 `test_semi_axes_match_radial_extremes` 用 20001 个采样点验证）：

$$
|R-\text{center}|^2=z^{\mathsf T}Gz
$$

是 Rayleigh 商，在 $|z|=1$ 上最大值 $\lambda_+$、最小值 $\lambda_-$，
故 $a,b$ 也是轨迹到中心距离的最大/最小值。两种视角（SVD / Rayleigh）一致。

## 2.6 面积：两条独立推导

$$
\boxed{\ \text{Area}=\pi\,|u\wedge v|=\pi ab\ },\qquad
|u\wedge v|=\sqrt{|u|^2|v|^2-(u\cdot v)^2}=\sqrt{pr-q^2}.
$$

**推导一（线性映射的行列式）**：椭圆是单位圆的线性像，面积放大倍数 =
$|\det M|$（2D）或更一般地 $\sqrt{\det M^{\mathsf T}M}$（任意 $n$，Gram 行列式）。
单位圆面积 $\pi$，故

$$
\text{Area}=\pi\sqrt{pr-q^2}=\pi|u\wedge v|.
$$

又 $\lambda_+\lambda_-=\det G=pr-q^2$，故 $\pi ab=\pi\sqrt{\lambda_+\lambda_-}=\pi|u\wedge v|$，自洽。∎

其中 $|u\wedge v|^2=|u|^2|v|^2-(u\cdot v)^2$ 是 **Lagrange 恒等式**
（外积模长平方 = Gram 行列式），在任意维数成立——这是 `wedge_norm()`
（`rotor.py:204-206`）不用叉积（叉积只在 3D 有定义）而用 Gram 行列式的原因。

**推导二（Green 定理）**：$\text{Area}=\frac12\oint(x\,dy-y\,dx)$。
代入 $x=u_x c+v_x s,\ y=u_y c+v_y s$，$dx=(-u_x s+v_x c)d\theta,\ dy=(-u_y s+v_y c)d\theta$：

$$
\begin{aligned}
x\,dy-y\,dx
&=\big[(u_x c+v_x s)(-u_y s+v_y c)-(u_y c+v_y s)(-u_x s+v_x c)\big]d\theta\\
&=\big[u_xv_y(c^2+s^2)-u_yv_x(c^2+s^2)\big]d\theta
 =(u_xv_y-u_yv_x)\,d\theta=(u\wedge v)\,d\theta.
\end{aligned}
$$

积分 $\frac12\int_0^{2\pi}(u\wedge v)d\theta=\pi(u\wedge v)$，取绝对值即得。∎
（交叉项 $u_xu_y,\ v_xv_y$ 全部抵消——面积只依赖外积，与"圆被怎样拉伸"无关。）

代码 `area()`（`rotor.py:222-224`）= $\pi\cdot$`wedge_norm()`。
注意面积与 center 无关（平移不变），与 $\omega$ 无关（频率只改变跑多快，不改变轨迹形状）。

## 2.7 速度、加速度与向心解释

对 $\theta=\omega t$ 逐次求导（链式法则，$d=1$）：

$$
\boxed{\ \dot R(t)=\omega(-u\sin\theta+v\cos\theta)\ },\qquad
\boxed{\ \ddot R(t)=-\omega^2(u\cos\theta+v\sin\theta)=-\omega^2\big(R(t)-\text{center}\big)\ }.
$$

代码：`velocity`（`rotor.py:140-148`）、`acceleration`（`rotor.py:150-158`）。
二者都先 `_require_single` 拒绝多频原子——多参数时"速度"无定义，要用偏导数：

$$
\frac{\partial R}{\partial t_j}=\omega_j(-u\sin\theta+v\cos\theta)
\qquad\text{（`partial(t, axis)`，rotor.py:160-169，任意 }d\text{）}.
$$

**向心解释**：加速度永远指向 center（减去 center 后与位移成正比、反向）。
这正是 ODE $R''=-\omega^2 R$ 的几何化身：原子在以 center 为原点的坐标系里永远"被拉回原点"。
物理上这是**各向同性谐振子**（胡克力 $F=-kx$，$\omega=\sqrt{k/m}$）。
与万有引力 Kepler 问题不同：谐振子的椭圆轨道以力心为**中心**，
Kepler 椭圆以力心为**焦点**——两者都是"中心力下的闭合椭圆"，但力的规律不同（$-r$ vs $-1/r^2$）。

**速率**（`speed`，`rotor.py:171-180`）：

$$
|\dot R(t)|=|\omega|\cdot|-u\sin\theta+v\cos\theta|.
$$

代码取 $|\omega|$（`abs`）：负频率反转方向但不改变速率大小。

## 2.8 守恒律：能量、角动量、面积速度（知识点延伸）

原子运动有三个沿轨迹守恒的量，全部可闭式验证（数值实验见第十一章第 3 组）：

**（1）能量**

$$
E=\tfrac12|\dot R|^2+\tfrac12\omega^2|R-\text{center}|^2.
$$

求导：$\dot E=\dot R\cdot\ddot R+\omega^2(R-\text{center})\cdot\dot R
=\dot R\cdot(-\omega^2(R-\text{center}))+\omega^2(R-\text{center})\cdot\dot R=0$。

代入闭式：$|\dot R|^2=\omega^2(|u|^2s^2+|v|^2c^2-2q\,sc)$，
$\omega^2|R|^2=\omega^2(|u|^2c^2+|v|^2s^2+2q\,sc)$，相加交叉项抵消：

$$
\boxed{\ E=\tfrac12\omega^2(|u|^2+|v|^2)=\tfrac12\omega^2(a^2+b^2)\ }\quad\text{（常数）}.
$$

**（2）角动量（2D 外积 / 任意维的面积 bivector）**

$$
L=(R-\text{center})\wedge\dot R.
$$

求导：$\dot L=\dot R\wedge\dot R+(R-\text{center})\wedge\ddot R
=0+(R-\text{center})\wedge(-\omega^2(R-\text{center}))=0$（自外积为零）。

代入：$L=(u c+v s)\wedge\omega(-u s+v c)=\omega(c^2+s^2)(u\wedge v)=\omega(u\wedge v)$，

$$
\boxed{\ |L|=|\omega|\,|u\wedge v|=|\omega|\,ab\ }\quad\text{（常数）}.
$$

**（3）面积速度（Kepler 第二定律的谐振子版）**

$$
\frac{dA}{dt}=\tfrac12|L|=\tfrac12|\omega|\,ab=\text{const}.
$$

位置矢量扫过面积的速率恒定——这正是 Kepler 第二定律的形式，
但它对**任何中心力**都成立（角动量守恒的几何推论），不限于引力。
一个周期 $T=2\pi/|\omega|$ 扫过总面积 $\frac12|\omega|ab\cdot\frac{2\pi}{|\omega|}=\pi ab$，与 2.6 一致。

**验证数据**（`MotionRotor([1.3,-0.2],[0.4,1.7],2.5)`，7 个时刻）：
能量波动 $7.1\times10^{-15}$，角动量波动 $2.7\times10^{-15}$（浮点精度），
理论值 $E=14.9375$、$|L|=5.725$ 完全吻合。

## 2.9 闭式曲率：完整推导与一处重要勘误

### 2.9.1 通用曲率公式（任意维）

对正则曲线（$|\dot R|\neq 0$），曲率定义为切向方向对弧长的变化率：
$\kappa=\left|\frac{d\hat T}{ds}\right|$，其中 $\hat T=\dot R/|\dot R|$，$ds=|\dot R|dt$。

把加速度分解为切向 + 法向：$\ddot R=a_T\hat T+a_N\hat n$。
由 $\frac{d\hat T}{dt}=\frac{\ddot R}{|\dot R|}-\frac{\dot R(\dot R\cdot\ddot R)}{|\dot R|^3}
=\frac{a_N}{|\dot R|}\hat n$，得

$$
\kappa=\frac{|a_N|}{|\dot R|^2},\qquad
|a_N|^2=|\ddot R|^2-\frac{(\dot R\cdot\ddot R)^2}{|\dot R|^2}.
$$

整理并用 Lagrange 恒等式：

$$
\boxed{\ \kappa=\frac{\sqrt{|\dot R|^2|\ddot R|^2-(\dot R\cdot\ddot R)^2}}{|\dot R|^3}
=\frac{|\dot R\wedge\ddot R|}{|\dot R|^3}\ }.
$$

这个形式**不含坐标、不含叉积**，任意维数可用——组合曲率（3.2）直接用它。

### 2.9.2 原子的曲率：ω³ 完全抵消

记 $T=-u s+v c$（切向因子），$P=u c+v s$（位移因子），则
$\dot R=\omega T$，$\ddot R=-\omega^2 P$。

**分子**：$\dot R\wedge\ddot R=-\omega^3\,T\wedge P$。展开外积
（双线性、反对称：$u\wedge u=v\wedge v=0$，$v\wedge u=-u\wedge v$）：

$$
\begin{aligned}
T\wedge P&=(-u s+v c)\wedge(u c+v s)\\
&=-sc\,(u\wedge u)-s^2(u\wedge v)+c^2(v\wedge u)+cs\,(v\wedge v)\\
&=-(s^2+c^2)(u\wedge v)=-(u\wedge v).
\end{aligned}
$$

故 $|\dot R\wedge\ddot R|=|\omega|^3|u\wedge v|$。

**分母**：$|\dot R|^3=|\omega|^3|T|^3$。

**$\omega^3$ 抵消**：

$$
\boxed{\ \kappa(\theta)=\frac{|u\wedge v|}{|-u\sin\theta+v\cos\theta|^3}\ }.
$$

曲率与频率无关——频率只改变运动快慢，不改变轨迹弯曲程度（几何不变量）。

### 2.9.3 ⚠️ 勘误：分母不是 |u cosθ − v sinθ|

`rotor.py:183-186` 的注释与 README §五、旧笔记 §3.3 把分母写成
$|u\cos\theta-v\sin\theta|$，并声称它与 $|-u\sin\theta+v\cos\theta|$ 模长相等。
**这是错的**，两者一般不相等。

**数值反例**（已运行验证）：`ellipse(2.0, 0.5)`，$\theta=\pi/2$：

- 正确切向模长 $|-u\sin\theta+v\cos\theta|=|(0,-2)|=2$；
- 注释公式 $|u\cos\theta-v\sin\theta|=|(0,-0.5)|=0.5$。

若按注释公式计算，$\kappa(\pi/2)=1/0.5^3=8$，而真实曲率是 $1/2^3=0.125$——差 64 倍。

**代码本身是正确的**：`curvature()`（`rotor.py:182-193`）实际计算的是
`tangent = cos(θ)·v − sin(θ)·u`，即 $T=-u s+v c$，与通用公式一致。
数值对拍（随机原子，$\omega=2.5$，$t=0.37$）：代码曲率 = 通用公式曲率 = 0.7887928489614833，
完全相等。**错的只是注释里的等价改写，不是实现。**

**正确的等价改写**：注意 $T(\theta)=P(\theta+\pi/2)$
（$\cos(\theta+\pi/2)=-\sin\theta$，$\sin(\theta+\pi/2)=\cos\theta$），所以

$$
\kappa(\theta)=\frac{|u\wedge v|}{|R(\theta+\pi/2)-\text{center}|^3},
$$

即分母是"相位超前四分之一周期处的径向距离"的立方。这才是那个注释想表达的正确版本。

### 2.9.4 曲率极值的位置（旧笔记写反了，此处更正）

对轴对齐椭圆 $u=(a,0),\ v=(0,b)$（$a>b$）：$|u\wedge v|=ab$，
$|T|^2=a^2s^2+b^2c^2$。

| 位置 | $\theta$ | $\|T\|$ | 速率 $\|\dot R\|$ | 曲率 $\kappa$ |
|---|---|---|---|---|
| **长轴端点** $(\pm a,0)$ | $0,\pi$ | $b$（最小） | $|\omega|b$（最慢） | $ab/b^3=\boxed{a/b^2}$（**最大**） |
| **短轴端点** $(0,\pm b)$ | $\pi/2,3\pi/2$ | $a$（最大） | $|\omega|a$（最快） | $ab/a^3=\boxed{b/a^2}$（**最小**） |

**验证数据**：`ellipse(2,0.5)`：$\kappa(0)=8=a/b^2$，$\kappa(\pi/2)=0.125=b/a^2$；
速率 $\mathrm{speed}(0)=0.5$，$\mathrm{speed}(\pi/2)=2$。
测试 `test_curvature_circle_and_ellipse` 也断言 $\kappa(0)=2/0.5^2=8$。

直觉：椭圆在长轴端点"最尖"（弯曲最厉害），在短轴端点"最平"。
物体经过长轴端点时最慢、短轴端点时最快（与面积速度守恒一致：
近心点慢？不——谐振子里长轴端点离中心远，角动量守恒 $|L|=|r||v_\perp|$，
$r$ 大则横向速度小）。旧笔记 §3.3 "分母在短轴端点最小 → 曲率最大 $a/b^2$"
把位置说反了，数值与测试都支持上表。

圆是 $a=b$ 的特例：$\kappa\equiv 1/a$ 常数（测试：`circle(3,2)` 曲率恒为 $1/3$，
与 $\omega=2$ 无关——再次印证 $\omega$ 抵消）。

### 2.9.5 数值稳定性

`curvature` 把切向模长钳到 $\ge 10^{-300}$（`rotor.py:192`）防止除零；
线段原子 $|u\wedge v|=0$，曲率恒 0（直线不弯曲），公式自动给出 0，无需特判。
组合曲率同样钳位（`composition.py:107-109`），并对 $|v|^2|a|^2-(v\cdot a)^2$
的浮点负值截断为 0。

## 2.10 弧长：为什么没有闭式

$$
s(t)=\int_0^t|\dot R(\tau)|d\tau
=|\omega|\int_0^t\sqrt{|u|^2\sin^2\omega\tau+|v|^2\cos^2\omega\tau-2q\sin\omega\tau\cos\omega\tau}\,d\tau.
$$

轴对齐时化为 $\int\sqrt{a^2\sin^2+b^2\cos^2}\,d\theta$——**第二类椭圆积分**，
一般没有初等闭式（"椭圆积分"这个名字正来源于椭圆弧长）。
所以 `Curve.arc_length` 用梯形数值积分（第七章），这是模块里少数"必须数值"的地方，
与"几何量闭式"原则不冲突：位置/导数/曲率闭式，弧长积分本质超越。

## 2.11 代数结构

`MotionRotor` 支持的运算（`rotor.py:258-292`）：

| 运算 | 实现 | 数学 |
|---|---|---|
| `r1 + r2` | → `MotionComposition([r1,r2])` | 叠加升级为组合 |
| `r + comp` | → `MotionComposition([r]+comp.rotors, comp.offset)` | 同上 |
| `s * r` | `MotionRotor(s·u, s·v, ω, s·center)` | 数乘：轨迹相似放大 $s$ 倍 |
| `-r` | `MotionRotor(−u,−v,ω,−center)` | 中心对称 |
| `r1 - r2` | `r1 + (-r2)` | 减法 |
| `sum([...])` | `__radd__(0)` 返回自身 | 支持内置 `sum` |
| `r1 == r2` | 四个数组 `np.array_equal` 精确相等 | 逐分量严格相等 |

**有意不提供 `__hash__`**（`rotor.py:294` 注释）：浮点相等与哈希无法自洽
（旧 `Rotor2D` 用 `round(x,10)` + `phase % 2π` 做哈希，踩过"相等但哈希不同"的坑）。
Python 中定义 `__eq__` 而不定义 `__hash__` 会自动使对象不可哈希——这是刻意选择。

数乘保持频率不变：$s\cdot R(t)$ 仍满足同一 ODE（线性齐次），
半轴、面积按 $|s|,s^2$ 缩放，曲率按 $1/|s|$ 缩放。

## 2.12 API 速查（rotor.py）

| 成员 | 签名/返回 | 说明 |
|---|---|---|
| `MotionRotor(u,v,frequency=1,center=None)` | 构造 | $u,v\in\mathbb{R}^n$；frequency 标量或 $\mathbb{R}^d$ |
| `dim` / `param_dim` | int | $n$ / $d$ |
| `frequency` | float | 仅 $d=1$，否则报错 |
| `evaluate(t)` / `__call__` | (n,) 或 (B,n) | $R(t)$ |
| `velocity(t)` / `acceleration(t)` | 同上 | 仅 $d=1$ |
| `partial(t,axis)` | 同上 | 任意 $d$ 的偏导 |
| `speed(t)` / `curvature(t)` | (B,) | 仅 $d=1$ |
| `gram()` | (2,2) | $M^{\mathsf T}M$ |
| `wedge_norm()` | float | $\|u\wedge v\|$ |
| `semi_axes()` | (a,b) | $a\ge b\ge 0$ |
| `amplitude()` | float | $a=\sigma_1$ |
| `area()` | float | $\pi ab$ |
| `is_circular(rtol)` / `is_segment(rtol)` | bool | 相对容差判定 |
| `plane_basis()` | (e1,e2\|None) | 运动平面正交基 |
| `curve(t0,t1)` / `trim(t0,t1)` | Curve / Arc | 转类型系统 |

---

# 三、叠加 MotionComposition（composition.py）

## 3.1 定义：加法叠加，不是变换复合

$$
\boxed{\ \gamma(t)=\text{offset}+\sum_{k=1}^{N}R_k(t)\ },\qquad
R_k(t)=\text{center}_k+u_k\cos(\omega_k\cdot t)+v_k\sin(\omega_k\cdot t).
$$

这是 **Fourier 的线性叠加原理**：每个原子独立运动，位置矢量相加。
几何图像就是"本轮链"（epicycles）：大椭圆上套小椭圆、小椭圆上套更小的椭圆，
笔尖在最末端画出复杂曲线（托勒密本轮-均轮体系的现代版，见 9.3 / 10.2）。

**不是**变换复合 $R_1\circ R_2$：复合会引入非线性（旋转作用于旋转），
叠加保持线性——这正是所有闭式导数得以成立的根本原因。

构造约束（`composition.py:25-44`）：至少一个原子；全部同 $n$ 同 $d$；
offset 形状 $(n,)$。支持 `len / iter / [idx]` 容器协议。

## 3.2 组合的速度、加速度、曲率：全闭式

微分是线性算子，对有限和可分配：

$$
\dot\gamma=\sum_k\dot R_k,\qquad \ddot\gamma=\sum_k\ddot R_k.
$$

代码（`composition.py:79-97`）就是逐项相加，没有任何数值微分。
曲率直接套 2.9.1 的通用公式（`composition.py:99-109`）：

$$
\kappa=\frac{\sqrt{|\dot\gamma|^2|\ddot\gamma|^2-(\dot\gamma\cdot\ddot\gamma)^2}}{|\dot\gamma|^3}.
$$

**为什么组合曲率不能像原子那样"ω 抵消"**：不同原子频率不同，
分子分母的 $\omega$ 因子无法整体提取，只能保留通用形式。
但它仍然**闭式**——因为 $\dot\gamma,\ddot\gamma$ 本身闭式。
测试 `test_analytic_curvature_vs_numeric` 用中心差分对拍（rtol=1e-3），验证一致。

多频组合（$d>1$）没有"曲率"概念（曲率是曲线属性），
`_require_single` 会拒绝；偏导数用 `partial(t,axis)` 逐项相加（`composition.py:93-97`）。

## 3.3 频率矩阵与谱

| 方法 | 返回 | 数学 |
|---|---|---|
| `omega_matrix()` | (N,d) | $\Omega$，第 $k$ 行 = $\omega_k^{\mathsf T}$ |
| `frequencies()` | 排序去重 tuple 列表 | 按 `round(w,12)` 去重（注意：12 位舍入） |
| `amplitudes()` | (N,) | 各原子 $\sigma_1$ |
| `spectrum()` | [(ω,σ₁,是否圆)] 按振幅降序 | 谱表 |

`frequencies()` 的 12 位舍入只用于"显示去重"；
`simplify()` 的合并键是**精确** tuple（`r.w.tolist()`，无舍入）——
两者语义不同：前者宽容归类，后者严格合并（见 3.5）。

## 3.4 频率结构接口

`frequency_rank / is_closed / period / period_lattice`（`composition.py:136-154`）
全部委托给 `analysis` 层（第四章）：

- $d=1$：`period()` 返回最小正周期或 None；`is_closed()` = period 非 None。
- $d>1$：`period_lattice()` 返回周期向量或 None；`is_closed()` = lattice 非 None。
- 默认 `rel_tol=1e-9, max_den=4096`。

## 3.5 simplify：同频精确合并

**定理**：频率相同的原子可以无损合并为一个。

$$
(u_1c+v_1s)+(u_2c+v_2s)=(u_1+u_2)c+(v_1+v_2)s.
$$

因为 $\cos\theta,\sin\theta$ 是同一个 $\theta=\omega t$，分配律直接成立。
center 与 offset 也相加。代码（`composition.py:156-169`）按精确 $\omega$ tuple 分桶，
桶内 $u,v,\text{center}$ 累加，保持首次出现顺序。

**不丢信息**：合并前后对任意 $t$ 逐点相等（测试 `test_simplify_merges_same_frequency`
断言 `comp(0.4)==combo(0.4)` 到 1e-12）。
合并后可能改变形状类型：两个同频圆合并一般是椭圆
（$u_1+u_2$ 与 $v_1+v_2$ 不再保证等长正交）——这是 Fourier 系数相加的几何版。

## 3.6 canonical：负频率翻正（规范形）

**恒等式**：$(u,v,\omega)$ 与 $(u,-v,-\omega)$ 生成**同一条参数曲线**：

$$
u\cos(-\omega t)+(-v)\sin(-\omega t)=u\cos\omega t+v\sin\omega t.
$$

（$\cos$ 偶、$\sin$ 奇，两个负号抵消。）

所以任何 $\omega<0$ 的原子都可以翻成正频率而不改变轨迹
（`composition.py:171-184`）：`canonical()` 对 $d=1$ 把负频项改写为
$(u,-v,-\omega)$，再 `simplify()` 合并同频。

**Fourier 语言**：这相当于"把负频率系数并入正频率"。
注意它**不**保持旋转方向语义——翻正后 $v$ 变号，原子的"转向"信息被重新编码进 $(u,v)$；
轨迹作为点集与参数化都完全不变（测试 `test_canonical_flips_negative_frequency`
断言逐点相等到 1e-12，且所有 $\omega>0$；本文数值实验最大偏差 0.0）。

规范形 + 同频合并使谱表示趋向唯一：正频率、每频一个原子。
（完全唯一还需固定相位 convention，模块未做——留白。）

## 3.7 代数与类型转换

- `comp + rotor / comp + comp`：拼接原子列表，offset 相加；维数/参数维数必须一致
  （`composition.py:222-229`）。
- `s * comp`：每个原子数乘，offset 数乘。
- `comp.curve(t0=0,t1=None)`：默认 $t_1$ = 最小正周期（$d=1$ 闭合时），否则 $2\pi$；
  返回 `Curve`，附带解析 velocity/curvature 函数（$d=1$ 时）。
- `comp.trim(t0,t1)`：先建 Curve 再切段，返回 `Arc`（第七章）。

---

# 四、频率结构 analysis（analysis.py）

这一层回答：**曲线闭合吗？最小周期是多少？多参数时周期"格"长什么样？
频率在有理数域上张成几维？** 它取代了旧模块
`Fraction(ratio).limit_denominator(1000)` + `lcm < 10000` 的经验阈值。

## 4.1 闭合定理

**定理**：设 $\gamma(t)=\sum_k R_k(t)$，各 $\omega_k\neq 0$ 互不相同，原子非零。
则 $\gamma$ 是周期曲线（存在 $T>0$ 使 $\gamma(t+T)=\gamma(t)$ 对所有 $t$）
当且仅当**所有频率比 $\omega_j/\omega_k$ 都是有理数**。

**证明**：

*充分性*：若 $\omega_k=\omega_{\max}\cdot q_k$，$q_k\in\mathbb{Q}$，
取 $g=\gcd_k q_k$（分数 gcd，4.4），$T=2\pi/(\omega_{\max}g)$，
则 $\omega_k T=2\pi q_k/g\in 2\pi\mathbb{Z}$（$g$ 整除每个 $q_k$），
每个原子各自回归原位，叠加自然闭合。

*必要性*：$\gamma(t+T)-\gamma(t)=0$ 展开成 $\{e^{\pm i\omega_k t}\}$ 的线性组合。
不同频率的复指数函数在 $\mathbb{R}$ 上线性无关（它们是加法群 $\mathbb{R}$ 的不同特征标；
可用 Vandermonde 型论证或求导取 $t=0$ 证明）。
故每个频率的系数必须为零：对非零原子，$(e^{i\omega_k T}-1)=0$，
即 $\omega_k T\in 2\pi\mathbb{Z}$。于是 $\omega_j/\omega_k=(\omega_j T)/(\omega_k T)\in\mathbb{Q}$。∎

**无理频率比会发生什么**：轨道永不闭合。若只有一个无理比（如 $1:\sqrt2$），
运动是**概周期**的（Bohr almost periodic）；在环面视角下轨道稠密缠绕
（无理流），永远不重复但任意接近任何先前状态。
模块对这种情形返回 `None`，"交给概周期理论，而不是硬塞进 Q-rank 框架"
（`analysis.py:160-162` 注释）。

## 4.2 snap：相对容差的有理化

```python
def snap(x, rel_tol=1e-9, max_den=4096):
    if x == 0: return Fraction(0)
    frac = Fraction(x).limit_denominator(max_den)
    if abs(float(frac) - x) <= rel_tol * abs(x):
        return frac
    return None
```
（`analysis.py:28-40`）

### 4.2.1 limit_denominator 的数学：连分数最佳逼近

`Fraction(x).limit_denominator(N)` 返回分母 $\le N$ 的**最佳有理逼近**，
算法基于 $x$ 的连分数展开 $x=[a_0;a_1,a_2,\dots]$：
渐近分数 $p_n/q_n$ 是"第二类最佳逼近"（对任意 $q<q_{n+1}$，
$|qx-p|\ge|q_nx-p_n|$），并在相邻渐近分数间插入半渐近分数取分母受限时的最优者。

关键定理（连分数逼近误差）：$\left|x-\frac{p_n}{q_n}\right|<\frac{1}{q_nq_{n+1}}$，
且对无理数有无穷多个 $p/q$ 满足 $|x-p/q|<1/(\sqrt5\,q^2)$（Hurwitz）。
反过来，**分母受限时逼近误差有下界**——这保证 snap 不会把无理数误判为有理数。

### 4.2.2 √2 的严格下界（旧笔记数值不准确，此处给出严格版）

对 $\sqrt2$ 和任意整数 $p,q$（$q>0$）：

$$
\left|\sqrt2-\frac pq\right|
=\frac{|2q^2-p^2|}{q^2(\sqrt2+p/q)}\ge\frac{1}{q^2(\sqrt2+p/q)},
$$

因为 $2q^2-p^2$ 是非零整数（$\sqrt2$ 无理），绝对值 $\ge 1$。
当 $p/q$ 接近 $\sqrt2$ 时分母 $\le 3q^2$，故

$$
\left|\sqrt2-\frac pq\right|\ge\frac{1}{3q^2}\ge\frac{1}{3\cdot4096^2}\approx2.1\times10^{-8}
\quad\text{（绝对误差）},
$$

相对误差 $\ge 2.1\times10^{-8}/\sqrt2\approx1.5\times10^{-8}>10^{-9}$。
所以 `snap(√2)` 必然返回 None——**不是运气，是数论保证**。

**实测**：`limit_denominator(4096)` 给出的最佳逼近是 $4756/3363$
（半渐近分数），相对误差 $4.42\times10^{-8}$，与下界一致，远超容差 → None。✓
（旧笔记写"最佳逼近误差 $\gtrsim2\times10^{-8}$"，数值与推导都不够准确，以上为严格版。）

### 4.2.3 为什么相对容差是关键修复

**案例**：$x=7000.0000001$（浮点噪声污染的整数频率）。

- `limit_denominator(4096)` → $7000$；绝对误差 $10^{-7}$。
- 旧绝对容差 $10^{-8}$：$10^{-7}>10^{-8}$ → 误判"非有理" → 误判不闭合。
- 新相对容差：$10^{-7}/7000\approx1.43\times10^{-11}<10^{-9}$ → 正确判为整数 7000。✓

**实测**：`snap(7000.0000001)=7000`，`closure_period([1, 7000.0000001])=2π`。✓

相对容差的本质：**浮点误差随数量级缩放**（IEEE754 相对精度 ~$10^{-16}$），
判定阈值也应随数量级缩放。绝对容差在大频率处过严、在小频率处过松。

## 4.3 两段式比值判定 _ratios

```python
ref = max(|ω_k|)
for f in |ω_k|:
    q = snap(f/ref)                 # 第一段：直接 snap 比值
    if q is None:
        qf, rf = snap(f), snap(ref) # 第二段：分别 snap 再相除
        if qf is None or rf is None: return None
        q = qf/rf
    out.append(q)
```
（`analysis.py:56-77`）

**第一段处理"单独无理但比例有理"**：$\omega=\{\pi,2\pi\}$。
两者各自都是无理数（`snap(π)` 失败），但比值 $\pi/(2\pi)=1/2$ 是精确有理数。
先 snap 比值 → $1/2$ 成功 → 闭合，$T=2\pi/(2\pi\cdot\frac12)=2$。
**实测**：`closure_period([π,2π])=2.0`。✓
旧模块逐频率 snap 会在这里失败——这是第一段存在的理由。

**第二段处理"比值分母超上限"**：$\omega=\{1, 7000.0000001\}$。
比值 $f/\mathrm{ref}=1/7000.0000001\approx1.42857\times10^{-4}$，
其最佳有理逼近 $1/7000$ 的分母 $7000>4096$ → 第一段 `snap(ratio)` 失败！
第二段分别 snap：`snap(1)=1`，`snap(7000.0000001)=7000`（相对容差通过），
相除得精确 `Fraction(1,7000)`——**Fraction 运算没有分母上限**，
上限只约束 snap 这一步。于是 $g=\gcd(1,1/7000)=1/7000$，
$T=2\pi/(7000\cdot\frac1{7000})=2\pi$。✓

（旧笔记 §5.2 把第二段动机写成"7000/1 的比值分母是 1，直接 snap 本来就该成功"，
方向弄反了：比值是**小/大** = 1/7000，分母 7000 超上限才需要第二段。以上为正确版本。）

**两段之后全用精确 Fraction**：后续 gcd、周期计算不再有浮点阈值。

## 4.4 分数 gcd 与最小正周期

### 4.4.1 分数最大公约数

$$
\boxed{\ \gcd\!\left(\frac ab,\frac cd\right)=\frac{\gcd(a,c)}{\mathrm{lcm}(b,d)}\ }
\qquad\text{（`fraction_gcd`，analysis.py:43-53）}.
$$

**验证整除性**：$\frac{a/b}{g}=\frac{a\cdot\mathrm{lcm}(b,d)}{b\cdot\gcd(a,c)}
=\frac{a}{\gcd(a,c)}\cdot\frac{\mathrm{lcm}(b,d)}{b}\in\mathbb{Z}$，同理对 $c/d$。
**最大性**：任何公因子 $h$ 必须满足 $a/b=h\cdot m,\ c/d=h\cdot n$（$m,n\in\mathbb{Z}$），
通分后分子被 $\gcd(a,c)$ 约束、分母被 $\mathrm{lcm}(b,d)$ 约束，故 $h\le g$（分数意义）。
零的处理：$\gcd(0,x)=|x|$。

### 4.4.2 周期公式

$$
\boxed{\ T=\frac{2\pi}{\omega_{\max}\cdot g},\qquad g=\gcd_k\frac{|\omega_k|}{\omega_{\max}}\ }.
$$

**最小性证明**：$T'$ 是周期 $\iff$ $\omega_k T'\in2\pi\mathbb{Z}$ 对所有 $k$
$\iff$ $q_k\cdot s\in\mathbb{Z}$ 对所有 $k$，其中 $s=\omega_{\max}T'/2\pi$。
使所有 $q_k s$ 为整数的最小正 $s$ 恰为 $1/g$（分数 gcd 的定义性质），
故最小 $T'=2\pi/(\omega_{\max}g)$。∎

**算例**（测试 `test_period_cases` 覆盖）：

| 频率 | 比值（相对 max） | $g$ | $T$ |
|---|---|---|---|
| $\{1,7\}$ | $\{1/7,1\}$ | $1/7$ | $2\pi/(7\cdot\frac17)=2\pi$ |
| $\{2,4\}$ | $\{1/2,1\}$ | $1/2$ | $2\pi/(4\cdot\frac12)=\pi$ |
| $\{1,1.5\}$ | $\{2/3,1\}$ | $1/3$ | $2\pi/(1.5\cdot\frac13)=4\pi$ |
| $\{\pi,2\pi\}$ | $\{1/2,1\}$ | $1/2$ | $2\pi/(2\pi\cdot\frac12)=2$ |

全零频率兜底返回 $2\pi$（静止不构成原子，仅防御）。

## 4.5 周期格（d > 1）

### 4.5.1 定义

频率为向量时，周期从一个数推广成一个**格**（lattice）：

$$
\Lambda=\{T\in\mathbb{R}^d:\ \omega_k\cdot T\in2\pi\mathbb{Z},\ \forall k\}
=\{T:\ \Omega T\in2\pi\mathbb{Z}^N\}.
$$

$\Lambda$ 是 $\mathbb{R}^d$ 的加法子群；闭合（格非平凡）时它是离散格，
商空间 $\mathbb{R}^d/\Lambda$ 是环面——参数曲面自然定义在环面上。

### 4.5.2 实现：矩形格候选 + 后验验证

`period_lattice`（`analysis.py:98-129`）：

1. $d=1$ 退化为 `closure_period`，返回 `(T,)`。
2. 对每个参数方向 $j$，取 $\Omega$ 第 $j$ 列的非零频率，按一维方法求公共周期 $T_j$。
   该列全零 → 参数 $j$ 完全不影响运动 → 返回 None（退化方向）。
3. 组成矩形候选 $T=(T_1,\dots,T_d)$，**后验验证**：

$$
\left|\frac{(\Omega T)_k}{2\pi}-\mathrm{round}\frac{(\Omega T)_k}{2\pi}\right|
\le10^{-7}\big(1+|(\Omega T)_k/2\pi|\big)\quad\forall k.
$$

全部通过才返回 tuple，否则 None（"不给错答案"）。

**数学注记**：若每列各自闭合，则 $\omega_{kj}T_j\in2\pi\mathbb{Z}$ 逐列成立，
求和 $(\Omega T)_k=\sum_j\omega_{kj}T_j\in2\pi\mathbb{Z}$ **自动**成立——
所以验证主要是浮点安全网；返回 None 的实际触发点是"某列全零 / 某列频率比无理 / 浮点残差超限"。

**诚实的局限**：返回的是一个**可用的矩形周期向量**，不一定是格的**基本基**
（最小基本域）。例如 $\Omega=\begin{pmatrix}1&1\\1&-1\end{pmatrix}$ 的真实格基是
$(\pi,\pi),(\pi,-\pi)$，矩形候选 $(2\pi,2\pi)$ 是合法周期但指标为 2 的子格。
求完整格基需要 **Smith 标准形**（整数矩阵对角化 $\Omega=U D V$，$U,V$ 幺模），
README §十明确列为"刻意留白"。对采样/绘图而言，一个合法周期矩形已足够覆盖整张曲面。

**实测**：`torus(3,1,5,7)` 的 $\Omega$ 行 = $(5,0),(5,7),(5,-7),(0,7)$，
返回 $(2\pi/5,\ 2\pi/7)$。✓（测试 `test_period_lattice_of_torus` 同。）

## 4.6 Q-rank：频率在有理数域上的秩

### 4.6.1 定义与意义

$$
\mathrm{rank}_{\mathbb{Q}}(\Omega)=\dim_{\mathbb{Q}}\mathrm{span}_{\mathbb{Q}}\{\omega_1,\dots,\omega_N\}
\quad\text{（把每个 }\omega_k\in\mathbb{R}^d\text{ 看作 }\mathbb{Q}\text{-向量）}.
$$

- $d=1$ 且所有频率**各自有理**时：闭合 $\iff$ rank = 1
  （所有频率是一个有理数的整数倍 → 公共周期存在）。
- $d>1$：rank 检测**参数退化**。若所有 $\omega$ 行共线（rank 1），
  则 $\theta_k=q_k(\omega_0\cdot t)$，运动只依赖参数的一个线性组合 →
  像至多是一维曲线，"曲面塌成曲线"（测试 `test_rank_detects_degenerate_surface`：
  $\omega=(2,0),(4,0)$ → rank 1）。
- 存在超出容差的非有理频率 → 返回 None（概周期领域，Q-rank 不适用）。

### 4.6.2 算法：通分 + 无除法整数消元

`rational_rank`（`analysis.py:157-182`）：

1. 每个分量 `snap` 成 Fraction；任一失败 → None。
2. 通分：$D=\mathrm{lcm}(\text{所有分母})$，得整数矩阵 $A_{kj}=q_{kj}D$。
   乘以公共非零常数不改变 $\mathbb{Q}$-秩。
3. `_int_rank`（`analysis.py:132-154`）：高斯消元，但**全程整数**：

```python
g = gcd(|a|, |b|);  ar, br = a//g, b//g
row_r ← row_r·br − row_pivot·ar      # 消去主元列，无除法
```

每步用 gcd 约简后再交叉相乘，避免系数爆炸；Python 大整数精确，
**不引入任何浮点误差**。这是 Bareiss 式无除法消元的简化变体
（标准 Bareiss 还除以先前主元以保持系数最小，此处用 gcd 约简代替）。

**实测**：`rational_rank([[1,2],[2,4]])=1`，`rational_rank([[1,0],[0,1]])=2`。✓

### 4.6.3 ⚠️ closure 与 rational_rank 的适用域差异（重要细节）

两者 snap 策略不同：

- `closure_period` 用**比值**两段式 → 能处理 $\{\pi,2\pi\}$（单独无理、比例有理）。
- `rational_rank` 对**每个频率值本身** snap → $\pi$ 直接失败 → 返回 None。

**实测**：`closure_period([π,2π])=2.0`，但 `rational_rank([[π],[2π]])=None`。

这不是 bug，而是定义域不同：Q-rank 要求频率落在 $\mathbb{Q}$ 上，
$\pi\notin\mathbb{Q}$ 时该框架不适用（尽管曲线确实闭合，周期 2）。
文档与使用时必须区分："闭合"是几何事实，"Q-rank=1"是更强的算术条件。
旧笔记未点明这一差异，此处补充。

## 4.7 概周期展望（知识点延伸）

无理频率比的叠加是 Bohr 概周期函数：对任意 $\varepsilon>0$，
存在相对稠密的 $\varepsilon$-几乎周期集合。几何上，
两个无理比频率的圆叠加在环面 $\mathbb{T}^2$ 上给出稠密轨道（Kronecker 定理），
轨迹永不闭合但无限接近闭合。模块的态度是**诚实返回 None**，
而不是用大分母有理数硬凑一个"假周期"——这是 V0.3 相对旧实现的核心哲学升级。

---

# 五、构造器 construct（construct.py）

文件开篇的宣言（`construct.py:3-6`）：
**"这里没有一个'形状函数'在直接画点：圆、椭圆、环面、环面纽结全部是 MotionRotor 的叠加。
若某个形状必须另写一条公式，说明分层漏了东西。"**
这是检验架构正确性的试金石——所有形状都必须能还原为原子叠加。

## 5.1 circle：相位吸收的实现

```python
u = [r·cos φ, r·sin φ];  v = [-r·sin φ, r·cos φ]   # v = i·u
```
（`construct.py:20-24`）

由 2.2 的和角公式，$R(t)=r(\cos(\omega t+\varphi),\sin(\omega t+\varphi))$。
验证圆判据：$|u|=|v|=r$，$u\cdot v=-r^2\cos\varphi\sin\varphi+r^2\sin\varphi\cos\varphi=0$。✓
`is_circular()` 为真。负频率 $\omega<0$ 合法（顺时针）；测试
`test_circle_matches_legacy_rotor2d` 验证与旧 `Rotor2D(r,ω,φ)` 逐点等价到 1e-12。

## 5.2 ellipse：半轴 + 主轴旋转

```python
u = [a·cos α, a·sin α];  v = [-b·sin α, b·cos α]
```
（`construct.py:27-32`）

**推导**：标准椭圆 $(a\cos\theta,b\sin\theta)$ 整体旋转 $\alpha$：

$$
R_\alpha\begin{pmatrix}a\cos\theta\\ b\sin\theta\end{pmatrix}
=\begin{pmatrix}\cos\alpha&-\sin\alpha\\ \sin\alpha&\cos\alpha\end{pmatrix}
\begin{pmatrix}a\cos\theta\\ b\sin\theta\end{pmatrix}
=\underbrace{\begin{pmatrix}a\cos\alpha\\ a\sin\alpha\end{pmatrix}}_{u}\cos\theta
+\underbrace{\begin{pmatrix}-b\sin\alpha\\ b\cos\alpha\end{pmatrix}}_{v}\sin\theta.
$$

Gram 矩阵：$p=a^2,\ r=b^2,\ q=-ab\cos\alpha\sin\alpha+ab\sin\alpha\cos\alpha=0$。
故 $\lambda_\pm=\{a^2,b^2\}$，半轴恰为 $(a,b)$（$a\ge b$ 时），主轴方向 $\alpha$。✓
测试 `test_ellipse_lies_on_its_ellipse` 验证 $(x/2)^2+(y/0.5)^2=1$。

## 5.3 from_complex：椭圆 = 两个反向圆（核心恒等式）

### 5.3.1 合成公式

$$
C e^{i\theta}+D e^{-i\theta}=(C+D)\cos\theta+i(C-D)\sin\theta.
$$

**推导**：$e^{\pm i\theta}=\cos\theta\pm i\sin\theta$，

$$
C(\cos\theta+i\sin\theta)+D(\cos\theta-i\sin\theta)
=(C+D)\cos\theta+i(C-D)\sin\theta.\qquad\blacksquare
$$

与原子定义 $R=u\cos\theta+v\sin\theta$ 对照（复数 $\leftrightarrow$ 平面向量）：

$$
\boxed{\ u=C+D,\qquad v=i(C-D)\ }.
$$

代码 `from_complex(C,D,ω)`（`construct.py:51-66`）正是取实部虚部组装。
$D=0$ 时 $u=C,\ v=iC$ → 圆（`is_circular()` 真）。

### 5.3.2 半轴的显式公式：a = |C|+|D|, b = ||C|−|D||

**证明**（用迹与行列式，比逐分量展开干净）：

$$
\mathrm{tr}\,G=|u|^2+|v|^2=|C+D|^2+|C-D|^2=2(|C|^2+|D|^2)
$$

（平行四边形恒等式）。行列式：

$$
\det G=|u\wedge v|^2=\mathrm{Im}(\bar u v)^2.
$$

计算 $\bar u v=\overline{(C+D)}\cdot i(C-D)=i\big(|C|^2-|D|^2+\bar DC-C\bar D\big)$。
其中 $\bar DC-C\bar D=-2i\,\mathrm{Im}(C\bar D)$ 是纯虚数，乘 $i$ 后变实数；
故 $\mathrm{Im}(\bar uv)=|C|^2-|D|^2$，

$$
\det G=(|C|^2-|D|^2)^2.
$$

特征值：

$$
\lambda_\pm=\frac{\mathrm{tr}\pm\sqrt{\mathrm{tr}^2-4\det}}{2}
=|C|^2+|D|^2\pm\sqrt{4|C|^2|D|^2}=(|C|\pm|D|)^2.
$$

开方：

$$
\boxed{\ a=|C|+|D|,\qquad b=\big||C|-|D|\big|\ }.\qquad\blacksquare
$$

**特例**：
- $D=0$：$a=b=|C|$，圆（正向旋转）。
- $|C|=|D|$：$b=0$，**线段**——两个等幅反向圆合成一维振动
  （测试 `test_ellipse_is_two_counter_rotating_circles` 的退化方向）。
- $C=0$：$a=b=|D|$，圆（反向旋转）。

**转向判据**（知识点延伸）：$\det G$ 的符号信息在 $u\wedge v=\mathrm{Im}(\bar uv)=|C|^2-|D|^2$：
$|C|>|D|$ 时逆时针（正频主导），$|C|<|D|$ 时顺时针（负频主导），相等时退化为线段。
两个反向圆的"竞争"决定椭圆的扁率与转向。

**实测**：`from_complex(1.2+0.3j, 0.4-0.1j)`：半轴 $(1.6492422502,0.8246211251)$
$=|C|+|D|,\ ||C|-|D||$；$|u\wedge v|=1.36=|C|^2-|D|^2$。✓

### 5.3.3 逆变换（正编译）

由 $u=C+D,\ v=i(C-D)$ 解线性方程组：

$$
\boxed{\ C=\frac{u-iv}{2},\qquad D=\frac{u+iv}{2}\ }.
$$

（$u-iv=(C+D)-i\cdot i(C-D)=(C+D)+(C-D)=2C$。）
这正是 `plot_spectrum` 左图画 C/D 圆的公式（`plot.py:292-295`），
也是第六章反编译公式的代数来源。

### 5.3.4 椭圆主轴方向（补充公式）

设 $C=|C|e^{i\gamma},\ D=|D|e^{i\delta}$。当 $|C|\neq|D|$ 时，
长轴方向角为 $\frac{\gamma+\delta}{2}$（模 $\pi$）：
两个反向圆在相位"对齐"的时刻 $t^*$ 满足 $\gamma+\omega t^*=-(\delta-\omega t^*)\ (\mathrm{mod}\ 2\pi)$，
此刻两矢量同向叠加成长轴。短轴方向再转 $90^\circ$。
这解释了为什么 `ellipse(a,b,angle=α)` 的 $u,v$ 构造里 $\alpha$ 直接是主轴角。

## 5.4 torus：环面 = 4 个多频原子

### 5.4.1 标准环面参数化

环面（major radius $R$，minor radius $r$）的标准参数化：

$$
\gamma(u,v)=\big((R+r\cos qv)\cos pu,\ (R+r\cos qv)\sin pu,\ r\sin qv\big).
$$

$u$ 绕主轴（大圆），$v$ 绕管截面（小圆）；$p,q$ 是整数绕数。

### 5.4.2 拆成 4 个原子（积化和差）

关键恒等式（积化和差）：

$$
\cos A\cos B=\tfrac12[\cos(A+B)+\cos(A-B)],\qquad
\sin A\cos B=\tfrac12[\sin(A+B)+\sin(A-B)].
$$

把径向因子 $R+r\cos qv$ 乘进 $\cos pu,\sin pu$：

$$
\begin{aligned}
x&=R\cos pu+\tfrac r2\cos(pu+qv)+\tfrac r2\cos(pu-qv),\\
y&=R\sin pu+\tfrac r2\sin(pu+qv)+\tfrac r2\sin(pu-qv),\\
z&=r\sin qv.
\end{aligned}
$$

复数形式：$x+iy=Re^{ipu}+\frac r2e^{i(pu+qv)}+\frac r2e^{i(pu-qv)}$。
**每一项都是一个圆原子**（$|u|=|v|$、$u\perp v$），频率是向量：

| # | 运动 | $\omega$ | $u$ | $v$ | 类型 |
|---|---|---|---|---|---|
| 1 | 主圆 $Re^{ipu}$ | $(p,0)$ | $(R,0,0)$ | $(0,R,0)$ | 圆 |
| 2 | $\frac r2e^{i(pu+qv)}$ | $(p,q)$ | $(\frac r2,0,0)$ | $(0,\frac r2,0)$ | 圆 |
| 3 | $\frac r2e^{i(pu-qv)}$ | $(p,-q)$ | $(\frac r2,0,0)$ | $(0,\frac r2,0)$ | 圆 |
| 4 | $z=r\sin qv$ | $(0,q)$ | $(0,0,0)$ | $(0,0,r)$ | **退化转子**（$u=0$，线段振动） |

（`construct.py:69-87`。）原子 4 的 $u=0$ 在旧圆表示里无法表达——
$(u,v)$ 表示天然涵盖退化情形，无需特判（设计原则 4 的体现）。

**验证**：测试 `test_torus_surface_matches_closed_form` 对 7×5 网格逐点比对标准参数化，
误差 1e-12。✓ 本文数值实验 `ambient_volume(torus(3,1,2,3))=118.4352528=4\pi^2Rr`。✓

### 5.4.3 环面面积 = 4π²Rr（完整推导）

偏导数（用 `partial`）：

$$
\gamma_u=p\big(-(R+r\cos qv)\sin pu,\ (R+r\cos qv)\cos pu,\ 0\big),
$$
$$
\gamma_v=q\big(-r\sin qv\cos pu,\ -r\sin qv\sin pu,\ r\cos qv\big).
$$

叉积模长（计算略，用 $|a\times b|^2=|a|^2|b|^2-(a\cdot b)^2$）：

$$
|\gamma_u\times\gamma_v|=|pq|\,r\,(R+r\cos qv).
$$

（$R>r$ 时 $R+r\cos qv>0$ 恒成立。）在一个周期矩形
$u\in[0,2\pi/p],\ v\in[0,2\pi/q]$ 上积分：

$$
\text{Area}=\int_0^{2\pi/p}\!\!\int_0^{2\pi/q}pq\,r(R+r\cos qv)\,dv\,du
=pq\,r\cdot\frac{2\pi}{p}\cdot\Big(R\frac{2\pi}{q}+0\Big)=4\pi^2Rr.
$$

$\cos$ 项整周期积分为零。**面积与 $p,q$ 无关**——绕数只改变参数化速度，不改变曲面本身。
这正是 Pappus 定理：圆（周长 $2\pi r$）绕距离 $R$ 的轴旋转，面积 $=2\pi r\cdot2\pi R$。
测试 `test_torus_area_is_4_pi_square_R_r` 与 `test_ndview` 的面积测试均覆盖。

### 5.4.4 周期格

$\Omega$ 的列：第 1 列 $\{p,p,p,0\}$ → 公共周期 $2\pi/p$；
第 2 列 $\{0,q,-q,q\}$ → $2\pi/q$。故 `period_lattice()=(2π/p, 2π/q)`。
实测 `torus(3,1,5,7)` → $(2\pi/5,2\pi/7)$。✓

## 5.5 torus_knot：曲线是曲面的对角切片

### 5.5.1 对角限制

令 $u=v=t$ 代入环面参数化，得 $(p,q)$ **环面纽结**：

$$
\gamma(t)=\big((R+r\cos qt)\cos pt,\ (R+r\cos qt)\sin pt,\ r\sin qt\big).
$$

频率集合从 $\{(p,0),(p,q),(p,-q),(0,q)\}$ 变成标量 $\{p,\ p+q,\ p-q,\ q\}$
（$\omega\cdot(t,t)=\omega_1t+\omega_2t$）。代码 `torus_knot`（`construct.py:90-101`）
直接构造 4 个 $d=1$ 原子：三个圆原子（`_circular_atom`）+ 一个线段原子。

**等价性**：测试 `test_torus_knot_is_surface_diagonal` 断言
`knot(t)==surf([t,t])` 到 1e-12。✓
这就是 README 说的"曲线是曲面的对角切片"——也是第八章解析切片的特例。

### 5.5.2 (p,q) 环面纽结的拓扑（知识点延伸）

- $p,q$ 互质时是**纽结**（单分支）；$\gcd(p,q)=d>1$ 时是 $d$ 分支环面链环，
  每个分支是 $(p/d,q/d)$ 纽结。
- 平凡纽结（unknot）$\iff$ $p=\pm1$ 或 $q=\pm1$。
- 三叶结 = $(2,3)$；$(5,7)$ 是更复杂的环面纽结（交叉数 $\min(p(q-1),q(p-1))$ 等公式）。
- 频率集合 $\{p,p+q,p-q,q\}$ 的分数 gcd：$p,q$ 互质时 gcd=1，$T=2\pi$；
  不互质时实际轨迹是 $(p/d,q/d)$ 纽结重复 $d$ 次（周期仍 $2\pi$，但像集是 $d$ 重覆盖）。

### 5.5.3 ⚠️ 已知边界：p = q 时 torus_knot 抛异常

$p=q$ 时第三个原子频率 $p-q=0$，`_circular_atom(r/2, 0, 3)` 构造
`MotionRotor(u≠0, v≠0, frequency=0)` → 触发"frequency 不能全为零"校验 → **ValueError**。
**实测**：`torus_knot(3,1,2,2)` 抛出 `ValueError: frequency 不能全为零：静止不是原子`。

数学上 $p=q$ 的"纽结"是 $(1,1)$ 平凡纽结重复 $p$ 次，第三项退化为**常向量**
（$\frac r2e^{i0}=\frac r2$，应并入 offset），但代码没有处理这个退化。
这是实现的一个真实边界（非文档错误），使用时应保证 $p\neq q$，
或自行把零频项折进 center。`torus` 曲面版无此问题（$\omega=(p,-q)$ 在 $p=q$ 时非零向量）。

### 5.5.4 _circular_atom：复振幅嵌入任意平面

`construct.py:35-48`：把复振幅 `amp` 的圆 $z=\mathrm{amp}\,e^{i\theta}$ 嵌入
`dim` 维空间的 `(plane_axis[0], plane_axis[1])` 坐标平面：

$$
u[i]=\mathrm{Re}\,\mathrm{amp},\ u[j]=\mathrm{Im}\,\mathrm{amp},\quad
v[i]=-\mathrm{Im}\,\mathrm{amp},\ v[j]=\mathrm{Re}\,\mathrm{amp}.
$$

即 $v=iu$ 在该平面内。这让 3D 纽结的 $xy$ 平面圆分量可以复用 2D 复数直觉。

---

# 六、反编译 decompose（decompose.py）

**几何 → 程序**：把一个周期内的均匀采样还原成椭圆原子组合。
核心洞见（`decompose.py:3-5`）：**一个谐波 = 一对 ±k 项 = 一个椭圆原子**（不是两个圆）。

## 6.1 DFT 基础与采样约定

采样：$t_m=2\pi m/M$，$m=0,\dots,M-1$（一个周期 $2\pi$ 均匀 $M$ 点）。
设 $\gamma(\theta)=\sum_k c_k e^{ik\theta}$（Fourier 级数），在采样点上

$$
z_m=\gamma(2\pi m/M)=\sum_k c_k e^{2\pi i km/M}.
$$

**离散正交性**：

$$
\sum_{m=0}^{M-1}e^{2\pi i(k-k')m/M}=M\,\delta_{k\equiv k'\ (\mathrm{mod}\ M)}.
$$

故 DFT 系数（numpy 不归一化，需除以 $M$）：

$$
c_k=\frac1M\sum_{m=0}^{M-1}z_m e^{-2\pi i km/M}=\frac{\mathrm{FFT}(z)_k}{M}.
$$

**混叠（aliasing）**：DFT 只能分辨模 $M$ 的频率，$c_k$ 与 $c_{k+M}$ 不可区分。
若原曲线含 $|k|\ge M/2$ 的谐波，会发生混叠——采样定理要求 $M>2k_{\max}$。
模块假设采样足够密（一个周期 $M$ 点），重建在采样点上精确（往返误差 ~1e-15）。

## 6.2 2D 复采样：±k 配对（_atoms_2d）

对 $k=1,\dots,K$（$K=\lfloor M/2\rfloor$），把 $+k$ 与 $-k$（FFT 索引 $M-k$）配对：

$$
c_k e^{ik\theta}+c_{-k}e^{-ik\theta}
=(c_k+c_{-k})\cos k\theta+i(c_k-c_{-k})\sin k\theta.
$$

对照原子定义：

$$
\boxed{\ u_k=c_k+c_{-k},\qquad v_k=i(c_k-c_{-k}),\qquad \omega=k\ }.
$$

（`decompose.py:43-63`，取实部虚部组装成 2D 向量。）
这正是 5.3 的 $C=c_k,\ D=c_{-k}$ 情形——**配对之后一个谐波恰好一个椭圆原子**。
旧 rotor 模块把 $\pm k$ 当两个独立圆原子：数学等价但谱不最简，椭圆原子数是圆原子数的一半。

**均值项**：$c_0$ 是常数 → 组合的 offset（center）。

## 6.3 Nyquist 项：为什么不能乘 2

$M$ 偶数、$k=K=M/2$ 时，$e^{iK\theta_m}=e^{i\pi m}=(-1)^m=e^{-iK\theta_m}$：
**+K 与 −K 在采样网格上取值相同**，是同一个自共轭模式。
系数只算一次：

$$
u_K=c_K\ (\text{不配对、不乘 2}),\qquad v_K=0.
$$

（`decompose.py:51-52`。）若误乘 2 会把 Nyquist 分量加倍——经典 FFT 反编译 bug。
此时原子退化为线段振动（$v=0$，沿 $u$ 方向 $(-1)^m$ 交替）。
$M$ 奇数时无 Nyquist 项，$K=(M-1)/2$，所有 $k$ 都正常配对。

## 6.4 nD 实采样：共轭对称（_atoms_nd）

3D/nD 没有"复平面"结构，每个坐标分量独立做**实** FFT：
$x\in\mathbb{R}^{M\times n}$，`np.fft.fft(x, axis=0)/M`（`decompose.py:66-81`）。

实信号满足共轭对称 $c_{-k}=\overline{c_k}$，代入 6.2：

$$
u_k=c_k+\overline{c_k}=2\,\mathrm{Re}\,c_k,\qquad
v_k=i(c_k-\overline{c_k})=i\cdot2i\,\mathrm{Im}\,c_k=-2\,\mathrm{Im}\,c_k.
$$

$$
\boxed{\ a_k^{(i)}=2\,\mathrm{Re}\,c_k^{(i)},\qquad b_k^{(i)}=-2\,\mathrm{Im}\,c_k^{(i)}\ }.
$$

原子 $u_k=(a_k^{(1)},\dots,a_k^{(n)})$，$v_k=(b_k^{(1)},\dots,b_k^{(n)})$。
Nyquist 同样只取实部、$b=0$。

**2D 两种路径的一致性**：复采样把 $x,y$ 打包成 $z=x+iy$ 一次 FFT；
nD 路径对 $x,y$ 各一次 FFT。两者数学等价（FFT 线性），
但复路径的 $\pm k$ 配对自然产生"斜椭圆"（$u,v$ 不正交），
nD 路径逐坐标组合也得到同一椭圆。测试 `test_fft_roundtrip_2d/3d` 均验证往返 <1e-10。

## 6.5 空原子丢弃（_drop_vacuum）

FFT 对光滑曲线给出 ~$10^{-16}$ 量级的浮点噪声系数。
按相对阈值丢弃（`decompose.py:84-90`）：

```python
scale_k = |u_k| + |v_k|;  cut = 1e-12 · max_k scale_k
保留 scale_k > cut 的原子
```

避免谱里塞满"幽灵原子"。相对阈值保证大小尺度一致对待。
全被丢弃 → 采样是常值曲线 → 报错"没有可以分解的运动原子"。

## 6.6 排序键：几何振幅 σ₁ 而非 |c_k|

截断顺序按**半长轴** $\sigma_1$（`amplitude()`）降序（`decompose.py:131-133`）。

**理由**：$\sigma_1=|C|+|D|$ 精确度量该原子对轨迹形状的最大偏移贡献
（椭圆上任一点到中心距离 $\le a$，长轴端点取等）。
$|c_k|$ 只度量单个圆分量幅度：当 $c_k\approx c_{-k}$（接近线段）时低估总贡献，
$\sigma_1$ 与"截断后的视觉误差"最贴近。

**误差度量**（`decomposition_error`，`decompose.py:165-178`）：

$$
\varepsilon=\max_m\|\gamma(t_m)-z_m\|_2\quad(L_\infty\text{ 而非 }L^2).
$$

取最坏点保证视觉精度（$L^2$ 平均可能掩盖局部大偏差）。

## 6.7 截断模式与复杂度 C_ε

`decompose(samples, n_harmonics=None, tol=None)`（`decompose.py:93-154`）三种模式：

1. 都不给：返回全量原子（按 $\sigma_1$ 降序）。
2. `n_harmonics=N`：保留前 $N$ 个。
3. `tol=ε`：从 1 个原子起逐步加，直到 $\varepsilon\le$ tol，返回最小达标组合；
   达不到则返回全量。

**复杂度函数**（`complexity`，`decompose.py:181-214`）：

$$
\boxed{\ C_\varepsilon(\gamma)=\min\{N:\max_m\|\gamma_N(t_m)-\gamma(t_m)\|\le\varepsilon\}\ }.
$$

**重要限定**（源码注释原文）：这是**相对于"椭圆原子 + 均匀参数化 + DFT 整数频率"**
的复杂度，**不是曲线的几何不变量**——换参数化、换原子类型都会变。
例如同一椭圆用非均匀参数化采样，DFT 会泄漏出许多谐波，$C_\varepsilon$ 暴涨。
非整数频率的稀疏拟合（variable projection / ESPRIT）是 $C_\varepsilon$ 的研究路线，刻意留白。

**测试**：`test_complexity_of_single_ellipse_is_one`——单椭圆 $C_{10^{-9}}=1$。✓
**实测**：环面网格 $C_{10^{-8}}=4$（4 个多频原子）。✓

**贪心最优性说明**：按 $\sigma_1$ 降序逐个加入是贪心策略，
对 $L_\infty$ 误差不保证全局最少原子数（不同原子可能相消），
但实践中对光滑曲线接近最优，且单调收敛（测试 `test_truncation_error_is_monotone`）。

## 6.8 高维反编译 decompose_manifold（d 维 FFT）

### 6.8.1 网格采样

`sample_manifold_grid(comp, shape)`（`decompose.py:226-232`）：
矩形参数格 $t_j=2\pi m_j/M_j$，返回 `(*shape, n)`。
`_grid_params`（`decompose.py:220-223`）用 `meshgrid(indexing='ij')` + C 序 reshape，
保证与 FFT 的轴顺序一致。

### 6.8.2 d 维 DFT 与 ±k 向量配对

$$
C[\mathbf k]=\frac{1}{\prod_jM_j}\sum_{\mathbf m}X[\mathbf m]\,
e^{-2\pi i\sum_j k_jm_j/M_j}=\frac{\mathrm{fftn}(X)_{\mathbf k}}{\prod M_j}.
$$

（`_nd_atoms`，`decompose.py:235-266`。）对每个整数频率向量 $\mathbf k\in\mathbb{Z}^d$，
与 $-\mathbf k$（按各轴模 $M_j$ 取负）配对：

$$
C e^{i\mathbf k\cdot t}+\overline C e^{-i\mathbf k\cdot t}
=2\mathrm{Re}(C)\cos(\mathbf k\cdot t)-2\mathrm{Im}(C)\sin(\mathbf k\cdot t).
$$

$$
\boxed{\ u=2\,\mathrm{Re}\,C,\quad v=-2\,\mathrm{Im}\,C,\quad \omega=\mathbf k\ }.
$$

**一次配对 = 一个多频原子**——和 $d=1$ 是同一条公式，只是 $k$ 从整数变成整数向量。
$\omega=\mathbf k$ 因为参数周期取 $2\pi$（$t_j=2\pi m_j/M_j$）。

**遍历去重**：用字典序 `k < neg` 只取一半（另一半由配对覆盖）；
**自共轭索引**（$\mathbf k\equiv-\mathbf k\ \mathrm{mod}\ M$，如每轴都是 Nyquist）只算一次、不乘 2
（`decompose.py:254-256`）。测试 `test_nyquist_is_counted_once`：$M=8,k=4$，
$X=(-1)^m\cdot(1,2)$ → 1 个原子，$u=(1,2),v=0$。✓

### 6.8.3 往返精度与复杂度

`decomposition_error_manifold`（`decompose.py:328-337`）：网格上 $\max\|\gamma(t)-X\|$。
`complexity_manifold`（`decompose.py:340-365`）：高维 $C_\varepsilon$，同样限定于
"椭圆原子 + 均匀网格 + 整数频率"。

**实测**：`torus(3,1,5,7)` 16×16 网格 → `decompose_manifold` 得 **4 个原子**，
往返误差 $7.8\times10^{-15}$，$C_{10^{-8}}=4$。✓
测试还覆盖 5D 流形（`torus5_like`）、3 参数体（`torus6_like`）、截断单调性、
tol 模式与 complexity 一致性、扁平行输入。

### 6.8.4 为什么矩形网格是前提

d 维 FFT 要求采样在矩形格上均匀。散点/非均匀采样需要先做参数化拟合
（README §十留白）。这是方法适用域，不是缺陷。

---

# 七、类型系统 Curve / Arc（curve.py）

V0.2 类型系统的最小落地（`curve.py:1-8`）：
**一旦 Curve 存在，"分段画花瓣"就不再是绘图技巧，而是 `trim` 一个区间**——
分段几何被类型系统自然吸收。

## 7.1 Curve：参数化映射 + 参数域

$$
\text{Curve}=\big(\gamma:[t_0,t_1]\to\mathbb{R}^n,\ \text{可选解析导数}\big).
$$

字段（`curve.py:21-29`）：`fn, t0, t1, dim, _velocity, _curvature`。
`MotionComposition.curve()` 会把闭式 velocity/curvature 注入（$d=1$ 时），
于是 Curve 继承"全闭式"；用户自定义 `fn` 无解析导数时走数值兜底。

## 7.2 数值微分兜底：中心差分与误差阶

`velocity`（`curve.py:47-53`）：有解析式就用，否则

$$
v(t)\approx\frac{\gamma(t+h)-\gamma(t-h)}{2h},\qquad h=10^{-6}.
$$

**误差阶推导**（Taylor）：$\gamma(t\pm h)=\gamma\pm h\gamma'+\frac{h^2}{2}\gamma''\pm\frac{h^3}{6}\gamma'''+O(h^4)$，
相减除以 $2h$：$\gamma'+\frac{h^2}{6}\gamma'''+O(h^4)$ → **$O(h^2)$ 截断误差**。

`curvature`（`curve.py:60-72`）：加速度用二阶中心差分

$$
a(t)\approx\frac{\gamma(t+h)-2\gamma(t)+\gamma(t-h)}{h^2},\qquad h=10^{-4},
$$

截断误差 $O(h^2)$，再套通用曲率公式。

**舍入误差权衡**（知识点延伸）：浮点舍入 ~$\epsilon_{\mathrm{mach}}|\gamma|/h$，
总误差 $\sim Ah^2+B\epsilon/h$，最优 $h\sim(\epsilon)^{1/3}$（一阶导）或 $\epsilon^{1/4}$（二阶导）。
$h=10^{-6}$（一阶）、$10^{-4}$（二阶）是经验合理值。
但模块的主路径全闭式，数值兜底只用于任意用户 `fn`——这是"闭式优先"原则的边界。

## 7.3 弧长：梯形积分

`arc_length`（`curve.py:74-81`）：

$$
s=\int_{t_0}^{t_1}|\gamma'(t)|dt\approx\sum_i\frac{|\gamma'(t_i)|+|\gamma'(t_{i+1})|}{2}\Delta t.
$$

梯形法误差 $O(\Delta t^2)$（被积函数光滑时），默认 $n=2048$ 点。
如 2.10 所述，椭圆弧长是椭圆积分，无初等闭式，数值积分是本质需要。
测试 `test_curve_trim_arc`：四分之一圆弧长 $\approx\pi$（半径 2 的圆，$\frac14\cdot2\pi\cdot2=\pi$），
delta=1e-3。✓

## 7.4 Arc：归一化重参数

$$
\text{Arc}=\text{Curve}+[a,b]\text{ 子域},\qquad
\alpha(s)=\gamma\big(a+s(b-a)\big),\quad s\in[0,1].
$$

（`curve.py:98-138`。）这是**仿射重参数化**：把任意子域统一映射到 $[0,1]$，
便于"切段的切段"（`Arc.trim(s0,s1)` 再映射回支撑曲线参数域）。
`start/end` 属性返回端点；`length()` 委托支撑曲线的 `arc_length(a,b)`。

**链式法则**（知识点延伸）：$\alpha'(s)=(b-a)\gamma'(a+s(b-a))$，
速率按 $(b-a)$ 缩放，但**曲率不变**（曲率是几何量，与参数化速度无关）——
与 2.9 的 $\omega$ 抵消同源。

`trim` 校验 $t_0\le a\le b\le t_1$（`curve.py:88-92`），
非法区间报错（测试 `test_empty_sube_arc_rejected`）。

## 7.5 与 motion 的衔接

- `MotionRotor.curve()` → 单原子组合的 Curve；`trim()` → Arc。
- `MotionComposition.curve(t0,t1=None)`：$t_1$ 默认最小正周期（闭合时）否则 $2\pi$。
- `plot._domain_of` 识别 Curve 的 `t0/t1`，用自身定义域采样（第九章）。

---

# 八、高维几何 ndview（ndview.py）

本层只做两件事（`ndview.py:9-15`）：
1. 用**内蕴量**（Jacobian、第一基本形式、体积元）描述流形本身——与"画不画得出"无关，$n=7$ 照样精确；
2. 提供 $\mathbb{R}^n\to\mathbb{R}^3/\mathbb{R}^2$ 的**投影**与**切片**，附带剩余维度标量编码，
   并如实报告"丢了多少信息"。**投影不是等距映射**。

## 8.1 Jacobian：闭式偏导堆叠

$$
J=\frac{\partial\gamma}{\partial t}\in\mathbb{R}^{n\times d},\qquad
J_{:,j}=\frac{\partial\gamma}{\partial t_j}=\sum_k\omega_{k,j}(-u_k\sin\theta_k+v_k\cos\theta_k).
$$

`jacobian(comp,t)`（`ndview.py:72-77`）逐轴调 `partial` 再 `stack`，形状 `(B,n,d)`，全闭式。
测试 `test_jacobian_matches_finite_difference` 对拍中心差分。✓

## 8.2 第一基本形式（度量张量）

$$
G=J^{\mathsf T}J\in\mathbb{R}^{d\times d},\qquad
G_{ij}=\frac{\partial\gamma}{\partial t_i}\cdot\frac{\partial\gamma}{\partial t_j}.
$$

（`gram_matrix`，`ndview.py:80-83`，`einsum("bni,bnj->bij")`。）

**几何意义**：参数域中的无穷小位移 $dt$ 映到环境中的弧长平方

$$
ds^2=\|J\,dt\|^2=dt^{\mathsf T}G\,dt.
$$

$G$ 就是曲面的**第一基本形式**（Riemann 度量），决定内蕴长度、角度、面积。
$G$ 对称半正定；满秩（正定）$\iff$ 映射在该点浸入（immersion）。
测试 `test_gram_is_symmetric_positive` 验证对称正定。✓

## 8.3 体积元 √det G

$$
dV=\sqrt{\det G}\,dt_1\cdots dt_d.
$$

（`volume_element`，`ndview.py:86-96`。）

- $d=1$：$\sqrt{\det G}=|J|=$ 速率（弧长元）。
- $d=2$：$\sqrt{\det G}=|\partial_u\gamma\times\partial_v\gamma|$（面积元，3D 时；
  一般 $n$ 用 Gram 行列式，不依赖叉积）。
- $d=3$：体元。

**推导**（$d=2$）：$\det G=|J_u|^2|J_v|^2-(J_u\cdot J_v)^2=|J_u\wedge J_v|^2$
（Lagrange 恒等式），即平行四边形面积平方。$\sqrt{\det G}$ = 面积元。

**退化判据**：$G$ 奇异 $\iff\det G=0\iff$ 该处流形塌了一个维度。
代码对 $\det<0$（浮点噪声）截断为 0。$d>n$ 时必然退化（秩 $\le n<d$），直接报错。
测试 `test_degenerate_mapping_drops_rank_and_volume`：$\omega=(1,1)$ 的单原子
"曲面"实际是曲线，$\mathrm{rank}(J)=1$，体积元 <1e-9。✓

**实测**：3D 环面 $\sqrt{\det G}=r(R+r\cos v)$（$p=q=1$），
与测试 `test_3d_torus_area_element_matches_analytic` 一致。✓

## 8.4 内蕴秩 rank(J)：真正的内蕴维数

`intrinsic_rank`（`ndview.py:99-104`）：逐点 SVD，
$\mathrm{rank}=\#\{\sigma_i>10^{-9}\sigma_{\max}\}$（相对阈值）。

**这是流形在该点真正张开的维数**，不受嵌入线性化干扰。
对比 PCA 线性维数（8.9）：平环面 $T^2\subset\mathbb{R}^4$ 是 2 维流形，
但 $\cos u,\sin u,\cos v,\sin v$ 四个函数线性无关，PCA 给 3~4。

**实测**（平环面 $R=3,r=1$，2000 随机点）：
`intrinsic_rank(J)=[2]`，`intrinsic_dimension(PCA 95%)=4`。✓
测试 `test_intrinsic_dimension_of_flat_surface` 同断言。
体积元恒常（波动 $1.1\times10^{-16}$），`ambient_volume=39.4784=(2\pi)^2Rr`。✓

## 8.5 采样与环境体积

- `sample_manifold(comp,nu,nv)`（`ndview.py:107-120`）：$d=2$ 专用，
  在周期矩形（无周期则 $[0,2\pi]^2$）上网格采样，返回 (参数, 位置, 面积元)。
- `ambient_volume(comp,nu,nv)`（`ndview.py:123-135`）：

$$
\text{Vol}=\int\sqrt{\det G}\,du\,dv\approx\sum_{\text{格心}}\sqrt{\det G}\,\Delta u\Delta v.
$$

**中点法**（格心采样）避开边界退化点，误差 $O(\Delta^2)$。
实测环面 $4\pi^2Rr$、平环面 $(2\pi)^2Rr$ 均吻合到浮点精度。✓

## 8.6 解析切片 slice_composition（核心定理）

**定理**：固定若干参数坐标 $\iff$ 把固定相位折进 $(u,v)$ 的平面内旋转。
切片结果**仍是 MotionComposition**——完全是解析操作，不是重采样。

**推导**：设固定 $t_j=a_j$（$j\in F$），保留 $t'$。相位拆分

$$
\theta=\omega\cdot t=\underbrace{\sum_{j\notin F}\omega_jt_j}_{\theta'}+\underbrace{\sum_{j\in F}\omega_ja_j}_{\varphi}.
$$

用和角公式：

$$
\begin{aligned}
u\cos(\theta'+\varphi)+v\sin(\theta'+\varphi)
&=(u\cos\varphi+v\sin\varphi)\cos\theta'+(v\cos\varphi-u\sin\varphi)\sin\theta'\\
&=u'\cos\theta'+v'\sin\theta',
\end{aligned}
$$

$$
\boxed{\ u'=u\cos\varphi+v\sin\varphi,\qquad v'=v\cos\varphi-u\sin\varphi\ }.
$$

这正是 $(u,v)$ 在自身平面内旋转 $\varphi$（保持 $|u|,|v|,u\cdot v$ 不变 →
半轴、面积、形状类型全部不变！）。频率向量缩到保留轴 $\omega'=\omega[\text{keep}]$。

**代码**（`ndview.py:141-180`）：
- 逐原子算 $\varphi=\sum_{j\in F}\omega_ja_j$，旋转 $(u,v)$；
- 若 $\omega'$ 全零（原子只依赖被固定参数）→ 折叠为常向量 $u'$（$\cos0=1$）并入 offset；
- 全部原子都折叠 → 切片退化为点 → 报错；固定全部参数 → 报错（直接求值即可）。

**实测**：`slice_composition(torus(3,1,5,7), {1:0.7})` 与直接求值
`surf([t,0.7])` 最大误差 $4.97\times10^{-16}$，切片后 $d=1$。✓
测试覆盖：切片等于固定求值、降参数维、切片的切片、全固定报错。

**意义**：环面纽结 = 环面的对角切片（5.5）是此定理的特例
（固定 $u-v=0$ 不是坐标固定，但 $u=v=t$ 的限制同理可解析）。
切片让"高维流形的低维截面"无需重新拟合，直接在类型内完成。

## 8.7 投影 project：三种方法

把 $\mathbb{R}^n$ 点云投到 $\mathbb{R}^{\text{dims}}$（`ndview.py:186-241`）：

| 方法 | 基 | 特点 |
|---|---|---|
| `first` | 前 dims 个坐标轴 | 最省事，最容易被坐标轴骗 |
| `random` | 随机正交基（高斯矩阵 QR） | Johnson–Lindenstrauss 式，保近似距离 |
| `pca` | 中心化后前 dims 个主成分（SVD） | 投影后方差最大 |

返回：`coords (B,dims)`、`basis (dims,n)` 正交基、`center`、`residual`（被丢成分）、
`energy`（能量保持率）、`spectrum`（中心化奇异值谱）。

### 8.7.1 正交投影的数学

基 $B\in\mathbb{R}^{k\times n}$ 行正交单位（$BB^{\mathsf T}=I_k$）。
投影 $P=B^{\mathsf T}B$ 是 $\mathbb{R}^n$ 上的正交投影算子（$P^2=P=P^{\mathsf T}$）。
坐标 $y=B(x-c)$，残差 $r=(x-c)-B^{\mathsf T}y=(I-P)(x-c)$。

**能量保持率**：

$$
\text{energy}=\frac{\|Px\|^2}{\|x-c\|^2}=1-\frac{\|r\|^2}{\|x-c\|^2}.
$$

**距离不放大**（测试 `test_projection_never_inflates_distance`）：
正交投影是 1-Lipschitz：$\|P(x-y)\|\le\|x-y\|$（投影丢分量只减不增）。
故失真比 $\rho=\|P(x-y)\|/\|x-y\|\in[0,1]$，$\rho_{\max}\le1$。✓

### 8.7.2 PCA = SVD = 方差最大化

中心化 $X_c=X-\bar X$，SVD $X_c=U\Sigma V^{\mathsf T}$。
取前 $k$ 个右奇异向量 $V_k$（= 协方差 $X_c^{\mathsf T}X_c$ 的前 $k$ 特征向量）。

**最优性**（Eckart–Young）：在所有 $k$ 维正交投影中，PCA 最小化重构误差
$\|X_c-PX_c\|_F^2=\sum_{i>k}\sigma_i^2$，等价于最大化保留方差 $\sum_{i\le k}\sigma_i^2$。
故 `pca` 能量 $\ge$ `first` 能量（测试 `test_pca_energy_not_worse_than_first`）。✓

### 8.7.3 Johnson–Lindenstrauss 引理（random 的理论）

**JL 引理**：对 $N$ 个点，存在线性映射 $f:\mathbb{R}^n\to\mathbb{R}^k$，
$k=O(\varepsilon^{-2}\log N)$，使所有点对距离保持 $(1\pm\varepsilon)$：

$$
(1-\varepsilon)\|x-y\|^2\le\|f(x)-f(y)\|^2\le(1+\varepsilon)\|x-y\|^2.
$$

随机高斯矩阵（归一化）以高概率满足。`random` 用 QR 取正交基是其实例
（正交投影版本距离只缩不放，但随机方向使压缩对各向同性点云近似均匀）。
意义：**高维点云可以低维呈现而大致保距离**，但 $k$ 需随 $\log N$ 增长，
且对特定结构（如平环面）仍可能严重压缩某些方向——所以要报告失真。

## 8.8 诚实报告 projection_report

`ndview.py:244-272`：随机 600 点对，计算

$$
\rho=\frac{\|P(x-y)\|}{\|x-y\|},
$$

返回 `energy`、`ratio_min/median/max`、`ratios`、`intrinsic_dim_95`、`spectrum`。

**解读**：$\rho$ 全接近 1 → 近似等距；出现趋近 0 的 $\rho$ →
那些点在投影里被"压到一起"——**图上看着相交，其实未必相交**。
这是"避免看图说话"的核心工具：投影必失真，图表不能只看形状。

## 8.9 线性维数 vs 内蕴维数

`intrinsic_dimension(points, energy=0.95)`（`ndview.py:275-290`）：
中心化 SVD，累积能量 $\mathrm{cum}_k=\sum_{i\le k}\sigma_i^2/\sum\sigma_i^2$，
返回达到 95% 所需主成分数。

**这是线性维数，不是拓扑内蕴维数**。平环面 $T^2$ 是 2 维流形，
但嵌入 $\mathbb{R}^4$ 后四个坐标函数线性无关，PCA 给 3~4（实测 4）。
真正的内蕴维数看 `intrinsic_rank(J)`（逐点秩，实测 2）。

**知识点延伸**：这是"线性降维（PCA）vs 非线性流形学习"的经典区分。
PCA 找线性子空间；流形的内蕴维数需要局部线性化（Jacobian 秩）或
非线性方法（Isomap/LLE 等）。模块用 Jacobian 秩给出解析的内蕴维数，
比任何数据驱动估计都精确——因为映射本身已知。

## 8.10 分层采样 stratified_params

`ndview.py:427-438`：参数矩形格取**格心**（每轴 $m=\lceil n^{1/d}\rceil$ 等分，
平移半格避开边界退化点）。比纯随机更适合画图：颜色/位置随参数连续变化，不成噪点。
周期取 `period_lattice`（无则 $2\pi$）。

## 8.11 高维绘图函数

| 函数 | 对象 | 着色 | 要点 |
|---|---|---|---|
| `plot_nd_curve` | $d=1,n\ge3$ | 速率 $\|\gamma'\|$ | 投影 3D，`Line3DCollection` 逐段 |
| `plot_nd_manifold` | $d=2$，任意 $n$ | **内蕴面积元** $\sqrt{\det G}$ | 点云（避免网格深度排序的洞） |
| `plot_nd_cloud` | 任意 $d$ | `volume`/`speed`/`coord:k` | 分层撒点，通用高维入口 |
| `plot_projection_panel` | $d=1$ | — | first/pca/random 三投影并排 |
| `plot_intrinsic_spectrum` | 任意 | — | 左 $\sigma(J)$ 逐点 / 右点云 PCA 谱 |
| `plot_slice_panels` | 任意 | — | 切片并排，**共用同一投影基与坐标范围** |

**关键设计**（`ndview.py:394-400`）：`plot_nd_manifold` 用点云不用 `plot_surface`——
投影后的"影子"常是闭合筒状，matplotlib 四边形网格按面元中心深度排序会在内缘开真实的洞；
散点无此问题。**颜色是内蕴量（$\sqrt{\det G}$），不是投影假象——投影会变形，颜色不会。**

`plot_slice_panels`（`ndview.py:557-593`）：所有切片共用由**整个流形**采样算出的
投影基与坐标范围。否则各切片各自 PCA 会各自缩放，看着都一样大，比较失真。

**鲁棒色标 `_robust_range`**（`ndview.py:296-311`）：数据近似常数时
（如平环面 $\sqrt{\det G}\equiv Rr$），若 $hi-lo<6\%\times$量级，
以中值为中心手工撑出对称带——整片颜色一致，而不是被数值噪声撑成随机红蓝斑。

**退化坐标轴 `_pad_limits`**（`ndview.py:329-341`）：切片可能落在坐标面里（$z\equiv0$），
matplotlib 遇退化区间会把投影压扁成"锯齿粗线"——撑开零范围轴避免假象。

## 8.12 四维旋转动画 animate_nd_rotation

`ndview.py:605-654`：在 $\mathbb{R}^n$ 的 `(p,q)` 坐标平面做 **Givens 旋转**

$$
\begin{pmatrix}x_p'\\x_q'\end{pmatrix}
=\begin{pmatrix}\cos\theta&-\sin\theta\\ \sin\theta&\cos\theta\end{pmatrix}
\begin{pmatrix}x_p\\x_q\end{pmatrix},
$$

其余坐标不变，再正交投影到前 3 坐标。颜色编码某个环境坐标（默认最后一维）。

**4D 旋转的数学**（知识点延伸）：$\mathrm{SO}(4)$ 的一般旋转是**双旋转**——
在两个正交不变平面上各转一个角（$\theta_1,\theta_2$）。
单平面 Givens 旋转是特例（$\theta_2=0$），固定一个 2-平面逐点不动。
4D 物体没有"转轴"（那是 3D 概念），只有不变平面。
投影到 3D 的影子不断变形——**影子的每一步都是真的，但影子本身不是 4D 物体**。
这是理解高维的标准手段：看影子如何变形，反推高维结构。

---

# 九、可视化 plot（plot.py）

统一"观星台"深色主题（`THEME`，`plot.py:37-46`）：背景近黑 `#0b0e14`、
曲线暖色渐变 `_WARM`、辅助冷色 `_COOL`、混合 `_MIXED`。
所有函数返回 `(fig, ax)`，不主动 `show`（Jupyter 自动内联，脚本由调用方保存）。
刻意不进 `__init__` 默认导出：`import cprdspy.motion` 不引入 matplotlib。

## 9.1 逐段标量着色 _gradient_line

`plot.py:122-144`：把折线拆成线段集合 `LineCollection`，
每段按标量值（速率/曲率）映射颜色：

```python
segments = stack([pts[:-1], pts[1:]], axis=1)   # (n-1, 2, 2)
norm = Normalize(lo, hi, clip=True)             # lo/hi 取 2/98 百分位（鲁棒）
lc = LineCollection(segments, cmap=cmap, norm=norm)
lc.set_array(values[:-1])
```

**为什么不用 `plt.plot` 单色或虚线**：单条折线无法逐段变色；
`LineCollection` 让每段独立着色，且避免虚线断点。
百分位截断（2/98）防止极值把色标撑爆（曲率在尖点可能极大）。
可选 `LogNorm`（对数色标）看指数衰减。

底层柔光（`plot.py:204-205`）：先画一条 $3\times$ 线宽、10% 透明度的同色底线，
让长曲线在深色背景上"发光"而非生硬折线——纯美学，无数学。

## 9.2 plot_curve：2D 曲线按速度/曲率着色

`plot.py:163-218`：`color_by="speed"|"curvature"|None`。
速度用 `_WARM`、曲率用 `_MIXED`。参数域由 `_domain_of`（`plot.py:150-160`）决定：
Curve 用自身 `[t0,t1]`；转子/组合用闭合周期（不闭合则 $2\pi$）。
**着色的量是闭式解析值**（`comp.velocity/curvature`），不是数值差分——
颜色精确反映几何，无梯度噪声。

## 9.3 plot_epicycles：本轮链特写

`plot.py:221-249`：在参数 $t$ 处画出整条本轮链。
原子按 $\sigma_1$ 降序排列，从 offset 起逐个套娃：

```python
pos = offset
for r in rotors:
    loop = outer(cos θ, r.u) + outer(sin θ, r.v)   # 该原子自己的椭圆（以 pos 为心）
    画椭圆(pos + loop)
    tip = pos + r(t)                                # 笔尖推进
    画辐条(pos → tip)
    pos = tip
```

**数学**：第 $k$ 级椭圆的中心 = 前 $k-1$ 个原子在 $t$ 的位置和；
该级椭圆是原子 $k$ 的完整轨迹（$\theta$ 扫 $0..2\pi$）平移到当前中心；
辐条指向原子 $k$ 在 $t$ 的实际位置。最末端笔尖 = $\gamma(t)$。
这正是托勒密本轮-均轮的现代椭圆版（Fourier 级数的几何图像）。

## 9.4 plot_atoms：原子表

`plot.py:251-278`：每个原子自己的椭圆（都以原点为心）画在一张图，
标注 $\omega$、半轴 $a,b$。直观展示"组合由哪些椭圆叠加而成"。

## 9.5 plot_spectrum：频谱双图

`plot.py:281-334`：
- **左**：复平面上的 C/D 圆。用 5.3.3 逆公式 $C=(u-iv)/2,\ D=(u+iv)/2$
  （`plot.py:292-295`），画 $Ce^{i\theta}$（实线）与 $De^{-i\theta}$（虚线）两个反向圆。
  仅 2D 有意义（复平面同构）。
- **右**：$\sigma_1$（半长轴）按 $\omega$ 的谱线（`vlines`），圆原子用强调色、椭圆用冷色。

**这是"椭圆 = 两个反向圆"的可视化**：左图每个原子拆成两个圆，
右图每个原子一根谱线（高度 = 半长轴 = 两圆半径之和）。

## 9.6 plot_surface：曲面按面积元着色

`plot.py:340-394`：$d=2,n=3$ 曲面。
在周期矩形上网格采样，算偏导 `tu=partial(grid,0), tv=partial(grid,1)`，

$$
dA=|\partial_u\gamma\times\partial_v\gamma|=\sqrt{\det G}
$$

（3D 用叉积，`plot.py:363`），按 $dA$ 给面片着色（`facecolors`）。
`show_diagonal=True` 时把对角切片（$u=v$，归一化参数差 <0.012）染成强调色——
直观显示纽结在曲面上的位置。

**matplotlib 固有极限**（README §八）：`plot_surface` 单张四边形网格按面元中心深度排序，
贴近相机的内缘会有一小段被遮蔽；换 plotly/VTK 才能根治。
`proj_type="ortho"` 正交投影避免透视飞线。

## 9.7 plot_knot_3d：3D 纽结逐段着色

`plot.py:397-437`：`Line3DCollection` 逐段按速率着色。
**为什么逐段**：3D 单条折线在自交/贴近相机处会出现"飞线"弦，
分段后由深度排序处理。`shadow=True` 在底面画投影阴影。
相机留 8% 余量防贴脸飞线。

## 9.8 plot_error / preview

- `plot_error`（`plot.py:443-457`）：半对数误差曲线 $\varepsilon(N)$，
  看指数衰减的"台阶"（每加一个原子误差骤降）。误差钳到 $\ge10^{-16}$ 防 log(0)。
- `preview`（`plot.py:460-477`）：从 GIF 抽一帧静态显示（默认中间帧），
  用于 notebook 给动画配预览。

## 9.9 中文字体与样式

`_ensure_fonts`（`plot.py:66-79`）：按候选列表（Microsoft YaHei/SimHei/Noto CJK…）
选可用 CJK 字体，找不到退回 DejaVu（中文变方框）。
`style_axes_2d/3d` 统一深色背景、网格、等比例（2D `aspect="equal"` 保证圆看起来是圆）。

---

# 十、动画 animate（animate.py）

全部输出 GIF（`PillowWriter`，不依赖 ffmpeg），返回保存路径，
固定视野（不随帧抖动），默认 <6MB 便于塞进 notebook。

## 10.1 animate_chain：本轮链动画

`animate.py:62-121`：经典本轮链，椭圆逐个套娃，笔尖画出整条曲线。
每帧更新各级椭圆位置、辐条、笔尖、拖尾（`trail` 累积历史位置）。
原子按 $\sigma_1$ 降序。视野由全周期采样包围盒 + 10% padding 固定。
数学同 9.3，只是随 $t$ 连续推进。

## 10.2 animate_curve：沿曲线运动

`animate.py:125-170`：亮点 + 拖尾 + **速度方向箭头**。
箭头方向 = $\dot\gamma/|\dot\gamma|$（单位切向量），长度固定 0.35。
直观展示"速度沿切向"。速率变化通过拖尾疏密间接体现。

## 10.3 animate_decompose：逐原子逼近

`animate.py:174-230`：$N$ 从 1 涨到全量，目标形状虚线参照。
帧序列用 `geomspace(1, n_total, frames)`（几何级数）——
早期原子少时变化剧烈，多给帧；后期收敛慢，少给帧。
每帧画前 $k$ 个原子的叠加，标注 `N=k/total`。
这是 $C_\varepsilon$ 收敛过程的动画版（配合 `plot_error` 的台阶曲线）。

## 10.4 animate_surface：旋转曲面 + 纽结

`animate.py:234-277`：一次建面，只转视角（`azim` 随帧 360°）。
面片按**高度 $z$** 着色（低深蓝、高暖金），转动时看清管上下两侧。
对角纽结线（$u=v=t$）用强调色叠加，`computed_zorder=False` 手动定序防曲面盖住纽结。

### 10.4.1 公共周期 _common_period（分数 lcm）

`animate.py:46-58`：对角切片 $u=v=t$ 要闭合，需 $t$ 同时是 $u$ 周期 $T_u$ 与 $v$ 周期 $T_v$ 的整数倍：

$$
T_{\mathrm{common}}=\mathrm{lcm}(T_u,T_v).
$$

实现：把各周期除以 $2\pi$ 后 `limit_denominator(64)` 成有理数，
$\mathrm{lcm}(a/b,c/d)=\mathrm{lcm}(a,c)/\gcd(b,d)$：

```python
num = lcm(所有分子);  den = gcd(所有分母)
return 2π · num/den
```

**实测**：`_common_period(2π/5, 2π/7)=2π`（$\mathrm{lcm}(1/5,1/7)=1/\gcd(5,7)=1$）。✓
注意这里用 `limit_denominator(64)` 是动画的宽松近似（与 analysis 的 4096 严格判定不同），
因为动画只需"看起来闭合"，不需数论严格。

## 10.5 动画的工程约束

- 固定视野：先全周期采样算包围盒，所有帧共用，避免抖动。
- `FuncAnimation(blit=False)`：3D/复杂场景不 blit。
- `PillowWriter`：纯 Python GIF，无 ffmpeg 依赖。
- 帧率/尺寸可调，默认小体积。

---

# 十一、测试、数值验证与已知不一致

## 11.1 测试覆盖清单

**tests/test_motion.py（35 项）**：

| 类 | 覆盖的数学性质 |
|---|---|
| `TestAtom` | 圆 ↔ 旧 Rotor2D 等价；椭圆在自身椭圆上；半轴 = 径向极值（20001 点）；线段退化；椭圆 = 双反向圆（半轴 $\|C\|\pm\|D\|$）；圆判定；闭式导数对拍差分；曲率圆 $1/r$、椭圆顶点 $a/b^2$/$b/a^2$；非法原子拒绝 |
| `TestComposition` | 叠加 = 逐点和；解析曲率对拍数值；周期算例 $\{1,7\}\to2\pi,\{2,4\}\to\pi,\{1,1.5\}\to4\pi$；相对容差闭合（7000.0000001）；无理不闭合；$\pi,2\pi$ 闭合 $T=2$；Q-rank；simplify 同频合并；canonical 负频翻正 |
| `TestMultiFrequency` | 环面 = 标准参数化（1e-12）；纽结 = 曲面对角切片；面积 $4\pi^2Rr$；周期格 $(2\pi/p,2\pi/q)$；退化曲面 rank 1；多参数拒绝 velocity |
| `TestDecompose` | FFT 往返 2D/3D（<1e-10）；恢复 center；单椭圆 $C_\varepsilon=1$；斜椭圆分解为 1 个椭圆原子（非 2 圆）且半轴正确 |
| `TestCurve` | trim → Arc；默认域 = 周期；非法子域拒绝；四分之一圆弧长 $\pi$ |
| `TestAnalysis` | snap 相对容差；周期格 helper；Q-rank helper |

**tests/test_ndview.py（15 项）**：

| 类 | 覆盖 |
|---|---|
| `TestDifferential` | Jacobian 对拍差分；平环面体积元恒常 $Rr$；Gram 对称正定；3D 环面面积元 $r(R+r\cos v)$；环境体积 $4\pi^2Rr$；曲面 rank 2 / 曲线 rank 1；退化映射掉秩 + 体积归零 |
| `TestSlice` | 切片 = 固定求值；降参数维；切片的切片；全固定报错 |
| `TestProjection` | 基正交 + 坐标一致；PCA 能量 ≥ first；投影不放大距离；平环面线性维数 2~4 vs 内蕴秩 2 |
| `TestManifoldDecompose` | 5D 流形往返；3 参数体往返；Nyquist 只算一次；截断误差单调；tol 模式与 complexity 一致；扁平行输入 |

运行：`python -m unittest tests.test_motion -v` / `tests.test_ndview -v`。

## 11.2 本文数值验证记录

以下实验用项目虚拟环境（`C:\CPR\cprdspy\.venv`）实际运行，全部通过：

| # | 验证内容 | 结果 |
|---|---|---|
| 1 | `snap(√2)` 最佳逼近 | $4756/3363$，相对误差 $4.42\times10^{-8}$ → None ✓ |
| 2 | `snap(7000.0000001)` | $7000$ ✓ |
| 3 | `closure_period([π,2π])` | $2.0$ ✓ |
| 4 | `rational_rank([[π],[2π]])` | None（与 closure 适用域不同）✓ |
| 5 | `closure_period([1,7000.0000001])` | $2\pi$ ✓ |
| 6 | 周期格 torus(5,7) | $(2\pi/5,2\pi/7)$ ✓ |
| 7 | 能量守恒波动 | $7.1\times10^{-15}$，理论 $E=14.9375$ ✓ |
| 8 | 角动量守恒波动 | $2.7\times10^{-15}$，理论 $\|L\|=5.725$ ✓ |
| 9 | 解析切片误差 | $4.97\times10^{-16}$，切片后 $d=1$ ✓ |
| 10 | `torus_knot(3,1,2,2)` | ValueError（$p=q$ 边界）✓ |
| 11 | `_common_period(2π/5,2π/7)` | $2\pi$ ✓ |
| 12 | 环面 16×16 反编译 | 4 原子，往返 $7.8\times10^{-15}$，$C_{10^{-8}}=4$ ✓ |
| 13 | 平环面内蕴秩 vs PCA | rank(J)=2，PCA 95%=4 ✓ |
| 14 | 平环面体积元恒常 | 波动 $1.1\times10^{-16}$ ✓ |
| 15 | 平环面环境体积 | $39.4784=(2\pi)^2$ ✓ |
| 16 | 环面面积 | $118.4353=4\pi^2\cdot3$ ✓ |
| 17 | 曲率极值 | $\kappa(0)=8=a/b^2$（长轴端点），$\kappa(\pi/2)=0.125=b/a^2$（短轴端点）✓ |
| 18 | 速率 | speed(0)=0.5（长轴端点慢），speed(π/2)=2（短轴端点快）✓ |
| 19 | from_complex 半轴 | $(1.6492,0.8246)=\|C\|+\|D\|,\|\|C\|-\|D\|\|$；wedge=1.36=$\|C\|^2-\|D\|^2$ ✓ |
| 20 | canonical 偏差 | 0.0 ✓ |
| 21 | 曲率分母反例 | $\theta=\pi/2$：$\|T\|=2$ vs $\|u c-v s\|=0.5$（注释公式错误）✓ |
| 22 | 原子曲率 = 通用公式 | 0.7887928489614833 完全相等 ✓ |

## 11.3 ⚠️ 源码注释与旧笔记的已知不一致（代码本身正确）

本节汇总本文发现的表述错误。**代码实现均正确**，错的是注释/文档的数学表述。
以代码实际行为 + 数值验证为准。

### 不一致 1：曲率分母的等价改写错误

- **位置**：`rotor.py:183-186` 注释、`README.md` §五、旧笔记 §3.3。
- **错误表述**：$\kappa=|u\wedge v|/|u\cos\theta-v\sin\theta|^3$，
  并声称 $|u\cos\theta-v\sin\theta|=|-u\sin\theta+v\cos\theta|$。
- **正确**：分母是 $|-u\sin\theta+v\cos\theta|^3$（切向模长立方）。两者一般不相等。
- **反例**：`ellipse(2,0.5)`，$\theta=\pi/2$：$|T|=2$，$|uc-vs|=0.5$。
- **代码实际**：`curvature()` 计算 `cos(θ)·v − sin(θ)·u` = $T$，正确。
- **正确等价形式**：$\kappa(\theta)=|u\wedge v|/|R(\theta+\pi/2)-\text{center}|^3$（见 2.9.3）。

### 不一致 2：曲率极值位置写反

- **位置**：旧笔记 §3.3 "分母在椭圆短轴端点最小 → 曲率最大 $a/b^2$"。
- **正确**：**长轴端点**曲率最大 $a/b^2$（$\theta=0$），**短轴端点**曲率最小 $b/a^2$（$\theta=\pi/2$）。
- **证据**：测试 `test_curvature_circle_and_ellipse` 断言 $\kappa(0)=2/0.5^2=8$；
  本文实测 $\kappa(0)=8,\kappa(\pi/2)=0.125$。数值 $a/b^2$ 对应长轴端点。
- 公式值 $a/b^2,b/a^2$ 本身没错，错的是"哪个端点"的归属。

### 不一致 3：√2 最佳逼近误差数值不准确

- **位置**：旧笔记 §5.1 "$\sqrt2$ 最佳逼近误差 $\gtrsim\frac{1}{2\cdot4096^2\sqrt2}\approx2\times10^{-8}$"。
- **问题**：该表达式数值 $\approx4.2\times10^{-9}$（不是 $2\times10^{-8}$），且推导不严格。
- **严格版**（见 4.2.2）：$|\sqrt2-p/q|\ge1/(3q^2)\ge2.1\times10^{-8}$（绝对），
  相对 $\ge1.5\times10^{-8}$。实测最佳逼近 $4756/3363$ 相对误差 $4.42\times10^{-8}$。
- 结论（snap(√2)=None）正确，但论证应以严格下界为准。

### 不一致 4：两段式判定第二段动机写反

- **位置**：旧笔记 §5.2 "第二段处理 7000/1 的比值分母是 1，直接 snap 本来就该成功"。
- **正确**（见 4.3）：比值是**小/大** $=1/7000.0000001$，最佳逼近 $1/7000$ 分母 $7000>4096$，
  第一段失败；第二段分别 snap 频率本身再相除（Fraction 无分母上限）才成功。
- 第一段动机（$\pi,2\pi$ 比例有理）正确。

### 不一致 5：closure 与 rational_rank 适用域差异未点明

- **位置**：旧笔记 §5.5 称"d=1 闭合 ⟺ rank=1"。
- **精确化**（见 4.6.3）：该等价仅在**所有频率各自有理**时成立。
  $\{\pi,2\pi\}$ 闭合（$T=2$）但 `rational_rank=None`（$\pi$ 本身无理，snap 失败）。
  "闭合"是几何事实，"Q-rank=1"是更强算术条件，两者适用域不同。

### 不一致 6：torus_knot 在 p=q 时抛异常（实现边界，非文档错误）

- **位置**：`construct.py:90-101`。
- **现象**：$p=q$ 时第三原子频率 $p-q=0$ → ValueError。
- **数学**：该项应退化为常向量并入 offset，代码未处理。
- **建议**：保证 $p\neq q$，或手动折零频项。`torus` 曲面版无此问题。

### 不一致 7：README 配套文档路径

- README §九提到 `docs/CPR_Math/nD_manifold_and_projection.md`（存在 ✓）
  与 `notebooks/nd_manifold_tour.ipynb`。本文聚焦 motion 模块本身，
  高维推导与第八章互为补充。

## 11.4 使用建议

1. 曲率相关：**以代码 `curvature()` 为准**，不要照抄注释里的 $|uc-vs|$ 分母。
2. 闭合判定：`period()`/`is_closed()` 用比值两段式，适用范围广；
   `rational_rank()` 要求频率各自有理，$\pi$ 类频率会返回 None（不是不闭合）。
3. 纽结：避免 $p=q$；需要平凡纽结时用 $p=1$ 或 $q=1$。
4. 高维看图：永远配合 `projection_report` 的能量/失真比，不要只看形状。
5. 内蕴维数：用 `intrinsic_rank(J)`，不要用 PCA 线性维数。

---

# 十二、与旧 rotor 对照及刻意留白

## 12.1 对照表

| 方面 | 旧 `cprdspy.rotor` | 新 `cprdspy.motion` |
|---|---|---|
| 原子定义 | $re^{i(\omega t+\varphi)}$（圆） | $u\cos\omega t+v\sin\omega t$（ODE 解） |
| 自由度 | $(r,\omega,\varphi)$，相位冗余 | $(u,v)$，相位已吸收 |
| 覆盖形状 | 只有圆 | 圆/椭圆/线段统一 |
| 空间 | 2D 复数 / 3D 四元数 / nD Clifford | $\mathbb{R}^n$ 原生，$n$ 任意 |
| 参数维数 | $d=1$ | $d$ 任意（曲线/曲面/体） |
| 导数/曲率 | 数值微分 `np.gradient` | 全闭式 |
| 半轴/面积 | 无 | $M^{\mathsf T}M$ 特征值闭式 |
| 闭合判据 | 绝对容差 + 经验阈值（误判） | 相对容差两段式 + 精确 Fraction |
| $d>1$ 周期 | 无 | 周期格（矩形候选 + 后验验证） |
| FFT 反编译 | 圆原子（$\pm k$ 两个） | 椭圆原子配对（原子数减半），Nyquist 正确 |
| 排序键 | 频率 | 几何振幅 $\sigma_1$ |
| 谱合并 | `simplify()` 复数加法 | `simplify()` 向量精确合并 + `canonical()` 负频翻正 |
| 哈希 | `round+phase%2π`（不自洽） | 有意不提供 `__hash__` |
| 高维几何 | 无 | Jacobian/度量/体积元/切片/诚实投影 |

## 12.2 刻意留白（README §十）

1. **非矩形周期格**：需 Smith 标准形求格基，当前只给矩形候选（4.5.2）。
2. **`decompose_manifold` 只吃矩形网格**：散点/非均匀采样需先参数化拟合。
3. **非整数频率稀疏拟合**（variable projection / ESPRIT）：$C_\varepsilon$ 的研究路线。
4. **gauge 层**（chirp、复频率螺线、超椭圆）：等 $C_\varepsilon$ 能算后再决定是否进原子层。

这些留白是**诚实的能力边界声明**，不是缺陷——模块宁可返回 None / 报错，
也不给错答案（与闭合判定的哲学一致）。

## 12.3 知识点全景图

```
常系数线性 ODE ──► 原子 (u,v,ω) ──► 叠加 γ=offset+ΣR
   │                  │                  │
   │ 特征方程 ±iω      │ SVD 半轴          │ Fourier 线性叠加
   │ 初值唯一性        │ Gram 行列式面积    │ 本轮链几何
   │ 谐振子/守恒律     │ Lagrange 曲率      │ 组合闭式曲率
   │                  │ 相位吸收           │ simplify/canonical
   │                  │ 双圆合成 C,D       │
   ▼                  ▼                  ▼
频率结构 analysis   反编译 decompose    类型系统 Curve/Arc
   │ 连分数/snap       │ DFT/正交性        │ 参数域/归一化
   │ 分数 gcd          │ ±k 配对           │ 中心差分 O(h²)
   │ 闭合定理          │ Nyquist           │ 梯形弧长
   │ 周期格            │ 共轭对称          │
   │ Q-rank/Bareiss    │ C_ε 复杂度        │
   │ 概周期            │ d 维 FFT          │
   ▼                  ▼                  ▼
        高维几何 ndview（d,n,k 三层维度）
           │ Jacobian / 第一基本形式 G=JᵀJ
           │ 体积元 √det G / 内蕴秩 rank(J)
           │ 解析切片（相位折进 u,v 旋转）
           │ 正交投影 / PCA(Eckart–Young) / JL
           │ 线性维数 vs 内蕴维数
           │ Givens 旋转 / SO(4) 双旋转
           ▼
        可视化 plot / 动画 animate
           逐段着色 / 面积元着色 / C-D 圆 / 本轮链 / 分数 lcm 公共周期
```

---

# 附录 A：一页速查

```
原子        R(t) = u cos θ + v sin θ,  θ = ω·t,  R'' = -ω²(R-center)
初值        u = R(0),  v = R'(0)/ω
速度        ω(-u sin θ + v cos θ)
加速度      -ω²(u cos θ + v sin θ) = -ω²(R - center)
偏导        ∂R/∂t_j = ω_j(-u sin θ + v cos θ)
半轴        a,b = √λ±(MᵀM),  M=[u v],  λ± = (p+r ± √((p-r)²+4q²))/2
            p=|u|², q=u·v, r=|v|²
面积        π|u∧v| = πab,  |u∧v|² = pr - q²
曲率(原子)  |u∧v| / |-u sin θ + v cos θ|³   （ω 抵消；分母是切向模长，非 |u cos θ - v sin θ|）
曲率(组合)  √(|v|²|a|² - (v·a)²) / |v|³   （全闭式）
曲率极值    长轴端点 κ=a/b²（最大），短轴端点 κ=b/a²（最小）
圆 ⟺       |u|=|v| 且 u⊥v      线段 ⟺ u∥v（含 u=0 或 v=0）
守恒        E=½ω²(|u|²+|v|²),  |L|=|ω||u∧v|,  dA/dt=½|L|
椭圆=双圆   Ce^{iθ}+De^{-iθ}:  u=C+D, v=i(C-D), a=|C|+|D|, b=||C|-|D||
逆公式      C=(u-iv)/2,  D=(u+iv)/2
FFT 反编译  u_k=c_k+c_{-k}, v_k=i(c_k-c_{-k})；nD: u=2Re c, v=-2Im c；Nyquist 不乘 2
复杂度      C_ε = min{N: max_m|γ_N-γ|≤ε}（相对椭圆原子+均匀参数化+整数频率）
闭合        ⟺ 频率比全有理；T = 2π/(ω_max·gcd(比值))
snap        相对容差 1e-9 + 分母上限 4096；两段式（先比值，再各自 snap 相除）
周期格      Λ={T∈R^d: ΩT∈2πZ}；矩形候选+后验验证；非矩形格留白(Smith)
Q-rank      各自有理时 闭合(d=1)⟺rank=1；非有理频率→None（与 closure 适用域不同）
环面        4 原子 ω∈{(p,0),(p,q),(p,-q),(0,q)}；面积 4π²Rr；周期格 (2π/p,2π/q)
纽结        u=v=t 对角切片；频率集 {p,p+q,p-q,q}；p=q 时 torus_knot 抛异常
切片        u'=u cos φ+v sin φ, v'=v cos φ-u sin φ, φ=Σ_fixed ω_j a_j（解析）
度量        G=JᵀJ, 体积元 √det G, 内蕴维数 rank(J)
投影        正交投影 1-Lipschitz（距离不放大）；PCA 能量最优；JL 随机保距
线性维数    PCA 95% 能量所需主成分数（平环面→4，≠内蕴维数 2）
```

# 附录 B：符号表

| 符号 | 含义 |
|---|---|
| $u,v$ | 原子初始位置 / 初始速度除以 $\omega$（$\mathbb{R}^n$） |
| $\omega$ | 角频率向量（$\mathbb{R}^d$）；$d=1$ 时标量 |
| $\theta$ | 相位 $=\omega\cdot t$ |
| $c,s$ | $\cos\theta,\sin\theta$ |
| $p,q,r$ | $\|u\|^2,\ u\cdot v,\ \|v\|^2$ |
| $M$ | $[u\ v]\in\mathbb{R}^{n\times2}$ |
| $G$ | Gram 矩阵 $M^{\mathsf T}M$（原子）或 $J^{\mathsf T}J$（流形） |
| $\sigma_1,\sigma_2$ | $M$ 的奇异值 = 半轴 $a,b$ |
| $u\wedge v$ | 外积，$\|u\wedge v\|=\sqrt{pr-q^2}$ |
| $C,D$ | 双圆合成的复振幅（正/反向） |
| $c_k$ | DFT 系数 |
| $\Omega$ | 频率矩阵（$N\times d$） |
| $J$ | Jacobian（$n\times d$） |
| $d,n,k$ | 参数维数 / 环境维数 / 可视化维数 |
| $\Lambda$ | 周期格 |
| $C_\varepsilon$ | 误差 $\le\varepsilon$ 所需最少原子数 |

# 附录 C：文件-API 索引

| 文件 | 主要 API |
|---|---|
| `rotor.py` | `MotionRotor`（evaluate/velocity/acceleration/partial/speed/curvature/gram/wedge_norm/semi_axes/amplitude/area/is_circular/is_segment/plane_basis/curve/trim） |
| `composition.py` | `MotionComposition`（evaluate/velocity/acceleration/partial/curvature/speed/omega_matrix/frequencies/amplitudes/spectrum/frequency_rank/is_closed/period/period_lattice/simplify/canonical/trim/curve） |
| `analysis.py` | `snap / fraction_gcd / closure_period / period_lattice / rational_rank` |
| `decompose.py` | `decompose / decomposition_error / complexity / decompose_manifold / decomposition_error_manifold / complexity_manifold / sample_manifold_grid` |
| `construct.py` | `circle / ellipse / from_complex / torus / torus_knot` |
| `curve.py` | `Curve`（evaluate/sample/velocity/tangent/curvature/arc_length/bounding_box/trim）/ `Arc`（evaluate/length/trim/start/end） |
| `ndview.py` | `jacobian / gram_matrix / volume_element / intrinsic_rank / sample_manifold / ambient_volume / slice_composition / project / projection_report / intrinsic_dimension / stratified_params / plot_nd_curve / plot_nd_manifold / plot_nd_cloud / plot_projection_panel / plot_intrinsic_spectrum / plot_slice_panels / animate_nd_rotation` |
| `plot.py` | `THEME / plot_curve / plot_epicycles / plot_atoms / plot_spectrum / plot_surface / plot_knot_3d / plot_error / preview` |
| `animate.py` | `animate_chain / animate_curve / animate_decompose / animate_surface` |
| `__init__.py` | 默认导出核心层（不含 plot/animate/ndview，避免引入 matplotlib） |

---

> **文档维护说明**：本文所有公式推导与数值验证基于 V0.3 内核当前代码。
> 若代码更新，请同步核对第十一章的不一致清单（尤其是曲率注释是否已修正）。
> 配套推导另见 `docs/CPR_Math/nD_manifold_and_projection.md`（高维投影专题）
> 与 `notebooks/motion_kernel_tour.ipynb`（29 cell 交互教程）。