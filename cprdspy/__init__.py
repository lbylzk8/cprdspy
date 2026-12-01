"""
cprdspy - 一个用于绘制各种几何图形的Python库

这个库提供了绘制圆形、弧线、点阵、线条、螺旋线和花朵等几何图形的功能。
所有图形都使用Plotly绘制，支持交互式显示和自定义样式。

全局配置系统支持多种预定义主题和自定义样式，让你的图形更具个性化。
"""

# 导入全局配置
from .config import (
    Config,
    ConfigError,
    config,
    set_theme,
    get_available_themes,
    apply_config,
    reset_config,
)

# 导入各个模块的公开API
from .CPR_plotly.Circles.circle_config import (
    CircleConfig,
    CircleError,
    config as circle_config,
    circle,
    circle_from_point,
    concentric_circles,
    concentric_circles_geometric,
)

from .CPR_plotly.Arcs.arc_config import (
    ArcConfig,
    ArcError,
    config as arc_config,
    arc,
    arc_inverse,
    arc_degree,
    arc_degree_inverse,
)

from .CPR_plotly.Dots.dot_config import (
    DotConfig,
    DotError,
    config as dot_config,
    n_points,
    draw_points,
    n_points_array,
    n_points_array_inner,
    n_points_array_outer,
    n_points_array_rotate,
    n_points_array_inner_rotate,
    n_points_array_outer_rotate,
    draw_n_points_array,
    draw_n_points_array_inner,
    draw_n_points_array_outer,
    colorful_dots,
)

from .CPR_plotly.Lines.line_config import (
    LineConfig,
    LineError,
    config as line_config,
    n_points as line_n_points,
    draw_points as line_draw_points,
    connect_points,
    multi_polygon,
    metatron_cube,
    swastika,
    multi_swastika,
)

try:
    from .CPR_plotly.Spirals.spiral_config import (
        SpiralConfig,
        SpiralError,
        config as spiral_config,
        logSpiral,
        logSpiral_out,
        logSpiral_in,
        n_spiral,
        n_spiral_rotate,
        n_spiral_rotate_out,
        n_spiral_rotate_in,
        chrysanthemum_petal,
        chrysanthemum_by_petal,
        rodincoil,
        rodincoil_colorful,
    )
except ImportError:
    pass

try:
    from .CPR_plotly.Flowers.flower_config import (
        FlowerConfig,
        FlowerError,
        config as flower_config,
        n_flower_petal,
        n_flower_arc,
        n_flowers_flower_arc_with_field,
        one_flower_petal,
        one_flower_arc,
        one_flower_flower_arc_with_field,
        flowers_flower_by_petal,
        flowers_flower_by_arc,
        flowers_flower_by_flower_arc_with_field,
        flowers_flower_by_petal_multi,
        flower_by_petal_fill,
        n_lily_petal_fill,
    )
except ImportError:
    pass

try:
    from .CPR_plotly.Waves.wave_config import (
        WaveConfig,
        WaveError,
        config as wave_config,
        wave_circle_arithmetic,
        wave_circle_geometric,
        wave_circle_ari_o,
        wave_circle_ari_i,
        wave_circle_ari,
        wave_circle_pro_o,
        wave_circle_pro_i,
        wave_circle_pro,
    )
except ImportError:
    pass

from .CPR_matplotlib.Flowers.flower import (
    flower as flower_mpl,
    flowers as flowers_mpl,
    flower_petal as flower_petal_mpl,
    flower_petal_fill as flower_petal_fill_mpl,
    flower_fill as flower_fill_mpl,
    oval_petal as oval_petal_mpl,
    oval_petal_fill as oval_petal_fill_mpl,
    oval_petal_a as oval_petal_a_mpl,
    oval_flower as oval_flower_mpl,
    oval_flower_fill as oval_flower_fill_mpl,
    oval_flower_a as oval_flower_a_mpl,
    oval_flower_a_fill as oval_flower_a_fill_mpl,
)

# 花朵模块 — 任意宽度花瓣/花（matplotlib）
from .CPR_matplotlib.Flowers.flower_any import (
    resolve_petal_colors,
    resolve_fill_colors,
    large_first,
    petal_any as petal_any_mpl,
    petal_any_fill as petal_any_fill_mpl,
    flower_any as flower_any_mpl,
    flower_any_fill as flower_any_fill_mpl,
    flowers_any as flowers_any_mpl,
    flowers_any_fill as flowers_any_fill_mpl,
)

# 花朵模块 — 规整层间距版（matplotlib）
from .CPR_matplotlib.Flowers.flowers_reg import (
    flowers_reg as flowers_reg_mpl,
    flowers_any_reg as flowers_any_reg_mpl,
)

# 花朵模块 — 角度步长旋转版（matplotlib）
from .CPR_matplotlib.Flowers.flowers_rot import (
    flowers_rot as flowers_rot_mpl,
    flowers_any_rot as flowers_any_rot_mpl,
)

# 花朵模块 — 统一填充版（matplotlib）
from .CPR_matplotlib.Flowers.flower_fill import (
    flowers_fill as flowers_fill_mpl,
    flowers_reg_fill as flowers_reg_fill_mpl,
    flowers_any_reg_fill as flowers_any_reg_fill_mpl,
    flowers_rot_fill as flowers_rot_fill_mpl,
    flowers_any_rot_fill as flowers_any_rot_fill_mpl,
)
from .CPR_matplotlib.Waves.wave import (
    wave as wave_mpl,
    wave_fill as wave_fill_mpl,
    wave_wave as wave_wave_mpl,
    wave_wave_fill as wave_wave_fill_mpl,
    wave_ari as wave_ari_mpl,
    wave_ari_fill as wave_ari_fill_mpl,
    wave_geo as wave_geo_mpl,
    wave_geo_fill as wave_geo_fill_mpl,
)

from .CPR_matplotlib.Circles.circle import (
    circle as circle_mpl,
    circle_fill as circle_fill_mpl,
    draw_circle as draw_circle_mpl,
    circle_p as circle_p_mpl,
    ellipse as ellipse_mpl,
    ellipse_fill as ellipse_fill_mpl,
    concentric_circles as concentric_circles_mpl,
    concentric_circles_fill as concentric_circles_fill_mpl,
    concentric_ellipse as concentric_ellipse_mpl,
    concentric_ellipse_fill as concentric_ellipse_fill_mpl,
)

from .CPR_matplotlib.Arcs.arc import (
    arc_point as arc_point_mpl,
    arc_point_inverse as arc_point_inverse_mpl,
    arc as arc_mpl,
    arc_inverse as arc_inverse_mpl,
    arc_dot as arc_dot_mpl,
    arc_dot_inverse as arc_dot_inverse_mpl,
    oval_arc as oval_arc_mpl,
    arc_rotate as arc_rotate_mpl,
)

from .CPR_matplotlib.Spirals.spiral import (
    logSpiral as logSpiral_mpl,
    nSpiral as nSpiral_mpl,
    nSpirals as nSpirals_mpl,
    calla_petal as calla_petal_mpl,
    calla as calla_mpl,
)

from .CPR_matplotlib.Dots.dot import (
    Dots as Dots_mpl,
    n_dots as n_dots_mpl,
    draw_dots as draw_dots_mpl,
    n_dots_array as n_dots_array_mpl,
    draw_n_dots_array as draw_n_dots_array_mpl,
)

from .CPR_matplotlib.Lines.line import (
    Lines as Lines_mpl,
    connect as connect_mpl,
    connect_all as connect_all_mpl,
    multi_polygon as multi_polygon_mpl,
    metatron_cube as metatron_cube_mpl,
    krystal_cube as krystal_cube_mpl,
    swastika as swastika_mpl,
    swastika_lines as swastika_lines_mpl,
    draw_lines as draw_lines_mpl,
    draw_multi_polygon as draw_multi_polygon_mpl,
    draw_metatron_cube as draw_metatron_cube_mpl,
    draw_krystal_cube as draw_krystal_cube_mpl,
    draw_swastika as draw_swastika_mpl,
    draw_swastikas as draw_swastikas_mpl,
)

from .CPR_matplotlib.Stars.star import star as star_mpl, stars as stars_mpl

# Cycloid 模块 — 摆线 / 环面螺旋 / 傅里叶外摆线
from .CPR_matplotlib.Cycloid import (
    cycloid,
    trochoid,
    cycloid_ring,
    cycliod_ring,
    epicycloid,
    hypocycloid,
    torus,
    torus_helix,
    torus_knot,
    torus_knot_link_count,
    rodin_coil,
    sphere_cycloid,
    func,
    fourier,
    fourier_r,
    fourier_epicycles,
    fourier_copilot,
    fourier_3d,
    hyper_fourier,
    fourier_coefficients,
    fourier_reconstruct,
    curvature_torsion,
    plot_curvature,
)

# Rotor 模块 — CPR 内核（2D / 3D / Clifford）
try:
    from .rotor import (
        Rotor2D,
        RotorComposition,
        Rotor3D,
        Rotor3DComposition,
        rotor as make_rotor,
        rotor2d,
        rotor3d,
        rotor_from_spectrum,
        trace as rotor_trace,
        trace_nd as rotor_trace_nd,
        compute_velocity as rotor_velocity,
        compute_acceleration as rotor_acceleration,
        compute_curvature as rotor_curvature,
        compute_torsion as rotor_torsion,
        arc_length as rotor_arc_length,
        total_length as rotor_total_length,
        rotor_plot,
        rotor_plot_mpl,
        rotor_plot_plotly,
        rotor_plot_3d,
        rotor_plot_3d_mpl,
        rotor_plot_3d_plotly,
        plot_rotor_chain,
    )
except ImportError:
    pass

# nD 核心类（Clifford 代数，可选依赖 clifford）
try:
    from .rotor import RotorClifford, RotorCliffordComposition
except ImportError:
    pass

# motion 模块 — 运动内核（椭圆原子 + 闭式运动学 + 稀疏反编译）
try:
    from .motion import (
        MotionRotor,
        MotionComposition,
        Curve as MotionCurve,
        Arc as MotionArc,
        decompose as motion_decompose,
        decompose_manifold as motion_decompose_manifold,
        decomposition_error as motion_decomposition_error,
        complexity as motion_complexity,
        gallery as motion_gallery,
        snap as motion_snap,
        closure_period as motion_closure_period,
        period_lattice as motion_period_lattice,
        rational_rank as motion_rational_rank,
    )
except ImportError:
    pass

# motion_rotor 模块 — 统一运动内核（HybridAtom = ODE 解 + SO(n) 轨道）
try:
    from .motion_rotor import (
        HybridAtom,
        HarmonicAtom,
        HybridComposition,
        decompose as hybrid_decompose,
        decompose_fft as hybrid_decompose_fft,
        decompose_prony as hybrid_decompose_prony,
        gallery as hybrid_gallery,
        to_hybrid,
    )
except ImportError:
    pass

# 导出所有公开API
__all__ = [
    # 全局配置
    "Config",
    "ConfigError",
    "config",
    "set_theme",
    "get_available_themes",
    "apply_config",
    "reset_config",
    # 圆形模块
    "CircleConfig",
    "CircleError",
    "circle_config",
    "circle",
    "circle_from_point",
    "concentric_circles",
    "concentric_circles_geometric",
    # 弧线模块
    "ArcConfig",
    "ArcError",
    "arc_config",
    "arc",
    "arc_inverse",
    "arc_degree",
    "arc_degree_inverse",
    # 点阵模块
    "DotConfig",
    "DotError",
    "dot_config",
    "n_points",
    "draw_points",
    "n_points_array",
    "n_points_array_inner",
    "n_points_array_outer",
    "n_points_array_rotate",
    "n_points_array_inner_rotate",
    "n_points_array_outer_rotate",
    "draw_n_points_array",
    "draw_n_points_array_inner",
    "draw_n_points_array_outer",
    "colorful_dots",
    # 线条模块
    "LineConfig",
    "LineError",
    "line_config",
    "line_n_points",
    "line_draw_points",
    "connect_points",
    "multi_polygon",
    "metatron_cube",
    "swastika",
    "multi_swastika",
    # 螺旋线模块
    "SpiralConfig",
    "SpiralError",
    "spiral_config",
    "logSpiral",
    "logSpiral_out",
    "logSpiral_in",
    "n_spiral",
    "n_spiral_rotate",
    "n_spiral_rotate_out",
    "n_spiral_rotate_in",
    "chrysanthemum_petal",
    "chrysanthemum_by_petal",
    "rodincoil",
    "rodincoil_colorful",
    # 花朵模块
    "FlowerConfig",
    "FlowerError",
    "flower_config",
    "n_flower_petal",
    "n_flower_arc",
    "n_flowers_flower_arc_with_field",
    "one_flower_petal",
    "one_flower_arc",
    "one_flower_flower_arc_with_field",
    "flowers_flower_by_petal",
    "flowers_flower_by_arc",
    "flowers_flower_by_flower_arc_with_field",
    "flowers_flower_by_petal_multi",
    "flower_by_petal_fill",
    "n_lily_petal_fill",
    # 波形模块
    "WaveConfig",
    "WaveError",
    "wave_config",
    "wave_circle_arithmetic",
    "wave_circle_geometric",
    "wave_circle_ari_o",
    "wave_circle_ari_i",
    "wave_circle_ari",
    "wave_circle_pro_o",
    "wave_circle_pro_i",
    "wave_circle_pro",
    # matplotlib版本的函数
    # 圆形模块
    "circle_mpl",
    "circle_fill_mpl",
    "draw_circle_mpl",
    "circle_p_mpl",
    "ellipse_mpl",
    "ellipse_fill_mpl",
    "concentric_circles_mpl",
    "concentric_circles_fill_mpl",
    "concentric_ellipse_mpl",
    "concentric_ellipse_fill_mpl",
    # 弧线模块 (matplotlib)
    "arc_point_mpl",
    "arc_point_inverse_mpl",
    "arc_mpl",
    "arc_inverse_mpl",
    "arc_dot_mpl",
    "arc_dot_inverse_mpl",
    "oval_arc_mpl",
    "arc_rotate_mpl",
    # 螺旋线模块 (matplotlib)
    "logSpiral_mpl",
    "nSpiral_mpl",
    "nSpirals_mpl",
    "calla_petal_mpl",
    "calla_mpl",
    # 点阵模块 (matplotlib)
    "Dots_mpl",
    "n_dots_mpl",
    "draw_dots_mpl",
    "n_dots_array_mpl",
    "draw_n_dots_array_mpl",
    # 线条模块 (matplotlib)
    "Lines_mpl",
    "connect_mpl",
    "connect_all_mpl",
    "multi_polygon_mpl",
    "metatron_cube_mpl",
    "krystal_cube_mpl",
    "swastika_mpl",
    "swastika_lines_mpl",
    "draw_lines_mpl",
    "draw_multi_polygon_mpl",
    "draw_metatron_cube_mpl",
    "draw_krystal_cube_mpl",
    "draw_swastika_mpl",
    "draw_swastikas_mpl",
    # 花朵模块
    "flower_mpl",
    "flowers_mpl",
    "flower_petal_mpl",
    "flower_petal_fill_mpl",
    "flower_fill_mpl",
    "oval_petal_mpl",
    "oval_petal_fill_mpl",
    "oval_petal_a_mpl",
    "oval_flower_mpl",
    "oval_flower_fill_mpl",
    "oval_flower_a_mpl",
    "oval_flower_a_fill_mpl",
    # 花朵模块 — 任意宽度花瓣/花 (matplotlib)
    "resolve_petal_colors",
    "resolve_fill_colors",
    "large_first",
    "petal_any_mpl",
    "petal_any_fill_mpl",
    "flower_any_mpl",
    "flower_any_fill_mpl",
    "flowers_any_mpl",
    "flowers_any_fill_mpl",
    # 花朵模块 — 规整层间距版 (matplotlib)
    "flowers_reg_mpl",
    "flowers_any_reg_mpl",
    # 花朵模块 — 角度步长旋转版 (matplotlib)
    "flowers_rot_mpl",
    "flowers_any_rot_mpl",
    # 花朵模块 — 统一填充版 (matplotlib)
    "flowers_fill_mpl",
    "flowers_reg_fill_mpl",
    "flowers_any_reg_fill_mpl",
    "flowers_rot_fill_mpl",
    "flowers_any_rot_fill_mpl",
    # 星形模块 (matplotlib)
    "star_mpl",
    "stars_mpl",
    # Cycloid 模块 — 摆线 / 环面螺旋 / 傅里叶外摆线
    "cycloid",
    "trochoid",
    "cycloid_ring",
    "cycliod_ring",
    "epicycloid",
    "hypocycloid",
    "torus",
    "torus_helix",
    "torus_knot",
    "torus_knot_link_count",
    "rodin_coil",
    "sphere_cycloid",
    "func",
    "fourier",
    "fourier_r",
    "fourier_epicycles",
    "fourier_copilot",
    "fourier_3d",
    "hyper_fourier",
    "fourier_coefficients",
    "fourier_reconstruct",
    "curvature_torsion",
    "plot_curvature",
    # Rotor 模块 — 2D / 3D 核心类与工厂
    "Rotor2D",
    "RotorComposition",
    "Rotor3D",
    "Rotor3DComposition",
    "make_rotor",
    "rotor2d",
    "rotor3d",
    "rotor_from_spectrum",
    # Rotor 模块 — 采样与分析
    "rotor_trace",
    "rotor_trace_nd",
    "rotor_velocity",
    "rotor_acceleration",
    "rotor_curvature",
    "rotor_torsion",
    "rotor_arc_length",
    "rotor_total_length",
    # Rotor 模块 — 可视化
    "rotor_plot",
    "rotor_plot_mpl",
    "rotor_plot_plotly",
    "rotor_plot_3d",
    "rotor_plot_3d_mpl",
    "rotor_plot_3d_plotly",
    "plot_rotor_chain",
    # motion 模块 — 运动内核
    "MotionRotor",
    "MotionComposition",
    "MotionCurve",
    "MotionArc",
    "motion_decompose",
    "motion_decompose_manifold",
    "motion_decomposition_error",
    "motion_complexity",
    "motion_gallery",
    "motion_snap",
    "motion_closure_period",
    "motion_period_lattice",
    "motion_rational_rank",
    # motion_rotor 模块 — 统一运动内核
    "HybridAtom",
    "HarmonicAtom",
    "HybridComposition",
    "hybrid_decompose",
    "hybrid_decompose_fft",
    "hybrid_decompose_prony",
    "hybrid_gallery",
    "to_hybrid",
    # 波形模块 (matplotlib)
    "wave_mpl",
    "wave_fill_mpl",
    "wave_wave_mpl",
    "wave_wave_fill_mpl",
    "wave_ari_mpl",
    "wave_ari_fill_mpl",
    "wave_geo_mpl",
    "wave_geo_fill_mpl",
]

# Clifford 代数相关的 nD 核心类：仅在安装了可选依赖 clifford 时导出
if "RotorClifford" in globals():
    __all__ += ["RotorClifford", "RotorCliffordComposition"]

# 版本信息
__version__ = "0.3.5"
