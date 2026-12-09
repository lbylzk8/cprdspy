import numpy as np
import matplotlib.pyplot as plt

try:  # 作为包的一部分导入
    from .flower import *
    from .flower import oval_petal_beta  # 不在 flower.__all__ 里，显式导入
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
    from cprdspy.CPR_matplotlib.Flowers.flower import oval_petal_beta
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


def oval_reg_ratio(a=2, b=1, d=0.1, N=12, rot_by_center=True):
    r"""椭圆多层花的"规整"层间缩放比 ratio。

    吻合条件（与 ``flowers_reg`` 同一思想）：第 j 层某片花瓣（轴线取 0）的
    **瓣尖**恰好落在第 j+1 层那片相对转 δ = π/N 的花瓣的**下边界弧**上。
    记 β = arccos(d/2b)、x0 = a·sinβ、δ = π/N、ca = cosδ、sa = sinδ：

    - 星形模式（rot_by_center=True，花瓣以原点为中心，同 oval_flower）：
      把小瓣尖变换到上一层花瓣自身的坐标系后，落弧条件化为

      .. math:: A u^2 + a^2 d \sin\delta\, u + a^2\left(\frac{d^2}{4}-b^2\right)=0,
                \qquad A = b^2\cos^2\delta + a^2\sin^2\delta

      常数项 < 0（d < 2b），所以恒有**唯一正根** u*，且 ratio = x0 / u*。

    - 放射模式（rot_by_center=False，花瓣从 a−x0 伸到 a+x0，同 oval_flower_a）：

      .. math:: A u^2 + \left(a^2 d\sin\delta - 2ab^2\cos\delta\right)u
                + \frac{a^2d^2}{4}=0,

      取大根 u*（δ→0 时 u*→a+x0、ratio→1），ratio = (a+x0)/u*。
      有解当且仅当 tanδ ≤ (4b²−d²)/(4ad)；花瓣太胖或层内瓣数太少时无解，
      此时抛 ValueError。

    推导与数值校验见 ``docs/flower-petal-mathematics.md`` §5.3–5.4。

    Parameters
    ----------
    a, b, d : float
        单片椭圆花瓣参数（同 ``oval_petal``）。
    N : int
        每层花瓣数（δ = π/N）。
    rot_by_center : bool
        True 星形模式（默认）；False 放射模式。

    Returns
    -------
    float
        层间缩放比 ratio（> 1）。
    """
    b = float(b)
    d = abs(float(d))
    beta = oval_petal_beta(b, d)  # 校验 b>0、0≤d≤2b，并给出 β
    if N < 2:
        raise ValueError(f"N 至少为 2（δ=π/N 才有意义），收到 N={N!r}")

    delta = np.pi / N
    ca, sa = np.cos(delta), np.sin(delta)
    A = b * b * ca * ca + a * a * sa * sa
    x0 = a * np.sin(beta)  # 瓣尖到花瓣中心的距离

    if rot_by_center:
        # 星形模式：A u² + a²d·sa·u + a²(d²/4 − b²) = 0，唯一正根
        B = a * a * d * sa
        C = a * a * (d * d / 4.0 - b * b)
        u = (-B + np.sqrt(B * B - 4.0 * A * C)) / (2.0 * A)
        return x0 / u

    # 放射模式：取大根；判别式 < 0 说明该参数下"瓣尖落弧"无解
    B = a * a * d * sa - 2.0 * a * b * b * ca
    C = a * a * d * d / 4.0
    disc = B * B - 4.0 * A * C
    if disc < 0:
        raise ValueError(
            f"放射模式下 ratio 无解：花瓣太胖或层内瓣数太少。"
            f"存在条件为 tan(π/N) ≤ (4b²−d²)/(4ad)，"
            f"当前 a={a!r}, b={b!r}, d={d!r}, N={N!r} "
            f"（tan(π/N)={np.tan(delta):.6g}，右端={(4*b*b-d*d)/(4*a*d) if a*d>0 else float('inf'):.6g}）。"
            f"可增大 N 或减小 d，或改用 rot_by_center=True 的星形模式。"
        )
    u = (-B + np.sqrt(disc)) / (2.0 * A)
    if u <= 0:
        # N=2（δ=π/2）时判别式恰为 0 但根为负：几何上相邻层错开 90° 无落弧解
        raise ValueError(
            f"放射模式下 ratio 无解（或 N=2）：算出的 u*={u:.6g} ≤ 0。"
            f"N=2 时相邻层错开 90°，瓣尖落不到上一层弧上；"
            f"请用 N ≥ 3 或改用 rot_by_center=True 的星形模式。"
        )
    return (a + x0) / u


def oval_flowers_reg(
    a=2, b=1, d=0.1, M=3, N=12,
    rot_by_center=True,
    rotation=0, use_degree=True,
    color="#0f0", alpha=1, center=(0, 0), points=1000, ax=None,
):
    """椭圆多层花的"规整"版本——自动计算层间缩放比 ratio。

    ratio 由 :func:`oval_reg_ratio` 给出：让本层每片花瓣的瓣尖恰好落在
    上一层相邻花瓣（多转 δ = π/N）的下边界弧上，层与层无缝嵌套。
    其余参数与 ``oval_flowers`` 完全相同。
    """
    ratio = oval_reg_ratio(a=a, b=b, d=d, N=N, rot_by_center=rot_by_center)
    oval_flowers(
        a=a, b=b, d=d, ratio=ratio, M=M, N=N,
        rot_by_center=rot_by_center,
        rotation=rotation, use_degree=use_degree,
        color=color, alpha=alpha, center=center, points=points, ax=ax,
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
