"""
多层花填充版（fill）集合。

本模块把 Flowers 下所有 "flowers*" 函数的填充版本集中成统一入口：

    flowers          -> flowers_fill
    flowers_any      -> flowers_any_fill      （定义在 flower_any.py）
    flowers_reg      -> flowers_reg_fill
    flowers_any_reg  -> flowers_any_reg_fill
    flowers_rot      -> flowers_rot_fill
    flowers_any_rot  -> flowers_any_rot_fill
    oval_flowers     -> oval_flowers_fill
    oval_flowers_a   -> oval_flowers_a_fill
    oval_flowers_reg -> oval_flowers_reg_fill
    oval_flowers_a_reg -> oval_flowers_a_reg_fill
    oval_flowers_c   -> oval_flowers_c_fill
    oval_flowers_c_reg -> oval_flowers_c_reg_fill
    oval_flowers_c_rot -> oval_flowers_c_rot_fill

统一颜色约定（colors / fill_colors 都支持）:

    1. None                    —— 使用 fallback（通常是 color）
    2. "red" 或 (r, g, b)      —— 所有层的所有花瓣同一颜色
    3. ["red", "blue", ...]    —— 每层一种颜色，序列按层循环
    4. [[...N 个...], [...]]   —— 每层每瓣单独指定，外层按层循环、内层按瓣循环

所有填充版都按“半径由大到小”的顺序绘制：先填充大花瓣，再填充小花瓣，
这样小花瓣会叠在大花瓣之上，不会被盖住。
"""

import numpy as np
import matplotlib.pyplot as plt

try:  # 作为包的一部分导入
    from .flower import *
    from .flower import oval_petal_beta  # 不在 flower.__all__ 里，显式导入
    from .flower_any import *
    from .flowers_reg import oval_reg_ratio, oval_reg_ratio_c
except ImportError:  # 直接作为脚本运行：先把仓库根目录加入 sys.path，避免命中旧版安装包
    import os
    import sys

    _ROOT = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)
    from cprdspy.CPR_matplotlib.Flowers.flower import *
    from cprdspy.CPR_matplotlib.Flowers.flower import oval_petal_beta
    from cprdspy.CPR_matplotlib.Flowers.flower_any import *
    from cprdspy.CPR_matplotlib.Flowers.flowers_reg import oval_reg_ratio, oval_reg_ratio_c


def flowers_fill(
    R=1,
    r=1,
    n=4,
    ratio=np.sqrt(2),
    M=3,
    N=12,
    color="b",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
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
    plot_center=False,
    center_color="#0f0",
    center_size=8,
    use_degree=False,
    plot=True,
    direction="ccw",
    **kwargs,
):
    """flowers 的填充版——每层每瓣均可单独配色，大花瓣先画、小花瓣后画。

    颜色参数:
        color: 未指定 colors 时的基础色。
        colors: 逐层/逐瓣颜色（见模块说明）。
        fill_color: 全局填充色，覆盖由 colors 推出的逐瓣填充色。
        fill_colors: 逐层/逐瓣填充色，优先级高于 fill_color。
        fill_alpha: 填充透明度，默认 0.3。
        edge_color / edge_width / edge_style: 全局边缘样式，
            为 None 时分别回退到该瓣颜色 / linewidth / linestyle。

    其余参数与 flowers 相同（theta 为相位偏移，弧度制除非 use_degree=True）。
    """
    theta_rad = np.deg2rad(theta) if use_degree else theta
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    for k in large_first(scales):
        for i in range(N):
            flower_petal_fill(
                R * scales[k],
                r * scales[k],
                n,
                2 * i * np.pi / N + k * np.pi / N + theta_rad + np.pi / 2,
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                plot_center=plot_center,
                center_color=center_color,
                center_size=center_size,
                use_degree=False,  # rotation 已是弧度
                plot=plot,
                direction=direction,
                **kwargs,
            )


def flowers_reg_fill(
    R=1,
    r=1,
    n=4,
    M=3,
    N=12,
    color="b",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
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
    """flowers_reg 的填充版——ratio 自动取 cos(pi/n) / cos(pi/n + pi/N)。

    颜色参数:
        color: 未指定 colors 时的基础色。
        colors: 逐层/逐瓣颜色；可为单色、长度 M 的逐层序列，
                或 M×N 的逐层逐瓣矩阵（见 resolve_petal_colors）。
        fill_color: 全局填充色，覆盖由 colors 推出的逐瓣填充色。
        fill_colors: 逐层/逐瓣填充色，优先级高于 fill_color。
        fill_alpha: 填充透明度，默认 0.3。
        edge_color / edge_width / edge_style: 全局边缘样式，
            为 None 时分别回退到该瓣颜色 / linewidth / linestyle。

    绘制顺序: 先画半径最大的层，再画小层，小花瓣叠在大花瓣之上。
    其余参数与 flowers_reg 相同（theta 为弧度）。
    """
    ratio = np.cos(np.pi / n) / np.cos(np.pi / n + np.pi / N)

    # 第 j 层（j=1..M）的相对尺寸为 ratio**(j-1)
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    # 先填充半径最大的层，再填充小层，使小花瓣叠在大花瓣之上
    for k in large_first(scales):
        for i in range(N):
            flower_petal_fill(
                R * scales[k],
                r * scales[k],
                n,
                2 * i * np.pi / N + k * np.pi / N + theta + np.pi / 2,  # 弧度
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                use_degree=False,  # rotation 已是弧度
            )


def flowers_any_reg_fill(
    r=1,
    d=0.5,
    M=3,
    N=12,
    theta=0,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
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
    """flowers_any_reg 的填充版。

    ratio = cos(phi) / cos(phi + pi/N) = 1 / (cos(pi/N) - tan(phi)*sin(pi/N))，
    其中 a = sqrt(r**2 - d**2/4)，tan(phi) = d / (2a)。

    颜色参数:
        color: 未指定 colors 时的基础色。
        colors: 逐层/逐瓣颜色；可为单色、长度 M 的逐层序列，
                或 M×N 的逐层逐瓣矩阵（见 resolve_petal_colors）。
        fill_color: 全局填充色，覆盖由 colors 推出的逐瓣填充色。
        fill_colors: 逐层/逐瓣填充色，优先级高于 fill_color。
        fill_alpha: 填充透明度，默认 0.3。
        edge_color / edge_width / edge_style: 全局边缘样式，
            为 None 时分别回退到该瓣颜色 / linewidth / linestyle。

    绘制顺序: 先画半径最大的层，再画小层，小花瓣叠在大花瓣之上。
    其余参数与 flowers_any_reg 相同（theta 为弧度）。
    """
    a = np.sqrt(r**2 - d**2 / 4)
    ratio = 1 / (np.cos(np.pi / N) - (d / (2 * a)) * np.sin(np.pi / N))

    # 第 j 层（j=1..M）的相对尺寸为 ratio**(j-1)
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    # 先填充半径最大的层，再填充小层，使小花瓣叠在大花瓣之上
    for k in large_first(scales):
        for i in range(N):
            petal_any_fill(
                r * scales[k],
                d * scales[k],
                2 * i * np.pi / N + k * np.pi / N + theta + np.pi / 2,  # 弧度
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                use_degree=False,  # rotation 已是弧度
            )


def flowers_rot_fill(
    R=1,
    r=1,
    n=4,
    ratio=np.sqrt(2),
    M=3,
    N=12,
    color="b",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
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
    **kwargs,
):
    """flowers_rot 的填充版——第 j 层第 i 瓣角度为 2*pi*i/N + pi/2 + j*theta + rotation。

    颜色参数与 flowers_fill 相同；其余参数与 flowers_rot 相同。
    """
    theta_rad = np.deg2rad(theta) if use_degree else theta
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    for k in large_first(scales):
        for i in range(N):
            flower_petal_fill(
                R * scales[k],
                r * scales[k],
                n,
                2 * i * np.pi / N + np.pi / 2 + (k + 1) * theta_rad + rotation_rad,
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                plot_center=plot_center,
                center_color=center_color,
                center_size=center_size,
                use_degree=False,  # rotation 已是弧度
                plot=plot,
                direction=direction,
                **kwargs,
            )


def flowers_any_rot_fill(
    r=1,
    d=0.5,
    ratio=np.sqrt(2),
    M=3,
    N=12,
    color="b",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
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
    **kwargs,
):
    """flowers_any_rot 的填充版——角度逻辑与 flowers_rot_fill 一致，花瓣用 petal_any_fill。

    颜色参数与 flowers_fill 相同；其余参数与 flowers_any_rot 相同。
    """
    theta_rad = np.deg2rad(theta) if use_degree else theta
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    for k in large_first(scales):
        for i in range(N):
            petal_any_fill(
                r * scales[k],
                d * scales[k],
                2 * i * np.pi / N + np.pi / 2 + (k + 1) * theta_rad + rotation_rad,
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                plot_center=plot_center,
                center_color=center_color,
                center_size=center_size,
                use_degree=False,  # rotation 已是弧度
                plot=plot,
                direction=direction,
                **kwargs,
            )


def oval_flowers_fill(
    a=2,
    b=1,
    d=0.1,
    ratio=1.3,
    M=3,
    N=12,
    rot_by_center=True,
    rotation=0,
    use_degree=True,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot=True,
    **kwargs,
):
    """oval_flowers 的填充版——每层每瓣均可单独配色，大花瓣先画、小花瓣后画。

    颜色参数与 ``flowers_fill`` 相同：``colors`` 可为单色、长度 M 的逐层序列，
    或 M×N 的逐层逐瓣矩阵；``fill_colors`` / ``fill_color`` 控制填充色。
    第 j 层把 ``(a, b, d)`` 同乘 ``ratio**(j-1)``、相位多 ``(j-1)·π/N``。
    其余参数与 ``oval_flowers`` 完全相同（``rotation`` 角度制取决于 ``use_degree``）。
    """
    if ratio <= 0:
        raise ValueError(f"ratio 必须为正数，收到 ratio={ratio!r}")
    if M < 1 or N < 1:
        raise ValueError(f"M、N 必须为正整数，收到 M={M!r}, N={N!r}")
    oval_petal_beta(b, d)  # 校验 0 ≤ d ≤ 2b

    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    for k in large_first(scales):
        s = scales[k]
        for i in range(N):
            oval_petal_fill(
                a=a * s,
                b=b * s,
                d=d * s,
                rotation=rotation_rad + i * 2 * np.pi / N + k * np.pi / N,
                rot_by_center=rot_by_center,
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                use_degree=False,  # rotation 已是弧度
                plot=plot,
                **kwargs,
            )


def oval_flowers_a_fill(
    a=2,
    b=1,
    d=0.1,
    ratio=1.3,
    M=3,
    N=12,
    rotation=0,
    use_degree=True,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot=True,
    **kwargs,
):
    """oval_flowers_a 的填充版——放射模式（``rot_by_center=False``）。

    颜色参数与绘制顺序同 ``oval_flowers_fill``，其余参数与 ``oval_flowers_a`` 相同。
    """
    oval_flowers_fill(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rot_by_center=False,
        rotation=rotation, use_degree=use_degree,
        color=color, colors=colors, alpha=alpha,
        fill_color=fill_color, fill_colors=fill_colors, fill_alpha=fill_alpha,
        edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
        center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax, plot=plot, **kwargs,
    )


def oval_flowers_reg_fill(
    a=2,
    b=1,
    d=0.1,
    M=3,
    N=12,
    rot_by_center=True,
    rotation=0,
    use_degree=True,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot=True,
    **kwargs,
):
    """oval_flowers_reg 的填充版——ratio 由 :func:`oval_reg_ratio` 自动计算。

    星形/放射由 ``rot_by_center`` 选择，瓣尖落在上一层相邻花瓣的下弧上。
    颜色参数与绘制顺序同 ``oval_flowers_fill``。
    """
    ratio = oval_reg_ratio(a=a, b=b, d=d, N=N, rot_by_center=rot_by_center)
    oval_flowers_fill(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rot_by_center=rot_by_center,
        rotation=rotation, use_degree=use_degree,
        color=color, colors=colors, alpha=alpha,
        fill_color=fill_color, fill_colors=fill_colors, fill_alpha=fill_alpha,
        edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
        center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax, plot=plot, **kwargs,
    )


def oval_flowers_a_reg_fill(
    a=2,
    b=1,
    d=0.1,
    M=3,
    N=12,
    rotation=0,
    use_degree=True,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot=True,
    **kwargs,
):
    """oval_flowers_a_reg 的填充版——放射模式 + 自动 ratio。

    ratio 取 :func:`oval_reg_ratio` 的放射分支（存在条件
    ``tan(π/N) ≤ (4b²−d²)/(4ad)``，不满足时抛 ``ValueError``）。
    颜色参数与绘制顺序同 ``oval_flowers_fill``。
    """
    ratio = oval_reg_ratio(a=a, b=b, d=d, N=N, rot_by_center=False)
    oval_flowers_fill(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rot_by_center=False,
        rotation=rotation, use_degree=use_degree,
        color=color, colors=colors, alpha=alpha,
        fill_color=fill_color, fill_colors=fill_colors, fill_alpha=fill_alpha,
        edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
        center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax, plot=plot, **kwargs,
    )


def oval_flowers_c_fill(
    a=2,
    b=1,
    d=0.1,
    ratio=1.3,
    M=3,
    N=12,
    rotation=0,
    use_degree=True,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot=True,
    **kwargs,
):
    """oval_flowers_c 的填充版——中心汇聚模式（内瓣尖落在原点）。

    颜色参数与绘制顺序同 ``oval_flowers_fill``，其余参数与
    ``oval_flowers_c`` 相同。
    """
    oval_flowers_fill(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rot_by_center="center",
        rotation=rotation, use_degree=use_degree,
        color=color, colors=colors, alpha=alpha,
        fill_color=fill_color, fill_colors=fill_colors, fill_alpha=fill_alpha,
        edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
        center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax, plot=plot, **kwargs,
    )


def oval_flowers_c_reg_fill(
    a=2,
    b=1,
    d=0.1,
    M=3,
    N=12,
    rotation=0,
    use_degree=True,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot=True,
    **kwargs,
):
    """oval_flowers_c_reg 的填充版——中心汇聚 + 自动 ratio。

    ratio 由 :func:`oval_reg_ratio_c` 给出（存在条件
    ``tan(π/N) < (b/a)·tanβ``，不满足时抛 ``ValueError``）。
    颜色参数与绘制顺序同 ``oval_flowers_fill``。
    """
    ratio = oval_reg_ratio_c(a=a, b=b, d=d, N=N)
    oval_flowers_c_fill(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rotation=rotation, use_degree=use_degree,
        color=color, colors=colors, alpha=alpha,
        fill_color=fill_color, fill_colors=fill_colors, fill_alpha=fill_alpha,
        edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
        center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        ax=ax, plot=plot, **kwargs,
    )


def oval_flowers_c_rot_fill(
    a=2,
    b=1,
    d=0.1,
    ratio=np.sqrt(2),
    M=3,
    N=12,
    theta=0,
    rotation=0,
    color="#0f0",
    colors=None,
    alpha=1,
    fill_color=None,
    fill_colors=None,
    fill_alpha=0.3,
    edge_color=None,
    edge_width=None,
    edge_style=None,
    center=(0, 0),
    points=1000,
    linestyle="-",
    linewidth=1,
    label=None,
    marker=None,
    markersize=5,
    markerfacecolor="r",
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    use_degree=False,
    plot=True,
    **kwargs,
):
    """oval_flowers_c_rot 的填充版——中心汇聚 + 任意层间旋转步长 theta。

    第 j 层第 i 瓣角度为 ``rotation + i·2π/N + j·theta``（与
    ``flowers_rot_fill`` 的角度逻辑一致），每层缩放 ``ratio**(j-1)``。
    颜色参数与绘制顺序同 ``oval_flowers_fill``。
    """
    if ratio <= 0:
        raise ValueError(f"ratio 必须为正数，收到 ratio={ratio!r}")
    if M < 1 or N < 1:
        raise ValueError(f"M、N 必须为正整数，收到 M={M!r}, N={N!r}")
    oval_petal_beta(b, d)  # 校验 0 ≤ d ≤ 2b

    theta_rad = np.deg2rad(theta) if use_degree else theta
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(fill_colors, fill_color, petal_colors, M, N)

    for k in large_first(scales):
        s = scales[k]
        for i in range(N):
            oval_petal_fill(
                a=a * s,
                b=b * s,
                d=d * s,
                rotation=rotation_rad + i * 2 * np.pi / N + (k + 1) * theta_rad,
                rot_by_center="center",
                color=petal_colors[k][i],
                alpha=alpha,
                fill_color=petal_fill_colors[k][i],
                fill_alpha=fill_alpha,
                edge_color=edge_color,
                edge_width=edge_width,
                edge_style=edge_style,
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
                use_degree=False,  # rotation 已是弧度
                plot=plot,
                **kwargs,
            )


__all__ = [
    "resolve_petal_colors",
    "resolve_fill_colors",
    "large_first",
    "flowers_fill",
    "flowers_any_fill",
    "flowers_reg_fill",
    "flowers_any_reg_fill",
    "flowers_rot_fill",
    "flowers_any_rot_fill",
    "oval_flowers_fill",
    "oval_flowers_a_fill",
    "oval_flowers_reg_fill",
    "oval_flowers_a_reg_fill",
    "oval_flowers_c_fill",
    "oval_flowers_c_reg_fill",
    "oval_flowers_c_rot_fill",
]


if __name__ == "__main__":
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.ravel()

    flowers_fill(M=3, N=12, colors=["#264653", "#2a9d8f", "#e9c46a"], ax=axes[0])
    flowers_any_fill(
        r=1, d=0.6, M=3, N=12, colors=["#264653", "#2a9d8f", "#e9c46a"], ax=axes[1]
    )
    flowers_reg_fill(M=3, N=12, colors=["#264653", "#2a9d8f", "#e9c46a"], ax=axes[2])
    flowers_any_reg_fill(
        r=1, d=0.6, M=3, N=12, colors=["#264653", "#2a9d8f", "#e9c46a"], ax=axes[3]
    )
    flowers_rot_fill(
        M=3,
        N=12,
        theta=np.pi / 12,
        colors=["#264653", "#2a9d8f", "#e9c46a"],
        ax=axes[4],
    )
    flowers_any_rot_fill(
        r=1,
        d=0.6,
        M=3,
        N=12,
        theta=np.pi / 12,
        colors=["#264653", "#2a9d8f", "#e9c46a"],
        ax=axes[5],
    )

    for ax in axes:
        ax.set_aspect("equal", adjustable="box")
        ax.axis("off")
    plt.show()
