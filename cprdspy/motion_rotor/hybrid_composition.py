"""
hybrid_composition.py —— HybridComposition：多原子叠加层

数学：γ(t) = offset + Σ HybridAtom_k(t)

叠加的性质：
    · 同频率原子可以合并（复数加法：C = C₁ + C₂）
    · σ 或 chirp 不同的原子**不能**合并（它们属于不同的 ODE 通解分支）
    · 叠加保持闭式：
          evaluate  → Σ γ_k(t)
          velocity  → Σ γ'_k(t)
          acceleration → Σ γ''_k(t)
          curvature → 组合层面用 |Σγ'_k ∧ Σγ''_k| / |Σγ'_k|³

闭合判据：Σ HybridAtom 闭合 ⟺ 所有频率 {ω_k} 在 Q 上秩 ≤ 参数维 d。
       概周期 = 秩 > d 且所有原子 ω 都是有理数的整数倍（但"全是有理数整数倍"
       对 Q-rank = 2 也满足，对应环面稠密流）。

周期格：Λ = {T ∈ R^d : ω_k·T ∈ 2πZ ∀k}。d=1 时就是一个 T=2π/gcd(ω)。

版本: V1（2026-11-27）
"""

from __future__ import annotations

import numpy as np
from fractions import Fraction
from typing import List, Optional, Union, Tuple, Iterable

from .hybrid_atom import HybridAtom, _TOL


class HybridComposition:
    """多 HybridAtom 的叠加（Fourier-Laplace 级数）。"""

    def __init__(
        self,
        atoms: Optional[Iterable[HybridAtom]] = None,
        offset: Optional[np.ndarray] = None,
    ):
        atoms = list(atoms) if atoms else []
        if atoms:
            dim = atoms[0].dim
            param_dim = atoms[0].param_dim
            for i, a in enumerate(atoms):
                if a.dim != dim:
                    raise ValueError(
                        f"第 {i} 个原子的维数 {a.dim} 与第一个原子的 {dim} 不一致"
                    )
                if a.param_dim != param_dim:
                    raise ValueError(
                        f"第 {i} 个原子的参数维 {a.param_dim} 与第一个原子的 {param_dim} 不一致"
                    )
            self.atoms: List[HybridAtom] = atoms
            self.dim = dim
            self.param_dim = param_dim
        else:
            self.atoms = []
            self.dim = 2
            self.param_dim = 1

        if offset is None:
            self.offset = np.zeros(self.dim)
        else:
            self.offset = np.asarray(offset, dtype=float).copy()

    # ---------- 基本求值（全部闭式）----------

    def evaluate(self, t):
        """γ(t) = offset + Σ atoms(t)。"""
        T = np.asarray(t, dtype=float)
        scalar_input = T.ndim == 0

        result = self.offset.copy()
        if scalar_input:
            for a in self.atoms:
                result = result + a.evaluate(T)
            return result
        # 数组 (B,) 或 (B, d)
        result = np.zeros((T.shape[0] if T.ndim == 1 else T.shape[0], self.dim))
        result += self.offset
        for a in self.atoms:
            result = result + a.evaluate(T)
        return result

    def velocity(self, t):
        """速度 = Σ atoms.velocity(t)。d>1 返回 Jacobian (B, n, d)。"""
        T = np.asarray(t, dtype=float)
        scalar_input = T.ndim == 0

        if scalar_input:
            result = np.zeros(self.dim)
            for a in self.atoms:
                v = a.velocity(T)
                if v.ndim >= 2:
                    v = v[0]
                if v.ndim == 2:
                    v = np.sum(v, axis=-1)  # d>1 逐列加
                result = result + v
            return result

        if self.param_dim == 1:
            result = np.zeros((T.shape[0], self.dim))
        else:
            result = np.zeros((T.shape[0], self.dim, self.param_dim))
        for a in self.atoms:
            v = a.velocity(T)
            result = result + v
        return result

    def acceleration(self, t):
        """加速度 = Σ atoms.acceleration(t)。"""
        T = np.asarray(t, dtype=float)
        scalar_input = T.ndim == 0

        if scalar_input:
            result = np.zeros(self.dim)
            for a in self.atoms:
                acc = a.acceleration(T)
                if acc.ndim >= 2:
                    acc = acc[0]
                if acc.ndim == 2:
                    acc = np.sum(acc, axis=-1)
                result = result + acc
            return result

        if self.param_dim == 1:
            result = np.zeros((T.shape[0], self.dim))
        else:
            result = np.zeros((T.shape[0], self.dim, self.param_dim))
        for a in self.atoms:
            result = result + a.acceleration(T)
        return result

    def curvature(self, t):
        """曲率 κ = |v ∧ a| / |v|³，v = Σγ'_k, a = Σγ''_k。"""
        T = np.asarray(t, dtype=float)
        scalar_input = T.ndim == 0

        if self.param_dim > 1:
            if scalar_input:
                return float("nan")
            return np.full(T.shape[0], np.nan)

        vel = self.velocity(T)
        acc = self.acceleration(T)
        if vel.ndim == 1:
            vel = vel[None, :]
            acc = acc[None, :]

        speed_sq = np.sum(vel ** 2, axis=-1)
        acc_sq = np.sum(acc ** 2, axis=-1)
        dot_va = np.sum(vel * acc, axis=-1)
        wedge_sq = np.maximum(speed_sq * acc_sq - dot_va ** 2, 0.0)
        wedge_norm = np.sqrt(wedge_sq)
        speed = np.maximum(np.sqrt(speed_sq), 1e-300)
        kappa = wedge_norm / (speed ** 3)

        if scalar_input:
            return float(kappa[0])
        return kappa

    def partial(self, t, k):
        """∂γ/∂t_k = Σ atoms.partial(t, k)。"""
        T = np.asarray(t, dtype=float)
        scalar_input = T.ndim == 0
        result = np.zeros(self.dim if scalar_input else (T.shape[0], self.dim))
        for a in self.atoms:
            result = result + a.partial(T, k)
        return result

    # ---------- 形状 ----------

    def total_period(self):
        """最小正周期（仅当闭合时返回值）。委托 analysis 模块。"""
        from .analysis import closure_period
        if not self.atoms:
            return float(2 * np.pi)
        # 取所有原子的频率并集（canonical 后）
        canon = self.canonical()
        all_w = []
        for a in canon.atoms:
            all_w.extend(float(x) for x in a.w)
        return closure_period(all_w)

    def is_closed(self, rel_tol: float = 1e-9) -> bool:
        """委托 analysis.closure_period。"""
        from .analysis import closure_period
        all_w = []
        for a in self.atoms:
            all_w.extend(float(x) for x in a.w)
        return closure_period(all_w, rel_tol=rel_tol) is not None

    def period_lattice(self):
        """周期格 Λ = {T ∈ R^d : ω_k·T ∈ 2πZ}。"""
        from .analysis import period_lattice
        if not self.atoms:
            return None
        all_w = np.array([a.w for a in self.atoms])  # (N, d)
        return period_lattice(all_w)

    # ---------- 化简与规范 ----------

    def canonical(self) -> "HybridComposition":
        """所有原子翻正：w_k ≥ 0 规范。"""
        new_atoms = [a.canonical() for a in self.atoms]
        return HybridComposition(new_atoms, self.offset)

    def simplify(self, tol: float = 1e-10) -> "HybridComposition":
        """合并完全同频（w, sigma, chirp 全相同）的原子。复数加法合并。

        数学依据：
            a₁ cosθ + b₁ sinθ + a₂ cosθ + b₂ sinθ = (a₁+a₂) cosθ + (b₁+b₂) sinθ

        对 σ≠0 或 chirp≠0 的情形同样成立——只要 ω、σ、α 全相同，包络/相位
        结构完全一样，可以线性合并。
        """
        if not self.atoms:
            return HybridComposition([], self.offset)

        # 规范翻正，再按 (w, sigma, chirp) 分组
        canon = self.canonical()

        def key(a):
            return (
                tuple(np.round(a.w, 8)),
                tuple(np.round(a.sigma, 8)),
                tuple(np.round(a.chirp, 8)),
            )

        groups: dict = {}
        for a in canon.atoms:
            k = key(a)
            if k in groups:
                groups[k].append(a)
            else:
                groups[k] = [a]

        new_atoms = []
        for k, group in groups.items():
            u_sum = np.zeros_like(group[0].u)
            v_sum = np.zeros_like(group[0].v)
            c_sum = np.zeros_like(group[0].center)
            for a in group:
                u_sum = u_sum + a.u
                v_sum = v_sum + a.v
                c_sum = c_sum + a.center
            nu = np.linalg.norm(u_sum)
            nv = np.linalg.norm(v_sum)
            if nu + nv > tol:
                new_atoms.append(
                    HybridAtom(
                        u_sum, v_sum, group[0].w, c_sum,
                        group[0].sigma, group[0].chirp,
                    )
                )

        # 空原子 → offset 合并
        const_offset = self.offset.copy()
        new_atoms_filtered = []
        for a in new_atoms:
            # 也把近零原子丢进 offset
            if np.linalg.norm(a.u) + np.linalg.norm(a.v) < tol:
                const_offset = const_offset + a.center
            else:
                new_atoms_filtered.append(a)

        return HybridComposition(new_atoms_filtered, const_offset)

    # ---------- 代数运算 ----------

    def __add__(self, other):
        if isinstance(other, HybridAtom):
            return HybridComposition(self.atoms + [other], self.offset)
        if isinstance(other, HybridComposition):
            return HybridComposition(
                self.atoms + other.atoms,
                self.offset + other.offset,
            )
        return NotImplemented

    def __radd__(self, other):
        if other == 0:
            return self
        return self.__add__(other)

    def __mul__(self, scalar):
        s = float(scalar)
        return HybridComposition(
            [a * s for a in self.atoms],
            self.offset * s,
        )

    def __rmul__(self, scalar):
        return self.__mul__(scalar)

    def __neg__(self):
        return self * (-1.0)

    def __sub__(self, other):
        return self + (-other)

    def __call__(self, t):
        return self.evaluate(t)

    def __len__(self):
        return len(self.atoms)

    def __iter__(self):
        return iter(self.atoms)

    def __getitem__(self, idx):
        return self.atoms[idx]

    # ---------- 表示 ----------

    def __repr__(self):
        atoms_str = ", ".join(repr(a) for a in self.atoms[:4])
        if len(self.atoms) > 4:
            atoms_str += f", ... ({len(self.atoms)} total)"
        return f"HybridComposition([{atoms_str}])"

    def shape_summary(self) -> str:
        shapes = [a.shape_summary() for a in self.atoms]
        return f"HybridComposition(dim={self.dim}, d={self.param_dim}, atoms={len(self.atoms)})"
