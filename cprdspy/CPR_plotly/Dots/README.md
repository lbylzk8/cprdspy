# cprdspy/CPR_plotly/Dots — 点阵（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.n_points`、`n_points_array`、`n_points_array_inner`、`n_points_array_outer`、`n_points_array_rotate`、`n_points_array_inner_rotate`、`n_points_array_outer_rotate`、`draw_points`、`draw_n_points_array`、`draw_n_points_array_inner`、`draw_n_points_array_outer`、`colorful_dots`
> 子包：`cprdspy.CPR_plotly.Dots.dot_config`（绘画函数）与 `cprdspy.CPR_plotly.Dots.dot`（旧版，见文末）
> 相关：父目录 [../README.md](../README.md) · 同族：`n_dots_plt` / `draw_dots_plt`（CPR_plotly1，返回 trace 列表）、`n_dots_mpl` / `draw_dots_mpl`（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

点阵 = "圆上均匀取 n 个点，再按圈叠 m 层"。目录里两类函数分工严格：

- `n_points*` 系列**只算坐标**，返回 `list[[x, y], ...]`，不碰 plotly；
- `draw_*` 系列**只画图**，接收点列表或 `n/m` 参数，返回 `go.Figure`。

点的大小、颜色、透明度、标记形状、描边全部集中在模块单例 `config`（`DotConfig` 实例）。`Lines` 里的 `n_points` 是另一份同签名实现（顶层叫 `line_n_points`），两者不要混用。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import n_points, draw_points

pts = n_points(12, 1)                      # 半径 1 的圆上 12 个点 -> list[[x, y], ...]
print(type(pts).__name__, len(pts), type(pts[0]).__name__)   # list 12 list

fig = draw_points(pts)                     # -> go.Figure（1 条 markers trace）
print(type(fig).__name__, len(fig.data))   # Figure 1
fig.update_layout(width=600, height=600, title="CPR dots")
fig.write_html("dots.html")
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.n_points` | 函数（**本目录**版本） | 顶层 `n_points` 属于 Dots；Lines 的同名函数叫 `line_n_points` |
| `from cprdspy import draw_n_points_array` | 函数 | 常用 |
| `from cprdspy.CPR_plotly.Dots.dot_config import n_points` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Dots import dot` | **模块** | 旧版模块，函数在 `dot.n_points` 等 |
| `cprdspy.dot_config` | `DotConfig` **实例** | 不是模块 |

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `n_points` | 一圈 n 个点 | `n, radius, theta=0` | `list[[x, y], ...]`（长度 `n`） |
| `draw_points` | 画任意点列表 | `points, color, size, opacity, symbol, name` | `go.Figure`（1 条 trace） |
| `n_points_array` | 多层点阵坐标 | `n, m, direction="both", theta=0` | `list[[x, y], ...]` |
| `n_points_array_inner` / `_outer` | 只向内 / 只向外 | `n, m, theta=0` | 同上 |
| `n_points_array_rotate` | 多层 + 整体旋转 | `n, m, direction, alpha=0, theta=0` | 同上 |
| `n_points_array_inner_rotate` / `_outer_rotate` | 向内 / 向外 + 旋转 | `n, m, alpha=0, theta=0` | 同上 |
| `draw_n_points_array` | 画多层点阵 | `n, m, direction, theta, color, size, opacity, symbol, name` | `go.Figure`（`m` 或 `2m` 条 trace） |
| `draw_n_points_array_inner` / `_outer` | 只画内 / 只画外 | `n, m, theta=0, color, size, ...` | `go.Figure`（`m` 条 trace） |
| `colorful_dots` | 每个点单独配色 | `points, colors, size, opacity, symbol` | `go.Figure`（每点 1 条 trace） |
| `DotConfig` / `config` / `DotError` | 配置类 / 单例 / 异常 | — | — |

## 逐个函数

### `n_points(n, radius, theta=0)`

```python
from cprdspy import n_points

pts = n_points(4, 1)
print(len(pts), pts[0])            # 4 [6.1e-17, 1.0]  —— 第一个点在正上方
rot = n_points(4, 1, theta=0.7854)  # theta 是弧度，转 45°
print(len(rot))                     # 4
```

- 起始角固定为 `π/2`（正上方），再叠加 `theta`（**弧度**）。
- `n <= 0` 抛 `DotError`；`radius < 0` 抛 `DotError`；`radius=0` 合法（n 个点全在原点）。
- 结果元素是 `list`，里面是 `numpy.float64`；喂给 `plotly` 没问题，喂给 `json.dumps` 会报错。

### `draw_points(points, color=None, size=None, opacity=None, symbol=None, name=None)`

```python
from cprdspy import n_points, draw_points

fig = draw_points(n_points(6, 1), color="tomato", size=14, symbol="diamond", name="六边形")
print(len(fig.data), fig.data[0].mode, fig.data[0].marker.size)   # 1 markers 14
```

- 只吃 `[[x, y], ...]`；传 `(x, y)` 两个数组会画错。
- `size` 是像素直径；`symbol` 用 plotly 的符号名（`"circle"`、`"diamond"`、`"cross"`、`"star"` 等）。
- `config.marker_line_width` / `marker_line_color` 没有函数参数可以覆盖，只能改 `config`。

### `n_points_array(n, m, direction="both", theta=0)`

`m` 层，每层半径按 `cos(π/n)**i` 收缩（`"in"`）或放大（`"out"`），并把所有层的点拼成一个长列表。

```python
from cprdspy import n_points_array

both = n_points_array(6, 3)                        # 6 层 = 3 内 + 3 外
print(len(both))                                    # 36
print(len(n_points_array(6, 3, direction="in")))    # 18
print(len(n_points_array(6, 3, direction="out")))   # 18
```

- `direction="both"` 时第 0 层在内外各出现一次（半径都是 1），点会重复。
- 返回列表是**扁平**的：`m*n` 个点，不分组，`draw_points` 画出来只有一种颜色。

### `n_points_array_inner` / `n_points_array_outer`

```python
from cprdspy import n_points_array_inner, n_points_array_outer

print(len(n_points_array_inner(6, 2)))   # 12
print(len(n_points_array_outer(6, 2)))   # 12
```

- 签名是 `(*args, **kwargs)`，内部已固定 `direction`；**再传 `direction=` 会 `TypeError: got multiple values for keyword argument 'direction'`**（不是 `DotError`）。

### `n_points_array_rotate(n, m, direction="both", alpha=0, theta=0)`

比 `n_points_array` 多一个整体旋转 `alpha`（弧度，加到每层相位上）。

```python
from cprdspy import n_points_array_rotate

pts = n_points_array_rotate(6, 3, alpha=0.3)
print(len(pts))                                      # 36
rot_in = n_points_array_rotate(6, 2, direction="in", alpha=0.3, theta=0.1)
print(len(rot_in))                                   # 12
```

### `draw_n_points_array(n, m, direction="both", theta=0, color=None, size=None, opacity=None, symbol=None, name=None)`

每层一条 trace，图例名是 `Inner 1..m` / `Outer 1..m`（给了 `name` 就加前缀）。

```python
from cprdspy import draw_n_points_array

fig = draw_n_points_array(6, 3)                    # 6 条 trace
print(len(fig.data), fig.data[0].name)             # 6 Inner 1
fig_in = draw_n_points_array(6, 3, direction="in", color="#2ca02c", size=8)
print(len(fig_in.data))                            # 3
```

- `direction="both"` 时 trace 顺序是"先全部 Inner，再全部 Outer"。
- 想按层上色得自己调 `color` 逐层画，或者用 `colorful_dots`。

### `draw_n_points_array_inner` / `draw_n_points_array_outer`

```python
from cprdspy import draw_n_points_array_inner

fig = draw_n_points_array_inner(8, 4, color="#ff7f0e")
print(len(fig.data))    # 4
```

同样**不要再传 `direction=`**。

### `colorful_dots(points, colors, size=None, opacity=None, symbol=None)`

每个点一条 `go.Scatter`，颜色来自 `colors[i]`。

```python
from cprdspy import n_points, colorful_dots

pts = n_points(5, 1)
fig = colorful_dots(pts, ["#e41a1c", "#377eb8", "#4daf4a", "#984ea3", "#ff7f00"], size=16)
print(len(fig.data), fig.data[0].name)             # 5 Dot 1
```

- `len(colors) < len(points)` 抛 `DotError: Not enough colors provided. Need 5, got 3`。
- `colors` 必须是**合法 CSS 颜色**：`"r"`/`"g"`/`"b"` 这种单字母在 plotly 6 里会 `ValueError`，要用 `"red"`/`"green"`/`"blue"` 或十六进制。
- trace 数等于点数，几百个点就会让图变卡、HTML 变大。

### `DotConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `default_size` | `10` | 没给 `size` 时的点直径 |
| `default_color` | `"#1f77b4"` | 没给 `color` 时用它 |
| `opacity` | `1.0` | 没给 `opacity` 时用它 |
| `marker_symbol` | `"circle"` | 没给 `symbol` 时用它 |
| `marker_line_width` | `1` | 点的描边宽度（无函数参数） |
| `marker_line_color` | `"#444"` | 点的描边颜色（无函数参数） |

```python
from cprdspy import dot_config, n_points, draw_points

dot_config.default_size = 18
dot_config.marker_symbol = "square"
fig = draw_points(n_points(8, 1))
print(fig.data[0].marker.symbol, fig.data[0].marker.size)   # square 18
dot_config.default_size = 10
dot_config.marker_symbol = "circle"
```

## 改 config 会不会影响已经画好的图？

不会。`draw_*` / `colorful_dots` 在调用时把 `config` 的值写进 `marker`，已有 `Figure` 不变。

```python
from cprdspy import dot_config, draw_points, n_points

pts = n_points(6, 1)
a = draw_points(pts)
dot_config.opacity = 0.4
b = draw_points(pts)
print(a.data[0].marker.opacity, b.data[0].marker.opacity)   # 1 0.4
dot_config.opacity = 1.0
```

注意 `size or config.default_size` 这类写法：`size=0` 会被当成"没传"。

## plotly 收尾语法

`n_points*` 返回的是**坐标列表**，`draw_*` 返回的是 **`go.Figure`**；要把两批点合成一张图，用 `.data` 拼：

```python
import plotly.graph_objects as go
from cprdspy import draw_n_points_array, draw_points, n_points

rings = draw_n_points_array(6, 2, color="#1f77b4")
center = draw_points(n_points(1, 0.15), color="#ff7f0e", size=20)

fig = go.Figure(data=list(rings.data) + list(center.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    title="点阵 + 中心点",
)
fig.write_html("dot_array.html")
print(len(fig.data))   # 5
```

```python
# doc-skip
from cprdspy import draw_n_points_array

fig = draw_n_points_array(8, 4)
fig.show()                                   # 浏览器交互
fig.write_image("dots.png", scale=2)         # 需要额外 pip install kaleido
```

## 常见坑

1. `n_points` 与 `cprdspy.line_n_points` 是两份实现：前者属于 Dots（`radius` 起步 1），后者属于 Lines，`theta`/`radius` 语义相同但代码互不影响。
2. `n_points_array_inner(direction=...)` → `TypeError`，因为这些别名函数签名是 `*args, **kwargs`。
3. `theta`/`alpha` 都是**弧度**，没有 `use_degree` 开关。
4. `direction="both"` 会让第 0 层重复出现，点数/trace 数是 `2m` 而不是 `m`。
5. 单字母颜色（`"b"`）在 plotly 6 里非法，`colorful_dots` 和 `color=` 都要写完整色名。
6. `config.num_points` 不属于点阵——`DotConfig` 里根本没有这个属性，别去找。
7. 点的 `size` 是像素，不是数据坐标；放大画布不会让点变大。

## 旧版 `dot.py`（无 config）

没有 `*Config`，函数名与 config 版高度重名但参数不同，且默认色是 `"b"`（plotly 6 非法），颜色/大小只能靠位置参数传。

| 旧版函数 | 返回 | 备注 |
|---|---|---|
| `n_points(N, R, theta=0)` | `list[[x, y], ...]` | 参数名是大写 `N`/`R` |
| `n_points_array` / `_inner` / `_outer` / `_inner_rotate` / `_outer_rotate` | 坐标列表 | 无需 `direction` 参数，按函数名分方向 |
| `draw_points(points, colorp="b", size=10)` | `go.Figure` | 默认色 `"b"` → **`ValueError`**，必须显式 `colorp="green"` |
| `draw_n_points_array(n, m, theta=0, color="b", size=10)` | `go.Figure` | 同上，每层一条 trace |
| `draw_n_points_array_outer` / `_inner` | `go.Figure` | 同上 |

```python
from cprdspy.CPR_plotly.Dots.dot import n_points as legacy_n_points, draw_points as legacy_draw

pts = legacy_n_points(6, 1)                       # 旧版：N, R
fig = legacy_draw(pts, colorp="green")            # 不给 colorp 会 ValueError
print(len(pts), len(fig.data))                    # 6 6  —— 注意：这里是每点一条 trace
```

旧版 `draw_points` 每个点一条 trace（config 版是全部点一条 trace），行为不同，别指望能互换。

**结论**：新代码用 `dot_config` 版；旧版只为兼容老脚本存在。

## 相关文档

- 父目录：[../README.md](../README.md)
- 线（把点连起来）：[../Lines/README.md](../Lines/README.md) · 花（花瓣顶点也是这套取点思路）：[../Flowers/README.md](../Flowers/README.md)
