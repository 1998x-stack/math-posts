"""Source-grounded Q20-Q24 derivative problem regression."""
import math
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_metadata_and_html_math():
 posts=json.loads((ROOT/"content/posts.json").read_text(encoding="utf-8"))
 group=[x for x in posts if x.get("paper_id")=="derivative-classics-collection" and 20<=x.get("question_number",0)<=24]
 assert [x["question_number"] for x in group]==[20,21,22,23,24]
 assert [x["source_pages"] for x in group]==[[26,27],[27,28],[28,29],[29,30],[30,31]]
 for p in group:
  b=ROOT/"posts"/p["category"]/p["slug"]
  html=(b/"index.html").read_text(encoding="utf-8")
  svg=(b/"assets/cover.svg").read_text(encoding="utf-8")
  js=(b/"assets/plot.js").read_text(encoding="utf-8")
  ev=json.loads((b/"evidence.json").read_text(encoding="utf-8"))
  assert html.count("<h1")==1 and html.index('id="overview"')<html.index('id="question"')
  assert html.count('<math')>=10 and html.count('class="step-note"')>=5
  assert "<svg" in html and "<title>" in svg and "<desc>" in svg
  assert 'id="parameter"' in html and "svgGraph" in js
  assert ev["source"]["pages"]==p["source_pages"]
  assert "题源参考答案" in ev["answer"]["official"]
def test_q20_endpoint_envelope():
 for a in (.5,2,4,6,12,18):
  maximum=max(a,8-a)
  assert all(x**3-a*x+a<=maximum+1e-10 for x in (2*i/300 for i in range(301)))
def test_q21_a_minus_twelve_included():
 B=lambda t:t-1/t-2*math.log(t)
 for t in (1.01,1.05,1.3,2,3):
  assert 4*(t-1)**3-12*B(t)>0
 assert 4*.05**3-16*B(1.05)<0
def test_q22_R_strictly_decreases():
 R=lambda x:4*((1+x)*math.log1p(x)-x)/x**2
 values=[R(x) for x in (.01,.1,.5,1,2,10,100)]
 assert all(0<v<2 for v in values)
 assert all(a>b for a,b in zip(values,values[1:]))
def test_q23_boundary():
 for a in (-1,0,1):
  assert all(math.exp(x)-a*x-1>=-1e-10 for x in (i/100 for i in range(251)))
 assert math.exp(.01)-1.5*.01-1<0
def test_q24_boundary():
 F=lambda a,x:a*x*math.log(x)-x**a+1
 assert all(F(a,1+i/1000)<0 for a in (2,2.5,3) for i in range(1,801))
 assert F(1.5,1.01)>0
