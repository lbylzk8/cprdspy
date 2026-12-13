# cprdspy/CPR_matplotlib/rotation — 任意图形的变换、旋转与叠层成花

> 顶层入口：`cprdspy.shape_petal_mpl` / `cprdspy.shape_flowers_mpl` / `cprdspy.Shape` …
> 子包：`cprdspy.CPR_matplotlib.rotation`
> 相关：[../README.md](../README.md) · [数学与设计](../../../docs/rotation-arbitrary-shape.md)

## 这个目录提供什么

Flowers 家族是"一族一个函数"：`oval_petal`、`flowers`、`petal_any` ……每个函数自带几何、
自带规整比值、画的时候直接落笔。换一种花瓣就要重推一遍公式。

`rotation` 换了组织方式：**把图形降维成点集，剩下全是纯变换**。

```
 source ──P1──►  Shape  ──P2──►  (N, K, 2)  ──P3──►  (M, N, K, 2)  ──render──►  Artist
        shape_petal      shape_orbit          shape_flowers        _draw
```

只有最后一步碰 matplotlib。所以"换花瓣"退化成"换 P1 的输入"，P2/P3 一行不改。

三组东西，可以只用一组：

1. **四个变换工具**（`shape_*`）：平移 / 旋转 / 对称 / 拉伸，作用在 `Shape` 上也作用在裸点集上；
2. **管线三段**（`shape_petal` → `shape_orbit` → `shape_flowers`）：任意图形 → 一片 → 一圈 → 一朵；
3. **底层点集工具**（`points.py`）：上面两层都由它们拼出来，也可以单独用。

## 30 秒跑通

```python
import matplotlib.pyplot as plt
import numpy as np

from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_petal

# 一条随手写的开放曲线：不对称的叶子上沿
t = np.linspace(0.0, np.pi, 600)
leaf = np.stack([t, 0.95 * np.sin(t) * (1.0 - 0.35 * np.cos(t))], axis=-1)

petal = shape_petal(leaf, symmetrize=True)          # 任意图形 → 单位花瓣
shape_flowers(petal, N=8, M=3, fill=True, alpha=0.5, color="#2a9d8f")

plt.gca().axis("off")
plt.show()                                          # 脚本里需要；notebook 可省
# plt.savefig("flower.png", dpi=200, bbox_inches="tight")
```

`shape_flowers` 内部已经调了 `ax.set_aspect("equal")`，不用自己再设。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy.CPR_matplotlib.rotation import shape_petal, shape_flowers` | **推荐**，最短路径 |
| `from cprdspy.CPR_matplotlib import shape_petal` | `CPR_matplotlib` 的扁平命名（同一份对象） |
| `from cprdspy import shape_petal_mpl, shape_flowers_mpl` | 顶层，matplotlib 家族统一带 `_mpl` 后缀 |
| `from cprdspy.CPR_matplotlib.rotation.shape import shape_petal` | 实现模块（需要避开同名时） |

> ⚠️ 顶层别名**全部**带 `_mpl`，唯一例外是数据类 `Shape`（`cprdspy.Shape`）：
> `shape_petal_mpl`、`as_shape_mpl`、`shape_translate_mpl`、`shape_rotate_mpl`、
> `shape_reflect_mpl`、`shape_scale_mpl`、`shape_orbit_mpl`、`shape_flowers_mpl`、
> `shape_reg_ratio_mpl`、`layer_scales_mpl`、`as_points_mpl`、`rotation_matrix_mpl`、
> `translate_points_mpl`、`rotate_points_mpl`、`reflect_points_mpl`、`scale_points_mpl`、
> `apply_matrix_mpl`、`signed_area_mpl`、`centroid_mpl`、`close_points_mpl`、
> `resample_points_mpl`、`boundary_radius_mpl`。

## 心智模型

### Shape：三个字段，三条不变量

| 字段 | 形状 | 含义 |
|---|---|---|
| `pts` | `(K, 2)` | 轮廓点，**逆时针**，**首尾不重复**（闭合由"末点连回首点"隐含） |
| `tip` | `(2,)` | 花瓣尖端；`normalize=True` 之后恒为 `(r_tip, 0)` |
| `r_tip` | `float` | 尖端到花心的距离，即 `ratio = R_tip / r_b` 里的 `R_tip` |

之所以是数据而不是"边算边画"：可断言（不画图也能测"瓣尖落弧误差"）、可批量
（M×N 片合成一个张量、一次 `add_collection`）、可填充（点集多边形直接交给 `PolyCollection`）。

### 角度约定分两层

| 层 | 默认 | 例子 |
|---|---|---|
| `shape_*` / `shape_orbit` / `shape_flowers` | **角度制**（与 Flowers 家族一致） | `shape_rotate(petal, 40)` = 40° |
| `points.py` 底层（`rotate_points` 等） | **弧度制**（与 numpy 一致） | `rotate_points(pts, np.pi / 2)` |

两层都有 `use_degree` 开关，显式传就不会错。`shape_petal` 的 `t_range` 永远是弧度。

## 函数一览

### 变换工具（`Shape` 进 `Shape` 出 / 点集进点集出）

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `shape_translate(obj, dx, dy)` | 平移 | `dx`、`dy` | 同类型 |
| `shape_rotate(obj, angle, center=(0,0), use_degree=True)` | 旋转（逆时针为正，默认绕原点） | `angle`、`center` | 同类型 |
| `shape_reflect(obj, axis="x")` | 对称（关于直线镜像） | `axis="x"/"y"/"origin"/角度`、`center` | 同类型 |
| `shape_scale(obj, sx, sy=None)` | 拉伸（`sy` 省略即等比） | `sx`、`sy`、`center` | 同类型 |

### 管线

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|
| `shape_petal(source, ...)` | P1：任意图形 → 规范化花瓣 | `n`、`t_range`、`center`、`tip`、`normalize`、`symmetrize`、`closed` | `Shape` |
| `as_shape(obj, n=None)` | 轻量包装：闭合去重 + 逆时针，**不**定心/归一化 | `n`（可选重采样）、`closed` | `Shape` |
| `shape_orbit(shape, N=6, ...)` | P2：绕原点均布 N 份 | `N`、`rotation`、`closed` | `(N, K, 2)` |
| `shape_flowers(shape, N=6, M=3, ...)` | P3：N 片 × M 层的整花 | 见下节 | `(M, N, K, 2)` |
| `shape_reg_ratio(shape, N=6, ...)` | 自动"咬合"层间比值 | `twist`、`offset`、`overlap` | `float` |
| `shape_from_move(draw, ...)` | 海龟命令画轮廓 → Shape（P1 的现成入口） | `n`、`stroke`、`closed` | `Shape` |
| `layer_scales(M, ratio, geometry="geo")` | 各层缩放系数 | `geometry="geo"/"lin"` | `(M,)` |

### 底层点集（`points.py`，默认弧度）

| 函数 | 作用 |
|---|---|
| `as_points(obj)` | 统一成 `(K, 2)`：接受数组、复数、`[(x,y), ...]`、单个点 |
| `translate_points` / `rotate_points` / `reflect_points` / `scale_points` | 四个仿射，都支持任意 `center` |
| `apply_matrix(pts, matrix, offset=(0,0))` | 通用仿射 `p @ M.T + o`，用于复合变换 |
| `rotation_matrix(angle)` | 2×2 逆时针旋转矩阵 |
| `signed_area(pts)` / `centroid(pts)` | 有符号面积（逆时针为正）/ 面积质心 |
| `close_points(pts)` / `resample_points(pts, n)` | 闭合去重 / 按弧长等距重采样 |

## 第一步：做一片花瓣

```python
shape_petal(source, *, n=1000, t_range=(0.0, 2 * np.pi), center="anchor",
            tip="auto", normalize=True, symmetrize=False) -> Shape
```

`source` 有三种写法，效果等价：

```python
# 1) 参数曲线 f(t) -> (x, y)，t 在 t_range 上采样
shape_petal(lambda t: np.stack([np.cos(t), 0.6 * np.sin(t)], -1),
            t_range=(0, np.pi), symmetrize=True)

# 2) 点集 (K,2)、复数数组、或 [(x, y), ...]
shape_petal(leaf_points)

# 3) 已经是 Shape：原样返回（函数幂等）
shape_petal(petal) is petal      # True
```

### 七个参数怎么定

| 参数 | 默认 | 什么时候改 |
|---|---|---|
| `n` | `1000` | 图形很细碎（齿轮、文字轮廓）调到 2000~4000 |
| `t_range` | `(0, 2π)` | 曲线只画一段时给区间（`source` 是点集时无效） |
| `center` | `"anchor"` | 见下表；**这是最容易踩的一个** |
| `tip` | `"auto"` | 胖花瓣会挑错尖，改传 `(x, y)` 或配合 `center="anchor"` |
| `normalize` | `True` | 想保留原尺度（比较多种花瓣的真实大小）时设 `False` |
| `symmetrize` | `False` | 输入是**开放**曲线（叶子、摆线、贝塞尔）时设 `True` |
| `closed` | `True` | 想保留曲线开口、画成风车/扇叶时设 `False`（见下一节） |

### `center` 的四种取值

| 取值 | 花心放在 | 适合 |
|---|---|---|
| `"anchor"` | 原坐标原点（不平移） | 图形已经"基点在手心"；配合 P3 的 `offset=0` 得到放射状花瓣 |
| `"bbox"` | 包围盒中心 | 闭合团块；花瓣会跨过花心（星形） |
| `"centroid"` | 面积质心 | 同上，但对非均匀形状更"稳" |
| `(x, y)` | 你指定的点 | 精确控制，例如"以花瓣基点为花心" |

### 三个坑

1. **`tip="auto"` 对胖花瓣会挑错**。它取离花心最远的点；花瓣又宽又圆时最远的可能是侧面鼓包。
   处理：`center="anchor"`，或显式 `tip=(x, y)`。
2. **`center="bbox"` 会把基点推到花心另一侧**，于是每片花瓣都横穿花心（星形）。想要
   "花瓣从中心向外张开"，用 `"anchor"` 或给 P3 一个正的 `offset`。
3. **别对已闭合曲线用 `symmetrize`**。首尾重合时弦退化，函数直接抛 `ValueError` 而不是猜。

### `symmetrize` 在做什么

把开放曲线关于**首尾连线**镜像成闭合花瓣：

$$
p \;\mapsto\; p_0 + 2\,\mathrm{proj}_u(p - p_0) - (p - p_0),\qquad u=\frac{p_n-p_0}{\lVert p_n-p_0\rVert}
$$

首尾点天然不动，所以自动闭合、自动对称。一条摆线拱、一段贝塞尔、一条螺线，镜像之后
就是一片对称花瓣——这是"任意图形"能好看的关键。

## 第二步：四个变换工具

```python
petal2 = shape_translate(petal, 0.2, -0.5)   # 平移
petal3 = shape_rotate(petal, 40)              # 旋转 40°（默认绕原点）
petal4 = shape_reflect(petal, "y")            # 关于 y 轴镜像
petal5 = shape_scale(petal, 0.6, 1.5)         # 拉伸：x 压 0.6、y 拉 1.5
```

统一形式是 $p \mapsto p\,M^\top + o$：

| 工具 | 矩阵 `M` |
|---|---|
| 平移 | $I$，`o = (δx, δy)` |
| 旋转 $\theta$ | $\begin{pmatrix}\cos\theta & -\sin\theta\\ \sin\theta & \cos\theta\end{pmatrix}$ |
| 关于方向角 $\alpha$ 的直线镜像 | $\begin{pmatrix}\cos 2\alpha & \sin 2\alpha\\ \sin 2\alpha & -\cos 2\alpha\end{pmatrix}$ |
| 拉伸 | $\mathrm{diag}(s_x, s_y)$ |

三个要点：

- **多态**：`Shape` 进 `Shape` 出（连带更新 `tip` / `r_tip`），点集进点集出。
  `shape_rotate(petal.pts, 90)` 返回 `np.ndarray`，不经过 `Shape`。
- **镜像会自动翻回逆时针**。镜面与负缩放会翻转轮廓走向，不翻回来填充会自消、面积断言变负。
  所以 `shape_reflect(shape_reflect(s, "x"), "x")` 与 `s` 等价。
- **想绕别的点转**：`shape_rotate(petal, 30, center=(1, 0))`。不过一般来说，
  先把花心放到原点（`shape_petal` 的 `center`）再绕原点转，比事后补平移可靠。

`shape_reflect` 的四种轴：

```python
shape_reflect(petal, "x")      # 关于水平轴：y ↦ −y
shape_reflect(petal, "y")      # 关于竖直轴：x ↦ −x
shape_reflect(petal, "origin") # 中心对称：p ↦ −p（等价 180° 旋转）
shape_reflect(petal, 30)       # 关于过原点、方向角 30° 的直线
```

## 第三步：转一圈（P2）

```python
ring = shape_orbit(petal, N=8)              # (8, K, 2)
ring = shape_orbit(petal, N=8, rotation=22.5)  # 整体再转 22.5°（错开半瓣）
```

$P_i = R(i\cdot 2\pi/N + \theta_0)\,P$。因为 $N\cdot(2\pi/N)=2\pi$，轨道天然闭合、不重不漏；
`N=1` 就是恒等。第 `i` 片与第 `0` 片满足 `ring[i] == R(i·2π/N)·ring[0]`（可直接断言）。

`shape_orbit` **不画图**，只给张量。要画：

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
for pts in shape_orbit(petal, N=8):
    ax.plot(*pts.T, color="#2a9d8f", lw=1.1)
ax.set_aspect("equal")
ax.axis("off")
```

## 第四步：叠层成花（P3）

```python
shape_flowers(shape, N=6, M=3, *, ratio=None, twist=None, rotation=0.0,
              offset=0.0, overlap=0.0, geometry="geo", use_degree=True,
              color="#0f0", alpha=1.0, fill=False, linewidth=1.0,
              center=(0.0, 0.0), ax=None, plot=True) -> (M, N, K, 2)
```

$$
P_{ij} = s_j\, R\!\left(\theta_0 + i\frac{2\pi}{N} + j\,\delta\right)\left(P + o\,\hat{x}\right)
$$

| 参数 | 默认 | 说明 |
|---|---|---|
| `N` | `6` | 每层瓣数 |
| `M` | `3` | 层数。`M=1` 就是 `shape_orbit` 加绘制 |
| `ratio` | `None` | **`None` = 自动算"咬合"值**（本层瓣尖正好落在上一层相邻花瓣边界上）；给数字则手动。`M=1` 时没有层间关系，自动跳过（不会去打射线） |
| `twist` | `π/N` | 层间错位角（弧度）。`0` 时层与层完全对齐，自动 ratio 会退化成 1 |
| `rotation` | `0` | 整体起始角（默认角度制） |
| `offset` | `0` | 沿花瓣轴的径向平移，见下表 |
| `overlap` | `0` | 只影响自动 ratio：`ratio × (1−overlap)`，正值更密、负值留缝 |
| `geometry` | `"geo"` | `"geo"` 等比层距 $s_j=\rho^j$；`"lin"` 等差 $1+(\rho-1)j$ |
| `closed` | `True` | 只在传裸点集时生效；`False` = 按开放曲线画（风车/扇面） |
| `color` | `"#0f0"` | 单色 / 长度 `M`（逐层）/ 长度 `M*N`（逐片） |
| `alpha` | `1.0` | 透明度（`fill=True` 时通常配 0.4~0.6） |
| `fill` | `False` | `False` 描边（`LineCollection`），`True` 填充（`PolyCollection`） |
| `linewidth` | `1.0` | 线宽 |
| `center` | `(0, 0)` | 整朵花的平移 |
| `ax` | `None` | 目标坐标轴，`None` 用 `plt.gca()` |
| `plot` | `True` | `False` 只算不画（返回值一样） |

### `offset`：一个旋钮覆盖三种挂载

旧代码里星形 / 放射 / 中心汇聚是三套函数（`oval_flowers` / `_a` / `_c`），差别其实只是
"花瓣沿轴的平移量"。归一化之后它就是 `offset`：

| 挂载 | `offset` | 看图 |
|---|---|---|
| 星形（花瓣跨过花心） | `0` | 花瓣在中心互相穿越 |
| 放射（中心留空） | `a/x0`（椭圆透镜，`x0` 为半长） | 花瓣像光芒向外张 |
| 中心汇聚（内尖在原点） | `1` | 花瓣在中心汇成一点 |

> `offset` 会吃掉"角预算"：花瓣越瘦、基部越尖，能推出去的余地越小。上面那条叶子曲线
> 基部是个尖点，`offset` 超过 0.1 射线就从花瓣下缘的缝里穿过去了，`shape_reg_ratio`
> 会直接抛 `ValueError`。想用大 `offset`，花瓣要胖、基部要宽（椭圆透镜可以到 0.8 以上）。

### 自动 ratio 在算什么

$\rho = R_{tip} / r_b(\theta_{tip}-\delta)$，其中 $r_b$ 是边界在 $\theta_{tip}-\delta$ 方向上
离花心的距离——"解方程"变成"打一条射线"，所以对**任意**轮廓都成立，不用重推公式。
射线打不到花瓣（`twist` 太大、`offset` 太大）时抛 `ValueError`，不会给你一个凭空的数。

想知道某个组合的比值，先问一次：

```python
from cprdspy.CPR_matplotlib.rotation import shape_reg_ratio

shape_reg_ratio(petal, N=8)                       # 例如 1.309
shape_reg_ratio(petal, N=8, overlap=0.1)          # 1.178，压深 10%
shape_reg_ratio(petal, N=8, twist=np.pi / 6)      # 换个层间错位角（默认是 π/N）
```

挂了 `offset` 之后要先确认射线还打得到花瓣——打不到会抛 `ValueError`（见上面那条提示）。

## 开放曲线：不闭合的曲线怎么画

一条螺旋、一段摆线、一条贝塞尔，本身是**开口**的。两种画法，取决于你要它当花瓣还是当叶脉：

| 你要的效果 | 做法 | 结果 |
|---|---|---|
| 一片对称花瓣 | `shape_petal(curve, symmetrize=True)` | 关于弦镜像成闭合 → 正常的花 |
| 风车 / 扇叶 / 卷须 | `shape_petal(curve, closed=False)` | 保留开口 → 旋转一圈是风车 |

```python
t = np.linspace(0.0, 4.0, 1500)
r = 0.18 + 0.22 * t
coil = np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)   # 开放螺旋

pinwheel = shape_petal(coil, closed=False)      # Shape.closed == False
shape_flowers(pinwheel, N=6, M=1, color="#f4a261", linewidth=1.4)

petal = shape_petal(coil, symmetrize=True)      # 同一条曲线，镜像成花瓣
shape_flowers(petal, N=6, M=2, color="#2a9d8f")
```

![开放曲线的两种画法](../../../docs/images/rotation/fig7-open-curve.png)

`closed=False` 之后只有三处行为变化：

| | `closed=True`（默认） | `closed=False` |
|---|---|---|
| 轮廓 | 多边形，末点连回首点 | 折线，**不画那条弦** |
| `tip="auto"` | 离花心最远的点 | 较远的那个**端点** |
| 逆时针约束 | 有（否则填充自消） | 无（反转会调换起点与终点） |

四个注意事项：

- `Shape.closed` 会跟着 `shape_translate` / `shape_rotate` / `shape_reflect` / `shape_scale`
  一起传下去，不会在某一环被悄悄闭合；
- `shape_orbit(..., closed=False)` / `shape_flowers(..., closed=False)` 只在传**裸点集**时生效，
  传 `Shape` 时以 Shape 自己的 `closed` 为准；
- `fill=True` 对开放曲线会沿首尾连线自动闭合成扇面——这是 matplotlib 的默认行为，
  正好是风车叶片的样子；
- `symmetrize=True` 与 `closed=False` 互斥，同时传会直接抛 `ValueError`（前者存在的意义就是闭合）。

## 和海龟绘图（Move）配合

`cprdspy.CPR_matplotlib.Move` 的坐标本来就是数学坐标（y 向上），和 rotation 完全一致，
差的只是最后一步：它把轨迹画到画布上，rotation 要一串点。`shape_from_move` 补的就是这一步——
你只写"一片花瓣怎么画"：

```python
from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_from_move


def leaf(m):                      # m 就是海龟：forward / left / circle / goto ...
    m.forward(100)
    m.left(90)
    m.circle(30, 160)
    m.forward(40)


petal = shape_from_move(leaf, n=800)      # 画 → Shape（默认闭合、归一化）
shape_flowers(petal, N=8, M=3, fill=True, alpha=0.5, color="#2a9d8f")
```

| 参数 | 说明 |
|---|---|
| `draw` | 回调 `draw(m)`，`m` 是海龟对象 |
| `n` | 重采样点数，默认 900 |
| `stroke` | 用第几笔；`None`（默认）= 自动取**最长的一笔**，画辅助线时不用数下标 |
| `closed` | 默认 `True`——海龟一笔通常不回到起点，闭合了才是花瓣；要风车传 `False` |
| `center` / `tip` / `normalize` / `symmetrize` | 原样透传给 `shape_petal` |
| `move_class` | 用哪份 Move 实现：默认 `CPR_matplotlib.Move`（matplotlib 专用，顶层名 `cprdspy.Move_mpl`）；传 `cprdspy.move.Move` 就切到三后端那套（见 [move/README.md](../../move/README.md)） |

为什么不直接 `begin_poly()/get_poly()`：它会把**抬笔跳转**也记成一个顶点
（`penup(); goto(80, 80)` 之后多边形里多出 `(80, 80)`），旋转出来就是一条凭空多出的直线。
桥接在 `_goto` 处按落笔/抬笔分段，多笔画图也不会串味。

只要几何、不要那次绘制：默认用临时画布、画完即销毁，不会在你的图上留痕；
想把过程画到自己的坐标轴上就传 `ax=fig.axes[0]`。也可以只取笔画自己画：

```python
from cprdspy.CPR_matplotlib.rotation import move_strokes

for pts in move_strokes(leaf):     # list[np.ndarray]，一笔一项，形状 (k, 2)
    print(pts.shape)
```

## 常用配方

### 1. 三种挂载并排看

瘦花瓣推不远，所以这里换成文档里的椭圆透镜（胖、基部宽）：

```python
import numpy as np
from cprdspy.CPR_matplotlib.Flowers.flower import oval_petal_beta
from cprdspy.CPR_matplotlib.rotation import shape_reg_ratio


def lens(a=2.0, b=1.0, d=0.5, m=1000):
    """椭圆透镜：两个全等椭圆之交（文档 §4.5）。"""
    beta = oval_petal_beta(b, d)
    tu = np.linspace(np.pi / 2 - beta, np.pi / 2 + beta, m)
    td = np.linspace(3 * np.pi / 2 - beta, 3 * np.pi / 2 + beta, m)
    up = np.stack([a * np.cos(tu), b * np.sin(tu) - d / 2], axis=-1)
    dn = np.stack([a * np.cos(td), b * np.sin(td) + d / 2], axis=-1)
    return np.vstack([up, dn[::-1]])


oval = shape_petal(lens(), n=1200)

fig, axes = plt.subplots(1, 3, figsize=(13, 4.4))
for ax, offset in zip(axes, (0.0, 0.3, 0.6)):
    shape_flowers(oval, N=6, M=2, offset=offset, ax=ax)
    ax.set_title(f"offset={offset}  ratio={shape_reg_ratio(oval, 6, offset=offset):.3f}")
plt.show()
```

### 2. 手动 ratio（不用自动）

```python
shape_flowers(petal, N=6, M=4, ratio=1.45)          # 层距固定，不一定咬合
shape_flowers(petal, N=6, M=4, ratio=1.45, geometry="lin")   # 环距均匀
```

### 3. 填充 + 逐层配色

```python
palette = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"]
shape_flowers(petal, N=8, M=4, fill=True, alpha=0.55, color=palette[:4])
```

### 4. 只算不画：自己画一个螺旋

```python
import numpy as np

fig, ax = plt.subplots()
for j, s in enumerate(np.linspace(0.3, 1.8, 9)):
    for pts in shape_orbit(shape_scale(petal, s), N=8, rotation=j * 9):
        ax.plot(*pts.T, color="#2a9d8f", lw=0.9, alpha=0.35 + 0.06 * j)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

### 5. 非相似的层：每层压扁再叠

```python
from cprdspy.CPR_matplotlib.rotation import layer_scales

fig, ax = plt.subplots()
for s in layer_scales(M=4, ratio=1.55):
    for pts in shape_orbit(shape_scale(petal, s, s * 0.72), N=10):
        ax.plot(*pts.T, color="#457b9d", lw=1.0)
ax.set_aspect("equal")
ax.axis("off")
plt.show()
```

## 常见错误

| 现象 | 原因 | 处理 |
|---|---|---|
| 每片花瓣都横穿花心 | `center="bbox"`/`"centroid"` 把基点推到了另一侧 | 星形用 `"anchor"`；或给正 `offset` |
| 旋转出来的曲线多出一条直边 | 开放曲线被当成多边形补了弦 | `shape_petal(curve, closed=False)` |
| 尖端指向侧面鼓包 | `tip="auto"` 取最远点，胖花瓣会挑错 | `center="anchor"` 或显式 `tip=(x, y)` |
| `ratio` 大得离谱、像万花尺 | 花瓣太瘦，$r_b$ 很小 | `geometry="lin"`、加大 `offset`、或把花瓣画胖 |
| `ValueError: 射线打不到花瓣` | `twist` 太大 / `offset` 太大 | 减小 `twist`、增大 `N`、调 `offset` |
| 填充一片空白 | 轮廓顺时针，路径自消 | 交给 `Shape`；或检查 `signed_area(pts) > 0` |
| 花被压扁 | 纵横比不是 1:1 | `ax.set_aspect("equal")`（`shape_flowers` 已设） |
| `TypeError: 点集必须是 (K, 2)` | 传了 `(2, K)` | 用 `.T` 转置，或改用 `[(x, y), ...]` |

## 相关文件

| 位置 | 内容 |
|---|---|
| [../../../docs/rotation-arbitrary-shape.md](../../../docs/rotation-arbitrary-shape.md) | 数学推导、三种挂载的闭式对照、设计取舍 |
| [../../../docs/flower-petal-mathematics.md](../../../docs/flower-petal-mathematics.md) | 椭圆族闭式（本目录的数值基准） |
| [../../../tests/test_rotation.py](../../../tests/test_rotation.py) | 64 条回归：变换代数、Shape 不变量、轨道闭合、开放曲线、海龟桥接、比值对齐闭式 |
| [../../../tools/gen_rotation_figs.py](../../../tools/gen_rotation_figs.py) | 生成 `docs/images/rotation/` 的七张配图 |
| [../../../notebooks/rotation_flower_gallery.ipynb](../../../notebooks/rotation_flower_gallery.ipynb) | 可执行教程 notebook（已内嵌输出） |
