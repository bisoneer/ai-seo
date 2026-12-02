#!/usr/bin/env python3
"""Find pages that redirect or change content based on the visitor's browser language.

Usage:
  python3 lang_redirect_probe.py --urls https://example.com/ https://example.com/pricing
  python3 lang_redirect_probe.py --url-file urls-priority.txt --languages en de ja fr > seo/hreflang/redirects.json

Each URL is fetched once with no Accept-Language header (how Google says Googlebot usually
crawls: from the US, without that header), then once per language in --languages. Redirects are
not followed, so the first answer is what gets compared.
  AUTO_REDIRECT_BY_LANGUAGE (WARN)  the status or redirect target changes with the language.
                                    Google advises against automatic language redirects, because
                                    they can stop users and search engines seeing every version.
  CONTENT_VARIES_BY_LANGUAGE (WARN) same URL, 200 each time, but the <html lang> or <title> changes,
                                    so Google may only ever see one version.
  BASELINE_REDIRECTS (INFO)         the no-header request itself redirects; that target is what
                                    Googlebot sees.
  VARY_ACCEPT_LANGUAGE (INFO)       the server says its answer depends on Accept-Language.
Requests run one at a time, --delay apart (1 + number of languages per URL). Read-only.
"""
import argparse
import json
import re

import _hreflang as h


def snapshot(res):
    body = res.get("body") or ""
    p = h.parse_page(body) if res.get("status") == 200 else None
    title = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
    return {"status": res.get("status"), "location": res["headers"].get("location"),
            "content_language": res["headers"].get("content-language"),
            "vary": res["headers"].get("vary", ""),
            "lang": p.lang if p else None,
            "title": re.sub(r"\s+", " ", title.group(1)).strip()[:150] if title else None,
            "error": res.get("error")}


def probe(fetcher, url, languages):
    base = snapshot(fetcher.get(url, use_cache=False))
    variants = {lang: snapshot(fetcher.get(url, headers={"Accept-Language": lang}, use_cache=False))
                for lang in languages}
    rows = []
    if base["status"] in (301, 302, 303, 307, 308):
        rows.append({"level": "INFO", "flag": "BASELINE_REDIRECTS", "url": url,
                     "detail": f"with no Accept-Language it answers {base['status']} to {base['location']}"})
    moved = {lang: v for lang, v in variants.items()
             if (v["status"], v["location"]) != (base["status"], base["location"])}
    if moved:
        rows.append({"level": "WARN", "flag": "AUTO_REDIRECT_BY_LANGUAGE", "url": url,
                     "detail": "; ".join(f"{lang}: {v['status']} {v['location'] or ''}".strip()
                                         for lang, v in moved.items())})
    changed = {lang: v for lang, v in variants.items()
               if v["status"] == 200 and base["status"] == 200
               and (v["lang"], v["title"]) != (base["lang"], base["title"])}
    if changed:
        rows.append({"level": "WARN", "flag": "CONTENT_VARIES_BY_LANGUAGE", "url": url,
                     "detail": "; ".join(f"{lang}: lang={v['lang']} title={v['title']!r}" for lang, v in changed.items())})
    if "accept-language" in (base["vary"] or "").lower():
        rows.append({"level": "INFO", "flag": "VARY_ACCEPT_LANGUAGE", "url": url,
                     "detail": f"Vary: {base['vary']}"})
    return {"url": url, "baseline": base, "by_language": variants}, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls", nargs="*", default=[])
    ap.add_argument("--url-file")
    ap.add_argument("--languages", nargs="+", default=["en", "de", "fr", "es", "ja"])
    ap.add_argument("--delay", type=float, default=2.0)
    a = ap.parse_args()
    urls = h.read_urls(a.urls, a.url_file)
    if not urls:
        ap.error("give --urls or --url-file")
    fetcher = h.Fetcher(a.delay)
    results, rows = [], []
    for url in urls:
        r, f = probe(fetcher, url, a.languages)
        results.append(r)
        rows += f
    print(json.dumps({"summary": {"urls": len(urls), "warnings": sum(1 for r in rows if r["level"] == "WARN")},
                      "findings": rows, "results": results}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
