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


# 按任意角度步长旋转的多层花
def flowers_rot(
    R=1,
    r=1,
    n=4,
    ratio=np.sqrt(2),
    M=3,
    N=12,
    color="b",
    alpha=1,
    theta=0,
    rotation=0,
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
    plot_center=False,
    center_color="r",
    center_size=5,
    use_degree=False,
    plot=True,
    direction="ccw",
    return_flower=False,
    **kwargs,
):
    """
    多层花——花瓣按任意角度步长 theta 排布，而不是固定的 2*pi/N。

    参数:
        R (float): 最内层（第 1 层）花瓣的圆心半径。
        r (float): 最内层花瓣的圆弧半径。
        n (int): 单个花瓣的形态参数（花瓣宽度由 2*pi/n 决定）。
        ratio (float): 相邻两层的大小比例，第 j 层缩放 ratio**(j-1)。
        M (int): 层数。
        N (int): 每层花瓣数量。
        theta (float): 相邻花瓣的角度步长，use_degree=True 时以度为单位。
        rotation (float): 整体基准旋转角，use_degree=True 时以度为单位。
        其余参数与 flowers 相同。

    第 j 层第 i 片花瓣的角度为 rotation + i*theta。
    与 flower.py 的 flowers 一致：统一转为弧度后传给 flower_petal，
    并显式传 use_degree=False 避免重复旋转。
    """
    # 统一转为弧度，后续统一用弧度传给 flower_petal
    theta_rad = np.deg2rad(theta) if use_degree else theta
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation

    for j in range(1, M + 1):
        for i in range(0, N):
            flower_petal(
                R * (ratio ** (j - 1)),
                r * (ratio ** (j - 1)),
                n,
                2 * i * np.pi / N + np.pi / 2 + j * theta_rad + rotation_rad,
                color,
                alpha,
                center,
                points,
                linestyle,
                linewidth,
                label,
                marker,
                markersize,
                markerfacecolor,
                markeredgecolor,
                markeredgewidth,
                ax,
                plot_center,
                center_color,
                center_size,
                False,  # rotation 已是弧度，通知 flower_petal 不要再转
                plot,
                direction,
                return_flower,
                **kwargs,
            )


# 任意宽度、按任意角度步长旋转的多层花
def flowers_any_rot(
    r=1,
    d=0.5,
    ratio=np.sqrt(2),
    M=3,
    N=12,
    color="b",
    alpha=1,
    theta=0,
    rotation=0,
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
    plot_center=False,
    center_color="r",
    center_size=5,
    use_degree=False,
    plot=True,
    direction="ccw",
    return_flower=False,
    **kwargs,
):
    """
    任意宽度多层花——与 flowers_rot 相同的角度逻辑，花瓣改用 petal_any。

    参数:
        r (float): 最内层（第 1 层）圆弧半径。
        d (float): 最内层花瓣宽度参数，需满足 d <= 2r。
        ratio (float): 相邻两层的大小比例，第 j 层缩放 ratio**(j-1)。
        M (int): 层数。
        N (int): 每层花瓣数量。
        theta (float): 逐层旋转的角度步长，use_degree=True 时以度为单位。
        rotation (float): 整体基准旋转角，use_degree=True 时以度为单位。
        其余参数与 flowers_rot 相同。

    第 j 层第 i 片花瓣的角度与 flowers_rot 完全一致：
        2*i*pi/N + pi/2 + j*theta + rotation
    统一转为弧度后传给 petal_any，并显式传 use_degree=False 避免重复旋转。
    """
    # 统一转为弧度，后续统一用弧度传给 petal_any
    theta_rad = np.deg2rad(theta) if use_degree else theta
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation

    for j in range(1, M + 1):
        for i in range(0, N):
            petal_any(
                r * (ratio ** (j - 1)),
                d * (ratio ** (j - 1)),
                2 * i * np.pi / N + np.pi / 2 + j * theta_rad + rotation_rad,
                color,
                alpha,
                center,
                points,
                linestyle,
                linewidth,
                label,
                marker,
                markersize,
                markerfacecolor,
                markeredgecolor,
                markeredgewidth,
                ax,
                plot_center,
                center_color,
                center_size,
                False,  # rotation 已是弧度，通知 petal_any 不要再转
                plot,
                direction,
                return_flower,
                **kwargs,
            )


if __name__ == "__main__":

    flowers_rot(
        R=1,
        r=1,
        n=99999,
        ratio=np.sqrt(2),
        M=12,
        N=12,
        theta=15,
        rotation=15,
        color="#0F0",
        alpha=1,
        use_degree=True,
        points=3,
    )
    flowers_any_rot(
        r=1,
        d=0.5,
        ratio=np.sqrt(2),
        M=12,
        N=12,
        theta=15,
        rotation=15,
        color="#0F0",
        alpha=1,
        use_degree=True,
        points=3,
    )
    plt.show()
