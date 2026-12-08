# cprdspy/CPR_plotly1/Arcs — 圆弧、过点弧与椭圆弧

> 顶层别名：`cprdspy.arc_plt`、`arc_point_plt`、`arc_dot_plt`、`arc_rotate_plt`、`oval_arc_plt` …（共 8 个）
> 子包：`cprdspy.CPR_plotly1.Arcs.arc` · 相关：[../README.md](../README.md)

## 这个目录提供什么

8 个函数，覆盖"用角度画弧 / 用圆上两点画弧 / 椭圆弧 / 绕原点旋转的弧"四类需求。
它们都只做几何计算并返回 **Plotly trace 列表**（`list[plotly.graph_objects.Scatter]`），
不会创建 `Figure`、不会调用 `show()`，也不会写文件——**不装进 Figure 就没有图**。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import arc_plt          # 顶层别名，等于 CPR_plotly1.arc_plotly

traces = arc_plt(r=1, angle1=0, angle2=180)   # 1) 调函数，拿到 list[Scatter]（1 条）
fig = go.Figure(data=traces)                  # 2) 装进 Figure —— 这一步不做就没有图
fig.update_layout(                            # 3) 版式：尺寸/主题/标题/边距
    width=600, height=600,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR arc",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)  # 4) 锁定 x:y = 1:1，否则圆会被拉扁
fig.show()                                       # 5) 浏览器/Notebook 里交互显示
fig.write_html("arc.html")                       # 6) 离线分享；不需要浏览器
# fig.write_image("arc.png", scale=2)            # 导出图片需要额外安装：pip install kaleido
```

对应关系：**拿 traces → `go.Figure(data=...)` → `update_layout` → `update_yaxes(scaleanchor=...)` → `show()` → `write_html`/`write_image`**。

常见误解与事实：

- `traces = arc_plt(...)` 之后直接回车，Notebook 只会打印 `[Scatter({...})]` 文本，**没有图**；
- 在 `.py` 脚本里更是什么都不会发生，因为没有任何渲染调用；
- 想让弧不被拉成椭圆，必须有第 4 步；`width`/`height` 相等并不能代替 `scaleanchor`；
- 同一批 `traces` 可以重复使用：`fig.add_traces(traces)` 可叠加到已有图上，不会消耗掉它们。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import arc_plt` | 推荐；顶层别名 = 去掉 `_plotly` 换 `_plt` |
| `from cprdspy.CPR_plotly1 import arc_plotly` | family 根导出的原名 |
| `from cprdspy.CPR_plotly1.Arcs import arc` | 子包属性（`__init__.py` 已导出） |
| `from cprdspy.CPR_plotly1.Arcs.arc import arc` | 模块文件路径（注意文件名是单数 `arc.py`） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `arc_point` | 以 `center` 为圆心，过 `point1` 到 `point2` 画弧 | `point1`,`point2`,`direction` | `list[Scatter]`，1 条 |
| `arc_point_inverse` | 同上，默认 `direction="cw"` | 同上 | `list[Scatter]`，1 条 |
| `arc` | 用起止角度画弧 | `r`,`angle1`,`angle2`,`rotation`,`use_degree` | `list[Scatter]`，1 条 |
| `arc_inverse` | 同上，默认 `direction="cw"` | 同上 | `list[Scatter]`，1 条 |
| `arc_dot` | 只算弧上的坐标，**不返回 trace** | `r`,`angle1`,`angle2` | `(ndarray, ndarray)` |
| `arc_dot_inverse` | 同上，方向 `cw` | 同上 | `(ndarray, ndarray)` |
| `oval_arc` | 椭圆弧 | `a`,`b`,`angle1`,`angle2`,`angle` | `list[Scatter]`，1 条 |
| `arc_rotate` | 把弧的 `angle2` 端点固定在 `center`，再绕原点旋转 | `rotation`,`direction` | `list[Scatter]`，1 条 |

所有画线函数都接受 `plot=`、`color`、`alpha`、`line_width`、`points`（采样点数，默认 1000）、
`label`/`name`/`showlegend`（图例），其余 `**kwargs` 透传给 `go.Scatter`。

## 逐个函数

### `arc_point(center=(0, 0), point1=(1, 0), point2=(-1, 0), ...)`

用圆心和圆上两点确定一段弧；半径取 `point1` 到圆心的距离。默认逆时针（`ccw`）。

```python
from cprdspy import arc_point_plt

traces = arc_point_plt(center=(0, 0), point1=(1, 0), point2=(0, 1))  # 1/4 圆
print(type(traces).__name__, len(traces), len(traces[0].x))          # list 1 1000
```

- 两点半径不同时只**打印警告**并采用 `point1` 的半径，不会报错，静默画错很容易发现不了；
- `direction="cw"` 会走另一半；`point1`/`point2` 与 `center` 重合时抛 `ValueError`；
- `plot=False` 返回 `(x, y)`；`return_arc=True` 返回**单个** `Scatter`（不是列表），
  这时不能再 `go.Figure(data=...)` 直接塞，要写成 `go.Figure(data=[trace])`。

### `arc_point_inverse(...)`

与 `arc_point` 完全同参，只是默认 `direction="cw"`，用来画"反向那一段弧"。

```python
from cprdspy import arc_point_inverse_plt

traces = arc_point_inverse_plt(point1=(1, 0), point2=(0, 1))
print(len(traces))   # 1
```

### `arc(r=1, angle1=45, angle2=135, rotation=0, use_degree=True, direction="ccw", ...)`

最常用的按角度画弧。`rotation` 让整段弧绕 `center` 再转一个角度。

```python
from cprdspy import arc_plt

traces = arc_plt(r=1, angle1=30, angle2=120, rotation=15, color="#d62728", line_width=3)
print(len(traces), len(traces[0].x))   # 1 1000
```

- `angle2 <= angle1` 时（`ccw`）会自动补 `2π`。例如 `angle1=135, angle2=45` 画的是 270° 的大弧，
  不是 90°；想要 90° 小弧请对调角度或改用 `direction="cw"`；
- `angle1 == angle2` 会得到整圆（`2π`），不是空弧；
- `use_degree=False` 时 `angle1/angle2/rotation` 全部按**弧度**解释，混用会画出意料之外的形状。

### `arc_inverse(...)`

同 `arc`，默认 `direction="cw"`。

```python
from cprdspy import arc_inverse_plt

print(len(arc_inverse_plt(angle1=30, angle2=120)))   # 1
```

### `arc_dot(...)` / `arc_dot_inverse(...)`

名字里有 dot，但返回的是**坐标**而不是散点 trace：内部以 `plot=False` 调用 `arc`。

```python
import plotly.graph_objects as go
from cprdspy import arc_dot_plt

x, y = arc_dot_plt(r=1, angle1=0, angle2=180)
print(type(x).__name__, x.shape, y.shape)      # ndarray (1000,) (1000,)

fig = go.Figure(go.Scatter(x=x, y=y, mode="markers", marker=dict(size=4, color="red")))
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
```

- 因为 `arc` 在 `plot=False` 时提前返回，传给 `arc_dot` 的 `**kwargs`（如 `mode="markers"`）**不会生效**；
- 想画点必须自己构造 `go.Scatter(mode="markers")`，或者改用 `arc(..., mode="markers")`。

### `oval_arc(a=2, b=1, angle1=45, angle2=135, angle=0, ...)`

椭圆弧。`a`/`b` 是半长轴/半短轴，`angle` 是椭圆自身旋转角（度）。

```python
from cprdspy import oval_arc_plt

traces = oval_arc_plt(a=2, b=1, angle1=0, angle2=270, angle=30)
print(len(traces))   # 1
```

- 只有 `use_degree` 控制角度制，**没有** `direction`；`angle2 < angle1` 时按 `linspace` 倒着走，
  不会像 `arc` 那样自动补 `2π`；
- `angle` 旋转的是椭圆参数方程，不是把已有弧绕原点旋转；要后者用 `arc_rotate`。

### `arc_rotate(r=1, angle1=45, angle2=135, rotation=0, ...)`

先让弧的 `angle2` 端点落在 `center`，再把整段弧绕**原点**旋转 `rotation`。适合做"花瓣边缘、扇形拼接"。

```python
from cprdspy import arc_rotate_plt

traces = arc_rotate_plt(r=1, angle1=0, angle2=90, rotation=45, center=(0, 0))
print(type(traces).__name__, len(traces), len(traces[0].x))   # list 1 1000

x, y = arc_rotate_plt(plot=False)
print(type(x).__name__, x.shape)                              # ndarray (1000,)
```

- `center` 是"固定端"的落点，不是弧的圆心；`center=(0,0)` 时被固定的端点在原点；
- `rotation` 绕原点而不是绕 `center`，`center` 不为原点时请自行心算一下位置；
- `plot=False` 返回 `(x, y)`，`return_arc=True` 返回单个 `Scatter`（同样要 `[trace]` 包一层）。

## 组合示例：四个 1/4 弧拼一个圆角方框

```python
import plotly.graph_objects as go
from cprdspy import arc_plt

traces = []
for start in (0, 90, 180, 270):
    traces += arc_plt(r=1, angle1=start, angle2=start + 90,
                      color="#1f77b4", line_width=2, points=200)

fig = go.Figure(data=traces)
fig.update_layout(width=600, height=600, template="plotly_white", title="4 arcs")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("arcs.html")
```

`arc_plt` 每次返回新列表，`traces +=` 只是把 trace 追加进去；`fig.add_traces(traces)` 也能达到同样效果。

## 常见坑

- **只拿 trace 不建 Figure**：`arc_plt(...)` 返回 `list[Scatter]`，直接显示只有文本，必须 `go.Figure(data=...)`；
- **坐标轴不等比**：不写 `fig.update_yaxes(scaleanchor="x", scaleratio=1)`，1/4 圆看起来像被压扁的椭圆；
- **`return_arc=True`**：拿到的是单个 `Scatter`，`go.Figure(data=trace)` 才合法，`data=traces` 会误当列表迭代；
- **`arc_dot` 不是画点**：返回 ndarray 坐标；`**kwargs` 被忽略；
- **角度制混用**：`arc`/`oval_arc` 默认度，`use_degree=False` 后全部按弧度；`arc_rotate` 内部已转换，不要重复转；
- **traces 可复用**：`fig.add_traces(other_traces)` 可把多段弧叠到同一张图，不会消耗 traces；
- **`show()` 依赖浏览器**：无头脚本用 `write_html`；`write_image` 还需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md) —— 三套后端对照、65 个函数总表、目录导航
- [Circles](../Circles/README.md) —— 整圆、椭圆、同心圆
- [Flowers](../Flowers/README.md) —— 用弧拼花瓣
