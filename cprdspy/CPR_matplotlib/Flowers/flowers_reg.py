import numpy as np
import matplotlib.pyplot as plt

try:  # 作为包的一部分导入
    from .flower import *
    from .flower_any import *
except ImportError:  # 直接作为脚本运行：先把仓库根目录加入 sys.path，避免命中旧版安装包
    import os
    import sys

    _ROOT = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)
    from cprdspy.CPR_matplotlib.Flowers.flower import *
    from cprdspy.CPR_matplotlib.Flowers.flower_any import *


def flowers_reg(
    R=1,
    r=1,
    n=4,
    M=3,
    N=12,
    color="b",
    alpha=1,
    theta=0,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="b",
    markeredgewidth=1,
    ax=None,
):
    flowers(
        R=R,
        r=r,
        n=n,
        ratio=np.cos(np.pi / n) / np.cos(np.pi / n + np.pi / N),
        M=M,
        N=N,
        color=color,
        alpha=alpha,
        theta=theta,
        center=center,
        points=points,
        linestyle=linestyle,
        linewidth=linewidth,
        label=label,
        marker=marker,
        markersize=markersize,
        markerfacecolor=markerfacecolor,
        markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax,
    )


def flowers_any_reg(
    r=1,
    d=0.5,
    M=3,
    N=12,
    theta=0,
    color="#0f0",
    alpha=1,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="b",
    markeredgewidth=1,
    ax=None,
):
    """
    任意宽度多层花的“规整”版本——自动计算层间缩放比 ratio。

    flowers_any 的花瓣形状由 (r, d) 决定：
        圆心到原点的距离 a = sqrt(r**2 - d**2 / 4)，
        圆心相对花瓣轴线的张角 phi 满足 tan(phi) = d / (2a)，即 cos(phi) = a / r。
    flowers_reg 中的 ratio = cos(alpha) / cos(alpha + pi/N)（alpha = pi/n），
    这里把 alpha 换成 petal_any 的 phi：
        ratio = cos(phi) / cos(phi + pi/N)
              = 1 / (cos(pi/N) - tan(phi) * sin(pi/N))
    其余参数与 flowers_any 相同。
    """
    a = np.sqrt(r**2 - d**2 / 4)
    ratio = 1 / (np.cos(np.pi / N) - (d / (2 * a)) * np.sin(np.pi / N))

    flowers_any(
        r=r,
        d=d,
        ratio=ratio,
        M=M,
        N=N,
        theta=theta,
        color=color,
        alpha=alpha,
        center=center,
        points=points,
        linestyle=linestyle,
        linewidth=linewidth,
        label=label,
        marker=marker,
        markersize=markersize,
        markerfacecolor=markerfacecolor,
        markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax,
    )


# 说明：flowers_reg_fill / flowers_any_reg_fill 已统一实现在 flower_fill.py。
if __name__ == "__main__":
    try:  # 作为包的一部分导入
        from .flower_fill import flowers_any_reg_fill
    except ImportError:  # 直接作为脚本运行时
        from flower_fill import flowers_any_reg_fill

    # flowers_any_reg(1, 1.5)
    flowers_any_reg_fill(
        d=1, fill_colors=["#0f0", "#00f", "#f00"], alpha=0, fill_alpha=0.8
    )
    # flowers_reg(ax=plt.gca())
    plt.show()
