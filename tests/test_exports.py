"""顶层导出契约的回归测试。

三件事必须一直成立：
  1. `cprdspy.__all__` 里的每个名字都能从包上取到，且没有重复；
  2. CPR_plotly1 的每个函数都以 `<原名去掉 _plotly>_plt` 的形式导出到顶层；
  3. CPR_cn 的每个名字都以原名导出到顶层，且与子模块里是同一个对象。
"""

import importlib
import unittest

import matplotlib

matplotlib.use("Agg")  # 无头后端，测试时不弹窗
import matplotlib.pyplot as plt

import cprdspy
from cprdspy import CPR_cn, CPR_plotly1


def _plotly_bases():
    """CPR_plotly1 的导出名去掉 `_plotly` 后缀后的基底集合。"""
    return {name[: -len("_plotly")]: name for name in CPR_plotly1.__all__}


class TestTopLevelSurface(unittest.TestCase):
    def test_all_names_exist(self):
        missing = [n for n in cprdspy.__all__ if not hasattr(cprdspy, n)]
        self.assertEqual(missing, [], f"__all__ 里有不存在的名字: {missing}")

    def test_all_names_unique(self):
        dupes = [n for n in set(cprdspy.__all__) if cprdspy.__all__.count(n) > 1]
        self.assertEqual(dupes, [], f"__all__ 里有重复名字: {dupes}")

    def test_star_import_matches_all(self):
        ns = {}
        exec("from cprdspy import *", ns)  # noqa: S102 - 就是要测星导出
        exported = {k for k in ns if not k.startswith("__")}
        self.assertEqual(exported, set(cprdspy.__all__))

    def test_plotly1_aliases_are_identical_objects(self):
        for base, source_name in _plotly_bases().items():
            alias = f"{base}_plt"
            self.assertIn(alias, cprdspy.__all__, f"{alias} 未进入 __all__")
            self.assertIs(
                getattr(cprdspy, alias),
                getattr(CPR_plotly1, source_name),
                f"{alias} 与 CPR_plotly1.{source_name} 不是同一个对象",
            )

    def test_plotly1_naming_convention(self):
        bases = _plotly_bases()
        plt_names = [n for n in cprdspy.__all__ if n.endswith("_plt")]
        self.assertEqual(len(plt_names), len(bases))
        for name in plt_names:
            base = name[: -len("_plt")]
            self.assertIn(base, bases, f"{name} 找不到对应的 CPR_plotly1 函数")

    def test_cn_names_exported_as_is(self):
        for name in CPR_cn.__all__:
            self.assertIn(name, cprdspy.__all__, f"中文接口 {name} 未进入 __all__")
            self.assertIs(
                getattr(cprdspy, name),
                getattr(CPR_cn, name),
                f"顶层 {name} 与 CPR_cn.{name} 不是同一个对象",
            )

    def test_cn_boolean_constants(self):
        self.assertIs(cprdspy.是, True)
        self.assertIs(cprdspy.否, False)


class TestExportedCallables(unittest.TestCase):
    def test_plotly_backend_smoke(self):
        traces = cprdspy.circle_plt(radius=1)
        self.assertTrue(traces)

    def test_cn_backend_smoke(self):
        fig, ax = cprdspy.画板(长=3, 宽=3)
        try:
            cprdspy.圆(半径=0.5, ax=ax)
            self.assertGreaterEqual(len(ax.lines), 1)
        finally:
            plt.close(fig)

    def test_mpl_backend_still_works(self):
        fig, ax = plt.subplots()
        try:
            cprdspy.flowers_mpl(R=1, r=1, n=6, ratio=1.2, M=2, N=8)
            self.assertGreaterEqual(len(ax.lines), 1)
        finally:
            plt.close(fig)


if __name__ == "__main__":
    unittest.main()
