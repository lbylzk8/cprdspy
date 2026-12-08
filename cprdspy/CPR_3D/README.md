# cprdspy/CPR_3D — Blender / plotly / three.js 的三维尝试

> 子包：`cprdspy.CPR_3D.*`（**没有 `__init__.py`**，是命名空间包，请按文件导入，例如 `from cprdspy.CPR_3D.ellipsoid_flower import flower`）
> 本机可跑：`ellipsoid_flower.py`（纯 numpy）、`ellipsoid.py` / `plotly_ellipsoid.py`（plotly）、`blender_flower_doubao.py` 的纯几何函数（bpy 懒加载）
> 需要 Blender：`blender_*.py` / `create_*.py`（文件顶部 `import bpy`，本机**没有安装 bpy**）
> 相关：[web_flower/README.md](web_flower/README.md) · [CPR_3D_math.md](CPR_3D_math.md) · [仓库根 README](../../README.md)

## 这个目录提供什么

这里是 CPR 体系里“从 2D 圆/花瓣走向三维”的一组实验，形态很不统一：

- **Blender 脚本**：用 `bpy` + `bmesh` + `mathutils` 真正建网格/曲线，产出的是一朵可以在 Blender 里渲染的花。
  Blender 脚本必须在 **Blender 自带 Python** 里跑（`bpy` 是 Blender 内置模块，pip 装不到），本机无法执行。
- **纯 Python 几何库**：`ellipsoid_flower.py` 把上面那朵花的几何提炼成数据（层栈 + 对称群 + 花瓣生成元），
  只用 numpy，几秒就能出图，是这部分唯一“完整可跑”的实现。
- **plotly 实验**：`ellipsoid.py`、`plotly_ellipsoid.py` 等在浏览器里画椭球/花瓣，返回 `go.Figure` 或 trace 列表。
- **three.js 网页端**：`web_flower/` 用同一份 `presets.json` 在浏览器里实时渲染，有自己的 README。

判断一个文件能不能在本机跑，只看一条：**第一行有没有 `import bpy`**。

| 文件 | 运行环境 | 作用 |
|---|---|---|
| `ellipsoid_flower.py` | 纯 numpy（本机可跑） | 椭球花瓣花：`petal` / `place` / `rose_layers` / `atlas` / `flower` + `draw_plotly` / `draw_matplotlib` / `render` / `main` |
| `ellipsoid.py` | plotly（本机可跑） | `ellipsoid()` 画单个椭球（欧拉角/四元数/轴角/仿射矩阵四种变换），带全局图 `start_figure` / `show_figure` / `clear_figure` |
| `plotly_ellipsoid.py` | plotly（本机可跑） | 旧版：`create_parametric_ellipsoid_plotly` / `petal_plotly` / `flower_plotly` / `flowers_plotly`，**返回 trace 列表** |
| `ellipsoid_color_fix.py` | plotly（本机可跑） | 颜色修复实验：`ellipsoid_fixed()` + `test_colors()` |
| `waterlily_petal.py` | plotly（本机可跑） | 睡莲花瓣实验；函数集与 `ellipsoid_color_fix.py` 几乎相同（复制品） |
| `blender_flower_doubao.py` | 混合 | 中文命名的花瓣生成器；`bpy` 在 `BlenderContext` 里**懒加载**，所以纯几何函数在本机也能跑（见下） |
| `blender_ellipsoid.py` | Blender | 主力脚本：参数化椭球网格 + `petal/flower/flowers` + Blender 插件（算子/面板/Geometry Nodes）；文件末尾**模块级直接跑 5 层×12 瓣 demo** |
| `blender_flower.py` | Blender | Curve 版花（带 bevel 厚度）：`create_petal_curve` / `add_material` / `create_flower` / `clear_collection` |
| `blender_flower_petal.py` | Blender | 按 `CPR_matplotlib` 的 `flower_petal` 复刻的花瓣 mesh（两段圆弧拼面） |
| `blender_flower_petal1.py` | Blender | 同上的另一版实现（bmesh） |
| `blender_petal.py` | Blender | numpy 加速的花瓣 mesh，`thickness>0` 时沿法向挤出厚度 |
| `create_flower.py` | Blender | `create_petal` / `create_stamen` / `create_flower`，带花蕊的完整花 |
| `create_lotus.py` | Blender | 莲花：`create_lotus_petal` / `create_lotus_center` / `create_lotus` |
| `create_lotus_petal.py` | Blender | 单片睡莲花瓣（扁平、无棱角） |
| `shpere.py` | plotly 草稿 | 一次性脚本，导入即画两个半透明球并 `fig.show()` |
| `shperical_surface.py` | plotly 草稿 | 球面扇形；当前版本导入即报错（`colorspace` 写错，见坑 5） |
| `test.py` / `utills.py` / `test_color_fix.py` | 草稿 | 零散试验（`n_points` 等），导入即执行、无 `main` 保护 |

## 30 秒跑通（纯 numpy，不需要 Blender）

```python
import numpy as np
from cprdspy.CPR_3D.ellipsoid_flower import petal, place, flower

right, left = petal(a=2, b=1 / 3, c=2, n=4, nu=48, nv=24)
print(right.shape, left.shape)              # (3, 24, 48) (3, 24, 48) = (xyz, nv, nu)
print(np.allclose(left[1], -right[1]))      # True：左半是右半关于 y=0 的镜像

moved = place(right, tilt=(15, 0, 30), scale=1.5, pos=(0, 0, 1))
print(moved.shape)                          # (3, 24, 48)

batches = flower(n=4, N=12, nu=24, nv=12)   # 5 层 × (右半 + 左半) = 10 个批次
print(len(batches), batches[0]["name"], len(batches[0]["surfs"]))   # 10 L0R 12
```

出一张图（matplotlib，后端已经够用；plotly 版本见下一节）：

```python
import matplotlib.pyplot as plt
from cprdspy.CPR_3D.ellipsoid_flower import flower, draw_matplotlib

fig = draw_matplotlib(flower(nu=24, nv=12), title="ellipsoid flower")
print(type(fig).__name__, len(fig.axes))    # Figure 1
plt.show()
# fig.savefig("ellipsoid_flower.png", dpi=150, bbox_inches="tight")
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy.CPR_3D.ellipsoid_flower import flower` | 命名空间包：`CPR_3D` 没有 `__init__.py`，但可以正常按文件导入 |
| `from cprdspy.CPR_3D.ellipsoid import ellipsoid` | plotly 版椭球；导入无副作用（末尾代码在 `if __name__ == "__main__"` 里） |
| `import cprdspy.CPR_3D.blender_ellipsoid` | ❌ `ModuleNotFoundError: No module named 'bpy'`，本机不可行 |
| `python cprdspy/CPR_3D/ellipsoid_flower.py --save out.png` | 当脚本跑，见文件内 `main()` |

## Blender 脚本：怎么跑、为什么本机不能跑

本机 `import bpy` 直接失败：

```python
import importlib.util
print(importlib.util.find_spec("bpy"))     # None —— Blender 的内置模块，pip 装不到
```

正确的跑法只有两种，都必须用 Blender 自带解释器：

```python
# doc-skip —— 需要 Blender 自带的 Python（bpy/mathutils），本机没有 bpy，块内代码不能执行
# 方式一：Blender 的 Scripting 工作区打开文件 -> Run Script
# 方式二：命令行后台执行
#   blender --background --python cprdspy/CPR_3D/blender_ellipsoid.py
import bpy                      # 只在 Blender 里可导入
bpy.ops.wm.read_factory_settings(use_empty=True)

from cprdspy_path import *      # 伪代码：Blender 里通常用 exec(open(path).read()) 或把目录加进 sys.path
```

> 为什么 `# doc-skip`：这一块是 Blender 操作说明，`bpy` 在本机不存在，执行会 `ModuleNotFoundError`。

`blender_ellipsoid.py` 还兼作 Blender 插件，注册后在 3D 视图的 `CPR` 面板里出现按钮：

```python
# doc-skip —— Blender 插件注册代码，需要 bpy.types / bpy.utils，本机无法执行
import bpy
import blender_ellipsoid as bmod

bmod.register()      # 注册 CPR_OT_add_ellipsoid / CPR_PT_ellipsoid_panel / CPR_OT_create_gnodes_from_active
# 之后在 3D 视图侧栏 CPR 面板里点 "Ellipsoid" / "Custom Ellipsoid..."
bmod.unregister()
```

关于产物：这个目录里**没有 `.blend` 文件**，Blender 侧只提供脚本；仓库里的成品是
`ellipsoid_flower_demo.html`（plotly 导出）、`ellipsoid_flower_preview.png`、
`Hopf.html`（Hopf 纤维化交互页）和几个 `.ipynb`。

## 唯一能在本机 import 的 `blender_*`：`blender_flower_doubao.py`

它把 `bpy` 藏在 `BlenderContext` 里懒加载，所以纯几何部分可以跑；缺 bpy 时 `创建花瓣`
不会建对象，而是**把网格顶点/边直接返回**成 dict，正好可以拿来做几何校验：

```python
from cprdspy.CPR_3D.blender_flower_doubao import 计算花瓣弧线, 创建花瓣, 校验花瓣参数

p1, p2 = 计算花瓣弧线(外半径=2.0, 弧半径=2.0, 花瓣性质=5, 采样点数=64)
print(p1.shape, p2.shape)                   # (32, 2) (32, 2)：两段圆弧的 (x, y)

data = 创建花瓣("demo", 外半径=1.0, 采样点数=64)
print(sorted(data), data["弧线1"]["顶点"].shape)   # ['元数据','弧线1','弧线2'] (32, 3)

try:
    校验花瓣参数(1.0, 1.0, 1, 64)           # 花瓣性质 < 3 不合法
except ValueError as exc:
    print("ValueError:", exc)               # 花瓣性质至少为3 (输入值: 1)
```

注意 `创建花瓣` 的返回值取决于环境：**Blender 里返回 `bpy` 对象，本机返回数据 dict**。
`清空场景` / `获取或创建发光材质` 在缺 bpy 时返回 `None`。

## plotly 版：`ellipsoid.py` 与 `plotly_ellipsoid.py`

`ellipsoid()` 返回 `go.Figure`；`auto_add=True`（默认）会复用全局图，方便连续加椭球：

```python
from cprdspy.CPR_3D.ellipsoid import ellipsoid, start_figure, clear_figure

start_figure("three ellipsoids")                                  # 建全局图，返回空 Figure
ellipsoid(a=2, b=1, c=0.5, center=(0, 0, 1), u_res=24, v_res=24)  # 加第 1 个
fig = ellipsoid(a=1, b=1, c=2, center=(3, 0, 0), u_res=24, v_res=24)   # 加第 2 个
print(type(fig).__name__, len(fig.data))                          # Figure 2
clear_figure()                                                    # 清掉全局图
# fig.update_layout(width=900, height=700)
fig.show()                                                        # 浏览器交互
# fig.write_html("ellipsoid.html")                                # 离线分享
```

`rotation` / `quaternion` / `axis_angle` / `affine_matrix` **四选一**，同时给两个会抛
`ValueError: 只能指定一个旋转参数`。

`plotly_ellipsoid.py` 是更早的实现，函数返回的是 **trace 列表**，要自己装进 `go.Figure`：

```python
import plotly.graph_objects as go
from cprdspy.CPR_3D.plotly_ellipsoid import petal_plotly, flower_plotly

traces = petal_plotly(u_res=16, v_res=16)     # -> list[go.Surface]，不是 Figure
print(type(traces).__name__, len(traces))     # list 2
print(len(flower_plotly(u_res=12, v_res=12))) # 24

fig = go.Figure(data=flower_plotly(u_res=12, v_res=12))
fig.update_layout(
    width=800, height=800,
    scene=dict(aspectmode="data"),            # 3D 也要等比例，否则会被拉扁
    title="CPR 3D flowers",
)
fig.show()
```

`ellipsoid_flower.py` 的 plotly 后端则直接返回 Figure，并且能把同层同半的 N 片压成一个 trace：

```python
from cprdspy.CPR_3D.ellipsoid_flower import flower, draw_plotly

fig = draw_plotly(flower(nu=16, nv=8))
print(len(fig.data))                                  # 120 片 = 120 个 trace
fig2 = draw_plotly(flower(nu=16, nv=8), use_atlas=True)
print(len(fig2.data))                                 # 10 个 trace（同层同半用 NaN 列拼接）
fig2.show()
```

## 三维几何是怎么算的

`ellipsoid_flower.py` 把 Blender 脚本里手写的 5 层 ×12 瓣归纳成三层抽象：

```
花   = ⋃_层  T_层 · ⋃_i R_z(i·2π/N) · 花瓣
花瓣 = 右半椭球冠 ∪ 左半（右半绕竖直线 x=x_d 转 180°）
椭球冠: x=a·cos u·sin v, y=b·sin u·sin v, z=c·cos v,  u∈[0,π], v∈[0,θ]
θ = π/2 − π/n        ← n 瓣刚好铺满平面的临界半角
```

| 函数 | 作用 |
|---|---|
| `petal(a=2, b=1/3, c=2, n=4, nu=48, nv=24)` | 一片花瓣的 `(right, left)`，各 `(3, nv, nu)` |
| `place(p, tilt=(0,0,0), scale=1.0, pos=(0,0,0))` | `R(tilt)·(scale⊙p)+pos`，与 Blender 空对象变换同序（先缩放、再旋转、最后平移） |
| `rose_layers(M=5, N=12, …)` | 层栈闭式配方 `[(rx, ry, phase, scale), …]` |
| `atlas(surfs, gap=1)` | 多曲面拼成一张网格，用全 NaN 列分隔（只有 plotly 能把 NaN 当空洞） |
| `flower(...)` / `render(...)` / `main()` | 组装、一步出图、命令行入口 |

```python
from cprdspy.CPR_3D.ellipsoid_flower import petal, atlas, rose_layers

right, left = petal(nu=16, nv=8)
print(atlas([right, left]).shape)      # (3, 8, 33)：16 + 1 列 NaN + 16
print(rose_layers(M=3, N=12))          # 每层 (rx, ry, phase, scale)，相邻层错开半瓣
```

命令行：`python cprdspy/CPR_3D/ellipsoid_flower.py --help`，常用
`--backend mpl`、`--petals 12`、`--layers 5`、`--res 48`、`--recipe`（用 `rose_layers` 而不是手写 `ROSE` 表）、
`--save out.html|out.png`（不弹窗直接导出；`.png` 走 matplotlib，不需要 kaleido）。

## 网页端：`web_flower/`

`web_flower/` 是这条线上唯一“跨端一致”的部分：Python 算花型 + 导出 `assets/presets.json`，
浏览器用 three.js 实时渲染，两端的公式由 `tests/test_parity_js.py` 逐点对齐。
细节、启动方式（`python serve.py`）和性质测试都在 [web_flower/README.md](web_flower/README.md) 里。

## 常见坑

1. **`bpy` 装不了，Blender 脚本只能进 Blender 跑。** 除 `blender_flower_doubao.py`（bpy 懒加载）外，
   其余 `blender_*.py` / `create_*.py` 在 `import` 阶段就会 `ModuleNotFoundError`；不要当普通库 import。
2. **部分 Blender 脚本没有 `main` 保护，导入即执行。** `blender_ellipsoid.py` 末尾是模块级的
   `clear_scene()` + 5 层 ×12 瓣 demo（`create_flower.py`、`create_lotus.py` 等同理），所以
   “Run Script”一次就出整朵花；想只借函数用，先注释掉末尾的 demo 段。
3. **`CPR_3D` 没有 `__init__.py`，是命名空间包。** `import cprdspy.CPR_3D` 能成功，但包对象里
   一个子模块都没有；要显式按文件导入（`from cprdspy.CPR_3D.ellipsoid_flower import flower`），
   也别在别的模块里写 `from . import ellipsoid_flower` 这类包内相对导入。
4. **plotly 的 `Surface` 要求 `colorscale` 是合法色标。** 写 `colorscale="#0f0"` 会直接
   `ValueError`；单色请用 `color="#0f0"`，或 `colorscale=[[0, "#0f0"], [1, "#0f0"]]`。
5. **`shperical_surface.py`（文件名确实是 shpere/shperical 这两个拼写）导入即报错**，
   因为 `go.Surface(colorscale="#0f0", …)` 不合法；它的 `spherical_surface()` 逻辑本身是对的，
   把 `colorscale` 改成 `color` 就能用。
6. **`shpere.py`、`test.py`、`utills.py`、`test_color_fix.py` 没有 `main` 保护**，
   `import` 就会画图/`show()`/`print`。只想看效果就直接 `python 文件`，别在别的脚本里 import。
7. **`ellipsoid_flower.flower()` 默认 `N=12` 瓣 ×5 层 ×左右两半 = 120 片**，plotly 默认一片一个 trace，
   浏览器会很卡；用 `use_atlas=True`（10 个 trace）或先降 `nu/nv`。
8. **matplotlib 3D 不能照搬 NaN 拼接。** `atlas()` 生成的 NaN 空洞只有 plotly 认；
   `draw_matplotlib` 才逐片 `plot_surface`，所以它的速度更慢但不会出乱三角。
9. **`web_flower` 必须用 HTTP 打开**（`file://` 下浏览器拒绝加载 ES 模块），所以先 `python serve.py`。

## 相关文档

- [web_flower/README.md](web_flower/README.md) — three.js 端与 Python↔JS 一致性测试
- [CPR_3D_math.md](CPR_3D_math.md) — 参数化椭球、四种旋转表示、网格采样的数学推导
- [cpr_math.md](cpr_math.md) — 早期版数学笔记
- [CPR_cn](../CPR_cn/README.md) — 二维的中文接口版
- [仓库根 README](../../README.md) — 顶层入口一览
