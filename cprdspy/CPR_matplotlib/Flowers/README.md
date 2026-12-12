# cprdspy/CPR_matplotlib/Flowers — 花瓣、花朵与填充花（matplotlib）

> 顶层入口：`cprdspy.flowers_mpl` / `cprdspy.flower_petal_mpl` / `cprdspy.flowers_fill_mpl` / `cprdspy.oval_flower_a_fill_mpl` …
> 子包：`cprdspy.CPR_matplotlib.Flowers.flowers` / `.flower` / `.flower_any` / `.flower_fill`
> 相关：[../README.md](../README.md)

## 这个目录提供什么

Flowers 是 CPR 体系里"花瓣 → 花朵 → 花墙"这一支，全部建立在 `CPR_matplotlib.Arcs`
（`arc` / `oval_arc`）之上：单片花瓣是两段圆弧或两段椭圆弧，花朵是把花瓣按角度排开，
多层花再把整层按比例缩放叠放。目录里共有 **51 个公开函数**，可以按"花瓣模型 × 排布方式"分成四块：

| 家族 | 文件 | 花瓣形状由什么决定 |
|---|---|---|
| 圆弧花瓣 | `flower.py` | `R`（花瓣圆心所在圆半径）、`r`（圆弧半径）、`n`（圆周等分数） |
| 任意宽度花瓣 | `flower_any.py` | `r`（圆弧半径）、`d`（两圆心间距，越接近 `2r` 越窄） |
| 椭圆花瓣 | `flower.py` | `a`（长半轴）、`b`（短半轴/y 半轴）、`d`（两椭圆圆心 y 向间距） |
| 排布/填充 | `flowers_reg.py`、`flowers_rot.py`、`flower_fill.py` | 复用上面三种花瓣，只改"层间距"和"逐层逐瓣配色" |

所有函数都**直接画到 `ax`**（缺省 `plt.gca()`），**不会自动 `show()`**；除
`plot=False` 的取坐标模式外，返回值都是 `None`。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_mpl

fig, ax = plt.subplots(figsize=(6, 6))
flowers_mpl(R=1, r=1, n=4, ratio=1.3, M=3, N=10, ax=ax)   # 3 层 × 10 瓣
ax.set_aspect("equal")
ax.axis("off")
plt.show()                        # 脚本里需要；notebook 可省
# plt.savefig("flower.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import flowers_mpl, flower_petal_mpl` | 顶层 `_mpl` 别名（推荐） |
| `from cprdspy import resolve_petal_colors, large_first` | 颜色工具在顶层**不带** `_mpl` |
| `from cprdspy.CPR_matplotlib.Flowers import flowers, flower, oval_petal` | 子包，原名 |
| `from cprdspy.CPR_matplotlib.Flowers.flower import flower_petal` | 单文件导入 |
| `cprdspy.CPR_matplotlib.flowers` | `CPR_matplotlib` 扁平命名（不带后缀） |

> ⚠️ **`flower_fill` 是唯一会被子模块名"抢走"的名字**：
> `from cprdspy.CPR_matplotlib.Flowers import flower_fill` 拿到的是 `flower_fill.py` 这个**模块**，
> 不是函数。用 `cprdspy.flower_fill_mpl`，或从 `...Flowers.flower import flower_fill` 导入。
> 另外 `rotate_point` 只在子包/`flower.py` 里，顶层没有 `rotate_point_mpl`。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `flower_petal` | 一片圆弧花瓣 | `R,r,n,rotation` | `None`；`plot=False` 时坐标元组 |
| `flower_petal_fill` | 一片圆弧花瓣（填充） | 同上 + `fill_color,fill_alpha,edge_*` | `None`；`plot=False` 时坐标元组 |
| `flower` | 单层圆弧花 | `R,r,n,N,rotation` | `None` |
| `flower_fill` | 单层圆弧花（填充） | 同上 + 填充参数 | `None` |
| `flowers` | 多层圆弧花 | `R,r,n,ratio,M,N,theta` | `None` |
| `rotate_point` | 点绕原点旋转（弧度） | `point, theta` | `tuple` |
| `oval_petal` | 一片椭圆花瓣 | `a,b,d,rotation,rot_by_center` | `None`；`plot=False` 时 `(x1,y1,x2,y2)` |
| `oval_petal_fill` | 一片椭圆花瓣（填充） | 同上 + 填充参数 | 同上 |
| `oval_petal_a` | 椭圆花瓣（简化版） | `a,b,d,rotation` | `None` |
| `oval_petal_c` | 椭圆花瓣（`rot_by_center="center"`，内尖在原点） | `a,b,d,rotation` | `None`；`plot=False` 时坐标 |
| `oval_petal_c_fill` | 中心汇聚椭圆花瓣（填充） | 同上 + 填充参数 | 同上 |
| `oval_flower` | 椭圆花（`rot_by_center=True`） | `a,b,d,n,rotation` | `None` |
| `oval_flower_a` | 椭圆花（`rot_by_center=False`） | 同上 | `None` |
| `oval_flower_c` | 椭圆花（`rot_by_center="center"`，花瓣汇聚于原点） | 同上 | `None` |
| `oval_flower_fill` / `oval_flower_a_fill` | 两种椭圆花（填充） | 同上 + `fill_color...` | `None` |
| `oval_flower_c_fill` | 中心汇聚椭圆花（填充） | 同上 + 填充参数 | `None` |
| `oval_flowers` | 椭圆多层花（星形 `rot_by_center=True` / 放射 `False`） | `a,b,d,ratio,M,N,rot_by_center,rotation` | `None` |
| `oval_flowers_a` | 椭圆多层花（`rot_by_center=False` 放射版） | `a,b,d,ratio,M,N,rotation` | `None` |
| `oval_flowers_c` | 椭圆多层花（`rot_by_center="center"` 中心汇聚版） | `a,b,d,ratio,M,N,rotation` | `None` |
| `petal_any` | 一片任意宽度花瓣 | `r,d,rotation` | `None`；`plot=False` 时坐标元组 |
| `petal_any_fill` | 一片任意宽度花瓣（填充） | 同上 + 填充参数 | 同上 |
| `flower_any` | 单层任意宽度花 | `r,d,N,rotation` | `None` |
| `flower_any_fill` | 单层任意宽度花（填充） | 同上 + 填充参数 | `None` |
| `flowers_any` | 多层任意宽度花 | `r,d,ratio,M,N,theta` | `None` |
| `flowers_any_fill` | 多层任意宽度花（填充，逐层逐瓣配色） | 同上 + `colors,fill_colors` | `None` |
| `flowers_reg` | 多层圆弧花，`ratio` 自动算 | `R,r,n,M,N,theta` | `None` |
| `flowers_any_reg` | 多层任意宽度花，`ratio` 自动算 | `r,d,M,N,theta` | `None` |
| `oval_flowers_reg` | 椭圆多层花，`ratio` 自动算（瓣尖落在上一层弧上） | `a,b,d,M,N,rot_by_center,rotation` | `None` |
| `oval_flowers_a_reg` | 椭圆多层花放射版，`ratio` 自动算 | `a,b,d,M,N,rotation` | `None` |
| `oval_flowers_c_reg` | 椭圆多层花中心汇聚版，`ratio` 自动算（内尖落在上一层弧上） | `a,b,d,M,N,rotation` | `None` |
| `oval_reg_ratio` | 椭圆规整层间比公式 | `a,b,d,N,rot_by_center` | `float` |
| `oval_reg_ratio_c` | 椭圆规整层间比公式（中心汇聚） | `a,b,d,N` | `float` |
| `flowers_rot` | 多层圆弧花，按步长 `theta` 旋转 | `R,r,n,ratio,M,N,theta,rotation` | `None` |
| `flowers_any_rot` | 多层任意宽度花，按步长旋转 | `r,d,ratio,M,N,theta,rotation` | `None` |
| `oval_flowers_c_rot` | 椭圆多层花（中心汇聚），按步长旋转 | `a,b,d,ratio,M,N,theta,rotation` | `None` |
| `flowers_fill` | `flowers` 的填充版 | `... colors,fill_colors` | `None` |
| `flowers_reg_fill` | `flowers_reg` 的填充版 | 同上 | `None` |
| `flowers_any_reg_fill` | `flowers_any_reg` 的填充版 | 同上 | `None` |
| `flowers_rot_fill` | `flowers_rot` 的填充版 | 同上 | `None` |
| `oval_flowers_fill` | `oval_flowers` 的填充版（星形/放射） | `... colors,fill_colors` | `None` |
| `oval_flowers_a_fill` | `oval_flowers_a` 的填充版（放射） | 同上 | `None` |
| `oval_flowers_reg_fill` | `oval_flowers_reg` 的填充版（自动 ratio） | 同上 | `None` |
| `oval_flowers_a_reg_fill` | `oval_flowers_a_reg` 的填充版（放射 + 自动 ratio） | 同上 | `None` |
| `oval_flowers_c_fill` | `oval_flowers_c` 的填充版（中心汇聚） | 同上 | `None` |
| `oval_flowers_c_reg_fill` | `oval_flowers_c_reg` 的填充版（中心汇聚 + 自动 ratio） | 同上 | `None` |
| `oval_flowers_c_rot_fill` | `oval_flowers_c_rot` 的填充版（中心汇聚 + 步长旋转） | 同上 | `None` |
| `flowers_any_rot_fill` | `flowers_any_rot` 的填充版 | 同上 | `None` |
| `resolve_petal_colors` | 把颜色参数展开成 `M×N` 矩阵 | `value,M,N,fallback` | `list[list]` |
| `resolve_fill_colors` | 解析逐层逐瓣填充色 | `fill_colors,fill_color,base_colors,M,N` | `list[list]` |
| `large_first` | 按半径从大到小返回层索引 | `scales` | `list[int]` |

## 三种花瓣模型（先看懂这个，后面全是排列）

### 1. 圆弧花瓣：`flower_petal` / `flower` / `flowers`

两段**半径同为 `r`** 的圆弧拼成一片花瓣，两个圆心都在半径 `R` 的圆上、与花瓣中轴成 `±π/n`：

```text
a0 = R·cos(π/n)            # 圆心在花瓣轴上的投影
a  = R·sin(π/n)            # 圆心到花瓣轴的距离
(花瓣必须 r > a；r = a 是临界情况，代码有单独分支但形状退化；
 r < a 时两弧不相交：打印提示并返回 None)

尖端： x = a0 + sqrt(r² − a²)
根部： x = (R − r)·cos(π/n)         # r = R 时正好是原点
半宽： y = r − a                    # 即花瓣在 y 方向的最大偏移
```

* `R` 是**外圆**（花瓣圆心所在的圆）半径，决定花瓣长度；`r` 是**内圆**（构成花瓣的圆弧）半径，决定胖瘦。
* `n` 是圆周等分数：每片花瓣占 `2π/n` 的圆心角，`n` 越大花瓣越细长。`n` 不是采样点数。
* `r = R` 时两弧在**原点**（花的中心）闭合，是最常见的"标准花"；`r ≠ R` 时根部不再交于原点
  （`r < R` 中心留洞，`r > R` 花瓣在根部交叉），想要任意宽度又完全闭合的花瓣请改用下一节的 `petal_any`。
* 单片取坐标：`flower_petal(..., plot=False)` 返回 `((c1x,c1y), (c2x,c2y), (x1,y1), (x2,y2))`；
  `flower_petal_fill(..., plot=False)` 返回 `(x1,y1,x2,y2)`。

### 2. 任意宽度花瓣：`petal_any` / `flowers_any`

同样是两段半径 `r` 的圆弧，但两个圆心沿花瓣**横向**相距 `d`（不再是固定 `±π/n`）：

```text
a = sqrt(r² − d²/4)        # 圆心到花瓣中点的距离
花瓣沿 x 从 0 到 2a，y 方向宽 2r − d
d = 0        → 两圆重合，花瓣退化为半径 r 的整圆
d → 2r       → 花瓣越来越窄
d = 2r       → 理论退化；实际 d 正好等于 2r 时 arc 会把 0° 弧补成 360°（画出两个整圆），
               请保持 d < 2r
```

* `d` 是**两圆心间距**，不是半径；`d` 越接近 `2r`，花瓣越窄。
* 花瓣形状只由 `(r, d)` 决定；`flowers_any` 的每一层把 `r` 和 `d` **同乘** `ratio**(j−1)`，
  所以各层形状相似、只是放大/缩小。
* `d > 2r` 时打印提示并返回 `None`（不抛异常）。

### 3. 椭圆花瓣：`oval_petal` / `oval_flower*`

一片花瓣 = 两个相同椭圆 `(x/a)² + ((y ∓ d/2)/b)² = 1` 的公共部分（透镜形）：

```text
β = arccos(d / (2b))                  # 截断角，只由 b、d 决定，与 a 无关
花瓣长 = 2a·sin β = 2a·sqrt(1 − (d/2b)²)
花瓣宽 = 2b − d
d = 0   → β = π/2，两段弧拼成完整椭圆
d → 2b  → 花瓣越来越窄（d = 2b 时退化成一个点）
```

* **约束：`b > 0` 且 `0 ≤ |d| ≤ 2b`**。超出时内部辅助函数 `oval_petal_beta` 抛 `ValueError`
  （`d` 是两椭圆中心的 y 方向距离，不是"花瓣宽度"）。`d` 传负数会按绝对值处理。
  这个辅助函数不在 `__all__` 里，一般不需要直接调用。
* `a` 只负责沿花瓣长轴拉伸，不改变"开口大小"——同样的 `d`、`b`，`a` 越大花瓣越长。

**`rot_by_center` 三种组装方式**（只影响"花瓣摆在哪"，不改变花瓣本身）：

| 取值 | 圆心怎么放 | 视觉 | 谁在用 |
|---|---|---|---|
| `True`（默认） | 圆心 `(0, ±d/2)`，围绕**原点**旋转 | 花瓣都穿过/靠近原点，`n` 片叠成"星形" | `oval_flower`、`oval_flower_fill` |
| `False` | 圆心先平移到 `(a, ±d/2)`，再围绕原点旋转 | 花瓣整体推到半径 `a` 处，尖端朝内，像一圈向外张开的花瓣 | `oval_flower_a`、`oval_flower_a_fill`、`oval_petal_a` |
| `"center"` | 圆心在 `(x0, ±d/2)`，`x0 = a·sinβ`，围绕原点旋转 | 内瓣尖正好落在**原点**、外瓣尖在 `2x0`，多层也层层汇聚 | `oval_petal_c`、`oval_flower_c`、`oval_flowers_c` 系列 |

> 为什么需要 `"center"`：`oval_petal` 的透镜形内尖在 `±x0`，而 `x0 = a·sinβ < a`，
> 所以放射模式 `_a` 会在中心留下半径 `a − x0 = a(1 − sinβ)` 的洞（圆透镜 `petal_any`
> 的 `x0 = a`，才没有这个问题）。`"center"` 把支撑椭圆中心挪到 `(x0, ±d/2)`，
> 让内尖恰好落在原点。推导与规整 `ratio` 公式见
> [docs/flower-petal-mathematics.md §5.6](../../../../docs/flower-petal-mathematics.md)。

## 排布方式：普通 / 规整（reg）/ 旋转（rot）

多层花都是"第 `j` 层（`j=1..M`）尺寸乘 `ratio**(j−1)`，再整体多转 `(j−1)·π/N`（错开半格）"：

| 函数组 | `ratio` | 每层相位 | `theta` 的含义 |
|---|---|---|---|
| `flowers` / `flowers_any` / `*_fill` | 手动传，默认 `√2`（逐层变大） | `(j−1)·π/N` | **相位偏移**（弧度；`use_degree=True` 才是度） |
| `flowers_reg` / `flowers_any_reg` / `*_reg_fill` | 自动：`cos(π/n)/cos(π/n+π/N)` 或任意宽度版对应公式 | 同上 | 相位偏移（**固定弧度**，没有 `use_degree` 参数） |
| `flowers_rot` / `flowers_any_rot` / `*_rot_fill` | 手动传 | **每层再多转 `j·theta`** | **逐层角度步长**（默认弧度） |

> `ratio > 1` 时"第 1 层最小、第 M 层最大"；`ratio < 1` 反过来。
> `flowers_reg` 的自动比例要求 `1/n + 1/N < 1/2`，否则 `cos(π/n+π/N) ≤ 0`：
> 等于 0 时 `ratio` 会爆掉，小于 0 时层会整体翻转。

## 逐个函数

### `flower_petal` / `flower_petal_fill`（单片圆弧花瓣）

```text
flower_petal(R=1, r=1, n=4, rotation=0, color="#0f0", alpha=1, center=(0,0),
             points=1000, linestyle="-", linewidth=1, label=None, marker=None,
             markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1,
             ax=None, plot_center=False, center_color="#0f0", center_size=8,
             use_degree=True, plot=True, direction="ccw", return_petal=False, **kwargs)
```

`rotation` 默认按**度**（`use_degree=True`）。`plot_center=True` 会把两段弧的圆心点出来（调试用）。
`flower_petal_fill` 在此基础上多出 `fill_color=None, fill_alpha=0.3, edge_color=None,
edge_width=None, edge_style=None` 五个填充参数。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import flower_petal_mpl, flower_petal_fill_mpl, petal_any_mpl, petal_any_fill_mpl
from cprdspy.CPR_matplotlib.Flowers.flower import rotate_point

fig, axes = plt.subplots(2, 2, figsize=(9, 9))
flower_petal_mpl(R=1, r=1, n=4, ax=axes[0, 0], color="#264653")
flower_petal_fill_mpl(R=1, r=1, n=4, fill_color="#e9c46a",
                      edge_color="#264653", ax=axes[0, 1])
petal_any_mpl(r=1, d=0.6, ax=axes[1, 0], color="#2a9d8f")
petal_any_fill_mpl(r=1, d=0.6, rotation=90, fill_color="#f4a261",
                   edge_color="#264653", ax=axes[1, 1])

# 只有 plot=False 才返回坐标：((c1x,c1y), (c2x,c2y), (x1,y1), (x2,y2))
c1, c2, (x1, y1), (x2, y2) = flower_petal_mpl(R=1, r=1, n=4, plot=False)
print(round(float(x1.max()), 3))                 # 1.414
print(rotate_point((1, 0), np.pi / 2))           # (6e-17, 1.0)

for ax in axes.ravel():
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

* 坑：`r < R·sin(π/n)` 时**不抛异常**，只打印"r<a,不能形成花瓣"并返回 `None`；
  画多层花时表现为"某一层集体消失"。
* 坑：`flower_petal` 的参数非常多且大量带默认值，位置传参极易错位——**一律用关键字**。
* 坑：`return_petal=True` 在 `plot=True` 时不会把 `Line2D` 返回出来（函数末尾仍返回 `None`）；
  想要数据请用 `plot=False`。
* 坑：填充版会调用 `ax.set_aspect("equal")`；纯线版通过 `arc` 也会设置，所以同一张图里
  后画的会覆盖前面的比例设置，最后统一设一次最稳。

### `flower` / `flower_fill`（单层圆弧花）

```text
flower(R=1, r=1, n=4, N=12, rotation=0, color="#0f0", alpha=1, center=(0,0),
       points=1000, linestyle="-", linewidth=1, label=None, marker=None,
       markersize=5, markerfacecolor="r", markeredgecolor="k", markeredgewidth=1,
       ax=None, plot_center=False, center_color="#0f0", center_size=8,
       use_degree=True, plot=True, direction="ccw", return_petal=False, **kwargs)
```

把 `N` 片 `flower_petal` 按 `rotation + i·360/N + 90`（或弧度版加 `π/2`）排开，
所以第一片花瓣指向 `rotation+90°` 方向。`flower_fill` 多出五个填充参数，其余相同。

```python
import matplotlib.pyplot as plt
from cprdspy import flower_mpl, flower_fill_mpl, flower_any_mpl, flower_any_fill_mpl

fig, axes = plt.subplots(2, 2, figsize=(9, 9))
flower_mpl(R=1, r=1, n=4, N=10, ax=axes[0, 0], color="#264653")
flower_fill_mpl(R=1, r=1, n=4, N=10, fill_color="#e9c46a", fill_alpha=0.5,
                edge_color="#264653", ax=axes[0, 1])
flower_any_mpl(r=1, d=0.5, N=10, rotation=90, ax=axes[1, 0], color="#2a9d8f")
flower_any_fill_mpl(r=1, d=0.5, N=10, fill_color="#f4a261", fill_alpha=0.5,
                    edge_color="#264653", ax=axes[1, 1])

for ax in axes.ravel():
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

* 坑：`flower` 默认 `use_degree=True`，`rotation` 是**度**；而 `flowers` 默认是**弧度**（见下）。
  同一个脚本里混用两种花时，这是最常见的错位来源。
* 坑：`N` 太大（> 60）时花瓣完全重叠成一团，起不到"加瓣"的效果。

### `flowers`（多层圆弧花，核心函数）

```text
flowers(R=1, r=1, n=4, ratio=√2, M=3, N=12, color="b", alpha=1, theta=0,
        center=(0,0), points=1000, linestyle="-", linewidth=1, label=None,
        marker=None, markersize=5, markerfacecolor="r", markeredgecolor="b",
        markeredgewidth=1, ax=None, plot_center=False, center_color="r",
        center_size=5, use_degree=False, plot=True, direction="ccw",
        return_flower=False, **kwargs)
```

几何含义（模型 1 的批量版）：

* `R` 外圆半径：每片花瓣的**两个圆心**都在半径 `R` 的圆上；`r` 内圆半径：花瓣圆弧的半径；
* `n` 圆周等分数：单片花瓣占 `2π/n`（`n` 越大越细长）；`N` 每层瓣数；`M` 层数；
* `ratio` 层间半径比：第 `j` 层用 `R·ratio**(j−1)`、`r·ratio**(j−1)`，默认 `√2` 且 `M=3` 时
  最外层是最内层的 2 倍；
* `theta` 是**相位偏移**（默认弧度），不是层间步长；层间错位固定为 `(j−1)·π/N`。

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_mpl

fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
flowers_mpl(R=1, r=1, n=4, ratio=1.3, M=3, N=8, ax=axes[0])          # 自定义 ratio
flowers_mpl(R=1, r=0.8, n=4, ratio=1.4, M=3, N=8, ax=axes[1])        # r<R：中心有洞
flowers_mpl(R=1, r=1, n=6, ratio=1.3, M=2, N=10, ax=axes[2])         # n 更大：花瓣更细
for ax, title in zip(axes, ("ratio=1.3", "r=0.8", "n=6")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title)
plt.show()
```

* 坑：默认 `use_degree=False`，`theta=30` 会被当成 30 弧度；要按度传请显式 `use_degree=True`。
* 坑：如果 `R` 太大导致 `r < R·sin(π/n)`，整个函数会安静地画出空白（每片花瓣打印提示）。
  先用单片 `flower_petal` 验证 `r > R·sin(π/n)`，再上多层。
* 坑：非填充版按 `j=1..M` 的顺序画（小层先、大层后，大层会盖住小层）；
  `*_fill` 版反过来先画大层（见后文），两者观感不同。

### `petal_any` / `flower_any` / `flowers_any`（任意宽度家族）

```text
petal_any(r=1, d=0.5, rotation=0, ...与 flower_petal 相同的样式参数...)
flower_any(r=1, d=0.5, N=12, rotation=0, ...)
flowers_any(r=1, d=0.5, ratio=√2, M=3, N=12, theta=0, use_degree=False, ...)
```

三个函数的参数只是把圆弧家族的 `R, n` 换成了 `d`：

* `petal_any(r, d)`：单片；形状由 `(r, d)` 唯一确定（公式见模型 2）；
* `flower_any(r, d, N)`：单层 `N` 片；
* `flowers_any(r, d, ratio, M, N)`：多层，每层 `r`、`d` 同乘 `ratio**(j−1)`，层间错开半格。

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_any_mpl, flowers_any_reg_mpl, flowers_any_rot_mpl

fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
flowers_any_mpl(r=1, d=0.6, ratio=1.3, M=3, N=8, ax=axes[0])
flowers_any_reg_mpl(r=1, d=0.6, M=3, N=8, ax=axes[1])
flowers_any_rot_mpl(r=1, d=0.6, ratio=1.3, M=3, N=8, theta=0.12, ax=axes[2])
for ax, title in zip(axes, ("flowers_any", "flowers_any_reg", "flowers_any_rot")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

* 坑：`d` 是**两圆心间距**，不是花瓣宽度；`d` 越接近 `2r` 花瓣越窄（`d=0` 是整圆）。
* 坑：`d = 2r` 时不是"退化成一点"，而是每段弧被补成整个圆（画出两个圆），务必 `d < 2r`。
* 坑：`flowers_any_reg` 会在内部算 `sqrt(r² − d²/4)`，`d > 2r` 时得到 `nan` 和
  `RuntimeWarning: invalid value encountered in sqrt`，图是空的——先检查 `d ≤ 2r`。

### `flowers_reg` / `flowers_any_reg`（层间距自动版）

```text
flowers_reg(R=1, r=1, n=4, M=3, N=12, color="b", alpha=1, theta=0, center=(0,0),
            points=1000, ...样式参数..., ax=None)          # 注意：没有 use_degree/plot/direction
flowers_any_reg(r=1, d=0.5, M=3, N=12, theta=0, color="#0f0", ... , ax=None)
```

`flowers_reg` 的 `ratio = cos(π/n) / cos(π/n + π/N)`；`flowers_any_reg` 的
`ratio = 1 / (cos(π/N) − (d/(2a))·sin(π/N))`，其中 `a = sqrt(r² − d²/4)`。
这个比例让相邻层的花瓣边缘刚好对齐，看起来比手调 `ratio` 更"规整"。

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_reg_mpl, flowers_any_reg_mpl

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
flowers_reg_mpl(R=1, r=1, n=4, M=3, N=8, ax=axes[0])
flowers_any_reg_mpl(r=1, d=0.6, M=3, N=8, ax=axes[1])
for ax, title in zip(axes, ("flowers_reg (n=4, N=8)", "flowers_any_reg (d=0.6)")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

* 坑：这两个函数**没有** `use_degree`、`plot`、`direction`、`plot_center` 参数；
  传了会直接 `TypeError: unexpected keyword argument`。`theta` 永远是弧度。
* 坑：`flowers_reg` 要求 `1/n + 1/N < 1/2`；例如 `n=3, N=3` 时 `ratio = −1`，层会翻转
  （`n=4, N=4` 时 `ratio` 会因除零而爆掉）。

### `oval_flowers` / `oval_flowers_reg`（椭圆多层花）

```text
oval_flowers(a=2, b=1, d=0.1, ratio=1.3, M=3, N=12, rot_by_center=True,
             rotation=0, use_degree=True, color="#0f0", alpha=1,
             center=(0,0), points=1000, ax=None)
oval_flowers_a(a=2, b=1, d=0.1, ratio=1.3, M=3, N=12, ...同上，无 rot_by_center...)
oval_flowers_c(a=2, b=1, d=0.1, ratio=1.3, M=3, N=12, ...同上，无 rot_by_center...)
oval_flowers_reg(a=2, b=1, d=0.1, M=3, N=12, rot_by_center=True, ...同上...)
oval_flowers_a_reg(a=2, b=1, d=0.1, M=3, N=12, ...同上，无 rot_by_center...)
oval_flowers_c_reg(a=2, b=1, d=0.1, M=3, N=12, ...同上，无 rot_by_center...)
oval_reg_ratio(a=2, b=1, d=0.1, N=12, rot_by_center=True) -> float
oval_reg_ratio_c(a=2, b=1, d=0.1, N=12) -> float
```

第 `j` 层把 `a、b、d` 同乘 `ratio**(j−1)`（形状不变），整体再多转 `(j−1)·π/N`，
把 `flowers` 的"缩放 + 错半格"搬到椭圆花瓣上。`rot_by_center` 选择三种组装：
`True` 星形（同 `oval_flower`），`False` 放射（同 `oval_flower_a`），
`"center"` 中心汇聚（同 `oval_flower_c`）。
放射模式另有便捷入口 `oval_flowers_a`（≡ `oval_flowers(rot_by_center=False)`）与
`oval_flowers_a_reg`（自动取放射分支的 `ratio`），顶层别名
`oval_flowers_a_mpl` / `oval_flowers_a_reg_mpl`。
中心汇聚另有 `oval_flowers_c`（≡ `oval_flowers(rot_by_center="center")`）与
`oval_flowers_c_reg`，顶层别名 `oval_flowers_c_mpl` / `oval_flowers_c_reg_mpl`。

`oval_flowers_reg` 自动取让"本层瓣尖恰好落在上一层相邻花瓣（多转 π/N）的下边界弧上"的
`ratio`——`flowers_reg` 的椭圆版。星形模式恒有唯一解；放射模式要求
`tan(π/N) ≤ (4b²−d²)/(4ad)`，花瓣太胖或 `N` 太小时无解并抛 `ValueError`。
中心汇聚模式 `oval_flowers_c_reg` 用另一条公式 `oval_reg_ratio_c`：
让本层**外瓣尖**（在径向距离 `2x0` 处）落在上一层相邻花瓣的下边界弧上，
存在条件为 `tan(π/N) < (b/a)·tanβ`，同样无解时抛 `ValueError`。
两组公式与证明见 `docs/flower-petal-mathematics.md` §5.3–5.4、§5.6。

```python
import matplotlib.pyplot as plt
from cprdspy import oval_flowers_mpl, oval_flowers_reg_mpl

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
oval_flowers_mpl(a=2, b=1, d=0.5, ratio=1.6, M=3, N=6, ax=axes[0])
oval_flowers_reg_mpl(a=2, b=1, d=0.5, M=3, N=6, ax=axes[1])
for ax, title in zip(axes, ("oval_flowers (ratio=1.6)", "oval_flowers_reg (自动 ratio)")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

```python
import matplotlib.pyplot as plt
from cprdspy import (oval_flowers_a_reg_mpl, oval_flowers_c_reg_mpl,
                     oval_reg_ratio_c_mpl)

print("中心汇聚 ratio =", round(oval_reg_ratio_c_mpl(a=1, b=1, d=1.53, N=12), 6))

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
oval_flowers_a_reg_mpl(a=1, b=1, d=1.53, M=3, N=12, ax=axes[0])
oval_flowers_c_reg_mpl(a=1, b=1, d=1.53, M=3, N=12, ax=axes[1])
for ax, title in zip(axes, ("oval_flowers_a_reg（中心留洞）",
                            "oval_flowers_c_reg（汇聚于原点）")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

* 注意：椭圆多层花默认**不像**圆弧花那样过原点（放射模式基部在 `a−x0`，星形模式瓣尖在 `±x0`），
  中心会留出小孔；要花瓣在原点汇聚请用 `oval_flowers_c` / `oval_flowers_c_reg`。
  `d = 0` 时每片花瓣退化为一个完整椭圆（`a = b` 时才是同心圆环）。
* 注意：`oval_flowers` 传的是角度制 `rotation`（与 `oval_flower` 一致），没有 `n` 参数，
  每层片数是 `N`。

### `flowers_rot` / `flowers_any_rot`（按角度步长旋转）

```text
flowers_rot(R=1, r=1, n=4, ratio=√2, M=3, N=12, color="b", alpha=1, theta=0,
            rotation=0, ..., use_degree=False, ax=None)
flowers_any_rot(r=1, d=0.5, ratio=√2, M=3, N=12, color="b", alpha=1, theta=0,
                rotation=0, ..., use_degree=False, ax=None)
```

第 `j` 层第 `i` 片的角度是 `2πi/N + π/2 + j·theta + rotation`。
和 `flowers` 的区别：那里的 `theta` 只是整体相位，这里的 `theta` 是**逐层递增的步长**，
`theta` 取得越大，外层相对内层扭得越厉害。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import flowers_rot_mpl, flowers_any_rot_mpl

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
flowers_rot_mpl(R=1, r=1, n=4, ratio=1.3, M=4, N=8, theta=np.pi / 16, ax=axes[0])
flowers_any_rot_mpl(r=1, d=0.6, ratio=1.3, M=4, N=8, theta=np.pi / 16, ax=axes[1])
for ax, title in zip(axes, ("flowers_rot", "flowers_any_rot")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title)
plt.show()
```

* 坑：`theta` 默认按**弧度**解释（`use_degree=False`）；写 `theta=15` 会扭 15 弧度，
  想传"15°"请 `theta=15, use_degree=True`。
* 坑：`theta` 与 `rotation` 是两回事：`rotation` 整体转，`theta` 逐层累加。

### 椭圆族：`oval_petal` / `oval_petal_fill` / `oval_petal_a` / `oval_petal_c`

```text
oval_petal(a=2, b=1, d=0.5, rotation=0, rot_by_center=True, color="#0f0", alpha=1,
           center=(0,0), points=1000, linestyle="-", linewidth=1, label=None,
           marker=None, markersize=5, markerfacecolor="r", markeredgecolor="k",
           markeredgewidth=1, ax=None, use_degree=True, plot=True, **kwargs)
oval_petal_fill(...同上 + fill_color=None, fill_alpha=0.3, edge_color=None,
                edge_width=None, edge_style=None...)
oval_petal_a(a, b, d, rotation=0, use_degree=True, color="b", alpha=1,
             center=(0,0), points=1000)        # 简化版：a/b/d 必填（无默认值）
oval_petal_c(...同 oval_petal，但固定 rot_by_center="center"...)
oval_petal_c_fill(...同 oval_petal_fill，但固定 rot_by_center="center"...)
```

`d` 必须在 `0 ≤ |d| ≤ 2b` 内，`b > 0`；`rotation` 默认按度。`oval_petal_a` 是早期简化版：
**没有 `ax`、没有 `plot` 参数、没有返回值**，只能画到 `plt.gca()`，而且花瓣会被推到 `(a, ±d/2)`
（等价于 `rot_by_center=False`），所以它是"单瓣"工具，拼花请用 `oval_flower_a`。
`oval_petal_c` / `oval_petal_c_fill` 是中心汇聚版：支撑椭圆圆心在 `(x0, ±d/2)`，
内尖落在原点、外尖在 `2x0`，参数与 `oval_petal` 完全一致（`rot_by_center` 已固定）。

```python
import matplotlib.pyplot as plt
from cprdspy import oval_petal_mpl, oval_petal_fill_mpl, oval_petal_a_mpl

fig, axes = plt.subplots(2, 2, figsize=(9, 9))
oval_petal_mpl(a=2, b=1, d=0.2, ax=axes[0, 0])
oval_petal_mpl(a=2, b=1, d=1.6, ax=axes[0, 1], color="#e76f51")     # d→2b：更窄
oval_petal_fill_mpl(a=2, b=1, d=0.6, ax=axes[1, 0],
                    fill_color="#e9c46a", edge_color="#264653")
plt.sca(axes[1, 1])
oval_petal_a_mpl(2, 1, 0.5)                                     # 只能画到当前轴

for ax, title in zip(axes.ravel(), ("oval_petal d=0.2", "oval_petal d=1.6",
                                    "oval_petal_fill", "oval_petal_a")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()

# d 越界：直接 ValueError
try:
    oval_petal_mpl(a=2, b=1, d=2.5)
except ValueError as exc:
    print("ValueError:", exc)
```

* 坑：`d > 2b` 抛 `ValueError`（"d 超过 2b：两个椭圆不再相交"），不是画个小花瓣；
  `d = 2b` 是允许的，但退化成一点。
* 坑：`oval_petal` 的 `a` 是**长半轴**、`b` 是**短半轴（y 方向）**，
  文档里"长轴/短轴"如果按直径理解会差 2 倍。
* 坑：`plot=False` 时返回 `(x1, y1, x2, y2)` 且不再需要 `ax`；`plot=True` 时返回 `None`。
* 坑：`oval_petal_a` 没有 `ax` 参数，别写成 `oval_petal_a(..., ax=ax)`（会 `TypeError`）。

### 椭圆花：`oval_flower` / `oval_flower_a` / `oval_flower_c` / `oval_flower_fill` / `oval_flower_a_fill` / `oval_flower_c_fill`

```text
oval_flower(a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True, color="#0f0",
            alpha=1, center=(0,0), points=1000)          # 无 ax / 无返回值
oval_flower_a(...同上...)                                 # rot_by_center=False
oval_flower_c(...同上...)                                 # rot_by_center="center"
oval_flower_fill(...同上 + fill_color, fill_alpha, edge_color, edge_width,
                 edge_style, ..., ax=None, plot=True, **kwargs)
oval_flower_a_fill(...同上...)                            # rot_by_center=False
oval_flower_c_fill(...同上...)                            # rot_by_center="center"
```

`oval_flower` 用 `rot_by_center=True`：花瓣都穿过原点，看起来像"星形"；
`oval_flower_a` 用 `rot_by_center=False`：花瓣被推到半径 `a` 处、尖端朝内，更像一朵花；
`oval_flower_c` 用 `rot_by_center="center"`：内瓣尖正好落在**原点**，整朵花从中心张开。
带 `_fill` 的三个版本接受 `ax=`；不带 `_fill` 的三个版本**没有 `ax`**。

```python
import matplotlib.pyplot as plt
from cprdspy import (oval_flower_mpl, oval_flower_a_mpl,
                     oval_flower_fill_mpl, oval_flower_a_fill_mpl)

fig, axes = plt.subplots(2, 2, figsize=(10, 10))

plt.sca(axes[0, 0]); oval_flower_mpl(a=2, b=1, d=0.6, n=8)
plt.sca(axes[0, 1]); oval_flower_a_mpl(a=2, b=1, d=0.6, n=8)

oval_flower_fill_mpl(a=2, b=1, d=0.6, n=8, ax=axes[1, 0],
                     fill_color="#e9c46a", fill_alpha=0.6, edge_color="#264653")
oval_flower_a_fill_mpl(a=2, b=1, d=0.6, n=8, ax=axes[1, 1],
                       fill_color="#e9c46a", fill_alpha=0.6, edge_color="#264653")

for ax, title in zip(axes.ravel(), ("oval_flower", "oval_flower_a",
                                    "oval_flower_fill", "oval_flower_a_fill")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

* 坑：`oval_flower` / `oval_flower_a` **没有 `ax` 参数**，想画进子图必须先 `plt.sca(ax)`。
* 坑：`d` 的约束同样是 `0 ≤ d ≤ 2b`；`b=1` 时 `d>2` 抛 `ValueError`。
* 坑：`oval_flower_fill` 的 `n` 片花瓣都调用 `oval_petal_fill`，所以边缘色由 `edge_color`
  统一控制（没有逐瓣配色）。

### 填充版：`flowers_fill` / `flowers_reg_fill` / `flowers_any_fill` / `flowers_any_reg_fill` / `flowers_rot_fill` / `flowers_any_rot_fill` / `oval_flowers*_fill`

这 13 个函数把上面的多层排布"填起来"（含椭圆族的 7 个），并且统一支持**逐层逐瓣配色**：

* `colors`：**描边**颜色。`None`（用 `color`）/ 单色 / 长度 `M` 的逐层序列 / `M×N` 矩阵；
* `fill_color`：全局填充色（覆盖 `colors` 推出的默认填充色）；
* `fill_colors`：逐层/逐瓣填充色，优先级最高（格式同 `colors`）；
* `fill_alpha`：填充透明度（默认 0.3，**与 `alpha` 独立**；`alpha` 只影响描边）；
* `edge_color / edge_width / edge_style`：全局边缘样式，`None` 时回退到该瓣的 `color / linewidth / linestyle`。

绘制顺序：`large_first(scales)` 先画**半径最大**的层，再画小层，所以小花瓣叠在大花瓣上面。
`colors` 里"逐层"指的是 `j=1..M` 这个顺序（`j=1` 是最小层）。

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import (flowers_fill_mpl, flowers_reg_fill_mpl,
                     flowers_any_fill_mpl, flowers_any_reg_fill_mpl,
                     flowers_rot_fill_mpl, flowers_any_rot_fill_mpl)

palette = ["#264653", "#2a9d8f", "#e9c46a"]
common = dict(M=3, N=8, colors=palette, fill_colors=palette,
              fill_alpha=0.55, alpha=0.7, edge_width=0.8)

fig, axes = plt.subplots(2, 3, figsize=(13, 8.5))
flowers_fill_mpl(**common, ax=axes[0, 0])
flowers_any_fill_mpl(r=1, d=0.6, **common, ax=axes[0, 1])
flowers_reg_fill_mpl(**common, ax=axes[0, 2])
flowers_any_reg_fill_mpl(r=1, d=0.6, **common, ax=axes[1, 0])
flowers_rot_fill_mpl(theta=np.pi / 16, **common, ax=axes[1, 1])
flowers_any_rot_fill_mpl(r=1, d=0.6, theta=np.pi / 16, **common, ax=axes[1, 2])

for ax, title in zip(axes.ravel(), ("flowers_fill", "flowers_any_fill", "flowers_reg_fill",
                                    "flowers_any_reg_fill", "flowers_rot_fill",
                                    "flowers_any_rot_fill")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=9)
plt.show()
```

* 坑：只有这 13 个**多层填充版**支持 `colors` / `fill_colors`；`flower_fill`、`flower_any_fill`、
  `petal_any_fill`、`flower_petal_fill`、`oval_petal_fill`、`oval_flower_fill`、
  `oval_flower_a_fill`、`oval_flower_c_fill`、`oval_petal_c_fill` 只有单一 `fill_color`。

椭圆多层花的 4 个填充版（星形 / 放射 × 手调 / 自动 ratio）：

```python
import matplotlib.pyplot as plt
from cprdspy import (oval_flowers_fill_mpl, oval_flowers_a_fill_mpl,
                     oval_flowers_reg_fill_mpl, oval_flowers_a_reg_fill_mpl)

palette = ["#264653", "#2a9d8f", "#e9c46a"]
common = dict(a=2, b=1, d=0.5, M=3, N=6, colors=palette, fill_colors=palette,
              fill_alpha=0.55, alpha=0.7, edge_width=0.8)

fig, axes = plt.subplots(1, 4, figsize=(15, 3.8))
oval_flowers_fill_mpl(ratio=1.6, **common, ax=axes[0])
oval_flowers_a_fill_mpl(ratio=2.4, **common, ax=axes[1])
oval_flowers_reg_fill_mpl(**common, ax=axes[2])
oval_flowers_a_reg_fill_mpl(**common, ax=axes[3])
for ax, title in zip(axes, ("oval_flowers_fill", "oval_flowers_a_fill",
                            "oval_flowers_reg_fill", "oval_flowers_a_reg_fill")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=8)
plt.show()
```

中心汇聚模式的 3 个填充版（手调 ratio / 自动 ratio / 步长旋转）：

```python
import matplotlib.pyplot as plt
from cprdspy import (oval_flowers_c_fill_mpl, oval_flowers_c_reg_fill_mpl,
                     oval_flowers_c_rot_fill_mpl)

palette = ["#264653", "#2a9d8f", "#e9c46a"]
common = dict(a=1, b=1, d=1.53, M=3, N=12, colors=palette, fill_colors=palette,
              fill_alpha=0.55, alpha=0.7, edge_width=0.8)

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
oval_flowers_c_fill_mpl(ratio=1.6, **common, ax=axes[0])
oval_flowers_c_reg_fill_mpl(**common, ax=axes[1])
oval_flowers_c_rot_fill_mpl(theta=0.12, **common, ax=axes[2])
for ax, title in zip(axes, ("oval_flowers_c_fill", "oval_flowers_c_reg_fill",
                            "oval_flowers_c_rot_fill")):
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=8)
plt.show()
```
* 坑：`colors` 传 `M×N` 矩阵时，外层按层循环、内层按瓣循环；行长度不一致也不会报错，
  会按"取模"循环补齐。
* 坑：填充版的 `theta` 位置在 `edge_style` 之后（签名里排在填充参数后面），
  位置传参极容易错——全部用关键字。
* 坑：`alpha=0` 会让描边完全透明（只剩填充），常用于只要色块的构图。

### 颜色工具：`resolve_petal_colors` / `resolve_fill_colors` / `large_first`

```text
resolve_petal_colors(value, M, N, fallback)
resolve_fill_colors(fill_colors, fill_color, base_colors, M, N)
large_first(scales)
```

`resolve_petal_colors` 把 `colors` 参数展开成 `M×N` 的二维列表（第 `j` 层第 `i` 瓣）：

| `value` | 结果 |
|---|---|
| `None` | 全部用 `fallback` |
| `"red"` 或 `(r,g,b)` | 所有层所有瓣同色 |
| `["red", "blue", ...]` | 每层一种颜色（按层循环） |
| `[[...N 个...], [...]]` | 逐层逐瓣；外层按层循环、内层按瓣循环 |

`resolve_fill_colors` 决定填充色：`fill_colors` > `fill_color` > 该瓣的 `base_colors`。
`large_first(scales)` 返回按半径从大到小的层索引（`sorted(..., reverse=True)`）。

```python
from cprdspy import resolve_petal_colors, resolve_fill_colors, large_first

M, N = 3, 4
mat = resolve_petal_colors(["#264653", "#2a9d8f", "#e9c46a"], M, N, fallback="k")
print(len(mat), len(mat[0]), mat[0][0])            # 3 4 #264653

mat2 = resolve_petal_colors([["red", "green"], ["blue"]], M, N, fallback="k")
print(mat2[1])                                     # ['blue', 'blue', 'blue', 'blue']

fill = resolve_fill_colors(["white", "black"], None, mat, M, N)
print(fill[0][0], fill[1][0])                      # white black

print(large_first([1.0, 1.25, 1.5625]))            # [2, 1, 0]
```

* 坑：只接受**颜色名字符串**或**长度 3/4 的数值元组**；`(1, 2)` 这种长度 2 的序列会被当成
  "二维矩阵"去迭代，从而报 `TypeError: 'int' object is not iterable`。想要逐层色板请用
  `["red", "blue"]` 这样的字符串列表。
* 坑：`resolve_*` 只做数据展开，不校验颜色是否合法；非法颜色会在真正 `plot` 时才由 matplotlib 报错。

## 组合示例：把本目录拼成一张图

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import (flowers_mpl, flowers_any_mpl, flowers_rot_mpl,
                     oval_flower_a_mpl)

fig, axes = plt.subplots(2, 2, figsize=(11, 11))

flowers_mpl(R=1, r=1, n=4, ratio=1.3, M=3, N=10, ax=axes[0, 0])
flowers_any_mpl(r=1, d=0.6, ratio=1.3, M=3, N=10, ax=axes[0, 1])
flowers_rot_mpl(R=1, r=1, n=4, ratio=1.25, M=4, N=8, theta=np.pi / 20, ax=axes[1, 0])

plt.sca(axes[1, 1])
oval_flower_a_mpl(a=2, b=1, d=0.6, n=10)

for ax in axes.ravel():
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

## 显示与保存（matplotlib 收尾）

本目录函数只负责"往 `ax` 上画"，收尾三件事必须自己写：

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_fill_mpl

fig, ax = plt.subplots(figsize=(6, 6))
flowers_fill_mpl(M=3, N=12, ratio=1.3,
                 colors=["#264653", "#2a9d8f", "#e9c46a"],
                 fill_colors=["#a8dadc", "#ffd166", "#f4a261"],
                 fill_alpha=0.7, ax=ax)

ax.set_aspect("equal")                 # 圆/花瓣才不会被拉扁
ax.axis("off")                         # 去边框和刻度
plt.show()                             # 脚本运行；notebook 可省
plt.savefig("flowers.png", dpi=200, bbox_inches="tight")   # 也可以只保存不显示
```

## 常见坑（汇总）

1. **`use_degree` 默认值不统一**：`flower*` / `petal_any*` / `oval_*` 默认 **True（度）**；
   `flowers*` / `flowers_any*` / `flowers_rot*` 的 `theta`/`rotation` 默认 **False（弧度）**；
   `*_reg*` 系列干脆没有 `use_degree`，永远是弧度。混用前先看清函数名。
2. **两个 `theta` 不是一回事**：`flowers` 里是相位偏移，`flowers_rot` 里是逐层角度步长。
3. **`R`、`r` 要满足 `r > R·sin(π/n)`**，否则圆弧花瓣画不出来（只打印提示，返回 `None`）。
4. **圆弧花瓣只在 `r = R` 时根部闭合**；`r ≠ R` 会留缝（填充版用一条直边补上）。
5. **任意宽度花瓣要 `d < 2r`**；`d = 2r` 会画出两个整圆（`arc` 把 0° 弧补成 360°）。
6. **椭圆花瓣要 `0 ≤ |d| ≤ 2b` 且 `b > 0`**；越界抛 `ValueError`。
7. **`oval_flower` / `oval_flower_a` / `oval_flower_c` / `oval_petal_a` 没有 `ax` 参数**，只能 `plt.sca(ax)` 或画到当前图。
8. **`flowers_reg` / `flowers_any_reg` / `oval_flowers_*_reg` 没有 `use_degree` / `plot` / `direction`**，传了会 `TypeError`。
9. **`flower_fill` 的导入坑**：`from ...Flowers import flower_fill` 拿到模块；用 `cprdspy.flower_fill_mpl`。
10. **非填充版小层先画、大层后画，填充版反过来（大层先、小层后）**，同一组参数观感不同。
11. **填充版的 `alpha` 与 `fill_alpha` 独立**：`alpha` 只管描边，`alpha=0` 时只剩色块。
12. **椭圆放射模式 `_a` 中心会留洞**：内瓣尖在 `a − x0 = a(1 − sinβ)`，只有 `a = b` 的圆
    才会闭合；要内尖落在原点请用 `_c` 系列（`rot_by_center="center"`），推导见
    `docs/flower-petal-mathematics.md` §5.6。
13. 所有函数都**不会自动 `show()`**；Jupyter 里需要 `%matplotlib inline` 或显式 `plt.show()`。

## 相关文档

* 花瓣数学与规整 `ratio` 推导（含中心汇聚 §5.6）：[../../../docs/flower-petal-mathematics.md](../../../docs/flower-petal-mathematics.md)
* 底层圆弧/椭圆弧：[../Arcs/README.md](../Arcs/README.md)
* 螺旋与马蹄莲：[../Spirals/README.md](../Spirals/README.md)
* plotly 同族（返回 trace 列表）：`cprdspy.flowers_plt`、`cprdspy.flowers_fill_plt`
* 本目录上一级：[../README.md](../README.md)
