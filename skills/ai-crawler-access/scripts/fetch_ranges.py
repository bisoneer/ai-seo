#!/usr/bin/env python3
"""Download vendor-published AI crawler IP ranges for ai_bot_logs.py --ranges.

Usage:
  python3 fetch_ranges.py --out aeo/logs/ranges [--only GPTBot PerplexityBot]
Writes <Token>.json per bot that has "ip_ranges_url" in ../assets/ai_bots.json, plus
_manifest.json (token, url, networks, status, fetched_on). Files with zero networks or a failed
download are not written, so ai_bot_logs.py reports those agents as unknown verification
instead of failing every hit. Anthropic publishes one list for all its bots: it proves a hit
came from Anthropic, not which Anthropic bot.
"""
import argparse
import datetime
import ipaddress
import json
import pathlib
import sys
import urllib.request
import zlib

import _registry

UA = "Mozilla/5.0 (compatible; aeo-fetch-ranges/1.0)"


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


def targets(bots, only=None):
    wanted = {o.lower() for o in only} if only else None
    return [(b["token"], b["ip_ranges_url"]) for b in bots
            if b.get("ip_ranges_url") and (wanted is None or b["token"].lower() in wanted)]


def count_networks(node):
    if isinstance(node, dict):
        return sum(count_networks(v) for v in node.values())
    if isinstance(node, list):
        return sum(count_networks(v) for v in node)
    if isinstance(node, str) and "/" in node:
        try:
            ipaddress.ip_network(node, strict=False)
            return 1
        except ValueError:
            return 0
    return 0


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return _gunzip(resp.read())


def save_all(pairs, out_dir, fetch=http_get, today=None):
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    today = today or datetime.date.today().isoformat()
    rows = []
    for token, url in pairs:
        row = {"token": token, "url": url, "networks": 0, "status": "ok", "fetched_on": today}
        try:
            body = fetch(url)
            row["networks"] = count_networks(json.loads(body))
            if row["networks"]:
                (out / f"{token}.json").write_bytes(body)
            else:
                row["status"] = "empty"
        except Exception as exc:  # network, HTTP and JSON errors all become a recorded status
            row["status"] = f"error: {exc}"
        rows.append(row)
    (out / "_manifest.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    rows = save_all(targets(_registry.bots(), a.only), a.out)
    for r in rows:
        print(f'{r["token"]:<18} {r["status"]:<10} {r["networks"]:>5}  {r["url"]}')
    print(f"registry checked_on={_registry.checked_on()}")
    sys.exit(0 if any(r["status"] == "ok" for r in rows) else 1)


if __name__ == "__main__":
    main()
