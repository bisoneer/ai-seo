#!/usr/bin/env python3
"""Score captured AI answers: brand mention rate, own-domain citation rate, recommendations, competitors.

Usage:
  python3 score_answers.py --answers answers.jsonl --facts brand-facts.json [--prompts prompts.json ...]
      [--export-texts DIR] [--compare ENGINE_A ENGINE_B] [--prompt-ids ID ...] [--baseline before.json]
answers.jsonl lines: {"prompt_id","engine","method","run","captured_on","text","cited_urls":[...]}
  optional human judgments: "recommended": true|false, or "recommended_brands": ["Globex", "Acme"]
  (every brand the answer presents as a good choice, in its order; [] when it recommends none).
  Recommendation order gives each brand's average position (1 = recommended first).

Prompts tagged "brand", or whose text names the brand, are branded: reported per prompt and per intent,
but kept out of "headline" and "recommendations". A brand mention in a sentence holding one of the
brand-facts "not_us" markers is not counted. Rates are k/n sampled observations, not ranks.
Several --prompts files (for example prompt_matrix.py output, one per region) are merged; prompts carrying
"region" or "persona" add discovery-only "by_region" and "by_persona" breakdowns.
--prompt-ids scores only those prompts (the ones a fix targets). --baseline takes an earlier output of this
script and adds "change": before and after rates per prompt and engine, plus notes on anything that makes the
two runs unlike (prompt version, prompt set, engines, run counts). A change is a sampled observation, not proof
that the fix caused it.
"""
import argparse
import collections
import json
import pathlib
import re
import urllib.parse

DISCOVERY = {"category", "problem", "comparison", "alternative", "integration"}
TOTAL_KEYS = ("runs", "mentioned", "own_cited", "recommended", "judged")


def domain(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def is_own(dom, own):
    return any(dom == o or dom.endswith("." + o) for o in own)


def _has(low, name):
    return re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", low) is not None


def mentions(text, names, not_us=None):
    """Names found in text. A sentence holding a not_us marker does not count."""
    markers = [m for other in (not_us or []) for m in other.get("markers", [])]
    sentences = [x.lower() for x in re.split(r"(?<=[.!?])\s+|\n+", text) if x.strip()]
    keep = [x for x in sentences if not any(_has(x, m) for m in markers)]
    return [n for n in names if any(_has(x, n) for x in keep)]


def _rate(k, n):
    return f"{k}/{n}"


def _summary(t):
    runs = t.get("runs", 0)
    return {"runs": runs, "mention_rate": _rate(t.get("mentioned", 0), runs),
            "own_citation_rate": _rate(t.get("own_cited", 0), runs),
            "recommendation_rate": _rate(t["recommended"], t["judged"]) if t.get("judged") else "not judged"}


def _add(total, c):
    for k in TOTAL_KEYS:
        total[k] = total.get(k, 0) + c[k]


def score(answers, facts, prompts=None):
    prompts = prompts or {}
    brand = facts["brand"]
    aliases = facts.get("aliases") or [brand]
    own = {d.lower().removeprefix("www.") for d in facts.get("own_domains", [])}
    comps = facts.get("competitors", [])
    not_us = facts.get("not_us", [])
    canon = {c.lower(): c for c in comps}
    canon.update({x.lower(): brand for x in aliases + [brand]})

    def is_branded(pid):
        meta = prompts.get(pid, {})
        return meta.get("intent") == "brand" or bool(mentions(meta.get("prompt", ""), aliases))

    cells, cited = {}, collections.Counter()
    sov, first, untracked = collections.Counter(), collections.Counter(), collections.Counter()
    positions = collections.defaultdict(list)
    judged_lists = open_ground = 0
    for a in answers:
        pid = a["prompt_id"]
        c = cells.setdefault((pid, a["engine"]), {k: 0 for k in TOTAL_KEYS + ("listed", "open")} | {
            "competitors": collections.Counter(), "domains": collections.Counter(), "named": set()})
        text, urls = a.get("text", ""), a.get("cited_urls", [])
        doms = {domain(u) for u in urls}
        own_hit = bool(mentions(text, aliases, not_us))
        rivals = mentions(text, comps)
        c["runs"] += 1
        c["mentioned"] += own_hit
        c["own_cited"] += any(is_own(d, own) for d in doms)
        c["competitors"].update(rivals)
        c["named"].update(rivals + ([brand] if own_hit else []))
        recs = a.get("recommended_brands")
        names = None
        if isinstance(recs, list):
            names = list(dict.fromkeys(canon.get(str(b).strip().lower(), str(b).strip()) for b in recs))
        verdict = a.get("recommended")
        if not isinstance(verdict, bool) and names is not None:
            verdict = brand in names
        if isinstance(verdict, bool):  # human judgment, optional
            c["judged"] += 1
            c["recommended"] += verdict
        if names is not None:
            c["listed"] += 1
            c["open"] += not names
            if not is_branded(pid):
                judged_lists += 1
                open_ground += not names
                sov.update(names)
                if names:
                    first[names[0]] += 1
                for i, b in enumerate(names, 1):
                    positions[b].append(i)
                untracked.update(n for n in names if n.lower() not in canon)
        c["domains"].update(doms)
        cited.update(urls)

    rows, engines, intents, headline, warnings = [], {}, {}, {}, []
    regions, personas = {}, {}
    for (pid, eng), c in cells.items():
        meta = prompts.get(pid, {})
        intent = meta.get("intent") or "untagged"
        branded = is_branded(pid)
        msg = f"{pid}: {intent} prompt names the brand; it is scored as branded"
        if branded and intent in DISCOVERY and msg not in warnings:
            warnings.append(msg)
        rows.append({"prompt_id": pid, "prompt": meta.get("prompt", ""), "intent": meta.get("intent", ""),
                     "branded": branded, "engine": eng, **_summary(c),
                     **{k: meta[k] for k in ("base_id", "region", "persona") if meta.get(k)},
                     "open_ground": _rate(c["open"], c["listed"]) if c["listed"] else "not judged",
                     "competitors": dict(c["competitors"].most_common()),
                     "brands_named": sorted(c["named"]),
                     "top_domains": c["domains"].most_common(5)})
        _add(engines.setdefault(eng, {}), c)
        _add(intents.setdefault(intent, {}), c)
        if not branded:
            _add(headline, c)
            if meta.get("region"):
                _add(regions.setdefault(meta["region"], {}), c)
            if meta.get("persona"):
                _add(personas.setdefault(meta["persona"], {}), c)

    total = sum(sov.values())
    recommendations: dict = {"answers_judged": judged_lists}
    if judged_lists:
        recommendations.update({
            "open_ground": _rate(open_ground, judged_lists),
            "share_of_voice": {b: _rate(n, total) for b, n in sov.most_common()},
            "first_place": dict(first.most_common()),
            "average_position": {b: {"answers": len(p), "average": round(sum(p) / len(p), 1)}
                                 for b, p in sorted(positions.items(), key=lambda kv: (sum(kv[1]) / len(kv[1]), -len(kv[1])))},
            "untracked_competitors": {b: n for b, n in untracked.most_common() if n >= 2}})
    by_engine = {eng: {k: v for k, v in _summary(t).items() if k != "recommendation_rate"}
                 for eng, t in engines.items()}
    top = [{"url": u, "count": n, "own": is_own(domain(u), own)} for u, n in cited.most_common(50)]
    out = {"headline": {"scope": "discovery prompts only", **_summary(headline)},
           "by_intent": {i: _summary(t) for i, t in intents.items()}}
    if regions:
        out["by_region"] = {r: _summary(t) for r, t in regions.items()}
    if personas:
        out["by_persona"] = {p: _summary(t) for p, t in personas.items()}
    return out | {
            "recommendations": recommendations, "warnings": warnings,
            "cells": rows, "by_engine": by_engine, "top_cited_urls": top}


def compare(cells, engine_a, engine_b):
    """App vs API spot check: per prompt sampled on both engines, mention rate and tracked brands named."""
    by = collections.defaultdict(dict)
    for row in cells:
        if row["engine"] in (engine_a, engine_b):
            by[row["prompt_id"]][row["engine"]] = row
    out = []
    for pid, pair in by.items():
        if len(pair) == 2:
            sides = {e: {"mention_rate": pair[e]["mention_rate"], "brands": pair[e]["brands_named"]}
                     for e in (engine_a, engine_b)}
            out.append({"prompt_id": pid, **sides, "differs": sides[engine_a]["brands"] != sides[engine_b]["brands"]})
    return out


def _rates(row):
    return {k: row.get(k) for k in ("runs", "mention_rate", "own_citation_rate", "recommendation_rate")}


def change(before, after):
    """Before and after rates for the same prompts; notes say what makes the two runs unlike."""
    notes = []
    if before.get("prompt_version") != after.get("prompt_version"):
        notes.append(f"prompt version differs: {before.get('prompt_version')!r} then {after.get('prompt_version')!r}")
    if before.get("prompt_ids") != after.get("prompt_ids"):
        notes.append("prompt sets differ; compare only the cells listed under cells")
    b = {(r["prompt_id"], r["engine"]): r for r in before.get("cells", [])}
    a = {(r["prompt_id"], r["engine"]): r for r in after.get("cells", [])}
    cells = []
    for key in sorted(b.keys() & a.keys()):
        if b[key]["runs"] != a[key]["runs"]:
            notes.append(f"{key[0]} on {key[1]}: {b[key]['runs']} runs before, {a[key]['runs']} after")
        cells.append({"prompt_id": key[0], "engine": key[1], "before": _rates(b[key]), "after": _rates(a[key])})
    eng_b, eng_a = {k[1] for k in b}, {k[1] for k in a}
    if eng_b != eng_a:
        notes.append(f"engines differ: {sorted(eng_b)} then {sorted(eng_a)}")
    return {"headline": {"before": before.get("headline"), "after": after.get("headline")},
            "cells": cells,
            "only_before": [f"{p} on {e}" for p, e in sorted(b.keys() - a.keys())],
            "only_after": [f"{p} on {e}" for p, e in sorted(a.keys() - b.keys())],
            "notes": notes}


def export_texts(answers, directory):
    out = pathlib.Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    for a in answers:
        name = re.sub(r"[^\w.-]", "_", f'{a["prompt_id"]}__{a["engine"]}__{a.get("run", 0)}') + ".txt"
        (out / name).write_text(a.get("text", ""), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--prompts", nargs="+", help="one or more prompts files (merged by id)")
    ap.add_argument("--export-texts")
    ap.add_argument("--compare", nargs=2, metavar=("ENGINE_A", "ENGINE_B"),
                    help="app vs API spot check on the same prompts, e.g. chatgpt chatgpt-api")
    ap.add_argument("--prompt-ids", nargs="+", help="score only these prompt ids")
    ap.add_argument("--baseline", help="an earlier output of this script; adds before and after rates")
    a = ap.parse_args()
    answers = [json.loads(l) for l in open(a.answers, encoding="utf-8") if l.strip()]
    if a.prompt_ids:
        missing = sorted(set(a.prompt_ids) - {x["prompt_id"] for x in answers})
        if missing:
            ap.error(f"no answers for prompt ids: {', '.join(missing)}")
        answers = [x for x in answers if x["prompt_id"] in set(a.prompt_ids)]
    facts = json.loads(pathlib.Path(a.facts).read_text(encoding="utf-8"))
    prompts, versions = {}, []
    for path in a.prompts or []:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        prompts.update({p["id"]: p for p in data.get("prompts", [])})
        if data.get("version") and data["version"] not in versions:
            versions.append(data["version"])
    result_version = ", ".join(versions)
    if a.export_texts:
        export_texts(answers, a.export_texts)
    result = score(answers, facts, prompts)
    if a.compare:
        result["compare"] = compare(result["cells"], *a.compare)
    result["prompt_version"] = result_version
    result["answers"] = len(answers)
    if a.prompt_ids:
        result["prompt_ids"] = sorted(set(a.prompt_ids))
    if a.baseline:
        result["change"] = change(json.loads(pathlib.Path(a.baseline).read_text(encoding="utf-8")), result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
