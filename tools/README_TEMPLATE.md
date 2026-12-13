# README 写作规范（内部用）

这份文件是给"给每个子目录写 README"的协作者看的约定。目标只有一个：**读者照着抄就能出图**。

## 0. 硬性规则

1. **只写 README.md**。不要改任何 `.py`、不要动 `__init__.py`、不要装包、不要改 `README.md`（仓库根目录那个）。
2. 文件先写到暂存区：`.docstaging/<与仓库相同的相对路径>/README.md`
   （例如 `cprdspy/CPR_matplotlib/Flowers/README.md` → `.docstaging/cprdspy/CPR_matplotlib/Flowers/README.md`）。
   统一由主控把它们搬进仓库。
3. **每个代码块都必须能跑**。写一段就在仓库根目录执行：
   ```bash
   .venv/Scripts/python.exe tools/check_readme_snippets.py .docstaging/<你负责的某个目录>
   ```
   必须 `失败 0`。需要浏览器/交互/网络的片段在代码块第一行写 `# doc-skip`。
4. 不许编造 API。参数名、返回值、默认值一律以源码 + 实际运行为准；拿不准就用
   `inspect.signature` 打印出来看。
5. 中文行文，代码里的标识符保持英文/中文原名。不要说"详见源码"这类空话。

## 1. 必须覆盖的内容

对负责的每个目录：

- **这个目录是干什么的**（3–5 句），在 CPR 体系中的位置；
- **导入方式对照**：顶层别名（`cprdspy.flowers_mpl` / `cprdspy.flowers_plt`）与子包路径（`cprdspy.CPR_matplotlib.Flowers.flowers`）都对；
- **函数一览表**：函数名 / 作用 / 关键参数 / 返回什么（`None`？`Line2D`？`list[Trace]`？）；
- **逐个函数一节**：签名、参数说明、1 个最小可运行示例、1–3 条坑；
- **显示/保存**：matplotlib 讲 `plt.show()` / `savefig`；plotly 讲 `go.Figure` / `update_layout` / `show` / `write_html`；
- **组合示例**（可选）：把本目录的函数拼成一张图；
- **常见坑**：坐标轴 `axis("equal")`、`use_degree` 单位、`direction`、`points` 采样、`ax=` 复用等。

## 2. 后端差异（重点！用户最容易卡在这里）

### matplotlib 版（`*_mpl`，来自 `CPR_matplotlib`）

函数直接画到 `ax`（缺省用 `plt.gca()`），**不会自动 show**：

```python
import matplotlib.pyplot as plt
from cprdspy import flowers_mpl

fig, ax = plt.subplots(figsize=(6, 6))
flowers_mpl(R=1, r=1, n=6, ratio=1.2, M=4, N=16, ax=ax)
ax.set_aspect("equal")
ax.axis("off")
plt.show()          # 脚本里需要；notebook 里可不写
# plt.savefig("flower.png", dpi=200, bbox_inches="tight")
```

### plotly 版（`*_plt`，来自 `CPR_plotly1`）

**函数返回的是 trace 列表，不是 Figure**，必须自己装进 `go.Figure` 才能显示：

```python
import plotly.graph_objects as go
from cprdspy import flowers_plt

traces = flowers_plt(R=1, r=1, n=6, ratio=1.2, M=4, N=16)   # -> list[go.Scatter]
fig = go.Figure(data=traces)
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    title="CPR flowers",
)
fig.update_yaxes(scaleanchor="x", scaleratio=1)   # 保证 x/y 等比例，否则图形会被拉扁
fig.show()                                        # 浏览器交互
# fig.write_html("flower.html")                   # 离线分享
# fig.write_image("flower.png", scale=2)          # 需要额外装 kaleido
```

> 每个 plotly README 都要有这一段（按本目录函数改写），并明确写出"返回 trace 列表"。

## 3. 目录 README 模板

```markdown
# <相对路径> — <一句话定位>

> 顶层入口：`cprdspy.<fn>_mpl` / `cprdspy.<fn>_plt` · 子包：`cprdspy.CPR_matplotlib.<Mod>.<fn>`
> 相关：[../README.md](../README.md)

## 这个目录提供什么

## 30 秒跑通

## 导入方式

| 写法 | 说明 |
|---|---|

## 函数一览

| 函数 | 作用 | 关键参数 | 返回 |
|---|---|---|---|

## 逐个函数

### `circle(radius=1, ...)`

## 组合示例

## 常见坑

## 相关文档
```

## 4. 长度与质量

- 单个形状目录：80–180 行；family 根目录（如 `CPR_matplotlib/README.md`）：150–300 行。
- 每个公开函数至少出现一次；确实不该出现在文档里的内部工具函数（以 `_` 开头）跳过。
- 表格用中文列名，代码块标注 `python`。
- 不要贴大段输出；需要说明返回值时用一两行注释即可。

## 5. 已知事实（可以直接用）

- 顶层 `cprdspy.__all__` 共 417 个名字：经典 plotly（原名）、`_mpl`、`_plt`、中文接口（原名）、rotor/motion/rotation 内核。
- `CPR_plotly1` 的函数原名带 `_plotly` 后缀，顶层别名是**去掉 `_plotly` 再加 `_plt`**：`flowers_plotly → flowers_plt`。
- `CPR_cn` 的函数用中文名，顶层与 `cprdspy.CPR_cn` 是同一批对象。
- 环境：Python 3.13，matplotlib Agg 可用，plotly 已安装，`kaleido` 未安装（所以 `write_image` 要说明需额外安装）。
