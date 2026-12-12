"""椭圆花瓣 oval_petal 的几何回归测试。

一片椭圆花瓣是两个椭圆

    (x/a)² + (y - d/2)²/b² = 1      （上椭圆，中心 (0, +d/2)）
    (x/a)² + (y + d/2)²/b² = 1      （下椭圆，中心 (0, -d/2)）

的公共部分（透镜形）。两椭圆只在 y = 0 上相交，交点为 x = ±x0，x0 = a·sin β，
其中椭圆参数角必须满足

    b·cos β = d / 2      即      β = arccos(d / (2b))

旧实现用 tan β = (b/a)·√(4a²−d²)/d，只有当 a = b 时才等价于上式；a ≠ b 时两段弧
到不了 y = 0，花瓣尖端会留缝（a=3, b=1, d=1.8 时缝宽约 0.43，是瓣长的 14%）。
本文件把"闭合"与"落点"钉成断言，防止再次漂移。
"""

import importlib
import unittest

import matplotlib

matplotlib.use("Agg")  # 无头后端，测试时不弹窗
import matplotlib.pyplot as plt
import numpy as np

from cprdspy.CPR_matplotlib.Flowers.flower import (
    oval_flower,
    oval_flower_c,
    oval_flowers,
    oval_flowers_a,
    oval_flowers_c,
    oval_petal,
    oval_petal_a,
    oval_petal_beta,
    oval_petal_c,
    oval_petal_fill,
)
from cprdspy.CPR_matplotlib.Flowers.flowers_reg import (
    oval_flowers_a_reg,
    oval_flowers_c_reg,
    oval_flowers_reg,
    oval_reg_ratio,
    oval_reg_ratio_c,
)
from cprdspy.CPR_matplotlib.Flowers.flowers_rot import oval_flowers_c_rot
from cprdspy.CPR_matplotlib.Flowers.flower_fill import (
    oval_flowers_a_fill,
    oval_flowers_a_reg_fill,
    oval_flowers_c_fill,
    oval_flowers_c_reg_fill,
    oval_flowers_c_rot_fill,
    oval_flowers_fill,
    oval_flowers_reg_fill,
)

# 注意：CPR_plotly1.Flowers 包里导出了一个同名的 flower 函数，会遮住同名模块，
# 所以这里按模块路径取，而不是 from ... import flower。
plotly_flower = importlib.import_module("cprdspy.CPR_plotly1.Flowers.flower")
cn_flower = importlib.import_module("cprdspy.CPR_cn.花")
cn_oval_petal = cn_flower.椭圆花瓣

# (a, b, d)：覆盖 a<b、a=b、接近退化 d→2b、以及 d=0
CASES = [
    (2.0, 1.0, 0.5),
    (1.0, 2.0, 0.5),
    (3.0, 1.0, 1.8),
    (2.0, 0.7, 1.3),
    (1.0, 1.0, 1.9),
    (2.0, 1.0, 0.0),
]


def _arc_endpoints(x, y):
    return np.array([[x[0], y[0]], [x[-1], y[-1]]])


class TestOvalPetalBeta(unittest.TestCase):
    def test_beta_satisfies_definition(self):
        for b, d in [(1.0, 0.5), (2.0, 0.5), (1.0, 0.0), (0.7, 1.3), (1.0, 1.999)]:
            beta = oval_petal_beta(b, d)
            self.assertAlmostEqual(b * np.cos(beta), d / 2.0, places=12)
            self.assertAlmostEqual(beta, np.arccos(min(1.0, d / (2.0 * b))), places=14)

    def test_beta_is_independent_of_a(self):
        # β 只由 b、d 决定；a 只拉伸 x 方向
        self.assertAlmostEqual(oval_petal_beta(1.0, 0.6), oval_petal_beta(1.0, 0.6), places=15)
        # 旧公式的错误来源：把 a 写进了反正切，这里确认新实现与 a 无关
        beta = oval_petal_beta(1.0, 0.6)
        x0_small_a = 1.0 * np.sin(beta)   # 交点横向位置随 a 线性变化
        x0_large_a = 5.0 * np.sin(beta)
        self.assertAlmostEqual(x0_large_a / x0_small_a, 5.0, places=12)

    def test_invalid_d_raises(self):
        for bad in (2.5, 3.0):  # 2b = 2
            with self.assertRaises(ValueError):
                oval_petal_beta(1.0, bad)
        with self.assertRaises(ValueError):
            oval_petal_beta(0.0, 0.1)  # b 必须 > 0
        with self.assertRaises(ValueError):
            oval_petal_beta(1.0, float("nan"))

    def test_degenerate_d_equals_two_b(self):
        beta = oval_petal_beta(1.0, 2.0)  # d = 2b 恰好是允许的边界
        self.assertAlmostEqual(beta, 0.0, places=12)


class TestOvalPetalGeometry(unittest.TestCase):
    def test_arcs_meet_at_lens_vertices(self):
        for a, b, d in CASES:
            beta = oval_petal_beta(b, d)
            x1, y1, x2, y2 = oval_petal(a=a, b=b, d=d, plot=False)
            p1 = _arc_endpoints(x1, y1)
            p2 = _arc_endpoints(x2, y2)
            # y 必须落在 0 上（这正是旧实现失败的地方）
            np.testing.assert_allclose(p1[:, 1], 0.0, atol=1e-12)
            np.testing.assert_allclose(p2[:, 1], 0.0, atol=1e-12)
            # 交点横坐标 = ±a·sin β
            np.testing.assert_allclose(p1[0, 0], a * np.sin(beta), atol=1e-12)
            np.testing.assert_allclose(p1[1, 0], -a * np.sin(beta), atol=1e-12)
            # 两段弧首尾相接：弧1 的起点 = 弧2 的终点，弧1 的终点 = 弧2 的起点
            np.testing.assert_allclose(p1[0], p2[1], atol=1e-12)
            np.testing.assert_allclose(p1[1], p2[0], atol=1e-12)

    def test_arcs_lie_on_their_own_ellipse(self):
        a, b, d = 3.0, 1.0, 1.8
        x1, y1, x2, y2 = oval_petal(a=a, b=b, d=d, plot=False)
        # 弧1 的圆心是 (0, -d/2)，弧2 的圆心是 (0, +d/2)
        np.testing.assert_allclose((x1 / a) ** 2 + ((y1 + d / 2) / b) ** 2, 1.0, atol=1e-9)
        np.testing.assert_allclose((x2 / a) ** 2 + ((y2 - d / 2) / b) ** 2, 1.0, atol=1e-9)

    def test_closure_under_rotation(self):
        for a, b, d in [(3.0, 1.0, 1.8), (1.0, 2.0, 0.5)]:
            for rot in (0, 30, 137.5, 200, 359):
                for rot_by_center in (True, False):
                    x1, y1, x2, y2 = oval_petal(
                        a=a, b=b, d=d, rotation=rot, rot_by_center=rot_by_center,
                        use_degree=True, plot=False,
                    )
                    p1 = _arc_endpoints(x1, y1)
                    p2 = _arc_endpoints(x2, y2)
                    # 旋转是等距变换：闭合性必须保持
                    np.testing.assert_allclose(p1[0], p2[1], atol=1e-12)
                    np.testing.assert_allclose(p1[1], p2[0], atol=1e-12)
                    # rot_by_center=True 时整个花瓣绕原点转，瓣尖到原点距离 = a·sin β；
                    # rot_by_center=False 时花瓣先平移 (a, 0) 再转，两个瓣尖距离是 a(1 ∓ sin β)
                    beta = oval_petal_beta(b, d)
                    tip = a * np.sin(beta)
                    expect = np.array([tip, tip]) if rot_by_center else np.array([a - tip, a + tip])
                    np.testing.assert_allclose(
                        np.sort(np.linalg.norm(p1, axis=1)), np.sort(expect), atol=1e-12
                    )

    def test_d_zero_yields_full_ellipse(self):
        a, b = 2.0, 1.0
        x1, y1, x2, y2 = oval_petal(a=a, b=b, d=0.0, plot=False)
        for x, y in ((x1, y1), (x2, y2)):
            np.testing.assert_allclose((x / a) ** 2 + (y / b) ** 2, 1.0, atol=1e-12)
        # 两段半弧拼成完整椭圆：x 的并集覆盖 [-a, a]
        self.assertAlmostEqual(np.max(np.r_[x1, x2]), a, places=9)
        self.assertAlmostEqual(np.min(np.r_[x1, x2]), -a, places=9)

    def test_oval_petal_a_passes_consistent_angles(self):
        """oval_petal_a 不给 plot 开关，用记录器检查它传给 oval_arc 的角度。"""
        import importlib

        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        for use_degree in (True, False):
            for a, b, d in CASES:
                calls = []
                original = flower_mod.oval_arc
                flower_mod.oval_arc = lambda *args, **kw: calls.append((args, kw))
                try:
                    oval_petal_a(a, b, d, use_degree=use_degree)
                finally:
                    flower_mod.oval_arc = original
                self.assertEqual(len(calls), 2)
                beta = oval_petal_beta(b, d)
                for args, kw in calls:
                    angle1, angle2 = args[2], args[3]
                    self.assertEqual(kw["use_degree"], use_degree)
                    if use_degree:  # 角度制：弧的半张角应等于 deg(β)
                        half = (angle2 - angle1) / 2.0
                        self.assertAlmostEqual(half, np.rad2deg(beta), places=9)
                    else:
                        half = (angle2 - angle1) / 2.0
                        self.assertAlmostEqual(half, beta, places=9)

    def test_flower_ring_draws_two_arcs_per_petal(self):
        fig, ax = plt.subplots()
        try:
            for i in range(12):
                oval_petal(2.0, 1.0, 0.5, i * 30, ax=ax)
            self.assertEqual(len(ax.lines), 24)
        finally:
            plt.close(fig)

    def test_oval_flower_runs(self):
        fig = plt.figure()
        try:
            oval_flower(a=2.0, b=1.0, d=0.5, n=12)
            self.assertEqual(len(plt.gca().lines), 24)
        finally:
            plt.close(fig)

    def test_fill_polygon_is_closed(self):
        fig, ax = plt.subplots()
        try:
            x1, y1, x2, y2 = oval_petal_fill(a=3.0, b=1.0, d=1.8, ax=ax, plot=False)
            poly = np.column_stack([np.r_[x1, x2], np.r_[y1, y2]])
            np.testing.assert_allclose(poly[0], poly[-1], atol=1e-12)
        finally:
            plt.close(fig)


class TestBackendsAgree(unittest.TestCase):
    """三套实现（matplotlib / plotly1 / 中文接口）必须给出同一片花瓣。"""

    def test_backends_agree(self):
        for a, b, d in CASES:
            for rot in (0, 45, 137.5):
                x1, y1, x2, y2 = oval_petal(a=a, b=b, d=d, rotation=rot, plot=False)
                px1, py1, px2, py2 = plotly_flower.oval_petal(
                    a=a, b=b, d=d, rotation=rot, plot=False
                )
                cx1, cy1, cx2, cy2 = cn_oval_petal(a=a, b=b, d=d, 旋转=rot, 绘图=False)
                for got, ref in (
                    (px1, x1), (py1, y1), (px2, x2), (py2, y2),
                    (cx1, x1), (cy1, y1), (cx2, x2), (cy2, y2),
                ):
                    np.testing.assert_allclose(got, ref, atol=1e-12)

    def test_backends_agree_on_beta(self):
        self.assertAlmostEqual(plotly_flower.oval_petal_beta(1.0, 0.6), oval_petal_beta(1.0, 0.6), places=15)

    def test_backends_reject_out_of_range_d(self):
        for call in (
            lambda: plotly_flower.oval_petal(a=2.0, b=1.0, d=2.5, plot=False),
            lambda: cn_oval_petal(a=2.0, b=1.0, d=2.5, 绘图=False),
        ):
            with self.assertRaises(ValueError):
                call()


class TestOvalFlowers(unittest.TestCase):
    """椭圆多层花 oval_flowers / oval_flowers_reg 的几何回归测试。

    "规整" ratio 的定义（与 flowers_reg 同一思想）：第 j 层一片花瓣的瓣尖，
    在绕原点转 δ = π/N 后，恰好落在第 j+1 层相邻花瓣的下边界弧上。
    """

    def _assert_tip_on_arc(self, a, b, d, N, rot_by_center):
        rho = oval_reg_ratio(a, b, d, N, rot_by_center=rot_by_center)
        self.assertGreater(rho, 1.0, "ratio 应大于 1（外层更大）")

        beta = oval_petal_beta(b, d)
        x0 = a * np.sin(beta)
        delta = np.pi / N
        ca, sa = np.cos(delta), np.sin(delta)

        if rot_by_center:
            # 星形：小瓣尖 (x0,0) → 大瓣自身坐标系下 (x0/ρ)(cosδ, −sinδ)
            u = x0 / rho
            X, Y = u * ca, -u * sa
            cx = 0.0
        else:
            # 放射：小瓣尖 (a+x0,0)，大瓣下弧中心在 (a, d/2)
            u = (a + x0) / rho
            X, Y = u * ca, -u * sa
            cx = a

        # 1) 点在大瓣下半椭圆上
        cos_t = (X - cx) / a
        sin_t = (Y - d / 2) / b
        e = cos_t ** 2 + sin_t ** 2
        self.assertAlmostEqual(e, 1.0, places=12, msg=f"参数 {a,b,d,N,rot_by_center}")

        # 2) 点确实落在"下弧"那一段（不是椭圆延长线）
        self.assertLessEqual(abs(cos_t), np.sin(beta) + 1e-12)
        self.assertGreaterEqual(sin_t, -1.0 - 1e-12)
        self.assertLessEqual(sin_t, -np.cos(beta) + 1e-12)

    def test_tip_on_arc_star(self):
        for a, b, d, N in [
            (2.0, 1.0, 0.5, 6),
            (2.0, 1.0, 0.2, 8),
            (2.0, 1.2, 0.8, 10),
            (3.0, 1.15, 1.4, 6),
            (2.0, 1.0, 0.05, 5),
        ]:
            self._assert_tip_on_arc(a, b, d, N, rot_by_center=True)

    def test_tip_on_arc_radial(self):
        for a, b, d, N in [
            (2.0, 1.0, 0.5, 6),
            (2.0, 1.0, 0.2, 8),
            (2.0, 1.2, 0.8, 10),
            (2.0, 1.0, 0.05, 5),
        ]:
            self._assert_tip_on_arc(a, b, d, N, rot_by_center=False)

    def test_reg_ratio_tends_to_one(self):
        # N → ∞（δ → 0）时两层重合，ratio → 1；两层都不该爆掉
        for rot in (True, False):
            rho = oval_reg_ratio(2.0, 1.0, 0.5, 2000, rot_by_center=rot)
            self.assertGreater(rho, 1.0)
            self.assertLess(rho, 1.01)

    def test_star_ratio_is_one_for_circles(self):
        # a = b 且 d = 0：星形花瓣就是一个整圆，缩放比必须为 1
        self.assertAlmostEqual(
            oval_reg_ratio(2.0, 2.0, 0.0, 8, rot_by_center=True), 1.0, places=12
        )

    def test_radial_without_solution_raises(self):
        # 花瓣太胖（d 接近 2b）时放射模式没有"瓣尖落弧"的解
        with self.assertRaises(ValueError):
            oval_reg_ratio(3.0, 1.15, 1.4, 10, rot_by_center=False)

    def test_draws_m_times_n_petals(self):
        fig, ax = plt.subplots()
        try:
            oval_flowers(a=2.0, b=1.0, d=0.5, ratio=1.3, M=3, N=6, ax=ax)
            self.assertEqual(len(ax.lines), 3 * 6 * 2)
        finally:
            plt.close(fig)

    def test_layer_scale_and_phase(self):
        """第 j 层：a、b、d 同乘 ratio**(j-1)，相位多 (j-1)·π/N。"""
        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        calls = []
        original = flower_mod.oval_petal
        flower_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers(
                a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=4,
                rotation=10, use_degree=True,
            )
        finally:
            flower_mod.oval_petal = original

        self.assertEqual(len(calls), 8)
        rot0 = np.deg2rad(10.0)
        for k, (_, kw) in enumerate(calls):
            j, i = divmod(k, 4)  # j 为层号（0 起），i 为层内序号
            s = 1.5 ** j
            self.assertAlmostEqual(kw["a"], 2.0 * s, places=12)
            self.assertAlmostEqual(kw["b"], 1.0 * s, places=12)
            self.assertAlmostEqual(kw["d"], 0.5 * s, places=12)
            self.assertAlmostEqual(
                kw["rotation"], rot0 + i * 2 * np.pi / 4 + j * np.pi / 4, places=12
            )

    def test_reg_draws_and_uses_reg_ratio(self):
        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        calls = []
        original = flower_mod.oval_petal
        flower_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_reg(a=2.0, b=1.0, d=0.5, M=2, N=6)
        finally:
            flower_mod.oval_petal = original

        self.assertEqual(len(calls), 12)
        rho = oval_reg_ratio(2.0, 1.0, 0.5, 6, rot_by_center=True)
        layer2 = [kw for _, kw in calls[6:]]
        for kw in layer2:
            self.assertAlmostEqual(kw["a"], 2.0 * rho, places=12)

    def test_flowers_a_is_radial_and_scales_like_oval_flowers(self):
        """oval_flowers_a ≡ oval_flowers(rot_by_center=False)：层缩放与相位同构。"""
        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        calls = []
        original = flower_mod.oval_petal
        flower_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_a(a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=4)
        finally:
            flower_mod.oval_petal = original

        self.assertEqual(len(calls), 8)
        for k, (_, kw) in enumerate(calls):
            j, i = divmod(k, 4)
            self.assertIs(kw["rot_by_center"], False)
            self.assertAlmostEqual(kw["a"], 2.0 * 1.5 ** j, places=12)
            self.assertAlmostEqual(
                kw["rotation"], i * 2 * np.pi / 4 + j * np.pi / 4, places=12
            )

    def test_flowers_a_reg_uses_radial_ratio(self):
        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        calls = []
        original = flower_mod.oval_petal
        flower_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_a_reg(a=2.0, b=1.0, d=0.5, M=2, N=6)
        finally:
            flower_mod.oval_petal = original

        self.assertEqual(len(calls), 12)
        rho = oval_reg_ratio(2.0, 1.0, 0.5, 6, rot_by_center=False)
        for _, kw in calls:
            self.assertIs(kw["rot_by_center"], False)
        for _, kw in calls[6:]:
            self.assertAlmostEqual(kw["a"], 2.0 * rho, places=12)

    def test_flowers_a_draws_m_times_n_petals(self):
        fig, ax = plt.subplots()
        try:
            oval_flowers_a(a=2.0, b=1.0, d=0.5, ratio=1.3, M=3, N=6, ax=ax)
            self.assertEqual(len(ax.lines), 3 * 6 * 2)
        finally:
            plt.close(fig)

    def test_flowers_a_reg_without_solution_raises(self):
        # 放射模式无解参数（与 oval_reg_ratio 的存在条件一致）
        with self.assertRaises(ValueError):
            oval_flowers_a_reg(a=3.0, b=1.15, d=1.4, M=2, N=10)

    def test_validation(self):
        with self.assertRaises(ValueError):
            oval_flowers(ratio=0)
        with self.assertRaises(ValueError):
            oval_flowers(b=1.0, d=2.5)  # d > 2b
        with self.assertRaises(ValueError):
            oval_flowers(M=0)
        with self.assertRaises(ValueError):
            oval_reg_ratio(N=1)
        # N=2 放射模式：相邻层错开 90°，瓣尖落不到上一层弧上（根为负）
        with self.assertRaises(ValueError):
            oval_reg_ratio(a=2.0, b=1.0, d=0.5, N=2, rot_by_center=False)


class TestOvalFlowersCenter(unittest.TestCase):
    """中心汇聚模式（_c）回归测试。

    问题：放射模式（_a）把支撑椭圆中心放在 (a, ∓d/2)，内瓣尖落在 a−x0，
    当 x0 = a·sinβ < a 时中心留洞 a−x0（a=1,b=1,d=1.53 时洞半径 0.3562）。
    _c 模式把中心放在 (x0, ∓d/2)：内瓣尖在 0、外瓣尖在 2x0，所有层汇聚原点。
    """

    def test_petal_c_tips_are_origin_and_twice_x0(self):
        for a, b, d in CASES:
            beta = oval_petal_beta(b, d)
            x0 = a * np.sin(beta)
            x1, y1, x2, y2 = oval_petal_c(a=a, b=b, d=d, plot=False)
            p1 = _arc_endpoints(x1, y1)
            p2 = _arc_endpoints(x2, y2)
            np.testing.assert_allclose(p1[:, 1], 0.0, atol=1e-12)
            np.testing.assert_allclose(p2[:, 1], 0.0, atol=1e-12)
            # 两段弧首尾相接于原点与外瓣尖
            np.testing.assert_allclose(p1[0], [2 * x0, 0.0], atol=1e-12)
            np.testing.assert_allclose(p1[1], [0.0, 0.0], atol=1e-12)
            np.testing.assert_allclose(p1[0], p2[1], atol=1e-12)
            np.testing.assert_allclose(p1[1], p2[0], atol=1e-12)

    def test_petal_c_arcs_lie_on_shifted_ellipses(self):
        a, b, d = 3.0, 1.0, 1.8
        beta = oval_petal_beta(b, d)
        x0 = a * np.sin(beta)
        x1, y1, x2, y2 = oval_petal_c(a=a, b=b, d=d, plot=False)
        np.testing.assert_allclose(
            ((x1 - x0) / a) ** 2 + ((y1 + d / 2) / b) ** 2, 1.0, atol=1e-9
        )
        np.testing.assert_allclose(
            ((x2 - x0) / a) ** 2 + ((y2 - d / 2) / b) ** 2, 1.0, atol=1e-9
        )

    def test_petal_c_closure_under_rotation(self):
        for a, b, d in [(1.0, 1.0, 1.53), (1.0, 2.0, 2.0), (3.0, 1.0, 1.8)]:
            for rot in (0, 30, 137.5, 200, 359):
                x1, y1, x2, y2 = oval_petal_c(
                    a=a, b=b, d=d, rotation=rot, use_degree=True, plot=False
                )
                p1 = _arc_endpoints(x1, y1)
                p2 = _arc_endpoints(x2, y2)
                np.testing.assert_allclose(p1[0], p2[1], atol=1e-12)
                np.testing.assert_allclose(p1[1], p2[0], atol=1e-12)
                # 内尖始终在原点，外尖在 2x0
                x0 = a * np.sin(oval_petal_beta(b, d))
                np.testing.assert_allclose(
                    np.sort(np.linalg.norm(p1, axis=1)),
                    np.sort(np.array([0.0, 2 * x0])),
                    atol=1e-12,
                )

    def _assert_tip_on_arc_c(self, a, b, d, N):
        rho = oval_reg_ratio_c(a, b, d, N)
        self.assertGreater(rho, 1.0, "ratio 应大于 1（外层更大）")

        beta = oval_petal_beta(b, d)
        x0 = a * np.sin(beta)
        delta = np.pi / N
        ca, sa = np.cos(delta), np.sin(delta)

        # 小层外瓣尖 (2x0, 0) → 大层自身坐标系下 (2x0/ρ)(cosδ, −sinδ)
        u = 2.0 * x0 / rho
        X, Y = u * ca, -u * sa

        cos_t = (X - x0) / a
        sin_t = (Y - d / 2) / b
        e = cos_t ** 2 + sin_t ** 2
        self.assertAlmostEqual(e, 1.0, places=12, msg=f"参数 {a,b,d,N}")

        # 点落在"下弧"那一段（不是椭圆延长线）
        self.assertLessEqual(abs(cos_t), np.sin(beta) + 1e-12)
        self.assertGreaterEqual(sin_t, -1.0 - 1e-12)
        self.assertLessEqual(sin_t, -np.cos(beta) + 1e-12)

    def test_tip_on_arc_center(self):
        for a, b, d, N in [
            (2.0, 1.0, 0.5, 6),
            (2.0, 1.0, 0.2, 8),
            (2.0, 1.2, 0.8, 10),
            (2.0, 1.0, 0.05, 5),
            (1.0, 1.0, 1.53, 12),
            (1.0, 2.0, 2.0, 12),
        ]:
            self._assert_tip_on_arc_c(a, b, d, N)

    def test_user_cases_ratios(self):
        # 用户报告的两个参数（N=12）：中心模式 ratio 有闭式值，且都在 1 附近
        self.assertAlmostEqual(oval_reg_ratio_c(1.0, 1.0, 1.53, 12), 1.518620893, places=8)
        self.assertAlmostEqual(oval_reg_ratio_c(1.0, 2.0, 2.0, 12), 1.065695228, places=8)

    def test_center_ratio_tends_to_one(self):
        rho = oval_reg_ratio_c(1.0, 1.0, 1.53, 2000)
        self.assertGreater(rho, 1.0)
        self.assertLess(rho, 1.01)

    def test_center_without_solution_raises(self):
        # tan(π/N) ≥ (b/a)·tanβ：层内瓣数太少，外瓣尖落不到相邻花瓣弧上
        with self.assertRaises(ValueError):
            oval_reg_ratio_c(a=3.0, b=1.0, d=0.5, N=3)
        with self.assertRaises(ValueError):
            oval_reg_ratio_c(a=2.0, b=1.0, d=0.5, N=1)
        with self.assertRaises(ValueError):
            oval_reg_ratio_c(a=2.0, b=1.0, d=2.5, N=8)  # d > 2b
        with self.assertRaises(ValueError):
            oval_flowers_c_reg(a=3.0, b=1.0, d=0.5, M=2, N=3)

    def test_flowers_c_scale_and_phase(self):
        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        calls = []
        original = flower_mod.oval_petal
        flower_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_c(
                a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=4,
                rotation=10, use_degree=True,
            )
        finally:
            flower_mod.oval_petal = original

        self.assertEqual(len(calls), 8)
        rot0 = np.deg2rad(10.0)
        for k, (_, kw) in enumerate(calls):
            j, i = divmod(k, 4)
            s = 1.5 ** j
            self.assertEqual(kw["rot_by_center"], "center")
            self.assertAlmostEqual(kw["a"], 2.0 * s, places=12)
            self.assertAlmostEqual(kw["b"], 1.0 * s, places=12)
            self.assertAlmostEqual(kw["d"], 0.5 * s, places=12)
            self.assertAlmostEqual(
                kw["rotation"], rot0 + i * 2 * np.pi / 4 + j * np.pi / 4, places=12
            )

    def test_flowers_c_reg_uses_center_ratio(self):
        flower_mod = importlib.import_module("cprdspy.CPR_matplotlib.Flowers.flower")
        calls = []
        original = flower_mod.oval_petal
        flower_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_c_reg(a=1.0, b=1.0, d=1.53, M=2, N=12)
        finally:
            flower_mod.oval_petal = original

        self.assertEqual(len(calls), 24)
        rho = oval_reg_ratio_c(1.0, 1.0, 1.53, 12)
        for _, kw in calls:
            self.assertEqual(kw["rot_by_center"], "center")
        for _, kw in calls[12:]:
            self.assertAlmostEqual(kw["a"], rho, places=12)

    def test_flowers_c_draws_m_times_n_petals(self):
        fig, ax = plt.subplots()
        try:
            oval_flowers_c(a=2.0, b=1.0, d=0.5, ratio=1.3, M=3, N=6, ax=ax)
            self.assertEqual(len(ax.lines), 3 * 6 * 2)
        finally:
            plt.close(fig)

    def test_flower_c_runs(self):
        fig = plt.figure()
        try:
            oval_flower_c(a=2.0, b=1.0, d=0.5, n=8)
            self.assertEqual(len(plt.gca().lines), 16)
        finally:
            plt.close(fig)

    def test_flowers_c_rot_angle_formula(self):
        rot_mod = importlib.import_module(
            "cprdspy.CPR_matplotlib.Flowers.flowers_rot"
        )
        calls = []
        original = rot_mod.oval_petal
        rot_mod.oval_petal = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_c_rot(
                a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=4,
                theta=np.pi / 8, rotation=np.pi / 20,
            )
        finally:
            rot_mod.oval_petal = original

        self.assertEqual(len(calls), 8)
        # oval_flowers_c_rot 按 j = 1…M 顺序绘制（同 flowers_rot）
        expected = [
            np.pi / 20 + i * 2 * np.pi / 4 + j * np.pi / 8
            for j in (1, 2)
            for i in range(4)
        ]
        for (_, kw), exp in zip(calls, expected):
            self.assertEqual(kw["rot_by_center"], "center")
            self.assertAlmostEqual(kw["rotation"], exp, places=12)

    def test_center_fill_draws_polygons_and_edges(self):
        fig, ax = plt.subplots()
        try:
            oval_flowers_c_fill(a=1.0, b=1.0, d=1.53, ratio=1.5, M=2, N=4, ax=ax)
            self.assertEqual(len(ax.patches), 2 * 4)
            self.assertEqual(len(ax.lines), 2 * 4 * 2)
        finally:
            plt.close(fig)

    def test_center_fill_and_reg_fill_use_center_mode(self):
        fill_mod = importlib.import_module(
            "cprdspy.CPR_matplotlib.Flowers.flower_fill"
        )
        calls = []
        original = fill_mod.oval_petal_fill
        fill_mod.oval_petal_fill = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_c_fill(a=1.0, b=1.0, d=1.53, ratio=1.5, M=2, N=3)
        finally:
            fill_mod.oval_petal_fill = original
        self.assertEqual(len(calls), 6)
        self.assertTrue(all(kw["rot_by_center"] == "center" for _, kw in calls))

        calls.clear()
        fill_mod.oval_petal_fill = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_c_reg_fill(a=1.0, b=1.0, d=1.53, M=2, N=12)
        finally:
            fill_mod.oval_petal_fill = original
        rho = oval_reg_ratio_c(1.0, 1.0, 1.53, 12)
        self.assertEqual(len(calls), 24)
        for _, kw in calls[:12]:  # 外层先画
            self.assertAlmostEqual(kw["a"], rho, places=12)
            self.assertEqual(kw["rot_by_center"], "center")

    def test_center_rot_fill_angle_formula(self):
        fill_mod = importlib.import_module(
            "cprdspy.CPR_matplotlib.Flowers.flower_fill"
        )
        calls = []
        original = fill_mod.oval_petal_fill
        fill_mod.oval_petal_fill = lambda *args, **kw: calls.append((args, kw))
        try:
            oval_flowers_c_rot_fill(
                a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=4,
                theta=np.pi / 8, rotation=np.pi / 20,
            )
        finally:
            fill_mod.oval_petal_fill = original

        self.assertEqual(len(calls), 8)
        # large_first：先画外层 k=1，再画内层 k=0
        expected = [
            np.pi / 20 + i * 2 * np.pi / 4 + (k + 1) * np.pi / 8
            for k in (1, 0)
            for i in range(4)
        ]
        for (_, kw), exp in zip(calls, expected):
            self.assertEqual(kw["rot_by_center"], "center")
            self.assertAlmostEqual(kw["rotation"], exp, places=12)


class TestOvalFlowersFill(unittest.TestCase):
    """椭圆多层花填充版：配色矩阵、大花瓣先画、两种模式与自动 ratio。"""

    def _patch(self):
        fill_mod = importlib.import_module(
            "cprdspy.CPR_matplotlib.Flowers.flower_fill"
        )
        calls = []
        original = fill_mod.oval_petal_fill
        fill_mod.oval_petal_fill = lambda *args, **kw: calls.append((args, kw))
        return fill_mod, calls, original

    def test_fill_draws_polygons_and_edges(self):
        fig, ax = plt.subplots()
        try:
            oval_flowers_fill(a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=4, ax=ax)
            self.assertEqual(len(ax.patches), 2 * 4)      # 每片一次 Polygon 填充
            self.assertEqual(len(ax.lines), 2 * 4 * 2)    # 每片两条弧
        finally:
            plt.close(fig)

    def test_fill_per_layer_colors_and_large_first(self):
        fill_mod, calls, original = self._patch()
        try:
            oval_flowers_fill(
                a=2.0, b=1.0, d=0.5, ratio=2.0, M=2, N=3,
                colors=["r", "g"], fill_colors=["#111111", "#222222"],
            )
        finally:
            fill_mod.oval_petal_fill = original

        self.assertEqual(len(calls), 6)
        # ratio=2：先画外层（a=4），再画内层（a=2）
        self.assertEqual([kw["a"] for _, kw in calls], [4.0] * 3 + [2.0] * 3)
        self.assertEqual([kw["color"] for _, kw in calls], ["g"] * 3 + ["r"] * 3)
        self.assertEqual(
            [kw["fill_color"] for _, kw in calls],
            ["#222222"] * 3 + ["#111111"] * 3,
        )

    def test_fill_a_is_radial(self):
        fill_mod, calls, original = self._patch()
        try:
            oval_flowers_a_fill(a=2.0, b=1.0, d=0.5, ratio=1.5, M=2, N=3)
        finally:
            fill_mod.oval_petal_fill = original

        self.assertEqual(len(calls), 6)
        self.assertTrue(all(kw["rot_by_center"] is False for _, kw in calls))

    def test_reg_fill_uses_star_ratio(self):
        fill_mod, calls, original = self._patch()
        try:
            oval_flowers_reg_fill(a=2.0, b=1.0, d=0.5, M=2, N=6)
        finally:
            fill_mod.oval_petal_fill = original

        rho = oval_reg_ratio(2.0, 1.0, 0.5, 6, rot_by_center=True)
        self.assertTrue(all(kw["rot_by_center"] is True for _, kw in calls))
        for _, kw in calls[:6]:   # 外层先画
            self.assertAlmostEqual(kw["a"], 2.0 * rho, places=12)
        for _, kw in calls[6:]:
            self.assertAlmostEqual(kw["a"], 2.0, places=12)

    def test_a_reg_fill_uses_radial_ratio(self):
        fill_mod, calls, original = self._patch()
        try:
            oval_flowers_a_reg_fill(a=2.0, b=1.0, d=0.5, M=2, N=6)
        finally:
            fill_mod.oval_petal_fill = original

        rho = oval_reg_ratio(2.0, 1.0, 0.5, 6, rot_by_center=False)
        self.assertTrue(all(kw["rot_by_center"] is False for _, kw in calls))
        for _, kw in calls[:6]:
            self.assertAlmostEqual(kw["a"], 2.0 * rho, places=12)

    def test_a_reg_fill_without_solution_raises(self):
        with self.assertRaises(ValueError):
            oval_flowers_a_reg_fill(a=3.0, b=1.15, d=1.4, M=2, N=10)


if __name__ == "__main__":
    unittest.main()
