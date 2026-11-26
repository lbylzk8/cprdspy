import matplotlib.pyplot as plt
import numpy as np

try:  # 作为包的一部分导入
    from ..Arcs.arc import *
except ImportError:  # 直接作为脚本/同目录模块运行：先把仓库根目录加入 sys.path
    import os
    import sys

    _ROOT = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    )
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)
    from cprdspy.CPR_matplotlib.Arcs.arc import *


# ----------------------------------------------------------------------
# 填充花的通用颜色工具（供 flowers_any_fill 及 Flowers 下各 *_fill 使用）
# ----------------------------------------------------------------------
def _is_single_color(value):
    """判断 value 是否为单个颜色：颜色名字符串，或长度 3/4 的数值 RGB(A) 序列。"""
    if isinstance(value, str):
        return True
    return (
        isinstance(value, (tuple, list))
        and len(value) in (3, 4)
        and all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in value)
    )


def resolve_petal_colors(value, M, N, fallback):
    """
    把颜色参数展开成 M×N 的颜色矩阵（第 j 层第 i 瓣）。

    支持:
        None                    -> 全部用 fallback
        "red" / (r, g, b)       -> 全部用该颜色
        ["red", "blue", ...]    -> 每层一种颜色，序列按层循环
        [[...N 个...], [...]]   -> 每层每瓣单独指定，外层按层循环、内层按瓣循环

    返回:
        list[list]: 长度为 M 的列表，每项长度为 N。
    """
    if value is None:
        return [[fallback] * N for _ in range(M)]
    if _is_single_color(value):
        return [[value] * N for _ in range(M)]

    seq = list(value)
    if not seq:
        return [[fallback] * N for _ in range(M)]

    if all(_is_single_color(item) for item in seq):
        # 一维调色板：按层取色
        return [[seq[j % len(seq)]] * N for j in range(M)]

    # 二维矩阵：外层按层循环，内层按花瓣循环
    matrix = []
    for j in range(M):
        row = list(seq[j % len(seq)])
        if not row:
            row = [fallback]
        matrix.append([row[i % len(row)] for i in range(N)])
    return matrix


def resolve_fill_colors(fill_colors, fill_color, base_colors, M, N):
    """
    逐层逐瓣填充色：fill_colors 优先，其次全局 fill_color，最后沿用该瓣的 base 颜色。
    """
    if fill_colors is not None:
        matrix = resolve_petal_colors(fill_colors, M, N, fallback=None)
        return [
            [
                matrix[j][i] if matrix[j][i] is not None else base_colors[j][i]
                for i in range(N)
            ]
            for j in range(M)
        ]
    if fill_color is not None:
        return [[fill_color] * N for _ in range(M)]
    return [list(row) for row in base_colors]


def large_first(scales):
    """按半径从大到小返回层索引：先画大花瓣，再画小花瓣。"""
    return sorted(range(len(scales)), key=lambda idx: scales[idx], reverse=True)


def rotate_point(point, theta):
    """
    将点绕原点旋转 theta 角度（弧度）。

    参数:
        point (tuple): 点的坐标 (x, y)。
        theta (float): 旋转角度（弧度）。

    返回:
        tuple: 旋转后的新坐标 (x_new, y_new)。
    """
    x, y = point
    x_new = x * np.cos(theta) - y * np.sin(theta)
    y_new = x * np.sin(theta) + y * np.cos(theta)
    return (x_new, y_new)


# 任意宽度花瓣
def petal_any(
    r=1,
    d=0.5,
    rotation=0,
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
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot_center=False,
    center_color="#0f0",
    center_size=8,
    use_degree=True,  # 默认使用角度制输入
    plot=True,
    direction="ccw",
    return_petal=False,
    **kwargs,
):
    """
    绘制一片任意宽度的花瓣（两段半径相同的圆弧拼成）。

    参数:
        r (float): 两段圆弧的半径。
        d (float): 两圆心沿花瓣轴向的间距（决定花瓣宽度），需满足 d <= 2r。
        rotation (float): 旋转角度，use_degree=True 时以度为单位，否则以弧度为单位。
        其余参数与 flower_petal 相同。

    内部所有三角计算使用弧度（theta），传递给 arc 的角度参数为不含旋转的基角，
    旋转通过 arc 的 rotation 参数单独传入（避免重复旋转）。
    """
    # ---------- 几何计算（弧度） ----------
    d = abs(d)
    if d > 2 * r:
        print(f"r={r}, d={d}")
        print(f"d>2r,不能形成花瓣。最大需要 d <= {2 * r:.3f}")
        return None

    a = np.sqrt(r**2 - d**2 / 4)
    theta = 2 * np.arctan2(2 * a, d)  # 等价于 2*arctan(2a/d)，d=0 时无除零问题

    # 将输入 rotation 转为弧度以便做三角运算
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation

    # 圆心相对 center 的偏移，再整体绕 center 旋转
    offset1 = rotate_point((a, d / 2), rotation_rad)
    offset2 = rotate_point((a, -d / 2), rotation_rad)
    center1 = (offset1[0] + center[0], offset1[1] + center[1])
    center2 = (offset2[0] + center[0], offset2[1] + center[1])

    # 基角（不含 rotation），由 arc 的 rotation 参数统一旋转
    theta_b1_base_rad = 3 * np.pi / 2 - theta / 2
    theta_e1_base_rad = 3 * np.pi / 2 + theta / 2
    theta_b2_base_rad = np.pi / 2 - theta / 2
    theta_e2_base_rad = np.pi / 2 + theta / 2

    # 传给 arc 的角度参数：如果 use_degree，需要把基角从弧度转换为度数；
    # rotation_for_arc 则传入原始输入（度或弧度），由 arc 内部统一处理
    if use_degree:
        theta_b1 = np.rad2deg(theta_b1_base_rad)
        theta_e1 = np.rad2deg(theta_e1_base_rad)
        theta_b2 = np.rad2deg(theta_b2_base_rad)
        theta_e2 = np.rad2deg(theta_e2_base_rad)
        rotation_for_arc = rotation  # 原始度数
    else:
        theta_b1 = theta_b1_base_rad
        theta_e1 = theta_e1_base_rad
        theta_b2 = theta_b2_base_rad
        theta_e2 = theta_e2_base_rad
        rotation_for_arc = rotation_rad  # 弧度

    # 只有在需要绘制时才导入 matplotlib
    if plot:
        import matplotlib.pyplot as plt

        if ax is None:
            ax = plt.gca()

    # 选择绘制分支（传入的角度和 rotation_for_arc 已与 use_degree 匹配）
    arc_d1 = arc(
        r,
        theta_b1,
        theta_e1,
        rotation_for_arc,
        color,
        alpha,
        center1,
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
        use_degree,
        plot,
        direction,
        return_petal,
        **kwargs,
    )
    arc_d2 = arc(
        r,
        theta_b2,
        theta_e2,
        rotation_for_arc,
        color,
        alpha,
        center2,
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
        use_degree,
        plot,
        direction,
        return_petal,
        **kwargs,
    )

    # 画圆心（用于调试）
    if plot_center and plot:
        import matplotlib.pyplot as plt

        plt.scatter(
            center1[0], center1[1], color=center_color, s=center_size, alpha=alpha
        )
        plt.scatter(
            center2[0], center2[1], color=center_color, s=center_size, alpha=alpha
        )

    # 如果不绘制但需要返回花瓣数据
    if not plot:
        return (center1[0], center1[1]), (center2[0], center2[1]), arc_d1, arc_d2


# 任意宽度花瓣（带填充）
def petal_any_fill(
    r=1,
    d=0.5,
    rotation=0,
    color="#0f0",
    alpha=1,
    fill_color=None,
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
    plot_center=False,
    center_color="#0f0",
    center_size=8,
    use_degree=True,
    plot=True,
    direction="ccw",
    **kwargs,
):
    """
    绘制一片带填充的任意宽度花瓣。

    参数（新增/覆盖）:
        fill_color (str): 填充颜色，默认与 edge_color（或 color）一致。
        fill_alpha (float): 填充透明度，默认为 0.3。
        edge_color (str): 边缘线条颜色，默认与 color 一致。
        edge_width (float): 边缘线条宽度，默认与 linewidth 一致。
        edge_style (str): 边缘线条样式，默认与 linestyle 一致。

    其余参数与 petal_any 相同。
    """
    if ax is None:
        ax = plt.gca()

    # 获取花瓣数据（不绘制）
    result = petal_any(
        r=r,
        d=d,
        rotation=rotation,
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
        plot_center=False,
        center_color=center_color,
        center_size=center_size,
        use_degree=use_degree,
        plot=False,
        direction=direction,
    )

    if result is None:
        return None

    center1, center2, arc_d1, arc_d2 = result
    x1, y1 = arc_d1
    x2, y2 = arc_d2

    if not plot:
        return (x1, y1, x2, y2)

    # ---------- 填充与边缘参数 ----------
    fc = (
        fill_color
        if fill_color is not None
        else (edge_color if edge_color is not None else color)
    )
    ec = edge_color if edge_color is not None else color
    ew = edge_width if edge_width is not None else linewidth
    es = edge_style if edge_style is not None else linestyle

    # ---------- 填充：两弧直接拼接即形成闭合多边形 ----------
    # 弧1 从原点走到 (2a, 0)，弧2 从 (2a, 0) 走回原点 → 直接拼接即闭合
    x_fill = np.concatenate([x1, x2])
    y_fill = np.concatenate([y1, y2])
    ax.fill(x_fill, y_fill, color=fc, alpha=fill_alpha, linewidth=0)

    # ---------- 边缘线 ----------
    ax.plot(
        x1,
        y1,
        color=ec,
        alpha=alpha,
        linestyle=es,
        linewidth=ew,
        marker=marker,
        markersize=markersize,
        markerfacecolor=markerfacecolor,
        markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        **kwargs,
    )
    ax.plot(
        x2,
        y2,
        color=ec,
        alpha=alpha,
        linestyle=es,
        linewidth=ew,
        marker=marker,
        markersize=markersize,
        markerfacecolor=markerfacecolor,
        markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth,
        **kwargs,
    )

    ax.set_aspect("equal", adjustable="box")
    if label:
        ax.legend()

    # ---------- 圆心（可选，调试用） ----------
    if plot_center:
        plt.scatter(
            center1[0], center1[1], color=center_color, s=center_size, alpha=alpha
        )
        plt.scatter(
            center2[0], center2[1], color=center_color, s=center_size, alpha=alpha
        )


"""
Any Petal Flower Algorithm
"""


# 任意宽度单层花
def flower_any(
    r=1,
    d=0.5,
    N=12,
    rotation=0,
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
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot_center=False,
    center_color="#0f0",
    center_size=8,
    use_degree=True,
    plot=True,
    direction="ccw",
    return_petal=False,
    **kwargs,
):
    """
    任意宽度单层花——N 片 petal_any 花瓣均匀排列。

    参数:
        r (float): 两段圆弧的半径。
        d (float): 花瓣宽度参数，需满足 d <= 2r。
        N (int): 花瓣数量。
        rotation (float): 整体旋转角度，use_degree=True 时以度为单位。
        其余参数与 petal_any 相同。
    """
    for i in range(N):
        petal_any(
            r,
            d,
            (rotation + i * 360 / N if use_degree else rotation + i * 2 * np.pi / N),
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
            use_degree,
            plot,
            direction,
            return_petal,
            **kwargs,
        )


# 任意宽度多层花
def flowers_any(
    r=1,
    d=0.5,
    ratio=np.sqrt(2),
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
    markeredgecolor="k",
    markeredgewidth=1,
    ax=None,
    plot_center=False,
    center_color="#0f0",
    center_size=8,
    use_degree=False,
    plot=True,
    direction="ccw",
    return_flower=False,
    **kwargs,
):
    """
    任意宽度多层花——M 层结构相似的 petal_any 花瓣叠放。

    参数:
        r (float): 最内层（第 1 层）圆弧半径。
        d (float): 最内层花瓣宽度参数，需满足 d <= 2r。
        ratio (float): 相邻两层的大小比例，第 j 层缩放 ratio**(j-1)。
        M (int): 层数。
        N (int): 每层花瓣数量。
        theta (float): 相位偏移，use_degree=True 时以度为单位。
        其余参数与 petal_any 相同。

    与 flower.py 的 flowers 一致：
        - 层数 j 从 1 到 M，第 j 层 r、d 同时乘以 ratio**(j-1)（保持花瓣形状相似）；
        - 第 j 层整体多转 (j-1)*pi/N，使相邻层的花瓣错开半格；
        - 统一转为弧度后传给 petal_any，并显式传 use_degree=False 避免重复旋转。
    """
    # 统一转为弧度，后续统一用弧度传给 petal_any
    theta_rad = np.deg2rad(theta) if use_degree else theta

    for j in range(1, M + 1):
        for i in range(0, N):
            petal_any(
                r * (ratio ** (j - 1)),
                d * (ratio ** (j - 1)),
                2 * i * np.pi / N + (j - 1) * np.pi / N + theta_rad + np.pi / 2,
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


# 任意宽度单层花（带填充）
def flower_any_fill(
    r=1,
    d=0.5,
    N=12,
    rotation=0,
    color="#0f0",
    alpha=1,
    fill_color=None,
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
    plot_center=False,
    center_color="#0f0",
    center_size=8,
    use_degree=True,
    plot=True,
    direction="ccw",
    **kwargs,
):
    """任意宽度单层填充花——N 片带填充的 petal_any 花瓣均匀排列。

    新增参数（传递给每片花瓣的填充参数）:
        fill_color, fill_alpha, edge_color, edge_width, edge_style
    其余参数与 flower_any 相同。
    """
    for i in range(N):
        petal_any_fill(
            r,
            d,
            (rotation + i * 360 / N if use_degree else rotation + i * 2 * np.pi / N),
            color=color,
            alpha=alpha,
            fill_color=fill_color,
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
            use_degree=use_degree,
            plot=plot,
            direction=direction,
            **kwargs,
        )


# 任意宽度多层花（带填充）
def flowers_any_fill(
    r=1,
    d=0.5,
    ratio=np.sqrt(2),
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
    markeredgecolor="k",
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
    """任意宽度多层填充花——M 层带填充的 petal_any 花瓣叠放。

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
    其余参数与 flowers_any 相同（层间缩放、半格错位、弧度约定均一致）。
    """
    # 统一转为弧度，后续统一用弧度传给 petal_any_fill
    theta_rad = np.deg2rad(theta) if use_degree else theta

    # 第 j 层（j=1..M）的相对尺寸为 ratio**(j-1)
    scales = [ratio**j for j in range(M)]
    petal_colors = resolve_petal_colors(colors, M, N, color)
    petal_fill_colors = resolve_fill_colors(
        fill_colors, fill_color, petal_colors, M, N
    )

    for k in large_first(scales):
        for i in range(0, N):
            petal_any_fill(
                r * scales[k],
                d * scales[k],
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
                use_degree=False,  # rotation 已是弧度，通知 petal_any 不要再转
                plot=plot,
                direction=direction,
                **kwargs,
            )


if __name__ == "__main__":
    # flower_any(r=1, d=0.99, n=12)
    # flowers_any(1, 1)
    # flowers_any_fill()
    flower_any_fill(
        r=1,
        d=0.99,
        N=12,
        color="#0f0",
        fill_color="#f88",
        fill_alpha=0.5,
        linewidth=1.2,
    )
    plt.show()
