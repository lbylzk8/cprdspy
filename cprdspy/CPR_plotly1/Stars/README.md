# cprdspy/CPR_plotly1/Stars — 星形（flower/flowers 的薄封装）

> 顶层别名：`cprdspy.star_plt`、`cprdspy.stars_plt`（共 2 个）
> 子包：`cprdspy.CPR_plotly1.Stars.star` · 相关：[../README.md](../README.md)

## 这个目录提供什么

只有两个函数，都是 [Flowers](../Flowers/README.md) 的便捷封装：

- `star` → 调用 `flower`，画**单层**星形/花形（默认 12 片，24 条 trace）；
- `stars` → 调用 `flowers`，画**多层**星形（默认 3 层 × 12 片，72 条 trace）。

它们仍然只返回 **trace 列表**（`list[go.Scatter]`），不会创建 Figure、不会显示。
`go.Figure(data=traces)` 这一步永远不能省。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import star_plt          # 顶层别名

traces = star_plt(R=1, r=1, n=4, N=4, points=100)   # 1) list[Scatter]，8 条
fig = go.Figure(data=traces)                        # 2) 装进 Figure —— 否则没有图
fig.update_layout(                                  # 3) 版式
    width=600, height=600,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR star",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)     # 4) 等比例，否则星形被拉扁
fig.show()                                          # 5) 浏览器交互
fig.write_html("star.html")                         # 6) 离线分享
# fig.write_image("star.png", scale=2)              # 需要 pip install kaleido
```

- `star_plt(...)` 返回 `list[Scatter]`，不是 Figure；
- `points` 是**每段弧的采样点数**，默认值只有 `4`（见下方"坑"），示例里改成了 100；
- 第 4 步决定星形是不是"圆"的：不加 `scaleanchor` 会被压扁。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import star_plt, stars_plt` | 推荐 |
| `from cprdspy.CPR_plotly1 import star_plotly, stars_plotly` | family 根 |
| `from cprdspy.CPR_plotly1.Stars import star, stars` | 子包属性 |
| `from cprdspy.CPR_plotly1.Stars.star import star` | 模块路径（`star.py`） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `star` | 单层星形（`flower` 封装） | `R`,`r`,`n`,`N`,`rotation`（度）,`points` | `list[Scatter]`，2N 条（默认 24） |
| `stars` | 多层星形（`flowers` 封装） | `ratio`,`M`,`N`,`rotation`（**弧度**）,`points` | `list[Scatter]`，2MN 条（默认 72） |

## 逐个函数

### `star(R=1, r=1, n=4, N=12, rotation=0, use_degree=True, color="#0F0", alpha=1, center=(0, 0), line_width=1, points=4, **kwargs)`

```python
from cprdspy import star_plt

traces = star_plt(R=1, r=1, n=4, N=4, rotation=0, points=100)
print(type(traces).__name__, len(traces))   # list 8
```

- `n` 控制每片花瓣的圆弧张角（`2π/n`），`N` 才是花瓣数量；`star(n=4, N=4)` 才是经典的四角星；
- `rotation` 按**度**（`use_degree=True`，内部走 `flower`，这一点是对的）；
- `points=4` 是默认采样数，意味着每段"弧"只有 4 个点，画出来是多边形棱角；
  要光滑请显式传 `points=100` 以上；
- `color` 默认是绿色 `"#0F0"`，不是 Plotly 默认蓝；
- 没有 `ratio`/`M`，做不了多层；多层请用 `stars`；
- `**kwargs` 会一路透传到 `go.Scatter`（`label`/`name`/`dash` 等可用）。

### `stars(R=1, r=1, n=4, ratio=√2, M=3, N=12, rotation=0, use_degree=True, ...)`

```python
from cprdspy import stars_plt

traces = stars_plt(R=1, r=1, n=4, ratio=1.4, M=2, N=8, rotation=0, points=100)
print(len(traces))   # 2 * 2 * 8 = 32
```

- 第 `j` 层半径为 `R·ratio^(j-1)`，共 `M` 层，每层 `N` 片；
- **`rotation` 实际按弧度处理**：`stars` 把它当作 `theta` 直接传给 `flowers`，
  而 `flowers` 内部不读 `use_degree`。实测 `stars(rotation=45)` 等价于 `stars(rotation=45-14π)`，
  也就是说 45 被当成 45 弧度（≈57.8°），不是 45°；
- 想转 45° 请写 `stars(rotation=np.deg2rad(45))`，或直接调 `flowers(theta=np.deg2rad(45))`：

```python
import numpy as np
from cprdspy import stars_plt

a = stars_plt(rotation=45, M=1, N=4, points=20)
b = stars_plt(rotation=45 - 7 * 2 * np.pi, M=1, N=4, points=20)
print(np.allclose(a[0].x, b[0].x))          # True：45 被当作 45 rad

c = stars_plt(rotation=np.deg2rad(45), M=1, N=4, points=20)
print(np.allclose(a[0].x, c[0].x))          # False：45 rad ≠ 45°
```

- `points` 同样默认 `4`，多层时每片都很粗糙；
- 没有 `label`/`name` 形参，但 `**kwargs` 可以透传 `label`；
- `alpha` 默认 1；`color` 默认 `"#0F0"`。

## 组合示例：单层四角星 + 多层星

```python
import plotly.graph_objects as go
from cprdspy import star_plt, stars_plt

traces = []
traces += star_plt(R=1, r=1, n=4, N=4, points=200, color="#1f77b4", line_width=2)
traces += stars_plt(R=1.6, r=1.6, n=6, ratio=1.35, M=2, N=6, points=120, color="#ff7f0e")

fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white", title="Stars combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("stars_combo.html")
```

## 常见坑

- **只返回 trace**：`star`/`stars` 都要 `go.Figure(data=...)` 才有图；
- **`points` 默认只有 4**：星形边缘是折线，想要圆弧感必须显式调大；
- **`star` 的 `rotation` 是度，`stars` 的 `rotation` 是弧度**：同一个参数名、不同单位，
  这是本目录最容易踩的坑（`stars` 的 `use_degree` 实际不起作用）；
- **`r`/`R` 的比例要满足花瓣条件**：`stars` 每层把 `R`、`r` 按同一个 `ratio` 缩放，比例不变；
  但如果初始就 `r <= R·sin(π/n)`，所有层都会是空花瓣（只打印提示，不报错）；
- **没有图例**：`star`/`stars` 内部不设置 `name`，靠 `label` 透传才会出现图例；
- **traces 可复用**：`fig.add_traces(other_traces)` 可把多组星形叠到同一张图，不会消耗 traces；
- **坐标轴不等比**会被拉扁；`show()` 要浏览器，`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Flowers](../Flowers/README.md) —— `star`/`stars` 的真正实现
- [Waves](../Waves/README.md) —— 另一种"重复图形"的生成方式
