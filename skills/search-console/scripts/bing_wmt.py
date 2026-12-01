#!/usr/bin/env python3
"""Pull Bing Webmaster Tools data with an API key (read-only calls only). Stdlib only.

Usage:
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py sites
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py traffic --site https://example.com/ [--since 2026-09-01]
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py queries --site https://example.com/ [--since D] [--striking 5 20 100]
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py pages   --site https://example.com/ [--since D] [--striking 5 20 100]
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py page-queries --site S --page https://example.com/pricing
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py query-pages  --site S --query "standing desk"
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py crawl  --site S [--since D]
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py issues --site S
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py url-info --site S --url-file urls.txt
  BING_WEBMASTER_API_KEY=... python3 bing_wmt.py links  --site S [--max-pages 10]
The key comes from Bing Webmaster Tools, Settings, API Access (one key per user). Bing's API takes
the key as a URL parameter, so this script never prints request URLs or the key in errors.
--site is the site exactly as verified in Bing Webmaster Tools. Query and page stats come back as
dated rows (Bing refreshes them weekly); queries and pages are summed per query or page over the
rows kept by --since, with position weighted by impressions. Traffic totals include web, chat,
news, images, videos and knowledge panel clicks from 2023-03-24 on. Positions are averages, not ranks.
Sequential calls, 1 second gap.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://ssl.bing.com/webmaster/api.svc/json/"
ENV = "BING_WEBMASTER_API_KEY"
_DATE = re.compile(r"/Date\((-?\d+)([+-]\d{4})?\)/")


def parse_date(value):
    """Turn Bing's '/Date(1316156400000-0700)/' into '2011-09-16' (the date in the stated offset)."""
    if not isinstance(value, str):
        return value
    m = _DATE.fullmatch(value.strip())
    if not m:
        return value
    ms, off = int(m.group(1)), m.group(2)
    t = dt.datetime(1970, 1, 1) + dt.timedelta(milliseconds=ms)
    if off:
        sign = 1 if off[0] == "+" else -1
        t += sign * dt.timedelta(hours=int(off[1:3]), minutes=int(off[3:5]))
    return t.date().isoformat() if (t.hour, t.minute, t.second) == (0, 0, 0) else t.isoformat()


def clean(obj):
    """Drop WCF '__type' keys and convert dates, recursively."""
    if isinstance(obj, list):
        return [clean(x) for x in obj]
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items() if k != "__type"}
    return parse_date(obj)


def build_url(method, key, **params):
    """siteUrl and integers go as-is; other text is sent JSON-quoted, as in Microsoft's samples
    (GetUrlInfo url, GetQueryPageStats query, GetPageQueryStats page, GetUrlLinks link)."""
    q = {}
    for k, v in params.items():
        if v is None:
            continue
        q[k] = v if (k == "siteUrl" or isinstance(v, int)) else json.dumps(v)
    q["apikey"] = key
    return API + method + "?" + urllib.parse.urlencode(q)


def call(method, key, timeout=60, **params):
    req = urllib.request.Request(build_url(method, key, **params),
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace") if e.fp else ""
        try:
            msg = json.loads(body).get("Message") or body
        except ValueError:
            msg = body[:300]
        raise SystemExit(f"Bing {method} failed: HTTP {e.code} {msg}")
    except urllib.error.URLError as e:
        raise SystemExit(f"Bing {method} failed: {e.reason}")
    return clean(data.get("d", data))


def since_filter(rows, since):
    return [r for r in rows if not since or str(r.get("Date", ""))[:10] >= since]


def aggregate(rows, key="Query"):
    """Sum dated rows per query (or page). Position is impression-weighted AvgImpressionPosition."""
    acc = {}
    for r in rows:
        k = r.get(key)
        a = acc.setdefault(k, {key.lower(): k, "clicks": 0, "impressions": 0, "_pos": 0.0, "weeks": 0})
        imp = r.get("Impressions") or 0
        a["clicks"] += r.get("Clicks") or 0
        a["impressions"] += imp
        a["_pos"] += (r.get("AvgImpressionPosition") or 0) * imp
        a["weeks"] += 1
    out = []
    for a in acc.values():
        pos = a.pop("_pos")
        a["position"] = round(pos / a["impressions"], 1) if a["impressions"] else None
        a["ctr"] = round(a["clicks"] / a["impressions"], 4) if a["impressions"] else 0.0
        out.append(a)
    return sorted(out, key=lambda a: (-a["impressions"], -a["clicks"]))


def striking(rows, lo=5.0, hi=20.0, min_impressions=100):
    return [r for r in rows if r["position"] is not None and lo <= r["position"] <= hi
            and r["impressions"] >= min_impressions]


def read_urls(path):
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["sites", "traffic", "queries", "pages", "page-queries",
                                        "query-pages", "crawl", "issues", "url-info", "links"])
    ap.add_argument("--site")
    ap.add_argument("--since", help="keep dated rows on or after YYYY-MM-DD")
    ap.add_argument("--page")
    ap.add_argument("--query")
    ap.add_argument("--url-file")
    ap.add_argument("--max-pages", type=int, default=10, help="link pages to fetch (links command)")
    ap.add_argument("--striking", nargs=3, type=float, metavar=("LO", "HI", "MIN_IMPR"))
    a = ap.parse_args()
    key = os.environ.get(ENV)
    if not key:
        sys.exit(f"{ENV} is not set")
    if a.command != "sites" and not a.site:
        sys.exit("--site is required")
    out = {"command": a.command, "site": a.site, "since": a.since,
           "pulled_on": dt.date.today().isoformat()}

    if a.command == "sites":
        out["sites"] = call("GetUserSites", key)
    elif a.command == "traffic":
        out["rows"] = sorted(since_filter(call("GetRankAndTrafficStats", key, siteUrl=a.site), a.since),
                             key=lambda r: r.get("Date", ""))
    elif a.command in ("queries", "pages", "page-queries", "query-pages"):
        if a.command == "page-queries" and not a.page:
            sys.exit("--page is required")
        if a.command == "query-pages" and not a.query:
            sys.exit("--query is required")
        method, extra = {"queries": ("GetQueryStats", {}), "pages": ("GetPageStats", {}),
                         "page-queries": ("GetPageQueryStats", {"page": a.page}),
                         "query-pages": ("GetQueryPageStats", {"query": a.query})}[a.command]
        raw = call(method, key, siteUrl=a.site, **extra)
        rows = since_filter(raw, a.since)
        # GetPageStats and GetQueryPageStats return the page URL in the Query field.
        out["rows"] = aggregate(rows, "Query")
        if a.command in ("pages", "query-pages"):
            for r in out["rows"]:
                r["page"] = r.pop("query")
        out["raw_row_count"] = len(rows)
        if a.striking:
            out["striking_distance"] = striking(out["rows"], *a.striking[:2], min_impressions=a.striking[2])
    elif a.command == "crawl":
        out["rows"] = sorted(since_filter(call("GetCrawlStats", key, siteUrl=a.site), a.since),
                             key=lambda r: r.get("Date", ""))
    elif a.command == "issues":
        out["rows"] = sorted(call("GetCrawlIssues", key, siteUrl=a.site),
                             key=lambda r: -(r.get("InLinks") or 0))
    elif a.command == "url-info":
        if not a.url_file:
            sys.exit("--url-file is required")
        out["rows"] = []
        for i, u in enumerate(read_urls(a.url_file)):
            if i:
                time.sleep(1)
            info = call("GetUrlInfo", key, siteUrl=a.site, url=u)
            time.sleep(1)
            traffic = call("GetUrlTrafficInfo", key, siteUrl=a.site, url=u)
            out["rows"].append({"url": u, "info": info, "traffic": traffic})
    elif a.command == "links":
        out["rows"], total = [], None
        for p in range(a.max_pages):
            if p:
                time.sleep(1)
            res = call("GetLinkCounts", key, siteUrl=a.site, page=p)
            out["rows"].extend(res.get("Links") or [])
            total = res.get("TotalPages")
            if total is None or p + 1 >= total:
                break
        out["total_pages"], out["truncated"] = total, bool(total and total > a.max_pages)
    json.dump(out, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
