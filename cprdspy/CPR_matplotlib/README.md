# cprdspy/CPR_matplotlib — matplotlib 后端总览

> 顶层入口：`cprdspy.<fn>_mpl`（如 `cprdspy.circle_mpl`、`cprdspy.flowers_mpl`、`cprdspy.arc_rotate_mpl`）
> 子包路径：`cprdspy.CPR_matplotlib.<子目录>.<模块>.<函数>`（如 `cprdspy.CPR_matplotlib.Circles.circle.circle`）
> 相关：[Circles](Circles/README.md) · [Arcs](Arcs/README.md) · [Dots](Dots/README.md) · [Lines](Lines/README.md) · [Stars](Stars/README.md) · [Waves](Waves/README.md) · [Flowers](Flowers/README.md) · [Spirals](Spirals/README.md) · [Cycloid](Cycloid/README.md) · [rotation](rotation/README.md) · [Move](Move/README.md)

## 这个目录是什么

`CPR_matplotlib` 是 cprdspy 的 **matplotlib 后端**：把同一套"圆 / 弧 / 螺线 / 花 / 星 / 波"的几何生成逻辑，画到 matplotlib 的 `Axes` 上。它和 `CPR_plotly`、`CPR_plotly1` 是**平行实现**——图形长得一样，但调用方式、返回值、收尾语法完全不同（见下一节对照表）。

在 CPR 体系里的位置：CPR 的底层是"旋转"这个动作（`rotor` / `motion` 内核），中间层是几何字母表（本目录的圆、弧、点、线、星、波、花、螺线、摆线），最上层才是具体作品。本目录负责把中间层落到**静态、可发表**的 2D 图上：没有动画、没有交互、没有浏览器，一张 `fig` 一条 `savefig` 就能进论文或海报。

子目录一共 11 个：

| 子目录 | 定位 | 公开函数数 |
|---|---|---|
| [Circles](Circles/README.md) | 圆、椭圆、同心圆 | 10 |
| [Arcs](Arcs/README.md) | 圆弧、椭圆弧、可旋转的弧 | 8 |
| [Dots](Dots/README.md) | 点集生成 + 绘制（两段式） | 5 |
| [Lines](Lines/README.md) | 线段连接 + 逐段上色（两段式） | 14 |
| [Stars](Stars/README.md) | 星形（Flowers 的窄封装） | 2 |
| [Waves](Waves/README.md) | 波形（同心圆簇的圆周阵列） | 8 |
| [Flowers](Flowers/README.md) | 花朵、花瓣、任意宽度花 | 花瓣/花一族 |
| [Spirals](Spirals/README.md) | 对数螺线、n 臂螺线、马蹄莲 | 5 |
| [Cycloid](Cycloid/README.md) | 摆线、环面结、傅里叶外摆线 | 摆线一族 |
| [rotation](rotation/README.md) | 任意图形 → 花瓣 → 多层花（P1/P2/P3） | `shape_*` 前缀 |
| [Move](Move/README.md) | matplotlib 版海龟绘图（动画/画布） | `move_*` 前缀 |

## 三套实现对照（最容易卡住的地方）

同一个名字，三种后端，三种用法：

| | `CPR_plotly`（经典） | `CPR_plotly1` | `CPR_matplotlib` |
|---|---|---|---|
| 顶层名字 | **原名**，如 `cprdspy.circle` | 原名 + `_plt`，如 `cprdspy.circle_plt` | 原名 + `_mpl`，如 `cprdspy.circle_mpl` |
| 返回什么 | `plotly.graph_objects.Figure` | `list[go.Scatter]`（trace 列表，**不是** Figure） | `Line2D` / `PathCollection` / `list[Line2D]` / `None` |
| 怎么出图 | 直接 `fig.show()` | 自己装：`go.Figure(data=traces).show()` | `plt.show()` 或 `plt.savefig(...)` |
| 怎么复用子图 | `fig.add_trace(...)` / `make_subplots` | 一个 `Figure` 里塞多组 trace | `ax=` 参数，或 `plt.sca(ax)` |
| 等比例 | `update_yaxes(scaleanchor="x")` | 同上 | `ax.set_aspect("equal")` |
| 依赖 | `plotly` | `plotly` | `matplotlib`（本机 Agg 可用） |

```python
import matplotlib.pyplot as plt
from cprdspy import circle, circle_plt, circle_mpl

fig_obj = circle(center=(0, 0), radius=1)   # 经典 plotly  -> go.Figure
traces = circle_plt(radius=1)               # plotly1      -> list[go.Scatter]
line = circle_mpl(radius=1)                 # matplotlib   -> Line2D（画在当前 ax 上）

print(type(fig_obj).__name__, type(traces).__name__, len(traces), type(line).__name__)
# Figure list 1 Line2D
```

几个必须知道的差异：

1. **经典版只覆盖了一部分名字**。`cprdspy.circle` 存在，但 `cprdspy.star`、`cprdspy.n_dots`、`cprdspy.wave` 都**不存在**——它们只有 `_plt` / `_mpl` 版本。
2. **签名不一样**。经典 `circle(center, radius, ...)` 前两个是必填；`_plt` / `_mpl` 是 `circle(radius=1, color="#0F0", ...)`，圆心叫 `center` 且有默认值。
3. **`_mpl` 不返回 Figure**。绝大多数函数画完就返回 `None`；少数返回 `Line2D`（`circle`、`arc(return_arc=True)`、`oval_arc`）、`PathCollection`（`draw_dots`）或 `list[Line2D]`（`draw_lines` 统一色时）。
4. 顶层 `cprdspy.__all__` 共 **417** 个名字，其中 `_mpl` 后缀 126 个、`_plt` 后缀 65 个；中文接口在 `CPR_cn`（原名，与子包同对象）。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import circle_mpl, arc_mpl, n_dots_mpl, draw_dots_mpl

fig, ax = plt.subplots(figsize=(5, 5))

circle_mpl(radius=1.0, color="#118AB2", linewidth=2, ax=ax)          # 底圈
arc_mpl(r=1.0, angle1=0, angle2=270, color="#EF476F", ax=ax)         # 3/4 圆弧
draw_dots_mpl(n_dots_mpl(12, R=1), size=40, color="#FFD166",
              show=False, ax=ax)                                      # 12 个点

# matplotlib 收尾四件套 ↓
ax.set_aspect("equal")        # 1. 等比例：否则圆会变椭圆
ax.axis("off")                # 2. 关坐标轴
plt.savefig("demo.png", dpi=200, bbox_inches="tight")   # 3. 存盘（可选）
plt.show()                    # 4. 显示（脚本里需要，notebook 可省）
```

## 通用约定：`ax`、收尾、保存

**所有绘制函数都画在 `ax` 上**：签名里通常有 `ax=None`，不传就落到 `plt.gca()`，传了就画进你的子图——这是把一个图形嵌进多面板布局的唯一正确姿势。

```python
import matplotlib.pyplot as plt
from cprdspy import circle_mpl, star_mpl

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
circle_mpl(radius=1, ax=axes[0])          # 画进左边子图

plt.sca(axes[1])                          # star 吞掉 ax=，要先用 sca 切当前轴
star_mpl(R=1, r=1, n=4, N=8, points=120)

for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

例外清单（这一层最容易踩空）：

| 情况 | 函数 | 正确做法 |
|---|---|---|
| 没有 `ax` 参数 | `ellipse`、`circle_p`、`draw_circle` | 先 `plt.sca(ax)`；或改用 `circle` / `ellipse_fill` |
| 有 `ax` 但被吞掉 | `star`、`stars` | 先 `plt.sca(ax)`，或改用 `flowers_mpl(ax=...)` |
| 有 `ax` 但不绘图 | `arc_dot`、`arc_dot_inverse`（强制 `plot=False`） | 把返回的 `(x, y)` 自己 `ax.plot` |
| 默认会自己 `plt.show()` | `draw_dots`、`draw_lines` 及 6 个 `draw_*` 包装（`show=True`） | 传 `show=False` |

**收尾语法**（matplotlib 三件套，每个 README 都重复给了一遍）：

```python
import matplotlib.pyplot as plt
from cprdspy import concentric_circles_mpl

fig, ax = plt.subplots(figsize=(6, 6))
concentric_circles_mpl(n=4, radius=1, param=0.2, ax=ax)

ax.set_aspect("equal")                     # 必写：数据坐标等比例
ax.axis("off")                             # 可选：去掉刻度坐标轴
fig.savefig("out.png", dpi=200, bbox_inches="tight")   # dpi 与裁边
plt.show()                                 # 交互式显示
```

`savefig` 的实用参数：`dpi`（200 起步）、`bbox_inches="tight"`（防裁边）、`transparent=True`（透明底）、`facecolor="white"`（压住保存时的透明背景）。`plt.savefig` 与 `fig.savefig` 等价，但**必须在 `plt.show()` 之前调用**——`show()` 之后当前 figure 可能已被清空。

## 导入方式速查

| 目标 | 推荐写法 | 等价写法 |
|---|---|---|
| 圆 | `from cprdspy import circle_mpl` | `from cprdspy.CPR_matplotlib.Circles.circle import circle` |
| 旋转弧 | `from cprdspy import arc_rotate_mpl` | `from cprdspy.CPR_matplotlib.Arcs.arc import arc_rotate` |
| 点集 | `from cprdspy import n_dots_mpl, draw_dots_mpl` | `from cprdspy.CPR_matplotlib.Dots.dot import n_dots, draw_dots` |
| 线段 | `from cprdspy import connect_mpl, draw_lines_mpl` | `from cprdspy.CPR_matplotlib.Lines.line import connect, draw_lines` |
| 星形 | `from cprdspy import star_mpl, stars_mpl` | `from cprdspy.CPR_matplotlib.Stars.star import star, stars` |
| 波形 | `from cprdspy import wave_geo_mpl` | `from cprdspy.CPR_matplotlib.Waves.wave import wave_geo` |
| 花朵 | `from cprdspy import flowers_mpl` | `from cprdspy.CPR_matplotlib.Flowers.flower import flowers` |
| 类 | `from cprdspy import Dots_mpl, Lines_mpl` | `from cprdspy.CPR_matplotlib.Dots.dot import Dots` |

规律：**函数/类名 + `_mpl`**。整个 family 在 `cprdspy.CPR_matplotlib` 命名空间里导出 229 个名字（含 `move_*`），但顶层只挑了其中一部分做 `_mpl` 别名——顶层没有的名字，走子包路径一定拿得到。

## 组合示例

六个目录拼成一张 2×3 画廊，一条命令出图：

```python
import matplotlib.pyplot as plt
from cprdspy import (circle_mpl, arc_mpl, n_dots_mpl, connect_mpl,
                     draw_dots_mpl, draw_lines_mpl, star_mpl, wave_geo_mpl)

fig, axes = plt.subplots(2, 3, figsize=(12, 8))

circle_mpl(radius=1, color="#118AB2", ax=axes[0][0])                       # Circles
arc_mpl(r=1, angle1=0, angle2=270, color="#EF476F", ax=axes[0][1])         # Arcs
dots = n_dots_mpl(8, R=1)                                                  # Dots
draw_dots_mpl(dots, size=40, show=False, ax=axes[0][2])
draw_lines_mpl(connect_mpl(dots), color_by="angle", cmap="hsv",            # Lines
               ax=axes[1][0], show=False)
plt.sca(axes[1][1])                                                        # Stars（吞 ax）
star_mpl(R=1, r=1, n=4, N=8, points=120, color="#06D6A0")
wave_geo_mpl(A=1.25, F=2, P=6, R=0.35, points=200, ax=axes[1][2])          # Waves

for ax in axes.ravel():
    ax.set_aspect("equal")
    ax.axis("off")
plt.tight_layout()
plt.savefig("gallery.png", dpi=120, bbox_inches="tight")
plt.show()
```

## 常见坑（family 级）

1. **等比例**：`ax.set_aspect("equal")` 不是装饰品。`circle`/`arc`/`concentric_*`/`draw_*` 会自己调；`draw_circle`、`circle_p` 只对当前轴 `plt.axis("equal")`；`ellipse` 完全不管（连等比例都不设），漏了就变扁椭圆。
2. **角度单位**：本 family 里"默认度"是主流（`arc`、`ellipse`、`n_dots`、`stars`、`wave` 全是 `use_degree=True`），但 `Lines.swastika` / `swastika_lines` / `Dots.rotate()` 用**弧度**，`metatron_cube` / `krystal_cube` 的 docstring 说是弧度、实际按度。以各目录 README 的"坑"为准。
3. **`direction` 支持度不一**：`Dots.n_dots_array` 认缩写 `"i"/"o"/"b"`；`Circles.concentric_circles` / `Waves` 只认全名，写缩写**不报错但要少画圈**。
4. **默认参数可能退化**：`wave_geo(A=1)` 公比为 1，簇内圆全部重合；`star()` 的 `points=4` 让花瓣变成菱形。默认值只保证"能跑"，不保证"好看"。
5. **返回 `None` 是常态**：想拿句柄先看该函数的"返回"列；`return_arc=True`、`plot=False` 这类开关要显式打开。
6. **`plt.savefig` 要在 `plt.show()` 之前**；`bbox_inches="tight"` 几乎总是要加。
7. **函数会污染当前 figure**：不传 `ax` 时它们都画到 `plt.gca()`，在同一个脚本里连续调用会越叠越多；多面板请显式传 `ax`，或每次 `plt.figure()` 新建。

## 这些文档的代码都能跑

本目录（以及下面 6 个形状目录）的每个 ```python 代码块，都用仓库里的校验器实跑过：

```bash
.venv/Scripts/python.exe tools/check_readme_snippets.py cprdspy/CPR_matplotlib
```

它会执行每个代码块、把 `plt.show()` / `fig.show()` 打桩成空操作、在临时目录里跑完就清理。所以你照着复制粘贴，不会因为"环境没弹窗"而失败。

## 相关文档

- [Circles](Circles/README.md) — 圆、椭圆、同心圆（10 个函数）
- [Arcs](Arcs/README.md) — 圆弧、椭圆弧、`arc_rotate`（8 个函数）
- [Dots](Dots/README.md) — 点集：`n_dots` / `draw_dots` / `n_dots_array`（5 个名字）
- [Lines](Lines/README.md) — `connect` / `connect_all` / `multi_polygon` / `draw_lines`（14 个函数）
- [Stars](Stars/README.md) — `star` / `stars`（2 个函数）
- [Waves](Waves/README.md) — 8 个波形函数
- [Flowers](Flowers/README.md) — 花朵与花瓣
- [Spirals](Spirals/README.md) — 对数螺线与 n 臂螺线
- [Cycloid](Cycloid/README.md) — 摆线与环面结
- [rotation](rotation/README.md) — 任意图形 → 花瓣 → 多层花（P1/P2/P3）
- [Move](Move/README.md) — matplotlib 海龟绘图
- [仓库根 README](../../README.md) — 安装、Rotor / Motion 内核、版本变化
