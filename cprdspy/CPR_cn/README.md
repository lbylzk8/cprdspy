# cprdspy/CPR_cn — matplotlib 图形的中文接口（母语版）

> 顶层入口：`from cprdspy import 花, 圆, 弧, 画板, 是, 否`（原名导出，没有 `_mpl` 后缀）
> 子包：`cprdspy.CPR_cn.<模块>`，模块名就是 `圆.py` / `弧.py` / `花.py` / `点.py` / `线.py` / `螺旋.py` / `波.py` / `星.py`
> 相关：[CPR_matplotlib](../CPR_matplotlib/README.md) · [仓库根 README](../../README.md)

## 这个目录提供什么

`CPR_cn` 是 [`CPR_matplotlib`](../CPR_matplotlib/README.md) 的中文母语版：同一批 matplotlib 绘图函数，
函数名和参数名全部换成中文（`circle_mpl → 圆`、`flower_mpl → 花`、`star_mpl → 星`、`wave_mpl → 波`），
**形参顺序与英文版逐位一致**，所以位置参数可以照抄，只有关键字参数要换成中文。

- 8 个模块共 66 个绘图/数据函数；另有 `画板` / `画布` 两个建图工具、`是` / `否` 两个布尔常量
  （`是 is True`、`否 is False`，可以和英文版混着传）。
- 函数直接画到 matplotlib 的 `ax` 上，**不返回 Figure，也不会自动 `show()`**（少数 `draw_*` 例外，见常见坑 4）。
- 本目录只中文化 API，不负责中文字体：标题/标签里的中文仍要自己 `matplotlib.rcParams["font.sans-serif"]`。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
from cprdspy import 画板, 花, 是, 否

fig, ax = 画板(6, 6)                       # 返回 (fig, ax)；6×6 英寸
花(主半径=2, r=2, n=5, N=6, ax=ax)         # n 决定瓣宽，N 决定瓣数
ax.set_title("花：主半径=2, r=2, n=5, N=6")
plt.show()                                 # notebook 里可省
```

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy import 花, 圆, 弧, 画板, 是, 否` | 顶层原名导出，最常用 |
| `from cprdspy.CPR_cn import 星, 多层星` | 子包 `__init__` 转出，与顶层是**同一批对象** |
| `from cprdspy.CPR_cn.花 import 花, 多层花` | 按模块导入，模块名是中文 |
| `from cprdspy import flower_mpl` | 英文版（`CPR_matplotlib`），参数名是英文 |

```python
import cprdspy
from cprdspy.CPR_cn.圆 import 圆 as 圆_模块版

print(cprdspy.花 is cprdspy.CPR_cn.花)           # True
print(圆_模块版 is cprdspy.圆)                    # True
print(cprdspy.是 is True, cprdspy.否 is False)    # True True
```

## 母语版 ↔ 英文版对照

中文名是英文名的直接翻译，连默认值都一样（`CPR_cn/圆.py` 的 `圆` ↔ `CPR_matplotlib/Circles` 的 `circle_mpl`）：

| 中文 | 英文（`*_mpl`） | 中文 | 英文（`*_mpl`） |
|---|---|---|---|
| `圆(半径=1)` | `circle_mpl(radius=1)` | `弧(r=1, 角1=45, 角2=135)` | `arc_mpl(r=1, angle1=45, angle2=135)` |
| `圆_填充` | `circle_fill_mpl` | `椭圆弧` | `oval_arc_mpl` |
| `同心圆` | `concentric_circles_mpl` | `花(主半径=R)` | `flower_mpl(R=…)` |
| `椭圆(a=2, b=1)` | `ellipse_mpl(a=2, b=1)` | `花_花瓣` | `flower_petal_mpl` |
| `多层花` | `flowers_mpl` | `椭圆花瓣` / `椭圆花` | `oval_petal_mpl` / `oval_flower_mpl` |
| `星(主半径=R)` | `star_mpl(R=…)` | `多层星` | `stars_mpl` |
| `n_点s` / `点阵` | `n_dots_mpl` / `n_dots_array_mpl` | `draw_点s` / `draw_点阵` | `draw_dots_mpl` / `draw_n_dots_array_mpl` |
| `连接` / `连接_全部` | `connect_mpl` / `connect_all_mpl` | `多重多边形` | `multi_polygon_mpl` |
| `万字符线` | `swastika_lines_mpl` | `对数螺旋(n, a, b, 周期)` | `logSpiral_mpl(n, a, b, cyc)` |
| `n螺旋` / `多头螺旋` | `nSpiral_mpl` / `nSpirals_mpl` | `菊花花瓣` / `菊花` | `calla_petal_mpl` / `calla_mpl` |
| `波(振幅, 频率, 相位)` | `wave_mpl(A, F, P)` | `波_等差` / `波_等比` | `wave_ari_mpl` / `wave_geo_mpl` |

枚举也翻译了：`方向='逆时针'/'顺时针'` ↔ `direction='ccw'/'cw'`，`模式='等差'/'等比'` ↔ `mode='arithmetic'/'geometric'`。

## 先讲：`画板` / `画布`

两者实现完全相同（`画布` 是同一段代码的复制，不是同一个对象），都返回 `(fig, ax)`：

```python
from cprdspy import 画板, 是, 否

fig, ax = 画板(长=5, 宽=4, 坐标等轴=是, 显示坐标轴=是, 背景颜色="#f7f7f7")
print(type(fig).__name__, type(ax).__name__)   # Figure Axes
print(fig.get_size_inches())                   # [5. 4.]  ← 长/宽是英寸，不是像素
```

| 参数 | 默认 | 含义 |
|---|---|---|
| `长=8, 宽=8` | 8 | `figsize`（英寸） |
| `坐标等轴=是` | `是` | `ax.set_aspect("equal")`；关掉圆形会变椭圆 |
| `显示坐标轴=否` | `否` | 是否 `plt.axis("off")`（注意它作用于**当前** axes） |
| `背景颜色='#fff'` | 白 | `fig.patch` 的底色，不是 `ax` 的底色 |

## 参数名速查表（最容易踩的一条）

**每个函数的半径参数名都不一样。** 写错的关键字不会报 `TypeError`，而是被 `**kwargs` 一路透传到
`matplotlib` 的 `Line2D.set()`，报 `Line2D.set() got an unexpected keyword argument '半经'`——
看到这个错，先回来查这张表：

| 函数 | 半径 | 圆心 | 角度开关 | `ax` |
|---|---|---|---|---|
| `圆(半径=1, …)` / `圆_填充` | `半径` | `圆心` | —（无角度参数） | 有 |
| `圆_p(圆心, 点, 颜色)` | 由两点算出 | `圆心` | — | 无 |
| `椭圆(a=2, b=1, …)` | `a` / `b` | `圆心` | `使用角度制` | **无**（传 `ax=` 会报错） |
| `椭圆_填充(a, b, …)` | `a` / `b` | `圆心` | `使用角度制` | 有 |
| `同心圆(半径=1, n=3, 参数=0.5, 模式=…)` | `半径` | `圆心` | — | 有 |
| `弧(r=1, 角1=45, 角2=135, …)` | `r` | `圆心` | `使用角度制` | 有 |
| `弧_点(点1, 点2, …)` | 由两点算出 | `圆心` | — | 有 |
| `椭圆弧(a=2, b=1, 角1, 角2, 旋转角=0)` | `a` / `b` | `圆心` | `使用角度制` | 有 |
| `花(主半径=1, r=1, n=4, N=12, …)` | `主半径` + `r` | `圆心` | `使用角度制` | 有 |
| `多层花(主半径, r, n, 公比, M, N)` | `主半径` + `r` | `圆心` | `使用角度制`（默认 `False`） | 有 |
| `星(主半径=1, r=1, n, N, …)` / `多层星(…, 公比, M)` | `主半径` + `r` | `圆心` | `使用角度制` | **有形参但内部没转发** |
| `波(振幅=1, 频率=3, 相位=12, 主半径=1)` | `主半径` | `圆心` | `使用角度制` | 有 |
| `点集` / `n_点s(n, 主半径, a, b, 形状)` / `点阵(n, m, 主半径, 层旋转, 方向)` | `主半径` | `圆心` | `使用角度制` | —（生成器） |
| `对数螺旋(n, a, b, 周期, 相位, 旋转)` | `a` / `b` + `n` | — | `使用角度制` | **无** |

## 函数一览与示例

### 圆（`圆.py`）

| 函数 | 作用 | 返回 |
|---|---|---|
| `圆(半径, 颜色, 透明度, 圆心, 点数, 线型, 线宽, …)` | 画圆（`ax.plot` 闭合折线） | `Line2D` |
| `圆_填充(…, 填充颜色, 填充透明度)` | 先 `fill` 再描边 | `None` |
| `圆_p(圆心, 点, 颜色='b')` | 由圆心 + 圆上一点定圆 | `None` |
| `椭圆(a=2, b=1, 旋转=0, 使用角度制=True, 圆心, 点数)` | 画椭圆（**没有 `ax` 形参**） | `None` |
| `椭圆_填充(…)` | 填充椭圆 | `None` |
| `同心圆(圆心, n, 半径, 参数=0.5, 模式='等差'/'等比', 方向)` | 同心圆环，半径按等差/等比排列 | `None` |
| `同心圆_填充` / `同心椭圆` / `同心椭圆_填充` | 同上，填充版 / 椭圆版 | `None` |

```python
import matplotlib.pyplot as plt
from cprdspy import 画板, 圆
from cprdspy.CPR_cn import 圆_填充, 椭圆_填充, 同心圆

fig, ax = 画板(6, 6)
圆(半径=2, 圆心=(-1, 0), 颜色="#0f0", 线宽=2, ax=ax)            # 返回 Line2D
圆_填充(半径=1, 圆心=(1.5, 0), 颜色="#08f", 填充颜色="#8cf", ax=ax)
椭圆_填充(a=2.5, b=1, 旋转=30, 圆心=(0, 2.2), ax=ax)            # 椭圆_填充 有 ax
同心圆(圆心=(0, 0), n=2, 半径=2, 参数=0.5, 模式="等比", ax=ax)
plt.show()
```

### 弧（`弧.py`）

| 函数 | 作用 | 返回 |
|---|---|---|
| `弧(r, 角1, 角2, 旋转, 圆心, 使用角度制, 方向='逆时针'/'顺时针', 绘图=True)` | 按角度画弧 | `None`；`绘图=False` 时返回 `(x, y)` |
| `弧_反(…)` | 顺时针画弧（同 `弧(方向='顺时针')`） | 同上 |
| `弧_点(点1, 点2, …)` / `弧_点_反` | 由弧上两点 + 圆心画弧 | 同上 |
| `椭圆弧(a, b, 角1, 角2, 旋转角=0, …)` | 椭圆参数角区间上的弧 | `None` |
| `弧_旋转(r, 角1, 角2, 旋转)` | 角 2 端固定圆心、整段绕原点转 | `None` |
| `弧_点_p` / `弧_点_p_反` / `弧_角度_p` / `弧_角度_p_反` | **只算坐标不画**（数据函数） | `(x, y)` 或 `[x, y]` |

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy import 画板, 弧
from cprdspy.CPR_cn import 椭圆弧, 弧_旋转, 弧_角度_p

fig, ax = 画板(6, 6)
弧(r=2, 角1=0, 角2=270, 圆心=(-1.5, 0), 颜色="#f80", ax=ax)
弧_旋转(r=1.5, 角1=0, 角2=90, 旋转=45, ax=ax)
椭圆弧(a=2, b=1, 角1=0, 角2=180, 圆心=(1.5, 0), ax=ax)

x, y = 弧_角度_p((0, 0), 1, 0, np.pi / 2)    # 数据函数吃弧度，返回 (x, y)
print(x.shape, round(float(x[-1]), 2), round(float(y[-1]), 2))   # (1000,) 0.0 1.0
plt.show()
```

### 花（`花.py`）与星（`星.py`）

| 函数 | 作用 | 返回 |
|---|---|---|
| `花(主半径=1, r=1, n=4, N=12, …)` | N 片圆花瓣（两段圆弧拼一片） | `None` |
| `花_填充(…)` / `花_花瓣(…)` / `花_花瓣_填充(…)` | 填充版 / 单片花瓣 | `None` |
| `多层花(主半径, r, n, 公比, M, N)` | M 层，每层按 `公比` 缩放 | `None` |
| `椭圆花瓣(a, b, d, 旋转)` / `椭圆花瓣_a` / `椭圆花瓣_填充` | 两椭圆相交出的花瓣（`d` 是两心距，`0≤d≤2b`） | `None` |
| `椭圆花(a, b, d, n, 旋转)` / `椭圆花_a` / `椭圆花_填充` / `椭圆花_a_填充` | 椭圆花瓣组成的花（**无 `ax` 形参**） | `None` |
| `旋转点(点, 角度)` | 把点绕原点转（弧度） | `(x, y)` |
| `星(主半径, r, n, N, 旋转)` | 星形 = `花` 在 `r == 主半径` 时的特例 | `None` |
| `多层星(…, 公比, M)` | 多层星 | `None` |

```python
import matplotlib.pyplot as plt
from cprdspy import 画板, 花, 星
from cprdspy.CPR_cn import 多层花, 多层星, 花_填充, 旋转点

fig, ax = 画板(6, 6)
花(主半径=2, r=2, n=5, N=6, ax=ax)                     # 圆花瓣
花_填充(主半径=2, r=1.5, n=6, N=6, 填充颜色="#fc8", 填充透明度=0.4, ax=ax)
多层花(主半径=1, r=1, n=4, N=8, 公比=1.4, M=2, ax=ax)
星(主半径=2, r=2, n=4, N=4, ax=ax)
多层星(主半径=1.2, r=1.2, n=3, N=3, 公比=1.5, M=3, ax=ax)
print(旋转点((1, 0), 3.141592653589793))               # (-1.0, 1.2e-16)
plt.show()
```

### 点（`点.py`）与线（`线.py`）

| 函数 | 作用 | 返回 |
|---|---|---|
| `点集(点坐标)` | 容器，支持 `+` 拼接 | `点集` |
| `n_点s(n, 主半径, a, b, p, q, 旋转, 形状='圆'/'椭圆'/'超椭圆')` | n 等分点 | `点集`（`(N,2)`） |
| `draw_点s(点s, 颜色, 大小, 颜色映射='索引'/'角度'/'半径'/'x'/'y', ax, 显示=True)` | 散点 | `PathCollection` |
| `点阵(n, m, 主半径, 方向='双向', 层旋转)` / `draw_点阵` | 多层正 n 边形点阵 | `点集` / `PathCollection` |
| `线集(线段列表=None)` | 线段容器，支持 `+` | `线集` |
| `连接(点s, 闭合=True)` / `连接_全部(点s)` | 顺序折线 / 全连接 | `线集` |
| `多重多边形(n, m, …)` | 每层一个闭合多边形 | `线集` |
| `梅塔特隆立方体(n, m)` | 多层圆上 n 等分点全连接 | `线集` |
| `水晶立方体(n, m, …)` | 点阵全连接图 | `线集` |
| `万字符(n, 主半径)` / `万字符线(n, 主半径)` | 卍字点 / 卍字线 | `点集` / `线集` |
| `draw_线(线s, 颜色, 颜色映射='索引'/'角度'/'长度'/'x'/'y', ax, 显示=True)` | 画线集 | `list[Line2D]` 或 `LineCollection` |
| `draw_多重多边形` / `draw_梅塔特隆立方体` / `draw_水晶立方体` / `draw_万字符` / `draw_万字符s` | 生成 + 画 | 同 `draw_线` |

```python
from cprdspy import 画板
from cprdspy.CPR_cn import n_点s, 连接, 连接_全部, draw_线, draw_点s

fig, ax = 画板(6, 6)
pts = n_点s(n=8, 主半径=2)
pts = pts + n_点s(n=8, 主半径=1)          # 点集支持 + 拼接，现在 16 个点
draw_线(连接(pts, 闭合=True), 颜色="#06f", 线宽=2, 显示=False, ax=ax)
draw_点s(pts, 大小=40, 颜色映射="半径", cmap="viridis", 显示=False, ax=ax)
print(len(pts), len(连接_全部(pts)))     # 16 120 = C(16,2)
print(type(draw_线(连接(pts), 显示=False, ax=ax)).__name__)   # list
```

### 螺旋（`螺旋.py`）

| 函数 | 作用 | 返回 |
|---|---|---|
| `对数螺旋(n, a, b, 周期, 相位, 旋转, 方向='双向'/'向内'/'向外', 使用角度制)` | 广义对数螺线 | `None` |
| `n螺旋(n, a, N, 周期, …)` / `多头螺旋(n, N, …)` / `菊花花瓣(n, a, 周期, …)` / `菊花(n, a, 周期, N, 颜色列表, …)` | N 条镜像螺线 / 多头螺线 / 马蹄莲花瓣 / 完整马蹄莲 | 不返回（四个函数当前版本都抛 `NameError`，见坑 5） |

```python
from cprdspy import 画板
from cprdspy.CPR_cn import 对数螺旋

fig, ax = 画板(6, 6)
对数螺旋(n=4, a=1, b=1, 周期=0.5, 相位=0, 颜色="#0a0", 线宽=2)
# 无 ax 形参：画在 plt.gca() 上，所以要先 画板() 再调用
```

### 波（`波.py`）

| 函数 | 作用 | 返回 |
|---|---|---|
| `波(振幅, 频率, 相位, 旋转, 模式='等比', 方向='双向', 主半径, …)` | 在半径 `主半径` 的圆上均匀放 `相位` 个圆心，每个圆心套 `频率` 圈同心圆 | `None` |
| `波_填充(…)` | 填充版 | `None` |
| `波_波(…)` / `波_波_填充(…)` | 波的波：在内层每个圆心上再放一轮波 | `None` |
| `波_等差(…)` / `波_等差_填充(…)` / `波_等比(…)` / `波_等比_填充(…)` | 圆的半径按等差 / 等比排列（固定模式的版本） | `None` |

```python
from cprdspy import 画板, 波
from cprdspy.CPR_cn import 波_等差

fig, ax = 画板(8, 8)
波(振幅=1, 频率=2, 相位=8, 主半径=2, 模式="等比", ax=ax)   # 相位=圆个数，别给 0
波_等差(振幅=0.3, 频率=2, 相位=6, 主半径=0.8, ax=ax)
```

## 组合示例

一张图里放三层：底纹用 `波`，主体用 `花`，外圈用 `点阵`。

```python
import matplotlib.pyplot as plt
from cprdspy import 画板, 花, 波, 星
from cprdspy.CPR_cn import 点阵, draw_点阵, 同心圆

fig, ax = 画板(7, 7)
同心圆(圆心=(0, 0), n=3, 半径=2, 参数=0.4, 模式="等比", 颜色="#ddd", 显示圆心=False, ax=ax)
波(振幅=0.15, 频率=2, 相位=10, 主半径=1.6, 颜色="#cfe8ff", 显示圆心=False, ax=ax)
花(主半径=1.4, r=1.4, n=5, N=10, 颜色="#e06", 线宽=1.2, ax=ax)
星(主半径=2.2, r=2.2, n=4, N=4, 颜色="#0a0", ax=ax)
draw_点阵(n=12, m=1, 主半径=2.4, 颜色="#333", 大小=8, 显示=False, ax=ax)
plt.show()
```

## 常见坑

1. **参数名写错报的是 `AttributeError` 不是 `TypeError`。** 未识别关键字会被透传到 `ax.plot`/`Line2D.set()`，
   错误信息形如 `Line2D.set() got an unexpected keyword argument '半经'`。记住三套半径名字：`圆/同心圆` 用 `半径`，`花/星/波/点` 用 `主半径`，`弧` 用 `r`。
2. **`椭圆()` 和 `椭圆花()` 系列没有 `ax` 形参。** `椭圆(a=2, b=1, ax=ax)` 会把 `ax` 塞进 `**kwargs`
   再传给 `plt.plot`，直接抛 `Line2D.set() got an unexpected keyword argument 'ax'`。
   要么改用 `椭圆_填充`/`椭圆花_填充`（有 `ax`），要么先 `plt.sca(ax)` 再调用。
   `对数螺旋` 同样是画在 `plt.gca()` 上。
3. **`星()` / `多层星()` 的 `ax=` 不生效。** 形参里有 `ax`，但内部调用 `花()` 时没转发，
   所以永远画在**当前** axes 上。先 `plt.sca(ax)`，或干脆用 `花()` 自己传 `ax`。
4. **`draw_点s` / `draw_线` 默认 `显示=True`，内部会调 `plt.show()`。** 一张图要叠多组时
   必须传 `显示=False`，否则每组都弹一次窗（脚本里还会阻塞）。它们的 `返回` 是
   `PathCollection` / `list[Line2D]`，不是 `None`。
5. **螺旋里的四个函数当前版本跑不了。** `n螺旋`、`多头螺旋`、`菊花花瓣`、`菊花` 的形参表里没有 `透明度`，
   函数体却引用了它，调用即 `NameError: name '透明度' is not defined`；暂时只用 `对数螺旋`。
6. **`花()` 要求 `r > 主半径 * sin(pi/n)`。** 小于这个值不是星形/花瓣形，函数会打印
   `r=…, a=…` 和 `r<a, 不能形成花瓣` 两行并返回 `None`（N 片花瓣就是 2N 行）。
7. **`波(相位=0)` 会 `ZeroDivisionError`。** `相位` 是圆心个数，循环里拿它做除数，必须 ≥ 1。
8. **数据函数吃弧度，绘图函数默认吃角度。** `弧_角度_p(圆心, 半径, 角1, 角2)`、`旋转点` 用的是弧度；
   而 `弧(…, 使用角度制=True)` 默认度数。数据函数也没有 `ax`/`颜色`，只返回坐标。
9. `多层花`/`多层星` 默认 `使用角度制=False`（与单层默认的 `True` 相反）；`画板` 的 `长/宽` 是英寸，`背景颜色` 只改 figure 底色。

## 相关文档

- [CPR_matplotlib](../CPR_matplotlib/README.md) — 英文版、同参数顺序
- [motion_rotor](../motion_rotor/README.md) — 同一批图形的“生成元 + 叠加”内核
- [仓库根 README](../../README.md) — 全部入口与依赖
