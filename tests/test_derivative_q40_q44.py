"""Regression checks for the five PDF-derived Olah-style derivative lessons."""
from pathlib import Path
import json
import math
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SLUG = "derivative-classics-q"
FIGURES = {"cover", "derivative", "sign", "family", "experiment", "threshold", "parameter", "roadmap"}


def test_diagram_count_mathml_and_assets():
    for n in range(40, 45):
        base = ROOT / "posts" / "worked-solutions" / f"{SLUG}{n}"
        html = (base / "index.html").read_text(encoding="utf-8")
        assert html.count("<svg ") == 8, n
        assert html.count("<math ") >= 8, n
        assert html.count("<figure>") == 8, n
        assert 'id="live-path"' in html, n
        files = list((base / "assets").glob("*.svg"))
        assert {p.stem for p in files} == FIGURES, n
        for svg in files:
            doc = ET.parse(svg).getroot()
            assert doc.tag == "{http://www.w3.org/2000/svg}svg"
            assert doc.attrib.get("viewBox") == "0 0 760 350"
            assert doc.find("{http://www.w3.org/2000/svg}title") is not None
            assert doc.find("{http://www.w3.org/2000/svg}desc") is not None
        evidence = json.loads((base / "evidence.json").read_text(encoding="utf-8"))
        assert evidence["source"]["question"] == n
        assert evidence["visual"]["count"] == 8


def test_publishing_and_source_integrity():
    posts = json.loads((ROOT / "content" / "posts.json").read_text(encoding="utf-8"))
    batch = {r["question_number"]: r for r in posts if 40 <= r.get("question_number", -1) <= 44 and r.get("paper_id") == "derivative-classics-collection"}
    assert set(batch) == {40, 41, 42, 43, 44}
    for n in (40, 41, 43, 44):
        assert batch[n]["status"] == "published"
    assert batch[42]["status"] == "draft"
    map_data = json.loads((ROOT / "content" / "knowledge-map.json").read_text(encoding="utf-8"))
    app = next(y for x in map_data["areas"] for y in x["subtopics"] if y["id"] == "derivative-applications")
    for n in (40, 41, 43, 44):
        assert f"{SLUG}{n}" in app["posts"]
    assert f"{SLUG}42" not in app["posts"]


def test_parameter_thresholds_numerically():
    def f40(x, a):
        return (x-1)*math.log(x-2)-a*(x-3)
    assert f40(3.001, 2) > 0
    assert f40(3.001, 2.5) < 0

    def f41(x, k):
        return (x-1)*math.exp(k*x)
    assert f41(.01, 1) > -1
    assert f41(.01, 2) < -1

    def gp43(x):
        return (1-x)*math.exp(x)
    assert gp43(0) == 1
    assert gp43(-.2) < 1 and gp43(.2) < 1

    x0 = 0.567143290409784
    assert abs(x0 * math.exp(x0)-1) < 1e-12
    def h44(x, m):
        return x*math.exp(x)-math.log(x)+m*x-1
    assert abs(h44(x0,-1)) < 1e-12
    assert h44(x0,-1.5) < 0 < h44(x0,-.5)
