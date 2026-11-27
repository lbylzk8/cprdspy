"""Cycloid 模块 — 摆线、环面螺旋与傅里叶外摆线。

数学来源：``docs/CPR_Math/cpr_math1.md``。

公开 API:
    - cycloid            直摆线 / 短摆线 / 长摆线
    - trochoid           中心摆线
    - cycloid_ring       圆环摆线（内外摆线统一形式）
    - cycliod_ring       cycloid_ring 的旧拼写
    - epicycloid         圆外摆线（短/标准/长）
    - hypocycloid        圆内摆线（短/标准/长）
    - torus              环面曲面
    - torus_helix        环面螺旋线 / 环形螺旋线
    - torus_knot         (p, q) 环面纽结
    - torus_knot_link_count  环面纽结分支数 gcd(p, q)
    - rodin_coil         罗丹线圈预设
    - sphere_cycloid     圆圈上的球面运动（三维摆线）
    - func               公式求值辅助
    - fourier            公式驱动的二维傅里叶外摆线
    - fourier_r          按相邻半径比递推频率的外摆线
    - fourier_epicycles  二维外摆线核心函数
    - fourier_copilot    fourier_epicycles 的旧名
    - fourier_3d         三维球面傅里叶曲线
    - hyper_fourier      公式驱动的三维球面傅里叶曲线
    - fourier_coefficients  DFT 复系数
    - fourier_reconstruct   用 DFT 最强分量重建曲线
    - curvature_torsion  曲率 κ 与挠率 τ
    - plot_curvature     按 κ 给曲线着色
"""

from .cycloid import (
    cycloid,
    trochoid,
    cycloid_ring,
    cycliod_ring,
    epicycloid,
    hypocycloid,
    torus,
    torus_helix,
    torus_knot,
    torus_knot_link_count,
    rodin_coil,
    sphere_cycloid,
    func,
    fourier,
    fourier_r,
    fourier_epicycles,
    fourier_copilot,
    fourier_3d,
    hyper_fourier,
    fourier_coefficients,
    fourier_reconstruct,
    curvature_torsion,
    plot_curvature,
)

__all__ = [
    "cycloid",
    "trochoid",
    "cycloid_ring",
    "cycliod_ring",
    "epicycloid",
    "hypocycloid",
    "torus",
    "torus_helix",
    "torus_knot",
    "torus_knot_link_count",
    "rodin_coil",
    "sphere_cycloid",
    "func",
    "fourier",
    "fourier_r",
    "fourier_epicycles",
    "fourier_copilot",
    "fourier_3d",
    "hyper_fourier",
    "fourier_coefficients",
    "fourier_reconstruct",
    "curvature_torsion",
    "plot_curvature",
]
