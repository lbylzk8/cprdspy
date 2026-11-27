"""rotor() 统一构造器的单元测试。

运行方式（在 cprdspy 目录下）：

    .venv/Scripts/python.exe -m unittest discover -s tests -p "test_rotor_factory.py" -v
"""

import unittest

import numpy as np

from cprdspy.rotor import (
    Rotor2D,
    Rotor3D,
    RotorComposition,
    Rotor3DComposition,
    rotor,
    rotor2d,
    rotor3d,
    rotor_from_spectrum,
)

T = np.linspace(0.0, 2 * np.pi, 97)


class TestFactory2D(unittest.TestCase):
    def test_scalar_returns_single_rotor(self):
        r = rotor(3, 1)
        self.assertIsInstance(r, Rotor2D)
        self.assertAlmostEqual(r.radius, 3.0)
        self.assertAlmostEqual(r.frequency, 1.0)
        self.assertAlmostEqual(r.phase, 0.0)
        self.assertEqual(r.center, (0.0, 0.0))
        np.testing.assert_allclose(r(T), Rotor2D(3, 1)(T))

    def test_lists_return_composition(self):
        c = rotor([3, 1], [1, 7])
        self.assertIsInstance(c, RotorComposition)
        self.assertEqual(len(c), 2)
        expected = Rotor2D(3, 1)(T) + Rotor2D(1, 7)(T)
        np.testing.assert_allclose(c(T), expected)

    def test_one_element_list_is_still_composition(self):
        c = rotor([3], [1])
        self.assertIsInstance(c, RotorComposition)
        self.assertEqual(len(c), 1)

    def test_scalar_broadcast(self):
        c = rotor([3, 1, 0.5], [1, 7, 13], 0.2)
        expected = sum(
            Rotor2D(r, f, 0.2)(T) for r, f in [(3, 1), (1, 7), (0.5, 13)]
        )
        np.testing.assert_allclose(c(T), expected)

    def test_phase_list(self):
        c = rotor([3, 1], [1, 1], [0.0, np.pi / 2])
        expected = Rotor2D(3, 1)(T) + Rotor2D(1, 1, np.pi / 2)(T)
        np.testing.assert_allclose(c(T), expected)

    def test_numpy_inputs(self):
        c = rotor(np.array([3.0, 1.0]), np.array([1.0, 7.0]))
        self.assertIsInstance(c, RotorComposition)
        np.testing.assert_allclose(
            c(T), Rotor2D(3, 1)(T) + Rotor2D(1, 7)(T)
        )

    def test_overall_center(self):
        c = rotor([3, 1], [1, 7], center=(2, -1))
        self.assertEqual(c.center, (2.0, -1.0))
        expected = (Rotor2D(3, 1) + Rotor2D(1, 7))(T) + (2 - 1j)
        np.testing.assert_allclose(c(T), expected)

    def test_complex_center(self):
        c = rotor([3, 1], [1, 7], center=2 - 1j)
        self.assertEqual(c.center, (2.0, -1.0))

    def test_complex_center_list(self):
        c = rotor([3, 1], [1, 7], center=[1 + 2j, 3 + 4j])
        self.assertEqual(c.center, (4.0, 6.0))

    def test_per_rotor_centers_collapse_to_total(self):
        c = rotor([3, 1], [1, 7], center=[(1, 2), (3, 4)])
        self.assertIsInstance(c, RotorComposition)
        self.assertEqual(c.center, (4.0, 6.0))
        expected = (
            Rotor2D(3, 1, 0, (1, 2))(T) + Rotor2D(1, 7, 0, (3, 4))(T)
        )
        np.testing.assert_allclose(c(T), expected)

    def test_empty_and_mismatched_lists_raise(self):
        with self.assertRaises(ValueError):
            rotor([], [])
        with self.assertRaises(ValueError):
            rotor([3, 1], [1, 7, 13])

    def test_rotor2d_alias(self):
        c = rotor2d([3, 1], [1, 7], [0.1, 0.2], center=(1, 1))
        self.assertIsInstance(c, RotorComposition)
        self.assertEqual(c.center, (1.0, 1.0))


class TestFactory3D(unittest.TestCase):
    def test_plane_names(self):
        c = rotor([2, 1], [1, 1], plane=["xy", "yz"])
        self.assertIsInstance(c, Rotor3DComposition)
        np.testing.assert_allclose(c(0.0), [2.0, 1.0, 0.0], atol=1e-12)
        np.testing.assert_allclose(c(np.pi / 2), [0.0, 2.0, 1.0], atol=1e-12)

    def test_normal_equals_named_plane(self):
        a = rotor(2, 1, plane=[0, 0, 1])
        b = rotor(2, 1, plane="xy")
        c = rotor(2, 1, plane="z")
        self.assertIsInstance(a, Rotor3D)
        np.testing.assert_allclose(a(T), b(T))
        np.testing.assert_allclose(a(T), c(T))

    def test_axis_name_matches_normal(self):
        a = rotor(1.5, 3, 0.4, plane="y")
        b = rotor(1.5, 3, 0.4, plane=[0, 1, 0])
        np.testing.assert_allclose(a(T), b(T))

    def test_3d_center_infers_dimension(self):
        r = rotor(2, 1, center=(0, 0, 1))
        self.assertIsInstance(r, Rotor3D)
        np.testing.assert_allclose(r(0.0), [2.0, 0.0, 1.0])

    def test_explicit_dim_and_center(self):
        c = rotor([2, 1], [1, 2], center=(0, 0, 1), dim=3)
        self.assertIsInstance(c, Rotor3DComposition)
        expected = (
            rotor(2, 1, dim=3)(T) + rotor(1, 2, dim=3)(T)
            + np.array([0.0, 0.0, 1.0])
        )
        np.testing.assert_allclose(c(T), expected)

    def test_fourth_positional_accepts_plane_names(self):
        c = rotor([2, 1], [1, 1], [0.0, 0.0], ["xy", "yz"])
        self.assertIsInstance(c, Rotor3DComposition)
        np.testing.assert_allclose(c(0.0), [2.0, 1.0, 0.0])

    def test_rotor3d_alias(self):
        c = rotor3d([2, 1], [1, 1], plane=["xy", "yz"])
        self.assertIsInstance(c, Rotor3DComposition)

    def test_plane_with_2d_raises(self):
        with self.assertRaises(ValueError):
            rotor([2, 1], [1, 1], plane="xy", dim=2)

    def test_center_dimension_mismatch_raises(self):
        with self.assertRaises(ValueError):
            rotor([2, 1], [1, 1], center=(0, 0), dim=3)

    def test_invalid_plane_raises(self):
        with self.assertRaises(ValueError):
            rotor(2, 1, plane="uv")
        with self.assertRaises(ValueError):
            rotor(2, 1, plane=[0, 0, 0])


class TestCompositionEvaluation(unittest.TestCase):
    def test_2d_vectorized_matches_manual_sum(self):
        comp = RotorComposition(
            [Rotor2D(3, 1), Rotor2D(1.5, 7, 0.3), Rotor2D(0.5, 13, 1.1)],
            center=(1.0, -2.0),
        )
        expected = (
            sum(r.evaluate(T) for r in comp.rotors) + (1 - 2j)
        )
        np.testing.assert_allclose(comp(T), expected)
        self.assertTrue(np.isscalar(comp(0.5)))

    def test_3d_vectorized_matches_manual_sum(self):
        comp = Rotor3DComposition(
            [
                Rotor3D(3, 1, 0, [1, 0, 0], [0, 1, 0]),
                Rotor3D(1, 5, 0.4, [0, 1, 0], [0, 0, 1]),
            ],
            center=(1.0, 2.0, 3.0),
        )
        expected = sum(r.evaluate(T) for r in comp.rotors) + np.array(
            [1.0, 2.0, 3.0]
        )
        np.testing.assert_allclose(comp(T), expected)
        self.assertEqual(comp(0.5).shape, (3,))

    def test_simplify_preserves_centers(self):
        comp = RotorComposition(
            [Rotor2D(3, 1, 0, (1, 2)), Rotor2D(1, 7, 0, (3, 4))]
        )
        simplified = comp.simplify()
        np.testing.assert_allclose(simplified(T), comp(T))

    def test_list_time_input_without_factory(self):
        z_list = Rotor2D(3, 1).evaluate([0.0, 1.0])
        z_arr = Rotor2D(3, 1).evaluate(np.array([0.0, 1.0]))
        np.testing.assert_allclose(z_list, z_arr)
        pos = Rotor3D(2, 1).evaluate([0.0, 1.0])
        self.assertEqual(pos.shape, (2, 3))


class TestSpectrumRoundTrip(unittest.TestCase):
    def test_round_trip_2d(self):
        c = rotor([3, 1, 0.5], [1, -7, 13], [0.2, 0.5, 1.0])
        rebuilt = rotor_from_spectrum(c.spectrum())
        np.testing.assert_allclose(rebuilt(T), c(T), atol=1e-12)

    def test_empty_spectrum_raises(self):
        with self.assertRaises(ValueError):
            rotor_from_spectrum([])


class TestClassGuards(unittest.TestCase):
    def test_rotor2d_rejects_lists(self):
        with self.assertRaises(TypeError):
            Rotor2D([3, 1], [1, 7])

    def test_rotor3d_rejects_lists(self):
        with self.assertRaises(TypeError):
            Rotor3D([3, 1], [1, 7])


if __name__ == "__main__":
    unittest.main()