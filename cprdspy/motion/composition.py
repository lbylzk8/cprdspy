"""MotionComposition —— 运动组合：γ(t) = offset + Σ R_k(t)。

组合仍然是**加法**（Fourier 的线性叠加），不是变换复合。
- 求值、速度、加速度、曲率全部闭式，没有任何数值微分。
- 频率结构（闭合、周期格、Q-rank）由 analysis 层给出。
- `trim` 把组合切成一段 Arc —— 这是 V0.2 类型系统的第一块。
"""

from __future__ import annotations

import numpy as np

from .analysis import closure_period, period_lattice, rational_rank
from .rotor import MotionRotor


__all__ = ["MotionComposition"]


class MotionComposition:
    """若干 MotionRotor 的叠加。"""

    __slots__ = ("rotors", "offset")

    def __init__(self, rotors=None, offset=None):
        rotors = list(rotors) if rotors is not None else []
        if not rotors:
            raise ValueError("MotionComposition 至少需要一个转子")
        for r in rotors:
            if not isinstance(r, MotionRotor):
                raise TypeError(f"组合里只能放 MotionRotor，收到 {type(r).__name__}")

        dim = rotors[0].dim
        d = rotors[0].param_dim
        for r in rotors:
            if r.dim != dim:
                raise ValueError(f"维数不一致：{r.dim} vs {dim}")
            if r.param_dim != d:
                raise ValueError(f"参数维数不一致：{r.param_dim} vs {d}")

        self.rotors = rotors
        self.offset = np.zeros(dim) if offset is None else np.asarray(offset, dtype=float)
        if self.offset.shape != (dim,):
            raise ValueError(f"offset 的形状必须是 ({dim},)")

    # ------------------------------------------------------------------
    @property
    def dim(self) -> int:
        return self.rotors[0].dim

    @property
    def param_dim(self) -> int:
        return self.rotors[0].param_dim

    def __len__(self):
        return len(self.rotors)

    def __iter__(self):
        return iter(self.rotors)

    def __getitem__(self, idx):
        return self.rotors[idx]

    # ------------------------------------------------------------------
    # 求值
    # ------------------------------------------------------------------
    def evaluate(self, t):
        pos = self.rotors[0].evaluate(t)
        for r in self.rotors[1:]:
            pos = pos + r.evaluate(t)
        return pos + self.offset

    __call__ = evaluate

    def _require_single(self, name):
        if self.param_dim != 1:
            raise ValueError(f"{name} 只对 d = 1 的曲线有意义；多参数请用 partial")

    def velocity(self, t):
        self._require_single("velocity")
        v = self.rotors[0].velocity(t)
        for r in self.rotors[1:]:
            v = v + r.velocity(t)
        return v

    def acceleration(self, t):
        self._require_single("acceleration")
        a = self.rotors[0].acceleration(t)
        for r in self.rotors[1:]:
            a = a + r.acceleration(t)
        return a

    def partial(self, t, axis):
        p = self.rotors[0].partial(t, axis)
        for r in self.rotors[1:]:
            p = p + r.partial(t, axis)
        return p

    def curvature(self, t):
        """κ = √(|v|²|a|² - (v·a)²) / |v|³，闭式。"""
        self._require_single("curvature")
        v = self.velocity(t)
        a = self.acceleration(t)
        speed2 = np.sum(v * v, axis=-1)
        acc2 = np.sum(a * a, axis=-1)
        va = np.sum(v * a, axis=-1)
        wedge2 = np.maximum(speed2 * acc2 - va * va, 0.0)
        speed = np.maximum(np.sqrt(speed2), 1e-300)
        return np.sqrt(wedge2) / speed ** 3

    def speed(self, t):
        self._require_single("speed")
        return np.linalg.norm(self.velocity(t), axis=-1)

    # ------------------------------------------------------------------
    # 频率结构与代数
    # ------------------------------------------------------------------
    def omega_matrix(self):
        """(N, d) 的频率矩阵。"""
        return np.vstack([r.w for r in self.rotors])

    def frequencies(self):
        """去重的频率向量（按字典序），每项是 tuple。"""
        rows = sorted({tuple(np.round(r.w, 12)) for r in self.rotors})
        return rows

    def amplitudes(self):
        """每个转子的几何振幅 σ₁（半长轴）。"""
        return np.array([r.amplitude() for r in self.rotors])

    def spectrum(self):
        """[(ω tuple, σ₁, 是否圆), ...]，按振幅降序。"""
        rows = [(tuple(r.w), r.amplitude(), r.is_circular()) for r in self.rotors]
        return sorted(rows, key=lambda row: -row[1])

    def frequency_rank(self, rel_tol=1e-9, max_den=4096):
        """rank_Q(Ω)：闭合 ⟺ 1（d = 1）；非有理频率返回 None。"""
        return rational_rank(self.omega_matrix(), rel_tol, max_den)

    def is_closed(self, rel_tol=1e-9, max_den=4096) -> bool:
        if self.param_dim == 1:
            return self.period(rel_tol, max_den) is not None
        return self.period_lattice(rel_tol, max_den) is not None

    def period(self, rel_tol=1e-9, max_den=4096):
        """最小正周期（d = 1）；不闭合返回 None。"""
        if self.param_dim != 1:
            raise ValueError("多频组合请用 period_lattice()")
        return closure_period([float(r.w[0]) for r in self.rotors], rel_tol, max_den)

    def period_lattice(self, rel_tol=1e-9, max_den=4096):
        """周期格 T（d 元组）；不闭合返回 None。"""
        T = period_lattice(self.omega_matrix(), rel_tol, max_den)
        return T

    def simplify(self):
        """合并频率完全相同的转子（精确合并，不丢信息）。"""
        buckets = {}
        order = []
        for r in self.rotors:
            key = tuple(r.w.tolist())
            if key in buckets:
                u, v, c = buckets[key]
                buckets[key] = (u + r.u, v + r.v, c + r.center)
            else:
                buckets[key] = (r.u.copy(), r.v.copy(), r.center.copy())
                order.append(key)
        rotors = [MotionRotor(buckets[k][0], buckets[k][1], np.array(k), buckets[k][2]) for k in order]
        return MotionComposition(rotors, self.offset)

    def canonical(self, drop=None):
        """只保留正频率（d = 1）：把 ω < 0 的项改写成同一条曲线的正向参数化。

        (u, v, ω) 与 (u, -v, -ω) 是同一条曲线，因此负频率可以整体翻正。
        """
        self._require_single("canonical")
        rotors = []
        for r in self.rotors:
            if r.w[0] < 0:
                rotors.append(MotionRotor(r.u, -r.v, -r.w, r.center))
            else:
                rotors.append(r)
        comp = MotionComposition(rotors, self.offset)
        return comp.simplify()

    # ------------------------------------------------------------------
    # 切段 / 转 Curve
    # ------------------------------------------------------------------
    def trim(self, t0, t1):
        """切出参数区间 [t0, t1] 的一段，返回 Arc。"""
        from .curve import Curve

        curve = Curve(
            self.evaluate,
            t0,
            t1,
            self.dim,
            velocity_fn=self.velocity if self.param_dim == 1 else None,
            curvature_fn=self.curvature if self.param_dim == 1 else None,
        )
        return curve.trim(t0, t1)

    def curve(self, t0=0.0, t1=None):
        """整条曲线（默认取一个周期）。"""
        from .curve import Curve

        if t1 is None:
            T = self.period() if self.param_dim == 1 else None
            t1 = T if T is not None else 2 * np.pi
        return Curve(
            self.evaluate,
            float(t0),
            float(t1),
            self.dim,
            velocity_fn=self.velocity if self.param_dim == 1 else None,
            curvature_fn=self.curvature if self.param_dim == 1 else None,
        )

    # ------------------------------------------------------------------
    # 代数
    # ------------------------------------------------------------------
    def __add__(self, other):
        if isinstance(other, MotionRotor):
            return MotionComposition(self.rotors + [other], self.offset)
        if isinstance(other, MotionComposition):
            if other.dim != self.dim or other.param_dim != self.param_dim:
                raise ValueError("只能叠加同维数、同参数维数的组合")
            return MotionComposition(self.rotors + other.rotors, self.offset + other.offset)
        return NotImplemented

    def __radd__(self, other):
        if other == 0:
            return self
        return self.__add__(other)

    def __mul__(self, scalar):
        s = float(scalar)
        return MotionComposition([r * s for r in self.rotors], self.offset * s)

    __rmul__ = __mul__

    def __neg__(self):
        return self * (-1.0)

    def __sub__(self, other):
        return self + (-other)

    def __repr__(self):
        return f"MotionComposition({len(self.rotors)} rotors, dim={self.dim}, d={self.param_dim})"

    def __str__(self):
        lines = [f"MotionComposition  dim={self.dim}  d={self.param_dim}  n={len(self.rotors)}"]
        for w, amp, circ in self.spectrum():
            lines.append(f"  ω={w}  σ₁={amp:.6g}  {'circle' if circ else 'ellipse'}")
        return "\n".join(lines)
