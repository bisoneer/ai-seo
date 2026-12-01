#!/usr/bin/env python3
"""Compare no-JS HTML text with browser-rendered text for one URL.

Usage:
  python3 nojs_parity.py --url https://example.com/pricing --rendered rendered.txt --must "$49/mo" "10,000 API calls"
  python3 nojs_parity.py --html-file page.html --rendered rendered.txt --must "$49/mo"
rendered.txt = document.body.innerText captured in a real browser. A saved rendered HTML file
(document.documentElement.outerHTML) also works; its visible text is extracted the same way.
--must takes one or more phrases and can be repeated.
Exit code 1 when verdict is FAIL (a result, not a crash).
"""
import argparse
import json
import pathlib
import sys
import urllib.request
import zlib
from html.parser import HTMLParser

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SKIP = {"script", "style", "template", "svg", "head"}


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth, self.parts = 0, []

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.depth = 0  # recover from an unclosed <head>
        elif tag in SKIP:
            self.depth += 1

    def handle_endtag(self, tag):
        if tag in SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth:
            self.parts.append(data)


def visible_text(html):
    p = _TextExtractor()
    p.feed(html)
    return " ".join(" ".join(p.parts).split())


def _norm(s):
    return " ".join(s.lower().split())


def parity(raw_text, rendered_text, phrases):
    raw_n, ren_n = _norm(raw_text), _norm(rendered_text)
    raw_words, ren_words = len(raw_n.split()), len(ren_n.split())
    ratio = round(raw_words / ren_words, 2) if ren_words else None
    checks = [{"phrase": ph, "in_raw": _norm(ph) in raw_n, "in_rendered": _norm(ph) in ren_n} for ph in phrases]
    js_only = [c["phrase"] for c in checks if c["in_rendered"] and not c["in_raw"]]
    verdict = "FAIL" if js_only or (ratio is not None and ratio < 0.5) else "PASS"
    return {"raw_words": raw_words, "rendered_words": ren_words, "ratio": ratio,
            "phrases": checks, "js_only_phrases": js_only, "verdict": verdict}


def fetch_html(url, ua=BROWSER_UA):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return _gunzip(resp.read(3_000_000)).decode("utf-8", "replace")


def rendered_text(content):
    """innerText as-is; rendered HTML reduced to its visible text."""
    head = content.lstrip()[:500].lower()
    if head.startswith("<!doctype") or head.startswith("<html") or "<body" in content[:5000].lower():
        return visible_text(content)
    return content


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url")
    ap.add_argument("--html-file")
    ap.add_argument("--rendered", required=True)
    ap.add_argument("--must", nargs="+", action="extend", default=[])
    ap.add_argument("--ua", default=BROWSER_UA)
    a = ap.parse_args()
    if a.html_file:
        html = pathlib.Path(a.html_file).read_text(encoding="utf-8", errors="replace")
    elif a.url:
        html = fetch_html(a.url, a.ua)
    else:
        ap.error("give --url or --html-file")
    rendered = rendered_text(pathlib.Path(a.rendered).read_text(encoding="utf-8", errors="replace"))
    result = parity(visible_text(html), rendered, a.must)
    result["source"] = a.url or a.html_file
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["verdict"] == "FAIL" else 0)


if __name__ == "__main__":
    main()
