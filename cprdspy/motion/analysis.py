"""analysis.py —— 频率结构：有理判定、闭合性、周期格、Q-rank。

这一层取代旧 rotor 模块里 `Fraction(ratio).limit_denominator(1000)` + `lcm < 10000`
的启发式，判据改成：
  1. 用**相对容差**把频率 snap 到有理数（分母有上限）；
  2. 一切后续计算都用精确 Fraction 做，不再有浮点阈值；
  3. d > 1 时周期从一个数推广成一个**格**。
"""

from __future__ import annotations

import math
from fractions import Fraction
from functools import reduce

import numpy as np


__all__ = [
    "snap",
    "fraction_gcd",
    "closure_period",
    "period_lattice",
    "rational_rank",
    "closure_dimension",
]


def snap(x: float, rel_tol: float = 1e-9, max_den: int = 4096):
    """把浮点数 snap 成有理数；超出容差返回 None。

    用相对容差而不是绝对容差：7000.0000001 → 7000 判为整数，
    而 √2 在分母 ≤ max_den 范围内不可能满足 rel_tol，判为无理。
    """
    x = float(x)
    if x == 0.0:
        return Fraction(0)
    frac = Fraction(x).limit_denominator(max_den)
    if abs(float(frac) - x) <= rel_tol * abs(x):
        return frac
    return None


def fraction_gcd(a: Fraction, b: Fraction) -> Fraction:
    """两个有理数的最大公约数：gcd(a,c) / lcm(b,d)。"""
    a = Fraction(a)
    b = Fraction(b)
    if a == 0:
        return abs(b)
    if b == 0:
        return abs(a)
    num = math.gcd(a.numerator, b.numerator)
    den = a.denominator * b.denominator // math.gcd(a.denominator, b.denominator)
    return Fraction(num, den)


def _ratios(freqs, rel_tol, max_den):
    """把频率化成相对最大频率的精确有理比；失败返回 None。

    两段式：先试 ratio 直接 snap（处理 π 与 2π 这类"单独无理但比例有理"）；
    失败再分别 snap 频率本身再相除（处理 ratio 分母超过 max_den 的整数频率）。
    """
    pos = [abs(float(f)) for f in freqs if abs(float(f)) > 0]
    if not pos:
        return None
    ref = max(pos)
    out = []
    for f in pos:
        ratio = f / ref
        q = snap(ratio, rel_tol, max_den)
        if q is None:
            qf = snap(f, rel_tol, max_den)
            rf = snap(ref, rel_tol, max_den)
            if qf is None or rf is None:
                return None
            q = qf / rf
        out.append(q)
    return out


def closure_period(freqs, rel_tol: float = 1e-9, max_den: int = 4096):
    """d = 1 的闭合判据与最小正周期。

    闭合 ⟺ 所有频率比互为有理数。返回 T = 2π / gcd(ω)（分数意义下的 gcd）。
    """
    nonzero = [abs(float(f)) for f in freqs if abs(float(f)) > 0]
    if not nonzero:
        return 2 * np.pi  # 全零：静止（不构成原子，这里只做兜底）
    ratios = _ratios(nonzero, rel_tol, max_den)
    if ratios is None:
        return None
    g = reduce(fraction_gcd, ratios)
    if g == 0:
        return None
    ref = max(nonzero)
    return float(2 * np.pi / (ref * float(g)))


def period_lattice(omega_matrix, rel_tol: float = 1e-9, max_den: int = 4096):
    """d > 1 的周期格（矩形格候选 + 后验验证）。

    Λ = {T ∈ R^d : ω_k·T ∈ 2πZ, ∀k}。这里构造一个可分离候选：
    每个参数方向取该列频率的公共周期，然后逐项验证。
    返回 T（d 元组），或 None（不闭合 / 该参数方向退化）。
    """
    W = np.atleast_2d(np.asarray(omega_matrix, dtype=float))
    if W.shape[1] == 1:
        T = closure_period(W[:, 0], rel_tol, max_den)
        return None if T is None else (T,)

    basis = []
    for j in range(W.shape[1]):
        col = W[:, j]
        pos = [abs(float(x)) for x in col if abs(float(x)) > 0]
        if not pos:
            return None  # 该参数方向完全不影响运动
        ratios = _ratios(pos, rel_tol, max_den)
        if ratios is None:
            return None
        g = reduce(fraction_gcd, ratios)
        if g == 0:
            return None
        basis.append(float(2 * np.pi / (max(pos) * float(g))))

    T = np.asarray(basis, dtype=float)
    residues = W @ T / (2 * np.pi)
    # 后验：每个残差都必须是整数（容差按数量级放宽）
    if not np.all(np.abs(residues - np.round(residues)) <= 1e-7 * (1.0 + np.abs(residues))):
        return None
    return tuple(basis)


def _int_rank(rows):
    """整数矩阵的秩（无除法 Bareiss 式消元，Python 大整数精确）。"""
    m = [list(row) for row in rows]
    n_rows = len(m)
    n_cols = len(m[0]) if n_rows else 0
    rank = 0
    for col in range(n_cols):
        pivot = None
        for r in range(rank, n_rows):
            if m[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        m[rank], m[pivot] = m[pivot], m[rank]
        for r in range(rank + 1, n_rows):
            a = m[r][col]
            b = m[rank][col]
            g = math.gcd(abs(a), abs(b)) or 1
            ar, br = a // g, b // g
            m[r] = [m[r][j] * br - m[rank][j] * ar for j in range(n_cols)]
        rank += 1
    return rank


def _as_omega_matrix(omega_matrix):
    """(K,) → (K, 1)（一个原子的一个标量频率）；(K, d) 原样。"""
    W = np.asarray(omega_matrix, dtype=float)
    if W.ndim == 1:
        W = W[:, None]
    elif W.ndim == 0:
        W = W.reshape(1, 1)
    return W


def _q_rank(W, rel_tol, max_den):
    """频率矩阵的 Q-秩：先整体归一化（除 max|ω|），再逐项 snap 成有理数。

    归一化是关键：先按 max|ω| 缩放，π 与 2π 变成 1/2 与 1，就有理了；
    若改成"每行按首非零项归一化"，d = 1 时每行都会被归一成 1，共度性判不出来。
    """
    if W.size == 0:
        return None
    ref = float(np.max(np.abs(W)))
    if ref == 0.0:
        return 0
    rows = []
    for row in W:
        qs = []
        for x in row:
            q = snap(float(x) / ref, rel_tol, max_den)
            if q is None:
                return None
            qs.append(q)
        rows.append(qs)

    D = 1
    for r in rows:
        for q in r:
            D = D * q.denominator // math.gcd(D, q.denominator)
    return _int_rank([[int(q * D) for q in r] for r in rows])


def rational_rank(omega_matrix, rel_tol: float = 1e-9, max_den: int = 4096):
    """频率矩阵的 Q-秩，与 `closure_period` 用**同一套**判据。

    输入 (K,) 视为 K 个原子的标量频率（d = 1）；(K, d) 视为 K 个频率向量。
    d = 1 时 rank = 1 ⟺ 所有频率共度（相对比值有理）⟺ 曲线闭合，
    实测 `rational_rank([π, 2π]) = 1`（不再是旧版返回 None 的误判）。
    存在超出容差的"非共度"频率时返回 None —— 交给概周期理论。
    """
    return _q_rank(_as_omega_matrix(omega_matrix), rel_tol, max_den)


def closure_dimension(omega_matrix, rel_tol: float = 1e-9, max_den: int = 4096):
    """Kronecker 流闭包的维数（把"闭合 / 不闭合"升级成 0..N 的维数）。

    设 K 个原子频率张成 V ⊂ R^K（(K,) 输入即 K 个标量，d = 1）。
    环面 T^K 上的线性流 t ↦ t·v 的闭包 =
        T^K / (annihilator)，其中 annihilator 由整数关系 s·ω ∈ 2πZ 生成。
    于是

        dim = K − rank_Z(L),   L = {s ∈ Z^K : s·ω ∈ 2πZ},

    而 rank_Z(L) = K − rank_Q(V)，所以

        **dim = rank_Q(V)（可共度）**；不可共度时 dim = K（在 T^K 稠密）。

    d = 1：所有频率共度 ⟹ dim = 1（一条闭曲线），否则 dim = K（概周期稠密）。
    d = 2（环面曲面）：dim = 2，正是二维环面本身。

    实测：ω = (1, 2, 3) → 1（三频率共度，闭曲线）；
          ω = (1, √2)   → 2（稠密于 T²）；torus(p=2, q=3) 四原子 → 2。
    """
    W = _as_omega_matrix(omega_matrix)
    rank = _q_rank(W, rel_tol, max_den)
    n_atoms = int(np.count_nonzero(np.any(W != 0, axis=1)))
    if rank is None:
        return n_atoms
    return rank
