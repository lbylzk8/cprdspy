# cprdspy.motion — 数学技术细节与原理

> 对应模块：`cprdspy/motion/`（rotor.py / composition.py / analysis.py / decompose.py / construct.py / curve.py）
> V0.3 内核，从 0 重建，与旧 `cprdspy.rotor` 并存互不依赖。
> 主题：**原子不是"圆"，而是常系数线性 ODE 的解。**

---

## 目录

1. [原子 = ODE 的解](#一原子--ode-的解)
2. [相位为什么消失了](#二相位为什么消失了)
3. [椭圆的闭式几何](#三椭圆的闭式几何)
4. [椭圆 = 两个反向圆](#四椭圆--两个反向圆)
5. [频率结构：闭合、周期格、Q-rank](#五频率结构)
6. [反编译：FFT → 椭圆原子](#六反编译fft--椭圆原子)
7. [曲面与纽结：多频原子](#七曲面与纽结多频原子)
8. [类型系统：Curve / Arc](#八类型系统curve--arc)
9. [与旧 rotor 模块的对照](#九与旧-rotor-模块的对照)

---

## 一、原子 = ODE 的解

### 1.1 定义

旧 rotor 模块把原子定义为复指数 $r e^{i(\omega t + \varphi)}$（圆）。
motion 把定义上移一层——**圆只是退化特例**，原子是常系数线性 ODE

$$
R''(t) = -\omega^2 R(t)
$$

的解。通解由特征方程 $\lambda^2 = -\omega^2$ 给出 $\lambda = \pm i\omega$，故

$$
\boxed{\ R(t) = u\cos(\omega t) + v\sin(\omega t)\ }
$$

其中两个向量参数取代了旧的三元组 $(r, \omega, \varphi)$：

$$
u = R(0) \quad \text{初始位置}, \qquad v = \frac{\dot{R}(0)}{\omega} \quad \text{初始速度/角频率}
$$

**验证**：$R(0) = u$；$\dot{R}(t) = \omega(-u\sin\omega t + v\cos\omega t)$，
$\dot{R}(0) = \omega v$。代入 ODE：
$R''(t) = -\omega^2(u\cos\omega t + v\sin\omega t) = -\omega^2 R(t)$。∎

### 1.2 (u, v) 的形状决定运动类型（完整分类）

$$
\begin{aligned}
\textbf{圆} &\iff |u| = |v| \ \text{且}\ u \perp v \\
\textbf{线段} &\iff u \parallel v \\
\textbf{椭圆} &\iff \text{其余（一般情形）}
\end{aligned}
$$

**证明**（利用 §3 的半轴公式 $a = \sigma_1,\ b = \sigma_2$，即 $M = [u\ v]$ 的奇异值）：

- **圆**：$\sigma_1 = \sigma_2$ 当且仅当 $M^TM = \sigma^2 I$，
  即 $\begin{pmatrix} |u|^2 & u\cdot v \\ u\cdot v & |v|^2 \end{pmatrix} = \sigma^2 I$，
  展开即 $|u| = |v| = \sigma$ 且 $u\cdot v = 0$。∎
- **线段**：$\sigma_2 = 0$ 当且仅当 $\det M^TM = |u|^2|v|^2 - (u\cdot v)^2 = 0$，
  由 Cauchy–Schwarz 等号成立条件即 $u \parallel v$。此时
  $R(t) = (u\cos\omega t + v\sin\omega t)$ 始终在 $\text{span}\{u\}$ 内，
  是一维简谐振动。∎
- 其余情形 $0 < \sigma_2 < \sigma_1$，轨迹是真正的椭圆。∎

代码判定（`is_circular` / `is_segment`）用相对容差 `rtol=1e-9` 按数量级缩放，
避免绝对容差的尺度依赖。

### 1.3 速度、加速度、加速度的"向心"解释

$$
\dot{R}(t) = \omega(-u\sin\theta + v\cos\theta), \qquad
\ddot{R}(t) = -\omega^2(u\cos\theta + v\sin\theta) = -\omega^2\big(R(t) - \text{center}\big)
$$

注意**加速度永远指向中心**（减去 center 后线性），这正是 ODE $R'' = -\omega^2 R$ 的几何化身：
原子运动在以 center 为原点的坐标系里永远"被拉回原点"。
椭圆轨道上向心加速度不是常数方向（不同于圆），但线性性保持不变。

---

## 二、相位为什么消失了

旧接口 `Rotor2D(r, ω, φ)` 的三元组是**冗余的**：相位 $\varphi$ 只是 $t$ 轴的平移。

motion 的论证：初始时刻 $t = 0$ 的构型 $(R(0), \dot{R}(0)) = (\omega u? \to)\ (u, \omega v)$
已经编码了全部自由度。把相位 $\varphi$ 吸收进 $u, v$：

$$
u = r(\cos\varphi, \sin\varphi), \qquad v = r(-\sin\varphi, \cos\varphi)
$$

则 $u\cos\omega t + v\sin\omega t = r(\cos(\omega t + \varphi), \sin(\omega t + \varphi))$。∎

也就是说：**任何带相位的圆转子都等价于某个 $(u,v)$ 无相位原子在 $t=0$ 的取值**。
参数化从 $(r, \omega, \varphi)$（3 个标量 + 隐含约束）变成 $(u, v)$（$2n$ 个自由向量），
在 $n$ 维空间中反而更自然——旧形式根本写不出 $n > 2$ 的椭圆。

`construct.circle()` 就是这个吸收的代码实现：

```python
u = [r·cos φ, r·sin φ]
v = [-r·sin φ, r·cos φ]   # v = i·u（90° 旋转）
```

---

## 三、椭圆的闭式几何

对 $R(t) = u\cos\theta + v\sin\theta$（$\theta = \omega t$），一切几何量**闭式**可得，
全程无数值微分。

### 3.1 半轴公式：$a, b = \sqrt{\lambda_\pm(M^TM)}$，$M = [u\ v]$

**推导**。设 $z = (\cos\theta, \sin\theta)^T \in \mathbb{R}^2$，$\|z\| = 1$。
则 $R - \text{center} = Mz$，轨迹是单位圆在线性映射 $M$ 下的像。
线性映射把单位圆映为半轴等于 $M$ 的奇异值 $\sigma_1 \ge \sigma_2$ 的椭圆
（这是 SVD 的几何定义）。而

$$
M^TM = \begin{pmatrix} u\cdot u & u\cdot v \\ u\cdot v & v\cdot v \end{pmatrix}
= \begin{pmatrix} p & q \\ q & r \end{pmatrix}
$$

的特征值 $\lambda_\pm$ 满足 $\sigma_i^2 = \lambda_i$，特征方程：

$$
\lambda^2 - (p+r)\lambda + (pr - q^2) = 0
\ \Longrightarrow\ 
\lambda_\pm = \frac{p + r \pm \sqrt{(p-r)^2 + 4q^2}}{2}
$$

$$
\boxed{\ a = \sqrt{\lambda_+}, \quad b = \sqrt{\lambda_-}\ }
$$

代码 `semi_axes()` 逐项实现，并对 $b^2 < 0$（浮点噪声）截断为 0（退化成线段）。∎

### 3.2 面积公式：$\text{Area} = \pi|u \wedge v| = \pi ab$

**推导一（行列式/Jacobian）**：椭圆是单位圆的线性像，面积被放大
$|\det M| = \sqrt{\det M^TM} = \sqrt{pr - q^2}$ 倍；
而 $|u\wedge v|^2 = |u|^2|v|^2 - (u\cdot v)^2 = pr - q^2$（Lagrange 恒等式），
单位圆面积为 $\pi$，故面积 $= \pi\sqrt{pr-q^2} = \pi|u\wedge v| = \pi ab$（由 $\pi ab = \pi\sqrt{\lambda_+\lambda_-} = \pi\sqrt{\det M^TM}$ 一致）。∎

**推导二（Green 定理）**：面积 $= \frac12\oint (x\,dy - y\,dx)$，
代入参数式直接积分也得同一结果。

代码 `wedge_norm()` 返回 $\sqrt{\max(\det M^TM, 0)}$，`area()` 乘 $\pi$。

### 3.3 曲率闭式：$\kappa = \dfrac{|u \wedge v|}{|u\cos\theta - v\sin\theta|^3}$（ω 抵消！）

**推导**。经典公式 $\kappa = \frac{|v_{\text{速度}} \wedge a|}{|v_{\text{速度}}|^3}$。
记速度 $\dot{R} = \omega(-u\sin\theta + v\cos\theta)$，
加速度 $\ddot{R} = -\omega^2(u\cos\theta + v\sin\theta)$。分子：

$$
|\dot{R} \wedge \ddot{R}| = |-\omega^3\, (-u\sin\theta + v\cos\theta) \wedge (u\cos\theta + v\sin\theta)|
$$

外积展开（利用 $u\wedge u = v\wedge v = 0$、$v \wedge u = -u \wedge v$）：

$$
(-u\sin\theta + v\cos\theta)\wedge(u\cos\theta + v\sin\theta)
= -u\wedge v\,\sin^2\theta - u\wedge v\,\cos^2\theta = -u\wedge v
$$

故分子 $= \omega^3 |u\wedge v|$。分母：

$$
|\dot{R}|^3 = \omega^3\,|u\cos\theta - v\sin\theta|^3
\quad(\text{因 } |-u\sin\theta + v\cos\theta| = |u\cos\theta - v\sin\theta| \text{，正交旋转不变范数})
$$

**$\omega^3$ 完全抵消**：

$$
\boxed{\ \kappa(\theta) = \frac{|u\wedge v|}{|u\cos\theta - v\sin\theta|^3}\ }
$$

几何解读：分子是常数（椭圆的"内禀弯曲量" $\propto$ 面积），
分母在椭圆短轴端点最小 → 曲率最大 $a/b^2$，长轴端点曲率最小 $b/a^2$（与经典椭圆公式一致）。∎

组合的曲率用对称形式（GA 无坐标公式，任意维）：

$$
\kappa = \frac{\sqrt{|v|^2|a|^2 - (v\cdot a)^2}}{|v|^3}
$$

其中 $v, a$ 由各原子解析速度/加速度**相加**得到——线性叠加下微分算子可分配，
所以组合曲率同样是闭式，`np.gradient` 完全不用。

### 3.4 速度模长与弧长

$$
|\dot{R}(t)| = \omega\,| -u\sin\theta + v\cos\theta |
$$

（注意 $\omega$ 取绝对值——负频率反转方向但不改变速率的符号。）
弧长 $s(t) = \int_0^t |\dot R|\,d\tau$ 在 `Curve.arc_length` 中用梯形积分。

---

## 四、椭圆 = 两个反向圆

### 4.1 分解与合成（`from_complex` 的数学）

任何椭圆原子都可以写成两个反向旋转的圆之和：

$$
C e^{i\theta} + D e^{-i\theta} = (C + D)\cos\theta + i(C - D)\sin\theta
$$

**推导**：$e^{\pm i\theta} = \cos\theta \pm i\sin\theta$，代入展开即得。∎

对应关系（与原子定义 $R = u\cos\theta + v\sin\theta$ 比较，$u = (C+D)_{\text{实向量}}, v = i(C-D)$）：

$$
u = C + D, \qquad v = i(C - D)
$$

**半轴的显式公式**：设 $C, D$ 为复数，则

$$
\boxed{\ a = |C| + |D|, \qquad b = \big||C| - |D|\big|\ }
$$

**证明**：$\sigma_1^2 = \lambda_+$ 是 $M^TM$ 的大特征值。计算
$|u|^2 = |C+D|^2 = |C|^2 + |D|^2 + 2\,\mathrm{Re}(C\bar D)$，
$|v|^2 = |C - D|^2 = |C|^2 + |D|^2 - 2\,\mathrm{Re}(C\bar D)$，
$u\cdot v = \mathrm{Re}(u\bar v) = \mathrm{Re}\big((C+D)\overline{i(C-D)}\big) = \mathrm{Im}\big(\bar{C}D - C\bar D\big) \cdot(\pm)$
——直接算 $M^TM$ 的迹与行列式更干净：

$$
\operatorname{tr}(M^TM) = |u|^2 + |v|^2 = 2(|C|^2 + |D|^2)
$$

$$
\det M^TM = |u\wedge v|^2 = |(C+D)\wedge i(C-D)|^2 = \big(|C|^2 - |D|^2\big)^2
$$

（外积 $z \wedge iz$ 的模长 $= |z|^2$ 对任意复向量成立，几何上是 90° 旋转保面积。）

于是

$$
\lambda_\pm = \frac{\operatorname{tr} \pm \sqrt{\operatorname{tr}^2 - 4\det}}{2}
= |C|^2 + |D|^2 \pm 2|C||D| = (|C| \pm |D|)^2
$$

开方即 $a = |C| + |D|$，$b = ||C| - |D||$。∎

**特例**：
- $D = 0$：$a = b = |C|$，圆（正向旋转）。
- $|C| = |D|$：$b = 0$，线段（两个等幅反向圆合成一维振动——这正是 motion 文档
  "椭圆 = 两个反向圆" 测试用例的退化方向）。

### 4.2 反过来：原子 → 复振幅（正编译）

由 $\ u = C + D,\ v = i(C-D)\ $ 解线性方程组：

$$
C = \frac{u - iv}{2}, \qquad D = \frac{u + iv}{2}
$$

这就是 §6 反编译公式 $u_k = c_k + c_{-k},\ v_k = i(c_k - c_{-k})$ 的代数来源。

---

## 五、频率结构

### 5.1 snap：相对容差的有理化

```python
frac = Fraction(x).limit_denominator(max_den)   # max_den = 4096
if abs(float(frac) - x) <= rel_tol * abs(x):    # 相对容差 rel_tol = 1e-9
    return frac
return None
```

**为什么相对容差是关键修复**：
- $7000.0000001 \to 7000$：误差 $10^{-7}$ 相对于 $7000$ 是 $1.4\times10^{-11} \ll 10^{-9}$？不——相对误差是 $10^{-7}/7000 \approx 1.4\times 10^{-11}$，通过。旧绝对容差 $10^{-8}$ 下 $|10^{-7}| > 10^{-8}$ 误判失败。
- $\sqrt2$：在分母 $\le 4096$ 的分数中最佳逼近误差 $\gtrsim \frac{1}{2\cdot 4096^2\sqrt2} \approx 2\times 10^{-8}$，相对误差 $\approx 1.4\times 10^{-8} > 10^{-9}$，判为无理。✓

连分数理论保证：$\liminf_{q\to\infty} q\|q\alpha\| \le 1/\sqrt5$，分母受限时无理数的最佳有理逼近误差有下界，容差与分母上限共同把"数值上是有理数"和"数学上是无理数"干净地分开。

### 5.2 两段式比值判定（`_ratios`）

1. **先直接 snap 比值** $\omega_k / \omega_{\max}$：处理"单独无理但比例有理"的情形
   （如 $\pi$ 与 $2\pi$——两者都是无理数，比值 $1/2$ 是精确有理数，周期仍然存在！旧模块逐频率 snap 会在这里失败）；
2. **失败再分别 snap 频率本身再相除**：处理整数频率大数值
   （$7000/1$ 的比值分母是 1，直接 snap 比值本来就该成功；第二段兜底覆盖其他边界）；
3. 之后**全部用精确 `Fraction` 运算**，不再有浮点阈值。

### 5.3 最小正周期

$$
T = \frac{2\pi}{\omega_{\max}\cdot g}, \qquad g = \gcd_{\text{分数}}\left(\frac{\omega_k}{\omega_{\max}}\right)
$$

其中分数 gcd 沿用 $\gcd(a/b, c/d) = \gcd(a,c)/\operatorname{lcm}(b,d)$。
注意归一化到最大频率：由于比值是相对 $\omega_{\max}$ 的，周期公式相应乘回 $\omega_{\max}$。

### 5.4 周期格（d > 1）

频率为向量 $\omega \in \mathbb{R}^d$（$\theta = \omega \cdot t$）时，周期从一个数推广成格：

$$
\Lambda = \{T \in \mathbb{R}^d : \omega_k \cdot T \in 2\pi\mathbb{Z},\ \forall k\}
$$

当前实现：每个参数方向 $j$ 独立求该列频率的公共周期 $T_j$，组成矩形格候选
$T = (T_1, \ldots, T_d)$，然后**后验验证**：

$$
\left|\frac{(\Omega T)_k}{2\pi} - \operatorname{round}\frac{(\Omega T)_k}{2\pi}\right| \le 10^{-7}(1 + |(\Omega T)_k|)
$$

全部残差为整数才返回；否则返回 `None`（不给错答案）。
**未实现**：非矩形格（频率矩阵需要 Smith 标准形才能求格基），是刻意留白。

### 5.5 Q-rank（`rational_rank`）

频率集合在 $\mathbb{Q}$ 上的线性维数：

$$
\operatorname{rank}_{\mathbb{Q}}(\Omega) = \dim_{\mathbb{Q}} \operatorname{span}_{\mathbb{Q}}\{\omega_1, \ldots, \omega_N\}
$$

d = 1 时：**闭合 ⟺ rank = 1**（所有频率都是一个有理数的倍数）。

算法：
1. 每个频率 snap 到 `Fraction`（失败 → 返回 `None`，交给概周期理论）；
2. 通分：$D = \operatorname{lcm}(\text{所有分母})$，化成整数矩阵；
3. **无除法 Bareiss 式整数消元**求秩——全程 Python 大整数精确，
   不引入任何浮点误差。

---

## 六、反编译：FFT → 椭圆原子

### 6.1 核心恒等式：一个谐波 = 一个椭圆原子

$$
c_k e^{ik\theta} + c_{-k} e^{-ik\theta} = (c_k + c_{-k})\cos k\theta + i(c_k - c_{-k})\sin k\theta
$$

**推导**：$e^{\pm ik\theta} = \cos k\theta \pm i\sin k\theta$，两式相加/相减。∎

与 §4.1 对照：**配对 ±k 之后恰好是一个椭圆原子**

$$
u_k = c_k + c_{-k}, \qquad v_k = i(c_k - c_{-k})
$$

（正是 §4.2 逆公式中 $C = c_k$, $D = c_{-k}$ 的情形。）
而旧 rotor 模块把 $\pm k$ 当作**两个独立的圆 Rotor**——数学上等价但谱不最简：
椭圆原子数是圆原子数的一半。

### 6.2 2D 算法（`_atoms_2d`）

复采样 $z_m = \gamma(2\pi m/M)$，$m = 0..M-1$，一次复 FFT：

$$
c_k = \frac{1}{M}\sum_{m=0}^{M-1} z_m\, e^{-2\pi i km/M}, \qquad k = -\tfrac{M}{2}, \ldots, \tfrac{M}{2}-1
$$

（除以 $M$ 是因为 numpy 的 FFT 不归一化。）由离散 Fourier 展开的唯一性，
$\gamma(\theta) = \sum_k c_k e^{ik\theta}$ 在采样点上精确成立。

对 $k = 1..K$（$K = \lfloor M/2\rfloor$）逐对生成原子 $(u_k, v_k, k)$。

**Nyquist 项的特殊处理**（$k = K$ 且 $M$ 偶数）：$e^{iK\theta}$ 与 $e^{-iK\theta}$
在采样网格上取值相同（$e^{2\pi i K m / M} = e^{\pm \pi i m} = (-1)^m$），
系数自共轭 $c_K = c_{-K}$，此时

$$
u_K = c_K \ (\text{不再乘/加}), \qquad v_K = 0
$$

若误乘 2 会把 Nyquist 分量加倍——经典的 FFT 反编译 bug。

**均值项**：$c_0$ 是常数（组合的 center）。

**空原子丢弃**：FFT 对光滑曲线给出 $\sim 10^{-16}$ 量级的浮点噪声系数，
按相对阈值 `rtol=1e-12 * max scale` 丢弃，避免谱里塞满"幽灵原子"。

### 6.3 3D/nD 算法（`_atoms_nd`）

每个坐标分量一路**实**采样 FFT：$x \in \mathbb{R}^{M \times n}$，`np.fft.fft(x, axis=0)/M`。

对第 $i$ 个坐标：
$$
a_k^{(i)} = 2\,\mathrm{Re}\, c_k^{(i)}, \qquad b_k^{(i)} = -2\,\mathrm{Im}\, c_k^{(i)}
$$

**推导**：实信号满足共轭对称 $c_{-k} = \overline{c_k}$，代入 §6.1：
$u = c_k + \overline{c_k} = 2\,\mathrm{Re}\,c_k$；
$v = i(c_k - \overline{c_k}) = i \cdot 2i\,\mathrm{Im}\,c_k = -2\,\mathrm{Im}\,c_k$。∎

原子即 $u_k = (a_k^{(1)}, \ldots, a_k^{(n)})$，$v_k = (b_k^{(1)}, \ldots, b_k^{(n)})$。
Nyquist 项同样只取实部、$b = 0$。

### 6.4 排序键：几何振幅 σ₁

截断顺序按**半长轴** $\sigma_1$（`amplitude()`）降序，而不是 $|c_k|$ 或 $\max(|u|,|v|)$。

**理由**：$\sigma_1 = |C| + |D|$ 精确度量该原子对轨迹形状的最大偏移贡献
（椭圆上任一点到中心距离 $\le a$，且在长轴端点取等）。
$|c_k|$ 只度量单个圆分量的幅度，当 $c_k \approx c_{-k}$（接近线段）时
会低估、当 $c_k \approx -c_{-k}$（接近圆）时会持平——$\sigma_1$ 与"截断后的视觉误差"最贴近。

误差度量（`decomposition_error`）：位置空间最大误差
$\max_m \|\gamma(t_m) - z_m\|_2$（$L_\infty$ 而非 $L^2$，保证最坏点的视觉精度）。

### 6.5 复杂度函数 $C_\varepsilon$（`complexity`）

$$
C_\varepsilon(\gamma) = \min\{N : \max_m \|\gamma_N(t_m) - \gamma(t_m)\| \le \varepsilon\}
$$

按 $\sigma_1$ 降序逐个加入原子直到误差达标。**重要限定**（文档原文）：
这是**相对于"椭圆原子 + 均匀参数化 + DFT 整数频率"**的复杂度，
不是曲线的几何不变量——换参数化、换原子类型都会变。非整数频率的稀疏拟合
（variable projection / ESPRIT）属于 $C_\varepsilon$ 的研究路线，刻意留白。

---

## 七、曲面与纽结：多频原子

### 7.1 环面 = 4 个多频原子（`torus`）

参数 $(u, v) \in \mathbb{R}^2$，$\omega = (p, 0), (p, q), (p, -q), (0, q)$：

$$
x + iy = R e^{ipu} + \frac{r}{2} e^{i(pu + qv)} + \frac{r}{2} e^{i(pu - qv)}, \qquad
z = r\sin(qv)
$$

**验证这是标准环面**：对固定 $v$，前两项半径为 $R$ 的圆 + 半径 $r/2$ 的两个反向圆
$= R + r\cos(qv)$ 的径向偏移（由 §4.1，两个反向等幅圆合成实数线段振动 $r\cos qv$）；
$z = r\sin(qv)$。合起来正是环面参数化
$(R + r\cos qv)(\cos pu, \sin pu) + (0, 0, r\sin qv)$。∎

原子清单（代码注释）：

| # | 运动 | ω | 类型 |
|---|------|-----|------|
| 1 | 主圆 $Re^{ipu}$ | $(p, 0)$ | 圆 |
| 2 | $r/2\, e^{i(pu+qv)}$ | $(p, q)$ | 圆 |
| 3 | $r/2\, e^{i(pu-qv)}$ | $(p, -q)$ | 圆 |
| 4 | $z = r\sin(qv)$ | $(0, q)$ | **退化转子**（u = 0，线段振动） |

注意原子 4 的 $u = 0$：motion 允许（只要 $v \neq 0$），这在旧的圆表示里无法表达
——$(u,v)$ 表示天然涵盖退化情形，无需特判。

**对角切片**：$u = v = t$ 代入即得 $(p, q)$ 环面纽结——**曲线是曲面的对角切片**。
频率集合变为 $\{p,\ p+q,\ p-q,\ q\}$，这正是"频率结构"刻画纽结类型的代数入口。

### 7.2 纽结曲线（`torus_knot`）

直接构造 4 个 $d=1$ 原子（三个圆原子 + 一个线段原子），
与 `torus(R,r,p,q)` 在 $u=v=t$ 上的限制**完全一致**（测试覆盖到 $10^{-12}$）。

闭合性：纽结闭合 ⟺ $p, q$ 互质（此时频率集合的分数 gcd $= 1$，
$T = 2\pi$；不互质时实际是 $(p/d, q/d)$ 纽结重复 $d$ 次）。

### 7.3 曲面的微分几何

$\partial R/\partial u$、$\partial R/\partial v$ 由 `partial(t, axis)` 闭式给出：

$$
\frac{\partial R}{\partial t_j} = \omega_j(-u\sin\theta + v\cos\theta)
$$

面积元 $|\partial_u R \times \partial_v R|$ 用于可视化着色
（如环面总面积 $\int |\partial_u \times \partial_v|\,du\,dv = 4\pi^2 Rr$，测试覆盖）。

---

## 八、类型系统：Curve / Arc

V0.2 类型系统的最小落地：

- **Curve** = 参数化映射 $\gamma: [t_0, t_1] \to \mathbb{R}^n$，可选解析导数。
  有解析式就用闭式；否则中心差分：
  $$v \approx \frac{\gamma(t+h) - \gamma(t-h)}{2h},\quad
  a \approx \frac{\gamma(t+h) - 2\gamma(t) + \gamma(t-h)}{h^2}$$
- **Arc** = 参数子域限制，用归一化参数 $s \in [0,1]$ 求值：
  $$\alpha(s) = \gamma(a + s(b-a))$$

一旦 Curve 存在，"分段画花瓣"就不再是绘图技巧，而是 `trim` 一个区间——
分段几何（DISCONTINUOUS_GUIDE）被类型系统自然吸收。

---

## 九、与旧 rotor 模块的对照

| 方面 | 旧 `rotor` | 新 `motion` |
|------|-----------|-------------|
| 原子定义 | $r e^{i(\omega t+\varphi)}$（圆） | $u\cos\omega t + v\sin\omega t$（ODE 解） |
| 自由度 | $(r,\omega,\varphi)$，相位冗余 | $(u, v)$，相位已吸收 |
| 覆盖形状 | 只有圆 | 圆 / 椭圆 / 线段（统一） |
| 空间 | 2D 复数 / 3D 四元数 / nD Clifford | $\mathbb{R}^n$ 原生，$n$ 任意 |
| 参数维数 | $d=1$ | $d$ 任意（曲线 / 曲面 / 体） |
| 导数/曲率 | 数值微分（`np.gradient`） | 全闭式 |
| 半轴/面积 | 无 | $M^TM$ 特征值闭式 |
| 闭合判据 | 绝对容差 + 经验阈值（有误判） | 相对容差两段式 + 精确 Fraction |
| d>1 周期 | 无 | 周期格（矩形格 + 后验验证） |
| FFT 反编译 | 谱 $(\omega,r,\varphi)$ 往返（圆原子） | **椭圆原子**配对（原子数减半），Nyquist 正确 |
| 排序键 | 频率 | 几何振幅 $\sigma_1$ |
| 谱线合并 | `simplify()` 复数加法合并 | `simplify()` 向量精确合并 + `canonical()` 负频率翻正 |

**负频率的规范形**（`canonical()`）：$(u, v, \omega)$ 与 $(u, -v, -\omega)$
生成同一条曲线（$\cos(-\theta) = \cos\theta$，$-\!v\sin(-\theta) \to$ 相同轨迹），
故可整体把 $\omega < 0$ 的项翻正：

$$
(u, v, \omega) \mapsto (u, -v, -\omega) \quad \text{当 } \omega < 0
$$

这对应 Fourier 语言里"把负频率系数并入正频率"，使谱表示唯一。

**为什么不提供 `__hash__`**：浮点相等与哈希无法自洽（旧 `Rotor2D` 的 hash 用
`round(x, 10)` + `phase % 2π`，会撞哈希/不相等不一致）。motion 有意省略，
等值判断只靠 `np.array_equal`。

---

## 附：一页速查

```
原子        R(t) = u cos θ + v sin θ,  θ = ω·t,  R'' = -ω² R
速度        ω(-u sin θ + v cos θ)
加速度      -ω²(u cos θ + v sin θ)  =  -ω²(R - center)
半轴        a, b = √λ±(MᵀM),  M = [u v],  λ± = (p+r ± √((p-r)²+4q²))/2
面积        π|u∧v| = πab,  |u∧v|² = |u|²|v|² − (u·v)²
曲率(原子)  |u∧v| / |u cos θ − v sin θ|³   （ω 抵消）
曲率(组合)  √(|v|²|a|² − (v·a)²) / |v|³   （全闭式）
圆 ⟺       |u|=|v| 且 u⊥v      线段 ⟺ u∥v
椭圆=双圆   C e^{iθ} + D e^{-iθ}:  u = C+D, v = i(C−D), a = |C|+|D|, b = ||C|−|D||
FFT 反编译  u_k = c_k + c_{−k},  v_k = i(c_k − c_{−k})；Nyquist 项不乘 2
闭合        ⟺ 频率比全有理；T = 2π/(ω_max · gcd(比值))
周期格      Λ = {T ∈ R^d : ΩT ∈ 2πZ}；当前实现矩形格候选 + 后验验证
Q-rank      闭合(d=1) ⟺ rank_Q(Ω) = 1；非有理频率返回 None
环面        4 原子 ω ∈ {(p,0),(p,q),(p,−q),(0,q)}；u=v=t 切片 = (p,q) 纽结
纽结频率集  {p, p+q, p−q, q}
```
