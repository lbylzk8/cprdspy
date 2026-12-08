# cprdspy/CPR_plotly1/Flowers — 花瓣、单层花、多层花与椭圆花

> 顶层别名：`cprdspy.flowers_plt`（= `CPR_plotly1.flowers_plotly`）、`flower_plt`、`flower_petal_plt`、`oval_petal_plt`、`oval_flower_plt` …（共 13 个）
> 子包：`cprdspy.CPR_plotly1.Flowers.flower`（模块文件是单数 `flower.py`）
> 相关：[../README.md](../README.md)

## 这个目录提供什么

13 个函数，从"一片花瓣"到"多层花"再到"椭圆花瓣"：

- 圆花瓣：`flower_petal` / `flower_petal_fill`；
- 单层花：`flower` / `flower_fill`；
- 多层花：`flowers`；
- 椭圆花瓣：`oval_petal` / `oval_petal_fill` / `oval_petal_a`；
- 椭圆花：`oval_flower` / `oval_flower_fill` / `oval_flower_a` / `oval_flower_a_fill`；
- 工具：`rotate_point`。

它们全部**只返回 trace 列表**，不创建 Figure、不显示。必须自己
`go.Figure(data=traces)`，否则 Notebook 里只看到一串 `Scatter(...)` 文本，脚本里什么都没有。

> 顶层别名怎么来的：`CPR_plotly1` 里函数名是 `flowers_plotly`，去掉 `_plotly` 换成 `_plt`
> 就是 `cprdspy.flowers_plt`。它和 `cprdspy.CPR_plotly1.Flowers.flowers` 是同一个函数对象。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import flowers_plt          # 顶层别名 = CPR_plotly1.flowers_plotly

traces = flowers_plt(R=1, r=1, n=6, ratio=1.3, M=3, N=10)   # 1) list[Scatter]，本例 60 条
fig = go.Figure(data=traces)                                # 2) 装进 Figure —— 否则没有图
fig.update_layout(                                          # 3) 版式
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR flowers",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)             # 4) 等比例，否则花会被拉扁
fig.show()                                                  # 5) 浏览器交互
fig.write_html("flowers.html")                              # 6) 离线分享
# fig.write_image("flowers.png", scale=2)                   # 需要 pip install kaleido
```

- `traces` 的类型是 `list[go.Scatter]`（本机实测），不是 Figure；
- `go.Figure(data=traces)` 之后才有"图"这个东西；第 4 步决定花是不是圆的；
- 同一批 `traces` 可以重复使用，`fig.add_traces(traces)` 能把它叠加到已有 Figure 上。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import flowers_plt` | 推荐；顶层别名 |
| `from cprdspy.CPR_plotly1 import flowers_plotly` | family 根导出的原名 |
| `from cprdspy.CPR_plotly1.Flowers import flowers` | 子包属性（`__init__.py` 导出） |
| `from cprdspy.CPR_plotly1.Flowers.flower import flowers` | 模块文件（**单数** `flower.py`） |

`cprdspy.CPR_plotly1.Flowers.flowers` 作为**属性**是函数；但
`import cprdspy.CPR_plotly1.Flowers.flowers` 会 `ModuleNotFoundError`（没有 `flowers.py`），别把它当模块路径。

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `flower_petal` | 一片圆花瓣（两段弧） | `R`,`r`,`n`,`rotation` | `list[Scatter]`，2 条（`plot_center=True` 时 4 条） |
| `flower_petal_fill` | 一片带填充的花瓣 | 上者 + `fill_*`/`edge_*` | `list[Scatter]`，3 条 |
| `flower` | 单层花（N 片花瓣） | `N`,`rotation` | `list[Scatter]`，2N 条（默认 24） |
| `flower_fill` | 单层填充花 | 上者 + 填充参数 | `list[Scatter]`，3N 条（默认 36） |
| `flowers` | 多层花（M 层 × N 片） | `ratio`,`M`,`theta`（弧度） | `list[Scatter]`，2MN 条（默认 72） |
| `rotate_point` | 点绕原点旋转 | `point`,`theta`（弧度） | `tuple`，`(x, y)` |
| `oval_petal_a` | 椭圆花瓣（简化版） | `a`,`b`,`d`,`rotation` | `list[Scatter]`，2 条 |
| `oval_petal` | 椭圆花瓣（完整版） | `a`,`b`,`d`,`rotation`,`rot_by_center` | `list[Scatter]`，2 条 |
| `oval_petal_fill` | 带填充椭圆花瓣 | 上者 + 填充参数 | `list[Scatter]`，3 条 |
| `oval_flower` | 椭圆花（`rot_by_center=True`） | `a`,`b`,`d`,`n` | `list[Scatter]`，2n 条（默认 24） |
| `oval_flower_fill` | 带填充椭圆花 | 上者 + 填充参数 | `list[Scatter]`，3n 条（默认 36） |
| `oval_flower_a` | 椭圆花（`rot_by_center=False`） | `a`,`b`,`d`,`n` | `list[Scatter]`，2n 条（默认 24） |
| `oval_flower_a_fill` | 带填充椭圆花（`a` 模式） | 上者 + 填充参数 | `list[Scatter]`，3n 条（默认 36） |

## 逐个函数

### `flower_petal(R=1, r=1, n=4, rotation=0, points=1000, plot_center=False, ...)`

用两段圆弧拼出一片花瓣；`n` 是整朵花的花瓣数（决定弦长 `a = R·sin(π/n)`），`r` 是花瓣圆弧半径。

```python
from cprdspy import flower_petal_plt

traces = flower_petal_plt(R=1, r=1, n=6, rotation=0, points=200)
print(type(traces).__name__, len(traces))   # list 2
```

- 必须满足 `r > R·sin(π/n)`，否则函数**打印提示并返回空列表**（`plot=True` 时），不会抛异常——
  花画不出来时先检查这个比值；
- `rotation` 默认按度（`use_degree=True`）；`plot_center=True` 会额外加 2 个圆心 marker，变成 4 条；
- `plot=False` 返回 `((cx1,cy1), (cx2,cy2), (x1,y1), (x2,y2))`，不是 trace，不能直接进 Figure；
- **不要用 `return_petal=True`**：实测会返回一个 154 个字符串的扁平列表（`go.Figure` 会报
  `Invalid element(s)`），这是当前实现的缺陷；要单个 `Scatter` 请直接调 `arc(return_arc=True)`。

### `flower_petal_fill(...)`

```python
from cprdspy import flower_petal_fill_plt

traces = flower_petal_fill_plt(R=1, r=1, n=6, fill_color="#ff7f0e", fill_alpha=0.4, points=200)
print(len(traces), traces[0].fill)   # 3 toself
```

- 3 条 trace：1 条 `fill="toself"` 的填充 + 2 条边线；
- `fill_color` 缺省回退 `edge_color` → `color`；`fill_alpha` 默认 0.3。

### `flower(R=1, r=1, n=4, N=12, rotation=0, ...)`

把 `flower_petal` 绕中心排 `N` 片，默认得到 24 条 trace。

```python
from cprdspy import flower_plt

traces = flower_plt(R=1, r=1, n=6, N=10, rotation=15, points=200)
print(len(traces))   # 2 * 10 = 20
```

- `rotation` 按度（`use_degree=True`），每片再自动加 `i·360/N + 90°` 的偏移；
- `r < R·sin(π/n)` 时每片都返回空列表，最终 `flower` 返回 `[]`（并打印 `N` 次提示）；
- `plot=False` 时返回 `N` 个 4 元组（坐标），不是 trace；
- 填充版用 `flower_fill`（默认 36 条 = 12 片 × 3）。

### `flowers(R=1, r=1, n=4, ratio=√2, M=3, N=12, theta=0, ...)`

多层花：第 `j` 层半径乘 `ratio^(j-1)`，共 `M` 层、每层 `N` 片，默认 `72` 条 trace。

```python
from cprdspy import flowers_plt

traces = flowers_plt(R=1, r=1, n=6, ratio=1.3, M=2, N=8, theta=0.2, points=200)
print(len(traces))   # 2 * 2 * 8 = 32
```

- **`theta` 是弧度**：`flowers(use_degree=False)` 是默认值，而且函数内部根本没读 `use_degree`，
  所以 `theta=45` 表示 45 rad（≈ 57.8°），不是 45°；要 45° 请传 `np.deg2rad(45)`；
- 这一点与 `flower(rotation=...)`（度）**不一致**，从 `flower` 换到 `flowers` 时最容易踩；
- `n` 仍要满足 `r > R·sin(π/n)`，多层时内层 `R` 变小，判断用的是每层自己的 `R`。

### `flower_fill(...)`

```python
from cprdspy import flower_fill_plt

traces = flower_fill_plt(R=1, r=1, n=6, N=8, fill_color="#2ca02c", fill_alpha=0.25, points=200)
print(len(traces))   # 3 * 8 = 24
```

### `rotate_point(point, theta)`

纯工具函数，`theta` 是**弧度**，返回元组。

```python
import numpy as np
from cprdspy import rotate_point_plt

p = rotate_point_plt((1, 0), np.pi / 2)
print(type(p).__name__, round(p[0], 6), round(p[1], 6))   # tuple 0.0 1.0
```

- 返回的是 `tuple`，不是 `Dots`、不是 trace；
- `Dots.rotate()` 和它不是一个东西：`Dots.rotate` 当前有原地别名 bug（见 [Dots](../Dots/README.md)）。

### `oval_petal_a(a, b, d, rotation=0, use_degree=True, color="blue", alpha=1, center=(0, 0), points=1000)`

椭圆花瓣的简化版：两个椭圆中心在 y 方向相距 `d`，中心按 `(a, ±d/2)` 旋转（相当于 `rot_by_center=False`）。

```python
from cprdspy import oval_petal_a_plt

traces = oval_petal_a_plt(2, 1, 0.5, rotation=20, points=200)
print(len(traces))   # 2
```

- **没有** `line_width` / `label` / `name` / `**kwargs`，多传一个就 `TypeError`；
- `a`、`b`、`d` 三个位置参数必填；
- 约束同 `oval_petal`：`0 ≤ d ≤ 2b`，否则 `ValueError`。

### `oval_petal(a=2, b=1, d=0.5, rotation=0, rot_by_center=True, ...)`

完整版椭圆花瓣：`d` 是两个椭圆中心的 y 向距离，`d=0` 时拼成完整椭圆。

```python
from cprdspy import oval_petal_plt

traces = oval_petal_plt(a=2, b=1, d=0.4, rotation=30, points=200)
print(len(traces))   # 2
```

- `d > 2b` 会抛 `ValueError`（两个椭圆不再相交，构不成花瓣）；`d` 会取绝对值；
- `rot_by_center=True` 绕 `(0, 0)` 旋转中心，`False` 时绕 `(a, ±d/2)` 旋转（花瓣会被"甩"到另一侧）；
- `plot=False` 返回 `(x1, y1, x2, y2)` 四个数组，不是 trace；
- `rotation` 默认按度；`**kwargs` 会透传给 `oval_arc`，最终进 `go.Scatter`。

### `oval_petal_fill(...)`

```python
from cprdspy import oval_petal_fill_plt

traces = oval_petal_fill_plt(a=2, b=1, d=0.4, rotation=30, fill_color="#9467bd", points=200)
print(len(traces), traces[0].fill)   # 3 toself
```

### `oval_flower(a=2, b=1, d=0.1, n=12, rotation=0, ...)`

`n` 片椭圆花瓣围成一朵花，`rot_by_center=True`，默认 24 条 trace。

```python
from cprdspy import oval_flower_plt

traces = oval_flower_plt(a=2, b=1, d=0.3, n=10, rotation=10, points=200)
print(len(traces))   # 2 * 10 = 20
```

- **没有 `**kwargs`**：传 `name=`、`line_width=` 等会直接 `TypeError`；
- 内部把 `rotation` 转成弧度后按 `use_degree=False` 调 `oval_petal`，所以 `rotation` 仍是度；
- `d` 默认很小（0.1），想看清花瓣交叠就调大，但不要超过 `2b`。

### `oval_flower_fill(...)`

```python
from cprdspy import oval_flower_fill_plt

traces = oval_flower_fill_plt(a=2, b=1, d=0.3, n=8, fill_color="#8c564b", points=200)
print(len(traces))   # 3 * 8 = 24
```

### `oval_flower_a(...)` / `oval_flower_a_fill(...)`

与 `oval_flower` 同参，只是固定 `rot_by_center=False`。

```python
from cprdspy import oval_flower_a_plt, oval_flower_a_fill_plt

print(len(oval_flower_a_plt(a=2, b=1, d=0.3, n=8, points=200)))        # 16
print(len(oval_flower_a_fill_plt(a=2, b=1, d=0.3, n=8, points=200)))   # 24
```

## 组合示例：小花瓣 + 大花 + 椭圆花

```python
import plotly.graph_objects as go
from cprdspy import flower_petal_plt, flower_plt, oval_flower_plt

traces = []
traces += flower_petal_plt(R=1.6, r=1.0, n=5, rotation=90,
                           color="#ff9896", points=200)     # 顶部一片花瓣
traces += flower_plt(R=1, r=1, n=6, N=8, color="#1f77b4", points=200)
traces += oval_flower_plt(a=0.8, b=0.4, d=0.2, n=8, color="#2ca02c", points=200)

fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white", title="Flowers combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("flowers_combo.html")
```

## 常见坑

- **只返回 trace，不画图**：所有函数都要 `go.Figure(data=...)` 才有图；
- **`r` 太小 = 空列表**：必须 `r > R·sin(π/n)`，否则只打印提示，不报错，很容易以为"函数没反应"；
  `plot=False` 时同一条件下返回的是 `None`（不是 `[]`）；
- **度/弧度不统一**：`flower`/`oval_*`/`oval_flower` 的 `rotation` 是度；`flowers` 的 `theta` 是弧度且忽略 `use_degree`；
- **`return_petal=True` 是坏的**：返回字符串列表，`go.Figure` 会报 `Invalid element(s)`；
- **`oval_*` 的 `d` 约束**：`0 ≤ d ≤ 2b`，`d > 2b` 抛 `ValueError`；
- **`oval_petal_a` / `oval_flower` 没有 `**kwargs`**：多传参数直接 `TypeError`；
- **坐标轴不等比**：不加 `fig.update_yaxes(scaleanchor="x", scaleratio=1)` 花会被拉扁；
- **traces 可复用**：`fig.add_traces(other_traces)` 可把多组花叠到同一张图，不会消耗 traces；
- **`show()` 要浏览器**；`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Arcs](../Arcs/README.md) —— 花瓣背后的圆弧
- [Stars](../Stars/README.md) —— `star`/`stars` 就是本目录 `flower`/`flowers` 的封装
