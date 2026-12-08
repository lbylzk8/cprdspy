# cprdspy/CPR_matplotlib/Waves — 波形：把同心圆簇沿圆周摆一圈

> 顶层入口：`cprdspy.wave_mpl`、`cprdspy.wave_geo_mpl`、`cprdspy.wave_ari_mpl`、`cprdspy.wave_wave_mpl` …（本目录 8 个函数全部有 `_mpl` 别名）
> 子包路径：`cprdspy.CPR_matplotlib.Waves.wave`（模块）→ `from cprdspy.CPR_matplotlib.Waves.wave import wave`
> 相关：[../README.md](../README.md)（matplotlib 后端总览）· [../Circles/README.md](../Circles/README.md)

## 这个目录提供什么

Waves 是 [Circles](../Circles/README.md) 的"阵列化"：先做一个同心圆簇（一圈套一圈），再把 **`P+1` 个这样的簇**沿半径为 1 的圆周均分摆放，连起来看就是一条起伏的波形带。所以它的每个参数都能追到两个来源——`F`、`R`、`A`、`direction` 交给 `concentric_circles`（簇内怎么长），`P`、`rotation` 决定簇怎么绕圈排。四组函数是同一件事的四个开关：`wave_ari`（等差簇）、`wave_geo`（等比簇）、`wave`（用 `mode` 二选一）、`wave_wave`（把 `wave` 再套一层，得到"波形上的波形"），每组都有一个 `_fill` 版本负责填充。所有函数都画在 `ax` 上、都返回 `None`、都不自动 `plt.show()`。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import wave_geo_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_geo_mpl(A=1.2, F=3, P=12, R=1, color="#0F0", linewidth=1, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
# plt.savefig("wave.png", dpi=200, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import wave_mpl, wave_geo_mpl` | 顶层别名（`_mpl` = matplotlib 版） |
| `from cprdspy.CPR_matplotlib.Waves.wave import wave, wave_geo` | 子包 + 模块路径，名字不带后缀 |
| `from cprdspy.CPR_matplotlib.Waves import wave, wave_geo` | `Waves/__init__.py` 重导出这 8 个名字 |
| `import cprdspy.CPR_matplotlib.Waves.wave` | 拿到模块，函数是 `...wave.wave_geo` |

顶层**没有**无后缀的 `cprdspy.wave`（只有 `wave_plt` / `wave_mpl`）。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `wave` | 统一入口，`mode="geometric"` / `"arithmetic"` | `A` `F` `P` `mode` `ax` | `None` |
| `wave_fill` | 统一入口（带填充） | 同 `wave` + `fill_*` `edge_*` | `None` |
| `wave_ari` | 等差簇波形 | `A`（公差）`F` `P` | `None` |
| `wave_ari_fill` | 等差簇波形（带填充） | 同上 + `fill_*` `edge_*` | `None` |
| `wave_geo` | 等比簇波形 | `A`（公比）`F` `P` | `None` |
| `wave_geo_fill` | 等比簇波形（带填充） | 同上 + `fill_*` `edge_*` | `None` |
| `wave_wave` | 波形套波形（嵌套） | `A` `F` `P` `mode` | `None` |
| `wave_wave_fill` | 嵌套波形（带填充） | 同上 + `fill_*` `edge_*` | `None` |

公共参数速查：

| 参数 | 含义 |
|---|---|
| `P` | 圆周上的**间隔数**，实际簇数是 `P+1` |
| `F` | 每个簇的圈数（`direction="both"` 时每侧 `F` 圈） |
| `R` | 簇内基准半径（`concentric_circles` 的 `radius`） |
| `A` | 簇内间距：等差模式下是公差 `d`，等比模式下是公比 `q` |
| `rotation` | 整条波形的起始旋转角（`use_degree=True` 时是度） |
| `direction` | 簇内往哪边铺：`"both"` / `"out"` / `"in"` |
| `points` | 每个圆的采样点数（默认 1000，偏大，可降到 100~200） |
| `show_center` | 是否给每个簇中心画一个标记点 |

## 逐个函数

### `wave(A=1, F=3, P=12, rotation=0, use_degree=True, mode="geometric", direction="both", color="#0f0", alpha=1, R=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

统一入口。`mode="geometric"`（默认）走等比，`mode="arithmetic"` 走等差——判断方式是首字母（`startswith("g")`），所以 `"geo"`、`"a"` 都能用。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_mpl(A=1.15, F=3, P=10, mode="geometric", color="#118AB2",
         linewidth=0.8, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. **默认 `A=1` + 等比模式是退化的**：公比 `q=1` 时簇内所有圆半径相同，一圈都看不出来，每簇只剩 1 个圆 + 1 个中心点。想要"波形"必须给 `A≠1`（如 `1.15`）。
2. `P=12` 意味着 **13 个簇**，不是 12 个；簇数是 `P+1`。
3. `mode` 只认首字母，`mode="geo"`/`"a"` 都可以，但 `mode="G"` 会被 `lower()` 处理后才比较，所以大小写无所谓。
4. 返回 `None`；画了多少条线看 `len(ax.lines)`。

### `wave_fill(A=1, F=3, P=12, ..., fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, ax=None, show_center=True, **kwargs)`

`wave` 的填充版：每簇改用 `concentric_circles_fill`，簇内从大圆到小圆依次铺色。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_fill_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_fill_mpl(A=1.25, F=2, P=8, mode="geometric",
              fill_color="#FFD166", fill_alpha=0.25,
              edge_color="#EF476F", linewidth=0.8, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. 填充是"实心圆盘"：外层先铺、内层覆盖，所以看起来是一坨而不是一圈圈；要逐圈配色得自己循环 `concentric_circles_fill(...)` 换色。
2. `fill_alpha` 默认 0.3，簇与簇重叠时颜色会叠深，`P` 越大越糊。
3. 坑同 `wave`：`A=1` 等比依旧退化。

### `wave_ari(A=1, F=3, P=12, rotation=0, use_degree=True, direction="both", color="#0f0", alpha=1, R=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

等差簇：`A` 是公差 `d`，簇内半径是 `R + i·d` 与 `R - i·d`（`direction="both"` 时两侧都有）。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_ari_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_ari_mpl(A=1.0, F=3, P=12, R=1, color="#06D6A0", linewidth=1, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. 内圈半径 `R - i·d` 一旦 `<= 0` 就被静默丢掉：`R=1, A=1, F=3` 时内圈是 `0, -1, -2`，全没了，每簇只剩 `2, 3, 4` 三个外圈 + 1 个中心点（13 簇 × 5 = 65 条线）。
2. `A` 也可为负（变成"向内等距"），但配合 `direction="both"` 容易画出重合圆。
3. 没有 `mode` 参数——想统一入口用 `wave(mode="arithmetic")`。

### `wave_ari_fill(A=1, F=3, P=12, ..., fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, ax=None, show_center=True, **kwargs)`

`wave_ari` 的填充版（簇内 `concentric_circles_fill`，等差排列）。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_ari_fill_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_ari_fill_mpl(A=0.35, F=3, P=9, R=0.7, direction="out",
                  fill_color="#118AB2", fill_alpha=0.2,
                  edge_color="#073B4C", linewidth=0.7, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. `wave_ari` 的"内圈被丢掉"问题同样存在，用 `direction="out"` 或把 `A` 调小可以规避。
2. 返回 `None`；填充色只在 `fill_color`/`edge_color` 上生效，`color` 只影响描边。

### `wave_geo(A=1, F=3, P=12, rotation=0, use_degree=True, direction="both", color="#0f0", alpha=1, R=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

等比簇：`A` 是公比 `q`，簇内半径是 `R·q^i` 与 `R/q^i`（`direction="both"` 时）。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_geo_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_geo_mpl(A=1.2, F=4, P=16, R=1, color="#EF476F", linewidth=0.8, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. `A=1` 退化成"每簇一个大圆"；`A=0` 会直接抛 `ValueError`（等比公比不能为 0）。
2. `A` 越大圈越疏，`A` 越接近 1 圈越挤；配合 `F=4`、`P=16` 时线数约 `17×(2×4+1+1)=170` 条，画之前先想清楚。
3. 和内圈不同，等比的内圈 `R/q^i` 永远为正，所以**内外圈都会画出来**（这正是它和 `wave_ari` 视觉差别大的原因）。

### `wave_geo_fill(A=1, F=3, P=12, ..., fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, ax=None, show_center=True, **kwargs)`

`wave_geo` 的填充版。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_geo_fill_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_geo_fill_mpl(A=1.3, F=3, P=10, fill_color="#06D6A0",
                  fill_alpha=0.18, edge_color="#073B4C",
                  linewidth=0.6, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. 每个簇都是实心盘，`A` 越大盘越大，簇与簇会明显重叠；想看清结构就 `fill_alpha<=0.15`。
2. 坑同 `wave_geo`（`A=1` 退化、`A=0` 报错）。

### `wave_wave(A=1, F=3, P=12, rotation=0, use_degree=True, mode="geometric", direction="both", color="#0f0", alpha=1, R=1, center=(0, 0), points=1000, linestyle="-", linewidth=1, ax=None, show_center=True, **kwargs)`

"波形套波形"：把每个簇的位置当作新的小圆周心，再在它周围摆一整条 `wave`。簇数变成 `(P+1)²`，是自相似/分形的观感。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_wave_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_wave_mpl(A=1.2, F=2, P=6, mode="geometric", R=0.35,
              color="#118AB2", linewidth=0.5, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. **贵**：簇数 `(P+1)²`，`P=12` 就是 169 簇；每簇至少 2 条线，`points` 还默认 1000。先把 `P` 降到 6 以内、`points` 降到 100，否则会明显卡。
2. `rotation` 不会双重换算（内部已把角度转成弧度并以 `use_degree=False` 往下传），所以照样传度。
3. 内层半径靠 `R` 控制：`R` 太大会让子波形互相咬在一起，`R=0.3~0.4` 比较好看。

### `wave_wave_fill(A=1, F=3, P=12, ..., fill_color=None, fill_alpha=0.3, edge_color=None, edge_width=None, edge_style=None, ax=None, show_center=True, **kwargs)`

`wave_wave` 的填充版（每一层子波形都用填充簇）。

```python
import matplotlib.pyplot as plt
from cprdspy import wave_wave_fill_mpl

fig, ax = plt.subplots(figsize=(6, 6))
wave_wave_fill_mpl(A=1.25, F=2, P=4, R=0.4,
                   fill_color="#FFD166", fill_alpha=0.2,
                   edge_color="#EF476F", linewidth=0.5, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

坑：

1. 画面很容易糊成一团：`fill_alpha` 给 0.15~0.25，或者干脆用非填充的 `wave_wave`。
2. 性能坑同 `wave_wave`，而且填充还多一层 `ax.fill` 调用。

## 组合示例

两条波形叠在一张图上，一条线稿一条填充：

```python
import matplotlib.pyplot as plt
from cprdspy import wave_geo_mpl, wave_ari_mpl

fig, ax = plt.subplots(figsize=(6, 6))

wave_geo_mpl(A=1.3, F=3, P=12, R=1.0, color="#118AB2",
             linewidth=0.7, ax=ax)
wave_ari_mpl(A=0.3, F=2, P=12, R=0.45, direction="out",
             color="#EF476F", linewidth=1.2, ax=ax)

ax.set_aspect("equal")
ax.axis("off")
plt.savefig("waves_demo.png", dpi=150, bbox_inches="tight")
plt.show()
```

## 常见坑

1. **`A=1` 的等比是空转**：`q=1` 时簇内所有圆重合，默认参数下看到的就是 13 个孤零零的圆。先调 `A`（1.15~1.3）再看效果。
2. **簇数是 `P+1`**：`P` 是间隔数不是簇数；`wave_wave` 更是 `(P+1)²`。
3. **`direction` 只认全名**：`"both"/"out"/"in"`，写 `"o"` 不报错但会退化成"只画基准圈"（这个缩写只在 Dots 目录支持）。
4. **等差内圈会被吃掉**：`wave_ari` 里 `R - i·A <= 0` 的圈静默丢弃；等比不会。
5. **点数和线数是乘法关系**：`points=1000` × 上百条线，交互式窗口里拖动会卡；静态出图降到 100~200 就够。
6. **一律返回 `None`**：想要句柄只能去底层 `concentric_circles`（它也不返回对象，但你可以用 `ax.lines` / `ax.collections` 数）。
7. **等比例**：所有波形函数内部都会 `ax.axis("equal")`，但你若在外面重设 `xlim/ylim`，记得补 `ax.set_aspect("equal")`。

## 相关文档

- [../README.md](../README.md) — matplotlib 后端总览（三套实现对照 / 目录导航）
- [../Circles/README.md](../Circles/README.md) — 同心圆：`concentric_circles`（波形的每一簇就是它）
- [../Arcs/README.md](../Arcs/README.md) — 圆弧
- [../Dots/README.md](../Dots/README.md) — 点集
- [../Lines/README.md](../Lines/README.md) — 线段连接
- [../Stars/README.md](../Stars/README.md) — 星形
- [../Flowers/README.md](../Flowers/README.md) — 花朵
