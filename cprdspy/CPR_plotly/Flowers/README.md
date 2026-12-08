# cprdspy/CPR_plotly/Flowers — 花瓣与花（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.n_flower_petal`、`n_flower_arc`、`n_flowers_flower_arc_with_field`、`one_flower_petal`、`one_flower_arc`、`one_flower_flower_arc_with_field`、`flowers_flower_by_petal`、`flowers_flower_by_arc`、`flowers_flower_by_flower_arc_with_field`、`flowers_flower_by_petal_multi`、`flower_by_petal_fill`、`n_lily_petal_fill`
> 子包：`cprdspy.CPR_plotly.Flowers.flower_config`（绘画函数）以及 `flower.py` / `flower_config1.py` / `flower_config2.py` / `flower_config_.py` 四个**未接入包 API** 的历史文件
> 相关：父目录 [../README.md](../README.md) · 同族：`flower_plt` / `flowers_plt` / `flower_petal_plt`（CPR_plotly1，返回 trace 列表）、`flower_mpl` / `flowers_mpl`（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

花 = "花瓣按相位铺 N 片"。花瓣本身由**两段圆弧**拼成，圆心从 `Arcs` 借来的 `arc_degree` 计算（所以本模块 `from ..Arcs.arc_config import *`，并共用 `ArcConfig` 的主题）。
两种花瓣：`petal`（尖瓣，两段弧各画一角）与 `arc`（弧瓣，弧跨两倍角度）；再加 `field`（填充底纹）与 `fill`（`fill="toself"` 实心）两个变体。
默认颜色、填充色、线宽、透明度、填充透明度在模块单例 `config`（`FlowerConfig` 实例）。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import n_flower_arc

fig = n_flower_arc((0, 0), 1, 0.6, 6)     # center, R, r, n
print(type(fig).__name__, len(fig.data))   # Figure 2（两段弧）
fig.update_layout(width=600, height=600, title="CPR 一片花瓣")
fig.write_html("petal.html")
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.n_flower_petal` | 函数 | 尖瓣，**注意下面 `r == R·sin(π/n)` 的坑** |
| `cprdspy.flowers_flower_by_petal` | 函数 | 一整朵花 |
| `from cprdspy.CPR_plotly.Flowers.flower_config import n_flower_petal` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Flowers import flower` | **模块** | 旧版模块 |
| `cprdspy.flower_config` | `FlowerConfig` **实例** | 不是模块 |
| `import cprdspy.CPR_plotly.Flowers.flower_config1` | ⚠️ **不要** | 模块级会画一朵花并 `fig.show()`，弹浏览器 |

## 函数一览

`R` = 花的大圆半径，`r` = 花瓣所用圆的半径，`n` = 分割数（决定瓣形），`N` = 花瓣数，`M` = 层数。

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `n_flower_petal` | 一片尖瓣 | `center, R, r, n, theta=0, color, width, opacity` | `go.Figure`（2 条 trace）；`r` 非法时抛 `FlowerError` |
| `n_flower_arc` | 一片弧瓣 | 同上 | `go.Figure`（2 条 trace） |
| `n_flowers_flower_arc_with_field` | 一片带场的弧瓣 | `center, R, r, n, theta, color, field_color, width, opacity` | `go.Figure`（4 条 trace） |
| `one_flower_petal` | 朝上的尖瓣 | `center, R, r, n, theta=0, ...` | `go.Figure`（2 条） |
| `one_flower_arc` | 朝上的弧瓣 | 同上 | `go.Figure`（2 条） |
| `one_flower_flower_arc_with_field` | 朝上的带场弧瓣 | 同上 | `go.Figure`（4 条） |
| `flowers_flower_by_petal` | N 片尖瓣组成的花 | `center, R, r, N, n, theta=0, ...` | `go.Figure`（`2N` 条） |
| `flowers_flower_by_arc` | N 片弧瓣组成的花 | 同上 | `go.Figure`（`2N` 条） |
| `flowers_flower_by_flower_arc_with_field` | N 片带场弧瓣 | 同上 | `go.Figure`（`4N` 条） |
| `flowers_flower_by_petal_multi` | M 层 × N 片 | `center, R, r, n, ratio, M, N, theta=0, ...` | `go.Figure`（`2MN` 条） |
| `flower_by_petal_fill` | 实心花瓣组成的花 | `center, r, M, N, n, theta=0, fill_color, color, opacity` | `go.Figure`（`2MN` 条） |
| `n_lily_petal_fill` | 一片实心百合瓣 | `center, r, n, theta=0, fill_color, color, opacity` | `go.Figure`（2 条）；`n<3` 返回 `None` |
| `FlowerConfig` / `config` / `FlowerError` | 配置类 / 单例 / 异常 | — | — |

## 逐个函数

### `n_flower_petal(center, R, r, n, theta=0, color=None, width=None, opacity=None)`

几何约束：必须 `r > R·sin(π/n)`（`a = R·sin(π/n)` 是弦心距）。

```python
from cprdspy import n_flower_petal

fig = n_flower_petal((0, 0), 1, 0.6, 6)          # a = 0.5 < 0.6，正常
print(len(fig.data))                              # 2
tall = n_flower_petal((0, 0), 1, 0.8, 6, theta=0.3, color="#d62728")
print(len(tall.data))                             # 2
```

- **坑（本目录最要命的）**：`r` **正好等于** `R·sin(π/n)` 时（例如 `R=1, n=6` 时的 `r=0.5`，浮点上按 `abs(r-a)<1e-12` 判等），函数走进一个特殊分支，把 `num_points=` 传给不接收该参数的 `arc_degree`，结果抛
  `FlowerError: Error drawing flower petal: arc_degree() got an unexpected keyword argument 'num_points'`。
  这是代码缺陷，不是你参数写错；**把 `r` 挪开一点点**（`0.5 → 0.51`）即可。
- `r < a` 抛 `FlowerError: ... r (0.4) < a (0.4999...) , cannot form petal`。
- 因为上面两个坑，`one_flower_petal`、`flowers_flower_by_petal`、`flowers_flower_by_petal_multi` 都有同样的失败面——它们都复用 `n_flower_petal`。
- `n_flower_arc` / `n_flowers_flower_arc_with_field` 不经过那个特殊分支，`r == a` 也能跑。

### `n_flower_arc(center, R, r, n, theta=0, color=None, width=None, opacity=None)`

弧段跨度是尖瓣的两倍（`theta_petal = 2·theta_arc`），所以同样的 `R/r/n` 看起来更"胖"。

```python
from cprdspy import n_flower_arc

fig = n_flower_arc((0, 0), 1, 0.5, 6)          # r == a 也安全
print(len(fig.data), fig.data[0].line.color)    # 2 #1f77b4
```

### `n_flowers_flower_arc_with_field(center, R, r, n, theta=0, color=None, field_color=None, width=None, opacity=None)`

两段正弧（`color`）+ 两段反向弧（`field_color`），视觉上多一层"场"。

```python
from cprdspy import n_flowers_flower_arc_with_field

fig = n_flowers_flower_arc_with_field((0, 0), 1, 0.6, 6, color="blue", field_color="#ff7f0e")
print(len(fig.data))    # 4
```

### `one_flower_petal` / `one_flower_arc` / `one_flower_flower_arc_with_field`

三个都是把 `theta` 加 `π/2` 后转调对应 `n_*` 函数，让花瓣尖端朝上。

```python
from cprdspy import one_flower_arc, one_flower_petal

a = one_flower_arc((0, 0), 1, 0.6, 6)
print(len(a.data))                    # 2
b = one_flower_petal((0, 0), 1, 0.6, 6)   # 注意 r 不要取 0.5
print(len(b.data))                    # 2
```

### `flowers_flower_by_petal(center, R, r, N, n, theta=0, color=None, width=None, opacity=None)`

`N` 片尖瓣，第 `i` 片相位 `2πi/N + theta`。

```python
from cprdspy import flowers_flower_by_petal

fig = flowers_flower_by_petal((0, 0), 1, 0.6, 6, 6)     # 6 片 × 2 弧
print(len(fig.data))                                      # 12
```

- 参数顺序是 `R, r, N, n`：`R/r` 是半径，`N` 是瓣数，`n` 是分割数，**别把 N 和 n 弄反**。
- 花瓣全用同一种颜色；要多色得自己循环 `one_flower_petal` 并逐片 `add_traces`。

### `flowers_flower_by_arc(center, R, r, N, n, theta=0, color=None, width=None, opacity=None)`

```python
from cprdspy import flowers_flower_by_arc

fig = flowers_flower_by_arc((0, 0), 1, 0.6, 6, 6)
print(len(fig.data))    # 12
```

### `flowers_flower_by_flower_arc_with_field(center, R, r, N, n, theta=0, color=None, field_color=None, width=None, opacity=None)`

```python
from cprdspy import flowers_flower_by_flower_arc_with_field

fig = flowers_flower_by_flower_arc_with_field((0, 0), 1, 0.6, 3, 6)
print(len(fig.data))    # 3 片 × 4 弧 = 12
```

### `flowers_flower_by_petal_multi(center, R, r, n, ratio, M, N, theta=0, color=None, width=None, opacity=None)`

`M` 层，第 `j` 层半径乘 `ratio**j`，并且每层多转 `π/N`。

```python
from cprdspy import flowers_flower_by_petal_multi

fig = flowers_flower_by_petal_multi((0, 0), 1, 0.6, 6, 0.8, 3, 6)   # N=6, n=6, ratio=0.8, M=3
print(len(fig.data))    # 2*3*6 = 36
```

- **签名顺序特殊**：`center, R, r, n, ratio, M, N` —— `n` 在 `ratio/M/N` 之前，和 `flowers_flower_by_petal` 的 `R, r, N, n` 相反。位置传参时极易错。
- 层缩放是 `ratio**j`（`j` 从 0 开始），所以 `ratio<1` 是内层变小；同时 `r*scale` 也会变小，`r` 太小会掉进 `r < a` 的 `FlowerError`。

### `flower_by_petal_fill(center, r, M, N, n, theta=0, fill_color=None, color=None, opacity=None)`

用 `n_lily_petal_fill` 铺 `M` 层 × `N` 片实心瓣，每片 2 条 `fill="toself"` 的 trace。

```python
from cprdspy import flower_by_petal_fill

fig = flower_by_petal_fill((0, 0), 0.5, 2, 6, 6)
print(len(fig.data), fig.data[0].fill, fig.data[0].fillcolor)   # 24 toself #ff7f0e
```

- 缩放系数是 `(√(2·cos(π/n)))**(2j+1)`，`n=6` 时约 `1.316**(2j+1)`；`n` 越小系数越夸张，`n≤3` 时 `cos(π/n)` 仍为正但形状会散开。
- 这里的 `r` 是**基础半径**，不是花瓣圆半径；和 `n_flower_petal` 的 `r` 语义不同。

### `n_lily_petal_fill(center, r, n, theta=0, fill_color=None, color=None, opacity=None)`

```python
from cprdspy import n_lily_petal_fill

fig = n_lily_petal_fill((0, 0), 0.5, 6)
print(len(fig.data), fig.data[0].fill)     # 2 toself
print(n_lily_petal_fill((0, 0), 0.5, 2))   # None —— n<3 静默返回 None
```

- `n < 3` 时弧的角度跨度 `π(n-2)/n ≤ 0`，`arc_degree` 返回 `None`，本函数**静默返回 `None`**（不抛异常）。
- 线宽固定用 `config.line_width`，没有 `width` 参数。

### `FlowerConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `num_points` | `10000` | ⚠️ 只被 `n_flower_petal` 的"r == a"分支读到，而那条分支必崩，所以实际**永远不生效** |
| `default_color` | `"#1f77b4"` | 描边色兜底 |
| `default_fill_color` | `"#ff7f0e"` | 填充色 / field 色兜底 |
| `line_width` | `2` | 线宽兜底 |
| `opacity` | `1.0` | 线条透明度兜底 |
| `fill_opacity` | `0.3` | 填充透明度兜底 |

```python
from cprdspy import flower_config, one_flower_arc

flower_config.default_color = "#2ca02c"
flower_config.line_width = 4
fig = one_flower_arc((0, 0), 1, 0.6, 6)
print(fig.data[0].line.color, fig.data[0].line.width)   # #2ca02c 4
flower_config.default_color = "#1f77b4"
flower_config.line_width = 2
```

## 改 config 会不会影响已经画好的图？

不会，颜色/线宽/透明度在调用时写入 trace。但注意**描边色其实由两层兜底**：`n_flower_petal` 先用自己的 `config.default_color`，再传给 `arc_degree`；`ArcConfig` 的主题只影响 `arc_degree` 单独调用时的 `layout`，花模块最后用 `FlowerConfig.layout` 覆盖，所以花的背景是白底（无主题）。

```python
from cprdspy import flower_config, one_flower_arc

a = one_flower_arc((0, 0), 1, 0.6, 6)
flower_config.opacity = 0.35
b = one_flower_arc((0, 0), 1, 0.6, 6)
print(a.data[0].opacity, b.data[0].opacity)   # 1 0.35
flower_config.opacity = 1.0
```

## plotly 收尾语法

返回 `go.Figure`；拼多层/多色时用 `.data` 重组：

```python
import plotly.graph_objects as go
from cprdspy import flowers_flower_by_arc, one_flower_petal

outer = flowers_flower_by_arc((0, 0), 1, 0.62, 6, 6, color="#1f77b4")
core = one_flower_petal((0, 0), 0.45, 0.28, 6, color="#ff7f0e")

fig = go.Figure(data=list(outer.data) + list(core.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=False,
    title="六瓣花 + 花心",
)
fig.write_html("flowers.html")
print(len(fig.data))    # 12 + 2
```

```python
# doc-skip
from cprdspy import flowers_flower_by_arc

fig = flowers_flower_by_arc((0, 0), 1, 0.62, 8, 6)
fig.show()                                      # 浏览器交互
fig.write_image("flowers.png", scale=2)         # 需要额外 pip install kaleido
```

## 常见坑

1. `r == R·sin(π/n)` 必崩（`num_points` 参数传错），`r < R·sin(π/n)` 抛"不能形成花瓣"；**`r` 要严格大于该值且别正好相等**。
2. `flowers_flower_by_petal_multi` 的参数顺序是 `(center, R, r, n, ratio, M, N)`，与其他花函数的 `(…, N, n)` 相反。
3. `n_lily_petal_fill(n<3)` 返回 `None`，随后 `fig.show()` 会 `AttributeError`。
4. `fill_color` / `color` 必须是完整 CSS 颜色或十六进制；`"r"/"g"/"b"` 在 plotly 6 会 `ValueError`。
5. `FlowerConfig.num_points` 是死属性（见上表），想控制采样密度只能改 `cprdspy.arc_config.num_points`（花内部调 `arc_degree` 时用到）。
6. 花的最终 `layout` 来自 `FlowerConfig.layout`（白底、无主题），`ArcConfig` 的暗色主题不会带过来。

## 同目录的其他历史文件（都不属于公开 API）

| 文件 | 状态 |
|---|---|
| `flower.py` | 旧版实现（无 config），函数名与 config 版相同但默认色 `"b"`；`bare` 的 `n_flower_petal` 不会崩 |
| `flower_config1.py` | 早期 config 尝试（`flower_petal` / `flower`）；**模块级就 `fig.show()`**，import 会弹浏览器 |
| `flower_config2.py` | 另一个 config 尝试（带主题、`animate` 参数）；demo 在 `if __name__ == "__main__":` 里，导入安全 |
| `flower_config_.py` | 旧版 `flower.py` 的副本，额外用 `arc_degree_p` 返回坐标数组 |

这四个文件都**没有被 `cprdspy/__init__.py` 或 `Flowers/__init__.py` 引用**（后者是空文件），只能显式 `import cprdspy.CPR_plotly.Flowers.flower` 这种路径访问。

```python
from cprdspy.CPR_plotly.Flowers.flower import n_flower_petal as legacy_petal

fig = legacy_petal((0, 0), 1, 0.5, 6, color="blue")   # r == a 在旧版里是安全的
print(len(fig.data))                                   # 2
```

**结论**：新代码只用 `flower_config`；想画 `r == a` 的退化花瓣，可退回旧版 `flower.py`。

## 相关文档

- 父目录：[../README.md](../README.md)
- 弧（花瓣的几何基础）：[../Arcs/README.md](../Arcs/README.md) · 螺旋花瓣（另一种花）：[../Spirals/README.md](../Spirals/README.md)
