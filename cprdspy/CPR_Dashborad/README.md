# cprdspy/CPR_Dashborad — 早期 Dash 实验（波形 / 花朵 + CSV 文件管理）

> 定位：`Web_App` 之前的 Dash 原型集合，目录名拼写就是 **Dashborad**（不是 Dashboard）。
> 相关：[仓库根 README](../../README.md) · [cprdspy 包说明](../README.md) · 现行完整版：[Web_App](../Web_App/README.md)

## 这个目录提供什么

这里不是一个应用，而是**几种 Dash 写法并存**的试验场：

| 入口 | 运行方式 | 内容 | 状态 |
|---|---|---|---|
| `CPR_Dashborad/app.py` | 在 `CPR_Dashborad/` 下 `python app.py` | 单函数原型：9 个文本框动态生成输入，只画 `CPRSP.flowers_flower_by_petal_multi` | 最早的原型，依赖同目录的 `CPRSP.py` 本地副本 |
| `CPR_Dashborad/APP/app.py` | 在 `APP/` 下 `python app.py` | 带首页（CSV 上传/列表/删除）、`/waves`、`/flowers` 三个路由 | 过渡版；`/flowers` 有接线 bug |
| `CPR_Dashborad/APP/app_waves.py` | 在 `APP/` 下 `python app_waves.py` | 独立的波形可视化单页（6 种波形 + 主题） | 可独立运行，和 `pages/waves.py` 内容高度重复 |
| `CPR_Dashborad/APP/app_flowers.py` | 在 `APP/` 下 `python app_flowers.py` | 独立的花朵可视化单页（8 种花 + 主题） | 可独立运行，是 `APP/` 里最完整的页面 |

和 `Web_App` 相比，这里覆盖的图形少得多（2 类图形 vs 8 个模块 57 个函数），代码重复多，参数面板是手写的；适合读历史实现，**新功能应写在 `Web_App` 或 `cprds-js`**。文件时间戳也显示 `Web_App/app.py` 晚于 `APP/app_flowers.py`（2026-08 vs 2025-11）。

## 目录结构

```text
cprdspy/CPR_Dashborad/
├─ app.py                 # 原型 1：inspect 生成 9 个文本框 + 一个按钮
├─ CPRSP.py               # 91 个函数的本地副本（早期 plotly 实现，非 cprdspy 包）
├─ draw.ipynb             # 空文件
├─ test.ipynb / test2.ipynb
├─ Web_App/               # 空目录（早期占位，不是 Web_App 的副本）
└─ APP/
   ├─ app.py              # 原型 2：首页 + /waves + /flowers + CSV 文件管理
   ├─ app_waves.py        # 独立波形页（703 行，可单独运行）
   ├─ app_flowers.py      # 独立花朵页（866 行，可单独运行）
   └─ pages/
      ├─ waves.py         # /waves 页面：layout 是 html.Div 变量
      └─ flowers.py       # /flowers 页面：layout 是函数，且依赖首页的 Store
```

## 30 秒跑通

所有入口都默认 `8050` 端口，**一次只能跑一个**。启动片段会常驻，标了 `# doc-skip`：

```bash
# doc-skip  # 需要常驻服务，校验器跳过

# 原型 2：首页 + 两个路由（推荐先看这个）
cd cprdspy/CPR_Dashborad/APP
..\..\..\.venv\Scripts\python.exe app.py --port 8050 --data-dir data
# http://127.0.0.1:8050/

# 独立波形页
..\..\..\.venv\Scripts\python.exe app_waves.py

# 独立花朵页
..\..\..\.venv\Scripts\python.exe app_flowers.py
```

```bash
# doc-skip  # 需要常驻服务，校验器跳过

# 原型 1：必须在本目录运行，因为 `import CPRSP`
cd cprdspy/CPR_Dashborad
..\..\.venv\Scripts\python.exe app.py
```

`APP/app.py` 的命令行参数：

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--port` | `8050` | 传给 `app.run(debug=True, port=port)`；`debug` 恒为 True |
| `--data-dir` | `"data"` | CSV 数据目录，相对**启动时的工作目录**；不存在会 `mkdir(parents=True)` 创建 |

`app.py` 在模块导入时就会解析参数并创建数据目录，所以不要把它当普通模块 `import`（会读到调用方的 `sys.argv`）。日志同时写 stdout 和当前目录的 `dash_app.log`。

不启动服务时，可以只验证目录与页面布局对象（这段会真的执行）：

```python
import pathlib
import sys

import cprdspy

dashborad = pathlib.Path(cprdspy.__file__).parent / "CPR_Dashborad"
print(sorted(p.name for p in dashborad.iterdir() if p.is_file()))

app_dir = dashborad / "APP"
sys.path.insert(0, str(app_dir))
from pages import waves, flowers

print(type(waves.layout).__name__)   # Div：变量
print(callable(flowers.layout))      # True：函数，调用后才返回布局
```

`CPRSP.py` 只是本地副本，不需要导入就能确认规模（避免触发它内部的绘图依赖）：

```python
import ast
import pathlib

import cprdspy

src = pathlib.Path(cprdspy.__file__).parent / "CPR_Dashborad" / "CPRSP.py"
tree = ast.parse(src.read_text(encoding="utf-8"))
names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
print(len(names), names[:5])  # 91 ['circle', 'circle_p', 'ConcentricCircles', ...]
```

## APP/pages 的角色

### `pages/waves.py`

- 导出 `layout`（一个 `html.Div` 变量），id 统一带 `waves-` 前缀：`waves-sidebar`、`waves-plot`、`waves-theme-selector`、`waves-wave-type`、`waves-param-values` 等。
- `WAVE_TYPES` 6 项：`wave_circle_arithmetic`（双向）、`wave_circle_ari_o` / `_i`（等差向外/向内）、`wave_circle_geometric`（双向等比）、`wave_circle_pro_o` / `_i`。
- 回调：`toggle_sidebar`（折叠）、`sync_params`（滑块 ↔ 数字框双向同步）、`update_figure`（`set_theme` → 取 `WAVE_FUNCTIONS[wave_type]` → `config.apply_to_figure`）。
- 与 `app_waves.py` 的区别：`pages/waves.py` 的 id 有 `waves-` 前缀、供多页面应用挂载；`app_waves.py` 是自己建 `dash.Dash()` 的独立应用，id 没有前缀，两者不能同时挂在一个应用里。

### `pages/flowers.py`

- 导出的是**函数** `layout()`，不是变量；`APP/app.py` 的 `display_page()` 里写的是 `return flowers.layout`，把函数对象当布局返回，`/flowers` 会报错。正确写法是 `return flowers.layout()`。
- 页面本身是「CSV 花朵分析」：`flower-file-dropdown` 选文件、`flower-time-range-slider` 选时间段、`flower-graph` 出图、`flower-analysis-results` 出文字分析。
- CSV 至少要有 `time`、`depth` 两列；`velocity` 缺失时用 `depth.diff() / time.diff()` 现算。
- 回调依赖 `file-data-store`（文件列表 Store），但这个 Store 只存在于 `APP/app.py` 的 `home_layout()`；进入 `/flowers` 后首页被替换，Store 不在 DOM 里，下拉框拿不到文件列表。这是跨页面全局 Store 的典型接错。

## 文件管理（首页）

`APP/app.py` 的首页是一个小型 CSV 管理器：

| 回调 | 触发 | 行为 |
|---|---|---|
| `display_page` | `url.pathname` | `/waves` → `waves.layout`；`/flowers` → `flowers.layout`（见上）；其他 → `home_layout()` |
| `refresh_file_list` | 刷新按钮 | 扫描 `--data-dir` 下的 `*.csv`，重建列表和 `file-data-store` |
| `upload_files` | `dcc.Upload` | 只接受 `.csv`，base64 解码后写入数据目录，然后自增刷新按钮 |
| `delete_file` | 每行的删除按钮 | 按 `file-data-store` 下标 `os.remove` 文件 |
| `load_file` | 每行的加载按钮 | 把 `{path, name}` 写进 `current-file` Store |

注意：`current-file` 之后没有任何回调消费，点「加载」只是写 Store；真正读 CSV 的是 `/flowers` 页自己的下拉框。

## 与 Web_App 的差异

| 维度 | `CPR_Dashborad` | `Web_App` |
|---|---|---|
| 覆盖范围 | 2 类图形（波形 6 函数、花朵 8 函数） | 8 个模块、57 个函数 |
| 数据源 | 首页 CSV 文件 / 手写滑块 | 全部参数来自 `FUNCTIONS` 字典 |
| 参数面板 | 每个页面手写滑块 + 数字框 + 双向同步 | `controls.build_panel()` 按字典自动生成 |
| 路由 | 手写 `display_page` + 三个 `dcc.Link` | `dcc.Location` + 每模块一个 `update_graph` |
| 主题 | `cprdspy.config` 的 7 套主题（独立页） | 同一套主题 + 自定义 CSS 变量切换 |
| 绘图后端 | `cprdspy` 顶层经典函数（返回 `go.Figure`） | `cprdspy.CPR_plotly1` 的 `*_plotly`（返回 trace 列表） |
| 代码复用 | `app_waves.py` 与 `pages/waves.py` 大段重复 | 页面只描述参数，回调集中 |
| 维护状态 | 历史实验，部分路由不可用 | 当前维护的 Python Web 端 |

## 常见坑

1. **目录名拼写是 `Dashborad`。** 导入/路径写成 `CPR_Dashboard` 会找不到目录。
2. **两个 `app.py` 不是同一个应用。** 根目录 `app.py` 用 `CPRSP.py` 和 9 个文本框；`APP/app.py` 才是多页面版。启动目录不同，`import CPRSP` 只在 `CPR_Dashborad/` 下有效。
3. **`/flowers` 返回函数。** 见上文，改 `return flowers.layout()` 才能显示；但即使修了，`file-data-store` 仍然缺失，需要把 Store 提升到 `app.layout` 或改用页面内 Store。
4. **端口写死 `8050`。** `app_waves.py` / `app_flowers.py` 的 `app.run(debug=True)` 不接受 `--port`；同时起两个会占端口失败。
5. **数字输入框与滑块的双向同步是手写的。** 新增参数时必须同时改 `sync_params` 的输入列表、输出列表和 `param-values` 初始字典，否则滑块和数字框会脱节。
6. **原型 1 的输入顺序固定。** 9 个参数依次是 `center, R, r, n, ratio, M, N, theta, color`，全部是文本框，`center` 要输入 `0,0` 这样的 Python 字面量；输入通过 `eval(value, {"__builtins__": None}, {"np": np})` 解析，只适合本地实验，不要暴露到公网。
7. **图会叠加。** 原型 1 把新 trace `add_trace` 到 `global_fig`，连续点击「绘制图表」不会清空；点「清除图表」才重置。
8. **`APP/app.py` 启动即写日志。** `logging.FileHandler("dash_app.log")` 在模块导入阶段执行，工作目录不可写会直接抛 `PermissionError`；只读目录里跑不起来，换到可写目录或改这一行。

## 相关文档

- 现行 Dash 画廊：[cprdspy/Web_App](../Web_App/README.md)
- 纯 JS 原型：[cprdspy/CPR_js](../CPR_js/README.md)
- 现代 JS 库：[cprds-js](../../cprds-js/README.md)
- 主题与全局配置：`cprdspy/config.py` 的 `set_theme` / `get_available_themes` / `apply_to_figure`
