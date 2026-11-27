"""cprdspy.motion.ndview 的回归测试。

覆盖：
    1. Jacobian / 第一基本形式 / 体积元 与解析值、与有限差分对拍；
    2. 退化判据：rank(J) 与体积元归零；
    3. 切片 = 把固定相位折进 (u, v)，与直接求值逐点相等；
    4. 投影：正交性、能量保持率、距离压缩（投影绝不会放大距离）；
    5. 采样面积与环境面积（4π²Rr）。
"""

import unittest

import numpy as np

from cprdspy.motion import (
    MotionComposition,
    MotionRotor,
    complexity_manifold,
    decompose_manifold,
    decomposition_error_manifold,
    sample_manifold_grid,
)
from cprdspy.motion.ndview import (
    ambient_volume,
    gram_matrix,
    intrinsic_dimension,
    intrinsic_rank,
    jacobian,
    project,
    projection_report,
    sample_manifold,
    slice_composition,
    stratified_params,
    volume_element,
)


def flat_torus4(R=3.0, r=1.0):
    """平环面 T² ⊂ R⁴：(R cos u, R sin u, r cos v, r sin v)，两个原子。"""
    e1 = MotionRotor(np.array([R, 0.0, 0.0, 0.0]), np.array([0.0, R, 0.0, 0.0]), (1.0, 0.0))
    e2 = MotionRotor(np.array([0.0, 0.0, r, 0.0]), np.array([0.0, 0.0, 0.0, r]), (0.0, 1.0))
    return MotionComposition([e1, e2])


def helix6(k=(1, 2, 3)):
    """6D 曲线：每个频率占一个正交平面，ω 各不相同。"""
    rotors = []
    for j, w in enumerate(k):
        u = np.zeros(6)
        v = np.zeros(6)
        u[2 * j] = 1.0
        v[2 * j + 1] = 1.0 / w
        rotors.append(MotionRotor(u, v, w))
    return MotionComposition(rotors)


class TestDifferential(unittest.TestCase):
    def test_jacobian_matches_finite_difference(self):
        comp = flat_torus4()
        t = np.array([[0.3, 1.1], [2.0, -0.7], [1.2, 3.0]])
        J = jacobian(comp, t)
        self.assertEqual(J.shape, (3, 4, 2))
        h = 1e-6
        for k in range(2):
            e = np.zeros(2)
            e[k] = h
            fd = (np.asarray(comp(t + e)) - np.asarray(comp(t - e))) / (2 * h)
            np.testing.assert_allclose(J[:, :, k], fd, atol=1e-6)

    def test_flat_torus_volume_element_is_constant(self):
        comp = flat_torus4(R=3.0, r=0.7)
        t = np.random.default_rng(0).uniform(0, 2 * np.pi, size=(64, 2))
        dA = volume_element(comp, t)
        np.testing.assert_allclose(dA, 3.0 * 0.7, rtol=1e-12)

    def test_gram_is_symmetric_positive(self):
        comp = flat_torus4()
        G = gram_matrix(comp, np.array([[0.4, 0.9], [1.7, 2.2]]))
        np.testing.assert_allclose(G, np.swapaxes(G, -1, -2), atol=1e-12)
        self.assertTrue(np.all(np.linalg.eigvalsh(G) > 0))

    def test_3d_torus_area_element_matches_analytic(self):
        from cprdspy.motion import torus

        R, r = 3.0, 1.0
        comp = torus(R, r, 1, 1)
        v = np.linspace(0, 2 * np.pi, 50)
        t = np.stack([np.zeros_like(v), v], axis=-1)
        np.testing.assert_allclose(volume_element(comp, t), r * (R + r * np.cos(v)), rtol=1e-12)

    def test_ambient_volume_4_pi_square_R_r(self):
        comp = flat_torus4(R=3.0, r=1.0)
        got = ambient_volume(comp, 200, 200)
        self.assertAlmostEqual(got / (4 * np.pi ** 2 * 3.0 * 1.0), 1.0, places=3)

    def test_rank_two_for_surface_one_for_curve(self):
        comp = flat_torus4()
        t = np.random.default_rng(1).uniform(0, 2 * np.pi, size=(32, 2))
        np.testing.assert_array_equal(intrinsic_rank(comp, t), 2)

        c = helix6()
        t = np.random.default_rng(2).uniform(0, 2 * np.pi, size=32)
        np.testing.assert_array_equal(intrinsic_rank(c, t), 1)

    def test_degenerate_mapping_drops_rank_and_volume(self):
        # v 与 u 完全同频同向：映射实际上只有 1 维
        a = MotionRotor(np.array([1.0, 0.0]), np.array([0.0, 1.0]), (1.0, 1.0))
        comp = MotionComposition([a])
        t = np.array([[0.5, 0.5]])
        self.assertEqual(int(intrinsic_rank(comp, t)[0]), 1)
        self.assertLess(float(volume_element(comp, t)[0]), 1e-9)


class TestSlice(unittest.TestCase):
    def test_slice_equals_fixed_evaluation(self):
        comp = flat_torus4(R=3.0, r=1.0)
        for a in (0.0, 0.7, 2.5):
            sub = slice_composition(comp, {1: a})
            u = np.linspace(0, 2 * np.pi, 23)
            expect = np.asarray(comp(np.stack([u, np.full_like(u, a)], axis=-1)))
            np.testing.assert_allclose(np.asarray(sub(u)), expect, atol=1e-12)

    def test_slice_reduces_param_dim(self):
        comp = flat_torus4()
        sub = slice_composition(comp, {0: 1.2})
        self.assertEqual(sub.param_dim, 1)
        self.assertEqual(sub.dim, comp.dim)

    def test_slice_of_slice(self):
        comp = flat_torus4()
        s1 = slice_composition(comp, {1: 0.4})
        with self.assertRaises(ValueError):
            slice_composition(s1, {0: 1.0})  # 只剩一个参数，再固定就成点了

    def test_full_fix_raises(self):
        comp = flat_torus4()
        with self.assertRaises(ValueError):
            slice_composition(comp, {0: 1.0, 1: 2.0})


class TestProjection(unittest.TestCase):
    def test_basis_orthonormal_and_coords_consistent(self):
        X = np.random.default_rng(3).normal(size=(200, 5))
        for m in ("pca", "random", "first"):
            pr = project(X, method=m)
            B = pr["basis"]
            np.testing.assert_allclose(B @ B.T, np.eye(3), atol=1e-10)
            np.testing.assert_allclose(pr["coords"], (X - pr["center"]) @ B.T, atol=1e-12)

    def test_pca_energy_not_worse_than_first(self):
        rng = np.random.default_rng(4)
        X = rng.normal(size=(400, 4)) * np.array([5.0, 2.0, 0.3, 0.05])
        a = project(X, method="pca")["energy"]
        b = project(X, method="first")["energy"]
        self.assertGreaterEqual(a, b - 1e-12)

    def test_projection_never_inflates_distance(self):
        X = np.random.default_rng(5).normal(size=(120, 6))
        rep = projection_report(X, method="pca")
        self.assertLessEqual(rep["ratio_max"], 1.0 + 1e-9)
        self.assertGreater(rep["ratio_median"], 0.0)

    def test_intrinsic_dimension_of_flat_surface(self):
        comp = flat_torus4()
        grid, pos, _ = sample_manifold(comp, 40, 40)
        # 线性 PCA 维数是"嵌入后线性张成的维数"，会高于拓扑维数（平环面 → 3~4）
        self.assertGreaterEqual(intrinsic_dimension(pos, 0.95), 2)
        self.assertLessEqual(intrinsic_dimension(pos, 0.95), 4)
        # 真正的内蕴维数看逐点 rank(J)
        np.testing.assert_array_equal(intrinsic_rank(comp, grid[:32]), 2)


class TestManifoldDecompose(unittest.TestCase):
    """高维反编译：d 维 FFT → 多频原子，往返应精确（到浮点）。"""

    def test_roundtrip_5d_manifold(self):
        comp = torus5_like()
        X = sample_manifold_grid(comp, (16, 16))
        dec = decompose_manifold(X)
        self.assertLess(decomposition_error_manifold(dec, X), 1e-10)
        # 两个原子频率 (1,0) 与 (0,1)：第二个原子的 u/v 合并成一条
        ws = sorted(tuple(np.round(r.w, 6)) for r in dec.rotors)
        self.assertEqual(ws, [(0.0, 1.0), (1.0, 0.0)])

    def test_roundtrip_3_params(self):
        comp = torus6_like()
        X = sample_manifold_grid(comp, (10, 10, 10))
        dec = decompose_manifold(X)
        self.assertEqual(len(dec.rotors), 3)
        self.assertLess(decomposition_error_manifold(dec, X), 1e-10)
        self.assertEqual(intrinsic_rank(dec, stratified_params(dec, 64)).max(), 3)

    def test_nyquist_is_counted_once(self):
        # M = 8、k = 4：sin 项恒为零，只有 u 起作用
        m = np.arange(8)
        X = ((-1.0) ** m)[:, None, None] * np.array([1.0, 2.0])[None, None, :]
        dec = decompose_manifold(X)
        self.assertEqual(len(dec.rotors), 1)
        r = dec.rotors[0]
        np.testing.assert_allclose(r.u, [1.0, 2.0], atol=1e-12)
        np.testing.assert_allclose(r.v, [0.0, 0.0], atol=1e-12)
        self.assertLess(decomposition_error_manifold(dec, X), 1e-12)

    def test_truncation_error_is_monotone(self):
        comp = four_atom_manifold()
        X = sample_manifold_grid(comp, (16, 16))
        errs = [decomposition_error_manifold(decompose_manifold(X, n_atoms=n), X)
                for n in (1, 2, 3, 4)]
        for a, b in zip(errs, errs[1:]):
            self.assertGreaterEqual(a + 1e-12, b)
        self.assertLess(errs[-1], 1e-10)

    def test_tolerance_mode_and_complexity_agree(self):
        comp = four_atom_manifold()
        X = sample_manifold_grid(comp, (16, 16))
        tol = 1e-8
        comp_tol = decompose_manifold(X, tol=tol)
        self.assertLessEqual(decomposition_error_manifold(comp_tol, X), tol)
        self.assertEqual(complexity_manifold(X, tol), len(comp_tol.rotors))

    def test_samples_as_flat_rows(self):
        comp = torus5_like()
        X = sample_manifold_grid(comp, (8, 8))
        flat = X.reshape(-1, X.shape[-1])
        dec = decompose_manifold(flat, shape=(8, 8))
        self.assertLess(decomposition_error_manifold(dec, X), 1e-10)


def torus5_like(R=3.0, r=1.0, h=1.0):
    """T² ⊂ R⁵，两个独立频率 + 第五轴振动（与 notebook 里的例子一致）。"""
    return MotionComposition([
        MotionRotor(np.array([R, 0, 0, 0, 0.]), np.array([0, R, 0, 0, 0.]), (1., 0.)),
        MotionRotor(np.array([0, 0, r, 0, 0.]), np.array([0, 0, 0, r, 0.]), (0., 1.)),
        MotionRotor(np.zeros(5), np.array([0, 0, 0, 0, h]), (0., 1.)),
    ])


def torus6_like():
    rs = []
    for j in range(3):
        u, v, w = np.zeros(6), np.zeros(6), np.zeros(3)
        u[2 * j] = 1.0
        v[2 * j + 1] = 1.0
        w[j] = 1.0
        rs.append(MotionRotor(u, v, w))
    return MotionComposition(rs)


def four_atom_manifold():
    """四个频率互不相同的多频原子，方便测截断误差。"""
    return MotionComposition([
        MotionRotor(np.array([2., 0, 0, 0]), np.array([0, 2., 0, 0]), (1., 0.)),
        MotionRotor(np.array([0, 0, 1., 0]), np.array([0, 0, 0, 1.]), (1., 1.)),
        MotionRotor(np.array([0, 0, .5, 0]), np.array([0, 0, 0, .5]), (0., 2.)),
        MotionRotor(np.array([0, 0, 0, .3]), np.array([.3, 0, 0, 0]), (2., 1.)),
    ])


if __name__ == "__main__":
    unittest.main()
