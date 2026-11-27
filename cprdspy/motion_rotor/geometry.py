"""
geometry.py —— 闭式几何量辅助（nD 通用，与 HybridAtom 的 velocity/acceleration 配合）

公式全部是 GA 无坐标形式：
    曲率 κ = |v ∧ a| / |v|³    （任意 n 维，v∧a 的模 = √(|v|²|a|² − (v·a)²)）
    挠率 τ = (v · (a × ȧ)) / |v × a|²    （仅 3D，用叉积）
    弧长 s = ∫ |v| dt

HybridComposition.curvature() 已经是闭式了，这里的函数主要给旧 rotor 模块
采样后的几何分析提供统一 API。

版本: V1（2026-11-27）
"""

from __future__ import annotations

import numpy as np
from typing import Tuple, Optional


def compute_velocity(x, y=None, z=None, t=None):
    """2D/3D/nD 数值速度（从坐标数组反算，用 gradient）。"""
    if y is None and z is None:
        coords = [np.asarray(x, dtype=float)]
    elif z is None:
        coords = [np.asarray(x, dtype=float), np.asarray(y, dtype=float)]
    else:
        coords = [np.asarray(x, dtype=float), np.asarray(y, dtype=float),
                  np.asarray(z, dtype=float)]

    if t is None:
        t = np.linspace(0, 1, len(coords[0]))
    dt = float(t[1] - t[0]) if len(t) > 1 else 1.0

    return tuple(np.gradient(c, dt) for c in coords)


def compute_acceleration(x, y=None, z=None, t=None):
    """数值加速度：速度再 gradient 一次。"""
    vel = compute_velocity(x, y, z, t)
    if t is None:
        t = np.linspace(0, 1, len(vel[0]))
    dt = float(t[1] - t[0]) if len(t) > 1 else 1.0
    return tuple(np.gradient(v, dt) for v in vel)


def compute_curvature(*coords, t=None):
    """曲率 κ = |v∧a| / |v|³，从采样坐标数组算。GA 无坐标公式，任意 n 维成立。"""
    vel = compute_velocity(*coords, t=t)
    acc = compute_acceleration(*coords, t=t)

    speed_sq = sum(v ** 2 for v in vel)
    acc_sq = sum(a ** 2 for a in acc)
    dot_va = sum(v * a for v, a in zip(vel, acc))

    wedge_sq = np.maximum(speed_sq * acc_sq - dot_va ** 2, 0.0)
    wedge_norm = np.sqrt(wedge_sq)
    speed = np.maximum(np.sqrt(speed_sq), 1e-15)

    return wedge_norm / speed ** 3


def compute_torsion(x, y, z, t=None):
    """3D 挠率 τ = (v · (a × ȧ)) / |v × a|²。"""
    vx, vy, vz = compute_velocity(x, y, z, t=t)
    ax, ay, az = compute_acceleration(x, y, z, t=t)
    if t is None:
        t = np.linspace(0, 1, len(x))
    dt = float(t[1] - t[0]) if len(t) > 1 else 1.0
    jx = np.gradient(ax, dt)
    jy = np.gradient(ay, dt)
    jz = np.gradient(az, dt)

    cross_x = vy * az - vz * ay
    cross_y = vz * ax - vx * az
    cross_z = vx * ay - vy * ax
    cross_sq = cross_x ** 2 + cross_y ** 2 + cross_z ** 2
    cross_sq = np.maximum(cross_sq, 1e-30)

    return (cross_x * jx + cross_y * jy + cross_z * jz) / cross_sq


def arc_length(*coords, t=None):
    """弧长函数 s(t) = ∫₀ᵗ |v(τ)| dτ。"""
    vel = compute_velocity(*coords, t=t)
    speed = np.sqrt(sum(v ** 2 for v in vel))
    if t is None:
        t = np.linspace(0, 1, len(coords[0]))
    dt = float(t[1] - t[0]) if len(t) > 1 else 1.0
    s = np.cumsum(speed) * dt
    return s - s[0]
