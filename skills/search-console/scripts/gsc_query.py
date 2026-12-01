#!/usr/bin/env python3
"""Pull Search Console data (Search Analytics, URL Inspection) with a bearer token. Stdlib only.

Usage:
  GSC_ACCESS_TOKEN=... python3 gsc_query.py query --site sc-domain:example.com \
      --start 2026-10-01 --end 2026-10-28 --dimensions query page [--page-contains /pricing] \
      [--type web] [--branded BRANDED|NON_BRANDED] [--countries USA GBR] [--devices MOBILE] \
      [--max-rows 100000] [--fresh] [--striking 5 20 100] > gsc.json
  GSC_ACCESS_TOKEN=... python3 gsc_query.py inspect --site sc-domain:example.com --url-file urls.txt
The token needs the webmasters.readonly scope. Get it however the user's setup allows
(OAuth client, connector, gcloud); this script never stores it.
--branded uses Google's own branded classification (eligible properties only; otherwise no rows; data
from 2026-02-21; can't be combined with a query filter). Group by it with --dimensions brandedClassification.
--countries takes 3-letter codes. --type webMultimodal is Lens, Circle to Search, and image uploads.
Defaults: search type web, finalized data only (--fresh adds incomplete recent days),
25,000 rows per request, paged with startRow. Rows hide anonymized queries, so query totals
never sum to page totals.
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/webmasters/v3"
INSPECT = "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect"
MAX_ROWS_PER_REQUEST = 25000
TYPES = ("web", "image", "video", "news", "googleNews", "discover", "webMultimodal")


def build_body(start, end, dimensions, row_limit=MAX_ROWS_PER_REQUEST, start_row=0, page_contains=None,
               fresh=False, search_type="web", branded=None, countries=None, devices=None):
    body = {"startDate": start, "endDate": end, "dimensions": list(dimensions), "type": search_type,
            "rowLimit": min(int(row_limit), MAX_ROWS_PER_REQUEST), "startRow": start_row,
            "dataState": "all" if fresh else "final"}
    filters, lists = [], []
    if page_contains:
        filters.append({"dimension": "page", "operator": "contains", "expression": page_contains})
    if branded:
        filters.append({"dimension": "brandedClassification", "operator": "equals", "expression": branded})
    if countries:
        lists.append({"dimension": "country", "expressions": [c.upper() for c in countries]})
    if devices:
        lists.append({"dimension": "device", "expressions": [d.upper() for d in devices]})
    if filters or lists:
        group = {"filters": filters} if filters else {}
        if lists:
            group["filterLists"] = lists
        body["dimensionFilterGroups"] = [group]
    return body


def query_url(site):
    return f"{API}/sites/{urllib.parse.quote(site, safe='')}/searchAnalytics/query"


def paginate(fetch, body, max_rows):
    rows = []
    while len(rows) < max_rows:
        page = fetch(dict(body, startRow=len(rows))).get("rows", [])
        rows.extend(page)
        if len(page) < body["rowLimit"]:
            break
    return rows[:max_rows]


def striking_distance(rows, dimensions, lo=5.0, hi=20.0, min_impressions=100):
    out = []
    for r in rows:
        if lo <= r["position"] <= hi and r["impressions"] >= min_impressions:
            rec = dict(zip(dimensions, r["keys"]))
            rec.update({k: r[k] for k in ("clicks", "impressions", "ctr", "position")})
            out.append(rec)
    return sorted(out, key=lambda x: -x["impressions"])


def inspect_body(url, site, language="en-US"):
    return {"inspectionUrl": url, "siteUrl": site, "languageCode": language}


def summarize_inspection(url, resp):
    r = resp.get("inspectionResult", {}).get("indexStatusResult", {})
    g, u = r.get("googleCanonical"), r.get("userCanonical")
    return {"url": url, "verdict": r.get("verdict"), "coverage": r.get("coverageState"),
            "robots": r.get("robotsTxtState"), "indexing_state": r.get("indexingState"),
            "google_canonical": g, "user_canonical": u, "canonical_mismatch": bool(g and u and g != u),
            "last_crawl": r.get("lastCrawlTime")}


def post(url, body, token, timeout=60):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("query")
    q.add_argument("--site", required=True)
    q.add_argument("--start", required=True)
    q.add_argument("--end", required=True)
    q.add_argument("--dimensions", nargs="+", default=["query", "page"])
    q.add_argument("--page-contains")
    q.add_argument("--type", default="web", choices=TYPES)
    q.add_argument("--branded", choices=("BRANDED", "NON_BRANDED"))
    q.add_argument("--countries", nargs="+", metavar="ISO3")
    q.add_argument("--devices", nargs="+", choices=("DESKTOP", "MOBILE", "TABLET"))
    q.add_argument("--max-rows", type=int, default=100000)
    q.add_argument("--fresh", action="store_true")
    q.add_argument("--striking", nargs=3, type=float, metavar=("LO", "HI", "MIN_IMPR"))
    i = sub.add_parser("inspect")
    i.add_argument("--site", required=True)
    i.add_argument("--url-file", required=True)
    a = ap.parse_args()
    token = os.environ.get("GSC_ACCESS_TOKEN")
    if not token:
        sys.exit("GSC_ACCESS_TOKEN is not set")
    if a.cmd == "query":
        body = build_body(a.start, a.end, a.dimensions, page_contains=a.page_contains, fresh=a.fresh,
                          search_type=a.type, branded=a.branded, countries=a.countries, devices=a.devices)
        rows = paginate(lambda b: post(query_url(a.site), b, token), body, a.max_rows)
        out = {"site": a.site, "start": a.start, "end": a.end, "dimensions": a.dimensions,
               "type": a.type, "data_state": body["dataState"], "page_contains": a.page_contains,
               "branded": a.branded, "countries": a.countries, "devices": a.devices, "rows": rows}
        if a.striking:
            lo, hi, mi = a.striking
            out["striking_distance"] = striking_distance(rows, a.dimensions, lo, hi, mi)
    else:
        urls = [u.strip() for u in open(a.url_file, encoding="utf-8") if u.strip()]
        out = {"site": a.site, "results": []}
        for n, u in enumerate(urls):
            if n:
                time.sleep(1)
            out["results"].append(summarize_inspection(u, post(INSPECT, inspect_body(u, a.site), token)))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
