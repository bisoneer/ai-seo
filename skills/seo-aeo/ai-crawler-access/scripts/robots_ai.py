#!/usr/bin/env python3
"""Evaluate robots.txt rules for AI crawlers (RFC 9309: wildcards, $, longest match).

Usage:
  python3 robots_ai.py --site https://example.com --paths / /pricing /docs/
  python3 robots_ai.py --robots-file robots.txt --paths / /pricing
Prints JSON to stdout. Agents come from ../assets/ai_bots.json (see its checked_on).
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import _registry

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# (token, operator, purpose, kind) from ../assets/ai_bots.json. kind "token" = robots.txt control token.
AGENTS = [(b["token"], b["operator"], b["purpose"], b["kind"]) for b in _registry.bots()]


def parse_robots(text):
    """Return groups: [{"agents": [lowercase tokens], "rules": [(allow, pattern)]}]."""
    groups, current, last_was_agent = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = line.split(":", 1)
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if current is None or not last_was_agent:
                current = {"agents": [], "rules": []}
                groups.append(current)
            current["agents"].append(value.lower())
            last_was_agent = True
        elif field in ("allow", "disallow"):
            last_was_agent = False
            if current is None or (field == "disallow" and value == ""):
                continue
            current["rules"].append((field == "allow", value))
    return groups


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
    out = []
    for token, operator, purpose, kind in AGENTS:
        _, matched = select_rules(groups, token)
        out.append({"agent": token, "operator": operator, "purpose": purpose, "kind": kind,
                    "group": matched, "allowed": {p: is_allowed(groups, token, p) for p in paths}})
    return out


def fetch_robots(site, timeout=20):
    p = urllib.parse.urlsplit(site)
    url = f"{p.scheme}://{p.netloc}/robots.txt"
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return url, resp.status, resp.read(500_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return url, e.code, ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--site")
    ap.add_argument("--robots-file")
    ap.add_argument("--paths", nargs="*", default=["/"])
    a = ap.parse_args()
    note = ""
    if a.robots_file:
        url, status, text = a.robots_file, 200, open(a.robots_file, encoding="utf-8", errors="replace").read()
    elif a.site:
        try:
            url, status, text = fetch_robots(a.site)
        except Exception as e:  # network failure is a finding, not a crash
            print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
            sys.exit(2)
        if 400 <= status < 500:
            note, text = "robots.txt unavailable (4xx): crawlers treat the site as allow-all", ""
        elif status >= 500:
            note, text = "robots.txt server error (5xx): RFC 9309 crawlers treat the site as fully disallowed", \
                "User-agent: *\nDisallow: /\n"
    else:
        ap.error("give --site or --robots-file")
    print(json.dumps({"robots_url": url, "status": status, "note": note,
                      "results": evaluate(text, a.paths)}, indent=2))


if __name__ == "__main__":
    main()
