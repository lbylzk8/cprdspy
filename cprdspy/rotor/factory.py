"""
factory.py — rotor() 统一构造器（2D / 3D）

把"逐个构造 Rotor 再相加"的写法压缩成一次调用：

    rotor(3, 1)                                   # 单个 Rotor2D
    rotor([3, 1, 0.5], [1, 7, 13])                # RotorComposition
    rotor([3, 1], [1, 5], [0, 1.2])               # 带初相位
    rotor([3, 1], [1, 5], center=(2, -1))         # 整体平移
    rotor([3, 1], [1, 5], plane=["xy", "yz"])     # 3D（由 plane 推断）
    rotor([3, 1], [1, 5], dim=3)                  # 3D（默认 xy 平面）
    rotor([3, 1], [1, 5], [0, 0], ["xy", "yz"])   # 第 4 位传平面名也可

规则:
    - 标量参数 → 单个 Rotor；任意参数是序列 → Rotor 组合（Composition）
    - 序列按 NumPy 广播规则对齐：长度 1 自动补齐，其余必须等于 Rotor 数量
    - center 可以是一个整体中心，也可以是逐个 Rotor 的中心列表；
      加法组合中逐项中心的数学作用只是求和，因此会合并进组合中心
    - plane 支持 "xy"/"yz"/"zx"（及反序）、旋转轴名 "x"/"y"/"z"、
      3 维平面法向量，以及它们的列表
    - dim 省略时：给了 plane 或 3 维 center 就是 3D，否则是 2D

坐标系约定:
    2D: R(t) = center + r·e^{i(ωt+φ)}
    3D: R(t) = center + r·[cos(ωt+φ)·e1 + sin(ωt+φ)·e2]

    "xy" 表示 e1=x, e2=y；轴名按右手定则（"z" ≡ "xy"，"x" ≡ "yz"）。
    法向量 n 只确定平面，面内朝向由实现约定：e1 取全局 x（若与 n 近乎
    平行则改用 y）在平面内的投影，e2 = n × e1。
"""

import numpy as np
from typing import Optional, Union

from .rotor2d import Rotor2D, RotorComposition
from .rotor3d import Rotor3D, Rotor3DComposition


# ============================================================
# 工具函数
# ============================================================

_AXES = {
    "x": np.array([1.0, 0.0, 0.0]),
    "y": np.array([0.0, 1.0, 0.0]),
    "z": np.array([0.0, 0.0, 1.0]),
}

# 平面名 → 面内基 (e1, e2)，决定 t=0 / t=π/2(ω=1) 时的方向
_NAMED_PLANES = {
    "xy": ("x", "y"),
    "yx": ("y", "x"),
    "yz": ("y", "z"),
    "zy": ("z", "y"),
    "zx": ("z", "x"),
    "xz": ("x", "z"),
}

# 以旋转轴命名：右手定则，与法向量约定保持一致
_AXIS_PLANES = {
    "x": ("y", "z"),
    "y": ("x", "-z"),
    "z": ("x", "y"),
}


def _is_scalar(value) -> bool:
    return np.isscalar(value) or (
        isinstance(value, np.ndarray) and value.ndim == 0
    )


def _is_number(value) -> bool:
    return _is_scalar(value) and not isinstance(value, (str, bytes))


def _is_sequence(value) -> bool:
    if value is None or isinstance(value, (str, bytes)) or _is_scalar(value):
        return False
    return isinstance(value, (list, tuple, np.ndarray))


def _contains_str(value) -> bool:
    if isinstance(value, str):
        return True
    if isinstance(value, (list, tuple)):
        return any(_contains_str(v) for v in value)
    if isinstance(value, np.ndarray):
        if value.dtype.kind in ("U", "S"):
            return True
        if value.dtype == object:
            return any(isinstance(v, str) for v in value.ravel())
    return False


def _broadcast(value, n: int, name: str) -> list:
    """把标量或长度为 1/n 的序列广播到 n 个值。"""
    if _is_scalar(value):
        return [value] * n
    values = list(value)
    if len(values) == 0:
        raise ValueError(f"{name} 不能为空列表")
    if len(values) == 1:
        return values * n
    if len(values) != n:
        raise ValueError(
            f"{name} 的长度是 {len(values)}，与 Rotor 数量 {n} 不一致；"
            "请保持长度一致，或使用长度为 1 的值自动广播"
        )
    return values


def _axis_vector(name: str) -> np.ndarray:
    sign = 1.0
    if name.startswith("-"):
        sign = -1.0
        name = name[1:]
    return sign * _AXES[name]


def _basis_from_plane(spec):
    """把平面说明转换为 (e1, e2)。"""
    if isinstance(spec, str):
        key = spec.strip().lower()
        if key in _NAMED_PLANES:
            a, b = _NAMED_PLANES[key]
            return _axis_vector(a), _axis_vector(b)
        if key in _AXIS_PLANES:
            a, b = _AXIS_PLANES[key]
            return _axis_vector(a), _axis_vector(b)
        raise ValueError(
            f"无法识别旋转平面 {spec!r}；可用 'xy'/'yz'/'zx'（可反序）、"
            "旋转轴名 'x'/'y'/'z'，或 3 维法向量"
        )

    normal = np.asarray(spec, dtype=float)
    if normal.shape != (3,) or not np.all(np.isfinite(normal)):
        raise ValueError(f"平面法向量必须是 3 个有限实数，收到 {spec!r}")
    norm = np.linalg.norm(normal)
    if norm < 1e-12:
        raise ValueError("平面法向量不能是零向量")
    normal = normal / norm

    # 选一个与法向量不平行的参考轴，投影到平面内作为 e1
    ref = _AXES["x"] if abs(normal[0]) < 0.9 else _AXES["y"]
    e1 = ref - np.dot(ref, normal) * normal
    e1 = e1 / np.linalg.norm(e1)
    e2 = np.cross(normal, e1)
    return e1, e2


def _plane_info(plane):
    """返回 (是否批量, 单个说明或说明列表)。"""
    if plane is None:
        return False, None
    if isinstance(plane, str):
        return False, plane
    if isinstance(plane, np.ndarray):
        if plane.ndim == 1:
            if plane.dtype.kind in ("U", "S"):
                return True, [str(v) for v in plane]
            return False, plane
        if plane.ndim == 2:
            if plane.shape[0] == 0:
                raise ValueError("plane 不能为空")
            return True, list(plane)
        raise ValueError("plane 数组的维度不能超过 2")
    if isinstance(plane, (list, tuple)):
        if len(plane) == 0:
            raise ValueError("plane 不能为空")
        if len(plane) == 3 and all(_is_number(v) for v in plane):
            return False, plane  # 单个法向量
        return True, list(plane)
    raise TypeError("plane 需要是字符串、3 维法向量或它们的列表")


def _center_info(center):
    """
    返回 (是否逐 Rotor, 坐标维数, Rotor 数量, 归一化坐标数组)。

    单个中心: (x, y) / (x, y, z)
    逐项中心: [[x, y], ...] / [[x, y, z], ...]
    """
    if center is None:
        return False, None, None, None
    if not _is_sequence(center):
        raise TypeError("center 需要是坐标 (x, y[, z]) 或坐标列表")

    try:
        raw = np.asarray(center)
    except (TypeError, ValueError) as exc:
        raise TypeError("center 需要是数值坐标") from exc

    if np.iscomplexobj(raw):
        if raw.ndim != 1:
            raise ValueError("复数 center 必须是单个复数或复数列表")
        arr = np.column_stack([raw.real, raw.imag])
    else:
        try:
            arr = raw.astype(float)
        except (TypeError, ValueError) as exc:
            raise TypeError("center 需要是数值坐标") from exc

    if arr.ndim == 1:
        if arr.size not in (2, 3):
            raise ValueError("center 单点必须是 (x, y) 或 (x, y, z)")
        return False, int(arr.size), None, arr
    if arr.ndim == 2:
        if arr.shape[1] not in (2, 3):
            raise ValueError("center 列表中的每个点必须是 (x, y) 或 (x, y, z)")
        if arr.shape[0] == 0:
            raise ValueError("center 不能为空列表")
        return True, int(arr.shape[1]), int(arr.shape[0]), arr
    raise ValueError("center 的维度不能超过 2")


# ============================================================
# rotor() — 统一构造器
# ============================================================

def rotor(
    radius: Union[float, list, tuple, np.ndarray],
    frequency: Union[float, list, tuple, np.ndarray] = 1.0,
    phase: Union[float, list, tuple, np.ndarray] = 0.0,
    center=None,
    *,
    plane=None,
    dim: Optional[int] = None,
):
    """
    构造 2D / 3D 旋转器（标量）或其组合（序列）。

    参数:
        radius: 半径，标量或序列
        frequency: 角频率（带符号），标量或序列，默认 1.0
        phase: 初相位（弧度），标量或序列，默认 0.0
        center: 中心偏移
            - (x, y) / (x, y, z)：整体平移；2D 也接受复数（如 2-1j）
            - [(x, y), ...] / [(x, y, z), ...]：逐 Rotor 中心
              （加法组合中逐项中心只影响总和，会合并进组合中心）
            - 若传入平面名字符串列表（如 ["xy", "yz"]），则视为 plane
        plane: 3D 旋转平面，默认 "xy"
            - 平面名："xy" / "yx" / "yz" / "zy" / "zx" / "xz"
            - 旋转轴名："x" / "y" / "z"（右手定则）
            - 3 维法向量 [nx, ny, nz]
            - 上述任意形式的列表（逐 Rotor 指定）
        dim: 2 或 3；省略时由 plane / center 自动推断

    返回:
        Rotor2D / Rotor3D（全部为标量时）
        RotorComposition / Rotor3DComposition（存在序列参数时）

    示例:
        >>> from cprdspy.rotor import rotor
        >>> rotor(3, 1)                                # 一个圆
        >>> rotor([3, 1], [1, 7])                      # 外摆线
        >>> rotor([5, 3, 1], [1, -2, 5])               # 三项叠加
        >>> rotor([3, 1], [1, 5], [0, np.pi / 3])      # 指定相位
        >>> rotor([3, 1], [1, 5], center=(2, -1))      # 整体平移
        >>> rotor([3, 1], [1, 5], plane=["xy", "yz"])  # 3D：两个平面
        >>> rotor([3, 1], [1, 5], dim=3)               # 3D：默认 xy 平面
    """
    # 第 4 个位置参数允许直接写平面名列表，如 rotor(r, f, p, ["xy", "yz"])
    if center is not None and _contains_str(center):
        if plane is not None:
            raise TypeError("center 与 plane 不能同时包含平面说明，请只保留一个")
        plane = center
        center = None

    # 2D 的复数中心：rotor(..., center=2-1j)
    if (
        center is not None
        and not _is_sequence(center)
        and np.iscomplexobj(center)
    ):
        if plane is not None or dim == 3:
            raise ValueError("复数 center 只适用于 2D")
        center = (float(np.real(center)), float(np.imag(center)))

    per_rotor_center, center_dim, center_count, center_arr = _center_info(center)
    plane_batch, plane_spec = _plane_info(plane)

    # ---- 维度推断 ----
    if dim is None:
        dim = 3 if (plane is not None or center_dim == 3) else 2
    if dim not in (2, 3):
        raise ValueError(f"dim 只能是 2 或 3，收到 {dim!r}")
    if dim == 2 and plane is not None:
        raise ValueError("2D Rotor 没有旋转平面；需要 3D 请设置 dim=3 或去掉 plane")
    if center_dim is not None and center_dim != dim:
        raise ValueError(
            f"{dim}D Rotor 的 center 需要 {dim} 维坐标，收到 {center_dim} 维"
        )

    # ---- Rotor 数量与广播 ----
    lengths = []
    for name, value in (
        ("radius", radius),
        ("frequency", frequency),
        ("phase", phase),
    ):
        if _is_sequence(value):
            if len(value) == 0:
                raise ValueError(f"{name} 不能为空列表")
            lengths.append(len(value))
    if per_rotor_center:
        lengths.append(center_count)
    if plane_batch:
        lengths.append(len(plane_spec))

    if not lengths:
        n = 1
        is_batch = False
    else:
        n = max(lengths)
        is_batch = True

    radii = _broadcast(radius, n, "radius")
    freqs = _broadcast(frequency, n, "frequency")
    phases = _broadcast(phase, n, "phase")

    if per_rotor_center:
        if center_count == n:
            rows = center_arr
        elif center_count == 1:
            rows = np.repeat(center_arr, n, axis=0)
        else:
            raise ValueError(
                f"center 列表的长度是 {center_count}，与 Rotor 数量 {n} 不一致"
            )
        total_center = rows.sum(axis=0)
    elif center_arr is not None:
        total_center = center_arr
    else:
        total_center = np.zeros(dim)

    # ---- 构造 ----
    if dim == 2:
        if is_batch:
            rotors = [
                Rotor2D(radii[k], freqs[k], phases[k])
                for k in range(n)
            ]
            return RotorComposition(
                rotors,
                center=(float(total_center[0]), float(total_center[1])),
            )
        return Rotor2D(
            radii[0], freqs[0], phases[0],
            center=(float(total_center[0]), float(total_center[1])),
        )

    # dim == 3
    if plane_batch:
        specs = _broadcast(plane_spec, n, "plane")
    elif plane_spec is None:
        specs = ["xy"] * n
    else:
        specs = [plane_spec] * n

    bases = [_basis_from_plane(spec) for spec in specs]

    if is_batch:
        rotors = [
            Rotor3D(radii[k], freqs[k], phases[k], bases[k][0], bases[k][1])
            for k in range(n)
        ]
        return Rotor3DComposition(rotors, center=total_center)
    e1, e2 = bases[0]
    return Rotor3D(
        radii[0], freqs[0], phases[0], e1, e2,
        center=total_center,
    )


# ============================================================
# 显式 2D / 3D 变体
# ============================================================

def rotor2d(
    radius,
    frequency=1.0,
    phase=0.0,
    center=None,
):
    """rotor() 的 2D 显式版本：参数含义相同，但不会推断为 3D。"""
    return rotor(radius, frequency, phase, center, dim=2)


def rotor3d(
    radius,
    frequency=1.0,
    phase=0.0,
    center=None,
    plane=None,
):
    """rotor() 的 3D 显式版本：默认旋转平面为 "xy"。"""
    return rotor(radius, frequency, phase, center, plane=plane, dim=3)


# ============================================================
# 频谱 → Rotor
# ============================================================

def rotor_from_spectrum(
    spectrum,
    *,
    dim: Optional[int] = None,
    plane=None,
    center=None,
):
    """
    从频率谱构造 Rotor 组合，与 Composition.spectrum() 互为逆操作。

    参数:
        spectrum: 可迭代的 [(ω, r, φ), ...]，即 (频率, 半径, 相位)
                  —— 注意顺序与 rotor() 的 (r, ω, φ) 不同
        dim / plane / center: 与 rotor() 相同

    示例:
        >>> curve = rotor([3, 1], [1, 7])
        >>> rebuilt = rotor_from_spectrum(curve.spectrum())
        >>> np.allclose(curve(t), rebuilt(t))
        True
    """
    rows = list(spectrum)
    if not rows:
        raise ValueError("spectrum 不能为空")
    if any(len(row) != 3 for row in rows):
        raise ValueError("spectrum 的每一项必须是 (ω, r, φ)")

    freqs = [row[0] for row in rows]
    radii = [row[1] for row in rows]
    phases = [row[2] for row in rows]
    return rotor(radii, freqs, phases, center, plane=plane, dim=dim)