# cprdspy 成图配方

每个配方都是**已在仓库实测跑通**的完整脚本（cprdspy 0.3.8 / matplotlib 3.11 / Python 3.13）。运行：

```bash
cd /c/CPR/cprdspy && .venv/Scripts/python.exe recipe.py
```

中文标题先设字体，否则会显示方框：

```python
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
```

## 公共头部（下文配方省略）

```python
import warnings; warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg")      # 必须：无头后端
import matplotlib.pyplot as plt
import numpy as np
from cprdspy.CPR_matplotlib import *

def new_canvas(size=9, bg=None):
    fig, ax = plt.subplots(figsize=(size, size))
    plt.sca(ax)                               # 关键：只用 plt.gca() 的函数也画到这里
    if bg:
        fig.patch.set_facecolor(bg); ax.set_facecolor(bg)
    return fig, ax

def save(fig, ax, name, bg=None, half=2.2, dpi=160):
    # ★ 构图参数必须在所有绘图调用之后设置：
    #   绘图函数内部会调 axis("equal")/set_aspect()，先设会被覆盖
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_xlim(-half, half); ax.set_ylim(-half, half)
    fig.savefig(name, dpi=dpi, bbox_inches="tight", facecolor=bg)
    plt.close(fig)
```

`half` 是画布半边长，一般取图形半径的 1.15~1.3 倍留白。

---

## 1. 深底青金曼陀罗（推荐首选）

三层结构：金色弧花打底 → 青色花瓣主图形 → 白色点阵收边。

```python
BG = "#0d1117"
fig, ax = new_canvas(9, BG)

for i in range(12):
    arc_rotate(center=(0, 0), angle1=25, angle2=155, rotation=i * 30,
               color="#f0a500", linewidth=1.6, alpha=0.9)

flowers(R=1, r=0.55, n=8, color="#2ec4b6", linewidth=2.2)

draw_dots(n_dots(n=24, R=1.9), color="#e8e8e8", size=14, show=False)

save(fig, ax, "mandala.png", BG, half=2.3)
```

**调参方向**：`n=8` 配 `range(12)` 错位产生层次，改成 `range(8)` 则规整对称；
`r=0.55` 让花瓣内凹显尖，改 `r=1` 得到圆润瓣。

## 2. 浅底经典八瓣花

```python
fig, ax = new_canvas(9, "#ffffff")

flower(R=1, r=1, n=8, N=16, color="#e74c3c", linewidth=2.5)
flower(R=0.5, r=0.5, n=4, N=8, rotation=45, color="#f39c12", linewidth=2)

save(fig, ax, "flower8.png", "#ffffff", half=1.35)
```

`flower` 是**单片花瓣组合**（`N` 控制弧段数），`flowers` 才是多层叠加。
不要给 `flowers` 传 `rotation=`（它叫 `theta`，且默认弧度制，见 SKILL 陷阱 4）。

## 3. 旋转弧花（纯弧线，几何感强）

```python
BG = "#0A192F"
fig, ax = new_canvas(9, BG)

for i in range(16):
    arc_rotate(center=(0, 0), angle1=40, angle2=140, rotation=i * 22.5,
               color="#64FFDA", linewidth=1.4, alpha=0.85)
for i in range(8):
    arc_rotate(center=(0.9, 0), angle1=60, angle2=120, rotation=i * 45,
               color="#E6855E", linewidth=2.0)

save(fig, ax, "arc_flower.png", BG, half=2.0)
```

第二组的 `center` 偏离原点 → 弧的一端锚在半径 0.9 的圆上，形成外圈花冠。

## 4. 螺线菊（logSpiral 旋转叠加）

```python
BG = "#232D3F"
fig, ax = new_canvas(9, BG)

for i in range(12):
    logSpiral(n=6, a=1, b=1, cyc=0.55, theta=i * 30,
              color="#88C0D0", linewidth=1.5, alpha=0.9)

save(fig, ax, "spiral_daisy.png", BG, half=2.4)
```

`cyc` 从 0.3 加到 0.8，花心越来越密；`n` 控制螺线臂数。
注意 `logSpiral` **不接受 `ax=`**，靠 `plt.sca(ax)` 定向。

## 5. 马蹄莲

```python
BG = "#2D142C"
fig, ax = new_canvas(9, BG)

calla(n=6, a=1, cyc=1.25, N=12,
      colors=["#EE4540", "#C72C41", "#FFA07A"] * 4, linewidth=1.8)

save(fig, ax, "calla.png", BG, half=1.8)
```

`colors` 长度必须等于 `N`（这里 `3 × 4 = 12`）。

## 6. 波形涟漪

```python
BG = "#0d1117"
fig, ax = new_canvas(9, BG)

wave_ari(A=0.2,  F=4, P=14, color="#2ec4b6", linewidth=1.2, alpha=0.9)
wave_ari(A=0.12, F=6, P=10, color="#f0a500", linewidth=1.0,
         alpha=0.8, rotation=15)

save(fig, ax, "waves.png", BG, half=1.8)
```

两层波形旋转错开、密度不同 → 摩尔纹效果。`A` 别超过 0.3，否则线条互相穿插糊成一团。

## 7. 同心圆 + 渐变点阵

```python
BG = "#0d1117"
fig, ax = new_canvas(9, BG)

concentric_circles(n=6, radius=0.35, param=0.3, mode="arithmetic",
                   color="#1f6f8b", linewidth=1.1, alpha=0.9)
draw_dots(n_dots(n=120, R=2.0), color_by="angle", cmap="hsv",
          size=26, show=False, alpha=0.95)

save(fig, ax, "ripple_dots.png", BG, half=2.4)
```

`color_by="angle"` 按极角上色，配 `cmap="hsv"` 得彩虹环；
换 `color_by="radius"` + `cmap="plasma"` 则是径向渐变。

## 8. 梅塔特隆线框

```python
BG = "#000000"
fig, ax = new_canvas(9, BG)

draw_metatron_cube(n=6, m=2, color="#00FF00", linewidth=0.9,
                   alpha=0.7, show=False)
draw_krystal_cube(n=6, m=2, color="#FF00FF", linewidth=1.2,
                  alpha=0.6, show=False)

save(fig, ax, "metatron.png", BG, half=2.4)
```

线宽要细（`0.8~1.2`）、`alpha` 降低，否则全连接会糊成一片。
`m` 每加一层，最外层半径 +1，`half` 要跟着放大（`m=3` 时需 `half≥3.2`），
否则外层顶点会被画布裁掉。

## 9. 多层星形

```python
BG = "#0A192F"
fig, ax = new_canvas(9, BG)

stars(R=1, r=1, n=6, ratio=1.35, M=4, N=12,
      color="#48BEFF", linewidth=1.6, alpha=0.9)

save(fig, ax, "stars.png", BG, half=2.2)
```

`ratio` 每层放大倍数（1.2~1.4），`M` 层数；`ratio` 太大会层间脱节。

## 10. 椭圆花瓣花

```python
BG = "#2F4538"
fig, ax = new_canvas(9, BG)

oval_flower(a=1.5, b=0.5, d=0.35, n=8, color="#8CB369")
oval_flower_fill(a=0.9, b=0.32, d=0.22, n=8, fill_color="#F4E285",
                 fill_alpha=0.25, edge_color="#F4E285",
                 linewidth=1.6, rotation=22.5)

save(fig, ax, "oval_flower.png", BG, half=2.2)
```

`b/a` 越小花瓣越细长；`d` 是花瓣离心的偏移量，控制花瓣根部是否收拢。
⚠️ `oval_flower` **没有 `linewidth` 参数也没有 `**kwargs`**，要线宽得用 `oval_flower_fill`。

## 11. plotly 交互曼陀罗 → HTML

```python
import warnings; warnings.filterwarnings("ignore")
import plotly.graph_objects as go
from cprdspy import (set_theme, apply_config, logSpiral,
                     n_flower_petal, n_spiral)

set_theme("deep_sea")

parts = [
    logSpiral(n=6, cyc=0.9, color="#64FFDA", width=2),
    n_flower_petal((0, 0), 1.4, 0.8, 8, color="#E6855E", width=2),
    n_spiral(n=8, N=6, cyc=1.4, color="#7494EA", width=1.5),
]

combined = go.Figure()
for fig in parts:
    for trace in fig.data:          # 每个函数返回独立 Figure，要手动合并 trace
        combined.add_trace(trace)

apply_config(combined)              # 必须显式调用才有主题
combined.update_layout(width=800, height=800, showlegend=False)
combined.update_xaxes(visible=False)
combined.update_yaxes(visible=False)
combined.write_html("mandala.html")
```

kaleido 未安装 → 想导出 PNG 请改用 matplotlib 配方。命令行直接看用 `combined.show()`。

## 12. 任意图形发光花（rotation，当前最推荐）

把一条任意曲线变成花瓣，再用「光晕 + 逐层配色」叠成花。核心是
`shape_flowers(plot=False)` 拿到 `(M, N, K, 2)` 张量，自己画。

```python
BG = "#080c14"
fig, ax = new_canvas(9, BG)

def glow(ax, paths, color, lw=1.0, alpha=0.9, z=3):
    from matplotlib.collections import LineCollection
    for mult, a in ((7.0, 0.05), (3.6, 0.09), (1.9, 0.16)):
        ax.add_collection(LineCollection(paths, colors=color, linewidths=lw*mult,
                                         alpha=alpha*a, zorder=z-1,
                                         capstyle="round", joinstyle="round"))
    ax.add_collection(LineCollection(paths, colors=color, linewidths=lw,
                                     alpha=alpha, zorder=z,
                                     capstyle="round", joinstyle="round"))

t = np.linspace(0, np.pi, 1200)
leaf = np.stack([t, 0.95*np.sin(t)*(1 - 0.35*np.cos(t))], axis=-1)
petal = shape_petal(leaf, symmetrize=True)

arr = shape_flowers(petal, N=9, M=4, fill=False, plot=False)
palette = ["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"]
for j in range(arr.shape[0] - 1, -1, -1):          # 大层先画
    paths = np.concatenate([arr[j], arr[j][:, :1]], axis=1)
    glow(ax, paths, palette[j % len(palette)], lw=0.95,
         z=3 + (arr.shape[0] - 1 - j))

ax.scatter([0], [0], s=6, c="#ffffff", linewidths=0, zorder=10)
save(fig, ax, "shape_flower.png", BG, half=float(np.abs(arr).max())*1.1)
```

**调参方向**：`N=9/M=4` → `N=12/M=3` 更疏朗；`fill=True, alpha=0.2` 换成填充版；
`offset=0.5` 把中心挖空、`offset=1` 变中心汇聚（太瘦的花瓣会 `ValueError`）。

## 13. 开放曲线：风车还是花瓣

```python
BG = "#0d1117"
t = np.linspace(0, 4, 1500)
r = 0.18 + 0.22 * t
coil = np.stack([r*np.cos(t), r*np.sin(t)], axis=-1)

fig, axes = plt.subplots(1, 2, figsize=(10, 5), facecolor=BG)
for ax in axes:
    ax.set_facecolor(BG); ax.axis("off")

shape_flowers(shape_petal(coil, closed=False), N=6, M=2,
              color="#f4a261", ax=axes[0])
axes[0].set_title("closed=False → 风车", color="#eaf0f8")

shape_flowers(shape_petal(coil, symmetrize=True), N=6, M=2,
              color="#2a9d8f", ax=axes[1])
axes[1].set_title("symmetrize=True → 花瓣", color="#eaf0f8")

fig.savefig("open_curve.png", dpi=170, facecolor=BG, bbox_inches="tight")
plt.close(fig)
```

## 14. 海龟花瓣 → 花

```python
from cprdspy.CPR_matplotlib.rotation import shape_from_move

def leaf(m):
    m.circle(45, 90)
    m.forward(30)
    m.left(90)
    m.circle(60, 120)

BG = "#080c14"
fig, ax = new_canvas(9, BG)
petal = shape_from_move(leaf, symmetrize=True)      # 一笔 → Shape
shape_flowers(petal, N=8, M=3, fill=True, alpha=0.35,
              color=["#eafff9", "#2ec4b6", "#1d6fa5"])
save(fig, ax, "turtle_flower.png", BG, half=3.0)    # 外瓣半径约 2.7，留 10% 白
```

海龟用 `cprdspy.move.Move` 也可以：`shape_from_move(leaf, move_class=cprdspy.move.Move)`。

## 15. 3D 转子光球

```python
from cprdspy import make_rotor, rotor_plot_3d_mpl

comp = make_rotor([0.7, 0.65, 0.6], [4, 5, -7], plane=["xy", "yz", "zx"])
ax3 = rotor_plot_3d_mpl(comp, color_by="arc_length", cmap="viridis", figsize=(7, 7))
plt.gcf().savefig("rotor3d.png", dpi=170, bbox_inches="tight")
```

`rotor_plot_3d_mpl` / `rotor_plot_mpl` 内部会自己 `plt.show()`：Agg 下只是警告，
不影响结果；要保存就对 `plt.gcf()` 调 `savefig`。负频率（如 `-7`）是反向旋转，
正反交织曲线才不会黏在一起。

---

## 组合技巧速查

| 想要 | 做法 |
|---|---|
| 层次感 | 3 层：细线大尺度底图 + 实色主图形 + 小点/细线点缀 |
| 规整对称 | `rotation=i*360/k`，且 `k` 与图形 `n` 相等 |
| 错位美感 | `k` 与 `n` 成非整数比（如 n=8 配 k=12） |
| 眼前一亮 | 深底 + 单色主图形 + 一个互补强调色 |
| 疏密对比 | 内层密（小 `R`、多 `n`）、外层疏（大 `R`、少 `n`） |
| 渐变质感 | `draw_dots(color_by="angle"/"radius", cmap=...)` |
| 柔化 | 降低 `alpha` 到 0.6~0.9，让重叠处自然加深 |
| 任意图形变花 | `shape_petal(source)` → `shape_flowers(sh, N, M)` |
| 层间自动咬合 | `shape_flowers(..., ratio=None)`（默认） |
| 中心留洞 / 汇聚 | `offset=0.5` / `offset=1` |
| 风车 / 扇面 | `shape_petal(curve, closed=False)` |
| 光晕质感 | 每条路径画 3 层宽线（alpha 0.05/0.09/0.16）+ 1 层亮芯 |
| 逐层配色 | `color=[内层亮色, …, 外层深色]`（长度 `M`） |
| 海龟笔迹变花瓣 | `shape_from_move(draw, symmetrize=True)` |
