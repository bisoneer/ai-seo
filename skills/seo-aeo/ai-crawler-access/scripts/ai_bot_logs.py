#!/usr/bin/env python3
"""Summarize AI crawler activity and AI referrals from access logs (.gz ok).

Usage:
  python3 ai_bot_logs.py access.log [access.log.1.gz ...] [--format combined|cloudflare]
      [--ranges DIR] [--priority urls.txt] [--out summary.json]
--ranges: directory of published IP-range JSON files named <AgentToken>.json (e.g. GPTBot.json).
Agents without a range file are reported as unknown_verification, not as fake.
"""
import argparse
import collections
import gzip
import ipaddress
import json
import pathlib
import re
import urllib.parse
from datetime import datetime, timezone

import _registry

# Longest token first so a longer name is never shadowed by a shorter substring.
AGENT_TOKENS = sorted((b["token"] for b in _registry.bots() if b["kind"] == "crawler"),
                      key=len, reverse=True)
AI_REFERRERS = ["chatgpt.com", "chat.openai.com", "perplexity.ai", "claude.ai",
                "gemini.google.com", "copilot.microsoft.com"]
LINE = re.compile(r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+)[^"]*" '
                  r'(?P<status>\d{3}) \S+ "(?P<ref>[^"]*)" "(?P<ua>[^"]*)"')


def parse_combined(line):
    m = LINE.match(line)
    if not m:
        return None
    try:
        ts = datetime.strptime(m["ts"], "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return None
    return {"ip": m["ip"], "ts": ts, "path": m["path"], "status": int(m["status"]),
            "ref": m["ref"], "ua": m["ua"]}


def parse_cloudflare(line):
    try:
        r = json.loads(line)
        ts = r["EdgeStartTimestamp"]
        if isinstance(ts, (int, float)):
            secs = ts / 1e9 if ts > 1e17 else ts / 1e3 if ts > 1e11 else ts
            ts = datetime.fromtimestamp(secs, tz=timezone.utc)
        else:
            ts = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        return {"ip": r.get("ClientIP", ""), "ts": ts, "path": r.get("ClientRequestURI", "/"),
                "status": int(r.get("EdgeResponseStatus", 0)), "ref": r.get("ClientRequestReferer", ""),
                "ua": r.get("ClientRequestUserAgent", "")}
    except (ValueError, KeyError, TypeError):
        return None


def classify_ua(ua):
    low = ua.lower()
    for token in AGENT_TOKENS:
        if token.lower() in low:
            return token
    return None


def _collect_networks(node, out):
    if isinstance(node, dict):
        for v in node.values():
            _collect_networks(v, out)
    elif isinstance(node, list):
        for v in node:
            _collect_networks(v, out)
    elif isinstance(node, str) and "/" in node:
        try:
            out.append(ipaddress.ip_network(node, strict=False))
        except ValueError:
            pass


def load_ranges(directory):
    ranges = {}
    for f in pathlib.Path(directory).glob("*.json"):
        nets = []
        _collect_networks(json.loads(f.read_text(encoding="utf-8")), nets)
        ranges[f.stem.lower()] = nets
    return ranges


def verify_ip(ip, token, ranges):
    nets = ranges.get(token.lower())
    if nets is None:
        return None
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(addr in n for n in nets if n.version == addr.version)


def _ai_referrer(ref):
    host = (urllib.parse.urlsplit(ref).hostname or "") if ref and ref != "-" else ""
    for d in AI_REFERRERS:
        if host == d or host.endswith("." + d):
            return d
    return None


def summarize(lines, ranges=None, fmt="combined", priority_paths=None):
    ranges = ranges or {}
    parse = parse_cloudflare if fmt == "cloudflare" else parse_combined
    stats, parsed, unparsed = {}, 0, 0
    referrals, referral_pages = collections.Counter(), collections.Counter()
    for line in lines:
        r = parse(line.rstrip("\n"))
        if r is None:
            unparsed += 1
            continue
        parsed += 1
        path = r["path"].split("?", 1)[0] or "/"
        ref = _ai_referrer(r.get("ref", ""))
        if ref:
            referrals[ref] += 1
            referral_pages[path] += 1
        token = classify_ua(r["ua"])
        if not token:
            continue
        s = stats.setdefault(token, {"hits": 0, "verified": 0, "failed_verification": 0,
                                     "unknown_verification": 0, "status": collections.Counter(),
                                     "paths": collections.Counter(), "errors": collections.Counter(),
                                     "days": collections.Counter(), "first": None, "last": None})
        s["hits"] += 1
        v = verify_ip(r["ip"], token, ranges)
        s[{True: "verified", False: "failed_verification", None: "unknown_verification"}[v]] += 1
        s["status"][str(r["status"])] += 1
        s["paths"][path] += 1
        if r["status"] >= 400:
            s["errors"][f'{r["status"]} {path}'] += 1
        s["days"][r["ts"].date().isoformat()] += 1
        s["first"] = min(s["first"], r["ts"]) if s["first"] else r["ts"]
        s["last"] = max(s["last"], r["ts"]) if s["last"] else r["ts"]
    agents = {}
    for token, s in sorted(stats.items(), key=lambda kv: -kv[1]["hits"]):
        agents[token] = {k: s[k] for k in ("hits", "verified", "failed_verification", "unknown_verification")}
        agents[token].update({"unique_paths": len(s["paths"]), "status": dict(s["status"]),
                              "top_paths": s["paths"].most_common(20), "top_errors": s["errors"].most_common(20),
                              "days": dict(sorted(s["days"].items())),
                              "first_seen": s["first"].isoformat(), "last_seen": s["last"].isoformat()})
    out = {"parsed_lines": parsed, "unparsed_lines": unparsed, "agents": agents,
           "ai_referrals": dict(referrals), "ai_referral_pages": dict(referral_pages.most_common(50))}
    if priority_paths is not None:
        cov = {p: {t: stats[t]["paths"].get(p, 0) for t in stats} for p in priority_paths}
        out["priority_coverage"] = cov
        out["never_fetched"] = [p for p, by in cov.items() if not any(by.values())]
    return out


def to_markdown(summary):
    rows = ["| Agent | Hits | Verified | Failed | Unknown | 2xx | 3xx | 4xx | 5xx | Unique paths | Last seen |",
            "|---|---|---|---|---|---|---|---|---|---|---|"]
    for token, a in summary["agents"].items():
        by = collections.Counter()
        for code, n in a["status"].items():
            by[code[0] + "xx"] += n
        rows.append(f'| {token} | {a["hits"]} | {a["verified"]} | {a["failed_verification"]} | '
                    f'{a["unknown_verification"]} | {by["2xx"]} | {by["3xx"]} | {by["4xx"]} | {by["5xx"]} | '
                    f'{a["unique_paths"]} | {a["last_seen"][:10]} |')
    return "\n".join(rows)


def _open(path):
    return gzip.open(path, "rt", errors="replace") if str(path).endswith(".gz") else \
        open(path, encoding="utf-8", errors="replace")


def _iter_lines(paths):
    for p in paths:
        with _open(p) as f:
            yield from f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("logs", nargs="+")
    ap.add_argument("--format", choices=["combined", "cloudflare"], default="combined")
    ap.add_argument("--ranges")
    ap.add_argument("--priority")
    ap.add_argument("--out")
    a = ap.parse_args()
    ranges = load_ranges(a.ranges) if a.ranges else {}
    priority = None
    if a.priority:
        priority = [urllib.parse.urlsplit(l.strip()).path or "/"
                    for l in open(a.priority, encoding="utf-8") if l.strip() and not l.startswith("#")]
    summary = summarize(_iter_lines(a.logs), ranges, a.format, priority)
    summary["range_files"] = sorted(ranges)
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f'parsed={summary["parsed_lines"]} unparsed={summary["unparsed_lines"]}\n')
    print(to_markdown(summary))


if __name__ == "__main__":
    main()
