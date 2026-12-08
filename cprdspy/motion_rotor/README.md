# cprdspy/motion_rotor — 统一运动内核（HybridAtom = ODE 解 + SO(n) 群轨道）

> 顶层入口（只有 8 个名字重导出）：`cprdspy.HybridAtom` / `HarmonicAtom` / `HybridComposition` /
> `hybrid_decompose` / `hybrid_decompose_fft` / `hybrid_decompose_prony` / `hybrid_gallery` / `to_hybrid`
> 完整入口：`from cprdspy.motion_rotor import …`
> 相关：[rotor](../rotor/README.md) · [motion](../motion/README.md) · [仓库根 README](../../README.md)

## 这个目录提供什么

把 `cprdspy.rotor`（群轨道语言）和 `cprdspy.motion`（线性 ODE 解空间语言）统一成一个原语：
**`HybridAtom` 是一个二阶常系数线性 ODE 的实解基 + 可选的 SO(n) 平面旋转**，
`HybridComposition` 是多原子叠加（Fourier–Laplace 级数）。

三层架构：

| 层 | 模块 | 内容 |
|---|---|---|
| DSL / 预设 | `construct.py` | `circle` / `ellipse` / `line` / `spiral` / `chirp_atom` / `rose` / `epicycle` / `torus` / `torus_knot` / `gyro` / `lissajous` / `flower` / `gallery` |
| 表示 | `hybrid_atom.py`、`hybrid_composition.py` | `HybridAtom`（原语）、`HybridComposition`（叠加） |
| 求解 | `geometry.py`、`analysis.py`、`decompose.py`、`bridge.py` | 闭式微分/曲率、闭合判定、FFT/Prony 反编译、与旧模块互转 |

数学只有一句（`σ` 包络率、`ω` 频率、`α` 啁啾率）：

```
γ(t) = e^{σ·t} · (u cosθ + v sinθ) + center ,   θ(t) = ω·t + ½α·t²
```

`σ=0, α=0` 时就是 `γ'' + ω²γ = 0` 的解，圆/椭圆/线段都是它的特例；`σ≠0` 得螺线，`α≠0` 得扫频。
全部导数都是闭式的，所以 `velocity` / `acceleration` / `curvature` 不需要数值差分。

## 30 秒跑通

```python
import numpy as np
from cprdspy.motion_rotor import HybridAtom

atom = HybridAtom(u=[1.0, 0.0], v=[0.0, 1.0], w=2.0)   # 逆时针圆：γ(t)=(cos2t, sin2t)
print(atom.evaluate(0.0))                              # [1. 0.]
print(np.round(atom.velocity(0.0), 3))                 # [ 0. -2.]
print(round(atom.curvature(0.3), 3))                   # 1.0
print(atom.is_circular(), atom.shape_summary())        # True [圆] 半轴=(1, 1), ω=[2.]
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy.motion_rotor import rose, gyro, decompose` | **推荐**，`__all__` 里 30 个公开名字全在这里 |
| `from cprdspy import HybridAtom, hybrid_decompose` | 顶层只重导出了 8 个名字，且 `decompose` 改名为 `hybrid_decompose` |
| `from cprdspy.rotor.rotor2d import Rotor2D` | 旧模块，可被 `to_hybrid` 接收 |
| `import cprdspy; cprdspy.circle` | ⚠️ **不是本模块的 `circle`**：顶层 `cprdspy.circle` 来自 `CPR_plotly.Circles`，`cprdspy.torus_knot` 来自 `CPR_matplotlib.Cycloid` |

```python
import cprdspy
import cprdspy.motion_rotor as mr

print(cprdspy.HybridAtom is mr.HybridAtom)      # True
print(cprdspy.hybrid_decompose is mr.decompose) # True
print(cprdspy.circle.__module__)                # cprdspy.CPR_plotly.Circles.circle_config（同名不同物）
print(mr.circle.__module__)                     # cprdspy.motion_rotor.construct
```

## 核心对象

### `HybridAtom(u, v, w, center=None, sigma=None, chirp=None, label=None)`

| 参数 | 含义 | 维度 |
|---|---|---|
| `u` | t=0 时的位置向量（椭圆第一半轴） | `(n,)` |
| `v` | t=0 时速度方向（椭圆第二半轴） | `(n,)`，**必须与 `u` 等长** |
| `w` | 频率 `ω`，标量或向量 | `(d,)`；`d` 就是 `param_dim` |
| `center` | 平移中心 | `(n,)` |
| `sigma` | 包络率 `σ`，标量自动广播到 `d` 维 | `(d,)` |
| `chirp` | 啁啾率 `α`，标量自动广播 | `(d,)` |

属性：`u`、`v`、`w`、`center`、`sigma`、`chirp`、`dim`（=n）、`param_dim`（=d）。
`HarmonicAtom` 是 `HybridAtom` 的别名（同一个类，不是子类）。

| 方法 | 返回 | 说明 |
|---|---|---|
| `evaluate(t)` / `atom(t)` | `(n,)` 或 `(B, n)` | `γ(t)`；标量 `t` 返回 `(n,)` |
| `velocity(t)` | `(n,)` / `(B, n)`；`d>1` 时 `(B, n, d)` | `γ'(t)`，闭式 |
| `acceleration(t)` | 同上 | `γ''(t)`，闭式 |
| `partial(t, k)` | `(n,)` / `(B, n)` | `∂γ/∂t_k`（`d>1` 时的 Jacobian 列） |
| `curvature(t)` | `float` 或 `(B,)` | `κ = |γ'∧γ''| / |γ'|³`；**`d>1` 恒为 NaN** |
| `semi_axes()` / `area()` / `amplitude()` | `(a, b)` / `float` / `float` | 由 `M=[u v]` 的 SVD 得到 |
| `is_circular()` / `is_segment()` / `is_ellipse()` / `is_spiral()` / `is_chirp()` | `bool` | 形状分类 |
| `shape_summary()` / `to_math()` | `str` | 人读描述 / LaTeX 形式 |
| `canonical()` | `HybridAtom` | 把 `ω<0` 翻正，同时把 `v` 取反 |
| `simplify_triplet()` | `dict` | `major/minor/aspect/U/V/delta`（SVD 规范形） |
| `to_Rotor2D()` / `to_Rotor3D()` | `list[Rotor2D]` / `list[Rotor3D]` | 拆成 ±ω 两个圆原子；有 `σ/α` 时抛 `ValueError` |
| `to_cd_coefficients()` | `(C, D)` 复数 | `γ = C·e^{-iθ} + D·e^{iθ}` |

代数：`a1 + a2 → HybridComposition`，`a * 2`、`-a`、`a - b` 都返回新原子（`center` 一起缩放）。

```python
import numpy as np
from cprdspy.motion_rotor import HybridAtom

a = HybridAtom([2.0, 0.0], [0.0, 0.5], 1.5, center=(1, 2), sigma=0.1, chirp=0.2)
print(a.evaluate([0.0, 1.0]).shape)              # (2, 2)：2 个时刻 × 2 维
print(a.velocity(0.0).shape, a.acceleration(0.0).shape)   # (2,) (2,)
print(a.semi_axes(), round(a.area(), 3), a.amplitude())   # (2.0, 0.5) 3.142 2.0
print(a.is_spiral(), a.is_chirp(), a.is_segment())        # True True False
print(a.to_math())
print(a.canonical())                             # 频率已是正的不变
```

### `HybridComposition(atoms=None, offset=None)`

`γ(t) = offset + Σ atom_k(t)`。所有原子的 `dim` 与 `param_dim` 必须一致，否则构造函数直接 `ValueError`。

| 方法 | 返回 | 说明 |
|---|---|---|
| `evaluate/velocity/acceleration/curvature(t)` | 同 `HybridAtom` | 逐原子求和后再算曲率（不是曲率相加） |
| `partial(t, k)` | 同 | 求和 |
| `simplify(tol=1e-10)` | `HybridComposition` | 合并 `(w, sigma, chirp)` 全同的原子；近零原子并进 `offset` |
| `canonical()` | `HybridComposition` | 每个原子翻正频率 |
| `is_closed(rel_tol=1e-9)` / `total_period()` / `period_lattice()` | `bool` / `float` / `(d,d)` | 委托 `analysis.py` |
| `len()` / `for` / `[i]` | 原子数 / 原子 / 原子 | —— |

代数：`comp + atom`、`comp + comp`（`offset` 相加）、`comp * 2`、`-comp`、`comp - other`。

```python
import numpy as np
from cprdspy.motion_rotor import circle, rose

r5 = rose(5)                                   # 玫瑰线 r=cos(5θ) = 两个圆原子
print(len(r5), r5.is_closed(), round(r5.total_period(), 4))   # 2 True 3.1416
print(r5.evaluate(0.0), np.round(r5.curvature(0.3), 3))

c = circle(1.0, 1.0) + circle(0.5, 2.0)        # 原子相加 -> 叠加
print(type(c).__name__, len(c), c.evaluate(0.0))
print(len((c * 2).atoms), np.round((c * 2).evaluate(0.0), 3))
```

## 预设（`construct.py`）

| 函数 | 返回 | 说明 |
|---|---|---|
| `circle(radius=1, omega=1, phase=0, center=None, dim=2, plane=None)` | `HybridAtom` | 圆；`dim=3` 时 `plane='xy'/'yz'/'zx'` |
| `ellipse(a=2, b=1, omega=1, phase=0, center=None)` | `HybridAtom` | 半轴正好 `a, b` |
| `line(omega=1, length=2, center=None)` | `HybridAtom` | 线段：`v=0`，退化振动 |
| `spiral(radius=1, omega=1, sigma=0.1, chirp=0, center=None)` | `HybridAtom` | 对数螺线（`σ>0` 外扩、`σ<0` 收缩） |
| `chirp_atom(a=1, b=1, omega=1, chirp=0.01, phase=0, center=None)` | `HybridAtom` | 扫频椭圆 |
| `rose(k=5, scale=1, center=None)` | `HybridComposition` | `r=cos(kθ)`，2 个原子 |
| `epicycle(R=3, r=1, n=7, d=0, center=None)` | `HybridComposition` | 外摆线（万花尺），2 个原子 |
| `torus(R=3, r=1, p=5, q=7, center=None)` | `HybridComposition` | 环面，4 个原子，`param_dim=2` |
| `torus_knot(p=2, q=3, R=3, r=1, center=None)` | `HybridComposition` | 环面纽结，`torus` 的对角切片，`param_dim=1` |
| `gyro(radius=1, omega1=1, omega2=5, center=None)` | `HybridComposition` | 双平面圆原子叠成陀螺 |
| `lissajous(a=3, b=2, Ax=1, Ay=1, center=None)` | `HybridComposition` | 利萨如图，两个线段原子 |
| `flower(n_petals=5, scale=1, inner=0, center=None)` | `HybridComposition` | `(n+1)/(1-n)` 双圆叠加 |
| `gallery()` | `dict[str, HybridComposition]` | 13 个现成预设 |

```python
import numpy as np
from cprdspy.motion_rotor import gallery, torus, torus_knot, gyro, lissajous, flower

fam = gallery()
print(sorted(fam))                                   # 13 个预设
for name in ("circle", "rose_5", "trefoil_knot", "gyro", "spiral_decay"):
    fam[name].evaluate(0.3)                          # 都能求值
print(torus(3, 1, 5, 7).param_dim, torus_knot(2, 3).param_dim)   # 2 1
print(np.round(torus(3, 1, 5, 7).evaluate((0.2, 0.3))[0], 3))    # 取第 0 行（见坑 6）
print(np.round(gyro().evaluate(0.2), 3), np.round(lissajous(3, 2).evaluate(0.2), 3))
print(np.round(flower(5).evaluate(0.2), 3))
```

## 反编译：采样 → `HybridComposition`

| 函数 | 输入 | 说明 |
|---|---|---|
| `decompose_fft(samples, M=None, nu=0, tol=1e-10, min_amp=None)` | 复数数组（2D 曲线）或 `(M, n)` 实数数组 | 均匀周期采样的 DFT；直流并进 `offset` |
| `decompose(samples, method='fft'/'prony', **kw)` | 同上 | 分发器，默认 `method='fft'` |
| `decompose_prony(samples, n_atoms=None, tol=1e-10)` | 复数采样 | Hankel SVD 的 Prony 稀疏拟合，理论上可带 `σ` |

```python
import numpy as np
from cprdspy.motion_rotor import circle, rose, decompose, decompose_fft

t = np.linspace(0, 2 * np.pi, 256, endpoint=False)
z = circle(1.0, 1.0).evaluate(t)
zc = z[:, 0] + 1j * z[:, 1]                 # 2D 曲线 -> 复数采样

comp = decompose_fft(zc)
print(len(comp), comp.offset)               # 1 [-4.0e-17  3.2e-18]：直流进 offset
print(np.max(np.abs(comp.evaluate(t) - z))) # 1.7e-16，往返精确

zr = rose(5).evaluate(t)
print(len(decompose_fft(zr[:, 0] + 1j * zr[:, 1])))   # 2 个原子
print(len(decompose(zc)))                             # 默认走 FFT
```

> ⚠️ `decompose_prony` 当前版本必抛 `numpy.linalg.LinAlgError`（见坑 5），不要写进生产流程。

## 闭合 / 周期格 / Q-rank（`analysis.py`）

| 函数 | 输入 | 返回 |
|---|---|---|
| `closure_period(frequencies, rel_tol=1e-9)` | 一维频率列表（`d=1`） | 最小正周期 `float`，不闭合返回 `None` |
| `period_lattice(frequencies_matrix, rel_tol=1e-9)` | `(N, d)` 频率矩阵 | `(d, d)` 格基或 `None` |
| `rational_rank(freqencies_matrix, rel_tol=1e-9)` | `(N, d)` 矩阵（**形参名源码里就拼错了**） | `int` 或 `None` |

判据只有一条：所有频率比互为有理数才闭合。实现上先按分母上限 10000、相对容差 `rel_tol` 把浮点 snap 成
`Fraction`，再通分求 gcd，所以 `2.0000001` 这种噪声也能识别成 `2`。

```python
import numpy as np
from cprdspy.motion_rotor import closure_period, period_lattice, rational_rank

print(closure_period([2.0, 3.0]))              # 6.283185307179586 = 2π
print(closure_period([1.0, np.pi]))            # None：频率比无理，不闭合
print(period_lattice(np.array([[1.0]])))       # [[6.28318531]]
print(rational_rank(np.array([[1.0, 2.0]])))   # 1
print(rational_rank(np.array([[1.0, np.pi]]))) # None（不在 Q 上）
```

## 与旧模块互转（`bridge.py`）

| 函数 | 方向 | 限制 |
|---|---|---|
| `to_hybrid(obj)` | `Rotor2D` / `Rotor3D` / `RotorClifford` / `MotionRotor` / `MotionComposition` → `HybridComposition` | 采样点逐点误差 ≤1e-16 |
| `to_rotor(comp)` | `HybridComposition` → `RotorComposition` / `Rotor3DComposition` | 只支持 `param_dim=1`、`dim≤3`、无 `σ/α` |
| `to_motion(comp)` | `HybridComposition` → `MotionComposition` | 只支持无 `σ/α` |

```python
import numpy as np
from cprdspy.motion_rotor import spiral, to_hybrid, to_motion, to_rotor
from cprdspy.rotor.rotor2d import Rotor2D

h = to_hybrid(Rotor2D(radius=1.0, frequency=2.0, phase=0.3))
print(type(h).__name__, len(h), np.round(h.evaluate(0.4), 3))
print(type(to_rotor(h)).__name__, len(to_rotor(h).rotors))   # RotorComposition 1
print(type(to_motion(h)).__name__)                           # MotionComposition
try:
    to_motion(spiral(1.0, 1.0, sigma=0.1))                   # σ≠0 无法退化
except ValueError as exc:
    print("ValueError:", str(exc)[:24])
```

## 数值几何辅助（`geometry.py`）

这几个函数针对**已采样的坐标数组**做数值差分，和 `HybridAtom.velocity` 的闭式解不是一条路：

`compute_velocity(x[, y, z], t=None)`、`compute_acceleration(...)`、`compute_curvature(*coords, t=None)`、
`compute_torsion(x, y, z, t=None)`（仅 3D）、`arc_length(*coords, t=None)`。
都用 `np.gradient`，`t` 默认 `linspace(0, 1, N)`——采样点不等间隔时必须自己传 `t`。

```python
import numpy as np
from cprdspy.motion_rotor import compute_curvature, arc_length

t = np.linspace(0, 2 * np.pi, 400)
x, y = np.cos(t), np.sin(t)
print(round(float(np.mean(compute_curvature(x, y, t=t))), 3))   # 0.996（单位圆；差分在端点略低）
print(round(float(arc_length(x, y, t=t)[-1]), 3))               # 6.283
```

## 常见坑

1. **维度是最常见的事故源。** `u`、`v` 必须是一维且等长（`n`）；`center` 长度必须是 `n`；
   `w` 的长度 `d` 决定 `param_dim`。`d>1` 时曲率没有标量定义，`curvature()` 返回 `nan`。
2. **`d>1` 不能传标量 `t`。** `HybridAtom(..., w=[1, 2]).evaluate(0.3)` 会抛
   `ValueError: cannot reshape array of size 1 into shape (1,2)`；必须传 `(t1, t2)` 或 `(B, 2)`。
   `d=1` 反过来：传 `(B,)` 数组按“B 个时刻”解释，不是“一个 d 维参数”。
3. **`ω` 的符号有意义，但负频率不是错误。** `rose(5)` 的第二个原子就是 `ω=-(k-1)`。
   想让同类原子能合并先调 `canonical()`：它把 `ω<0` 翻正并同时把 `v` 取反；
   `simplify()` 只合并 `(w, σ, α)` 全同的原子，`σ` 或 `α` 不同**永远不能**合并。
   `to_rotor()` 会把每个原子拆成 `+ω` 与 `-ω` 两个圆原子，所以转过去之后原子数会变多。
4. **闭合判定看的是有理数比。** `closure_period` 传一维频率列表；`(N,d)` 矩阵请用
   `period_lattice` / `rational_rank`。全零频率返回 `2π`（常量，周期任意）；
   无理组合返回 `None`，不会抛异常。`rational_rank` 的形参名拼写是 `freqencies_matrix`，按关键字传要照抄。
5. **`decompose_prony` 当前版本不可用。** 它用 `np.vander(zk, N=M, increasing=True)` 得到
   `(原子数, M)`，而 `lstsq` 需要 `(M, 原子数)`，任何输入都会
   `LinAlgError: Incompatible dimensions`（修法是对该矩阵转置）。用 `decompose_fft` 或 `decompose`。
6. **`HybridComposition` 在 `d>1` 下对单个 `(d,)` 向量会返回重复行。** 内部按 `T.shape[0]` 预分配，
   再广播单行的原子结果：`torus(...).evaluate((0.2, 0.3))` 给出 `(2, 3)` 两行相同的点。
   想要 `(3,)` 就传 `np.array([[0.2, 0.3]])` 再取 `[0]`。
7. **`to_rotor` / `to_motion` 只认无阻尼匀速原子。** 带 `σ` 或 `α` 的原子会抛
   `ValueError: … 当前有 σ 或 chirp`；`to_rotor` 还要求 `param_dim=1` 且 `dim≤3`。
8. **顶层同名函数不是本模块的。** `cprdspy.circle`（plotly 圆）与 `cprdspy.torus_knot`（摆线）
   都和这里同名，混用会得到完全不同形状；预设请从 `cprdspy.motion_rotor` 导入。

## 相关文档

- [rotor](../rotor/README.md) — 群轨道语言（`Rotor2D` / `Rotor3D` / Clifford）
- [motion](../motion/README.md) — 线性 ODE 解空间语言（`MotionRotor`）
- [CPR_cn](../CPR_cn/README.md) — 用同一套几何出 matplotlib 图
- [仓库根 README](../../README.md) — 顶层入口一览
