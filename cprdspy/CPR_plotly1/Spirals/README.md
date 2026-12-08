# cprdspy/CPR_plotly1/Spirals — 对数螺线、n 边形螺线与马蹄莲

> 顶层别名：`cprdspy.logSpiral_plt`、`nSpiral_plt`、`nSpirals_plt`、`calla_petal_plt`、`calla_plt`（共 5 个）
> 子包：`cprdspy.CPR_plotly1.Spirals.spiral` · 相关：[../README.md](../README.md)

## 这个目录提供什么

5 个函数，全部围绕同一条**广义对数螺线**：

- `logSpiral`：基础螺线，一条曲线；
- `nSpiral` / `nSpirals`：把基础螺线旋转复制成 `2N` 条（`nSpirals` 用 `a=±1` 做镜像）；
- `calla_petal`：两段反向螺线拼一片马蹄莲花瓣；
- `calla`：`N` 片花瓣绕中心排成完整马蹄莲。

它们都只返回 **trace 列表**（`list[go.Scatter]`），不会创建 Figure、不会显示；
必须 `go.Figure(data=traces)` 才能看到图。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import logSpiral_plt     # 顶层别名

traces = logSpiral_plt(n=4, cyc=1.0, color="#1f77b4")   # 1) list[Scatter]，1 条
fig = go.Figure(data=traces)                            # 2) 装进 Figure —— 否则没有图
fig.update_layout(                                      # 3) 版式
    width=600, height=600,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR spiral",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)         # 4) 等比例，否则螺线被拉扁
fig.show()                                              # 5) 浏览器交互
fig.write_html("spiral.html")                           # 6) 离线分享
# fig.write_image("spiral.png", scale=2)                # 需要 pip install kaleido
```

- `traces` 是 `list[go.Scatter]`，不是 Figure；直接运行只有文本；
- `logSpiral` 内部固定 `showlegend=False`，所以这族函数**没有图例**，别指望 `label`/`name`；
- 第 4 步不能省：螺线是各向同性的，坐标轴不等比会把它压成椭圆。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import logSpiral_plt` | 推荐 |
| `from cprdspy.CPR_plotly1 import logSpiral_plotly` | family 根 |
| `from cprdspy.CPR_plotly1.Spirals import logSpiral` | 子包属性 |
| `from cprdspy.CPR_plotly1.Spirals.spiral import logSpiral` | 模块路径（`spiral.py`） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 | 作用 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `logSpiral` | 广义对数螺线（一条） | `n`,`a`,`b`,`cyc`,`theta`,`rotation`,`direction` | `list[Scatter]`，1 条 |
| `nSpiral` | 旋转复制成 `2N` 条 | `n`,`a`,`N`,`cyc`,`theta`,`direction` | `list[Scatter]`，2N 条（默认 8） |
| `nSpirals` | 同上，用 `a=±1` 镜像 | `n`,`N`,`cyc` | `list[Scatter]`，2N 条（默认 8） |
| `calla_petal` | 马蹄莲花瓣（两条反向螺线） | `n`,`a`,`cyc`,`theta` | `list[Scatter]`，2 条 |
| `calla` | 完整马蹄莲（`N` 片花瓣） | `n`,`N`,`cyc`,`colors` | `list[Scatter]`，2N 条（默认 24） |

## 逐个函数

### `logSpiral(n=4, a=1, b=1, cyc=0.5, theta=0, rotation=0, direction="both", ...)`

```python
from cprdspy import logSpiral_plt

traces = logSpiral_plt(n=4, a=1, b=1, cyc=1.0, theta=0, rotation=0, direction="both")
print(type(traces).__name__, len(traces), len(traces[0].x))   # list 1 1000

x, y = logSpiral_plt(plot=False)
print(x.shape, y.shape)                                        # (1000,) (1000,)
```

- `n` 决定基底 `cos(π/n)`，必须取 **≥3** 的整数；`n=2` 时基底≈0，实测坐标会爆到 `1e32` 量级，图不可用；
- `cyc` 是"每个方向的周期数"（1 周期 = 2π）；`direction` 控制画哪一段：
  `"in"` 从 `r=1` 向内收、`"out"` 向外扩、`"both"` 连成一条从内到外的曲线；
- `theta`/`rotation` 默认按**度**（`use_degree=True`），两者都转成弧度后加到角度上；
- `a`/`b` 是 x/y 方向缩放，`a≠b` 会得到椭圆化螺线；
- 采样点固定 `1000` 个，没有 `points` 参数；
- `alpha` 只在 `plot=True` 时有用；`plot=False` 返回 `(x, y)` 两个 ndarray，不是 trace。

### `nSpiral(n=4, a=1, N=4, cyc=0.5, theta=0, rotation=0, direction="both", ...)`

把 `logSpiral` 正反两个相位各复制 `N` 次，默认 8 条 trace。

```python
from cprdspy import nSpiral_plt

traces = nSpiral_plt(n=4, a=1, N=4, cyc=0.8)
print(len(traces))   # 2 * 4 = 8
```

- `a` 只作用于 x 方向，`a>1` 会把整组螺线拉成横向椭圆；
- 每条子螺线都写死 `alpha=1`、`showlegend=False`，没有透明度/图例参数；
- `N` 越大越密，但 trace 数按 `2N` 线性增长。

### `nSpirals(n=4, N=4, cyc=0.5, ...)`

与 `nSpiral` 的区别：固定 `a=1` 和 `a=-1` 两次调用，得到镜像对称的一对。

```python
from cprdspy import nSpirals_plt

print(len(nSpirals_plt(n=4, N=4)))   # 8
```

- 同样没有 `a` 参数（固定 ±1），也没有 `alpha`；
- 想要椭圆化请用 `nSpiral(a=...)`，想要镜像对称用 `nSpirals`。

### `calla_petal(n=4, a=1, cyc=1.25, theta=0, color="blue", rotation=0, direction="both", ...)`

一片马蹄莲花瓣 = 两条 `a` 与 `-a` 的螺线。

```python
from cprdspy import calla_petal_plt

traces = calla_petal_plt(n=4, a=1, cyc=1.25, color="#d62728")
print(len(traces))   # 2
```

- 参数里有 `color` 和 `line_width`，但**没有** `alpha`（透明度固定 1）；
- `theta`/`rotation` 仍按度（`use_degree=True`）；
- 返回 2 条 trace，分别是 +a 和 -a 的螺线。

### `calla(n=4, a=1, cyc=1.25, N=12, theta=0, colors=None, rotation=0, direction="both", ...)`

`N` 片花瓣绕中心排成完整马蹄莲，默认 24 条 trace。

```python
from cprdspy import calla_plt

traces = calla_plt(n=4, a=1, cyc=1.25, N=8, colors=["red", "green", "blue", "orange"] * 2)
print(len(traces))   # 2 * 8 = 16
```

- `colors` 默认是 `["red","green","blue"] * 4`，只有 **12** 个；`N > 12` 会
  `IndexError: list index out of range`（实测 `calla(N=20)` 即报此错）。自定义颜色时长度要 ≥ `N`；
- 没有 `alpha` 参数；每条花瓣的 `showlegend=False`，整张图没有图例；
- `colors` 是逐片取色，不是 colorscale；颜色列表按 `colors[i]` 直接索引，不会循环。

## 组合示例：基础螺线 + 旋转复制 + 马蹄莲

```python
import plotly.graph_objects as go
from cprdspy import logSpiral_plt, nSpiral_plt, calla_plt

traces = []
traces += logSpiral_plt(n=4, cyc=0.8, color="#1f77b4", line_width=2)
traces += nSpiral_plt(n=5, N=6, cyc=0.6, color="#ff7f0e", line_width=1)
traces += calla_plt(n=4, cyc=1.25, N=6, colors=["#2ca02c", "#9467bd", "#8c564b"] * 2)

fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white", title="Spirals combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("spirals_combo.html")
```

## 常见坑

- **只返回 trace**：5 个函数都要 `go.Figure(data=...)` 才有图；
- **`n=2` 不可用**：基底 `cos(π/2)≈6e-17`，坐标会指数爆炸到 `1e32`；`n` 取 ≥3；
- **没有图例/透明度**：`logSpiral` 固定 `showlegend=False`；`alpha` 只有 `logSpiral` 有；
- **`calla` 的颜色列表只有 12 个**：`N > 12` 或 `colors` 长度不足都抛 `IndexError`；
- **`calla` 的 `colors` 不循环**：`colors[i]` 直接索引，长度必须够；
- **角度制**：`theta`/`rotation` 默认度，`use_degree=False` 才按弧度；
- **traces 可复用**：`fig.add_traces(other_traces)` 可把多组螺线叠到同一张图，不会消耗 traces；
- **坐标轴不等比**：不加 `scaleanchor` 螺线会被压扁；`show()` 要浏览器，`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Circles](../Circles/README.md) —— 同心圆
- [Flowers](../Flowers/README.md) —— 另一种"花瓣"实现
