"""test_bridge.py —— 两个模块互转 + 判据统一的回归测试。

覆盖：
    1. rotor → motion → rotor 的双向往返（2D / 3D / 中心合并）
    2. 椭圆原子 = 两个反向圆转子（含半轴恒等式、退化线段）
    3. 不支持的情形（n > 3、d > 1）必须显式报错
    4. rotor 的 is_closed / period 已委托 motion.analysis（π 与 2π 不再判错）
    5. rational_rank 与 closure_period 判据一致；closure_dimension 的维数语义
    6. decompose / complexity 的 tol 模式改成增量累加后结果不变
    7. torus_knot 的 (p, q) 改为关键字参数
"""

import unittest

import numpy as np

from cprdspy.motion import (
    MotionComposition,
    MotionRotor,
    circle,
    closure_dimension,
    complexity,
    decompose,
    decomposition_error,
    epitrochoid,
    from_complex,
    gallery,
    lima_con,
    lissajous,
    rational_rank,
    rose,
    to_motion,
    to_rotor,
    torus,
    torus_knot,
    trefoil,
)
from cprdspy.motion.analysis import closure_period
from cprdspy.rotor.rotor2d import Rotor2D, RotorComposition
from cprdspy.rotor.rotor3d import Rotor3D, Rotor3DComposition


T = np.linspace(0.0, 7.0, 241)


class TestToMotion(unittest.TestCase):
    def test_single_rotor_2d(self):
        r = Rotor2D(2.5, 3.0, 0.7)
        comp = to_motion(r)
        self.assertEqual(comp.dim, 2)
        self.assertEqual(comp.param_dim, 1)
        z = comp.evaluate(T)
        np.testing.assert_allclose(z[:, 0] + 1j * z[:, 1], r.evaluate(T), atol=1e-14)

    def test_phase_becomes_initial_conditions(self):
        """u = R(0)，v = Ṙ(0)/ω：相位不是形状，被商成初值。"""
        r = Rotor2D(2.0, 1.5, 0.9)
        atom = to_motion(r).rotors[0]
        np.testing.assert_allclose(atom.u, [2.0 * np.cos(0.9), 2.0 * np.sin(0.9)], atol=1e-14)
        # v = ω 方向的速度（除以 ω），即切向 90°
        self.assertAlmostEqual(float(np.dot(atom.u, atom.v)), 0.0, places=12)
        self.assertAlmostEqual(float(np.linalg.norm(atom.v)), 2.0, places=12)

    def test_center_merges_into_offset(self):
        r = Rotor2D(1.0, 1.0, 0.0, center=(3.0, -1.0))
        comp = to_motion(r + Rotor2D(1.0, 2.0, 0.0, center=(0.5, 2.0)))
        np.testing.assert_allclose(comp.offset, [3.5, 1.0], atol=1e-14)

    def test_3d_rotor(self):
        r = Rotor3D(1.8, -2.0, 0.35, [0.0, 0.0, 1.0], [1.0, 0.0, 0.0])
        comp = to_motion(r)
        self.assertEqual(comp.dim, 3)
        self.assertEqual(comp.param_dim, 1)
        np.testing.assert_allclose(comp.evaluate(T), r.evaluate(T), atol=1e-14)


class TestToRotor(unittest.TestCase):
    def test_2d_roundtrip_preserves_value(self):
        rc = Rotor2D(3.0, 2.0, 0.4) + Rotor2D(1.0, -5.0, 1.1) + Rotor2D(0.7, 11.0, -0.9)
        back = to_rotor(to_motion(rc))
        self.assertEqual(len(back), 3)
        np.testing.assert_allclose(back.evaluate(T), rc.evaluate(T), atol=1e-12)

    def test_2d_roundtrip_preserves_period_and_closure(self):
        rc = Rotor2D(2.0, 3.0, 0.0) + Rotor2D(1.0, 7.0, 0.0) + Rotor2D(0.4, 11.0, 0.0)
        back = to_rotor(to_motion(rc))
        self.assertEqual(back.is_closed(), rc.is_closed())
        self.assertAlmostEqual(back.period(), rc.period(), places=12)

    def test_3d_roundtrip(self):
        r3 = Rotor3D(2.0, 1.0, 0.3) + Rotor3D(1.5, 3.0, -0.7, [0.0, 1.0, 0.0], [0.0, 0.0, 1.0])
        back = to_rotor(to_motion(r3))
        np.testing.assert_allclose(back.evaluate(T), r3.evaluate(T), atol=1e-12)

    def test_ellipse_splits_into_two_counter_rotating_circles(self):
        C, D = 2.0 + 0.3j, 0.2 - 0.1j
        ell = from_complex(C, D, 1.0)
        rs = to_rotor(ell)
        self.assertEqual(len(rs), 2)
        freqs = sorted(r.frequency for r in rs)
        self.assertEqual(freqs, [-1.0, 1.0])
        radii = sorted(r.radius for r in rs)
        # a = |C| + |D|，b = ||C| - |D||
        self.assertAlmostEqual(sum(radii), abs(C) + abs(D), places=12)
        self.assertAlmostEqual(radii[1] - radii[0], abs(C) - abs(D), places=12)
        z = sum(r.evaluate(T) for r in rs)
        target = np.asarray(ell(T))
        np.testing.assert_allclose(z.real, target[:, 0], atol=1e-12)
        np.testing.assert_allclose(z.imag, target[:, 1], atol=1e-12)

    def test_circle_needs_one_rotor(self):
        self.assertEqual(len(to_rotor(to_motion(circle(2.0, phase=0.6)))), 1)

    def test_segment_is_degenerate_ellipse(self):
        """v = 0 的原子是线段：两个等半径反向圆，相位差 π。"""
        seg = MotionComposition([MotionRotor(np.array([0.0, 1.5]), np.zeros(2), 1.0)])
        rs = to_rotor(seg)
        self.assertEqual(len(rs), 2)
        np.testing.assert_allclose([r.radius for r in rs], [0.75, 0.75], atol=1e-12)
        z = sum(r.evaluate(T) for r in rs)
        target = np.asarray(seg.evaluate(T))
        np.testing.assert_allclose(np.column_stack([z.real, z.imag]), target, atol=1e-12)

    def test_rejects_high_dimension(self):
        comp = MotionComposition([MotionRotor(np.ones(5), np.zeros(5), 1.0)])
        with self.assertRaises(ValueError):
            to_rotor(comp)

    def test_rejects_multiparam(self):
        comp = MotionComposition([MotionRotor(np.array([1.0, 0.0]), np.zeros(2), (1.0, 2.0))])
        with self.assertRaises(ValueError):
            to_rotor(comp)


class TestClosureDelegation(unittest.TestCase):
    def test_pi_and_two_pi(self):
        """旧版把 π 与 2π 的周期算错；现在两个函数一致。"""
        comp = Rotor2D(1.0, np.pi) + Rotor2D(1.0, 2 * np.pi)
        self.assertTrue(comp.is_closed())
        self.assertAlmostEqual(comp.period(), 2.0, places=12)

    def test_relative_tolerance_case(self):
        """7000.0000001：相对误差 1.4e-11，旧版绝对阈值会拒绝。"""
        comp = Rotor2D(1.0, 7000.0000001) + Rotor2D(1.0, 1.0)
        self.assertTrue(comp.is_closed())

    def test_irrational_ratio_stays_open(self):
        comp = Rotor2D(1.0, 1.0) + Rotor2D(1.0, np.sqrt(2.0))
        self.assertFalse(comp.is_closed())
        self.assertIsNone(comp.period())

    def test_3d_composition_delegates_too(self):
        comp = Rotor3D(1.0, np.pi) + Rotor3D(1.0, 2 * np.pi) + Rotor3D(1.0, 4 * np.pi)
        self.assertTrue(comp.is_closed())
        self.assertAlmostEqual(comp.period(), 2.0, places=12)


class TestFrequencyRanks(unittest.TestCase):
    def test_rational_rank_matches_closure_period(self):
        for freqs in ([np.pi, 2 * np.pi], [1.0, 2.0, 3.0], [1.0, 0.5]):
            self.assertEqual(rational_rank(freqs), 1)
            self.assertIsNotNone(closure_period(freqs))

    def test_rational_rank_none_when_not_commensurable(self):
        self.assertIsNone(rational_rank([1.0, np.sqrt(2.0)]))
        self.assertIsNone(closure_period([1.0, np.sqrt(2.0)]))

    def test_closure_dimension_curve_vs_dense(self):
        self.assertEqual(closure_dimension([1.0, 2.0, 3.0]), 1)     # 共度：闭曲线
        self.assertEqual(closure_dimension([1.0, np.sqrt(2.0)]), 2)  # 稠密于 T²

    def test_closure_dimension_surface(self):
        W = np.array([[2.0, 0.0], [2.0, 3.0], [2.0, -3.0], [0.0, 3.0]])
        self.assertEqual(closure_dimension(W), 2)  # 环面曲面：二维

    def test_closure_dimension_zero_for_stationary(self):
        self.assertEqual(closure_dimension([0.0, 0.0]), 0)


class TestIncrementalTruncation(unittest.TestCase):
    """tol 模式从 O(K²M) 改为增量累加后，结果必须逐项等价。"""

    def setUp(self):
        self.comp = torus_knot(3.0, 1.0, p=2, q=5)
        M = 128
        self.samples = np.asarray(self.comp(np.arange(M) * 2 * np.pi / M))

    def test_decompose_tol_same_as_bruteforce(self):
        full = decompose(self.samples)
        errs = []
        for n in range(1, len(full) + 1):
            part = MotionComposition(full.rotors[:n], full.offset)
            errs.append(decomposition_error(part, self.samples))
        # 取一个落在中间的容差，强制发生截断
        tol = 0.5 * (max(errs) + min(errs))
        want = next(n for n, e in enumerate(errs, start=1) if e <= tol)
        self.assertEqual(len(decompose(self.samples, tol=tol)), want)

    def test_complexity_equals_count_from_decompose(self):
        got = decompose(self.samples, tol=1e-6)
        self.assertEqual(complexity(self.samples, 1e-6), len(got))


class TestTorusKnotSignature(unittest.TestCase):
    def test_pq_is_keyword_only(self):
        with self.assertRaises(TypeError):
            torus_knot(3.0, 1.0, 2, 3)

    def test_p_equals_q_rejected(self):
        with self.assertRaises(ValueError):
            torus_knot(R=3.0, r=1.0, p=2, q=2)

    def test_knot_matches_surface_diagonal(self):
        knot = torus_knot(R=3.0, r=1.0, p=2, q=3)
        surf = torus(3.0, 1.0, 2, 3)
        t = np.linspace(0.0, 2 * np.pi, 37)
        tt = np.column_stack([t, t])
        np.testing.assert_allclose(knot(t), surf(tt), atol=1e-12)

    def test_knot_has_four_atoms(self):
        self.assertEqual(len(torus_knot(R=3.0, r=1.0, p=2, q=3)), 4)


if __name__ == "__main__":
    unittest.main()


class TestGallery(unittest.TestCase):
    """"花 = 两个圆"：整张表都是 2~3 个原子。"""

    def test_rose_is_two_circles(self):
        t = np.linspace(0.0, 2 * np.pi, 200)
        for k in (3, 4, 5):
            comp = rose(k)
            self.assertEqual(len(comp), 2)
            got = np.asarray(comp(t))
            target = np.cos(k * t) * np.exp(1j * t)
            np.testing.assert_allclose(
                got[:, 0] + 1j * got[:, 1], target, atol=1e-13
            )

    def test_rose_closure_period_parity(self):
        self.assertAlmostEqual(rose(3).period(), np.pi, places=12)   # k 奇
        self.assertAlmostEqual(rose(4).period(), 2 * np.pi, places=12)  # k 偶

    def test_rose_decomposes_back_to_two_atoms(self):
        M = 256
        tt = np.arange(M) * 2 * np.pi / M
        for k, want in ((3, [2.0, 4.0]), (4, [3.0, 5.0])):
            dec = decompose(np.cos(k * tt) * np.exp(1j * tt))
            self.assertEqual(sorted(abs(r.frequency) for r in dec.rotors), want)
            self.assertLess(decomposition_error(dec, np.cos(k * tt) * np.exp(1j * tt)), 1e-12)

    def test_limacon_and_cardioid(self):
        t = np.linspace(0.0, 2 * np.pi, 200)
        for a, b in ((1.0, 0.6), (1.0, 1.0)):
            comp = lima_con(a, b)
            self.assertEqual(len(comp), 2)
            got = np.asarray(comp(t))
            target = (a + b * np.cos(t)) * np.exp(1j * t)
            np.testing.assert_allclose(got[:, 0] + 1j * got[:, 1], target, atol=1e-13)

    def test_epitrochoid_two_atoms(self):
        R, r, d = 3.0, 1.0, 0.9
        t = np.linspace(0.0, 2 * np.pi, 400)
        comp = epitrochoid(R, r, d)
        self.assertEqual(len(comp), 2)
        got = np.asarray(comp(t))
        target = (R - r) * np.exp(1j * t) + d * np.exp(-1j * ((R - r) / r) * t)
        np.testing.assert_allclose(got[:, 0] + 1j * got[:, 1], target, atol=1e-13)

    def test_lissajous_is_two_segments(self):
        comp = lissajous(1.0, 1.0, 3, 2)
        self.assertEqual(len(comp), 2)
        for atom in comp.rotors:
            # 线段原子：u、v 共线（其一可能为 0），故 u·v 与 |u×v| 都为 0
            self.assertAlmostEqual(float(np.dot(atom.u, atom.v)), 0.0, places=12)
            u2, v2 = float(atom.u @ atom.u), float(atom.v @ atom.v)
            self.assertAlmostEqual(u2 * v2 - float(np.dot(atom.u, atom.v)) ** 2, 0.0, places=12)

    def test_trefoil_three_atoms(self):
        t = np.linspace(0.0, 2 * np.pi, 256)
        comp = trefoil(1.0)
        self.assertEqual(len(comp), 3)
        got = np.asarray(comp(t))
        target = np.column_stack([
            np.sin(t) + 2 * np.sin(2 * t),
            np.cos(t) - 2 * np.cos(2 * t),
            -np.sin(3 * t),
        ])
        np.testing.assert_allclose(got, target, atol=1e-13)

    def test_gallery_all_closed_and_small(self):
        for name, comp in gallery().items():
            self.assertTrue(comp.is_closed(), name)
            self.assertLessEqual(len(comp), 3, name)
            self.assertIsNotNone(comp.period(), name)
