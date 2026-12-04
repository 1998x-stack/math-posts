"""Editorial and filesystem regression tests for the public specialty catalogue."""
from __future__ import annotations

from pathlib import Path
from bs4 import BeautifulSoup
from scripts.build_site import DEFAULT_URL, ROOT, build_specials, load_specials, enrich_special_head, series_search_records


def test_registry_covers_exactly_the_authored_special_folders():
    series=load_specials(ROOT)
    assert len(series)==9
    assert {x['slug'] for x in series}=={
        'derivative-master-problems','derivative-zero-offset','ellipse-triangle',
        'geometry-transformations','algebra-structures','number-theory',
        'university-calculus','pole-polar','newton-method',
    }
    assert sum(len(item['pages'])-1 for item in series)==75
    assert len({item['order'] for item in series})==len(series)
    assert all(item['title'] and item['description'] for item in series)


def test_special_build_uses_registry_without_leaking_editorial_files(tmp_path:Path):
    series=load_specials(ROOT)
    urls,markup=build_specials(ROOT,tmp_path,DEFAULT_URL)
    assert len(urls)==sum(len(item['pages']) for item in series)
    assert len(set(urls))==len(urls)
    soup=BeautifulSoup(markup,'html.parser')
    assert len(soup.select('#special-series'))==1
    assert len(soup.select('.special-card'))==len(series)
    assert [a['href'] for a in soup.select('.special-card h3 a')]==[
        'specials/'+item['slug']+'/' for item in series
    ]
    assert all(card.select_one('a.route-start') for card in soup.select('.special-card'))
    for item in series:
        slug=item['slug']
        path=tmp_path/'specials'/slug
        assert sorted(p.name for p in path.glob('*.html'))==sorted(item['pages'])
        assert not list(path.rglob('README.md'))
        assert not list(path.rglob('evidence.json'))
        assert not list(path.rglob('*.py'))
        assert not list(path.rglob('source'))
        for name in item['pages']:
            src=(ROOT/'specials'/slug/name).read_text(encoding='utf-8')
            actual=(path/name).read_text(encoding='utf-8')
            route='specials/'+slug+'/'+('' if name=='index.html' else name)
            canonical=DEFAULT_URL+route
            assert actual==enrich_special_head(src,canonical,item['description'])
            head=BeautifulSoup(actual,'html.parser').head
            assert len(head.select('link[rel="canonical"]'))==1
            assert head.select_one('link[rel="canonical"]')['href']==canonical
            assert head.select_one('meta[property="og:url"]')['content']==canonical
    records=series_search_records(ROOT,series)
    assert len(records)==len(urls)
    assert len({record['url'] for record in records})==len(records)
    assert any(
        entry['url'].endswith('/02-sharp-inequality.html') and '最佳常数' in entry['title'] and '最优常数' in entry['series_description']
        for entry in records
    )
    assert all(record['title'] and record['description'] and record['series'] for record in records)
