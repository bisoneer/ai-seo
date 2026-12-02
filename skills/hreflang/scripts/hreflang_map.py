#!/usr/bin/env python3
"""Map every hreflang annotation a site gives, from all three places Google reads them.

Usage:
  python3 hreflang_map.py --urls https://example.com/ https://example.com/de/ > seo/hreflang/map.json
  python3 hreflang_map.py --url-file urls-priority.txt --out seo/hreflang/map.json
  python3 hreflang_map.py --sitemap https://example.com/sitemap.xml --limit 300 --out seo/hreflang/map.json

For each page it records the status (redirects are not followed), the <html lang>, the canonical,
hreflang <link> tags (and whether each sits inside <head>), hreflang in the HTTP Link header, and
hreflang entries in the sitemap. Alternate URLs named by a fetched page are fetched too (up to
--limit pages), so return links and target status can be checked. --no-follow turns that off.
Same-site links whose first path segment looks like a language code (/de/, /ja, /en-gb/) are kept
as "locale_links" to spot versions nobody annotated. Requests run one at a time, --delay apart.
Read-only. Feed the output to hreflang_check.py.
"""
import argparse
import datetime
import json
import sys
import urllib.parse

import _hreflang as h


def _locale_links(page_url, anchors):
    """Same-host links whose first path segment is a valid language or language-region code."""
    base = urllib.parse.urlsplit(page_url)
    found = set()
    for href in anchors:
        absu = urllib.parse.urljoin(page_url, href)
        p = urllib.parse.urlsplit(absu)
        if p.scheme not in ("http", "https") or p.netloc.lower() != base.netloc.lower():
            continue
        seg = p.path.strip("/").split("/")[0]
        if not seg or len(seg) > 10:
            continue
        code, problems = h.check_code(seg)
        if code and code != "x-default" and not any(lvl == "ERROR" for lvl, _, _ in problems):
            found.add(h.norm_url(urllib.parse.urlunsplit((p.scheme, p.netloc, "/" + seg, "", ""))))
    return sorted(found)


def page_entry(url, res):
    entry = {"url": url, "fetched": True, "status": res["status"], "error": res["error"],
             "location": res["headers"].get("location"),
             "content_type": res["headers"].get("content-type", ""),
             "lang": None, "canonical": None, "canonical_has_hreflang": False,
             "html": [], "header": [], "sitemap": [], "locale_links": []}
    header_alts, header_canon = h.parse_link_header(res["headers"].get("link", ""))
    entry["header"] = [dict(a, abs=urllib.parse.urljoin(url, a["href"])) for a in header_alts]
    if header_canon:
        entry["canonical"] = urllib.parse.urljoin(url, header_canon)
    if res["status"] == 200 and "html" in entry["content_type"].lower():
        p = h.parse_page(res["body"])
        entry["lang"] = p.lang
        if p.canonical:
            entry["canonical"] = urllib.parse.urljoin(url, p.canonical)
        entry["canonical_has_hreflang"] = p.canonical_has_hreflang
        entry["html"] = [dict(a, abs=urllib.parse.urljoin(url, a["href"])) for a in p.alternates]
        entry["locale_links"] = _locale_links(url, p.anchors)
    return entry


def walk_sitemaps(fetcher, roots, max_sitemaps=50):
    """Return ({loc: [annotations]}, [loc order], [errors])."""
    todo, seen, locs, order, errors = list(roots), set(), {}, [], []
    while todo and len(seen) < max_sitemaps:
        sm = todo.pop(0)
        if sm in seen:
            continue
        seen.add(sm)
        res = fetcher.get(sm)
        if res["status"] != 200:
            errors.append({"sitemap": sm, "status": res["status"], "error": res["error"]})
            continue
        try:
            kind, data = h.parse_sitemap(res["body"])
        except Exception as e:
            errors.append({"sitemap": sm, "status": res["status"], "error": f"XML: {e}"})
            continue
        if kind == "index":
            todo += [u for u in data if u not in seen]
        else:
            for loc, alts in data.items():
                if loc not in locs:
                    order.append(loc)
                locs[loc] = [dict(a, abs=a["href"]) for a in alts]
    return locs, order, errors


def build_map(fetcher, urls, sitemaps, limit=300, follow=True, today=None):
    sm_locs, sm_order, sm_errors = walk_sitemaps(fetcher, sitemaps) if sitemaps else ({}, [], [])
    if not urls:
        # Annotated sitemap entries first, so a limit still covers the hreflang clusters.
        urls = [u for u in sm_order if sm_locs[u]] + [u for u in sm_order if not sm_locs[u]]
    pages, queue, queued = {}, list(urls), {h.norm_url(u) for u in urls}
    while queue and len(pages) < limit:
        url = queue.pop(0)
        res = fetcher.get(url)
        entry = page_entry(url, res)
        pages[h.norm_url(url)] = entry
        if follow:
            for a in entry["html"] + entry["header"] + sm_locs.get(url, []):
                if h.is_absolute(a["abs"]) and h.norm_url(a["abs"]) not in queued:
                    queued.add(h.norm_url(a["abs"]))
                    queue.append(a["abs"])
    for loc, alts in sm_locs.items():
        key = h.norm_url(loc)
        if key not in pages:
            if not alts:
                continue
            pages[key] = {"url": loc, "fetched": False, "status": None, "error": None, "location": None,
                          "content_type": "", "lang": None, "canonical": None, "canonical_has_hreflang": False,
                          "html": [], "header": [], "sitemap": [], "locale_links": []}
        pages[key]["sitemap"] = alts
    return {"generated_on": today or datetime.date.today().isoformat(),
            "inputs": {"urls": len(urls), "sitemaps": sitemaps, "limit": limit, "follow": follow},
            "sitemap_errors": sm_errors,
            "not_fetched": [u for u in queue],
            "pages": pages}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls", nargs="*", default=[])
    ap.add_argument("--url-file")
    ap.add_argument("--sitemap", action="append", default=[], help="Sitemap or sitemap index URL (repeatable)")
    ap.add_argument("--limit", type=int, default=300, help="Most pages to fetch (default 300)")
    ap.add_argument("--no-follow", action="store_true", help="Don't fetch alternate URLs outside the input")
    ap.add_argument("--delay", type=float, default=2.0, help="Seconds between requests (default 2)")
    ap.add_argument("--out", help="Write JSON here instead of stdout")
    a = ap.parse_args()
    urls = h.read_urls(a.urls, a.url_file)
    if not urls and not a.sitemap:
        ap.error("give --urls, --url-file, or --sitemap")
    data = build_map(h.Fetcher(a.delay), urls, a.sitemap, a.limit, not a.no_follow)
    for e in data["sitemap_errors"]:
        print(f"sitemap {e['sitemap']}: {e['status'] or e['error']} (check robots.txt Sitemap: lines for the real URL)",
              file=sys.stderr)
    text = json.dumps(data, indent=2, ensure_ascii=False)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        n = sum(1 for p in data["pages"].values() if p["html"] or p["header"] or p["sitemap"])
        print(f"{len(data['pages'])} pages mapped, {n} with hreflang -> {a.out}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
