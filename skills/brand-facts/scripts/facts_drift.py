#!/usr/bin/env python3
"""Find stale or conflicting brand facts in pages, captured profiles, or AI answer texts.

Usage:
  python3 facts_drift.py --facts brand-facts.json --urls https://acme.io/ https://acme.io/pricing
  python3 facts_drift.py --facts brand-facts.json --from-facts-file
  python3 facts_drift.py --facts brand-facts.json --text-dir captured/   # .html/.htm/.txt files
Findings: STALE (old value present), MISSING_ON_SOURCE (fact's source page lacks every current value),
CONFUSION (brand named alongside another entity's markers). Exit 1 if any finding.
"""
import argparse
import json
import pathlib
import re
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
            self.depth = 0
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


def find_bounded(haystack, needle):
    m = re.search(r"(?<!\w)" + re.escape(_norm(needle)) + r"(?!\w)", haystack)
    return m.start() if m else -1


def scan_text(text, facts):
    low = _norm(text)
    findings = []
    for fact in facts.get("facts", []):
        for stale in fact.get("stale", []):
            i = find_bounded(low, stale)
            if i != -1:
                findings.append({"type": "STALE", "fact": fact["id"], "found": stale,
                                 "context": low[max(0, i - 80): i + 80]})
    aliases = facts.get("aliases") or [facts["brand"]]
    if any(find_bounded(low, a) != -1 for a in aliases):
        for other in facts.get("not_us", []):
            hits = [m for m in other.get("markers", []) if find_bounded(low, m) != -1]
            if hits:
                findings.append({"type": "CONFUSION", "entity": other["name"], "markers": hits})
    return findings


def _same_url(a, b):
    return a.strip().lower().rstrip("/") == b.strip().lower().rstrip("/")


def check_document(doc_id, text, facts):
    findings = scan_text(text, facts)
    low = _norm(text)
    for fact in facts.get("facts", []):
        src, current = fact.get("source_url"), fact.get("current")
        if src and current and _same_url(doc_id, src) and all(find_bounded(low, c) == -1 for c in current):
            findings.append({"type": "MISSING_ON_SOURCE", "fact": fact["id"], "expected_any_of": current})
    return findings


def fetch_html(url):
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return _gunzip(resp.read(3_000_000)).decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--urls", nargs="*", default=[])
    ap.add_argument("--from-facts-file", action="store_true")
    ap.add_argument("--text-dir")
    a = ap.parse_args()
    facts = json.loads(pathlib.Path(a.facts).read_text(encoding="utf-8"))
    docs, report = [], []
    urls = list(a.urls) + (facts.get("check_urls", []) if a.from_facts_file else [])
    for u in urls:
        try:
            docs.append((u, visible_text(fetch_html(u))))
        except Exception as e:  # blocked profiles are common; tell the agent what to do
            report.append({"doc": u, "error": f"{type(e).__name__}: {e}",
                           "hint": "capture in a real browser into facts/captured/ and use --text-dir"})
    if a.text_dir:
        for p in sorted(pathlib.Path(a.text_dir).iterdir()):
            if p.suffix in (".html", ".htm"):
                docs.append((p.name, visible_text(p.read_text(encoding="utf-8", errors="replace"))))
            elif p.suffix == ".txt":
                docs.append((p.name, p.read_text(encoding="utf-8", errors="replace")))
    report = [{"doc": doc, "findings": check_document(doc, text, facts)} for doc, text in docs] + report
    total = sum(len(r.get("findings", [])) for r in report)
    print(json.dumps({"facts_as_of": facts.get("as_of"), "documents": len(docs),
                      "findings_total": total, "report": report}, indent=2))
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
