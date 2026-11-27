"""cprdspy.motion —— CPR 的运动内核（V0.3，从 0 重建，与旧 `cprdspy.rotor` 并存）。

分层
----
    MotionRotor        原子：常系数线性 ODE 的解（圆是退化特例）
    MotionComposition  叠加：γ(t) = offset + Σ R_k(t)，闭式速度/加速度/曲率
    analysis           频率结构：有理判定、闭合、周期格、Q-rank
    decompose          反编译：周期采样 → 椭圆原子（几何 → 程序）
    construct          构造糖：circle / ellipse / torus / torus_knot
    Curve / Arc        参数域与切段

与旧 rotor 的关键差别
--------------------
1. 原子是椭圆（u, v 任意线性无关），不是圆；圆只是 |u|=|v| 且 u⊥v 的退化特例。
2. 相位不进入原子，u = R(0)、v = Ṙ(0)/ω。
3. 频率是向量：d = 2 直接给曲面（环面 = 4 个多频原子）。
4. 闭合判据改成相对容差 + 精确分数运算，不再是 limit_denominator(1000) 的经验阈值。
5. 曲率闭式，不用 np.gradient。
"""

from .analysis import (
    closure_dimension,
    closure_period,
    fraction_gcd,
    period_lattice,
    rational_rank,
    snap,
)
from .bridge import to_motion, to_rotor
from .composition import MotionComposition
from .construct import (
    circle,
    ellipse,
    epitrochoid,
    from_complex,
    gallery,
    lima_con,
    lissajous,
    rose,
    torus,
    torus_knot,
    trefoil,
)
from .curve import Arc, Curve
from .decompose import (
    complexity,
    complexity_manifold,
    decompose,
    decompose_manifold,
    decomposition_error,
    decomposition_error_manifold,
    sample_manifold_grid,
)
from .rotor import MotionRotor

__all__ = [
    "MotionRotor",
    "MotionComposition",
    "Curve",
    "Arc",
    "decompose",
    "decompose_manifold",
    "decomposition_error",
    "decomposition_error_manifold",
    "complexity",
    "complexity_manifold",
    "sample_manifold_grid",
    "circle",
    "ellipse",
    "from_complex",
    "torus",
    "torus_knot",
    "rose",
    "lima_con",
    "epitrochoid",
    "lissajous",
    "trefoil",
    "gallery",
    "snap",
    "fraction_gcd",
    "closure_period",
    "period_lattice",
    "rational_rank",
    "closure_dimension",
    "to_motion",
    "to_rotor",
]
