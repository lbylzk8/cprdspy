# cprdspy/CPR_plotly1 — Plotly 函数式几何库总览

> 顶层别名：`cprdspy.<name>_plt`（65 个） · 子包：`cprdspy.CPR_plotly1.<Mod>.<mod>` · 仓库根：[../../README.md](../../README.md)
> 本文档对应 8 个子目录、65 个公开名字（63 个函数 + `Dots`/`Lines` 两个容器类）。

## 这个目录是什么

`CPR_plotly1` 是 CPR 几何图形库的 **Plotly 函数式实现**：8 个子包分别负责弧、圆、点、花、线、螺线、星、波形，
每个函数用 `numpy` 算好坐标，再包成 `plotly.graph_objects.Scatter` 返回。
它和旧版 `CPR_plotly`（配置式、返回 `Figure`）、`CPR_matplotlib`（直接画到 `Axes`）是**三套独立后端**，
函数名、参数、返回值都不一样。

**使用前必须记住一件事**：

```text
这些函数画的是"trace"，不是"图"。
trace 只是数据 + 样式的描述；不把它装进 go.Figure，就永远不会有图。
```

## 从函数到图：六步，缺一不可

```python
import plotly.graph_objects as go
from cprdspy import flowers_plt          # 顶层别名 = CPR_plotly1.flowers_plotly

traces = flowers_plt(R=1, r=1, n=6, ratio=1.3, M=2, N=8, points=200)  # 1) list[Scatter]，实测 32 条
fig = go.Figure(data=traces)                                          # 2) 装进 Figure —— 没有这一步就没有图
fig.update_layout(                                                    # 3) 尺寸/主题/标题/边距
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR plotly1",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)                       # 4) 锁定 1:1，否则图形被拉扁
fig.show()                                                            # 5) 浏览器/Notebook 交互显示
fig.write_html("plotly1.html")                                        # 6) 离线分享
# fig.write_image("plotly1.png", scale=2)                             # 需要额外安装：pip install kaleido
```

- 第 1 步的返回值类型是 `list[plotly.graph_objects.Scatter]`（本机实测），**不是 `Figure`**；
- 第 2 步是关键：不建 `Figure`，Notebook 里只会打印一列 `Scatter({...})` 文本，脚本里什么都不会发生；
- 第 4 步是"圆看起来像圆"的唯一保障：`width`/`height` 相等并不够，Plotly 默认绘图区是横向的；
- 同一批 `traces` 可以反复使用，`fig.add_traces(traces)` 能把它叠加到任意已有 Figure 上。

实测的链路行为：

```python
import plotly.graph_objects as go
import cprdspy
from cprdspy import circle_plt

traces = circle_plt(radius=1, points=200)
print(type(traces).__name__, len(traces))        # list 1
print(type(traces[0]).__name__)                  # Scatter
fig = go.Figure(data=traces)
print(type(fig).__name__, len(fig.data))         # Figure 1
print(cprdspy.flowers_plt is cprdspy.CPR_plotly1.flowers_plotly)   # True
print(cprdspy.flowers_plt is cprdspy.CPR_plotly1.Flowers.flowers)  # True
print(len(cprdspy.CPR_plotly1.__all__))                            # 65
print(len([n for n in dir(cprdspy) if n.endswith("_plt")]))        # 65
```

## 三套后端对照

| 后端 | 典型调用 | 返回 | 怎么显示 | 风格 |
|---|---|---|---|---|
| `CPR_plotly`（旧版） | `cprdspy.circle(center=(0, 0), radius=1)` | `go.Figure` | 直接 `fig.show()` | 配置对象/工厂（`CircleConfig` 等），`set_theme("dark")` 全局主题 |
| `CPR_plotly1`（本目录） | `cprdspy.circle_plt(radius=1)` | `list[go.Scatter]` | **必须** `go.Figure(data=traces)` | 函数式、无状态、可自由组合 trace |
| `CPR_matplotlib` | `cprdspy.circle_mpl(radius=1, ax=ax)` | `Line2D`（`flowers_mpl` 等返回 `None`） | `ax.set_aspect("equal")` + `plt.show()`/`savefig` | 直接画到 `Axes`，缺省用 `plt.gca()` |

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import cprdspy

fig_cls = cprdspy.circle(center=(0, 0), radius=1)   # 旧版：直接是 Figure
traces = cprdspy.circle_plt(radius=1)               # 本目录：list[Scatter]
fig_new = go.Figure(data=traces)

fig, ax = plt.subplots()
artist = cprdspy.circle_mpl(radius=1, ax=ax)        # matplotlib：Line2D
ax.set_aspect("equal")
print(type(fig_cls).__name__, type(traces).__name__, type(artist).__name__)  # Figure list Line2D
plt.close(fig)
```

怎么选：

- 要**一张图里混搭多个形状**、或把 trace 交给别的 Plotly 代码继续加工 → 用本目录（`_plt`）；
- 想一行出图、懒得建 Figure → 用旧版 `CPR_plotly` 的 `cprdspy.circle(...)`；
- 要出版级静态图、和 matplotlib 生态（`savefig`、`GridSpec`、`Axes`）配合 → 用 `_mpl`。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import flowers_plt` | **推荐**；顶层别名 = 去掉 `_plotly` 换 `_plt` |
| `from cprdspy.CPR_plotly1 import flowers_plotly` | family 根导出的原名（65 个都带 `_plotly`） |
| `from cprdspy.CPR_plotly1.Flowers import flowers` | 子包属性（`__init__.py` 已导出） |
| `from cprdspy.CPR_plotly1.Flowers.flower import flowers` | 模块文件路径（注意 `flower.py` 是**单数**） |

`cprdspy.CPR_plotly1.Flowers.flowers` 作为**属性**是函数；但
`import cprdspy.CPR_plotly1.Flowers.flowers` 会 `ModuleNotFoundError`（没有 `flowers.py`）。
映射规则统一为：`CPR_plotly1` 里的 `xxx_plotly` → 顶层 `cprdspy.xxx_plt`。

## 目录导航（8 个目录，65 个名字）

| 目录 | 内容 | 名字数 | README |
|---|---|---|---|
| `Arcs/` | 圆弧、过点弧、椭圆弧、旋转弧 | 8 | [Arcs/README.md](Arcs/README.md) |
| `Circles/` | 圆、椭圆、同心圆/椭圆（含填充） | 10 | [Circles/README.md](Circles/README.md) |
| `Dots/` | `Dots` 容器、点阵生成与散点渲染 | 5 | [Dots/README.md](Dots/README.md) |
| `Flowers/` | 花瓣、单层/多层花、椭圆花 | 13 | [Flowers/README.md](Flowers/README.md) |
| `Lines/` | `Lines` 容器、多边形、Metatron/Krystal 立方体、卍字 | 14 | [Lines/README.md](Lines/README.md) |
| `Spirals/` | 对数螺线、n 边形螺线、马蹄莲 | 5 | [Spirals/README.md](Spirals/README.md) |
| `Stars/` | 星形（`flower`/`flowers` 封装） | 2 | [Stars/README.md](Stars/README.md) |
| `Waves/` | 同心圆族排成的波形 | 8 | [Waves/README.md](Waves/README.md) |

全部名字（`_plt` 别名；原名把 `_plt` 换成 `_plotly`）：

- **Arcs**：`arc_point`、`arc_point_inverse`、`arc`、`arc_inverse`、`arc_dot`、`arc_dot_inverse`、`oval_arc`、`arc_rotate`
- **Circles**：`circle`、`circle_fill`、`draw_circle`、`circle_p`、`ellipse`、`ellipse_fill`、
  `concentric_circles`、`concentric_circles_fill`、`concentric_ellipse`、`concentric_ellipse_fill`
- **Dots**：`Dots`、`n_dots`、`draw_dots`、`n_dots_array`、`draw_n_dots_array`
- **Flowers**：`flower_petal`、`flower_petal_fill`、`flower`、`flower_fill`、`flowers`、`rotate_point`、
  `oval_petal_a`、`oval_petal`、`oval_petal_fill`、`oval_flower`、`oval_flower_fill`、`oval_flower_a`、`oval_flower_a_fill`
- **Lines**：`Lines`、`connect`、`connect_all`、`multi_polygon`、`metatron_cube`、`krystal_cube`、
  `swastika`、`swastika_lines`、`draw_lines`、`draw_multi_polygon`、`draw_metatron_cube`、
  `draw_krystal_cube`、`draw_swastika`、`draw_swastikas`
- **Spirals**：`logSpiral`、`nSpiral`、`nSpirals`、`calla_petal`、`calla`
- **Stars**：`star`、`stars`
- **Waves**：`wave`、`wave_fill`、`wave_wave`、`wave_wave_fill`、`wave_ari`、`wave_ari_fill`、`wave_geo`、`wave_geo_fill`

## 返回类型速查（实测，默认参数）

| 返回 | 数量 | 代表 |
|---|---|---|
| `list[go.Scatter]` | 50 | 绝大多数绘制函数，如 `circle_plt`、`flower_plt`、`wave_plt` |
| `Dots` | 3 | `n_dots`、`n_dots_array`、`swastika` |
| `Lines` | 6 | `connect`、`connect_all`、`multi_polygon`、`metatron_cube`、`krystal_cube`、`swastika_lines` |
| `(ndarray, ndarray)` 元组 | 3 | `arc_dot`、`arc_dot_inverse`、`rotate_point` |
| `go.Figure` | 1 | `draw_circle`（唯一已经建好 Figure 的函数） |
| 容器类本身 | 2 | `Dots`、`Lines` |

注意"默认参数"四个字：`flower_petal(plot=False)` 返回 4 元组、`logSpiral(plot=False)` 返回 `(x, y)`、
`oval_petal(plot=False)` 返回 4 个数组——`plot=False` 时它们都不返回 trace。

## 组合示例：同一 Figure 叠加多组 traces

```python
import plotly.graph_objects as go
from cprdspy import flowers_plt, circle_plt, star_plt

base = flowers_plt(R=1, r=1, n=6, ratio=1.3, M=2, N=8, points=200, color="#1f77b4")  # 32 条
fig = go.Figure(data=base)

fig.add_traces(circle_plt(radius=2.2, color="#dddddd", points=300))   # 复用：再追加一组 traces
fig.add_traces(star_plt(R=1.4, r=1.4, n=6, N=6, points=80, color="#ff7f0e"))

fig.update_layout(width=650, height=650, template="plotly_white", title="plotly1 combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("plotly1_combo.html")
```

- `go.Figure(data=traces)` 和 `fig.add_traces(traces)` 都接受 `list[Scatter]`，所以可以任意拼装；
- 同一个 `traces` 列表可以同时给多个 Figure，不会被"消耗"；
- 想给整张图加统一边框/背景，用 `update_layout(plot_bgcolor=..., paper_bgcolor=...)`。

## 常见坑（跨目录）

- **不装 Figure 就没有图**：函数返回 `list[Scatter]`，不是 Figure；直接运行只有文本。
- **`show()` 需要浏览器**：无头/服务器环境用 `fig.write_html("x.html")`；导出 PNG 需 `pip install kaleido`，
  否则报 `ValueError: ... requires the Kaleido package`（本机未安装，实测如此）。
- **坐标轴不等比会被拉扁**：`fig.update_yaxes(scaleanchor="x", scaleratio=1)`，圆/螺线/星形都依赖它。
- **返回类型不统一**：`draw_circle` → `Figure`；`n_dots`/`n_dots_array`/`swastika` → `Dots`；
  `connect` 等 → `Lines`；`arc_dot` 等 → `tuple`；不要一律当列表处理。
- **单位不统一**：多数 `rotation=` 默认度；`flowers` 的 `theta`、`stars` 的 `rotation`、
  `swastika`/`swastika_lines` 的 `rotation`、`Dots.rotate`、`rotate_point` 都是**弧度**。
- **已知实现缺陷**（详见各子目录）：`Dots.rotate` 原地别名导致旋转结果错误；
  `draw_lines(color_by=...)` 与数值 `color` 在 matplotlib ≥ 3.9 下因 `cm.get_cmap` 被移除而 `AttributeError`；
  `flower_petal(return_petal=True)` 返回字符串列表、`go.Figure` 会拒绝；`calla(N>12)` 因默认颜色列表只有 12 个而 `IndexError`。
- **环境**：Python 3.13.5、plotly 6.9.0、matplotlib 3.11.1、kaleido 未安装（2026-12 实测）。
- 同目录的 `test.ipynb` / `test_all.ipynb` 是历史手工试验（几十 MB），不要当文档入口。

## 相关文档

- [Arcs](Arcs/README.md) · [Circles](Circles/README.md) · [Dots](Dots/README.md) · [Flowers](Flowers/README.md)
- [Lines](Lines/README.md) · [Spirals](Spirals/README.md) · [Stars](Stars/README.md) · [Waves](Waves/README.md)
- 仓库根文档：[../../README.md](../../README.md)
