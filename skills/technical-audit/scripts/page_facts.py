#!/usr/bin/env python3
"""Extract on-page facts and the internal link graph for a list of URLs (raw HTML, no JS).

Usage:
  python3 page_facts.py --sitemap https://example.com/sitemap.xml [--limit 200] > facts.json
  python3 page_facts.py --url-file urls.txt > facts.json
Per page: status, title (head only; SVG titles ignored), meta description, canonical, H1 text,
H2 count, JSON-LD @types and parse errors, images missing alt, internal/external links, word count.
Site level: inbound internal link counts, orphans (listed but never linked from listed pages),
links to URLs that are not in the list. Raw HTML only: confirm JS-injected JSON-LD, H1s and text
in a rendered browser before reporting their absence. Sequential, 1 second gap.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SKIP_TEXT = {"script", "style", "noscript", "svg", "template", "head"}


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.title, self.meta_description, self.canonical = [], None, None, None
        self.h1, self.h2_count, self.hrefs, self.images, self.images_missing_alt = [], 0, [], 0, 0
        self.jsonld, self.text, self._buf = [], [], None

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag in ("meta", "link", "img", "br", "hr", "input", "source"):
            self._void(tag, a)
            return
        if tag == "body" and "head" in self.stack:  # </head> is optional in HTML
            self.stack = self.stack[:self.stack.index("head")]
        self.stack.append(tag)
        if tag == "title" and "svg" not in self.stack[:-1] and "body" not in self.stack[:-1] and self.title is None:
            self._buf = ("title", [])
        elif tag == "h1":
            self._buf = ("h1", [])
        elif tag == "h2":
            self.h2_count += 1
        elif tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._buf = ("jsonld", [])

    def _void(self, tag, a):
        if tag == "meta" and a.get("name", "").lower() == "description" and self.meta_description is None:
            self.meta_description = a.get("content", "").strip()
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split() and self.canonical is None:
            self.canonical = a.get("href", "").strip()
        elif tag == "img":
            self.images += 1
            if not a.get("alt", "").strip():
                self.images_missing_alt += 1

    def handle_startendtag(self, tag, attrs):
        self._void(tag, {k: (v or "") for k, v in attrs})

    def handle_endtag(self, tag):
        if self._buf and tag == {"title": "title", "h1": "h1", "jsonld": "script"}[self._buf[0]]:
            kind, parts = self._buf
            val = "".join(parts).strip()
            if kind == "title":
                self.title = re.sub(r"\s+", " ", val)
            elif kind == "h1":
                self.h1.append(re.sub(r"\s+", " ", val))
            else:
                self.jsonld.append(val)
            self._buf = None
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def handle_data(self, data):
        if self._buf:
            self._buf[1].append(data)
        if not SKIP_TEXT & set(self.stack):
            self.text.append(data)


def _types(node, out):
    if isinstance(node, list):
        for n in node:
            _types(n, out)
    elif isinstance(node, dict):
        t = node.get("@type")
        out.update([t] if isinstance(t, str) else (t or []))
        for v in node.values():
            if isinstance(v, (dict, list)):
                _types(v, out)


def _norm(url):
    u = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit((u.scheme, u.netloc.lower(), u.path or "/", u.query, ""))


def extract(url, html):
    pr = _Parser()
    pr.feed(html)
    types, errors = set(), 0
    for block in pr.jsonld:
        try:
            _types(json.loads(block), types)
        except ValueError:
            errors += 1
    host = urllib.parse.urlsplit(url).netloc.lower()
    internal, external = [], 0
    for href in pr.hrefs:
        absu = urllib.parse.urljoin(url, href.strip())
        if not absu.startswith(("http://", "https://")):
            continue
        if urllib.parse.urlsplit(absu).netloc.lower() == host:
            n = _norm(absu)
            if n not in internal:
                internal.append(n)
        else:
            external += 1
    return {"url": url, "title": pr.title, "title_length": len(pr.title or ""),
            "meta_description": pr.meta_description, "meta_description_length": len(pr.meta_description or ""),
            "canonical": pr.canonical, "h1": pr.h1, "h2_count": pr.h2_count, "jsonld_types": sorted(types),
            "jsonld_errors": errors, "images": pr.images, "images_missing_alt": pr.images_missing_alt,
            "internal_links": internal, "external_links": external,
            "word_count": len(re.findall(r"\w+", " ".join(pr.text)))}


def parse_sitemap(xml_text):
    root = ET.fromstring(xml_text.strip())
    kind = root.tag.split("}")[-1]
    locs = [el.text.strip() for el in root.iter() if el.tag.split("}")[-1] == "loc" and el.text]
    return kind, locs


def link_graph(pages):
    listed = [_norm(pg["url"]) for pg in pages]
    inbound = {u: 0 for u in listed}
    unlisted = set()
    for pg in pages:
        src = _norm(pg["url"])
        for target in pg["internal_links"]:
            if target == src:
                continue
            if target in inbound:
                inbound[target] += 1
            else:
                unlisted.add(target)
    return {"inbound": inbound, "orphans": sorted(u for u, n in inbound.items() if n == 0 and u != listed[0]),
            "linked_not_in_list": sorted(unlisted)}


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.geturl(), _gunzip(resp.read()).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, url, ""


def sitemap_urls(url, limit):
    kind, locs = parse_sitemap(fetch(url)[2])
    if kind == "sitemapindex":
        urls = []
        for child in locs:
            time.sleep(1)
            urls += parse_sitemap(fetch(child)[2])[1]
            if len(urls) >= limit:
                break
        locs = urls
    return locs[:limit]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sitemap")
    g.add_argument("--url-file")
    ap.add_argument("--limit", type=int, default=200)
    a = ap.parse_args()
    if a.sitemap:
        urls = sitemap_urls(a.sitemap, a.limit)
    else:
        urls = [u.strip() for u in open(a.url_file, encoding="utf-8") if u.strip()][:a.limit]
    pages = []
    for i, u in enumerate(urls):
        if i:
            time.sleep(1)
        status, final, html = fetch(u)
        rec = extract(final, html) if html else {"url": u, "internal_links": []}
        rec.update({"requested": u, "status": status})
        pages.append(rec)
        print(f"{status} {u}", file=sys.stderr)
    print(json.dumps({"pages": pages, "graph": link_graph(pages)}, indent=2))


if __name__ == "__main__":
    main()
