"""Regression tests for mathematical comparisons in native HTML."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from protect_math_html import protect_inequalities

def test_repairs_fake_tags_without_touching_real_mathml_or_scripts():
    html = '<p>x<2 and a<0; 0<x<1</p><math><mi>x</mi><mo>&lt;</mo><mn>1</mn></math><script>if (a<b) ok()</script>'
    fixed, changes = protect_inequalities(html)
    assert changes == 5
    assert "x&lt;2 and a&lt;0; 0&lt;x&lt;1" in fixed
    assert "<math><mi>x</mi><mo>&lt;</mo><mn>1</mn></math>" in fixed
    assert "<script>if (a<b) ok()</script>" in fixed
    assert protect_inequalities(fixed) == (fixed, 0)

def test_preserves_quoted_attributes_and_styles():
    html = '<svg viewBox="0 0 10 10"><text>t<1</text></svg><style>.x::after{content:"a<b"}</style>'
    fixed, count = protect_inequalities(html)
    assert count == 1
    assert "<text>t&lt;1</text>" in fixed
    assert '<svg viewBox="0 0 10 10">' in fixed
    assert 'content:"a<b"' in fixed
