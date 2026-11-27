# cprdspy.rotor — 数学技术细节与原理

> 对应模块：`cprdspy/rotor/`（rotor2d.py / rotor3d.py / rotor_clifford.py / trace.py / factory.py）
> 主题：**几何 = 运动的组合**。圆周运动（Rotor）是基本原子，叠加即 Fourier 级数的几何化身。

---

## 目录

1. [核心定义：从复数到 Clifford 代数](#一核心定义)
2. [2D Rotor 的完整推导](#二-2d-rotor-的完整推导)
3. [组合与 Fourier 级数](#三组合与-fourier-级数)
4. [闭合性判据与最小正周期](#四闭合性判据与最小正周期)
5. [3D Rotor 与四元数](#五3d-rotor-与四元数)
6. [nD Rotor 与 Clifford 代数](#六nd-rotor-与-clifford-代数)
7. [微分几何：GA 曲率与挠率](#七微分几何)
8. [与经典曲线的对应](#八与经典曲线的对应)

---

## 一、核心定义

### 1.1 三种代数结构下的同一个 Rotor

| 维度 | 代数结构 | Rotor 形式 |
|------|---------|-----------|
| 2D | 复数 $\mathbb{C} \cong Cl(2)^+$ | $e^{i\theta}$ |
| 3D | 四元数 $\mathbb{H} \cong Cl(3)^+$ | $\exp(-B\theta/2)$ |
| nD | Clifford 代数 $Cl(n)$ | $\exp(-B\theta/2)$ |

三者是**同一个数学对象在不同维度上的化身**：作用在某个平面上的匀速旋转。

### 1.2 统一参数

每个 Rotor 由三元组 $(r, \omega, \varphi)$ 给定：

- $r$：半径（振幅）
- $\omega$：角频率（带符号，符号决定旋转方向）
- $\varphi$：初相位

组合再加一个平移自由度 center：

$$
\gamma(t) = \text{center} + \sum_{k=1}^{N} R_k(t)
$$

---

## 二、2D Rotor 的完整推导

### 2.1 定义

$$
R(r, \omega, \varphi; t) = r \cdot e^{i(\omega t + \varphi)}
$$

由欧拉公式

$$
e^{i\theta} = \cos\theta + i\sin\theta
$$

展开为实部/虚部：

$$
R(t) = r\cos(\omega t + \varphi) + i\, r\sin(\omega t + \varphi)
$$

即复平面上半径 $r$、角速度 $\omega$ 的匀速圆周运动，起始角度为 $\varphi$。

**速度与加速度**（对 $t$ 求导）：

$$
\dot{R}(t) = i\omega r\, e^{i(\omega t+\varphi)}, \qquad
\ddot{R}(t) = -\omega^2 r\, e^{i(\omega t+\varphi)} = -\omega^2 (R - \text{center})
$$

即**向心加速度**：始终指向圆心，大小 $\omega^2 r$。这正是匀速圆周运动的判据
$\ddot{R} = -\omega^2 R$（motion 模块把它升级为原子的定义，见姊妹篇）。

### 2.2 导数仍是 Rotor（代码中的 `derivative()`）

$$
\dot{R}(t) = i\omega r\, e^{i(\omega t + \varphi)} = \underbrace{|\omega|\, r}_{\text{新半径}} \; e^{i(\omega t + \varphi + \frac{\pi}{2}\operatorname{sgn}\omega)}
$$

推导：$i = e^{i\pi/2}$，所以 $i\omega r = |\omega| r\, e^{i(\pi/2)\operatorname{sgn}\omega}$
（当 $\omega < 0$ 时方向翻转，用 $\operatorname{sgn}$ 保持几何一致）。

结论：**速度本身也是一个 Rotor** —— 半径放大 $|\omega|$ 倍、相位超前 $\pi/2$、频率不变。
切向量永远超前位置向量 $90°$（逆时针时）或落后 $90°$（顺时针时）。

### 2.3 共轭 = 反转旋转方向

$$
\overline{R}(t) = r\, e^{-i(\omega t + \varphi)} \quad\Longleftrightarrow\quad R_{\text{conj}} = R(r, -\omega, -\varphi)
$$

共轭在代数上把 $e^{i\theta}$ 换成 $e^{-i\theta}$，几何上镜像反转旋转方向。
在 Fourier 分解中，共轭项负责负频率部分（见 §6.2 反编译公式）。

### 2.4 代数运算的几何意义

| 运算 | 结果 | 几何意义 |
|------|------|---------|
| $R_1 + R_2$ | `RotorComposition` | 运动叠加（本轮链） |
| $c \cdot R$ | $R(cr, \omega, \varphi)$ | 整体缩放 |
| $-R$ | $R(-r, \omega, \varphi)$ | 关于中心对称 |

**缩放的推导**：$c \cdot r e^{i(\omega t+\varphi)} = (cr)\,e^{i(\omega t+\varphi)}$ —— 缩放只进半径不进频率，因为频率是运动的内在属性而非幅度属性。

---

## 三、组合与 Fourier 级数

### 3.1 组合的定义

$$
\gamma(t) = \text{center} + \sum_{k=1}^{N} r_k\, e^{i(\omega_k t + \varphi_k)}
$$

### 3.2 与 Fourier 级数的关系（关键定理）

周期为 $2\pi$ 的函数的复指数 Fourier 级数：

$$
f(t) = \sum_{k=-\infty}^{\infty} c_k\, e^{ikt}, \qquad
c_k = \frac{1}{2\pi}\int_0^{2\pi} f(t)\, e^{-ikt}\, dt
$$

**一一对应**：每个 Fourier 项 $c_k e^{ikt}$ 就是一个 Rotor，其中

$$
r_k = |c_k|, \quad \omega_k = k, \quad \varphi_k = \arg c_k
$$

因此：

- **有限 Rotor 组合 = 有限 Fourier 和**（截断级数）
- **无限 Rotor 级数 → 任意周期曲线**（依 $L^2$ 收敛，由 Riesz–Fischer 定理保证）

几何图像即**托勒密本轮-均轮系统**：大圆上套小圆、小圆上再套更小的圆，
笔尖轨迹就是叠加曲线。Fourier 分析在 19 世纪重新发现了这个公元前 2 世纪的几何模型。

### 3.3 同频率项合并（`simplify()` 的数学依据）

两个同频率 Rotor 之和仍是单个 Rotor：

$$
r_1 e^{i(\omega t + \varphi_1)} + r_2 e^{i(\omega t + \varphi_2)}
= R\, e^{i(\omega t + \Phi)}
$$

其中合并复振幅 $z = r_1 e^{i\varphi_1} + r_2 e^{i\varphi_2}$（普通复数加法），然后

$$
R = |z|, \qquad \Phi = \arg z
$$

**证明**：提取公因子
$r_1 e^{i\varphi_1} + r_2 e^{i\varphi_2} = e^{i\omega t}(r_1 e^{i\varphi_1} + r_2 e^{i\varphi_2})$，
括号内是与 $t$ 无关的复常数，写成极坐标即得。∎

推论：**每个频率至多出现一次**（合并后），组合的"谱"$(\omega_k, r_k, \varphi_k)$ 是良定义的。
振幅 $|z| \le \text{tol}$ 的项直接丢弃——两个反向等幅 Rotor 恰好抵消成静止。

---

## 四、闭合性判据与最小正周期

### 4.1 定理

$$
\frac{\omega_i}{\omega_j} \in \mathbb{Q} \ \ \forall i,j
\ \Longrightarrow\ \text{闭合轨道（周期运动）}
$$

$$
\exists\ \frac{\omega_i}{\omega_j} \notin \mathbb{Q}
\ \Longrightarrow\ \text{准周期轨道（Kronecker 稠密）}
$$

**证明概要**（闭合方向）：
设所有频率为 $\omega_k = g \cdot \frac{p_k}{q_k}$（$g = \gcd$ 的分数意义见下），
取 $T = 2\pi/g$，则 $\omega_k T = 2\pi p_k / q_k$。
再取 $T' = q_1 q_2 \cdots q_N \cdot T$，则 $\omega_k T' \in 2\pi\mathbb{Z}$ 对所有 $k$ 成立，
故 $\gamma(t + T') = \gamma(t)$。∎

（稠密方向）：两个频率比 $\omega_1/\omega_2 \notin \mathbb{Q}$ 时，
映射 $t \mapsto (\omega_1 t \bmod 2\pi, \omega_2 t \bmod 2\pi)$ 的像在环面 $T^2$ 上稠密
（Kronecker 定理），轨迹永不重复但递归地逼近自身。

### 4.2 分数 gcd 与最小正周期

对有理频率，最小正周期为：

$$
T = \frac{2\pi}{\gcd(\omega_1, \ldots, \omega_N)}
$$

其中分数 gcd 定义为：

$$
\gcd\!\left(\frac{a}{b}, \frac{c}{d}\right) = \frac{\gcd(a, c)}{\operatorname{lcm}(b, d)}
$$

**推导**：$\frac{a}{b}$ 与 $\frac{c}{d}$ 的最大公因子 $g = \frac{p}{q}$ 必须满足
$\frac{a/b}{p/q} = \frac{aq}{bp}$ 与 $\frac{c/d}{p/q} = \frac{cq}{dp}$ 都是整数，
即 $p \mid a, p \mid c$（取最大 → $\gcd(a,c)$）且 $q$ 是 $b/q, d/q$ 分别整除
$a, c$ 所允许的最大分母 → $q = \operatorname{lcm}(b,d)$（要求 $b \mid aq \cdot$ …，标准结论）。
等价地，gcd 是使两个频率都是它整数倍的最大有理数。∎

代码中用 `Fraction(f).limit_denominator(10000)` 先把浮点频率化为精确分数，
再逐项做 `fraction_gcd`。

### 4.3 数值实现的两处经验阈值（旧模块）

旧 rotor 模块的 `is_closed()` 用：

1. `Fraction(ratio).limit_denominator(1000)` —— 比值的分母上限；
2. `lcm < 10000` —— 分母最小公倍数上限（控制周期长度不至于天文数字）。

**已知缺陷**（motion 模块文档明确指出并修复）：

- 对 $1$ 与 $7000.0000001$：比值 $\approx 7000$ 的分母在 1000 以内找不到好近似 → 误判"不闭合"；
- 对 $997$ 与 $991$：比值 $\approx 1.006$ 分母极小 → 误判"闭合"。

根因是**绝对容差** `tol=1e-8` 对大数值失效。motion 的修复方案见姊妹篇 §5。

---

## 五、3D Rotor 与四元数

### 5.1 定义

$$
R(r, \omega, \varphi; t) = r\left[\cos(\omega t + \varphi)\, e_1 + \sin(\omega t + \varphi)\, e_2\right]
$$

其中 $e_1, e_2$ 是旋转平面内两个**正交单位向量**（构造时做归一化 + Gram–Schmidt 正交化）：

$$
e_2' = \frac{e_2 - (e_2 \cdot e_1)\, e_1}{\|e_2 - (e_2 \cdot e_1)\, e_1\|}
$$

### 5.2 四元数形式

把 $R(t)$ 写成对初始向量 $r e_1$ 的旋转作用：

$$
R(t) = q(t)\,(r e_1)\,q(t)^*
$$

其中单位四元数（轴角形式）：

$$
q(t) = \cos\frac{\theta(t)}{2} + \sin\frac{\theta(t)}{2}\,\mathbf{n},
\qquad \theta(t) = \omega t + \varphi,\ \ \mathbf{n} = \frac{e_1 \times e_2}{\|e_1\times e_2\|}
$$

**为什么是半角**：三明治积 $v \mapsto q v q^*$ 把向量旋转 $2\times$(四元数的角度)。
推导要点：设 $q = \cos\frac{\theta}{2} + \sin\frac{\theta}{2}\mathbf{n}$，把 $v$ 分解为
平行于轴的 $v_\parallel$ 与垂直的 $v_\perp$。平行分量交换（$q v_\parallel = v_\parallel q$）故
$q v_\parallel q^* = v_\parallel$；垂直分量反对易，展开实部/虚部可得

$$
q\, v_\perp\, q^* = v_\perp \cos\theta + (\mathbf{n} \times v_\perp)\sin\theta
$$

即绕轴转 $\theta$ 角。因此要在平面内转过 $\theta(t) = \omega t + \varphi$，
四元数必须用半角 $\theta/2$ 参数化。∎

代码实现（`_quat_rotate`）：把 $v$ 嵌成纯虚四元数 $[0, v_x, v_y, v_z]$，
做两次四元数乘法取虚部。四元数乘法表由
$i^2 = j^2 = k^2 = ijk = -1$ 逐项展开：

$$
(w_1, \mathbf{v}_1)(w_2, \mathbf{v}_2) = (w_1 w_2 - \mathbf{v}_1 \cdot \mathbf{v}_2,\ \ w_1\mathbf{v}_2 + w_2\mathbf{v}_1 + \mathbf{v}_1 \times \mathbf{v}_2)
$$

### 5.3 共轭与导数（与 2D 完全平行）

- 共轭：$\omega \to -\omega$，$\varphi \to -\varphi$，即 $\sin$ 项变号。
- 导数：
$$
\dot{R}(t) = \omega r\left[-\sin\theta\, e_1 + \cos\theta\, e_2\right]
= R(|\omega| r,\ \omega,\ \varphi + \tfrac{\pi}{2}\operatorname{sgn}\omega;\ t)
$$
推导与 2D 相同：$\frac{d}{dt}\cos\theta = -\omega\sin\theta$，
$\frac{d}{dt}\sin\theta = \omega\cos\theta$，重配后 $( -\sin, \cos )$ 就是相位超前 $\pi/2$ 的同一对基。

---

## 六、nD Rotor 与 Clifford 代数

### 6.1 几何代数基础

Clifford 代数 $Cl(n)$ 由 $n$ 个反对易生成元生成：

$$
e_i e_j + e_j e_i = -2\delta_{ij}
\quad\Longrightarrow\quad
e_i^2 = -1 \ (i = j),\quad e_i e_j = -e_j e_i \ (i \neq j)
$$

**二重向量**（bivector，旋转平面的代数表示）：

$$
B = e_1 \wedge e_2 = e_1 e_2 \quad (\text{因 } e_1 \cdot e_2 = 0)
$$

关键性质：

$$
B^2 = e_1 e_2 e_1 e_2 = -e_1 e_1 e_2 e_2 = -(-1)(-1) = -1
$$

即 **$B$ 是一个"几何虚数单位"**——这就是复数、四元数、Clifford rotor 三者统一的根源。

### 6.2 Rotor 的指数形式

由 $B^2 = -1$，把 $e^{-B\theta/2}$ 按 Taylor 级数展开：

$$
e^{-B\theta/2} = \sum_{m=0}^{\infty} \frac{(-B\theta/2)^m}{m!}
= \cos\frac{\theta}{2} - \sin\frac{\theta}{2}\, B
$$

（与 $e^{i\theta} = \cos\theta + i\sin\theta$ 完全同构，只是角度减半、符号随 $B$ 的约定。）

**三明治积旋转公式**：

$$
v' = R\, v\, \tilde{R}, \qquad R = e^{-B\theta/2},\ \ \tilde{R} = e^{B\theta/2} \ (\text{reverse})
$$

因此本模块的 nD Rotor 定义：

$$
R(r,\omega,\varphi;t) = r \cdot e^{-\frac{B(\omega t + \varphi)}{2}}\cdot e_1 \cdot e^{\frac{B(\omega t + \varphi)}{2}}
$$

**推导**（为什么转出的是圆）：与四元数半角同理，把 $e_1$ 分解为
$e_{1\parallel}$（在 $B$ 平面内）与 $e_{1\perp}$（垂直于平面，与 $B$ 交换）：

- 垂直部分：$R e_{1\perp} \tilde{R} = e_{1\perp}$（不动）
- 平面部分：展开得 $e_{1\parallel}\cos\theta + (e_{1\parallel} \cdot \text{rot90})\sin\theta$

合成后恰好是平面内的匀速圆周运动，与 §5.1 的余弦/正弦形式一致。∎

**维度对应表**：

| 代数 | 维度 | 偶子代数 | Rotor 形式 |
|------|------|---------|-----------|
| $Cl(2)^+$ | 2D | $\cong \mathbb{C}$ | $e^{I\theta}$，$I = e_1e_2$ |
| $Cl(3)^+$ | 3D | $\cong \mathbb{H}$ | $e^{-B\theta/2}$ |
| $Cl(n)^+$ | nD | 一般化 | $e^{-B\theta/2}$ |

代码依赖 `clifford` 库：`Cl(n_dim)` 建代数，`np.exp(-B*angle/2)` 做 rotor，
`~R_rotor` 取 reverse，逐基向量投影提取坐标分量。

---

## 七、微分几何

### 7.1 GA 曲率公式（任意维度）

$$
\kappa = \frac{|v \wedge a|}{|v|^3}, \qquad v = \dot{\gamma},\ a = \ddot{\gamma}
$$

**与经典公式等价的证明**：外积的模长满足 Lagrange 恒等式

$$
|v \wedge a|^2 = |v|^2 |a|^2 - (v \cdot a)^2
$$

（2D 中 $v\wedge a = v_x a_y - v_y a_x$ 是伪标量；3D 中 $|v\wedge a| = |v \times a|$。）
代入 Gram 行列式展开即得经典公式 $\kappa = \frac{\sqrt{\|v\|^2\|a\|^2 - (v\cdot a)^2}}{\|v\|^3}$
$= \frac{\|v \times a\|}{\|v\|^3}$（3D）。∎

**为什么用 GA 版本**：叉积 $\times$ 只在 3D 有定义，外积 $\wedge$ 在任意维度都有定义，
公式 $\kappa = |v\wedge a|/|v|^3$ 维度无关，几何意义是速度-加速度张成的平行四边形面积
除以速度的三次方（曲率半径对"横向偏转"的归一化）。

数值实现用 `np.gradient` 二次差分求 $v, a$，并以
`wedge_sq = max(speed_sq * acc_sq − va², 0)` 防止浮点误差出负数。

### 7.2 3D 挠率

$$
\tau = \frac{v \cdot (a \times j)}{|v \times a|^2}, \qquad j = \dddot{\gamma}
$$

（等价形式 $(v\times a)\cdot j / |v\times a|^2$，由标量三重积的轮换对称性。）

挠率衡量曲线偏离密切平面的速率；**2D 曲线恒有 $\tau \equiv 0$**（永远在平面内）。

### 7.3 弧长

$$
s(t) = \int_0^t |\gamma'(\tau)|\, d\tau \approx \sum_i |\gamma(t_{i+1}) - \gamma(t_i)|
$$

数值实现为速度模长的累计和（`np.cumsum(speed) * dt`）。

---

## 八、与经典曲线的对应

| 曲线类型 | Rotor 组合 | 参数含义 |
|---------|-----------|---------|
| 圆 | $R(r, 1)$ | 半径 $r$ |
| 外摆线 | $R(R_0, 1) + R(r_0, k)$ | $k$ 控制花瓣/尖点数 |
| 利萨如图 | $R(a,1) + R(b,2)$（不同轴） | 频率比 1:2 |
| 花朵曲线 | $\sum_k R(r_k, k)$ | 多频率叠加 |
| Fourier 逼近 | $\sum_k c_k e^{ikt}$ | Fourier 系数 |
| 3D 螺旋线 | $R(R,1,\text{xy}) + R(r,k,\text{yz})$ | 两个不同平面 |

**利萨如图推导**：$R(a,1)$ 在 x 轴、$R(b,2)$ 在 y 轴 →
$x = a\cos t,\ y = b\cos 2t$，消去 $t$：$\cos t = x/a$，
$y = b(2\cos^2 t - 1) = \frac{2b}{a^2}x^2 - b$ —— 退化为抛物线；
频率比 1:3、相位差 $\pi/2$ 等组合才给出经典"8 字/领结"形。
频率比的有理性（§4）正是利萨如图是否闭合的判据。

---

## 附：频谱往返（`spectrum()` / `rotor_from_spectrum()`）

组合的谱 $(\omega_k, r_k, \varphi_k)_{k}$ 与组合本身通过

$$
\gamma(t) = \text{center} + \sum_k r_k e^{i(\omega_k t + \varphi_k)}
\quad\rightleftharpoons\quad
\{(\omega_k, r_k, \varphi_k)\}
$$

互逆转换——这是后续"FFT / SVG → Rotor 反编译"最小闭环的理论基础。
（motion 模块把这个往返做到了**椭圆原子**精度，见姊妹篇。）
