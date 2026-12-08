# cprdspy/CPR_plotly1/Dots — 点集容器与点阵

> 顶层别名：`cprdspy.Dots_plt`、`n_dots_plt`、`draw_dots_plt`、`n_dots_array_plt`、`draw_n_dots_array_plt`（共 5 个）
> 子包：`cprdspy.CPR_plotly1.Dots.dot` · 相关：[../README.md](../README.md)

## 这个目录提供什么

这里不是"画点函数"，而是一套**点集数据结构 + 渲染器**：

- `n_dots` / `n_dots_array` 生成 `Dots` 对象（纯坐标，**不是 trace**）；
- `Dots` 支持 `+` 拼接、`sum(...)`、按索引取点、`.points/.x/.y`，以及 `scale` / `translate` 变换；
- `draw_dots` / `draw_n_dots_array` 才把 `Dots` 变成 `list[go.Scatter]`。

所以完整链路是：**`n_dots(...)` →（可选变换/拼接）→ `draw_dots(...)` → `go.Figure(data=traces)`**。
少了最后一步，Notebook 里只会显示一个 `Dots(n=12)` 的 repr，不会有任何图形。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import n_dots_plt, draw_dots_plt

dots = n_dots_plt(n=12, R=1)                  # 1a) Dots 对象（坐标容器，不是 trace）
traces = draw_dots_plt(dots, color="blue", size=6)   # 1b) list[Scatter]，1 条
fig = go.Figure(data=traces)                  # 2) 装进 Figure —— 否则没有图
fig.update_layout(                            # 3) 版式
    width=600, height=600,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR dots",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)  # 4) 等比例，否则点阵会被拉扁
fig.show()                                       # 5) 浏览器交互
fig.write_html("dots.html")                      # 6) 离线分享
# fig.write_image("dots.png", scale=2)          # 需要 pip install kaleido
```

- `n_dots_plt(...)` 返回 `Dots`，**不能**直接 `go.Figure(data=dots)`；
- `draw_dots_plt(...)` 返回 `list[Scatter]`（实测长度 1），这才是能进 Figure 的东西；
- 第 4 步对点阵同样重要：Plotly 默认绘图区横向，不加 `scaleanchor` 时正多边形会看起来被压扁。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import n_dots_plt, draw_dots_plt` | 推荐 |
| `from cprdspy.CPR_plotly1 import n_dots_plotly` | family 根 |
| `from cprdspy.CPR_plotly1.Dots import n_dots` | 子包属性 |
| `from cprdspy.CPR_plotly1.Dots.dot import n_dots` | 模块路径（文件名 `dot.py`） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 / 类 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `Dots` | 点集容器 | `points`（`(N,2)`） | `Dots` 实例 |
| `n_dots` | 生成单层 n 等分点 | `n`,`R`,`a`,`b`,`p`,`q`,`rotation`,`shape` | **`Dots`**（默认 12 点） |
| `draw_dots` | 把点集画成散点 trace | `dots`,`color`,`size`,`color_by`,`cmap` | `list[Scatter]`，1 条 |
| `n_dots_array` | 生成多层点阵 | `n`,`m`,`R`,`d_rotation`,`direction` | **`Dots`**（默认 72 点） |
| `draw_n_dots_array` | 生成并绘制多层点阵 | 上者 + 绘制参数 | `list[Scatter]`，1 条 |

## 逐个函数

### `Dots(points)` 容器

```python
import numpy as np
from cprdspy import Dots_plt, n_dots_plt

a = n_dots_plt(6, R=1)
b = n_dots_plt(6, R=2)
c = a + b                      # 拼接，仍是 Dots
print(repr(c), len(c), c.points.shape, c.x.shape)   # Dots(n=12) 12 (12, 2) (12,)
print(repr(sum([a, b])))       # 支持 sum() -> Dots(n=12)
print(c[0])                    # 按行取点 -> ndarray([x, y])
```

- `Dots` 是序列（`len()`、`[i]`）但**不是 trace 列表**；`go.Figure(data=c)` 会把它当成一堆坐标而报错；
- `.points` 是底层 `(N,2)` ndarray，`.x` / `.y` 是列视图；
- `rotate/scale/translate` 都是**原地修改**并返回 `self`，所以 `d2 = d.rotate(...)` 之后 `d` 也变了，需要保留原图请先 `Dots(d.points.copy())`；
- `rotate(angle)` 的角度单位是**弧度**（和本库其它 `rotation=` 默认度不同）。

> **实测坑（重要）**：`Dots.rotate()` 当前实现存在原地别名问题——先把第 0 列写回 `self._points`，
> 第 1 列又用已被覆盖的 `x` 视图计算，所以结果不是真正的旋转。
> 例如 `n_dots(4)` 的顶点 `(0,1)` 旋转 90° 后实测得到 `(-1,-1)`，正确结果应为 `(-1,0)`。
> 需要旋转请自己算：

```python
import numpy as np
from cprdspy import Dots_plt, n_dots_plt

a = np.deg2rad(45)
rot = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
d = n_dots_plt(8)
d2 = Dots_plt(d.points @ rot)     # 正确的旋转：行向量右乘旋转矩阵
print(d2.points[0])
```

### `n_dots(n=12, R=1, a=1, b=1, p=2, q=2, rotation=0, use_degree=True, shape="circle", center=(0, 0))`

```python
from cprdspy import n_dots_plt

d = n_dots_plt(n=8, R=2, rotation=22.5)
print(type(d).__name__, len(d))          # Dots 8
print(d.points[0])                       # 第一个点在正上方（+y）
```

- 角度从 `+90°` 起算：`n=4` 得到的是**菱形**（顶点朝上），不是边与坐标轴平行的正方形；
- `shape` 支持前缀匹配：`"c"`→圆、`"e"`→椭圆、`"s"`→超椭圆；非法值抛 `ValueError`；
- `shape="ellipse"` 时半轴是 `R*a` 与 `R*b`；`"superellipse"` 用 `p`/`q`（`p=q=2` 就是椭圆）；
- `rotation` 默认按**度**，`use_degree=False` 才按弧度。

### `draw_dots(dots, color="blue", size=6, alpha=1, color_by=None, cmap=None, name=None, ...)`

```python
from cprdspy import n_dots_plt, draw_dots_plt

dots = n_dots_plt(12, R=1)
traces = draw_dots_plt(dots, color_by="angle", size=9)
print(len(traces), traces[0].mode, len(traces[0].marker.color))   # 1 markers 12
```

- `dots` 可以是 `Dots`，也可以是任意 `(N,2)` 数组/列表；
- `color` 三种用法：颜色字符串（统一色）、颜色字符串列表（逐点色）、数值列表（逐点数值）；
- `color_by` 可选 `"index"`/`"angle"`/`"radius"`/`"x"`/`"y"`（支持前缀缩写），
  会自动生成数值并映射到 `colorscale`，默认 `"Viridis"`；
- `cmap` 是 **Plotly colorscale 名**（如 `"Viridis"`、`"Plasma"`），不是 matplotlib colormap 对象；
- `color_by` 与逐点颜色数组同时给时会 `warnings.warn` 并忽略颜色数组；
- `size` 可以是标量，也可以是逐点数组。

### `n_dots_array(n=12, m=3, R=1, d_rotation=0, direction="both", ...)`

```python
from cprdspy import n_dots_array_plt

d = n_dots_array_plt(n=6, m=3, R=1, direction="both")
print(type(d).__name__, len(d), d.points.shape)   # Dots 36 (36, 2)
```

- 共 `m` 层；`direction="both"` 时每层同时向内、向外各生成一圈，所以点是 `2*m*n` 个；
- 每层半径按 `R·cos(π/n)^(±i)` 缩放，`d_rotation` 让相邻层再错开一个角度（度）；
- `direction` 支持 `"in"/"out"/"both"` 及前缀缩写，非法值抛 `ValueError`；
- 返回仍是 `Dots`，要画图还得 `draw_dots` 或 `draw_n_dots_array`。

### `draw_n_dots_array(...)`

```python
from cprdspy import draw_n_dots_array_plt

traces = draw_n_dots_array_plt(n=6, m=3, color_by="radius", size=7)
print(len(traces), len(traces[0].x))   # 1 36
```

- 参数是 `n_dots_array` 与 `draw_dots` 的并集，返回 `list[Scatter]`（1 条）；
- 想给每一层不同颜色，目前只能分别调用后 `traces +=`，或拿到 trace 后自己拆 `marker.color`。

## 组合示例：三层点阵 + 连线

```python
import plotly.graph_objects as go
from cprdspy import n_dots_plt, n_dots_array_plt, draw_dots_plt, connect_plt, draw_lines_plt

traces = []
traces += draw_dots_plt(n_dots_plt(12, R=1), color="#1f77b4", size=6)
traces += draw_dots_plt(n_dots_array_plt(n=12, m=2, R=1.6), color_by="radius", size=5)
traces += draw_lines_plt(connect_plt(n_dots_plt(12, R=1), closed=True), color="#999999")

fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white", title="Dots combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("dots_combo.html")
```

## 常见坑

- **`n_dots` 不是画图函数**：返回 `Dots`，必须再 `draw_dots`，再 `go.Figure`；
- **不装 Figure 就没有图**：`draw_dots` 返回的仍是 `list[Scatter]`，不会自己显示；
- **`Dots.rotate` 结果不对**（原地别名 bug），需要旋转请用矩阵乘法重建 `Dots`；
- **`rotate` 用弧度**，而 `n_dots`/`n_dots_array` 的 `rotation`/`d_rotation` 默认用度；
- **`n=4` 是菱形**：角度从 +90° 起算，想要正放的正方形请再转 45°；
- **`color_by` 的 `cmap` 是 Plotly colorscale**，不是 matplotlib 的 colormap；
- **traces 可复用**：`fig.add_traces(other_traces)` 可以把多层点阵叠到同一张图，不会消耗 traces；
- **`show()` 要浏览器**：无头环境用 `write_html`；`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Lines](../Lines/README.md) —— 把点连成线/多边形
- [Flowers](../Flowers/README.md) —— 用点阵思路生成花瓣
