"""bridge.py —— 两个模块的精确互转：群轨道（rotor）⟷ ODE 解空间（motion）。

这不是"格式转换"，是同一段运动在两种语言里的坐标：

    rotor 原子   R(t) = r e^{i(ωt+φ)}     （S¹ 上的一条轨道，圆）
    motion 原子  γ(t) = u cos θ + v sin θ  （谐振子解，椭圆；θ = ωt）

恒等式
------
把括号展开：

    r cos(ωt+φ) = r cos φ · cos θ − r sin φ · sin θ
    r sin(ωt+φ) = r sin φ · cos θ + r cos φ · sin θ

所以

    u = r(cos φ, sin φ),     v = r(−sin φ, cos φ)   （2D）
    u = r(cos φ e₁ + sin φ e₂),  v = r(−sin φ e₁ + cos φ e₂)   （3D）

反过来（平面内，记复坐标 z = x + iy）：

    γ(θ) = u_c cos θ + v_c sin θ
         = ½(u_c − i v_c) e^{iθ} + ½(u_c + i v_c) e^{−iθ}

于是

    C = (u_c − i v_c)/2   →  半径 |C|、频率 +ω、相位 arg C
    D = (u_c + i v_c)/2   →  半径 |D|、频率 −ω、相位 arg D

**任意椭圆（含退化成线段的情形）都能精确拆成至多两个反向圆转子**，
且半轴 a = |C| + |D|、b = | |C| − |D| | —— 因为 max_θ|z| 与 min_θ|z| 就是半轴。
rotor → motion 是一个原子换一个原子；motion → rotor 是一个原子换两个。
"""

from __future__ import annotations

import numpy as np

from .composition import MotionComposition
from .rotor import MotionRotor


__all__ = ["to_motion", "to_rotor"]


_TOL = 1e-12


# ----------------------------------------------------------------------
# rotor → motion
# ----------------------------------------------------------------------
def _motion_from_2d_atom(rotor) -> MotionRotor:
    r = float(rotor.radius)
    phi = float(rotor.phase)
    u = np.array([r * np.cos(phi), r * np.sin(phi)])
    v = np.array([-r * np.sin(phi), r * np.cos(phi)])
    return MotionRotor(u, v, float(rotor.frequency))


def _motion_from_3d_atom(rotor) -> MotionRotor:
    r = float(rotor.radius)
    phi = float(rotor.phase)
    c, s = np.cos(phi), np.sin(phi)
    u = r * (c * rotor.e1 + s * rotor.e2)
    v = r * (-s * rotor.e1 + c * rotor.e2)
    return MotionRotor(u, v, float(rotor.frequency))


def to_motion(obj):
    """Rotor2D / Rotor3D / 其组合 → MotionComposition（精确，采样点误差 ~1e-16）。

    中心全部并进 `offset`：rotor 允许每个原子自带 center，
    而 motion 只有组合级 offset，两者是同一件事的不同存储位置。
    """
    from ..rotor.rotor2d import Rotor2D, RotorComposition
    from ..rotor.rotor3d import Rotor3D, Rotor3DComposition

    if isinstance(obj, MotionRotor):
        return MotionComposition([obj])
    if isinstance(obj, MotionComposition):
        return obj

    if isinstance(obj, (Rotor2D, Rotor3D)):
        atoms = [obj]
        offset = np.asarray(obj.center, dtype=float)
    elif isinstance(obj, (RotorComposition, Rotor3DComposition)):
        atoms = list(obj.rotors)
        offset = np.asarray(obj.center, dtype=float)
        for a in atoms:
            offset = offset + np.asarray(a.center, dtype=float)
    else:
        raise TypeError(f"不认识的类型：{type(obj).__name__}")

    is_3d = isinstance(obj, (Rotor3D, Rotor3DComposition))
    builder = _motion_from_3d_atom if is_3d else _motion_from_2d_atom
    rotors = [builder(a) for a in atoms]
    return MotionComposition(rotors, offset)


# ----------------------------------------------------------------------
# motion → rotor
# ----------------------------------------------------------------------
def _plane_basis(u, v):
    """原子所在平面的正交基 (e1, e2)；u ≈ 0 时改用 v 定 e1。"""
    nu, nv = np.linalg.norm(u), np.linalg.norm(v)
    if nu > _TOL:
        e1 = u / nu
    elif nv > _TOL:
        e1 = v / nv
    else:
        return None
    w = v - np.dot(v, e1) * e1
    if np.linalg.norm(w) > _TOL:
        e2 = w / np.linalg.norm(w)
    else:
        # v ∥ u（退化线段）：随便取一个垂直方向，圆的半径会是 0，不影响结果
        axis = np.array([1.0, 0.0, 0.0]) if abs(e1[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e2 = axis - np.dot(axis, e1) * e1
        e2 = e2 / np.linalg.norm(e2)
    return e1, e2


def _split_atom(rotor):
    """一个 motion 原子 → (C, D)：γ = C e^{iωt} + D e^{-iωt}（平面复坐标下）。"""
    u = np.asarray(rotor.u, dtype=float)
    v = np.asarray(rotor.v, dtype=float)
    basis = _plane_basis(u, v)
    if basis is None:
        return None, None, None
    e1, e2 = basis
    u_c = complex(np.dot(u, e1), np.dot(u, e2))
    v_c = complex(np.dot(v, e1), np.dot(v, e2))
    C = (u_c - 1j * v_c) / 2.0
    D = (u_c + 1j * v_c) / 2.0
    return C, D, basis


def to_rotor(comp):
    """MotionComposition（d = 1、n ≤ 3）→ RotorComposition / Rotor3DComposition。

    每个原子最多展开成两个反向圆转子（|C| 或 |D| 为 0 时只出一个）。
    n > 3 或参数维 d > 1 时不支持：那是 motion 独占的领域（高维原子没有
    "一个平面 + 一个标量频率"的结构）。
    """
    comp = to_motion(comp)
    if comp.param_dim != 1:
        raise ValueError(
            f"参数维 d = {comp.param_dim}：只有 d = 1 的曲线能写成圆转子（每个原子一个标量频率）"
        )
    dim = comp.dim
    if dim > 3:
        raise ValueError(f"环境维 n = {dim} > 3：Rotor2D/Rotor3D 表达不了，留在 motion 里")

    from ..rotor.rotor2d import Rotor2D, RotorComposition
    from ..rotor.rotor3d import Rotor3D, Rotor3DComposition

    rotors = []
    for atom in comp.rotors:
        omega = float(atom.w[0])
        u = np.asarray(atom.u, dtype=float)
        v = np.asarray(atom.v, dtype=float)

        if dim <= 2:
            # 2D：直接用全局复坐标，不需要平面基（基会吃掉相位）
            u_c = complex(u[0], u[1])
            v_c = complex(v[0], v[1])
            C = (u_c - 1j * v_c) / 2.0
            D = (u_c + 1j * v_c) / 2.0
            for amp, w in ((C, omega), (D, -omega)):
                if abs(amp) > _TOL:
                    rotors.append(Rotor2D(abs(amp), w, float(np.angle(amp))))
            continue

        C, D, basis = _split_atom(atom)
        if C is None:
            continue
        e1, e2 = basis
        for amp, w in ((C, omega), (D, -omega)):
            if abs(amp) > _TOL:
                rotors.append(
                    Rotor3D(abs(amp), w, float(np.angle(amp)), e1, e2)
                )

    offset = np.asarray(comp.offset, dtype=float)
    center = tuple(offset[:2]) if dim <= 2 else tuple(offset[:3])
    if dim <= 2:
        return RotorComposition(rotors, center)
    return Rotor3DComposition(rotors, center)
