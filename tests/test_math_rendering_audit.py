"""Regression tests for the all-article mathematical rendering audit."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_math_rendering import audit_post, create_report, formula_candidates


def _fixture(tmp_path: Path, html: str, *, concepts=None):
    article = tmp_path / "posts" / "worked-solutions" / "demo"
    article.mkdir(parents=True)
    (article / "index.html").write_text(html, encoding="utf-8")
    (article / "evidence.json").write_text(json.dumps({
        "source": {"question": 20, "pages": [1]},
        "transcription": {"status": "checked-against-rendered-pages"},
    }), encoding="utf-8")
    post = {
        "slug": "demo",
        "category": "worked-solutions",
        "paper_id": "demo-paper",
        "question_number": 20,
        "status": "published",
        "facets": {"concept": concepts or [], "method": [], "visual": []},
    }
    return article, post


def test_detects_unrendered_formula_in_original_question_and_each_step(tmp_path):
    html = """
    <section id="question"><p>已知椭圆 x²/4+y²/3=1，点 P=(1,2)。</p></section>
    <section id="solution"><ol>
      <li>代入 x²/4+y²/3=1，得到 y²=...</li>
      <li>因为 <math aria-label="x 等于一"><mi>x</mi><mo>=</mo><mn>1</mn></math>，所以继续。</li>
    </ol></section>
    <section id="visual"><figure><svg><title>椭圆</title><desc>坐标图</desc></svg><figcaption>椭圆示意</figcaption></figure></section>
    """
    _, post = _fixture(tmp_path, html, concepts=["analytic-geometry", "conics"])
    row = audit_post(tmp_path, post)
    assert row["formula_rendering"]["original_question"]["formula_candidates"]
    assert row["formula_rendering"]["solution_steps"][0]["needs_formula_review"]
    assert not row["formula_rendering"]["solution_steps"][1]["needs_formula_review"]
    assert row["visualization"]["inline_svg_count"] == 1
    assert row["priority"] == "P0"


def test_ignores_mathml_svg_code_and_script_when_finding_candidates():
    html = """
    <section id="question">
      <p>公式 <math aria-label="x 平方等于一"><msup><mi>x</mi><mn>2</mn></msup><mo>=</mo><mn>1</mn></math> 已排版。</p>
      <pre>x²=1</pre><code>y=2x</code>
      <svg><text>x²+y²=1</text></svg><script>const x = 2;</script>
    </section>
    """
    soup = __import__("bs4").BeautifulSoup(html, "html.parser")
    candidates = formula_candidates(soup.select_one("#question"))
    assert candidates == []


def test_flags_analytic_geometry_without_an_inline_diagram(tmp_path):
    html = """
    <section id="question"><p>椭圆 x²/4+y²/3=1。</p></section>
    <section id="solution"><ol><li>由方程可得。</li></ol></section>
    <section id="visual"><p>图形待补。</p></section>
    """
    _, post = _fixture(tmp_path, html, concepts=["analytic-geometry", "conics"])
    row = audit_post(tmp_path, post)
    assert row["visualization"]["missing_inline_svg"] is True
    assert "analytic-geometry-missing-inline-svg" in row["issue_codes"]


def test_mathml_integrity_checks_accessibility_and_fraction_arity(tmp_path):
    html = """
    <section id="question"><math><mfrac><mi>a</mi></mfrac></math></section>
    <section id="solution"><ol><li>无公式步骤。</li></ol></section>
    """
    _, post = _fixture(tmp_path, html)
    row = audit_post(tmp_path, post)
    assert row["mathml_integrity"]["missing_accessible_name"] == 1
    assert row["mathml_integrity"]["malformed_structure"][0]["element"] == "mfrac"


def test_full_repository_report_covers_every_registered_question():
    posts = json.loads((ROOT / "content/posts.json").read_text(encoding="utf-8"))
    report = create_report(ROOT)
    assert len(report["articles"]) == len(posts) >= 132
    assert report["summary"]["registered"] == len(posts)
    assert {row["slug"] for row in report["articles"]} == {post["slug"] for post in posts}
    assert all(row["mathematical_truth_verified_by_this_audit"] is False for row in report["articles"])


def test_legacy_viz_section_is_a_real_diagram_not_a_missing_svg(tmp_path):
    """Q32 uses the older #viz anchor, with inline SVG outside a figure element."""
    html = """
    <section id="question"><p>讨论曲线的交点。</p></section>
    <section id="solution"><ol><li><p class="step-note">使用方程验证。</p></li></ol></section>
    <section id="viz"><div><svg role="img"><title>图像</title><desc>交点</desc></svg></div></section>
    """
    _, post = _fixture(tmp_path, html, concepts=["analytic-geometry"])
    row = audit_post(tmp_path, post)
    assert row["visualization"]["inline_svg_count"] == 1
    assert row["visualization"]["missing_inline_svg"] is False
    assert "analytic-geometry-missing-inline-svg" not in row["issue_codes"]


def test_derivative_q32_dynamic_svg_containers_keep_captioned_figures():
    """The dynamic renderer must keep SVG target IDs while their figures have captions."""
    from bs4 import BeautifulSoup
    article = ROOT / "posts" / "worked-solutions" / "derivative-classics-q32" / "index.html"
    soup = BeautifulSoup(article.read_text(encoding="utf-8"), "html.parser")
    viz = soup.select_one("#viz")
    assert viz is not None
    assert len(viz.select("svg")) == 2
    assert len(viz.select("figure")) == 2
    assert len(viz.select("figure figcaption")) == 2
    assert viz.select_one("#geom32") is not None
    assert viz.select_one("#viz-output") is not None



def test_semantically_broken_fraction_children_and_literal_tex_commands(tmp_path):
    """Two-child fractions can still be visibly wrong; reject placeholders."""
    html = """
    <section id="question">
      <math aria-label="broken"><mrow><mfrac><mn>12</mn><mo>,</mo></mfrac>
        <mi>quad</mi></mrow></math>
    </section>
    <section id="solution"><ol><li>审查分式。</li></ol></section>
    """
    _, post = _fixture(tmp_path, html)
    row = audit_post(tmp_path, post)
    malformed = row["mathml_integrity"]["malformed_structure"]
    assert any(v.get("reason") == "punctuation-or-empty-fraction-child" for v in malformed)
    assert any(v.get("reason") == "unparsed-tex-command" for v in malformed)


def test_repository_has_no_obvious_semantically_broken_mathml():
    """Blocks known broken source formula patterns from reappearing in CI."""
    import json
    report = create_report(ROOT)
    flagged = {
        row["slug"]: row["mathml_integrity"]["malformed_structure"]
        for row in report["articles"]
        if row["mathml_integrity"]["malformed_structure"]
    }
    assert flagged == {}, f"Please correct malformed rendered MathML: {json.dumps(flagged, ensure_ascii=False)[:1800]}"



def test_coalesced_product_is_not_a_valid_exponent_base(tmp_path):
    """axe^x must mean a*x*e^x, not (axe)^x."""
    html = """
    <section id="question">
      <math aria-label="incorrect exponent"><msup><mi>axe</mi><mi>x</mi></msup></math>
    </section>
    <section id="solution"><ol><li>修复。</li></ol></section>
    """
    _, post = _fixture(tmp_path, html)
    audit = audit_post(tmp_path, post)
    assert any(
        issue.get("reason") == "coalesced-product-exponent-base"
        for issue in audit["mathml_integrity"]["malformed_structure"]
    )



def test_special_topic_html_never_leaks_tex_commands():
    """Standalone chapters are not in posts.json but still need MathML semantic QA."""
    from bs4 import BeautifulSoup
    from audit_math_rendering import mathml_integrity
    issues = {}
    for path in (ROOT / "specials").rglob("*.html"):
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        broken = mathml_integrity(soup)["malformed_structure"]
        if broken:
            issues[str(path.relative_to(ROOT))] = broken[:4]
    assert issues == {}, f"Broken special-article MathML: {issues}"
