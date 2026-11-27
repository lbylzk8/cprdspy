"""
cprdspy.motion_rotor —— 统一运动内核 V1

把 cprdspy.rotor（群轨道语言）和 cprdspy.motion（线性 ODE 解空间语言）
在同一个数学框架里统一：

    HybridAtom 是二阶常系数线性 ODE 解 + SO(n) 群轨道的统一原语
    HybridComposition 是多原子叠加（Fourier-Laplace 级数）

数学本质：
    HybridAtom(u, v, ω, σ=0, α=0, B=None) 对应常系数线性 ODE
        γ'' - 2σ γ' + (σ² + ω²) γ = 0
    的实解空间基，外加可选的 SO(n) 平面旋转。

与旧模块的关系：
    Rotor2D(r, ω, φ)         ↔ HybridAtom(u, v, ω) 其中 u = r cosφ, v = r sinφ
    MotionRotor(u, v, ω)     ↔ HybridAtom(u, v, ω) （同一对象！）
    Rotor3D(r, ω, φ, e1, e2) ↔ HybridAtom 在 bivector=e1∧e2 平面里的圆原子

三层架构：
    DSL 层     → construct.* 预设（圆/椭圆/螺线/Chirp花/陀螺/环面/玫瑰）
    表示层     → HybridAtom = 原语；HybridComposition = 叠加
    求解层     → 闭式 evaluate/velocity/acceleration/curvature
              → FFT / Prony / ESPRIT 稀疏反编译
              → 统一 closure_period + period_lattice + Q-rank

作者: cprdspy team
"""

from .hybrid_atom import HybridAtom, HarmonicAtom
from .hybrid_composition import HybridComposition
from .geometry import (
    compute_velocity,
    compute_acceleration,
    compute_curvature,
    compute_torsion,
    arc_length,
)
from .analysis import (
    closure_period,
    period_lattice,
    rational_rank,
)
from .construct import (
    circle, ellipse, line, spiral, chirp_atom,
    rose, epicycle, torus, torus_knot, gyro,
    lissajous, flower, gallery,
)
from .decompose import decompose, decompose_fft, decompose_prony
from .bridge import to_hybrid, to_rotor, to_motion

__all__ = [
    # 核心原语
    "HybridAtom",
    "HarmonicAtom",
    "HybridComposition",
    # 几何
    "compute_velocity",
    "compute_acceleration",
    "compute_curvature",
    "compute_torsion",
    "arc_length",
    # 分析
    "closure_period",
    "period_lattice",
    "rational_rank",
    # 构造预设
    "circle", "ellipse", "line", "spiral", "chirp_atom",
    "rose", "epicycle", "torus", "torus_knot", "gyro",
    "lissajous", "flower", "gallery",
    # 反编译
    "decompose", "decompose_fft", "decompose_prony",
    # 桥接
    "to_hybrid", "to_rotor", "to_motion",
]
