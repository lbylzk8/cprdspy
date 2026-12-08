# cprdspy/CPR_plotly/Circles — 圆与同心圆（config 驱动版）

> 顶层入口（**无后缀**）：`cprdspy.circle` / `cprdspy.circle_from_point` / `cprdspy.concentric_circles` / `cprdspy.concentric_circles_geometric`
> 子包：`cprdspy.CPR_plotly.Circles.circle_config`（绘画函数）与 `cprdspy.CPR_plotly.Circles.circle`（旧版，见文末）
> 相关：父目录 [../README.md](../README.md) · 同族：`circle_plt`（CPR_plotly1，返回 trace 列表）、`circle_mpl`（CPR_matplotlib，画到 `ax`）

## 这个目录提供什么

单个圆、由"圆心 + 圆上一点"反推半径的圆、等差同心圆、等比同心圆，共四个一次性函数，全部返回配好等比例坐标轴的 `go.Figure`。
采样点数、默认颜色、线宽、透明度、是否画出圆心，统一放在模块单例 `config`（`CircleConfig` 实例）里。
`Waves` 与 `Spirals.rodincoil` 都是拿这里的 `circle` / `concentric_circles` 拼出来的，所以改这个目录的 `config` 会连带影响那两个模块的默认外观。

## 30 秒跑通

```python
import plotly.graph_objects as go
from cprdspy import circle

fig = circle((0, 0), 1)                  # center, radius -> go.Figure
print(type(fig).__name__, len(fig.data))  # Figure 1
fig.update_layout(width=600, height=600, title="CPR circle")
fig.write_html("circle.html")
```

## 导入方式

| 写法 | 拿到什么 | 说明 |
|---|---|---|
| `cprdspy.circle` | 函数 | 推荐；config 版 |
| `from cprdspy import circle, concentric_circles` | 函数 | 同上 |
| `from cprdspy.CPR_plotly.Circles.circle_config import circle` | 函数 | 子包路径，等价 |
| `from cprdspy.CPR_plotly.Circles import circle` | **模块** | 陷阱：`circle.py` 与函数同名 |
| `from cprdspy.CPR_plotly.Circles.circle import circle` | 函数（旧版） | 只接受 `center, radius, color` |
| `from cprdspy.CPR_plotly.Circles.circle1 import circle` | 函数（旧版副本） | 与 `circle.py` 内容逐字节相同 |

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `circle` | 画一个圆 | `center, radius, color, width, opacity, name` | `go.Figure`（1 条 trace；`show_center=True` 时 2 条） |
| `circle_from_point` | 圆心 + 圆上一点 → 圆 | `center, point, **kwargs` | `go.Figure` |
| `concentric_circles` | 等差同心圆 | `center, n, d, radius, direction="both", **kwargs` | `go.Figure`（`2n+1` 条 trace） |
| `concentric_circles_geometric` | 等比同心圆 | `center, n, q, radius, direction="both", **kwargs` | `go.Figure`（`2n+1` 条 trace） |
| `CircleConfig` | 配置类 | 属性见下节 | 实例 |
| `CircleError` | 异常类（半径非法、参数名写错都抛它） | — | — |
| `config` | 全局单例 `CircleConfig()` | — | 实例 |

四个函数失败时**抛 `CircleError`**（和 `Arcs` 的"返回 `None`"不同）。

## 逐个函数

### `circle(center, radius, color=None, width=None, opacity=None, name=None)`

```python
from cprdspy import circle

fig = circle((0, 0), 1)                                    # 单位圆
big = circle((2, 0), 3, color="tomato", width=5, opacity=0.5, name="R=3")
print(len(fig.data), len(big.data))                        # 1 1
print(big.data[0].name, big.data[0].line.color, big.data[0].opacity)  # R=3 tomato 0.5
```

- `center` 必须是长度 2 的序列，`radius` 必须 > 0；`radius <= 0` 抛 `CircleError: Error drawing circle: Radius must be positive`。
- `color`/`width`/`opacity` 留空才用 `config` 的值；`opacity=0` **无效**（内部写的是 `opacity or config.opacity`，`0` 被当成"没传"，回到 `1.0`）。
- `name` 进 legend；`config.show_center=True` 时额外加一条 `markers` trace（名字是 `"<name> center"`）。

### `circle_from_point(center, point, **kwargs)`

半径由 `|point - center|` 反推，其余参数原样转给 `circle`。

```python
from cprdspy import circle_from_point

fig = circle_from_point((0, 0), (3, 4))     # 半径 = 5
print(type(fig).__name__, len(fig.data))    # Figure 1
fig2 = circle_from_point((0, 0), (0, 2), color="teal", name="R=2")
print(fig2.data[0].line.color)              # teal
```

- 传了 `circle` 不认识的参数（例如 `line_width=`）会在 `circle` 里变成 `CircleError`。
- `point == center` 时半径为 0，直接抛 `CircleError`。

### `concentric_circles(center, n, d, radius, direction="both", **kwargs)`

等差：`radius ± i*d`，`i` 从 0 到 `n-1`，外加始终补一条基准圆。

```python
from cprdspy import concentric_circles

both = concentric_circles((0, 0), 3, 0.2, 1)                     # 双向
out  = concentric_circles((0, 0), 3, 0.2, 1, direction="out")     # 只向外
inside = concentric_circles((0, 0), 3, 0.2, 1, direction="in", color="#2ca02c")
print(len(both.data), len(out.data), len(inside.data))           # 7 4 4
```

- **坑**：`direction="both"` 时 `i=0` 的两圈半径都等于 `radius`，再加上最后补的基准圆，于是基准圆被画了 **3 次**；`2n+1` 条 trace 里有 3 条是同一根线。
- `direction="in"` 时 `radius - i*d <= 0` 的圈会被跳过（逻辑是 `if r > 0`），所以 trace 数可能少于 `2n+1`。
- `**kwargs` 只会转给 `create_circle_trace`，合法键只有 `color` / `width` / `opacity` / `name`；写 `line_color=` 之类会得到 `CircleError: ... unexpected keyword argument`。

### `concentric_circles_geometric(center, n, q, radius, direction="both", **kwargs)`

等比：`radius * q**i`（向外）与 `radius / q**i`（向内）。

```python
from cprdspy import concentric_circles_geometric

fig = concentric_circles_geometric((0, 0), 4, 1.3, 1)   # 每圈 ×1.3
print(len(fig.data))                                     # 9 = 2*4+1
try:
    concentric_circles_geometric((0, 0), 2, 0, 1)        # q 必须 > 0
except Exception as e:
    print(type(e).__name__)                              # CircleError
```

- `q=1` 时所有圈重合，得到 9 条完全重叠的 trace。
- `q>1` 向外发散，`q<1` 向内收敛；向内分支不做 `> 0` 过滤，`q` 极端小会造成极大坐标把图压扁。

### `CircleConfig` 与 `config`

| 属性 | 默认值 | 作用 |
|---|---|---|
| `num_points` | `10000` | 每个圆的采样点数 |
| `default_color` | `"#1f77b4"` | 没给 `color` 时用它 |
| `line_width` | `2` | 没给 `width` 时用它 |
| `opacity` | `1.0` | 没给 `opacity` 时用它 |
| `show_center` | `False` | 是否在圆心加一条 marker trace |

`config.layout` 是只读属性，返回 `{"showlegend": True, "margin": {...}, "yaxis": {"scaleanchor": "x", "scaleratio": 1}}`，函数用 `fig.update_layout(**config.layout)` 套上去。

```python
from cprdspy import circle, circle_config

circle_config.show_center = True            # 让圆心显示出来
fig = circle((0, 0), 1)
print(len(fig.data), fig.data[0].mode)      # 2 markers
circle_config.show_center = False           # 复原
print(len(circle((0, 0), 1).data))          # 1
```

## 改 config 会不会影响已经画好的图？

不会。值在函数调用时被复制进 trace 的 `line` / `marker`，`Figure` 不回查 `config`。

```python
from cprdspy import circle, circle_config

before = circle((0, 0), 1)
circle_config.default_color = "#ff0000"
circle_config.line_width = 9
after = circle((0, 0), 1)
print(before.data[0].line.color, before.data[0].line.width)   # #1f77b4 2
print(after.data[0].line.color, after.data[0].line.width)     # #ff0000 9
circle_config.default_color = "#1f77b4"
circle_config.line_width = 2
```

**但 `num_points` 有缓存坑**：`_calculate_circle_points` 是 `lru_cache`，而 `circle()` 调用它时**不传** `num_points`（用默认 `None` 再去读 `config`），所以缓存键只有 `(center, radius)`。同一个圆心 + 半径第二次调用会直接命中旧结果，改了 `config.num_points` 也不再生效：

```python
from cprdspy import circle, circle_config
from cprdspy.CPR_plotly.Circles.circle_config import _calculate_circle_points

a = circle((5, 5), 1)
circle_config.num_points = 100
b = circle((5, 5), 1)                    # 命中缓存，仍是 10000 个点
print(len(a.data[0].x), len(b.data[0].x))    # 10000 10000
_calculate_circle_points.cache_clear()       # 手动清缓存
c = circle((5, 5), 1)
print(len(c.data[0].x))                      # 100
circle_config.num_points = 10000
_calculate_circle_points.cache_clear()
```

## plotly 收尾语法

本模块函数返回的是 `go.Figure`（**不是 trace 列表**）。要叠加形状，用 `.data` 重新组装 `go.Figure(data=...)`：

```python
import plotly.graph_objects as go
from cprdspy import circle, concentric_circles_geometric

base = circle((0, 0), 1, color="#1f77b4")
rings = concentric_circles_geometric((0, 0), 3, 1.4, 1, color="#ff7f0e")

fig = go.Figure(data=list(base.data) + list(rings.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    title="圆 + 等比同心圆",
)
fig.write_html("circles.html")
print(len(fig.data))   # 1 + 7 = 8
```

```python
# doc-skip
from cprdspy import circle

fig = circle((0, 0), 1)
fig.show()                                    # 浏览器交互
fig.write_image("circle.png", scale=2)        # 需要额外 pip install kaleido
```

## 常见坑

1. `opacity=0` 不生效（`opacity or config.opacity`）；想要全透明就直接别画。
2. `config.num_points` 对**同一圆心+半径**的第二次调用无效，见上面的缓存说明。
3. `concentric_circles(direction="both")` 会把基准圆画 3 遍，`.data` 长度与肉眼看到的圈数不一致。
4. `**kwargs` 只认 `color/width/opacity/name`，写 `line_color=` 一类的名字会抛 `CircleError`。
5. 三个同心圆函数内部**都**调用 `config.layout`，所以图例默认打开，`n` 大时 legend 会很长，记得 `fig.update_layout(showlegend=False)`。
6. `cprdspy.circle_config` 是**配置对象**，`cprdspy.CPR_plotly.Circles.circle_config` 才是**模块**。

## 旧版 `circle.py` / `circle1.py`（无 config）

`circle1.py` 与 `circle.py` 内容逐字节相同，属于同一份老实现：没有 `*Config`，颜色参数默认值写死（大量 `color="b"`），采样点数固定 10000/100000，且**没有被 `cprdspy/__init__.py` 导出**。

| 旧版函数 | 返回 | 备注 |
|---|---|---|
| `circle(center, radius, color="blue")` | `go.Figure` | 默认色合法，可用 |
| `circle_p(center, point, color="b")` | `go.Figure` | 默认色 `"b"` 在 plotly 6 里会 `ValueError` |
| `ConcentricCircles(center, n, d, radius, color="b")` | `go.Figure` | 双向等差；双向时同样重复画基准圆 |
| `ConcentricCircles_o` / `ConcentricCircles_i` | `go.Figure` | 向外 / 向内，默认色 `"b"` |
| `ConcentricCircles_Pro` / `_Pro_o` / `_Pro_i` | `go.Figure` | 等比版本；文件里 `ConcentricCircles_Pro_i` 被定义了两次，后一个覆盖前一个 |

```python
from cprdspy.CPR_plotly.Circles.circle import circle as legacy_circle

fig = legacy_circle((0, 0), 1)            # 只接受 center, radius, color
print(type(fig).__name__, len(fig.data))  # Figure 1
```

**结论**：新代码一律用 `circle_config` 版（顶层 `cprdspy.circle` 就是它）；旧版只在维护老脚本、或想复刻当年固定采样密度时使用。

## 相关文档

- 父目录：[../README.md](../README.md)
- 弧（同心弧的基础）：[../Arcs/README.md](../Arcs/README.md) · 波（内部就是同心圆阵列）：[../Waves/README.md](../Waves/README.md)
