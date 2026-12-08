# cprdspy/Web_App — Dash 交互式 CPR 画廊（Plotly 后端）

> 定位：把 `cprdspy.CPR_plotly1` 里的 57 个 Plotly 绘图函数包装成 8 个模块的浏览器画廊，全部参数用滑块/颜色/下拉框实时调节。
> 相关：[仓库根 README](../../README.md) · [cprdspy 包说明](../README.md) · 另一个 Dash 实验目录：[CPR_Dashborad](../CPR_Dashborad/README.md)

## 这个目录提供什么

`Web_App` 是当前仓库里**最完整的 Python Web 端**：8 个模块（Arcs / Circles / Dots / Flowers / Lines / Spirals / Stars / Waves）共 57 个画廊条目，后端调用 `cprdspy.CPR_plotly1` 的 `*_plotly` 函数（部分条目用 `lambda` 把参数名改写成面板字段，返回值都是 trace 列表），没有另写绘图逻辑。

页面不是每个函数写一个回调，而是用统一的 `FUNCTIONS` 字典描述「函数 + 参数 + 控件类型」，`app.py` 在启动时自动扫描所有模块、生成输入列表并注册每模块一个的 `update_graph` 回调。因此**新增函数通常只改 `pages/*.py` 的字典**，不用碰 `app.py`。

## 目录结构

```text
cprdspy/Web_App/
├─ app.py                 # 入口：Dash 实例、主题 CSS、路由、面板/图回调、命令行参数
├─ assets/                # Dash 自动加载的静态资源目录（当前为空）
├─ components/
│  ├─ navbar.py           # MODULES 列表（app.py 实际引用）；create_navbar() 未被使用
│  ├─ controls.py         # 控件工厂：make_slider / make_color / make_dropdown / make_toggle / build_panel
│  └─ sidebar.py          # 可折叠侧边栏（未被 app.py 使用，app.py 自己拼侧边栏）
└─ pages/
   ├─ arcs.py             # 8 个函数
   ├─ circles.py          # 10 个函数
   ├─ dots.py             # 5 个函数
   ├─ flowers.py          # 12 个函数
   ├─ lines.py            # 7 个函数
   ├─ spirals.py          # 5 个函数
   ├─ stars.py            # 2 个函数
   └─ waves.py            # 8 个函数
```

> `components/navbar.py` 的 `MODULES` 仍被 `app.py` 用来生成顶部标签；`create_navbar()` 和 `components/sidebar.py` 是早期版本留下的，实际页面由 `app.py` 的 `build_navbar()` / `build_page()` 生成。

## 30 秒跑通

启动会阻塞终端并占用端口，所以下面的命令块标了 `# doc-skip`，文档校验器不会执行它：

```bash
# doc-skip  # 需要常驻服务，校验器跳过
cd cprdspy/Web_App
..\..\.venv\Scripts\python.exe app.py --port 8050
# 浏览器打开 http://127.0.0.1:8050/ ，默认落在 /arcs
```

命令行参数（来自 `app.py` 的 `__main__`）：

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--port` | `8050` | 传给 `app.run(port=...)`；改端口只影响监听，导航链接用的是站内绝对路径（`/arcs` 等），与端口无关 |
| `--debug` | `True` | 代码里是 `action="store_true", default=True`，**实际恒为 True**，传不传都一样；会启用 Dash 调试与热重载 |

注意必须在 `Web_App` 目录里直接运行 `app.py`（或把它的路径传给 python）。`app.py` 用顶层 `from components...` / `import pages...`，依赖「脚本所在目录在 `sys.path`」；用 `python -m cprdspy.Web_App.app` 会找不到 `components`。

不启动服务器也能验证注册表（这段会真的执行）：

```python
import pathlib
import sys

import cprdspy

web_app = pathlib.Path(cprdspy.__file__).parent / "Web_App"
sys.path.insert(0, str(web_app))

import app  # 模块级只建 Dash 实例，__name__ != "__main__"，不会 run

print(len(app.PAGES), sorted(app.PAGES))
print(len(app.MOD_INPUTS["flowers"]), app.PAGES["flowers"].FUNCTIONS["flower"]["label"])
```

## 路由与页面

`app.py` 用 `dcc.Location(pathname)` 做路由，`route()` 取路径第一段，找不到就回退到 `arcs`：

| 路径 | 页面文件 | 函数数 | 代表函数 |
|---|---|---|---|
| `/arcs` | `pages/arcs.py` | 8 | `arc_plotly`、`arc_point_plotly`、`oval_arc_plotly` |
| `/circles` | `pages/circles.py` | 10 | `circle_plotly`、`circle_fill_plotly`、`concentric_circles_plotly` |
| `/dots` | `pages/dots.py` | 5 | 5 个 lambda 包装（`n_dots`、`n_dots_array`、`Dots` 叠加、超椭圆、椭圆点阵） |
| `/flowers` | `pages/flowers.py` | 12 | `flower_plotly`、`flowers_plotly`、`oval_flower_plotly` |
| `/lines` | `pages/lines.py` | 7 | `connect` / `connect_all`（lambda 包装）、`draw_swastika_plotly` |
| `/spirals` | `pages/spirals.py` | 5 | `logSpiral_plotly`、`nSpiral_plotly`、`calla_plotly` |
| `/stars` | `pages/stars.py` | 2 | `star_plotly`、`stars_plotly` |
| `/waves` | `pages/waves.py` | 8 | `wave_plotly`、`wave_ari_plotly`、`wave_wave_plotly` |

> 模块 id、中文名、图标定义在各 `pages/*.py` 顶部的 `MODULE_ID` / `MODULE_LABEL` / `MODULE_ICON`；顶部标签的顺序来自 `components/navbar.py` 的 `MODULES`，**新模块两边都要登记**（见下文）。

## 页面描述：`FUNCTIONS` 字典

每个 `pages/<module>.py` 导出一个 `FUNCTIONS`，键是函数 id，值固定为三个字段：

```python
from cprdspy.CPR_plotly1 import flower_plotly

DIR_OPTIONS = [{"label": "逆时针 (ccw)", "value": "ccw"},
               {"label": "顺时针 (cw)", "value": "cw"}]

FUNCTIONS = {
    "flower": {
        "label": "单层花 (flower)",          # 下拉框里显示的名字
        "params": [                          # 控件描述列表，顺序即侧边栏顺序
            {"name": "R", "label": "内圆半径 R", "type": "slider",
             "min": 0.1, "max": 5, "step": 0.1, "default": 1},
            {"name": "color", "label": "颜色", "type": "color", "default": "#e91e90"},
            {"name": "direction", "label": "方向", "type": "dropdown",
             "options": DIR_OPTIONS, "default": "ccw"},
        ],
        "func": flower_plotly,               # cprdspy.CPR_plotly1 里的函数
    },
}

print(FUNCTIONS["flower"]["label"], len(FUNCTIONS["flower"]["params"]))
```

`params` 每一项的公共键：`name`（调用函数时的关键字）、`label`（控件标题）、`type`、`default`；`slider` 还要 `min`/`max`/`step`（可选 `marks`），`dropdown`/`toggle` 还要 `options`。`type` 省略时按 `slider` 处理。

控件类型与生成的组件 id 一一对应，`app.py` 靠 id 收集输入：

| `type` | 控件工厂 | 生成的 id | 回调实际监听 |
|---|---|---|---|
| `slider`（默认） | `make_slider` | `{mid}-{name}-slider` + `{mid}-{name}-input` | 只监听 `-slider` |
| `color` | `make_color` | `{mid}-{name}-dropdown` + `{mid}-{name}-input` | 只监听 `-dropdown` |
| `dropdown` | `make_dropdown` | `{mid}-{name}` | 同名 id 的 `value` |
| `toggle` | `make_toggle`（RadioItems） | `{mid}-{name}` | 同名 id 的 `value` |

`app.py` 的 `MOD_INPUTS` 会把同一模块里所有函数的参数按 `(组件 id, 属性, 参数名)` 去重——**同名字段跨函数复用一个输入**。如果同名但 `type` 不同，会注册两个不同的控件 id；当前函数只渲染其中一个，另一个不在 DOM 里，Dash 会传 `None`，`update_graph` 跳过 `None` 后回落到默认值——表现就是「切换函数后这个参数总是回到默认」。建议同名保持同类型，要换类型就换参数名。

控件面板由 `components/controls.py` 的 `build_panel()` 生成，可以单独验证：

```python
import pathlib
import sys

import cprdspy

sys.path.insert(0, str(pathlib.Path(cprdspy.__file__).parent / "Web_App"))
from components import controls
from pages.flowers import FUNCTIONS

panel = controls.build_panel("flowers", FUNCTIONS["flower"])
print(len(panel), type(panel[0]).__name__)  # 10 个控件，每个都是 html.Div
```

## 回调链：从滑块到图

1. `build_page(mid)` 为模块搭好侧边栏 + `dcc.Graph(id=f"{mid}-graph")`，并渲染第一个函数的参数面板。
2. `on_func_change` 监听 `{mid}-func-select`，切换函数时重建 `{mid}-params-panel`。
3. `update_graph` 是每模块一个的主回调：输入 = `func-select` + `theme-store` + `MOD_INPUTS[mid]` 里的所有控件。它按 `zip(MOD_INPUTS[mid], values)` 建 `param_map`，再用 `param_map.get(name, default)` 组装 `kwargs`，调用 `fd["func"](**kwargs)`。
4. 函数返回的 trace 列表装进 `go.Figure`，先 `plot_config.set_theme(theme)`，再 `plot_config.apply_to_figure(fig)` 套主题。

`update_graph` 内部有 `try/except`，所以**参数组合非法不会让页面崩**：

- 返回空列表/全 `None` → 图上显示 `Parameters do not satisfy drawing conditions`；
- 抛异常 → 图上显示 `Error: <异常信息>`（红色注释）。

注意异常被 `except` 直接吞掉，**终端不会打印堆栈**；要排查根因得临时在 `except` 里加 `traceback.print_exc()` 或 `logging.exception(...)`。图上的 `Error:` 文本就是 `str(e)`。

## 新增一个函数

只改对应 `pages/<module>.py`：在 `FUNCTIONS` 里加一个键，参数项照抄同类函数即可。回调、控件面板、路由都不用动。示例（可独立运行，验证参数默认值能直接调用）：

```python
from cprdspy.CPR_plotly1 import flower_plotly

FUNCTIONS = {
    "rosette": {
        "label": "演示花 (flower)",
        "params": [
            {"name": "R", "label": "内圆半径 R", "type": "slider", "min": 0.1, "max": 5, "step": 0.1, "default": 1},
            {"name": "r", "label": "弧半径 r", "type": "slider", "min": 0.1, "max": 5, "step": 0.1, "default": 1},
            {"name": "n", "label": "花瓣弧数 n", "type": "slider", "min": 2, "max": 12, "step": 1, "default": 4},
            {"name": "N", "label": "花瓣数 N", "type": "slider", "min": 2, "max": 24, "step": 1, "default": 12},
            {"name": "color", "label": "颜色", "type": "color", "default": "#e91e90"},
            {"name": "points", "label": "点数", "type": "slider", "min": 100, "max": 3000, "step": 100, "default": 1000},
        ],
        "func": flower_plotly,
    },
}

fd = FUNCTIONS["rosette"]
traces = fd["func"](**{p["name"]: p["default"] for p in fd["params"]})
print(len(traces), traces[0].type)  # 24 scatter
```

> `flower_plotly` 的关键字就是 `R, r, n, N, rotation, color, line_width, alpha, points, direction`（`**kwargs` 还会接收样式参数）；不同函数的参数名不同（例如椭圆花用 `a`/`b`/`d`），照抄 `pages/flowers.py` 里同族函数最稳妥。参数少于函数签名里的可选参数时，Python 默认值会补上。

## 新增一个页面

一个页面 = `pages/` 下一个模块文件 + 两处登记。模块文件的最小骨架（下面这段可独立运行，只构造字典、不写文件）：

```python
from cprdspy.CPR_plotly1 import star_plotly

MODULE_ID = "rosettes"
MODULE_LABEL = "Rosettes"
MODULE_ICON = "✺"

FUNCTIONS = {
    "star": {
        "label": "演示星 (star)",
        "params": [
            {"name": "R", "label": "内圆半径 R", "type": "slider", "min": 0.1, "max": 5, "step": 0.1, "default": 1},
            {"name": "N", "label": "星角数 N", "type": "slider", "min": 2, "max": 24, "step": 1, "default": 12},
            {"name": "color", "label": "颜色", "type": "color", "default": "#f1c40f"},
        ],
        "func": star_plotly,
    },
}

print(MODULE_ID, len(FUNCTIONS), FUNCTIONS["star"]["func"].__name__)
```

保存为 `pages/rosettes.py` 后，还需要在 `app.py` 与 `components/navbar.py` 各改一处（这是**要手动编辑的代码片段**，不是完整可执行脚本）：

```text
# app.py
import pages.rosettes as page_rosettes
PAGES = {..., "rosettes": page_rosettes}

# components/navbar.py
MODULES = [..., {"id": "rosettes", "label": "Rosettes", "icon": "✺"}]
```

`app.py` 的 `MOD_INPUTS`、`on_func_change`、`update_graph` 都是启动时遍历 `PAGES` 自动注册的，不需要为 `rosettes` 再写回调。

## 主题与样式

- 7 套主题：`classic / dark / deep_sea / cyberpunk / aurora / sunset / forest`，既是 `THEME_CSS` 里的 `data-theme`，也直接传给 `cprdspy.config.set_theme()`。
- 主题下拉框 `theme-selector` 由 `clientside_callback` 直接改 `<body data-theme>`，同时触发 `update_graph` 用新主题重画。
- 侧边栏折叠也是 `clientside_callback`：给 `{mid}-sidebar` 切换 `collapsed` class，不经过服务器。
- `assets/` 目前为空；Dash 会自动加载其中的 css/js，需要放静态文件时直接放进去即可。

## 常见坑

1. **数字输入框和自定义颜色框不生效。** `make_slider` 会生成一个 number input，`make_color` 会生成一个 hex 输入框，但 `MOD_INPUTS` 只监听 `-slider` / `-dropdown`，这两类文本框没有回调把值写回去。调参请用滑块和预设色板。
2. **同一模块内同名参数最好同类型。** 见上文 `MOD_INPUTS` 的说明；同名 `color` 在 12 个花朵函数里都必须是 `color` 类型。类型不同不会崩，但切换函数时该参数会退回默认值。
3. **`points` 越大越慢。** 默认 1000，滑块上限 3000；多层花 `flowers` 是 `M × N` 个花瓣，每个花瓣两段弧，点数会被乘起来，3000 点 + 8 层会明显卡顿。
4. **`direction` 只认 `"ccw"`。** 底层用 `if direction == "ccw": ... else: # cw`，所以传 `"cw"` 之外的任何字符串都会按顺时针处理，不会报错。
5. **异常被画成图，且不打印堆栈。** 看到图上的 `Error:` 时，服务器终端是干净的；这是 `update_graph` 的 `try/except` 行为，需要自己临时加日志才能定位。
6. **`--debug` 关不掉。** `add_argument("--debug", action="store_true", default=True)` 恒为 True；部署时要么改这一行，要么用别的 WSGI 方式。
7. **路由回退。** 访问 `/foo` 会显示 Arcs，不会 404；新增模块但漏登记 `PAGES` 时，表现就是「点进去回到 Arcs」。

## 相关文档

- 绘图函数本体：`cprdspy/CPR_plotly1/` 下按 family 拆分的子包（Arcs / Circles / Dots / Flowers / Lines / Spirals / Stars / Waves）；几何语义与 [cprdspy/CPR_matplotlib](../CPR_matplotlib/README.md) 同名函数一致
- 主题配置：`cprdspy/config.py` 的 `set_theme` / `get_available_themes` / `apply_to_figure`
- 另一个更早的 Dash 实验：[cprdspy/CPR_Dashborad](../CPR_Dashborad/README.md)
- 浏览器端纯 JS 版本：[cprdspy/CPR_js](../CPR_js/README.md) · 现代 JS 库：[cprds-js](../../cprds-js/README.md)
