# cprdspy/CPR_matplotlib/Spirals — 对数螺线与马蹄莲

> 顶层入口：`cprdspy.logSpiral_mpl` / `cprdspy.nSpiral_mpl` / `cprdspy.nSpirals_mpl` / `cprdspy.calla_petal_mpl` / `cprdspy.calla_mpl`
> 子包：`cprdspy.CPR_matplotlib.Spirals.logSpiral`
> 相关：[../README.md](../README.md)

## 这个目录提供什么

Spirals 是 CPR 体系里"螺旋"这一支：把 `r(θ)=cos(π/n)^(−nθ/π)` 这条广义对数螺线用
matplotlib 折线画出来，并在它上面叠出多臂、多头和马蹄莲花瓣。全部实现集中在
`spiral.py`，只有 5 个公开函数：

* `logSpiral` 一条螺线（可向内、向外或双向）；
* `nSpiral` / `nSpirals` 把螺线绕原点排成 `N` 头（内部的 `logSpiral` 一正一镜像，成对出现）；
* `calla_petal` 用一对左右镜像的螺线围出一片马蹄莲花瓣；
* `calla` 把 `N` 片花瓣合成一朵马蹄莲。

它们都是**纯 matplotlib**：没有 `ax=` 参数，直接画在当前坐标轴（`plt.gca()`）上，
**返回 `None`**，也**不会自动 `show()`**。要和其它图形拼图，先 `plt.sca(ax)` 再调用。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import logSpiral_mpl

fig, ax = plt.subplots(figsize=(5, 5))
plt.sca(ax)                       # 本目录函数没有 ax 参数，靠“当前坐标轴”决定画在哪
logSpiral_mpl(n=4, cyc=0.5, color="#1f77b4")

ax.set_aspect("equal")            # 函数内部也会调 plt.axis("equal")
ax.axis("off")
plt.show()                        # 脚本里需要；notebook 可省
# plt.savefig("spiral.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import logSpiral_mpl, calla_mpl` | 顶层 `_mpl` 别名（推荐） |
| `from cprdspy.CPR_matplotlib.Spirals import logSpiral, calla` | 子包，原名 |
| `from cprdspy.CPR_matplotlib.Spirals.spiral import logSpiral` | 直接导入实现模块 |
| `cprdspy.CPR_matplotlib.logSpiral` | `CPR_matplotlib` 的扁平命名（不带后缀） |

> ⚠️ **不要**用 `cprdspy.logSpiral` 当作本目录的函数：顶层不带后缀的 `logSpiral`、
> `logSpiral_in`、`logSpiral_out`、`n_spiral*` 来自 **`CPR_plotly.Spirals`**（画 plotly 的旧版，
> 参数表不同）。matplotlib 版一律带 `_mpl`。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `logSpiral` | 一条广义对数螺线 | `n`、`a`、`b`、`cyc`、`direction`、`theta`、`rotation` | `None` |
| `nSpiral` | `N` 头（`2N` 条螺线，默认重合一半） | `n`、`a`、`N`、`cyc`、`theta`、`rotation` | `None` |
| `nSpirals` | `N` 头，左右镜像成对 | `n`、`N`、`cyc`、`theta`、`rotation` | `None` |
| `calla_petal` | 一片马蹄莲花瓣（一对镜像螺线） | `n`、`a`、`cyc`、`theta`、`color` | `None` |
| `calla` | 完整马蹄莲（`N` 片花瓣） | `n`、`a`、`cyc`、`N`、`colors` | `None` |

## 数学模型：先看懂 `logSpiral`

```text
r(θ) = cos(π/n) ** (-n·θ/π)
x(θ) = a·r(θ)·cos(θ + theta + rotation)
y(θ) = b·r(θ)·sin(θ + theta + rotation)

direction="both" → θ ∈ [−2π·cyc, +2π·cyc]
direction="out"  → θ ∈ [0, +2π·cyc]
direction="in"   → θ ∈ [0, −2π·cyc]
```

* 只要 `n > 2`，底数 `cos(π/n) ∈ (0,1)`：`θ` 变大时 `r` 变大（向外张），`θ` 变小时 `r` 变小（向内收）。
  每转一整圈（`θ` 增加 `2π`）半径乘上 `cos(π/n)^(−2n)`——`n=4` 时是 `0.7071^−8 ≈ 16` 倍，
  所以这种螺线转一圈就放大很多，`cyc` 一般取 0.5～1.5 就够看。
* `cyc` 是圈数：`cyc=0.5` 表示半圈；`direction="both"` 时总张角是 `4π·cyc`（正负各半圈）。
* `a`、`b` 只做 x/y 方向的缩放：`b≠1` 会把螺线压成椭圆螺线；`a` 取负值等于整体左右镜像。
* `theta` 与 `rotation` 都是角度偏移，在 `logSpiral` 里**完全等价**（相加后使用）；
  它们的区别只体现在 `nSpiral` / `nSpirals` 里——那两处会同时把相位取反，用来生成镜像曲线。
* `n` 不只决定"花瓣数"：`n` 越大，`cos(π/n)` 越接近 1，半径增长越慢，螺线越"圆"、圈纹越密。
* **`n` 必须大于 2**。`n=2` 时 `cos(π/2)≈6e-17`，`r` 会被算到 `1e32` 量级，图上什么都看不见
  （不会抛异常，只是坐标轴被撑爆）。

## 逐个函数

### `logSpiral(n=4, a=1, b=1, cyc=0.5, color="b", theta=0, rotation=0, direction="both", alpha=1, linewidth=1.0, use_degree=True)`

画一条螺线；`theta`、`rotation` 在 `use_degree=True`（默认）时按**度**解释。

```python
import matplotlib.pyplot as plt
from cprdspy import logSpiral_mpl

fig, axes = plt.subplots(1, 3, figsize=(11, 4))
for ax, direction in zip(axes, ("both", "out", "in")):
    plt.sca(ax)
    logSpiral_mpl(n=4, cyc=0.5, direction=direction, color="#264653")
    ax.set_title(f"direction={direction!r}")
    ax.axis("off")
fig.suptitle("logSpiral：同一组参数，三种方向")
plt.show()
```

* 坑 1：没有 `ax=`、没有 `points=` 参数——采样固定 1000 点，想换坐标轴只能 `plt.sca(ax)`。
* 坑 2：`theta` 和 `rotation` 默认是**角度制**（`use_degree=True`）；如果你习惯弧度，
  要么 `use_degree=False`，要么自己 `np.deg2rad`。`n`、`cyc` 与 `use_degree` 无关。
* 坑 3：每次调用都会对当前坐标轴执行 `plt.axis("equal")`，所以先建好 `ax` 再调用，
  否则会作用到 `plt.gca()` 自动创建的那张图上。

### `nSpiral(n=4, a=1, N=4, cyc=0.5, color="b", theta=0, rotation=0, direction="both", linewidth=1.0, use_degree=True)`

把螺线绕原点排成 `N` 头：对每个 `i` 画两条——
`theta_rad + i·2π/N` 与 `-theta_rad + i·2π/N`（后者同时把 `rotation` 取反）。
`theta=0`（默认）时这两条完全重合，所以屏幕上只有 `N` 条臂；给 `theta` 一个非零值才会变成 `2N` 条。

```python
import matplotlib.pyplot as plt
from cprdspy import nSpiral_mpl

fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
for ax, th in zip(axes, (0, 12)):
    plt.sca(ax)
    nSpiral_mpl(n=4, N=6, theta=th, cyc=0.5, color="#2a9d8f")
    ax.set_title(f"nSpiral N=6, theta={th}°")
    ax.axis("off")
plt.show()
```

* `N` 才是头数；`n` 是每一条螺线的形状参数（见数学模型的说明）。
* `a` 只缩放 x：`a≠1` 会把整个多头图案拉成椭圆；没有 `b` 参数（y 方向固定 1）。
* 和 `logSpiral` 一样返回 `None`，且没有 `ax=`。

### `nSpirals(n=4, N=4, cyc=0.5, color="b", theta=0, rotation=0, direction="both", linewidth=1.0, use_degree=True)`

`nSpiral` 的"镜像版"：对每个 `i` 画 `a=+1` 与 `a=−1` 两条（角度同样取 `±theta`、`±rotation`）。
`a` 的符号让第二条曲线左右翻转，于是两条曲线合围成**花瓣**而不是两条独立的臂——这是它和
`nSpiral` 唯一的实质区别（`nSpirals` 没有 `a` 参数）。

```python
import matplotlib.pyplot as plt
from cprdspy import nSpirals_mpl

fig, ax = plt.subplots(figsize=(5.5, 5.5))
plt.sca(ax)
nSpirals_mpl(n=4, N=5, cyc=0.55, color="#e76f51")
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

* 默认 `N=4`、`theta=0`，得到 4 片闭合花瓣（左右镜像重合出轮廓）。
* 想看"实心"一点的效果可以加大 `cyc`；`N` 大了图案会非常密，建议 `N≤8`。

### `calla_petal(n=4, a=1, cyc=1.25, theta=0, color="b", rotation=0, direction="both", linewidth=1.0, use_degree=True)`

一片马蹄莲花瓣 = `logSpiral(n, a, ...)` + `logSpiral(n, −a, ...)`，两条曲线关于 y 轴镜像，
拼出一片"水滴形"花瓣。默认 `cyc=1.25` 比普通螺线的 0.5 大，所以花瓣尖端更饱满。

```python
import matplotlib.pyplot as plt
from cprdspy import calla_petal_mpl

fig, axes = plt.subplots(1, 3, figsize=(11, 4))
for ax, n in zip(axes, (4, 6, 8)):
    plt.sca(ax)
    calla_petal_mpl(n=n, cyc=1.25, color="#264653")
    ax.set_title(f"calla_petal n={n}")
    ax.axis("off")
plt.show()
```

* 没有 `ax=`，用 `plt.sca(ax)` 指定画布。
* `a` 同时传给两条镜像曲线（第二条内部取 `−a`），所以 `a` 控制花瓣宽窄，不要传负数。
* `theta` / `rotation` 在两条曲线上都取反，因此它们控制花瓣的朝向。

### `calla(n=4, a=1, cyc=1.25, N=12, theta=0, colors=["r", "g", "b"] * 4, rotation=0, direction="both", linewidth=1.0, use_degree=True)`

完整马蹄莲：把 `N` 片 `calla_petal` 按 `2π/N` 均匀转开，每片用 `colors[i]`。
默认 `colors` 只有 12 个元素、`N=12`，刚好够用。

```python
import matplotlib.pyplot as plt
from cprdspy import calla_mpl

fig, ax = plt.subplots(figsize=(6, 6))
plt.sca(ax)
calla_mpl(
    n=4, N=8, cyc=1.25,
    colors=["#e76f51", "#f4a261", "#e9c46a", "#2a9d8f",
            "#264653", "#8e7dbe", "#577590", "#f28482"],
)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

* **`colors` 的长度必须 ≥ `N`**，否则 `colors[i]` 直接 `IndexError`；
  要么把 `N` 改成 ≤ 12，要么显式传一个更长的列表（可以像默认值一样 `["r", "g", "b"] * 4`）。
* `calla` 没有 `alpha` 参数（`calla_petal` 也没有），要调透明度只能自己改颜色或后续改 `line`。
* `theta` 是整朵花的起始相位（度，默认 `use_degree=True`），`rotation` 再叠加一次。

## 组合示例：一页看全 5 个函数

```python
import matplotlib.pyplot as plt
from cprdspy import (logSpiral_mpl, nSpiral_mpl, nSpirals_mpl,
                     calla_petal_mpl, calla_mpl)

fig, axes = plt.subplots(2, 3, figsize=(12, 8))
plt.sca(axes[0, 0]); logSpiral_mpl(n=4, cyc=0.5, color="#1f77b4")
plt.sca(axes[0, 1]); nSpiral_mpl(n=4, N=6, theta=10, color="#2a9d8f")
plt.sca(axes[0, 2]); nSpirals_mpl(n=4, N=5, cyc=0.55, color="#e76f51")
plt.sca(axes[1, 0]); calla_petal_mpl(n=4, color="#264653")
plt.sca(axes[1, 1]); calla_mpl(n=4, N=6, colors=["#e76f51", "#f4a261", "#e9c46a",
                                                 "#2a9d8f", "#264653", "#8e7dbe"])
plt.sca(axes[1, 2]); logSpiral_mpl(n=6, cyc=1.0, color="#8e7dbe")

for ax in axes.ravel():
    ax.set_aspect("equal")
    ax.axis("off")
fig.suptitle("Spirals：logSpiral / nSpiral / nSpirals / calla_petal / calla")
plt.show()
```

## 显示与保存（matplotlib 收尾）

这 5 个函数都只往当前 `Axes` 上画线，**不会自动弹窗**。脚本末尾统一收尾：

```python
import matplotlib.pyplot as plt
from cprdspy import calla_mpl

fig, ax = plt.subplots(figsize=(6, 6))
plt.sca(ax)
calla_mpl(n=4, N=6, colors=["#e76f51", "#f4a261", "#e9c46a", "#2a9d8f", "#264653", "#8e7dbe"])

ax.set_aspect("equal")               # 圆才不会被拉扁
ax.axis("off")                       # 去掉坐标轴边框和刻度
plt.show()                           # 脚本运行；notebook 可省
plt.savefig("calla.png", dpi=200, bbox_inches="tight")   # 也可以只保存不显示
```

## 常见坑

1. **没有 `ax` 参数**：所有函数都画在 `plt.gca()` 上。在 `subplots` 里必须先 `plt.sca(ax)`，
   否则会画到最后一张子图上（`plt.subplots` 创建后 `gca` 是最后一个 `Axes`）。
2. **返回 `None`**：想拿坐标做二次处理请直接照抄公式（`r = cos(pi/n)**(-n*t/pi)`），
   或从 `ax.lines[-1].get_xdata()/get_ydata()` 里取。
3. **`n` 必须 > 2**：`n=2` 时 `cos(π/2)≈0`，半径溢出到 `1e32`；`n=1` 更糟（`cos(π)=−1`，负底数的分数次幂 → `nan`）。
4. **`theta`/`rotation` 默认是角度制**，而 `nSpiral`/`nSpirals`/`calla*` 内部统一转成弧度后
   用 `use_degree=False` 再调 `logSpiral`——不要自己再手动转一次，否则会双重换算。
5. **`calla` 的 `colors` 长度必须 ≥ `N`**，否则 `IndexError`。
6. **没有 `points` 参数**：采样固定 1000 点；要更高精度只能改用公式自己画。
7. **`cprdspy.logSpiral` 不是这里的函数**（是 plotly 版）。matplotlib 版请用 `cprdspy.logSpiral_mpl`。
8. 每次调用都会 `plt.axis("equal")`；如果同一张图里还有别的坐标轴，记得最后统一
   `ax.set_aspect("equal")`，避免某次调用把别的轴也改了。

## 相关文档

* 底层弧线（`arc` / `oval_arc`）：[../Arcs/README.md](../Arcs/README.md)
* 同族的 plotly 版（返回 trace 列表）：`cprdspy.CPR_plotly.Spirals`
* 本目录上一级：[../README.md](../README.md)
