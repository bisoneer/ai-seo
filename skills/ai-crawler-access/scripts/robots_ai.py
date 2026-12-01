#!/usr/bin/env python3
"""Evaluate robots.txt rules for AI crawlers (RFC 9309: wildcards, $, longest match).

Usage:
  python3 robots_ai.py --site https://example.com --paths / /pricing /docs/
  python3 robots_ai.py --robots-file robots.txt --paths / /pricing
Prints JSON to stdout. Agents come from ../assets/ai_bots.json (see its checked_on).
Also reports Cloudflare's managed robots.txt block ("cloudflare": blocked_in_block lists the agents
it disallows at /, which are changed in the Cloudflare dashboard, not the origin file) and any
Content-Signal lines ("content_signals"; keys outside search, ai-input, ai-train, use are "unknown").
Content signals are preferences; no engine is known to be bound by them.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib

import _registry

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# (token, operator, purpose, kind) from ../assets/ai_bots.json. kind "token" = robots.txt control token.
AGENTS = [(b["token"], b["operator"], b["purpose"], b["kind"]) for b in _registry.bots()]


SIGNAL_KEYS = {"search", "ai-input", "ai-train", "use"}
CF_BEGIN, CF_END = "# begin cloudflare managed content", "# end cloudflare managed content"
CF_POLICY = "# as a condition of accessing this website, you agree to abide by the"


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


def parse_robots(text):
    """Return groups: [{"agents": [lowercase tokens], "rules": [(allow, pattern)], "signals": [raw values]}]."""
    groups, current, last_was_agent = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if current is None or not last_was_agent:
                current = {"agents": [], "rules": [], "signals": []}
                groups.append(current)
            current["agents"].append(value.lower())
            last_was_agent = True
        elif field in ("allow", "disallow", "content-signal"):
            last_was_agent = False
            if current is None or (field == "disallow" and value == ""):
                continue
            if field == "content-signal":
                current["signals"].append(value)
            else:
                current["rules"].append((field == "allow", value))
    return groups


def parse_signal(value):
    """'[/path] key=value, key=value' -> path, signals, keys outside the published set."""
    path = None
    if value.startswith("/"):
        path, _, value = value.partition(" ")
    signals = {}
    for part in value.split(","):
        key, sep, val = part.partition("=")
        if sep:
            signals[key.strip().lower()] = val.strip().lower()
    return {"path": path, "signals": signals, "unknown": [k for k in signals if k not in SIGNAL_KEYS]}


def content_signals(groups):
    return [dict(agents=g["agents"], **parse_signal(v)) for g in groups for v in g["signals"]]


def cloudflare(text):
    """Detect Cloudflare's managed robots.txt block and which registry agents it disallows at /."""
    low = text.lower()
    start = low.find(CF_BEGIN)
    blocked = []
    if start >= 0:
        end = low.find(CF_END, start)
        block = parse_robots(text[start:end if end >= 0 else len(text)])
        blocked = sorted(tok for tok, *_ in AGENTS
                         if select_rules(block, tok)[1] == "specific" and not is_allowed(block, tok, "/"))
    return {"managed_block": start >= 0, "policy_text": CF_POLICY in low, "blocked_in_block": blocked}


def select_rules(groups, token):
    tok = token.lower()
    chosen = [g for g in groups if tok in [a.split("/")[0] for a in g["agents"]]]
    kind = "specific"
    if not chosen:
        chosen = [g for g in groups if "*" in g["agents"]]
        kind = "*" if chosen else "none"
    return [rule for g in chosen for rule in g["rules"]], kind


def _pattern_regex(pattern):
    anchored = pattern.endswith("$")
    if anchored:
        pattern = pattern[:-1]
    body = "".join(".*" if ch == "*" else re.escape(ch) for ch in pattern)
    return re.compile(body + ("$" if anchored else ""))


def is_allowed(groups, token, path):
    rules, _ = select_rules(groups, token)
    best = None  # (pattern length, allow)
    for allow, pattern in rules:
        if _pattern_regex(pattern).match(path):
            length = len(pattern)
            if best is None or length > best[0] or (length == best[0] and allow):
                best = (length, allow)
    return True if best is None else best[1]


def evaluate(text, paths):
    groups = parse_robots(text)
    cf_blocked = set(cloudflare(text)["blocked_in_block"])
    out = []
    for token, operator, purpose, kind in AGENTS:
        _, matched = select_rules(groups, token)
        out.append({"agent": token, "operator": operator, "purpose": purpose, "kind": kind,
                    "group": matched, "allowed": {p: is_allowed(groups, token, p) for p in paths},
                    "cloudflare_block": token in cf_blocked})
    return out


def fetch_robots(site, timeout=20):
    p = urllib.parse.urlsplit(site)
    url = f"{p.scheme}://{p.netloc}/robots.txt"
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return url, resp.status, _gunzip(resp.read(500_000)).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return url, e.code, ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site", action="append", default=[],
                    help="repeat for each host (www, blog, docs): robots.txt applies per host")
    ap.add_argument("--robots-file", action="append", default=[])
    ap.add_argument("--paths", nargs="*", default=["/"])
    a = ap.parse_args()
    if not a.site and not a.robots_file:
        ap.error("give --site or --robots-file")
    reports, failed = [], False
    for path in a.robots_file:
        text = open(path, encoding="utf-8", errors="replace").read()
        reports.append(report(path, 200, "", text, a.paths))
    for site in a.site:
        try:
            url, status, text = fetch_robots(site)
        except Exception as e:  # network failure is a finding, not a crash
            reports.append({"site": site, "error": f"{type(e).__name__}: {e}"})
            failed = True
            continue
        note = ""
        if 400 <= status < 500:
            note, text = "robots.txt unavailable (4xx): crawlers treat the site as allow-all", ""
        elif status >= 500:
            note, text = "robots.txt server error (5xx): RFC 9309 crawlers treat the site as fully disallowed", \
                "User-agent: *\nDisallow: /\n"
        reports.append(report(url, status, note, text, a.paths))
    print(json.dumps(reports[0] if len(reports) == 1 else {"hosts": reports}, indent=2))
    if failed:
        sys.exit(2)


def report(url, status, note, text, paths):
    return {"robots_url": url, "status": status, "note": note,
            "cloudflare": cloudflare(text), "content_signals": content_signals(parse_robots(text)),
            "results": evaluate(text, paths)}


if __name__ == "__main__":
    main()
