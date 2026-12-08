# cprdspy/CPR_plotly/Lines — 直线与连点构图（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.connect_points` / `multi_polygon` / `metatron_cube` / `swastika` / `multi_swastika`；另有 `cprdspy.line_n_points`、`cprdspy.line_draw_points`（与 Dots 重名，加 `line_` 前缀区分）
> 子包：`cprdspy.CPR_plotly.Lines.line_config`（绘画函数）与 `cprdspy.CPR_plotly.Lines.line`（旧版，见文末）
> 相关：父目录 [../README.md](../README.md) · 同族：`connect_plt` / `multi_polygon_plt` / `metatron_cube_plt` / `swastika_plt`（CPR_plotly1，返回 trace 列表）、同名的 `_mpl` 版本（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

五类"把点连成线"的构图：任意点集连法（`connect_points`）、多层正多边形（`multi_polygon`）、类梅塔特隆立方体（`metatron_cube`）、卍字螺旋（`swastika` / `multi_swastika`）。
线宽、颜色、透明度、点的大小与形状集中在模块单例 `config`（`LineConfig` 实例）。
注意本目录的 `n_points` / `draw_points` 与 `Dots` 里的同名函数是**两份独立实现**（默认 `marker_size` 是 8 而不是 10），顶层因此分别导出为 `line_n_points` / `line_draw_points` 和 `n_points` / `draw_points`。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import line_n_points, connect_points

pts = line_n_points(6, 1)                        # 圆上 6 个点 -> list[[x, y], ...]
fig = connect_points(pts, mode="closed")         # -> go.Figure（6 条线，围成六边形）
print(type(fig).__name__, len(fig.data))          # Figure 6
fig.update_layout(width=600, height=600, title="CPR polygon")
fig.write_html("polygon.html")
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.connect_points` / `multi_polygon` / `metatron_cube` / `swastika` | 函数 | 本目录独占的名字 |
| `cprdspy.line_n_points` | 函数 | 本目录的 `n_points`（顶层 `n_points` 是 Dots 的） |
| `cprdspy.line_draw_points` | 函数 | 本目录的 `draw_points` |
| `from cprdspy.CPR_plotly.Lines.line_config import connect_points` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Lines import line` | **模块** | 旧版模块 |
| `cprdspy.line_config` | `LineConfig` **实例** | 不是模块 |

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `line_n_points`（内部名 `n_points`） | 一圈 n 个点 | `n, radius, theta=0` | `list[[x, y], ...]` |
| `line_draw_points`（内部名 `draw_points`） | 画点（不连线） | `points, color, size, opacity, symbol, name` | `go.Figure`（1 条 trace） |
| `connect_points` | 按三种模式连线 | `points, mode="all", show_points=False, line_color, point_color, line_width, point_size, opacity, name` | `go.Figure` |
| `multi_polygon` | 多层正多边形 | `n, m, direction="out", alpha=0, theta=0, color, width, opacity` | `go.Figure`（`m*n` 条 trace） |
| `metatron_cube` | 多点两两相连 | `n, m, theta=0, color, width, opacity` | `go.Figure`（`C(n*m, 2)` 条 trace） |
| `swastika` | 卍字（8 射线 + 4 螺旋） | `n, radius=1, theta=0, color, width, opacity, show_points=False` | `go.Figure`（12 条；`n=2` 时 8 条） |
| `multi_swastika` | 旋转叠加多个卍字 | `n, m, radius=1, theta=0, ...` | `go.Figure`（`12*m` 条） |
| `LineConfig` / `config` / `LineError` | 配置类 / 单例 / 异常 | — | — |

## 逐个函数

### `n_points(n, radius, theta=0)` → `line_n_points`

与 Dots 里那份实现相同：起点在正上方（`π/2`），`theta` 是弧度。

```python
from cprdspy import line_n_points

pts = line_n_points(5, 1)
print(len(pts), pts[0])          # 5 [6.1e-17, 1.0]
rot = line_n_points(5, 1, theta=0.6)
print(len(rot))                  # 5
```

### `draw_points(points, color=None, size=None, opacity=None, symbol=None, name=None)` → `line_draw_points`

```python
from cprdspy import line_draw_points, line_n_points

fig = line_draw_points(line_n_points(8, 1), color="#2ca02c", size=6)
print(len(fig.data), fig.data[0].marker.size)   # 1 6
```

不传 `size` 时用 `config.marker_size`（**8**，Dots 是 10）。

### `connect_points(points, mode="all", show_points=False, line_color=None, point_color=None, line_width=None, opacity=None, name=None)`

三种模式，返回值永远是 `go.Figure`，但 trace 数差别很大：

| `mode` | 连法 | `n` 个点时的 trace 数 |
|---|---|---|
| `"all"` | 两两相连 | `C(n, 2) = n(n-1)/2` |
| `"sequence"` | 按顺序连（不闭合） | `n-1` |
| `"closed"` | 首尾相连 | `n` |

```python
from cprdspy import connect_points, line_n_points

pts = line_n_points(5, 1)
print(len(connect_points(pts).data))                              # 10 = C(5,2)
print(len(connect_points(pts, mode="sequence").data))             # 4
print(len(connect_points(pts, mode="closed").data))               # 5
fig = connect_points(pts, mode="closed", show_points=True,
                     line_color="#1f77b4", point_color="red", point_size=10)
print(len(fig.data))                                              # 6（多一条点 trace）
```

- **`mode="all"` 会爆 trace**：12 个点 = 66 条 trace，20 个点 = 190 条；每点都要连时先想清楚 HTML 体积。
- 每条边一条独立 trace，不传 `name` 时 legend 名为 `"Line"`；传了 `name` 会变成 `"<name> Line i-j"`，legend 会很长。
- `opacity` 只有一个，同时作用于线与点。

### `multi_polygon(n, m, direction="out", alpha=0, theta=0, color=None, width=None, opacity=None)`

`m` 层正 `n` 边形，每层半径 `cos(π/n)**(±i)`，第 `i` 层再旋转 `alpha + i*(π/n + theta)`。

```python
from cprdspy import multi_polygon

fig = multi_polygon(5, 3)                              # 5 边 × 3 层 = 15 条
print(len(fig.data))                                    # 15
fig_in = multi_polygon(6, 4, direction="in", alpha=0.2, theta=0.05, color="#ff7f0e")
print(len(fig_in.data))                                 # 24
```

- `direction` 只有 `"in"` / `"out"`，没有 `"both"`（传 `"both"` 会被当成 `"out"`）。
- 每层内部先调 `connect_points(mode="closed")` 再 `add_traces`，所以单层正好 `n` 条。

### `metatron_cube(n, m, theta=0, color=None, width=None, opacity=None)`

把 `m` 层、每层 `n` 个点（半径 1, 2, …, m）合成一个点集，然后 `mode="all"` 两两相连。

```python
from cprdspy import metatron_cube

fig = metatron_cube(6, 2)          # 12 个点 -> 66 条线
print(len(fig.data))                # 66
small = metatron_cube(4, 2)        # 8 个点 -> 28 条
print(len(small.data))              # 28
```

- 点数 = `n*m`，trace 数 = `C(n*m, 2)`，增长是平方级；`n=8, m=3` 就有 276 条。
- 这里是**圆上均分**的点，不是立方体顶点——名字是历史遗留。

### `swastika(n, radius=1, theta=0, color=None, width=None, opacity=None, show_points=False)`

`n` 是每条螺旋上的采样点数，射线长度由 `sqrt(2)**(n-3)` 与 `sqrt(2)**(n-2)` 决定。

```python
from cprdspy import swastika

fig = swastika(3)                                  # 8 条射线 + 4 条螺旋 = 12
print(len(fig.data))                                # 12
fig2 = swastika(4, radius=1.5, theta=0.4, color="#d62728", width=3)
print(len(fig2.data))                               # 12
print(len(swastika(3, show_points=True).data))      # 16（多 4 条点 trace）
```

- `n=2` 是特殊分支：只画 4 条射线 + 4 条螺旋 = 8 条 trace。
- `n` 增大时射线按 `√2` 的幂增长，`n=10` 时坐标能到 `2**3.5≈11`，视图会被拉得很远；想保持比例就调大 `radius` 或改用 `multi_polygon`。
- `n=1` 也能跑（12 条 trace），但几何退化成一小段，没有实用价值。

### `multi_swastika(n, m, radius=1, theta=0, color=None, width=None, opacity=None, show_points=False)`

把 `swastika` 画 `m` 次，每次相位加 `π/m` 再叠加。

```python
from cprdspy import multi_swastika

fig = multi_swastika(3, 2)             # 12 * 2 = 24 条
print(len(fig.data))                    # 24
```

### `LineConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `num_points` | `10000` | ⚠️ 死属性：本模块没有任何函数读它（取点靠 `n` 参数） |
| `default_color` | `"#1f77b4"` | 线/点的默认颜色 |
| `line_width` | `2` | 线宽兜底 |
| `opacity` | `1.0` | 透明度兜底 |
| `marker_size` | `8` | `line_draw_points` 的点大小 |
| `marker_symbol` | `"circle"` | 点形状 |
| `marker_line_width` | `1` | 点描边宽度 |
| `marker_line_color` | `"#444"` | 点描边颜色 |

```python
from cprdspy import line_config, connect_points, line_n_points

line_config.marker_size = 16
line_config.line_width = 4
fig = connect_points(line_n_points(6, 1), mode="closed", show_points=True)
print(fig.data[-1].marker.size, fig.data[0].line.width)   # 16 4
line_config.marker_size = 8
line_config.line_width = 2
```

## 改 config 会不会影响已经画好的图？

不会。所有值在调用时写进 trace 的 `line` / `marker`，已有 `Figure` 不会跟着变。

```python
from cprdspy import line_config, multi_polygon

a = multi_polygon(5, 2)
line_config.default_color = "#ff0000"
b = multi_polygon(5, 2)
print(a.data[0].line.color, b.data[0].line.color)   # #1f77b4 #ff0000
line_config.default_color = "#1f77b4"
```

## plotly 收尾语法

函数返回 `go.Figure`；要合并，用 `.data` 重组 `go.Figure(data=...)`：

```python
import plotly.graph_objects as go
from cprdspy import connect_points, line_n_points, multi_polygon

outer = connect_points(line_n_points(8, 1), mode="closed", line_color="#1f77b4")
inner = multi_polygon(4, 2, color="#ff7f0e")

fig = go.Figure(data=list(outer.data) + list(inner.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=False,          # 线太多，图例反而碍事
    title="多边形 + 多重多边形",
)
fig.write_html("lines.html")
print(len(fig.data))   # 8 + 8 = 16
```

```python
# doc-skip
from cprdspy import metatron_cube

fig = metatron_cube(6, 2)
fig.show()                                   # 浏览器交互
fig.write_image("metatron.png", scale=2)     # 需要额外 pip install kaleido
```

## 常见坑

1. `mode="all"`（以及 `metatron_cube`）的 trace 数是平方级，容易把浏览器拖死。
2. `multi_polygon` 的 `direction` 只有 `"in"` / `"out"`，没有 `"both"`。
3. 旧式单字母颜色（`"b"`/`"g"`/`"r"`）在 plotly 6 非法；`color=` 要写全名或十六进制。
4. `layer` 的图例名（`"Layer 1"`、`"Ray 1"`…）默认打开 legend，`m` 大时要 `showlegend=False`。
5. 本目录的 `n_points` 与 Dots 的同名函数互不影响，顶层请用 `line_n_points` 明确区分。
6. `swastika` 的 `n` 不是"边数"，是每条螺旋的采样点数；`n` 越大图形越大，不是越密。

## 旧版 `line.py`（无 config）

老实现，函数名与 config 版大量重名但参数顺序不同（`color` 在 `points` 之后、无关键字名），默认色是 `"b"`（plotly 6 非法）。

| 旧版函数 | 返回 | 备注 |
|---|---|---|
| `swastika(N, R=1, theta=0)` | `list[(x, y), ...]` | **只算点**，不画图 |
| `draw_swastika_plotly(N, R=1, theta=0, color="blue")` | `go.Figure` | 默认色合法 |
| `draw_swastika(n, R, theta=0, color="b")` / `draw_swastikas(n, R, m, color="b", theta=0)` | `go.Figure` | 默认色 `"b"` → `ValueError` |
| `connect(points, color="g")` / `connect_all` / `connect_in_order` / `connect_with_points` / `connect_all_with_points` | `go.Figure` | 对应 config 版的 `sequence` / `all` |
| `multi_polygon(n, m, color="b", alpha=0, theta=0)` | `go.Figure` | 默认色非法 |
| `connect_like_metatron(n, m, color="b", theta=0)` | `go.Figure` | 对应 `metatron_cube` |
| `n_points(N, R, theta=0)` 等取点函数 | 坐标列表 | 与 Dots 旧版同名同实现 |

```python
from cprdspy.CPR_plotly.Lines.line import connect

fig = connect([(0, 0), (1, 0), (1, 1), (0, 1)], color="#1f77b4")   # 必须显式给合法颜色
print(len(fig.data))    # 4
```

**结论**：新代码用 `line_config` 版；旧版只在维护老脚本时用，且要显式传颜色。

## 相关文档

- 父目录：[../README.md](../README.md)
- 点阵（先取点再连线）：[../Dots/README.md](../Dots/README.md) · 星形/多边形组合：[../Stars/README.md](../Stars/README.md)
