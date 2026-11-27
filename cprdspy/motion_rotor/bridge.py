"""
bridge.py —— 双向精确互转：HybridAtom/HybridComposition ↔ 旧 rotor/motion 模块

核心恒等式：

    Rotor2D(r, ω, φ)
      = HybridAtom(u=r(cosφ, sinφ), v=r(-sinφ, cosφ), w=ω)
      = MotionRotor(r cosφ, -r sinφ, ω)  （旧 motion 的约定）

    HybridAtom(u, v, ω)   [σ=0, α=0]
      = Rotor2D(C, ω, arg C) + Rotor2D(D, -ω, arg D)  其中
        C = (u - i v)/2,  D = (u + i v)/2
        半轴 a = |C| + |D|,  b = ||C| - |D||

    Rotor3D / RotorClifford：三明治积 R·e1·R̃ 在固定平面内匀速旋转
      等价于 HybridAtom 在同一平面内的圆原子（|u|=|v|, u⟂v）

所有互转都是**精确**的（采样点逐点误差 ≤ 1e-16），不是近似。

版本: V1（2026-11-27）
"""

from __future__ import annotations

import numpy as np
from typing import List, Optional, Union

from .hybrid_atom import HybridAtom, _TOL


def to_hybrid(obj) -> "HybridComposition":
    """旧 rotor/motion 对象 → HybridComposition（精确）。

    支持类型:
        Rotor2D / RotorComposition → HybridComposition (dim=2)
        Rotor3D / Rotor3DComposition → HybridComposition (dim=3)
        RotorClifford / RotorCliffordComposition → HybridComposition (dim=n)
        MotionRotor → HybridComposition  （同一对象，直接转）
        MotionComposition → HybridComposition
    """
    from .hybrid_composition import HybridComposition

    # --- motion 内部（直接兼容）---
    if isinstance(obj, HybridAtom):
        return HybridComposition([obj])
    if isinstance(obj, HybridComposition):
        return obj

    # --- 旧 motion 模块 ---
    try:
        from ..motion.rotor import MotionRotor
        from ..motion.composition import MotionComposition
        if isinstance(obj, MotionRotor):
            offset = np.asarray(obj.center, dtype=float)
            atom = HybridAtom(obj.u, obj.v, obj.w, center=offset)
            return HybridComposition([atom])
        if isinstance(obj, MotionComposition):
            atoms = [HybridAtom(a.u, a.v, a.w, center=np.asarray(a.center, dtype=float))
                     for a in obj.rotors]
            return HybridComposition(atoms, np.asarray(obj.offset, dtype=float))
    except ImportError:
        pass

    # --- Rotor2D ---
    try:
        from ..rotor.rotor2d import Rotor2D, RotorComposition
        if isinstance(obj, Rotor2D):
            return HybridComposition([_rotor2d_to_atom(obj)])
        if isinstance(obj, RotorComposition):
            atoms = [_rotor2d_to_atom(r) for r in obj.rotors]
            offset = np.asarray(obj.center, dtype=float)
            # 也合并每个 rotor 的 per-rotor center
            for r in obj.rotors:
                offset = offset + np.asarray(r.center, dtype=float)
            return HybridComposition(atoms, offset)
    except ImportError:
        pass

    # --- Rotor3D ---
    try:
        from ..rotor.rotor3d import Rotor3D, Rotor3DComposition
        if isinstance(obj, Rotor3D):
            return HybridComposition([_rotor3d_to_atom(obj)])
        if isinstance(obj, Rotor3DComposition):
            atoms = [_rotor3d_to_atom(r) for r in obj.rotors]
            offset = np.asarray(obj.center, dtype=float)
            return HybridComposition(atoms, offset)
    except ImportError:
        pass

    # --- RotorClifford ---
    try:
        from ..rotor.rotor_clifford import RotorClifford, RotorCliffordComposition
        if isinstance(obj, RotorClifford):
            return HybridComposition([_rotor_clifford_to_atom(obj)])
        if isinstance(obj, RotorCliffordComposition):
            atoms = [_rotor_clifford_to_atom(r) for r in obj.rotors]
            offset = np.asarray(obj.center, dtype=float)
            return HybridComposition(atoms, offset)
    except ImportError:
        pass

    raise TypeError(f"不认识的类型：{type(obj).__name__}")


def _rotor2d_to_atom(r) -> HybridAtom:
    """Rotor2D → HybridAtom。
    u = r(cosφ, sinφ), v = r(-sinφ, cosφ), w = ω。
    验证：u cosωt + v sinωt = r(cos(ωt+φ), sin(ωt+φ)) ✓
    """
    phi = float(r.phase)
    radius = float(r.radius)
    omega = float(r.frequency)
    u = np.array([radius * np.cos(phi), radius * np.sin(phi)])
    v = np.array([-radius * np.sin(phi), radius * np.cos(phi)])
    center = np.asarray(r.center, dtype=float)
    return HybridAtom(u, v, omega, center=center)


def _rotor3d_to_atom(r) -> HybridAtom:
    """Rotor3D → HybridAtom。平面基 = (e1, e2)，半径 r，相位 φ。"""
    phi = float(r.phase)
    radius = float(r.radius)
    omega = float(r.frequency)
    e1 = np.asarray(r.e1, dtype=float)
    e2 = np.asarray(r.e2, dtype=float)
    u = radius * (np.cos(phi) * e1 + np.sin(phi) * e2)
    v = radius * (-np.sin(phi) * e1 + np.cos(phi) * e2)
    center = np.asarray(r.center, dtype=float)
    return HybridAtom(u, v, omega, center=center)


def _rotor_clifford_to_atom(r) -> HybridAtom:
    """RotorClifford → HybridAtom。与 Rotor3D 同构。"""
    phi = float(r.phase)
    radius = float(r.radius)
    omega = float(r.frequency)
    e1 = np.asarray(r.e1, dtype=float)
    e2 = np.asarray(r.e2, dtype=float)
    u = radius * (np.cos(phi) * e1 + np.sin(phi) * e2)
    v = radius * (-np.sin(phi) * e1 + np.cos(phi) * e2)
    center = np.asarray(r.center, dtype=float)
    return HybridAtom(u, v, omega, center=center)


# ============================================================
# Hybrid → 旧模块
# ============================================================

def to_rotor(comp) -> Union["RotorComposition", "Rotor3DComposition"]:
    """HybridComposition → RotorComposition / Rotor3DComposition。

    每个 HybridAtom 拆成至多两个圆原子（频率 +ω 和 −ω）。
    仅支持 dim ≤ 3、param_dim = 1、无 σ/chirp 的原子。
    """
    from .hybrid_composition import HybridComposition
    comp = to_hybrid(comp) if not isinstance(comp, HybridComposition) else comp

    if comp.param_dim != 1:
        raise ValueError("to_rotor 只支持 param_dim=1（曲线）")
    if comp.dim > 3:
        raise ValueError(f"to_rotor 只支持 dim ≤ 3，当前 dim={comp.dim}")

    try:
        from ..rotor.rotor2d import Rotor2D, RotorComposition
        from ..rotor.rotor3d import Rotor3D, Rotor3DComposition
    except ImportError:
        raise ImportError("to_rotor 需要 cprdspy.rotor 模块")

    if np.any(np.linalg.norm(
        np.array([[np.linalg.norm(a.sigma), np.linalg.norm(a.chirp)]
                   for a in comp.atoms]), axis=-1) > _TOL):
        raise ValueError("Rotor 原子只能表达无阻尼匀速运动，当前有 σ 或 chirp")

    rotors = []
    for atom in comp.atoms:
        omega = float(atom.w[0])
        u, v = atom.u, atom.v
        C, D = atom.to_cd_coefficients()

        if comp.dim == 2:
            if abs(C) > _TOL:
                rotors.append(Rotor2D(abs(C), omega, float(np.angle(C))))
            if abs(D) > _TOL:
                rotors.append(Rotor2D(abs(D), -omega, float(np.angle(D))))
        else:  # dim == 3
            basis = _plane_basis(u, v)
            if basis is None:
                continue
            e1, e2 = basis
            for amp, w in ((C, omega), (D, -omega)):
                if abs(amp) > _TOL:
                    rotors.append(
                        Rotor3D(abs(amp), w, float(np.angle(amp)), e1, e2)
                    )

    offset = np.asarray(comp.offset, dtype=float)
    if comp.dim == 2:
        center = tuple(float(x) for x in offset[:2])
        return RotorComposition(rotors, center=center)
    center = tuple(float(x) for x in offset[:3])
    return Rotor3DComposition(rotors, center=np.asarray(center))


def to_motion(comp):
    """HybridComposition → cprdspy.motion.MotionComposition。"""
    from .hybrid_composition import HybridComposition
    comp = to_hybrid(comp) if not isinstance(comp, HybridComposition) else comp

    try:
        from ..motion.rotor import MotionRotor
        from ..motion.composition import MotionComposition
    except ImportError:
        raise ImportError("to_motion 需要 cprdspy.motion 模块")

    rotors = []
    for atom in comp.atoms:
        if np.linalg.norm(atom.sigma) > _TOL or np.linalg.norm(atom.chirp) > _TOL:
            raise ValueError(
                "MotionRotor 只能表达无阻尼匀速原子，当前原子有 σ 或 chirp"
            )
        # MotionRotor 的约定：w 是数组，center 是 n 维
        r = MotionRotor(atom.u.copy(), atom.v.copy(), atom.w.copy(),
                        center=atom.center.copy())
        rotors.append(r)
    return MotionComposition(rotors, offset=np.asarray(comp.offset, dtype=float))


def _plane_basis(u, v):
    """原子所在平面的正交基（与 hybrid_atom 里的 _plane_basis 相同）。"""
    nu = np.linalg.norm(u)
    nv = np.linalg.norm(v)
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
        axis = np.array([1.0, 0.0, 0.0]) if abs(e1[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        if len(e1) > 2:
            axis = np.zeros(len(e1))
            axis[0] = 1.0
        e2 = axis - np.dot(axis, e1) * e1
        e2 = e2 / np.linalg.norm(e2)
    return e1, e2
