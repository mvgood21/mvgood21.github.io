"""Merged pages (SEO plan 14 C4): data/redirects.json lists old page paths and where their content went.

{"redirects": [{"from": "/apps/trimbox/roof-box/", "to": "/apps/trimbox/pack-before-you-go/#roof-box"}, ...]}
"from" and "to" are root-relative, language-prefixed for English ("/en/apps/...").

The build writes each "from" page as a tiny redirect page (canonical to the target, 0-second meta refresh, one body
link) and treats it as not a page: no wrapping, no sitemap/HTML site map/RSS/llms.txt/content-dates entry, no help
article lists, no site gates (tools/checks.py skips PATHS). GitHub Pages cannot send a 301, so a 0-second refresh
plus canonical is the closest signal Google documents as a permanent redirect.
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = "data/redirects.json"


def _relpath(path):
    return path.lstrip("/") + "index.html"


def load(root=ROOT):
    """{relpath of the old page: target URL path (with fragment)}."""
    p = os.path.join(root, FILE)
    if not os.path.isfile(p): return {}
    with open(p, encoding="utf-8") as f: data = json.load(f)
    out = {}
    for r in data.get("redirects", []):
        src, dst = r["from"], r["to"]
        if not (src.startswith("/") and src.endswith("/") and dst.startswith("/")):
            raise SystemExit(f"{FILE}: want root-relative '/path/' pairs, got {r!r}")
        if dst.split("#", 1)[0] == src:
            raise SystemExit(f"{FILE}: {src} redirects to itself")
        out[_relpath(src)] = dst
    return out


REDIRECTS = load()
PATHS = set(REDIRECTS)


def page_html(relpath, target, site, lang):
    """The redirect page. target is a root-relative path; site is the https origin."""
    abs_target = site + target
    canon = site + target.split("#", 1)[0]
    t = html.escape(abs_target, quote=True)
    text = "이 글은 옮겨졌습니다" if lang == "ko" else "This page has moved"
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{text}</title>
<link rel="canonical" href="{html.escape(canon, quote=True)}">
<meta http-equiv="refresh" content="0; url={t}">
<meta name="viewport" content="width=device-width, initial-scale=1">
</head>
<body>
<p><a href="{t}">{text}: {t}</a></p>
</body>
</html>
'''
