#!/usr/bin/env python3
"""Check status, redirect chain, canonical and robots directives for a URL list.

Usage:
  python3 url_check.py --url-file urls.txt > url_check.json
  python3 url_check.py --urls https://example.com/a https://example.com/b
Flags: DEAD, REDIRECT_CHAIN (2+ hops), REDIRECT_LOOP, TOO_MANY_REDIRECTS, NOINDEX,
       NO_CANONICAL, CANONICAL_ELSEWHERE (canonical != final URL), UNREACHABLE.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from html.parser import HTMLParser

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # surface 3xx as HTTPError so we can record each hop


OPENER = urllib.request.build_opener(_NoRedirect)


class _HeadParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonical, self.robots = None, []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "link" and "canonical" in a.get("rel", "").lower().split() and self.canonical is None:
            self.canonical = a.get("href", "").strip()
        if tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            self.robots.append(a.get("content", "").lower())


def _norm(url):
    p = urllib.parse.urlsplit(url.strip())
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path or "/", p.query, ""))


def _headers(msg):
    return {k.lower(): ", ".join(msg.get_all(k)) for k in set(msg.keys())}


def fetch_once(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with OPENER.open(req, timeout=20) as resp:
            return resp.status, _headers(resp.headers), _gunzip(resp.read(2_000_000)).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        body = _gunzip(e.read(2_000_000)).decode("utf-8", "replace") if e.fp else ""
        return e.code, _headers(e.headers), body


def analyze(url, chain, status, headers, body):
    final = chain[-1] if chain else url
    hp = _HeadParser()
    hp.feed(body)
    canonical = urllib.parse.urljoin(final, hp.canonical) if hp.canonical else None
    m = re.search(r'<([^>]+)>\s*;\s*rel="?canonical"?', headers.get("link", ""), re.I)
    target = canonical or (m.group(1) if m else None)
    robots = " ".join(hp.robots + [headers.get("x-robots-tag", "").lower()]).strip()
    flags = []
    if status >= 400:
        flags.append("DEAD")
    if len(chain) > 2:
        flags.append("REDIRECT_CHAIN")
    if len(chain) > 1 and urllib.parse.urlsplit(url).path not in ("", "/") \
            and urllib.parse.urlsplit(final).path in ("", "/"):
        flags.append("REDIRECT_TO_HOME")
    if "noindex" in robots:
        flags.append("NOINDEX")
    if status < 400 and not target:
        flags.append("NO_CANONICAL")
    if target and _norm(target) != _norm(final):
        flags.append("CANONICAL_ELSEWHERE")
    return {"url": url, "final_url": final, "status": status, "hops": len(chain) - 1,
            "chain": chain, "canonical": target, "robots": robots, "flags": flags}


def check(url, max_hops=10):
    chain, current = [url], url
    for _ in range(max_hops + 1):
        try:
            status, headers, body = fetch_once(current)
        except Exception as e:  # DNS/TLS/timeout are findings
            return {"url": url, "chain": chain, "error": f"{type(e).__name__}: {e}", "flags": ["UNREACHABLE"]}
        loc = headers.get("location")
        if status in (301, 302, 303, 307, 308) and loc:
            nxt = urllib.parse.urljoin(current, loc)
            if nxt in chain:
                return {"url": url, "chain": chain + [nxt], "status": status, "flags": ["REDIRECT_LOOP"]}
            chain.append(nxt)
            current = nxt
            continue
        return analyze(url, chain, status, headers, body)
    return {"url": url, "chain": chain, "flags": ["TOO_MANY_REDIRECTS"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls", nargs="*", default=[])
    ap.add_argument("--url-file")
    ap.add_argument("--delay", type=float, default=0.5)
    a = ap.parse_args()
    urls = list(a.urls)
    if a.url_file:
        urls += [l.strip() for l in open(a.url_file, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not urls:
        ap.error("give --urls or --url-file")
    results = []
    for url in urls:
        results.append(check(url))
        time.sleep(a.delay)
    json.dump({"checked": len(results), "flagged": sum(1 for r in results if r["flags"]),
               "results": results}, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
