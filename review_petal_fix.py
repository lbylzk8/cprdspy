"""花瓣 β 修复的前后对比图 + 数值表。

运行：.venv\\Scripts\\python.exe review_petal_fix.py
输出：review_petal_fix.png
"""
import importlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# 让图里的中文标题能正常显示（Windows 自带雅黑/黑体）
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
oval_petal = flower_mod.oval_petal
new_beta = flower_mod.oval_petal_beta


def old_beta(a, b, d):
    """修复前的写法：tanβ = (b/a)·√(4a²−d²)/d（只有 a=b 时才对）。"""
    x0 = b / (2 * a) * np.sqrt(4 * a**2 - d**2) / (d / 2)
    return float(np.arctan(x0))


def tip_gap(a, b, d, beta):
    """花瓣尖端的缝宽：两段弧各自离 y=0 还差 b·cosβ − d/2，所以总缝宽是它的两倍。"""
    return 2 * abs(b * np.cos(beta) - d / 2)


CASES = [(2.0, 1.0, 0.5), (3.0, 1.0, 1.8), (1.0, 2.0, 0.5)]

print(f"{'a':>4} {'b':>4} {'d':>5}  {'修复前缝隙':>10}  {'修复后缝隙':>10}")
for a, b, d in CASES:
    print(
        f"{a:>4} {b:>4} {d:>5}  "
        f"{tip_gap(a, b, d, old_beta(a, b, d)):>12.4f}  "
        f"{tip_gap(a, b, d, new_beta(b, d)):>12.2e}"
    )

fig, axes = plt.subplots(2, 4, figsize=(15, 7))

for col, (a, b, d) in enumerate(CASES):
    for row, (label, beta) in enumerate(
        (("修复前", old_beta(a, b, d)), ("修复后", new_beta(b, d)))
    ):
        ax = axes[row, col]
        original = flower_mod.oval_petal_beta
        flower_mod.oval_petal_beta = lambda bb, dd, _beta=beta: _beta
        try:
            oval_petal(a=a, b=b, d=d, ax=ax, color="#2b6cb0", linewidth=1.8)
        finally:
            flower_mod.oval_petal_beta = original
        ax.set_aspect("equal")
        ax.set_title(f"{label}: a={a}, b={b}, d={d}", fontsize=10)
        ax.autoscale_view()
        ax.grid(alpha=0.2, lw=0.4)

# 第四列：12 瓣花环的前后对比
for row, (label, beta_factory) in enumerate((("修复前", True), ("修复后", False))):
    ax = axes[row, 3]
    original = flower_mod.oval_petal_beta
    if beta_factory:
        flower_mod.oval_petal_beta = lambda bb, dd: np.arctan(
            1.0 / 2.0 * np.sqrt(4 * 4.0 - dd**2) / (dd / 2)
        )  # a=2,b=1 的旧写法
    try:
        for i in range(12):
            oval_petal(2.0, 1.0, 0.5, rotation=i * 30, ax=ax, color="#c53030", linewidth=1.4)
    finally:
        flower_mod.oval_petal_beta = original
    ax.set_aspect("equal")
    ax.set_title(f"{label}: 12 瓣花环 (a=2, b=1, d=0.5)", fontsize=10)
    ax.autoscale_view()
    ax.grid(alpha=0.2, lw=0.4)

fig.suptitle("oval_petal(): β 修复前后（上：留缝的旧公式；下：β=arccos(d/2b)）", fontsize=13)
fig.tight_layout()
fig.savefig("review_petal_fix.png", dpi=130)
print("\nsaved review_petal_fix.png")
