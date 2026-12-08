# cprdspy/CPR_plotly — config 驱动的经典 plotly 后端（家族入口）

> 顶层入口：**无后缀原名** —— `cprdspy.circle`、`cprdspy.arc`、`cprdspy.n_points`、`cprdspy.logSpiral`、`cprdspy.n_flower_petal`、`cprdspy.wave_circle_ari` …
> 子包：`cprdspy.CPR_plotly.<形状>.<形状>_config`
> 另外两套后端：`cprdspy.*_plt`（`CPR_plotly1`，返回 trace 列表）、`cprdspy.*_mpl`（`CPR_matplotlib`，画到 `ax`）

## 这个目录是什么

`CPR_plotly` 是最早成型的 plotly 实现，特征是 **"`*Config` 类 + 一次性函数"**：

- 每个形状目录里有一个 `XxxConfig` 类和一个模块级单例 `config`，集中管理采样点数、默认颜色、线宽、透明度、标记样式；
- 绘画函数（`circle`、`arc_degree`、`draw_n_points_array` …）签名简洁，可选参数留空就取 `config` 的值；
- 函数**直接返回 `go.Figure`**（不是 trace 列表），出图只需要 `.show()` 或 `.write_html()`。

这套设计比 `CPR_plotly1`（每个函数返回 trace 列表、参数多达十几个）更适合"一行出图"，比 `CPR_matplotlib` 更适合交互式浏览；代价是底层 trace 的精细控制要自己拆 `.data`。

## 三套后端怎么选

| | **本版 `CPR_plotly`** | `CPR_plotly1` | `CPR_matplotlib` |
|---|---|---|---|
| 顶层别名 | 无后缀：`circle` | `_plt`：`circle_plt` | `_mpl`：`circle_mpl` |
| 函数返回 | `go.Figure` | `list[go.Scatter]` | `Line2D` 或 `None`（画在 `ax`） |
| 样式控制 | `config` 单例 + 少量参数 | 每个函数十几个参数 | 每个函数十几个参数 |
| 采样密度 | `config.num_points` | `points=` 参数 | `points=` 参数 |
| 角度单位 | 弧度 | `use_degree=True` 默认用度 | `use_degree=True` 默认用度 |
| 显示方式 | `fig.show()` / `write_html` | 自己 `go.Figure(data=traces)` | `plt.show()` / `savefig` |
| 适合 | 快速出图、要主题、写 notebook | 要逐条 trace 定制、做动画 | 论文排版、和 numpy/matplotlib 混排、出 PDF |

选型建议（一句话版）：

1. **只想要图** → 本版（`cprdspy.circle(...)` 直接 `.show()`）。
2. **要改某一条线的 hover/名字/颜色、或要拼装** → `_plt` 版拿 trace 列表自己组装。
3. **要进 matplotlib 画布**（子图、PDF、和统计图混排）→ `_mpl` 版。
4. 三套可以并存：本版的 `Figure` 也能 `add_traces(..._plt(...))`，混着用没问题。

## 顶层名字对照表

同一形状在三套后端里的顶层名字（`_plt`/`_mpl` 两组都已实测存在于 `cprdspy.__all__`；`Stars` 与 `Spheres` 两行见各自的备注）：

| 形状 | 本版（无后缀，`Figure`） | `_plt`（trace 列表） | `_mpl`（画到 `ax`） |
|---|---|---|---|
| 圆 | `circle`、`circle_from_point`、`concentric_circles`、`concentric_circles_geometric` | `circle_plt`、`circle_fill_plt`、`draw_circle_plt`、`circle_p_plt`、`concentric_circles_plt` | `circle_mpl`、`circle_fill_mpl`、`draw_circle_mpl`、`circle_p_mpl`、`concentric_circles_mpl` |
| 弧 | `arc`、`arc_inverse`、`arc_degree`、`arc_degree_inverse` | `arc_plt`、`arc_inverse_plt`、`arc_point_plt`、`arc_dot_plt` | `arc_mpl`、`arc_inverse_mpl`、`arc_point_mpl`、`arc_dot_mpl` |
| 点 | `n_points`、`draw_points`、`n_points_array`…、`colorful_dots` | `n_dots_plt`、`draw_dots_plt`、`n_dots_array_plt` | `n_dots_mpl`、`draw_dots_mpl`、`n_dots_array_mpl` |
| 线 | `connect_points`、`multi_polygon`、`metatron_cube`、`swastika`、`multi_swastika`；`line_n_points`、`line_draw_points` | `connect_plt`、`multi_polygon_plt`、`metatron_cube_plt`、`swastika_plt`、`draw_lines_plt` | `connect_mpl`、`multi_polygon_mpl`、`metatron_cube_mpl`、`swastika_mpl` |
| 螺旋 | `logSpiral`、`logSpiral_in/out`、`n_spiral`、`n_spiral_rotate`、`chrysanthemum_petal/by_petal`、`rodincoil`、`rodincoil_colorful` | `logSpiral_plt`、`nSpiral_plt`、`nSpirals_plt`、`calla_plt` | `logSpiral_mpl`、`nSpiral_mpl`、`nSpirals_mpl`、`calla_mpl` |
| 花 | `n_flower_petal/arc`、`one_flower_*`、`flowers_flower_by_*`、`flower_by_petal_fill`、`n_lily_petal_fill` | `flower_plt`、`flowers_plt`、`flower_petal_plt`、`oval_flower_plt` | `flower_mpl`、`flowers_mpl`、`flower_petal_mpl`、`oval_flower_mpl` |
| 波 | `wave_circle_arithmetic`、`wave_circle_geometric`、`wave_circle_ari*`、`wave_circle_pro*` | `wave_plt`、`wave_ari_plt`、`wave_geo_plt`、`wave_wave_plt` | `wave_mpl`、`wave_ari_mpl`、`wave_geo_mpl`、`wave_wave_mpl` |
| 星 | **无**（`Stars/` 是空目录） | `star_plt`、`stars_plt` | `star_mpl`、`stars_mpl` |
| 球 | `cprdspy.CPR_plotly.ellipsoid`、`ellipsoids` | — | — |

名字来历：`CPR_plotly1` 里的函数原名带 `_plotly` 后缀（`flowers_plotly`），顶层导出时去掉 `_plotly` 换成 `_plt`；`CPR_matplotlib` 直接加 `_mpl`；本版**原样导出、不加后缀**——这也意味着它占用了最"漂亮"的名字（`circle`、`n_points`、`arc`），另外两套必须带后缀。

## 30 秒跑通

```python
import plotly.graph_objects as go
import cprdspy as C

fig = C.circle((0, 0), 1, color="#1f77b4")                                   # Figure，1 条 trace
fig.add_traces(C.flowers_flower_by_arc((0, 0), 1, 0.62, 6, 6, color="#ff7f0e").data)
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    title="circle + flowers",
)
fig.write_html("cpr_plotly.html")
print(len(fig.data))    # 1 + 12
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `import cprdspy; cprdspy.circle(...)` | 最常用，顶层别名 |
| `from cprdspy import circle, arc_degree, flowers_flower_by_arc` | 同上 |
| `from cprdspy.CPR_plotly.Circles.circle_config import circle` | 子包路径；与顶层是同一个对象 |
| `from cprdspy.CPR_plotly.Circles import circle` | ⚠️ 拿到的是**模块** `circle.py` |
| `from cprdspy.CPR_plotly import circle` | ⚠️ **ImportError**：家族 `__init__.py` 只导出 `ellipsoid`/`ellipsoids` |

```python
import cprdspy
from cprdspy.CPR_plotly.Circles.circle_config import circle as sub_circle

print(sub_circle is cprdspy.circle)          # True —— 顶层就是它
print(type(cprdspy.circle_config).__name__)  # CircleConfig —— 顶层名是「配置对象」
from cprdspy.CPR_plotly.Circles import circle as circle_module
print(type(circle_module).__name__, callable(circle_module))   # module False
```

## config 机制：这一版的核心

### 每个模块一个单例

| 模块 | 配置类 | 顶层实例名 | 主要属性 |
|---|---|---|---|
| `Arcs` | `ArcConfig` | `cprdspy.arc_config` | `num_points`、`default_color`、`line_width`、`opacity`、`show_hover`、`animation_duration`、`theme`、`themes` |
| `Circles` | `CircleConfig` | `cprdspy.circle_config` | `num_points`、`default_color`、`line_width`、`opacity`、`show_center` |
| `Dots` | `DotConfig` | `cprdspy.dot_config` | `default_size`、`default_color`、`opacity`、`marker_symbol`、`marker_line_width`、`marker_line_color` |
| `Lines` | `LineConfig` | `cprdspy.line_config` | `num_points`、`default_color`、`line_width`、`opacity`、`marker_size`、`marker_symbol`、`marker_line_*` |
| `Spirals` | `SpiralConfig` | `cprdspy.spiral_config` | `num_points`、`default_color`、`line_width`、`opacity`、`show_center` |
| `Flowers` | `FlowerConfig` | `cprdspy.flower_config` | `num_points`、`default_color`、`default_fill_color`、`line_width`、`opacity`、`fill_opacity` |
| `Waves` | `WaveConfig` | `cprdspy.wave_config` | `default_color`、`center_color`、`num_points`、`line_width`、`opacity`、`show_center` |

`config.layout` 是只读 `property`，返回一个 `dict`（`showlegend`、`margin`、`yaxis.scaleanchor="x"`，`ArcConfig` 还带 `template` 与主题色），函数内部 `fig.update_layout(**config.layout)` 套用。

### 怎么改，改完影响谁

直接给属性赋值即可，**改完只影响之后新建的图**：值在函数调用时被复制进 trace 的 `line` / `marker` / `layout`，已有的 `Figure` 不会回查 `config`。

```python
import cprdspy as C

before = C.circle((0, 0), 1)
C.circle_config.default_color = "#ff0000"      # 改配置
after = C.circle((0, 0), 1)                    # 下一次调用才生效
print(before.data[0].line.color, after.data[0].line.color)   # #1f77b4 #ff0000
C.circle_config.default_color = "#1f77b4"      # 复原
print(before.data[0].line.color)               # #1f77b4 —— 已画好的图不受影响
```

### 采样点数的缓存坑

几个模块用 `lru_cache` 缓存坐标计算，行为并不一致：

- `Arcs`：`config.num_points` 作为**显式实参**传进缓存函数，改完下一次调用就生效；
- `Circles`：`circle()` 调用缓存函数时**不传** `num_points`，缓存键只有 `(center, radius)`，同一圆心+半径第二次调用会拿到旧点数，必须 `cache_clear()`；
- `Spirals`：同上——缓存键里的 `num_points` 只是函数实参（默认 `None`），改 `config.num_points` 后仍命中旧缓存，要么显式传 `num_points=`，要么 `_calculate_log_spiral_points.cache_clear()`；
- `Waves`：`num_points=` 参数根本不生效，真正生效的是 `cprdspy.circle_config.num_points`（同样要清 `Circles` 的缓存）。

```python
from cprdspy import circle, circle_config
from cprdspy.CPR_plotly.Circles.circle_config import _calculate_circle_points

a = circle((9, 9), 1)
circle_config.num_points = 100
b = circle((9, 9), 1)                     # 命中缓存
print(len(a.data[0].x), len(b.data[0].x))   # 10000 10000
_calculate_circle_points.cache_clear()       # 手动清缓存
print(len(circle((9, 9), 1).data[0].x))      # 100
circle_config.num_points = 10000
_calculate_circle_points.cache_clear()
```

### 主题只有 `Arcs` 有

只有 `ArcConfig` 带主题系统（`plotly_dark` / `deep_sea` / `cyberpunk` / `aurora` / `sunset` / `forest`），其他模块的 `layout` 是固定白底。花的描边走 `Arcs` 的 `arc_degree`，但最终布局用 `FlowerConfig.layout` 覆盖，所以花也是白底。

```python
from cprdspy import arc_config, arc_degree

arc_config.set_theme("aurora")
fig = arc_degree((0, 0), 1, 0, 1.2)
print(fig.layout.paper_bgcolor, fig.layout.plot_bgcolor)   # #232D3F #232D3F
try:
    arc_config.set_theme("nope")
except ValueError as e:
    print("未知主题 ->", type(e).__name__)                  # ValueError
arc_config.set_theme("plotly_dark")
```

注意 `ArcConfig.layout["template"]` 永远是 `"plotly_dark"`，主题只改 `paper_bgcolor`/`plot_bgcolor`/`font`/`gridcolor` 这些显式键。

### 全局 `cprdspy.config` 是另一套东西

顶层还有一个 `cprdspy.config`（`cprdspy/config.py` 里的 `Config` 实例）配 `set_theme` / `get_available_themes` / `apply_config` / `reset_config`。
**形状函数完全不读它**——必须手动 `apply_config(fig)` 才会套上去：

```python
import cprdspy as C

fig = C.circle((0, 0), 1)
print(fig.layout.paper_bgcolor)     # None
C.set_theme("cyberpunk")
fig2 = C.circle((0, 0), 1)
print(fig2.layout.paper_bgcolor)    # None —— 形状函数不读全局 config
C.apply_config(fig2)                # 返回同一个 Figure，原地改样式
print(fig2.layout.paper_bgcolor)    # #000000
C.set_theme("classic")              # 复原
```

两套主题命名还不一样：全局是 `classic/dark/deep_sea/...`，`ArcConfig` 是 `plotly_dark/deep_sea/...`。

## 文件分工：`*_config.py` 与 `*.py`

每个形状目录都是"一新一旧"两份实现：

| 文件 | 角色 | 是否被包导入 | 特征 |
|---|---|---|---|
| `<形状>_config.py` | **配置 + 绘制（现行）** | ✅ `cprdspy/__init__.py` 从这里取名字 | `XxxConfig` 类、`config` 单例、`create_*_trace` 辅助函数、返回 `go.Figure` |
| `<形状>.py` | 旧版绘制（历史） | ❌ 没被任何 `__init__` 引用 | 无 config、颜色默认值写死、采样数固定，部分默认色 `"b"/"g"` 在 plotly 6 已非法 |
| `<形状>/__init__.py` | 空文件 | — | 目录里没有聚合导入，只能走 `..._config` 或 `....<形状>`；`Spheres/__init__.py` 是唯一例外，它导出了 `ellipsoid`/`ellipsoids` |
| `CPRSP.py` | 单文件老版本（≈2000 行） | ❌ | 把所有旧版形状函数抄进一个文件，未接入 API |
| `canvas.py` | 空壳 | ❌ | 只有一个 `def draw()`，函数体里创建了 `Figure` 却没 `return`，调用得到 `None` |

一句话：**配置与绘制都在 `*_config.py` 里；`*.py` 是同一批几何函数的历史版本，碰巧保留了少数有用的"返回坐标数组"函数**（如 `Arcs.arc.arc_dot`、`Arcs.arc.arc_degree_p`）。

## 子目录清单

| 子目录 | 公开函数 | 公开类 | 文档 |
|---|---|---|---|
| `Arcs/` | 4（`arc`、`arc_inverse`、`arc_degree`、`arc_degree_inverse`） | `ArcConfig`、`ArcError` | [Arcs/README.md](Arcs/README.md) |
| `Circles/` | 4（`circle`、`circle_from_point`、`concentric_circles`、`concentric_circles_geometric`） | `CircleConfig`、`CircleError` | [Circles/README.md](Circles/README.md) |
| `Dots/` | 12（`n_points`、`draw_points`、`n_points_array*`、`draw_n_points_array*`、`colorful_dots`） | `DotConfig`、`DotError` | [Dots/README.md](Dots/README.md) |
| `Flowers/` | 12（`n_flower_petal`、`n_flower_arc`、`flowers_flower_by_*`、`flower_by_petal_fill` …） | `FlowerConfig`、`FlowerError` | [Flowers/README.md](Flowers/README.md) |
| `Lines/` | 7（`connect_points`、`multi_polygon`、`metatron_cube`、`swastika`、`multi_swastika`、`line_n_points`、`line_draw_points`） | `LineConfig`、`LineError` | [Lines/README.md](Lines/README.md) |
| `Spirals/` | 11（`logSpiral*`、`n_spiral*`、`chrysanthemum_*`、`rodincoil*`） | `SpiralConfig`、`SpiralError` | [Spirals/README.md](Spirals/README.md) |
| `Stars/` | **0（空目录）** | — | [Stars/README.md](Stars/README.md) |
| `Waves/` | 8（`wave_circle_arithmetic/geometric` + 6 个方向别名） | `WaveConfig`、`WaveError` | [Waves/README.md](Waves/README.md) |
| `Spheres/` | 2（`ellipsoid`、`ellipsoids`，3D 椭球） | — | [Spheres/README.md](Spheres/README.md) |

合计 **58** 个形状函数 + 7 个 `*Config` 类。`Spheres` 是唯一在家族 `__init__.py` 里被导出的子包，也是最特殊的一个（3D、不参与 `config` 体系）。

## plotly 收尾语法

本版函数返回 `go.Figure`，所以最省事的写法是"拿到就用"；要合并多个形状，把各自的 `.data` 重新装进 `go.Figure(data=...)`：

```python
import plotly.graph_objects as go
import cprdspy as C

ring = C.concentric_circles_geometric((0, 0), 3, 1.4, 1, color="#1f77b4")
petals = C.flowers_flower_by_arc((0, 0), 1, 0.62, 6, 6, color="#ff7f0e")

fig = go.Figure(data=list(ring.data) + list(petals.data))   # trace 列表重新装进 Figure
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=False,
    title="同心圆 + 六瓣花",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)   # 保底：各函数已自带，拼接后仍建议显式写
fig.write_html("combo.html")                      # 离线分享，单文件 HTML
print(len(fig.data))    # 7 + 12
```

```python
# doc-skip
import plotly.graph_objects as go
import cprdspy as C

go.Figure(data=list(C.circle((0, 0), 1).data)).show()   # 浏览器交互显示
fig = C.circle((0, 0), 1)
fig.write_image("circle.png", scale=2)                  # 需要额外 pip install kaleido
# 未装 kaleido 时报：Image export using the "kaleido" engine requires the Kaleido package
```

导出三种方式的取舍：

| 方法 | 产物 | 依赖 | 备注 |
|---|---|---|---|
| `fig.write_html("x.html")` | 单文件 HTML | 无 | 默认内联 plotly.js（几 MB）；`include_plotlyjs="cdn"` 可瘦身 |
| `fig.show()` | 浏览器窗口 | 无 | notebook 里内联显示；脚本里会开浏览器 |
| `fig.write_image("x.png", scale=2)` | PNG / SVG / PDF | **`kaleido`** | 当前环境未安装，需 `pip install kaleido` |

## 常见坑

1. **顶层名没有后缀，但同名模块也在**：`from cprdspy.CPR_plotly.Circles import circle` 得到的是**模块**，不是函数。想要函数要么用 `cprdspy.circle`，要么 `from ...circle_config import circle`。
2. **`cprdspy.circle_config` 是配置对象**，`cprdspy.CPR_plotly.Circles.circle_config` 才是模块；前者直接 `.default_color = ...`，后者要 `.config.default_color = ...`。
3. `cprdspy.CPR_plotly` 只导出 `ellipsoid`/`ellipsoids`，`from cprdspy.CPR_plotly import circle` 会 `ImportError`。
4. **改 `config` 不影响已画好的图**；想批量改样式就在画之前改，或者画完 `fig.update_traces(...)`。
5. **采样点缓存**：只有 `Arcs` 改 `config.num_points` 会立刻生效；`Circles` 与 `Spirals` 需要 `cache_clear()`，`Waves` 的 `num_points=` 参数是空操作，`Lines`/`Flowers` 的 `num_points` 是死属性。
6. **失败方式不统一**：`Arcs` 的弧函数出错时**返回 `None`**（并往 stdout 打一行），`Circles`/`Dots`/`Lines`/`Flowers`/`Spirals` 抛各自的 `XxxError`。写链式代码前先看对应 README。
7. **单字母颜色 `"b"/"g"/"r"` 在 plotly 6 里非法**，无论新旧实现都要写完整色名或十六进制。
8. `Flowers` 里 `r == R·sin(π/n)` 会触发一个已知缺陷（`num_points` 传错），把 `r` 挪开一点即可；详见 [Flowers/README.md](Flowers/README.md)。
9. `Stars/` 目录是**空占位**（三个 `.py` 都是 0 字节），星形请用 `cprdspy.star_plt` / `star_mpl`。
10. 全局 `cprdspy.set_theme()` 与模块级 `*_config.set_theme()` 是两套互不相通的系统；`reset_config()` 之后顶层 `cprdspy.config` 会指向旧对象（`cprdspy.set_theme` 却作用于新对象），演示时别依赖它。
11. 默认 `num_points` 是 10000（全局 `Config` 是 1000），一条弧就有 5 MB 级 HTML；分享前统一降到 500–2000。

## 相关文档

- 圆：[Circles/README.md](Circles/README.md) · 弧：[Arcs/README.md](Arcs/README.md) · 点：[Dots/README.md](Dots/README.md) · 线：[Lines/README.md](Lines/README.md)
- 螺旋：[Spirals/README.md](Spirals/README.md) · 花：[Flowers/README.md](Flowers/README.md) · 波：[Waves/README.md](Waves/README.md) · 星（空目录）：[Stars/README.md](Stars/README.md)
- 3D 椭球：[Spheres/README.md](Spheres/README.md)
- 仓库根说明：`README.md`
