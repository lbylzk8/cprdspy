# cprdspy/CPR_matplotlib/Lines — 线段：`connect` 连线，`draw_lines` 上色

> 顶层入口：`cprdspy.Lines_mpl`（类）、`cprdspy.connect_mpl`、`cprdspy.connect_all_mpl`、`cprdspy.multi_polygon_mpl`、`cprdspy.draw_lines_mpl` …
> 子包路径：`cprdspy.CPR_matplotlib.Lines.line`（模块）→ `from cprdspy.CPR_matplotlib.Lines.line import Lines, connect`
> 相关：[../README.md](../README.md)（matplotlib 后端总览）· [../Dots/README.md](../Dots/README.md)

## 这个目录提供什么

Lines 是 Dots 的下游：点有了，接下来决定"谁跟谁连"。这里提供一整套**连线规则**——按顺序连（`connect`）、两两全连（`connect_all`）、按层闭合（`multi_polygon`）、全连成"梅塔特隆立方体"（`metatron_cube`）和"水晶立方体"（`krystal_cube`），以及卍字螺旋（`swastika` / `swastika_lines`）。生成出来的 `Lines` 对象只装几何，不装颜色；颜色由最后的 `draw_lines` 统一处理：统一色、逐段色名列表、数值渐变（`color_by="angle"/"length"/...`）。这就是本目录的"数据 + 绘制"两段式。所有绘制都**画在 `ax` 上**（`ax=` 复用子图），函数内部会 `ax.set_aspect("equal", adjustable="box")`，不会替你 `plt.show()` 以外的收尾。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import n_dots_mpl, connect_mpl, connect_all_mpl, draw_lines_mpl

dots = n_dots_mpl(6, R=1)                 # 六边形 6 个点
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))

draw_lines_mpl(connect_mpl(dots), color="#118AB2", linewidth=2, ax=ax1, show=False)
draw_lines_mpl(connect_all_mpl(dots), color_by="length", cmap="plasma", ax=ax2, show=False)

for ax in (ax1, ax2):
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
# plt.savefig("lines.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import connect_mpl, draw_lines_mpl, Lines_mpl` | 顶层别名，类也带 `_mpl` 后缀 |
| `from cprdspy.CPR_matplotlib.Lines.line import Lines, connect, draw_lines` | 子包 + 模块路径，名字不带后缀 |
| `from cprdspy.CPR_matplotlib.Lines import connect, draw_lines` | `Lines/__init__.py` 重导出 14 个公开名字 |
| `import cprdspy.CPR_matplotlib.Lines.line` | 拿到模块，函数是 `...line.connect` |

顶层**没有**无后缀的 `cprdspy.connect` / `cprdspy.Lines`，只有 `_mpl` / `_plt` 版本。

## 函数一览

| 函数/类 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `Lines` | 线段容器，可 `+` 拼接 | `segments` | `Lines` 实例 |
| `connect` | 按顺序连点（可闭合） | `dots` `closed` | `Lines` |
| `connect_all` | 两两全连 | `dots` | `Lines`（`C(N,2)` 段） |
| `multi_polygon` | 多层闭合多边形 | `n` `m` `R` `shape` `direction` | `Lines` |
| `metatron_cube` | 类梅塔特隆立方体 | `n` `m` `rotation` `center` | `Lines` |
| `krystal_cube` | 水晶立方体（点阵全连） | `n` `m` `R` `d_rotation` `direction` | `Lines` |
| `swastika` | 卍字螺旋**点** | `n` `R` `rotation` | `Dots` |
| `swastika_lines` | 卍字图案**线** | `n` `R` `rotation` | `Lines` |
| `draw_lines` | 画线段（统一/逐段/渐变） | `lines` `color` `color_by` `cmap` `ax` `show` | `list[Line2D]` 或 `LineCollection` |
| `draw_multi_polygon` | 一步画多层多边形 | 同 `multi_polygon` + 样式 | `list[Line2D]` 或 `LineCollection` |
| `draw_metatron_cube` | 一步画梅塔特隆 | 同上 | 同上 |
| `draw_krystal_cube` | 一步画水晶立方体 | 同上 | 同上 |
| `draw_swastika` | 画单个卍字 | `n` `R` `rotation` + 样式 | 同上 |
| `draw_swastikas` | 画 m 个旋转卍字 | `n` `R` `m` `rotation` | 同上 |

## 逐个函数

### `Lines(segments=None)`

线段容器。内部是 `list[(x_array, y_array)]`，每段只有 2 个点（起点、终点）。

```python
import matplotlib.pyplot as plt
from cprdspy import Lines_mpl, draw_lines_mpl

lines = Lines_mpl()                        # 空容器
lines.add_segment([0, 1], [0, 1])          # 加一段
lines.add_segment([1, 1], [0, 1])
print(lines)                               # Lines(n=2)

fig, ax = plt.subplots()
draw_lines_mpl(lines, color="#EF476F", ax=ax, show=False)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 每段是**独立线段**，不是折线：`connect` 把 n 个点拆成 n-1（或 n）段两两相连的短段，视觉上是折线，数据上不是。
2. `add_segment` 返回 `self`，但 `lines + other` 返回**新**对象，不会改原来的。
3. `len(lines)` 是段数，`lines[i]` 是第 i 段的 `(x_array, y_array)` 二元组。

自己拿去算——`segments` 就是普通 numpy 数组的列表：

```python
import numpy as np
from cprdspy import n_dots_mpl, connect_mpl

lines = connect_mpl(n_dots_mpl(6, R=1))            # 正六边形，6 段
total = sum(np.hypot(x[1] - x[0], y[1] - y[0]) for x, y in lines.segments)
print(lines, round(float(total), 6))               # Lines(n=6) 6.0
```

### `connect(dots, closed=True)`

按点集顺序连线。`closed=True` 多连一段"尾→首"。`dots` 可以是 `Dots`，也可以是 `(N, 2)` 的 numpy 数组 / 列表。

```python
from cprdspy import n_dots_mpl, connect_mpl

hexagon = connect_mpl(n_dots_mpl(6, R=1), closed=True)
print(hexagon)                              # Lines(n=6)

polyline = connect_mpl(n_dots_mpl(10, R=2), closed=False)
print(polyline)                             # Lines(n=9)
```

坑：

1. 点数 `N` → 段数 `N`（闭合）或 `N-1`（不闭合）；`N=1` 时闭合也不会补段（源码有 `n > 1` 保护）。
2. 连线顺序**就是点的存储顺序**，所以 `n_dots` 的"首点在正上方、逆时针"直接决定了多边形顶点顺序。
3. 返回的 `Lines` 不含颜色/线宽，样式全在 `draw_lines` 那一步给。

### `connect_all(dots)`

两两全连（完全图）：`N` 个点 → `N(N-1)/2` 段。

```python
from cprdspy import n_dots_mpl, connect_all_mpl

print(connect_all_mpl(n_dots_mpl(6)))       # Lines(n=15)
print(connect_all_mpl(n_dots_mpl(12)))      # Lines(n=66)
```

坑：

1. 复杂度 `O(N²)`：`N=100` 就是 4950 段，统一色模式下会生成 4950 个 `Line2D`，慢且占内存；层数多时优先走渐变路径（`color_by=` 或颜色数组），它会合并成一个 `LineCollection`。
2. 不传 `closed`：全连本来就包含回边。

### `multi_polygon(n=6, m=3, R=1, a=1, b=1, p=2, q=2, rotation=0, d_rotation=0, shape="circle", direction="both", center=(0, 0))`

多层闭合多边形：内部先 `n_dots_array` 造点阵，再**每 `n` 个点一组**分别 `connect(closed=True)`。参数与 `n_dots_array` 完全一致。

```python
from cprdspy import multi_polygon_mpl

print(multi_polygon_mpl(6, m=2))                        # 2*2 层 × 6 段 = 24
print(multi_polygon_mpl(8, m=3, a=2, shape="el", direction="o"))   # 椭圆多边形
```

坑：

1. 按 `range(0, len(pts), n)` **硬切块**：它假设 `n_dots_array` 每层正好给 `n` 个点。现在确实如此，但你若自己造点集喂给它就不成立（会画出错位的多边形）。
2. `direction` 支持缩写 `"i"/"o"/"b"`；`shape` 也支持缩写。
3. 返回 `Lines`，不画图；要一步到位用 `draw_multi_polygon`。

### `metatron_cube(n=6, m=3, rotation=0, center=(0, 0))`

m 个半径 1, 2, …, m 的圆，每圆 n 等分点，然后**所有点两两全连**。总点数 `n·m`，段数 `C(n·m, 2)`。

```python
from cprdspy import metatron_cube_mpl

print(metatron_cube_mpl(n=6, m=3))          # 18 点 -> Lines(n=153)
print(metatron_cube_mpl(n=6, m=2, rotation=90))
```

坑：

1. **`rotation` 实际按角度制**：源码把它透传给 `n_dots(rotation=...)`，而 `n_dots` 默认 `use_degree=True`（docstring 写"弧度"是过时的）。`rotation=90` = 转 90°。
2. 半径是**等差** 1..m，间距固定为 1，和 `R` 无关；想要缩放自己乘坐标。
3. `m=4, n=8` 就是 32 点 / 496 段，再大就明显变慢。

### `krystal_cube(n=6, m=3, R=1, a=1, b=1, p=2, q=2, rotation=0, d_rotation=None, shape="circle", direction="both", center=(0, 0))`

"水晶立方体"：用 `n_dots_array` 的点阵（半径按 `cos(π/n)^i` 缩放，层间还错开角度）做两两全连。

```python
from cprdspy import krystal_cube_mpl

print(krystal_cube_mpl(n=6, m=2))                       # 4 层 24 点 -> Lines(n=276)
print(krystal_cube_mpl(n=8, m=2, a=2, shape="el", direction="o"))
```

坑：

1. `d_rotation=None` 时自动取 `180 / n`（**度**）；`rotation` 同样是角度制，而 docstring 写的是弧度。
2. 段数是 `C(N, 2)`，`N` 在 `direction="both"` 时是 `2·n·m`，增长极快：`n=6, m=3` 已是 630 段。
3. 与 `metatron_cube` 的区别：前者半径等差（1,2,3…），后者按 `cos(π/n)^i` 缩放并逐层错角。

### `swastika(n=3, R=1, rotation=0)`

生成卍字的**螺旋点**：`r_i = R·(√2)^i`，`θ_i = i·π/4 + rotation`，返回 `Dots`（不是 `Lines`）。

```python
import numpy as np
from cprdspy import swastika_mpl

dots = swastika_mpl(n=4, R=1)
print(dots, np.round(dots.points, 3))
```

坑：

1. 返回 `Dots`，要画点请配 `draw_dots`；要画线用 `swastika_lines`。
2. **`rotation` 是弧度**（源码直接 `+ rotation` 加在弧度量上），与 `metatron_cube`/`krystal_cube` 的角度制相反。
3. `n` 是每条螺旋臂上的点数，半径按 `√2` 倍逐点放大，`n` 大一点就飞出画布。

### `swastika_lines(n=3, R=1, rotation=0)`

卍字图案的线段集合：4 条中心辐射线（按 `n` 的奇偶走不同半径）+ 4 条旋转 90° 的螺旋臂。

```python
from cprdspy import swastika_lines_mpl

print(swastika_lines_mpl(n=3))              # Lines(n=16)
print(swastika_lines_mpl(n=2))              # Lines(n=8)
```

坑：

1. `rotation` 同样是**弧度**。
2. `n=2` 走特殊分支（只有 8 段），视觉上和 `n=3` 差别很大，先试 `n=3/4/5`。
3. 返回 `Lines`，不画图。

### `draw_lines(lines, color="g", alpha=1, linewidth=1, linestyle="-", label=None, color_by=None, cmap=None, ax=None, show=True, **kwargs)`

统一下色入口。三种颜色模式决定返回值：

| `color` / `color_by` | 内部实现 | 返回 |
|---|---|---|
| 颜色字符串（`"g"`/`"#ff0"`） | 每段一个 `ax.plot` | `list[Line2D]` |
| 颜色名列表（`["r","g","b"]`） | 一个 `LineCollection` | `LineCollection` |
| 数值列表（`[0,1,2,...]`）+ `cmap` | 一个 `LineCollection` + `set_array` | `LineCollection` |
| `color_by="index"/"angle"/"length"/"x"/"y"` | 一个 `LineCollection` + 自动算值 | `LineCollection` |

```python
import matplotlib.pyplot as plt
from cprdspy import n_dots_mpl, connect_all_mpl, draw_lines_mpl

fig, ax = plt.subplots(figsize=(6, 6))
lines = connect_all_mpl(n_dots_mpl(8, R=1))
lc = draw_lines_mpl(lines, color_by="angle", cmap="hsv", linewidth=1.2,
                    ax=ax, show=False)      # show=False：不要立刻 plt.show()
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. **默认 `show=True`，函数结束会自己 `plt.show()`**：拼多子图/多次叠加时统一传 `show=False`。
2. 统一色模式是"每段一个 `Line2D`"，段数一多就慢；渐变模式只加一个 `LineCollection`，快得多。
3. `LineCollection` 路径用的是 `ax.add_collection` + `ax.autoscale_view()`，之后你再手动 `ax.set_xlim` 会覆盖自动范围。
4. 渐变模式默认 `cmap="plasma"`（`color_by` 或数值 `color` 时），`color_by` 支持缩写 `"i"/"a"/"l"`。

### `draw_multi_polygon(n=6, m=3, R=1, ..., color="g", show=True, ax=None, **kwargs)`

`multi_polygon` + `draw_lines` 的一步到位版，参数是两者的并集。

```python
import matplotlib.pyplot as plt
from cprdspy import draw_multi_polygon_mpl

fig, ax = plt.subplots(figsize=(6, 6))
draw_multi_polygon_mpl(6, m=3, color=["#118AB2", "#06D6A0", "#FFD166"],
                       linewidth=1.5, ax=ax, show=False)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 逐段颜色列表的长度不一定要等于段数：`LineCollection` 会按 `colors[i % len]` 循环取色。
2. `show=True` 默认会在函数内 `plt.show()`。
3. 返回 `list[Line2D]`（统一色）或 `LineCollection`（逐段/渐变）。

### `draw_metatron_cube(n=6, m=3, rotation=0, center=(0, 0), color="g", show=True, ax=None, **kwargs)`

`metatron_cube` + `draw_lines`。层数多时建议用渐变（一次 `LineCollection`）。

```python
import matplotlib.pyplot as plt
from cprdspy import draw_metatron_cube_mpl

fig, ax = plt.subplots(figsize=(6, 6))
draw_metatron_cube_mpl(n=6, m=3, color_by="length", cmap="viridis",
                       linewidth=0.8, ax=ax, show=False)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. `rotation` 角度制（同 `metatron_cube`）。
2. 默认统一色时 `m=3, n=6` 就是 153 个 `Line2D`；想快就 `color_by=` 走集合路径。

### `draw_krystal_cube(n=6, m=3, rotation=0, direction="both", center=(0, 0), color="#0f0", show=True, ax=None, **kwargs)`

`krystal_cube` + `draw_lines`。注意它**不暴露** `R`/`a`/`b`/`d_rotation`，要这些参数就分两步走。

```python
import matplotlib.pyplot as plt
from cprdspy import draw_krystal_cube_mpl

fig, ax = plt.subplots(figsize=(6, 6))
draw_krystal_cube_mpl(n=8, m=2, color_by="angle", cmap="coolwarm",
                      linewidth=0.7, ax=ax, show=False)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 只能传 `n`/`m`/`rotation`/`direction`/`center`：`R`、`shape`、`d_rotation` 想改就 `draw_lines(krystal_cube(...))`。
2. `direction="both"` 时点数翻倍，段数按平方涨。
3. `rotation` 角度制。

### `draw_swastika(n=3, R=1, rotation=0, color="b", show=True, ax=None, **kwargs)`

画单个卍字（`swastika_lines` + `draw_lines`）。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import draw_swastika_mpl

fig, ax = plt.subplots(figsize=(5, 5))
draw_swastika_mpl(n=4, R=1, rotation=np.pi / 4, color="#EF476F",
                  linewidth=2, ax=ax, show=False)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. `rotation` 弧度（这里是 `np.pi/4` = 45°）。
2. 返回 `list[Line2D]` 或 `LineCollection`，取决于 `color` 是字符串还是列表/数值。

### `draw_swastikas(n=3, R=1, m=4, rotation=0, color="b", show=True, ax=None, **kwargs)`

把 `m` 个卍字均匀分布在 `2π` 上（每个再转 `i·π/m`）。

```python
import matplotlib.pyplot as plt
from cprdspy import draw_swastikas_mpl

fig, ax = plt.subplots(figsize=(6, 6))
draw_swastikas_mpl(n=4, R=1, m=6, rotation=0, color_by="angle",
                   cmap="hsv", ax=ax, show=False)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. 段数是单个卍字的 `m` 倍，统一色模式下 `Line2D` 数量线性上涨。
2. `rotation` 弧度。
3. 图案是"旋转叠加"，`m` 大时中心会很密；调 `linewidth` 或 `alpha` 改善观感。

## 组合示例

三层结构叠一张图，直接存盘：

```python
import matplotlib.pyplot as plt
from cprdspy import (n_dots_mpl, connect_mpl, multi_polygon_mpl,
                     draw_dots_mpl, draw_lines_mpl)

fig, ax = plt.subplots(figsize=(6, 6))

# 底层：多层六边形
draw_lines_mpl(multi_polygon_mpl(6, m=4, R=1.0, direction="out"),
               color_by="index", cmap="viridis", linewidth=1.0,
               ax=ax, show=False)

# 上层：外圈点 + 闭合折线
outer = n_dots_mpl(12, R=1.9, rotation=15)
draw_dots_mpl(outer, size=45, color="#EF476F", show=False, ax=ax)
draw_lines_mpl(connect_mpl(outer), color="#EF476F", linewidth=1.2,
               ax=ax, show=False)

ax.set_aspect("equal")
ax.axis("off")
plt.savefig("lines_demo.png", dpi=150, bbox_inches="tight")
plt.show()
```

## 常见坑

1. **`show=True` 是默认值**：`draw_lines` 及 6 个 `draw_*` 包装都会在函数内部 `plt.show()`；多子图/多图层时逐个传 `show=False`。
2. **返回类型随颜色模式变**：统一色 → `list[Line2D]`；颜色列表 / 数值 / `color_by` → `LineCollection`。写通用代码时用 `hasattr(obj, "set_array")` 判断。
3. **角度单位不统一**：`metatron_cube` / `krystal_cube` / `multi_polygon`（透传 `n_dots`）用**度**；`swastika` / `swastika_lines` 用**弧度**。
4. **段数爆炸**：`connect_all`/`metatron_cube`/`krystal_cube` 都是 `O(N²)`，`krystal_cube(6, 3)` 就是 630 段；先降 `m` 再降 `n`。
5. **`multi_polygon` 依赖"每层正好 n 个点"**：自己造点集时别直接喂，用 `connect` 逐层处理。
6. **等比例**：6 个 `draw_*` 内部都设了 `ax.set_aspect("equal", adjustable="box")`，但你若改过 `xlim/ylim`，最好再补一次。

## 相关文档

- [../README.md](../README.md) — matplotlib 后端总览（三套实现对照 / 目录导航）
- [../Dots/README.md](../Dots/README.md) — 点集来源：`n_dots` / `n_dots_array` / `draw_dots`
- [../Circles/README.md](../Circles/README.md) — 圆与椭圆
- [../Arcs/README.md](../Arcs/README.md) — 圆弧
- [../Stars/README.md](../Stars/README.md) — 星形
- [../Waves/README.md](../Waves/README.md) — 波形
- [../Flowers/README.md](../Flowers/README.md) — 花朵
