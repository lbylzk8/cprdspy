# cprdspy 包内导航

这个目录是 `cprdspy` 的源码根。顶层 `cprdspy/__init__.py` 一共导出 **417** 个名字，
按来源分成六组，命名规则如下：

| 组 | 来源 | 顶层名字形态 | 例 |
|---|---|---|---|
| 经典 plotly 版 | `CPR_plotly/` | 原名，无后缀 | `circle`、`arc`、`n_points` |
| matplotlib 版 | `CPR_matplotlib/` | 原名 + `_mpl` | `flowers_mpl`、`arc_rotate_mpl` |
| plotly1 版 | `CPR_plotly1/` | 去掉 `_plotly` 再加 `_plt` | `flowers_plt`（= `flowers_plotly`） |
| 中文接口 | `CPR_cn/` | 原名（中文） | `花`、`圆`、`画板`、`是` |
| 计算内核 | `rotor/`、`motion/`、`motion_rotor/` | 原名 / 带模块前缀 | `make_rotor`、`motion_decompose`、`HybridAtom` |
| 变换与海龟 | `CPR_matplotlib/rotation/`、`move/` | 原名 / 原名 + `_mpl` | `Shape`、`shape_flowers_mpl`、`move`、`Move_mpl` |

## 目录索引

| 目录 | 内容 | 从这里开始 |
|---|---|---|
| [CPR_matplotlib/](CPR_matplotlib/README.md) | 经典绘图全家桶（matplotlib 静态图，`_mpl`） | [总览](CPR_matplotlib/README.md) |
| [CPR_matplotlib/Circles/](CPR_matplotlib/Circles/README.md) | 圆 / 椭圆 / 同心圆 | [README](CPR_matplotlib/Circles/README.md) |
| [CPR_matplotlib/Arcs/](CPR_matplotlib/Arcs/README.md) | 圆弧 / 椭圆弧 / 旋转弧 | [README](CPR_matplotlib/Arcs/README.md) |
| [CPR_matplotlib/Spirals/](CPR_matplotlib/Spirals/README.md) | 对数螺线 / n 头螺线 / 马蹄莲 | [README](CPR_matplotlib/Spirals/README.md) |
| [CPR_matplotlib/Waves/](CPR_matplotlib/Waves/README.md) | 波形图案 | [README](CPR_matplotlib/Waves/README.md) |
| [CPR_matplotlib/Stars/](CPR_matplotlib/Stars/README.md) | 星形 / 多层星 | [README](CPR_matplotlib/Stars/README.md) |
| [CPR_matplotlib/Dots/](CPR_matplotlib/Dots/README.md) | 点阵（生成 + 绘制两段式） | [README](CPR_matplotlib/Dots/README.md) |
| [CPR_matplotlib/Lines/](CPR_matplotlib/Lines/README.md) | 连线 / 完全图 / 梅塔特隆立方体 | [README](CPR_matplotlib/Lines/README.md) |
| [CPR_matplotlib/Flowers/](CPR_matplotlib/Flowers/README.md) | 花瓣 / 花朵 / 任意宽度花瓣 / 椭圆花瓣 | [README](CPR_matplotlib/Flowers/README.md) |
| [CPR_matplotlib/Cycloid/](CPR_matplotlib/Cycloid/README.md) | 摆线族 / 环面 / 环面纽结 / 傅里叶外摆线 | [README](CPR_matplotlib/Cycloid/README.md) |
| [CPR_matplotlib/rotation/](CPR_matplotlib/rotation/README.md) | 任意图形 → 花瓣 → 多层花（P1/P2/P3、自动咬合 ratio） | [README](CPR_matplotlib/rotation/README.md) |
| [CPR_matplotlib/Move/](CPR_matplotlib/Move/README.md) | 海龟式画笔（turtle 风格动画） | [README](CPR_matplotlib/Move/README.md) |
| [move/](move/README.md) | 后端无关海龟：matplotlib / Qt / 浏览器 | [README](move/README.md) |
| [CPR_plotly/](CPR_plotly/README.md) | 早期 plotly 实现（config 驱动，原名导出） | [总览](CPR_plotly/README.md) |
| [CPR_plotly1/](CPR_plotly1/README.md) | 完整 plotly 几何集（`_plt` 后缀） | [总览](CPR_plotly1/README.md) |
| [CPR_cn/](CPR_cn/README.md) | 中文接口（函数名、参数名都是中文） | [README](CPR_cn/README.md) |
| [rotor/](rotor/README.md) | 旋转内核：2D / 3D / Clifford | [README](rotor/README.md) |
| [motion/](motion/README.md) | 运动内核：椭圆原子 + 闭式运动学 + 反编译 | [README](motion/README.md) |
| [motion_rotor/](motion_rotor/README.md) | 统一内核：`HybridAtom` = ODE 解 + SO(n) 轨道 | [README](motion_rotor/README.md) |
| [CPR_3D/](CPR_3D/README.md) | Blender 建模脚本 + three.js 花瓣（web_flower） | [README](CPR_3D/README.md) |
| [Web_App/](Web_App/README.md) | Dash 交互式参数画廊 | [README](Web_App/README.md) |
| [CPR_Dashborad/](CPR_Dashborad/README.md) | 另一个 Dash 仪表盘（目录名拼写如此） | [README](CPR_Dashborad/README.md) |
| [CPR_js/](CPR_js/README.md) | 早期纯 JS 实现 | [README](CPR_js/README.md) |
| [../cprds-js/](../cprds-js/README.md) | 与 Python 形态学对齐的 JS 子项目 | [README](../cprds-js/README.md) |

## 三种后端，怎么选

同一批图形有三套实现，函数名只差后缀。日常建议：

| 场景 | 用哪套 | 收尾语法 |
|---|---|---|
| 论文图 / 海报 / 嵌入 LaTeX | `_mpl` | `ax.set_aspect("equal")` + `plt.show()` / `savefig` |
| 网页 / 交互 / 缩放查看 | `_plt`（CPR_plotly1） | `go.Figure(data=traces)` + `fig.show()` |
| 中文教学 / 母语 API | 中文名（CPR_cn） | 同 matplotlib |
| 需要 config 统一改主题 | 原名（CPR_plotly） | 同 plotly |

### matplotlib（`_mpl`）

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_mpl

fig, ax = plt.subplots(figsize=(6, 6))
flowers_mpl(R=1, r=1, n=6, ratio=1.2, M=4, N=16, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

### plotly（`_plt`）

**这些函数只返回 trace 列表，不会自己出图**，必须装进 `go.Figure`：

```python
import plotly.graph_objects as go
from cprdspy import flowers_plt

traces = flowers_plt(R=1, r=1, n=6, ratio=1.2, M=4, N=16)   # list[go.Scatter]
fig = go.Figure(data=traces)
fig.update_layout(width=650, height=650, template="plotly_white")
fig.update_yaxes(scaleanchor="x", scaleratio=1)              # x/y 等比例
fig.show()
# fig.write_html("flowers.html")     # 离线分享
# fig.write_image("flowers.png", scale=2)   # 需要 pip install kaleido
```

### 中文接口（CPR_cn）

```python
import matplotlib.pyplot as plt
from cprdspy import 画板, 花, 是, 否

fig, ax = 画板(长=6, 宽=6, 坐标等轴=是, 显示坐标轴=否)
花(主半径=1, r=1, n=6, N=16, ax=ax)
plt.show()
```

## 文档自检

本目录下每份 README 里的 ```python 代码块都可以直接执行，仓库根目录提供校验脚本：

```bash
.venv/Scripts/python.exe tools/check_readme_snippets.py        # 全部 README
.venv/Scripts/python.exe tools/check_readme_snippets.py cprdspy/CPR_matplotlib
```

脚本会把 `plt.show()` / `fig.show()` / `fig.write_image()` 打成空操作，在无头环境里跑通
所有示例；需要浏览器或外部程序的片段用 `# doc-skip` 标注。
写作约定见 [../tools/README_TEMPLATE.md](../tools/README_TEMPLATE.md)。
