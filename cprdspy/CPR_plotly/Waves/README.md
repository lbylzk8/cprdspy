# cprdspy/CPR_plotly/Waves — 圈上波（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.wave_circle_arithmetic`、`wave_circle_geometric`、`wave_circle_ari_o`、`wave_circle_ari_i`、`wave_circle_ari`、`wave_circle_pro_o`、`wave_circle_pro_i`、`wave_circle_pro`
> 子包：`cprdspy.CPR_plotly.Waves.wave_config`（绘画函数）与 `cprdspy.CPR_plotly.Waves.wave`（旧版，见文末）
> 相关：父目录 [../README.md](../README.md) · 同族：`wave_plt` / `wave_ari_plt` / `wave_geo_plt` / `wave_wave_plt`（CPR_plotly1，返回 trace 列表）、同名 `_mpl` 版本（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

"波"= 把一组**同心圆**沿单位圆均匀复制 `P+1` 份：`A` 控制同心圆的间距/比例，`F` 控制每个位置上有几圈，`P` 控制波峰的数量。
等差版（`wave_circle_arithmetic`，半径步长 `A`）与等比版（`wave_circle_geometric`，比例 `√A`）各一套，另外各配 3 个方向别名（`_o` 向外 / `_i` 向内 / 无后缀双向）。
同心圆本身来自 `Circles.concentric_circles`，所以本模块的 `config` 只管颜色/线宽，**采样密度要改 `cprdspy.circle_config`**。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import wave_circle_arithmetic

fig = wave_circle_arithmetic(0.1, 3, 6)   # A=0.1, F=3, P=6
print(type(fig).__name__, len(fig.data))   # Figure 56
fig.update_layout(width=600, height=600, title="CPR wave")
fig.write_html("wave.html")
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.wave_circle_arithmetic` | 函数 | 完整签名，推荐 |
| `cprdspy.wave_circle_ari` / `_ari_o` / `_ari_i` | 函数 | 双向 / 向外 / 向内的别名 |
| `cprdspy.wave_circle_geometric` / `wave_circle_pro*` | 函数 | 等比版本 |
| `from cprdspy.CPR_plotly.Waves.wave_config import wave_circle_ari` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Waves import wave` | **模块** | 旧版模块（**已不可用**，见文末） |
| `cprdspy.wave_config` | `WaveConfig` **实例** | 不是模块 |

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `wave_circle_arithmetic` | 等差圆形波 | `A, F, P, color, theta=0, R=1, direction="both", width, opacity, num_points, show_center` | `go.Figure` |
| `wave_circle_geometric` | 等比圆形波 | 同上（`A` 被当比例，内部取 `√A`） | `go.Figure` |
| `wave_circle_ari` | 等差，双向 | `A, F, P, color, theta=0, R=1, **kwargs` | `go.Figure` |
| `wave_circle_ari_o` / `_ari_i` | 等差，向外 / 向内 | 同上 | `go.Figure` |
| `wave_circle_pro` | 等比，双向 | 同上 | `go.Figure` |
| `wave_circle_pro_o` / `_pro_i` | 等比，向外 / 向内 | 同上 | `go.Figure` |
| `WaveConfig` / `config` / `WaveError` | 配置类 / 单例 / 异常 | — | — |

trace 数（`F` 圈、`P` 个波峰）：

| `direction` | 条数 |
|---|---|
| `"both"` | `(P+1)·(2F+1) + (2F+1)` |
| `"in"` / `"out"` | `(P+1)·(F+1) + (F+1)` |

例：`A=0.1, F=3, P=6` → `7·7+7 = 56`；`F=2, P=4, direction="in"` → `5·3+3 = 18`。

## 逐个函数

### `wave_circle_arithmetic(A, F, P, color=None, theta=0, R=1, direction="both", width=None, opacity=None, num_points=None, show_center=None)`

```python
from cprdspy import wave_circle_arithmetic

fig = wave_circle_arithmetic(0.1, 3, 6)                 # 半径步长 0.1，每处 3 圈，6 个波峰
print(len(fig.data))                                     # 56
only_out = wave_circle_arithmetic(0.15, 2, 4, color="red", direction="out")
print(len(only_out.data))                                # 18
```

- 圆心永远在 `(0, 0)`，**没有 `center` 参数**；`R` 是每个位置同心圆的基准半径。
- `A` 是**半径步长**（不是振幅百分比）：`A=0.1, F=3` 得到半径 `1, 1.1, 1.2`（向内）/ `1, 0.9, 0.8`；`A` 取 1 以上时会迅速铺满屏幕。
- 正中心的图案用 `config.center_color`（默认亮绿 `#0f0`），周围的波才用 `color`。
- `theta` 是波峰起始相位（弧度）；`P+1` 个波峰按 `2π/P` 均匀分布在**单位圆**上（半径固定 1，与 `R` 无关）。
- **坑**：`num_points=` 与 `show_center=` 实际不起作用（见下节"改 config"）。

### `wave_circle_geometric(A, F, P, color=None, theta=0, R=1, direction="both", width=None, opacity=None, num_points=None, show_center=None)`

等比版本：内部用 `q = √A`，半径是 `R·q**i`。

```python
from cprdspy import wave_circle_geometric

fig = wave_circle_geometric(1.5, 2, 4)      # q = √1.5 ≈ 1.22
print(len(fig.data))                         # 30
tight = wave_circle_geometric(1.1, 3, 6, direction="in", color="#2ca02c")
print(len(tight.data))                       # 7*(3+1)+4 = 32
```

- `A > 1` 向外放大，`A < 1` 向内收缩，`A = 1` 时所有圈完全重合（`q=1`）。
- `A = 0` 时 `q = 0`，`concentric_circles_geometric` 抛 `CircleError`，本函数把它包成 `WaveError`；`A < 0` 时 `√A` 得到 `NaN`，**不会报错**，但除基准圆外的圈全是空坐标（图上只剩中心图案）。

### 别名函数 `wave_circle_ari` / `_ari_o` / `_ari_i` / `wave_circle_pro` / `_pro_o` / `_pro_i`

```python
from cprdspy import wave_circle_ari_o

fig = wave_circle_ari_o(0.1, 3, 6, "red")   # color 是必填位置参数
print(len(fig.data))                         # 32 = 7*(2*3+1) 的一半方向
```

- 签名是 `(A, F, P, color, theta=0, R=1, **kwargs)`：**`color` 没有默认值**，不传就 `TypeError`。
- 别名内部已经固定 `direction`，再传 `direction=` 会 `TypeError: got multiple values for keyword argument 'direction'`。
- `_ari` / `_pro` 是双向，等价于 `direction="both"`。

### `WaveConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `default_color` | `"#1f77b4"` | 周围波的描边色兜底 |
| `center_color` | `"#0f0"` | 正中心那组圆的颜色（**不受 `color=` 影响**） |
| `num_points` | 取自 `circle_config.num_points`（10000） | ⚠️ 改它无效（见下） |
| `line_width` | 取自 `circle_config.line_width`（2） | 线宽兜底 |
| `opacity` | 取自 `circle_config.opacity`（1.0） | 透明度兜底 |
| `show_center` | 取自 `circle_config.show_center`（`False`） | ⚠️ 改它无效 |

`config.layout` 里 `showlegend` 是 **`False`**（trace 太多，默认关掉图例）。

```python
from cprdspy import wave_config, wave_circle_arithmetic

wave_config.center_color = "#ff7f0e"
fig = wave_circle_arithmetic(0.1, 2, 4)
print(fig.data[0].line.color)          # #ff7f0e
wave_config.center_color = "#0f0"
```

## 改 config 会不会影响已经画好的图？

不会。但有两处**看着能配、其实无效**的地方：

1. `WaveConfig` 在构造时把 `num_points` / `line_width` / `opacity` / `show_center` **拷贝**自 `circle_config`，之后两份对象再无联系。函数里 `config.num_points = _num_points` 改的是 `WaveConfig` 自己，而真正画圆的 `concentric_circles` 读的是 `circle_config.num_points` → **`num_points=` 参数是空操作**。
2. 同心圆的 `show_center` 由 `CircleConfig.show_center` 决定（构造时拷贝），`wave_circle_*` 的 `show_center=` 同样不生效。

想要更细/更省的采样，得改 `Circles` 的配置并清缓存：

```python
from cprdspy import circle_config, wave_circle_arithmetic
from cprdspy.CPR_plotly.Circles.circle_config import _calculate_circle_points

a = wave_circle_arithmetic(0.1, 1, 2)
circle_config.num_points = 200
_calculate_circle_points.cache_clear()
b = wave_circle_arithmetic(0.1, 1, 2)
print(len(a.data[0].x), len(b.data[0].x))     # 10000 200
circle_config.num_points = 10000
_calculate_circle_points.cache_clear()
```

## plotly 收尾语法

返回 `go.Figure`；两层波叠加用 `.data` 重组：

```python
import plotly.graph_objects as go
from cprdspy import wave_circle_arithmetic, wave_circle_geometric

ari = wave_circle_arithmetic(0.08, 2, 6, color="#1f77b4")
geo = wave_circle_geometric(1.25, 2, 6, theta=0.26, color="#ff7f0e")

fig = go.Figure(data=list(ari.data) + list(geo.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=False,
    title="等差波 + 等比波",
)
fig.write_html("waves.html")
print(len(fig.data))    # 56 + 56
```

```python
# doc-skip
from cprdspy import wave_circle_arithmetic

fig = wave_circle_arithmetic(0.1, 3, 6)
fig.show()                                   # 浏览器交互
fig.write_image("wave.png", scale=2)         # 需要额外 pip install kaleido
```

## 常见坑

1. trace 数是 `(P+1)·(2F+1)` 量级：`F=5, P=12` 就有 143 条，每条 10000 个点，HTML 会到几十 MB。
2. `num_points=` / `show_center=` 是空操作（见上节），别指望它们改变密度。
3. 中心那组圆用 `config.center_color`，`color=` 只作用于周围的波，两者容易配出撞色。
4. 别名函数的 `color` 是必填位置参数，且不能再传 `direction=`。
5. 圆心固定在原点，想平移只能 `fig.update_layout` / 手动给 trace 加偏移；没有 `center` 参数。
6. `A` 在等差版是"半径差"、在等比版是"半径比（取 √）"，两个版本的 `A` 语义不同。

## 旧版 `wave.py`（无 config，**已不可用**）

老实现把中心圆的颜色**硬编码**成 `"g"`（`ConcentricCircles_o((0, 0), F, A, R, "g")`），而 plotly 6 不接受单字母颜色，于是**每个函数在默认参数下都直接 `ValueError`**：

```python
from cprdspy.CPR_plotly.Waves.wave import wave_circle_ari

try:
    wave_circle_ari(0.1, 3, 6, "red")      # 内部仍会用 "g" 画中心圆
except ValueError:
    print("旧版 Waves 在 plotly 6 下不可用")   # 实测就是这条
```

| 旧版函数 | 返回 | 状态 |
|---|---|---|
| `wave_circle_ari_o` / `_ari_i` / `_ari` | `go.Figure` | 中心圆颜色 `"g"` → 必崩 |
| `wave_circle_pro_o` / `_pro_i` / `_pro` | `go.Figure` | 同上 |

**结论**：`Waves` 只使用 `wave_config` 版；旧版仅作历史参考，不要在新代码里调用。

## 相关文档

- 父目录：[../README.md](../README.md)
- 圆 / 同心圆（本模块的构件）：[../Circles/README.md](../Circles/README.md) · 点阵（同样的"单位圆上铺点"思路）：[../Dots/README.md](../Dots/README.md)
