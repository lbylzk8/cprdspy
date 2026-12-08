# cprdspy/CPR_matplotlib/Stars — 星形：`star` 单层、`stars` 多层

> 顶层入口：`cprdspy.star_mpl`、`cprdspy.stars_mpl`
> 子包路径：`cprdspy.CPR_matplotlib.Stars.star`（模块）→ `from cprdspy.CPR_matplotlib.Stars.star import star, stars`
> 相关：[../README.md](../README.md)（matplotlib 后端总览）· [../Flowers/README.md](../Flowers/README.md)

## 这个目录提供什么

Stars 只有两个函数，是 [Flowers](../Flowers/README.md) 的"窄参数薄封装"：`star` 画一层星形，`stars` 画多层缩放星形。所谓"星"，本质是把 `N` 片圆弧花瓣绕圆心均分排列——每片花瓣由 `n`（角宽/胖瘦）和 `r`（花瓣半径）决定，`R` 是花瓣圆心到原点的距离。所以参数名和花朵完全一样，只是默认值调成了"看起来像星"的那一档（`n=4`，正好 4 条尖角）。这两个函数**都不返回对象**，而且有一个重要特性：`ax=` 参数会被吞掉，实际画在 `plt.gca()` 上——详见下面的坑。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import star_mpl

fig, ax = plt.subplots(figsize=(5, 5))
plt.sca(ax)                       # star 不认 ax=，先用 sca 把当前坐标轴切过来
star_mpl(R=1, r=1, n=4, N=8, points=200, color="#FFD166", linewidth=2)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
# plt.savefig("star.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import star_mpl, stars_mpl` | 顶层别名（`_mpl` = matplotlib 版） |
| `from cprdspy.CPR_matplotlib.Stars.star import star, stars` | 子包 + 模块路径，名字不带后缀 |
| `from cprdspy.CPR_matplotlib.Stars import star, stars` | `Stars/__init__.py` 重导出这 2 个名字 |
| `import cprdspy.CPR_matplotlib.Stars.star` | 拿到模块，函数是 `...star.star` |

三套实现别混：`star_plt`（`CPR_plotly1`，返回 trace 列表）；顶层**没有**无后缀的 `cprdspy.star`。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `star` | 单层星形（N 片花瓣均分一圈） | `R` `r` `n` `N` `rotation` `points` | `None` |
| `stars` | 多层星形（M 层，逐层按 `ratio` 放大） | `R` `r` `n` `ratio` `M` `N` | `None` |

## 逐个函数

### `star(R=1, r=1, n=4, N=12, rotation=0, use_degree=True, color="#0F0", alpha=1, center=(0, 0), linestyle="-", linewidth=1, edgecolor="black", edgealpha=1, ax=None, points=4, **kwargs)`

参数含义：

| 参数 | 含义 |
|---|---|
| `R` | 花瓣圆心到图形中心的距离（整体尺度） |
| `r` | 花瓣自身的半径，越大花瓣越鼓；必须 `r >= R·sin(π/n)` |
| `n` | 每片花瓣的角宽 = `2π/n`，`n` 越大花瓣越窄 |
| `N` | 花瓣数量（绕一圈均分） |
| `rotation` | 整体旋转角，`use_degree=True`（默认）时是**度** |
| `points` | 每片花瓣弧线的采样点数，默认 **4**（见坑 1） |

```python
import matplotlib.pyplot as plt
from cprdspy import star_mpl

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))

plt.sca(ax1)
star_mpl(R=1, r=1, n=4, N=5, points=120, color="#EF476F")   # 5 角星
plt.sca(ax2)
star_mpl(R=1, r=1, n=6, N=6, points=120, rotation=30, color="#118AB2")

for ax in (ax1, ax2):
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()
```

坑：

1. **`points=4` 是默认值**：它直接传给花瓣弧线的采样数，所以默认画出来是"菱形折线星"而不是圆弧星。想要圆润的花瓣必须显式 `points=100~500`（`points=4` 时每条 `Line2D` 只有 4 个点）。
2. **`ax=` 会被吞掉**：`star` 的签名里有 `ax`，但内部调用 `flower(...)` 时没把它传下去，所以 `star(ax=my_ax)` 会画到 `plt.gca()` 上。要指定子图，先 `plt.sca(my_ax)`；或者改用 `cprdspy.flowers_mpl(..., ax=my_ax)`（Flowers 目录里同名参数是生效的）。
3. `r` 太小时**整张图是空的**：花瓣几何要求 `r >= R·sin(π/n)`（`n=4` 时约为 `0.707·R`）。不满足时函数对每片花瓣都 `print` 一行 `r<a,不能形成花瓣...` 然后跳过，不抛异常——你会看到 2N 行 stdout 和一张空白图。
4. `edgecolor` / `edgealpha` 两个参数在 matplotlib 版里**没有实际效果**（`star` 不画填充，也不把它们往下传），改颜色用 `color`。
5. 返回 `None`，`flower` / `flowers` 也一样；要后处理就在调用后用 `ax.lines[-2*N:]` 取最后那 `2N` 条 `Line2D`，或干脆自己用 `arc_mpl` 拼花瓣。

### `stars(R=1, r=1, n=4, ratio=1.4142135623730951, M=3, N=12, color="#0F0", alpha=1, rotation=0, use_degree=True, center=(0, 0), linestyle="-", linewidth=1, edgecolor="black", edgealpha=1, ax=None, points=4, **kwargs)`

多层星形：`M` 层，第 `j` 层（`j` 从 1 开始）的 `R` 和 `r` 都乘 `ratio**(j-1)`；相邻层之间还错开 `π/N` 的角度。

```python
import matplotlib.pyplot as plt
from cprdspy import stars_mpl

fig, ax = plt.subplots(figsize=(6, 6))
plt.sca(ax)
stars_mpl(R=0.6, r=0.6, n=4, ratio=1.6, M=3, N=10, points=160,
          color="#06D6A0", linewidth=1.5)
ax.set_aspect("equal")
ax.axis("off")
plt.setp(ax, xlim=(-2.6, 2.6), ylim=(-2.6, 2.6))
plt.show()
```

坑：

1. **`ax=` 同样被吞掉**（和 `star` 一样），要子图先 `plt.sca(ax)`。
2. `ratio` 默认 `√2 ≈ 1.414`，`M=3` 时最外层半径是 `R·ratio² = 2R`；`M` 一大，图形很快超出默认视野，记得自己 `set_xlim/set_ylim`。
3. `points=4` 的坑同 `star`；每层 `N` 片花瓣 × 2 条弧 = `2N` 条 `Line2D`，`M` 层就是 `2·M·N` 条（`M=3, N=8` → 48 条）。
4. `edgecolor` / `edgealpha` 依然无效；返回 `None`。

## 组合示例

三层星环 + 外圈细星，存成图片：

```python
import matplotlib.pyplot as plt
from cprdspy import star_mpl, stars_mpl

fig, ax = plt.subplots(figsize=(6, 6))
plt.sca(ax)

stars_mpl(R=0.45, r=0.45, n=5, ratio=1.5, M=3, N=12, points=200,
          color="#118AB2", linewidth=1.0)

star_mpl(R=2.4, r=1.2, n=8, N=36, points=200,
         rotation=5, color="#EF476F", linewidth=0.8)

ax.set_aspect("equal")
ax.axis("off")
plt.savefig("stars_demo.png", dpi=150, bbox_inches="tight")
plt.show()
```

## 常见坑

1. **`points` 默认只有 4**：这是 Stars 目录最容易被误判成 bug 的地方，圆润花瓣一定要传 `points>=100`。
2. **`ax=` 不生效**：`star` / `stars` 的 `ax` 参数没有往下传，用 `plt.sca(ax)` 或 `cprdspy.flowers_mpl(ax=...)`。
3. **`r >= R·sin(π/n)` 是硬约束**：不满足时只打印、不抛错、不画东西。
4. **角度制是默认的**：`rotation` 用度；`stars` 内部即使改用弧度流程也会自己换算，放心传度。
5. **没有填充版**：要实心星形请去 [Flowers](../Flowers/README.md) 用 `flower_fill` / `flowers_fill`（本目录没导出 `*_fill`）。
6. **等比例是"顺带"设的**：每个花瓣都是 `arc` 画的，而 `arc` 内部会 `ax.axis("equal")`，所以图形不会变形；但那只作用于**当前**坐标轴。目标子图不是当前轴时，先 `plt.sca(ax)` 再调，或者画完补一句 `ax.set_aspect("equal")`。

## 相关文档

- [../README.md](../README.md) — matplotlib 后端总览（三套实现对照 / 目录导航）
- [../Flowers/README.md](../Flowers/README.md) — 花朵：`flower` / `flowers` / `*_fill`（星形的真正实现）
- [../Arcs/README.md](../Arcs/README.md) — 花瓣是用 `arc` 拼出来的
- [../Circles/README.md](../Circles/README.md) — 圆与椭圆
- [../Dots/README.md](../Dots/README.md) — 点集
- [../Lines/README.md](../Lines/README.md) — 线段连接
- [../Waves/README.md](../Waves/README.md) — 波形
