"""Metadata for standalone math series, independent of exam-post records.

Only the document head changes during publishing; the mathematical body is intact.
This module uses the Python standard library so a site build stays reproducible.
"""
from __future__ import annotations
from html import escape, unescape
from html.parser import HTMLParser
import re


class _HeadReader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title_parts = []
        self.description = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag.lower() == "title":
            self.in_title = True
        if tag.lower() == "meta" and (attrs.get("name") or "").lower() == "description":
            self.description = attrs.get("content") or ""

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "title":
            self.in_title = False


def read_special_head(html: str, fallback_description: str) -> tuple[str, str]:
    """Read a real lesson title, not a synthesized or misleading exam label."""
    match = re.search(r"</head\s*>", html, flags=re.IGNORECASE)
    assert match, "Standalone lesson must have a head"
    parser = _HeadReader()
    parser.feed(html[:match.end()])
    title = unescape("".join(parser.title_parts)).strip()
    description = unescape(parser.description).strip() or fallback_description
    assert title and description, "Special page requires a title and description"
    return title, description


def enrich_special_head(html: str, canonical: str, fallback_description: str) -> str:
    """Attach canonical and social preview metadata, keeping the body byte-for-byte."""
    title, description = read_special_head(html, fallback_description)
    head_end = re.search(r"</head\s*>", html, flags=re.IGNORECASE)
    assert head_end, "Standalone lesson must have a closing head"
    before, after = html[:head_end.start()], html[head_end.start():]
    # Replace any author-provided canonical rather than silently keeping an old base URL.
    before = re.sub(
        r"<link\b(?=[^>]*\brel\s*=\s*[\"']canonical[\"'])[^>]*>",
        "", before, flags=re.IGNORECASE,
    )
    if not re.search(r"<meta\b(?=[^>]*\bname\s*=\s*[\"']description[\"'])[^>]*>", before, re.I):
        before += '<meta name="description" content="' + escape(description, quote=True) + '">'
    preview = (
        '<link rel="canonical" href="' + escape(canonical, quote=True) + '">'
        '<meta property="og:type" content="article">'
        '<meta property="og:title" content="' + escape(title, quote=True) + '">'
        '<meta property="og:description" content="' + escape(description, quote=True) + '">'
        '<meta property="og:url" content="' + escape(canonical, quote=True) + '">'
        '<meta name="twitter:card" content="summary">'
    )
    return before + preview + after


def series_search_records(root, series):
    """Discover all public chapter titles using the explicit specialty registry."""
    records = []
    for item in series:
        slug = item["slug"]
        for page in item["pages"]:
            html = (root / "specials" / slug / page).read_text(encoding="utf-8")
            title, description = read_special_head(html, item["description"])
            url = "specials/" + slug + "/" + ("" if page == "index.html" else page)
            records.append({
                "title": title,
                "description": description,
                "series": item["title"],
                "series_description": item["description"],
                "url": url,
                "is_series_index": page == "index.html",
            })
    return records
