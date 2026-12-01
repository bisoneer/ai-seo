#!/usr/bin/env python3
"""Fetch URLs as a browser and as AI crawler user agents; flag UA-based blocking.

Usage:
  python3 ua_probe.py --urls https://example.com/ https://example.com/pricing
  python3 ua_probe.py --url-file urls.txt --agents GPTBot PerplexityBot
Verdicts: OK, BLOCKED (4xx/5xx or challenge vs 200 baseline), DIFFERENT (<50% of baseline bytes),
INCONCLUSIVE (browser baseline itself blocked), ERROR.
Spoofed UAs do not come from vendor IPs: confirm verdicts in the CDN dashboard or server logs.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import zlib

import _registry

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
AI_UAS = {b["token"]: b["ua"] for b in _registry.bots() if b.get("ua")}
STRONG = ("just a moment...", "cf-chl", "challenge-platform", "attention required! | cloudflare",
          "px-captcha", "_incapsula_", "datadome")
WEAK = ("captcha", "access denied", "request blocked", "forbidden")


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


def detect_challenge(status, headers, body):
    if (headers.get("cf-mitigated") or "").lower() == "challenge":
        return True
    low = (body or "")[:20000].lower()
    if any(m in low for m in STRONG):
        return True
    return bool(status and status >= 400 and any(m in low for m in WEAK))


def classify(baseline, probe):
    if baseline.get("error") or baseline["status"] >= 400 or baseline["challenge"]:
        return "INCONCLUSIVE"
    if probe.get("error"):
        return "ERROR"
    if probe["status"] >= 400 or probe["challenge"]:
        return "BLOCKED"
    if probe["bytes"] < 0.5 * baseline["bytes"]:
        return "DIFFERENT"
    return "OK"


def fetch(url, ua, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status, hdrs, body = resp.status, resp.headers, _gunzip(resp.read(2_000_000))
    except urllib.error.HTTPError as e:
        status, hdrs, body = e.code, e.headers, (_gunzip(e.read(2_000_000)) if e.fp else b"")
    except Exception as e:  # network errors are data here
        return {"error": f"{type(e).__name__}: {e}", "status": None, "bytes": 0, "challenge": False, "headers": {}}
    headers = {k.lower(): v for k, v in hdrs.items()}
    text = body.decode("utf-8", "replace")
    keep = ("server", "cf-mitigated", "cf-ray", "x-robots-tag")
    return {"error": None, "status": status, "bytes": len(body),
            "challenge": detect_challenge(status, headers, text),
            "headers": {k: headers[k] for k in keep if k in headers}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--urls", nargs="*", default=[])
    ap.add_argument("--url-file")
    ap.add_argument("--agents", nargs="*", default=list(AI_UAS), choices=list(AI_UAS))
    ap.add_argument("--delay", type=float, default=1.0)
    a = ap.parse_args()
    urls = list(a.urls)
    if a.url_file:
        urls += [l.strip() for l in open(a.url_file, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if not urls:
        ap.error("give --urls or --url-file")
    results = []
    for url in urls:
        base = fetch(url, BROWSER_UA)
        for agent in a.agents:
            time.sleep(a.delay)
            probe = fetch(url, AI_UAS[agent])
            results.append({"url": url, "agent": agent, "verdict": classify(base, probe),
                            "status": probe["status"], "bytes": probe["bytes"], "headers": probe["headers"],
                            "error": probe["error"], "baseline_status": base["status"],
                            "baseline_bytes": base["bytes"]})
    json.dump({"note": "Spoofed UAs from a non-vendor IP. Confirm BLOCKED/OK in CDN dashboard or logs.",
               "results": results}, sys.stdout, indent=2)


if __name__ == "__main__":
    main()
