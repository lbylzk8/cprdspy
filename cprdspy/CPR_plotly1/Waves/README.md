# cprdspy/CPR_plotly1/Waves — 由同心圆族排成的波形

> 顶层别名：`cprdspy.wave_plt`、`wave_fill_plt`、`wave_ari_plt`、`wave_geo_plt`、`wave_wave_plt` …（共 8 个）
> 子包：`cprdspy.CPR_plotly1.Waves.waves` · 相关：[../README.md](../README.md)

## 这个目录提供什么

8 个函数，把 [Circles](../Circles/README.md) 的 `concentric_circles(_fill)` 摆到圆周上的一组位置上：

- `wave` / `wave_fill`：统一入口，`mode` 选等差或等比；
- `wave_ari` / `wave_ari_fill`：固定等差（公差 `A`）；
- `wave_geo` / `wave_geo_fill`：固定等比（公比 `A`）；
- `wave_wave` / `wave_wave_fill`：**波形的波形**——把 `wave` 再摆一圈，trace 数按平方增长。

它们都只返回 **trace 列表**（`list[go.Scatter]`），不创建 Figure、不显示。
必须 `go.Figure(data=traces)` 才能看到图。

## 30 秒跑通（六步，缺一不可）

```python
import plotly.graph_objects as go
from cprdspy import wave_plt        # 顶层别名

traces = wave_plt(P=6, F=2, A=1.2, points=120)   # 1) list[Scatter]，7 组 × 6 条 = 42 条
fig = go.Figure(data=traces)                     # 2) 装进 Figure —— 否则没有图
fig.update_layout(                               # 3) 版式
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=40, b=10),
    title="CPR wave",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)  # 4) 等比例，否则圆被压成椭圆
fig.show()                                       # 5) 浏览器交互
fig.write_html("wave.html")                      # 6) 离线分享
# fig.write_image("wave.png", scale=2)           # 需要 pip install kaleido
```

- `traces` 是 `list[go.Scatter]`，不是 Figure；直接运行只有文本；
- 默认 `wave()` 就有 26 条 trace（含圆心 marker），大参数下 HTML 会很大；
- 第 4 步不能省：整张图由圆组成，坐标轴不等比就全变成椭圆。

## 参数地图（先看这个，再看函数）

| 本目录参数 | 含义 | 对应 `concentric_circles` 参数 |
|---|---|---|
| `P` | 圆周上的位置数；实际画 `P+1` 组（首尾重叠） | —— |
| `F` | 每组同心圆的**每侧**圈数 | `n` |
| `A` | 等差公差 `d` / 等比公比 `q` | `param` |
| `R` | 每组的基准半径 | `radius` |
| `points` | 每个圆的采样点数 | `points` |
| `show_center` | 是否给每组画圆心 marker | `show_center` |

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import wave_plt` | 推荐 |
| `from cprdspy.CPR_plotly1 import wave_plotly` | family 根 |
| `from cprdspy.CPR_plotly1.Waves import wave` | 子包属性 |
| `from cprdspy.CPR_plotly1.Waves.waves import wave` | 模块路径（`waves.py`，复数） |

## 函数一览（返回值为本机 `type()` / `len()` 实测）

| 函数 | 模式 | 关键参数 | 返回（默认参数） |
|---|---|---|---|
| `wave` | 统一，默认 `geometric` | `A`,`F`,`P`,`mode`,`direction` | `list[Scatter]`，26 条 |
| `wave_fill` | 统一 + 填充 | 上者 + `fill_*`/`edge_*` | `list[Scatter]`，39 条 |
| `wave_ari` | 等差 | `A`（公差 d） | `list[Scatter]`，65 条 |
| `wave_ari_fill` | 等差 + 填充 | 上者 + 填充参数 | `list[Scatter]`，117 条 |
| `wave_geo` | 等比 | `A`（公比 q） | `list[Scatter]`，26 条 |
| `wave_geo_fill` | 等比 + 填充 | 上者 + 填充参数 | `list[Scatter]`，39 条 |
| `wave_wave` | 波形的波形 | 上者 + 嵌套 | `list[Scatter]`，338 条 |
| `wave_wave_fill` | 波形的波形 + 填充 | 上者 + 填充参数 | `list[Scatter]`，507 条 |

## 逐个函数

### `wave(A=1, F=3, P=12, rotation=0, use_degree=True, mode="geometric", direction="both", ...)`

```python
from cprdspy import wave_plt

traces = wave_plt(P=6, F=2, A=1.2, points=120)
print(type(traces).__name__, len(traces))   # list 42
```

- 默认 `mode="geometric"`、`A=1`，而等比模式里 `A` 是**公比**：`q=1` 意味着每组只有半径 1 的一个圆，
  看起来就是一圈圆点，不是"波形"——想看层叠效果请把 `A` 设成 `1.2` 之类；
- `P+1` 组里 `i=0` 与 `i=P` 角度相同（`i·2π/P`），**首尾两组完全重合**，这是实现细节不是 bug，
  介意可以自己把 `P` 当成"组数-1"来理解；
- `wave_plt(P=6, F=2, A=1.2, show_center=False)` 会少掉 7 条 marker trace（42 → 35）；
- `mode` 只看首字母（`a…` 等差 / `g…` 等比），非法值不会报错，只会退化成单个基准圆。

### `wave_fill(...)`

```python
from cprdspy import wave_fill_plt

traces = wave_fill_plt(P=4, F=2, A=1.2, points=120)
print(len(traces))   # 5 组 × (1 圆心 + 5 填充 + 5 边线) = 55
```

- 每组先铺填充再画边线，所以 trace 数比 `wave` 多得多；
- `fill_color` 缺省回退 `edge_color` → `color`；`fill_alpha` 默认 0.3；
- 同 `wave` 一样，`A=1` 时等比模式只有单圆。

### `wave_ari(...)` / `wave_ari_fill(...)`

```python
from cprdspy import wave_ari_plt, wave_ari_fill_plt

print(len(wave_ari_plt(P=4, F=2, A=1, points=120)))        # 5 × 4 = 20
print(len(wave_ari_fill_plt(P=4, F=2, A=1, points=120)))   # 5 × 7 = 35
```

- 等差模式 `A` 是公差 `d`，`A=1` 时半径为 `1±1, 1±2, ...`，负半径被丢弃；
- `F` 是每侧圈数，最大 `2F+1` 个圆（含基准）；默认 `P=12, F=3` 时 13 组 × 5 条 = 65 条 trace；
- 填充版每组 = 1 圆心 + 填充数 + 边线数。

### `wave_geo(...)` / `wave_geo_fill(...)`

```python
from cprdspy import wave_geo_plt, wave_geo_fill_plt

print(len(wave_geo_plt(P=4, F=2, A=1.2, points=120)))        # 5 × 6 = 30
print(len(wave_geo_fill_plt(P=4, F=2, A=1.2, points=120)))   # 5 × 11 = 55
```

- 等比模式 `A` 是公比 `q`：`q>1` 向外扩、`0<q<1` 向内缩；`q=0` 会 `ValueError`；
- `wave_geo(A=1)` 与 `wave(A=1)` 完全等价（都是单圆），别用它来画"波浪"；
- 除了固定 `mode="geometric"`，其余参数与 `wave` 相同。

### `wave_wave(...)` / `wave_wave_fill(...)`

```python
from cprdspy import wave_wave_plt, wave_wave_fill_plt

print(len(wave_wave_plt(P=3, F=2, A=1.2, points=100)))        # 4 × 24 = 96
print(len(wave_wave_fill_plt(P=2, F=2, A=1.2, points=80)))    # 3 × 33 = 99
```

- 结构是"每个外层位置再画一整组 `wave`"，所以组数约 `(P+1)²`；默认参数下 338 条 trace，
  填充版 507 条，HTML 体积和渲染时间都明显上升；
- 调参时优先降 `P`（平方级），再降 `F`（线性）；
- `wave_wave` 内部把已转成弧度的 `rotation` 以 `use_degree=False` 继续传，角度处理是对的；
- 同样支持 `direction`、`show_center`、`color` 等公共参数。

## 组合示例：等比波 + 等差波叠加

```python
import plotly.graph_objects as go
from cprdspy import wave_plt, wave_ari_plt

traces = []
traces += wave_plt(P=6, F=2, A=1.25, points=120, color="#1f77b4")
traces += wave_ari_plt(P=6, F=1, A=0.6, points=120, color="#ff7f0e", alpha=0.7)

fig = go.Figure(data=traces)
fig.update_layout(width=700, height=700, template="plotly_white", title="Waves combo")
fig.update_yaxes(scaleanchor="x", scaleratio=1)
fig.show()
fig.write_html("waves_combo.html")
```

## 常见坑

- **只返回 trace**：8 个函数都要 `go.Figure(data=...)` 才有图；
- **`A=1` 的等比模式 = 单圆**：`wave`/`wave_geo`/`wave_fill`/`wave_geo_fill` 的默认值都是 1，
  直接跑默认参数看到的是一圈圆，不是层叠波形；
- **`P+1` 组首尾重叠**：`i=P` 与 `i=0` 角度相同，白画一组；
- **`F` 是每侧圈数**：`direction="both"` 时一组最多 `2F+1` 个圆（含基准）；
  默认 `F=3, A=1` 的等差模式因负半径被过滤，恰好剩下 5 个圆；
- **`wave_wave` 是平方级**：默认 338/507 条 trace，参数一大就会卡；先降 `P`；
- **`show_center=True` 每组多一条 marker**：不想要圆心点就设 `False`；
- **`mode` 非法值静默退化**：不报错，只画基准圆；
- **traces 可复用**：`fig.add_traces(other_traces)` 可把多组波形叠到同一张图，不会消耗 traces；
- **坐标轴不等比**：所有圆都会变椭圆；`show()` 要浏览器，`write_image` 需 `pip install kaleido`。

## 相关文档

- [CPR_plotly1 总览](../README.md)
- [Circles](../Circles/README.md) —— `concentric_circles` 的原始语义
- [Stars](../Stars/README.md) —— 另一种重复图形
