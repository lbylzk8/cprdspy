---
name: cprdspy
description: 用 cprdspy 画几何艺术图形时使用：花朵与曼陀罗、任意图形转花瓣、圆弧/螺线/波形/星形/点阵/连线、3D 转子光球、海龟绘图。当用户要求"画一朵花/曼陀罗/螺线/星形""把某个图形（心形、叶子、logo、手绘轨迹）变成花""生成好看的几何配图/海报/头像""用 cprdspy 出 PNG 或交互 HTML"时触发。覆盖 matplotlib 静态出图、plotly 交互图、rotation 任意图形管线、move 三后端海龟，以及本库特有的 API 陷阱与美化配方。
---

# cprdspy：把图形画好看

cprdspy 是一个几何艺术库：圆、弧、螺线、花朵是字母表，**旋转**是语法。
0.3.8 起多了一条更强的路——**任意图形都能变成花瓣**，再旋转、叠层成一朵花。
本 skill 记录的是**在本仓库实测跑通**的命令、参数和陷阱，照抄即可出图。

**核心心法**：好看不来自单个函数调参，而来自三层结构——大尺度的细线底图、
实色主图形、小点/细线点缀，再配深色底和单一强调色。

## 0. 环境与自检

用项目 venv（cprdspy 以可编辑模式安装，改仓库代码立即生效）：

```bash
cd /c/CPR/cprdspy
.venv/Scripts/python.exe your_script.py
```

已验证：cprdspy 0.3.8 / matplotlib 3.11.1 / numpy 2.5 / plotly 6.9 / 后端 TkAgg。

- 脚本第一行强制无头后端，否则无显示环境会失败：
  `import matplotlib; matplotlib.use("Agg")`
- **kaleido 未安装** → plotly 只能 `write_html()` / `show()`，不能 `write_image()` 出 PNG。
  要 PNG 就用 matplotlib 流水线。
- matplotlib 版**不读** `cprdspy.config` 主题；深底/配色自己设（plotly 才用 `set_theme`）。
- 中文标题先设字体，否则变方框：
  `plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]`
  （rotor 系列的默认中文标题就会触发这个问题）。
- **自检闭环**：生成 → 打开 PNG 亲眼看 → 至少调一轮参数（留白、线宽、密度）。
  不要只凭代码判断"应该好看"。

## 1. 命名规则：一分钟后缀表

| 你想要 | 导入 | 返回/行为 |
|---|---|---|
| plotly 交互（`go.Figure`） | `from cprdspy import circle` | 无后缀 = plotly，**不自动显示** |
| matplotlib 静态 | `from cprdspy import circle_mpl` | 画在当前 axes 上 |
| 子包原地导入（无后缀即 mpl） | `from cprdspy.CPR_matplotlib import circle, flowers` | 同一批 matplotlib 函数 |
| plotly1（trace 列表） | `from cprdspy import circle_plt` | `list[go.Scatter]`，要自己塞进 Figure |
| 中文接口 | `from cprdspy import 花, 圆, 弧` | matplotlib 实现 |
| 任意图形旋转 | `from cprdspy import shape_petal_mpl, shape_flowers_mpl` | 顶层统一 `_mpl`，**唯一例外** `Shape` |
| 计算内核 | `from cprdspy import make_rotor, rotor_plot_mpl` | rotor / motion / motion_rotor 原名导出 |
| 海龟 | `from cprdspy.move import Move`；旧版 `cprdspy.Move_mpl` | 三后端 / matplotlib 专用 |

两种签名别混：plotly `circle(center, radius)` 的 `center` 必填；
matplotlib `circle(radius=1, center=(0,0))`。混用会报缺参数。

## 2. 两套画花引擎，先选对

### A. Flowers 家族：开箱即用的参数化花

- `flowers(R, r, n, ratio, M, N)`：多层圆弧瓣。`r ≈ R` 圆润瓣，`r < R` 内凹尖瓣，
  `r > R` 饱满外凸瓣；`ratio` 层间缩放（1.2~1.4），`M` 层数。
- `flowers_any(r, d, ...)`：**任意宽度**花瓣，`d` 越大越胖、越小越尖；
  变体 `_fill` / `_reg`（逐层收窄）/ `_rot`（角度步长）。
- `oval_petal` / `oval_flower` / `oval_flowers_c`：椭圆透镜花瓣，`_c` 是中心汇聚模式
  （内瓣尖落在原点），`_a` 是放射模式。
- 所有 `*_fill` 版本才有填充参数；`flower_fill.py` 提供全家族同名填充版。

### B. rotation 家族：任意图形 → 花瓣 → 花（0.3.8 的重点）

```
source ──P1──► Shape ──P2──► (N,K,2) ──P3──► (M,N,K,2)
        shape_petal    shape_orbit      shape_flowers
```

只有最后一步碰 matplotlib。换花瓣 = 换 P1 的输入，P2/P3 一行不改。

```python
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cprdspy import shape_petal_mpl, shape_flowers_mpl

t = np.linspace(0, 2 * np.pi, 2000)
heart = np.stack([16 * np.sin(t) ** 3,
                  13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t)],
                 axis=-1) / 16

petal = shape_petal_mpl(heart, center="centroid")   # 任意闭合图形
shape_flowers_mpl(petal, N=11, M=4, fill=True, alpha=0.25,
                  color=["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"])
plt.show()
```

关键参数（`shape_flowers(shape, N, M, ...)`）：

| 参数 | 默认 | 怎么用 |
|---|---|---|
| `N` / `M` | 6 / 3 | 每层瓣数 / 层数。`M=1` 就是一圈 |
| `ratio` | `None` | **省略 = 自动咬合**（本层瓣尖落在上层边界）；想固定层距再手给 |
| `offset` | `0` | `0` 星形（跨花心）、正数放射（中心留洞）、`1` 中心汇聚 |
| `twist` | `π/N` | 层间错位角（**弧度**）；`0` 层间对齐 |
| `fill` / `alpha` | `False` / `1` | 填充版 alpha 取 0.15~0.4，线稿取 0.7~1 |
| `color` | `#0f0` | 单色 / 长度 `M`（逐层）/ 长度 `M*N`（逐片） |
| `geometry` | `"geo"` | 等比层距；`"lin"` 等差（层多时更稳） |

`shape_petal(source, ...)` 的四个易错点：

1. `center` 默认 `"anchor"`（原点即花心）。图形不在原点附近时，花瓣会整体偏离，
   改用 `"bbox"` / `"centroid"` / 显式 `(x, y)`。
2. `tip="auto"` 取离花心最远的点；胖花瓣可能挑到侧面鼓包 → 指定 `tip=(x, y)`。
3. 开放曲线（螺旋、摆线拱、贝塞尔）：`symmetrize=True` 镜像成对称花瓣；
   想保留开口做风车，用 `closed=False`。
4. `symmetrize=True` 与 `closed=False` 互斥，同时传直接 `ValueError`。

`offset` 推得太大、花瓣太瘦时，自动 ratio 的射线打不到轮廓，会明确抛
`ValueError: 射线打不到花瓣`——减 `offset`、加 `N`、或把花瓣画胖，不要硬吞异常。

底层还有 `shape_translate` / `shape_rotate` / `shape_reflect` / `shape_scale`
（`Shape` 进 `Shape` 出，点集进点集出），以及 `shape_orbit`（只要张量，不画图）。
`points.py` 底层默认**弧度**，`shape_*` 默认**角度**，都有 `use_degree` 开关。

### C. 海龟笔迹直接接进来（0.3.7 move + 桥接）

```python
from cprdspy.CPR_matplotlib.rotation import shape_from_move, shape_flowers

def leaf(m):                 # m 是海龟：circle / forward / left ...
    m.circle(45, 90)
    m.forward(30)
    m.left(90)
    m.circle(60, 120)

petal = shape_from_move(leaf, symmetrize=True)   # 一笔 → Shape
shape_flowers(petal, N=8, M=3, fill=True, alpha=0.35, color="#2a9d8f")
```

不要用 `begin_poly()/get_poly()`：抬笔跳转会被记成顶点，旋转后多出直线。
`shape_from_move` 在 `_goto` 处按落笔/抬笔分段，`stroke=None` 自动取最长一笔。

## 3. 出图骨架（照抄，暗底发光花）

```python
import warnings; warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from cprdspy import shape_petal_mpl, shape_flowers_mpl

BG, INK, MUTED = "#080c14", "#eaf0f8", "#7f8ea3"

def glow(ax, paths, color, lw=1.0, alpha=0.9, z=3):
    """三层光晕 + 亮芯；paths 形状 (..., K, 2)。"""
    for mult, a in ((7.0, 0.05), (3.6, 0.09), (1.9, 0.16)):
        ax.add_collection(LineCollection(paths, colors=color, linewidths=lw*mult,
                                         alpha=alpha*a, zorder=z-1,
                                         capstyle="round", joinstyle="round"))
    ax.add_collection(LineCollection(paths, colors=color, linewidths=lw,
                                     alpha=alpha, zorder=z,
                                     capstyle="round", joinstyle="round"))

fig = plt.figure(figsize=(8, 8), facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(BG); ax.axis("off")

t = np.linspace(0, np.pi, 1200)
leaf = np.stack([t, 0.95*np.sin(t)*(1 - 0.35*np.cos(t))], axis=-1)
petal = shape_petal_mpl(leaf, symmetrize=True)

arr = shape_flowers_mpl(petal, N=9, M=4, fill=False, plot=False)  # (M,N,K,2)
for j in range(arr.shape[0] - 1, -1, -1):          # 大层先画，小层叠上
    color = ["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"][j % 4]
    paths = np.concatenate([arr[j], arr[j][:, :1]], axis=1)
    glow(ax, paths, color, lw=0.95, z=3 + (arr.shape[0] - 1 - j))

ax.scatter([0], [0], s=26, c="#ffe8a3", alpha=0.25, linewidths=0, zorder=9)
ax.scatter([0], [0], s=6, c="#ffffff", linewidths=0, zorder=10)

ext = float(np.abs(arr).max()) * 1.1
ax.set_xlim(-ext, ext); ax.set_ylim(-ext, ext)
ax.set_aspect("equal")
fig.savefig("out.png", dpi=180, facecolor=BG, bbox_inches="tight", pad_inches=0.25)
plt.close(fig)
```

经典曼陀罗（Flowers 家族）只需换中间三行：

```python
for i in range(12):
    arc_rotate(center=(0, 0), angle1=25, angle2=155, rotation=i*30,
               color="#f0a500", linewidth=1.6, alpha=0.9)
flowers(R=1, r=0.55, n=8, color="#2ec4b6", linewidth=2.2)   # 注意 theta/弧度制
draw_dots(n_dots(n=24, R=1.9), color="#e8e8e8", size=14, show=False)
```

**构图参数放最后**：绘图函数内部会改 aspect / autoscale，先设的 `set_xlim` 会被覆盖。

### plotly → 交互 HTML

```python
import plotly.graph_objects as go
from cprdspy import set_theme, apply_config, logSpiral, n_flower_petal

set_theme("deep_sea")            # classic/dark/deep_sea/cyberpunk/aurora/sunset/forest
parts = [logSpiral(n=6, cyc=0.9, color="#64FFDA", width=2),
         n_flower_petal((0, 0), 1.4, 0.8, 8, color="#E6855E", width=2)]

combined = go.Figure()
for fig in parts:                # 每个函数返回独立 Figure，手动合并 trace
    for trace in fig.data:
        combined.add_trace(trace)
apply_config(combined)           # 必须显式调用，否则没有主题
combined.update_layout(width=800, height=800, showlegend=False)
combined.write_html("out.html")
```

## 4. 画好看的六条硬规则

1. **三层结构**：底图（大尺度弧/螺线，lw 1.2~1.8，alpha 0.6~0.9）→ 主图形
   （`flowers` / `shape_flowers`，lw 1.8~2.5）→ 点缀（`draw_dots` size 10~26 或细线）。
2. **深底更出效果**：`#080c14` / `#0d1117` / `#0A192F`；浅底则反向降线宽、用深色线。
3. **单色 + 一个强调色**：主色占 80%，互补色只给最内层或点缀层；逐层配色最多 4~5 档，
   从内到外由亮到深（如 `["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"]`）。
4. **疏密对比**：内层密（多 `n`、小 `offset`），外层疏（少瓣、大半径）；`N` 与
   `k`（旋转次数）相等 = 规整，成非整数比 = 错位美感。
5. **留白 15%~25%**：`ext = 最远点 × 1.1~1.25`，别让花瓣顶到画布边。
6. **光晕只加在主角上**：glow 层数 2~3 档即可；所有线都发光会糊成一团。

## 5. 陷阱清单（全部实测）

1. **相位参数不统一**：`flowers` / `flowers_any*` / `stars` 用 `theta` 且默认**弧度**
   （`use_degree=False`）；`flower_petal` / `flower` / `oval_*` 用 `rotation` 且默认**度**。
   给 `flowers` 传 `rotation=` 会报 `got multiple values for argument 'rotation'`。
2. **部分函数不接受 `ax=`**：`logSpiral` / `nSpiral` / `calla` / `oval_flower*` 只画在
   `plt.gca()`；`star` / `stars` 的 `ax` 形参内部没传下去。统一先 `plt.sca(ax)`。
3. **`draw_dots` / `draw_lines` / `draw_metatron_cube` 等默认 `show=True`**，会调
   `plt.show()`；脚本里显式 `show=False`。其它函数没有这个参数，别乱传。
4. **`oval_flower` / `oval_flower_a` 没有线宽、没有 `**kwargs`**；要样式用
   `oval_flower_fill` / `oval_flower_a_fill`。
5. **matplotlib 不读 `cprdspy.config`**；`set_theme` + `apply_config` 只对 plotly 生效。
6. **`shape_petal` 的 `center` 默认不平移**：图形不在原点附近会整朵跑偏；
   `tip="auto"` 对胖花瓣会挑错尖。
7. **角度制分层**：`shape_*` / `P2` / `P3` 默认度，`points.py` 底层默认弧度；
   `twist` 永远是弧度（默认 `π/N`）。
8. **`fig.savefig` 顺序**：所有绘图调用之后再 `set_xlim/set_ylim/set_aspect`，
   最后 `bbox_inches="tight", facecolor=BG`。

## 6. 快速选模块

| 想要的效果 | 用 |
|---|---|
| 任意图形（心形/叶子/logo/手绘）转花 | `shape_petal` → `shape_flowers` |
| 花瓣逐层咬合、自动算层距 | `shape_flowers(ratio=None)` |
| 星形 / 放射 / 中心汇聚的花 | `shape_flowers(offset=0 / >0 / 1)` |
| 风车、扇面、卷须 | `shape_petal(curve, closed=False)` |
| 海龟轨迹 → 花瓣 | `shape_from_move`（`cprdspy.move` 可选三后端） |
| 宽窄可控的花瓣 | `flowers_any` 及 `_fill` / `_reg` / `_rot` |
| 椭圆花瓣、中心汇聚 | `oval_flowers_c` / `oval_flowers_c_reg` / `_fill` |
| 经典圆弧瓣、曼陀罗 | `flowers` / `flower` / `flower_fill` / `arc_rotate` |
| 螺旋、菊瓣、线圈 | `logSpiral` / `nSpirals` / `calla` |
| 同心圆、波纹 | `concentric_circles` / `wave_ari` / `wave_geo` |
| 星形 | `star` / `stars` |
| 点阵、渐变点 | `n_dots` + `draw_dots(color_by="angle"/"radius", cmap=...)` |
| 线框（梅塔特隆等） | `connect` / `connect_all` / `metatron_cube` / `krystal_cube` |
| 3D 光球、频谱曲线 | `make_rotor` + `rotor_plot_3d_mpl` / `rotor_plot_mpl` |
| 玫瑰线、李萨如、反推转子 | `cprdspy.motion.rose` / `decompose` |
| 海龟演示、导出独立 HTML | `cprdspy.move.Move(backend="matplotlib"/"qt"/"web")` |

## 7. 交付前检查

1. `.venv/Scripts/python.exe script.py` 跑通，PNG/HTML 落盘；
2. 打开图片看：主体是否居中、有没有被裁、线条是否过密/过淡；
3. 至少调一轮：留白、`N`/`M`、`alpha`、线宽、强调色；
4. 需要验证库本身时跑 `python -m pytest -q`（289 项）；
5. 交付时给出文件路径和一句话配方说明，不贴大段代码。

## 8. 进一步查阅

- 完整函数签名与参数：[references/api.md](references/api.md)
- 可直接复制的成图配方（含 rotation / 海龟 / 3D）：[references/recipes.md](references/recipes.md)
- 仓库长文：`docs/rotation-arbitrary-shape.md`（旋转几何）、
  `docs/flower-petal-mathematics.md`（花瓣闭式）、`docs/move_backends.md`（海龟后端）
