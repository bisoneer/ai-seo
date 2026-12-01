#!/usr/bin/env python3
"""Snapshot the search-critical parts of key pages, then compare snapshots to catch silent changes.

Usage:
  python3 page_drift.py snapshot --url-file urls-priority.txt > seo/drift/2026-12-01.json
  python3 page_drift.py compare --baseline seo/drift/2026-11-24.json --current seo/drift/2026-12-01.json
  python3 page_drift.py compare --baseline seo/drift/2026-11-24.json --url-file urls-priority.txt
The last form takes a fresh snapshot and compares it in one step (add --save FILE to keep it).
Per page: status, final URL after redirects, canonical, meta and header robots, title, meta
description, H1s, JSON-LD types and parse errors, word count, internal link count.
Changes are graded by what they can do to search, not by page quality:
  critical  page gone or erroring, new redirect, noindex added, canonical moved
  high      title or H1 changed, JSON-LD types removed, new JSON-LD parse errors
  medium    description changed, word count or internal links moved 20% or more
  info      noindex removed, JSON-LD types added, URL added, URL not checked this run
compare exits 1 when anything is critical, so a scheduled run can flag it. Raw HTML only (no JS):
a change on a JavaScript-built page must be confirmed in a rendered browser before it is reported.
Sequential, 1 second gap.
"""
import argparse
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import page_facts  # noqa: E402
import url_check  # noqa: E402

SEVERITY = ("critical", "high", "medium", "info")
SHIFT = 0.2


def fetch_chain(url, max_hops=10):
    """Follow redirects one hop at a time; return (chain, status, headers, body) or an error string."""
    chain, current = [url], url
    for _ in range(max_hops + 1):
        try:
            status, headers, body = url_check.fetch_once(current)
        except Exception as e:  # DNS, TLS and timeouts are findings
            return chain, None, {}, "", f"{type(e).__name__}: {e}"
        loc = headers.get("location")
        if status in (301, 302, 303, 307, 308) and loc:
            nxt = urllib.parse.urljoin(current, loc)
            if nxt in chain:
                return chain + [nxt], status, headers, "", "redirect loop"
            chain.append(nxt)
            current = nxt
            continue
        return chain, status, headers, body, None
    return chain, None, {}, "", "too many redirects"


def facts(url, chain, status, headers, body, error=None):
    if error:
        return {"url": url, "status": status, "error": error, "final_url": chain[-1]}
    head = url_check.analyze(url, chain, status, headers, body)
    page = page_facts.extract(head["final_url"], body)
    return {"url": url, "status": status, "final_url": head["final_url"], "hops": head["hops"],
            "canonical": head["canonical"], "robots": head["robots"],
            "noindex": "noindex" in (head["robots"] or ""),
            "title": page["title"], "meta_description": page["meta_description"], "h1": page["h1"],
            "jsonld_types": page["jsonld_types"], "jsonld_errors": page["jsonld_errors"],
            "word_count": page["word_count"], "internal_links": len(page["internal_links"])}


def snapshot(urls, pause=1.0):
    pages = []
    for i, u in enumerate(urls):
        if i:
            time.sleep(pause)
        pages.append(facts(u, *fetch_chain(u)))
    return {"taken_on": dt.datetime.now().isoformat(timespec="seconds"), "count": len(pages), "pages": pages}


def _norm(u):
    return url_check._norm(u) if u else None


def _moved(a, b):
    if not a and not b:
        return False
    if not a or not b:
        return True
    return abs(b - a) / max(a, 1) >= SHIFT


def diff_page(old, new):
    url, out = old["url"], []

    def add(sev, field, before, after, note):
        out.append({"url": url, "severity": sev, "field": field, "before": before, "after": after, "note": note})

    if new.get("error") and not old.get("error"):
        add("critical", "fetch", old.get("status"), new["error"], "Page could not be fetched.")
        return out
    if old.get("error") or new.get("error"):
        if old.get("error") and not new.get("error"):
            add("info", "fetch", old["error"], new.get("status"), "Page is reachable again.")
        return out
    os_, ns = old.get("status"), new.get("status")
    if os_ != ns:
        sev = "critical" if (ns or 0) >= 400 or (os_ == 200 and ns != 200) else "info"
        add(sev, "status", os_, ns, "Status changed.")
    if _norm(old.get("final_url")) != _norm(new.get("final_url")):
        add("critical", "final_url", old.get("final_url"), new.get("final_url"), "Page now ends somewhere else.")
    if not old.get("noindex") and new.get("noindex"):
        add("critical", "robots", old.get("robots"), new.get("robots"), "noindex added.")
    elif old.get("noindex") and not new.get("noindex"):
        add("info", "robots", old.get("robots"), new.get("robots"), "noindex removed.")
    if _norm(old.get("canonical")) != _norm(new.get("canonical")):
        add("critical", "canonical", old.get("canonical"), new.get("canonical"), "Canonical changed.")
    if (old.get("title") or "").strip() != (new.get("title") or "").strip():
        add("high", "title", old.get("title"), new.get("title"), "Title changed.")
    if (old.get("h1") or []) != (new.get("h1") or []):
        add("high", "h1", old.get("h1"), new.get("h1"), "H1 changed.")
    removed = sorted(set(old.get("jsonld_types") or []) - set(new.get("jsonld_types") or []))
    added = sorted(set(new.get("jsonld_types") or []) - set(old.get("jsonld_types") or []))
    if removed:
        add("high", "jsonld_types", removed, None, "Structured data types removed.")
    if added:
        add("info", "jsonld_types", None, added, "Structured data types added.")
    if (new.get("jsonld_errors") or 0) > (old.get("jsonld_errors") or 0):
        add("high", "jsonld_errors", old.get("jsonld_errors"), new.get("jsonld_errors"), "New JSON-LD parse errors.")
    if (old.get("meta_description") or "").strip() != (new.get("meta_description") or "").strip():
        add("medium", "meta_description", old.get("meta_description"), new.get("meta_description"),
            "Description changed.")
    for field in ("word_count", "internal_links"):
        if _moved(old.get(field), new.get(field)):
            add("medium", field, old.get(field), new.get(field), f"{field.replace('_', ' ')} moved 20% or more.")
    return out


def compare(base, cur):
    old = {_norm(p["url"]): p for p in base.get("pages", [])}
    new = {_norm(p["url"]): p for p in cur.get("pages", [])}
    changes = []
    for k, p in old.items():
        if k not in new:
            changes.append({"url": p["url"], "severity": "info", "field": "url", "before": p["url"],
                            "after": None, "note": "Not checked this run (not in the current URL list)."})
        else:
            changes.extend(diff_page(p, new[k]))
    for k, p in new.items():
        if k not in old:
            changes.append({"url": p["url"], "severity": "info", "field": "url", "before": None,
                            "after": p["url"], "note": "URL added since the baseline."})
    changes.sort(key=lambda c: (SEVERITY.index(c["severity"]), c["url"], c["field"]))
    changed_urls = {c["url"] for c in changes}
    return {"baseline_taken_on": base.get("taken_on"), "current_taken_on": cur.get("taken_on"),
            "pages_compared": len(set(old) & set(new)),
            "pages_unchanged": len([k for k in set(old) & set(new) if old[k]["url"] not in changed_urls]),
            "counts": {s: sum(1 for c in changes if c["severity"] == s) for s in SEVERITY},
            "changes": changes}


def read_urls(path):
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["snapshot", "compare"])
    ap.add_argument("--url-file")
    ap.add_argument("--baseline")
    ap.add_argument("--current")
    ap.add_argument("--save", help="with compare --url-file: also write the fresh snapshot here")
    a = ap.parse_args()
    if a.command == "snapshot":
        if not a.url_file:
            sys.exit("--url-file is required")
        json.dump(snapshot(read_urls(a.url_file)), sys.stdout, indent=2)
        print()
        return 0
    if not a.baseline or not (a.current or a.url_file):
        sys.exit("compare needs --baseline and either --current or --url-file")
    base = json.loads(pathlib.Path(a.baseline).read_text(encoding="utf-8"))
    if a.current:
        cur = json.loads(pathlib.Path(a.current).read_text(encoding="utf-8"))
    else:
        cur = snapshot(read_urls(a.url_file))
        if a.save:
            pathlib.Path(a.save).write_text(json.dumps(cur, indent=2) + "\n", encoding="utf-8")
    result = compare(base, cur)
    json.dump(result, sys.stdout, indent=2)
    print()
    return 1 if result["counts"]["critical"] else 0


if __name__ == "__main__":
    sys.exit(main())
