# move：可选后端的海龟绘图

`cprdspy.move` 是把 CPython `turtle.py` 改写为**后端无关**的版本：
同一套 turtle 风格 API，可以跑在三种画布上——matplotlib、Qt（PySide6）、
浏览器 Canvas。旧的 `cprdspy.CPR_matplotlib.Move` 保持原样，互不影响。

## 安装

```bash
pip install cprdspy            # matplotlib 后端随包安装
pip install cprdspy[qt]        # 需要 Qt 后端时（PySide6）
# web 后端零额外依赖：Python 标准库 + 浏览器
```

## 快速开始

```python
from cprdspy.move import Move, done

m = Move(backend="web")        # "matplotlib" / "qt" / "web"
m.speed(0)
for _ in range(36):
    m.forward(120)
    m.left(170)
done()
```

也可以用过程式接口（与 turtle 同名）：

```python
from cprdspy.move import *

use_backend("web")
fd(100); lt(90); fd(100)
done()
```

后端选择优先级：`Move(backend=...)` > `use_backend(...)` >
环境变量 `CPRDSPY_MOVE_BACKEND` > 默认 `"matplotlib"`。

## 三个后端

| | matplotlib | qt | web |
|---|---|---|---|
| 依赖 | matplotlib | PySide6（或 PyQt6） | 任意现代浏览器 |
| 场景 | 静态图 / notebook / 与 mpl 图组合 | 桌面实时动画 | 交互演示、网页嵌入 |
| 帧驱动 | `plt.pause` 风格定时器 | QGraphicsView 脏区重绘 | 浏览器 rAF + SSE |
| 交互事件 | figure 事件 | 原生 Qt 事件 | 指针 / 键盘事件 POST 回 Python |
| 导出 | `savefig("x.png")` | `savefig("x.png")` | `save_html("x.html")` 单文件 |

matplotlib 后端可以把已有图形嵌进来：

```python
import matplotlib.pyplot as plt
from cprdspy.move import Move

fig, ax = plt.subplots(figsize=(6, 4))
m = Move(fig=fig, ax=ax)       # 共用同一个 Figure/Axes
```

## web 后端说明

- `Move(backend="web")` 会在 `127.0.0.1` 随机端口起一个只支持本机访问的
  HTTP 服务，并自动打开浏览器（设置 `CPRDSPY_MOVE_NO_BROWSER=1` 可关闭）。
- Python 侧持有全部图元的权威状态；浏览器通过 SSE（`/events`）接收绘图
  指令，把指针/键盘事件 `POST /event` 回来，由 `process_timers()`（或
  `mainloop()`）分发到 `onclick / ondrag / onkey` 等回调。
- 刷新/重连浏览器不会丢画面：每次 SSE 连接都会重放完整快照。
- `save_html("out.html")` 导出**单文件** HTML（内联运行时与快照），
  双击即可离线回放，不再依赖 Python 进程。
- `savefig()` 对 web 后端会报错——它没有静帧概念，请用 `save_html()`。

## 事件语义

- 回调收到的是 turtle 的世界坐标（y 向上），与 `turtle.onclick` 一致。
- `ondrag` 只在**按住鼠标移动**时触发；悬停不触发（三个后端一致）。
- `onkey` 绑按键释放、`onkeypress` 绑按下，名称与 turtle 相同
  （`"Up"`、`"space"`、`"a"`…，大小写不敏感）。

## 自测与演示

```bash
python -m cprdspy.move._selftest          # 三后端冒烟测试
python -m cprdspy.move.demo --backend web # 演示画面（星空 + 交互）
python -m cprdspy.move.demo --backend web --save-html move_demo.html
```

`_selftest` 在无显示环境也可运行：matplotlib 用 Agg，Qt 用
`QT_QPA_PLATFORM=offscreen`（未安装 PySide6 时自动跳过 Qt 小节）。

## 排障：Qt 装了但导入失败

如果 `available_backends()` 里 `qt` 为 `False`，且
`qt_unavailable_reason()` 给出 `DLL load failed while importing QtCore`，
通常是 **VC 运行时（vcruntime140.dll）比 PySide6 构建时用的版本旧**。
例如 Qt 6.12 按 14.44 构建，而 Anaconda base 里仍带 14.42。修复方式
（任选其一，改完重启解释器）：

```bat
:: 1) 用系统的较新运行时覆盖（先备份）
copy C:\ProgramData\anaconda3\VCRUNTIME140.dll  C:\ProgramData\anaconda3\VCRUNTIME140.dll.bak
copy C:\Windows\System32\vcruntime140.dll       C:\ProgramData\anaconda3\VCRUNTIME140.dll

:: 2) 或者更新 conda 的运行时包
conda update -n base vc vs2015_runtime
```

也可以换一个自带新运行时的解释器（如 uv / python.org 的 CPython）
创建虚拟环境。`_selftest` 遇到这种情况会直接打印底层原因并跳过 Qt 小节。

## 后端扩展

注册表在 `cprdspy/move/backends/__init__.py`。新后端只需继承
`BasePainter`（`cprdspy/move/backends/base.py`）实现画布原语：
`create_line/set_line/set_path`、`create_poly/set_poly`、`write_text`、
`create_image/set_image/set_background_image`、`set_turtle`、`delete`、
`contains_point`、`rescale`、`set/get_scroll_region`、`resize_canvas`、
`bind_events/unbind_events`、`_present` 等；帧调度、定时器、颜色解析、
图元包装（`CanvasItem`）等公共部分已由基类提供。
