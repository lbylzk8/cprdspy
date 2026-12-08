# cprdspy/CPR_matplotlib/Arcs — 圆弧与椭圆弧

> 顶层入口：`cprdspy.arc_mpl`、`cprdspy.arc_rotate_mpl`、`cprdspy.oval_arc_mpl` …（本目录 8 个函数全部有 `_mpl` 别名）
> 子包路径：`cprdspy.CPR_matplotlib.Arcs.arc`（模块）→ `from cprdspy.CPR_matplotlib.Arcs.arc import arc`
> 相关：[../README.md](../README.md)（matplotlib 后端总览）· [../Circles/README.md](../Circles/README.md)

## 这个目录提供什么

Arcs 把圆（或椭圆）切下一段给你：要么用"圆心 + 两个端点"（`arc_point`），要么用"半径 + 起止角 + 旋转角"（`arc`），要么用椭圆半轴（`oval_arc`）。`direction` 决定顺时针（`"cw"`）还是逆时针（`"ccw"`）；带 `_inverse` 后缀的版本就是把 `direction` 默认值换成 `"cw"`。另外有三种"只要数据不要图"的入口（`arc_dot` / `arc_dot_inverse`）和一个"端点钉在 center、整体绕原点转"的 `arc_rotate`（花朵、螺线里大量复用）。所有绘制函数都是**画在 `ax` 上**的：`ax=` 复用子图，不传就用 `plt.gca()`；函数内部会 `ax.axis("equal")`，但**不会**替你 `plt.show()`。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import arc_mpl

fig, ax = plt.subplots(figsize=(5, 5))
arc_mpl(r=1.5, angle1=20, angle2=200, color="#EF476F", linewidth=2, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
# plt.savefig("arc.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import arc_mpl` | 顶层别名（`_mpl` = matplotlib 版），最常用 |
| `from cprdspy.CPR_matplotlib.Arcs.arc import arc` | 子包 + 模块路径，函数名不带后缀 |
| `from cprdspy.CPR_matplotlib.Arcs import arc` | `Arcs/__init__.py` 重导出同 8 个函数 |
| `import cprdspy.CPR_matplotlib.Arcs.arc` | 这样拿到的是**模块**，函数是 `...arc.arc` |

三套实现别混：`arc`（无后缀→经典 plotly，返回 `go.Figure`）/ `arc_plt`（trace 列表）/ `arc_mpl`（本目录，画在 `ax` 上）。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `arc_point` | 圆心 + 两定点画弧 | `center` `point1` `point2` `direction` `plot` `return_arc` | `None` / `Line2D` / `(x, y)` |
| `arc_point_inverse` | 同上，默认顺时针 | 同上（`direction="cw"`） | **永远 `None`** |
| `arc` | 半径 + 起止角画弧 | `r` `angle1` `angle2` `rotation` `use_degree` `direction` | `None` / `Line2D` / `(x, y)` |
| `arc_inverse` | 同上，默认顺时针 | 同上（`direction="cw"`） | **永远 `None`** |
| `arc_dot` | 只算弧上采样点 | `r` `angle1` `angle2` `points` | `(x, y)` 两个 ndarray |
| `arc_dot_inverse` | 只算反向弧采样点 | 同上 | `(x, y)` 两个 ndarray |
| `oval_arc` | 椭圆弧 | `a` `b` `angle1` `angle2` `angle`（椭圆旋转角） | `Line2D` / `(x, y)` |
| `arc_rotate` | a2 端点钉在 center、整体绕原点转 | `r` `rotation` `center` `direction` | `None` / `Line2D` / `(x, y)` |

## 逐个函数

### `arc_point(center=(0, 0), point1=(1, 0), point2=(-1, 0), color="#0f0", alpha=1, points=1000, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1, ax=None, plot=True, direction="ccw", return_arc=False, **kwargs)`

给圆心和两个端点角度上的点，画出这段弧。半径取 `point1` 到 `center` 的距离。

```python
import matplotlib.pyplot as plt
from cprdspy import arc_point_mpl

fig, ax = plt.subplots(figsize=(5, 5))
arc_point_mpl(center=(0, 0), point1=(1, 0), point2=(0, 1), direction="ccw",
              color="#118AB2", linewidth=2, ax=ax)
ax.set_aspect("equal")
plt.show()

# 只要数据：
# x, y = arc_point_mpl(center=(0, 0), point1=(1, 0), point2=(0, 1), plot=False)
```

返回值三态：`plot=False` 返回 `(x, y)`；`plot=True` 且 `return_arc=True` 返回 `Line2D`；其余返回 `None`（所以想看句柄必须显式 `return_arc=True`）。

坑：

1. 两个端点到圆心的距离不等时，函数只 `print` 一行 `Warning: radii differ (r1=..., r2=...); using r1 for arc`（**不是** `warnings` 警告，`warnings.filterwarnings` 拦不住），并且按 `point1` 的半径画——`point2` 不在弧上。
2. `point1` 或 `point2` 与 `center` 重合会抛 `ValueError: point1/point2 不应与 center 重合`。
3. `ax` 传布尔值会抛 `ValueError`：`if not plot` 要用 `plot=False`，不要 `ax=False`。
4. 默认 `points=(1,0)`/`(-1,0)` 是**上半圆**（逆时针 180°）；`direction="cw"` 时弧的起点变成 `point2`，返回的 `x[0]` 是 `(-1, 0)`。

### `arc_point_inverse(center=(0, 0), point1=(1, 0), point2=(-1, 0), ..., direction="cw", return_arc=False, **kwargs)`

就是 `arc_point(..., direction="cw")`，唯一的差别是默认顺时针。参数表与 `arc_point` 完全一致。

```python
import matplotlib.pyplot as plt
from cprdspy import arc_point_inverse_mpl

fig, ax = plt.subplots(figsize=(5, 5))
arc_point_inverse_mpl(point1=(1, 0), point2=(0, 1), color="#EF476F", ax=ax)  # 顺时针
ax.set_aspect("equal")
plt.show()
```

坑：

1. **永远返回 `None`**：源码只是调用 `arc_point(...)` 而没有 `return`，所以连 `return_arc=True`、`plot=False` 也拿不到东西。要数据请用 `arc_point(direction="cw", plot=False)`。
2. 其余坑同 `arc_point`（半径不一致只 `print`、重合点抛 `ValueError`）。

### `arc(r=1, angle1=45, angle2=135, rotation=0, color="#0f0", alpha=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="b", markeredgecolor="r", markeredgewidth=1, ax=None, use_degree=True, plot=True, direction="ccw", return_arc=False, **kwargs)`

最常用的一支：半径 + 起止角 + 整体旋转角。`use_degree=True`（默认）时三个角都是**度**，`False` 时是弧度。

```python
import matplotlib.pyplot as plt
from cprdspy import arc_mpl

fig, ax = plt.subplots(figsize=(5, 5))
arc_mpl(r=2, angle1=0, angle2=90, rotation=45, color="#06D6A0", linewidth=3, ax=ax)
ax.set_aspect("equal")
plt.show()

# 只取点（不画）：
# x, y = arc_mpl(r=2, angle1=0, angle2=90, plot=False)
```

坑：

1. 角度按 `direction` 方向从 `angle1` 走到 `angle2`，必要时自动补 2π：`direction="ccw"` 时 `(0°, 90°)` 是 90° 弧；`direction="cw"` 时会先给 `angle1` 加 2π，实际从 `angle2` 走到 `angle1`——**返回数组的顺序和端点也随之互换**。
2. `rotation` 是绕 `center` 的额外旋转，不是"起点角"：`rotation=45` 只是把整段弧转 45°，起止角的相对夹角不变。
3. `points` 是采样点数，默认 1000 很够；画很多段弧时可以降到 100–200 提速。
4. 设置 `label=` 会顺带 `ax.legend()`（与 `arc_point` 一致，`*_fill` 之外少见的自动图例）。

### `arc_inverse(r=1, angle1=45, angle2=135, rotation=0, ..., direction="cw", return_arc=False, **kwargs)`

`arc(..., direction="cw")` 的包装，默认顺时针。参数表与 `arc` 一致。

```python
import matplotlib.pyplot as plt
from cprdspy import arc_inverse_mpl, arc_mpl

fig, ax = plt.subplots(figsize=(5, 5))
arc_mpl(r=2, angle1=0, angle2=90, color="#118AB2", ax=ax)              # 逆时针
arc_inverse_mpl(r=1.5, angle1=0, angle2=90, color="#EF476F", ax=ax)    # 顺时针
ax.set_aspect("equal")
plt.show()
```

坑：

1. **永远返回 `None`**（源码没有 `return`），`return_arc=True` / `plot=False` 都拿不到值。
2. 顺时针时弧走的是 `angle2 → angle1`，所以 `(0°, 90°)` 会画成从 90° 回到 0° 的那一段；端点顺序也在变，别靠 `x[0]` 判断起点，除非你自己算过。

### `arc_dot(r=1, angle1=45, angle2=135, rotation=0, color="#0f0", alpha=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="b", markeredgecolor="r", markeredgewidth=1, ax=None, use_degree=True, **kwargs)`

"只要点不要图"：内部就是 `arc(..., plot=False, direction="ccw")`，返回 `(x, y)` 两个长度为 `points` 的 ndarray。

```python
import numpy as np
from cprdspy import arc_dot_mpl

x, y = arc_dot_mpl(r=1, angle1=0, angle2=180, points=5, use_degree=True)
print(np.round(x, 3), np.round(y, 3))     # 半圆上 5 个采样点
```

坑：

1. 返回**元组** `(x, y)`，不是 `Line2D`，也不是 `(2, N)` 数组。
2. 虽然签名里有 `ax`，但它被强制 `plot=False` 吃掉，**传了也不会画**（静默忽略）。
3. 默认 `angle1=45, angle2=135`，只给你 90° 的一小段；要整圆请 `angle1=0, angle2=360`。

### `arc_dot_inverse(r=1, angle1=45, angle2=135, ..., use_degree=True, **kwargs)`

`arc_dot` 的顺时针版（`direction="cw"`），同样只返回 `(x, y)`。

```python
from cprdspy import arc_dot_inverse_mpl

x, y = arc_dot_inverse_mpl(r=1, angle1=0, angle2=90)
print(len(x))    # 1000
```

坑：

1. 返回元组，不画图；`ax=` 同样被忽略。
2. 顺时针意味着点序反向，拿去 `ax.plot` 时线的走向会和 `arc_dot` 相反。

### `oval_arc(a=2, b=1, angle1=45, angle2=135, angle=0, color="#0f0", alpha=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, label=None, marker=None, markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1, ax=None, use_degree=True, plot=True, **kwargs)`

椭圆弧：`a`/`b` 是半长轴/半短轴，`angle1`/`angle2` 是**参数角**（不是椭圆上的极角），`angle` 是椭圆自身的旋转角。

```python
import matplotlib.pyplot as plt
from cprdspy import oval_arc_mpl

fig, ax = plt.subplots(figsize=(6, 4))
oval_arc_mpl(a=2, b=1, angle1=0, angle2=180, angle=30, color="#0F0", linewidth=2, ax=ax)
ax.set_aspect("equal")
plt.show()
```

坑：

1. 旋转参数叫 `angle` 而不是 `rotation`（其它函数都叫 `rotation`），抄错会变成 `**kwargs` 报错。
2. 没有 `direction`：`np.linspace(angle1, angle2)` 只按数值走，`angle1 > angle2` 就是反向；也**不**自动补 2π，所以 `angle1=350, angle2=10` 会给你一段几乎绕满整圈的弧。
3. `plot=True` 时**总是返回 `Line2D`**（唯一一个无条件返回句柄的函数）；`plot=False` 返回 `(x, y)`。

### `arc_rotate(r=1, angle1=45, angle2=135, rotation=0, color="#0f0", alpha=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, label=None, marker=None, markersize=6, markerfacecolor=None, markeredgecolor="k", markeredgewidth=1, ax=None, use_degree=True, plot=True, direction="ccw", return_arc=False, **kwargs)`

"端点钉住"的弧：把弧的 `angle2` 那一端平移到 `center`，然后整段绕**原点**旋转 `rotation`。做花瓣、螺线、连续臂状图案时用它把弧接到指定位置。

```python
import matplotlib.pyplot as plt
from cprdspy import arc_rotate_mpl

fig, ax = plt.subplots(figsize=(5, 5))
# 6 条弧，每条都钉在同一个 center 上，绕原点转 60° 排开
for i in range(6):
    arc_rotate_mpl(r=1, angle1=90, angle2=0, rotation=i * 60,
                   center=(0, 0), color="#118AB2", ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. `center` 是**端点落点**，不是圆心：真正的圆心在 `center - r*(cos(angle2), sin(angle2))`。
2. 旋转是绕**原点**（`(0,0)`）而不是绕 `center`：所以 `center=(1,0)` 时端点会被转到别处（例如 `rotation=90` 后落到 `(0,1)`）；只有 `center=(0,0)` 时"钉住"才字面成立。
3. 返回值同样是三态（`None` / `Line2D` / `(x, y)`），默认 `None`，要句柄得 `return_arc=True`。

## 组合示例

双色弓形 + 一条钉在原点的旋转弧，直接存图：

```python
import matplotlib.pyplot as plt
from cprdspy import arc_mpl, arc_inverse_mpl, arc_rotate_mpl

fig, ax = plt.subplots(figsize=(6, 6))

arc_mpl(r=2, angle1=0, angle2=90, color="#118AB2", linewidth=3, ax=ax)
arc_inverse_mpl(r=2, angle1=0, angle2=90, color="#EF476F", linewidth=3, ax=ax)

for i in range(4):
    arc_rotate_mpl(r=0.8, angle1=90, angle2=0, rotation=i * 90,
                   center=(0, 0), color="#FFD166", linewidth=2, ax=ax)

ax.set_aspect("equal")
ax.axis("off")
plt.savefig("arcs_demo.png", dpi=150, bbox_inches="tight")
plt.show()
```

## 常见坑

1. **`_inverse` 拿不到返回值**：`arc_inverse` / `arc_point_inverse` 永远 `None`。要数据就自己调 `arc(direction="cw", plot=False)` / `arc_point(direction="cw", plot=False)`。
2. **`arc_dot` 系列不画图**：签名里的 `ax` 是历史遗留，强制 `plot=False`，传了也白传。
3. **`return_arc` 才给句柄**：`arc`、`arc_point`、`arc_rotate` 默认返回 `None`；`oval_arc` 是个例外，`plot=True` 就一定回 `Line2D`。
4. **角度单位**：`use_degree=True` 是默认值，别把弧度直接塞进去（`angle2=3.14` 会被当成 3.14°）；`oval_arc` 的旋转角叫 `angle`。
5. **等比例**：这些函数内部都 `ax.axis("equal")`，但如果你随后又画了横纵比不同的东西、或手动设了 `ax.set_xlim/ylim`，记得再补一次 `ax.set_aspect("equal")`。
6. **`points` 与 `ax=`**：一段弧就是一条 `Line2D`（`ax.lines` 里 +1），想数"画了几段"直接看 `len(ax.lines)`。

## 相关文档

- [../README.md](../README.md) — matplotlib 后端总览（三套实现对照 / 目录导航）
- [../Circles/README.md](../Circles/README.md) — 圆、椭圆、同心圆
- [../Dots/README.md](../Dots/README.md) — 点集：`n_dots` / `draw_dots`
- [../Lines/README.md](../Lines/README.md) — 线段连接
- [../Stars/README.md](../Stars/README.md) — 星形
- [../Waves/README.md](../Waves/README.md) — 波形
- [../Flowers/README.md](../Flowers/README.md) — 花朵（大量使用 `arc_rotate`）
- [../Spirals/README.md](../Spirals/README.md) — 螺线
