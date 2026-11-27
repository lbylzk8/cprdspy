"""MotionRotor —— CPR 的运动原子（V0.3 内核，从 0 重建）。

数学基础
--------
原子不是"圆"，而是**常系数线性 ODE 的解**：

    R''(t) = -ω² R(t)   ⟹   R(t) = u cos(ωt) + v sin(ωt)

    u = R(0)             初始位置
    v = Ṙ(0) / ω         初始速度 / 角频率

于是：
    圆      ⟺ |u| = |v| 且 u ⟂ v      （退化特例）
    椭圆    ⟺ u, v 任意线性无关        （一般情形）
    线段    ⟺ u ∥ v                    （一维振动，退化特例）

相位不进入原子：(u, v) 已经包含全部自由度，t = 0 的构型就是 (u, 0)。

频率是向量：ω ∈ R^d，θ = ω·t
    d = 1 → 曲线；d = 2 → 参数曲面（环面就是 4 个多频原子）；d = 3 → 体映射

几何量全部闭式：
    半轴     a, b = √λ±(MᵀM)
    面积     π|u∧v|
    速度     ω(-u sin θ + v cos θ)
    加速度   -ω²(u cos θ + v sin θ)
    曲率     |u∧v| / |u cos θ - v sin θ|³   （ω 抵消）
"""

from __future__ import annotations

import numpy as np


__all__ = ["MotionRotor"]


class MotionRotor:
    """R^n 中的一个椭圆转子（常系数线性 ODE 的一个分量）。

    参数
    ----
    u, v : array_like, shape (n,)
        初始位置与初始速度/ω。二者不能同时为零；可以平行（退化为一维振动）。
    frequency : float | array_like, shape (d,)
        角频率。标量即 d = 1；向量即多频原子（参数空间为 R^d）。
    center : array_like, shape (n,), optional
        中心偏移。
    """

    __slots__ = ("u", "v", "w", "center")

    def __init__(self, u, v, frequency=1.0, center=None):
        u = np.asarray(u, dtype=float)
        v = np.asarray(v, dtype=float)
        if u.ndim != 1 or v.ndim != 1:
            raise ValueError("u, v 必须是 1 维向量")
        if u.shape != v.shape:
            raise ValueError(f"u, v 维数不一致：{u.shape} vs {v.shape}")
        if not np.all(np.isfinite(u)) or not np.all(np.isfinite(v)):
            raise ValueError("u, v 必须是有限实数")
        if np.allclose(u, 0.0) and np.allclose(v, 0.0):
            raise ValueError("u, v 不能同时为零：零运动不是原子")

        w = np.atleast_1d(np.asarray(frequency, dtype=float))
        if w.ndim != 1:
            raise ValueError("frequency 必须是标量或 1 维向量（ω 的维数即参数维数）")
        if not np.all(np.isfinite(w)):
            raise ValueError("frequency 必须是有限实数")
        if np.allclose(w, 0.0):
            raise ValueError("frequency 不能全为零：静止不是原子")

        self.u = u
        self.v = v
        self.w = w

        if center is None:
            self.center = np.zeros(u.size)
        else:
            center = np.asarray(center, dtype=float)
            if center.shape != u.shape:
                raise ValueError(f"center 的形状必须是 {u.shape}，收到 {center.shape}")
            self.center = center

    # ------------------------------------------------------------------
    # 基本属性
    # ------------------------------------------------------------------
    @property
    def dim(self) -> int:
        """环境维数 n（曲线的取值空间维数）。"""
        return self.u.size

    @property
    def param_dim(self) -> int:
        """参数维数 d（ω 的维数）。d = 1 是曲线，d = 2 是曲面。"""
        return self.w.size

    @property
    def frequency(self) -> float:
        """标量频率（仅 d = 1 时有意义）。"""
        if self.w.size != 1:
            raise ValueError("多频原子没有单一频率，请用 .w")
        return float(self.w[0])

    # ------------------------------------------------------------------
    # 求值
    # ------------------------------------------------------------------
    def _angles(self, t):
        """θ = ω·t。t 为标量（d=1）或最后一维为 d 的数组。"""
        t = np.asarray(t, dtype=float)
        if self.w.size == 1:
            return t * self.w[0]
        if t.shape[-1:] != (self.w.size,):
            raise ValueError(
                f"参数 t 的最后一维必须等于 ω 的维数 {self.w.size}，收到 {t.shape}"
            )
        return t @ self.w

    def evaluate(self, t):
        """R(t) = center + u cos θ + v sin θ。

        t 为标量 / (B,) → 返回 (n,) 或 (B, n)；
        t 为 (B, d) → 返回 (B, n)（多参数，即曲面）。
        """
        theta = np.asarray(self._angles(t), dtype=float)
        pos = (
            np.expand_dims(np.cos(theta), -1) * self.u
            + np.expand_dims(np.sin(theta), -1) * self.v
        )
        return pos + self.center

    __call__ = evaluate

    def _require_single(self, name):
        if self.w.size != 1:
            raise ValueError(
                f"{name} 只对 d = 1 的曲线有意义；多频原子请用 partial(t, axis)"
            )

    def velocity(self, t):
        """Ṙ(t) = ω(-u sin θ + v cos θ)。"""
        self._require_single("velocity")
        w = self.w[0]
        theta = np.asarray(t, dtype=float) * w
        return w * (
            np.expand_dims(np.cos(theta), -1) * self.v
            - np.expand_dims(np.sin(theta), -1) * self.u
        )

    def acceleration(self, t):
        """R̈(t) = -ω²(u cos θ + v sin θ)。"""
        self._require_single("acceleration")
        w = self.w[0]
        theta = np.asarray(t, dtype=float) * w
        return -(w * w) * (
            np.expand_dims(np.cos(theta), -1) * self.u
            + np.expand_dims(np.sin(theta), -1) * self.v
        )

    def partial(self, t, axis):
        """∂R/∂t_axis = ω_axis(-u sin θ + v cos θ)。"""
        if axis >= self.param_dim:
            raise ValueError(f"axis 超出参数维数 {self.param_dim}")
        wa = self.w[axis]
        theta = np.asarray(self._angles(t), dtype=float)
        return wa * (
            np.expand_dims(np.cos(theta), -1) * self.v
            - np.expand_dims(np.sin(theta), -1) * self.u
        )

    def speed(self, t):
        """|Ṙ(t)|（d = 1）。"""
        self._require_single("speed")
        w = abs(float(self.w[0]))
        theta = np.asarray(t, dtype=float) * w
        tangent = (
            np.expand_dims(np.cos(theta), -1) * self.v
            - np.expand_dims(np.sin(theta), -1) * self.u
        )
        return w * np.linalg.norm(tangent, axis=-1)

    def curvature(self, t):
        """κ(t) = |u∧v| / |u cos θ - v sin θ|³（ω 在公式中抵消）。"""
        self._require_single("curvature")
        theta = np.asarray(t, dtype=float) * self.w[0]
        # 注意符号：|Ṙ|³ 中的切向是 (-u sin θ + v cos θ)，其模长与 (u cos θ - v sin θ) 同
        tangent = (
            np.expand_dims(np.cos(theta), -1) * self.v
            - np.expand_dims(np.sin(theta), -1) * self.u
        )
        norm = np.linalg.norm(tangent, axis=-1)
        norm = np.maximum(norm, 1e-300)
        return self.wedge_norm() / norm ** 3

    # ------------------------------------------------------------------
    # 闭式几何量
    # ------------------------------------------------------------------
    def gram(self):
        """MᵀM，M = [u v]。"""
        return np.array(
            [[self.u @ self.u, self.u @ self.v], [self.u @ self.v, self.v @ self.v]]
        )

    def wedge_norm(self) -> float:
        """|u∧v| = √(|u|²|v|² - (u·v)²)。"""
        return float(np.sqrt(max(np.linalg.det(self.gram()), 0.0)))

    def semi_axes(self):
        """椭圆的两条半轴 (a ≥ b)。叶片是退化情形 b = 0。"""
        p = float(self.u @ self.u)
        q = float(self.u @ self.v)
        r = float(self.v @ self.v)
        disc = np.sqrt(max((p - r) ** 2 + 4.0 * q * q, 0.0))
        a2 = 0.5 * (p + r + disc)
        b2 = max(0.5 * (p + r - disc), 0.0)
        return float(np.sqrt(max(a2, 0.0))), float(np.sqrt(b2))

    def amplitude(self) -> float:
        """几何振幅 = 半长轴 σ₁（decompose 的排序键）。"""
        return self.semi_axes()[0]

    def area(self) -> float:
        """椭圆面积 π|u∧v| = πab。"""
        return float(np.pi * self.wedge_norm())

    def is_circular(self, rtol=1e-9) -> bool:
        """圆 ⟺ |u| = |v| 且 u ⟂ v。"""
        p = float(self.u @ self.u)
        q = float(self.u @ self.v)
        r = float(self.v @ self.v)
        scale = max(p, r, 1e-300)
        return abs(p - r) <= rtol * scale and abs(q) <= rtol * scale

    def is_segment(self, rtol=1e-9) -> bool:
        """线段 ⟺ u ∥ v（一维振动）。"""
        scale = max(np.linalg.norm(self.u) * np.linalg.norm(self.v), 1e-300)
        return self.wedge_norm() <= rtol * scale

    def plane_basis(self):
        """返回 (e1, e2)：运动所在平面的正交单位基。

        线段情形第二位为 None（运动只占一条线）。
        """
        e1 = self.u / np.linalg.norm(self.u) if np.linalg.norm(self.u) > 0 else None
        if e1 is None:
            # u 为零：运动完全由 v 张成（退化为线段）
            e2 = self.v / np.linalg.norm(self.v)
            return e2, None
        w = self.v - (self.v @ e1) * e1
        nw = np.linalg.norm(w)
        if nw <= 1e-12 * max(np.linalg.norm(self.v), 1.0):
            return e1, None
        return e1, w / nw

    # ------------------------------------------------------------------
    # 代数
    # ------------------------------------------------------------------
    def __add__(self, other):
        from .composition import MotionComposition

        if isinstance(other, MotionRotor):
            return MotionComposition([self, other])
        if isinstance(other, MotionComposition):
            return MotionComposition([self] + other.rotors, other.offset)
        return NotImplemented

    def __radd__(self, other):
        if other == 0:
            return self
        return self.__add__(other)

    def __mul__(self, scalar):
        s = float(scalar)
        return MotionRotor(self.u * s, self.v * s, self.w.copy(), self.center * s)

    __rmul__ = __mul__

    def __neg__(self):
        return MotionRotor(-self.u, -self.v, self.w.copy(), -self.center)

    def __sub__(self, other):
        return self + (-other)

    def __eq__(self, other):
        if not isinstance(other, MotionRotor):
            return NotImplemented
        return (
            np.array_equal(self.u, other.u)
            and np.array_equal(self.v, other.v)
            and np.array_equal(self.w, other.w)
            and np.array_equal(self.center, other.center)
        )

    # 有意不提供 __hash__：浮点相等与哈希无法自洽（旧 Rotor2D 的 hash 就踩过这个坑）

    # ------------------------------------------------------------------
    # 单个原子也是一条曲线
    # ------------------------------------------------------------------
    def curve(self, t0=0.0, t1=None):
        """把单个原子当作整条曲线（默认取一个周期）。"""
        from .composition import MotionComposition

        return MotionComposition([self]).curve(t0, t1)

    def trim(self, t0, t1):
        """单个原子切一段，返回 Arc。"""
        return self.curve().trim(t0, t1)

    # ------------------------------------------------------------------
    # 表示
    # ------------------------------------------------------------------
    def __repr__(self):
        head = f"MotionRotor(u={self.u.tolist()}, v={self.v.tolist()}"
        tail = f"ω={self.w.tolist()}"
        if np.any(self.center):
            tail += f", center={self.center.tolist()}"
        return head + ", " + tail + ")"

    def __str__(self):
        kind = "circle" if self.is_circular() else ("segment" if self.is_segment() else "ellipse")
        return f"<{kind} rotor |u|={np.linalg.norm(self.u):.4g} |v|={np.linalg.norm(self.v):.4g} ω={self.w.tolist()}>"
