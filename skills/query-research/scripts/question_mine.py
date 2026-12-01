#!/usr/bin/env python3
"""Mine buyer questions from autocomplete (Google, Bing), GSC query exports, and sales/support notes.

Usage:
  python3 question_mine.py --seeds "crm for agencies" "acme" [--gsc-csv Queries.csv] [--text-file notes.txt] > questions.csv
Output CSV: question,intent,source,seed,impressions
Autocomplete = demand signal, not search volume.
"""
import argparse
import csv
import json
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request
import zlib

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
PREFIXES = ["how", "what", "why", "is", "can", "does"]
SUFFIXES = ["vs", "alternative", "pricing", "cost", "for", "integration", "review"]
SUGGEST = {
    "google": "https://suggestqueries.google.com/complete/search?client=firefox&hl=en&gl=us&q={}",
    "bing": "https://api.bing.com/osjson.aspx?query={}",
}
INTENT_RULES = [
    ("alternative", r"\b(alternatives?|competitors?|replace|instead of|switch(ing)? from)\b"),
    ("comparison", r"\b(vs\.?|versus|compared?|comparison|difference between|better than)\b"),
    ("pricing", r"\b(price|prices|pricing|cost|costs|cheap|free|plans?|fees?|subscription)\b"),
    ("integration", r"\b(integrat\w*|connect\w*|api|works with|plugin|sync\w*)\b"),
    ("trust", r"\b(reviews?|legit|safe|secure|security|soc ?2|gdpr|hipaa|complaints?)\b"),
    ("fit", r"\b(for (small|enterprise|startup|agenc|team|beginner|freelanc)\w*|is .+ (good|worth|right))\b"),
    ("how-to", r"^how (to|do|does|can)\b"),
    ("definition", r"^what (is|are)\b|\b(meaning|definition)\b"),
]
QUESTION_START = re.compile(r"^(how|what|why|when|which|who|where|is|are|can|does|do|should|will)\b")
EXCLUDE = re.compile(r"\b(jobs?|salary|salaries|careers?|login|log in|sign in|internships?|course|certification)\b")
FIELDS = ["question", "intent", "source", "seed", "impressions"]


def _gunzip(data):
    """Some servers send gzip even when it wasn't requested; decode it (a truncated stream is fine)."""
    if data[:2] == b"\x1f\x8b":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(data)
        except zlib.error:
            return data
    return data


def _norm(s):
    return " ".join(s.lower().split())


def classify_intent(question):
    qn = _norm(question)
    for name, rx in INTENT_RULES:
        if re.search(rx, qn):
            return name
    return "other"


def is_buyer_question(question):
    qn = _norm(question)
    if EXCLUDE.search(qn):
        return False
    return bool(QUESTION_START.match(qn) or qn.endswith("?") or classify_intent(qn) != "other")


def _row(question, source, seed="", impressions=""):
    return {"question": _norm(question), "intent": classify_intent(question), "source": source,
            "seed": seed, "impressions": impressions}


def parse_suggest(raw):
    try:
        data = json.loads(raw)
    except ValueError:
        return []
    if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list):
        return [s for s in data[1] if isinstance(s, str)]
    return []


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return _gunzip(resp.read()).decode("utf-8", "replace")


def from_autocomplete(seed, delay=0.5):
    rows = []
    queries = [seed] + [f"{p} {seed}" for p in PREFIXES] + [f"{seed} {s}" for s in SUFFIXES]
    for engine, tmpl in SUGGEST.items():
        for qry in queries:
            try:
                suggestions = parse_suggest(_get(tmpl.format(urllib.parse.quote(qry))))
            except Exception as e:  # one failed call must not kill the run
                print(f"warn: {engine} {qry!r}: {e}", file=sys.stderr)
                suggestions = []
            rows += [_row(s, f"autocomplete-{engine}", seed=seed) for s in suggestions if is_buyer_question(s)]
            time.sleep(delay)
    return rows


def from_gsc_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        names = reader.fieldnames or []
        qcol = next((c for c in names if c.strip().lower() in ("top queries", "query", "queries")), None)
        if qcol is None:
            raise SystemExit(f"no query column in {path}: {names}")
        icol = next((c for c in names if c.strip().lower() == "impressions"), None)
        for r in reader:
            if is_buyer_question(r[qcol]):
                rows.append(_row(r[qcol], "gsc", impressions=r.get(icol, "") if icol else ""))
    return rows


def from_notes(path):
    lines = pathlib.Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    return [_row(line, "notes") for line in lines if line.strip().endswith("?")]


def dedupe(rows):
    out = {}
    for r in rows:
        k = _norm(r["question"]).rstrip("?").strip()
        if k not in out:
            out[k] = dict(r)
            continue
        kept = out[k]
        if r["source"] not in kept["source"].split("+"):
            kept["source"] += "+" + r["source"]
        if r.get("impressions") and not kept.get("impressions"):
            kept["impressions"] = r["impressions"]
    return sorted(out.values(), key=lambda r: (r["intent"], r["question"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", nargs="*", default=[])
    ap.add_argument("--gsc-csv")
    ap.add_argument("--text-file")
    ap.add_argument("--delay", type=float, default=0.5)
    a = ap.parse_args()
    rows = []
    if a.text_file:
        rows += from_notes(a.text_file)
    if a.gsc_csv:
        rows += from_gsc_csv(a.gsc_csv)
    for seed in a.seeds:
        rows += from_autocomplete(seed, a.delay)
    if not rows and not (a.seeds or a.gsc_csv or a.text_file):
        ap.error("give --seeds, --gsc-csv, or --text-file")
    w = csv.DictWriter(sys.stdout, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(dedupe(rows))


if __name__ == "__main__":
    main()
