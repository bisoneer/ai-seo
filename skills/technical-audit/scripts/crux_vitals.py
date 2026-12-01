#!/usr/bin/env python3
"""Pull real-user Core Web Vitals from the Chrome UX Report (CrUX) API and its History API. Stdlib only.

Usage:
  CRUX_API_KEY=... python3 crux_vitals.py current --origin https://example.com [--form-factor PHONE]
  CRUX_API_KEY=... python3 crux_vitals.py current --url-file urls.txt [--form-factor DESKTOP]
  CRUX_API_KEY=... python3 crux_vitals.py history --origin https://example.com [--periods 40]
  CRUX_API_KEY=... python3 crux_vitals.py history --url https://example.com/pricing --fix-date 2026-10-14
The key is a Google Cloud API key with the Chrome UX Report API enabled (free, 150 queries a minute).
It travels as a URL parameter, so request URLs are never printed.
Each result is the 75th percentile of real Chrome page loads over 28 days. "good" uses Google's
thresholds: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less; a page passes Core Web Vitals
when all three are good. Shares (good, middle, poor) come straight from CrUX's histogram bins.
A page or origin without enough Chrome traffic has no record ("no_data"), which is not a failure.
History returns weekly periods (default 25, up to 40), each covering the 28 days before its end
date, so neighbouring periods overlap. --fix-date compares periods that ended before the fix with
periods that started on or after it; overlapping periods are left out of both sides.
Without --form-factor, results combine phones, desktops and tablets. Sequential, 0.5 s gap.
"""
import argparse
import datetime as dt
import json
import os
import statistics
import sys
import time
import urllib.error
import urllib.request

API = "https://chromeuxreport.googleapis.com/v1/records:"
ENV = "CRUX_API_KEY"
CORE = {"largest_contentful_paint": 2500, "interaction_to_next_paint": 200, "cumulative_layout_shift": 0.1}
METRICS = list(CORE) + ["experimental_time_to_first_byte", "first_contentful_paint"]
SHORT = {"largest_contentful_paint": "lcp_ms", "interaction_to_next_paint": "inp_ms",
         "cumulative_layout_shift": "cls", "experimental_time_to_first_byte": "ttfb_ms",
         "first_contentful_paint": "fcp_ms"}


def body(target, kind, form_factor=None, periods=None):
    b = {kind: target, "metrics": METRICS}
    if form_factor:
        b["formFactor"] = form_factor
    if periods:
        b["collectionPeriodCount"] = periods
    return b


def post(method, payload, key, timeout=60):
    """Return (status, json). 404 means CrUX has no record for this target."""
    req = urllib.request.Request(f"{API}{method}?key={key}", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace") if e.fp else ""
        try:
            msg = json.loads(raw).get("error", {}).get("message", raw[:200])
        except ValueError:
            msg = raw[:200]
        if e.code == 404:
            return 404, {"message": msg}
        raise SystemExit(f"CrUX {method} failed: HTTP {e.code} {msg}")
    except urllib.error.URLError as e:
        raise SystemExit(f"CrUX {method} failed: {e.reason}")


def _num(v):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return int(f) if f.is_integer() and not isinstance(v, str) else f


def _date(d):
    return dt.date(d["year"], d["month"], d["day"]).isoformat() if d else None


def rating(metric, p75):
    if p75 is None or metric not in CORE:
        return None
    return "good" if p75 <= CORE[metric] else "not good"


def summarize_current(target, status, data):
    if status == 404:
        return {"target": target, "no_data": True, "note": data.get("message", "")}
    rec = data.get("record", {})
    cp = rec.get("collectionPeriod", {})
    out = {"target": target, "form_factor": rec.get("key", {}).get("formFactor", "ALL"),
           "period": [_date(cp.get("firstDate")), _date(cp.get("lastDate"))], "metrics": {}}
    norm = data.get("urlNormalizationDetails")
    if norm:
        out["normalized_from"] = norm.get("originalUrl")
        out["target"] = norm.get("normalizedUrl", target)
    for name, m in rec.get("metrics", {}).items():
        if name not in SHORT:
            continue
        p75 = _num(m.get("percentiles", {}).get("p75"))
        dens = [round(h.get("density", 0), 4) for h in m.get("histogram", [])]
        row = {"p75": p75, "rating": rating(name, p75)}
        if len(dens) == 3:
            row["share"] = {"good": dens[0], "middle": dens[1], "poor": dens[2]}
        out["metrics"][SHORT[name]] = row
    core = [out["metrics"].get(SHORT[n], {}).get("rating") for n in CORE]
    out["passes_cwv"] = None if None in core else all(r == "good" for r in core)
    if None in core:
        out["note"] = "Not every Core Web Vital has data, so pass or fail is unknown."
    return out


def summarize_history(target, status, data, fix_date=None):
    if status == 404:
        return {"target": target, "no_data": True, "note": data.get("message", "")}
    rec = data.get("record", {})
    periods = rec.get("collectionPeriods") or data.get("collectionPeriods") or []
    spans = [(_date(p.get("firstDate")), _date(p.get("lastDate"))) for p in periods]
    out = {"target": target, "form_factor": rec.get("key", {}).get("formFactor", "ALL"),
           "periods": len(spans), "metrics": {}}
    for name, m in rec.get("metrics", {}).items():
        if name not in SHORT:
            continue
        p75s = [_num(v) for v in m.get("percentilesTimeseries", {}).get("p75s", [])]
        series = [{"start": s, "end": e, "p75": v} for (s, e), v in zip(spans, p75s)]
        vals = [x["p75"] for x in series if x["p75"] is not None]
        row = {"series": series}
        if vals:
            row["first"], row["last"] = vals[0], vals[-1]
            if name in CORE:
                row["good_periods"] = sum(1 for v in vals if v <= CORE[name])
                row["last_rating"] = rating(name, vals[-1])
        if fix_date:
            before = [x["p75"] for x in series if x["p75"] is not None and x["end"] and x["end"] < fix_date]
            after = [x["p75"] for x in series if x["p75"] is not None and x["start"] and x["start"] >= fix_date]
            row["fix"] = {"date": fix_date, "before_periods": len(before), "after_periods": len(after),
                          "before_median": statistics.median(before) if before else None,
                          "after_median": statistics.median(after) if after else None}
        out["metrics"][SHORT[name]] = row
    if fix_date:
        out["fix_note"] = ("Periods overlapping the fix date are excluded. Fewer than 4 periods on either side "
                           "is too little to call a change. A change is an observation, not proof the fix caused it.")
    return out


def targets(a):
    if a.origin:
        return [("origin", a.origin)]
    if a.url:
        return [("url", a.url)]
    with open(a.url_file, encoding="utf-8") as fh:
        return [("url", ln.strip()) for ln in fh if ln.strip() and not ln.startswith("#")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["current", "history"])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--origin")
    g.add_argument("--url")
    g.add_argument("--url-file")
    ap.add_argument("--form-factor", choices=["PHONE", "DESKTOP", "TABLET"])
    ap.add_argument("--periods", type=int, help="history periods, 1 to 40 (CrUX default 25)")
    ap.add_argument("--fix-date", help="YYYY-MM-DD, history only")
    a = ap.parse_args()
    if a.periods is not None and not 1 <= a.periods <= 40:
        sys.exit("--periods must be between 1 and 40")
    if a.fix_date and a.command != "history":
        sys.exit("--fix-date works with history only")
    key = os.environ.get(ENV)
    if not key:
        sys.exit(f"{ENV} is not set")
    out = {"command": a.command, "form_factor": a.form_factor or "ALL",
           "pulled_on": dt.date.today().isoformat(), "results": []}
    for i, (kind, t) in enumerate(targets(a)):
        if i:
            time.sleep(0.5)
        if a.command == "current":
            status, data = post("queryRecord", body(t, kind, a.form_factor), key)
            out["results"].append(summarize_current(t, status, data))
        else:
            status, data = post("queryHistoryRecord", body(t, kind, a.form_factor, a.periods), key)
            out["results"].append(summarize_history(t, status, data, a.fix_date))
    json.dump(out, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
