# cprdspy/CPR_plotly/Spirals — 对数螺旋、菊花与罗丹线圈（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.logSpiral`、`logSpiral_in`、`logSpiral_out`、`n_spiral`、`n_spiral_rotate`、`n_spiral_rotate_in`、`n_spiral_rotate_out`、`chrysanthemum_petal`、`chrysanthemum_by_petal`、`rodincoil`、`rodincoil_colorful`
> 子包：`cprdspy.CPR_plotly.Spirals.spiral_config`（绘画函数）与 `cprdspy.CPR_plotly.Spirals.spiral`（旧版，见文末）
> 相关：父目录 [../README.md](../README.md) · 同族：`logSpiral_plt` / `nSpiral_plt` / `nSpirals_plt` / `calla_plt`（CPR_plotly1，返回 trace 列表）、同名 `_mpl` 版本（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

一条主线是**对数螺旋** `(cos(π/n))**(-n·t/π)`：`logSpiral` 画一条，`n_spiral` / `n_spiral_rotate` 按相位均匀铺 N 条，`chrysanthemum_petal` / `chrysanthemum_by_petal` 用"正螺旋 + 反螺旋"围出花瓣和菊花。
另一条主线是**罗丹线圈** `rodincoil`：在大圆上均匀摆 n 个小圆，内部直接调用 `Circles` 的 `circle`。
采样点数、默认线宽、透明度在模块单例 `config`（`SpiralConfig` 实例）里，但 `color` 大多是**函数字面量默认值**（`"blue"`），不走 `config.default_color`。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import logSpiral

fig = logSpiral(6, 2, "blue")             # n=6, cyc=2 圈
print(type(fig).__name__, len(fig.data))   # Figure 1
fig.update_layout(width=600, height=600, title="CPR log spiral")
fig.write_html("spiral.html")
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.logSpiral` | 函数 | 驼峰命名，注意大小写 |
| `cprdspy.n_spiral` / `n_spiral_rotate` | 函数 | 多个螺旋 |
| `cprdspy.rodincoil` | 函数 | 罗丹线圈 |
| `from cprdspy.CPR_plotly.Spirals.spiral_config import logSpiral` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Spirals import spiral` | **模块** | 旧版模块 |
| `cprdspy.spiral_config` | `SpiralConfig` **实例** | 不是模块 |

`cprdspy/__init__.py` 用 `try/except ImportError` 包着本模块的导入，所以**导入失败时不会报错、只是这批名字不存在**；排查 `ImportError: cannot import name 'logSpiral'` 时先看 `cprdspy.CPR_plotly.Spirals.spiral_config` 能不能单独导入。

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `logSpiral` | 一条对数螺旋 | `n, cyc, color="blue", theta=0, direction="both", symmetry=True, width, opacity, num_points, name` | `go.Figure`（1 条 trace） |
| `logSpiral_out` / `logSpiral_in` | 只向外 / 只向内 | `n, cyc, color, theta=0` | 同上 |
| `n_spiral` | N 条螺旋 | `n, N, cyc, color, theta=0, symmetry=True, width, opacity, num_points` | `go.Figure`（N 条 trace） |
| `n_spiral_rotate` | N 条 + 整体旋转 | `n, N, cyc, color, alpha=0, theta=0, direction="both", symmetry=True, ...` | `go.Figure`（N 条 trace） |
| `n_spiral_rotate_out` / `_in` | 旋转 + 单向 | 同上 | 同上 |
| `chrysanthemum_petal` | 一片菊花花瓣（正+反螺旋） | `n, cyc, theta, color, width, opacity, num_points` | `go.Figure`（2 条 trace） |
| `chrysanthemum_by_petal` | N 瓣菊花 | `n, cyc, N, theta, colors, ...` | `go.Figure`（`2N` 条 trace） |
| `rodincoil` | 罗丹线圈 | `R, r, n, color="blue", theta=0, width, opacity` | `go.Figure`（`n` 条 trace） |
| `rodincoil_colorful` | 每小圆不同色 | `R, r, n, colors, theta=0, ...` | `go.Figure`（`n` 条 trace） |
| `SpiralConfig` / `config` / `SpiralError` | 配置类 / 单例 / 异常 | — | — |

## 逐个函数

### `logSpiral(n, cyc, color="blue", theta=0, direction="both", symmetry=True, width=None, opacity=None, num_points=None, name=None)`

```python
from cprdspy import logSpiral

fig = logSpiral(6, 2)                                     # 默认向两边各 2 圈
print(len(fig.data), fig.data[0].line.color)              # 1 blue
out = logSpiral(6, 1.5, "#ff7f0e", theta=0.4, direction="out", width=3, name="向外")
print(len(out.data), out.data[0].name)                    # 1 向外
```

- `n` 必须 ≥ 3：`n=1` 时 `cos(π) = -1`，`(-1)**(浮点指数)` 得到 `NaN`（图是空的，只有 `RuntimeWarning: invalid value encountered in power`）；`n=2` 时底数是 `cos(π/2)≈6e-17`，数值上等效于无穷大，别用。
- `direction`：`"both"` 取 `t ∈ [-cyc·2π, +cyc·2π]`，`"out"` 取 `[0, +cyc·2π]`，`"in"` 取 `[0, -cyc·2π]`；写别的值抛 `SpiralError`。
- `symmetry=False` 只是把 x 乘 `-1`（镜像），不是"不对称度"。
- `cyc` 是**圈数**（`2π` 的倍数），`theta` 是弧度相位。
- `color` 走的是字面量默认值 `"blue"`，**改 `config.default_color` 不会影响 `logSpiral`**。

### `logSpiral_out(*args, **kwargs)` / `logSpiral_in(*args, **kwargs)`

```python
from cprdspy import logSpiral_in

fig = logSpiral_in(5, 1, "teal")        # 等价 logSpiral(5, 1, "teal", direction="in")
print(len(fig.data))                     # 1
```

- 只固定 `direction`；**再传 `direction=` 会 `TypeError: got multiple values for keyword argument 'direction'`**。
- 位置参数顺序与 `logSpiral` 相同：`n, cyc, color, theta`。

### `n_spiral(n, N, cyc, color, theta=0, symmetry=True, width=None, opacity=None, num_points=None)`

```python
from cprdspy import n_spiral

fig = n_spiral(6, 3, 1, "blue")                        # N=3 条
print(len(fig.data), [t.name for t in fig.data])       # 3 ['Spiral 1a', 'Spiral 2a', 'Spiral 3a']
mirror = n_spiral(6, 3, 1, "blue", symmetry=False)     # 用镜像那一组
print([t.name for t in mirror.data][:2])               # ['Spiral 1b', 'Spiral 2b']
```

- `color` **没有默认值**，必须给（想省事就传 `"blue"`）。
- 第 `i` 条相位是 `theta + i·2π/N`；`symmetry` 决定这一轮取正螺旋还是镜像螺旋（两条都会算，只加一条进图）。
- 内部固定 `direction="both"`，没有 `direction` 参数；要单向用 `n_spiral_rotate_*` 或直接循环调 `logSpiral`。

### `n_spiral_rotate(n, N, cyc, color, alpha=0, theta=0, direction="both", symmetry=True, width=None, opacity=None, num_points=None)`

比 `n_spiral` 多一个 `alpha`：对称那条用 `alpha + theta`，镜像那条用 `alpha - theta`。

```python
from cprdspy import n_spiral_rotate

fig = n_spiral_rotate(6, 4, 1.2, "#1f77b4", alpha=0.3, theta=0.1, direction="out")
print(len(fig.data))    # 4
```

### `n_spiral_rotate_out` / `n_spiral_rotate_in`

```python
from cprdspy import n_spiral_rotate_in

print(len(n_spiral_rotate_in(6, 3, 1, "red").data))   # 3
```

同样**不要再传 `direction=`**。

### `chrysanthemum_petal(n, cyc, theta, color, width=None, opacity=None, num_points=None)`

一条正螺旋 + 一条镜像螺旋，`cyc` 会被自动乘 1.25 让花瓣更饱满。

```python
from cprdspy import chrysanthemum_petal

fig = chrysanthemum_petal(6, 1.5, 0.3, "blue")
print(len(fig.data), [t.name for t in fig.data])   # 2 ['Petal Out', 'Petal In']
```

- `theta` 没有默认值，必须给（片的朝向）。
- 两条 trace 的线宽/透明度都走 `config.line_width` / `config.opacity`。

### `chrysanthemum_by_petal(n, cyc, N, theta, colors, width=None, opacity=None, num_points=None)`

```python
from cprdspy import chrysanthemum_by_petal

fig = chrysanthemum_by_petal(6, 1.5, 3, 0.3, ["red", "green", "blue"])
print(len(fig.data))    # 3 瓣 × 2 = 6
```

- `len(colors) < N` 抛 `SpiralError: Not enough colors provided. Need 3, got 2`。
- `colors` 必须是**完整 CSS 颜色**：`"r"` / `"g"` / `"b"` 在 plotly 6 里直接 `ValueError`（这一条在旧教程里到处是坑）。

### `rodincoil(R, r, n, color="blue", theta=0, width=None, opacity=None)`

大圆半径 `R` 上均匀摆 `n` 个半径 `r` 的小圆。

```python
from cprdspy import rodincoil

fig = rodincoil(1, 0.35, 6)
print(len(fig.data))      # 6
tight = rodincoil(2, 0.5, 8, color="#2ca02c", theta=0.2)
print(len(tight.data))    # 8
```

- 内部调 `Circles.circle(...)`，所以**线宽/透明度的兜底来自 `cprdspy.circle_config`，不是 `cprdspy.spiral_config`**：改 `spiral_config.line_width` 对 `rodincoil` 无效，得改 `circle_config.line_width`。
- `r > R` 或 `r` 太大会让小圆互相吞掉，视觉上没有"线圈"感；常取 `r ≈ R/n`。

### `rodincoil_colorful(R, r, n, colors, theta=0, width=None, opacity=None)`

```python
from cprdspy import rodincoil_colorful

fig = rodincoil_colorful(1, 0.35, 3, ["red", "green", "blue"])
print([t.line.color for t in fig.data])   # ['red', 'green', 'blue']
```

`len(colors) < n` 抛 `SpiralError`；同样不能用单字母颜色。

### `SpiralConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `num_points` | `10000` | 采样点数（`num_points=None` 时用它） |
| `default_color` | `"#1f77b4"` | ⚠️ **本模块函数都不读它**（`color` 都是字面量默认值） |
| `line_width` | `2` | `width=None` 时的线宽 |
| `opacity` | `1.0` | `opacity=None` 时的透明度 |
| `show_center` | `False` | ⚠️ 声明了但没有任何函数使用 |

```python
from cprdspy import spiral_config, logSpiral

spiral_config.line_width = 5
fig = logSpiral(6, 1)
print(fig.data[0].line.width)      # 5
spiral_config.line_width = 2
```

## 改 config 会不会影响已经画好的图？

不会。`width` / `opacity` / `num_points` 在调用时读出来写进 trace，已有 `Figure` 不变。

```python
from cprdspy import spiral_config, chrysanthemum_petal

a = chrysanthemum_petal(6, 1, 0.3, "blue")
spiral_config.opacity = 0.3
b = chrysanthemum_petal(6, 1, 0.3, "blue")
print(a.data[0].opacity, b.data[0].opacity)   # 1 0.3
spiral_config.opacity = 1.0
```

采样点缓存：`_calculate_log_spiral_points` 是 `lru_cache`，缓存键里的 `num_points` 是**函数实参**（默认 `None`），`config.num_points` 只在缓存未命中时才被读到。所以"改 `config.num_points` 后再调一次"仍会拿到旧密度，要么显式传 `num_points=`，要么清缓存：

```python
from cprdspy import logSpiral, spiral_config
from cprdspy.CPR_plotly.Spirals.spiral_config import _calculate_log_spiral_points

a = logSpiral(7, 1)
print(len(a.data[0].x))                            # 10000
print(len(logSpiral(7, 1, num_points=100).data[0].x))   # 100 —— 显式传参换缓存键
spiral_config.num_points = 100
print(len(logSpiral(7, 1).data[0].x))              # 10000 —— 命中旧缓存
_calculate_log_spiral_points.cache_clear()
print(len(logSpiral(7, 1).data[0].x))              # 100
spiral_config.num_points = 10000
_calculate_log_spiral_points.cache_clear()
```

## plotly 收尾语法

返回 `go.Figure`；叠加用 `.data` 重组：

```python
import plotly.graph_objects as go
from cprdspy import chrysanthemum_by_petal, logSpiral

petals = chrysanthemum_by_petal(6, 1.5, 6, 0.3, ["#e41a1c", "#377eb8", "#4daf4a",
                                                 "#984ea3", "#ff7f00", "#a65628"])
core = logSpiral(6, 0.6, "#333333", direction="out")

fig = go.Figure(data=list(petals.data) + list(core.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=False,
    title="菊花 + 中心螺旋",
)
fig.write_html("spirals.html")
print(len(fig.data))    # 12 + 1
```

```python
# doc-skip
from cprdspy import logSpiral

fig = logSpiral(6, 2, "blue")
fig.show()                                    # 浏览器交互
fig.write_image("spiral.png", scale=2)        # 需要额外 pip install kaleido
```

## 常见坑

1. `n=1` 的螺旋全是 `NaN`；`n=2` 数值爆炸。**用 `n ≥ 3`**。
2. `logSpiral_in/out`、`n_spiral_rotate_in/out` 都是 `*args, **kwargs` 包装，再传 `direction=` 会 `TypeError`。
3. `colors` 不能用 `"r"/"g"/"b"`，必须是完整 CSS 色名或十六进制。
4. `rodincoil` 的线宽兜底在 `Circles` 的 config 里，改 `spiral_config` 没用。
5. `SpiralConfig.default_color` 与 `show_center` 是"死属性"，改了不产生任何效果。
6. 一个 `n_spiral` 会画 N 条、每条 10000 个点，HTML 很容易超过 10 MB；分享前把 `num_points` 降到 1000 左右。
7. 本模块被 `try/except ImportError` 包着导入，名字缺失时先单独 import 子模块看真实报错。

## 旧版 `spiral.py`（无 config）

没有 `*Config`；`logSpiral` 的签名多了 `a, b` 两个形状系数，函数名与参数顺序都和 config 版不同。

| 旧版函数 | 返回 | 备注 |
|---|---|---|
| `logSpiral(n, a, b, cyc, color="b", theta=0)` | `go.Figure` | `a`/`b` 是 x/y 系数；默认色 `"b"` → **`ValueError`** |
| `logSpiral_out` / `logSpiral_in` | `go.Figure` | 同上，同样要显式给合法颜色 |
| `n_spiral(n, cyc, color, theta=0)` | `go.Figure` | 密度固定，无 `N` 参数 |
| `n_spiral_rotate` / `_out` / `_in` | `go.Figure` | 同上 |
| `calla_petal(n, cyc, theta, color)` / `calla_by_petal(n, cyc, N, theta, colors)` | `go.Figure` | 马蹄莲花瓣，config 版没有对应函数 |
| `rodincoil(R, r, n, color="b", theta=0)` / `rodincoil_colorful(R, r, n, colors, theta=0)` | `go.Figure` | 默认色非法 |

```python
from cprdspy.CPR_plotly.Spirals.spiral import logSpiral as legacy_logSpiral

fig = legacy_logSpiral(6, 1, 1, 2, color="blue")   # n, a, b, cyc
print(len(fig.data))                                # 1
```

**结论**：新代码用 `spiral_config` 版；想画马蹄莲（`calla_*`）目前只有旧版或 `cprdspy.calla_plt`。

## 相关文档

- 父目录：[../README.md](../README.md)
- 圆（罗丹线圈的基础）：[../Circles/README.md](../Circles/README.md) · 花（另一种花瓣算法）：[../Flowers/README.md](../Flowers/README.md)
