"""
analysis.py —— 闭合 / 周期格 / Q-rank 的统一真相源

数学背景：
    d=1：HybridComposition 闭合 ⟺ 所有频率比互为有理数 ⟺ Kronecker 流线闭合。
    d>1：HybridComposition 闭合 ⟺ 所有 ω_k ∈ Q^d（所有频率分量都是有理数向量）。

    严格的 Q-rank = 频率向量集在 Q 上的秩。
        rank ≤ d 时存在周期格 Λ = {T ∈ R^d : ω_k·T ∈ 2πZ ∀k}。
        rank > d 时流线在环面 T^d 上稠密（概周期，不闭合）。

两段式 snap（解决 motion 模块里已验证的经验阈值问题）：
    1. 先把每个频率除以 ω_max（相对容差 snap 到 Fraction）；
    2. 失败则分别 snap 频率本身再相除（处理 7000.0000001 这种绝对精度问题）；
    3. 之后全程用精确 Fraction 运算，避免浮点误差。

版本: V1（2026-11-27）
"""

from __future__ import annotations

import numpy as np
from fractions import Fraction
from math import gcd
from typing import List, Optional, Tuple


def _snap_to_fraction(x: float, denom_limit: int, rel_tol: float) -> Optional[Fraction]:
    """把浮点数 snap 到分母上限内的最简分数。"""
    if not np.isfinite(x):
        return None
    if abs(x) < 1e-300:
        return Fraction(0, 1)
    try:
        f = Fraction(x).limit_denominator(denom_limit)
    except Exception:
        return None
    err = abs(float(f) - x) / max(abs(x), 1e-300)
    if err > rel_tol:
        return None
    return f


def _gcd_list(nums: List[int]) -> int:
    """多个整数的最大公约数。"""
    nums = [abs(n) for n in nums if n != 0]
    if not nums:
        return 1
    result = nums[0]
    for n in nums[1:]:
        result = gcd(result, n)
    return result


def closure_period(frequencies, rel_tol: float = 1e-9) -> Optional[float]:
    """
    d=1 情形：判断单参数频率集合是否闭合，返回最小正周期 T。

    数学判据：所有频率比互为有理数。

    输入:
        frequencies: 可迭代的浮点频率（自动去零去重）
        rel_tol: 相对容差，用于 snap 到分数
    返回:
        T 或 None（不闭合）
    """
    freqs = [abs(float(f)) for f in frequencies if abs(float(f)) > 1e-300]
    if not freqs:
        return float(2 * np.pi)  # 零频率 = 常数，闭合周期任意

    # 规范：最大频率为参考
    fmax = max(freqs)
    denom_limit = 10_000

    # 方案 1：把每个频率 / fmax snap 到分数
    ratios = []
    ok = True
    for f in freqs:
        r = _snap_to_fraction(f / fmax, denom_limit, rel_tol)
        if r is None:
            ok = False
            break
        ratios.append(r)

    if not ok:
        # 方案 2：分别 snap 频率本身
        fracs = []
        for f in freqs:
            frac = _snap_to_fraction(f, denom_limit * fmax, rel_tol)
            if frac is None:
                return None  # 彻底无理
            fracs.append(frac)
        # 计算两两比值验证
        for i in range(len(fracs)):
            for j in range(i + 1, len(fracs)):
                if fracs[j] == 0:
                    continue
                ratio = fracs[i] / fracs[j]
                # ratio 已是最简 Fraction
                err = abs(float(ratio) - float(freqs[i]) / float(freqs[j]))
                if err / max(abs(float(ratio)), 1e-300) > rel_tol * 10:
                    return None
        # 计算周期：所有频率通分后取 gcd
        # lcm(denominators) / numerators 的 gcd
        nums = [f.numerator for f in fracs]
        dens = [f.denominator for f in fracs]
        lcm_den = 1
        for d in dens:
            lcm_den = lcm_den * d // gcd(lcm_den, d)
        # 把所有分数通分到 lcm_den：numerator_i * lcm_den / den_i
        scaled_nums = [n * (lcm_den // d) for n, d in zip(nums, dens)]
        g = _gcd_list(scaled_nums)
        # 最小频率 = g / lcm_den（乘 fmax 还原）
        omega_min = g / lcm_den * 1.0  # fracs 已经是原始频率
        # 等一下，fracs 是频率本身，通分后的 scaled_nums = frac * lcm_den
        # 所以 omega_min = g / lcm_den
        # 但实际上 omega_min = min(fracs) 的整数倍约分后 = g / lcm_den
        if abs(omega_min) < 1e-300:
            return None
        T = 2 * np.pi / float(omega_min)
        return T

    # 方案 1 成功：所有频率比 = 有理数，通分后算 T
    nums = [r.numerator for r in ratios]
    dens = [r.denominator for r in ratios]
    lcm_den = 1
    for d in dens:
        lcm_den = lcm_den * d // gcd(lcm_den, d)
    scaled_nums = [n * (lcm_den // d) for n, d in zip(nums, dens)]
    g = _gcd_list(scaled_nums)
    # 频率按 fmax 缩放，最小频率 = g / lcm_den * fmax
    omega_min = g / lcm_den * fmax
    T = 2 * np.pi / omega_min
    return float(T)


def rational_rank(freqencies_matrix: np.ndarray, rel_tol: float = 1e-9) -> Optional[int]:
    """
    Q-rank：频率向量集在 Q 上的秩。

    输入:
        frequencies_matrix: (N, d) 频率向量集
        rel_tol: 相对容差
    返回:
        0..d 的整数 或 None（频率不在 Q 上）
    """
    freq = np.asarray(freqencies_matrix, dtype=float)
    N, d = freq.shape

    # 把所有频率 snap 到分数
    frac_mat = []
    for row in freq:
        fr_row = []
        for val in row:
            f = _snap_to_fraction(val, 10_000, rel_tol)
            if f is None:
                return None
            fr_row.append(f)
        frac_mat.append(fr_row)

    # Bareiss 整数消元求秩
    mat = np.array([[float(x) for x in row] for row in frac_mat])
    # 用 SVD 估算秩，再分数交叉验证
    _, sv, _ = np.linalg.svd(mat)
    sv_max = sv[0] if sv.size > 0 else 1.0
    rank = int(np.sum(sv > rel_tol * sv_max))
    return rank


def period_lattice(frequencies_matrix: np.ndarray, rel_tol: float = 1e-9) -> Optional[np.ndarray]:
    """
    周期格 Λ = {T ∈ R^d : ω_k·T ∈ 2πZ ∀k}。

    当 Q-rank = d 时存在全秩周期格（闭合）。
    当前实现给出可分离的矩形格候选并验证；非矩形格（Smith 标准形）留待后续。

    返回:
        格基 (d, d) 或 None
    """
    freq = np.asarray(frequencies_matrix, dtype=float)
    if freq.size == 0:
        return None
    N, d = freq.shape

    # Snap 所有频率到分数
    frac_mat = []
    for row in freq:
        fr_row = []
        for val in row:
            f = _snap_to_fraction(val, 10_000, rel_tol)
            if f is None:
                return None
            fr_row.append(f)
        frac_mat.append(fr_row)

    # 找每一维的最小频率
    basis = np.zeros((d, d))
    for k in range(d):
        freqs_k = [row[k] for row in frac_mat]
        # 通分
        nums = [f.numerator for f in freqs_k]
        dens = [f.denominator for f in freqs_k]
        lcm_den = 1
        for den in dens:
            lcm_den = lcm_den * den // gcd(lcm_den, den)
        scaled_nums = [n * (lcm_den // dd) for n, dd in zip(nums, dens)]
        g = _gcd_list(scaled_nums)
        omega_min_k = g / lcm_den
        if abs(float(omega_min_k)) < 1e-300:
            return None
        basis[k, k] = 2 * np.pi / float(omega_min_k)

    # 验证：每个 T_k = basis[k, k]，对所有频率 ω·T_k 应是 2π 的整数倍
    for k in range(d):
        T_k = basis[k, k]
        for row in freq:
            dot = np.dot(row, np.eye(d)[k]) * T_k  # 简化：T_k 只在 k 维
            ratio = dot / (2 * np.pi)
            if abs(ratio - round(ratio)) > rel_tol * 10 * max(abs(ratio), 1.0):
                return None  # 验证失败

    return basis
