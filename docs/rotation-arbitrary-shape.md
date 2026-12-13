# 任意图形 → 花瓣 → 花：`rotation` 包的几何

> 前置阅读：[`flower-petal-mathematics.md`](flower-petal-mathematics.md) 给了椭圆族的闭式解，
> [`flower-generalization-map.md`](flower-generalization-map.md) 给了 P1/P2/P3 的骨架。
> 本篇是那个骨架的落地实现：`cprdspy/CPR_matplotlib/rotation/`。

## 0. 它和 Flowers 家族是什么关系

Flowers 家族是"一族一个函数"：`oval_petal`、`flowers`、`petal_any`……每个函数自带几何、
自带规整比值（`oval_reg_ratio` 解一个二次方程），画的时候直接落笔。好处是开箱即用；
代价是**换一种花瓣就要重推一遍公式、重写一遍画法**，三角形挂载、填充、层数这些维度
只能靠再乘一个函数来覆盖。

`rotation` 换掉了组织方式：把"图形"降维成点集，剩下全是纯变换。

```
 source ──P1──►  Shape  ──P2──►  (N, K, 2)  ──P3──►  (M, N, K, 2)  ──render──►  Artist
        shape_petal      shape_orbit          shape_flowers        _draw
```

只有最后一步碰 matplotlib。于是"换花瓣"退化成"换 P1 的输入"，P2/P3 一行不改。

## 1. 数据契约

`Shape` 只有三个字段，但带三条不变量：

| 字段 | 形状 | 含义 |
| --- | --- | --- |
| `pts` | `(K, 2)` | 轮廓点，**逆时针**，**首尾不重复**（闭合由"末点连回首点"隐含） |
| `tip` | `(2,)` | 花瓣尖端；`shape_petal(..., normalize=True)` 之后恒为 `(r_tip, 0)` |
| `r_tip` | `float` | 尖端到花心的距离，即 `ratio = R_tip / r_b` 里的 `R_tip` |

为什么必须是数据而不是"边算边画"：

1. **可断言**——"瓣尖落弧误差 < 5e-3"能在不画图的情况下测；
2. **可批量**——M×N 片花瓣合成一个 `(M*N, K, 2)` 张量，一次 `add_collection`；
3. **可填充**——点集多边形填色没有几何门槛，不需要像 `*_fill` 那样再维护一套弧。

`pts` 一律是 `(K, 2)` 的行向量集合；`(K,)` 复数、`[(x, y), ...]` 由 `as_points` 统一。
角度约定分两层：`shape_*` / P2 / P3 **默认角度制**（跟 Flowers 家族一致），
`points.py` 的底层函数**默认弧度**（跟 numpy 一致），两者都有 `use_degree` 开关。

## 2. 四个变换工具

平面仿射的统一写法是 `p ↦ p @ M.T + o`，四个工具只是 `M`、`o` 的不同特例：

| 工具 | 矩阵 `M` | 平移 `o` |
| --- | --- | --- |
| `translate_points` | $I$ | $(d_x, d_y)$ |
| `rotate_points`（绕 $c$） | $\begin{pmatrix}\cos\theta & -\sin\theta\\ \sin\theta & \cos\theta\end{pmatrix}$ | $c - Rc$ |
| `reflect_points`（关于方向角 $\alpha$ 的直线） | $\begin{pmatrix}\cos 2\alpha & \sin 2\alpha\\ \sin 2\alpha & -\cos 2\alpha\end{pmatrix}$ | 同上的枢轴公式 |
| `scale_points`（拉伸） | $\mathrm{diag}(s_x, s_y)$ | 同上的枢轴公式 |

```python
from cprdspy.CPR_matplotlib.rotation import (
    shape_petal, shape_translate, shape_rotate, shape_reflect, shape_scale,
)

petal = shape_petal(leaf_curve, t_range=(0, np.pi), symmetrize=True)

shape_translate(petal, 0, 1)     # 平移
shape_rotate(petal, 40)          # 旋转 40°（逆时针为正，默认绕原点）
shape_reflect(petal, "y")        # 对称：'x' / 'y' / 'origin' / 任意角度直线
shape_scale(petal, 0.55, 1.6)    # 拉伸（sy 省略即等比缩放）
```

两个设计点：

- **多态而非两套 API**。`shape_*` 吃 `Shape` 就还 `Shape`（连带更新 `tip` / `r_tip`），
  吃点集就还点集。想"改一下再喂给 P3"和"只想动一下数组"都不需要换函数。
- **镜像要翻回逆时针**。镜面与负缩放会翻转轮廓走向，若不翻回来，填充会自消、面积断言变负。
  `_map_shape` 统一处理，所以 `shape_reflect(shape_reflect(s, "x"), "x") == s`。

旋转中心默认原点，这不是偷懒：`Shape` 已经把花心放在原点，所以 P2/P3 里永远不出现
`T(c)·R·T(−c)` 这种隐式平移，也就不会出现"绕原点转了、图形却整体跑偏"。

![四个变换工具](images/rotation/fig1-transforms.png)

## 3. P1：把任意图形规范成一片花瓣

`shape_petal` 是整条管线里唯一"有歧义"的一步，因为它要回答"中心在哪、尖在哪"。
顺序不能乱：

| 步骤 | 做什么 | 不做的后果 |
| --- | --- | --- |
| ① 采样 | 可调用对象按 `t_range` 采 `max(n, 2001)` 个点 | 参数曲线的点距不均，尖端发虚 |
| ② 对称闭合 | `symmetrize=True` 时关于**首尾连线**镜像 | 开放曲线绕原点复制是一团乱线 |
| ③ 闭合去重 | 去掉重复的末点与连续重复点 | 填充出现零长边、面积算错 |
| ④ 弧长重采样 | 按累积弦长等距取 `n` 点 | 变化快的段落点稀疏，求交与残差都失准 |
| ⑤ 定心 | `anchor` / `bbox` / `centroid` / `(x, y)` | "中心"歧义会被静默地替你决定 |
| ⑥ 定轴 + 单位化 | 尖端转到 $+x$，再缩放到 $r_{tip}=1$ | `ratio` 里混进尺度，跨花瓣不可比 |

第 ② 步值得单说。一条摆线、一段贝塞尔、一条螺线本身是开放曲线，直接绕原点复制只会
得到一堆互不相干的弧；关于弦所在直线镜像之后才成为闭合花瓣：

$$
p \;\mapsto\; p_0 + 2\,\mathrm{proj}_u(p-p_0) - (p-p_0),\qquad u=\frac{p_{n}-p_0}{\lVert p_n-p_0\rVert}
$$

首尾点天然不动，所以镜像后自动闭合、自动对称。

![规范化的三步](images/rotation/fig2-normalize.png)

第 ⑥ 步的归一化是**尺度无关**的：`r_tip` 与 `r_b` 同比例变化，`ratio` 不变。
这也是为什么能放心用"单位花瓣"讨论比值。

### 三个坑

1. **`tip="auto"` 对"胖花瓣"会挑错**。它取离花心最远的点；花瓣又宽又圆时，
   最远的可能是侧面鼓包而不是尖。这时把 `center` 设成 `"anchor"`（让尖端自己在原点远处）
   或者显式传 `tip=(x, y)`。
2. **`center="bbox"` 不是万能**。包围盒中心对"花瓣从基点长出"的图形会把基点推到花心另一侧，
   于是每片花瓣都会横穿花心。星形挂载要的是花瓣跨过花心，放射挂载要的是基点在外——
   这正是 P3 的 `offset` 要补的那一刀。
3. **不要对已闭合曲线用 `symmetrize`**。首尾重合时弦退化，函数会直接报错而不是猜。

### 3.4 开放曲线：`closed=False`

默认 P1 把输入当**闭合轮廓**（末点连回首点）。对一条本来就不闭合的曲线——螺旋、卷须、
摆线、一段贝塞尔——这会凭空补一条弦，旋转出来是一堆扇形加弦。

`closed=False` 保留开口：

```python
coil = spiral(t)                                   # 一条开放螺旋
open_petal = shape_petal(coil, closed=False)       # Shape.closed is False
shape_flowers(open_petal, N=6, M=1)                # 风车：不补弦
```

与默认行为的差异只有三处：

| | `closed=True`（默认） | `closed=False` |
| --- | --- | --- |
| 轮廓 | 多边形，末点连回首点 | 折线，**不连线** |
| `tip="auto"` | 离花心最远的点 | 较远的那个**端点** |
| 逆时针约束 | 有（否则填充自消） | 无（反转会调换起点与终点） |

四个要点：

- `Shape.closed` 会被四个变换工具原样带下去（`shape_reflect` 也不会把起点终点对调）；
- `shape_orbit` / `shape_flowers` 的 `closed` 参数**只在传裸点集时生效**，传 `Shape` 时以
  Shape 自己的 `closed` 为准；
- `fill=True` 时 matplotlib 会沿首尾连线自动闭合，正好画成扇面/风叶；
- `symmetrize=True` 与 `closed=False` 互斥——前者存在的意义就是把曲线闭合。

![开放曲线](images/rotation/fig7-open-curve.png)

一句话：**想当花瓣就镜像闭合（`symmetrize=True`），想保留开口就 `closed=False`。**

### 3.5 从海龟轨迹进来

`cprdspy.CPR_matplotlib.Move` 画出来的轨迹本身就是数学坐标（y 向上），
`shape_from_move` 把它接成 P1 的输入：

```python
petal = shape_from_move(lambda m: (m.forward(100), m.left(90),
                                   m.circle(30, 160), m.forward(40)), n=800)
```

为什么不用公开的 `begin_poly()/get_poly()`：它把**抬笔跳转**也记成一个顶点——实测
`begin_poly(); penup(); goto(80, 80); pendown(); forward(30); end_poly()` 得到
`[(0,0), (80,80), (110,80)]`，多出来的 `(80,80)` 旋转后是一条凭空出现的直线。
桥接用一个极薄的 `Move` 子类在 `_goto` 处按落笔/抬笔分段，`move_strokes` 返回
`list[(k, 2)]`，不足两点的空笔自动丢掉。

## 4. P2：轨道

$$
P_i = R\!\left(i\frac{2\pi}{N} + \theta_0\right) P,\qquad i=0,\dots,N-1
$$

因为 `N·(2π/N)=2π`，轨道天然闭合、不重不漏；`N=1` 就是恒等。
返回 `(N, K, 2)` 的纯张量，不碰 `ax`——想画就交给 P3（`M=1`）。

![轨道](images/rotation/fig3-orbit.png)

`twist`（层间错位角）刻意**不**在这里出现：P2 只负责"一圈均布"这一件事。

## 5. P3：叠层，以及"咬合"的比值

$$
P_{ij} = s_j\, R\!\left(\theta_0 + i\frac{2\pi}{N} + j\delta\right) \left(P + o\,\hat{x}\right)
$$

其中 $s_j=\rho^{j}$（`geometry="geo"`）或 $1+(\rho-1)j$（`geometry="lin"`），
$\delta$ 默认半步 $\pi/N$，$o$ 是径向平移 `offset`。

### 5.1 为什么不解方程

文档 §5.4 里，星形 / 放射 / 中心三种模式的规整比值各是一个二次方程的根——它们依赖
"花瓣是椭圆透镜"这个闭式。换成超椭圆、心形、摆线拱，就得重推一遍。

换成只依赖**边界点集**的提法即可。设本层瓣尖 $T$（$|T|=R_{tip}$），上一层是本层放大
$\rho$ 倍、多转 $\delta$ 的同一片花瓣。要求瓣尖恰好落在上一层边界上：

$$
T \in \rho\, R(\delta)\,\partial P
\;\Longleftrightarrow\;
\frac{R(-\delta)\,T}{\rho} \in \partial P
\;\Longleftrightarrow\;
\frac{R_{tip}}{\rho} = r_b(\theta_{tip}-\delta)
$$

右边那个点方向固定是 $\theta_{tip}-\delta$、长度是 $R_{tip}/\rho$，所以只要量出边界在该方向上
离花心多远 $r_b$，立刻有

$$
\boxed{\;\rho = \frac{R_{tip}}{r_b(\theta_{tip}-\delta)}\;}
$$

"解方程"变成"打一条射线"。$p=q=2$ 时与 `oval_reg_ratio` 逐位一致，误差只来自点集离散化。

### 5.2 取哪一个交点

`boundary_radius` 取**最远**的交点，不是最近的。原因是同一个公式要覆盖两种挂载：
花瓣跨过花心时（星形）射线只穿出一次，最近=最远；花瓣整体在外侧时（放射）射线先入后出，
取远侧穿出点正好是旧文里的"大根"。实现用射线-线段求交，因此也**不要求轮廓关于原点星形**，
凹瓣、C 形、自相交都能算：

$$
a + t\,e = r\,d \;\Longrightarrow\; t = -\frac{\mathrm{cross}(a,d)}{\mathrm{cross}(e,d)},\quad r=(a+te)\cdot d
$$

### 5.3 一个 `offset` 覆盖三种挂载

旧代码里星形 / 放射 / 中心是三套函数，差别其实只是"花瓣沿轴的平移量"。归一化之后：

| 挂载 | `offset` | 旧函数 | `(a,b,d,N)=(2,1,0.5,6)` |
| --- | --- | --- | --- |
| 星形（花瓣跨过花心） | `0` | `oval_reg_ratio(..., rot_by_center=True)` | 1.606055 / 闭式 1.606037 |
| 放射（中心留空） | `a/x0` | `oval_reg_ratio(..., rot_by_center=False)` | 3.032874 / 闭式 3.032740 |
| 中心汇聚（内尖在原点） | `1` | `oval_reg_ratio_c(...)` | 2.879115 / 闭式 2.879111 |

其中 $x_0=a\sin\beta$ 是花瓣半长。三行都在 `tests/test_rotation.py` 里作为回归断言，
容差 `1e-3`（纯离散化误差）。

![三种挂载](images/rotation/fig4-mounts.png)

### 5.4 存在性

射线打不到花瓣时，"咬合"在几何上不存在，函数抛 `ValueError` 而不是返回一个凭空的数。
典型的两种触发：`twist` 太大（$\delta$ 超过花瓣张角的一半）、`offset` 太大（花瓣被推到
射线扫不到的外圈）。这与旧文里放射模式的 `a tanδ ≤ 4b²−d² / 4d` 是同一条边界的不同写法。

### 5.5 三个"好看"旋钮

| 旋钮 | 作用 | 什么时候用 |
| --- | --- | --- |
| `overlap` | `ratio × (1−overlap)` | 正值压得更深、负值留缝 |
| `geometry` | `"geo"` 等比层距 / `"lin"` 等差层距 | `ratio` 大（瘦花瓣）时用 `"lin"` |
| `offset` | 星形 → 放射 → 中心汇聚 | 换整朵花的构图 |

`M` 与 `ratio` 是耦合的：总外径约 $R_{tip}\rho^{M-1}$。想"铺满画布"就反解
$\rho=(R_{max}/R_{tip})^{1/(M-1)}$，比自己试 `ratio` 快得多。

`color` 可以是单色、长度 `M`（逐层配色）或长度 `M*N`（逐片配色）。

![叠层与填充](images/rotation/fig5-layers.png)

## 6. 换花瓣

下面五张图用的是**同一段 P2/P3 代码**，只换了 P1 的输入：

![五种图形](images/rotation/fig6-shapes.png)

- **椭圆透镜** `ρ=1.606`：文档里的经典形状，作为基准；
- **超椭圆（尖瓣 4, 1.2）** `ρ=1.437`：把 §1.1 的 $(p,q)$ 改成 $(4,1.2)$，瓣更方更尖；
- **心形** `ρ=1.511`：非凸、不是花瓣，`center="centroid"` 之后照样叠成曼陀罗；
- **圆** `ρ=1.000`：退化情形。边界处处等距于花心，$r_b \equiv R_{tip}$，两层完全重合——
  这正好落在文档 §5.4 的 `d=0, a=b` 极限上，是一个能自动成立的断言；
- **任意叶子曲线** `ρ=1.309`：一条开放曲线 + `symmetrize`，因为基点就在花心，花瓣向外放射。

`ρ` 对花瓣胖瘦很敏感：瓣越瘦，边界在 $\theta_{tip}-\delta$ 方向离花心越近，$r_b$ 越小、$ρ$ 越大，
层与层拉得越开。这不是 bug，是"咬合"的几何定义。瘦到一定程度看起来像万花尺，改用
`geometry="lin"` 或 `offset` 把花瓣推出去即可。

## 7. 渲染

M×N 片花瓣合成**一个**集合对象：

```python
polys = out.reshape(M * N, K, 2)          # 层主序
order = np.argsort(-scales)               # 大层先画，小的叠在上面
index = np.concatenate([np.arange(j*N, (j+1)*N) for j in order])
PolyCollection(polys[index], facecolors=..., edgecolors=...)   # 填充
LineCollection(paths[index], colors=...)                       # 描边
#   closed=True  : paths = vstack([polys, polys[:1]])   ← 补弦
#   closed=False : paths = polys                        ← 开放曲线，不补
```

为什么值得这么做：任意图形 `K` 可能上千，逐片 `ax.plot` 是 M×N 次 draw call；
更实际的是**填充免费**——点集多边形直接交给 `PolyCollection`，不需要像 `*_fill` 那样
再维护一套"沿两段弧搭边界"的代码。

`shape_flowers` 会把坐标轴纵横比设为 `"equal"`（花必须等比例看），这是它与 Flowers 家族
唯一有意不同的地方；不想要就传 `ax` 之后自己改回来。

## 8. API 速查

```python
# —— P1 ——
shape_petal(source, *, n=1000, t_range=(0, 2π), center="anchor",
            tip="auto", normalize=True, symmetrize=False, closed=True) -> Shape
as_shape(obj, n=None, closed=True)          # 轻量包装：闭合去重 + 逆时针，不归一化
shape_from_move(draw, *, n=900, stroke=None, closed=True, **p1) -> Shape
move_strokes(draw)                          # 海龟绘制 → list[(k, 2)]，一笔一项

# —— 变换工具（Shape 进 Shape 出 / 点集进点集出）——
shape_translate(obj, dx=0, dy=0)
shape_rotate(obj, angle, *, center=(0, 0), use_degree=True)
shape_reflect(obj, axis="x"|"y"|"origin"|角度, *, center=(0, 0), use_degree=True)
shape_scale(obj, sx, sy=None, *, center=(0, 0))

# —— 底层点集（默认弧度）——
as_points / rotation_matrix / apply_matrix
translate_points / rotate_points / reflect_points / scale_points
signed_area / centroid / close_points / resample_points

# —— P2 / P3 ——
shape_orbit(shape, N=6, *, rotation=0.0, use_degree=True, closed=True) -> (N, K, 2)
shape_flowers(shape, N=6, M=3, *, ratio=None, twist=None, rotation=0.0,
              offset=0.0, overlap=0.0, geometry="geo", closed=True,
              use_degree=True, color="#0f0", alpha=1.0, fill=False,
              linewidth=1.0, center=(0, 0), ax=None, plot=True) -> (M, N, K, 2)
shape_reg_ratio(shape, N=6, *, twist=None, offset=0.0, overlap=0.0) -> float
boundary_radius(pts, angle, *, closed=True) -> float | None
layer_scales(M=3, ratio=1.3, *, geometry="geo") -> ndarray
```

顶层还有 `_mpl` 别名：`cprdspy.shape_petal_mpl`、`cprdspy.shape_flowers_mpl` ……

## 9. 常见错误

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 每片花瓣都横穿花心 | 用了 `center="bbox"`/`"centroid"`，基点在花心另一侧 | 星形用 `"anchor"`，放射用 `offset>0` |
| 旋转出的曲线多一条直边 | 开放曲线被当成多边形补了弦 | `shape_petal(curve, closed=False)` |
| 尖端指向侧面鼓包 | `tip="auto"` 取的是最远点，胖花瓣会挑错 | `center="anchor"` 或显式 `tip=(x, y)` |
| `ratio` 大得离谱、像万花尺 | 花瓣太瘦，$r_b$ 很小 | `geometry="lin"`、加大 `offset`、或把花瓣画胖一点 |
| `ValueError: 射线打不到花瓣` | `twist` 太大 / `offset` 太大 | 减小 `twist`、增大 `N`、调 `offset` |
| 填充一片空白 | 轮廓顺时针，路径自消 | 交给 `Shape`；或先 `signed_area > 0` 检查 |
| 花被压扁 | 坐标轴纵横比不是 1:1 | `ax.set_aspect("equal")`（`shape_flowers` 已设） |

## 10. 数值校验

`tests/test_rotation.py` 的 64 条用例覆盖：

- **变换代数**：旋转矩阵正交（$MM^\top=I$、$\det=1$）、镜像对合（两次回到原位）、
  缩放面积比 $|s_x s_y|$、绕任意 `center` 不动；
- **Shape 不变量**：逆时针、`tip == (r_tip, 0)`、`normalize` 前后 `ratio` 不变；
- **轨道闭合**：`out[i] == R(i·2π/N)·out[0]`（`1e-12`）；
- **比值对齐闭式**：星形 / 放射 / 中心三种挂载对 `oval_reg_ratio` / `oval_reg_ratio_c`（`1e-3`）；
- **落弧残差**：`n=2000` 时瓣尖到上一层边界 < `5e-3`（与文档 §6 同一条检查）；
- **退化**：圆给 `ratio = 1`（`1e-3`）；
- **渲染**：`M*N` 片花瓣只产生 **1** 个 collection（描边与填充各一条断言）；
- **开放曲线**：`closed=False` 时描边路径仍是 `K` 个点（不补弦），`closed` 随四个变换工具传递，
  `symmetrize` 与 `closed=False` 互斥；
- **海龟桥接**：笔画按落笔/抬笔正确分段（抬笔跳点不混进轨迹）、坐标是数学坐标（y 向上）、
  临时画布不泄漏。

配图由 `python tools/gen_rotation_figs.py` 生成，输出 `docs/images/rotation/`。
