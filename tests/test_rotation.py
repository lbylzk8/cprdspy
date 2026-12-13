"""rotation 包的几何回归测试。

三组断言，对应管线的三段：

1. 变换工具：旋转/镜像/缩放/平移的矩阵性质（正交、对合、面积比）；
2. Shape 规范化：闭合、逆时针、尖端在 +x、归一化后 ``r_tip == 1``；
3. 成花：轨道闭合、层缩放正确，以及最关键的——新的"射线求交"规整比值
   必须复现旧的椭圆闭式 ``oval_reg_ratio``（误差只来自点集离散化）。

第 3 条是这一层存在的意义：换任何花瓣都不需要重推公式，但数值必须和
``docs/flower-petal-mathematics.md`` §5.4 对得上。
"""

import unittest

import matplotlib

matplotlib.use("Agg")  # 无头后端，测试时不弹窗
import matplotlib.pyplot as plt
import numpy as np

from cprdspy.CPR_matplotlib.Flowers.flower import oval_petal_beta
from cprdspy.CPR_matplotlib.Flowers.flowers_reg import oval_reg_ratio, oval_reg_ratio_c
from cprdspy.CPR_matplotlib.rotation import (
    Shape,
    as_points,
    as_shape,
    boundary_radius,
    centroid,
    layer_scales,
    move_strokes,
    reflect_points,
    resample_points,
    rotate_points,
    rotation_matrix,
    scale_points,
    shape_flowers,
    shape_from_move,
    shape_orbit,
    shape_petal,
    shape_reflect,
    shape_reg_ratio,
    shape_rotate,
    shape_scale,
    shape_translate,
    signed_area,
    translate_points,
)


def circle_points(r=1.0, m=2000):
    """逆时针整圆点集。"""
    t = np.linspace(0.0, 2.0 * np.pi, m, endpoint=False)
    return np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)


def oval_polygon(a=2.0, b=1.0, d=0.5, m=1200):
    """椭圆花瓣（两个全等椭圆之交）的闭合边界，参数角截断见文档 §4.5。"""
    beta = oval_petal_beta(b, d)
    t_up = np.linspace(np.pi / 2 - beta, np.pi / 2 + beta, m)
    upper = np.stack([a * np.cos(t_up), b * np.sin(t_up) - d / 2], axis=-1)
    t_dn = np.linspace(3 * np.pi / 2 - beta, 3 * np.pi / 2 + beta, m)
    lower = np.stack([a * np.cos(t_dn), b * np.sin(t_dn) + d / 2], axis=-1)
    return np.vstack([upper, lower[::-1]])


class TestPointTransforms(unittest.TestCase):
    def test_as_points_accepts_common_forms(self):
        self.assertEqual(as_points([(0.0, 1.0), (2.0, 3.0)]).shape, (2, 2))
        np.testing.assert_allclose(as_points([1 + 2j, 3 - 4j]), [[1, 2], [3, -4]])
        np.testing.assert_allclose(as_points((1.0, 2.0)), [[1.0, 2.0]])

    def test_as_points_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            as_points(np.zeros((4, 3)))
        with self.assertRaises(ValueError):
            as_points(np.array([[0.0, np.nan]]))

    def test_translate(self):
        np.testing.assert_allclose(translate_points([(0.0, 0.0)], 2, -3), [[2, -3]])

    def test_rotate_quarter_turn(self):
        np.testing.assert_allclose(rotate_points([[1.0, 0.0]], 90, use_degree=True),
                                   [[0.0, 1.0]], atol=1e-12)
        # 弧度是默认约定：π/2 与 90° 等价
        np.testing.assert_allclose(rotate_points([[1.0, 0.0]], np.pi / 2), [[0.0, 1.0]],
                                   atol=1e-12)

    def test_rotate_zero_is_identity(self):
        p = circle_points(m=17)
        np.testing.assert_allclose(rotate_points(p, 0.0), p, atol=1e-15)

    def test_rotate_about_center_fixes_the_center(self):
        c = (3.0, -2.0)
        out = rotate_points([c], 1.234, center=c)
        np.testing.assert_allclose(out, [c], atol=1e-12)

    def test_rotation_matrix_is_orthonormal(self):
        for a in (0.0, 0.3, np.pi / 2, 2.71):
            m = rotation_matrix(a)
            np.testing.assert_allclose(m @ m.T, np.eye(2), atol=1e-15)
            self.assertAlmostEqual(np.linalg.det(m), 1.0, places=15)

    def test_reflect_axes(self):
        p = np.array([[2.0, 3.0]])
        np.testing.assert_allclose(reflect_points(p, "x"), [[2, -3]])
        np.testing.assert_allclose(reflect_points(p, "y"), [[-2, 3]])
        np.testing.assert_allclose(reflect_points(p, "origin"), [[-2, -3]])

    def test_reflect_is_involutive(self):
        p = circle_points(m=23)
        for axis in ("x", "y", "origin", 37.0):
            twice = reflect_points(reflect_points(p, axis, use_degree=True),
                                   axis, use_degree=True)
            np.testing.assert_allclose(twice, p, atol=1e-12)

    def test_reflect_about_diagonal_swaps_axes(self):
        # 关于 y = x 镜像：[[0,1],[1,0]]
        np.testing.assert_allclose(reflect_points([[1.0, 0.0]], 45.0, use_degree=True),
                                   [[0.0, 1.0]], atol=1e-12)

    def test_reflect_flips_orientation(self):
        p = circle_points(m=50)
        self.assertGreater(signed_area(p), 0.0)
        self.assertLess(signed_area(reflect_points(p, "x")), 0.0)

    def test_scale_area_ratio(self):
        p = circle_points(m=4000)
        out = scale_points(p, 2.0, 0.5)
        self.assertAlmostEqual(signed_area(out) / signed_area(p), 1.0, places=9)

    def test_scale_about_center(self):
        c = (1.0, 1.0)
        np.testing.assert_allclose(scale_points([c], 5.0, center=c), [c])

    def test_resample_uniform_arc_length(self):
        p = resample_points(circle_points(m=37), 500)
        step = np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1)
        self.assertLess(step.max() - step.min(), 1e-3)

    def test_signed_area_and_centroid_of_circle(self):
        p = circle_points(1.0, m=4000)
        self.assertAlmostEqual(signed_area(p), np.pi, places=3)
        np.testing.assert_allclose(centroid(p), [0.0, 0.0], atol=1e-3)


class TestShapePetal(unittest.TestCase):
    def test_from_callable_half_circle_symmetrizes_to_circle(self):
        # t ∈ [−π/2, π/2] 是右半圆（从 (0,−1) 到 (0,1)），关于弦（y 轴）镜像成整圆
        sh = shape_petal(
            lambda t: np.stack([np.cos(t), np.sin(t)], axis=-1),
            t_range=(-np.pi / 2, np.pi / 2), symmetrize=True, n=1000,
        )
        self.assertIsInstance(sh, Shape)
        self.assertGreater(signed_area(sh.pts), 0.0)          # 逆时针
        self.assertAlmostEqual(signed_area(sh.pts), np.pi, places=3)
        np.testing.assert_allclose(sh.tip, [1.0, 0.0], atol=1e-12)
        self.assertAlmostEqual(sh.r_tip, 1.0, places=12)

    def test_normalize_false_keeps_true_tip_radius(self):
        poly = oval_polygon()
        sh = shape_petal(poly, normalize=False)
        expected = np.linalg.norm(poly, axis=1).max()
        self.assertAlmostEqual(sh.r_tip, expected, places=6)

    def test_tip_is_aligned_to_positive_x(self):
        rot = rotate_points(oval_polygon(), 1.0)
        sh = shape_petal(rot)
        np.testing.assert_allclose(sh.tip, [1.0, 0.0], atol=1e-9)

    def test_center_bbox_moves_bbox_to_origin(self):
        sh = shape_petal(oval_polygon(), center="bbox", normalize=False)
        mid = 0.5 * (sh.pts.min(axis=0) + sh.pts.max(axis=0))
        # 定轴会把整体再转一下，包围盒中心仍在原点附近（形状对称时严格为 0）
        np.testing.assert_allclose(mid, [0.0, 0.0], atol=1e-6)

    def test_center_centroid(self):
        sh = shape_petal(oval_polygon(), center="centroid", normalize=False)
        np.testing.assert_allclose(centroid(sh.pts), [0.0, 0.0], atol=1e-6)

    def test_as_shape_is_loose_wrap(self):
        # 不做归一化：只补闭合/逆时针，尖端半径保持原样
        p = circle_points(2.5, m=200)
        sh = as_shape(p)
        self.assertAlmostEqual(sh.r_tip, 2.5, places=6)
        self.assertGreater(signed_area(sh.pts), 0.0)

    def test_is_idempotent_on_shape(self):
        sh = shape_petal(oval_polygon())
        self.assertIs(shape_petal(sh), sh)

    def test_rejects_degenerate_input(self):
        with self.assertRaises(ValueError):
            shape_petal([(0.0, 0.0), (1.0, 0.0)])


class TestShapeTransformTools(unittest.TestCase):
    def setUp(self):
        self.sh = shape_petal(oval_polygon(), n=600)

    def test_shape_tools_keep_type(self):
        for out in (
            shape_translate(self.sh, 1.0, 2.0),
            shape_rotate(self.sh, 30.0),
            shape_reflect(self.sh, "y"),
            shape_scale(self.sh, 2.0, 0.5),
        ):
            self.assertIsInstance(out, Shape)
            self.assertEqual(len(out.pts), len(self.sh.pts))

    def test_shape_tools_on_raw_points_return_points(self):
        p = circle_points(m=64)
        self.assertIsInstance(shape_rotate(p, 10.0), np.ndarray)
        self.assertEqual(shape_rotate(p, 10.0).shape, p.shape)

    def test_reflect_keeps_ccw_contract(self):
        out = shape_reflect(self.sh, "x")
        self.assertGreater(signed_area(out.pts), 0.0)
        self.assertAlmostEqual(abs(signed_area(out.pts)),
                               abs(signed_area(self.sh.pts)), places=9)

    def test_scale_updates_tip_radius(self):
        out = shape_scale(self.sh, 3.0)
        self.assertAlmostEqual(out.r_tip, 3.0 * self.sh.r_tip, places=12)

    def test_rotate_preserves_radius_and_area(self):
        out = shape_rotate(self.sh, 0.7)
        np.testing.assert_allclose(np.linalg.norm(out.pts, axis=1),
                                   np.linalg.norm(self.sh.pts, axis=1), atol=1e-12)
        self.assertAlmostEqual(signed_area(out.pts), signed_area(self.sh.pts), places=9)


class TestOrbit(unittest.TestCase):
    def test_group_closure(self):
        sh = shape_petal(oval_polygon(), n=300)
        out = shape_orbit(sh, N=6, rotation=17.0)
        self.assertEqual(out.shape, (6, 300, 2))
        step = 2.0 * np.pi / 6
        for i in range(6):
            np.testing.assert_allclose(
                out[i], rotate_points(out[0], i * step), atol=1e-12
            )

    def test_n1_is_identity(self):
        sh = shape_petal(oval_polygon(), n=120)
        np.testing.assert_allclose(shape_orbit(sh, N=1), sh.pts[None], atol=1e-15)

    def test_rejects_bad_n(self):
        with self.assertRaises(ValueError):
            shape_orbit(oval_polygon(), N=0)


class TestRegRatio(unittest.TestCase):
    def test_circle_gives_ratio_one(self):
        sh = shape_petal(circle_points(1.0, m=4000), n=4000)
        self.assertAlmostEqual(shape_reg_ratio(sh, N=6), 1.0, places=3)

    def test_scale_invariance(self):
        raw = shape_petal(oval_polygon(), normalize=False, n=2000)
        nrm = shape_petal(oval_polygon(), normalize=True, n=2000)
        self.assertAlmostEqual(shape_reg_ratio(raw, N=6),
                               shape_reg_ratio(nrm, N=6), places=9)

    def test_matches_closed_form_oval_ratio(self):
        """核心一致性：射线求交必须复现文档 §5.4 的椭圆闭式。"""
        a, b, d, N = 2.0, 1.0, 0.5, 6
        sh = shape_petal(oval_polygon(a, b, d), n=4000)
        got = shape_reg_ratio(sh, N)
        want = oval_reg_ratio(a=a, b=b, d=d, N=N)
        self.assertLess(abs(got - want), 1e-3, f"{got} vs {want}")
        # 也覆盖另一组文档数值
        a2, b2, d2, N2 = 2.0, 1.2, 0.8, 8
        got2 = shape_reg_ratio(shape_petal(oval_polygon(a2, b2, d2), n=4000), N2)
        want2 = oval_reg_ratio(a=a2, b=b2, d=d2, N=N2)
        self.assertLess(abs(got2 - want2), 1e-3, f"{got2} vs {want2}")

    def test_one_offset_reproduces_all_three_mounts(self):
        """星形 / 放射 / 中心汇聚，三种挂载由同一个 offset 旋钮复现。"""
        a, b, d, N = 2.0, 1.0, 0.5, 6
        sh = shape_petal(oval_polygon(a, b, d), n=4000)
        x0 = a * np.sin(oval_petal_beta(b, d))

        cases = [
            (0.0, oval_reg_ratio(a=a, b=b, d=d, N=N)),                       # 星形
            (a / x0, oval_reg_ratio(a=a, b=b, d=d, N=N, rot_by_center=False)),  # 放射
            (1.0, oval_reg_ratio_c(a, b, d, N)),                             # 中心汇聚
        ]
        for offset, want in cases:
            got = shape_reg_ratio(sh, N, offset=offset)
            self.assertLess(abs(got - want), 1e-3, f"offset={offset}: {got} vs {want}")

    def test_tip_lands_on_outer_boundary(self):
        N = 6
        sh = shape_petal(oval_polygon(), n=2000)
        ratio = shape_reg_ratio(sh, N)
        delta = np.pi / N
        outer = ratio * (sh.pts @ rotation_matrix(delta).T)   # 上一层相邻花瓣
        dist = np.min(np.linalg.norm(outer - sh.tip, axis=1))
        # 5e-3 是文档 §6 对同一条落弧检查使用的容差（离散化误差）
        self.assertLess(dist, 5e-3)

    def test_overlap_shrinks_ratio(self):
        sh = shape_petal(oval_polygon(), n=1000)
        base = shape_reg_ratio(sh, N=6)
        self.assertAlmostEqual(shape_reg_ratio(sh, 6, overlap=0.1), 0.9 * base, places=9)

    def test_boundary_radius_of_circle(self):
        p = circle_points(2.0, m=3600)
        for ang in (0.0, 0.4, np.pi, -1.1):
            self.assertAlmostEqual(boundary_radius(p, ang), 2.0, places=3)

    def test_ray_miss_raises(self):
        sh = shape_petal(circle_points(1.0, m=800), n=800)
        with self.assertRaises(ValueError):
            shape_reg_ratio(sh, N=8, offset=100.0)

    def test_n_below_two_raises(self):
        sh = shape_petal(oval_polygon(), n=200)
        with self.assertRaises(ValueError):
            shape_reg_ratio(sh, N=1)


class TestFlowers(unittest.TestCase):
    def tearDown(self):
        plt.close("all")

    def test_layer_scales(self):
        np.testing.assert_allclose(layer_scales(3, 2.0), [1.0, 2.0, 4.0])
        np.testing.assert_allclose(layer_scales(3, 2.0, geometry="lin"), [1.0, 2.0, 3.0])
        with self.assertRaises(ValueError):
            layer_scales(3, 1.3, geometry="nope")

    def test_tensor_shape_and_layer_scaling(self):
        N, M, ratio = 6, 3, 1.5
        sh = shape_petal(oval_polygon(), n=200)
        out = shape_flowers(sh, N=N, M=M, ratio=ratio, plot=False)
        self.assertEqual(out.shape, (M, N, 200, 2))
        r0 = np.linalg.norm(out[0, 0], axis=1).max()
        for j in range(M):
            rj = np.linalg.norm(out[j, 0], axis=1).max()
            self.assertAlmostEqual(rj / r0, ratio**j, places=9)

    def test_auto_ratio_matches_reg_ratio(self):
        sh = shape_petal(oval_polygon(), n=1000)
        ratio = shape_reg_ratio(sh, N=6)
        out = shape_flowers(sh, N=6, M=2, plot=False)
        r0 = np.linalg.norm(out[0, 0], axis=1).max()
        r1 = np.linalg.norm(out[1, 0], axis=1).max()
        self.assertAlmostEqual(r1 / r0, ratio, places=9)

    def test_plot_smoke_line_and_fill(self):
        sh = shape_petal(oval_polygon(), n=200)
        fig, axes = plt.subplots(1, 2)
        try:
            out_line = shape_flowers(sh, N=6, M=2, ax=axes[0])
            out_fill = shape_flowers(sh, N=6, M=2, fill=True, alpha=0.5, ax=axes[1])
            self.assertEqual(out_line.shape, out_fill.shape)
            self.assertEqual(len(axes[0].collections), 1)   # 一个集合对象画完整花
            self.assertEqual(len(axes[1].collections), 1)
        finally:
            plt.close(fig)

    def test_offset_pushes_petals_outward(self):
        sh = shape_petal(circle_points(0.2, m=200), n=200)
        inner = np.linalg.norm(shape_flowers(sh, N=6, M=1, offset=0.0, plot=False), axis=-1)
        outer = np.linalg.norm(shape_flowers(sh, N=6, M=1, offset=1.0, plot=False), axis=-1)
        self.assertGreater(outer.mean(), inner.mean())


class TestOpenCurve(unittest.TestCase):
    """不闭合曲线：旋转成风车/扇面，不能偷偷补弦。"""

    @staticmethod
    def spiral(t):
        r = 0.25 + 0.16 * t
        return np.stack([r * np.cos(t), r * np.sin(t)], axis=-1)

    def tearDown(self):
        plt.close("all")

    def test_petal_keeps_curve_open(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=400)
        self.assertFalse(sh.closed)
        self.assertEqual(len(sh.pts), 400)
        # 首尾不重合，说明没有被"隐式闭合"
        self.assertGreater(np.linalg.norm(sh.pts[0] - sh.pts[-1]), 1e-6)

    def test_open_tip_is_an_endpoint(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=400)
        # 尖端被转到 +x，且等于原来较远的那个端点（按半径归一化后 r=1）
        self.assertAlmostEqual(float(sh.tip[1]), 0.0, places=9)
        self.assertAlmostEqual(sh.r_tip, 1.0, places=12)

    def test_closed_flag_survives_transforms(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=200)
        for other in (
            shape_rotate(sh, 30),
            shape_reflect(sh, "x"),
            shape_scale(sh, 1.5, 0.5),
            shape_translate(sh, 0.1, 0.2),
        ):
            self.assertFalse(other.closed)
            self.assertEqual(len(other.pts), len(sh.pts))

    def test_orbit_of_open_curve(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=300)
        out = shape_orbit(sh, N=5)
        self.assertEqual(out.shape, (5, 300, 2))

    def test_draw_does_not_add_closing_segment(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=120)
        fig, ax = plt.subplots()
        try:
            shape_flowers(sh, N=4, M=1, ax=ax)
            coll = ax.collections[0]
            # 每段仍是 K 个点；闭合曲线会是 K+1
            self.assertEqual(coll.get_segments()[0].shape[0], len(sh.pts))
        finally:
            plt.close(fig)

    def test_closed_shape_still_gets_chord(self):
        sh = shape_petal(oval_polygon(), n=120)
        fig, ax = plt.subplots()
        try:
            shape_flowers(sh, N=4, M=1, ax=ax)
            self.assertEqual(ax.collections[0].get_segments()[0].shape[0], len(sh.pts) + 1)
        finally:
            plt.close(fig)

    def test_open_can_still_fill(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=120)
        fig, ax = plt.subplots()
        try:
            shape_flowers(sh, N=6, M=2, fill=True, alpha=0.4, ax=ax)
            self.assertEqual(len(ax.collections), 1)
        finally:
            plt.close(fig)

    def test_symmetrize_conflicts_with_open(self):
        with self.assertRaises(ValueError):
            shape_petal(self.spiral, t_range=(0.0, 3.5),
                        symmetrize=True, closed=False)

    def test_as_shape_accepts_open_segment(self):
        sh = as_shape([(0.0, 0.0), (1.0, 1.0)], closed=False)
        self.assertFalse(sh.closed)
        self.assertEqual(len(sh.pts), 2)
        with self.assertRaises(ValueError):
            as_shape([(0.0, 0.0), (1.0, 1.0)], closed=True)   # 闭合至少要 3 点

    def test_boundary_radius_on_open_polyline(self):
        pts = [(0.0, 1.0), (2.0, 0.0), (1.0, -2.0)]
        r = boundary_radius(pts, np.pi / 2, closed=False)
        self.assertIsNotNone(r)
        self.assertAlmostEqual(r, 1.0, places=9)

    def test_single_layer_needs_no_reg_ratio(self):
        """M=1 没有"层间咬合"，不该因为射线打不到而报错。"""
        sh = shape_petal([(0.0, 0.0), (1.0, 0.05), (1.3, 0.2)], closed=False, n=200)
        with self.assertRaises(ValueError):
            shape_reg_ratio(sh, N=8)                 # 这条细线确实打不到
        out = shape_flowers(sh, N=8, M=1, plot=False)
        self.assertEqual(out.shape, (1, 8, 200, 2))

    def test_reg_ratio_on_open_curve(self):
        sh = shape_petal(self.spiral, t_range=(0.0, 3.5), closed=False, n=600)
        ratio = shape_reg_ratio(sh, N=6)
        self.assertGreater(ratio, 1.0)


class TestMoveBridge(unittest.TestCase):
    """rotation ↔ Move（海龟绘图）：把画出来的轨迹接成花瓣。"""

    def tearDown(self):
        plt.close("all")

    def test_strokes_use_math_coordinates(self):
        # fd(10); lt(90); fd(10) → (0,0) → (10,0) → (10,10)，y 向上
        def draw(m):
            m.forward(10)
            m.left(90)
            m.forward(10)

        strokes = move_strokes(draw)
        self.assertEqual(len(strokes), 1)
        pts = strokes[0]
        np.testing.assert_allclose(pts[0], [0.0, 0.0], atol=1e-9)
        np.testing.assert_allclose(pts[1], [10.0, 0.0], atol=1e-9)
        np.testing.assert_allclose(pts[-1], [10.0, 10.0], atol=1e-9)

    def test_penup_splits_strokes(self):
        def draw(m):
            m.forward(50)
            m.penup()
            m.goto(200, 200)
            m.pendown()
            m.forward(20)

        strokes = move_strokes(draw)
        self.assertEqual(len(strokes), 2)          # 抬笔跳出的那一段是空笔，被丢掉
        self.assertEqual([len(s) for s in strokes], [2, 2])

    def test_shape_from_move_normalizes(self):
        def draw(m):
            m.forward(100)
            m.left(90)
            m.circle(30, 160)
            m.forward(40)

        sh = shape_from_move(draw, n=200)
        self.assertIsInstance(sh, Shape)
        self.assertEqual(len(sh.pts), 200)
        self.assertAlmostEqual(sh.r_tip, 1.0, places=12)
        np.testing.assert_allclose(sh.tip, [1.0, 0.0], atol=1e-12)
        self.assertTrue(sh.closed)                 # 默认闭合

    def test_shape_from_move_can_stay_open(self):
        def draw(m):
            for _ in range(20):
                m.forward(8)
                m.left(25)

        sh = shape_from_move(draw, closed=False, n=100)
        self.assertFalse(sh.closed)

    def test_default_uses_longest_stroke(self):
        def draw(m):
            m.forward(10)                          # 短笔
            m.penup()
            m.goto(0, 300)
            m.pendown()
            for _ in range(5):                     # 长笔
                m.forward(10)
                m.left(30)

        strokes = move_strokes(draw)
        longest = max(strokes, key=len)
        sh = shape_from_move(draw, n=120, normalize=False)
        ref = float(np.linalg.norm(longest, axis=1).max())
        # 重采样到 120 点后可能错过原顶点，允许 1% 的离散化误差
        self.assertLess(abs(sh.r_tip - ref) / ref, 1e-2)
        self.assertGreater(sh.r_tip, 100.0)        # 不是那条 10 长的短笔
        # 显式指定第一笔也能用（它只有两点，必须 closed=False）
        self.assertIsInstance(shape_from_move(draw, stroke=0, n=60, closed=False), Shape)

    def test_empty_drawing_raises(self):
        with self.assertRaises(ValueError):
            move_strokes(lambda m: None)

    def test_works_with_multi_backend_move(self):
        """cprdspy.move 的三后端 Move 也能直接当画笔。"""
        import cprdspy.move as move_pkg

        def draw(m):
            for _ in range(8):
                m.forward(5)
                m.left(45)

        sh = shape_from_move(draw, n=80, move_class=move_pkg.Move)
        self.assertEqual(len(sh.pts), 80)
        self.assertAlmostEqual(sh.r_tip, 1.0, places=12)

    def test_no_figure_leak(self):
        before = len(plt.get_fignums())

        def draw(m):
            m.forward(10)
            m.left(90)
            m.forward(10)

        shape_from_move(draw, n=30)
        self.assertEqual(len(plt.get_fignums()), before)


class TestTopLevelAliases(unittest.TestCase):
    def test_mpl_aliases_point_to_same_objects(self):
        import cprdspy
        from cprdspy.CPR_matplotlib import rotation

        for base in ("shape_petal", "shape_orbit", "shape_flowers",
                     "shape_reg_ratio", "shape_rotate", "shape_reflect",
                     "shape_scale", "shape_translate"):
            self.assertIs(getattr(cprdspy, f"{base}_mpl"), getattr(rotation, base))


if __name__ == "__main__":
    unittest.main()
