# cprdspy/CPR_matplotlib/Circles — 圆、椭圆与同心圆

> 顶层入口：`cprdspy.circle_mpl`、`cprdspy.circle_fill_mpl`、`cprdspy.ellipse_mpl` …（本目录共 10 个函数全部有 `_mpl` 别名）
> 子包路径：`cprdspy.CPR_matplotlib.Circles.circle`（模块）→ `from cprdspy.CPR_matplotlib.Circles.circle import circle`
> 相关：[../README.md](../README.md)（matplotlib 后端总览）

## 这个目录提供什么

Circles 是 CPR_matplotlib 里最基础的一层：把"圆"和"椭圆"变成一条由 `points` 个采样点组成的折线，然后交给 `ax.plot` / `ax.fill` 画出来。上面再叠一层"同心"逻辑——同一圆心、半径按等差数列（`mode="arithmetic"`）或等比数列（`mode="geometric"`）向外/向内/双向铺开，落到图上就是一环套一环的纹样。Waves 目录的波形、Flowers 的某些层次，本质上都是在复用这里的 `concentric_circles`。所有函数都是"画在 `ax` 上"的：传 `ax=` 就画进你的子图，不传就用 `plt.gca()`；它们**都不会自己 show**，收尾要你自己 `plt.show()` 或 `plt.savefig()`。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import circle_mpl, concentric_circles_mpl

fig, ax = plt.subplots(figsize=(5, 5))
circle_mpl(radius=1.0, color="#0F0", linewidth=2, ax=ax)          # 外圈
concentric_circles_mpl(n=4, radius=0.6, param=0.12, ax=ax)        # 内圈同心圆
ax.set_aspect("equal")        # 必须：否则圆会被拉成椭圆
ax.axis("off")                # 只要图形不要坐标轴
plt.show()                    # 脚本里需要；notebook 里可以省
# plt.savefig("circles.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import circle_mpl` | 顶层别名，`_mpl` 后缀 = matplotlib 版，最省事 |
| `from cprdspy.CPR_matplotlib.Circles.circle import circle` | 子包 + 模块路径，函数名不带后缀 |
| `from cprdspy.CPR_matplotlib.Circles import circle` | `Circles/__init__.py` 已重导出同 10 个函数 |
| `import cprdspy.CPR_matplotlib.Circles.circle` | 注意：这样拿到的是**模块**，函数是 `...circle.circle` |

三套实现别混：`circle`（无后缀，`CPR_plotly` 经典版，返回 `go.Figure`）/ `circle_plt`（trace 列表）/ `circle_mpl`（本目录，画在 `ax` 上）。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `circle` | 画一个圆 | `radius` `center` `points` `ax` | `Line2D` |
| `circle_fill` | 画带填充的圆 | `fill_color` `fill_alpha` `edge_color` `ax` | `None` |
| `draw_circle` | 老式画圆（无 `ax`） | `radius` `center` | `None` |
| `circle_p` | 由"圆心 + 圆上一点"定圆 | `center` `point` `color` | `None` |
| `ellipse` | 画椭圆 | `a` `b` `rotation` `use_degree` | `None` |
| `ellipse_fill` | 画带填充的椭圆 | `a` `b` `fill_color` `ax` | `None` |
| `concentric_circles` | 同心圆（等差/等比） | `n` `radius` `param` `mode` `direction` | `None` |
| `concentric_circles_fill` | 带填充的同心圆 | 同上 + `fill_*` `edge_*` | `None` |
| `concentric_ellipse` | 同心椭圆（等差/等比） | `n` `a` `b` `param` `mode` `rotation` | `None` |
| `concentric_ellipse_fill` | 带填充的同心椭圆 | 同上 + `fill_*` `edge_*` | `None` |

## 逐个函数

### `circle(radius=1, color="#0F0", alpha=1, center=(0, 0), points=100, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1, ax=None, **kwargs)`

画圆：`points` 个采样点连成闭合折线。`center` 是圆心元组，`**kwargs` 原样透传给 `ax.plot`（`zorder`、`clip_on`、`dash_capstyle` 都能用）。

```python
import matplotlib.pyplot as plt
from cprdspy import circle_mpl

fig, ax = plt.subplots(figsize=(5, 5))
line = circle_mpl(radius=2, center=(1, 1), color="#0F0", linewidth=2, ax=ax)
ax.set_aspect("equal")
plt.show()

# line 是 matplotlib.lines.Line2D，可以继续改样式：
# line.set_linestyle("--")
```

坑：

1. 函数内部会调用 `ax.axis("equal")`，但它不会替你 `plt.show()`，也不会关坐标轴。
2. `points` 是采样点数：`points=100` 看着够圆，放大到屏幕上就可能看出多边形，`points=400` 更稳。
3. `label=` 只把标签挂到 `Line2D` 上，**不会**自动生成图例，需要自己 `ax.legend()`（只有 `*_fill` 系列会替你调 `ax.legend()`）。

### `circle_fill(radius=1, color="#0F0", alpha=1, fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, center=(0, 0), points=100, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1, ax=None, **kwargs)`

`circle` 的填充版：先 `ax.fill` 铺色，再用 `ax.plot` 描边。`fill_color`/`edge_color` 省略时会回退：`fill_color → edge_color → color`，`edge_color → color`；`edge_width → linewidth`，`edge_style → linestyle`。

```python
import matplotlib.pyplot as plt
from cprdspy import circle_fill_mpl

fig, ax = plt.subplots(figsize=(5, 5))
circle_fill_mpl(radius=1, fill_color="#FFD166", fill_alpha=0.6,
                edge_color="#333", edge_width=2, label="圆", ax=ax)
ax.set_aspect("equal")
plt.show()          # label 非空时函数内部已调用 ax.legend()
```

坑：

1. 返回 `None`，拿不到 `Line2D`/`Polygon`；要改样式就在调用时传参。
2. 同一个 `ax` 上叠多个填充圆时，后画的会盖住先画的——想留出层次就调低 `fill_alpha`（默认 0.3）或调 `zorder`。
3. `alpha` 只管描边，填充透明度是独立的 `fill_alpha`。

### `draw_circle(radius=1, color="#0F0", alpha=1, center=(0, 0), points=100, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1)`

最老的写法：内部直接 `plt.plot` + `plt.axis("equal")`，**没有 `ax` 参数**，只能画在当前坐标轴上。

```python
import matplotlib.pyplot as plt
from cprdspy import draw_circle_mpl

plt.figure(figsize=(5, 5))
draw_circle_mpl(radius=1, color="#0F0", linewidth=2)
plt.axis("equal")
plt.show()
```

坑：

1. 传 `ax=` 会直接 `TypeError: draw_circle() got an unexpected keyword argument 'ax'`；要子图请用 `circle`。
2. 返回 `None`。
3. 新代码统一用 `circle`，`draw_circle` 只为兼容老脚本存在。

### `circle_p(center, point, color="b")`

只给圆心和圆上任意一点，半径自动取两点距离。适合"点一下就从圆心连到那个点画个圆"的场景。

```python
import matplotlib.pyplot as plt
from cprdspy import circle_p_mpl

plt.figure(figsize=(5, 5))
circle_p_mpl(center=(0, 0), point=(2, 1), color="b")   # 半径 = sqrt(5)
plt.axis("equal")
plt.show()
```

坑：

1. 两个参数都没有默认值，必须传；`color` 之外没有线宽、点数等参数（`points` 写死 100）。
2. 同样没有 `ax` 参数，只能画在当前坐标轴；也没有 `plt.axis("equal")` 之外的自适应。
3. 返回 `None`；半径不会回传，想算出来自己 `np.hypot(point[0]-center[0], point[1]-center[1])`。

### `ellipse(a=2, b=1, rotation=0, use_degree=True, color="#0f0", alpha=1, center=(0, 0), points=1000)`

画椭圆：`a` 半长轴、`b` 半短轴，`rotation` 在 `use_degree=True`（默认）下是**角度**。

```python
import matplotlib.pyplot as plt
from cprdspy import ellipse_mpl

plt.figure(figsize=(6, 4))
ellipse_mpl(a=2, b=1, rotation=30, color="#0f0")
plt.axis("equal")
plt.show()
```

坑：

1. 没有 `ax` 参数（传了会 `TypeError`），只能画在当前坐标轴。
2. 源码里写的是 `plt.plot(x, y, color, alpha)`——`alpha` 被当成**数据**而不是样式，所以 `alpha=` 不起作用，而且每次调用都会多出一条单点杂线（`ax.lines` 会多 1 条）。要透明请改用 `ellipse_fill`。
3. 函数自己**不**设置等比例，务必手动 `plt.axis("equal")`，否则椭圆比例是错的。

### `ellipse_fill(a=2, b=1, rotation=0, use_degree=True, color="#0f0", alpha=1, fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, center=(0, 0), points=1000, linestyle="-", linewidth=1, label=None, ax=None, **kwargs)`

`ellipse` 的填充版，有 `ax`、有填充/描边分离参数，回退规则与 `circle_fill` 一致。

```python
import matplotlib.pyplot as plt
from cprdspy import ellipse_fill_mpl

fig, ax = plt.subplots(figsize=(6, 4))
ellipse_fill_mpl(a=2, b=1, rotation=30, fill_color="#118AB2",
                 fill_alpha=0.4, edge_color="#073B4C", ax=ax)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 返回 `None`。
2. 会调用 `ax.axis("equal")`，但如果你在 `ax` 上又画了坐标范围更大的东西，需要自己再 `ax.autoscale_view()`。
3. `rotation` 的 `use_degree` 只影响旋转角，不影响 `a`/`b` 的单位。

### `concentric_circles(center=(0, 0), n=3, radius=1, param=0.5, mode="arithmetic", direction="both", color="#0F0", marker="o", alpha=1, points=200, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

同心圆主力函数。`param` 在 `mode="arithmetic"` 时是公差 `d`，在 `mode="geometric"` 时是公比 `q`；`direction` 决定往哪边长。基准半径 `radius` 那一圈永远会画。

```python
import matplotlib.pyplot as plt
from cprdspy import concentric_circles_mpl

fig, ax = plt.subplots(figsize=(5, 5))
# 等比、向外：基准 0.8 之外再长 4 圈 -> 0.8, 0.96, 1.152, 1.382, 1.659
concentric_circles_mpl(n=4, radius=0.8, param=1.2, mode="geometric",
                       direction="out", color="#0F0", ax=ax)
ax.set_aspect("equal")
plt.show()
```

圈数怎么算：`direction="both"` 生成 `2n` 个半径、`"out"`/`"in"` 生成 `n` 个，再加上基准 `radius`，去掉 `<=0` 的和重复值（集合去重）就是实际圈数。`n=3, radius=1, param=0.5, both` → 半径 `{0.5, 1, 1.5, 2, 2.5}`，共 5 圈 + 1 个圆心点。

坑：

1. `direction` 只认全名 `"both"` / `"out"` / `"in"`，**写 `"o"` 不会报错**，但会一个分支都不进，图上只剩基准圈（这是最容易静默出错的地方；Dots 目录的 `direction` 才支持缩写）。
2. `mode` 用首字母判断（`startswith("a")` / `startswith("g")`），所以 `"geo"` 也行；但 `param=0` 在等比模式下会抛 `ValueError`。
3. `show_center=True` 会额外画一个圆心标记（`marker="o"`），它也算一条 `Line2D`，数圈数时别把它算进去。
4. 半径 `<= 0` 的圈被静默丢掉：`n` 给大了、`param` 给大了，内圈会凭空变少。

### `concentric_circles_fill(center=(0, 0), n=3, radius=1, param=0.5, mode="arithmetic", direction="both", color="#0F0", alpha=1, fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, marker="o", points=200, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

带填充的同心圆：从最大圈到最小圈依次 `fill`（外层先铺、内层后铺），最后把所有边线统一叠在最上层。

```python
import matplotlib.pyplot as plt
from cprdspy import concentric_circles_fill_mpl

fig, ax = plt.subplots(figsize=(5, 5))
concentric_circles_fill_mpl(n=5, radius=1,
                            fill_color="#FFD166", fill_alpha=0.35,
                            edge_color="#EF476F", linewidth=1.2, ax=ax)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 因为是从大到小铺色，最终看上去是"一个大圆盘"：想看到每一环的颜色差异，得让 `fill_color` 随圈变化——本函数不支持逐圈配色，需要自己循环调用 `circle_fill`。
2. 返回 `None`，`PathCollection` 也拿不到。
3. 参数顺序与 `concentric_circles` 不完全一致（`fill_*` 插在 `alpha` 之后），位置传参容易错位，建议全部用关键字。

### `concentric_ellipse(center=(0, 0), n=3, a=2, b=1, param=0.5, mode="arithmetic", direction="both", rotation=0, color="#0F0", marker="o", alpha=1, points=200, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

同心椭圆。等差模式下 `param` 同时加到 `a` 和 `b` 上（保持长短轴差不变），等比模式下同时乘 `q`。

```python
import matplotlib.pyplot as plt
from cprdspy import concentric_ellipse_mpl

fig, ax = plt.subplots(figsize=(6, 4))
concentric_ellipse_mpl(n=3, a=2, b=1, param=0.4, rotation=25, ax=ax)
ax.set_aspect("equal")
plt.show()
```

坑：

1. `rotation` **只按角度制**处理（源码无条件 `np.deg2rad(rotation)`），没有 `use_degree` 开关。
2. `(a - i*d)` 或 `(b - i*d)` 变成非正数时该椭圆被静默丢弃，内层数量会少于预期。
3. 和 `concentric_circles` 一样，`direction` 只认全名。

### `concentric_ellipse_fill(center=(0, 0), n=3, a=2, b=1, param=0.5, mode="arithmetic", direction="both", rotation=0, color="#0F0", alpha=1, fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, marker="o", points=200, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

带填充的同心椭圆，填充策略与 `concentric_circles_fill` 相同（大到小铺、边线最上层）。

```python
import matplotlib.pyplot as plt
from cprdspy import concentric_ellipse_fill_mpl

fig, ax = plt.subplots(figsize=(6, 4))
concentric_ellipse_fill_mpl(n=4, a=2.2, b=1.2, param=1.15, mode="geometric",
                            fill_color="#06D6A0", fill_alpha=0.25,
                            edge_color="#073B4C", ax=ax)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 返回 `None`。
2. `rotation` 固定角度制；要弧度自己先 `np.rad2deg`。
3. 需要图例时自己 `ax.legend()`——本函数不接 `label`。

## 组合示例

一个可保存的同心靶：

```python
import matplotlib.pyplot as plt
from cprdspy import concentric_circles_fill_mpl, circle_mpl, ellipse_mpl

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))

concentric_circles_fill_mpl(n=6, radius=1, param=0.22, direction="out",
                            fill_color="#FFD166", fill_alpha=0.25,
                            edge_color="#EF476F", ax=ax1)
circle_mpl(radius=2.6, color="#073B4C", linewidth=2, ax=ax1)

# ellipse 没有 ax 参数：先用 plt.sca 切到 ax2 再调
plt.sca(ax2)
ellipse_mpl(a=1.6, b=0.9, rotation=20, color="#118AB2")

for ax in (ax1, ax2):
    ax.set_aspect("equal")
    ax.axis("off")

plt.savefig("circles_demo.png", dpi=150, bbox_inches="tight")
plt.show()
```

## 常见坑

1. **等比例**：`circle` / `*_fill` / `concentric_*` 内部会 `ax.axis("equal")`；`draw_circle` / `circle_p` 只对**当前**坐标轴做 `plt.axis("equal")`；`ellipse` 连这个都不做——画在子图上时务必自己补 `ax.set_aspect("equal")`。
2. **没有 `ax` 的三个函数**：`ellipse`、`circle_p`、`draw_circle`。要指定子图，先用 `plt.sca(ax)` 把当前坐标轴切过去。
3. **数据坐标 vs 像素**：`radius`、`center` 都是数据坐标；`ax.set_aspect("equal")` 之后"看起来圆"才成立。
4. **`*_fill` 不返回对象**：想要句柄请用非填充版，或直接用 matplotlib 原生 `ax.fill`。
5. **`param` 一词两义**：等差是公差、等比是公比，换 `mode` 时记得改数量级（`d=0.2` 与 `q=1.2` 才在同一个视觉量级）。
6. **保存要 `bbox_inches="tight"`**：图形贴边时 `savefig` 会被切掉一圈。

## 相关文档

- [../README.md](../README.md) — matplotlib 后端总览（三套实现对照 / 目录导航）
- [../Arcs/README.md](../Arcs/README.md) — 圆弧与椭圆弧
- [../Dots/README.md](../Dots/README.md) — 点集：`n_dots` / `draw_dots`
- [../Lines/README.md](../Lines/README.md) — 线段连接：`connect` / `draw_lines`
- [../Stars/README.md](../Stars/README.md) — 星形（内部复用花瓣逻辑）
- [../Waves/README.md](../Waves/README.md) — 波形（内部就是 `concentric_circles` 的阵列）
- [../Flowers/README.md](../Flowers/README.md) — 花朵
- [../Spirals/README.md](../Spirals/README.md) — 螺线
