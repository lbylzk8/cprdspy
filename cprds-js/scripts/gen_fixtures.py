"""用 Python 版 CPR_matplotlib 生成几何参考数据（test/fixtures/python-reference.json）。

用法（在 cprds-js 目录）:
    C:/CPR/cprdspy/.venv/Scripts/python.exe scripts/gen_fixtures.py
"""

import json
import platform
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")

from cprdspy.CPR_matplotlib.Arcs.arc import arc, arc_dot, arc_dot_inverse, arc_point, oval_arc
from cprdspy.CPR_matplotlib.Cycloid.cycloid import func
from cprdspy.CPR_matplotlib.Dots.dot import (
    n_dots,
    n_dots_array_inner_rotate,
    n_dots_array_outer_rotate,
)
from cprdspy.CPR_matplotlib.Flowers.flower import flower_petal
from cprdspy.CPR_matplotlib.Flowers.flower_any import petal_any
from cprdspy.CPR_matplotlib.Flowers.fourier_flower import (
    fourier_complex_flower,
    fourier_polar_petal,
)
from cprdspy.CPR_matplotlib.Lines.line import (
    metatron_cube,
    multi_polygon,
    n_points,
    swastika,
    swastika_lines,
)

DIGITS = 10


def pts(x, y):
    return [[round(float(a), DIGITS), round(float(b), DIGITS)] for a, b in zip(x, y)]


def lines_fixture(lines):
    return {
        "segments": [
            [round(float(v), DIGITS) for v in (xs[0], ys[0], xs[1], ys[1])]
            for xs, ys in lines.segments
        ]
    }


def petal_fixture(result):
    center1, center2, arc1, arc2 = result
    return {
        "center1": [round(float(center1[0]), DIGITS), round(float(center1[1]), DIGITS)],
        "center2": [round(float(center2[0]), DIGITS), round(float(center2[1]), DIGITS)],
        "arc1": pts(*arc1),
        "arc2": pts(*arc2),
    }


def main():
    warnings.filterwarnings("ignore")
    fixtures = {}

    x, y = arc(1.3, 20, 200, 15, center=(0.5, -0.2), points=17, use_degree=True, plot=False)
    fixtures["arc_basic"] = {"points": pts(x, y)}

    x, y = arc(0.8, 300, 60, -25, center=(-0.3, 0.4), points=15, use_degree=True, plot=False)
    fixtures["arc_wrap"] = {"points": pts(x, y)}

    x, y = arc(1.0, 20, 200, 0, points=13, use_degree=True, plot=False, direction="cw")
    fixtures["arc_cw"] = {"points": pts(x, y)}

    x, y = arc_point(center=(0.2, 0.1), point1=(1.4, 0.3), point2=(-0.6, 1.0), points=13, plot=False)
    fixtures["arc_point"] = {"points": pts(x, y)}

    x, y = oval_arc(2.2, 1.1, 10, 250, 30, center=(0.3, -0.4), points=15, use_degree=True, plot=False)
    fixtures["oval_arc"] = {"points": pts(x, y)}

    x, y = arc_dot(1.2, 20, 200, 30, points=7)
    fixtures["arc_dot"] = {"points": pts(x, y)}

    x, y = arc_dot_inverse(1.2, 20, 200, 30, points=7)
    fixtures["arc_dot_cw"] = {"points": pts(x, y)}

    fixtures["flower_petal"] = petal_fixture(
        flower_petal(1.2, 0.9, 5, rotation=10, center=(0.1, 0.2), points=21, use_degree=True, plot=False)
    )

    fixtures["petal_any"] = petal_fixture(
        petal_any(r=1.1, d=0.7, rotation=25, center=(-0.2, 0.3), points=19, use_degree=True, plot=False)
    )

    x, y = fourier_polar_petal(
        [1.0, 0.3, 0.12], n=6, rotation=30, center=(0.1, -0.1), points=23, use_degree=True, plot=False
    )
    fixtures["fourier_polar_petal"] = {"points": pts(x, y)}

    x, y = fourier_complex_flower(
        n_petals=6,
        num_harmonics=4,
        rotation=12,
        center=(0.1, 0.05),
        points=29,
        scale=1.2,
        use_degree=True,
        plot=False,
    )
    fixtures["fourier_complex_flower"] = {"points": pts(x, y)}

    dots = n_dots(
        n=7,
        R=1.5,
        a=1.3,
        b=0.8,
        rotation=15,
        use_degree=True,
        shape="ellipse",
        center=(0.2, 0.1),
    )
    fixtures["n_dots_ellipse"] = {
        "points": [[round(float(a), DIGITS), round(float(b), DIGITS)] for a, b in dots]
    }

    fixtures["n_points"] = {"points": pts(*n_points(7, 1.5, 15).T)}

    fixtures["n_dots_array_inner_rotate"] = {
        "points": [[round(float(a), DIGITS), round(float(b), DIGITS)] for a, b in n_dots_array_inner_rotate(6, 3, 10, 5)]
    }

    fixtures["n_dots_array_outer_rotate"] = {
        "points": [[round(float(a), DIGITS), round(float(b), DIGITS)] for a, b in n_dots_array_outer_rotate(6, 3, 0, 10)]
    }

    fixtures["swastika_points"] = {
        "points": [[round(float(a), DIGITS), round(float(b), DIGITS)] for a, b in swastika(4, 1.3, 0.2)]
    }

    fixtures["swastika_lines"] = lines_fixture(swastika_lines(5, 1.2, 0.3))
    fixtures["multi_polygon"] = lines_fixture(
        multi_polygon(6, 3, R=1.2, rotation=10, d_rotation=5, center=(0.2, -0.1))
    )
    # Python 的 metatron_cube 把 rotation 传给 n_dots 时默认按角度制解释，
    # 与自身文档（弧度）不一致；JS 采用文档语义，故这里用 0 做几何对比。
    fixtures["metatron_cube"] = lines_fixture(metatron_cube(4, 2, rotation=0))

    fixtures["func"] = {
        "values": [float(func(i, 1.5, "i + 1")) for i in range(4)],
        "power": float(func(2, 1.1, "r**i")),
    }

    out = {
        "meta": {
            "generatedBy": "scripts/gen_fixtures.py",
            "python": platform.python_version(),
            "digits": DIGITS,
            "cases": sorted(fixtures.keys()),
        },
        "cases": fixtures,
    }

    target = Path(__file__).resolve().parents[1] / "test" / "fixtures" / "python-reference.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {target} ({len(fixtures)} cases)")


if __name__ == "__main__":
    main()