"""decompose.py —— 几何 → 程序：把周期采样反编译成椭圆转子组合。

原理：一个谐波就是一对频率 ±k 的项
    C e^{ikθ} + D e^{-ikθ} = (C+D) cos kθ + i(C-D) sin kθ
所以**配对之后，一个谐波恰好是一个椭圆转子**（不是两个圆转子）。

    2D：一次复 FFT，c_k = FFT(x + iy)/M
        u_k = c_k + c_(-k)，v_k = i(c_k - c_(-k))，k = 1..K
    3D/nD：每个坐标一次实 FFT
        a_k = 2Re c_k，b_k = -2Im c_k，u_k = (a_k^x, a_k^y, ...)

Nyquist 项（k = K，M 为偶数）是自共轭的，系数只算一次（不能乘 2）。

高维（d ≥ 2）走 `decompose_manifold`：参数网格上做 d 维 FFT，
一个频率向量 k ∈ Z^d 与 -k 配对，得到一个**多频原子**，ω = k。
"""

from __future__ import annotations

import itertools

import numpy as np

from .composition import MotionComposition
from .rotor import MotionRotor


__all__ = [
    "decompose",
    "decomposition_error",
    "complexity",
    "decompose_manifold",
    "decomposition_error_manifold",
    "complexity_manifold",
    "sample_manifold_grid",
]


def _is_complex_samples(samples) -> bool:
    return np.iscomplexobj(samples) and np.asarray(samples).ndim == 1


def _atoms_2d(z):
    """复采样 → [(u(real 2), v(real 2), k)]。"""
    z = np.asarray(z)
    M = z.size
    c = np.fft.fft(z) / M
    K = M // 2
    atoms = []
    for k in range(1, K + 1):
        if M % 2 == 0 and k == K:
            u_c, v_c = c[k], 0j  # Nyquist：自共轭，不乘 2
        else:
            u_c = c[k] + c[M - k]
            v_c = 1j * (c[k] - c[M - k])
        atoms.append(
            (
                np.array([u_c.real, u_c.imag]),
                np.array([v_c.real, v_c.imag]),
                k,
            )
        )
    return atoms, np.array([c[0].real, c[0].imag])


def _atoms_nd(x):
    """实采样 (M, n) → [(u(n), v(n), k)]。"""
    x = np.asarray(x, dtype=float)
    M, n = x.shape
    c = np.fft.fft(x, axis=0) / M
    K = M // 2
    atoms = []
    for k in range(1, K + 1):
        if M % 2 == 0 and k == K:
            a = c[k].real.copy()
            b = np.zeros(n)
        else:
            a = 2.0 * c[k].real
            b = -2.0 * c[k].imag
        atoms.append((a, b, k))
    return atoms, c[0].real.copy()


def _drop_vacuum(atoms, rtol=1e-12):
    """丢掉振幅在浮点噪声量级的空原子（FFT 对光滑曲线会给出 ~1e-16 的系数）。"""
    scales = [float(np.linalg.norm(u) + np.linalg.norm(v)) for (u, v, _) in atoms]
    if not scales:
        return atoms
    cut = rtol * max(scales)
    return [a for a, s in zip(atoms, scales) if s > cut]


def _truncation_errors(rotors, offset, t, target):
    """逐个加入原子时的位置误差序列（增量累加，O(K·M)）。

    旧实现每加一个原子就重建组合、全量求值，是 O(K²M)；
    这里先算好每个原子在采样点上的位移，再逐步累加残差，只做一遍。
    """
    target = np.asarray(target, dtype=float)
    m = target.shape[0]
    pos = np.tile(np.asarray(offset, dtype=float), (m, 1))
    errs = []
    for r in rotors:
        pos = pos + np.asarray(r.evaluate(t), dtype=float).reshape(m, -1)
        errs.append(float(np.max(np.linalg.norm(pos - target, axis=-1))))
    return errs


def _target_from_samples(samples):
    """复采样 → (M, 2) 实坐标；实采样 → (M, n)。"""
    samples = np.asarray(samples)
    if _is_complex_samples(samples):
        return np.column_stack([samples.real, samples.imag])
    return samples if samples.ndim == 2 else samples[:, None]


def decompose(samples, n_harmonics=None, tol=None):
    """把周期采样反编译成 MotionComposition。

    参数
    ----
    samples : (M,) complex 或 (M, n) real
        一个周期内的均匀采样，时间 t_m = 2π m / M。
    n_harmonics : int, optional
        只保留振幅最大的前 N 个谐波。
    tol : float, optional
        位置空间的最大误差阈值，自动选最小的 N。

    返回
    ----
    MotionComposition（原子按振幅降序）
    """
    samples = np.asarray(samples)
    if samples.ndim not in (1, 2):
        raise ValueError("samples 必须是 (M,) 复数序列或 (M, n) 实数组")

    if _is_complex_samples(samples):
        atoms, center = _atoms_2d(samples)
        is_2d_complex = True
    else:
        if samples.ndim == 1:
            samples = samples[:, None]
        atoms, center = _atoms_nd(samples)
        is_2d_complex = False

    atoms = _drop_vacuum(atoms)
    if not atoms:
        raise ValueError("采样是常值曲线：没有可以分解的运动原子")

    def build(k_atoms):
        rotors = [MotionRotor(u, v, float(k)) for (u, v, k) in k_atoms]
        return MotionComposition(rotors, center)

    comp_full = build(atoms)
    # 按几何振幅 σ₁ 排序（比 max(|c_k|) 更贴近"截断后的视觉误差"）
    order = np.argsort([-r.amplitude() for r in comp_full])
    atoms_sorted = [atoms[i] for i in order]

    if n_harmonics is None and tol is None:
        return build(atoms_sorted)

    if n_harmonics is not None:
        n_keep = max(1, min(int(n_harmonics), len(atoms_sorted)))
        return build(atoms_sorted[:n_keep])

    # tol 模式：从 1 个原子起逐步加，误差增量累加（O(K·M)，不再每步全量重算）
    M = samples.size if is_2d_complex else samples.shape[0]
    t = np.arange(M) * (2 * np.pi / M)
    rotors_all = [MotionRotor(u, v, float(k)) for (u, v, k) in atoms_sorted]
    errs = _truncation_errors(
        rotors_all, comp_full.offset, t, _target_from_samples(samples)
    )
    for n_keep, err in enumerate(errs, start=1):
        if err <= tol:
            return build(atoms_sorted[:n_keep])
    # 达标不了就返回全量
    return build(atoms_sorted)


def _positions(comp, M, t=None):
    t = np.arange(M) * (2 * np.pi / M) if t is None else np.asarray(t, dtype=float)
    pos = np.asarray(comp.evaluate(t))
    if pos.ndim == 1:
        pos = pos.reshape(1, -1)
    return pos, t


def decomposition_error(comp, samples, t=None):
    """位置空间最大误差 max_m |γ(t_m) - samples_m|。"""
    samples = np.asarray(samples)
    if _is_complex_samples(samples):
        M = samples.size
        pos, _ = _positions(comp, M, t)
        target = np.column_stack([samples.real, samples.imag])
    else:
        if samples.ndim == 1:
            samples = samples[:, None]
        M = samples.shape[0]
        pos, _ = _positions(comp, M, t)
        target = samples
    return float(np.max(np.linalg.norm(pos - target, axis=-1)))


def complexity(samples, tol, n_max=None):
    """C_ε：位置误差 ≤ tol 所需的最少原子数。

    注意这是**相对于"椭圆原子 + 均匀参数化 + DFT 整数频率"**的复杂度，
    不是曲线的不变量（换参数化、换原子类型都会变）。
    """
    samples = np.asarray(samples)
    if _is_complex_samples(samples):
        atoms, center = _atoms_2d(samples)
        M = samples.size
        dim = 2
    else:
        if samples.ndim == 1:
            samples = samples[:, None]
        atoms, center = _atoms_nd(samples)
        M, dim = samples.shape

    atoms = _drop_vacuum(atoms)
    if not atoms:
        return None
    rotors = [MotionRotor(u, v, float(k)) for (u, v, k) in atoms]
    order = np.argsort([-r.amplitude() for r in rotors])
    atoms = [atoms[i] for i in order]
    if n_max is not None:
        atoms = atoms[: int(n_max)]

    t = np.arange(M) * (2 * np.pi / M)
    rotors_all = [MotionRotor(u, v, float(k)) for (u, v, k) in atoms]
    target = samples if not _is_complex_samples(samples) else _target_from_samples(samples)
    for n_keep, err in enumerate(
        _truncation_errors(rotors_all, center, t, target), start=1
    ):
        if err <= tol:
            return n_keep
    return None


# ----------------------------------------------------------------------
# 高维（d ≥ 2）：参数网格上的 d 维 FFT
# ----------------------------------------------------------------------
def _grid_params(shape):
    """矩形参数格：t_j = 2π m_j / M_j，返回 (ΠM, d)，顺序与 reshape 的 C 序一致。"""
    axes = [np.arange(M) * (2 * np.pi / M) for M in shape]
    return np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, len(shape))


def sample_manifold_grid(comp, shape):
    """按矩形参数网格采样，返回 (*shape, n)，供 decompose_manifold 使用。"""
    shape = tuple(int(m) for m in shape)
    if len(shape) != comp.param_dim:
        raise ValueError(f"shape 长度必须等于参数维数 d = {comp.param_dim}，收到 {shape}")
    pos = np.asarray(comp(_grid_params(shape)), dtype=float)
    return pos.reshape(shape + (comp.dim,))


def _nd_atoms(X):
    """(*shape, n) 实采样 → ([(u, v, k)], center)。

    一个频率向量 k 与 -k（按模 M 取负）配对，得到一个多频原子：
        C e^{iθ} + conj(C) e^{-iθ} = u cos θ + v sin θ
        u = 2 Re C,  v = −2 Im C,  θ = k·t,  ω = k（因 t 的周期取 2π）
    自共轭索引（k ≡ −k mod M，例如每个轴都是 Nyquist）只算一次，不乘 2。
    """
    shape = X.shape[:-1]
    n = X.shape[-1]
    d = len(shape)
    C = np.fft.fftn(X, axes=tuple(range(d))) / float(np.prod(shape))

    atoms = []
    for idx in itertools.product(*[range(M) for M in shape]):
        k = tuple(int(v) for v in idx)
        if all(v == 0 for v in k):
            continue
        neg = tuple(int((-v) % M) for v, M in zip(k, shape))
        if k == neg:
            c = C[idx]
            u, v = c.real.copy(), -c.imag.copy()   # 自共轭：只算一次
        elif k < neg:
            c = C[idx]
            u, v = 2.0 * c.real, -2.0 * c.imag
        else:
            continue                                # 另一半由 k < neg 的情况覆盖
        atoms.append((np.asarray(u, dtype=float), np.asarray(v, dtype=float),
                      np.array(k, dtype=float)))

    center = np.asarray(C[tuple(0 for _ in range(d))].real, dtype=float)
    return atoms, center


def _build_nd(atoms, center):
    rotors = [MotionRotor(u, v, k) for (u, v, k) in atoms]
    return MotionComposition(rotors, center)


def decompose_manifold(samples, shape=None, n_atoms=None, tol=None, rtol=1e-12):
    """把 d 维参数网格上的采样反编译成**多频** MotionComposition。

    参数
    ----
    samples : (*shape, n) 实数组（也可给 (ΠM, n)，此时必须显式给 shape）
    shape : tuple[int]，各参数轴的采样数 M_1..M_d
    n_atoms : int, optional   只保留振幅最大的前 N 个原子
    tol : float, optional     位置空间最大误差阈值，自动选最小的 N

    返回
    ----
    MotionComposition，原子按几何振幅 σ₁ 降序；频率向量 ω = k ∈ Z^d。

    为什么这样是对的
    ----------------
    采样是"每个参数轴一个周期、均匀取 M_j 点"，于是 d 维 FFT 给出的
    正是 γ 在正交基 e^{ik·t} 上的系数。配对 k 与 −k 之后，
    一个复数向量 C 就变成一个实原子 (u, v, k)，一次配对 = 一个椭圆/多频转子 ——
    和 d = 1 时的 `decompose` 是同一条公式，只是 k 从整数变成整数向量。
    """
    X = np.asarray(samples, dtype=float)
    if shape is None:
        if X.ndim < 2:
            raise ValueError("需要 (*shape, n) 形状的采样，或显式传入 shape")
        shape = X.shape[:-1]
        n = X.shape[-1]
        X = X.reshape(tuple(shape) + (n,))
    else:
        shape = tuple(int(m) for m in shape)
        d = len(shape)
        X = X.reshape(shape + (-1,))

    atoms, center = _nd_atoms(X)
    atoms = _drop_vacuum(atoms, rtol=rtol)
    if not atoms:
        raise ValueError("采样是常量：没有可以分解的运动原子")

    comp_full = _build_nd(atoms, center)
    order = np.argsort([-r.amplitude() for r in comp_full])
    atoms_sorted = [atoms[i] for i in order]

    if n_atoms is None and tol is None:
        return _build_nd(atoms_sorted, center)
    if n_atoms is not None:
        return _build_nd(atoms_sorted[: max(1, int(n_atoms))], center)

    for n_keep in range(1, len(atoms_sorted) + 1):
        comp = _build_nd(atoms_sorted[:n_keep], center)
        if decomposition_error_manifold(comp, X, shape) <= tol:
            return comp
    return _build_nd(atoms_sorted, center)


def decomposition_error_manifold(comp, samples, shape=None):
    """网格上的最大位置误差 max |γ(t) − samples|。"""
    X = np.asarray(samples, dtype=float)
    if shape is None:
        shape = X.shape[:-1]
    shape = tuple(int(m) for m in shape)
    X = X.reshape(-1, comp.dim)
    t = _grid_params(shape)
    pos = np.asarray(comp(t), dtype=float)
    return float(np.max(np.linalg.norm(pos - X, axis=-1)))


def complexity_manifold(samples, tol, shape=None, n_max=None, rtol=1e-12):
    """高维版 C_ε：误差 ≤ tol 所需的最少(多频)原子数。

    与一维一样，这是"椭圆原子 + 均匀网格参数化 + 整数频率"下的复杂度，
    不是几何不变量。
    """
    X = np.asarray(samples, dtype=float)
    if shape is None:
        shape = X.shape[:-1]
    shape = tuple(int(m) for m in shape)
    X = X.reshape(shape + (-1,))

    atoms, center = _nd_atoms(X)
    atoms = _drop_vacuum(atoms, rtol=rtol)
    if not atoms:
        return None
    order = np.argsort([-r.amplitude() for r in _build_nd(atoms, center)])
    atoms = [atoms[i] for i in order]
    if n_max is not None:
        atoms = atoms[: int(n_max)]

    for n_keep in range(1, len(atoms) + 1):
        comp = _build_nd(atoms[:n_keep], center)
        if decomposition_error_manifold(comp, X, shape) <= tol:
            return n_keep
    return None

