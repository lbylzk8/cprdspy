<div align="center">

![cprdspy · 圈 · 点 · 圆](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/hero.png)

# cprdspy · 圈 · 点 · 圆

**用旋转，生成几何；用公式，点亮艺术。**

[![PyPI](https://img.shields.io/pypi/v/cprdspy?color=ffd166)](https://pypi.org/project/cprdspy/)
[![Python](https://img.shields.io/badge/python-3.13%2B-4b8bbe)](https://pypi.org/project/cprdspy/)
[![License](https://img.shields.io/badge/license-MIT-2ecc71)](https://github.com/lbylzk8/cprdspy/blob/master/LICENSE)

</div>

---

一朵花为什么好看？因为它把「旋转」重复了十二次，每次都晚一点点。

一条光球般的 3D 曲线为什么难画？因为它是三枚频率互不相同的转子，在同一时刻叠加出的轨迹。

**cprdspy** 就是从这里出发的：把圆、弧、螺线、花朵当作几何的字母表，再把「旋转」本身提炼成可计算、可分解、可复现的内核。你既可以一行代码画一朵对称花，也可以把一串采样点丢进来，让库反推出它背后藏着的旋转原子。

**0.3.8** 把「旋转」推到了它的终点：**任意图形**都能变成花瓣——一行点集、一段贝塞尔、一条心形线、一笔海龟轨迹，经过 `shape_petal` → `shape_orbit` → `shape_flowers` 三步，就开成一朵多层花。层与层之间不再需要为每种花瓣重推公式，「咬合」比值由一条射线量出来。这一版还把海龟笔迹直接接进了旋转管线。

往前一版 **0.3.7** 让海龟跑上三种画布（matplotlib / Qt / 浏览器），并补齐了椭圆花的中心汇聚模式 `_c` 与填充全家桶。

## 安装

```bash
pip install cprdspy
```

需要 Python 3.13+。想解锁 Clifford 高维内核，再装一个可选依赖：

```bash
pip install "cprdspy[nd]"
```

从源码安装：

```bash
git clone https://github.com/lbylzk8/cprdspy.git
cd cprdspy
pip install -e .
```

## 三十秒，先看到东西

```python
import matplotlib.pyplot as plt
import numpy as np
from cprdspy import shape_petal_mpl, shape_flowers_mpl

# 0.3.8 玩法：把一条任意曲线转成一朵多层花
t = np.linspace(0, np.pi, 800)
leaf = np.stack([t, 0.95 * np.sin(t) * (1 - 0.35 * np.cos(t))], axis=-1)

petal = shape_petal_mpl(leaf, symmetrize=True)        # 任意图形 → 单位花瓣
shape_flowers_mpl(petal, N=9, M=3, fill=True,
                  alpha=0.45, color="#2a9d8f")         # → 9 瓣 × 3 层
plt.show()
```

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_mpl

# 经典玩法：一朵 16 层旋转对称花
flowers_mpl(R=1, r=1, n=6, ratio=1.2, M=4, N=16)
plt.show()
```

```python
from cprdspy import make_rotor, rotor_plot_mpl

# 0.3.5 玩法：三个转子叠加成一条曲线
comp = make_rotor([1, 0.5, 0.3], [5, -7, 11])
rotor_plot_mpl(comp, color_by="arc_length", cmap="plasma", linewidth=2)
```

## 0.3.8 新特性：任意图形，转成一朵花

![旋转管线](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotation-pipeline.png)

以前画花是「一族一个函数」：`flowers` 的花瓣是固定圆弧，`oval_petal` 的花瓣是两个椭圆的交，形状写死在公式里。想换一种花瓣，就得重推一遍几何、重解一遍层间比值、再重写一遍画法。

`rotation` 换了组织方式：**把图形降维成点集，剩下全是纯变换**。

```
source ──P1──►  Shape  ──P2──►  (N, K, 2)  ──P3──►  (M, N, K, 2)  ──render──►  Artist
        shape_petal      shape_orbit          shape_flowers
```

只有最后一步碰 matplotlib。于是「换花瓣」退化成「换 P1 的输入」，P2/P3 一行不改。

```python
import matplotlib.pyplot as plt
import numpy as np
from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_petal

# 心形线：闭合、非凸、根本不是花瓣——这就是"任意图形"的意思
t = np.linspace(0, 2 * np.pi, 2000)
heart = np.stack([
    16 * np.sin(t) ** 3,
    13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t),
], axis=-1) / 16

petal = shape_petal(heart, center="centroid")      # P1：定心 · 定轴 · 单位化
shape_flowers(petal, N=11, M=4, fill=True, alpha=0.25,
              color=["#fff3b0", "#ffb703", "#4cc9f0", "#4361ee"])
plt.show()
```

### P1：任意图形 → 花瓣

![任意图形画廊](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotation-gallery.png)

`shape_petal` 吃四种输入：参数曲线 `f(t)`、点集 `(K, 2)`、复数数组、或已经规范化好的 `Shape`（幂等）。它在需要时把开放曲线对称闭合，然后做弧长重采样、定心、把尖端转到 `+x`、缩放到 `r_tip = 1`。做完之后，任何图形都站在同一条起跑线上：

```python
import numpy as np
from cprdspy.CPR_matplotlib.rotation import shape_petal, shape_reg_ratio

leaf = lambda t: np.stack([t, 0.95 * np.sin(t) * (1 - 0.35 * np.cos(t))], axis=-1)

petal = shape_petal(leaf, t_range=(0, np.pi), symmetrize=True)
print(petal.tip)                          # [1. 0.]，尖端已转到 +x
print(shape_reg_ratio(petal, N=9))        # 自动算出的层间缩放比
```

`center` 是最容易踩的一个参数：`"anchor"`（默认，原点即花心）、`"bbox"`（包围盒中心）、`"centroid"`（面积质心）、或直接给 `(x, y)`。开放曲线加 `symmetrize=True`，会关于首尾连线镜像成闭合花瓣——一条摆线拱、一段贝塞尔、一条螺线，镜像之后都能当花瓣用。

### P2 / P3：转一圈，再叠几层

![三种挂载](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotation-mounts.png)

`shape_orbit` 把一片花瓣绕原点均布成 `N` 片；`shape_flowers` 再把这一圈按层缩放、错位，叠成 `M` 层。层间比值 `ratio` 不传时**自动算**：本层瓣尖要正好落在上一层相邻花瓣的边界上，本质是沿 `θ_tip − δ` 方向打一条射线、量出边界半径 `r_b`，于是 `ratio = R_tip / r_b`。不依赖"花瓣是椭圆"这个闭式，对任意轮廓都成立。

三种经典挂载被收进了一个 `offset` 旋钮：

| 挂载 | `offset` | 效果 |
|---|---|---|
| 星形 | `0` | 花瓣跨过花心，中心互相穿越 |
| 放射 | `0 < offset` | 花瓣整体外推，中心留洞 |
| 中心汇聚 | `1` | 内瓣尖落在原点，向外张开 |

```python
import matplotlib.pyplot as plt
import numpy as np
from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_petal

t = np.linspace(0, 2 * np.pi, 1200)
petal = shape_petal(np.stack([2 * np.cos(t), np.sin(t)], axis=-1))

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for ax, (offset, title) in zip(axes, [(0.0, "星形"), (0.5, "放射"), (1.0, "中心汇聚")]):
    shape_flowers(petal, N=6, M=2, offset=offset, fill=True,
                  alpha=0.3, color="#4cc9f0", ax=ax)
    ax.set_title(title)
plt.show()
```

`fill=True` 走 `PolyCollection`，`False` 走 `LineCollection`；`M×N` 片花瓣合成**一个**集合对象，只有一次 draw call。颜色可以单色、逐层（长度 `M`）或逐片（长度 `M*N`），绘制时按半径从大到小落笔，小花瓣不会被大花瓣盖住。

### 开放曲线：风车，还是花瓣

![开放曲线](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotation-open.png)

螺旋、摆线、贝塞尔本身是**开口**的，两种画法各有用处：

```python
import matplotlib.pyplot as plt
import numpy as np
from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_petal

t = np.linspace(0, 4, 1500)
r = 0.18 + 0.22 * t
coil = np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)   # 开放螺旋

fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))

pinwheel = shape_petal(coil, closed=False)                 # 保留开口
shape_flowers(pinwheel, N=6, M=1, color="#f4a261", ax=axes[0])
axes[0].set_title("closed=False → 风车")

petal = shape_petal(coil, symmetrize=True)                 # 镜像闭合
shape_flowers(petal, N=6, M=2, color="#2a9d8f", ax=axes[1])
axes[1].set_title("symmetrize=True → 花瓣")
plt.show()
```

`closed=False` 之后，Shape 记着自己的开口状态：不补首尾那条弦、尖端取较远的端点、也不强制逆时针。这个标记会跟着 `shape_translate` / `shape_rotate` / `shape_reflect` / `shape_scale` 一路传下去，不会在某一环被悄悄闭合。

### 和海龟绘图（Move）握手

![海龟花瓣](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotation-move.png)

`cprdspy.CPR_matplotlib.Move` 的坐标本来就是数学坐标，和 rotation 完全一致，差的只是最后一步：它把轨迹画到画布上，rotation 要一串点。`shape_from_move` 补的正是这一步——你只写「一片花瓣怎么画」：

```python
import matplotlib.pyplot as plt
from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_from_move


def leaf(m):                      # m 是海龟：circle / forward / left ...
    m.circle(45, 90)
    m.forward(30)
    m.left(90)
    m.circle(60, 120)


petal = shape_from_move(leaf, symmetrize=True)     # 海龟一笔 → Shape
shape_flowers(petal, N=8, M=3, fill=True, alpha=0.35, color="#2a9d8f")
plt.show()
```

桥接在 `_goto` 处按落笔 / 抬笔分段录点，所以 `penup(); goto(...)` 的跳转不会被记成顶点；`stroke=None` 自动取最长的一笔，画辅助线时不用数下标。也可以传 `move_class=cprdspy.move.Move`，把海龟切到 0.3.7 的三后端实现。

### rotation API 一览

| 层 | 函数 | 作用 |
|---|---|---|
| P1 | `shape_petal` / `as_shape` / `Shape` | 任意图形 → 规范化花瓣（封闭曲线或开放曲线） |
| 变换 | `shape_translate` / `shape_rotate` / `shape_reflect` / `shape_scale` | 平移 / 旋转 / 镜像 / 拉伸，`Shape` 进 `Shape` 出，点集进点集出 |
| P2 | `shape_orbit` | 一片 → 绕原点均布的 N 片，返回 `(N, K, 2)` |
| P3 | `shape_flowers` / `layer_scales` | N 片 × M 层的整花，返回 `(M, N, K, 2)` |
| 比值 | `shape_reg_ratio` / `boundary_radius` | 自动"咬合"的层间缩放比 / 任意方向的边界半径 |
| 桥接 | `shape_from_move` / `move_strokes` | 海龟命令 / 笔画 → Shape |
| 底层 | `as_points` / `rotate_points` / `reflect_points` / `scale_points` / `translate_points` / `apply_matrix` / `signed_area` / `centroid` / `close_points` / `resample_points` / `rotation_matrix` | 弧度制点集工具，可单独使用 |

角度约定分两层：`shape_*` / `shape_orbit` / `shape_flowers` 默认**角度制**（与 Flowers 家族一致），`points.py` 底层默认**弧度**（与 numpy 一致），两层都有 `use_degree` 开关。

> 完整参数表、`offset` 的边界条件、常见错误与五个配方见 [rotation/README.md](cprdspy/CPR_matplotlib/rotation/README.md)；数学推导见 [任意图形的旋转几何](docs/rotation-arbitrary-shape.md)。配图由 `tools/gen_readme_rotation_figs.py` 生成，可复现。

## 0.3.7：海龟跑上三种画布

`cprdspy.move` 是一份后端无关的海龟实现，过程式 API（`fd` / `lt` / `circle` / `done` …）与标准库同名：

```python
from cprdspy.move import Move, done

m = Move(backend="matplotlib")     # 也可 "qt" / "web"
m.speed(0)
for _ in range(36):
    m.forward(120)
    m.left(170)
done()
```

| 后端 | 说明 | 额外依赖 |
|---|---|---|
| `matplotlib` | 默认；静态 / notebook 友好，可并入已有 Figure/Axes | 无 |
| `qt` | PySide6 窗口：脏区重绘、抗锯齿、HiDPI、原生键鼠 | `pip install cprdspy[qt]` |
| `web` | 本地 HTTP + SSE 驱动浏览器 Canvas，支持交互，`save_html()` 导出独立 HTML | 无 |

原有的 `cprdspy.CPR_matplotlib.Move` 保持不变，细节见 [move 后端文档](docs/move_backends.md)。

## 0.3.5 的内核：Rotor / Motion / Cycloid / Flowers

| 模块 | 一句话 | 你能拿它做什么 |
|---|---|---|
| **Rotor** | 把「旋转」变成一等公民 | 2D / 3D / Clifford 转子组合、速度曲率挠率、渐变绘图 |
| **Motion** | 闭式运动学 + 稀疏反编译 | 玫瑰线 / 李萨如 / 外摆线预设，采样点反推转子 |
| **Motion-Rotor** | ODE 解与 SO(n) 轨道的统一 | `HybridAtom`：指数螺旋、谐波原子、环面结 |
| **Cycloid** | 摆线家族全面重写 | 摆线 / 次摆线 / 圆环结 / 傅里叶外摆线 |
| **Flowers** | 任意宽度的花瓣 | `flowers_any` 及 `_fill` / `_reg` / `_rot` 变体 |

### 一、Rotor：把旋转当数据

![Rotor 2D](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotor2d.png)

一个转子 = 半径 + 频率 + 相位。一个 `RotorComposition` = 若干转子相加。

`make_rotor(1, 1)` 是最朴素的圆；`make_rotor([1, 0.5, 0.3], [5, -7, 11])` 让三枚不同频率的圆开始「打架」，叠加出的曲线带着内摆线般的花纹。所谓复杂图形，常常只是几个圆在同时说话。

```python
import numpy as np
from cprdspy import make_rotor, rotor_trace, rotor_curvature, rotor_plot_mpl

comp = make_rotor([1, 0.5, 0.3], [5, -7, 11], phase=[0, 0.6, 1.2])

t, x, y = rotor_trace(comp, 0, 2 * np.pi, 2000)
kappa = rotor_curvature(x, y, t)          # 曲率也有闭式解

# 沿弧长上色：颜色就是「走过的路」
rotor_plot_mpl(comp, color_by="arc_length", cmap="plasma", linewidth=2)
```

API 一览：

- **构造**：`make_rotor` / `rotor2d` / `rotor3d` / `rotor_from_spectrum`；类 `Rotor2D`、`RotorComposition`、`Rotor3D`、`Rotor3DComposition`
- **分析**：`rotor_trace`、`rotor_velocity`、`rotor_acceleration`、`rotor_curvature`、`rotor_torsion`、`rotor_arc_length`、`rotor_total_length`
- **绘图**：`rotor_plot`（统一入口）、`rotor_plot_mpl` / `rotor_plot_plotly`、`rotor_plot_3d_mpl` / `rotor_plot_3d_plotly`、`plot_rotor_chain`
- **高维**：`RotorClifford`、`RotorCliffordComposition`（安装 `cprdspy[nd]` 后可用）

#### 3D：三条曲线，一个光球

![Rotor 3D](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/rotor3d.png)

一个 2D 转子只能在一个平面里转；`plane=["xy", "yz", "zx"]` 把三条曲线钉进三个互相垂直的平面，叠出来就是一个立体光球。负频率（如 `-7`）意味着反向旋转——正反交织，曲线才不会黏在一起。

```python
from cprdspy import make_rotor, rotor_plot_3d_mpl

comp = make_rotor([0.7, 0.65, 0.6], [4, 5, -7], plane=["xy", "yz", "zx"])
rotor_plot_3d_mpl(comp, color_by="arc_length", cmap="viridis", figsize=(8, 8))
```

### 二、Motion：运动学是闭式的

![Motion 预设画廊](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/motion_gallery.png)

转子的轨迹不是「采样出来再拟合」，而是直接写成时间的函数：位置、速度、加速度、曲率都有闭式解，求导不用数值差分。

`MotionRotor` 是椭圆原子（`u`、`v` 两个方向可以不等长），`MotionComposition` 把它们加起来。预设曲线开箱即用：`rose`、`lima_con`、`epitrochoid`、`lissajous`、`trefoil`、`torus_knot`、`ellipse`、`circle`。

```python
import numpy as np
from cprdspy.motion import rose, decompose

comp = rose(5)                             # 五瓣玫瑰
t = np.linspace(0, 2 * np.pi, 2000)
pos = comp.evaluate(t)                     # (2000, 2)

rebuilt = decompose(pos, n_harmonics=4)    # 只看点，反推转子
print(len(rebuilt.rotors), "个转子")        # → 2
```

反编译能力一句话总结：**给它点，还你频谱。** 配套还有 `motion_decompose_manifold`（稀疏流形版）、`motion_rational_rank`（有理秩与闭合判定）、`motion_closure_period`、`motion_period_lattice`、`motion_complexity`、`motion_snap` 与 `motion_gallery`。

### 三、Motion-Rotor：ODE 与 SO(n) 握手

![Hybrid 原子](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/hybrid.png)

有些曲线不是「圆在转」，而是「半径在长、同时角速度在转」——比如螺旋。`HybridAtom` 把这类曲线视为某个线性 ODE 的解：`u`、`v` 是初始方向，`w` 是角速度，`sigma` 是增长/衰减率，`chirp` 是非线性啁啾。配上 `HybridComposition`，二维螺旋和三维环面结可以住在同一个屋檐下。

```python
import numpy as np
from cprdspy.motion_rotor import HybridComposition, spiral, torus_knot

# 二维：指数螺旋原子
comp = HybridComposition([spiral(radius=0.4, omega=2, sigma=0.09)])
t = np.linspace(0, 6 * np.pi, 3000)
pos = comp.evaluate(t)                     # (3000, 2)

# 三维：(2,3) 环面结 —— dim 自动变成 3
knot = torus_knot(p=2, q=3, R=3, r=1.2)
pts = knot.evaluate(np.linspace(0, 2 * np.pi, 2000))   # (2000, 3)
```

分解三件套：`hybrid_decompose`（通用）、`hybrid_decompose_fft`（等间隔频谱）、`hybrid_decompose_prony`（非均匀采样 / Prony 法）。`to_hybrid(obj)` 可以把 rotor / motion 对象一键迁移到统一内核，全部预设共用同一套 `evaluate` / `velocity` / `curvature` 接口。

### 四、Cycloid：摆线宇宙重写

摆线是「圆在滚动」的故事：轮缘一点画出摆线，轮内一点画出次摆线，轮外一点画出延伸摆线。0.3.5 把整个家族重写并补齐：

- **平面**：`cycloid`、`trochoid`、`epicycloid`、`hypocycloid`、`cycloid_ring` / `cycliod_ring`（保留旧拼写别名）
- **圆环**：`torus`、`torus_helix`、`torus_knot`、`torus_knot_link_count`
- **球面与线圈**：`sphere_cycloid`、`rodin_coil`
- **傅里叶**：`fourier`、`fourier_r`、`fourier_epicycles`、`fourier_copilot`、`fourier_3d`、`hyper_fourier`、`fourier_coefficients`、`fourier_reconstruct`
- **微分几何**：`curvature_torsion`、`plot_curvature`

```python
import matplotlib.pyplot as plt
from cprdspy import trochoid, fourier_epicycles

fig, ax = plt.subplots(figsize=(8, 4))
ax.set_aspect("equal")

trochoid(r1=2, w1=3, r2=1, w2=5, ax=ax)     # 双圆次摆线
fourier_epicycles(R=[1, 0.4, 0.25],
                  A=[3, 7, 13],
                  phi=[0, 1, 2], ax=ax)      # 频谱直接画成外摆线
```

### 五、Flowers：任意宽度的花

![flowers_any](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/flowers_any.png)

经典 `flowers` 的花瓣是一段固定圆弧，形状由 `(R, r)` 决定；新版 `flowers_any` 用 `(r, d)` 参数化花瓣的「宽度」——`d` 越大花瓣越胖，`d` 越小越尖。四个变体各管一路：

- `flowers_any` — 线稿本体
- `flowers_any_fill` — 填充版，支持逐层配色
- `flowers_any_reg` — 规整版，花瓣逐层收窄，几何感更强
- `flowers_any_rot` — 旋转版，`theta` 控制相位、`rotation` 控制整体转角

```python
from cprdspy.CPR_matplotlib import flowers_any, flowers_any_fill, flowers_any_rot

flowers_any(r=1, d=0.5, ratio=1.414, M=3, N=12, color="#ffd166")
flowers_any_fill(r=1, d=0.5, M=3, N=8, fill_color="#ff8c42", fill_alpha=0.35)
flowers_any_rot(r=1, d=0.5, M=3, N=12, theta=21.5, use_degree=True, rotation=15)
```

## 经典八模块，仍是底座

![经典模块](https://raw.githubusercontent.com/lbylzk8/cprdspy/master/docs/images/readme/modules_grid.png)

新内核并没有推翻旧世界——它们站在八个经典模块之上。CPR_matplotlib 覆盖 50+ 个绘图函数：

| 模块 | 功能 | 核心函数 |
|------|------|----------|
| **Flowers** | 花瓣与花朵 | `flowers`, `flower_petal`, `oval_flower`, `oval_petal` |
| **Circles** | 圆与椭圆 | `circle`, `concentric_circles`, `ellipse`, `draw_circle` |
| **Arcs** | 圆弧与椭圆弧 | `arc`, `arc_point`, `oval_arc`, `arc_rotate` |
| **Spirals** | 对数螺线 | `logSpiral`, `nSpiral`, `calla`, `calla_petal` |
| **Waves** | 波形图案 | `wave`, `wave_ari`, `wave_geo`, `wave_wave` |
| **Stars** | 星形图案 | `star`, `stars` |
| **Dots** | 点阵系统 | `n_dots`, `Dots`, `n_dots_array`, `draw_dots` |
| **Lines** | 连线系统 | `connect`, `connect_all`, `multi_polygon`, `metatron_cube` |

导入约定：

```python
# 方式 1：顶层导入，经典函数带 _mpl 后缀
from cprdspy import flowers_mpl, arc_rotate_mpl, star_mpl, draw_dots_mpl

# 方式 2：子包原名导入，无后缀
from cprdspy.CPR_matplotlib import flowers, arc_rotate, star, draw_dots

# 方式 3：plotly1 实现带 _plt 后缀（与 _mpl 成对）
from cprdspy import flowers_plt, arc_plt, circle_plt   # = CPR_plotly1 的 flowers_plotly / arc_plotly / circle_plotly

# 方式 4：中文接口按原名导出（也是 cprdspy.CPR_cn 的同一批对象）
from cprdspy import 花, 圆, 弧, 画板, 是, 否

# 新模块：顶层直接按原名导出
from cprdspy import make_rotor, rotor_plot_mpl
from cprdspy import shape_petal_mpl, shape_flowers_mpl, Shape
from cprdspy.motion import rose, decompose
from cprdspy.motion_rotor import HybridAtom, torus_knot
```

顶层 `cprdspy.__all__` 目前共 **417** 个名字：经典 plotly 版（原名）、`_mpl` 版、`_plt` 版、
中文接口（原名），以及 rotor / motion / motion_rotor / rotation 内核。三个后缀可以并排使用：

```python
import cprdspy

cprdspy.flowers_mpl(n=6)        # matplotlib 静态图
cprdspy.flowers_plt(n=6)        # plotly 交互图（CPR_plotly1）
cprdspy.花(n=6)                 # 中文接口（matplotlib）
```

几行经典组合，感受一下：

```python
from cprdspy import (arc_rotate_mpl, stars_mpl, draw_dots_mpl,
                     n_dots_mpl, connect_all_mpl, draw_lines_mpl)

# 8 条弧绕原点旋转，拼成一朵弧花
for i in range(8):
    arc_rotate_mpl(center=(0, 0), angle1=30, angle2=150,
                   rotation=i * 45, color="#e67e22", linewidth=2)

# 多层星形
stars_mpl(R=1, r=1, n=5, ratio=1.3, M=3, N=12, color="#3498db")

# 点阵全连接（梅塔特隆式满图）
draw_dots_mpl(n_dots_mpl(n=8, R=1), color="#e74c3c")
draw_lines_mpl(connect_all_mpl(n_dots_mpl(n=8, R=1)),
               color="#3498db", linewidth=1)
```

## 全局配置

cprdspy 提供全局配置系统，支持主题切换与样式统一调整：

```python
from cprdspy import config, set_theme, get_available_themes, reset_config

print(get_available_themes())   # ['default', 'dark', 'light', ...]

set_theme("dark")
config.line_width = 3
config.opacity = 0.8
config.show_grid = True

reset_config()
```

## 项目结构

```
cprdspy/
├── cprdspy/
│   ├── __init__.py              # 顶层 API 导出（417 个名字：原名 / _mpl / _plt / 中文）
│   ├── config.py                # 全局配置系统
│   ├── rotor/                   # 旋转内核：2D / 3D / Clifford
│   ├── motion/                  # 运动内核：闭式运动学 + 稀疏反编译
│   ├── motion_rotor/            # 统一内核：HybridAtom = ODE 解 + SO(n) 轨道
│   ├── move/                    # 三后端海龟：matplotlib / Qt / 浏览器
│   ├── CPR_matplotlib/          # 经典绘图模块（_mpl）
│   │   ├── Flowers/             #   花朵（含 flowers_any 任意宽度系列）
│   │   ├── rotation/            #   任意图形 → 花瓣 → 多层花（P1 / P2 / P3）
│   │   ├── Move/                #   matplotlib 版海龟（rotation 的桥接来源）
│   │   ├── Circles/  Arcs/  Spirals/  Waves/  Stars/  Dots/  Lines/
│   │   └── Cycloid/             #   摆线 / 环面螺旋 / 傅里叶外摆线
│   ├── CPR_plotly/              # Plotly 绘图模块（原名导出）
│   ├── CPR_plotly1/             # Plotly 绘图模块（顶层以 _plt 后缀导出）
│   └── CPR_cn/                  # 中文接口（顶层以原名导出）
├── cprds-js/                    # 与 Python 端形态学对齐的 JS 子项目
├── docs/                        # 文档与 README 配图
├── examples/                    # 示例 Notebook
├── tools/                       # 文档校验与配图生成脚本
└── tests/                       # 单元测试
```

## 文档地图

每个子目录都有自己的 README，讲清"这批函数怎么用、参数怎么填、图怎么显示/保存"。
新手最常卡的一步——**plotly 版函数只返回 trace 列表，必须自己装进 `go.Figure` 才会出图**——在
[CPR_plotly1 总览](cprdspy/CPR_plotly1/README.md) 和每个 `_plt` 子目录里都有完整示例。

| 后端 | 总览 | 子目录 |
|---|---|---|
| matplotlib（`_mpl`） | [CPR_matplotlib](cprdspy/CPR_matplotlib/README.md) | [Circles](cprdspy/CPR_matplotlib/Circles/README.md) · [Arcs](cprdspy/CPR_matplotlib/Arcs/README.md) · [Spirals](cprdspy/CPR_matplotlib/Spirals/README.md) · [Waves](cprdspy/CPR_matplotlib/Waves/README.md) · [Stars](cprdspy/CPR_matplotlib/Stars/README.md) · [Dots](cprdspy/CPR_matplotlib/Dots/README.md) · [Lines](cprdspy/CPR_matplotlib/Lines/README.md) · [Flowers](cprdspy/CPR_matplotlib/Flowers/README.md) · [Cycloid](cprdspy/CPR_matplotlib/Cycloid/README.md) · [rotation](cprdspy/CPR_matplotlib/rotation/README.md) · [Move](cprdspy/CPR_matplotlib/Move/README.md) |
| plotly（`_plt`） | [CPR_plotly1](cprdspy/CPR_plotly1/README.md) | [Arcs](cprdspy/CPR_plotly1/Arcs/README.md) · [Circles](cprdspy/CPR_plotly1/Circles/README.md) · [Dots](cprdspy/CPR_plotly1/Dots/README.md) · [Flowers](cprdspy/CPR_plotly1/Flowers/README.md) · [Lines](cprdspy/CPR_plotly1/Lines/README.md) · [Spirals](cprdspy/CPR_plotly1/Spirals/README.md) · [Stars](cprdspy/CPR_plotly1/Stars/README.md) · [Waves](cprdspy/CPR_plotly1/Waves/README.md) |
| plotly 早期版（原名） | [CPR_plotly](cprdspy/CPR_plotly/README.md) | [Arcs](cprdspy/CPR_plotly/Arcs/README.md) · [Circles](cprdspy/CPR_plotly/Circles/README.md) · [Dots](cprdspy/CPR_plotly/Dots/README.md) · [Flowers](cprdspy/CPR_plotly/Flowers/README.md) · [Lines](cprdspy/CPR_plotly/Lines/README.md) · [Spheres](cprdspy/CPR_plotly/Spheres/README.md) · [Spirals](cprdspy/CPR_plotly/Spirals/README.md) · [Stars](cprdspy/CPR_plotly/Stars/README.md) · [Waves](cprdspy/CPR_plotly/Waves/README.md) |
| 中文接口 | [CPR_cn](cprdspy/CPR_cn/README.md) | 圆 / 弧 / 花 / 点 / 线 / 螺旋 / 波 / 星 |
| 计算内核 | [rotor](cprdspy/rotor/README.md) · [motion](cprdspy/motion/README.md) · [motion_rotor](cprdspy/motion_rotor/README.md) | — |
| 海龟绘图 | [move](cprdspy/move/README.md) · [move 后端](docs/move_backends.md) | — |
| 应用与 JS | [Web_App](cprdspy/Web_App/README.md) · [CPR_Dashborad](cprdspy/CPR_Dashborad/README.md) · [CPR_3D](cprdspy/CPR_3D/README.md) · [cprds-js](cprds-js/README.md) · [CPR_js](cprdspy/CPR_js/README.md) | — |

包内导航（按目录看全部 README）：[cprdspy/README.md](cprdspy/README.md)。

文档里的 `python` 代码块都可以直接执行，仓库带一个校验脚本：

```bash
python tools/check_readme_snippets.py        # 跑通所有 README 里的示例
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

## 联系方式

- 提交 Issue：[GitHub Issues](https://github.com/lbylzk8/cprdspy/issues)
- 邮箱：lbylzk8@outlook.com
