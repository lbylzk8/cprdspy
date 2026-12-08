"""
construct.py —— 预设构造：用最少参数生成常见 HybridComposition

数学对应：
    circle(r, ω, φ)       = HybridAtom(u=r cosφ, v=r sinφ, ω)
    ellipse(a, b)          = HybridAtom(u=(a,0), v=(0,b), ω=1)
    spiral(r, ω, σ)        = HybridAtom(r, ω, σ≠0) →螺线
    chirp_petal(k, ω, α)   = HybridAtom(ω + α·t 扫频的花
    gyro(r, ω1, ω2)        = 两个 HybridAtom 叠加 →陀螺
    torus(R, r, p, q)      = 4 个 HybridAtom →环面
    rose(k)                = 2 个圆原子 →玫瑰线 r=cos(kθ)
    knot(p, q)             = 3 个圆原子 →三叶结/5,2结等

版本: V1（2026-11-27）
"""

from __future__ import annotations

import numpy as np
from typing import Optional, Tuple, Union, List

from .hybrid_atom import HybridAtom
from .hybrid_composition import HybridComposition


# ============================================================
# 基础形状（单原子）
# ============================================================

def circle(radius: float = 1.0, omega: float = 1.0, phase: float = 0.0,
           center=None, dim: int = 2, plane: Optional[str] = None) -> HybridAtom:
    """圆原子：|u|=|v|=radius, u⟂v。MotionRotor 与 Rotor2D 的公共子集。"""
    c, s = np.cos(phase), np.sin(phase)
    if dim == 2:
        u = np.array([radius * c, radius * s])
        v = np.array([-radius * s, radius * c])
    elif dim == 3:
        # 默认 xy 平面，plane 可指定
        if plane is None or plane in ("xy", "yx", "z"):
            e1, e2 = np.array([1, 0, 0]), np.array([0, 1, 0])
        elif plane in ("yz", "zy", "x"):
            e1, e2 = np.array([0, 1, 0]), np.array([0, 0, 1])
        elif plane in ("zx", "xz", "y"):
            e1, e2 = np.array([0, 0, 1]), np.array([1, 0, 0])
        else:
            e1, e2 = np.array([1, 0, 0]), np.array([0, 1, 0])
        u = radius * (c * e1 + s * e2)
        v = radius * (-s * e1 + c * e2)
    else:
        # nD：取前两个坐标方向
        u = np.zeros(dim); u[0] = radius * c; u[1] = radius * s
        v = np.zeros(dim); v[0] = -radius * s; v[1] = radius * c

    center_arr = np.zeros(dim) if center is None else np.asarray(center, dtype=float)
    return HybridAtom(u, v, omega, center=center_arr)


def ellipse(a: float, b: float, omega: float = 1.0,
            phase: float = 0.0, center=None) -> HybridAtom:
    """椭圆原子：半轴 a, b（a ≥ b）。
    u = (a cosφ, b sinφ), v = (-a sinφ, b cosφ) → 半轴正好是 a, b。
    """
    c, s = np.cos(phase), np.sin(phase)
    u = np.array([a * c, b * s])
    v = np.array([-a * s, b * c])
    center_arr = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridAtom(u, v, omega, center=center_arr)


def line(omega: float = 1.0, length: float = 2.0, center=None) -> HybridAtom:
    """线段原子：退化为一维振动。v ∥ u。"""
    u = np.array([length, 0.0])
    v = np.array([0.0, 0.0])
    center_arr = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridAtom(u, v, omega, center=center_arr)


# ============================================================
# 推广原子（有 σ 或 chirp）
# ============================================================

def spiral(radius: float = 1.0, omega: float = 1.0, sigma: float = 0.1,
           chirp: float = 0.0, center=None) -> HybridAtom:
    """螺线原子（对数螺线：σ≠0 时半径指数增长/衰减）。"""
    c, s = 1.0, 0.0  # 相位 0 最直观，用 u=(r,0), v=(0,r) 保证圆底
    u = np.array([radius * c, radius * s])
    v = np.array([-radius * s, radius * c])
    center_arr = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridAtom(u, v, omega, center=center_arr, sigma=sigma, chirp=chirp)


def chirp_atom(a: float = 1.0, b: float = 1.0, omega: float = 1.0,
               chirp: float = 0.01, phase: float = 0.0,
               center=None) -> HybridAtom:
    """Chirp 椭圆原子：频率随时间线性扫 ω → ω + αt。"""
    c, s = np.cos(phase), np.sin(phase)
    u = np.array([a * c, b * s])
    v = np.array([-a * s, b * c])
    center_arr = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridAtom(u, v, omega, center=center_arr, chirp=chirp)


# ============================================================
# 多原子组合（HybridComposition）
# ============================================================

def rose(k: int = 5, scale: float = 1.0, center=None) -> HybridComposition:
    """玫瑰线 r = cos(kθ) —— 两个圆原子的叠加！
    恒等式：cos(kθ)·(cosθ, sinθ) = ½·(cos((k+1)θ), sin((k+1)θ)) + ½·(cos((1-k)θ), sin((1-k)θ))
    直接对 C = 0.5（正实数），所以 atom2 的 phase 应为 0 且 ω = -(k-1)。
    k 奇：闭合周期 π，花瓣数 = k；k 偶：周期 2π，花瓣数 = 2k。
    """
    r1 = scale * 0.5
    atom1 = circle(r1, k + 1, 0, dim=2)
    atom2 = circle(r1, -(k - 1), 0, dim=2)
    offset = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridComposition([atom1, atom2], offset)


def epicycle(R: float = 3.0, r: float = 1.0, n: int = 7,
             d: float = 0.0, center=None) -> HybridComposition:
    """外摆线（万花尺）：两个圆的叠加。
    z = (R-r)e^{iωt} + d·e^{−i((R-r)/r)ωt}
    """
    omega = 1.0
    atom1 = circle(R - r, omega, 0, dim=2)
    ratio = (R - r) / r
    if d > 0:
        atom2 = circle(d, -omega * ratio, 0, dim=2)
    else:
        atom2 = circle(r, -omega * ratio, 0, dim=2)
    offset = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridComposition([atom1, atom2], offset)


def torus(R: float = 3.0, r: float = 1.0, p: int = 5, q: int = 7,
          center=None) -> HybridComposition:
    """环面 = 4 个多频原子叠加。
    参数：θ ∈ R^2, ω ∈ {(p,0), (p,q), (p,-q), (0,q)}。

    前两个原子 x 分量：
        (R+r)cos(pθ₁) + r cos(pθ₁ + qθ₂) = (R+2r)cos pθ₁ + r cos(pθ₁+qθ₂) - r cos pθ₁
      标准展开：见 motion/construct.py 里的 torus，4 原子保证闭式。
    """
    # 先构造参数化标准环面
    u0 = np.array([R + r, 0.0, 0.0])
    v0 = np.array([0.0, 0.0, 0.0])
    atom_x_p0 = HybridAtom(
        np.array([R + r, 0.0, 0.0]), np.array([0.0, 0.0, 0.0]),
        np.array([p, 0]),
    )
    atom_x_pq = HybridAtom(
        np.array([r, 0.0, 0.0]), np.array([0.0, r, 0.0]),
        np.array([p, q]),
    )
    atom_x_pmq = HybridAtom(
        np.array([r, 0.0, 0.0]), np.array([0.0, -r, 0.0]),
        np.array([p, -q]),
    )
    atom_x_0q = HybridAtom(
        np.array([0.0, 0.0, r]), np.array([0.0, 0.0, 0.0]),
        np.array([0, q]),
    )
    offset = np.zeros(3) if center is None else np.asarray(center, dtype=float)
    return HybridComposition(
        [atom_x_p0, atom_x_pq, atom_x_pmq, atom_x_0q], offset
    )


def torus_knot(p: int = 2, q: int = 3, R: float = 3.0, r: float = 1.0,
               center=None) -> HybridComposition:
    """环面纽结：环面的对角切片 u = v。
    在 motion_rotor 语言里就是 torus 的 4 个原子在 u=v=t 下的参数域等价物。
    对每个 torus 原子 ω=(a,b)，对角切片后的频率 = a+b，u,v 保持不变。
    这样得到 d=1 的 HybridComposition，求值精确等于 torus(np.column_stack([t, t]))。
    """
    tor = torus(R, r, p, q)
    knot_atoms = []
    for a in tor.atoms:
        omega_new = float(a.w[0] + a.w[1])  # ω·(t,t) = (a+b)·t
        # param_dim 变了，sigma/chirp 需要广播到 1 维
        sigma_scalar = float(a.sigma[0]) if a.sigma.size > 0 else 0.0
        chirp_scalar = float(a.chirp[0]) if a.chirp.size > 0 else 0.0
        knot_atoms.append(HybridAtom(
            a.u, a.v, omega_new, center=a.center,
            sigma=sigma_scalar, chirp=chirp_scalar,
        ))
    offset = np.zeros(3) if center is None else np.asarray(center, dtype=float)
    return HybridComposition(knot_atoms, offset)


def gyro(radius: float = 1.0, omega1: float = 1.0, omega2: float = 5.0,
         center=None) -> HybridComposition:
    """陀螺：SO(3) 双轴旋转的轨道。
    在 HybridAtom 语言里，就是两个不同平面的圆原子叠加。"""
    atom1 = circle(radius, omega1, 0, dim=3, plane="xy")
    atom2 = circle(radius * 0.8, omega2, 0, dim=3, plane="yz")
    offset = np.zeros(3) if center is None else np.asarray(center, dtype=float)
    return HybridComposition([atom1, atom2], offset)


def lissajous(a: int = 3, b: int = 2, Ax: float = 1.0, Ay: float = 1.0,
              center=None) -> HybridComposition:
    """利萨如图：每轴一个线段原子（u ∥ x, v ∥ y）。"""
    # 线段原子：v ∥ u（运动是一维的）
    atom_x = HybridAtom(np.array([Ax, 0.0]), np.array([0.0, 0.0]), a)
    atom_y = HybridAtom(np.array([0.0, Ay]), np.array([0.0, 0.0]), b)
    offset = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    return HybridComposition([atom_x, atom_y], offset)


def flower(n_petals: int = 5, scale: float = 1.0, inner: float = 0.0,
           center=None) -> HybridComposition:
    """n 瓣花的 motion 构造：两个圆（n+1 和 n-1 频率）的叠加，
    加上一个大圆（频率 0，inner 控制花心大小）。"""
    atom1 = circle(scale * 0.5, n_petals + 1, 0, dim=2)
    atom2 = circle(scale * 0.5, -(n_petals - 1), np.pi, dim=2)
    atoms = [atom1, atom2]
    offset = np.zeros(2) if center is None else np.asarray(center, dtype=float)
    if inner > 0:
        atoms.append(HybridAtom(np.array([inner, 0.0]), np.array([0.0, 0.0]), 0.0))
    return HybridComposition(atoms, offset)


# ============================================================
# 预设画廊
# ============================================================

def gallery() -> dict:
    """几个经典预设。"""
    return {
        "circle": circle(2.0, 1.0),
        "ellipse": ellipse(2.0, 0.5),
        "rose_5": rose(5, 1.0),
        "rose_7": rose(7, 1.0),
        "epicycle": epicycle(3.0, 1.0, 7),
        "torus": torus(3.0, 1.0, 5, 7),
        "trefoil_knot": torus_knot(2, 3),
        "gyro": gyro(1.0, 1.0, 5.0),
        "lissajous_3_2": lissajous(3, 2),
        "flower_5": flower(5, 1.0),
        "spiral_decay": spiral(1.0, 1.0, sigma=-0.05),
        "spiral_grow": spiral(1.0, 1.0, sigma=0.05),
        "chirp_ellipse": chirp_atom(2.0, 0.5, 1.0, chirp=0.02),
    }
