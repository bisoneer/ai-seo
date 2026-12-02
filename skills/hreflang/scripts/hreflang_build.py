#!/usr/bin/env python3
"""Generate hreflang annotations from a plain list of language versions.

Usage:
  python3 hreflang_build.py --in versions.csv --format html > seo/hreflang/tags.html
  python3 hreflang_build.py --in versions.csv --format sitemap > seo/hreflang/sitemap-hreflang.xml
  python3 hreflang_build.py --in versions.csv --format header
  python3 hreflang_build.py --in versions.csv --format html --x-default en

Input CSV columns: set, hreflang, url. One row per language version; rows with the same "set" are
versions of the same page. Example:
  set,hreflang,url
  home,en,https://example.com/
  home,de,https://example.com/de/
  home,x-default,https://example.com/
--x-default CODE adds an x-default entry pointing at that code's URL in every set that lacks one.

Pick one output method; Google treats HTML tags, HTTP Link headers and sitemaps as equivalent and
says using more than one has no benefit. Every version gets the full set, including itself.
The script refuses to write anything when a code is invalid, a URL is relative, one set gives two
URLs for one code, or a URL sits in two sets, and lists every problem instead. Read-only: it
prints, and you ship.
"""
import argparse
import csv
import html
import io
import sys
from collections import OrderedDict

import _hreflang as h


def load(rows, x_default=None):
    """Return (sets, problems). sets: OrderedDict set -> OrderedDict code -> url."""
    sets, problems, owner = OrderedDict(), [], {}
    for i, row in enumerate(rows, start=2):
        name = (row.get("set") or "").strip()
        raw = (row.get("hreflang") or "").strip()
        url = (row.get("url") or "").strip()
        if not (name and raw and url):
            problems.append(f"line {i}: needs set, hreflang and url")
            continue
        code, issues = h.check_code(raw)
        for level, flag, msg in issues:
            if level == "ERROR":
                problems.append(f"line {i}: {flag}: {msg}")
            else:
                print(f"line {i}: {flag}: {msg}", file=sys.stderr)
        if not code:
            continue
        if not h.is_absolute(url):
            problems.append(f"line {i}: '{url}' is not a fully qualified URL")
            continue
        s = sets.setdefault(name, OrderedDict())
        if code in s and s[code] != url:
            problems.append(f"line {i}: set '{name}' already has {code} -> {s[code]}")
            continue
        s[code] = url
        if code != "x-default":
            prev = owner.setdefault(h.norm_url(url), name)
            if prev != name:
                problems.append(f"line {i}: {url} is in set '{prev}' and set '{name}'")
    if x_default:
        want = h.check_code(x_default)[0]
        for name, s in sets.items():
            if "x-default" not in s:
                if want in s:
                    s["x-default"] = s[want]
                else:
                    problems.append(f"set '{name}': no '{x_default}' version to use as x-default")
    for name, s in sets.items():
        if len([c for c in s if c != "x-default"]) < 2:
            print(f"set '{name}': only one language version; hreflang needs at least two", file=sys.stderr)
    return sets, problems


def pages(sets):
    """Yield (page_url, ordered [(code, url)]) once per distinct non-x-default URL."""
    for s in sets.values():
        entries = list(s.items())
        seen = set()
        for code, url in entries:
            if code == "x-default" or url in seen:
                continue
            seen.add(url)
            yield url, entries


def render_html(sets):
    out = []
    for url, entries in pages(sets):
        out.append(f"<!-- {url} -->")
        out += [f'<link rel="alternate" hreflang="{c}" href="{html.escape(u, quote=True)}" />' for c, u in entries]
        out.append("")
    return "\n".join(out)


def render_header(sets):
    out = []
    for url, entries in pages(sets):
        out.append(f"# {url}")
        out.append("Link: " + ", ".join(f'<{u}>; rel="alternate"; hreflang="{c}"' for c, u in entries))
        out.append("")
    return "\n".join(out)


def render_sitemap(sets):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
           '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    n = 0
    for url, entries in pages(sets):
        n += 1
        out.append(f"  <url>\n    <loc>{html.escape(url, quote=False)}</loc>")
        out += [f'    <xhtml:link rel="alternate" hreflang="{c}" href="{html.escape(u, quote=True)}" />'
                for c, u in entries]
        out.append("  </url>")
    out.append("</urlset>")
    if n > 50000:
        print(f"{n} URLs: split into sitemaps of at most 50,000 URLs and 50MB uncompressed", file=sys.stderr)
    return "\n".join(out) + "\n"


RENDER = {"html": render_html, "header": render_header, "sitemap": render_sitemap}


def build(text, fmt, x_default=None):
    sets, problems = load(list(csv.DictReader(io.StringIO(text))), x_default)
    if problems:
        return None, problems
    return RENDER[fmt](sets), []


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--in", dest="infile", required=True, help="CSV with set, hreflang, url columns")
    ap.add_argument("--format", choices=list(RENDER), default="html")
    ap.add_argument("--x-default", help="Language code whose URL becomes x-default where none is given")
    a = ap.parse_args()
    with open(a.infile, encoding="utf-8-sig") as f:
        text = f.read()
    out, problems = build(text, a.format, a.x_default)
    if problems:
        print("Nothing written. Fix these first:", file=sys.stderr)
        for p in problems:
            print("  " + p, file=sys.stderr)
        sys.exit(1)
    sys.stdout.write(out)


if __name__ == "__main__":
    main()
