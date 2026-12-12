# 花朵与花瓣的数学：圆弧、椭圆与 3D 椭球冠

> 本文把项目里所有"画花/画花瓣"的算法集中到一处：**2D 圆弧花瓣**（经典 `flower_petal` 与任意宽度透镜 `petal_any`）、**相邻花瓣的交叠比**、**2D 椭圆花瓣**及其两种组装方式、**多层花**（圆弧、透镜与椭圆，含自动吻合的层间 ratio）、**3D 椭球冠花瓣**（`ellipsoid_flower` / `web_flower` / Blender）。
>
> 每个算法都给出：① 简洁的数学证明；② 可直接运行的独立代码；③ 项目 API 的用法；④ 与证明对应的配图。
>
> 所有公式都做过数值校验（见 §8.3），全部图片由 `tools/gen_flower_math_figs.py` 生成。

---

## 目录

| 想看什么 | 去§ |
|---|---|
| 全项目的"花瓣 = 透镜"统一思想、记号与三个小引理 | §0 |
| 经典 `flower_petal`：r=R 才闭合、三种 r 的行为、基部缺口 | §1 |
| 任意宽度都闭合的圆弧透镜 `petal_any`：L、w、θ_p 的恒等式 | §2 |
| 相邻花瓣交叠比 R/r：黄金比 φ² 从哪来 | §3 |
| 椭圆花瓣：闭合条件 cosβ=d/2b、参数角 ≠ 方位角、两种组装 | §4 |
| 多层花 `flowers` / `flowers_any` / `oval_flowers`：缩放、错位与椭圆规整 ratio 推导；中心汇聚模式 `_c`（放射模式留洞的原因与修复） | §5 |
| 3D 椭球冠花瓣：切口角 θ=π/2−π/n 的来历、两半拼接、层栈与 curl | §6 |
| 参数速查表、常见错误（d 记号混乱、方位角陷阱等） | §7 |
| 源码/文档索引、数值校验记录 | §8 |

配图一览（均在 `docs/images/flower-math/`）：

| 图 | 内容 | 支撑章节 |
|---|---|---|
| 图 1 `fig1-arc-petal-anatomy.png` | 经典圆弧花瓣解剖（r=R，闭合） | §1.2 |
| 图 2 `fig2-arc-petal-regimes.png` | r 的四种状态：相离 / 外切 / 部分相交 / 闭合 | §1.3 |
| 图 3 `fig3-lens-anatomy.png` | 等圆透镜的解剖与 d 的族 | §2 |
| 图 4 `fig4-overlap-golden.png` | 相邻花瓣的交叠 = 更小的圆弧透镜（n=5） | §3 |
| 图 5 `fig5-oval-petal-anatomy.png` | 椭圆花瓣解剖；参数角 vs 方位角 | §4 |
| 图 6 `fig6-assembly-modes.png` | `oval_flower_a` / `oval_flower` / `flowers` 三种组装 | §4.4、§5 |
| 图 7 `fig7-petal-3d.png` | 椭球帽 → 两半拼接 → 正投影轮廓 | §6.2–6.3 |
| 图 8 `fig8-flower-3d.png` | 3D 椭球花瓣花（5 层 × 12 瓣） | §6.4 |
| 图 9 `fig9-oval-multilayer-reg.png` | 椭圆多层花的吻合（星形 / 放射）与三层整花 | §5.4 |
| 图 10 `fig10-oval-center-mode.png` | 放射模式中心留洞 vs 中心模式汇聚原点；`_c` 的落弧条件 | §5.6 |

---

## 0. 统一思想、记号与工具

### 0.1 一个思想贯穿全部

```
花瓣（2D）  = 两个同半径圆的交（透镜 lens）
                 └─ 经典 flower_petal 是它的"两段弧描边"版本
花瓣（椭圆）= 两个全等椭圆的交
                 └─ 交点必在 y=0 上，闭合条件 cosβ = d/2b
花          = 花瓣 × 旋转群（n 或 N 片） × 层栈（缩放 + 错位 + 倾角）
3D 花瓣     = 两片椭球冠沿缝铰接
                 └─ 正投影又回到 2D 椭圆透镜 → 临界角 θ=π/2−π/n 与 2D 同源
```

"花瓣 = 两圆之交"这件事有两个立即可用的推论，本文反复使用：

- 两圆的公共弦被圆心连线**垂直平分**（等圆对称引理）；
- 透镜的瓣长 = 2 ×（半弦），半弦用一次勾股就算出来。

### 0.2 记号总表（本文与代码、旧文档的对照见 §7.1）

| 符号 | 含义 | 首次出现 |
|---|---|---|
| `n` | 单朵花的瓣数（一圈） | §1 |
| `R_c` | **中心圆**半径：支撑圆心所在圆的半径 | §1 |
| `R` | 经典花瓣的**中心圆半径**参数（代码里的第一个参数） | §1 |
| `r` | **弧半径**：画边界弧的圆的半径（代码里的第二个参数） | §1 |
| `α` | 相邻花瓣轴夹角 `2π/n`（弧度） | §1 |
| `a` | 半瓣长（支撑圆心的纵坐标）`R sin(π/n)` | §1 |
| `h` | 支撑圆心横坐标 `R cos(π/n)` | §1 |
| `β` | 弧的起角参数 `arccos(a/r)` | §1 |
| `θ_arc` | 每段弧扫过的圆心角 `π/2 − π/n + β` | §1 |
| `ρ` | 一般透镜的弧半径（`petal_any` 的 `r`） | §2 |
| `D` / `d` | 两支撑圆心的**距离**（`petal_any` 的 `d`；正文一般情形写 `D`） | §2 |
| `L` | 透镜（花瓣）总长 | §2 |
| `w` | 透镜（花瓣）总宽（拱宽） | §2 |
| `θ_p` | 花瓣张角 = 边界弧的圆心角 | §2 |
| `Θ` | 两片花瓣轴的夹角（交叠问题） | §3 |
| `ℓ` | 交叠小花瓣的长度 | §3 |
| `δ` | 相邻层错位半步 `π/N`（规整 ratio 的吻合条件） | §5.4 |
| `a, b` | 椭圆的横、纵半轴 | §4 |
| `d` | 椭圆花瓣中两椭圆中心的 y 向距离 | §4 |
| `β, φ` | 椭圆的**参数角**与**方位角** | §4 |
| `M, N` | 多层花的层数、每层瓣数 | §5 |
| `θ, u, v` | 3D 球的极角/方位角参数；切口角 `θ=π/2−π/n` | §6 |
| `x_d, y_d` | 3D 花瓣的平移量 `a sinθ`、`c cosθ` | §6 |

### 0.3 三个小引理（初中工具，全程无微积分）

> **引理 1（等圆对称）** 两个半径相等的圆，公共弦 ⟂ 圆心连线，且被圆心连线平分。
>
> *证明*：把平面关于圆心连线作镜像，两圆各自不变，故交点集合不变；一条直线（根轴）与圆最多两个交点，于是两个交点互为镜像。∎

> **引理 2（投影）** 线段在某个方向上的投影 = 线段长 × cos(线段与该方向的夹角)，带符号。
>
> **引理 3（弦长）** 半径 `ρ` 的圆中，圆心角 `θ` 对应的弦长 = `2ρ sin(θ/2)`。

这两条几乎就是全部"代数"的来源；剩下的都是勾股与角度加减。

### 0.4 源码与图片地图

| 内容 | 文件 |
|---|---|
| 2D 圆弧花瓣（经典/交叠/多层/椭圆） | `cprdspy/CPR_matplotlib/Flowers/flower.py` |
| 任意宽度闭合透镜 | `cprdspy/CPR_matplotlib/Flowers/flower_any.py` |
| 椭圆弧底层 | `cprdspy/CPR_matplotlib/Arcs/arc.py`（`oval_arc`） |
| 3D 椭球花瓣（numpy） | `cprdspy/CPR_3D/ellipsoid_flower.py` |
| 3D 花瓣（JS/前端 + 测试） | `cprdspy/CPR_3D/web_flower/`（`geometry.py`、`flower_spec.py`、`README.md`） |
| Blender 版 | `cprdspy/CPR_3D/blender_ellipsoid.py`、`blender_flower*.py` |
| 配图生成脚本 | `tools/gen_flower_math_figs.py` |
| 深度长文（交叠比的完整版） | `docs/CPR_Math/petal-ratio-R-over-r.md` |
| 椭圆旧文（推导细节） | `docs/椭圆花瓣算法.md` |
| 旧版一般透镜（记号不同，见 §7.1） | `docs/一般对称中心花的数学及算法.md` |

---

## 1. 经典圆弧花瓣：`flower_petal`

### 1.1 构造

取中心圆半径 `R`，在圆上取两个支撑圆心

$$
C_\pm = R\left(\cos\frac{\pi}{n},\ \pm\sin\frac{\pi}{n}\right),
$$

以它们为圆心、`r` 为半径画两段弧，这就是一片花瓣的两条边界（图 1）。记

$$
a = R\sin\frac{\pi}{n},\qquad h = R\cos\frac{\pi}{n},
$$

则 `C± = (h, ±a)`，两支撑圆心的距离为 `2a`。两条支撑圆（半径都是 `r`）的公共弦在 `x` 轴上，交点为

$$
N = \big(h-\sqrt{r^2-a^2},\ 0\big),\qquad F = \big(h+\sqrt{r^2-a^2},\ 0\big).
$$

**存在条件：`r ≥ a`**（否则两支撑圆相离，`flower_petal` 打印错误并返回 `None`）。

![图 1　圆弧花瓣解剖（n=5，R=r=1）](images/flower-math/fig1-arc-petal-anatomy.png)

*图 1：蓝色弧以 `C_1` 为心，橙色弧以 `C_2` 为心——**弧属于对侧的圆心**。`a=MC_1`，`L=2R cos(π/n)`，`β` 是 `C_1M` 与 `C_1T` 的夹角，`θ_arc` 是整段弧的圆心角。*

### 1.2 公式与证明

**弧的起点与扫角。** 每段弧从支撑圆上离花心 `O` 最近的点出发：

$$
A_\pm = C_\pm - r\,\frac{C_\pm}{\lvert C_\pm\rvert} = (R-r)\left(\cos\frac{\pi}{n},\ \pm\sin\frac{\pi}{n}\right),
$$

其中 `A+` 是 `C1` 弧的起点、`A−` 是 `C2` 弧的终点。两段弧都在 `F` 处汇合（图 1 的瓣尖）。

*扫角推导*：向量 `C1→A+` 的方向角为 `π + π/n`；向量 `C1→F = (√(r²−a²), −a) = r(sinβ, −cosβ)`（其中 `β = arccos(a/r)`）的方向角为 `β − π/2`。于是扫角

$$
\theta_{\text{arc}} = \Big(\beta-\frac{\pi}{2}+2\pi\Big) - \Big(\pi+\frac{\pi}{n}\Big)
= \frac{\pi}{2}-\frac{\pi}{n}+\beta.
$$

这正是 `flower.py` 里的实现公式。

**闭合性（关键结论）。**

$$
A_\pm = O \iff R = r .
$$

- `r = R` 时：`A± = O`，且 `√(r²−a²)=h`，故 `F = T = 2R cos(π/n)`。两段弧都以 `O` 与 `T` 为端点——**这是唯一闭合的情形**，就是经典的"生命之花"花瓣。
- `r ≠ R` 时：两段弧仍然在 `F` 处相接，但**基部两个自由端 `A+、A−` 相距**

$$
\lvert A_+A_-\rvert = 2\,\lvert R-r\rvert\sin\frac{\pi}{n} > 0 .
$$

也就是说：`flower_petal` 画出的是一条"从 A+ 经瓣尖 F 回到 A−"的两段弧折线，**基部是敞开的**；它不是两圆的交（透镜）的完整边界。

### 1.3 四种状态与配图

![图 2　r 的四种状态（n=6，R=1，a=0.5）](images/flower-math/fig2-arc-petal-regimes.png)

*图 2：(a) `r<a` 两支撑圆相离；(b) `r=a` 两圆外切，两弧只在 `M` 汇合；(c) `a<r<R` 两弧只在瓣尖 `F` 汇合；(d) `r=R` 两弧起点重合于 `O`，两端都闭合。红色虚线标出"基缺口"。*

| 情形 | 支撑圆 | 画出的花瓣 | 基部 |
|---|---|---|---|
| `r < a` | 相离 | 画不出（返回 `None`） | — |
| `r = a` | 外切于 `M=(h,0)` | 两弧在 `M` 汇合 | 缺口宽 `2(R-a)sin(π/n)` |
| `a < r < R` | 相交于 `N、F` | 两弧在 `F` 汇合 | 缺口宽 `2(R-r)sin(π/n)` |
| `r = R` | 交点 `N=O、F=T` | 两弧都在 `O、T` 处相接 | **闭合** |

> **常见误解**：`a < r < R` 时并不是"闭合透镜"。`flower_petal` 的两段弧从径向最近点 `A±` 出发（比透镜交点 `N` 还稍微靠前一点），并不会走到 `N`，所以基部始终有一个缺口。需要"任意宽度、任意 rho 都闭合"的花瓣时，用 §2 的 `petal_any`。

### 1.4 代码

**独立实现（核心 20 行，可直接跑）：**

```python
import numpy as np
import matplotlib.pyplot as plt

def classic_petal_arcs(R=1.0, n=5, rotation=0.0, pts=400):
    """flower_petal(r=R) 的两段圆弧；返回 ((x1,y1),(x2,y2))，首尾为 O 与 T。"""
    a = R * np.sin(np.pi / n)                    # 半瓣长
    beta = np.arccos(a / R)                      # = π/2 − π/n（r = R 时）
    sweep = np.pi / 2 - np.pi / n + beta         # θ_arc
    c1 = R * np.array([np.cos(rotation + np.pi / n),  np.sin(rotation + np.pi / n)])
    c2 = R * np.array([np.cos(rotation - np.pi / n),  np.sin(rotation - np.pi / n)])
    t1 = np.linspace(np.pi + np.pi / n + rotation,
                     np.pi + np.pi / n + rotation + sweep, pts)
    t2 = np.linspace(np.pi / 2 - beta + rotation,
                     np.pi / 2 - beta + rotation + sweep, pts)
    arc1 = (c1[0] + R * np.cos(t1), c1[1] + R * np.sin(t1))
    arc2 = (c2[0] + R * np.cos(t2), c2[1] + R * np.sin(t2))
    return arc1, arc2

arc1, arc2 = classic_petal_arcs(n=5)
print("起点:", arc1[0][0], arc1[1][0], "  瓣尖:", arc1[0][-1], arc1[1][-1])  # O 与 T
for arc in (arc1, arc2):
    plt.plot(*arc, lw=2)
plt.gca().set_aspect("equal"); plt.axis("off"); plt.show()
```

**项目 API：**

```python
import numpy as np
from cprdspy.CPR_matplotlib.Flowers.flower import flower, flowers, flower_petal

flower(R=1, r=1, n=5)                                  # 一圈 5 片闭合花瓣
flowers(R=1, r=1, n=6, ratio=np.sqrt(2), M=3, N=12)    # 三层（见 §5）
flower_petal(R=1, r=1, n=5, rotation=0)                 # 单片；rotation 为角度制（默认）

# 只取坐标不画图：返回 ((c1x,c1y), (c2x,c2y), (x1,y1), (x2,y2))
c1, c2, (x1, y1), (x2, y2) = flower_petal(
    R=1, r=1, n=5, rotation=0, plot=False, return_petal=True, use_degree=False)
```

> 注意：`flower(R,r,n)` 与 `flowers(...)` 给每片花瓣的角度加了 **+90°**（第一片轴指向 +y）；而 `flower_petal` 自己的默认轴是 +x。对比图 1 和图 2 的坐标时要留意这个相位差。

---

## 2. 任意宽度都闭合：等圆透镜 `petal_any`

### 2.1 构造

两个**等半径** `ρ` 的圆，圆心放在 `(a, ±d/2)`（`a = √(ρ²−d²/4)`），`0 ≤ d < 2ρ`。两圆的交就是一片**闭合透镜**，两个尖端在 `(0,0)` 与 `(L,0)`，见图 3。

![图 3　等圆透镜解剖（左）与 d 的族（右）](images/flower-math/fig3-lens-anatomy.png)

*图 3 左：上边界弧以 `C−` 为心、下边界弧以 `C+` 为心；`D`（图中标 `d`）是圆心距，`L=2a` 是瓣长，`w` 是最宽处总高度。右：`d` 越大越细长，`d=0` 退化为整圆。*

### 2.2 五条恒等式与证明

| 量 | 公式 | 证明 |
|---|---|---|
| 半瓣长 | `a = √(ρ² − d²/4)` | 直角三角形 `O—M—C`：`OM² = ρ² − (d/2)²` |
| 瓣长 | `L = 2a = √(4ρ² − d²)` | 引理 1：公共弦被圆心连线平分，`L = 2·OM` |
| 张角 | `θ_p = 2 arctan(L/d)`（`d>0`） | 半角 `θ_p/2 = ∠OCM`，`tan = a/(d/2) = L/d` |
| 拱宽 | `w = 2ρ − d` | 最高处到轴的距离 = `ρ − d/2`，上下对称（引理 1） |
| 半角恒等式 | `w = L·tan(θ_p/4)` | 见下 |

**`w = L·tan(θ_p/4)` 的证明**（只用半角公式）：

$$
\tan\frac{\theta_p}{4}=\frac{\sin(\theta_p/2)}{1+\cos(\theta_p/2)}
=\frac{a/\rho}{1+d/(2\rho)}=\frac{2a}{2\rho+d}=\frac{L}{2\rho+d},
$$

而由 `L² = 4ρ² − d² = (2ρ−d)(2ρ+d)` 得 `L²/(2ρ+d) = 2ρ − d = w`，故

$$
L\tan\frac{\theta_p}{4} = \frac{L^2}{2\rho+d}=2\rho-d=w.
$$

顺带得到两条常用的互化式：

$$
L^2 = w^2 + 2wd,\qquad \frac{d}{L}=\cot\frac{\theta_p}{2},\qquad
\sin\frac{\theta_p}{2}=\frac{L}{2\rho},\qquad \cos\frac{\theta_p}{2}=\frac{d}{2\rho}.
$$

### 2.3 族与极限

- `d = 0`：两个圆心重合，两段半圆拼成**整圆**（半径 `ρ`）；
- `d → 2ρ`：`a → 0`，透镜退化为**针**（长度 → 0）；
- `d` 增大时 `L` 变长、`w` 变窄（图 3 右）。

### 2.4 代码

```python
import numpy as np
import matplotlib.pyplot as plt

def lens_arcs(rho=1.3, d=1.1, pts=400):
    """等圆透镜的两段边界弧；返回上、下边界与 (L, w, θp)。"""
    a = np.sqrt(rho**2 - (d / 2)**2)
    thp = 2 * np.arctan2(2 * a, d)                # d=0 时也安全
    half = thp / 2
    t_up = np.linspace(np.pi / 2 - half, np.pi / 2 + half, pts)
    upper = np.stack([a + rho * np.cos(t_up), -d / 2 + rho * np.sin(t_up)])
    t_dn = np.linspace(3 * np.pi / 2 - half, 3 * np.pi / 2 + half, pts)
    lower = np.stack([a + rho * np.cos(t_dn),  d / 2 + rho * np.sin(t_dn)])
    return upper, lower, dict(L=2 * a, w=2 * rho - d, theta_p=thp)

upper, lower, info = lens_arcs()
print(info)                    # L=2.3558, w=1.5, θp=129.94°（ρ=1.3, d=1.1）
plt.fill(*np.hstack([upper, lower]), alpha=0.3)
for arc in (upper, lower):
    plt.plot(*arc, lw=2)
plt.gca().set_aspect("equal"); plt.axis("off"); plt.show()
```

```python
from cprdspy.CPR_matplotlib.Flowers.flower_any import petal_any, flowers_any

petal_any(r=1.3, d=1.1)                    # 单片闭合透镜
flowers_any(r=1, d=0.5, ratio=1.4, M=3, N=10)   # 多层透镜花

# 只取坐标：与 flower_petal 相同，返回 ((c1),(c2),(x1,y1),(x2,y2))
c1, c2, (x1, y1), (x2, y2) = petal_any(r=1.3, d=1.1, plot=False, use_degree=False)
```

### 2.5 `flower_petal` 与 `petal_any` 的关系

| | `flower_petal(R, r, n)` | `petal_any(r, d)` |
|---|---|---|
| 弧半径 | `r` | `r`（即本文的 `ρ`） |
| 圆心距 | 由中心圆决定：`2R sin(π/n)` | 自由参数 `d` |
| 基部 | 只有 `r=R` 闭合 | 任意 `d < 2r` 都闭合 |
| 用途 | 经典 n 瓣花、交叠比 | 任意胖瘦的透镜、`flowers_any` |

把 `flower_petal` 的 `r=R` 情形翻译到透镜语言：`ρ=R`、`d=2R sin(π/n)`，于是 `a=R cos(π/n)`、`L=2R cos(π/n)`、`θ_p=π−2π/n`——与 §1 完全一致。

---

## 3. 相邻花瓣的交叠比 R/r

### 3.1 问题

两片**全等**花瓣共基点 `O`，轴线夹角 `Θ`，各自长 `L`。它们重叠出一个小花瓣（也是一个透镜），长 `ℓ`。求 `L/ℓ`（图 4 是 n=5 的实例）。

![图 4　相邻花瓣的交叠 = 更小的圆弧透镜（n=5，R/r=φ²）](images/flower-math/fig4-overlap-golden.png)

*图 4：两片相邻大花瓣的轴在 ±36°。粉色交叠区由**两片花瓣各自的外侧支撑圆**（圆心 `C_1、C_2` 在 ±72°）围成——它仍是一个等圆透镜，尖端为 `O` 与 `C`。*

### 3.2 结论

$$
\ell = L\cos\frac{\Theta}{2} - D\sin\frac{\Theta}{2},
\qquad
\frac{L}{\ell}=
\frac{\sin(\theta_p/2)}{\sin\big((\theta_p-\Theta)/2\big)}
=
\frac{1}{\cos\frac{\Theta}{2}-\cot\frac{\theta_p}{2}\sin\frac{\Theta}{2}},
$$

其中 `D` 是大花瓣自己的圆心距，`θ_p` 是它的张角。存在小花瓣（`ℓ>0`）当且仅当 `Θ < θ_p`。

对项目的默认 n 花瓣（弧半径 = 中心圆半径 `R_c`，`D = 2R_c sin(π/n)`，`θ_p = π−2π/n`）：

$$
\boxed{\ \frac{L}{\ell}=\frac{\cos(\pi/n)}{\cos(\pi/n+\Theta/2)}\ }\qquad
\text{相邻两瓣 } \Theta=\frac{2\pi}{n}:\quad
\frac{L}{\ell}=\frac{\cos(\pi/n)}{\cos(2\pi/n)}=\frac{\cos(\Theta/2)}{\cos\Theta}.
$$

### 3.3 证明 A：投影（等圆透镜，任意胖瘦）

起点：交叠小花瓣是一个等圆透镜——花瓣 1 朝向花瓣 2 的弧（圆心 `C1`）构成它的下边界，花瓣 2 朝向花瓣 1 的弧（圆心 `C2`）构成上边界（图 4 粉区）。

1. 把小花瓣的角平分线取作 `x` 轴。花瓣 1 的轴在 `−Θ/2`，它的外侧圆心（即"内弧"圆心）

$$
C_1=\operatorname{Rot}\!\Big(-\tfrac{\Theta}{2}\Big)\Big(a,\,-\tfrac{D}{2}\Big)
=\Big(\underbrace{a\cos\tfrac{\Theta}{2}-\tfrac{D}{2}\sin\tfrac{\Theta}{2}}_{x_0},\ -m\Big),
$$

   花瓣 2 的外侧圆心 `C_2 = (x_0, +m)`（虚部互为相反数，可以直接展开验证）。

2. 两圆心横坐标相同 ⟹ 连线 `C1C2` 竖直、⟂ 角平分线；又 `|OC1| = |OC2| = ρ`（旋转保长，`|(a,−D/2)|=ρ`）。
3. 两个圆都经过基点 `O=(0,0)`，且半径同为 `ρ`。由引理 1，公共弦的端点关于圆心连线 `C1C2`（即竖线 `x=x_0`）对称；`O` 在 `x` 轴上，它的对称点也在 `x` 轴上、横坐标为 `2x_0`，即另一尖端。故小瓣长

$$
\ell = 2x_0 = L\cos\frac{\Theta}{2}-D\sin\frac{\Theta}{2}.
$$

4. 代入 `D/L = cot(θ_p/2)`（§2.2），得 `ℓ/L = sin((θ_p−Θ)/2)/sin(θ_p/2)`。

### 3.4 证明 B：角度追踪 + 弦长（更短）

小花瓣也是等圆透镜，所以只要知道它的**张角** `θ_s`，就有 `ℓ = 2ρ sin(θ_s/2)`。

在基点 `O` 看两条边界切线：小花瓣的下边界 = 花瓣 1 的**上**边界；上边界 = 花瓣 2 的**下**边界 = 花瓣 1 的下边界旋转 `Θ`。花瓣 1 上下两条切线的夹角正是 `θ_p`，于是

$$
\theta_s = \theta_p-\Theta ,
$$

再用一次弦长（引理 3）：

$$
\frac{L}{\ell}=\frac{2\rho\sin(\theta_p/2)}{2\rho\sin(\theta_s/2)}
=\frac{\sin(\theta_p/2)}{\sin((\theta_p-\Theta)/2)}.
$$

与证明 A 殊途同归。证明 B 也解释了"小花瓣的张角恰好少 `Θ`"这一常见经验。

### 3.5 n 花瓣闭式与黄金比

| n | `Θ=2π/n` | `L/ℓ = cos(π/n)/cos(2π/n)` | 数值 |
|---|---|---|---|
| 4 | 90° | `cos45°/cos90°` | ∞（相切，无交叠） |
| 5 | 72° | `cos36°/cos72°` | `φ² = φ+1 ≈ 2.618034` |
| 6 | 60° | `cos30°/cos60°` | `√3 ≈ 1.732051` |
| 7 | 51.43° | — | 1.445042 |
| 8 | 45° | `√(1+√2/2)` | 1.306563 |
| 10 | 36° | — | 1.175571 |
| 12 | 30° | — | 1.115355 |

n=5 时还各有一个漂亮的特例：`R_c=1` 时大瓣长 `L=φ`、小瓣长 `ℓ=φ⁻¹=φ−1`；n=6 时小瓣尖 `C` 恰好落在中心圆上（`ℓ=R_c=1`）。

证明：把 `ρ=R_c`、`D=2R_c sin(π/n)`、`θ_p=π−2π/n` 代入 §3.2；n=5 用 `cos36°=φ/2`、`cos72°=φ⁻¹/2=(φ−1)/2`。

### 3.6 代码

```python
import numpy as np

def overlap_length(rho=1.0, D=1.2, Theta=np.deg2rad(64)):
    """两片全等花瓣（弧半径 rho、圆心距 D）轴夹角 Theta 时的交叠小瓣长。"""
    a = np.sqrt(rho**2 - (D / 2)**2)
    return 2 * a * np.cos(Theta / 2) - D * np.sin(Theta / 2)

def ratio_adjacent(n):
    """默认 n 花瓣（弧半径=中心圆半径）相邻两瓣的长度比。"""
    return np.cos(np.pi / n) / np.cos(2 * np.pi / n)

print(overlap_length())          # 0.720974（与旧文示例一致）
print(ratio_adjacent(5))         # 2.618034  → φ²
print(ratio_adjacent(6))         # 1.732051  → √3
```

画图直接用 `flower(R=1, r=1, n=5)`；交叠比也可以数值验证：取两片透镜的点集求交面积，反解 `ℓ`（旧文 §6 有面积法脚本）。

---

## 4. 椭圆花瓣：两个全等椭圆之交

### 4.1 交点与闭合条件

取横半轴 `a`、纵半轴 `b`，两椭圆中心在 `(0, ±d/2)`：

$$
\frac{x^2}{a^2}+\frac{(y\mp d/2)^2}{b^2}=1 .
$$

**关键一步**：两式相减得 `4yd/b² = 0`，所以**交点只可能在 `y=0` 上**。代入得

$$
x_0 = a\sqrt{1-\frac{d^2}{4b^2}}=\frac{a}{2b}\sqrt{4b^2-d^2}.
$$

**存在条件 `0 ≤ d ≤ 2b`**；`d=0` 时两椭圆重合为整椭圆，`d=2b` 退化为一点。

**闭合条件**：上边界是下方椭圆（中心 `(0,−d/2)`）的弧，参数形式 `(a cosθ, b sinθ − d/2)`。要让它恰好落在 `y=0`：

$$
b\cos\beta-\frac{d}{2}=0
\quad\Longrightarrow\quad
\cos\beta=\frac{d}{2b},\qquad x_0=a\sin\beta .
$$

也就是说：**截断角 `β` 必须由 `cosβ=d/2b` 决定，端点就是 `(±x0, 0)`**（图 5 左）。此时

- 上边界弧：`θ ∈ [π/2−β, π/2+β]`，中心 `(0,−d/2)`；
- 下边界弧：`θ ∈ [3π/2−β, 3π/2+β]`，中心 `(0,+d/2)`。

![图 5　椭圆花瓣解剖（左）与参数角 vs 方位角（右）](images/flower-math/fig5-oval-petal-anatomy.png)

*图 5 左：两椭圆的交点全在 `y=0` 上；`cosβ=d/2b` 使弧端点正好落在交点。右：同一点 `P` 的参数角 `θ` 与方位角 `φ` 不相等，`tanφ=(b/a)tanθ`。*

### 4.2 参数角 ≠ 方位角（最容易踩的坑）

椭圆上点 `P = (a cosθ, b sinθ)` 的**参数角**是 `θ`，它到原点的**方位角**是

$$
\tan\varphi = \frac{b\sin\theta}{a\cos\theta}=\frac{b}{a}\tan\theta .
$$

只有 `a=b`（圆）时两者才相等。所以：

- 截断条件写 `θ=π/2−β`（参数角），**不能**写成"射线角度 = β"；
- 若误用方位角 `φ=β` 去找端点，得到的点 `y` 会明显偏离 `d/2`（图 5 右的 `Q` 点），两段弧就接不上。

数值例子（`a=3, b=1.15, d=1.4`）：`β=52.5048°`，正确端点 `x0=2.380211`、`y=0`；若按方位角 `φ=β` 取点，`y≈1.1033`，比目标 `d/2=0.7` 超出 **57.6%**。

### 4.3 两段弧与旋转

底层 `oval_arc(a, b, angle1, angle2, angle=φ, center=c)` 画的是

$$
x = a\cos t\cos\varphi - b\sin t\sin\varphi + c_x,\qquad
y = a\cos t\sin\varphi + b\sin t\cos\varphi + c_y ,
$$

即"参数弧 + 整体旋转 `φ` + 平移"。椭圆花瓣 `oval_petal` 在此之上做两件事：

1. `β = arccos(d/2b)`，按 §4.1 取两段弧；
2. 按 `rot_by_center` 决定旋转方式（见 §4.4）。

### 4.4 三种组装方式

| 函数 | `rot_by_center` | 支撑椭圆中心 | 花瓣两端的半径 | 视觉效果 |
|---|---|---|---|---|
| `oval_flower_a` | `False` | 先放到 `(a, ±d/2)`，再随花瓣一起绕 `O` 转 | 基部 `a−x0`，瓣尖 `a+x0` | **放射状**，瓣尖朝外，中心留小空隙 |
| `oval_flower` | `True` | 先放在 `(0, ±d/2)`（关于 `O` 对称），整瓣绕 `O` 转 | `±x0`，跨过花心 | **星形交叠**，花瓣在中心互相压盖 |
| `oval_flower_c` | `"center"` | 先放到 `(x0, ±d/2)`，再随花瓣一起绕 `O` 转 | 基部 `0`，瓣尖 `2x0` | **中心汇聚**，内尖落在原点（§5.6） |

![图 6　三种组装方式](images/flower-math/fig6-assembly-modes.png)

*图 6：左 `oval_flower_a`（放射）；中 `oval_flower`（星形）；右 `flowers` 多层圆弧花（§5）。*

为什么"整瓣绕中心转"会成星形：`rot_by_center=True` 时一片花瓣本身就跨过 `O`（两个尖端 `±x0` 在 `O` 两侧），相邻花瓣以 `2π/n` 为间隔互相切割，交叠区在中心形成花瓣状的星。`rot_by_center=False` 时每片花瓣都在半径 `a−x0` 之外，互不压盖（`d` 小的时候）。第三行 `"center"` 是后加的中心汇聚模式：它和放射模式只差平移量，却能让内尖精确落在原点——问题与推导见 §5.6。

### 4.5 代码

```python
import numpy as np
import matplotlib.pyplot as plt

def oval_petal_arcs(a=3.0, b=1.15, d=1.4, pts=400):
    """两椭圆之交的上下边界弧；返回 (upper, lower, beta, x0)。"""
    beta = np.arccos(d / (2 * b))          # 闭合条件
    x0 = a * np.sin(beta)
    t_up = np.linspace(np.pi / 2 - beta, np.pi / 2 + beta, pts)
    upper = np.stack([a * np.cos(t_up), b * np.sin(t_up) - d / 2])
    t_dn = np.linspace(3 * np.pi / 2 - beta, 3 * np.pi / 2 + beta, pts)
    lower = np.stack([a * np.cos(t_dn), b * np.sin(t_dn) + d / 2])
    return upper, lower, beta, x0

upper, lower, beta, x0 = oval_petal_arcs()
print(np.degrees(beta), x0)                # 52.5048°, 2.380211
for arc in (upper, lower):
    plt.plot(*arc, lw=2)
plt.gca().set_aspect("equal"); plt.axis("off"); plt.show()
```

```python
from cprdspy.CPR_matplotlib.Flowers.flower import (
    oval_petal, oval_flower, oval_flower_a, oval_flower_c, oval_petal_beta)

oval_petal(a=2, b=1, d=0.5)                    # 单片，整瓣绕中心旋转模式
oval_flower(a=2, b=0.9, d=0.2, n=6)            # 星形交叠
oval_flower_a(a=2, b=0.9, d=0.2, n=6)          # 放射状
oval_flower_c(a=2, b=0.9, d=0.2, n=6)          # 中心汇聚（内尖在原点）
beta = oval_petal_beta(b=1.15, d=1.4)          # arccos(d/2b)，d>2b 抛 ValueError

# 只取坐标：返回 (x1, y1, x2, y2)
x1, y1, x2, y2 = oval_petal(a=3, b=1.15, d=1.4, plot=False, use_degree=False)
```

---

## 5. 多层花：圆弧、透镜与椭圆

### 5.1 圆弧版公式（`flowers` / `flowers_any`）

第 `j` 层（`j=1..M`）、第 `i` 片（`i=0..N−1`）：

$$
s_j=\text{ratio}^{\,j-1},\qquad
\theta_{i,j}=\frac{2\pi i}{N}+\frac{(j-1)\pi}{N}+\theta_0+\frac{\pi}{2},
$$

每片花瓣用 `s_j` 同时缩放 `R` 与 `r`（保持相似形），层间错开**半步** `π/N`。

两个设计要点：

- **等比缩放**：`R_j/r_j` 不变，花形自相似，外层大、内层小；
- **半步错位**：相邻层各自转到对方花瓣的间隙里（像叶序），交叠更均匀；`+π/2` 只是整体朝向。

### 5.2 圆弧版代码

```python
import numpy as np
from cprdspy.CPR_matplotlib.Flowers.flower import flowers
from cprdspy.CPR_matplotlib.Flowers.flower_any import flowers_any

flowers(R=1, r=1, n=6, ratio=np.sqrt(2), M=3, N=12)      # 图 6 右
flowers_any(r=1, d=0.5, ratio=1.4, M=3, N=10)            # 透镜版多层花
```

### 5.3 椭圆多层花 `oval_flowers`

`flowers` 的椭圆版：第 `j` 层第 `i` 片

$$
s_j=\text{ratio}^{\,j-1},\qquad
\varphi_{i,j}=\theta_0+\frac{2\pi i}{N}+\frac{(j-1)\pi}{N},
$$

与 §5.1 逐项对应，只有两处不同：

- **缩放**：每层把 `(a, b, d)` **三个参数一起**乘 `s_j`。椭圆花瓣的形状由 `a:b:d` 的比例决定，只缩 `a、b` 会把花瓣越缩越"扁"，层与层不再相似；
- **相位**：没有 `flowers` 里那个 `+π/2`——椭圆家族（§4）的朝向约定就是"旋转角 0 时花瓣轴指向 +x"，不再额外加半圈。

`rot_by_center` 沿用 §4.4 的组装方式：`True` 星形（默认，整瓣跨过花心）、`False` 放射（从 `a−x0` 伸到 `a+x0`）；此外 `oval_flowers_c` 使用第三种组装 `"center"`（内尖在原点，见 §5.6）。

### 5.4 规整 ratio：让瓣尖落在上一层弧上

`flowers_reg` 的 ratio（圆弧版）是 `cos(π/n)/cos(π/n+π/N)`，其含义是**吻合**：让层与层"咬合"而不是随便穿插。椭圆版可以做到同一件事，推导如下。

**统一归约。** 取第 `j` 层一片花瓣（轴线 0），记它**外端顶点**为 `P`。第 `j+1` 层相邻花瓣相对它转了 `δ=π/N`、整体放大了 `s` 倍（`s`=ratio），形状完全相同。点在曲线上这件事在相似变换下不变，于是把 `P` 除以 `s`、再反转 `δ`，送进"单位花瓣"的坐标系：

$$
T'=u\,(\cos\delta,\,-\sin\delta),\qquad u=\frac{R_{\text{tip}}}{s},
$$

其中 `R_tip = x0`（星形，`P=(x0,0)`）或 `R_tip = a+x0`（放射，`P=(a+x0,0)`）。`T'` 必须落在单位花瓣的**下边界弧**上——即支撑椭圆（圆心 `(c_x, d/2)`，半轴 `a、b`；星形 `c_x=0`，放射 `c_x=a`）的下半段。

**星形模式。** 代入椭圆方程：

$$
\frac{(u\cos\delta)^2}{a^2}+\frac{(u\sin\delta+d/2)^2}{b^2}=1
\;\Longleftrightarrow\;
A u^2+a^2 d\sin\delta\,u+a^2\Bigl(\frac{d^2}{4}-b^2\Bigr)=0,
\qquad A=b^2\cos^2\delta+a^2\sin^2\delta .
$$

常数项 `a²(d²/4−b²)<0`（因为 `d<2b`），两根异号，所以**恒有唯一正根** `u*`：

$$
\boxed{\ \text{ratio}=\frac{x_0}{u_*},\qquad x_0=a\sin\beta,\quad \beta=\arccos\frac{d}{2b}\ }
$$

三个极限行为可以当验算：

- `δ→0`（`N→∞`）：`u*→x0`，`ratio→1`——层间几乎不再放大；
- `d→2b`：`x0∼√(2b−d)` 而 `u*∼(2b−d)`，`ratio∼1/√(2b−d)→∞`——花瓣越瘦长，层间拉得越开（`a=2, b=1, N=8` 时 `d=1.9` 已给出 4.95，`d=1.999` 涨到 48.4）；
- `d=0, a=b`：支撑椭圆退化为圆，`ratio` 恒等于 `1`（同心圆，对任意 `N`）。

**放射模式。** 圆心换成 `c_x=a`：

$$
\frac{(u\cos\delta-a)^2}{a^2}+\frac{(u\sin\delta+d/2)^2}{b^2}=1
\;\Longleftrightarrow\;
A u^2+\bigl(a^2 d\sin\delta-2ab^2\cos\delta\bigr)u+\frac{a^2d^2}{4}=0 .
$$

两根同号，取**大根** `u*`（`δ→0` 时两根趋于 `a∓x0`，只有大根趋于 `a+x0`，才保证 `ratio→1`）：

$$
\boxed{\ \text{ratio}=\frac{a+x_0}{u_*}\ },\qquad
\text{有解}\iff \tan\delta\le\frac{4b^2-d^2}{4ad}\quad(N\ge3).
$$

存在条件来自判别式 `∝ cosδ·[4b²cosδ − 4ad sinδ − d²cosδ]`；不满足时 `oval_reg_ratio` 抛 `ValueError`（花瓣太胖或层内瓣数太少），可减小 `d`、增大 `N`，或改回星形模式。

数值例子（`δ=π/N`）：

| `a, b, d, N` | 星形 ratio | 放射 ratio |
|---|---|---|
| `2, 1, 0.5, 6` | 1.606037 | 3.032740 |
| `2, 1.2, 0.8, 8` | 1.370574 | 1.860433 |
| `3, 1.15, 1.4, 16` | 1.562372 | 无解（`tan(π/16)=0.1989 > 0.1982`） |
| `2, 1, 0.05, 6` | 1.348120 | 2.081273 |

放射模式的 ratio 明显更大：星形花瓣跨过花心，相邻层可以直接咬合；放射花瓣从半径 `a−x0` 才开始，下一层要同时避开这条径向空档，必须放得更大。

![图 9　椭圆多层花的规整 ratio](images/flower-math/fig9-oval-multilayer-reg.png)

*图 9：(a) 星形吻合——本层瓣尖 `P` 恰好落在上一层（转过 `δ=π/N`、放大 `s` 倍）花瓣的红色下弧上；(b) 放射模式同理，但 ratio 大得多；(c) `oval_flowers_reg(M=3, N=6)` 的三层整花。*

### 5.5 椭圆版代码

```python
import numpy as np
from cprdspy.CPR_matplotlib.Flowers.flower import oval_flowers
from cprdspy.CPR_matplotlib.Flowers.flowers_reg import (
    oval_reg_ratio, oval_flowers_reg)

# 手调 ratio（星形默认 / 放射 rot_by_center=False）
oval_flowers(a=2, b=1, d=0.5, ratio=1.6, M=3, N=6)
oval_flowers(a=2, b=1, d=0.5, ratio=3.0, M=3, N=6, rot_by_center=False)

# 自动"吻合" ratio（图 9）
oval_reg_ratio(a=2, b=1, d=0.5, N=6)                      # 1.606037（星形）
oval_reg_ratio(a=2, b=1, d=0.5, N=6, rot_by_center=False) # 3.032740（放射）
oval_flowers_reg(a=2, b=1, d=0.5, M=3, N=6)               # 图 9 右

# 放射模式便捷入口（分别等价于 rot_by_center=False 的上面两式）
from cprdspy.CPR_matplotlib.Flowers.flower import oval_flowers_a
from cprdspy.CPR_matplotlib.Flowers.flowers_reg import oval_flowers_a_reg
oval_flowers_a(a=2, b=1, d=0.5, ratio=3.032740, M=3, N=6)
oval_flowers_a_reg(a=2, b=1, d=0.5, M=3, N=6)

# 填充版（逐层逐瓣配色，大花瓣先画、小花瓣叠在上面）
from cprdspy.CPR_matplotlib.Flowers.flower_fill import (
    oval_flowers_reg_fill, oval_flowers_a_reg_fill)
oval_flowers_reg_fill(a=2, b=1, d=0.5, M=3, N=6,
                      colors=["#264653", "#2a9d8f", "#e9c46a"], fill_alpha=0.55)
oval_flowers_a_reg_fill(a=2, b=1, d=0.5, M=3, N=6,
                        colors=["#e76f51", "#f4a261", "#e9c46a"], fill_alpha=0.55)

# 顶层别名
from cprdspy import (oval_flowers_mpl, oval_flowers_reg_mpl, oval_reg_ratio_mpl,
                     oval_flowers_a_mpl, oval_flowers_a_reg_mpl,
                     oval_flowers_fill_mpl, oval_flowers_a_fill_mpl,
                     oval_flowers_reg_fill_mpl, oval_flowers_a_reg_fill_mpl)
```

### 5.6 中心汇聚模式 `_c`：放射模式为什么会留洞

**问题现象。** 用 `oval_flowers_a_reg(a=1, b=1, d=1.53)` 和
`oval_flowers_a_reg(a=1, b=2, d=2)` 画多层花时，花瓣没有在中心汇聚，而是围出一个空洞。
这不是 ratio 算错了，而是**放射模式的挂载点**决定的：§5.3 的 `rot_by_center=False`
把支撑椭圆中心放在 `(a, ∓d/2)`，花瓣两端在 `a±x0`，内瓣尖到原点的距离恒为

$$
a-x_0=a\,(1-\sin\beta).
$$

圆族 `x0=a`（`β=π/2`）时它等于 0，所以圆弧透镜 `petal_any` 没有这个问题；
椭圆花瓣 `x0=a\sin\beta<a`，**必然留洞**：

| `a, b, d` | `β = arccos(d/2b)` | `x0 = a sinβ` | 中心洞 `a−x0` |
|---|---|---|---|
| `1, 1, 1.53` | 40.09° | 0.644030 | 0.355970 |
| `1, 2, 2` | 60.00° | 0.866025 | 0.133975 |
| `2, 1, 0.5` | 75.52° | 1.936492 | 0.063508 |

![图 10　放射留洞 vs 中心汇聚](images/flower-math/fig10-oval-center-mode.png)

*图 10：(a) 放射模式 `_a` 的内尖在 `a−x0`，中心留洞；(b) 中心模式 `_c` 的所有层内尖都落在原点；(c) `_c` 的落弧条件——本层外尖 `P′` 恰好落在上一层（缩放 `ratio`、多转 `δ=π/N`）花瓣的红色下弧上。*

**解决思路：只改平移量。** 保留 `_a` 系列不动（向后兼容），新增 `_c` 系列
（c = center）：把支撑椭圆中心从 `(a, ∓d/2)` 平移到 `(x0, ∓d/2)`。花瓣的局部
`x` 区间随之从 `[a−x0, a+x0]` 变成

$$
[\,0,\;2x_0\,],
$$

内瓣尖精确落在原点、外瓣尖在 `2x0`。多层花每层把 `(a, b, d)` 同乘 `s_j`，
`x0` 也同比例缩放，因此**每一层的内尖都在原点**（图 10b）。

**规整 ratio 的推导。** 与 §5.4 用同一个归约：取本层一片花瓣（轴线 0），其外瓣尖
`P=(2x0, 0)`；上一层相邻花瓣缩放 `s`（`s`=ratio）、多转 `δ=π/N`。把 `P` 除以 `s`、
再反转 `δ`，送进单位花瓣的坐标系：

$$
P'=u\,(\cos\delta,\,-\sin\delta),\qquad u=\frac{2x_0}{s}.
$$

中心模式下单位花瓣的下边界弧来自**上支撑椭圆**，中心 `(x0, d/2)`，所以 `P′` 必须满足

$$
\left(\frac{u\cos\delta-x_0}{a}\right)^2
+\left(\frac{u\sin\delta+d/2}{b}\right)^2=1 .
$$

关键一步：把 `u=0`（原点）代入左端，

$$
\frac{x_0^2}{a^2}+\frac{d^2}{4b^2}
=\sin^2\beta+\cos^2\beta=1,
$$

**原点恒在弧上**。所以展开后常数项恰好消去，方程退化为一次因式：

$$
F(u)=\underbrace{\left(\frac{\cos^2\delta}{a^2}+\frac{\sin^2\delta}{b^2}\right)}_{A}u^2
+\underbrace{\left(\frac{d\sin\delta}{b^2}-\frac{2x_0\cos\delta}{a^2}\right)}_{B}u=0 .
$$

非零根唯一：

$$
\boxed{\
\text{ratio}=\frac{2x_0}{u_*},\qquad
u_*=-\frac{B}{A}
=\frac{2x_0b^2\cos\delta-a^2d\sin\delta}
{b^2\cos^2\delta+a^2\sin^2\delta}\ }
$$

存在条件 `u*>0`，整理后为

$$
\tan\delta<\frac{b}{a}\tan\beta .
$$

ratio 一定大于 1：`F(2x0)` 在 `δ=0` 处为 0，对 `δ` 的导数为 `2x0·d/b²>0`，
故 `δ>0` 时 `F(2x0)>0`，而 `A>0`、两根为 `0` 与 `u*`，必然 `u*<2x0`；
`δ→0` 时 `u*→2x0`，`ratio→1`，与 §5.4 的极限行为一致。

数值例子：

| `a, b, d, N` | `tan(π/N)` | `(b/a)tanβ` | `_c` ratio |
|---|---|---|---|
| `1, 1, 1.53, 12` | 0.267949 | 0.841787 | 1.518621 |
| `1, 2, 2, 12` | 0.267949 | 3.464102 | 1.065695 |
| `2, 1, 0.5, 6` | 0.577350 | 1.936492 | 2.879111 |
| `3, 1, 0.5, 3` | 1.732051 | 1.290994 | 无解（`u*<0`，抛 `ValueError`） |

**技术代码。** 所有 `_c` 函数都只是把中心平移量换成 `x0`，其余层缩放、相位、
配色与对应旧函数完全一致：

```python
import numpy as np
import matplotlib.pyplot as plt
from cprdspy.CPR_matplotlib.Flowers.flower import (
    oval_flower_c, oval_flowers_c)
from cprdspy.CPR_matplotlib.Flowers.flowers_reg import (
    oval_reg_ratio_c, oval_flowers_c_reg)
from cprdspy.CPR_matplotlib.Flowers.flowers_rot import oval_flowers_c_rot
from cprdspy.CPR_matplotlib.Flowers.flower_fill import (
    oval_flowers_c_fill, oval_flowers_c_reg_fill, oval_flowers_c_rot_fill)

# 用户报告的两个参数：ratio 自动，所有层汇聚原点
print(round(oval_reg_ratio_c(1, 1, 1.53, 12), 6))   # 1.518621
print(round(oval_reg_ratio_c(1, 2, 2.0, 12), 6))    # 1.065695

fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
oval_flowers_c_reg(a=1, b=1, d=1.53, M=3, N=12, ax=axes[0])
oval_flowers_c_reg(a=1, b=2, d=2.0, M=3, N=12, ax=axes[1])
for ax in axes:
    ax.set_aspect("equal")
    ax.axis("off")
plt.show()

# 手调 ratio / 任意层间转角 / 逐层逐瓣配色填充
oval_flowers_c(a=2, b=1, d=0.5, ratio=1.3, M=3, N=6)
oval_flowers_c_rot(a=2, b=1, d=0.5, ratio=1.3, M=3, N=6, theta=np.pi / 12)
oval_flowers_c_reg_fill(a=2, b=1, d=0.5, M=3, N=6,
                        colors=["#264653", "#2a9d8f", "#e9c46a"],
                        fill_alpha=0.55)
plt.show()

# 顶层别名
from cprdspy import (oval_flowers_c_mpl, oval_flowers_c_reg_mpl,
                     oval_flowers_c_rot_mpl, oval_flowers_c_fill_mpl,
                     oval_flowers_c_reg_fill_mpl, oval_flowers_c_rot_fill_mpl)
```

`_c` 系列与对应旧函数的命名是一一对应的：

| 旧（保持不变） | 新中心模式 | 说明 |
|---|---|---|
| `oval_petal` / `oval_petal_a` | `oval_petal_c` | 单片，内尖平移 `a−x0 → 0` |
| `oval_petal_fill` | `oval_petal_c_fill` | 单片填充 |
| `oval_flower` / `oval_flower_a` | `oval_flower_c` | 单层 |
| `oval_flower_fill` / `oval_flower_a_fill` | `oval_flower_c_fill` | 单层填充 |
| `oval_flowers` / `oval_flowers_a` | `oval_flowers_c` | 多层，层缩放与相位不变 |
| `oval_reg_ratio` / `oval_flowers_reg` / `oval_flowers_a_reg` | `oval_reg_ratio_c` / `oval_flowers_c_reg` | 自动 ratio：`2x0/u*` |
| `flowers_rot` 家族 | `oval_flowers_c_rot` | 层间任意转角 `theta` |
| `oval_flowers_fill` 家族 | `oval_flowers_c_fill` / `_reg_fill` / `_rot_fill` | 填充版 |

---

## 6. 3D 椭球冠花瓣

### 6.1 生成元：椭球帽

取椭球三半轴 `a, b, c`，球坐标帽

$$
(x,y,z)=\big(a\cos u\sin v,\ b\sin u\sin v,\ c\cos v\big),\qquad
u\in[0,\pi],\quad v\in[0,\theta],
$$

其中**切口角**

$$
\boxed{\ \theta=\frac{\pi}{2}-\frac{\pi}{n}\ }
$$

（`n` 就是 2D 花瓣的瓣数）。这个名字不是巧合：§6.3 会证明它的正投影正好是 §1 的 2D 花瓣。

### 6.2 两半拼接：Rx(−90°) + 平移 + 半周旋转

把帽的北极 `(0,0,c)` 转到 `+y`：旋转 `Rx(−90°): (x,y,z) ↘ (x, z, −y)`，再平移 `(x_d, −y_d, 0)`（`x_d=a sinθ`，`y_d=c cosθ`），得到右半片：

$$
P(u,v)=\big(a\cos u\sin v+x_d,\quad c(\cos v-\cos\theta),\quad -b\sin u\sin v\big).
$$

- **帽口 `v=θ` 落在 `y=0` 平面上**：`y=c cosθ − c cosθ = 0`，缝线为 `(x_d+a cos u sinθ,\ 0,\ −b sin u sinθ)`；
- **左半片 = 右半片绕竖直线 `{x=x_d, y=0}` 旋转 180°**：

$$
(x,y,z)\mapsto(2x_d-x,\ -y,\ z),
\qquad \det = (-1)(-1)(1)=+1,
$$

  是**真正的旋转**（不是镜像），所以法向与三角面朝向保持一致，两半共享同一条缝线。

几何验证（错一项就会裂缝）：`v=θ` 时 `y=0`，且 `x` 从 `x_d−a sinθ=0` 到 `x_d+a sinθ=2x_d`，两端正好落在 `O` 与 `T`（两根尖端）。数值上所有帽点满足

$$
\frac{(x-x_d)^2}{a^2}+\frac{(y+c\cos\theta)^2}{c^2}\le 1,
$$

等号在缝边 `u=0` 或 `π` 上成立。

### 6.3 正投影恒等式：3D 花瓣的轮廓 = 2D 花瓣的仿射像

沿 `z` 轴（花轴）看单片花瓣，取 `u=0` 的缝边曲线：

$$
x=a\sin v+x_d,\qquad y=c\cos v-c\cos\theta .
$$

消去 `v`：

$$
\frac{(x-x_d)^2}{a^2}+\frac{(y+c\cos\theta)^2}{c^2}=1 .
$$

右半片投影成这个透镜的**上半**，左半片（`y→−y`）投影成**下半**，合起来是完整的椭圆透镜。它的两个尖端在 `x = x_d ± a sinθ`，即 `0` 与 `2x_d = 2a cos(π/n)`。

把它与 §4 的椭圆花瓣对照：半轴 `(a, c)`、两椭圆中心 `(x_d, ∓c cosθ)`，中心距

$$
d=2c\cos\theta=2c\sin\frac{\pi}{n},
\qquad \beta=\theta,
$$

而 `x0 = a sinβ = a sinθ = x_d`。**完全一致**。

更直观的说法：把 §1 的经典 2D 花瓣（`R=r=c`）的 `x` 坐标乘以 `a/c`，就是 3D 花瓣的正投影。这也直接解释了 `θ=π/2−π/n` 的来源——只有取这个角，`n` 片花瓣的轮廓才能像 2D 那样无缝铺满一圈。

![图 7　3D 椭球花瓣：帽 → 两半拼接 → 正投影轮廓](images/flower-math/fig7-petal-3d.png)

*图 7：(a) 椭球帽与切口平面；(b) 两半沿缝拼接（左半 = 右半半周旋转）；(c) 正投影的红轮廓与 2D 花瓣（绿虚线，x 向拉伸 `a/c`）完全重合。*

### 6.4 组装：`place`、层栈与 `curl`

**单片变换**（与 Blender 空对象同序）：

$$
\text{world}=R_z(\text{phase}+i\cdot\tfrac{360°}{N})\cdot R_y(r_y)\cdot R_x(r_x)\cdot (s\odot p)+\text{pos}.
$$

要点：

- 旋转顺序固定为 `Rz @ Ry @ Rx`（先 `Rx` 作用在点上），缩放先于旋转；
- `Rz` 是绕花轴（`z`）的 N 次对称，`phase` 让相邻层错开半瓣；
- 层栈配方 `rose_layers(M, N, scale_range=(√8,1), cup=(15°,30°), droop=−15°)`：

$$
s_j=\sqrt8\cdot\big(1/\sqrt8\big)^{j/(M-1)},\qquad
r_{y,j}=-15°\cdot j,\qquad
r_{x,j}=15°+15°\cdot\frac{j}{M-1},\qquad
\text{phase}_j=((j+1)\bmod 2)\cdot\frac{180°}{N}.
$$

- 原 demo 手写的 5 层表 `ROSE = [(15,0,15,√8), (15,−15,0,2), (30,−30,15,1.5), (30,−45,0,1.3), (30,−60,15,1.0)]` 与 `rose_layers(5,12)` 的差异：`scale` 最大 0.182，`rx` 最大 7.5°（`ry`、`phase` 完全一致）。
- **`curl` 手感旋钮**（`web_flower`）：子午线重参数化

$$
v=\theta\cdot t^{\text{curl}},\qquad t\in[0,1],
$$

  端点不变（`t=0→v=0`，`t=1→v=θ`），单调性不变，只改脊部/边缘的陡缓。`curl=1` 即标准椭球帽。

![图 8　3D 椭球花瓣花：5 层 × 12 瓣（rose_layers）](images/flower-math/fig8-flower-3d.png)

*图 8：`flower(n=4, N=12, layers=rose_layers(5,12))` 的 matplotlib 渲染（对应 §6.4 的层栈配方）。*

### 6.5 代码与后端

```python
import numpy as np
import math

def cap_petal(a=2.0, b=0.55, c=2.0, n=4, nu=48, nv=24):
    """一片 3D 椭球花瓣：返回 (right, left)，形状 (3, nv, nu)。"""
    th = np.pi / 2 - np.pi / n
    xd, yd = a * np.sin(th), c * np.cos(th)
    u = np.linspace(0, np.pi, nu)
    v = np.linspace(0, th, nv)
    U, V = np.meshgrid(u, v)
    right = np.stack([a * np.cos(U) * np.sin(V) + xd,
                      c * np.cos(V) - yd,
                      -b * np.sin(U) * np.sin(V)])
    left = np.stack([2 * xd - right[0], -right[1], right[2]])  # 半周旋转
    return right, left
```

```python
from cprdspy.CPR_3D.ellipsoid_flower import (
    petal, place, flower, rose_layers, ROSE, draw_matplotlib, draw_plotly)

right, left = petal(a=2, b=1/3, c=2, n=4)               # 一片花瓣的两半
layers = rose_layers(M=5, N=12)                          # 层栈配方
batches = flower(n=4, N=12, layers=layers)               # 直接可交给后端
draw_plotly(batches)                                     # 交互图
draw_matplotlib(batches, title="Rose")                   # 静态预览
```

`web_flower`（JS 前端）复用同一套公式：`geometry.py` 里的 `Generator(a,b,c,n,curl,nu,nv)`、`flower_spec.py` 的预设表（`ROSE`、`LOTUS`、`TULIP`、`AGAVE`、`SPIRAL`），并用测试守住"`curl` 只改形状、不改端点"（`test_curl_changes_shape_but_keeps_endpoints`）。Blender 版在 `cprdspy/CPR_3D/blender_ellipsoid.py`，逐点误差在 float32 下约 `5e-7`。

---

## 7. 参数速查与常见错误

### 7.1 记号对照（先看这张表，再读旧文档）

| 本文 | `flower.py` / `flower_any.py` | `docs/CPR_Math/petal-ratio-R-over-r.md` | `docs/一般对称中心花的数学及算法.md` |
|---|---|---|---|
| 中心圆半径 `R_c` | `flower_petal(R, ...)` 的第一个参数 | `R_c` | `R` |
| 弧半径 `ρ` | `flower_petal(..., r)` / `petal_any(r=...)` | `ρ` | `r` |
| 圆心距 `D` | `petal_any(d=...)`；`flower_petal` 内部为 `2R sin(π/n)` | `d_c` | `2d`（该文用 `d` 表示半距） |
| 花瓣长 `L` | 未直接暴露 | `R` | `2a`（`a`=半瓣长） |
| 张角 `θ_p` | `β`/`θ_arc` 组合表达 | `θ_p` | `θ`（弧跨度） |
| 交叠小瓣长 `ℓ` | — | `r` | — |

### 7.2 速查公式

| 量 | 公式 |
|---|---|
| 经典花瓣存在条件 | `r ≥ R sin(π/n)` |
| 经典花瓣闭合条件 | `r = R`（唯一） |
| 经典花瓣长度（闭合时） | `L = 2R cos(π/n)` |
| 基部缺口（r≠R） | $2\,\lvert R-r\rvert\sin(\pi/n)$ |
| 透镜恒等式 | `L=2a=√(4ρ²−d²)`，`w=2ρ−d`，`L²=w²+2wd`，`w=L tan(θp/4)` |
| 交叠比（全等两瓣） | `ℓ=L cos(Θ/2)−D sin(Θ/2)`；`L/ℓ=sin(θp/2)/sin((θp−Θ)/2)` |
| n 花瓣相邻交叠比 | `cos(π/n)/cos(2π/n)` |
| 椭圆花瓣闭合 | `cosβ=d/(2b)`，`x0=(a/2b)√(4b²−d²)` |
| 椭圆参数角↔方位角 | `tanφ=(b/a)tanθ` |
| 椭圆多层缩放/相位 | `s_j=ratio^(j−1)`，`(a,b,d)` 同步缩放；相位 `2πi/N+(j−1)π/N`（无 `+π/2`） |
| 椭圆规整 ratio（星形） | `A u²+a²d sinδ·u+a²(d²/4−b²)=0`，唯一正根 `u*`，`ratio=x0/u*`（`δ=π/N`，`A=b²cos²δ+a²sin²δ`） |
| 椭圆规整 ratio（放射） | `A u²+(a²d sinδ−2ab²cosδ)u+a²d²/4=0`，大根 `u*`，`ratio=(a+x0)/u*`；存在条件 `tanδ≤(4b²−d²)/(4ad)` |
| 椭圆规整 ratio（中心 `_c`） | `A u²+B u=0`，`A=cos²δ/a²+sin²δ/b²`，`B=d sinδ/b²−2x0 cosδ/a²`，`u*=−B/A`，`ratio=2x0/u*`；存在条件 `tanδ<(b/a)tanβ` |
| 3D 切口角 | `θ=π/2−π/n`，`x_d=a sinθ`，`y_d=c cosθ` |
| 3D 正投影 | 2D 椭圆花瓣（半轴 `a,c`，`d=2c sin(π/n)`）= 经典 2D 花瓣 `x` 向拉伸 `a/c` |

### 7.3 常见错误清单

1. **把 `flower_petal` 的 `a<r<R` 当成闭合透镜**：它两段弧只在瓣尖汇合，基部缺口 `2(R−r)sin(π/n)`。要闭合请用 `r=R` 或 `petal_any`。
2. **d 记号混乱**：`petal_any(r, d)` 的 `d` 是两支撑圆心的**距离**（方向垂直于花瓣轴）；`oval_petal(a, b, d)` 的 `d` 是两椭圆中心的 y 向距离；旧文 `一般对称中心花` 的 `d` 是圆心距的一半。混用会得到完全不同的胖瘦。（另：`flower_any.py` 里 `petal_any` 的 docstring 写"沿花瓣轴向的间距"，与实现 `(a, ±d/2)` 不符，以公式为准。）
3. **椭圆截断用方位角**：截断必须用参数角 `β`（`cosβ=d/2b`）。用方位角会让端点 `y≠0`，弧接不上（见 §4.2 的 57.6% 例子）。
4. **3D 旋转顺序**：`Rz·Ry·Rx`、先缩放后旋转、`Rz` 最后作用。换顺序 = 换花形。左半片的 `(2x_d−x, −y, z)` 是绕竖直线 180° 的**旋转**（det=+1），不要手改成镜像（det=−1 会翻法向）。
5. **相位差**：`flower()`/`flowers()` 内部额外加了 `+π/2`；`flower_petal` 默认轴在 +x。对照图片与公式时先统一相位。椭圆家族没有这个 `+π/2`（`oval_flowers` 与 §5.3 公式一致）。
6. **3D 不是 2D 挤出**：3D 花瓣是两片椭球冠沿缝铰接，正投影才是 2D 椭圆透镜；正因如此切口角 `θ=π/2−π/n` 与 2D 完全同源。
7. **椭圆多层只缩 a、b 不缩 d**：`oval_flowers` 每层把 `(a,b,d)` **一起**乘 `ratio^(j−1)`；漏掉 `d` 会让各层形状不相似，§5.4 的吻合推导随之失效。
8. **星形/放射的 ratio 混用**：两种模式的二次方程不同、数值差很多（`a=2,b=1,d=0.5,N=6`：星形 1.606 vs 放射 3.033）；放射模式还有存在条件 `tan(π/N)≤(4b²−d²)/(4ad)`，且 `oval_reg_ratio` 的 `rot_by_center` 必须与绘图时一致。
9. **把放射模式 `_a` 当中心汇聚**：`_a` 的内瓣尖在 `a−x0`，椭圆花瓣 `x0=a sinβ<a`，中心必然留洞（`a=1,b=1,d=1.53` 时洞半径 0.356）。要内尖落在原点请用 `_c` 系列（§5.6）；圆透镜 `petal_any` 没有这个问题，因为它的 `x0=a`。

---

## 8. 源码 / 文档索引与校验

### 8.1 源码

| 文件 | 内容 |
|---|---|
| `cprdspy/CPR_matplotlib/Flowers/flower.py` | `flower_petal`、`flower`、`flowers`、`oval_petal_beta`、`oval_petal_a`、`oval_petal`、`oval_petal_c`、`oval_flower`、`oval_flower_a`、`oval_flower_c`、`oval_flowers`、`oval_flowers_a`、`oval_flowers_c`、`rotate_point` |
| `cprdspy/CPR_matplotlib/Flowers/flower_any.py` | `petal_any`、`flowers_any`、颜色工具 |
| `cprdspy/CPR_matplotlib/Flowers/flowers_reg.py` | `flowers_reg`、`flowers_any_reg`、`oval_reg_ratio`、`oval_reg_ratio_c`、`oval_flowers_reg`、`oval_flowers_a_reg`、`oval_flowers_c_reg` |
| `cprdspy/CPR_matplotlib/Flowers/flowers_rot.py` | `flowers_rot`、`flowers_any_rot`、`oval_flowers_c_rot` |
| `cprdspy/CPR_matplotlib/Flowers/flower_fill.py` | 统一填充版（逐层逐瓣配色）：`flowers*_fill`、`oval_flowers*_fill`、`resolve_petal_colors`、`resolve_fill_colors`、`large_first` |
| `cprdspy/CPR_matplotlib/Arcs/arc.py` | `arc`（圆）、`oval_arc`（椭圆弧的旋转+平移） |
| `cprdspy/CPR_3D/ellipsoid_flower.py` | `petal`、`place`、`flower`、`rose_layers`、`ROSE`、`draw_matplotlib`、`draw_plotly` |
| `cprdspy/CPR_3D/web_flower/` | JS 版：`geometry.py`（生成元+curl）、`flower_spec.py`（预设）、`README.md`、`tests/` |
| `cprdspy/CPR_3D/blender_ellipsoid.py` 等 | Blender 后端 |
| `tools/gen_flower_math_figs.py` | 生成 §0–§6 全部配图 |

### 8.2 文档

- `docs/flower-generalization-map.md`：**推广地图**——把本文的"透镜花"推广到超椭圆、摆线、渐开线、常宽曲线、Cassini、球面/双曲、叶序、正多面体与 rotor 的路线图（每个方向含步骤、推导与可运行代码）；
- `docs/CPR_Math/petal-ratio-R-over-r.md`：交叠比 `R/r` 的完整版（含四张推导图与面积数值验算）；
- `docs/椭圆花瓣算法.md`：椭圆花瓣的早期推导（参数角警告、`oval_arc` 用法）；
- `docs/一般对称中心花的数学及算法.md`：一般透镜的另一种写法（`r²=a²+d²`，注意其 `d` 是半距）；
- `docs/CPR_3D/CPR_3D_math.md`、`cprdspy/CPR_3D/web_flower/README.md`：3D 术语与层栈说明。

### 8.3 数值校验记录（本文公式实测）

| 校验项 | 结果 |
|---|---|
| `r=R` 时两弧端点 = `O、T` | 误差 `<1e-15` |
| `r≠R` 时自由端 = `(R−r)(cos(π/n), ±sin(π/n))`，汇合点 = `R cos(π/n)+√(r²−a²)` | 误差 `<1e-12`；`R=1,r=0.82,n=6` 缺口 0.18 |
| `petal_any` 尖端 = `0、2a`，五条恒等式 | 误差 `<1e-12`（例 `ρ=1.3,d=1.1`：`L=2.3558, w=1.5, θp=129.94°`） |
| 交叠公式 vs 直接解交线 | 误差 `<1e-12`（`ρ=1,D=1.2,Θ=64°`：`ℓ=0.720974`，`L/ℓ=2.219221`） |
| n=5,6,7,8,10,12 的 `L/ℓ` | 2.618034, 1.732051, 1.445042, 1.306563, 1.175571, 1.115355（与闭式一致到 `1e-12`） |
| 椭圆端点 `y=0`、`x=±x0` | 误差 `<1e-9`（`a=3,b=1.15,d=1.4`：`β=52.5048°`，`x0=2.380211`） |
| 椭圆规整 ratio 落弧回代 | 星形/放射残差 `<3e-15`（解析根直接代入椭圆方程） |
| 星形 ratio 恒有解与 `N→∞` 极限 | `N=2000` 时 1.000815→1；`d=0,a=b` 恒为 1.000000 |
| 放射模式无解检测 | `(a,b,d,N)=(3,1.15,1.4,16)`：`tan(π/16)=0.19891 > 0.19821` → `ValueError`；`N=2` 亦抛错 |
| `oval_flowers` 层缩放与相位 | 36 片；第 j 层 `(a,b,d)` 均 ×`ratio^(j−1)`，相位 `+(j−1)π/N`（逐片核对） |
| `oval_flowers_a` / `oval_flowers_a_reg` | 等价于 `rot_by_center=False`：层缩放、相位逐项一致；`a=2,b=1,d=0.5,N=6` 放射 ratio `3.032740` |
| `_c` 几何：内尖 `0`、外尖 `2x0` | 误差 `<1e-12`（`oval_petal_c` 两弧端点在原点与 `2x0`，旋转任意角度仍闭合） |
| `_c` 规整 ratio 落弧回代 | 残差 `<3e-15`；用户参数 `(1,1,1.53,12)` → 1.518621，`(1,2,2,12)` → 1.065695 |
| `_c` 无解检测与 `N→∞` 极限 | `(3,1,0.5,3)`：`tan(π/3)=1.732 > 1.290994` → `ValueError`；`N=2000` 时 ratio→1 |
| `oval_flowers_c` 层缩放/相位、`_rot` 角度 | 逐片核对：`(a,b,d)` ×`ratio^(j−1)`，相位 `i·2π/N+(j−1)π/N`；`_rot` 为 `i·2π/N+j·theta` |
| `oval_flowers*_fill` 配色与绘制顺序 | 4 个填充版均按 `large_first` 先大后小；逐层 `colors` / `fill_colors` 回代一致（`tests/test_flower_oval.py`） |
| 3D 缝边曲线 = 2D 花瓣 `x` 向拉伸 `a/c` | 参数点误差 `<1e-12` |
| 3D 两半镜像 `left=(2x_d−x,−y,z)` | `allclose` |
| `rose_layers(5,12)` vs 手工 `ROSE` | `scale` 最大差 0.182，`rx` 最大差 7.5° |
| `curl` 端点保持 | `v(0)=0`、`v(1)=θ`，误差 `<1e-12`（`curl∈{0.6,1,1.5}`） |

配图重生成：`python tools/gen_flower_math_figs.py`（输出 `docs/images/flower-math/fig*.png`）。
