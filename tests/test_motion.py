"""cprdspy.motion 的回归测试。

覆盖三条主线：
    1. 原子语义：圆是退化椭圆、椭圆 = 两个反向圆、线段退化、闭式导数/曲率；
    2. 多一维：环面 = 4 个多频原子，曲线 = 曲面对角切片，面积 = 4π²Rr；
    3. 反编译：FFT → 椭圆原子 → 在采样点重建（2D / 3D）。
"""

import unittest
from fractions import Fraction

import numpy as np

from cprdspy.rotor import Rotor2D
from cprdspy.motion import (
    Arc,
    Curve,
    MotionComposition,
    MotionRotor,
    circle,
    complexity,
    decompose,
    decomposition_error,
    ellipse,
    from_complex,
    period_lattice,
    rational_rank,
    snap,
    torus,
    torus_knot,
)


class TestAtom(unittest.TestCase):
    def test_circle_matches_legacy_rotor2d(self):
        for r, w, phi in [(3.0, 1.0, 0.0), (2.0, -3.0, 0.7)]:
            legacy = Rotor2D(r, w, phi)
            atom = circle(r, w, phi)
            t = np.linspace(-2.0, 3.0, 17)
            expected = np.column_stack([legacy(t).real, legacy(t).imag])
            np.testing.assert_allclose(atom.evaluate(t), expected, atol=1e-12)

    def test_ellipse_lies_on_its_ellipse(self):
        e = ellipse(2.0, 0.5)
        pos = e(np.linspace(0, 2 * np.pi, 37))
        np.testing.assert_allclose((pos[:, 0] / 2.0) ** 2 + (pos[:, 1] / 0.5) ** 2, 1.0, atol=1e-12)

    def test_semi_axes_match_radial_extremes(self):
        rng = np.random.default_rng(7)
        u = rng.normal(size=2)
        v = rng.normal(size=2)
        atom = MotionRotor(u, v)
        a, b = atom.semi_axes()
        radii = np.linalg.norm(atom(np.linspace(0, 2 * np.pi, 20001)), axis=1)
        self.assertAlmostEqual(radii.max(), a, places=5)
        self.assertAlmostEqual(radii.min(), b, places=5)
        self.assertAlmostEqual(a * b, atom.wedge_norm(), places=10)

    def test_segment_degenerate(self):
        atom = MotionRotor([1.0, 0.0], [2.0, 0.0])
        self.assertTrue(atom.is_segment())
        self.assertAlmostEqual(atom.semi_axes()[1], 0.0, places=12)
        self.assertIsNone(atom.plane_basis()[1])
        pos = atom(np.linspace(0, 2 * np.pi, 21))
        np.testing.assert_allclose(pos[:, 1], 0.0, atol=1e-15)

    def test_ellipse_is_two_counter_rotating_circles(self):
        C = 1.2 + 0.3j
        D = 0.4 - 0.1j
        w = 2.0
        atom = from_complex(C, D, w)
        t = np.linspace(0, 2 * np.pi, 41)
        z = atom(t)
        two = C * np.exp(1j * w * t) + D * np.exp(-1j * w * t)
        np.testing.assert_allclose(z[:, 0] + 1j * z[:, 1], two, atol=1e-12)
        a, b = atom.semi_axes()
        self.assertAlmostEqual(a, abs(C) + abs(D), places=12)
        self.assertAlmostEqual(b, abs(abs(C) - abs(D)), places=12)

    def test_circle_is_circular_ellipse_is_not(self):
        self.assertTrue(from_complex(2.0 + 1.0j).is_circular())
        self.assertTrue(ellipse(2.0, 2.0).is_circular())
        self.assertFalse(ellipse(2.0, 1.0).is_circular())

    def test_velocity_acceleration_closed_form(self):
        atom = MotionRotor([1.3, -0.2], [0.4, 1.7], 2.5)
        t = 0.37
        h = 1e-6
        v_num = (atom(t + h) - atom(t - h)) / (2 * h)
        np.testing.assert_allclose(atom.velocity(t), v_num, rtol=1e-6, atol=1e-7)
        h2 = 1e-4
        a_num = (atom(t + h2) - 2 * atom(t) + atom(t - h2)) / h2 ** 2
        np.testing.assert_allclose(atom.acceleration(t), a_num, rtol=1e-6, atol=1e-6)

    def test_curvature_circle_and_ellipse(self):
        c = circle(3.0, 2.0)
        t = np.linspace(0, 2 * np.pi, 9)
        np.testing.assert_allclose(c.curvature(t), 1 / 3.0, rtol=1e-12)
        e = ellipse(2.0, 0.5)
        # 顶点处 κ = a/b²，共顶点处 κ = b/a²
        self.assertAlmostEqual(float(e.curvature(0.0)), 2.0 / 0.5 ** 2, places=12)
        self.assertAlmostEqual(float(e.curvature(np.pi / 2)), 0.5 / 2.0 ** 2, places=12)

    def test_invalid_atoms_rejected(self):
        with self.assertRaises(ValueError):
            MotionRotor([0.0, 0.0], [0.0, 0.0])
        with self.assertRaises(ValueError):
            MotionRotor([1.0, 0.0], [0.0, 1.0], 0.0)
        with self.assertRaises(ValueError):
            MotionRotor([1.0, 0.0], [0.0, 1.0, 0.0])


class TestComposition(unittest.TestCase):
    def test_composition_matches_sum(self):
        c1 = circle(3.0, 1.0)
        c2 = circle(1.0, 7.0, 0.3)
        comp = c1 + c2
        t = np.linspace(0, 2 * np.pi, 33)
        np.testing.assert_allclose(comp(t), c1(t) + c2(t), atol=1e-12)
        self.assertEqual(len(comp), 2)
        self.assertEqual(comp.dim, 2)
        self.assertEqual(comp.param_dim, 1)

    def test_analytic_curvature_vs_numeric(self):
        comp = MotionRotor([3.0, 0.0], [0.0, 3.0], 1.0) + MotionRotor(
            [1.0, 0.2], [0.1, 1.0], 7.0
        )
        t = np.linspace(0.1, 6.0, 15)
        h = 1e-4
        v = (comp(t + h) - comp(t - h)) / (2 * h)
        a = (comp(t + h) - 2 * comp(t) + comp(t - h)) / h ** 2
        s2 = np.sum(v * v, axis=-1)
        a2 = np.sum(a * a, axis=-1)
        va = np.sum(v * a, axis=-1)
        k = np.sqrt(np.maximum(s2 * a2 - va * va, 0.0)) / np.sqrt(s2) ** 3
        np.testing.assert_allclose(comp.curvature(t), k, rtol=1e-3, atol=1e-6)

    def test_period_cases(self):
        cases = [([1, 7], 2 * np.pi), ([2, 4], np.pi), ([1, 1.5], 4 * np.pi)]
        for freqs, want in cases:
            comp = MotionComposition(
                [MotionRotor([1.0, 0.0], [0.0, 1.0], f) for f in freqs]
            )
            self.assertAlmostEqual(comp.period(), want, places=9)
            self.assertTrue(comp.is_closed())

    def test_closure_uses_relative_tolerance(self):
        # 旧实现把 7000.0000001 判成"不闭合"（绝对容差 + 分母上限）
        comp = MotionComposition(
            [
                MotionRotor([1.0, 0.0], [0.0, 1.0], 1.0),
                MotionRotor([1.0, 0.0], [0.0, 1.0], 7000.0000001),
            ]
        )
        self.assertTrue(comp.is_closed())
        self.assertAlmostEqual(comp.period(), 2 * np.pi, places=9)

    def test_irrational_is_not_closed(self):
        comp = MotionComposition(
            [
                MotionRotor([1.0, 0.0], [0.0, 1.0], 1.0),
                MotionRotor([1.0, 0.0], [0.0, 1.0], np.sqrt(2.0)),
            ]
        )
        self.assertFalse(comp.is_closed())
        self.assertIsNone(comp.period())

    def test_pi_and_two_pi_are_closed(self):
        # 单独无理、但比例有理 → 闭合，周期 = 2
        comp = MotionComposition(
            [
                MotionRotor([1.0, 0.0], [0.0, 1.0], np.pi),
                MotionRotor([1.0, 0.0], [0.0, 1.0], 2 * np.pi),
            ]
        )
        self.assertTrue(comp.is_closed())
        self.assertAlmostEqual(comp.period(), 2.0, places=9)

    def test_frequency_rank(self):
        comp = MotionComposition(
            [
                MotionRotor([1.0, 0.0], [0.0, 1.0], 3.0),
                MotionRotor([1.0, 0.0], [0.0, 1.0], 12.0),
            ]
        )
        self.assertEqual(comp.frequency_rank(), 1)
        comp2 = MotionComposition(
            [
                MotionRotor([1.0, 0.0], [0.0, 1.0], 1.0),
                MotionRotor([1.0, 0.0], [0.0, 1.0], np.sqrt(2.0)),
            ]
        )
        self.assertIsNone(comp2.frequency_rank())

    def test_simplify_merges_same_frequency(self):
        c1 = MotionRotor([1.0, 0.0], [0.0, 1.0], 3.0)
        c2 = MotionRotor([2.0, 0.0], [0.0, 2.0], 3.0)
        combo = c1 + c2
        comp = combo.simplify()
        self.assertEqual(len(comp), 1)
        np.testing.assert_allclose(comp(0.4), combo(0.4), atol=1e-12)

    def test_canonical_flips_negative_frequency(self):
        c = circle(2.0, -3.0, 0.4)
        comp = MotionComposition([c]).canonical()
        t = np.linspace(0, 2, 11)
        np.testing.assert_allclose(comp(t), c(t), atol=1e-12)
        self.assertTrue(all(r.w[0] > 0 for r in comp))


class TestMultiFrequency(unittest.TestCase):
    R, r, p, q = 3.0, 1.0, 5, 7

    def test_torus_surface_matches_closed_form(self):
        comp = torus(self.R, self.r, self.p, self.q)
        U, V = np.meshgrid(
            np.linspace(0, 2 * np.pi, 7), np.linspace(0, 2 * np.pi, 5), indexing="ij"
        )
        t = np.stack([U, V], axis=-1).reshape(-1, 2)
        pos = comp(t).reshape(U.shape + (3,))
        expected = np.stack(
            [
                (self.R + self.r * np.cos(self.q * V)) * np.cos(self.p * U),
                (self.R + self.r * np.cos(self.q * V)) * np.sin(self.p * U),
                self.r * np.sin(self.q * V),
            ],
            axis=-1,
        )
        np.testing.assert_allclose(pos, expected, atol=1e-12)

    def test_torus_knot_is_surface_diagonal(self):
        knot = torus_knot(self.R, self.r, p=self.p, q=self.q)
        surf = torus(self.R, self.r, self.p, self.q)
        t = np.linspace(0, 2 * np.pi, 29)
        np.testing.assert_allclose(knot(t), surf(np.column_stack([t, t])), atol=1e-12)

    def test_torus_area_is_4_pi2_Rr(self):
        comp = torus(3.0, 1.0, 2, 3)
        n = 400
        u = np.linspace(0, 2 * np.pi / 2, n)
        v = np.linspace(0, 2 * np.pi / 3, n)
        U, V = np.meshgrid(u, v, indexing="ij")
        T = np.stack([U, V], axis=-1)
        Tu = comp.partial(T, 0)
        Tv = comp.partial(T, 1)
        area = np.sum(np.linalg.norm(np.cross(Tu, Tv), axis=-1)) * (u[1] - u[0]) * (v[1] - v[0])
        self.assertAlmostEqual(area, 4 * np.pi ** 2 * 3.0 * 1.0, delta=0.02 * 4 * np.pi ** 2 * 3.0)

    def test_period_lattice_of_torus(self):
        comp = torus(self.R, self.r, self.p, self.q)
        self.assertTrue(comp.is_closed())
        T = comp.period_lattice()
        np.testing.assert_allclose(T, (2 * np.pi / self.p, 2 * np.pi / self.q), rtol=1e-12)

    def test_rank_detects_degenerate_surface(self):
        # 所有频率共线 → 曲面塌成曲线（rank = 1）
        comp = MotionComposition(
            [
                MotionRotor([1.0, 0.0, 0.0], [0.0, 1.0, 0.0], (2, 0)),
                MotionRotor([0.5, 0.0, 0.0], [0.0, 0.5, 0.0], (4, 0)),
            ]
        )
        self.assertEqual(comp.frequency_rank(), 1)

    def test_velocity_rejected_for_multi_parameter(self):
        comp = torus(3.0, 1.0, 1, 1)
        with self.assertRaises(ValueError):
            comp.velocity(np.zeros((3, 2)))


class TestDecompose(unittest.TestCase):
    def test_fft_roundtrip_2d(self):
        comp = circle(3.0, 1.0) + circle(1.0, 7.0, 0.3) + from_complex(0.5 + 0.2j, 0.1 - 0.05j, 3.0)
        M = 256
        t = np.arange(M) * 2 * np.pi / M
        z = comp(t)
        samples = z[:, 0] + 1j * z[:, 1]
        rec = decompose(samples, n_harmonics=M // 2)
        self.assertLess(decomposition_error(rec, samples), 1e-10)

    def test_fft_roundtrip_3d(self):
        comp = torus_knot(3.0, 1.0, p=2, q=3)
        M = 128
        t = np.arange(M) * 2 * np.pi / M
        samples = comp(t)
        rec = decompose(samples, n_harmonics=M // 2)
        self.assertLess(decomposition_error(rec, samples), 1e-10)

    def test_decompose_recovers_center(self):
        e = ellipse(2.0, 0.5, center=(1.0, -2.0))
        M = 128
        t = np.arange(M) * 2 * np.pi / M
        z = e(t)
        samples = z[:, 0] + 1j * z[:, 1]
        comp = decompose(samples, n_harmonics=4)
        np.testing.assert_allclose(comp.offset, [1.0, -2.0], atol=1e-12)

    def test_complexity_of_single_ellipse_is_one(self):
        e = ellipse(2.0, 0.5)
        M = 128
        t = np.arange(M) * 2 * np.pi / M
        z = e(t)
        samples = z[:, 0] + 1j * z[:, 1]
        self.assertEqual(complexity(samples, tol=1e-9), 1)

    def test_decompose_atoms_are_ellipses_by_default(self):
        # 一个"斜"椭圆的分解结果应当是 1 个椭圆原子（而不是 2 个圆），且半轴正确
        e = ellipse(2.0, 1.0, angle=0.4)
        M = 64
        t = np.arange(M) * 2 * np.pi / M
        z = e(t)
        samples = z[:, 0] + 1j * z[:, 1]
        comp = decompose(samples)
        self.assertEqual(len(comp), 1)
        self.assertFalse(comp[0].is_circular())
        a, b = comp[0].semi_axes()
        self.assertAlmostEqual(a, 2.0, places=9)
        self.assertAlmostEqual(b, 1.0, places=9)


class TestCurve(unittest.TestCase):
    def test_curve_trim_arc(self):
        comp = circle(2.0, 1.0)
        curve = comp.curve()
        self.assertIsInstance(curve, Curve)
        arc = curve.trim(0.0, np.pi / 2)
        self.assertIsInstance(arc, Arc)
        self.assertEqual(arc.dim, 2)
        np.testing.assert_allclose(arc.start, [2.0, 0.0], atol=1e-12)
        np.testing.assert_allclose(arc.end, [0.0, 2.0], atol=1e-12)
        np.testing.assert_allclose(arc(0.5), curve(np.pi / 4), atol=1e-12)
        self.assertAlmostEqual(arc.length(), np.pi, delta=1e-3)

    def test_curve_default_domain_is_period(self):
        comp = circle(1.0, 1.0)
        curve = comp.curve()
        self.assertAlmostEqual(curve.t1, 2 * np.pi, places=12)

    def test_empty_sube_arc_rejected(self):
        comp = circle(1.0, 1.0)
        curve = comp.curve()
        with self.assertRaises(ValueError):
            curve.trim(np.pi, 0.0)


class TestAnalysis(unittest.TestCase):
    def test_snap_relative(self):
        self.assertEqual(snap(7000.0000001), 7000)
        self.assertIsNone(snap(np.sqrt(2.0)))
        self.assertEqual(snap(0.1), Fraction(1, 10))

    def test_period_lattice_helper(self):
        W = np.array([[5.0, 0.0], [5.0, 7.0], [5.0, -7.0], [0.0, 7.0]])
        T = period_lattice(W)
        np.testing.assert_allclose(T, (2 * np.pi / 5, 2 * np.pi / 7), rtol=1e-12)

    def test_rational_rank_helper(self):
        self.assertEqual(rational_rank(np.array([[1.0, 2.0], [2.0, 4.0]])), 1)
        self.assertEqual(rational_rank(np.array([[1.0, 0.0], [0.0, 1.0]])), 2)


if __name__ == "__main__":
    unittest.main()
