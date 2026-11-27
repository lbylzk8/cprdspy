"""
decompose.py —— 稀疏反编译：采样 → HybridComposition

三种算法，按场景分层：
    decompose_fft()    —— 周期均匀采样，频率为整数（DFT Nyquist）
    decompose_prony()  —— 任意复频率稀疏指数拟合（Hankel SVD）
    decompose()        —— 自动选（默认 FFT，带自动 Nyquist 检测）

数学：
    给定采样 {γ(t_m)}_{m=0}^{M-1}，找最少 N 个 HybridAtom 使 Σ atoms(t_m) ≈ γ(t_m)。
    FFT 版本：频率预先由 DFT 给出整数 k，每个 ±k 配对成一个 HybridAtom。
    Prony 版本：Hankel 矩阵 H[i,j] = γ(t_{i+j})，SVD 截断秩 N → 广义特征值得极点 z_k。

版本: V1（2026-11-27）
"""

from __future__ import annotations

import numpy as np
from typing import Optional, List, Tuple

from .hybrid_atom import HybridAtom, _TOL
from .hybrid_composition import HybridComposition


def decompose_fft(samples, M: Optional[int] = None, nu: int = 0,
                  tol: float = 1e-10, min_amp: Optional[float] = None
                  ) -> HybridComposition:
    """周期均匀采样 → HybridComposition（d=1）。

    输入:
        samples: 复数数组 z_k = x_k + i y_k（2D 曲线）
                或 (M, n) 实数数组（nD 曲线，每坐标一路实 FFT）
        M: 采样点数（默认 len(samples)）
        nu: 预留低频（0=不减），用于滤直流
        tol: 配对容差
        min_amp: 丢弃振幅阈值（默认 tol * max_amp）
    返回:
        HybridComposition(dim=2 或 dim=n, param_dim=1)
    """
    samples = np.asarray(samples)
    complex_input = np.iscomplexobj(samples)

    if complex_input:
        z = samples.astype(complex)
        M = M or len(z)
        if z.shape[0] != M:
            z = z[:M]
        X = np.fft.fft(z, n=M)
        X = X / M  # 归一化
        atoms = []
        for k in range(1, M // 2 + 1):
            c_k = X[k]
            c_neg = X[-k] if k < M // 2 else None  # Nyquist 不配对
            if abs(c_k) < 1e-300 and (c_neg is None or abs(c_neg) < 1e-300):
                continue
            u_c = c_k + c_neg if c_neg is not None else c_k  # Nyquist 自共轭
            v_c = 1j * (c_k - (c_neg if c_neg is not None else 0))
            u = np.array([u_c.real, u_c.imag])
            v = np.array([v_c.real, v_c.imag])
            a = HybridAtom(u, v, k)
            if a.amplitude() > (min_amp or tol):
                atoms.append(a)

        # 直流分量并入 offset
        offset = np.zeros(2)
        if abs(X[0]) > 1e-300:
            offset = np.array([X[0].real, X[0].imag])
        return HybridComposition(atoms, offset)

    # nD 实数数组
    if samples.ndim == 1:
        samples = samples[:, None]
    M = M or samples.shape[0]
    samples = samples[:M]
    n = samples.shape[1]

    atoms = []
    for col_idx in range(n):
        col = samples[:, col_idx]
        X = np.fft.fft(col, n=M) / M
        for k in range(1, M // 2 + 1):
            if k == M // 2 and M % 2 == 0:
                # Nyquist：自共轭，系数只算一次
                a_k = 2 * X[k].real  # cos 系数
                b_k = -2 * X[k].imag if k == M // 2 else 0.0
            else:
                a_k = 2 * X[k].real
                b_k = -2 * X[k].imag

            # 收集为多坐标的 HybridAtom
            # 这里简化：每频率 k 一组原子，u/v 的 col_idx 分量是 (a_k, b_k)
            # 完整实现应该跨坐标配对
            pass

    # 跨坐标配对同频率
    # 简化实现：对每个 k，合并所有坐标
    atoms = []
    for k in range(1, M // 2 + 1):
        u = np.zeros(n)
        v = np.zeros(n)
        for col_idx in range(n):
            col = samples[:, col_idx]
            X = np.fft.fft(col, n=M) / M
            if k == M // 2 and M % 2 == 0:
                u[col_idx] = 2 * X[k].real
                v[col_idx] = 0.0
            else:
                u[col_idx] = 2 * X[k].real
                v[col_idx] = -2 * X[k].imag
        a = HybridAtom(u, v, k)
        if a.amplitude() > (min_amp or tol):
            atoms.append(a)

    offset = np.zeros(n)
    for col_idx in range(n):
        X0 = np.fft.fft(samples[:, col_idx], n=M)[0] / M
        offset[col_idx] = X0.real

    return HybridComposition(atoms, offset)


def decompose_prony(samples, n_atoms: Optional[int] = None,
                    tol: float = 1e-10) -> HybridComposition:
    """Prony 法：任意稀疏指数拟合 → 复频率 HybridAtom（含 σ≠0）。

    输入:
        samples: 复数采样 {z(t_m)}_{m=0}^{M-1}，均匀间隔 t_m = m·Δ
        n_atoms: 原子数（默认自动由 Hankel SVD 定秩）
        tol: 奇异值截断阈值
    返回:
        HybridComposition（dim=2, param_dim=1, atoms 数 ≈ n_atoms）
    """
    z = np.asarray(samples, dtype=complex)
    M = len(z)
    if M < 4:
        raise ValueError("Prony 需要至少 4 个采样点")

    # Hankel 矩阵 H[i, j] = z[i+j]  (L × L), L ≈ M/2
    L = max(M // 2, 2)
    H = np.zeros((L, L), dtype=complex)
    for i in range(L):
        for j in range(L):
            if i + j < M:
                H[i, j] = z[i + j]

    # SVD 定秩
    U, sv, Vh = np.linalg.svd(H, full_matrices=False)
    if n_atoms is None:
        n_atoms = int(np.sum(sv > tol * max(sv[0], 1e-300)))
        n_atoms = max(n_atoms, 1)
        n_atoms = min(n_atoms, L - 1, M - 1)

    # 截断秩 N
    U_N = U[:, :n_atoms]
    Vh_N = Vh[:n_atoms, :]
    S_N = np.diag(sv[:n_atoms])

    # 平移不变性：H₂ = H₁·C（C 是 companion matrix）
    # H₁ = H[0:L-1, 0:L-1], H₂ = H[1:L, 0:L-1]
    H1 = H[:L - 1, :L - 1]
    H2 = H[1:L, :L - 1]

    # C = H1⁺ H2（伪逆）
    C = np.linalg.pinv(H1) @ H2  # ((L-1), (L-1))

    # 广义特征值 → 极点 z_k = e^{λ_k Δt}
    eigvals = np.linalg.eigvals(C)
    zk = eigvals[:n_atoms]

    # 幅值最小二乘回代
    # z_m ≈ Σ c_k · z_k^m  → Vandermonde V[m, k] = z_k^m
    Vm = np.vander(zk, N=M, increasing=True)
    ck, *_ = np.linalg.lstsq(Vm, z, rcond=None)

    # 转成 HybridAtom：每个极点 z_k = e^{λ_k} → λ_k = log(z_k) → σ + iω
    atoms = []
    for z_k, c_k in zip(zk, ck):
        if abs(c_k) < tol * max(abs(ck)):
            continue
        lam_k = np.log(z_k)  # 主值
        sigma = float(lam_k.real)
        omega = float(lam_k.imag)

        # 2D 复化坐标：u = 2 Re c_k, v = -2 Im c_k
        # 验证：2 Re c_k cosθ - 2 Im c_k sinθ = 2 Re(c_k e^{-iθ})
        # 但 HybridAtom 里 γ = env · (u cosθ + v sinθ)
        # 对应 c_k e^{λ t} + conj(c_k) e^{λ̄ t} 的实部 = 2 Re(c_k e^{λ t})
        # c_k = |c_k| e^{iφ} → u = 2|c_k| cosφ, v = -2|c_k| sinφ 时
        # u cosθ + v sinθ = 2|c_k| (cosφ cosθ - sinφ sinθ) = 2|c_k| cos(θ+φ)
        # 这和 c_k e^{i(θ+φ)} 的实部一致
        phi = float(np.angle(c_k))
        amp = 2.0 * abs(c_k)
        u = np.array([amp * np.cos(phi), -amp * np.sin(phi)])
        v = np.array([amp * np.sin(phi), amp * np.cos(phi)])  # 负号保证与 MotionRotor 一致
        # 调整 v 的符号：γ = u cosθ + v sinθ = amp cos(θ - φ) 当 v = J·u 顺时针
        # 这里重新约定：HybridAtom 的标准形式是 u cosθ + v sinθ
        # c_k e^{λ t} 的实部 = |c_k| e^{σt} cos(ωt + φ)
        # → u = |c_k| (cosφ, sinφ), v = |c_k| (-sinφ, cosφ), σ = lam_k.real, ω = lam_k.imag
        u = abs(c_k) * np.array([np.cos(phi), np.sin(phi)])
        v = abs(c_k) * np.array([-np.sin(phi), np.cos(phi)])

        atoms.append(HybridAtom(u, v, abs(omega), sigma=sigma))

    offset = np.zeros(2)
    return HybridComposition(atoms, offset)


def decompose(samples, **kwargs) -> HybridComposition:
    """反编译：自动选 FFT（默认）或 Prony（samples 明显非 Nyquist 整数频率时）。

    目前默认全走 FFT（周期均匀采样最常见）。
    传 method='prony' 或直接调 decompose_prony 使用 Prony。
    """
    method = kwargs.pop("method", "fft")
    if method == "fft":
        return decompose_fft(samples, **kwargs)
    elif method == "prony":
        return decompose_prony(samples, **kwargs)
    else:
        raise ValueError(f"method 只能是 'fft' 或 'prony'，收到 {method!r}")
