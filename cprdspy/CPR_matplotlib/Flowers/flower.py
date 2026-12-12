import matplotlib.pyplot as plt
import numpy as np
from ..Arcs.arc import *


# 圆花瓣
def flower_petal(
    R=1,
    r=1,
    n=4,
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
    绘制一片花瓣。
    rotation: 如果 use_degree=True，则以度为单位；否则以弧度为单位。
    内部所有三角计算使用弧度（theta），传递给 arc 的角度参数应为不含旋转的基角，
    并把旋转通过 rotation 参数单独传给 arc（避免重复旋转）。
    """
    # 基本参数（弧度）
    angle = 2 * np.pi / n
    a = R * np.sin(np.pi / n)
    if r > 0:
        beta = np.arccos(min(1, max(-1, (a) / r)))  # 限制在[-1,1]范围内
    else:
        beta = 0
    theta_arc = np.pi / 2 - np.pi / n + np.arccos(min(1, max(-1, (a) / r)))

    # 将输入 rotation 转为弧度以便做三角运算
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation

    # 计算基角（不包含 rotation）——这些是 arc 的 angle1/angle2 基本值
    center1_theta = rotation_rad + angle / 2
    center2_theta = rotation_rad - angle / 2

    # 计算圆心坐标（使用 rotation_rad 定位圆心）
    center1 = (
        np.cos(center1_theta) * R + center[0],
        np.sin(center1_theta) * R + center[1],
    )
    center2 = (
        np.cos(center2_theta) * R + center[0],
        np.sin(center2_theta) * R + center[1],
    )

    # 角度计算（相对于各自圆心的起始和结束角度）
    if abs(r - a) < 1e-12:
        # 特殊情况：r = a
        theta1_base_rad = np.pi + angle / 2
        theta2_base_rad = np.pi + angle / 2 + theta_arc
        theta3_base_rad = np.pi / 2
        theta4_base_rad = np.pi / 2 + theta_arc
    elif r > a:
        # 一般情况：r > a
        theta1_base_rad = np.pi + angle / 2
        theta2_base_rad = np.pi + angle / 2 + theta_arc
        theta3_base_rad = np.pi / 2 - beta
        theta4_base_rad = np.pi / 2 - beta + theta_arc
    else:
        print("r=", r, ",a=", a)
        print(f"r<a,不能形成花瓣。最小需要 r > {a:.3f}")
        return None

    # 传给 arc 的角度参数：如果 use_degree，需要把基角从弧度转换为度数；
    # rotation_for_arc 则传入原始输入（度或弧度），由 arc 内部统一处理
    if use_degree:
        theta1 = np.rad2deg(theta1_base_rad)
        theta2 = np.rad2deg(theta2_base_rad)
        theta3 = np.rad2deg(theta3_base_rad)
        theta4 = np.rad2deg(theta4_base_rad)
        rotation_for_arc = rotation  # 原始度数
    else:
        theta1 = theta1_base_rad
        theta2 = theta2_base_rad
        theta3 = theta3_base_rad
        theta4 = theta4_base_rad
        rotation_for_arc = rotation_rad  # 弧度

    # 只有在需要绘制时才导入 matplotlib
    if plot:
        import matplotlib.pyplot as plt

        if ax is None:
            ax = plt.gca()

    arc_d1 = None
    arc_d2 = None

    # 选择绘制分支（传入的角度和 rotation_for_arc 已与 use_degree 匹配）
    if abs(r - a) < 1e-12 or r > a:
        arc_d1 = arc(
            r,
            theta1,
            theta2,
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
            theta3,
            theta4,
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
    if not plot and arc_d1 is not None and arc_d2 is not None:
        return (center1[0], center1[1]), (center2[0], center2[1]), arc_d1, arc_d2


# 圆花瓣（带填充）
def flower_petal_fill(
    R=1,
    r=1,
    n=4,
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
    绘制一片带填充的花瓣。

    参数（新增/覆盖）:
        fill_color (str): 填充颜色，默认与 edge_color（或 color）一致。
        fill_alpha (float): 填充透明度，默认为 0.3。
        edge_color (str): 边缘线条颜色，默认与 color 一致。
        edge_width (float): 边缘线条宽度，默认与 linewidth 一致。
        edge_style (str): 边缘线条样式，默认与 linestyle 一致。

    其余参数与 flower_petal 相同。

    花瓣分类:
        - R < r: 荷花花瓣 (r > a, r > R)
        - R = r: 睡莲花瓣 (r > a 或 r = a, r = R)
        - R > r: 曼陀罗花瓣 (r > a 或 r = a, r < R)
    """
    # ---------- 几何计算 ----------
    angle = 2 * np.pi / n
    a = R * np.sin(np.pi / n)
    if r > 0:
        beta = np.arccos(min(1, max(-1, a / r)))
    else:
        beta = 0
    theta_arc = np.pi / 2 - np.pi / n + np.arccos(min(1, max(-1, a / r)))

    # 将输入 rotation 转为弧度做三角运算
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation

    # 计算圆心坐标
    center1_theta = rotation_rad + angle / 2
    center2_theta = rotation_rad - angle / 2
    center1 = (
        np.cos(center1_theta) * R + center[0],
        np.sin(center1_theta) * R + center[1],
    )
    center2 = (
        np.cos(center2_theta) * R + center[0],
        np.sin(center2_theta) * R + center[1],
    )

    # ---------- 分支：根据 r 与 a 的关系计算角度 ----------
    if r < a:
        # 不能形成花瓣
        print(f"r={r:.3f}, a={a:.3f}, R={R:.3f}")
        print(f"r<a, 不能形成花瓣。最小需要 r > {a:.3f}")
        return None

    elif abs(r - a) < 1e-12:
        # r = a（此时 beta = 0，两弧在中心处相切）
        # R < r 为特殊曼陀罗花瓣，R = r 为睡莲花瓣
        theta1_base_rad = np.pi + angle / 2
        theta2_base_rad = np.pi + angle / 2 + theta_arc
        theta3_base_rad = np.pi / 2
        theta4_base_rad = np.pi / 2 + theta_arc

    else:  # r > a
        # R < r 为普通曼陀罗花瓣，R = r 为睡莲花瓣，R > r 为荷花花瓣
        theta1_base_rad = np.pi + angle / 2
        theta2_base_rad = np.pi + angle / 2 + theta_arc
        theta3_base_rad = np.pi / 2 - beta
        theta4_base_rad = np.pi / 2 - beta + theta_arc

    # ---------- 角度转换 ----------
    if use_degree:
        theta1 = np.rad2deg(theta1_base_rad)
        theta2 = np.rad2deg(theta2_base_rad)
        theta3 = np.rad2deg(theta3_base_rad)
        theta4 = np.rad2deg(theta4_base_rad)
        rotation_for_arc = rotation  # 原始度数
    else:
        theta1 = theta1_base_rad
        theta2 = theta2_base_rad
        theta3 = theta3_base_rad
        theta4 = theta4_base_rad
        rotation_for_arc = rotation_rad

    # ---------- 获取弧数据（不绘制） ----------
    x1, y1 = arc(
        r, theta1, theta2, rotation_for_arc,
        center=center1, points=points,
        use_degree=use_degree, plot=False, direction=direction,
    )
    x2, y2 = arc(
        r, theta3, theta4, rotation_for_arc,
        center=center2, points=points,
        use_degree=use_degree, plot=False, direction=direction,
    )

    if not plot:
        return (x1, y1, x2, y2)

    # ---------- 填充与边缘参数 ----------
    if ax is None:
        ax = plt.gca()

    fc = fill_color if fill_color is not None else (edge_color if edge_color is not None else color)
    ec = edge_color if edge_color is not None else color
    ew = edge_width if edge_width is not None else linewidth
    es = edge_style if edge_style is not None else linestyle

    # ---------- 填充：两弧直接拼接即形成闭合多边形 ----------
    # 弧1 从交点A走到交点B，弧2 从交点B走回交点A → 直接拼接即闭合
    x_fill = np.concatenate([x1, x2])
    y_fill = np.concatenate([y1, y2])
    ax.fill(x_fill, y_fill, color=fc, alpha=fill_alpha, linewidth=0)

    # ---------- 边缘线 ----------
    ax.plot(x1, y1, color=ec, alpha=alpha, linestyle=es, linewidth=ew,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, **kwargs)
    ax.plot(x2, y2, color=ec, alpha=alpha, linestyle=es, linewidth=ew,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, **kwargs)

    ax.set_aspect("equal", adjustable="box")
    if label:
        ax.legend()

    # ---------- 圆心（可选，调试用） ----------
    if plot_center:
        plt.scatter(center1[0], center1[1], color=center_color, s=center_size, alpha=alpha)
        plt.scatter(center2[0], center2[1], color=center_color, s=center_size, alpha=alpha)


"""
Flower Algorithms
"""


# 单层花
def flower(
    R=1,
    r=1,
    n=4,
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
    for i in range(N):
        flower_petal(
            R,
            r,
            n,
            (
                rotation + i * 360 / N + 90
                if use_degree
                else rotation + i * 2 * np.pi / N + np.pi / 2
            ),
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


# 单层花（带填充）
def flower_fill(
    R=1,
    r=1,
    n=4,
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
    """单层填充花朵——N 片带填充的圆花瓣均匀排列。

    新增参数（传递给每片花瓣的填充参数）:
        fill_color, fill_alpha, edge_color, edge_width, edge_style
    其余参数与 flower 相同。
    """
    for i in range(N):
        flower_petal_fill(
            R, r, n,
            (
                rotation + i * 360 / N + 90
                if use_degree
                else rotation + i * 2 * np.pi / N + np.pi / 2
            ),
            color=color, alpha=alpha,
            fill_color=fill_color, fill_alpha=fill_alpha,
            edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
            center=center, points=points,
            linestyle=linestyle, linewidth=linewidth, label=label,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, ax=ax,
            plot_center=plot_center, center_color=center_color, center_size=center_size,
            use_degree=use_degree, plot=plot, direction=direction,
            **kwargs,
        )


# 多层花


def flowers(
    R=1,
    r=1,
    n=4,
    ratio=np.sqrt(2),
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
    plot_center=False,
    center_color="r",
    center_size=5,
    use_degree=False,
    plot=True,
    direction="ccw",
    return_flower=False,
    **kwargs,
):
    # 统一转为弧度，后续统一用弧度传给 flower_petal
    theta_rad = np.deg2rad(theta) if use_degree else theta

    for j in range(1, M + 1):
        for i in range(0, N):
            flower_petal(
                R * (ratio ** (j - 1)),
                r * (ratio ** (j - 1)),
                n,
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
                False,  # rotation 已是弧度，通知 flower_petal 不要再转
                plot,
                direction,
                return_flower,
                **kwargs,
            )


# 椭圆花瓣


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


def oval_petal_beta(b, d):
    r"""椭圆花瓣的椭圆参数截断角 β（弧度）。

    一片椭圆花瓣 = 两个椭圆 (x/a)² + (y ∓ d/2)²/b² = 1 的公共部分（透镜形）。
    两个椭圆只在 y = 0 上相交，交点为 x = ±x0，其中

    .. math:: x_0 = a\sin\beta,\qquad \cos\beta = \frac{d}{2b}

    所以截断角必须满足 ``β = arccos(d / (2b))`` —— **β 只由 b、d 决定，与长半轴 a 无关**；
    a 只负责花瓣沿 x 方向的拉伸。

    旧实现把 a 写进了 β 的反正切（``tanβ = (b/a)·√(4a²−d²)/d``），只有在 a = b 时
    才与上式等价；a ≠ b 时两段弧到不了 y = 0，花瓣尖端会留缝（a=3,b=1,d=1.8 时缝宽 0.43）。

    参数:
        b (float): 椭圆 y 方向半轴，必须 > 0。
        d (float): 两个椭圆中心的 y 方向距离，须满足 |d| ≤ 2b。

    返回:
        float: β ∈ [0, π/2]。d = 0 时 β = π/2（两半弧拼成完整椭圆）；
        |d| = 2b 时 β = 0（花瓣退化为一点）。
    """
    b = float(b)
    d = abs(float(d))
    if not np.isfinite(b) or b <= 0:
        raise ValueError(f"b 必须是正的半短轴（y 方向半轴），收到 b={b!r}")
    if not np.isfinite(d):
        raise ValueError(f"d 必须是有限实数，收到 d={d!r}")
    if d > 2 * b + 1e-12 * max(1.0, b):
        raise ValueError(
            f"d={d:g} 超过 2b={2 * b:g}：两个椭圆不再相交，构不成花瓣。"
            f"椭圆花瓣要求 0 ≤ d ≤ 2b（d 是两椭圆中心的 y 方向距离，b 是 y 半轴）。"
        )
    return float(np.arccos(min(1.0, d / (2.0 * b))))


def oval_petal_a(a, b, d, rotation=0, use_degree=True, color="b", alpha=1, center=(0, 0), points=1000):
    """椭圆花瓣（简化版）。

    rotation (float): 旋转角度（度或弧度取决于 use_degree）。
    use_degree (bool): rotation 是否使用角度制，默认 True（度）。
    d (float): 两椭圆中心的 y 方向距离，须满足 0 ≤ d ≤ 2b；d 越接近 2b，花瓣越窄，
        到 2b 时退化为一点。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    d = abs(float(d))
    beta = oval_petal_beta(b, d)
    beta_b1 = np.pi / 2 - beta
    beta_e1 = np.pi / 2 + beta
    beta_b2 = 3 * np.pi / 2 - beta
    beta_e2 = 3 * np.pi / 2 + beta
    # oval_arc 按 use_degree 解释角度：默认角度制，就必须把弧度换成度
    # （旧版本把弧度直接当度传下去，默认参数下只画出 0.25°–2.9° 的一小段，花瓣根本不成形）
    if use_degree:
        beta_b1, beta_e1 = np.rad2deg(beta_b1), np.rad2deg(beta_e1)
        beta_b2, beta_e2 = np.rad2deg(beta_b2), np.rad2deg(beta_e2)
    center1 = (center[0], center[1] - d / 2)
    center2 = (center[0], center[1] + d / 2)
    center1_rot = rotate_point((a, center[1] - d / 2), rotation_rad)
    center2_rot = rotate_point((a, center[1] + d / 2), rotation_rad)
    oval_arc(
        a, b, beta_b1, beta_e1,
        angle=rotation,  # oval_arc 内部自己处理 use_degree
        color=color, alpha=alpha, center=center1_rot, points=points,
        use_degree=use_degree,
    )
    oval_arc(
        a, b, beta_b2, beta_e2,
        angle=rotation,
        color=color, alpha=alpha, center=center2_rot, points=points,
        use_degree=use_degree,
    )


def oval_petal(
    a=2,
    b=1,
    d=0.5,
    rotation=0,
    rot_by_center=True,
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
    use_degree=True,
    plot=True,
    **kwargs,
):
    """
    绘制一个椭圆花瓣形状。

    参数:
        a (float): 椭圆的长轴长度。
        b (float): 椭圆的短轴长度（y 方向半轴），必须 > 0。
        d (float): 两椭圆中心的 y 方向距离，须满足 0 ≤ d ≤ 2b。d = 0 时两段弧拼成
            一个完整椭圆；d → 2b 时花瓣越来越窄，到 2b 退化成一点。
        rotation (float): 旋转角度（度或弧度，取决于 use_degree），默认为0。
        color (str): 颜色，默认为绿色("#0f0")。
        alpha (float): 透明度，默认为1（不透明）。
        center (tuple): 中心坐标，默认为(0, 0)。
        points (int): 用于绘制弧的点数，默认为1000。
        use_degree (bool): 是否使用角度制（True为角度，False为弧度），默认为True。
        linestyle (str): 线型，默认为实线("-")。
        linewidth (int): 线宽，默认为1。
        label (str): 图例标签，默认为None。
        marker (str): 标记样式，默认为None。
        markersize (int): 标记大小，默认为5。
        markerfacecolor (str): 标记填充颜色，默认为红色("r")。
        markeredgecolor (str): 标记边缘颜色，默认为黑色("k")。
        markeredgewidth (int): 标记边缘宽度，默认为1。
        ax (matplotlib.axes.Axes): 目标坐标轴，默认为None（使用当前坐标轴）。
        plot (bool): 是否绘制图像，默认为True。如果为False，则返回计算得到的坐标。
        **kwargs: 其他传递给 plt.plot 的参数。

    三种挂载方式（``rot_by_center``）：
        True（默认，星形）：两个支撑椭圆中心在 (0, ∓d/2)，瓣尖在 ±x0；
        False（放射，``oval_flower_a``）：中心在 (a, ∓d/2)，瓣尖在 a±x0，
            内尖 a−x0 到原点留有中心洞；
        "center"（中心，``oval_petal_c``）：中心在 (x0, ∓d/2)，瓣尖在 0 与 2x0，
            内尖恰好落在原点。

    返回:
        如果 plot=True:
            None
        如果 plot=False:
            tuple: (x1, y1, x2, y2) 计算得到的两个弧的坐标值。
    """
    # 计算 beta 角度（弧度）：必须让 b·cos(beta) = d/2，两段弧才落在两椭圆的交点上
    d = abs(float(d))
    beta = oval_petal_beta(b, d)
    beta_b1_rad = np.pi / 2 - beta
    beta_e1_rad = np.pi / 2 + beta
    beta_b2_rad = 3 * np.pi / 2 - beta
    beta_e2_rad = 3 * np.pi / 2 + beta

    # rotation 转弧度
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation

    # 计算中心点
    center1 = (center[0], center[1] - d / 2)
    center2 = (center[0], center[1] + d / 2)
    if rot_by_center == "center":
        # 中心模式（oval_petal_c）：支撑椭圆中心在 (x0, ∓d/2)，
        # 内瓣尖落在原点、外瓣尖在 2*x0
        x0 = a * np.sin(beta)
        center1_rot = rotate_point((x0, center[1] - d / 2), rotation_rad)
        center2_rot = rotate_point((x0, center[1] + d / 2), rotation_rad)
    elif rot_by_center:
        center1_rot = rotate_point(center1, rotation_rad)
        center2_rot = rotate_point(center2, rotation_rad)
    else:
        center1_rot = rotate_point((a, center[1] - d / 2), rotation_rad)
        center2_rot = rotate_point((a, center[1] + d / 2), rotation_rad)

    # 如果不绘制图像，返回坐标值（使用弧度做三角运算）
    if not plot:
        theta1 = np.linspace(beta_b1_rad, beta_e1_rad, points)
        x1 = (
            a * np.cos(theta1) * np.cos(rotation_rad)
            - b * np.sin(theta1) * np.sin(rotation_rad)
            + center1_rot[0]
        )
        y1 = (
            a * np.cos(theta1) * np.sin(rotation_rad)
            + b * np.sin(theta1) * np.cos(rotation_rad)
            + center1_rot[1]
        )

        theta2 = np.linspace(beta_b2_rad, beta_e2_rad, points)
        x2 = (
            a * np.cos(theta2) * np.cos(rotation_rad)
            - b * np.sin(theta2) * np.sin(rotation_rad)
            + center2_rot[0]
        )
        y2 = (
            a * np.cos(theta2) * np.sin(rotation_rad)
            + b * np.sin(theta2) * np.cos(rotation_rad)
            + center2_rot[1]
        )

        return (x1, y1, x2, y2)

    # 绘制时，将弧的起止角按需转为角度制传给 oval_arc
    if use_degree:
        beta_b1 = np.rad2deg(beta_b1_rad)
        beta_e1 = np.rad2deg(beta_e1_rad)
        beta_b2 = np.rad2deg(beta_b2_rad)
        beta_e2 = np.rad2deg(beta_e2_rad)
    else:
        beta_b1, beta_e1 = beta_b1_rad, beta_e1_rad
        beta_b2, beta_e2 = beta_b2_rad, beta_e2_rad

    # 绘制第一个弧
    oval_arc(
        a,
        b,
        beta_b1,
        beta_e1,
        angle=rotation,
        color=color,
        alpha=alpha,
        center=center1_rot,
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
        use_degree=use_degree,
        **kwargs,
    )

    # 绘制第二个弧
    oval_arc(
        a,
        b,
        beta_b2,
        beta_e2,
        angle=rotation,
        color=color,
        alpha=alpha,
        center=center2_rot,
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
        use_degree=use_degree,
        **kwargs,
    )


# 椭圆花瓣（中心汇聚模式 c）
def oval_petal_c(
    a=2,
    b=1,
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
    use_degree=True,
    plot=True,
    **kwargs,
):
    """椭圆花瓣（中心汇聚模式 c，c = center）。

    与 ``oval_petal(rot_by_center=False)``（放射模式）的区别只在平移量：
    放射模式把支撑椭圆中心放在 (a, ∓d/2)，内瓣尖落在 a−x0，中心留洞；
    本函数把中心放在 (x0, ∓d/2)，内瓣尖落在**原点**、外瓣尖在 2*x0，
    因此一圈花瓣天然汇聚于中心。

    参数与 ``oval_petal`` 相同；``rot_by_center`` 固定为 "center"。
    ``plot=False`` 时同样返回 (x1, y1, x2, y2)。
    """
    return oval_petal(
        a=a, b=b, d=d, rotation=rotation, rot_by_center="center",
        color=color, alpha=alpha, center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth, ax=ax,
        use_degree=use_degree, plot=plot,
        **kwargs,
    )


# 椭圆花瓣（带填充）
def oval_petal_fill(
    a=2,
    b=1,
    d=0.5,
    rotation=0,
    rot_by_center=True,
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
    use_degree=True,
    plot=True,
    **kwargs,
):
    """
    绘制一个带填充的椭圆花瓣形状。

    参数（新增/覆盖）:
        fill_color (str): 填充颜色，默认与 edge_color（或 color）一致。
        fill_alpha (float): 填充透明度，默认为 0.3。
        edge_color (str): 边缘线条颜色，默认与 color 一致。
        edge_width (float): 边缘线条宽度，默认与 linewidth 一致。
        edge_style (str): 边缘线条样式，默认与 linestyle 一致。

    其余参数与 oval_petal 相同。
    """
    if ax is None:
        ax = plt.gca()

    # 获取椭圆花瓣数据（不绘制）
    result = oval_petal(
        a=a, b=b, d=d, rotation=rotation, rot_by_center=rot_by_center,
        color=color, alpha=alpha, center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth, ax=ax,
        use_degree=use_degree, plot=False,
        **kwargs,
    )

    if result is None:
        return None

    x1, y1, x2, y2 = result

    # 确定填充和边缘参数
    fc = fill_color if fill_color is not None else (edge_color if edge_color is not None else color)
    ec = edge_color if edge_color is not None else color
    ew = edge_width if edge_width is not None else linewidth
    es = edge_style if edge_style is not None else linestyle

    if not plot:
        return (x1, y1, x2, y2)

    # 填充：弧1 从右交点→左交点，弧2 从左交点→右交点
    # 两弧首尾衔接，直接拼接即形成闭合多边形
    x_fill = np.concatenate([x1, x2])
    y_fill = np.concatenate([y1, y2])
    ax.fill(x_fill, y_fill, color=fc, alpha=fill_alpha, linewidth=0)

    # 边缘线
    ax.plot(x1, y1, color=ec, alpha=alpha, linestyle=es, linewidth=ew,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, **kwargs)
    ax.plot(x2, y2, color=ec, alpha=alpha, linestyle=es, linewidth=ew,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, **kwargs)

    ax.set_aspect("equal", adjustable="box")
    if label:
        ax.legend()


# 椭圆花瓣（带填充，中心汇聚模式 c）
def oval_petal_c_fill(
    a=2,
    b=1,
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
    use_degree=True,
    plot=True,
    **kwargs,
):
    """带填充的椭圆花瓣（中心汇聚模式 c，内瓣尖落在原点）。

    参数与 ``oval_petal_fill`` 相同；``rot_by_center`` 固定为 "center"。
    """
    return oval_petal_fill(
        a=a, b=b, d=d, rotation=rotation, rot_by_center="center",
        color=color, alpha=alpha,
        fill_color=fill_color, fill_alpha=fill_alpha,
        edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
        center=center, points=points,
        linestyle=linestyle, linewidth=linewidth, label=label,
        marker=marker, markersize=markersize,
        markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
        markeredgewidth=markeredgewidth, ax=ax,
        use_degree=use_degree, plot=plot,
        **kwargs,
    )


"""
Oval Flower Algorithm
"""


def oval_flower(
    a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000,
):
    """椭圆花瓣花朵。

    rotation (float): 旋转角度（度或弧度取决于 use_degree）。
    use_degree (bool): rotation 是否使用角度制，默认 True（度）。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for i in range(n):
        oval_petal(
            a, b, d,
            rotation_rad + i * 2 * np.pi / n,
            1,  # rot_by_center
            color, alpha, center, points,
            use_degree=False,  # 内部已经转为弧度
        )


def oval_flower_a(
    a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000,
):
    """椭圆花瓣花朵（旋转模式 a）。

    rotation (float): 旋转角度（度或弧度取决于 use_degree）。
    use_degree (bool): rotation 是否使用角度制，默认 True（度）。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for i in range(n):
        oval_petal(
            a, b, d,
            rotation_rad + i * 2 * np.pi / n,
            False,  # rot_by_center
            color, alpha, center, points,
            use_degree=False,  # 内部已经转为弧度
        )


def oval_flower_c(
    a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000,
):
    """椭圆花瓣花朵（中心汇聚模式 c，c = center）。

    每片花瓣用 ``oval_petal_c`` 绘制：内瓣尖落在原点、外瓣尖在 2*x0，
    一整圈花瓣在中心无缝汇聚。这是对 ``oval_flower_a``（放射模式，
    内尖 a−x0 > 0，中心留洞）的补充；``oval_flower_a`` 保持不变。

    rotation (float): 旋转角度（度或弧度取决于 use_degree）。
    use_degree (bool): rotation 是否使用角度制，默认 True（度）。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for i in range(n):
        oval_petal(
            a, b, d,
            rotation_rad + i * 2 * np.pi / n,
            "center",  # rot_by_center
            color, alpha, center, points,
            use_degree=False,  # 内部已经转为弧度
        )


def oval_flowers(
    a=2, b=1, d=0.1, ratio=1.3, M=3, N=12,
    rot_by_center=True,
    rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000, ax=None,
):
    """椭圆花瓣多层花（``flowers`` 的椭圆版）。

    第 j 层（j = 1…M）把整片花瓣等比缩放 ``s_j = ratio**(j-1)``
    （a、b、d 一起缩放，花瓣形状不变），并相对上一层多转半个步距 π/N，
    使相邻两层花瓣交错排布：

        rotation + i·2π/N + (j-1)·π/N,   i = 0…N-1

    Parameters
    ----------
    a, b, d : float
        单片椭圆花瓣的参数（同 ``oval_petal``）：支撑椭圆半轴 a、b，
        两椭圆中心的 y 向距离 d（0 ≤ d ≤ 2b）。
    ratio : float
        层间缩放比（> 0），默认 1.3。第 j 层整体缩放 ratio**(j-1)。
        与 ``flowers`` 一样，ratio > 1 时层号越大花越大。
    M, N : int
        层数、每层花瓣数。
    rot_by_center : bool
        True（默认）星形模式：花瓣以原点为中心（同 ``oval_flower``）；
        False 放射模式：花瓣从 a−x0 伸到 a+x0（同 ``oval_flower_a``）。
    rotation : float
        整体旋转角（度或弧度取决于 use_degree）。
    use_degree : bool
        rotation 是否使用角度制，默认 True（度）。
    color, alpha, center, points, ax
        同 ``oval_petal``。

    Notes
    -----
    要让相邻两层"严丝合缝"（本层瓣尖正好落在上一层花瓣的边界弧上），
    请用 ``flowers_reg.oval_flowers_reg``，它会自动算出 ratio；
    对应公式与推导见 ``docs/flower-petal-mathematics.md`` §5.3–5.4。
    """
    if ratio <= 0:
        raise ValueError(f"ratio 必须为正数，收到 ratio={ratio!r}")
    if M < 1 or N < 1:
        raise ValueError(f"M、N 必须为正整数，收到 M={M!r}, N={N!r}")
    # 提前校验 d ≤ 2b（oval_petal 内部也会校验，这里先给出一次清晰报错）
    oval_petal_beta(b, d)

    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for j in range(1, M + 1):
        s = ratio ** (j - 1)
        for i in range(N):
            oval_petal(
                a=a * s, b=b * s, d=d * s,
                rotation=rotation_rad + i * 2 * np.pi / N + (j - 1) * np.pi / N,
                rot_by_center=rot_by_center,
                color=color, alpha=alpha, center=center, points=points,
                use_degree=False,  # 内部已经转为弧度
                ax=ax,
            )


def oval_flowers_a(
    a=2, b=1, d=0.1, ratio=1.3, M=3, N=12,
    rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000, ax=None,
):
    """椭圆花瓣多层花（旋转模式 a，``oval_flowers`` 的放射版）。

    等价于 ``oval_flowers(..., rot_by_center=False)``：每片花瓣先平移到
    ``(a, ±d/2)`` 再绕原点旋转，从 ``a−x0`` 伸到 ``a+x0``，像一圈向外张开的花瓣。
    第 j 层整体缩放 ``ratio**(j-1)``、相位多 ``(j-1)·π/N``，层间交错方式与
    ``oval_flowers`` 相同。

    要让瓣尖恰好落在上一层花瓣的边界弧上，请用
    ``flowers_reg.oval_flowers_a_reg``（ratio 自动计算）。
    其余参数说明见 ``oval_flowers`` / ``oval_petal``。
    """
    oval_flowers(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rot_by_center=False,
        rotation=rotation, use_degree=use_degree,
        color=color, alpha=alpha, center=center, points=points, ax=ax,
    )


def oval_flowers_c(
    a=2, b=1, d=0.1, ratio=1.3, M=3, N=12,
    rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000, ax=None,
):
    """椭圆花瓣多层花（中心汇聚模式 c，c = center）。

    与 ``oval_flowers_a`` 的区别只有平移量：每层把支撑椭圆中心放在
    (x0, ∓d/2)（而不是 (a, ∓d/2)），所以无论 ``ratio`` 取多少，
    每片花瓣的内瓣尖都恰好落在原点，外瓣尖在 2*x0*ratio**(j-1)。
    层间缩放与相位与 ``oval_flowers`` 相同：

        a、b、d 同乘 ratio**(j-1)，相位 = rotation + i·2π/N + (j-1)·π/N

    要让相邻层"严丝合缝"（本层外瓣尖落在上一层相邻花瓣的下边界弧上），
    请用 ``flowers_reg.oval_flowers_c_reg``。

    参数说明见 ``oval_flowers`` / ``oval_petal_c``。
    """
    if ratio <= 0:
        raise ValueError(f"ratio 必须为正数，收到 ratio={ratio!r}")
    if M < 1 or N < 1:
        raise ValueError(f"M、N 必须为正整数，收到 M={M!r}, N={N!r}")
    oval_petal_beta(b, d)  # 校验 0 ≤ d ≤ 2b

    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for j in range(1, M + 1):
        s = ratio ** (j - 1)
        for i in range(N):
            oval_petal(
                a=a * s, b=b * s, d=d * s,
                rotation=rotation_rad + i * 2 * np.pi / N + (j - 1) * np.pi / N,
                rot_by_center="center",
                color=color, alpha=alpha, center=center, points=points,
                use_degree=False,  # 内部已经转为弧度
                ax=ax,
            )


# 椭圆花瓣花朵（带填充）
def oval_flower_fill(
    a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True,
    color="#0f0", alpha=1,
    fill_color=None, fill_alpha=0.3,
    edge_color=None, edge_width=None, edge_style=None,
    center=(0, 0), points=1000,
    linestyle="-", linewidth=1, label=None,
    marker=None, markersize=5,
    markerfacecolor="r", markeredgecolor="k", markeredgewidth=1,
    ax=None, plot=True,
    **kwargs,
):
    """椭圆花瓣花朵（带填充，rot_by_center=True）。

    新增参数（传递给每片花瓣的填充参数）:
        fill_color, fill_alpha, edge_color, edge_width, edge_style
    其余参数与 oval_flower 相同。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for i in range(n):
        oval_petal_fill(
            a, b, d,
            rotation_rad + i * 2 * np.pi / n,
            rot_by_center=True,
            color=color, alpha=alpha,
            fill_color=fill_color, fill_alpha=fill_alpha,
            edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
            center=center, points=points,
            linestyle=linestyle, linewidth=linewidth, label=label,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, ax=ax,
            use_degree=False, plot=plot,
            **kwargs,
        )


# 椭圆花瓣花朵（带填充，旋转模式 a）
def oval_flower_a_fill(
    a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True,
    color="#0f0", alpha=1,
    fill_color=None, fill_alpha=0.3,
    edge_color=None, edge_width=None, edge_style=None,
    center=(0, 0), points=1000,
    linestyle="-", linewidth=1, label=None,
    marker=None, markersize=5,
    markerfacecolor="r", markeredgecolor="k", markeredgewidth=1,
    ax=None, plot=True,
    **kwargs,
):
    """椭圆花瓣花朵（带填充，rot_by_center=False）。

    新增参数（传递给每片花瓣的填充参数）:
        fill_color, fill_alpha, edge_color, edge_width, edge_style
    其余参数与 oval_flower_a 相同。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for i in range(n):
        oval_petal_fill(
            a, b, d,
            rotation_rad + i * 2 * np.pi / n,
            rot_by_center=False,
            color=color, alpha=alpha,
            fill_color=fill_color, fill_alpha=fill_alpha,
            edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
            center=center, points=points,
            linestyle=linestyle, linewidth=linewidth, label=label,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, ax=ax,
            use_degree=False, plot=plot,
            **kwargs,
        )


# 椭圆花瓣花朵（带填充，中心汇聚模式 c）
def oval_flower_c_fill(
    a=2, b=1, d=0.1, n=12, rotation=0, use_degree=True,
    color="#0f0", alpha=1,
    fill_color=None, fill_alpha=0.3,
    edge_color=None, edge_width=None, edge_style=None,
    center=(0, 0), points=1000,
    linestyle="-", linewidth=1, label=None,
    marker=None, markersize=5,
    markerfacecolor="r", markeredgecolor="k", markeredgewidth=1,
    ax=None, plot=True,
    **kwargs,
):
    """椭圆花瓣花朵（带填充，中心汇聚模式 c）。

    每片花瓣用 ``oval_petal_c_fill`` 绘制，内瓣尖落在原点。
    新增参数（传递给每片花瓣的填充参数）:
        fill_color, fill_alpha, edge_color, edge_width, edge_style
    其余参数与 ``oval_flower_c`` 相同。
    """
    rotation_rad = np.deg2rad(rotation) if use_degree else rotation
    for i in range(n):
        oval_petal_fill(
            a, b, d,
            rotation_rad + i * 2 * np.pi / n,
            rot_by_center="center",
            color=color, alpha=alpha,
            fill_color=fill_color, fill_alpha=fill_alpha,
            edge_color=edge_color, edge_width=edge_width, edge_style=edge_style,
            center=center, points=points,
            linestyle=linestyle, linewidth=linewidth, label=label,
            marker=marker, markersize=markersize,
            markerfacecolor=markerfacecolor, markeredgecolor=markeredgecolor,
            markeredgewidth=markeredgewidth, ax=ax,
            use_degree=False, plot=plot,
            **kwargs,
        )


__all__ = [
    "flower_petal",
    "flower_petal_fill",
    "flower",
    "flower_fill",
    "flowers",
    "rotate_point",
    "oval_petal_a",
    "oval_petal",
    "oval_petal_c",
    "oval_petal_fill",
    "oval_petal_c_fill",
    "oval_flower",
    "oval_flower_fill",
    "oval_flower_a",
    "oval_flower_a_fill",
    "oval_flower_c",
    "oval_flower_c_fill",
    "oval_flowers",
    "oval_flowers_a",
    "oval_flowers_c",
]
