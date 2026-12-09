#!/usr/bin/env python3
"""Confirmed Google Search updates and announcements, from Google's own feeds.

Usage:
  python3 google_updates.py recent [--days 8]
      Dashboard incidents created or updated, and Search Central blog posts published, in the last N days.
  python3 google_updates.py window --start YYYY-MM-DD --end YYYY-MM-DD
      Every dashboard incident (core, spam, and other ranking updates; crawling, indexing, and serving
      issues) whose dates overlap the window. Use it before blaming or crediting a traffic change.
Options: --incidents-file FILE and --blog-file FILE read saved copies instead of fetching;
         --today YYYY-MM-DD fixes the reference date.

Sources: the Google Search Status Dashboard incident feed (status.search.google.com/incidents.json)
and the Search Central blog feed. An incident with no end date is "ongoing" (or announced and not
yet finished). Standard library only. Network failure prints {"error": ...} and exits 2.
"""
import argparse
import datetime as dt
import email.utils
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zlib

INCIDENTS_URL = "https://status.search.google.com/incidents.json"
BLOG_URL = "https://developers.google.com/static/search/blog/feed.xml"
DASHBOARD = "https://status.search.google.com"
UA = "ai-seo google_updates.py (+https://github.com/bisoneer/ai-seo)"


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return _gunzip(r.read()).decode("utf-8")


def day(value):
    """ISO timestamp or date string to a date, or None."""
    return dt.date.fromisoformat(value[:10]) if value else None


def kind_of(name):
    low = name.lower()
    for key, label in (("core update", "core"), ("spam update", "spam"), ("discover", "discover"),
                       ("helpful content", "helpful-content"), ("reviews", "reviews")):
        if key in low:
            return label
    return "other"


def incidents(raw):
    out = []
    for i in json.loads(raw):
        updates = sorted(i.get("updates") or [], key=lambda u: u.get("when") or u.get("created") or "")
        last = updates[-1] if updates else {}
        touched = max(x for x in (i.get("created"), i.get("modified"), last.get("when")) if x)
        out.append({
            "name": i.get("external_desc", ""),
            "kind": kind_of(i.get("external_desc", "")),
            "products": [p.get("title") for p in i.get("affected_products") or []],
            "begin": (i.get("begin") or "")[:10],
            "end": (i.get("end") or "")[:10] or None,
            "status": "completed" if i.get("end") else "ongoing",
            "severity": i.get("severity"),
            "url": f'{DASHBOARD}/{i["uri"]}' if i.get("uri") else DASHBOARD,
            "latest_update": (last.get("text") or "").strip(),
            "latest_update_on": (last.get("when") or "")[:10] or None,
            "touched_on": touched[:10],
        })
    return sorted(out, key=lambda x: x["begin"], reverse=True)


def blog(raw):
    root = ET.fromstring(raw)
    posts = []
    for item in root.iter("item"):
        when = item.findtext("pubDate")
        date = email.utils.parsedate_to_datetime(when).date().isoformat() if when else None
        posts.append({"title": (item.findtext("title") or "").strip(), "date": date,
                      "url": (item.findtext("link") or "").strip()})
    return posts


def recent(incs, posts, today, days):
    since = today - dt.timedelta(days=days)
    return {"as_of": today.isoformat(), "since": since.isoformat(),
            "incidents": [i for i in incs if day(i["touched_on"]) >= since],
            "blog_posts": [p for p in posts if p["date"] and day(p["date"]) >= since]}


def window(incs, start, end, today):
    hits = []
    for i in incs:
        b, e = day(i["begin"]), day(i["end"]) or today
        if b and b <= end and e >= start:
            hits.append(i)
    return {"as_of": today.isoformat(), "window": [start.isoformat(), end.isoformat()], "incidents": hits}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("recent")
    r.add_argument("--days", type=int, default=8)
    w = sub.add_parser("window")
    w.add_argument("--start", required=True, type=dt.date.fromisoformat)
    w.add_argument("--end", required=True, type=dt.date.fromisoformat)
    for p in (r, w):
        p.add_argument("--incidents-file")
        p.add_argument("--blog-file")
        p.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    a = ap.parse_args(argv)
    try:
        raw_inc = open(a.incidents_file, encoding="utf-8").read() if a.incidents_file else fetch(INCIDENTS_URL)
        incs = incidents(raw_inc)
        if a.cmd == "recent":
            raw_blog = open(a.blog_file, encoding="utf-8").read() if a.blog_file else fetch(BLOG_URL)
            result = recent(incs, blog(raw_blog), a.today, a.days)
        else:
            if a.start > a.end:
                ap.error("--start is after --end")
            result = window(incs, a.start, a.end, a.today)
    except Exception as e:  # network or feed failure is a finding, not a crash
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
