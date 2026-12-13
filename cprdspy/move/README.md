# cprdspy/move — 一套 API，三种画布（matplotlib / Qt / Web）

> 顶层入口：`cprdspy.move`（本包）。注意 `cprdspy.Move_mpl` 是**另一份** Move
> （`CPR_matplotlib` 的 matplotlib 专用版），不是本包的 `Move`。三份 Move 的关系见下文。

## 这个目录提供什么

由 Tkinter 版 `turtle.py` 改写而来，核心变化是**把画布层从海龟逻辑里拆出去**：
`TNavigator` / `TPen` / `RawMove` / `MoveScreen` 只负责几何与状态，
真正落笔的 `BasePainter` 由后端提供。于是同一套 turtle API 能跑在三种画布上：

| 后端 | 依赖 | 窗口 | 动画机制 | 导出 | 适合 |
|---|---|---|---|---|---|
| `matplotlib`（默认） | matplotlib | matplotlib 窗口 / notebook | 每次操作后重绘 | `savefig()` 图片 | 静态图、notebook、画进已有 Figure |
| `qt` | PySide6 或 PyQt6（`pip install cprdspy[qt]`） | 原生桌面窗口 | `QGraphicsView` + 定时器，脏区重绘 | PNG | 桌面实时动画、键鼠交互 |
| `web` | **无额外依赖**（Python 侧只起本地 HTTP + SSE） | 浏览器标签页 | HTML5 Canvas，60fps | `save_html()` 独立 HTML | 分享、投屏、远程演示 |

## 30 秒跑通

对象式（和 `turtle.Turtle` 一致）：

```python
from cprdspy.move import Move, done

m = Move()                       # 默认后端，等价 Move(backend="matplotlib")
m.speed(0)
for _ in range(36):
    m.forward(120)
    m.left(170)
done()                           # matplotlib 里显示窗口；qt/web 进入事件循环
```

过程式（和 `turtle` 模块同名函数）：

```python
from cprdspy.move import *

use_backend("web")               # 换后端
fd(100); lt(90); fd(100)
pencolor("#e76f51"); pensize(3)
dot(10)
done()
```

换后端不用改一行业务代码：

```powershell
python -m cprdspy.move.demo                  # 默认后端
python -m cprdspy.move.demo --backend web     # 浏览器
python -m cprdspy.move.demo --backend qt      # PySide6 窗口
python -m cprdspy.move.demo --backend web --save-html demo.html
```

## 选哪个后端

三种切换方式，优先级从高到低：

```python
m = Move(backend="web")          # 1) 构造时指定（最局部）
use_backend("qt")                # 2) 进程内全局切换（会重置默认屏幕）
# 3) 环境变量 CPRDSPY_MOVE_BACKEND=web（进程启动时读一次）
```

别名与探测：

```python
from cprdspy.move import available_backends, current_backend, qt_unavailable_reason

available_backends()   # {'matplotlib': True, 'qt': False, 'web': True}
current_backend()      # 'matplotlib'
qt_unavailable_reason()  # 装了 PySide6 却导入失败时，返回底层异常（如 DLL load failed）
```

| 别名 | 归一化为 |
|---|---|
| `mpl` / `agg` / `matplotlib` | `matplotlib` |
| `pyside` / `pyside6` / `pyqt` / `pyqt6` / `qta` / `qtagg` | `qt` |
| `js` / `browser` / `html` / `canvas` / `web` | `web` |
| `auto` | 有 Qt 用 `qt`，否则 `matplotlib` |

`qt_available()` 不只看包装没装，还会**真导入一次** `backends.qt`——某些环境里 PySide6 装着但
`vcruntime` 版本不匹配，会以 `DLL load failed` 失败，这种也算不可用。结果会缓存，修好后要重启解释器。

## 导入方式

| 写法 | 说明 |
|---|---|
| `from cprdspy.move import Move, done` | 最常用 |
| `from cprdspy import move, Move_mpl` | 顶层直达；`move` 是本包，`Move_mpl` 是**旧版**（matplotlib 专用） |
| `from cprdspy.move import *` | 过程式：`fd` / `lt` / `circle` / `pencolor` / `done` … 与 turtle 同名 |
| `import cprdspy.move as mv` | 想用 `mv.Move` / `mv.available_backends` 全限定名 |
| `from cprdspy.move.backends import create_painter` | 只要画布，不要海龟 |

## 三份 Move，别搞混

仓库里其实有三份海龟实现，`cprdspy/move` 是最新的那份：

| | `cprdspy.move`（本目录） | `cprdspy.CPR_matplotlib.Move` | `.../Move/turtle.py` |
|---|---|---|---|
| 定位 | 后端无关的重写版 | matplotlib 专用旧版 | Tkinter 原稿 |
| 后端 | matplotlib / Qt / Web | 只有 matplotlib | 只有 Tkinter |
| 导出名 | `cprdspy.move.Move` | `cprdspy.CPR_matplotlib.move_Move` | 不对外导出 |
| 顶部入口 | `cprdspy.move` | `cprdspy.CPR_matplotlib.move_Move` / 顶层 `cprdspy.Move_mpl` | 无 |

两份 `Move` 的方法名基本一一对应，所以脚本迁移通常只改 import。

`turtle` 的老类名也保留了，但**只在子模块里**（刻意不进包级 `__all__`，避免污染星号导入）：

```python
from cprdspy.move.move import Turtle, TurtleScreen, RawTurtle, ScrolledCanvas
# Turtle is Move  →  True
```

包级 `cprdspy.move.Turtle` 会 `AttributeError`，这是有意为之。

## Move 对象常用方法

| 分类 | 方法 |
|---|---|
| 移动 | `forward/fd`、`back/bk`、`goto/setpos`、`setx`、`sety`、`home`、`circle(radius, extent, steps)` |
| 转向 | `left/lt`、`right/rt`、`setheading`、`heading` |
| 查询 | `pos`、`xcor`、`ycor`、`distance`、`towards`、`isdown`、`isvisible` |
| 画笔 | `penup/pu`、`pendown/pd`、`pensize/width`、`pencolor`、`fillcolor` |
| 填充 | `begin_fill`、`end_fill` |
| 装饰 | `dot`、`stamp`、`write(arg, move=False, align=, font=)`、`shape`、`shapesize`、`shapetransform`、`hideturtle`、`showturtle` |
| 其它 | `speed`、`undo`、`clone`、`screen`（取屏幕对象） |

`speed(0)` 只是"不插帧"，不等于"不重绘"——见下面的动画三件套。

## 屏幕对象（`m.screen`）

| 分类 | 方法 |
|---|---|
| 窗口 | `setup(width, height, startx, starty)`、`screensize`、`title`、`bgcolor`、`window_width`、`window_height`、`bye` |
| 动画 | `tracer(n, delay)`、`delay(ms)`、`update()` |
| 事件循环 | `mainloop()`（过程式 `done()` 就是它） |
| 交互 | `onclick`、`ondrag`、`onkey`、`onkeypress`、`listen`、`textinput`、`numinput` |
| 坐标 | `setworldcoordinates(llx, lly, urx, ury)` |

小例子（来自 `demo.py`）：

```python
screen = m.screen
screen.setup(width=900, height=640)
screen.title("cprdspy.move")
screen.bgcolor("#10131a")
screen.tracer(1)

def on_click(x, y):
    m.penup(); m.goto(x, y); m.pendown()
    m.circle(12)
    screen.update()

screen.onclick(on_click)
screen.listen()
screen.mainloop()
```

## 动画三件套：`tracer` / `delay` / `update`

| 调法 | 效果 |
|---|---|
| 什么都不做 | 每次操作都触发一次重绘（慢，但所见即所得） |
| `screen.tracer(0)` | 关掉自动重绘，画完手动 `screen.update()` 一次 |
| `screen.tracer(n)` | 每 n 次操作才重绘一次 |
| `screen.delay(ms)` | 每次操作后 sleep，用于"慢慢画"的演示效果 |
| `m.speed(0)` | 海龟自身不逐帧插值（但重绘频率仍由 tracer 决定） |

画几百条线的螺旋时，`tracer(0)` + 一次性 `update()` 通常快一个数量级。

## 接进自己的 matplotlib 图

`fig` / `ax` 一旦给了，后端就固定为 matplotlib——这也是唯一能画进**已有**图形的后端：

```python
import matplotlib.pyplot as plt
from cprdspy.move import Move

fig, ax = plt.subplots(figsize=(6, 6))
m = Move(fig=fig, ax=ax)          # 画在给定的坐标轴上
for i in range(60):
    m.forward(3 * i)
    m.left(23)
ax.set_aspect("equal")
fig.savefig("spiral.png", dpi=200)
```

配套的模块级取值（注意它们**只认默认屏幕**）：

```python
from cprdspy.move import get_figure, get_axes, savefig

get_figure()   # 默认屏幕（Move() 无参建出来的那个）的 Figure，非 matplotlib 后端为 None
get_axes()     # 同上
savefig("out.png", dpi=200)   # matplotlib→图片，qt→PNG，web→HTML
```

两个容易踩的点：

- `Move(fig=fig, ax=ax)` 建的是**另一块**屏幕，不在 `get_figure()` 的视野里。要拿那张图请直接用
  `fig` / `ax`，或者 `m.screen.painter.fig` / `.ax`；
- `Move(fig=..., ax=...)` 会按 `(fig, ax)` **复用**屏幕，同一对 fig/ax 上反复 `Move()` 拿到的是
  同一个屏幕（也就同一条海龟的落笔状态）。

## 导出

```python
from cprdspy.move import save_html, savefig, update

savefig("flower.png", dpi=200)      # 当前后端能导什么就导什么
save_html("flower.html")            # 仅 web 后端：自包含 HTML（离线可开）
```

`web` 后端的 `save_html()` 会把当前画面和运行时（`web/move_runtime.js` + `style.css`）
一起塞进一个文件，双击就能打开，不需要 Python 进程。

## 和 rotation 一起画花

`cprdspy.CPR_matplotlib.rotation.shape_from_move` 能把海龟轨迹直接变成
[`Shape`](../CPR_matplotlib/rotation/README.md)，传 `move_class=` 就切到本目录这套：

```python
from cprdspy.move import Move
from cprdspy.CPR_matplotlib.rotation import shape_flowers, shape_from_move


def petal(m):                      # 只写"一片花瓣怎么画"
    m.forward(120)
    m.left(90)
    m.circle(40, 150)
    m.forward(60)


shape = shape_from_move(petal, n=800, move_class=Move)   # 画 → Shape
shape_flowers(shape, N=8, M=3, fill=True, alpha=0.5)     # → 整朵花
```

两点要知道：

- **录制时用的临时画布总是 matplotlib**（`fig`/`ax` 会强制该后端），所以"海龟命令 →
  点集"这一步与最终后端无关，几何完全一样；
- 想录 qt/web 窗口里的**实时交互轨迹**不在这条路上——那种情况请用
  `begin_poly()/end_poly()/get_poly()`（注意抬笔跳转也会被记成顶点），
  或者直接在 painter 上取点。

## 目录结构

| 文件 | 内容 |
|---|---|
| `move.py` | 海龟逻辑：`TNavigator` / `TPen` / `RawMove` / `Move` / `MoveScreen` / `Vec2D` / `Shape` / 过程式接口 |
| `backends/base.py` | `BasePainter` 抽象与颜色、图片工具（`as_color` / `to_hex` / `load_image_array` …） |
| `backends/matplotlib.py` | `MatplotlibPainter`（Figure/Axes，可复用已有 fig/ax） |
| `backends/qt.py` | `QtPainter`（QGraphicsView，脏区重绘、HiDPI、原生事件） |
| `backends/web.py` | `WebPainter`（本地 HTTP + SSE 驱动浏览器 Canvas） |
| `web/` | 前端运行时：`index.html` / `move_runtime.js` / `style.css` |
| `demo.py` | 三后端同一个画面 + 鼠标/键盘交互演示 |
| `_selftest.py` | 三后端冒烟与事件语义自测 |

## 自测

```powershell
python -m cprdspy.move._selftest          # offscreen / 不弹浏览器
python -m cprdspy.move._selftest --keep   # 保留临时输出文件
```

覆盖后端注册表与别名、matplotlib 绘制/填充/`savefig` 像素检查、web 的 HTTP/SSE/事件 POST/
`save_html`、qt（装了 PySide6 时，offscreen）、过程式接口冒烟。

## 常见坑

| 现象 | 原因 / 处理 |
|---|---|
| 第二次 `Move()` 画到上一张图上 | 屏幕是单例；`reset_screen()` 清掉再建 |
| `done()` 之后代码不往下走 | 它进事件循环（matplotlib 里是 `show()`）；导出/断言放在 `done()` 之前 |
| `BackendError: Qt 后端不可用` | 没装 PySide6/PyQt6，或 DLL 版本不匹配；看 `qt_unavailable_reason()`，或改用 `web` |
| `backend="web"` 没弹浏览器 | 设了 `CPRDSPY_MOVE_NO_BROWSER=1`；取消即可 |
| 给了 `fig`/`ax` 却仍是 matplotlib | 这是设计：只有 matplotlib 能画进已有 Figure |
| 改了 `CPRDSPY_MOVE_BACKEND` 没生效 | 进程启动时只读一次；或用 `set_default_backend()` / `use_backend()` |
