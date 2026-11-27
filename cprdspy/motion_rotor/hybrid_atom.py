"""
hybrid_atom.py —— HybridAtom 原语：二阶线性 ODE 解 + SO(n) 群轨道的统一表示

数学定义（完整版）：

    γ(t) = center + exp(σ·t) · [ u cos θ(t) + v sin θ(t) ]

    其中
        θ(t) = ω·t + ½α·t²       chirp 相位（默认 α=0 即匀速）
        σ ∈ R^d                  复频率实部（包络率，默认 0 即无阻尼）
        ω ∈ R^d                  频率向量（d=1 曲线 / d=2 曲面 / d=3 体）
        u, v ∈ R^n               椭圆的两个半轴向量

当 σ=0, α=0 时，γ 就是二阶 ODE γ'' + ω²γ = 0 的解，也就是旧 MotionRotor。
当 |u|=|v| 且 u⟂v 时，γ 就是匀速圆运动，也就是旧 Rotor2D/Rotor3D。
任意情形（σ≠0 或 α≠0）覆盖螺线、扫频、阻尼振荡——全部闭式可微。

桥接旧模块的恒等式：

    Rotor2D(r, ω, φ)  = HybridAtom(u, v, ω),  u = r(cosφ, sinφ),  v = r(-sinφ, cosφ)
    Rotor3D(r, ω, φ, e1, e2) = HybridAtom(u, v, ω),  u = r(cosφ e1 + sinφ e2),  v = r(-sinφ e1 + cosφ e2)
    MotionRotor(u, v, ω)  = HybridAtom(u, v, ω)   （完全同一个对象）
    RotorClifford(r, ω, φ, e1, e2) = 同上，三明治积等价于平面匀速旋转

导数的闭式（全部对 σ 和 α 都成立）：

    envelope = e^{σ·t}
    θ = ω·t + ½α·t²,  θ' = ω + α·t,  θ'' = α

    γ'  = env·[(σu − θ'v) cosθ + (σv + θ'u) sinθ]
    γ'' = env·[((σ²+θ'²)u − θ''v) cosθ + ((σ²+θ'²)v + θ''u) sinθ]

    σ=0, α=0 时退化到 γ'' = −ω²γ，与 ODE 一致。

形状分类：
    圆    ⟺  σ=0, α=0, |u|=|v|, u·v=0
    椭圆  ⟺  σ=0, α=0, 其余（含 |u|≠|v| 或 u·v≠0）
    线段  ⟺  v ∥ u （退化为一维振动）
    螺线  ⟺  σ≠0
    Chirp ⟺  α≠0

版本: V1（2026-11-27）
作者: cprdspy team
"""

from __future__ import annotations

import numpy as np
from typing import Optional


_TOL = 1e-12


class HybridAtom:
    """
    统一运动原子。一个原子 = 一个二阶线性 ODE 的解基。

    参数:
        u:   n 维向量，椭圆的第一个半轴（t=0 时的位置）
        v:   n 维向量，椭圆的第二个半轴（t=0 时的速度除以频率）
        w:   频率向量 ω ∈ R^d，d=1 曲线 / d=2 曲面 / d=3 体
        center: 该原子的平移中心（n 维）
        sigma: 包络率 σ ∈ R^d（复频率实部），0 = 无阻尼
        chirp: 啁啾率 α ∈ R^d（频率变化率），0 = 匀速
        label: 可选标识，调试用

    数学:
        γ(t) = exp(σ·t) · (u cos θ(t) + v sin θ(t)) + center
        θ(t) = ω·t + ½ chirp·t²
    """

    __slots__ = ("u", "v", "w", "center", "sigma", "chirp", "_label",
                 "dim", "param_dim")

    def __init__(
        self,
        u,
        v,
        w,
        center=None,
        sigma=None,
        chirp=None,
        label: Optional[str] = None,
    ):
        self.u = np.asarray(u, dtype=float)
        self.v = np.asarray(v, dtype=float)

        if self.u.shape != self.v.shape or self.u.ndim != 1:
            raise ValueError(
                f"u 和 v 必须是同长度的一维向量，收到 u.shape={self.u.shape}, v.shape={self.v.shape}"
            )
        self.dim = int(self.u.shape[0])

        w_arr = np.atleast_1d(np.asarray(w, dtype=float))
        self.w = w_arr
        self.param_dim = int(w_arr.shape[0])

        # center
        if center is None:
            self.center = np.zeros(self.dim)
        else:
            self.center = np.asarray(center, dtype=float)
            if self.center.shape[0] != self.dim:
                raise ValueError(
                    f"center 的维数 {self.center.shape[0]} 与 u/v 的维数 {self.dim} 不一致"
                )

        # sigma / chirp：标量自动广播到 param_dim
        if sigma is None:
            self.sigma = np.zeros(self.param_dim)
        else:
            s = np.atleast_1d(np.asarray(sigma, dtype=float))
            if s.shape[0] == 1 and self.param_dim > 1:
                self.sigma = np.full(self.param_dim, s[0])
            else:
                self.sigma = s

        if chirp is None:
            self.chirp = np.zeros(self.param_dim)
        else:
            c = np.atleast_1d(np.asarray(chirp, dtype=float))
            if c.shape[0] == 1 and self.param_dim > 1:
                self.chirp = np.full(self.param_dim, c[0])
            else:
                self.chirp = c

        self._label = label

    # ---------- 数学辅助 ----------

    def _angles(self, t):
        """θ(t) = ω·t + ½α·t²，支持 t ∈ R^d（B, d）输入。"""
        T = np.asarray(t, dtype=float)
        w = self.w
        a = self.chirp
        # 处理 param_dim=1 时 t 是 Python float（0-d 数组）的情形
        scalar_input = T.ndim == 0
        if scalar_input:
            return float(np.dot(w, T.ravel()) + 0.5 * np.dot(a, T.ravel() ** 2))
        if T.ndim == 1:
            T = T.reshape(1, -1)
        # T shape = (B, d)
        return (T @ w) + 0.5 * np.sum(a * T * T, axis=-1)

    def _envelope(self, t):
        """exp(σ·t)，标量或数组。"""
        T = np.asarray(t, dtype=float)
        s = self.sigma
        scalar_input = T.ndim == 0
        if scalar_input:
            return float(np.exp(np.dot(s, T.ravel())))
        if T.ndim == 1:
            T = T.reshape(1, -1)
        return np.exp(T @ s)

    def _theta_prime(self, t):
        """θ'(t) = ω + α·t，shape (B, d)。"""
        T = np.asarray(t, dtype=float)
        a = self.chirp
        w = self.w
        if T.ndim == 0:
            return w + a * T
        if T.ndim == 1:
            T = T.reshape(1, -1)
        return w + a * T  # 广播: (1, d) + (B, d)

    def _sigma_dot(self):
        """σ 的标量包络率：取 sigma 的 L² 范数（用于形状分类）。"""
        return float(np.linalg.norm(self.sigma))

    def _chirp_dot(self):
        return float(np.linalg.norm(self.chirp))

    # ---------- 求值（全部闭式）----------

    def _as_T(self, t):
        """统一把 t 变成 (B, d)。返回 (T_batch, was_scalar)。

        约定：
            scalar t (0-d) → (1, d)
            1-d t (B,) 且 param_dim=1 → (B, 1)  [最常见：批量标量参数]
            1-d t (d,) 且 B=1 → (1, d)          [单个 d 维参数]
            2-d t (B, d) → 直接用
        """
        T = np.asarray(t, dtype=float)
        scalar_out = T.ndim == 0
        if scalar_out:
            T2 = T.reshape(1, self.param_dim)
        elif T.ndim == 1:
            if self.param_dim == 1:
                # 默认用户传的是 B 个标量参数
                T2 = T.reshape(-1, 1)
            elif T.shape[0] == self.param_dim:
                T2 = T.reshape(1, -1)
            else:
                # (B,) 但 param_dim > 1，不合理 → 强制 reshape
                T2 = T.reshape(-1, self.param_dim)
        else:
            T2 = T
        return T2, scalar_out

    def evaluate(self, t):
        """γ(t) = exp(σ·t)·(u cosθ + v sinθ) + center。"""
        T, scalar_out = self._as_T(t)
        # T shape = (B, d)

        theta = self._angles(T)   # 标量或 (B,)
        env = self._envelope(T)   # 标量或 (B,)
        # 统一成 (B,)
        theta_arr = np.atleast_1d(theta)
        env_arr = np.atleast_1d(env)

        cos_t = np.cos(theta_arr)
        sin_t = np.sin(theta_arr)

        base = cos_t[:, None] * self.u + sin_t[:, None] * self.v
        pos = env_arr[:, None] * base + self.center

        if scalar_out:
            return pos[0]
        return pos

    def velocity(self, t):
        """γ'(t)，d=1 返回 (B, n) 标量速度，d>1 返回 (B, n, d) Jacobian。"""
        T, scalar_out = self._as_T(t)

        theta_arr = np.atleast_1d(self._angles(T))
        env_arr = np.atleast_1d(self._envelope(T))
        theta_p = self._theta_prime(T)   # (B, d)

        cos_t = np.cos(theta_arr)       # (B,)
        sin_t = np.sin(theta_arr)

        if self.param_dim == 1:
            wp = theta_p[:, 0]           # (B,)
            sigma_s = float(self.sigma[0])
            # σu 是 (n,)，需要 (1, n)；θ'v 是 (B, n)
            su = sigma_s * self.u[None, :]   # (1, n)
            wv = wp[:, None] * self.v[None, :]  # (B, n)
            sv = sigma_s * self.v[None, :]
            wu = wp[:, None] * self.u[None, :]
            base = (su - wv) * cos_t[:, None] + (sv + wu) * sin_t[:, None]
            vel = env_arr[:, None] * base
        else:
            cols = [self._partial_batch(T, k, theta_arr, env_arr, cos_t, sin_t)
                    for k in range(self.param_dim)]
            vel = np.stack(cols, axis=-1)  # (B, n, d)

        if scalar_out:
            return vel[0]
        return vel

    def _partial_batch(self, T, k, theta_arr, env_arr, cos_t, sin_t):
        """批量 ∂γ/∂t_k，供 d>1 的 velocity 内部使用。"""
        tk = T[:, k] if T.ndim == 2 else T[k]
        theta_p_k = self.w[k] + self.chirp[k] * tk  # (B,)
        sigma_k = float(self.sigma[k])
        su = sigma_k * self.u[None, :]
        wv = theta_p_k[:, None] * self.v[None, :]
        sv = sigma_k * self.v[None, :]
        wu = theta_p_k[:, None] * self.u[None, :]
        base = (su - wv) * cos_t[:, None] + (sv + wu) * sin_t[:, None]
        return env_arr[:, None] * base

    def partial(self, t, k):
        """∂γ/∂t_k（d>1 的显式 Jacobian 列）。"""
        T, scalar_out = self._as_T(t)

        theta_arr = np.atleast_1d(self._angles(T))
        env_arr = np.atleast_1d(self._envelope(T))
        cos_t = np.cos(theta_arr)
        sin_t = np.sin(theta_arr)

        result = self._partial_batch(T, k, theta_arr, env_arr, cos_t, sin_t)
        if scalar_out:
            return result[0]
        return result

    def acceleration(self, t):
        """γ''(t) 闭式。d=1 返回 (B, n)，d>1 返回 (B, n, d)。"""
        T, scalar_out = self._as_T(t)

        theta_arr = np.atleast_1d(self._angles(T))
        env_arr = np.atleast_1d(self._envelope(T))
        theta_p = self._theta_prime(T)   # (B, d)
        alpha = self.chirp               # (d,)

        cos_t = np.cos(theta_arr)
        sin_t = np.sin(theta_arr)

        if self.param_dim == 1:
            wp = theta_p[:, 0]                # (B,)
            sigma_s = float(self.sigma[0])
            ap = float(alpha[0])
            factor = sigma_s ** 2 + wp ** 2   # (B,)
            # ((σ²+θ'²)u − θ''v) cosθ + ((σ²+θ'²)v + θ''u) sinθ
            fu = factor[:, None] * self.u[None, :]  # (B, n)
            av = ap * self.v[None, :]                # (1, n)
            fv = factor[:, None] * self.v[None, :]
            au = ap * self.u[None, :]
            base = (fu - av) * cos_t[:, None] + (fv + au) * sin_t[:, None]
            acc = env_arr[:, None] * base
        else:
            cols = []
            for k in range(self.param_dim):
                tk = T[:, k] if T.ndim == 2 else T[k]
                wp = theta_p[:, k]
                sigma_k = float(self.sigma[k])
                ap = float(alpha[k])
                factor = sigma_k ** 2 + wp ** 2   # (B,)
                fu = factor[:, None] * self.u[None, :]
                av = ap * self.v[None, :]
                fv = factor[:, None] * self.v[None, :]
                au = ap * self.u[None, :]
                base = (fu - av) * cos_t[:, None] + (fv + au) * sin_t[:, None]
                cols.append(env_arr[:, None] * base)
            acc = np.stack(cols, axis=-1)

        if scalar_out:
            return acc[0]
        return acc

    # ---------- 几何不变量（全部闭式）----------

    def semi_axes(self):
        """椭圆半轴 a ≥ b ≥ 0（SVD 从 M=[u v] 直接得到）。"""
        M = np.column_stack([self.u, self.v])
        # σ≥0 保证半轴为非负
        _, s, _ = np.linalg.svd(M, full_matrices=False)
        return float(s[0]), float(s[1])

    def area(self):
        """椭圆面积 = π |u ∧ v| = π a b。"""
        a, b = self.semi_axes()
        return float(np.pi * a * b)

    def amplitude(self):
        """几何振幅 = 半长轴 σ₁（优先用 σ₁ 而不是 max|u| 或 max|v|）。"""
        a, _ = self.semi_axes()
        return float(a)

    def curvature(self, t):
        """曲率 κ = |γ' ∧ γ''| / |γ'|³，全部闭式。σ=0 时与 motion 完全一致。"""
        T = np.asarray(t, dtype=float)
        scalar_input = T.ndim == 0

        vel = self.velocity(T)
        acc = self.acceleration(T)

        if self.param_dim > 1:
            # d>1 时单原子没有标量曲率的意义（流形曲率另算），返回 NaN
            if scalar_input:
                return float("nan")
            return np.full(T.shape[0] if T.ndim > 0 else 1, np.nan)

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

    # ---------- 形状分类 ----------

    def is_circular(self, tol=_TOL):
        """圆：σ=0, α=0, |u|=|v|, u⟂v。"""
        if self._sigma_dot() > tol or self._chirp_dot() > tol:
            return False
        nu = np.linalg.norm(self.u)
        nv = np.linalg.norm(self.v)
        if abs(nu - nv) > tol * max(nu, nv, 1.0):
            return False
        if abs(np.dot(self.u, self.v)) > tol * max(nu, nv, 1.0):
            return False
        return nu > tol

    def is_segment(self, tol=_TOL):
        """线段：v ∥ u（退化为一维振动）。"""
        nu = np.linalg.norm(self.u)
        nv = np.linalg.norm(self.v)
        if nu <= tol and nv <= tol:
            return True
        denom = max(nu * nv, tol)
        return abs(abs(np.dot(self.u, self.v)) - nu * nv) / denom < tol

    def is_ellipse(self):
        """椭圆：不是圆也不是线段的一般情形。"""
        if self._sigma_dot() > _TOL or self._chirp_dot() > _TOL:
            return True  # 有包络/啁啾时所有形状都是"推广椭圆"
        return not self.is_circular() and not self.is_segment()

    def is_spiral(self):
        """螺线：σ ≠ 0（有包络）。"""
        return self._sigma_dot() > _TOL

    def is_chirp(self):
        """扫频：α ≠ 0。"""
        return self._chirp_dot() > _TOL

    def shape_summary(self):
        """人类可读的形状描述。"""
        kinds = []
        if self.is_spiral():
            kinds.append(f"螺线(σ={self.sigma})")
        if self.is_chirp():
            kinds.append(f"Chirp(α={self.chirp})")
        if not kinds:
            if self.is_circular():
                kinds.append("圆")
            elif self.is_segment():
                kinds.append("线段")
            else:
                kinds.append("椭圆")
        a, b = self.semi_axes()
        return f"[{', '.join(kinds)}] 半轴=({a:.4g}, {b:.4g}), ω={self.w}"

    # ---------- 规范操作 ----------

    def canonical(self):
        """把频率翻正到规范形式：所有 w_k ≥ 0，负频率 → 共轭原子。

        对 HybridAtom(u, v, -ω, σ, α)：
            γ(-ω, -α, t) = u cos(ωt + ½αt²) - v sin(ωt + ½αt²)
                         = u' cos θ + v' sin θ   其中 u'=u, v'=-v, ω→|ω|

        这使得同一频率的正负原子可以在 simplify 里配对合并。
        """
        w = self.w.copy()
        sigma = self.sigma.copy()
        chirp = self.chirp.copy()
        sign = np.ones(self.param_dim)
        for k in range(self.param_dim):
            if w[k] < -_TOL:
                sign[k] = -1
                w[k] = abs(w[k])
                chirp[k] = -chirp[k]  # 因为 θ = |ω|t + ½(-α)t² ≡ |ω|t + ½α' t²
        if np.any(sign < 0):
            # 频率翻正：θ = -ωt + ½αt² → cosθ = cos|θ|, sinθ = -sin|θ|
            # γ = u cosθ + v sinθ = u cos|θ| - v sin|θ|
            # → v' = -v
            return HybridAtom(self.u, -self.v, w, self.center, sigma * sign, chirp)
        return self

    def simplify_triplet(self):
        """基于 SVD 给出规范的 SVD 坐标：(半长轴, 椭圆率, 主轴U, 相位原点δ)。

        这就是 Qoder 评审里 §3.3 提到的：
            M = [u v] = U Σ Vᵀ
            R(t) = U Σ z(θ − δ),   z(θ) = (cosθ, sinθ)

        返回:
            {
                'major': σ₁ (半长轴),
                'minor': σ₂ (半短轴),
                'aspect': σ₂/σ₁ (椭圆率),
                'U': (n, 2) 主轴列,
                'V': (2, 2) 旋转矩阵 (相位信息),
                'delta': V[0,1] 或相关参数化原点的角度
            }
        """
        M = np.column_stack([self.u, self.v])
        U, s, Vh = np.linalg.svd(M, full_matrices=False)
        # Vh 的列是 V 的行（Vh = Vᵀ）
        V = Vh.T
        return {
            "major": float(s[0]),
            "minor": float(s[1]),
            "aspect": float(s[1] / max(s[0], 1e-300)),
            "U": U,
            "V": V,
            "delta": float(np.arctan2(V[1, 0], V[0, 0])),
        }

    # ---------- 与旧模块的桥接 ----------

    def to_Rotor2D(self):
        """(仅 2D) 拆成 Rotor2D 对（C/D 分解：γ = C e^{iθ} + D e^{-iθ}）。"""
        if self.dim != 2 or self.param_dim != 1:
            raise ValueError("to_Rotor2D 只适用于 2D、d=1 的原子")
        if self._sigma_dot() > _TOL or self._chirp_dot() > _TOL:
            raise ValueError("Rotor2D 只能表达无阻尼匀速原子，当前原子有 σ/α")

        from ..rotor.rotor2d import Rotor2D
        u_c = complex(self.u[0], self.u[1])
        v_c = complex(self.v[0], self.v[1])
        omega = float(self.w[0])
        C = (u_c - 1j * v_c) / 2.0
        D = (u_c + 1j * v_c) / 2.0
        center = tuple(float(x) for x in self.center)
        rotors = []
        if abs(C) > _TOL:
            rotors.append(Rotor2D(abs(C), omega, float(np.angle(C))))
        if abs(D) > _TOL:
            rotors.append(Rotor2D(abs(D), -omega, float(np.angle(D)), center))
        # center 合并进 D 原子，C 原子的 center 也加上（Rotor2D 有 per-rotor center）
        for r in rotors:
            r.center = center
        return rotors

    def to_Rotor3D(self):
        """(3D, d=1) 拆成 Rotor3D 对。e1 = Re(C), e2 = Im(C) 的平面基。"""
        if self.dim != 3 or self.param_dim != 1:
            raise ValueError("to_Rotor3D 只适用于 3D、d=1 的原子")
        if self._sigma_dot() > _TOL or self._chirp_dot() > _TOL:
            raise ValueError("Rotor3D 只能表达无阻尼匀速原子")

        from ..rotor.rotor3d import Rotor3D
        e1_c, e2_c = _plane_basis(self.u, self.v)
        if e1_c is None:
            return []
        e1, e2 = e1_c, e2_c
        # 复数系数（平面复坐标下）
        u_c = complex(np.dot(self.u, e1), np.dot(self.u, e2))
        v_c = complex(np.dot(self.v, e1), np.dot(self.v, e2))
        omega = float(self.w[0])
        C = (u_c - 1j * v_c) / 2.0
        D = (u_c + 1j * v_c) / 2.0
        center = self.center
        rotors = []
        for amp, w in ((C, omega), (D, -omega)):
            if abs(amp) > _TOL:
                r = Rotor3D(abs(amp), w, float(np.angle(amp)), e1, e2, center)
                rotors.append(r)
        return rotors

    def to_cd_coefficients(self):
        """Clifford/复数视角下的 C/D 系数（γ = C·e^{-iθ} + D·e^{iθ}）。

        在 Cl(n) 里，伪标量 i = e₁e₂...eₙ（奇数维）或它的任何 bivector 平方根（偶数维）。
        对 2D/3D 直接用标准复化即可。

        返回 C, D（复数或 nD Clifford multivector 表示，2D/3D 简化为复数）。
        """
        if self.dim == 2:
            u_c = complex(self.u[0], self.u[1])
            v_c = complex(self.v[0], self.v[1])
        else:
            # 3D 用平面复化
            basis = _plane_basis(self.u, self.v)
            if basis is None:
                return 0.0 + 0.0j, 0.0 + 0.0j
            e1, e2 = basis
            u_c = complex(np.dot(self.u, e1), np.dot(self.u, e2))
            v_c = complex(np.dot(self.v, e1), np.dot(self.v, e2))
        C = (u_c - 1j * v_c) / 2.0
        D = (u_c + 1j * v_c) / 2.0
        return C, D

    # ---------- 代数运算 ----------

    def __add__(self, other):
        from .hybrid_composition import HybridComposition
        if isinstance(other, HybridAtom):
            return HybridComposition([self, other])
        if isinstance(other, HybridComposition):
            return HybridComposition([self] + other.atoms, other.offset)
        return NotImplemented

    def __radd__(self, other):
        if other == 0:
            return self
        return self.__add__(other)

    def __mul__(self, scalar):
        s = float(scalar)
        return HybridAtom(self.u * s, self.v * s, self.w, self.center * s,
                          self.sigma, self.chirp, self._label)

    def __rmul__(self, scalar):
        return self.__mul__(scalar)

    def __neg__(self):
        return self * (-1.0)

    def __sub__(self, other):
        return self + (-other)

    def __call__(self, t):
        return self.evaluate(t)

    # ---------- 表示 ----------

    def __repr__(self):
        parts = [f"u={self.u.tolist()}", f"v={self.v.tolist()}", f"ω={self.w.tolist()}"]
        if np.any(np.abs(self.sigma) > _TOL):
            parts.append(f"σ={self.sigma.tolist()}")
        if np.any(np.abs(self.chirp) > _TOL):
            parts.append(f"α={self.chirp.tolist()}")
        if np.any(np.abs(self.center) > _TOL):
            parts.append(f"c={self.center.tolist()}")
        return f"HybridAtom({', '.join(parts)})"

    def to_math(self) -> str:
        """LaTeX 数学表达式。"""
        terms = [f"{self.u[i]:+.4f}cosθ + {self.v[i]:+.4f}sinθ" for i in range(self.dim)]
        vec = f"[{', '.join(terms)}]"
        theta = f"{self.w}·t"
        if np.any(np.abs(self.chirp) > _TOL):
            theta = theta + f" + ½{self.chirp}·t²"
        env = ""
        if np.any(np.abs(self.sigma) > _TOL):
            env = f"e^{{{self.sigma}·t}} · "
        return f"γ(t) = {env}({vec}), θ = {theta}"


# ---------- 别名 ----------
HarmonicAtom = HybridAtom  # 兼容"谐振原子"的直觉命名


# ---------- 工具 ----------

def _plane_basis(u, v):
    """HybridAtom 所在平面的正交基 (e1, e2)；u≈0 时改用 v 定 e1。"""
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
        # v ∥ u（退化线段）：随便取一个垂直方向
        axis = np.array([1.0, 0.0, 0.0]) if abs(e1[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        if len(e1) > 2:
            axis = np.zeros(len(e1))
            axis[0] = 1.0
        e2 = axis - np.dot(axis, e1) * e1
        e2 = e2 / np.linalg.norm(e2)
    return e1, e2
