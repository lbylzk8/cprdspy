"""curve.py —— Curve / Arc（V0.2 类型系统的最小落地）。

Curve = 参数化映射 γ : [t0, t1] → R^n，带参数域、方向、可选解析导数。
Arc   = Curve 在参数子域上的限制，用归一化参数 s ∈ [0, 1] 求值。

这两个类型一旦存在，`DISCONTINUOUS_GUIDE` 里"分段画花瓣"就不再是绘图技巧，
而是 `trim` 一个区间。
"""

from __future__ import annotations

import numpy as np


__all__ = ["Curve", "Arc"]


class Curve:
    """参数曲线。"""

    __slots__ = ("fn", "t0", "t1", "dim", "_velocity", "_curvature")

    def __init__(self, fn, t0, t1, dim, velocity_fn=None, curvature_fn=None):
        self.fn = fn
        self.t0 = float(t0)
        self.t1 = float(t1)
        self.dim = int(dim)
        self._velocity = velocity_fn
        self._curvature = curvature_fn

    # ------------------------------------------------------------------
    def evaluate(self, t):
        return self.fn(np.asarray(t, dtype=float))

    __call__ = evaluate

    # ------------------------------------------------------------------
    def sample(self, n=1024, t0=None, t1=None):
        """均匀采样：返回 (t, pos)，pos 形状 (n, dim)。"""
        t0 = self.t0 if t0 is None else float(t0)
        t1 = self.t1 if t1 is None else float(t1)
        t = np.linspace(t0, t1, int(n))
        pos = self.evaluate(t)
        return t, np.asarray(pos).reshape(len(t), self.dim)

    # ------------------------------------------------------------------
    def velocity(self, t):
        """切向量：有解析式就用，否则中心差分。"""
        if self._velocity is not None:
            return self._velocity(np.asarray(t, dtype=float))
        t = np.asarray(t, dtype=float)
        h = 1e-6
        return (self.evaluate(t + h) - self.evaluate(t - h)) / (2 * h)

    def tangent(self, t):
        v = self.velocity(t)
        n = np.linalg.norm(v, axis=-1, keepdims=True)
        return v / np.maximum(n, 1e-300)

    def curvature(self, t):
        """曲率：有解析式就用，否则从速度和加速度的差分算。"""
        if self._curvature is not None:
            return self._curvature(np.asarray(t, dtype=float))
        t = np.asarray(t, dtype=float)
        h = 1e-4
        v = (self.evaluate(t + h) - self.evaluate(t - h)) / (2 * h)
        a = (self.evaluate(t + h) - 2 * self.evaluate(t) + self.evaluate(t - h)) / (h * h)
        s2 = np.sum(v * v, axis=-1)
        a2 = np.sum(a * a, axis=-1)
        va = np.sum(v * a, axis=-1)
        wedge2 = np.maximum(s2 * a2 - va * va, 0.0)
        return np.sqrt(wedge2) / np.maximum(np.sqrt(s2), 1e-300) ** 3

    def arc_length(self, t0=None, t1=None, n=2048):
        """∫|γ'| dt（梯形积分）。"""
        t0 = self.t0 if t0 is None else float(t0)
        t1 = self.t1 if t1 is None else float(t1)
        t = np.linspace(t0, t1, int(n))
        speed = np.linalg.norm(self.velocity(t), axis=-1)
        dt = np.diff(t)
        return float(np.sum(0.5 * (speed[1:] + speed[:-1]) * dt))

    def bounding_box(self, n=512):
        _, pos = self.sample(n)
        return pos.min(axis=0), pos.max(axis=0)

    # ------------------------------------------------------------------
    def trim(self, a, b):
        """限制到参数子域 [a, b]，返回 Arc。"""
        if not (self.t0 <= a <= b <= self.t1):
            raise ValueError(f"[{a}, {b}] 必须落在曲线参数域 [{self.t0}, {self.t1}] 内")
        return Arc(self, float(a), float(b))

    def __repr__(self):
        return f"Curve(dim={self.dim}, domain=[{self.t0:.4g}, {self.t1:.4g}])"


class Arc:
    """Curve 的参数域限制：Arc = Curve + 参数子域。

    求值用归一化参数 s ∈ [0, 1]：α(s) = γ(a + s(b - a))。
    """

    __slots__ = ("support", "a", "b")

    def __init__(self, support, a, b):
        self.support = support
        self.a = float(a)
        self.b = float(b)

    @property
    def dim(self):
        return self.support.dim

    @property
    def start(self):
        return self.support.evaluate(self.a)

    @property
    def end(self):
        return self.support.evaluate(self.b)

    def evaluate(self, s):
        s = np.asarray(s, dtype=float)
        return self.support.evaluate(self.a + s * (self.b - self.a))

    __call__ = evaluate

    def length(self, n=2048):
        return self.support.arc_length(self.a, self.b, n=n)

    def trim(self, s0, s1):
        """按归一化参数再切一段。"""
        if not (0.0 <= s0 <= s1 <= 1.0):
            raise ValueError(f"[{s0}, {s1}] 必须落在 [0, 1] 内")
        a = self.a + s0 * (self.b - self.a)
        b = self.a + s1 * (self.b - self.a)
        return Arc(self.support, a, b)

    def __repr__(self):
        return f"Arc(domain=[{self.a:.4g}, {self.b:.4g}])"
