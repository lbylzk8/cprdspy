# cprdspy API 参考

所有签名均为在本仓库实测导出（cprdspy 0.3.8）。分三节：**matplotlib 版**（出 PNG）、**plotly 版**（出 HTML），以及 **rotation / move / rotor 内核**。

## 通用约定

- `use_degree=True`（默认）→ 角度参数用**度**；`False` → 用**弧度**。
- `direction`：`"ccw"` 逆时针 / `"cw"` 顺时针 / `"both"` 双向对称绘制。
- `rotation` / `theta` 单位跟随 `use_degree`。
- 颜色接受 `"b"`、`"#0f0"`、`"#2ec4b6"` 等 matplotlib 颜色串。
- `points` 是采样点数（越大越平滑），`alpha` 透明度，`linewidth` 线宽。
- 带 `_fill` 后缀的版本额外吃 `fill_color` / `fill_alpha` / `edge_color` / `edge_width`。

---

# 一、matplotlib 版

导入：`from cprdspy.CPR_matplotlib import *`（或 `from cprdspy import xxx_mpl`）

> ⚠️ 带 `*` 的函数**不接受** `ax=`，只画在 `plt.gca()`。统一用 `plt.sca(ax)`。

## Flowers 花朵

```
flower_petal(R=1, r=1, n=4, rotation=0, color='#0f0', alpha=1, center=(0,0),
             points=1000, linestyle='-', linewidth=1, label=None, marker=None, ...,
             ax=None, plot_center=False, use_degree=True, plot=True,
             direction='ccw', return_petal=False, **kwargs)
flower_petal_fill(...)              # 同签名 + fill_color/fill_alpha/edge_*
flower(R=1, r=1, n=4, N=12, rotation=0, color='#0f0', alpha=1, center=(0,0),
       points=1000, linestyle='-', linewidth=1, ...,
       ax=None, plot_center=False, center_color='#0f0', center_size=8,
       use_degree=True, plot=True, direction='ccw', return_petal=False, **kwargs)
flower_fill(...)
flowers(R=1, r=1, n=4, ratio=√2, M=3, N=12, color='b', alpha=1,
        theta=0,                                  ★ 不是 rotation！
        center=(0,0), points=1000, linestyle='-', linewidth=1, ...,
        ax=None, plot_center=False, center_color='r', center_size=5,
        use_degree=False,                         ★ 默认弧度制！
        plot=True, direction='ccw', return_flower=False, **kwargs)
oval_petal(a=2, b=1, d=0.5, rotation=0, rot_by_center=True, color='#0f0', ...,
           ax=None, use_degree=True, plot=True, **kwargs)
oval_petal_fill(a=2, b=1, d=0.5, rotation=0, ..., fill_color=None, fill_alpha=0.3, ...)
oval_petal_a(a, b, d, rotation=0, use_degree=True, color='b', alpha=1, center=(0,0), points=1000)
oval_flower(a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True, color='#0f0', alpha=1,
            center=(0,0), points=1000)         # ★ 无 ax，且无样式参数，签名止于 points
oval_flower_a(...)                             # ★ 同上
oval_flower_fill(a=2, b=1, d=0.1, n=12, rotation=0, ..., fill_color=None,
                 fill_alpha=0.3, edge_color=None, linewidth=1, ...)   # 要线宽用这个
oval_flower_a_fill(...)
flowers_any(r=1, d=0.5, ratio=√2, M=3, N=12, theta=0, ...,
            use_degree=False)                 # ★ 任意宽度花瓣，theta 默认弧度
flowers_any_fill(...)                         # + fill_color/fill_colors/fill_alpha/edge_*
flowers_any_reg(r=1, d=0.5, M=3, N=12, theta=0, ...)   # 逐层收窄的规整版
flowers_any_rot(r=1, d=0.5, ratio=√2, M=3, N=12, theta=0, rotation=0, ...)  # 角度步长版
oval_petal_c(a=2, b=1, d=0.5, rotation=0, ...)         # 中心汇聚花瓣（内尖在原点）
oval_flower_c(a=2, b=1, d=0.1, n=12, rotation=0, ...)  # 中心汇聚椭圆花（无样式参数）
oval_flower_c_fill(...)
oval_flowers_c(...) / oval_flowers_c_reg(...) / oval_flowers_c_rot(...)
oval_reg_ratio_c(a, b, d, N)                  # 中心汇聚模式的层间比值闭式
```

**参数语义**
- `R` 花瓣外接圆半径；`r` 花瓣弧半径。`r > R·sin(π/n)` 才能正常成瓣。
  `r ≈ R` → 经典圆弧瓣；`r < R` → 内凹尖瓣；`r > R` → 饱满外凸瓣（`flower_petal` 内部按 `r vs R·sin(π/n)` 分支）。
- `n` 花瓣数；`N` 用于 `flower`/`flowers` 的弧分段控制。
- `ratio` 多层缩放比，`M` 层数（`flowers` / `stars`）。
- `a, b` 椭圆半长/半短轴；`d` 椭圆花瓣的偏移量（控制花瓣离心的程度）。
- ⚠️ **相位参数命名不一致**：`flower_petal` / `flower` / `oval_*` 用 `rotation`（默认度），
  `flowers` 用 `theta`（默认**弧度**），`stars` 用 `rotation`（默认度，内部转发到 `flowers` 的 `theta`）。

## Circles 圆与椭圆

```
circle(radius=1, color='#0F0', alpha=1, center=(0,0), points=100, linestyle='-',
       linewidth=1, ..., ax=None, **kwargs)
circle_fill(radius=1, ..., fill_color=None, fill_alpha=0.3, ...)
draw_circle(radius=1, color='#0F0', ..., center=(0,0), points=100)      # 无 ax/无返回值
circle_p(center, point, color='b')                                       # 无 ax
ellipse(a=2, b=1, rotation=0, use_degree=True, color='#0f0', alpha=1,
        center=(0,0), points=1000)
ellipse_fill(a=2, b=1, rotation=0, ..., fill_color=None, fill_alpha=0.3, ...)
concentric_circles(center=(0,0), n=3, radius=1, param=0.5, mode='arithmetic',
                   direction='both', color='#0F0', marker='o', alpha=1, points=200,
                   linestyle='-', linewidth=1, ax=None, show_center=True, **kwargs)
concentric_ellipse(center=(0,0), n=3, a=2, b=1, param=0.5, mode='arithmetic',
                   direction='both', rotation=0, ...)
```

- `concentric_circles` / `concentric_ellipse`：`n` 层数，`param` 层间步长。
  `mode="arithmetic"` 等差（半径 = `radius + param·i`）；`mode="geometric"` 等比（半径 × `param^i`）。
- `direction="both"` 同时向内向外展开，`"in"` 只向内，`"out"` 只向外。
- `show_center` 是否画最内层。

## Arcs 弧

```
arc(r=1, angle1=45, angle2=135, rotation=0, color='#0f0', alpha=1, center=(0,0),
    points=1000, linestyle='-', linewidth=1, ..., ax=None, use_degree=True,
    plot=True, direction='ccw', return_arc=False, **kwargs)
arc_inverse(...)                    # 同上，direction 默认 'cw'
arc_point(center=(0,0), point1=(1,0), point2=(-1,0), color='#0f0', ..., direction='ccw', ...)
arc_point_inverse(...)
arc_dot(r=1, angle1=45, angle2=135, rotation=0, color='#0f0', ..., markersize=6, ...)
arc_dot_inverse(...)
arc_rotate(r=1, angle1=45, angle2=135, rotation=0, color='#0f0', alpha=1, center=(0,0),
           points=1000, ..., ax=None, use_degree=True, plot=True, direction='ccw',
           return_arc=False, **kwargs)
oval_arc(a=2, b=1, angle1=45, angle2=135, angle=0, color='#0f0', alpha=1, center=(0,0),
         points=1000, ..., ax=None, use_degree=True, plot=True, **kwargs)
```

- **`arc_rotate` 是本库最好用的构图函数**：把弧的 `angle2` 端点锚定到 `center`，再整体绕原点旋转 `rotation`。
  `for i in range(k): arc_rotate(center=(0,0), angle1=30, angle2=150, rotation=i*360/k)` 直接得到旋转对称的弧花。
  `center` 非原点时，弧的一端固定在 `center` 处。
- `arc_point` 用两个点（而非角度）确定弧，圆心默认原点。
- `arc_dot` 只画弧上的等分点，不连线（`marker` 控制点形）。

## Spirals 螺线 ★ 全部无 `ax=`

```
logSpiral(n=4, a=1, b=1, cyc=0.5, color='b', theta=0, rotation=0,
          direction='both', alpha=1, linewidth=1.0, use_degree=True)
nSpiral(n=4, a=1, N=4, cyc=0.5, color='b', theta=0, rotation=0,
        direction='both', linewidth=1.0, use_degree=True)
nSpirals(n=4, N=4, cyc=0.5, color='b', theta=0, rotation=0,
         direction='both', linewidth=1.0, use_degree=True)
calla_petal(n=4, a=1, cyc=1.25, theta=0, color='b', rotation=0,
            direction='both', linewidth=1.0, use_degree=True)
calla(n=4, a=1, cyc=1.25, N=12, theta=0, colors=[...12 个颜色...], rotation=0,
      direction='both', linewidth=1.0, use_degree=True)
```

- `n` 对称数（螺线「臂」数）；`cyc` 周期数（越大转得越多、越密）；`theta` 相位。
- `logSpiral`：对数螺线。`a` 缩放、`b` 增长率。
- `nSpiral` / `nSpirals`：N 边形螺线 / 多头螺线；`calla` 是马蹄莲状多瓣组合（`colors` 长度需与 `N` 匹配）。

## Waves 波形

```
wave(A=1, F=3, P=12, rotation=0, use_degree=True, mode='geometric', direction='both',
     color='#0f0', alpha=1, R=1, center=(0,0), points=1000, linestyle='-',
     linewidth=1, ax=None, show_center=True, **kwargs)
wave_ari(...)    # mode='arithmetic'
wave_geo(...)    # mode='geometric'
wave_wave(...)   # 波形叠加，视觉最复杂
wave_fill(...) / wave_ari_fill(...) / wave_geo_fill(...) / wave_wave_fill(...)
```

- `A` 振幅系数（相对 `R`），`F` 频率（同心层数），`P` 每层点数（圆周上的偏移位置数）。
- `A` 取 `0.15~0.25`、`F` 取 `3~5`、`P` 取 `12~16` 比较好看；`A` 过大线条会互相穿插糊成一团。

## Stars 星形

```
star(R=1, r=1, n=4, N=12, rotation=0, use_degree=True, color='#0F0', ..., ax=None, points=4, **kwargs)
stars(R=1, r=1, n=4, ratio=√2, M=3, N=12, ...)
```

> 签名里有 `ax` 但**内部没往下传**，等于无效。`star` 直接转发给 `flower`，`stars` 转发给 `flowers`。
> 用 `plt.sca(ax)` 控制目标 axes。

## Dots 点阵

```
n_dots(n=12, R=1, a=1, b=1, p=2, q=2, rotation=0, use_degree=True,
       shape='circle', center=(0,0)) -> Dots
n_dots_array(n=12, m=3, R=1, a=1, b=1, p=2, q=2, rotation=0, d_rotation=0,
             use_degree=True, shape='circle', direction='both', center=(0,0)) -> Dots
draw_dots(dots, color='b', size=100, alpha=1, color_by=None, cmap=None,
          show=True, ax=None, **kwargs) -> PathCollection
draw_n_dots_array(n=12, m=3, R=1, ..., color='b', size=100, alpha=1,
                  color_by=None, cmap=None, ax=None, **kwargs)   # ★ 无 show 参数
```

- `Dots` 是点集容器，**支持 `+` 拼接**：`n_dots(4,1) + n_dots(6,1.5) + n_dots(12,2)`。
- `n` 点数，`R` 半径，`a/b` 椭圆半轴，`p/q` 超椭圆指数（`shape="superellipse"` 时生效）。
- `shape` 支持 `"circle"` / `"ellipse"` / `"superellipse"`。
- `draw_dots` 的 `color_by` 是最出效果的功能，可取 `"index"` / `"angle"` / `"radius"` / `"x"` / `"y"`，
  配 `cmap="hsv"` / `"viridis"` / `"plasma"` / `"twilight"` 得到渐变点阵。
- ⚠️ `draw_dots` 默认 `show=True` 会调 `plt.show()`，脚本里传 `show=False`。

## Lines 连线

```
connect(dots, closed=True) -> Lines          # 按序连接，closed 闭合
connect_all(dots) -> Lines                   # 全连接（每对点）
draw_lines(lines, color='g', alpha=1, linewidth=1, linestyle='-', label=None,
           color_by=None, cmap=None, ax=None, show=True, **kwargs)
multi_polygon(n=6, m=3, R=1, a=1, b=1, p=2, q=2, rotation=0, d_rotation=0,
              shape='circle', direction='both', center=(0,0)) -> Lines
metatron_cube(n=6, m=3, rotation=0, center=(0,0)) -> Lines
krystal_cube(n=6, m=3, R=1, ..., d_rotation=None, shape='circle', ...) -> Lines
swastika(n=3, R=1, rotation=0) -> Lines
swastika_lines(n=3, R=1, rotation=0) -> Lines
draw_multi_polygon(n=6, m=3, ..., show=True, ax=None, ...)
draw_metatron_cube(n=6, m=3, rotation=0, center=(0,0), color='g', ..., show=True, ax=None, ...)
draw_krystal_cube(n=6, m=3, rotation=0, direction='both', center=(0,0), color='#0f0', ..., show=True, ax=None, ...)
draw_swastika(n=3, R=1, rotation=0, color='b', ..., show=True, ax=None, ...)
draw_swastikas(...)
```

- `Lines` 也**支持 `+` 拼接**。
- `multi_polygon` / `metatron_cube` / `krystal_cube`：`n` 每层点数，`m` 层数。`metatron_cube` 是对数层同心圆点阵的全连接，
  `krystal_cube` 在此基础上加旋转错位。
- `draw_lines` 的 `color_by` 与 `draw_dots` 语义相同，可做渐变线。
- ⚠️ 所有 `draw_*`（Lines 系列）默认 `show=True`，脚本里传 `show=False`。

## rotation 任意图形 → 花瓣 → 多彩层花（0.3.8）

导入：`from cprdspy.CPR_matplotlib.rotation import ...`（顶层同名 + `_mpl`，类 `Shape` 例外）。
角度约定：`shape_*` / P2 / P3 **默认度**；`points.py` 底层与 `twist` **默认弧度**。

```
Shape(pts, tip, r_tip, closed=True)          # 数据容器：逆时针、首尾不重复

# P1：任意图形 → 单位花瓣
shape_petal(source, *, n=1000, t_range=(0, 2π), center='anchor',
            tip='auto', normalize=True, symmetrize=False, closed=True) -> Shape
as_shape(obj, n=None, closed=True) -> Shape   # 轻量包装，不定心/不归一化

# 四个变换：Shape 进 Shape 出，点集进点集出
shape_translate(obj, dx=0.0, dy=0.0)
shape_rotate(obj, angle, *, center=(0,0), use_degree=True)
shape_reflect(obj, axis='x', *, center=(0,0), use_degree=True)   # 'x'/'y'/'origin'/角度
shape_scale(obj, sx=1.0, sy=None, *, center=(0,0))

# P2 / P3
shape_orbit(shape, N=6, *, rotation=0.0, use_degree=True, closed=True) -> (N,K,2)
shape_flowers(shape, N=6, M=3, *, ratio=None, twist=None, rotation=0.0,
              offset=0.0, overlap=0.0, geometry='geo', closed=True,
              use_degree=True, color='#0f0', alpha=1.0, fill=False,
              linewidth=1.0, center=(0,0), ax=None, plot=True) -> (M,N,K,2)
layer_scales(M=3, ratio=1.3, *, geometry='geo') -> (M,)

# 自动咬合
shape_reg_ratio(shape, N=6, *, twist=None, offset=0.0, overlap=0.0) -> float
boundary_radius(pts, angle, *, closed=True, atol=1e-12) -> float | None

# 海龟桥接
shape_from_move(draw, *, n=900, stroke=None, closed=True, center='anchor',
                tip='auto', normalize=True, symmetrize=False,
                fig=None, ax=None, move_class=None) -> Shape
move_strokes(draw, *, fig=None, ax=None, move_class=None) -> list[ndarray]
```

**参数语义**
- `center`：`"anchor"`（原点即花心，默认）、`"bbox"`、`"centroid"`、`(x, y)`。
- `tip`：`"auto"`（离花心最远点；开放曲线取较远端点）或显式 `(x, y)`。
- `symmetrize=True`：开放曲线关于首尾连线镜像成闭合花瓣；与 `closed=False` 互斥。
- `closed=False`：保留开口（风车/扇面），不补弦、不强制逆时针。
- `ratio=None`：自动算咬合值；`M=1` 时跳过。射线打不到花瓣会抛 `ValueError`。
- `offset`：`0` 星形 / 正值放射 / `1` 中心汇聚；参与缩放，层间保持相似。
- `twist`：层间错位角（**弧度**），默认 `π/N`；`0` 时层间对齐。
- `color`：单色 / 长度 `M`（逐层）/ 长度 `M*N`（逐片）；`fill=True` 用 `PolyCollection`。

## 全局配置（plotly 专用）

```python
from cprdspy import config, set_theme, get_available_themes, apply_config, reset_config

get_available_themes()   # ['classic','dark','deep_sea','cyberpunk','aurora','sunset','forest']
set_theme('cyberpunk')
config.line_width = 3
config.num_points = 1000
config.show_grid = False
config.show_axis = False
config.equal_aspect = True
apply_config(fig)        # ★ 必须显式调用才生效
reset_config()
```

主题配色（`colorway` 顺序即推荐用色）：

| 主题 | 背景 | 主色 |
|---|---|---|
| `classic` | `#FFFFFF` | `#1f77b4` `#ff7f0e` `#2ca02c` |
| `dark` | `#1f2630` | `#00b4ff` `#ff7c00` `#00ff7f` |
| `deep_sea` | `#0A192F` | `#64FFDA` `#48BEFF` `#7494EA` |
| `cyberpunk` | `#000000` | `#00FF00` `#FF00FF` `#00FFFF` |
| `aurora` | `#232D3F` | `#8FBCBB` `#88C0D0` `#81A1C1` |
| `sunset` | `#2D142C` | `#EE4540` `#C72C41` `#801336` |
| `forest` | `#2F4538` | `#8CB369` `#F4E285` `#F4A259` |

---

# 二、plotly 版

导入：`from cprdspy import circle, logSpiral, ...`（无后缀）

> 全部**返回 `go.Figure`**，不自动显示、不自动套主题。需要手动合并 trace 并 `apply_config()`。
> kaleido 未安装 → 只能 `write_html()` 或 `show()`，不能 `write_image()`。

## 图元

```
circle(center, radius, color=None, width=None, opacity=None, name=None) -> Figure
circle_from_point(center, point, **kwargs)
concentric_circles(center, n, d, radius, direction='both', **kwargs)
concentric_circles_geometric(center, n, q, radius, direction='both', **kwargs)
arc(center, point1, point2, color='blue', width=2, dash=..., ...)        # 按两点定弧
arc_inverse(center, point1, point2, ...)
arc_degree(center, radius, angle1, angle2, color='blue', ...)           # 按角度定弧
arc_degree_inverse(center, radius, angle1, angle2, ...)
```

注意 plotly 版 `circle(center, radius)` 的 `center` 是**必填位置参数**，与 mpl 版 `circle(radius=1)` 不同。

## 点阵

```
n_points(n, radius, theta=0) -> List[[x, y]]
line_n_points(n, radius, theta=0) -> List[[x, y]]
n_points_array(n, m, direction='both', theta=0)
n_points_array_rotate(n, m, direction='both', alpha=0, theta=0)
draw_points(points, color=None, size=None, opacity=None, ...) -> Figure
colorful_dots(points, colors, size=None, opacity=None, symbol=None) -> Figure
draw_n_points_array(n, m, direction='both', theta=0, color=None, ...) -> Figure
```

## 连线

```
connect_points(points, mode='all', show_points=False, line_...=..., ...) -> Figure
   # mode: 'all' 全连接 / 'sequence' 顺序连 / 'closed' 闭合
multi_polygon(n, m, direction='out', alpha=0, theta=0, color=None, ...)
metatron_cube(n, m, theta=0, color=None, width=None, opacity=None, ...)
swastika(n, radius=1, theta=0, color=None, ...)
multi_swastika(n, m, radius=1, theta=0, color=None, ...)
```

## 螺线

```
logSpiral(n, cyc, color='blue', theta=0, direction='both', symmetry=True, width=None, opacity=None, ...)
logSpiral_in(...) / logSpiral_out(...)
n_spiral(n, N, cyc, color, theta=0, symmetry=True, width=None, opacity=None, ...)
n_spiral_rotate(n, N, cyc, color, alpha=0, theta=0, direction=..., ...)
n_spiral_rotate_in(...) / n_spiral_rotate_out(...)
chrysanthemum_petal(n, cyc, theta, color, width=None, opacity=None, ...)
chrysanthemum_by_petal(n, cyc, N, theta, colors, width=None, opacity=None, ...)
rodincoil(R, r, n, color='blue', theta=0, width=None, opacity=None, ...)
rodincoil_colorful(R, r, n, colors, theta=0, width=None, opacity=None, ...)
```

注意 plotly 版 `logSpiral(n, cyc, ...)` 只有两个必填参数（mpl 版是 `n, a, b, cyc`）。

## 花朵

```
n_flower_petal(center, R, r, n, theta=0, color=None, width=None, opacity=None, ...)
n_flower_arc(center, R, r, n, theta=0, ...)
n_flowers_flower_arc_with_field(center, R, r, n, theta=0, ...)
one_flower_petal(center, R, r, n, theta=0, ...)
one_flower_arc(center, R, r, n, theta=0, ...)
one_flower_flower_arc_with_field(center, R, r, n, theta=0, ...)
flowers_flower_by_petal(center, R, r, N, n, theta=0, ...)
flowers_flower_by_arc(center, R, r, N, n, theta=0, ...)
flowers_flower_by_flower_arc_with_field(center, R, r, N, n, theta=0, ...)
flowers_flower_by_petal_multi(center, R, r, n, ratio, M, N, theta=0, ...)
flower_by_petal_fill(center, r, M, N, n, theta=0, fill_color=..., ...)
n_lily_petal_fill(center, r, n, theta=0, fill_color=..., ...)
```

`center` 均为必填位置参数，通常是 `(0, 0)`。

## 波形

```
wave_circle_arithmetic(A, F, P, color=None, theta=0, R=1, direction='both', ...)
wave_circle_geometric(A, F, P, color=None, theta=0, R=1, direction='both', ...)
wave_circle_ari(A, F, P, color, theta=0, R=1, **kwargs)
wave_circle_pro(A, F, P, color, theta=0, R=1, **kwargs)
   # _o 后缀 = out 单向，_i 后缀 = in 单向
```

---

# 三、move / rotor / motion 内核

## move：后端无关海龟（0.3.7）

导入：`from cprdspy.move import Move, done, save_html, available_backends`。

```python
m = Move(backend="matplotlib")      # "qt" 需 cprdspy[qt]；"web" 走本地 HTTP + 浏览器
m.speed(0)
m.forward(120); m.left(170); m.circle(40, 120)
m.goto(0, 0); m.penup(); m.goto(80, 80); m.pendown()   # 抄抬笔分段由 shape_from_move 处理
done()
```

- 过程式 API：`forward` / `back` / `left` / `right` / `circle` / `goto` / `penup` /
  `pendown` / `speed` / `begin_fill` / `bgcolor` … 与标准库 turtle 同名。
- 三后端：`matplotlib`（静态/嵌入已有 Figure）、`qt`（PySide6 窗口）、`web`（浏览器 Canvas）。
- `save_html(filename)` 把 web 画布导出为独立 HTML。
- 旧的 `cprdspy.CPR_matplotlib.Move` 仍在（顶层名 `Move_mpl`），与 `cprdspy.move` 互不影响。
- 把笔迹变成花瓣：`shape_from_move(draw, move_class=None)`（默认旧 matplotlib Move，
  传 `cprdspy.move.Move` 可切三后端）。

## rotor / motion / motion_rotor：旋转内核

```python
from cprdspy import (make_rotor, rotor_trace, rotor_curvature,
                     rotor_plot_mpl, rotor_plot_3d_mpl)

comp = make_rotor([1, 0.5, 0.3], [5, -7, 11], phase=[0, 0.6, 1.2])   # 2D 转子叠加
rotor_plot_mpl(comp, color_by="arc_length", cmap="plasma", linewidth=2)

comp3 = make_rotor([0.7, 0.65, 0.6], [4, 5, -7], plane=["xy", "yz", "zx"])
rotor_plot_3d_mpl(comp3, color_by="arc_length", cmap="viridis")
```

- 构造：`make_rotor` / `rotor_from_spectrum`；类 `Rotor2D` / `RotorComposition` /
  `Rotor3D` / `Rotor3DComposition`；高维 `RotorClifford*`（需 `cprdspy[nd]`）。
- 分析：`rotor_trace` / `rotor_velocity` / `rotor_acceleration` / `rotor_curvature` /
  `rotor_torsion` / `rotor_arc_length` / `rotor_total_length`。
- 绘图：`rotor_plot`（统一入口）/ `rotor_plot_mpl` / `rotor_plot_plotly` /
  `rotor_plot_3d_mpl` / `rotor_plot_3d_plotly` / `plot_rotor_chain`。
- 运动：`from cprdspy.motion import rose, decompose`；预设 `rose` / `lima_con` /
  `epitrochoid` / `lissajous` / `trefoil` / `torus_knot` / `ellipse` / `circle`。
- 统一内核：`from cprdspy.motion_rotor import HybridAtom, spiral, torus_knot`；
  分解 `hybrid_decompose` / `_fft` / `_prony`。
- 顶层的 rotor/motion 名字**不带 `_mpl`**，`rotor_plot_mpl` 这类绘图函数后缀已标明后端。

