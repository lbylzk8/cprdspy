# 已知未修的 README 代码块（校验器默认把它们记成 [known]，不计入失败）
#
# 格式：每行一个 README 的相对路径，# 后面写原因。
# 修好以后把对应行删掉，再用 `--strict` 确认全绿。

# --- 本仓库新写的 README 全部通过；下面这些是本次任务之前就存在的老文档 ---

cprdspy/CPR_matplotlib/Move/README.md      # 伪代码：成段的函数签名清单被 ```python 围栏包住，且缺 import
cprdspy/CPR_3D/web_flower/README.md        # 示例依赖先跑 build_assets.py 生成 assets/，且 to_obj 的格式化调用需要修
cprdspy/rotor/README.md                    # 片段给 plotly 传 matplotlib 色名（color='b'），plotly 6 会拒绝；部分块缺 import
cprdspy/motion/README.md                   # 片段缺 import / 依赖上一段局部变量
examples/README.md                         # 由 notebook 导出，片段缺 import