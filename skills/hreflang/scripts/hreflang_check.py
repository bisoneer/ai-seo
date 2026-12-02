#!/usr/bin/env python3
"""Check an hreflang map against Google's rules and grade each problem.

Usage:
  python3 hreflang_check.py --map seo/hreflang/map.json > seo/hreflang/check.json
  python3 hreflang_check.py --map seo/hreflang/map.json --min-level WARN

ERROR means Google ignores the annotation or the pair. WARN means it can work but is fragile or
conflicts with another signal. INFO is advice from Google's guide. Exit code 1 when any ERROR is
found, so it can run on a schedule.

Flags:
  codes     BAD_SEPARATOR, EMPTY_CODE, INVALID_LANGUAGE, WITHDRAWN_LANGUAGE, REGION_ONLY, INVALID_SCRIPT,
            NUMERIC_REGION, IGNORED_REGION, PRIVATE_REGION, WITHDRAWN_REGION, INVALID_REGION,
            EXTRA_PARTS (ERROR); CHECK_INTENT (WARN)
  markup    RELATIVE_URL, OUTSIDE_HEAD, COMBINED_ATTRIBUTES (ERROR); CANONICAL_WITH_HREFLANG,
            HTTP_IN_SET (WARN)
  sets      NO_SELF, MISSING_RETURN, TARGET_NOT_200, TARGET_UNREACHABLE, CANONICAL_OTHER_LANGUAGE (ERROR);
            TARGET_CANONICAL_ELSEWHERE, CONFLICTING_TARGETS, SET_DIFFERS, METHODS_DISAGREE (WARN);
            MULTIPLE_METHODS, NO_X_DEFAULT, NO_GENERIC_LANGUAGE, LANG_ATTR_MISMATCH,
            TARGET_NOT_FETCHED (INFO)
  coverage  UNANNOTATED_VERSIONS (WARN): a page links to what look like other language versions but
            has no hreflang at all.
"""
import argparse
import json
import sys
import urllib.parse
from collections import Counter

import _hreflang as h

LEVELS = {"INFO": 0, "WARN": 1, "ERROR": 2}
SOURCES = ("html", "header", "sitemap")


def _row(level, flag, url, detail, source=None, code=None, target=None):
    return {"level": level, "flag": flag, "url": url, "source": source, "code": code,
            "target": target, "detail": detail}


def union_set(page):
    """{normalized target URL: set of normalized codes} across all three sources."""
    out = {}
    for src in SOURCES:
        for a in page.get(src, []):
            code = h.check_code(a["code"])[0]
            if code and h.is_absolute(a["abs"]):
                out.setdefault(h.norm_url(a["abs"]), set()).add(code)
    return out


def source_set(page, src):
    out = set()
    for a in page.get(src, []):
        code = h.check_code(a["code"])[0]
        if code and h.is_absolute(a["abs"]):
            out.add((code, h.norm_url(a["abs"])))
    return out


def _pairs(s):
    return {(c, t) for t, cs in s.items() for c in cs}


def _set_diff(mine, theirs):
    only_here = sorted(c for c, _ in _pairs(mine) - _pairs(theirs))
    only_there = sorted(c for c, _ in _pairs(theirs) - _pairs(mine))
    parts = []
    if only_here:
        parts.append("only this page has " + ", ".join(only_here[:6]))
    if only_there:
        parts.append("only the target has " + ", ".join(only_there[:6]))
    return "; ".join(parts) or "same codes, different URLs"


def _collapse_intent(rows, pages):
    """One CHECK_INTENT row per (code, target) site-wide, dropped when the target's own <html lang>
    confirms the language reading."""
    out, seen = [], set()
    for r in rows:
        if r["flag"] != "CHECK_INTENT":
            out.append(r)
            continue
        key = ((r["code"] or "").lower(), r["target"])
        if key in seen:
            continue
        seen.add(key)
        tp = pages.get(h.norm_url(r["target"] or "")) if r["target"] else None
        lang = ((tp or {}).get("lang") or "").split("-")[0].lower()
        if lang and lang == key[0]:
            continue
        out.append(r)
    return out


def check(data):
    pages = data["pages"]
    rows, clusters = [], []
    unions = {k: union_set(p) for k, p in pages.items()}
    seen_pairs = set()
    for key, page in pages.items():
        url = page["url"]
        annotated = any(page.get(s) for s in SOURCES)
        if not annotated:
            if page.get("status") == 200 and page.get("locale_links"):
                own = h.norm_url(url).rstrip("/")
                cands = [u for u in page["locale_links"] if own != u and not own.startswith(u + "/")]
                if cands:
                    rows.append(_row("WARN", "UNANNOTATED_VERSIONS", url,
                                     "links to what look like other language versions but has no hreflang: "
                                     + ", ".join(cands[:8])))
            continue
        if page.get("canonical_has_hreflang"):
            rows.append(_row("WARN", "CANONICAL_WITH_HREFLANG", url,
                             "rel=canonical carries an hreflang attribute; Google ignores such canonicals"))
        used = [s for s in SOURCES if page.get(s)]
        for src in used:
            by_code = {}
            for a in page[src]:
                code, problems = h.check_code(a["code"])
                for level, flag, msg in problems:
                    rows.append(_row(level, flag, url, msg, src, a["code"], a["href"]))
                if not h.is_absolute(a["href"]):
                    rows.append(_row("ERROR", "RELATIVE_URL", url,
                                     "alternate URLs must be fully qualified, including https://", src, a["code"], a["href"]))
                elif urllib.parse.urlsplit(a["href"]).scheme == "http" and url.startswith("https:"):
                    rows.append(_row("WARN", "HTTP_IN_SET", url,
                                     "an http:// URL in the set of an https:// page", src, a["code"], a["href"]))
                if src == "html" and not a.get("in_head", True):
                    rows.append(_row("ERROR", "OUTSIDE_HEAD", url,
                                     "hreflang <link> sits outside <head> (or something earlier closed the head)",
                                     src, a["code"], a["href"]))
                if src == "html" and a.get("extra_attrs"):
                    rows.append(_row("ERROR", "COMBINED_ATTRIBUTES", url,
                                     "hreflang combined with " + ", ".join(a["extra_attrs"]) + " in one <link>",
                                     src, a["code"], a["href"]))
                if code and h.is_absolute(a["abs"]):
                    by_code.setdefault(code, set()).add(h.norm_url(a["abs"]))
            for code, targets in by_code.items():
                if len(targets) > 1:
                    rows.append(_row("WARN", "CONFLICTING_TARGETS", url,
                                     f"'{code}' points to {len(targets)} different URLs", src, code,
                                     ", ".join(sorted(targets))))
            if not any(t == key for ts in by_code.values() for t in ts):
                rows.append(_row("ERROR", "NO_SELF", url,
                                 "each version must list itself as well as the others", src))
        if len(used) > 1:
            sets = {s: source_set(page, s) for s in used}
            if len({frozenset(v) for v in sets.values()}) > 1:
                rows.append(_row("WARN", "METHODS_DISAGREE", url,
                                 "the " + " and ".join(used) + " annotations list different sets"))
            else:
                rows.append(_row("INFO", "MULTIPLE_METHODS", url,
                                 "the same set is given in " + " and ".join(used)
                                 + "; Google says using more than one method has no benefit"))
        mine = unions[key]
        codes = {c for cs in mine.values() for c in cs}
        if codes and "x-default" not in codes:
            rows.append(_row("INFO", "NO_X_DEFAULT", url,
                             "no x-default; recommended as the fallback for unmatched languages"))
        langs = Counter(c.split("-")[0] for c in codes if "-" in c and c != "x-default")
        for lang, n in langs.items():
            if n > 1 and lang not in codes:
                rows.append(_row("INFO", "NO_GENERIC_LANGUAGE", url,
                                 f"{n} regional '{lang}' versions but no plain '{lang}' catch-all"))
        self_codes = mine.get(key, set()) - {"x-default"}
        if page.get("lang") and self_codes:
            lang_attr = page["lang"].split("-")[0].lower()
            if lang_attr not in {c.split("-")[0] for c in self_codes}:
                rows.append(_row("INFO", "LANG_ATTR_MISMATCH", url,
                                 f"<html lang=\"{page['lang']}\"> but hreflang calls this page "
                                 + ", ".join(sorted(self_codes))
                                 + "; Google ignores lang, but a mismatch often means a wrong code"))
        unfetched = []
        for target, tcodes in mine.items():
            if target == key:
                continue
            tp = pages.get(target)
            fetched = bool(tp and tp.get("fetched"))
            if not fetched:
                unfetched.append(target)
                if not unions.get(target):
                    continue
                # Not fetched, but its sitemap entry is known: check the return link from that.
                if key not in unions[target]:
                    rows.append(_row("WARN", "MISSING_RETURN", url,
                                     "the target's sitemap entry doesn't link back (its page wasn't fetched, so "
                                     "HTML or header tags are unchecked)", None, ",".join(sorted(tcodes)), target))
            else:
                if tp.get("status") is None:
                    rows.append(_row("ERROR", "TARGET_UNREACHABLE", url, tp.get("error") or "no response",
                                     None, ",".join(sorted(tcodes)), target))
                    continue
                if tp["status"] != 200:
                    where = f" to {tp['location']}" if tp.get("location") else ""
                    rows.append(_row("ERROR", "TARGET_NOT_200", url,
                                     f"target answers {tp['status']}{where}; point hreflang at the final 200 URL",
                                     None, ",".join(sorted(tcodes)), target))
                    continue
                if key not in unions.get(target, {}):
                    rows.append(_row("ERROR", "MISSING_RETURN", url,
                                     "target doesn't link back, so Google ignores this pair",
                                     None, ",".join(sorted(tcodes)), target))
                canon = tp.get("canonical")
                if canon and h.norm_url(canon) != target:
                    ccodes = mine.get(h.norm_url(canon), set()) - {"x-default"}
                    if ccodes and not ({c.split("-")[0] for c in ccodes} & {c.split("-")[0] for c in tcodes}):
                        rows.append(_row("ERROR", "CANONICAL_OTHER_LANGUAGE", url,
                                         f"target's canonical is {canon}, a version in another language; Google "
                                         "asks for a canonical in the same language", None,
                                         ",".join(sorted(tcodes)), target))
                    else:
                        rows.append(_row("WARN", "TARGET_CANONICAL_ELSEWHERE", url,
                                         f"target's canonical is {canon}; Google may choose that URL instead",
                                         None, ",".join(sorted(tcodes)), target))
            pair = tuple(sorted((key, target)))
            if pair not in seen_pairs and unions.get(target) and key in unions.get(target, {}):
                seen_pairs.add(pair)
                if unions[target] != mine:
                    rows.append(_row("WARN", "SET_DIFFERS", url,
                                     "the two versions list different sets (" + _set_diff(mine, unions[target])
                                     + "); Google's guide says every version lists the same set",
                                     None, None, target))
        if unfetched:
            rows.append(_row("INFO", "TARGET_NOT_FETCHED", url,
                             f"{len(unfetched)} targets not fetched, so their status and canonical are unchecked "
                             "(return links were checked from sitemap entries where known); re-run the map with a "
                             "higher --limit", None, None,
                             ", ".join(sorted(unfetched)[:5]) + (" ..." if len(unfetched) > 5 else "")))
        clusters.append({"url": url, "set": {t: sorted(c) for t, c in sorted(mine.items())}})
    rows = _collapse_intent(rows, pages)
    counts = Counter(r["level"] for r in rows)
    return {"generated_on": data.get("generated_on"),
            "summary": {"pages": len(pages),
                        "annotated_pages": sum(1 for p in pages.values() if any(p.get(s) for s in SOURCES)),
                        "errors": counts.get("ERROR", 0), "warnings": counts.get("WARN", 0),
                        "info": counts.get("INFO", 0),
                        "by_flag": dict(Counter(r["flag"] for r in rows).most_common())},
            "findings": sorted(rows, key=lambda r: (-LEVELS[r["level"]], r["flag"], r["url"])),
            "sets": clusters}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", required=True, help="Output of hreflang_map.py")
    ap.add_argument("--min-level", choices=list(LEVELS), default="INFO")
    a = ap.parse_args()
    with open(a.map, encoding="utf-8") as f:
        result = check(json.load(f))
    result["findings"] = [r for r in result["findings"] if LEVELS[r["level"]] >= LEVELS[a.min_level]]
    print(json.dumps(result, indent=2, ensure_ascii=False))
    sys.exit(1 if result["summary"]["errors"] else 0)


if __name__ == "__main__":
    main()
