"""construct.py —— 常用运动的构造糖：circle / ellipse / torus / torus_knot。

这里没有一个"形状函数"在直接画点：
圆、椭圆、环面、环面纽结全部是 MotionRotor 的叠加。
这是判断分层是否正确的实用检验 —— 若某个形状必须另写一条公式，
说明分层漏了东西。
"""

from __future__ import annotations

import numpy as np

from .composition import MotionComposition
from .rotor import MotionRotor


__all__ = ["circle", "ellipse", "from_complex", "torus", "torus_knot", "gallery"]


def circle(radius=1.0, frequency=1.0, phase=0.0, center=None):
    """2D 圆：R(t) = center + r(cos(ωt+φ), sin(ωt+φ))。"""
    u = np.array([radius * np.cos(phase), radius * np.sin(phase)])
    v = np.array([-radius * np.sin(phase), radius * np.cos(phase)])  # v = i u
    return MotionRotor(u, v, frequency, center)


def ellipse(a=1.0, b=1.0, frequency=1.0, angle=0.0, center=None):
    """2D 椭圆：半轴 a, b，主轴相对 x 轴旋转 angle。"""
    c, s = np.cos(angle), np.sin(angle)
    u = np.array([a * c, a * s])
    v = np.array([-b * s, b * c])
    return MotionRotor(u, v, frequency, center)


def _circular_atom(amp, frequency, dim=2, plane_axis=(0, 1), offset=None):
    """复振幅 amp 的圆转子：z = amp e^{iθ}，嵌入 dim 维的 (plane_axis[0], plane_axis[1]) 平面。

    平面内的实部/虚部对应:
        u = (Re amp, Im amp),  v = (-Im amp, Re amp)
    """
    i, j = plane_axis
    u = np.zeros(dim)
    v = np.zeros(dim)
    u[i] = amp.real
    u[j] = amp.imag
    v[i] = -amp.imag
    v[j] = amp.real
    return MotionRotor(u, v, frequency, offset)


def from_complex(C, D=0j, frequency=1.0, center=None):
    """椭圆原子 = 两个反向圆：C e^{iωt} + D e^{-iωt}。

    u = C + D，v = i(C - D)；半轴 a = |C|+|D|，b = ||C|-|D||。
    D = 0 时退化为圆（is_circular() 为真）。
    """
    C = complex(C)
    D = complex(D)
    u_c = C + D
    v_c = 1j * (C - D)
    return MotionRotor(
        np.array([u_c.real, u_c.imag]),
        np.array([v_c.real, v_c.imag]),
        frequency,
        center,
    )


def torus(R=3.0, r=1.0, p=1, q=1):
    """环面**曲面**：参数 (u, v) ∈ R^2，4 个多频原子。

        x + iy = R e^{ipu} + (r/2) e^{i(pu+qv)} + (r/2) e^{i(pu-qv)}
        z      = r sin(qv)

    代入 u = v = t 就得到 (p, q) 环面纽结 —— 曲线是曲面的对角切片。
    """
    rotors = [
        # 1) 主圆 R e^{ipu}
        MotionRotor(np.array([R, 0.0, 0.0]), np.array([0.0, R, 0.0]), (p, 0)),
        # 2) r/2 e^{i(pu+qv)}
        MotionRotor(np.array([r / 2, 0.0, 0.0]), np.array([0.0, r / 2, 0.0]), (p, q)),
        # 3) r/2 e^{i(pu-qv)}
        MotionRotor(np.array([r / 2, 0.0, 0.0]), np.array([0.0, r / 2, 0.0]), (p, -q)),
        # 4) z = r sin(qv)  —— 退化转子（u = 0，纯线段振动）
        MotionRotor(np.array([0.0, 0.0, 0.0]), np.array([0.0, 0.0, r]), (0, q)),
    ]
    return MotionComposition(rotors)


def torus_knot(R=3.0, r=1.0, *, p=1, q=1):
    """环面纽结**曲线**（d = 1）：与 torus(R, r, p, q) 在 u = v = t 上的限制完全一致。

    频率集合 {p, p+q, p-q, q} —— 这就是 docs §31 说的"频率结构"。

    p, q 是**关键字参数**：`torus_knot(2, 3)` 会被误读成 (R=2, r=3)，
    想画 (2,3) 纽结必须写 `torus_knot(R=3, r=1, p=2, q=3)`。
    """
    if int(p) == int(q):
        raise ValueError(
            f"p = q = {p} 时环面纽结退化成单圈（频率 p-q = 0），"
            "请给互不相同的 (p, q)，例如 p=2, q=3 的三叶结。"
        )
    rotors = [
        _circular_atom(R, p, 3),
        _circular_atom(r / 2, p + q, 3),
        _circular_atom(r / 2, p - q, 3),
        MotionRotor(np.zeros(3), np.array([0.0, 0.0, r]), q),
    ]
    return MotionComposition(rotors)

# ----------------------------------------------------------------------
# gallery：全部是"两个圆 / 三个圆"的经典曲线
# ----------------------------------------------------------------------
def rose(k=3, radius=1.0, phase=0.0):
    """玫瑰线 r = cos(kθ)（或 sin）：**两个圆转子**。

        cos(kθ) e^{iθ} = ½ e^{i(k+1)θ} + ½ e^{i(1−k)θ}

    花瓣数 = k（k 奇）/ 2k（k 偶），闭合周期 = π（k 奇）/ 2π（k 偶）。
    phase 用 sin 版本：cos(kθ+φ) e^{iθ}。
    """
    k = float(k)
    return MotionComposition([
        _circular_atom(radius / 2 * np.exp(1j * phase), k + 1),
        _circular_atom(radius / 2 * np.exp(-1j * phase), 1 - k),
    ])


def lima_con(a=1.0, b=0.6, frequency=1.0):
    """蜗线 / 心形线 r = a + b cos θ：

        (a + b cos θ) e^{iθ} = a e^{iθ} + ½ e^{2iθ} + ½

    两个圆转子 + 一个 offset（`b/2`）。b = a 时是心形线。
    """
    return MotionComposition(
        [
            _circular_atom(a, frequency, 2),
            _circular_atom(b / 2, 2 * frequency, 2),
        ],
        offset=np.array([b / 2, 0.0]),
    )


def epitrochoid(R=3.0, r=1.0, d=1.0, frequency=1.0):
    """万花尺（外摆线族）：**两个反向圆转子**。

        z = (R − r) e^{iωt} + d e^{−i((R − r)/r)ωt}

    d = r 时是外摆线，d < r 是内摆线族的花形。
    """
    ratio = (R - r) / r
    return MotionComposition([
        _circular_atom(R - r, frequency, 2),
        _circular_atom(d, -ratio * frequency, 2),
    ])


def lissajous(A=1.0, B=1.0, a=1, b=2, delta=0.0, epsilon=np.pi / 2):
    """利萨如：每轴一个线段原子（u ∥ v 的退化椭圆）。

        x = A sin(at + δ),  y = B sin(bt + ε)
    """
    ax = A * np.sin(delta), A * np.cos(delta)
    by = B * np.sin(epsilon), B * np.cos(epsilon)
    return MotionComposition([
        MotionRotor(np.array([ax[0], 0.0]), np.array([ax[1], 0.0]), a),
        MotionRotor(np.array([0.0, by[0]]), np.array([0.0, by[1]]), b),
    ])


def trefoil(scale=1.0, frequency=1.0):
    """三叶结的三角参数化：**三个原子**（对比 torus_knot(R,r,p=2,q=3) 的四个）。

        (sin t + 2 sin 2t, cos t − 2 cos 2t, −sin 3t)
    """
    s = scale
    return MotionComposition([
        MotionRotor(np.array([0.0, s, 0.0]), np.array([s, 0.0, 0.0]), frequency),
        MotionRotor(np.array([0.0, -2 * s, 0.0]), np.array([2 * s, 0.0, 0.0]), 2 * frequency),
        MotionRotor(np.zeros(3), np.array([0.0, 0.0, -s]), 3 * frequency),
    ])


def gallery():
    """经典"两三个圆"曲线一览：{名字: MotionComposition}。

    整张表的共同结论：**看起来复杂的花，原子数都是个位数** ——
    花瓣的"复杂"来自两个圆频率的接近（拍频），不来自原子数量。
    """
    return {
        "rose3": rose(3),
        "rose4": rose(4),
        "rose5": rose(5),
        "limacon": lima_con(1.0, 0.6),
        "cardioid": lima_con(1.0, 1.0),
        "epitrochoid": epitrochoid(3.0, 1.0, 0.9),
        "lissajous": lissajous(1.0, 1.0, 3, 2),
        "trefoil": trefoil(1.0),
    }
