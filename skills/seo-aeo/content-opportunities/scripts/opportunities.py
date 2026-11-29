#!/usr/bin/env python3
"""Find cannibalization and decaying pages in Search Console exports from gsc_query.py.

Usage:
  python3 opportunities.py cannibal --gsc gsc-query-page.json [--min-impressions 100] [--min-share 0.2]
  python3 opportunities.py decay --before gsc-page-prev.json --after gsc-page-now.json
      [--min-clicks 20] [--min-drop 0.3]
cannibal needs an export with dimensions query + page. decay needs two exports with dimension page,
same length periods, same data state. Output is JSON. These are leads, not verdicts: check the SERP
and the pages before calling anything cannibalization or decay (seasonality, updates, tracking).
"""
import argparse
import collections
import json


def _records(rows, dimensions):
    for r in rows:
        rec = dict(zip(dimensions, r["keys"]))
        rec.update({k: r[k] for k in ("clicks", "impressions", "position")})
        yield rec


def cannibalization(rows, dimensions, min_impressions=100, min_share=0.2):
    by_query = collections.defaultdict(list)
    for rec in _records(rows, dimensions):
        by_query[rec["query"]].append(rec)
    out = []
    for q, recs in by_query.items():
        total = sum(r["impressions"] for r in recs)
        if total < min_impressions:
            continue
        pages = [{"page": r["page"], "impressions": r["impressions"], "share": round(r["impressions"] / total, 3),
                  "position": r["position"], "clicks": r["clicks"]}
                 for r in sorted(recs, key=lambda r: -r["impressions"]) if r["impressions"] / total >= min_share]
        if len(pages) >= 2:
            out.append({"query": q, "impressions": total, "pages": pages})
    return sorted(out, key=lambda x: -x["impressions"])


def decay(before, after, dimensions, min_clicks=20, min_drop=0.3):
    key = dimensions[0]
    now = {r[key]: r for r in _records(after, dimensions)}
    out = []
    for b in _records(before, dimensions):
        if b["clicks"] < min_clicks:
            continue
        a = now.get(b[key])
        clicks_after = a["clicks"] if a else 0
        change = round((clicks_after - b["clicks"]) / b["clicks"], 3)
        if change <= -min_drop:
            out.append({key: b[key], "clicks_before": b["clicks"], "clicks_after": clicks_after, "change": change,
                        "position_before": b["position"], "position_after": a["position"] if a else None})
    return sorted(out, key=lambda x: x["change"])


def _load(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return d["rows"], d["dimensions"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cannibal")
    c.add_argument("--gsc", required=True)
    c.add_argument("--min-impressions", type=int, default=100)
    c.add_argument("--min-share", type=float, default=0.2)
    d = sub.add_parser("decay")
    d.add_argument("--before", required=True)
    d.add_argument("--after", required=True)
    d.add_argument("--min-clicks", type=int, default=20)
    d.add_argument("--min-drop", type=float, default=0.3)
    a = ap.parse_args()
    if a.cmd == "cannibal":
        rows, dims = _load(a.gsc)
        if dims[:2] != ["query", "page"]:
            raise SystemExit("cannibal needs an export with dimensions: query page")
        print(json.dumps(cannibalization(rows, dims, a.min_impressions, a.min_share), indent=2))
    else:
        (rb, db), (ra, da) = _load(a.before), _load(a.after)
        if db != ["page"] or da != ["page"]:
            raise SystemExit("decay needs two exports with dimensions: page")
        print(json.dumps(decay(rb, ra, db, a.min_clicks, a.min_drop), indent=2))


if __name__ == "__main__":
    main()
