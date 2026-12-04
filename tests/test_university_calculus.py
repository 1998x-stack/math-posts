from pathlib import Path
import json
import re
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
COURSE=ROOT/"specials"/"university-calculus"

def test_calculus_manifest_and_images():
    chapters=json.loads((COURSE/"source"/"chapters.json").read_text(encoding="utf-8"))["chapters"]
    assert len(chapters)==12
    for i,ch in enumerate(chapters,1):
        assert ch["no"]==i and len(ch["sections"])==8
        source=(COURSE/f"{i:02d}-{ch['slug']}.html").read_text(encoding="utf-8")
        soup=BeautifulSoup(source,"html.parser")
        assert len(soup.find_all("h1"))==1
        assert len(soup.select("section[id^=part-]"))==8
        assert len(soup.select("figure svg"))>=8
        assert len(soup.select("figure figcaption"))>=8
        assert len(soup.select("math[aria-label]"))>=7
        for svg in soup.select("figure svg"):
            assert svg.get("viewbox") and svg.get("xmlns")
            assert svg.find("title") and svg.find("desc")
            assert svg.get("aria-labelledby")
            assert svg.find("path") or svg.find("line") or svg.find("ellipse") or svg.find("circle")
        assert re.search(r'<a[^>]+href="index\.html"',source)
