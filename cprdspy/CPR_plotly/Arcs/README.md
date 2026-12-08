# cprdspy/CPR_plotly/Arcs — 圆弧（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.arc` / `cprdspy.arc_inverse` / `cprdspy.arc_degree` / `cprdspy.arc_degree_inverse`
> 子包：`cprdspy.CPR_plotly.Arcs.arc_config`（绘画函数）与 `cprdspy.CPR_plotly.Arcs.arc`（旧版，见文末）
> 相关：父目录 [../README.md](../README.md) · 同族：`arc_plt`（CPR_plotly1，返回 trace 列表）、`arc_mpl`（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

四个"一次性出图"的函数：给圆心 + 两个端点（或圆心 + 半径 + 两个角度），直接返回一个**已经配好等比例坐标轴的 `go.Figure`**。
所有描边参数（颜色、线宽、虚线、透明度、采样点数）集中在模块级单例 `config`（`ArcConfig` 实例）里，函数参数留空时取 `config` 的值。
这是整个 `CPR_plotly` 家族唯一带**主题系统**（6 套配色）的模块，`Flowers` 的花瓣也是靠这里的 `arc_degree` 画出来的。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import arc_degree          # 顶层别名，无后缀

fig = arc_degree((0, 0), 1, 0, 1.5708)  # center, radius, angle1, angle2（弧度）
print(type(fig).__name__, len(fig.data))  # Figure 1
fig.update_layout(width=600, height=600, title="CPR arc")
fig.write_html("arc.html")              # 离线可分享的 HTML
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.arc` | 函数 | 推荐；就是 config 版的 `arc` |
| `from cprdspy import arc_degree` | 函数 | 同上，最常用 |
| `from cprdspy.CPR_plotly.Arcs.arc_config import arc` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Arcs import arc` | **模块** | 陷阱：`arc.py` 与函数同名，拿到的是 module |
| `from cprdspy.CPR_plotly.Arcs.arc import arc` | 函数（旧版） | 旧实现，默认色 `"b"` 在 plotly 6 里非法 |

`cprdspy.CPR_plotly.Arcs` 的 `__init__.py` 是空文件，所以子包里没有聚合导入，只有 `*_config` 与旧 `*.py` 两个来源。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `arc` | 由两个端点确定顺时针弧 | `center, point1, point2, color, width, dash, opacity, label, animate` | `go.Figure`（1 条 trace），失败返回 `None` |
| `arc_inverse` | 同上，逆时针 | 同上 | 同上 |
| `arc_degree` | 由角度确定顺时针弧 | `center, radius, angle1, angle2, ...` | `go.Figure`；`angle1 >= angle2` 时返回 `None` |
| `arc_degree_inverse` | 同上，逆时针 | 同上 | `go.Figure` |
| `ArcConfig` | 配置类 | 属性见下节 | 实例 |
| `ArcError` | 异常类 | — | — |
| `config` | 全局单例 `ArcConfig()` | — | 实例 |

## 逐个函数

### `arc(center, point1, point2, color="blue", width=2, dash=None, opacity=1.0, label=None, animate=False)`

圆心 + 两点，**顺时针**从 `point1` 走到 `point2`；半径取 `|point1 - center|`（`point2` 只用来定方向）。

```python
from cprdspy import arc

fig = arc((0, 0), (1, 0), (0, 1))                      # 第 4 象限那半圈
fig2 = arc((0, 0), (1, 0), (0, 1), color="tomato",
           width=4, dash="dash", opacity=0.6, label="A→B")
print(len(fig.data), len(fig2.data))                   # 1 1
```

- `label="..."` 会在弧中点加一个带箭头的 `annotation`，不会多出 trace。
- `animate=True` 会塞进约 31 帧 `frames` 和一个 "Play" 按钮，HTML 体积会明显变大。
- `point1`/`point2` 与圆心重合时**不抛异常**：往 stdout 打一行 `Error drawing arc: ...` 后返回 `None`。

### `arc_inverse(center, point1, point2, color="blue", width=2, dash=None, opacity=1.0, label=None, animate=False)`

方向相反的同一段弧（逆时针）。

```python
import plotly.graph_objects as go
from cprdspy import arc, arc_inverse

a = arc((0, 0), (1, 0), (0, 1))          # 顺时针：绕远路，经过 (0,-1)
b = arc_inverse((0, 0), (1, 0), (0, 1))  # 逆时针：走第一象限的 90°

fig = go.Figure(data=list(a.data) + list(b.data))
print(len(fig.data))                      # 2
```

### `arc_degree(center, radius, angle1, angle2, color="blue", width=2, dash=None, opacity=1.0, label=None, animate=False)`

用**弧度**角度画弧，角度从 x 轴正方向逆时针量。`angle1 < angle2` 才画。

```python
import math
from cprdspy import arc_degree

fig = arc_degree((0, 0), 1, 0, math.pi / 2)      # 第一象限 90°
fig2 = arc_degree((1, 1), 0.5, -math.pi / 4, math.pi / 4)  # 圆心不在原点
print(type(fig).__name__, len(fig.data), len(fig2.data))   # Figure 1 1
```

- **坑（最常见）**：`angle1 >= angle2` 时函数**静默返回 `None`**（不抛异常、不打印）。画整圆请用 `cprdspy.circle`，不要指望 `arc_degree(..., 0, 2*math.pi)`；后者能画，但反向传参（`2*pi, 0`）就得到 `None`。
- `radius <= 0` 同样是打印 `Error drawing arc: Radius must be positive` 后返回 `None`。
- 单位是弧度，不是角度（没有 `use_degree` 开关）。

### `arc_degree_inverse(center, radius, angle1, angle2, color="blue", width=2, dash=None, opacity=1.0, label=None, animate=False)`

从 `angle1` 逆时针回到 `angle2` 的那段弧；内部把起始角换成 `angle2 - 2π`，所以**两个角度谁大谁小都能画**。

```python
import math
from cprdspy import arc_degree, arc_degree_inverse

cw = arc_degree((0, 0), 1, 0, math.pi)          # 上半圈（顺时针走完）
ccw = arc_degree_inverse((0, 0), 1, 0, math.pi) # 下半圈
print(len(cw.data), len(ccw.data))              # 1 1
```

### `ArcConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `num_points` | `10000` | 每条弧的采样点数（决定平滑度与 HTML 体积） |
| `default_color` | `"blue"` | 函数没给 `color` 时…实际 `arc` 的默认值是字面量 `"blue"`，此属性主要给 `create_arc_trace` 兜底 |
| `line_width` | `2` | 线宽兜底 |
| `opacity` | `1.0` | 透明度兜底 |
| `show_hover` | `True` | 是否输出 `hoverinfo="x+y"` |
| `animation_duration` | `1000` | `animate=True` 时单帧总时长（毫秒） |
| `theme` | `"plotly_dark"` | 当前主题名 |
| `themes` | 6 套 | `plotly_dark` / `deep_sea` / `cyberpunk` / `aurora` / `sunset` / `forest` |

```python
from cprdspy import arc_config, arc_degree     # 注意：arc_config 是「配置对象」，不是模块
print(type(arc_config).__name__)               # ArcConfig
print(list(arc_config.themes))
arc_config.set_theme("cyberpunk")              # 未知主题会抛 ValueError
fig = arc_degree((0, 0), 1, 0, 1.2)
print(fig.layout.paper_bgcolor, fig.layout.plot_bgcolor)   # #000000 #000000
arc_config.set_theme("plotly_dark")            # 改回来
```

`config.layout` 是只读 `property`，返回一个 `dict`（`template="plotly_dark"`、`margin`、`plot_bgcolor`、`paper_bgcolor`、`font`、`xaxis`、`yaxis`（带 `scaleanchor="x"`）），函数内部用 `fig.update_layout(**config.layout)` 一次性套上。

## 改 config 会不会影响已经画好的图？

不会。函数在**调用时**把 `config` 的值读出来写进 trace / layout，`go.Figure` 不会回查 `config`。

```python
from cprdspy import arc_config, arc_degree

before = arc_degree((0, 0), 1, 0, 1.0, color="green")
arc_config.line_width = 9          # 改配置
after = arc_degree((0, 0), 1, 0, 1.0)   # 下一次调用才用新配置
print(before.data[0].line.color, before.data[0].line.width)  # green 2
print(after.data[0].line.width)                              # 9
arc_config.line_width = 2          # 复原，免得影响后面的示例
```

`config.num_points` 一改就生效（弧的采样缓存把 `num_points` 算进了缓存键，不存在读到旧点数的问题）；而 `Circles` 的圆有缓存，见 [../Circles/README.md](../Circles/README.md)。

## plotly 收尾语法

本模块的函数**直接返回 `go.Figure`**（不是 trace 列表）。要拼接多段弧，把各自的 `.data` 重新装进 `go.Figure(data=...)`：

```python
import math
import plotly.graph_objects as go
from cprdspy import arc_degree, arc_degree_inverse

a = arc_degree((0, 0), 1, 0, math.pi / 2, color="#0f0")
b = arc_degree_inverse((0, 0), 0.7, 0, math.pi / 2, color="#f0f")

fig = go.Figure(data=list(a.data) + list(b.data))   # 把 trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    title="两段弧",
)
fig.write_html("arcs.html")     # 离线分享
print(len(fig.data))            # 2
```

```python
# doc-skip
from cprdspy import arc_degree

fig = arc_degree((0, 0), 1, 0, 1.2)
fig.show()                                        # 浏览器交互显示
fig.write_image("arc.png", scale=2)               # 需要额外 pip install kaleido
# 没装 kaleido 时会报：Image export using the "kaleido" engine requires the Kaleido package
```

> 也可以在已有的 `fig` 上原地追加：`fig.add_traces(other_fig.data)`，效果等价于重新 `go.Figure(data=...)`；`Figure` 一旦建好就能继续 `update_layout` / `add_annotation`。

## 常见坑

1. `arc_degree` / `arc` 的失败方式是**返回 `None`**（外加一行 stdout），不是抛异常；后面一句 `fig.show()` 就会 `AttributeError`。需要断言时用 `if fig is None: ...`。
2. 角度单位是弧度；`angle1 >= angle2` 是"没画"而不是"反向画"。
3. `from cprdspy.CPR_plotly.Arcs import arc` 拿到的是**模块**，要 `.arc` 才对。
4. `cprdspy.arc_config`（对象）与 `cprdspy.CPR_plotly.Arcs.arc_config`（模块）同名不同物；前者才能直接 `.set_theme()`。
5. `opacity=0` 在本模块**有效**（`create_arc_trace` 直接透传）；`Circles`/`Dots`/`Lines` 会用 `or` 兜底，`0` 会被当成没传。
6. 默认 `num_points=10000`，一条弧的 HTML 就有 5 MB 量级；分享前把 `config.num_points` 调到 500～2000。

## 旧版 `arc.py`（无 config，配置与绘制不分）

`arc.py` 是同一套几何的老实现：没有 `*Config`，颜色写死在参数默认值里，采样点数固定（10000 / 100000），并且**没有被 `cprdspy/__init__.py` 导出**，只能显式走子包路径。

| 旧版函数 | 返回 | 备注 |
|---|---|---|
| `arc` / `arc_inverse` | `go.Figure` | 默认色 `"blue"`，可用 |
| `arc_degree` / `arc_degree_inverse` | `go.Figure` 或 `None` | 默认色 `"b"`，**plotly 6 会直接 `ValueError`**，必须显式传色 |
| `flower_arc_degree` / `flower_arc_degree_inverse` | `go.Figure` 或 `None` | 同上，默认色 `"b"` 非法 |
| `arc_dot` / `arc_inverse_dot` | `[x_array, y_array]` | 只算点，不画图 |
| `arc_degree_p` / `arc_degree_p_inverse` | `[x_array, y_array]` | 只算点；`angle1 >= angle2` 时 `UnboundLocalError` |

```python
from cprdspy.CPR_plotly.Arcs.arc import arc_dot   # 旧版但依然有用的「取点」函数

xs, ys = arc_dot((0, 0), (1, 0), (0, 1))         # 两个 numpy 数组
print(len(xs), len(ys))                          # 10000 10000
```

**结论**：要配置/主题就用 `arc_config`（本文上半部分）；只想拿一段弧的离散坐标，用旧版 `arc_dot`。

## 相关文档

- 父目录：[../README.md](../README.md)（三套后端的对照与选型）
- 圆：[../Circles/README.md](../Circles/README.md) · 花（用弧拼花瓣）：[../Flowers/README.md](../Flowers/README.md)
