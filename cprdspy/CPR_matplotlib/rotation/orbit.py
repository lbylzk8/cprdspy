"""P2：把一片花瓣绕花心旋转成一圈（旋转群 ``Z_N``）。

这一步是纯粹的矩阵运算：``P_i = R(i·2π/N + θ0) · P``。因为 :class:`Shape`
已经把花心放在原点，旋转中心**固定为原点**，没有隐式平移，也不会出现
"绕原点转但图形偏在一边"的错位。
"""

from __future__ import annotations

import numpy as np

from .points import rotation_matrix
from .shape import as_shape

__all__ = ["shape_orbit"]


def shape_orbit(shape, N=6, *, rotation=0.0, use_degree=True, closed=True):
    """把一片花瓣绕原点均布旋转 ``N`` 份。

    参数:
        shape: :class:`Shape`，或任意点集（会自动包装成 Shape）。
        N (int): 每圈瓣数，``>= 1``。
        rotation (float): 整体起始角（第一片的位置）。
        use_degree (bool): ``rotation`` 是否为角度制，默认 ``True``。
        closed (bool): 只在 ``shape`` 是裸点集时生效——``False`` 表示把它当成
            开放曲线（旋转出来是风车/扇面）。传 :class:`Shape` 时以 Shape 自己的
            ``closed`` 为准。

    返回:
        numpy.ndarray, shape ``(N, K, 2)``: 第 ``i`` 份是转过
        ``rotation + i·2π/N`` 的花瓣点集。

    说明:
        ``N·(2π/N) = 2π``，所以轨道天然闭合、不重不漏；``N=1`` 就是恒等。
        第 ``i`` 份与第 ``0`` 份满足 ``out[i] == R(i·2π/N)·out[0]``。
    """
    sh = as_shape(shape, closed=closed)
    N = int(N)
    if N < 1:
        raise ValueError(f"N 必须是正整数，收到 N={N}")
    theta0 = np.deg2rad(rotation) if use_degree else float(rotation)
    step = 2.0 * np.pi / N
    out = np.empty((N, len(sh.pts), 2), dtype=float)
    for i in range(N):
        out[i] = sh.pts @ rotation_matrix(theta0 + i * step).T
    return out
