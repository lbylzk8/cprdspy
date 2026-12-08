# cprdspy/CPR_plotly/Stars — 空占位目录（暂无实现）

> 顶层入口：**无**（`cprdspy.star` 不存在）
> 子包：`cprdspy.CPR_plotly.Stars`（可导入，但没有导出任何函数/类）
> 相关：父目录 [../README.md](../README.md) · 现在能画星形的入口：`cprdspy.star_plt` / `cprdspy.stars_plt`（CPR_plotly1）、`cprdspy.star_mpl` / `cprdspy.stars_mpl`（CPR_matplotlib）

## 这个目录提供什么

**什么都没有。** 三个文件都是 0 字节，目录里没有任何函数、类或配置：

| 文件 | 大小 | 内容 |
|---|---|---|
| `__init__.py` | 0 字节 | 空 |
| `star_config.py` | 0 字节 | 空（config 版本该在这里） |
| `star.py` | 0 字节 | 空（旧版本该在这里） |

所以本目录对 `CPR_plotly` 家族的公开 API 贡献是 **0 个函数、0 个类**，`cprdspy/__init__.py` 也没有从 `Stars` 里导入任何名字。
其他兄弟目录（`Arcs`/`Circles`/`Dots`/`Flowers`/`Lines`/`Spirals`/`Waves`）都是 `*_config.py` + 旧 `*.py` 的双文件结构，`Stars` 只有两个空壳。

## 导入会发生什么

```python
import cprdspy
import cprdspy.CPR_plotly.Stars.star_config as star_config

print(hasattr(cprdspy, "star"))                          # False —— 顶层没有 star
print([n for n in dir(star_config) if not n.startswith("_")])   # [] —— 模块是空的
from cprdspy.CPR_plotly.Stars import star                # 能导入，但拿到的是「模块」
print(type(star).__name__, hasattr(star, "star"))        # module False
```

- `from cprdspy.CPR_plotly.Stars import star` **不会报错**，因为 `star.py` 这个文件存在；拿到的却是 `module` 而不是函数。
- `import cprdspy.CPR_plotly.Stars.star` 同理，能导入、但里面什么都没有。
- 真正会报错的是 `cprdspy.star` / `from cprdspy import star`：`ImportError: cannot import name 'star'`。

## 现在怎么画星形

星形的实现目前在 **CPR_plotly1** 里，顶层别名带 `_plt` 后缀，返回的是 **trace 列表**（不是 `Figure`）：

```python
import plotly.graph_objects as go
from cprdspy import star_plt          # 来自 CPR_plotly1

traces = star_plt(R=1, r=0.7, n=5, N=12, color="#0F0")
print(type(traces).__name__, len(traces), type(traces[0]).__name__)   # list 24 Scatter

fig = go.Figure(data=traces)
fig.update_layout(
    width=650, height=650,
    template="plotly_white",
    margin=dict(l=10, r=10, t=30, b=10),
    showlegend=False,
    title="star_plt",
)
fig.write_html("star.html")
print(len(fig.data))                  # 24
```

`star_plt` 的签名（实测）：`star_plt(R=1, r=1, n=4, N=12, rotation=0, use_degree=True, color="#0F0", alpha=1, center=(0, 0), line_width=1, points=4, **kwargs)`；
`stars_plt` 是"多层星星"，`stars_plt()` 返回 72 条 trace。

- **坑**：`r` 必须大于 `R·sin(π/n)`（和花瓣同一套几何），否则 `star_plt` 只打一行 `r<a，不能形成花瓣。最小需要 r > 0.707` 然后返回**空列表 `[]`**——`traces[0]` 会 `IndexError`。例如 `R=1, n=5` 要求 `r > 0.588`，`R=1, n=4` 要求 `r > 0.708`；`r=1` 最稳。


matplotlib 版本画到 `ax` 上、**不返回 Figure**：

```python
import matplotlib
matplotlib.use("Agg")                    # 无头环境；有显示器时可省略
import matplotlib.pyplot as plt
from cprdspy import star_mpl

fig, ax = plt.subplots(figsize=(6, 6))
star_mpl(R=1, r=0.4, n=5, N=12, color="#0F0", ax=ax)
ax.set_aspect("equal")
ax.axis("off")
fig.savefig("star.png", dpi=150, bbox_inches="tight")
print("saved")                            # star_mpl 的返回值是 None，画在 ax 上
```

```python
# doc-skip
from cprdspy import star_plt
import plotly.graph_objects as go

go.Figure(data=star_plt()).show()          # 浏览器交互
```

## 如果要把这个目录补齐

按家族约定，一个形状目录需要三样东西（`Stars` 目前全缺）：

```text
Stars/
  star_config.py   # class StarConfig + 模块单例 config + 返回 go.Figure 的 star()/n_stars() 等
  star.py          # 旧版（无 config，直接返回 Figure 或坐标数组）
  __init__.py      # 目前为空，保持空即可（同族其他目录也没在这里聚合）
```

`cprdspy/__init__.py` 里对应位置应增加（`try/except ImportError` 包一层，参照 `Spirals` 的写法）：

```text
from .CPR_plotly.Stars.star_config import (
    StarConfig, StarError, config as star_config,
    star, n_stars, ...
)
```

注意：一旦补上 `star`，它会和现有的 `cprdspy.star_plt` / `star_mpl` 并存，三者必须用后缀区分（这正是本家族的命名约定）；**不要**把新函数命名为 `star_plotly`（那是 `CPR_plotly1` 的旧命名）。

## 常见坑

1. 看到目录名就 `from cprdspy.CPR_plotly.Stars import star` —— 得到的是**空模块**，调用时才会 `AttributeError: module '...star' has no attribute ...`。
2. `from cprdspy import star` 直接 `ImportError`，因为顶层从来没有导出过。
3. 别把 `star_plt` 的返回值当 `Figure`：它是 `list[go.Scatter]`，必须 `go.Figure(data=traces)` 才能 `.show()` / `.write_html()`。
4. `star_mpl` 返回 `None`，图在传入的 `ax` 上；忘记 `ax.set_aspect("equal")` 会把星星拉扁。
5. `star_plt` 的 `rotation` 默认 `0` 且 `use_degree=True`，单位是**度**；和本家族其他模块的弧度（`theta`）习惯相反。

## 相关文档

- 父目录：[../README.md](../README.md)（三套后端对照、命名规则）
- 同类"多边形/连点"画法：[../Lines/README.md](../Lines/README.md)（`multi_polygon` + `swastika` 可以拼出星形） · 点阵：[../Dots/README.md](../Dots/README.md)
- 球（本目录唯一有完整实现的兄弟模块，带独立文档）：[../Spheres/README.md](../Spheres/README.md)
