"""Independent numerical, formula and SVG regressions for the zero-offset series.

No PDF or web access is required; these tests are numerical sanity checks,
not replacements for the symbolic proofs in each article.
"""
from __future__ import annotations

import math
from pathlib import Path
import re
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parents[1] / "specials" / "derivative-zero-offset"
CHAPTERS = ["01-core.html", "02-product.html", "03-quadratic.html", "04-convex.html"]
MATH_NS = "{http://www.w3.org/1998/Math/MathML}"


def bisect(f, left, right):
    a, b = float(left), float(right)
    fa, fb = f(a), f(b)
    assert fa * fb < 0, (left, right, fa, fb)
    for _ in range(90):
        m = (a + b) / 2
        fm = f(m)
        if fa * fm <= 0:
            b = m
        else:
            a, fa = m, fm
    return (a + b) / 2


def test_original_question_range_and_two_roots():
    for m in (2.85, 3.0, 4.0, 6.8):
        f = lambda x: math.log(m * x) - x
        x1 = bisect(f, 1e-7, 1)
        x2 = bisect(f, 1, 15)
        assert 0 < x1 < 1 < x2
        assert abs(f(x1)) < 1e-11 and abs(f(x2)) < 1e-11
        assert x1 + x2 > 2 and x1 * x2 < 1
        assert f(2 - x1) > f(x2)


def test_product_variant_for_slider_domain():
    for q in (.045, .12, .2, .35):
        f = lambda x: x * math.exp(-x) - q
        x1, x2 = bisect(f, 1e-7, 1), bisect(f, 1, 50)
        assert 0 < x1 < 1 < x2
        assert abs(f(x1)) < 1e-12 and abs(f(x2)) < 1e-12
        assert x1 + x2 > 2 and x1 * x2 < 1
        assert f(2-x1) > f(x2)


def test_quadratic_variant_for_slider_domain():
    a = 1 / math.sqrt(2)
    for c in (.88, 1.0, 1.25, 1.55):
        f = lambda x: math.log(x) - x * x + c
        x1, x2 = bisect(f, 1e-7, a), bisect(f, a, 4)
        assert 0 < x1 < a < x2
        assert x1 + x2 > math.sqrt(2)
        assert x1 * x2 < .5
        assert f(2*a-x1) > f(x2)


def test_convex_variant_for_lambda_and_c():
    for lam in (.6, 1, 2):
        a = math.log(lam)
        for extra in (.2, .75, 2):
            c = lam * (1 - a) + extra
            f = lambda x: math.exp(x) - lam*x - c
            x1, x2 = bisect(f, a-20, a), bisect(f, a, a+20)
            assert x1 < a < x2
            assert x1 + x2 < 2*a
            assert math.exp((x1+x2)/2) < lam
            assert f(2*a-x1) > f(x2)


def test_native_mathml_is_well_formed_and_semantic():
    for name in CHAPTERS:
        html = (BASE/name).read_text(encoding="utf-8")
        assert html.lower().count("<h1") == 1
        assert '<section id="decode">' in html and '<section id="problem">' in html
        assert html.index('<section id="decode">') < html.index('<section id="problem">')
        assert 'data-explorer' in html and '<figure>' in html
        math_tags = re.findall(r"<math\b[^>]*>.*?</math>", html, re.DOTALL)
        assert len(math_tags) >= 11, name
        assert html.count('class="math-scroll"') >= 9, name
        for formula in math_tags:
            tree = ET.fromstring(formula)
            assert tree.tag == MATH_NS + 'math'
            assert tree.attrib.get("aria-label")
            for frac in tree.iter(MATH_NS + "mfrac"):
                assert len(list(frac)) == 2, (name, formula)
        assert '<mi>mathbb</mi>' not in html


def test_standalone_svg_graphs_are_not_placeholders():
    for stem in ("01-core", "02-product", "03-quadratic", "04-convex"):
        svg = BASE/"svg"/(stem+".svg")
        root = ET.parse(svg).getroot()
        assert root.attrib.get("viewBox") == "0 0 760 365"
        assert root.find('{http://www.w3.org/2000/svg}title') is not None
        assert root.find('{http://www.w3.org/2000/svg}desc') is not None
        assert "2a−x₁" in svg.read_text(encoding="utf-8")
        assert 'stroke="#2768b0"' in svg.read_text(encoding="utf-8")
