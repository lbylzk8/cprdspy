# tools — 文档工具与小约定

这个目录放的是**开发期的小工具**，不会被安装到用户环境（`pip install cprdspy` 不带它）。

| 文件 | 作用 |
|---|---|
| `check_readme_snippets.py` | 执行仓库里所有 `README.md` 的 ```python 代码块，保证文档示例能跑通 |
| `README_TEMPLATE.md` | 子目录 README 的写作规范（结构、后端收尾语法、质量要求） |
| `readme_known_failures.txt` | 已知未修的老 README 清单（失败记作 `[known]`，不算失败） |

## 校验文档示例

```bash
# 全仓库
.venv/Scripts/python.exe tools/check_readme_snippets.py

# 只扫某个目录 / 某个文件
.venv/Scripts/python.exe tools/check_readme_snippets.py cprdspy/CPR_matplotlib
.venv/Scripts/python.exe tools/check_readme_snippets.py cprdspy/CPR_plotly1/Flowers/README.md

# 先看看会跑哪些块
.venv/Scripts/python.exe tools/check_readme_snippets.py --list

# 连已知未修也要管（把老文档修好后应该全绿）
.venv/Scripts/python.exe tools/check_readme_snippets.py --strict
```

### 行为说明

- 只执行标注为 `python` 的代码围栏；`bash` / `text` / `html` / `javascript` 一律跳过；
- **同一篇 README 里的代码块共享命名空间**，模拟"读者从上往下抄"；
  该 README 所在目录会临时进 `sys.path`，所以 `from flower_spec import ...` 这类同目录 import 能照常跑；
- **每篇 README 在独立子进程里跑**，不同目录里的同名模块（例如 `Web_App/pages` 与
  `CPR_Dashborad/APP/pages`）不会串味；
- `plt.show()`、`Figure.show()`、`Figure.write_image()` 被打桩成空操作，无头环境也能跑；
  `plt.savefig()`、`fig.write_html()` 正常工作；
- 代码块在仓库内的临时目录 `.readme-run/` 里执行，跑完即清空（已在 `.gitignore` 里）；
- 需要浏览器交互、外部程序（如 Blender 的 `bpy`）、或会阻塞（起 Dash 服务）的片段，
  在代码块第一行写 `# doc-skip`；
- `readme_known_failures.txt` 里列出的老 README 失败只提示 `[known]`，`--strict` 时才计入失败。

退出码：有失败片段返回 `1`，可以直接挂到 CI。

## 写文档的流程

1. 读 [README_TEMPLATE.md](README_TEMPLATE.md)；
2. 写 `README.md`（放在对应子目录）；
3. 跑一次校验，`失败 0` 再提交；
4. 新增函数时，顺手在对应 README 的"函数一览"表里补一行，并加一个能跑的最小示例。
