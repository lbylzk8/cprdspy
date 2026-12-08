# cprdspy/CPR_matplotlib/Cycloid — 摆线族、环面曲线与傅里叶分析

> 顶层入口：`cprdspy.cycloid` / `cprdspy.torus` / `cprdspy.fourier_coefficients` …（**原名导入，没有 `_mpl` 后缀**）
> 子包：`cprdspy.CPR_matplotlib.Cycloid.cycloid`
> 相关：[../README.md](../README.md)

## 这个目录提供什么

Cycloid 是 CPR 体系里"滚动/旋转生成的曲线"这一支，全部实现集中在 `cycloid.py`，
按用途分六组：

1. **平面摆线族**：`cycloid`（直/短/长摆线）、`trochoid`（中心摆线）、`cycloid_ring`
   （内外摆线统一形式）、`epicycloid`（外摆线）、`hypocycloid`（内摆线）；
2. **环面族**：`torus`（**曲面**）、`torus_helix`（环面螺旋线）、`torus_knot`（纽结曲线）、
   `torus_knot_link_count`（分支数）、`rodin_coil`（罗丹线圈预设）；
3. **球面 / 三维**：`sphere_cycloid`（球面摆线）；
4. **傅里叶外摆线**：`fourier_epicycles`、`fourier`、`fourier_r`、`fourier_copilot`、
   `fourier_3d`、`hyper_fourier`、`func`；
5. **分解 → 重建**：`fourier_coefficients` → `fourier_reconstruct`（DFT 计算外摆线的一对）；
6. **分析工具**：`curvature_torsion` / `plot_curvature`（曲率/挠率诊断与着色）。

统一约定：**绘图函数都返回坐标数组**（便于二次处理），同时把曲线画到 `ax` 上；
`ax=None` 时二维曲线画在 `plt.gca()`，三维曲线**新建一张 3D 图**；**角度一律使用弧度**。
`torus_knot_link_count` 返回整数、`func` 返回标量，这两个是纯计算函数，不画图。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import cycloid

fig, ax = plt.subplots(figsize=(7, 3.2))
cycloid(r=1, n=3, ax=ax)          # 3 个拱的直摆线，返回 (x, y)
ax.set_aspect("equal")            # 函数内部已调过，写出来更稳
ax.axis("off")
plt.show()                        # 脚本里需要；notebook 可省
# plt.savefig("cycloid.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import cycloid, torus, fourier_reconstruct` | 顶层原名（推荐；本目录**不带** `_mpl`） |
| `from cprdspy.CPR_matplotlib.Cycloid import cycloid, torus` | 子包 |
| `from cprdspy.CPR_matplotlib.Cycloid.cycloid import cycloid` | 实现模块 |
| `cprdspy.CPR_matplotlib.cycloid` | `CPR_matplotlib` 的扁平命名 |

> ⚠️ 本目录的顶层别名就是原名（`cprdspy.cycloid`、`cprdspy.epicycloid`、`cprdspy.torus_knot` …），
> 不存在 `cycloid_mpl`。和 plotly 版同名时请认准导入路径。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `cycloid` | 直/短/长摆线 | `r`、`n`（拱数）、`h`（描迹点到圆心距离） | `(x, y)` |
| `trochoid` | 中心摆线（两个圆周运动叠加） | `r1,w1,r2,w2` | `(x, y)` |
| `cycloid_ring` | 圆环摆线（内外摆线统一形式） | `R`、`r`、`T`（周期倍数） | `(x, y)` |
| `cycliod_ring` | 旧拼写，等价于 `cycloid_ring` | 同上 | `(x, y)` |
| `epicycloid` | 圆外摆线（含短/长） | `R`、`r`、`h`、`turns` | `(x, y)` |
| `hypocycloid` | 圆内摆线（含短/长） | `R`、`r`、`h`、`turns` | `(x, y)` |
| `torus` | 环面**曲面** | `R`（环心半径）、`r`（管半径）、`u_points/v_points` | `(X, Y, Z)` 网格 |
| `torus_helix` | 环面螺旋线（可轴向漂移） | `R,r,omega,phi,turns,handedness,axial` | `(x, y, z)` |
| `torus_knot` | `(p,q)` 环面纽结 | `p,q,R,r` | `(x, y, z)` |
| `torus_knot_link_count` | 纽结分支数 `gcd(p,q)` | `p,q` | `int` |
| `rodin_coil` | 罗丹线圈预设 | `points`、颜色等 | `(x, y, z)` |
| `sphere_cycloid` | 球面摆线（圆圈上的球面运动） | `R,r,n,latitude,base_color` | `(X, Y, Z)`，形状 `(len(latitude), points)` |
| `func` | 按公式求第 `i` 项频率系数 | `i`、`r`、`formula` | 数值 |
| `fourier_epicycles` | 按半径/频率数组画外摆线 | `R`、`A`、`phi`、`T` | `(x, y)` |
| `fourier` | 用公式生成频率的二维外摆线 | `R`、`P`（单位 π）、`formula` | `(x, y)` |
| `fourier_r` | 按相邻半径比递推频率 | `R`、`T` | `(x, y)` |
| `fourier_copilot` | 旧名，等价 `fourier_epicycles` | `R, A, phi` | `(x, y)` |
| `fourier_3d` | 三维球坐标傅里叶曲线 | `R, A, delta, B, gamma` | `(x, y, z)` |
| `hyper_fourier` | 公式驱动的三维球面傅里叶 | `R, formula, formula_phi` | `(x, y, z)` |
| `fourier_coefficients` | 闭合曲线的复 DFT 系数 `c_k` | `x, y`（或复数 `x`） | `ndarray`，长度 `N` |
| `fourier_reconstruct` | 用最强分量重建曲线 | `x, y, harmonics, points` | `(xr, yr, coeffs)` |
| `curvature_torsion` | 曲率 `κ` 与挠率 `τ` | `x, y, z=None, t=None` | `(kappa, tau)` |
| `plot_curvature` | 按 `κ` 给曲线着色 | `x, y, z, ax, cmap, size, colorbar` | `(ax, kappa, tau)` |

## 第 1 组：平面摆线族

先分清这五条"滚动圆"曲线：

| 函数 | 中文名 | 参数方程 | 何时闭合 |
|---|---|---|---|
| `cycloid` | 直摆线/短/长摆线 | `x=r·t−h·sin t`, `y=r−h·cos t` | 本身是**开放拱形**，`n` 决定拱数 |
| `trochoid` | 中心摆线（次摆线） | `x=r1·cos(w1 t)+r2·cos(w2 t)`, `y=r1·sin(w1 t)+r2·sin(w2 t)` | `w1,w2` 都是整数（或自己放大 `t` 上界到公共周期） |
| `cycloid_ring` | 圆环摆线 | `x=R·cos t+r·cos(R/r·t)`, `y=R·sin t+r·sin(R/r·t)` | `R/r` 为整数（`T=1` 时） |
| `epicycloid` | 圆外摆线 | `x=(R+r)cos t−h·cos((R+r)/r·t)`, `y=(R+r)sin t−h·sin((R+r)/r·t)` | `R+r` 为整数（`turns=1` 时） |
| `hypocycloid` | 圆内摆线 | `x=(R−r)cos t+h·cos((R−r)/r·t)`, `y=(R−r)sin t−h·sin((R−r)/r·t)` | `R−r` 为整数；`R=2r` 退化为直线 |

所有函数的角度参数都是**弧度**，`points` 必须是整数（且 ≥2），否则抛 `ValueError`。

### `cycloid(r=1.0, n=1.0, h=None, points=1000, color="b", linewidth=1.0, alpha=1.0, label=None, ax=None)`

直摆线的通用形式：`t ∈ [0, 2πn]`。`h` 是"描迹点到滚动圆圆心的距离"：
`h=None` 取 `h=r`（标准摆线），`h<r` 是**短摆线**（描迹点在圆内），`h>r` 是**长摆线**（点在圆外，会出现自交）。

```python
import matplotlib.pyplot as plt
from cprdspy import cycloid

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
cycloid(r=1, n=2, ax=axes[0])                 # 标准：h=r
cycloid(r=1, n=2, h=0.5, ax=axes[1], color="#ff7f0e")   # 短摆线
cycloid(r=1, n=2, h=1.5, ax=axes[2], color="#2ca02c")   # 长摆线
for ax, title in zip(axes, ("标准 h=r", "短摆线 h=0.5", "长摆线 h=1.5")):
    ax.set_title(title)
    ax.axis("off")
plt.show()
```

* 坑：`n` 是**拱数**不是采样点数（采样数是 `points`）；标准摆线一个拱的高度是 `2r`。
* 坑：函数返回 `(x, y)` 数组，但返回值**不含**坐标轴；想叠图就传同一个 `ax`。
* 坑：`h` 与 `r` 相互独立，`h` 取负数等于把描迹点翻到另一侧。

### `trochoid(r1=2.0, w1=3.0, r2=1.0, w2=5.0, points=2000, color="purple", linewidth=1.0, alpha=1.0, label=None, ax=None)`

两个圆周运动叠加（所以也叫**次摆线** / trochoid）：`t` 固定取 `[0, 2π]`。`w1=w2` 时退化为一个圆；`w1/w2` 为有理数时是闭合的
"玫瑰/外摆线"类图形；`w1`、`w2` 差距越大，花纹越密。

```python
import matplotlib.pyplot as plt
from cprdspy import trochoid

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
trochoid(r1=2, w1=3, r2=1, w2=5, ax=axes[0])     # 3:5，闭合
trochoid(r1=2, w1=7, r2=1, w2=3, ax=axes[1])     # 7:3，另一种花纹
for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

* 坑：`t` 的上界写死为 `2π`，所以只有 `w1,w2` 都是整数时一个周期内才闭合；
  想要别的公倍数请自己用 `fourier_epicycles` 或直接改公式。
* 坑：`w1` 或 `w2` 为 0 会抛 `ValueError`。

### `cycloid_ring(R=12.0, r=5.0, T=1.0, points=1000, color="b", linewidth=1.0, alpha=1.0, label=None, ax=None)`

内外摆线统一后的形式 `x=R·cos t+r·cos(R/r·t)`、`y=R·sin t+r·sin(R/r·t)`，其中 `n=R/r`。
这是本目录最"出片"的曲线之一：`R/r` 是整数时闭合，否则会留下一个缺口。
`cycliod_ring` 是旧拼写，参数和返回值完全相同。

```python
import matplotlib.pyplot as plt
from cprdspy import cycloid_ring, cycliod_ring

fig, axes = plt.subplots(1, 2, figsize=(11, 5.5))
cycloid_ring(R=12, r=4, ax=axes[0], color="#9467bd")   # 12/4=3，闭合
cycloid_ring(R=12, r=5, ax=axes[1], color="#d62728")   # 12/5=2.4，不闭合
axes[0].set_title("R=12, r=4（闭合）")
axes[1].set_title("R=12, r=5（不闭合）")
for ax in axes:
    ax.axis("off")
plt.show()

# 旧拼写：与 cycloid_ring 完全等价
x1, y1 = cycliod_ring(R=8, r=2)
x2, y2 = cycloid_ring(R=8, r=2)
print((x1 == x2).all(), (y1 == y2).all())    # True True
```

* 坑：闭合条件是 `T·R/r` 为整数，`T` 不只是"画几圈"，它同时改变相位。
* 坑：`R`、`r` 为 0 抛 `ValueError`。

### `epicycloid(R=4.0, r=1.0, h=None, turns=1.0, points=2000, color="b", linewidth=1.0, alpha=1.0, label=None, ax=None)`

滚动圆在**外**侧滚动：`h=None` 取 `h=r` 得标准外摆线，`h<r` 短外摆线，`h>r` 长外摆线。
`t ∈ [0, 2π·r·turns]`，所以 `turns` 是"多画几倍"。

```python
import matplotlib.pyplot as plt
from cprdspy import epicycloid

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
epicycloid(R=4, r=1, ax=axes[0])                    # 标准（4+1=5，闭合）
epicycloid(R=4, r=1, h=0.5, ax=axes[1], color="#ff7f0e")   # 短外摆线
epicycloid(R=4, r=1, h=1.6, ax=axes[2], color="#2ca02c")   # 长外摆线
for ax, title in zip(axes, ("标准", "短 h=0.5", "长 h=1.6")):
    ax.set_title(title)
    ax.axis("off")
plt.show()
```

* 坑：闭合要求 `R+r` 为整数（`turns=1`）；`epicycloid(R=4.5, r=1)` 会差一点合不上。
* 坑：`turns` 是浮点数也没问题，但非整数时曲线会在半路停下。

### `hypocycloid(R=5.0, r=2.0, h=None, turns=1.0, points=2000, color="b", linewidth=1.0, alpha=1.0, label=None, ax=None)`

滚动圆在**内**侧滚动：`h=None` 取 `h=r`，`h<r` 短内摆线，`h>r` 长内摆线。
特别地 **`R=2r` 时退化成一条直线**（Tusi 对偶），这是判断自己有没有传错参数的快捷检查。

```python
import matplotlib.pyplot as plt
from cprdspy import hypocycloid

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
hypocycloid(R=5, r=2, ax=axes[0])                     # R−r=3，共 5 个尖（R/gcd(R,r)）
hypocycloid(R=4, r=2, ax=axes[1], color="#d62728")    # R=2r → 直线
hypocycloid(R=5, r=2, h=1.2, ax=axes[2], color="#2ca02c")  # 长内摆线
for ax, title in zip(axes, ("R=5, r=2", "R=2r → 直线", "长内摆线 h=1.2")):
    ax.set_title(title)
    ax.axis("off")
plt.show()
```

* 坑：`R=2r` 时 `y` 恒为 0，图上就是一条横线，不是画错了。
* 坑：`hypocycloid` 闭合要求 `R−r` 为整数。

## 第 2 组：环面（`torus` 是曲面，其它都是曲线）

> 这一组最容易混：`torus()` 画的是**参数曲面**（`plot_surface`，返回二维网格 `X,Y,Z`）；
> `torus_helix` / `torus_knot` / `rodin_coil` 画的是**曲线**（`ax.plot`，返回一维数组）。
> 它们都需要 3D 坐标轴；不传 `ax` 时**每次调用都会新建一张图**。

### `torus(R=2.0, r=1.0, u_points=80, v_points=40, ax=None, cmap="viridis", color=None, alpha=0.85)`

参数方程 `x=(R+r·cos v)cos u`、`y=(R+r·cos v)sin u`、`z=r·sin v`。
`R` 是环心半径，`r` 是管半径；`r>R` 会得到自交的"纺锤环面"。返回网格 `(X, Y, Z)`，形状 `(v_points, u_points)`。

```python
import matplotlib.pyplot as plt
from cprdspy import torus

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection="3d")
X, Y, Z = torus(R=2, r=1, ax=ax, cmap="viridis", alpha=0.9)
ax.set_box_aspect((1, 1, 1))       # 3D 下保证 xyz 等比例
ax.set_title("环面曲面 R=2, r=1")
plt.show()
```

* 坑：不传 `ax` 时 `torus()` 会自己 `plt.figure()`，循环里调用会开一堆窗口。
* 坑：`color` 与 `cmap` 二选一：给了 `color` 就不再用 `cmap`。
* 坑：`u_points`、`v_points` 必须是 ≥2 的整数；`R`、`r` 必须为正。

### `torus_helix(R=2.0, r=1.0, omega=12.0, phi=1.0, turns=1.0, handedness="right", axial=0.0, points=2000, color="darkorange", linewidth=0.8, alpha=1.0, label=None, ax=None)`

环面螺旋线：`omega` 是绕**管**的角频率，`phi` 是绕**大圆**的角频率，`t ∈ [0, 2π·turns]`。
`handedness="right"` 取 `ρ=R+r·cos(ωt)`，`"left"` 取 `−`；`axial≠0` 时 `z` 多一项 `a·t`，
曲线会离开环面沿轴漂移（"环形螺旋线"的一般形式）。

```python
import matplotlib.pyplot as plt
from cprdspy import torus_helix

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection="3d")
torus_helix(R=2, r=1, omega=12, phi=1, ax=ax)                       # 贴在环面上
torus_helix(R=2, r=1, omega=12, phi=1, axial=0.5, color="b",
            ax=ax, linewidth=0.5, alpha=0.6)                          # 轴向漂移
ax.set_box_aspect((1, 1, 1))
ax.set_title("torus_helix：贴面 vs 轴向漂移")
plt.show()
```

* 坑：`omega=0` 或 `phi=0` 抛 `ValueError`；`handedness` 只接受 `"right"` / `"left"`。
* 坑：`turns` 必须为正。`turns` 增大时采样点密度会下降，必要时同步加大 `points`。

### `torus_knot(p=2, q=3, R=2.0, r=1.0, points=2000, ...)` 与 `torus_knot_link_count(p, q)`

`(p,q)` 环面纽结就是 `torus_helix(R, r, omega=q, phi=p)` 的预设（`turns=1`，右旋）：
`x=(R+r·cos qt)cos pt`、`y=(R+r·cos qt)sin pt`、`z=r·sin qt`。
`torus_knot_link_count(p,q)` 返回 `gcd(p,q)`：为 1 是**单纽结**，大于 1 表示这是由同样多条分支组成的**链环**。
注意 `torus_knot` 只画出其中**一条**分支——`t → t+2π/gcd(p,q)` 会回到同一点，所以把 `turns` 调大
也只是重复同一条，不会把其它分支补出来。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import torus_knot, torus_helix, torus_knot_link_count

print(torus_knot_link_count(2, 3), torus_knot_link_count(4, 6), torus_knot_link_count(0, 5))  # 1 2 5

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection="3d")
torus_knot(p=3, q=4, ax=ax, color="#2ca02c")
ax.set_box_aspect((1, 1, 1))
ax.set_title("(3,4) 环面纽结")
plt.show()

# gcd>1 时只画一条分支；把 turns 调大只是重复同一条曲线（点集完全相同）
g = torus_knot_link_count(4, 6)                 # 2
knot = torus_knot(p=4, q=6, points=4000)
many = torus_helix(R=2, r=1, omega=6, phi=4, turns=g, points=4000)
P1 = np.unique(np.round(np.c_[knot[0], knot[1], knot[2]], 8), axis=0)
P2 = np.unique(np.round(np.c_[many[0], many[1], many[2]], 8), axis=0)
print(g, np.array_equal(P1, P2))                # 2 True
```

* 坑：`p`、`q` 必须是整数且非 0，否则 `ValueError`。
* 坑：`torus_knot` 内部固定 `turns=1.0`，`gcd(p,q)>1` 时看到的只是**一条**分支；
  要画全链环得自己在参数方程里给 `(θ, φ)` 加相位偏移（源码没有暴露这个参数），
  单纯加大 `turns` 只会重复同一条（上面的 `P1 == P2` 就是证据）。

### `rodin_coil(points=2000, color="darkorange", linewidth=0.8, alpha=1.0, label=None, ax=None)`

罗丹线圈预设：等价于 `torus_helix(R=2, r=1, omega=12, phi=13)`，返回 `(x, y, z)`。

```python
import matplotlib.pyplot as plt
from cprdspy import rodin_coil

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection="3d")
rodin_coil(ax=ax)
ax.set_box_aspect((1, 1, 1))
ax.set_title("罗丹线圈（ω=12, φ=13）")
plt.show()
```

* 坑：`rodin_coil` 没有 `R/r/turns` 参数，想改尺寸请直接用 `torus_helix`。

## 第 3 组：球面运动

### `sphere_cycloid(R=3.0, r=1.0, n=5.0, latitude=0.0, points=1000, color="#0f0", linewidth=1.0, alpha=1.0, label=None, ax=None, base_color=None)`

动点圆心沿半径 `R` 的圆周运动，同时在小球面上沿纬线转圈：
`x=R·cos t+r·cos(n t)·cos φ`、`y=R·sin t+r·sin(n t)·cos φ`、`z=r·sin φ`。
`latitude`（弧度）可以是标量或序列，一次画多条纬线；返回 `(X, Y, Z)`，形状 `(len(latitude), points)`。
`base_color` 不为 `None` 时额外把半径 `R` 的基准圆画在 `z=0` 平面。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import sphere_cycloid

fig = plt.figure(figsize=(6, 6))
ax = fig.add_subplot(projection="3d")
X, Y, Z = sphere_cycloid(R=3, r=0.8, n=5, latitude=[0.0, np.pi / 6, np.pi / 3],
                         base_color="gray", ax=ax)
print(X.shape, X.shape == (3, 1000))     # (3, 1000) True
ax.set_box_aspect((1, 1, 1))
ax.set_title("球面摆线（三条纬线）")
plt.show()
```

* 坑：`latitude` 是**弧度**，不是度；传 `[0, 30, 60]` 会跑到球外。
* 坑：返回值是二维数组（纬度 × 采样），和 `torus_helix` 的一维数组不同。
* 坑：曲线颜色只有一个 `color`，多条纬线共用；`label` 会自动加 `φ=...` 后缀。

## 第 4 组：傅里叶外摆线（公式驱动）

### `fourier_epicycles(R, A, phi=None, T=1.0, color="#0f0", points=1000, ...)`

最底层的一个：`x=Σ R_i·cos(A_i θ+φ_i)`、`y=Σ R_i·sin(A_i θ+φ_i)`，`θ ∈ [0, 2πT]`。
`R`、`A`、`phi` 必须等长；想画"一串圆滚动"的经典外摆线就调它。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import fourier_epicycles

fig, ax = plt.subplots(figsize=(6, 6))
R = [3.0, 2.0, 1.0, 0.5]
A = [1.0, 5.0, 13.0, 21.0]
phi = [0.0, np.pi / 3, np.pi / 2, 0.0]
fourier_epicycles(R, A, phi=phi, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

* 坑：`R`、`A`、`phi` 长度不一致抛 `ValueError`；`phi` 是**弧度**。
* 坑：曲线闭合要求所有 `A_i` 与 `T` 的乘积落在整数上（`A` 取整数时 `T=1` 即可）。

### `fourier(R, P=None, T=1.0, formula="i + 1", ...)`、`fourier_r(R, T=1.0, ...)`、`fourier_copilot(R, A, phi, ...)`

* `fourier`：频率由公式给出，`a_i = func(i, R, formula)`，`φ_i = P[i]·π`（**单位是 π**）。
* `fourier_r`：按相邻半径比递推频率，`a_0=1`、`a_i=R[i-1]/R[i]`，**不会**在首项回绕。
* `fourier_copilot`：`fourier_epicycles` 的旧名，参数位置固定为 `(R, A, phi)`。

```python
import matplotlib.pyplot as plt
from cprdspy import fourier, fourier_r, fourier_copilot

fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
fourier([3, 2, 1, 0.5], P=[0, 0.2, 0, 0.1], formula="i + 1", ax=axes[0])
fourier_r([3, 2, 1, 0.5], ax=axes[1])
fourier_copilot([3, 2, 1], [1, 5, 13], [0, 0, 0], ax=axes[2])
for ax, title in zip(axes, ("fourier(formula='i + 1')", "fourier_r", "fourier_copilot")):
    ax.set_title(title, fontsize=9)
    ax.axis("off")
plt.show()
```

* 坑：`fourier` 的 `P` 单位是 `π`（内部乘 `np.pi`），而 `fourier_epicycles` 的 `phi` 是弧度，两者别混。
* 坑：`formula="r[i-1]/r[i]"` 在 `fourier` 里 `i=0` 会取到 `r[-1]`（首项回绕）；`fourier_r` 专门避免了这个。
* 坑：`formula` 只做"数学表达式"求值（`eval`，环境里只有 `i`、`r` 和那批数学函数），
  不能调用任意 Python 函数，也不认识未列出的变量。

### `fourier_3d(R, A, delta, T=1.0, B=None, gamma=None, ...)` 与 `hyper_fourier(R, T=1.0, formula="r", formula_phi=None, ...)`

两者都画三维球面傅里叶曲线，但坐标约定不同：

```text
fourier_3d:      x=Σ r_i·cosθ_i·cosφ_i, y=Σ r_i·cosθ_i·sinφ_i, z=Σ r_i·sinθ_i
                 θ_i = A_i·t+δ_i, φ_i = B_i·t+γ_i（B 省略时取 A，γ 省略时取 0）

hyper_fourier:   x=Σ R_i·cosθ_i·cosφ_i, y=Σ R_i·sinθ_i·cosφ_i, z=Σ R_i·sinφ_i
                 θ_i = a_i·t, φ_i = b_i·t，a_i/b_i 由公式逐项生成
```

`hyper_fourier` 的 `formula`/`formula_phi` 里 `r` 是**该项的标量** `R[i]`（不是整个数组），
这一点和 `fourier` 不同。

```python
import matplotlib.pyplot as plt
from cprdspy import fourier_3d, hyper_fourier

fig = plt.figure(figsize=(10, 5))
ax1 = fig.add_subplot(1, 2, 1, projection="3d")
ax2 = fig.add_subplot(1, 2, 2, projection="3d")
fourier_3d([3.0, 2.0, 1.0], [1.0, 5.0, 13.0], [0.0, 0.0, 0.0], ax=ax1)
hyper_fourier([3.0, 2.0, 1.0], formula="i + 1", formula_phi="i + 2", ax=ax2)
for ax, title in ((ax1, "fourier_3d"), (ax2, "hyper_fourier")):
    ax.set_box_aspect((1, 1, 1))
    ax.set_title(title)
plt.show()
```

* 坑：`fourier_3d` 的 `delta` 是必填位置参数；`R/A/delta/B/gamma` 长度必须全部相同。
* 坑：`hyper_fourier` 的 `formula` 若写 `"r[i-1]/r[i]"` 会报错——这里 `r` 是标量，不能下标。

### `func(i, r, formula="r")`

把公式字符串求值成第 `i` 项的系数；求值环境只有 `i`、`r` 和常见数学函数（无 `__builtins__`）。
`fourier` 用它生成频率，`hyper_fourier` 用它生成经纬频率。

```python
import numpy as np
from cprdspy import func

print(func(3, 5, "i + r"))                                  # 8
print(func(2, np.array([1.0, 2.0, 4.0, 8.0]), "r[i-1]/r[i]"))  # 0.5
print(func(4, 2, "i * r"))                                  # 8
```

* 坑：`r` 可以是数组（`fourier` 传整个振幅数组）也可以是标量（`hyper_fourier` 传 `R[i]`），
  写公式前先确认自己在哪个上下文。
* 坑：不认识的变量会 `NameError`，不是返回默认值。

## 第 5 组：分解 → 重建（`fourier_coefficients` 与 `fourier_reconstruct`）

这对函数是"计算外摆线"的核心：先对闭合曲线做 DFT 拿到复系数 `c_k`，再只保留振幅最大的
若干对共轭分量重建曲线。`c_k = FFT(z)/N`，`z=x+iy`；频率 `k` 对应角速度 `k`。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import epicycloid, fourier_coefficients, fourier_reconstruct

fig, axes = plt.subplots(1, 2, figsize=(10, 5))

# 1) 取一条闭合曲线作为“原图”：epicycloid 的采样点在 t 上均匀
x, y = epicycloid(R=4, r=1, points=720, ax=axes[0])

# 2) 分解：丢掉重复的终点，保证一个周期内均匀采样
coeffs = fourier_coefficients(x[:-1], y[:-1])
print(coeffs.shape)                                   # (719,)
print(np.round(np.abs(coeffs[1]), 3), np.round(np.abs(coeffs[5]), 3))   # 5.0 1.0

# 3) 重建：只保留最强的 4 对分量
xr, yr, coeffs_full = fourier_reconstruct(x[:-1], y[:-1], harmonics=4,
                                          points=720, ax=axes[1])
axes[0].set_title("原曲线（epicycloid）")
axes[1].set_title("DFT 重建（harmonics=4）")
for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

* 坑：输入必须是**闭合曲线在一个周期上的均匀采样**；`cycloid` 这种开放拱形直接喂进去，
  重建会强行首尾相连，得到一个"假闭合"图形。
* 坑：采样点至少 4 个，否则 `ValueError`；`x` 也可以直接是复数数组 `x+iy`，此时省略 `y`。
* 坑：`harmonics` 是**共轭对数**（不含 DC），不是"保留多少个点"；数值过大时会保留全部频率。
* 坑：返回的第三个值 `coeffs` 是完整的 `N` 个复系数（不是裁剪后的），画频谱时直接 `np.abs(coeffs)`。
* 坑：重建曲线使用 `np.linspace(0, 2π, points)`，首尾重合，所以 `xr[0] == xr[-1]`。

## 第 6 组：曲率 / 挠率（几何诊断）

### `curvature_torsion(x, y, z=None, t=None)`

按 `κ=|v×a|/|v|³`、`τ=(v×a)·ȧ/|v×a|²` 计算曲率与挠率，纯 NumPy。
`z` 省略时按平面曲线处理（`τ≡0`）；导数退化处返回 `nan`。

### `plot_curvature(x, y, z=None, t=None, ax=None, cmap="plasma", size=6, colorbar=True)`

按 `κ` 给曲线着色（散点），返回 `(ax, kappa, tau)`；`colorbar=True` 会额外加一条色条。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import curvature_torsion, plot_curvature

t = np.linspace(0, 2 * np.pi, 4000)

# 圆：κ 恒等于 1/R，τ 恒为 0
R = 2.0
kappa, tau = curvature_torsion(R * np.cos(t), R * np.sin(t))
print(round(float(np.nanmedian(kappa)), 4), 1 / R)              # 0.5 0.5
print(float(np.nanmax(np.abs(tau))))                           # 0.0

# 螺旋线：κ = r/(r²+c²)，τ = c/(r²+c²)
r, c = 1.0, 0.5
k_helix, t_helix = curvature_torsion(r * np.cos(t), r * np.sin(t), c * t)
print(round(float(np.nanmedian(k_helix)), 4), round(r / (r * r + c * c), 4))      # 0.8 0.8
print(round(float(np.nanmedian(t_helix)), 4), round(c / (r * r + c * c), 4))      # 0.4 0.4

# 画出来：左图普通曲线，右图把螺旋线按 κ 着色（3D 轴）
fig = plt.figure(figsize=(11, 4.5))
ax1 = fig.add_subplot(1, 2, 1)
ax1.plot(R * np.cos(t), R * np.sin(t))
ax1.set_title("圆 R=2（κ=0.5 处处相同）")
ax1.set_aspect("equal")

ax2 = fig.add_subplot(1, 2, 2, projection="3d")
ax2, k2, tau2 = plot_curvature(r * np.cos(t), r * np.sin(t), c * t, ax=ax2)
ax2.set_box_aspect((1, 1, 1))
plt.show()
```

* 坑（重要）：**不要传 `t=`**。当前 NumPy 2.x 里 `np.gradient` 不再接受 `x=` 关键字，
  `curvature_torsion(..., t=t)` 会直接 `TypeError`。等间隔采样时省略 `t` 即可（上面的例子就是）；
  非均匀采样请先用 `np.interp` 重采样到等间隔。
* 坑：`plot_curvature` 传了 `z` 时一定配 **3D 轴**（`fig.add_subplot(projection="3d")`）或干脆不传 `ax`；
  给二维轴会 `TypeError: Axes.scatter() got multiple values for argument 's'`。
* 坑：返回值是三元组 `(ax, kappa, tau)`，不是只有 `ax`。
* 坑：直线/尖点处 `|v×a|=0`，`τ` 为 `nan`，`κ` 为 0 或 `nan`，取统计量时用 `nanmedian`。

## 组合示例：一张图里放 6 条曲线

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import cycloid, epicycloid, hypocycloid, cycloid_ring, trochoid, fourier_epicycles

fig, axes = plt.subplots(2, 3, figsize=(13, 8))
cycloid(r=1, n=3, ax=axes[0, 0])
epicycloid(R=4, r=1, ax=axes[0, 1])
hypocycloid(R=5, r=2, ax=axes[0, 2])
cycloid_ring(R=12, r=4, ax=axes[1, 0])
trochoid(r1=2, w1=3, r2=1, w2=5, ax=axes[1, 1])
fourier_epicycles([3, 2, 1], [1, 5, 13], phi=[0, np.pi / 3, 0], ax=axes[1, 2])

titles = ("cycloid", "epicycloid", "hypocycloid", "cycloid_ring", "trochoid", "fourier_epicycles")
for ax, title in zip(axes.ravel(), titles):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

## 显示与保存（matplotlib 收尾）

二维函数已经把 `aspect` 设成 equal；三维函数**不会**，请自己 `set_box_aspect`。
统一收尾：

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import torus, torus_helix

fig = plt.figure(figsize=(7, 7))
ax = fig.add_subplot(projection="3d")
torus(R=2, r=1, ax=ax, alpha=0.35, cmap="viridis")
torus_helix(R=2, r=1, omega=6, phi=1, ax=ax, color="darkorange", linewidth=1.0)
ax.set_box_aspect((1, 1, 1))         # 3D 等比例，否则环面会被压扁
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z")
plt.show()                           # 脚本运行；notebook 可省
plt.savefig("torus.png", dpi=200, bbox_inches="tight")   # 也可以只保存不显示
```

二维图同理：`ax.set_aspect("equal")` → `ax.axis("off")`（可选）→ `plt.show()` → `plt.savefig(...)`。

## 常见坑

1. **`torus` 是曲面、`torus_knot` 是曲线**：前者返回 `(X,Y,Z)` 网格（二维），后者返回一维 `(x,y,z)`；
   `torus_helix` 才是纽结/线圈的通用实现。
2. **3D 函数不传 `ax` 会新建一张图**：`torus()`、`torus_helix()`、`torus_knot()`、`rodin_coil()`、
   `fourier_3d()`、`hyper_fourier()`、`sphere_cycloid()` 都是这样。想拼图必须传同一个 3D `ax`。
3. **二维函数画在"当前轴"上**：`cycloid` 等不传 `ax` 时用 `plt.gca()`；如果上一步刚画了 3D 图，
   `gca()` 是三维轴，曲线会被画进 3D 场景里。每次 `plt.subplots()` 后显式传 `ax` 最稳。
4. **角度全是弧度**：本目录没有 `use_degree`。`latitude`、`fourier_epicycles` 的 `phi`、
   `fourier_3d` 的 `delta/gamma` 都是弧度；`fourier` 的 `P` 以 π 为单位（内部乘 `np.pi`）；
   `torus_helix` 的 `omega/phi` 是频率，不是角度。
5. **闭合条件**：`cycloid_ring` 要 `R/r` 整数、`epicycloid` 要 `R+r` 整数、`hypocycloid` 要 `R−r` 整数、
   `trochoid` 要 `w1,w2` 整数，否则曲线差一截合不上。
6. **`torus_knot` 只画一条分支**：`gcd(p,q)>1` 时加大 `turns` 只会重复同一条分支；
   其余分支需要自己给 `(θ, φ)` 加相位偏移（源码未暴露该参数）。
7. **`curvature_torsion` 的 `t=` 在当前 NumPy 下会报错**（见第 6 组）；等间隔采样即可。
8. **`plot_curvature` 的三维分支要 3D 轴**，否则 `scatter` 参数冲突报 `TypeError`。
9. **`points` 必须是整数且 ≥2**，`bool` 也会被拒绝；`curvature_torsion` 至少 2 个点，
   `fourier_coefficients` 至少 4 个点。
10. **`func` 的 `r` 在 `fourier` 里是数组、在 `hyper_fourier` 里是标量**，公式不能混用下标。
11. **`omega` / `phi` 是角频率，不是角度**：`torus_helix` 里它们决定绕管/绕大圆的速度，
    增大它们只会让曲线更密；真正按弧度传入的是 `latitude`、`fourier` 的 `delta/gamma/phi`。

## 相关文档

* 底层弧线/椭圆弧：[../Arcs/README.md](../Arcs/README.md)
* 花朵造型：[../Flowers/README.md](../Flowers/README.md)
* 数学推导：`docs/CPR_Math/cpr_math1.md`
* 本目录上一级：[../README.md](../README.md)
