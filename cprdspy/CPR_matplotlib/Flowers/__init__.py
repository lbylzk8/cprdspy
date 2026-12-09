"""Flowers 模块 — 花瓣与花朵。

公开 API:
    # 圆花瓣 / 圆花（flower.py）
    - flower_petal         单片圆花瓣
    - flower_petal_fill    单片圆花瓣（带填充）
    - flower               单层花朵
    - flower_fill          单层花朵（带填充）
    - flowers              多层花朵
    - rotate_point         点绕原点旋转（工具函数）
    - oval_petal_a         椭圆花瓣（简化版）
    - oval_petal           椭圆花瓣（完整版，含样式）
    - oval_petal_fill      椭圆花瓣（带填充）
    - oval_flower          椭圆花瓣花朵
    - oval_flower_fill     椭圆花瓣花朵（带填充）
    - oval_flower_a        椭圆花瓣花朵（旋转模式 a）
    - oval_flower_a_fill   椭圆花瓣花朵（旋转模式 a，带填充）
    - oval_flowers         椭圆花瓣多层花（星形/放射，层间可交错）

    # 任意宽度花瓣 / 花（flower_any.py）
    - petal_any            单片任意宽度花瓣
    - petal_any_fill       单片任意宽度花瓣（带填充）
    - flower_any           单层任意宽度花
    - flower_any_fill      单层任意宽度花（带填充）
    - flowers_any          多层任意宽度花
    - flowers_any_fill     多层任意宽度花（带填充，逐层逐瓣配色）

    # 规整层间距版（flowers_reg.py）
    - flowers_reg          多层花，层间缩放比自动取 cos(pi/n)/cos(pi/n+pi/N)
    - flowers_any_reg      任意宽度多层花，层间缩放比自动计算
    - oval_flowers_reg     椭圆多层花，层间缩放比自动计算（瓣尖落在上一层的弧上）
    - oval_reg_ratio       椭圆多层花的规整层间比公式（星形/放射两种模式）

    # 按角度步长旋转版（flowers_rot.py）
    - flowers_rot          多层花，按任意角度步长 theta 排布
    - flowers_any_rot      任意宽度多层花，按任意角度步长旋转

    # 统一填充版（flower_fill.py，均支持逐层逐瓣配色、大花瓣先画）
    - flowers_fill
    - flowers_reg_fill
    - flowers_any_reg_fill
    - flowers_rot_fill
    - flowers_any_rot_fill

    # 颜色工具（供 *_fill 使用）
    - resolve_petal_colors 把颜色参数展开成 M×N 的逐层逐瓣颜色矩阵
    - resolve_fill_colors  解析逐层逐瓣填充色
    - large_first          按半径从大到小返回层索引
"""

from .flower import (
    flower_petal,
    flower_petal_fill,
    flower,
    flower_fill,
    flowers,
    rotate_point,
    oval_petal_a,
    oval_petal,
    oval_petal_fill,
    oval_flower,
    oval_flower_fill,
    oval_flower_a,
    oval_flower_a_fill,
    oval_flowers,
)
from .flower_any import (
    resolve_petal_colors,
    resolve_fill_colors,
    large_first,
    petal_any,
    petal_any_fill,
    flower_any,
    flower_any_fill,
    flowers_any,
    flowers_any_fill,
)
from .flowers_reg import flowers_reg, flowers_any_reg, oval_flowers_reg, oval_reg_ratio
from .flowers_rot import flowers_rot, flowers_any_rot
from .flower_fill import (
    flowers_fill,
    flowers_reg_fill,
    flowers_any_reg_fill,
    flowers_rot_fill,
    flowers_any_rot_fill,
)

__all__ = [
    # flower.py
    "flower_petal",
    "flower_petal_fill",
    "flower",
    "flower_fill",
    "flowers",
    "rotate_point",
    "oval_petal_a",
    "oval_petal",
    "oval_petal_fill",
    "oval_flower",
    "oval_flower_fill",
    "oval_flower_a",
    "oval_flower_a_fill",
    "oval_flowers",
    # flower_any.py
    "resolve_petal_colors",
    "resolve_fill_colors",
    "large_first",
    "petal_any",
    "petal_any_fill",
    "flower_any",
    "flower_any_fill",
    "flowers_any",
    "flowers_any_fill",
    # flowers_reg.py
    "flowers_reg",
    "flowers_any_reg",
    "oval_flowers_reg",
    "oval_reg_ratio",
    # flowers_rot.py
    "flowers_rot",
    "flowers_any_rot",
    # flower_fill.py
    "flowers_fill",
    "flowers_reg_fill",
    "flowers_any_reg_fill",
    "flowers_rot_fill",
    "flowers_any_rot_fill",
]
