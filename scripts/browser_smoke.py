#!/usr/bin/env python3
"""Practical browser smoke: responsive Post, SVG, static Three.js fallback, JS errors."""
from __future__ import annotations
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import threading,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'_site'
def run():
    assert (SITE/'index.html').exists(),'build site before browser smoke'
    handler=partial(SimpleHTTPRequestHandler,directory=str(SITE))
    server=ThreadingHTTPServer(('127.0.0.1',0),handler)
    worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
    host=f'http://127.0.0.1:{server.server_address[1]}/'
    posts=json.loads((ROOT/'content/posts.json').read_text(encoding='utf-8'))
    articles=[f"posts/{item['category']}/{item['slug']}/" for item in posts if item['status']=='published']
    papers=json.loads((ROOT/'content/papers.json').read_text(encoding='utf-8'))
    public_papers=[paper for paper in papers if any(
        item['paper_id']==paper['id'] and item['status']=='published' for item in posts
    )]
    paper_paths=[f"papers/{paper['id']}/" for paper in public_papers]
    derivative='specials/derivative-master-problems/'
    derivative_pages=([derivative]+[
        derivative+file.name for file in sorted((SITE/derivative).glob('0*.html'))
    ]) if (SITE/derivative).is_dir() else []
    specials=json.loads((ROOT/'content/specials.json').read_text(encoding='utf-8'))
    special_landings=[f"specials/{item['slug']}/" for item in specials]
    pages=['','archive/','topics/','question-types/','papers/']+paper_paths+articles+derivative_pages+special_landings
    # Source of truth for one-by-one browser QA: every built HTML, not only sample lessons.
    every_html=[str(p.relative_to(SITE)).removesuffix('index.html') for p in sorted(SITE.rglob('*.html'))]
    pages=list(dict.fromkeys([*pages,*every_html]))
    math_geometry=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--disable-dev-shm-usage'])
        try:
            for width in (1440,768,390,360):
                page=browser.new_page(viewport={'width':width,'height':850},reduced_motion='reduce')
                failures=[]
                page.route('https://cdn.jsdelivr.net/**',lambda route:route.abort())
                page.on('pageerror',lambda e:failures.append(str(e)))
                for path in pages:
                    page.goto(host+path,wait_until='domcontentloaded',timeout=30000)
                    page.locator('h1').first.wait_for(timeout=12000)
                    assert page.locator('h1').count()==1,(width,path,'H1')
                    assert page.locator('main').count()==1,(width,path,'main')
                    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),(width,path,'overflow')
                    # Actual layout metrics on every HTML, including all specialist chapters.
                    # Wide formulae may overflow *within* a scrollable math container,
                    # but must never be clipped or force the whole document to overflow.
                    rendered_math=page.evaluate("""() => {
                      const all=[...document.querySelectorAll('math')], findings=[];
                      let blocks=0, inlines=0, scrollable=0, minimumFont=1e9;
                      for (let i=0; i<all.length; i++) {
                        const n=all[i], r=n.getBoundingClientRect(), cs=getComputedStyle(n);
                        const block=n.getAttribute('display')==='block';
                        if (block) blocks++; else inlines++;
                        const font=parseFloat(cs.fontSize);
                        if (Number.isFinite(font)) minimumFont=Math.min(minimumFont,font);
                        let sc=n.parentElement, canScroll=false, isClipped=false;
                        for (let j=0; sc&&j<10; j++,sc=sc.parentElement) {
                          const css=getComputedStyle(sc), box=sc.getBoundingClientRect();
                          if (['auto','scroll'].includes(css.overflowX)) canScroll=true;
                          if (['hidden','clip'].includes(css.overflowX) &&
                              (r.left<box.left-3 || r.right>box.right+3)) isClipped=true;
                          if (sc.tagName==='BODY') break;
                        }
                        if (canScroll) scrollable++;
                        const issues=[];
                        if (n.namespaceURI!=='http://www.w3.org/1998/Math/MathML') issues.push('namespace');
                        if (r.width<2||r.height<2||!Number.isFinite(r.width)||!Number.isFinite(r.height)) issues.push('zero-size');
                        if (isClipped) issues.push('clipped');
                        if (!canScroll&&r.right>innerWidth+3) issues.push('offscreen-unscrollable');
                        if (Number.isFinite(font)&&font<12.5) issues.push('tiny-font');
                        if (issues.length) findings.push({index:i+1,issues,label:(n.getAttribute('aria-label')||n.textContent).slice(0,80)});
                      }
                      return {count:all.length,blocks,inlines,scrollable,
                        minimumFont:minimumFont===1e9?null:minimumFont,issues:findings};
                    }""")
                    math_geometry.append({'path':path or 'index.html','viewport':width,**rendered_math})
                    assert not rendered_math['issues'],(width,path,'MathML visual geometry',rendered_math['issues'][:4])
                    if path == '':
                        assert page.locator('#special-series').count()==1,(width,'special gallery')
                        assert page.locator('.special-card').count()==len(specials),(width,'special count')
                        assert page.locator('.entry-grid > a').count()==4,(width,'navigation count')
                        assert page.locator('a[href="#special-series"]').count()>=1,(width,'special entry route')
                        if width in (1440,390):
                            page.locator('[data-search-input]').fill('最优常数')
                            page.locator('[data-special-search]').wait_for(state='visible',timeout=12000)
                            matches=page.locator('[data-special-results] a')
                            assert matches.count()>0,(width,'missing specialty search matches')
                            assert any(
                                '02-sharp-inequality.html' in href
                                for href in matches.evaluate_all('(nodes)=>nodes.map(n=>n.getAttribute("href"))')
                            ),(width,'best-constant lesson not discoverable')
                            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+1'),(width,'special search overflow')
                            page.locator('[data-category-filter]').select_option('fill-in')
                            assert not page.locator('[data-special-search]').is_visible(),(width,'facets must not imply specialty filtering')
                            page.locator('[data-filter-reset]').click()
                            assert not page.locator('[data-special-search]').is_visible(),(width,'reset should hide specialty matches')
                        if width==1440:
                            tops=page.locator('.entry-grid > a').evaluate_all(
                                '(nodes)=>nodes.map(n=>Math.round(n.getBoundingClientRect().top))'
                            )
                            assert max(tops)-min(tops)<=2,(width,'four entry links should share a row',tops)
                        if width<=390:
                            columns=page.locator('.special-grid .special-card').evaluate_all(
                                '(nodes)=>nodes.map(n=>Math.round(n.getBoundingClientRect().left))'
                            )
                            assert max(columns)-min(columns)<=2,(width,'special cards should stack',columns)
                    if path.startswith(derivative) and path.endswith('.html'):
                        assert page.locator('math[display="block"]').count()>=3,(width,path,'derivative MathML')
                        assert page.locator('math').evaluate_all(
                            "(nodes)=>nodes.every(n=>n.namespaceURI==='http://www.w3.org/1998/Math/MathML' && n.getBoundingClientRect().width>0)"
                        ),(width,path,'MathML dimensions')
                        assert page.locator('svg[data-chart]').is_visible(),(width,path,'live SVG chart')
                        assert page.locator('[data-readout]').count()==1,(width,path,'live calculation')
                    if path.startswith('papers/') and path != 'papers/':
                        assert page.locator('.paper-question').count() >= 1,(width,path,'paper entries')
                        assert page.locator('.paper-question-number').evaluate_all(
                            "(nodes)=>nodes.every(n=>/^第 \\d+ 题$/.test(n.textContent.trim()))"
                        ),(width,path,'original numbering')
                        for draft in (x for x in posts if x['status']=='draft'):
                            assert page.locator(f'a[href*="{draft["slug"]}"]').count()==0,(width,path,'draft link exposed')
                    if '/posts/' in path:
                        assert page.locator('#overview').count()==1,(width,path,'problem-first overview')
                        assert page.locator('#question').count()==1,(width,path,'original question')
                        assert page.locator('#overview').evaluate("(el)=>el.compareDocumentPosition(document.querySelector('#question')) & Node.DOCUMENT_POSITION_FOLLOWING"),(width,path,'overview order')
                        assert page.locator('#solution .step-note').count()==page.locator('#solution li').count(),(width,path,'step explanations')
                        assert page.locator('figure svg').count()>=1,(width,path,'SVG')
                        assert page.locator('math').count()>=1,(width,path,'MathML')
                        assert page.locator('math[aria-label],math[aria-labelledby]').count()==page.locator('math').count(),(width,path,'MathML accessible labels')
                        if 'week12-gaosan-' in path:
                            assert page.locator('math[display="block"]').count() >= 1,(width,path,'display MathML equation')
                            assert page.locator('math').evaluate_all("(nodes)=>nodes.every(n=>n.namespaceURI==='http://www.w3.org/1998/Math/MathML' && n.getBoundingClientRect().width>0 && n.getBoundingClientRect().height>0)"),(width,path,'native MathML namespace and visible geometry')
                        if any(f'jianping-2021-q{n:02d}' in path for n in (4,13,17)):
                            scene=page.locator('[data-three-scene]')
                            scene.wait_for(timeout=5000)
                            page.locator('[data-three-scene][data-ready="false"]').wait_for(timeout=10000)
                            assert scene.locator('.static-scene').is_visible(),(width,path,'visible offline SVG fallback')
                            assert not scene.locator('canvas').is_visible(),(width,path,'canvas hidden when CDN unavailable')
                        if 'q17' in path:
                            assert page.locator('.scene-controls input').count()==0,(width,path,'no inert tetrahedron sliders')
                # The exact threshold buttons must not be rounded to a slider step.
                if width in (1440,390) and derivative_pages:
                    checks=[
                        ('01-parameter-root-count.html',2,'不同正实根 2 个'),
                        ('02-sharp-inequality.html',2,'< 0'),
                        ('04-exponential-logarithmic.html',2,'不同正实根 1 个'),
                        ('05-tangents-from-point.html',1,'切线 1 条')
                    ]
                    for file,index,fragment in checks:
                        page.goto(host+derivative+file,wait_until='domcontentloaded')
                        page.locator('button[data-value]').nth(index).click()
                        assert fragment in page.locator('[data-readout]').inner_text(),(width,file,'exact threshold',fragment)
                # Actual facet interactions (not only static HTML) plus browser Back.
                if width in (1440,390):
                    page.goto(host,wait_until='domcontentloaded')
                    page.locator('[data-facet-filter="concept"]').select_option('vector')
                    page.locator('[data-category-filter]').select_option('fill-in')
                    page.locator('[data-facet-filter="paper"]').select_option('yangpu-2023-mock')
                    page.wait_for_function(
                        "() => document.querySelector('[data-visible-count]')?.textContent.includes('全库')",
                        timeout=15000
                    )
                    cards=page.locator('[data-post-grid] .index-card')
                    assert cards.count()>=1,(width,'vector+fill-in+yangpu returned no results')
                    assert page.url.find('concept=vector')!=-1 and page.url.find('paper=yangpu-2023-mock')!=-1
                    assert cards.all_text_contents() and all('杨浦' in t for t in cards.all_text_contents())
                    page.go_back(wait_until='domcontentloaded')
                    assert page.locator('[data-facet-filter="paper"]').input_value()=='', (width,'Back did not restore paper filter')
                    assert page.locator('[data-category-filter]').input_value()=='fill-in'
                    page.locator('[data-facet-filter="paper"]').select_option('derivative-classics-collection')
                    assert page.locator('[data-no-results]').is_visible(),(width,'zero-result feedback')
                    page.locator('[data-filter-reset]').click()
                    assert page.locator('[data-facet-filter="concept"]').input_value()==''
                    assert page.locator('[data-category-filter]').input_value()==''
                assert not failures,(width,failures)
                page.close()
        finally:browser.close()
    server.shutdown()
    # Full page-by-page visual geometry inventory, downloadable from GitHub Actions.
    report=ROOT/'_audit'/'math-browser.json'
    report.parent.mkdir(parents=True,exist_ok=True)
    report.write_text(json.dumps({'schema_version':1,'pages':math_geometry,
       'summary':{'viewports':[1440,768,390,360],'page_views':len(math_geometry),
       'math_elements':sum(row['count'] for row in math_geometry),
       'pages_with_problems':sum(bool(row['issues']) for row in math_geometry)}},
       ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
    print(f'MathML geometry OK: {len(math_geometry)} page views and '
          f'{sum(row["count"] for row in math_geometry)} rendered MathML elements')
    print(f'Browser smoke OK: {len(pages)} pages ({len(articles)} articles, {len(public_papers)} public papers) x 4 viewport widths + facet navigation')
if __name__=='__main__':run()
