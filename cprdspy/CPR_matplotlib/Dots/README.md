# cprdspy/CPR_matplotlib/Dots — 点集：`n_dots` 造点，`draw_dots` 画点

> 顶层入口：`cprdspy.Dots_mpl`（类）、`cprdspy.n_dots_mpl`、`cprdspy.draw_dots_mpl`、`cprdspy.n_dots_array_mpl`、`cprdspy.draw_n_dots_array_mpl`
> 子包路径：`cprdspy.CPR_matplotlib.Dots.dot`（模块）→ `from cprdspy.CPR_matplotlib.Dots.dot import Dots, n_dots`
> 相关：[../README.md](../README.md)（matplotlib 后端总览）· [../Lines/README.md](../Lines/README.md)

## 这个目录提供什么

这里是整个 CPR_matplotlib 的"原子层"：先把几何形状采样成**点集**，再把点集交给散点函数画出来。所谓"两段式"就是这个意思——

1. **造数据**：`n_dots` 把圆/椭圆/超椭圆按角度等分成 `n` 个点，返回一个 `Dots` 对象；`n_dots_array` 在此基础上按层缩放，生成多层点阵。
2. **画图**：`draw_dots` 接住任意 `(N, 2)` 点集，一次 `ax.scatter` 画完，支持统一色、逐点色、按极角/极径/索引渐变。

`Dots` 是个**可以自己拿去算**的容器（底层就是一个 `(N, 2)` 的 numpy 数组），Lines 目录的 `connect`、`connect_all` 以及大量花朵函数都吃它。所有绘制都是"画在 `ax` 上"的：`ax=` 复用子图，不传就用 `plt.gca()`。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import n_dots_mpl, draw_dots_mpl

dots = n_dots_mpl(n=12, R=1)                 # 第一段：造数据（12 等分点）
print(dots, dots.points.shape)               # Dots(n=12) (12, 2)

fig, ax = plt.subplots(figsize=(5, 5))
draw_dots_mpl(dots, size=60, color_by="angle", cmap="hsv", ax=ax)   # 第二段：画
ax.set_aspect("equal")
ax.axis("off")
plt.show()
# plt.savefig("dots.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import n_dots_mpl, draw_dots_mpl, Dots_mpl` | 顶层别名；注意类也带 `_mpl` 后缀 |
| `from cprdspy.CPR_matplotlib.Dots.dot import Dots, n_dots, draw_dots` | 子包 + 模块路径，名字不带后缀 |
| `from cprdspy.CPR_matplotlib.Dots import Dots, n_dots` | `Dots/__init__.py` 重导出 5 个公开名字 |
| `import cprdspy.CPR_matplotlib.Dots.dot` | 拿到的是模块，函数是 `...dot.n_dots` |

注意：顶层**没有** `cprdspy.n_dots` / `cprdspy.Dots`（这两个名字被经典 plotly 的命名占用策略排除掉了），只有 `_mpl` / `_plt` 版本，`hasattr(cprdspy, "n_dots")` 是 `False`。

## 函数一览

| 函数/类 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `Dots` | 点集容器（`(N,2)`） | `points` | `Dots` 实例 |
| `n_dots` | 圆/椭圆/超椭圆上 n 等分点 | `n` `R` `a` `b` `p` `q` `rotation` `shape` | `Dots` |
| `draw_dots` | 画点集 | `dots` `color` `size` `color_by` `cmap` `show` `ax` | `PathCollection` |
| `n_dots_array` | 多层 n 边形点阵 | `n` `m` `R` `direction` `d_rotation` `shape` | `Dots` |
| `draw_n_dots_array` | 直接画多层点阵 | 同 `n_dots_array` + `color` `size` `color_by` | `PathCollection` |

## 逐个函数

### `Dots(points)`

点集容器。`points` 是 `(N, 2)` 的数组（一维会被 `np.atleast_2d` 拉成 `(1, 2)`）。

```python
import numpy as np
from cprdspy import Dots_mpl, n_dots_mpl

d = n_dots_mpl(6, R=1)
print(len(d), d.points.shape)          # 6 (6, 2)
print(np.round(d.x, 3), np.round(d.y, 3))

# 自己拿去算：底层就是 numpy
centroid = d.points.mean(axis=0)
radius = np.hypot(d.x, d.y)
print(np.round(centroid, 6), np.round(radius, 6))   # [0. 0.] [1. 1. 1. 1. 1. 1.]

# 拼接 / 变换（原地，返回 self 可链式）
merged = n_dots_mpl(4, R=1) + n_dots_mpl(4, R=2)
print(merged)                                     # Dots(n=8)
moved = Dots_mpl([[0, 0], [1, 0]]).translate(0, 2).rotate(np.pi / 2)
print(np.round(moved.points, 3))                  # [[-2.  0.] [-2.  1.]]
```

坑：

1. `rotate(angle)` 收的是**弧度**，不是角度；而且它**原地修改**并返回 `self`，别指望原对象还在。
2. `scale(sx, sy=None)` / `translate(dx, dy)` / `rotate(angle)` 全部原地改；要先留底就 `Dots(d.points.copy())`。
3. `+` 只能拼 `Dots`，拼 numpy 数组返回 `NotImplemented` → `TypeError`；`sum([...])` 能用是因为实现了 `__radd__`。
4. `__eq__` 走 `np.allclose`，返回**单个 bool**（不是逐点数组）。

### `n_dots(n=12, R=1, a=1, b=1, p=2, q=2, rotation=0, use_degree=True, shape="circle", center=(0, 0))`

生成点集（第一段）。`shape` 三选一：`"circle"`（半径 `R`）、`"ellipse"`（半轴 `R*a`, `R*b`）、`"superellipse"`（`|x/(R·a)|^p + |y/(R·b)|^q = 1`）。`shape` 支持前缀缩写：`"c"`/`"ci"`/`"circle"`，`"e"`/`"el"`，`"s"`/`"sup"`。

```python
import numpy as np
from cprdspy import n_dots_mpl

print(n_dots_mpl(4).points.round(3))                     # 正方形（4 等分圆），首点在正上方
print(n_dots_mpl(6, R=2, rotation=30).points.round(3))    # 转 30°（默认角度制）
print(n_dots_mpl(4, shape="e", a=2, b=1).points.round(3)) # 椭圆：半轴 2 和 1
print(n_dots_mpl(8, shape="s", p=4, q=4).points.round(3)) # 超椭圆：方一点的"圆"
```

坑：

1. **首点在正上方** `(0, R)`：角度序列是 `k·2π/n + π/2 + rotation`，不是从 0° 开始；画多边形时这决定了"尖朝哪"。
2. `rotation` 默认**角度制**（`use_degree=True`）；传弧度必须显式 `use_degree=False`。
3. `shape` 拼错会抛 `ValueError`（提示可用缩写）；但 `shape="el"` 这种缩写是**前缀匹配**，`"e"` 也能过。
4. `a`/`b` 只在 `"ellipse"` / `"superellipse"` 下起作用，`"circle"` 时静默忽略。

### `draw_dots(dots, color="b", size=100, alpha=1, color_by=None, cmap=None, show=True, ax=None, **kwargs)`

画点集（第二段）。`color` 给字符串 = 统一色；给长度 `N` 的数组 = 逐点色（直接进 `scatter(c=...)`）；`color_by` 则按几何量自动算色值。`**kwargs` 原样进 `ax.scatter`（`marker=`、`edgecolors=`、`zorder=` 都能用）。

```python
import matplotlib.pyplot as plt
from cprdspy import n_dots_mpl, draw_dots_mpl

fig, ax = plt.subplots(figsize=(5, 5))
dots = n_dots_mpl(24, R=1)
sc = draw_dots_mpl(dots, size=80, color_by="radius", cmap="plasma", ax=ax)
ax.set_aspect("equal")
plt.show()

# sc 是 PathCollection，可以继续 sc.set_alpha(0.6)、sc.set_sizes([...])
```

`color_by` 可选值（支持前缀缩写）：`"index"`（按点序）、`"angle"`（极角 `arctan2(y, x)`）、`"radius"`（极径）、`"x"`、`"y"`。

坑：

1. **默认 `show=True`，函数内部直接调 `plt.show()`**：拼多子图时务必传 `show=False`，否则每画一层就弹一次窗。
2. `color_by` 与"逐点颜色数组"同时给会 `warnings.warn` 并**丢弃** `color` 数组；`cmap=None` 时用的是 matplotlib 默认 colormap（实际就是 `viridis`），想确定就用 `cmap="..."`。
3. `size` 是**点面积**（points²），不是半径；`size=100` 的直径大约 10 pt。
4. `dots` 也可以直接传 `(N, 2)` 的 numpy 数组 / 列表，不必先包 `Dots`。

### `n_dots_array(n=12, m=3, R=1, a=1, b=1, p=2, q=2, rotation=0, d_rotation=0, use_degree=True, shape="circle", direction="both", center=(0, 0))`

多层点阵（第一段）：每一层的半径按 `R·cos(π/n)^i` 向内收（`direction="in"`）或按 `R·cos(π/n)^(-i)` 向外扩（`"out"`），层间再转 `π/n + d_rotation`。返回一个合并好的 `Dots`。

```python
from cprdspy import n_dots_array_mpl

dots = n_dots_array_mpl(n=6, m=3, R=1, direction="both")   # 共 2*3 层，每层 6 点
print(dots)                                                # Dots(n=36)

only_out = n_dots_array_mpl(n=6, m=3, direction="o")       # 缩写也行
print(only_out)                                            # Dots(n=18)
```

公式（第 `i` 层，`i` 从 0 开始）：

- 向内：`r_i = R·cos(π/n)^i`
- 向外：`r_i = R·cos(π/n)^(-i)`
- 旋转：`rotation + i·(π/n + d_rotation)`（`both` 时外侧用 `- d_rotation`）

坑：

1. `direction` 支持前缀缩写 `"i"`/`"o"`/`"b"`（这点和 Circles 的 `direction` 不同，那里只认全名）。
2. `direction="both"` 时第 0 层的"内"和"外"半径相同、角度相同，会生成**完全重合的一层点**：`n=6, m=2` 名义上 24 个点，实际只有 18 个不同位置。
3. `n=2` 时 `cos(π/2)=0`，`i≥1` 的层半径全是 0 → 所有点塌到原点，只剩一堆重复点；`n` 至少给 3。
4. 每一层点数固定为 `n`，总点数是 `n·m`（`both` 时 `2·n·m`）——Lines 的 `multi_polygon` 依赖这个规律按 `n` 切块。

### `draw_n_dots_array(n=12, m=3, R=1, a=1, b=1, p=2, q=2, rotation=0, d_rotation=0, use_degree=True, shape="circle", direction="both", center=(0, 0), color="b", size=100, alpha=1, color_by=None, cmap=None, ax=None, **kwargs)`

"造 + 画"一步到位：内部 `n_dots_array(...)` 然后 `draw_dots(...)`。参数是两者的并集，但**没有 `show` 参数**，所以它一定走 `draw_dots` 的默认 `show=True`。

```python
import matplotlib.pyplot as plt
from cprdspy import draw_n_dots_array_mpl

fig, ax = plt.subplots(figsize=(5, 5))
draw_n_dots_array_mpl(n=6, m=3, R=1, direction="both",
                      color_by="radius", cmap="viridis", size=40, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. 不能关掉内部的 `plt.show()`；要控制时机请用 `n_dots_array` + `draw_dots(show=False)` 两步走。
2. 返回 `PathCollection`，不是 `Dots`；想拿点集自己调 `n_dots_array`。
3. `size`/`color_by` 与 `draw_dots` 完全一致，`**kwargs` 透传给 `ax.scatter`。

### 已废弃的兼容入口

`n_dots_array_inner(n, m, alpha0=0, rotation=0, center=(0, 0))`、`n_dots_array_outer(...)` 及其 `*_rotate` 变体返回 **numpy 数组**（不是 `Dots`）；`draw_n_dots_array_inner` / `draw_n_dots_array_outer` 是它们的绘图版。新代码统一用 `n_dots_array(..., direction="i"/"o")`，这些别名没有 `_mpl` 顶层导出，只能从子包取。

## 组合示例

三层点阵 + 手动旋转的点集，一次存图：

```python
import matplotlib.pyplot as plt
import numpy as np
from cprdspy import n_dots_array_mpl, n_dots_mpl, draw_dots_mpl

fig, ax = plt.subplots(figsize=(6, 6))

lattice = n_dots_array_mpl(n=6, m=4, R=1, direction="both")
draw_dots_mpl(lattice, size=35, color_by="radius", cmap="viridis", show=False, ax=ax)

ring = n_dots_mpl(16, R=2.4, rotation=11.25)
draw_dots_mpl(ring, size=70, color="#EF476F", marker="D", show=False, ax=ax)

ax.set_aspect("equal")
ax.axis("off")
plt.savefig("dots_demo.png", dpi=150, bbox_inches="tight")
plt.show()
```

## 常见坑

1. **两段式的顺序**：`n_dots` / `n_dots_array` 只造数据、不画图；忘了调 `draw_dots` 屏幕上什么都看不到，但 `dots` 里其实已经有数据。
2. **`show=True` 是默认值**：`draw_dots` / `draw_n_dots_array` 会自己 `plt.show()`，多子图时要传 `show=False`。
3. **首点在正上方**：`n_dots` 从 `(0, R)` 开始，想要"从右开始"就自己 `rotation=-90`。
4. **角度制是默认的**：`rotation` / `d_rotation` 都按度；`Dots.rotate()` 却按弧度，两套别搞混。
5. **`Dots.points` 是活的数组**：`dots.points[0] = ...` 会改到原对象；要只读副本用 `dots.points.copy()`。
6. **`ax.set_aspect("equal")`**：`draw_dots` 内部已设 `adjustable="box"`，但你后面若手动改 `xlim/ylim`，比例会失真，补一句 `ax.set_aspect("equal")`。

## 相关文档

- [../README.md](../README.md) — matplotlib 后端总览（三套实现对照 / 目录导航）
- [../Lines/README.md](../Lines/README.md) — 把点连成线：`connect` / `connect_all` / `draw_lines`
- [../Circles/README.md](../Circles/README.md) — 圆与椭圆（曲线版，对应点集的"连续"形态）
- [../Arcs/README.md](../Arcs/README.md) — 圆弧
- [../Stars/README.md](../Stars/README.md) — 星形
- [../Waves/README.md](../Waves/README.md) — 波形
- [../Flowers/README.md](../Flowers/README.md) — 花朵
