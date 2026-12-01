#!/usr/bin/env python3
"""Reject mathematical '<' characters that could be parsed as fake HTML tags.

Use --fix to escape only those comparison signs. Real HTML/MathML/SVG tags,
comments, doctypes and JavaScript/CSS bodies remain byte-for-byte unchanged.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HTML = """html head body title meta link base style script noscript main article
section nav header footer aside div span p a b i strong em small mark
h1 h2 h3 h4 h5 h6 ol ul li dl dt dd table caption col colgroup thead tbody
tfoot tr th td button input output form label textarea select option optgroup
figure figcaption img picture source svg canvas video audio iframe embed object
summary details dialog template blockquote pre code kbd samp var sub sup time
wbr br hr cite q address ruby rt rp u s del ins meter progress data"""
SVG = """svg g defs path line rect circle ellipse polygon polyline text tspan
tref textpath title desc symbol use marker clipPath mask pattern image
foreignObject linearGradient radialGradient stop filter feGaussianBlur feOffset
feBlend feColorMatrix feComposite feFlood feMerge feMergeNode feDropShadow
feTurbulence feDisplacementMap feDiffuseLighting feSpecularLighting fePointLight
feDistantLight feSpotLight animate animateMotion animateTransform set"""
MATH = """math mrow mn mi mo mtext mspace msqrt mroot mfrac msub msup msubsup
munder mover munderover mtable mtr mtd mlabeledtr mphantom mpadded menclose
mstyle mfenced mmultiscripts mprescripts none semantics annotation
annotation-xml maction maligngroup malignmark"""
ALLOWED = set((HTML + " " + SVG + " " + MATH).lower().split())
TAG = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9:-]*)(?=[\s/>])")
DOCTYPE = re.compile(r"<!doctype\b", re.I)

def protect_inequalities(html: str) -> tuple[str, int]:
    pieces: list[str] = []
    i = 0
    escaped = 0
    while i < len(html):
        at = html.find("<", i)
        if at == -1:
            pieces.append(html[i:])
            break
        pieces.append(html[i:at])
        i = at
        if html.startswith("<!--", i):
            end = html.find("-->", i + 4)
            if end < 0:
                pieces.append(html[i:])
                break
            pieces.append(html[i:end+3])
            i = end + 3
            continue
        if html.startswith("<![CDATA[", i):
            end = html.find("]]>", i + 9)
            if end < 0:
                pieces.append(html[i:])
                break
            pieces.append(html[i:end+3])
            i = end + 3
            continue
        if DOCTYPE.match(html, i):
            end = html.find(">", i)
            if end >= 0:
                pieces.append(html[i:end+1])
                i = end + 1
                continue
        match = TAG.match(html, i)
        if match and match.group(2).lower() in ALLOWED:
            name = match.group(2).lower()
            quote = None
            k = match.end()
            bad = False
            while k < len(html):
                char = html[k]
                if quote:
                    if char == quote:
                        quote = None
                elif char in ("'", '"'):
                    quote = char
                elif char == ">":
                    break
                elif char == "<":
                    bad = True
                    break
                k += 1
            if not bad and k < len(html):
                pieces.append(html[i:k+1])
                i = k + 1
                if not match.group(1) and name in ("script", "style"):
                    closing = re.search(r"</" + name + r"\s*>", html[i:], re.I)
                    if closing:
                        end = i + closing.end()
                        pieces.append(html[i:end])
                        i = end
                continue
        pieces.append("&lt;")
        escaped += 1
        i += 1
    return "".join(pieces), escaped

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if unsafe comparisons remain")
    parser.add_argument("--fix", action="store_true", help="Escape unsafe comparisons in source files")
    args = parser.parse_args()
    count = 0
    affected = 0
    for directory in ("posts", "specials"):
        for path in sorted((ROOT / directory).rglob("*.html")):
            text = path.read_text(encoding="utf-8")
            fixed, number = protect_inequalities(text)
            if number:
                affected += 1
                count += number
                print(f"{path.relative_to(ROOT)}: {number} unsafe less-than signs")
                if args.fix:
                    path.write_text(fixed, encoding="utf-8")
    print(f"HTML inequality protection: {affected} files, {count} unsafe signs")
    return int(args.check and count > 0)

if __name__ == "__main__":
    raise SystemExit(main())
