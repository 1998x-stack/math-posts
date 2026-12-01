#!/usr/bin/env python3
"""Fail closed for missing links, articles, skills or forbidden production copy."""
from __future__ import annotations
from pathlib import Path
from bs4 import BeautifulSoup
import argparse
import importlib.util,json,sys,re
from urllib.parse import urlparse,urljoin,unquote
from build_site import ROOT,data,DEFAULT_URL,article_url,archive_page_count,archive_page_url,ARCHIVE_PAGE_SIZE,HOME_PAGE_SIZE,load_specials,enrich_special_head,series_search_records
from sync_skills import run as check_mirrors

BAD_COPY=['原创图解 · 单文件离线 HTML','用直觉 → 图示 → 数学 → 工程实现，理解残差网络 · 参考 Colah 风格，非原文翻译','原创教程 · 单 HTML 文件','参考 Colah 风格，非原文翻译','原创 SVG，可在浏览器内放大','图形均为独立绘制的 SVG，可无损放大','文章中的教学简化已单独注明']



def check_article_layout(html: str, filename: str) -> None:
    """Catch document-mode, heading-order, print and reduced-motion regressions."""
    doctypes = re.findall(r'<!doctype\s+html\s*>', html, re.IGNORECASE)
    assert len(doctypes) == 1, f'{filename}: expected one HTML5 doctype, found {len(doctypes)}'
    soup = BeautifulSoup(html, 'html.parser')
    styles = '\n'.join(style.get_text() for style in soup.find_all('style'))
    assert re.search(r'@media\s+print\s*\{', styles), f'{filename}: missing valid print stylesheet'
    assert re.search(r'@media\s*\(\s*prefers-reduced-motion\s*:', styles), f'{filename}: missing reduced-motion stylesheet'
    assert not re.search(r'@media\s*\(\s*print\s*\)', styles), f'{filename}: invalid @media(print) syntax'
    headings = list(soup.find_all(re.compile(r'^h[1-6]$')))
    for previous, current in zip(headings, headings[1:]):
        if int(current.name[1]) > int(previous.name[1]) + 1:
            label = current.get_text(" ", strip=True)[:70]
            raise AssertionError(f'{filename}: heading skips {previous.name} to {current.name}: {label}')


def source_articles(root=ROOT):
    spec=importlib.util.spec_from_file_location('upstream_validator',root/'skills/math-visual-posts/scripts/validate.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    _,posts,_=data(root)
    for p in posts:
        if p['status']!='published':continue
        f=root/'posts'/p['category']/p['slug']/'index.html'
        article=f.read_text(encoding='utf-8')
        check_article_layout(article, str(f.relative_to(root)))
        for bad in BAD_COPY:
            assert bad not in article,f'Forbidden production text: {bad} in {f}'
        result=mod.validate(f)
        assert result['pass'],result
        assert (f.parent/'evidence.json').exists()
        assert len(list((f.parent/'assets').glob('*.svg'))) >= 1,'Need an original SVG cover'
        print('ARTICLE OK',p['slug'],result['counts'])


def published_site(out:Path,base:str=DEFAULT_URL,require_pdfs:bool=False):
    cats,posts,_=data(ROOT)
    pub=[p for p in posts if p['status']=='published']
    expect=['index.html','archive/index.html','topics/index.html','question-types/index.html','404.html','sitemap.xml','feed.xml','posts.json','specials-search.json','robots.txt']+[f'categories/{c["slug"]}/index.html' for c in cats]+[article_url(p)+'index.html' for p in pub]
    expect += [archive_page_url(i)+'index.html' for i in range(2,archive_page_count(posts)+1)]
    papers=json.loads((ROOT/'content/papers.json').read_text(encoding='utf-8'))
    public_papers=[paper for paper in papers if any(p['paper_id']==paper['id'] and p['status']=='published' for p in posts)]
    expect += ['papers/index.html']+[f'papers/{paper["id"]}/index.html' for paper in public_papers]
    # Validate every specialty series against the same registry used by the builder.
    specials=load_specials(ROOT)
    special_urls=[]
    for item in specials:
        slug=item['slug']
        src=ROOT/'specials'/slug
        dst=out/'specials'/slug
        for page in item['pages']:
            path=f'specials/{slug}/{page}'
            expect.append(path)
            url=f'specials/{slug}/'+('' if page=='index.html' else page)
            canonical=base.rstrip('/')+'/'+url
            original=(ROOT/path).read_text(encoding='utf-8')
            published=(out/path).read_text(encoding='utf-8')
            assert published==enrich_special_head(original,canonical,item['description']),f'Unexpected special page mutation: {path}'
            head=BeautifulSoup(published,'html.parser').head
            assert len(head.select('link[rel="canonical"]'))==1,(path,'canonical count')
            assert head.select_one('link[rel="canonical"]')['href']==canonical,(path,'canonical URL')
            assert len(head.select('meta[property="og:url"]'))==1,(path,'OpenGraph URL')
            assert head.select_one('meta[property="og:url"]')['content']==canonical,(path,'OpenGraph canonical mismatch')
            special_urls.append(f'specials/{slug}/'+('' if page=='index.html' else page))
        for folder in item['asset_dirs']:
            source=src/folder
            published=dst/folder
            expected_files={p.relative_to(source) for p in source.rglob('*') if p.is_file()}
            public_files={p.relative_to(published) for p in published.rglob('*') if p.is_file()}
            assert expected_files==public_files,f'Missing or extra assets: {slug}/{folder}'
            for rel in expected_files:
                assert (source/rel).read_bytes()==(published/rel).read_bytes(),f'Changed asset: {slug}/{folder}/{rel}'
    indexed=json.loads((out/'specials-search.json').read_text(encoding='utf-8'))
    assert indexed==series_search_records(ROOT,specials),'Specialty search index differs from declared public pages'
    assert len({x['url'] for x in indexed})==len(indexed),'Duplicate specialty search URLs'
    home_soup=BeautifulSoup((out/'index.html').read_text(encoding='utf-8'),'html.parser')
    sections=home_soup.select('#special-series')
    assert len(sections)==1,'Require one homepage specialty gallery'
    cards=sections[0].select('.special-card')
    assert len(cards)==len(specials),'Every specialty series must have one card'
    card_links=[a['href'] for card in cards for a in card.select('h3 a[href]')]
    assert card_links==[f'specials/{item["slug"]}/' for item in specials], 'Specialty order or URLs diverge from manifest'
    sitemap_text=(out/'sitemap.xml').read_text(encoding='utf-8')
    for url in special_urls:
        assert url in sitemap_text,f'Missing special sitemap URL: {url}'
    for f in expect:assert (out/f).is_file(),f'Missing output: {f}'
    sitemap=(out/'sitemap.xml').read_text(encoding='utf-8')
    assert '/topics/' in sitemap,'Knowledge map absent from sitemap'
    assert '/question-types/' in sitemap,'Question-type index absent from sitemap'
    assert '/papers/' in sitemap,'Paper atlas absent from sitemap'
    for paper in public_papers:
        assert f'/papers/{paper["id"]}/' in sitemap,f'Paper route absent from sitemap: {paper["id"]}'
    for paper in papers:
        if paper not in public_papers:
            assert f'/papers/{paper["id"]}/' not in sitemap,f'Draft-only paper leaked: {paper["id"]}'
    for p in pub:assert article_url(p) in sitemap,p
    for i in range(1,archive_page_count(posts)+1):
        assert archive_page_url(i) in sitemap,f'Missing archive page {i} in sitemap'
        page=out/archive_page_url(i)/'index.html'
        soup=BeautifulSoup(page.read_text(encoding='utf-8'),'html.parser')
        assert len(soup.select('.archive-entry')) <= ARCHIVE_PAGE_SIZE,f'Archive page {i} exceeds thumbnail budget'
    home=BeautifulSoup((out/'index.html').read_text(encoding='utf-8'),'html.parser')
    assert len(home.select('.index-card')) <= HOME_PAGE_SIZE,'Homepage embeds too many index thumbnails'
    for p in posts:
        if p['status']=='draft':
            assert article_url(p) not in sitemap,f'Leaked draft {p}'
            for paper in public_papers:
                public=(out/'papers'/paper['id']/'index.html').read_text(encoding='utf-8')
                assert article_url(p) not in public,f'Leaked draft into paper page: {p["slug"]}'
    bad=[]
    anchor_cache={}
    def page_ids(page:Path):
        if page not in anchor_cache:
            anchor_cache[page]={node.get('id') for node in BeautifulSoup(page.read_text(encoding='utf-8'),'html.parser').select('[id]')}
        return anchor_cache[page]
    for path in out.rglob('*.html'):
        soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
        if len(soup.select('h1')) != 1:bad.append(f'{path}: expected 1 H1')
        if not soup.find('main'):bad.append(f'{path}: no main')
        ids=[x.get('id') for x in soup.select('[id]')]
        if len(ids)!=len(set(ids)):bad.append(f'{path}: duplicate ids')
        for link in soup.select('a[href],link[href],script[src],img[src],source[src],object[data]'):
            href=link.get('href') or link.get('src') or link.get('data') or ''
            if not href or href.startswith(('mailto:','tel:','data:','javascript:')):continue
            parsed=urlparse(href)
            if parsed.scheme or parsed.netloc or href.startswith('//'):continue
            dest=(path.parent/unquote(parsed.path)).resolve() if parsed.path else path.resolve()
            if dest.is_dir():dest/= 'index.html'
            if not dest.is_relative_to(out.resolve()):
                bad.append(f'out-of-root link: {path.relative_to(out)} -> {href}')
                continue
            if not dest.is_file():
                bad.append(f'broken link: {path.relative_to(out)} -> {href}')
                continue
            if link.name=='a' and parsed.fragment:
                anchor=unquote(parsed.fragment)
                if anchor not in page_ids(dest):
                    bad.append(f'broken fragment: {path.relative_to(out)} -> {href}')

        if path.parent != out and path.name=='index.html' and 'posts' in path.parts:
            if 'source-code' in path.name:bad.append('never')
    assert not bad,'\n'.join(bad)
    if require_pdfs:
        for p in pub:
            article_dir = out / article_url(p)
            pdf = article_dir / "article.pdf"
            assert pdf.is_file() and pdf.stat().st_size >= 4096, f'Missing PDF: {p["slug"]}'
            assert pdf.open("rb").read(5) == b"%PDF-", f'Invalid PDF header: {p["slug"]}'
            html = BeautifulSoup((article_dir / "index.html").read_text(encoding="utf-8"), "html.parser")
            buttons = html.select('a[data-pdf-download]')
            assert len(buttons) == 1 and buttons[0].get("href") == "article.pdf", (
                f'Missing or duplicated PDF download button: {p["slug"]}'
            )
    assert not any(out.rglob('*.py')) and not any(out.rglob('SKILL.md')) and not any(out.rglob('README.md')),'Non-public tooling leaked into site'
    print('SITE OK',len(list(out.rglob('*.html'))),'HTML pages and',len(pub),'posts')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-pdfs", action="store_true",
                        help="Fail if any published article lacks a PDF or download button")
    args = parser.parse_args()
    check_mirrors(check=True)
    source_articles()
    published_site(ROOT/'_site', require_pdfs=args.require_pdfs)
