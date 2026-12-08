# cprdspy/CPR_plotly1/Circles — 圆、椭圆与同心圆族

> 顶层别名：`cprdspy.circle_plt`、`circle_fill_plt`、`draw_circle_plt`、`ellipse_plt`、`concentric_circles_plt` …（共 10 个）
> 子包：`cprdspy.CPR_plotly1.Circles.circle` · 相关：[../README.md](../README.md)

## 这个目录提供什么

10 个函数，分四条线：单圆 / 带填充的圆、椭圆 / 带填充的椭圆、以及"等差或等比"的同心圆与同心椭圆。
除了 `draw_circle` 这个便捷函数直接返回 `go.Figure`，其余函数**都只返回 trace 列表**，
不建 Figure、不显示；必须自己 `go.Figure(data=traces)` 才能看到图。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import circle_plt      # 顶层别名

traces = circle_plt(radius=1, points=200)     # 1) list[Scatter]，1 条
fig = go.Figure(data=traces)                  # 2) 装进 Figure，否则没有图
fig.update_layout(                            # 3) 版式
    width=600, height=600,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR circle",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)  # 4) 等比例，否则圆变椭圆
fig.show()                                       # 5) 浏览器交互
fig.write_html("circle.html")                    # 6) 离线分享
# fig.write_image("circle.png", scale=2)         # 需要 pip install kaleido
```

- `traces` 是 `list[plotly.graph_objects.Scatter]`，不是 Figure；直接运行只有文本输出；
- 第 4 步是画圆的关键：Plotly 默认绘图区是横向的，去掉 `scaleanchor` 后圆会被压成椭圆；
- `draw_circle` 是唯一的例外：它已经把上面 1–4 步做完了，直接 `draw_circle().show()` 即可。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import circle_plt, draw_circle_plt` | 推荐；`circle_plotly → circle_plt` |
| `from cprdspy.CPR_plotly1 import circle_plotly, draw_circle_plotly` | family 根 |
| `from cprdspy.CPR_plotly1.Circles import circle, draw_circle` | 子包属性 |
| `from cprdspy.CPR_plotly1.Circles.circle import circle` | 模块路径（文件名 `circle.py`） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `circle` | 一个圆 | `radius`,`center`,`points`,`mode` | `list[Scatter]`，1 条 |
| `circle_fill` | 带填充的圆（填充 + 边线） | `fill_color`,`fill_alpha`,`edge_color` | `list[Scatter]`，2 条 |
| `draw_circle` | 画圆并返回 Figure 的便捷函数 | 同 `circle` | **`go.Figure`**（1 条 trace） |
| `circle_p` | 由圆心和圆上一点确定圆 | `center`,`point` | `list[Scatter]`，1 条 |
| `ellipse` | 椭圆 | `a`,`b`,`rotation`（度） | `list[Scatter]`，1 条 |
| `ellipse_fill` | 带填充的椭圆 | `fill_color`,`fill_alpha` | `list[Scatter]`，2 条 |
| `concentric_circles` | 同心圆（等差/等比） | `n`,`radius`,`param`,`mode`,`direction` | `list[Scatter]`，默认 6 条 |
| `concentric_circles_fill` | 带填充的同心圆 | 上者 + 填充参数 | `list[Scatter]`，默认 11 条 |
| `concentric_ellipse` | 同心椭圆 | `n`,`a`,`b`,`param`,`mode`,`rotation` | `list[Scatter]`，默认 6 条 |
| `concentric_ellipse_fill` | 带填充的同心椭圆 | 上者 + 填充参数 | `list[Scatter]`，默认 11 条 |

## 逐个函数

### `circle(radius=1, color="#0F0", alpha=1, center=(0, 0), points=100, ...)`

```python
from cprdspy import circle_plt

traces = circle_plt(radius=2, center=(0, 0), color="#1f77b4", line_width=3, points=200)
print(type(traces).__name__, len(traces), len(traces[0].x))   # list 1 200
```

- 虽然签名里有 `fill`、`fill_color`、`fill_alpha`，但 `circle` **不会把它们传给 `go.Scatter`**，
  想要填充必须用 `circle_fill`；传了也不报错，只是没有效果；
- `points` 是采样点数，默认 100 已经够用；放大到几百点更圆滑，但没必要上千；
- `mode="markers"` 可以只画点，`mode="lines+markers"` 同时画。

### `circle_fill(radius=1, fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, ...)`

返回两条 trace：先一条 `fill="toself"` 的填充，再一条边线。

```python
from cprdspy import circle_fill_plt

traces = circle_fill_plt(radius=1.5, fill_color="#ff7f0e", fill_alpha=0.4, edge_color="#333")
print(len(traces), traces[0].fill, traces[0].fillcolor)   # 2 toself #ff7f0e
```

- `fill_color` 缺省依次回退到 `edge_color` → `color`；`edge_width` 缺省回退到 `line_width`；
- 填充 trace 的 `showlegend=False` 且 `hoverinfo="skip"`，图例只由边线控制。

### `draw_circle(radius=1, ...) -> go.Figure`

这是本目录唯一直接返回 Figure 的函数：内部调用 `circle` 并设置 `600×600` 与 `scaleanchor`。

```python
from cprdspy import draw_circle_plt

fig = draw_circle_plt(radius=1)
print(type(fig).__name__, len(fig.data), fig.layout.width, fig.layout.yaxis.scaleanchor)  # Figure 1 600 x
fig.show()
```

- 不要再写 `go.Figure(data=draw_circle_plt(...))`：虽然 Plotly 会把 Figure 拆开再包一层，
  但这是多余操作；直接 `fig.show()` / `fig.write_html(...)`；
- 它只接受 `circle` 的那几个参数（没有 `fill`），要填充自己 `go.Figure(data=circle_fill_plt(...))`。

### `circle_p(center, point, color="blue")`

用圆心和圆上一点画圆；半径 = 两点距离。

```python
from cprdspy import circle_p_plt

traces = circle_p_plt(center=(0, 0), point=(3, 4))   # 半径 5
print(len(traces), round(float(traces[0].x[0]), 6), round(float(traces[0].y[0]), 6))  # 1 5.0 0.0
```

- 两个参数都必填；`point` 与 `center` 重合时半径为 0，只能看到一个点；
- 只暴露 `color`，线宽/点数用默认值；需要更多样式就改用 `circle`。

### `ellipse(a=2, b=1, rotation=0, ...)`

`a`/`b` 是半长轴/半短轴，`rotation` 单位固定为**度**（没有 `use_degree` 开关）。

```python
from cprdspy import ellipse_plt

traces = ellipse_plt(a=2, b=1, rotation=30, points=400)
print(len(traces))   # 1
```

- `rotation` 只能按度；传 `np.pi/6` 会被当成 0.52°，几乎看不出旋转；
- 签名里的 `fill`/`fill_color` 和 `**kwargs` 都不会进入 `go.Scatter`（例如 `dash="dot"` 静默无效）；
- 需要虚线/填充请用 `ellipse_fill`，或拿到 trace 后自己改 `traces[0].line.dash = "dot"`。

### `ellipse_fill(...)`

```python
from cprdspy import ellipse_fill_plt

traces = ellipse_fill_plt(a=2, b=1, rotation=20, fill_color="#2ca02c", fill_alpha=0.35)
print(len(traces), traces[0].fill)   # 2 toself
```

### `concentric_circles(center=(0, 0), n=3, radius=1, param=0.5, mode="arithmetic", direction="both", ...)`

`n` 是**每一侧**的圈数；`param` 在等差模式是公差 `d`，在等比模式是公比 `q`；
`mode` 只看首字母（`a…` 等差、`g…` 等比，大小写不敏感）。

```python
from cprdspy import concentric_circles_plt

traces = concentric_circles_plt(n=3, radius=1, param=0.5, mode="arithmetic", direction="both")
print(len(traces))   # 6 = 1 个圆心标记 + 5 个半径
print([round(float(t.x.max()), 3) for t in traces[1:]])   # [0.5, 1.0, 1.5, 2.0, 2.5]
```

- `direction="both"` 会同时向外和向内生成，最多 `2n+1` 个半径；负半径会被过滤掉；
- `mode="geometric"` 时 `param`（`q`）不能为 0，否则 `ValueError`；`q` 取 1 会退化成同一个圆；
- `show_center=True`（默认）会额外加一条 `mode="markers"` 的圆心 trace；
- 签名里的 `fill`/`fill_color`/`fill_alpha` 同样**没有实现**，填充请用 `concentric_circles_fill`；
- 不认识的 `mode`（既不以 a 也不以 g 开头）不会报错，只会得到基准圆 + 圆心两条 trace。

### `concentric_circles_fill(...)`

先按半径从大到小铺填充，再把所有边线叠在上层，所以默认 trace 数是 11（1 圆心 + 5 填充 + 5 边线）。

```python
from cprdspy import concentric_circles_fill_plt

traces = concentric_circles_fill_plt(n=2, radius=1, param=0.3, fill_color="#9467bd", fill_alpha=0.25)
print(len(traces))   # 1 圆心 + 5 填充 + 5 边线 = 11
```

### `concentric_ellipse(center=(0, 0), n=3, a=2, b=1, param=0.5, mode="arithmetic", direction="both", rotation=0, ...)`

同心椭圆；半径按 `(a ± i·d, b ± i·d)` 或 `(a·q^i, b·q^i)` 生成，按面积从小到大画。

```python
from cprdspy import concentric_ellipse_plt

traces = concentric_ellipse_plt(n=3, a=2, b=1, param=0.5, rotation=15)
print(len(traces))   # 6
```

- `rotation` 是度；所有椭圆共用同一个旋转角；
- 半轴 ≤ 0 的组合会被丢弃（没有椭圆可画）；
- 同样存在"`fill` 参数不生效"的问题，填充用 `concentric_ellipse_fill`。

### `concentric_ellipse_fill(...)`

```python
from cprdspy import concentric_ellipse_fill_plt

traces = concentric_ellipse_fill_plt(n=2, a=2, b=1, param=0.4, fill_color="#8c564b")
print(len(traces))   # 1 圆心 + 5 填充 + 5 边线 = 11
```

## 组合示例：同心圆 + 填充圆 + 旋转椭圆

```python
import plotly.graph_objects as go
from cprdspy import concentric_circles_plt, circle_fill_plt, ellipse_plt

traces = []
traces += concentric_circles_plt(n=3, radius=1, param=0.4, color="#cccccc")
traces += circle_fill_plt(radius=2, fill_color="#1f77b4", fill_alpha=0.15, edge_color="#1f77b4")
traces += ellipse_plt(a=2.4, b=1.2, rotation=30, color="#d62728")

fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white", title="Circles combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("circles_combo.html")
```

## 常见坑

- **不装 Figure 就没有图**：除 `draw_circle` 外全部返回 `list[Scatter]`；
- **`fill=` 是摆设**：`circle`/`ellipse`/`concentric_*` 的填充参数不会传给 `go.Scatter`，用对应的 `*_fill`；
- **`draw_circle` 已经是 Figure**：直接 `fig.show()`，别再套一层；
- **坐标轴不等比**：一定加 `fig.update_yaxes(scaleanchor="x", scaleratio=1)`；
- **traces 可复用**：`fig.add_traces(other_traces)` 能把另一组函数的结果叠到同一张图，不会消耗 traces；
- **`n` 是每侧圈数**：`n=3, direction="both"` 最多 7 个圆（含基准），不是 3 个；
- **等比模式 `param` 是公比**：`q=1` 退化成单圆，`q=0` 抛 `ValueError`；
- **`show()` 要浏览器**：无头环境用 `write_html`；`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Arcs](../Arcs/README.md) —— 圆弧、椭圆弧
- [Waves](../Waves/README.md) —— 用同心圆族拼波形
