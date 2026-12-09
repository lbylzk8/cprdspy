# 花与花瓣的推广地图：从圆透镜到超椭圆、摆线、齿轮与谱设计

> 本文是 [`flower-petal-mathematics.md`](flower-petal-mathematics.md) 的续篇：那份文档把**已经实现**的花瓣算法（圆弧、透镜、椭圆、3D 椭球冠）整理成册；这份文档回答下一个问题——**同样的花还能长在哪些数学对象上？**
>
> 每条推广路线都按同一模板写：**① 可做的步骤**（新函数放在哪、叫什么、怎么接线到现有 API）；**② 具体的数学**（闭式、存在性、唯一性、退化情形）；**③ 可直接运行的代码**（不依赖未实现函数，复制即可跑）。所有代码块都经过 `tools/check_readme_snippets.py` 实测（见 §6）。
>
> 记号沿用旧文：`R` 是花瓣圆心的分布半径，`r` 是画弧圆的半径，`d` 是两支撑圆心的距离，`n`/`N` 是单圈/单层瓣数，`δ` 是相邻层错位角。

---

## 目录

| 想看什么 | 去 § |
|---|---|
| 统一的"花骨架"：三原语、四根推广轴、好性质从哪来 | §0 |
| 超椭圆 `(p,q)` 花瓣与规整 ratio 的单调性定理（旗舰方向） | §1.1 |
| 摆线拱花瓣、外摆线环数定理、两项傅里叶表示 | §1.2 |
| 渐开线齿形花瓣与齿轮花（`ψ(r)=ψp+invαp−invα`） | §1.3 |
| 常宽曲线与 Wankel 壳（Reuleaux、peritrochoid） | §1.4 |
| Cassini 卵形线与 n 次双纽线：结点分岔出花瓣 | §1.5 |
| 平行曲线（offset）花瓣与自交阈值 | §1.6 |
| Jacobi 椭圆函数透镜（cn 曲线族） | §1.7 |
| 非对称两圆透镜（上下弧半径不同） | §1.8 |
| Minkowski / `ℓ_p` 花：把圆换成任意凸体 | §2.1 |
| 球面与双曲花瓣：三种常曲率几何的花瓣长公式 | §2.2 |
| 仿射花：剪切、拉伸与 3D 投影恒等式 | §2.3 |
| 叶序花：黄金角、Vogel 等面积排列与螺旋吻合 | §3.1 |
| 正多面体 3D 花：法向花与接触半角表 | §3.2 |
| rotor 花瓣：对数螺线弧与啁啾（与 HybridAtom 对接） | §3.3 |
| 包络视角：无解边界就是相切（判别式 = 0） | §4.1 |
| 谱设计：支撑函数造花，凸性条件 `h+h''>0` | §4.2 |
| 分岔视角：Cassini 结点与 `∇F=0` | §4.3 |
| 实施路线图与工程接线清单 | §5 |
| 数值校验记录（本文公式与代码实测） | §6 |

---

## 0. 骨架：三原语与四根推广轴

### 0.1 三原语

旧文 §0–§5 的所有花，拆开看只有三个部件。把它们写成抽象形式，推广方向就一目了然：

> **P1（花瓣凸体）** 花瓣是一个凸体 `P ⊂ ℝ²`，由一段"母线" `γ` 和它的镜像（或平移）围成：
> 圆弧花瓣是 `圆 ∩ 圆` 的透镜，椭圆花瓣是 `椭圆 ∩ 椭圆` 的透镜，3D 花瓣是椭球冠片。
>
> **P2（花 = 轨道）** 花 = `P` 在群 `H = { 缩放 s^(j−1) · 旋转 φ + (j−1)δ }` 下的轨道：
> 一层 `N` 片按 `2π/N` 均布，第 `j` 层整体放大 `s^(j−1)`、多转 `(j−1)π/N`。
>
> **P3（规整 ratio = 相切条件）** `ratio` 是使"内层瓣尖恰好落在外层相邻花瓣边界上"的缩放比：
> 归约到单位花瓣后，它是方程 `F(u) = 0` 的根，`ratio = R_tip / u*`。

旧的 `flowers_reg`、`oval_reg_ratio` 都是 P3 的具体化。整个推广地图就是在问：**P1 的 `P`、P2 的群 `H`、P3 的方程 `F`，各自能换成什么？**

### 0.2 四根推广轴

| 轴 | 换什么 | 本文方向 |
|---|---|---|
| **γ 轴**：换母线/花瓣体 | 圆、椭圆 → 超椭圆、摆线拱、渐开线带、常宽曲线、Cassini 卵形、平行曲线、Jacobi cn、非对称透镜 | §1 |
| **G 轴**：换外围几何 | 欧氏平面 → Minkowski 平面、球面、双曲平面、仿射平面 | §2 |
| **H 轴**：换对称群 | 循环群 `Z_N` + 相似放大 → 叶序（黄金角螺旋）、正多面体旋转群、rotor 螺线流 | §3 |
| **Φ 轴**：换"要的现象" | 只要闭式 → 要包络、要指定频谱、要分岔 | §4 |

### 0.3 好性质从哪来（本文反复用到的四条）

| 好性质 | 等价条件 | 用在哪 |
|---|---|---|
| 瓣尖有闭式 `x0` | 母体沿坐标轴"可分离"（`|x/a|^p+|y/b|^q=1` 在 `y=0` 处可直接解出） | §1.1、§2.1 |
| 规整 ratio 唯一 | `F(u)` 在 `u>0` 上严格单调（或凸体被射线穿出恰一次） | §1.1、§1.5、§2.1 |
| 花瓣数稳定、不自发裂瓣 | 花瓣体凸 + 相邻花瓣横截相交（非相切） | §1.2、§1.5、§4.1 |
| 3D 投影轮廓 = 2D 花 | 投影是仿射映射，花瓣体是椭球（仿射等价于圆盘） | §2.3、§3.2 |

### 0.4 怎么用这份地图

每个方向都是"可以独立开工的 PR"：数学部分给出**可以直接抄进 docstring 的推导**，代码块给出**可以直接改造成正式函数的原型**。要落地时按 §5 的接线清单走一遍即可（导出、别名、README 计数、测试、配图）。

---

## 1. 换 γ：花瓣凸体本身

### 1.1 超椭圆 `(p,q)` 花瓣（旗舰方向）

项目里已有超椭圆**点阵**（`n_dots(shape="superellipse", p, q)`），但没有超椭圆**花**。这一步把椭圆花瓣 `oval_petal(a,b,d)` 的 `(2,2)` 次幂换成任意 `(p,q)`，是全部方向里改动最小、收益最大的一条。

**步骤。**

1. 新建 `cprdspy/CPR_matplotlib/Flowers/superellipse.py`：
   - `superellipse_petal(p, q, a, b, d, ...)`：画一片花瓣（两段超椭圆弧），返回边界点 `(x, y)`；
   - `superellipse_flowers(p, q, a, b, d, ratio, M, N, ...)`：P2 轨道组装；
   - `superellipse_reg_ratio(p, q, a, b, d, N, rot_by_center=True)`：P3 求根（下文的 `F(u)`，用二分）。
2. 导出：模块 `__all__` → `Flowers/__init__.py` → `CPR_matplotlib` 扁平名 → 顶层 `*_mpl` 别名（照 `oval_flowers_mpl` 的惯例）。
3. 测试：`p=q=2` 时与 `oval_reg_ratio` 逐位对齐（本文 §6 已验），`d=0` 时 `ratio→1`。

**数学。**

单位花瓣 = 上超椭圆体与下超椭圆体的交（上体圆心 `(c_x, d/2)`，下体镜像）：

```
上体:  |x−c_x|^p/a^p + |y−d/2|^q/b^q ≤ 1
瓣尖:  y=0  ⇒  x0 = a·(1 − (d/2b)^q)^(1/p)      （要求 d < 2b，否则花瓣退化）
```

边界弧的参数形式（画图用，`t` 从 `t0` 到 `π−t0`，`t0 = arcsin((d/2b)^(q/2))`）：

```
x(t) = a·sgn(cos t)·|cos t|^(2/p),     y(t) = d/2 − b·|sin t|^(2/q)
```

验算：`|x/a|^p = cos²t`，`|(y−d/2)/b|^q = sin²t`，和恒为 1；`t=t0` 时 `y=0`、`x=x0`，正好落在瓣尖。

**规整 ratio。** 沿用旧文 §5.4 的归约：内层瓣尖除以 `s=ratio`、反转 `δ=π/N` 后得到点 `T' = u(cos δ, −sin δ)`，它必须落在单位花瓣的下边界弧上。`p=q=2` 时这是旧文的二次方程；一般 `(p,q)` 时是

```
F(u) = |u cos δ / a|^p + |(u sin δ + d/2)/b|^q − 1 = 0,     u>0
```

**定理（星形模式恒有唯一解）。** `u>0` 时两项都严格递增（`u sinδ + d/2 > 0`），且 `F(0) = (d/2b)^q − 1 < 0`、`F(∞) = +∞`，所以 `F` 在 `(0,∞)` 上恰有一个零点 `u*`，对**任意** `p,q>0` 成立；`ratio = x0/u*`。`p=q=2` 退化为旧文的 `A u² + a²d sinδ·u + a²(d²/4−b²) = 0`（把上式平方展开即得）。

放射模式（支撑体圆心平移到 `(a, d/2)`，`T' = u(cosδ, sinδ)`）方程变为

```
F_rad(u) = |u cos δ/a − 1|^p + |(u sin δ + d/2)/b|^q − 1 = 0
```

第一项先降后升，`F_rad` 呈 V 形：可能 0 或 2 个根，取**大根**（远侧穿出点），存在性 = 判别式型条件；`p=q=2` 时就是旧文的存在条件 `tan δ ≤ (4b²−d²)/(4ad)`。一般 `(p,q)` 没有闭式判别式，用"先扫描找极小、再在大根一侧二分"的数值方案，找不到根就抛 `ValueError`（与 `oval_reg_ratio` 的行为一致）。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import oval_reg_ratio_mpl

def sp_arc(p, q, a, b, d, n=400):
    """上半花瓣弧（含瓣尖）：x(t), y(t)，t ∈ [t0, π−t0]。"""
    t0 = np.arcsin((d / (2 * b)) ** (q / 2))
    t = np.linspace(t0, np.pi - t0, n)
    x = a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / p)
    y = d / 2 - b * np.abs(np.sin(t)) ** (2 / q)   # 下边界 y≤0，上边界由 −y 镜像
    return x, y

def sp_x0(p, q, a, b, d):
    return a * (1 - (d / (2 * b)) ** q) ** (1 / p)

def sp_star_ratio(p, q, a, b, d, N):
    """星形规整 ratio：F(u) 严格递增，二分即可。"""
    delta = np.pi / N
    ca, sa = np.cos(delta), np.sin(delta)
    def F(u):
        return (abs(u * ca) / a) ** p + ((u * sa + d / 2) / b) ** q - 1
    lo, hi = 0.0, 10.0 * (a + b) / min(ca, 1.0)
    assert F(lo) < 0 < F(hi)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if F(mid) < 0 else (lo, mid)
    return sp_x0(p, q, a, b, d) / lo

def sp_radial_ratio(p, q, a, b, d, N):
    """放射模式：扫描找大根一侧，二分。无根返回 None。"""
    delta = np.pi / N
    ca, sa = np.cos(delta), np.sin(delta)
    def F(u):
        return abs(u * ca / a - 1) ** p + ((u * sa + d / 2) / b) ** q - 1
    u = np.linspace(1e-6, 20.0 * (a + b), 200001)
    f = F(u)
    neg = np.where(f < 0)[0]
    if neg.size == 0:
        return None                        # 射线够不到花瓣体：无解
    i = neg[-1]                            # 最右负值 → 之后第一个变号即大根
    lo, hi = u[i], u[min(i + 1, u.size - 1)]
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if F(mid) < 0 else (lo, mid)
    return (a + sp_x0(p, q, a, b, d)) / lo

# ---- 验算：p=q=2 必须逐位复现 oval_reg_ratio ----
for kwargs in (dict(a=2, b=1, d=0.5, N=6), dict(a=2, b=1.2, d=0.8, N=8)):
    star = sp_star_ratio(2, 2, **kwargs)
    rad = sp_radial_ratio(2, 2, **kwargs)
    ref_s = oval_reg_ratio_mpl(rot_by_center=True, **kwargs)
    ref_r = oval_reg_ratio_mpl(rot_by_center=False, **kwargs)
    print(f"p=q=2 {kwargs}: 星形 {star:.6f} vs {ref_s:.6f}；放射 {rad:.6f} vs {ref_r:.6f}")
    assert abs(star - ref_s) < 1e-9 and abs(rad - ref_r) < 1e-9

# ---- 端到端：瓣尖必须落在"外层邻居"（scale s、转 π/N 半步）的边界上 ----
for (p, q) in ((2.5, 1.5), (4.0, 4.0)):
    a, b, d, N = 2.0, 1.0, 0.5, 6
    s = sp_star_ratio(p, q, a, b, d, N)
    xs, ys = sp_arc(p, q, a, b, d, n=2001)
    P = np.concatenate([np.stack([xs, ys], -1), np.stack([xs[::-1], -ys[::-1]], -1)])
    Rot = np.array([[np.cos(np.pi/N), -np.sin(np.pi/N)],
                    [np.sin(np.pi/N),  np.cos(np.pi/N)]])   # 层间半步 π/N
    outer = s * (P @ Rot.T)                     # 外层相邻花瓣
    tip = np.array([sp_x0(p, q, a, b, d), 0.0])  # 内层瓣尖
    dist = np.min(np.linalg.norm(outer - tip, axis=1))
    print(f"(p,q)=({p:g},{q:g}): ratio={s:.6f}, 瓣尖落弧距离={dist:.2e}")
    assert dist < 5e-3                           # 边界离散误差

# ---- 画三种 (p,q) 的 6 瓣花 ----
fig, axes = plt.subplots(1, 3, figsize=(11, 4))
for ax, (p, q) in zip(axes, ((2.0, 2.0), (2.5, 1.5), (4.0, 4.0))):
    a, b, d, N = 2.0, 1.0, 0.5, 6
    xs, ys = sp_arc(p, q, a, b, d)
    for i in range(N):
        rot = np.exp(2j * np.pi * i / N)
        z = rot * (xs + 1j * ys)
        ax.plot(z.real, z.imag, lw=1.2)
        ax.plot(z.real, -z.imag, lw=1.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"p={p:g}, q={q:g}  (star ratio={sp_star_ratio(p,q,a,b,d,N):.4f})", fontsize=9)
plt.show()
```

### 1.2 摆线拱花瓣与环数定理

用户提到"摆线和傅里叶级数是 motion_rotor 的催生剂"——这条路线把摆线直接用作花瓣母线。

**步骤。**

1. `Flowers/cycloid_petal.py` 里加 `arch_flower`（直摆线拱排成花）与 `epitrochoid_flower`（外摆线环即花瓣）；
2. 复用 `Cycloid/cycloid.py` 的 `cycloid(r, n, h)` 与 `epicycloid(R, r, h)` 现成实现画基元，只有"环数定理"的计数辅助是新代码；
3. 测试：整数比 `R/r` 时环数 = `R/r`，`h≤r` 时环退化为拱（无自交）。

**数学。**

直摆线的一般形式（项目 `cycloid` 的实现）：

```
x(t) = r·t − h·sin t,   y(t) = r − h·cos t,   t ∈ [0, 2πn]
```

- `h=r`：标准摆线，每 `2π` 一个拱，拱端是**尖点**（`dx/dt=dy/dt=0`，切线竖直）；
- `h<r`：短摆线（无环）；`h>r`：长摆线，每拱内出现**一个小环**——这个小环天然就是一片"摆线花瓣"；
- 相邻拱在尖点处以同一竖直切线相接，所以 `n` 个拱拼成的链是切向连续的。

外摆线（滚圆在定圆外）的复数形式：

```
z(t) = (R+r)·e^{it} − h·e^{i(R+r)t/r}
```

**环数定理。** 若 `R/r` 为整数 `k`，则 `z(t)` 在 `t∈[0,2π]` 内恰有 `k` 个环（花瓣），即**花瓣数 = R/r**。理由：`z = e^{it}·[(R+r) − h·e^{ikt}]`，第一个因子只管转动，第二个因子的模 `|(R+r) − h e^{ikt}|` 在 `t∈[0,2π]` 内随 `kt` 绕圆 `k` 圈，每一圈经过一次"最近点"，`|z|` 恰有 `k` 个局部极大——每个极大对应一个环瓣的尖端。

参数 `(R,r,h)` 就是花瓣的三个旋钮：`R/r` 定瓣数，`h/r` 定瓣的肥瘦（`h>r` 才有环）。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import epicycloid

def epi(R, r, h, n=40001):
    t = np.linspace(0, 2 * np.pi, n)
    return (R + r) * np.exp(1j * t) - h * np.exp(1j * (R + r) / r * t)

def loop_count(z):
    m = np.abs(z)
    return int(np.sum((m[1:-1] > m[:-2]) & (m[1:-1] > m[2:])))

fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
for ax, (R, r, h) in zip(axes[:2], ((3, 1, 1.6), (5, 1, 1.5))):
    z = epi(R, r, h)
    k = loop_count(z)
    print(f"R/r={R}/{r} → 环数 {k}（应为 {R/r:g}）")
    assert k == R // r
    ax.plot(z.real, z.imag, lw=1.1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"epitrochoid R={R}, r={r}, h={h}\n{k} loops = R/r", fontsize=9)

# 项目 API 画同族（h>r 即带环的长外摆线）
epicycloid(R=4, r=2, h=2.4, ax=axes[2])
axes[2].set_aspect("equal"); axes[2].axis("off")
axes[2].set_title("项目 API：epicycloid(R=4, r=2, h=2.4)", fontsize=9)
plt.show()
```

**与傅里叶的联系。** `z(t)` 只有两项：`(R+r)e^{it}` 与 `−h e^{i(R+r)t/r}`，即一条**两项复傅里叶级数**。这正是 `HybridAtom(u, v, w)` 能表示的最简"双旋翼"运动；项目的 `fourier_coefficients → fourier_reconstruct` 一对函数也能原样重建它。换言之：**摆线花 = 双频原子花**，谱上只有两根钉子。

```python
import numpy as np

R, r, h, N = 3.0, 1.0, 1.6, 720
t = np.linspace(0, 2 * np.pi, N, endpoint=False)
z = (R + r) * np.exp(1j * t) - h * np.exp(1j * (R + r) / r * t)

Z = np.fft.fft(z) / N
freq = np.fft.fftfreq(N, d=1.0 / N)
nz = np.where(np.abs(Z) > 1e-9)[0]
print("非零频点:", {int(freq[i]): np.round(Z[i], 6) for i in nz})
assert len(nz) == 2                                   # 恰好两项

z2 = np.fft.ifft(np.where(np.abs(Z) > 1e-9, Z, 0.0)) * N
print("重建误差:", float(np.max(np.abs(z - z2))))
assert np.max(np.abs(z - z2)) < 1e-10
```

### 1.3 渐开线花瓣：把齿形装成花

渐开线是齿轮齿廓的母线，也是"圆的展开"。用它做花瓣，得到的是**齿轮花**——瓣与瓣之间天然可以啮合。

**步骤。**

1. `Flowers/involute_petal.py`：`involute_petal(rb, psi0, r_tip, ...)` 画单齿（两条渐开线 + 齿顶弧），`gear_flower(rb, psi0, N, ...)` 按 `2π/N` 排齿；
2. 参数检查：`r_tip > rb`、`0 < psi0 < π/N`（相邻齿不相碰）；
3. 测试：齿厚公式 `ψ(r) = ψp + inv αp − inv α(r)` 数值回代（§6 已验）。

**数学。**

基圆 `rb` 的渐开线（`t` 为展开参数，`α = arctan t` 为压力角）：

```
w(t) = rb·(cos t + t·sin t,  sin t − t·cos t)
```

三条恒等式（全部可当场验算）：

- `|w| = rb·√(1+t²) = rb / cos α`：点到圆心的距离只由 `t` 定；
- 极角 `arg w = t − arctan t =: inv α`：这就是渐开线函数 `inv`；
- 切线 `w'(t) = rb·t·(cos t, sin t)` 沿径向——渐开线与"展开点到切点"的直线垂直。

**齿形。** 齿轮齿的左右齿廓是同一渐开线的两支（`t>0` 与 `t<0`，关于齿中线镜像）。设节圆压力角 `αp`、节圆半齿角 `ψp`，则半径 `r = rb/cos α(r)` 处的半齿角

```
ψ(r) = ψp + inv αp − inv α(r),     inv α = tan α − α
```

随 `r` 增大而减小——齿"上尖下宽"的解析表达。一片齿 = 齿廓 + 齿顶弧围成的闭合凸带，就是一片花瓣；`N` 片按 `2π/N` 排开就是齿轮花。

```python
import numpy as np
import matplotlib.pyplot as plt

def involute(rb, t):
    return rb * np.stack([np.cos(t) + t * np.sin(t),
                          np.sin(t) - t * np.cos(t)], axis=-1)

def inv(a):
    return np.tan(a) - a

rb, psi_tip, r_tip = 1.0, 0.30, 1.55
t_tip = np.sqrt((r_tip / rb) ** 2 - 1)                 # |w|=rb√(1+t²) ⇒ t
t = np.linspace(-t_tip, 0.0, 300)                      # t≤0 支 = "越往外越收"的齿廓
lam = psi_tip + inv(np.arccos(rb / r_tip))             # 齿廓的起始角
rot = lambda pts, a: pts @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
flank = rot(involute(rb, t), lam)                      # 右侧齿廓
flank_l = flank * np.array([1, -1])                    # 镜像 = 左侧齿廓
tip_ang = np.linspace(-lam, lam, 60)                   # 齿顶弧
tip = r_tip * np.stack([np.cos(tip_ang), np.sin(tip_ang)], axis=-1)

# 齿厚公式回代：在 r=1.3 处量半齿角，ψ(r) = ψ_tip + inv α_tip − inv α(r)
r_chk = 1.3
alpha = np.arccos(rb / r_chk)
psi_formula = psi_tip + inv(np.arccos(rb / r_tip)) - inv(alpha)
i = np.argmin(np.abs(np.linalg.norm(flank, axis=1) - r_chk))
psi_num = np.arctan2(flank[i, 1], flank[i, 0])
print(f"半齿角@{r_chk}: 公式 {psi_formula:.6f} / 实测 {psi_num:.6f}")
assert abs(psi_formula - psi_num) < 1e-3               # 采样误差

fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
ax = axes[0]
ax.plot(flank[:, 0], flank[:, 1], "C0")
ax.plot(flank_l[:, 0], flank_l[:, 1], "C0")
ax.plot(tip[:, 0], tip[:, 1], "C0")
th = np.linspace(0, 2 * np.pi, 400)
ax.plot(rb * np.cos(th), rb * np.sin(th), "k--", lw=0.7)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title("一片渐开线齿 = 一片花瓣", fontsize=9)

ax = axes[1]
Nteeth = 14
for k in range(Nteeth):
    a = 2 * np.pi * k / Nteeth
    for pts in (flank, flank_l, tip):
        q = rot(pts, a)
        ax.plot(q[:, 0], q[:, 1], "C3", lw=0.8)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title(f"齿轮花（N={Nteeth}）", fontsize=9)
plt.show()
```

*推广提示*：两片齿轮花按节圆啮合、齿数比 `N2/N1` 就是传动比——花瓣之间的"吻合"从缩放关系升级成了运动学关系，这是 §3.3 rotor 方向的廉价预演。

### 1.4 常宽曲线与 Wankel 壳

Reuleaux 三角形是"最胖"的常宽曲线（宽 `w`、周长 `πw`，Barbier 定理）；把它的弧换成外摆线，就是转子发动机的缸体。两者都可以当"三瓣花"的骨架。

**步骤。**

1. `Flowers/constant_width.py`：`reuleaux(w, ...)`（三段圆弧）、`peritrochoid(R0, e, ...)`（2 叶 Wankel 壳）；
2. 测试：Reuleaux 的支撑宽度沿所有方向恒等于 `w`（容差 `1e-3`，采样点数决定）、周长 ≈ `πw`；
3. 与 rotor 方向（§3.3）对接：转子 = 壳的内包络，3:2 滚动比。

**数学。**

- **Reuleaux**：正三角形顶点 `V_k = (w/√3)·e^{i(π/2+2πk/3)}`，第 `k` 段弧以 `V_k` 为圆心、`w` 为半径，连接另两个顶点。宽度恒为 `w`：任何方向的支撑函数 `h(θ)` 满足 `h(θ)+h(θ+π) = w`。
- **Wankel 缸体**（2 叶 peritrochoid）：

```
z(θ) = 3·e^{iθ} + e·e^{3iθ},   0 < e < 1
```

`z(θ+π) = −z(θ)` ⇒ 中心对称 ⇒ 两叶；`e` 是"胖瘦"参数，`e→0` 退化为半径 3 的圆。它是 3:2 滚动（转子 3 个顶角贴 2 叶缸壁）的**外壳**；转子本身是它的内包络（一条近似 Reuleaux 的三角形），这就是"花瓣贴着花瓣转"的机械版。

```python
import numpy as np
import matplotlib.pyplot as plt

def reuleaux(w, n=120):
    R = w / np.sqrt(3)
    P = []
    for k in range(3):
        vc = R * np.exp(1j * (np.pi / 2 + 2 * np.pi * k / 3))     # 弧心
        a1 = np.angle(R * np.exp(1j * (np.pi / 2 + 2 * np.pi * (k + 1) / 3)) - vc)
        a2 = np.angle(R * np.exp(1j * (np.pi / 2 + 2 * np.pi * (k + 2) / 3)) - vc)
        aa = np.linspace(a1, a1 + (a2 - a1) % (2 * np.pi), n)
        P.append(vc + w * np.exp(1j * aa))
    return np.concatenate(P)

w = 1.0
z = reuleaux(w)
pts = np.stack([z.real, z.imag], axis=-1)
widths = []
for th in np.linspace(0, np.pi, 90, endpoint=False):
    u = np.array([np.cos(th), np.sin(th)])
    proj = pts @ u
    widths.append(proj.max() - proj.min())
per = np.sum(np.abs(np.diff(z)))
print(f"Reuleaux 宽度: min={min(widths):.6f}, max={max(widths):.6f}（应恒为 {w}）")
print(f"周长 = {per:.6f}（πw = {np.pi*w:.6f}）")
assert max(widths) - min(widths) < 2e-3 and abs(per - np.pi * w) < 1e-2

fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
axes[0].plot(z.real, z.imag, "C0"); axes[0].set_aspect("equal"); axes[0].axis("off")
axes[0].set_title("Reuleaux 三角：常宽 w", fontsize=9)

th = np.linspace(0, 2 * np.pi, 800)
for e, alpha_ in ((0.0, 0.35), (0.55, 0.75), (0.95, 1.0)):
    zz = 3 * np.exp(1j * th) + e * np.exp(3j * th)
    axes[1].plot(zz.real, zz.imag, lw=1.1, alpha=alpha_, label=f"e={e:g}")
axes[1].set_aspect("equal"); axes[1].axis("off")
axes[1].set_title("Wankel 缸体 z = 3e^{iθ} + e·e^{3iθ}", fontsize=9)
axes[1].legend(fontsize=7, loc="upper right")
plt.show()
```

### 1.5 Cassini 卵形线与 n 次双纽线：结点分岔出花瓣

Cassini 曲线 `|z−f|·|z+f| = b²` 在 `b=f` 时是伯努利双纽线——**一个结点 + 两片花瓣**。把 `z` 换成 `zⁿ`，结点立刻分岔成 `n` 片花瓣：这是"花瓣 = 分岔产物"的精确样本（详见 §4.3）。

**步骤。**

1. `Flowers/cassini.py`：`cassini_polar(n, f, b, ...)`（极坐标直接画）与 `lemniscate_flower(n, f, ...)`（`b=f` 的花瓣特例）；
2. 形态判定辅助 `cassini_lobes(b, f)`：`b<f → n` 瓣、`b=f → n` 瓣过原点、`b>f → 1` 条带 `n` 个凹坑、`b≥√2 f → 凸`（`n=1` 时严格成立）；
3. 测试：`n=3, b=f` 时极坐标闭式逐点回代（§6）。

**数学。**

复数形式与极坐标展开（`z = r e^{iφ}`）：

```
|zⁿ − fⁿ| = bⁿ  ⇒  rⁿ = fⁿ·cos(nφ) ± √(f²ⁿcos²(nφ) − f²ⁿ + b²ⁿ)
```

- `b < f`：根号要求 `cos(nφ) ≥ √(1−(b/f)²ⁿ)`，`n` 个角窗 ⇒ **n 片分离的花瓣**；
- `b = f`：`rⁿ = fⁿ(cos nφ + |cos nφ|)`，负半周 `r=0` ⇒ `n` 片花瓣**全部穿过原点**，原点处 `∇F=0` 是结点（§4.3）；
- `b > f`：单条闭合曲线、`n` 个凹坑；`n=1` 时 `b² ≥ 2f²` 后凹坑消失（曲率变号，§6 已验）。

```python
import numpy as np
import matplotlib.pyplot as plt

def cassini_xy(f, b, n=1, m=600):
    """b≥f 的整条曲线（+ 支）；b<f 时只画 n 瓣的花瓣族。"""
    curves = []
    phi = np.linspace(0, 2 * np.pi, m, endpoint=False)
    c = np.cos(n * phi)
    if b >= f:
        r = (f ** n * c + np.sqrt(np.maximum(f ** (2 * n) * c * c - f ** (2 * n) + b ** (2 * n), 0.0))) ** (1 / n)
        curves.append(r * np.exp(1j * phi))
    else:
        c0 = (1 - (b / f) ** (2 * n)) ** 0.5
        for k in range(n):                      # 每瓣一个角窗
            ph = np.linspace((k - 1) * 2 * np.pi / n, (k + 1) * 2 * np.pi / n, m)
            cc = np.cos(n * ph)
            ok = cc >= c0
            base = np.maximum(f ** n * cc + np.sqrt(np.maximum(f ** (2 * n) * cc * cc - f ** (2 * n) + b ** (2 * n), 0.0)), 0.0)
            curves.append(np.where(ok, base ** (1 / n), np.nan) * np.exp(1j * ph))
    return curves

def cassini_x_crossings(f, b):
    """x 轴上的零点个数（4=两瓣、3=结点、2=单条）。"""
    roots = set()
    for sgn in (+1, -1):
        v = f * f + sgn * b * b
        if v > 0:
            roots.add(round(np.sqrt(v), 9)); roots.add(-round(np.sqrt(v), 9))
    if b <= f:
        roots.add(0.0) if b == f else None
        if b < f:
            v = f * f - b * b
            roots.add(round(np.sqrt(v), 9)); roots.add(-round(np.sqrt(v), 9))
    return len(roots)

f = 1.0
counts = {ratio: cassini_x_crossings(f, ratio * f) for ratio in (0.7, 1.0, 1.4)}
print("b/f = 0.7 / 1.0 / 1.4 → x 轴零点数:", counts)
assert (counts[0.7], counts[1.0], counts[1.4]) == (4, 3, 2)

# 凹坑阈值：b = √2·f 处最小曲率归零（b>f 的 + 支做极坐标采样）
def cass_min_curv(b, m=20000):
    phi = np.linspace(0, 2 * np.pi, m, endpoint=False)
    c2 = np.cos(2 * phi)
    r = np.sqrt(f * f * c2 + np.sqrt(f ** 4 * c2 * c2 - f ** 4 + b ** 4))
    x, y = r * np.cos(phi), r * np.sin(phi)
    dx, dy = np.gradient(x), np.gradient(y)
    ddx, ddy = np.gradient(dx), np.gradient(dy)
    return float(np.min((dx * ddy - dy * ddx) / np.power(dx * dx + dy * dy, 1.5)))

k12, k15 = cass_min_curv(1.2), cass_min_curv(1.5)
print(f"min κ(b=1.2f) = {k12:+.4f} < 0（有凹坑）；min κ(b=1.5f) = {k15:+.4f} > 0（凸）")
assert k12 < 0 < k15

fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
ax = axes[0]
for b, style in ((0.7, ":"), (1.0, "-"), (1.2, "--"), (1.6, "-.")):
    curves = cassini_xy(f, b)
    for j, c in enumerate(curves):
        ax.plot(c.real, c.imag, style, lw=1.2, label=f"b/f={b:g}" if j == 0 else None)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Cassini 族：b<f 两瓣 → 结点 → 单条 → 凸", fontsize=9)
ax.legend(fontsize=7, loc="upper right")

ax = axes[1]
for c in cassini_xy(f, f, n=3):               # n=3 双纽线花
    ax.plot(c.real, c.imag, "C2", lw=1.3)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title("n=3 双纽线花：三瓣过原点", fontsize=9)
plt.show()
```

### 1.6 平行曲线（offset）花瓣

给任何花瓣体加一层均匀"壳"——数学上是平行曲线（offset）。它把"花瓣加粗"变成一个可调参数，也是切比雪夫逼近与包络问题的入口（§4.1）。

**步骤。**

1. `Flowers/offset_petal.py`：`offset_curve(pts, t, closed=True)`（按法向平移），接在任意花瓣边界上；
2. 有效性：外偏 `t>0` 恒保凸（凸体的外平行体是凸的）；内偏 `t<0` 在 `|t| < 最小曲率半径` 内保凸，超过则出现尖点/自交；
3. 测试：椭圆 `a=2, b=1` 的最小曲率半径 `b²/a = 0.5`（在 `(±a,0)` 处），用凸性判据实测内外偏阈值。

**数学。**

曲线 `P(s)`、单位法向 `N(s)` 的平行曲线 `P_t(s) = P(s) + t·N(s)`。凸性：外偏 `t>0` 维持凸性（支撑函数 `h_t = h + t`）；内偏 `t<0` 的曲率 `κ_t = κ/(1−|t|κ)` 在 `|t| = 1/κ_max` 处分母归零——即 `|t| = 最小曲率半径` 开始打结。

```python
import numpy as np
import matplotlib.pyplot as plt

t_par = np.linspace(0, 2 * np.pi, 1440)
a, b = 2.0, 1.0
P = np.stack([a * np.cos(t_par), b * np.sin(t_par)], axis=-1)

def offset(P, t, a, b, th):
    """沿精确外法向平移 t（t<0 为内偏）。"""
    N = np.stack([np.cos(th) / a, np.sin(th) / b], axis=-1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return P + t * N

def turning(Q):
    """整条闭合曲线的总转折角：简单凸曲线 = 2π，每多一个环 +2π。"""
    e = np.roll(Q, -1, axis=0) - Q
    th = np.arctan2(e[:, 1], e[:, 0])
    d = np.diff(np.concatenate([th, th[:1]]))
    d = (d + np.pi) % (2 * np.pi) - np.pi
    return np.sum(np.abs(d))

for t in (+0.3, -0.4, -0.6):
    tu = turning(offset(P, t, a, b, t_par))
    print(f"offset {t:+g}: 总转折角 = {tu:.4f}（2π = {2*np.pi:.4f}，>2π 即打结）")
assert abs(turning(offset(P, +0.3, a, b, t_par)) - 2 * np.pi) < 1e-6
assert abs(turning(offset(P, -0.4, a, b, t_par)) - 2 * np.pi) < 1e-6   # 阈值 = b²/a = 0.5
assert turning(offset(P, -0.6, a, b, t_par)) > 3 * np.pi                # 越过阈值 ⇒ 打结

fig, ax = plt.subplots(figsize=(6.4, 4.6))
ax.plot(P[:, 0], P[:, 1], "k", lw=1.2, label="椭圆 a=2, b=1")
for t, s in ((+0.3, "-"), (-0.4, "--"), (-0.6, ":")):
    Q = offset(P, t, a, b, t_par)
    ax.plot(Q[:, 0], Q[:, 1], s, lw=1.1, label=f"offset {t:+g}")
ax.set_aspect("equal"); ax.axis("off"); ax.legend(fontsize=7)
plt.show()
```

### 1.7 Jacobi 椭圆函数透镜（cn 曲线族）

把透镜上边界换成 `cn` 曲线：`k=0` 是余弦拱，`k→1` 是"矩形"，中间连续变形。它给花瓣加了一个**独立的形状参数** `k`（与宽度 `d` 分离）。

**步骤。**

1. `Flowers/jacobi_petal.py`：`cn_petal(a, b, k, ...)`（上 `b·cn`、下 `−b·cn` 围合），`cn_flowers(...)` 走 P2；
2. 只需 `scipy.special.ellipj`（注意 scipy 的参数约定是 `m = k²`）；
3. 测试：`cn(±K(k), k) = 0` ⇒ 两端严格落在 `y=0`（§6 已验）。

**数学。**

`cn(t,k)` 满足 `sn² + cn² = 1`，在 `t=±K(k)` 处为 0（`K` 为第一类完全椭圆积分）。透镜取

```
x(t) = a·t/K(k),   y上下(t) = ±b·cn(t, k),   t ∈ [−K, K]
```

端点 `(±a, 0)` 严格闭合；`k=0` 时 `cn = cos`，得到余弦拱（端点有角）；`k→1` 时 `K→∞`，"拱"在 `x` 方向被压成矩形——一族从"尖拱"到"方瓣"的连续插值。

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import ellipj, ellipk

a, b = 1.6, 0.6
fig, ax = plt.subplots(figsize=(6.4, 3.6))
for k, col in zip((0.0, 0.5, 0.9, 0.99), ("C0", "C1", "C2", "C3")):
    K = ellipk(k * k)                          # scipy: m = k²
    t = np.linspace(-K, K, 600)
    sn, cn, dn, _ = ellipj(t, k * k)
    x, y = a * t / K, b * cn
    assert abs(cn[0]) < 1e-12 and abs(cn[-1]) < 1e-12
    ax.plot(x, y, col, lw=1.3, label=f"k={k:g}")
    ax.plot(x, -y, col, lw=1.3)
ax.set_aspect("equal"); ax.axis("off"); ax.legend(fontsize=7)
ax.set_title("cn 透镜族：余弦拱 → 矩形", fontsize=9)
plt.show()
```

### 1.8 非对称两圆透镜（上下弧半径不同）

旧文的 `petal_any(r, d)` 上下弧同半径；把上下弧改成不同半径 `r1 ≠ r2`，花瓣就有"上下不对称"的自由度——这是向"任意花瓣轮廓"迈出的最小一步。

**步骤。**

1. `Flowers/asym_petal.py`：`asym_petal(r1, r2, d, ...)`；
2. 存在条件 `|r1−r2| < d < r1+r2`（两圆相交）；
3. 测试：瓣尖 `x0² = r1²−y1² = r2²−y2²` 双路回代（§6）。

**数学。**

上圆心 `(0, y1)`、下圆心 `(0, −y2)`，圆心距 `d = y1+y2`。要求两圆在 `y=0` 处相交：

```
r1² − y1² = r2² − (d−y1)²   ⇒   y1 = (d² + r1² − r2²)/(2d),   y2 = d − y1
x0 = √(r1² − y1²) = √(r2² − y2²)
```

`r1=r2` 时 `y1=y2=d/2`，退化为对称透镜 `petal_any` 的一支。

```python
import numpy as np
import matplotlib.pyplot as plt

def asym_petal(r1, r2, d, n=300):
    assert abs(r1 - r2) < d < r1 + r2, "两圆必须相交"
    y1 = (d * d + r1 * r1 - r2 * r2) / (2 * d)
    y2 = d - y1
    x0a = np.sqrt(max(r1 * r1 - y1 * y1, 0.0))
    x0b = np.sqrt(max(r2 * r2 - y2 * y2, 0.0))
    assert abs(x0a - x0b) < 1e-12
    # 上弧：圆 (0,y1) 的下半段（过底部 π/2 无意义，这里取 y≤0 的短弧）
    a1 = np.linspace(np.arctan2(-y1, -x0a), np.arctan2(-y1, x0a), n)   # 左尖 → 底部 → 右尖
    x_up, y_up = r1 * np.cos(a1), y1 + r1 * np.sin(a1)
    # 下弧：圆 (0,−y2) 的上半段（右尖 → 顶部 → 左尖）
    a2 = np.linspace(np.arctan2(y2, x0b), np.arctan2(y2, -x0b), n)
    x_dn, y_dn = r2 * np.cos(a2), -y2 + r2 * np.sin(a2)
    return np.concatenate([x_up, x_dn]), np.concatenate([y_up, y_dn])

fig, ax = plt.subplots(figsize=(6.2, 4.4))
for (r1, r2, d), col in zip(((1.2, 1.2, 1.2), (1.5, 0.9, 1.3), (0.9, 1.6, 1.5)),
                            ("C0", "C1", "C2")):
    x, y = asym_petal(r1, r2, d)
    ax.plot(x, y, col, lw=1.4, label=f"r1={r1}, r2={r2}, d={d}")
ax.set_aspect("equal"); ax.axis("off"); ax.legend(fontsize=7)
plt.show()
```

---

## 2. 换几何 G：花长在什么空间里

### 2.1 Minkowski 与 `ℓ_p` 花：把圆换成任意凸体

P1 的"圆"换成任意中心对称凸体 `B`（单位球），得到 `B`-圆、`B`-透镜、`B`-花。`ℓ_p` 球是最容易上手的实例——而 `p=q` 的超椭圆花瓣（§1.1）恰好就是 `ℓ_p` 花，两条路线在此汇合。

**步骤。**

1. `Flowers/ball_flower.py`：`BFlower(B, n, ...)` 接受任意凸多边形 `B`（顶点数组），生成 `B`-透镜花瓣与 `n` 瓣花；`l_p_flower(p, n, ...)` 是 `B = {|x|^p+|y|^p≤1}` 的快捷方式；
2. 规整 ratio 用 §1.1 的 `F(u)`（`p=q` 情形）或一般凸体的数值回代；
3. 测试：`p=2` 与 `oval_reg_ratio` 对齐；`p` 增大时 ratio 单调下降（圆瓣最"省地"，方瓣要躲得更开，§6）。

**数学。**

`B`-圆：`‖x−c‖_B = r`。两枚等半径 `B`-圆交出的 `B`-透镜是凸的（凸体之交）。三条通用性质：

- **凸性**：任意凸体之交 ⇒ 花瓣恒凸，与 `B` 无关；
- **横截**：只要两圆边界在交点处法向不平行，交点处就是横截的 ⇒ 花瓣数稳定（对照 §4.1 的相切退化）；
- **Minkowski 平均**：`B_ε = (1−ε)B₂ + εB_∞`（圆 → 方）的支撑函数 `h_ε = (1−ε)h₂ + εh_∞` 仍凸 ⇒ 花随 `ε` 连续变形。`ℓ_∞` 的 `B`-圆是正方形，花变成"方瓣花"。

`ℓ_p` 情形下的星形规整方程（与 §1.1 的 `p=q` 完全一致）：

```
|u cos δ / a|^p + |(u sin δ + d/2)/b|^p = 1
```

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import oval_reg_ratio_mpl

def lp_ratio(p, a, b, d, N):
    delta = np.pi / N
    ca, sa = np.cos(delta), np.sin(delta)
    F = lambda u: (abs(u * ca) / a) ** p + ((u * sa + d / 2) / b) ** p - 1
    lo, hi = 0.0, 10.0 * (a + b)
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if F(mid) < 0 else (lo, mid)
    x0 = a * (1 - (d / (2 * b)) ** p) ** (1 / p)
    return x0 / lo

a, b, d, N = 2.0, 1.0, 0.5, 6
ratios = {p: lp_ratio(p, a, b, d, N) for p in (1.2, 1.5, 2.0, 3.0, 6.0)}
print("ℓ_p 星形 ratio:", {k: round(v, 6) for k, v in ratios.items()})
assert abs(ratios[2.0] - oval_reg_ratio_mpl(a=a, b=b, d=d, N=N)) < 1e-9

fig, axes = plt.subplots(1, 3, figsize=(11, 4))
for ax, p in zip(axes, (1.5, 2.0, 3.0)):
    t0 = np.arcsin((d / (2 * b)) ** (p / 2))
    t = np.linspace(t0, np.pi - t0, 400)
    xs = a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / p)
    ys = d / 2 - b * np.abs(np.sin(t)) ** (2 / p)
    for i in range(N):
        z = np.exp(2j * np.pi * i / N) * (xs + 1j * ys)   # ys≤0 是下边界，上下对称画
        ax.plot(z.real, z.imag, lw=1.1)
        ax.plot(z.real, -z.imag, lw=1.1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"ℓ_{p:g} 花（ratio={ratios[p]:.3f}）", fontsize=9)
plt.show()
```

### 2.2 球面与双曲花瓣：三种常曲率几何的统一公式

同一构造在球面（`κ>0`）、欧氏（`κ=0`）、双曲（`κ<0`）上给出**同一个公式**——只要把 `tan(·)` 换成对应几何的 `tan_κ`。这是"花可以长在曲面上"的最干净证据。

**步骤。**

1. `Flowers/curved_flower.py`：`spherical_flower(R, n, ...)`、`hyperbolic_flower(R, n, ...)`（Poincaré 圆盘或 Klein 模型出图）；
2. 核心量：花瓣透镜的弦长 `ℓ_κ(n; R)`，公式见下；
3. 测试：球面用三维小圆交会、双曲用双曲面模型暴力求交，与闭式比对（§6，误差 `<1e-12`）。

**数学。**

设定与欧氏完全平行：花心 `O`；花瓣圆心 `C₁, C₂` 在 `O` 的测地圆（半径 `R`）上、夹角 `Θ = 2π/n`；花瓣圆是以 `C_i` 为心、测地半径 `R` 的"小圆"。透镜的公共弦 `PP'` 过 `C₁C₂` 中点 `M` 且垂直于它。在直角球面三角形 `OMC₁`（直角在 `M`）中用球面勾股：

```
cos R = cos|OM|·cos|MC₁|,     sin|MC₁| = sin R·sin(π/n)
```

再把 `P` 挂进三角形 `M-C₁-P`（直角在 `M`，`|C₁P| = R`）：

```
cos(ℓ/2) = cos R / cos|MC₁| = cos R / √(1 − sin²R·sin²(π/n))
         = cos( arctan(tan R·cos(π/n)) )
```

最后一步是三角恒等式（两边取 `cos` 验证）。于是**三种几何的花瓣弦长**：

```
欧氏   ℓ₀ = 2R·cos(π/n)
球面   ℓ  = 2·arctan( tan R · cos(π/n) )
双曲   ℓ  = 2·artanh( tanh R · cos(π/n) )
```

三者在小 `R` 极限下都回到 `2R cos(π/n)`；球面要求 `R < π/2`（保证花瓣弧取短弧）。**花瓣长公式就是"花在弯曲空间里的尺寸"**：给定 `n` 与 `R`，整个花被 `ℓ_κ` 锁定。

```python
import numpy as np

def lens_chord_formula(R, n, kappa=0.0):
    c = np.cos(np.pi / n)
    if kappa > 0:                       # 球面：单位球，半径 R 为测地半径
        return 2 * np.arctan(np.tan(R) * c)
    if kappa < 0:                       # 双曲：曲率 −1
        return 2 * np.arctanh(np.tanh(R) * c)
    return 2 * R * c

def lens_chord_sphere(R, n):
    """暴力：单位球上两组小圆的交点。O=北极 总是一个交点。"""
    th = 2 * np.pi / n
    C1 = np.array([np.sin(R), 0.0, np.cos(R)])
    C2 = np.array([np.sin(R) * np.cos(th), np.sin(R) * np.sin(th), np.cos(R)])
    g = C1 @ C2                                    # = cos²R + sin²R·cosΘ ≠ cosΘ
    # 交线 = {v : v·C1 = v·C2 = cosR}；其到原点的最近点 base 落在 span{C1,C2} 内
    ab = np.linalg.solve(np.array([[1.0, g], [g, 1.0]]),
                         np.array([np.cos(R), np.cos(R)]))
    base = ab[0] * C1 + ab[1] * C2
    nrm = np.cross(C1, C2)
    nrm /= np.linalg.norm(nrm)
    s = np.sqrt(max(1.0 - base @ base, 0.0))
    P1, P2 = base + s * nrm, base - s * nrm
    # 两个交点里离北极更远的那个才是 P（另一个就是北极 O）
    P = P1 if P1[2] < P2[2] else P2
    return np.arccos(np.clip(P[2], -1, 1))          # cos ℓ = O·P = P 的 z 分量

def lens_chord_hyper(R, n):
    """双曲面模型暴力：⟨v,C1⟩=⟨v,C2⟩=coshR, ⟨v,v⟩=1。"""
    th = 2 * np.pi / n
    C1 = np.array([np.cosh(R), np.sinh(R), 0.0])
    C2 = np.array([np.cosh(R), np.sinh(R) * np.cos(th), np.sinh(R) * np.sin(th)])
    tR = np.tanh(R)
    v1 = 2 * tR / (1.0 / np.cos(th / 2) ** 2 - tR ** 2)
    v2 = np.tan(th / 2) * v1
    v0 = 1.0 + tR * v1
    return np.arccosh(v0)                          # ℓ = O 到第二交点的距离

R, n = 0.5, 6
for name, brute, kap in (("球面", lens_chord_sphere, +1), ("双曲", lens_chord_hyper, -1)):
    a = lens_chord_formula(R, n, kap)
    b = brute(R, n)
    print(f"{name}: 闭式 {a:.12f} / 暴力 {b:.12f}")
    assert abs(a - b) < 1e-10
print(f"欧氏: {lens_chord_formula(R, n):.12f}")
```

### 2.3 仿射花：剪切、拉伸与 3D 投影恒等式

任意可逆仿射 `A` 把一朵花映成另一朵花（凸性、花瓣数不变），而且**规整 ratio 不变**——因为"相似 + 旋转"被共轭成"相似 + 共轭旋转"，相切条件原样保留。旧文 §6.3 的"3D 缝边 = 2D 花瓣拉伸 `a/c`"正是这条性质的特例。

**步骤。**

1. `Flowers/affine.py`：`affine_flower(A, ...)`（把任意已有花瓣点集乘 `A`）；若要"内部自洽"的仿射花（花瓣边界也在新度量下闭合），用 §1.1 的超椭圆族 + `A = diag(λ,μ)·R_θ`；
2. 关键测试：`ratio` 在 `A` 下不变；面积 ×`|det A|`；法向共轭旋转 `A R_δ A⁻¹`（不再是正交阵，所以花看起来"被推歪"）；
3. 与 3D 对接：正交投影 `(x,y,z) ↦ (x,y)` 把椭球冠花瓣映成椭圆花瓣，`ratio` 与 2D 版一致。

**数学。**

`A ∈ GL(2)`。原花 = `P` 在 `{s·R_φ}` 下的轨道；像花 = `A P` 在 `{s·(A R_φ A⁻¹)}` 下的轨道。相切是仿射不变的，所以若 `ratio*` 让原花吻合，则同一 `ratio*` 让像花吻合。面积：`Area(A P) = |det A|·Area(P)`。

```python
import numpy as np
import matplotlib.pyplot as plt

def oval_pts(a, b, d, n=4000):
    """对称椭圆花瓣的闭合边界（上弧左→右，下弧右→左）。"""
    alpha = np.arcsin(d / (2 * b))
    t = np.linspace(np.pi + alpha, 2 * np.pi - alpha, n)   # 上椭圆的"下弧"
    x, y = a * np.cos(t), d / 2 + b * np.sin(t)
    return np.concatenate([np.stack([x, y], -1),
                           np.stack([x[::-1], -y[::-1]], -1)])

def area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * abs(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))

a, b, d = 2.0, 1.0, 0.5
P = oval_pts(a, b, d)
A = np.array([[1.0, 0.45], [0.0, 1.0]])          # 剪切
Q = P @ A.T

print(f"面积比实测 {area(Q)/area(P):.9f}，|det A| = {abs(np.linalg.det(A)):.9f}")
assert abs(area(Q) / area(P) - abs(np.linalg.det(A))) < 1e-9

# 把 p=q=2 的星形 ratio 在仿射后复验：瓣尖落弧残差
from cprdspy import oval_reg_ratio_mpl
ratio = oval_reg_ratio_mpl(a=a, b=b, d=d, N=6)
delta = np.pi / 6
Rot = np.array([[np.cos(delta), -np.sin(delta)],
                [np.sin(delta),  np.cos(delta)]])     # 旋转 +δ
x0 = a * np.sin(np.arccos(d / (2 * b)))
tip_in = np.array([[x0, 0.0]]) @ A.T                  # 内层瓣尖（A 后）
outer = ratio * (P @ Rot.T) @ A.T                     # 外层相邻花瓣（A 后）
dist = np.min(np.linalg.norm(tip_in[:, None, :] - outer[None, :, :], axis=-1))
print(f"仿射后瓣尖到外层花瓣边界的最小距离: {dist:.2e}")
assert dist < 5e-3                               # 边界离散误差

fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.4))
for ax, T, name in ((axes[0], np.eye(2), "原花（相似群）"), (axes[1], A, "剪切花（共轭群）")):
    for i in range(6):
        rot = np.array([[np.cos(2*np.pi*i/6), -np.sin(2*np.pi*i/6)],
                        [np.sin(2*np.pi*i/6),  np.cos(2*np.pi*i/6)]])
        R2 = P @ rot.T @ T.T
        ax.plot(R2[:, 0], R2[:, 1], lw=1.1)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(name, fontsize=9)
plt.show()
```

---

## 3. 换群 H：花瓣怎么排

### 3.1 叶序花：黄金角、Vogel 等面积排列与螺旋吻合

`Z_N` 均布是最"工程"的排法；植物用的是**黄金角螺旋**。这条路线把 P2 的群从"单层 `Z_N` + 层间半步"换成"叶序序列"，并把 P3 的 `δ` 从 `π/N` 释放为任意角。

**步骤。**

1. `Flowers/phyllotaxis.py`：`vogel_flower(N, c, petal_R, petal_r, ...)`（Vogel 螺旋 + 复用 `flower_petal` 画单片）；
2. `spiral_reg_ratio(a, b, d, delta)`：§5.4 星形方程的"任意 `δ` 版"（`δ = 黄金角` 即螺旋吻合）；
3. 测试：`δ=π/N` 时逐位复现 `oval_reg_ratio`（§6）；Vogel 点数-面积关系线性（§6）。

**数学。**

- 黄金角：`αg = 2π(1−1/φ) = π(3−√5) ≈ 137.5078°`。它是最"无理"的转角（连分数全 1），保证长期不重合、间隙最均匀。
- Vogel 排列 `r_k = c√k, θ_k = k·αg` 的**等面积**性质：半径 `r` 内点数 `K ≈ r²/c²`，故 `K ∝ πr²`——单位面积点数恒定。证明就是 `k = r²/c²` 代入。
- 螺旋吻合：把 P3 归约里的 `δ` 换成相邻两片的实际错角（黄金角），方程不变：

```
A u² + a² d sinδ·u + a²(d²/4 − b²) = 0,   A = b²cos²δ + a²sin²δ
```

唯一正根 `u*`、`ratio = x0/u*`。`δ = π/N` 时就是 `oval_reg_ratio`——**旧的层间吻合是这条连续谱上的一个刻度**。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import flower_petal_mpl, oval_reg_ratio_mpl

ga = np.pi * (3 - np.sqrt(5))                    # 黄金角 ≈ 2.39996 rad
print(f"黄金角 = {np.degrees(ga):.4f}°")

# 等面积检验：前 200 点，半径 r 内点数 ∝ r²
c = 0.31
k = np.arange(1, 201)
r = c * np.sqrt(k)
rr = np.linspace(1, r.max(), 12)
cnt = np.array([np.sum(r <= x) for x in rr])
corr = float(np.corrcoef(cnt[1:], rr[1:] ** 2)[0, 1])
print(f"点数 vs r² 相关系数: {corr:.6f}")
assert corr > 0.999

# 螺旋吻合：δ = 黄金角时的 ratio（与 oval_reg_ratio 同一条公式）
a, b, d = 2.0, 1.0, 0.5
def spiral_ratio(delta, a, b, d):
    ca, sa = np.cos(delta), np.sin(delta)
    A = b * b * ca * ca + a * a * sa * sa
    B = a * a * d * sa
    C = a * a * (d * d / 4 - b * b)
    u = (-B + np.sqrt(B * B - 4 * A * C)) / (2 * A)
    return a * np.sin(np.arccos(d / (2 * b))) / u

print("δ=π/6 复现 oval_reg_ratio:",
      f"{spiral_ratio(np.pi/6, a, b, d):.6f} vs {oval_reg_ratio_mpl(a=a, b=b, d=d, N=6):.6f}")
assert abs(spiral_ratio(np.pi/6, a, b, d) - oval_reg_ratio_mpl(a=a, b=b, d=d, N=6)) < 1e-12
print(f"δ=黄金角: ratio = {spiral_ratio(ga, a, b, d):.6f}")

def oval_bd(a, b, d, n=1200):
    al = np.arcsin(d / (2 * b))
    t = np.linspace(np.pi + al, 2 * np.pi - al, n)
    x, y = a * np.cos(t), d / 2 + b * np.sin(t)
    return np.concatenate([np.stack([x, y], -1),
                           np.stack([x[::-1], -y[::-1]], -1)])

fig, axes = plt.subplots(1, 2, figsize=(10.6, 5.2))
ax = axes[0]
for kk in range(1, 121):
    xk, yk = c * np.sqrt(kk) * np.cos(kk * ga), c * np.sqrt(kk) * np.sin(kk * ga)
    flower_petal_mpl(R=0.16, r=0.16, n=8, rotation=np.degrees(kk * ga),
                     center=(xk, yk), ax=ax, color="C2", alpha=0.9)
ax.set_aspect("equal"); ax.axis("off"); ax.set_title("Vogel 叶序花（120 片，黄金角）", fontsize=9)

ax = axes[1]
P = oval_bd(a, b, d)
s = spiral_ratio(ga, a, b, d)
Rot = np.array([[np.cos(ga), -np.sin(ga)], [np.sin(ga), np.cos(ga)]])
outer = (P / s) @ Rot.T
ax.plot(P[:, 0], P[:, 1], "C0", lw=1.2, label="内层花瓣（scale 1, 转 0）")
ax.plot(outer[:, 0], outer[:, 1], "C3", lw=1.2, label=f"外层花瓣（scale {s:.3f}, 转黄金角）")
ax.plot([a * np.sin(np.arccos(d / (2 * b)))], [0.0], "ko", ms=4)
ax.set_aspect("equal"); ax.axis("off"); ax.legend(fontsize=7, loc="lower left")
ax.set_title("螺旋吻合：瓣尖落在黄金角邻居的弧上", fontsize=9)
plt.show()
```

### 3.2 正多面体 3D 花：法向花瓣与接触半角表

2D 花的 `n` 片花瓣对应"球面上的 `n` 个方向"。把方向换成正多面体的**面法向**，就得到 3D 花；相邻花瓣刚好相切时，帽半径由法向夹角锁定（这是旧文 §6 椭球冠 3D 花"层内瓣数"的离散升级）。

**步骤。**

1. `CPR_3D/platonic_flower.py`：`platonic_flower(solid, theta_c, ...)`，每面一个"帽瓣"（`θc ≤ 相邻法向夹角/2`）；
2. 用 Rodrigues 公式把 2D 花瓣/圆帽旋转到各法向；
3. 测试：五种立体的最小法向夹角与 `2θc` 一致（§6 表）。

**数学。**

正多面体的面法向集合 = 对偶立体的顶点集合（立方体 ↔ 八面体、十二面体 ↔ 二十面体自对偶例外但可互取）。相邻帽瓣不重叠 ⇔ 帽半角 `θc ≤ αmin/2`，`αmin` 为最小法向夹角。五种立体的 `αmin`：

| 立体 | 面数 | 法向来源 | `αmin` | 接触半角 `θc` |
|---|---|---|---|---|
| 四面体 | 4 | 自身顶点取反 | 109.471° | 54.736° |
| 立方体 | 6 | 立方体顶点 | 90° | 45° |
| 八面体 | 8 | 立方体顶点 | 70.529° | 35.264° |
| 十二面体 | 12 | 二十面体顶点 | 63.435° | 31.717° |
| 二十面体 | 20 | 十二面体顶点 | 41.810° | 20.905° |

```python
import numpy as np
import matplotlib.pyplot as plt

phi = (1 + np.sqrt(5)) / 2
def uni(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)

cube = uni([[sx, sy, sz] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)])
tetra = uni([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])
icosa = uni([[0,s,sp] for s in (-1,1) for sp in (-phi,phi)] +
            [[s, sp, 0] for s in (-1,1) for sp in (-phi,phi)] +
            [[sp, 0, s] for s in (-1,1) for sp in (-phi,phi)])
dodeca = uni([[sx,sy,sz] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)] +
             [[0, s/phi, sp] for s in (-1,1) for sp in (-phi,phi)] +
             [[s/phi, sp, 0] for s in (-1,1) for sp in (-phi,phi)] +
             [[sp, 0, s/phi] for s in (-1,1) for sp in (-phi,phi)])

axis6 = np.vstack([np.eye(3), -np.eye(3)])         # 立方体 6 个面法向
solids = {
    "四面体":  (-tetra, 4),          # 面法向 = 顶点取反
    "立方体":  (axis6, 6),
    "八面体":  (cube, 8),            # 八面体面法向 = 立方体顶点
    "十二面体": (icosa, 12),
    "二十面体": (dodeca, 20),
}
expect = {"四面体": 109.471, "立方体": 90.0, "八面体": 70.529,
          "十二面体": 63.435, "二十面体": 41.810}
print(f"{'立体':<6}{'αmin':>10}{'θc':>10}")
for name, (N, faces) in solids.items():
    cosang = np.clip(N @ N.T, -1, 1)
    iu = np.triu_indices(len(N), k=1)
    amin = np.degrees(np.arccos(cosang[iu].max()))
    print(f"{name:<6}{amin:>9.3f}°{amin/2:>9.3f}°  (vectors={len(N)}, faces={faces})")
    assert abs(amin - expect[name]) < 0.01

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection="3d")
N, _ = solids["二十面体"]
thc = np.radians(20.905)
for nvec in N:                                   # 每个面法向画一个接触帽的边界圈
    e1 = uni(np.cross(nvec, [0, 0, 1.0] if abs(nvec[2]) < 0.9 else [1.0, 0, 0]))
    e2 = np.cross(nvec, e1)
    t = np.linspace(0, 2 * np.pi, 80)
    ring = np.cos(thc) * nvec + np.sin(thc) * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)
    ax.plot(ring[:, 0], ring[:, 1], ring[:, 2], "C0", lw=0.8)
ax.set_box_aspect((1, 1, 1)); ax.axis("off")
ax.set_title("二十面体法向花：20 个接触帽（θc=20.905°）", fontsize=9)
plt.show()
```

### 3.3 rotor 花瓣：对数螺线弧与啁啾

`motion_rotor` 的 `HybridAtom` 给出 `γ(t) = e^{σt}(u cosθ + v sinθ)`。取 `u=(1,0), v=(0,±1), ω=2π`，它的图像就是一瓣"对数螺线花瓣"——这是所有方向里唯一与项目内核**直接共享代码**的一条。

**步骤。**

1. `motion_rotor` 已实现；只需在 `Flowers` 里加薄封装 `rotor_petal(sigma, chirp, ...)`，把 `HybridAtom` 的两条轨迹拼成花瓣；
2. 三个参数：`σ`（包络率，瓣的"螺距"）、`α`（啁啾，瓣尖的相位错开）、`ω`（圈数）；
3. 测试：`θ(1)=2π` 时两弧在 `(e^σ, 0)` 闭合成尖；`α≠0` 时尖角 = `α/2`（§6）。

**数学。**

```
γ±(t) = e^{σt}·(cos 2πt, ±sin 2πt),   t ∈ [0, 1]
```

- `t=0`：两弧同点 `(1, 0)`；`t=1`：`θ=2π`，两弧交于 `(e^σ, 0)`——花瓣天然闭合，尖角为 0（尖点）；
- `σ` 越大，外端越远、瓣越"细长"；`σ=0` 退化为同一单位圆（两弧重合，退化）；
- 加啁啾 `θ(t) = 2πt + ½αt²`：尖端相位变为 `2π + α/2`，两弧不再交于同一点，而是各自停在半径 `e^σ`、夹角 `α/2` 的圆上——**花瓣"张开了嘴"**，`α/2` 就是开口角。这正是 rotor 理论里"连续形变 + 不连续效应"的最小样本。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import HybridAtom

fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.6))
t = np.linspace(0, 1, 1200)

ax = axes[0]
for sigma, col in ((0.25, "C0"), (0.55, "C1"), (0.9, "C2")):
    up = HybridAtom(u=(1, 0), v=(0, 1),  w=2 * np.pi, sigma=sigma)
    dn = HybridAtom(u=(1, 0), v=(0, -1), w=2 * np.pi, sigma=sigma)
    pu, pd = up.evaluate(t), dn.evaluate(t)
    ax.plot(pu[:, 0], pu[:, 1], col, lw=1.2)
    ax.plot(pd[:, 0], pd[:, 1], col, lw=1.2)
    tip = np.exp(sigma)
    assert np.allclose(pu[-1], [tip, 0], atol=1e-9)
    assert np.allclose(pd[-1], [tip, 0], atol=1e-9)
ax.set_aspect("equal"); ax.axis("off")
ax.set_title("rotor 花瓣：γ± = e^{σt}(cos2πt, ±sin2πt)", fontsize=9)

ax = axes[1]
for alpha_, col in ((0.0, "C3"), (0.8, "C4"), (1.6, "C5")):
    up = HybridAtom(u=(1, 0), v=(0, 1),  w=2 * np.pi, sigma=0.55, chirp=alpha_)
    dn = HybridAtom(u=(1, 0), v=(0, -1), w=2 * np.pi, sigma=0.55, chirp=alpha_)
    pu, pd = up.evaluate(t), dn.evaluate(t)
    ax.plot(pu[:, 0], pu[:, 1], col, lw=1.2, label=f"α={alpha_:g}")
    ax.plot(pd[:, 0], pd[:, 1], col, lw=1.2)
    ang = np.degrees(np.arctan2(pu[-1, 1], pu[-1, 0]))
    print(f"α={alpha_:g}: 尖端位置角 {ang:.3f}°（应 ≈ {np.degrees(alpha_/2):.3f}°）")
    assert abs(ang - np.degrees(alpha_ / 2)) < 0.05
ax.set_aspect("equal"); ax.axis("off"); ax.legend(fontsize=7)
ax.set_title("啁啾张口：开口角 = α/2", fontsize=9)
plt.show()
```

---

## 4. 换现象 Φ：不只是"画出来"，还要"设计出来"

### 4.1 包络视角：无解边界就是相切

旧文 §5.4 的放射模式存在条件 `tan δ ≤ (4b²−d²)/(4ad)` 的几何含义是：**瓣尖射线与该层花瓣弧相切时判别式归零**。这把"有没有 ratio"翻译成"包络碰不碰得到"，是可推广的诊断工具：任何族的无解边界都是判别式 = 0（相切），而不是不等式。

**步骤。**

1. `Flowers/envelope.py`：`margin(ratio, ...)` 返回瓣尖点代入边界方程的有符号余量；画 `margin(ratio)` 曲线，零点 = 接触，重根 = 相切；
2. 探针参数（旧文同款）：`a=3, b=1.15, d=1.4`，`N*=π/arctan((4b²−d²)/(4ad)) ≈ 16.06` ⇒ `N=16` 无解、`N=17` 有解；
3. 测试：`margin` 在 `N=16` 恒正、`N=17` 变号两次（§6）。

**数学。**

接触条件 `margin(ratio)=0` 是 `ratio` 的方程；`margin` 关于 `u = (a+x0)/ratio` 是 §5.4 的二次式 `F(u)`。相切 = `F` 与横轴相切 = 判别式 `D(δ)=0`。`D` 对 `N` 单调 ⇒ 存在唯一的临界层数 `N*`，`tan(π/N*) = (4b²−d²)/(4ad)`。

```python
import numpy as np
import matplotlib.pyplot as plt

a, b, d = 3.0, 1.15, 1.4
x0 = a * np.sqrt(1 - (d / (2 * b)) ** 2)
Nstar = np.pi / np.arctan((4 * b * b - d * d) / (4 * a * d))
print(f"N* = {Nstar:.4f}（tan(π/N*) = {(4*b*b-d*d)/(4*a*d):.6f}）")

def margin(ratio, N):
    delta = np.pi / N
    u = (a + x0) / ratio
    return ((u * np.cos(delta) - a) / a) ** 2 + ((u * np.sin(delta) + d / 2) / b) ** 2 - 1

ratios = np.linspace(1.0, 9.0, 4001)
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for N, col in ((16, "C3"), (17, "C0"), (18, "C1")):
    m = np.array([margin(r, N) for r in ratios])
    ax.plot(ratios, m, col, lw=1.2, label=f"N={N}")
    print(f"N={N}: margin 最小值 = {m.min():+.3e}（负值 = 有解）")
ax.axhline(0, color="k", lw=0.6)
ax.set_xlabel("ratio"); ax.set_ylabel("margin(ratio)")
ax.legend(fontsize=8)
ax.set_title(f"放射模式包络：N*≈{Nstar:.2f}，N=16 不接触、N≥17 接触", fontsize=9)
plt.show()
```

### 4.2 谱设计：用支撑函数造花，凸性条件 `h+h''>0`

反过来问：给定"想要的花瓣起伏"，能不能直接写出边界？能——用支撑函数 `h(θ)`。`h(θ)=R+ε·cos kθ` 就是"`k` 重起伏的圆"，凸性有精确阈值 `ε < R/(k²−1)`。这是"谱设计"方向的第一步：把花瓣的振幅与角频率当作设计变量。

**步骤。**

1. `Flowers/spectral.py`：`support_curve(h, hp, ...)`（由 `h, h'` 还原曲线）、`ripple_flower(k, eps, R, ...)`（`h = R + ε cos kθ`）；
2. 凸性检查器 `min(h+h'') > 0`；
3. 测试：`ε` 跨过 `R/(k²−1)` 时凸性翻转（§6）。

**数学。**

给定 `h(θ)`，边界 `z(θ) = (h + i h')·e^{iθ}`；其曲率符号由 `h + h''` 决定（严格凸 ⇔ `h+h''>0`）。`h = R + ε cos kθ` 代入：

```
h + h'' = R + ε(1 − k²)cos kθ  ⇒  min = R − ε(k²−1)
```

凸 ⇔ `ε < R/(k²−1)`。`h' = −εk sin kθ` 在 `θ=0` 处为 0，`h''` 连续——是"光滑涟漪"；把 `h'` 加一个跳变（斜坡项）就得到带尖角的花瓣（尖角开口角 = `h'` 的跳量）。

```python
import numpy as np
import matplotlib.pyplot as plt

R, k = 1.0, 6
eps_c = R / (k * k - 1)
print(f"凸性阈值 ε_c = 1/(k²−1) = {eps_c:.6f}")

fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2))
th = np.linspace(0, 2 * np.pi, 2000)
for ax, eps in zip(axes, (0.85 * eps_c, 1.25 * eps_c)):
    h = R + eps * np.cos(k * th)
    hp = -eps * k * np.sin(k * th)
    z = (h + 1j * hp) * np.exp(1j * th)
    m = R + eps * (1 - k * k) * np.cos(k * th)
    ax.plot(z.real, z.imag, lw=1.2)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"ε/ε_c = {eps/eps_c:.2f}，min(h+h'') = {m.min():+.3f}", fontsize=9)
    print(f"ε/ε_c={eps/eps_c:.2f}: min(h+h'') = {m.min():+.6f}, 凸 = {m.min() > 0}")
plt.show()
```

### 4.3 分岔视角：Cassini 结点与 `∇F=0`

`b=f` 时 Cassini 曲线在原点出现结点（`∇F=0`），两侧 `b<f`/`b>f` 的"花瓣数"从 `n` 片分离变成 1 条带坑曲线。把"花瓣数"当成隐函数曲线的形态学不变量来研究，是这条轴的钥匙：**花瓣 = 分岔后的连通分支**。

**步骤。**

1. `Flowers/bifurcation.py`：`node_check(F, x, y)`（数值梯度）、`morphology_sweep(...)`（扫参数、数分支）；
2. 探针：`n=1` 的 Cassini 在 `b/f ∈ {0.7, 1.0, 1.4}` 下 `x` 轴零点数 `4 → 3 → 2`（§6）；
3. 与 §1.5 合并实现即可。

**数学。**

`F(x,y) = (x²+y²+f²)² − 4f²x² − b⁴`。`b=f` 时 `F(0,0)=0` 且 `∇F(0,0)=0`（各偏导都含 `x` 或 `y` 因子）——结点；局部展开 `F ≈ −4f²x² + O(4)`，两条分支以 `x²` 型相切（"X" 形交叉）。`b` 越过 `f` 时两条分支在原点粘合、结点消失——花瓣数改变。

```python
import numpy as np
import matplotlib.pyplot as plt

f = 1.0
def F(x, y, b):
    return (x*x + y*y + f*f)**2 - 4*f*f*x*x - b**4

eps = 1e-6
gx = (F(eps, 0, f) - F(-eps, 0, f)) / (2 * eps)
gy = (F(0, eps, f) - F(0, -eps, f)) / (2 * eps)
print(f"b=f 时原点处 |∇F| = {np.hypot(gx, gy):.3e}（应为 0）")
assert np.hypot(gx, gy) < 1e-9

fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
for ax, (b, note) in zip(axes, ((0.7, "两瓣"), (1.0, "结点"), (1.4, "单条"))):
    xs = np.linspace(-1.8, 1.8, 400)
    ys = np.linspace(-1.8, 1.8, 400)
    X, Y = np.meshgrid(xs, ys)
    ax.contour(X, Y, F(X, Y, b), levels=[0], colors="C0", linewidths=1.2)
    ax.plot(0, 0, "r+", ms=10)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"b/f = {b:g}（{note}）", fontsize=9)
plt.show()
```

---

## 5. 实施路线图与工程接线

### 5.1 优先级

| 方向 | 新函数 | 难度 | 依赖 | 建议 |
|---|---|---|---|---|
| §1.1 超椭圆花 | `superellipse_petal/_flowers/_reg_ratio` | ★ | 无 | **第一个做**：数学最顺、和 `oval_*` 完全同构 |
| §3.1 叶序花 | `vogel_flower`、`spiral_reg_ratio` | ★ | `flower_petal` | 纯组装，代码最少 |
| §1.2 摆线花 | `epitrochoid_flower`、环数计数 | ★★ | `Cycloid` | 与 Fourier/HybridAtom 呼应 |
| §1.6 offset | `offset_curve` | ★★ | 无 | 通用工具，后续多方向复用 |
| §2.3 仿射 | `affine_flower` | ★★ | 无 | 测试即证明，几乎零数学风险 |
| §1.5 Cassini | `cassini_flower`、形态判定 | ★★ | 无 | 配图效果好 |
| §1.3 渐开线 | `involute_petal`、`gear_flower` | ★★★ | 无 | 需要齿顶弧与 psi0 约定文档 |
| §2.2 球面/双曲 | `spherical_flower`、`hyperbolic_flower` | ★★★ | 无 | 出图用 Poincaré 圆盘 |
| §3.2 正多面体 3D | `platonic_flower` | ★★★ | `CPR_3D` | 与 `ellipsoid_flower` 共享帽几何 |
| §1.4 常宽/Wankel | `reuleaux`、`peritrochoid` | ★★ | 无 | 与 rotor 方向合并做 |
| §1.7 Jacobi | `cn_petal` | ★★ | scipy | 小众但出图独特 |
| §1.8 非对称透镜 | `asym_petal` | ★ | 无 | 可与 §1.1 合一款 `asym=(r1,r2)` |
| §3.3 rotor 花瓣 | `rotor_petal`（薄封装） | ★ | `HybridAtom` | 已有内核，新代码最少 |
| §4.x 现象工具 | `margin`、`support_curve`、形态扫描 | ★★★ | — | 作为前几项的测试工具落地 |

### 5.2 接线清单（照抄 `oval_flowers` 的落地方式）

```text
1. 模块：cprdspy/CPR_matplotlib/Flowers/<name>.py
   - 纯计算函数返回点集/标量；画图函数 ax=None 时用 plt.gca()，返回坐标数组
   - 角度参数统一弧度内部约定，对外 use_degree 开关（家族惯例）
   - __all__ 里登记公开名
2. 包导出：Flowers/__init__.py → CPR_matplotlib/__init__.py（扁平名）
3. 顶层别名：cprdspy/__init__.py 里的 *_mpl（matplotlib 家族一律带后缀；
   注意 Cycloid 家族是历史例外，不带后缀）
4. README：Flowers/README.md 的函数计数与一览表；顶层 README 的导出计数
5. 测试：tests/test_flower_*.py；导出契约见 tests/test_exports.py
6. 文档：docs/flower-petal-mathematics.md §8.1 索引 + 本文对应方向的"已实现"标记
7. 配图：tools/gen_flower_math_figs.py 增加 figN_*（保持"文档公式 ↔ 图"一一对应）
```

### 5.3 方向之间的合流

- `§1.1 超椭圆 ↔ §2.1 ℓ_p`：`p=q` 时两者是同一族（超椭圆体 = 仿射 `ℓ_p` 球）；
- `§1.2 摆线 ↔ §3.3 rotor`：epitrochoid 的两项傅里叶 = `HybridAtom(u, v, w)` 的最小实例；
- `§1.4 Wankel ↔ §3.3 rotor`：转子壳 = 3:2 滚动的包络，同一族运动；
- `§1.5 Cassini ↔ §4.3 分岔`：花瓣数 = 结点分岔的产物；
- `§2.3 仿射 ↔ 旧文 §6.3 3D 花瓣`：3D 正投影就是仿射特例，ratio 不变由此解释。

---

## 6. 数值校验记录

| 校验项 | 结果 |
|---|---|
| §1.1 `p=q=2` 时星形/放射 ratio 与 `oval_reg_ratio` 对齐 | 两组参数逐位相等：`1.606037 / 3.032740`、`1.370574 / 1.860433`（误差 `<1e-9`） |
| §1.1 `(p,q)=(2.5,1.5),(4,4)` 端到端瓣尖落弧 | 距离 `4.8e-4 / 1.3e-3`（`<5e-3`，边界离散误差；ratio `1.554504 / 1.403574`） |
| §1.2 环数 = `R/r`（`(3,1)→3`、`(5,1)→5`） | 逐一相等 |
| §1.2 两项傅里叶：DFT 非零频点 | 恰 2 项（`k=1,4`），重建误差 `5.0e-15` |
| §1.3 渐开线恒等式 `|w|=rb√(1+t²)`、`arg w=inv α` | 误差 `<1e-12` |
| §1.3 齿厚公式 `ψ(r)=ψp+invαp−invα(r)` 回代 | 公式 `0.477207` / 实测 `0.476758`（采样误差 `4.5e-4`） |
| §1.4 Reuleaux 宽度恒定、周长 = `πw` | 宽度 `0.999990 ~ 1.000000`；周长 `3.141583`（`π=3.141593`） |
| §1.5 Cassini `x` 轴零点数 `b/f = 0.7/1.0/1.4` | `4 / 3 / 2` |
| §1.5 `n=1` 凹坑消失阈值 `b=√2 f` | `min κ(1.2f) = −0.586 < 0`；`min κ(1.5f) = +0.099 > 0`；`b=√2f` 处归零 |
| §1.6 椭圆 offset 凸性阈值 `b²/a = 0.5` | 总转折角：`+0.3 → 2π`、`−0.4 → 2π`、`−0.6 → 18.75（>2π 打结）` |
| §1.7 `cn(±K,k)=0`（`k∈{0,0.5,0.9,0.99}`） | 误差 `<1e-12` |
| §1.8 非对称透镜双路 `x0` | 误差 `<1e-12` |
| §2.1 `ℓ_p` 星形 ratio | `p=2` 与 `oval_reg_ratio` 对齐；`p=1.2/1.5/3/6 → 1.8137/1.7259/1.4682/1.3545`（单调） |
| §2.2 球面/双曲弦长闭式 vs 暴力求交 | 球面 `0.883813271527`、双曲 `0.847786474121`（欧氏 `0.866025403784`），误差 `<1e-10` |
| §2.3 仿射面积比 = `|det A|` | `1.000000000`（误差 `<1e-9`） |
| §2.3 仿射后瓣尖落弧最小距离 | `5.04e-04` |
| §3.1 `δ=π/N` 时 `spiral_reg_ratio` 复现 `oval_reg_ratio` | `1.606037` 逐位一致（误差 `<1e-12`）；黄金角给出 `1.926966` |
| §3.1 Vogel 点数-半径² 相关 | `0.999986` |
| §3.2 五种立体 `αmin` / `θc` | `109.471/90/70.529/63.435/41.810°`，`θc = αmin/2` 逐项通过 |
| §3.3 rotor 尖端 `(e^σ,0)`、开口角 `α/2` | 尖端误差 `<1e-9`；开口角 `22.918°/45.837°` 与 `α/2` 一致 |
| §4.1 `N*=16.0549`；`N=16` margin 恒正、`N=17/18` 变号 | margin 最小值 `+1.75e-3 / −2.90e-2 / −5.74e-2` |
| §4.2 凸性阈值 `ε_c=1/(k²−1)` | `0.85ε_c → min(h+h'')=+0.150`；`1.25ε_c → −0.250` |
| §4.3 `b=f` 时 `|∇F(0,0)|=0` | `<1e-9`（实测 0） |

复跑方式（仓库根目录；`PYTHONPATH=.` 保证用仓库里的 `cprdspy` 而不是 site-packages 的旧版）：

```bash
PYTHONPATH=. python tools/check_readme_snippets.py docs/flower-generalization-map.md --verbose
```
