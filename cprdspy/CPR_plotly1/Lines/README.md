# cprdspy/CPR_plotly1/Lines — 折线容器与多边形/立方体连线

> 顶层别名：`cprdspy.Lines_plt`、`connect_plt`、`connect_all_plt`、`multi_polygon_plt`、`metatron_cube_plt`、`krystal_cube_plt`、`swastika_plt`、`swastika_lines_plt`、`draw_*_plt`（共 14 个）
> 子包：`cprdspy.CPR_plotly1.Lines.line` · 相关：[../README.md](../README.md)

## 这个目录提供什么

两层 API：

1. **生成器**：`connect` / `connect_all` / `multi_polygon` / `metatron_cube` / `krystal_cube` / `swastika` / `swastika_lines`
   返回 `Lines`（线段容器）或 `Dots`（点容器），**都不是 trace**；
2. **渲染器**：`draw_lines` 把 `Lines` 变成 `list[go.Scatter]`——**每一段线一条 trace**；
   `draw_multi_polygon` / `draw_metatron_cube` / `draw_krystal_cube` / `draw_swastika(s)` 是"生成 + 渲染"的便捷封装。

所以典型链路是：`n_dots(...) → connect(...) → draw_lines(...) → go.Figure(data=traces)`。
跳过 `draw_lines` 直接 `go.Figure(data=connect(...))` 只会得到 `Lines` 容器的报错/空图，不会画出线。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import n_dots_plt, connect_plt, draw_lines_plt

lines = connect_plt(n_dots_plt(8), closed=True)      # 1a) Lines 容器（8 段）
traces = draw_lines_plt(lines, color="#1f77b4", line_width=2)  # 1b) list[Scatter]，8 条
fig = go.Figure(data=traces)                         # 2) 装进 Figure —— 否则没有图
fig.update_layout(                                   # 3) 版式
    width=600, height=600,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR lines",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)      # 4) 等比例，否则八边形会被拉扁
fig.show()                                           # 5) 浏览器交互
fig.write_html("lines.html")                         # 6) 离线分享
# fig.write_image("lines.png", scale=2)              # 需要 pip install kaleido
```

- `draw_lines` 默认给**每一段**建一条 `Scatter`，所以"8 段线"就是 8 条 trace；
  想只留一条 trace 可以自己用 `None` 分隔点后拼成单条 `go.Scatter`；
- 第 4 步不能省：Plotly 默认绘图区是横向的，正多边形不加 `scaleanchor` 会被压扁。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import draw_lines_plt, connect_plt` | 推荐 |
| `from cprdspy.CPR_plotly1 import draw_lines_plotly` | family 根 |
| `from cprdspy.CPR_plotly1.Lines import draw_lines` | 子包属性 |
| `from cprdspy.CPR_plotly1.Lines.line import draw_lines` | 模块路径（文件名 `line.py`） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 / 类 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `Lines` | 线段容器，支持 `+`、`sum()` | `segments` | `Lines` 实例 |
| `connect` | 按顺序连接点（默认闭合） | `dots`,`closed` | **`Lines`**（N 段） |
| `connect_all` | 两点之间全连接 | `dots` | **`Lines`**（C(N,2) 段） |
| `multi_polygon` | 多层正 n 边形 | `n`,`m`,`R`,`shape`,`direction` | **`Lines`**，默认 36 段 |
| `metatron_cube` | 多层圆上 n 等分点全连接 | `n`,`m`,`rotation` | **`Lines`**，默认 153 段 |
| `krystal_cube` | 点阵全连接 | `n`,`m`,`R`,`d_rotation` | **`Lines`**，默认 630 段 |
| `swastika` | 卍字螺旋**点** | `n`,`R`,`rotation`（弧度） | **`Dots`** |
| `swastika_lines` | 卍字图案**线** | `n`,`R`,`rotation`（弧度） | **`Lines`**，默认 16 段 |
| `draw_lines` | 渲染线段集合 | `lines`,`color`,`line_width`,`color_by` | `list[Scatter]`，每段 1 条 |
| `draw_multi_polygon` | `multi_polygon` + `draw_lines` | 上两者参数并集 | `list[Scatter]`，默认 36 条 |
| `draw_metatron_cube` | `metatron_cube` + `draw_lines` | 上两者参数并集 | `list[Scatter]`，默认 153 条 |
| `draw_krystal_cube` | `krystal_cube` + `draw_lines` | 上两者参数并集 | `list[Scatter]`，默认 630 条 |
| `draw_swastika` | `swastika_lines` + `draw_lines` | `n`,`R`,`rotation` | `list[Scatter]`，默认 16 条 |
| `draw_swastikas` | 多个旋转卍字 | `n`,`R`,`m` | `list[Scatter]`，默认 64 条 |

## 逐个函数

### `Lines(segments=None)`

```python
from cprdspy import Lines_plt, n_dots_plt, connect_plt

L = connect_plt(n_dots_plt(6), closed=True)
print(repr(L), len(L))                 # Lines(n=6) 6
M = Lines_plt().add_segment([0, 1], [0, 1]).add_segment([1, 2], [0, 1])
print(repr(M), len(M.segments[0]))     # Lines(n=2) 2
```

- `segments` 是 `[(x_array, y_array), ...]`，每段至少 2 个点；
- `+` 拼接两个 `Lines`（`L1 + L2`），`sum([...])` 也可用；
- 没有 `.x/.y` 聚合属性，需要自己遍历 `segments`。

### `connect(dots, closed=True)`

```python
from cprdspy import n_dots_plt, connect_plt

L = connect_plt(n_dots_plt(6), closed=True)
print(len(L))                                   # 6（闭合成六边形）
print(len(connect_plt(n_dots_plt(6), closed=False)))   # 5
```

- `dots` 可以是 `Dots` 或 `(N,2)` 数组；
- `closed=True` 会额外把最后一个点连回第一个点；
- `n=2, closed=True` 会把同一条线段正反各加一次（2 段重复），一般无影响但会多耗一条 trace。

### `connect_all(dots)`

```python
from cprdspy import n_dots_plt, connect_all_plt

L = connect_all_plt(n_dots_plt(5))
print(len(L))   # C(5,2) = 10
```

- 点数一多就爆炸：20 个点就是 190 段、190 条 trace；
- 与 `closed` 无关，永远两两相连。

### `multi_polygon(n=6, m=3, R=1, ..., direction="both")`

```python
from cprdspy import multi_polygon_plt

L = multi_polygon_plt(n=6, m=2, R=1, direction="both")
print(len(L))   # 4 层 × 6 段 = 24
```

- 内部先 `n_dots_array` 分层取点，再按每 `n` 个点切成一个闭合多边形；
- `direction="both"` 时层数是 `2m`，所以段数是 `2m*n`；
- `shape`/`a`/`b`/`p`/`q` 会透传给 `n_dots_array`。

### `metatron_cube(n=6, m=3, rotation=0, center=(0, 0))`

```python
from cprdspy import metatron_cube_plt

L = metatron_cube_plt(n=6, m=2)
print(len(L))   # 12 个点两两相连 = 66
```

- 层半径是 `1..m`（不是从 0 开始），`n=6, m=3` 共 18 个点，两两全连就是 153 条；
  线非常密，调小 `n`/`m` 更清爽；
- `rotation` 是**度**（透传给 `n_dots`）。

### `krystal_cube(n=6, m=3, R=1, ..., d_rotation=None)`

```python
from cprdspy import krystal_cube_plt

print(len(krystal_cube_plt(n=6, m=2)))   # 24 点全连接 = 276
print(len(krystal_cube_plt()))           # 默认 36 点全连接 = 630
```

- `d_rotation=None` 时自动取 `180/n`（度），让相邻层错开；
- 630 条 trace 的 HTML 会比较大，调小 `n`/`m` 或改用 `multi_polygon` 更轻。

### `swastika(n=3, R=1, rotation=0)` 与 `swastika_lines(...)`

```python
from cprdspy import swastika_plt, swastika_lines_plt

d = swastika_plt(n=3)          # Dots，注意是点不是线
print(type(d).__name__, len(d))          # Dots 3
L = swastika_lines_plt(n=3)
print(type(L).__name__, len(L))          # Lines 16
```

- **`swastika` 返回 `Dots`**，`swastika_lines` 才返回 `Lines`；名字很像，返回类型不同；
- 两者的 `rotation` 单位都是**弧度**（内部用 `np.cos/sin` 直接算），这是本目录里唯一按弧度的族；
- `n=2` 走特殊分支（4 条中心辐射线），`n` 为奇数/偶数分支也不同，但最终都会补 4 条螺旋臂。

### `draw_lines(lines, color="green", alpha=1, line_width=1, color_by=None, cmap=None, ...)`

```python
from cprdspy import n_dots_plt, connect_plt, draw_lines_plt

L = connect_plt(n_dots_plt(6))
traces = draw_lines_plt(L, color="green", line_width=2, label="hexagon")
print(len(traces), traces[0].name, traces[0].showlegend, traces[1].showlegend)  # 6 hexagon True False
```

- 每段一条 trace；`label`/`name` 只让**第一条**显示图例，避免 6 条重复图例；
- `color` 三种用法：颜色字符串（统一）、颜色字符串列表（逐段循环取色）、数值列表（映射 colorscale）；
- 空 `Lines` 返回 `[]`，不会报错，但 `go.Figure(data=[])` 是空图；
- 逐段颜色列表会按 `i % len(color)` 循环，长度不必等于段数。

> **实测坑（重要）**：数值型 `color`（逐段数值）以及 `color_by="angle"/"length"/...` 目前在
> matplotlib ≥ 3.9 下会直接崩：`AttributeError: module 'matplotlib.cm' has no attribute 'get_cmap'`
> （本机 matplotlib 3.11.1，`cm.get_cmap` 已被移除）。
> 想要渐变请自己算好十六进制颜色，再用"颜色字符串列表"传入：

```python
import matplotlib
from cprdspy import n_dots_plt, connect_plt, draw_lines_plt

L = connect_plt(n_dots_plt(6))
n = len(L)
colors = [matplotlib.colors.to_hex(matplotlib.colormaps["plasma"](i / (n - 1))) for i in range(n)]
traces = draw_lines_plt(L, color=colors, line_width=3)
print(len(traces), colors[0])   # 6 #0d0887
```

### `draw_multi_polygon(...)` / `draw_metatron_cube(...)` / `draw_krystal_cube(...)`

```python
from cprdspy import draw_multi_polygon_plt, draw_metatron_cube_plt, draw_krystal_cube_plt

print(len(draw_multi_polygon_plt(n=6, m=2)))     # 24
print(len(draw_metatron_cube_plt(n=6, m=2)))     # 66
print(len(draw_krystal_cube_plt(n=6, m=2)))      # 276
```

- 都是"生成 + `draw_lines`"的薄封装，参数是两边并集；
- `draw_krystal_cube` 的默认 `direction="both"` 会翻倍点数，注意 trace 数增长很快；
- `color_by` 在这些封装里同样受上面的 matplotlib 问题影响，建议只用颜色字符串。

### `draw_swastika(...)` / `draw_swastikas(...)`

```python
from cprdspy import draw_swastika_plt, draw_swastikas_plt

print(len(draw_swastika_plt(n=3)))    # 16
print(len(draw_swastikas_plt(n=3, m=4)))   # 64
```

- `draw_swastika` 画的是 `swastika_lines` 的线，不是 `swastika` 的点；
- `draw_swastikas` 用 `i*pi/m` 旋转（弧度），`m` 个图案共 `m*16` 条 trace。

## 组合示例：六边形 + 全连接 + 卍字

```python
import plotly.graph_objects as go
from cprdspy import (
    n_dots_plt, connect_plt, connect_all_plt,
    draw_lines_plt, draw_swastika_plt,
)

dots = n_dots_plt(6, R=1)
traces = []
traces += draw_lines_plt(connect_plt(dots), color="#1f77b4", line_width=2)
traces += draw_lines_plt(connect_all_plt(dots), color="#dddddd", line_width=1)
traces += draw_swastika_plt(n=3, R=0.35, color="#d62728")

fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white", title="Lines combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("lines_combo.html")
```

## 常见坑

- **生成器不画图**：`connect`/`connect_all`/`multi_polygon`/`metatron_cube`/`krystal_cube`/
  `swastika_lines` 返回 `Lines`（`swastika` 返回 `Dots`），必须再 `draw_lines`，再 `go.Figure`；
- **`draw_lines` 是"一段一 trace"**：段数就是 trace 数，大图案会显著变慢、HTML 变大；
- **渐变 `color_by` / 数值 `color` 当前会崩**（`matplotlib.cm.get_cmap` 已移除），用颜色字符串列表绕过；
- **`swastika` 的 `rotation` 是弧度**，而 `multi_polygon`/`metatron_cube`/`krystal_cube` 的 `rotation` 是度；
- **`swastika` ≠ `swastika_lines`**：前者点、后者线，`draw_swastika` 用的是后者；
- **`metatron_cube` 线很密**：`n=6, m=3` 就是 18 点全连接（153 条），调小参数更清爽；
- **traces 可复用**：`fig.add_traces(other_traces)` 可把多组线段叠到同一张图，不会消耗 traces；
- **不装 Figure 就没有图**；`show()` 要浏览器，`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Dots](../Dots/README.md) —— 点集容器与点阵
- [Circles](../Circles/README.md) —— 圆与同心圆
