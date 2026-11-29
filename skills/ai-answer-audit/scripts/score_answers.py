#!/usr/bin/env python3
"""Score captured AI answers: brand mention rate, own-domain citation rate, competitors, cited URLs.

Usage:
  python3 score_answers.py --answers answers.jsonl --facts brand-facts.json [--prompts prompts.json]
      [--export-texts DIR]
answers.jsonl lines: {"prompt_id","engine","method","run","captured_on","text","cited_urls":[...]}
Rates are k/n sampled observations, not ranks.
"""
import argparse
import collections
import json
import pathlib
import re
import urllib.parse


def domain(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def is_own(dom, own):
    return any(dom == o or dom.endswith("." + o) for o in own)


def mentions(text, names):
    low = text.lower()
    return [n for n in names if re.search(r"(?<!\w)" + re.escape(n.lower()) + r"(?!\w)", low)]


def score(answers, facts, prompts=None):
    prompts = prompts or {}
    aliases = facts.get("aliases") or [facts["brand"]]
    own = {d.lower().removeprefix("www.") for d in facts.get("own_domains", [])}
    comps = facts.get("competitors", [])
    cells, cited = {}, collections.Counter()
    for a in answers:
        key = (a["prompt_id"], a["engine"])
        c = cells.setdefault(key, {"runs": 0, "mentioned": 0, "own_cited": 0, "recommended": 0, "judged": 0,
                                   "competitors": collections.Counter(), "domains": collections.Counter()})
        text, urls = a.get("text", ""), a.get("cited_urls", [])
        doms = {domain(u) for u in urls}
        c["runs"] += 1
        c["mentioned"] += bool(mentions(text, aliases))
        c["own_cited"] += any(is_own(d, own) for d in doms)
        c["competitors"].update(mentions(text, comps))
        if isinstance(a.get("recommended"), bool):  # human judgement, optional
            c["judged"] += 1
            c["recommended"] += a["recommended"]
        c["domains"].update(doms)
        cited.update(urls)
    rows, engines = [], {}
    for (pid, eng), c in cells.items():
        meta = prompts.get(pid, {})
        rows.append({"prompt_id": pid, "prompt": meta.get("prompt", ""), "intent": meta.get("intent", ""),
                     "engine": eng, "runs": c["runs"], "mention_rate": f'{c["mentioned"]}/{c["runs"]}',
                     "own_citation_rate": f'{c["own_cited"]}/{c["runs"]}',
                     "recommendation_rate": (f'{c["recommended"]}/{c["judged"]}' if c["judged"]
                                             else "not judged"),
                     "competitors": dict(c["competitors"].most_common()),
                     "top_domains": c["domains"].most_common(5)})
        e = engines.setdefault(eng, [0, 0, 0])
        e[0] += c["runs"]
        e[1] += c["mentioned"]
        e[2] += c["own_cited"]
    by_engine = {eng: {"runs": n, "mention_rate": f"{m}/{n}", "own_citation_rate": f"{o}/{n}"}
                 for eng, (n, m, o) in engines.items()}
    top = [{"url": u, "count": n, "own": is_own(domain(u), own)} for u, n in cited.most_common(50)]
    return {"cells": rows, "by_engine": by_engine, "top_cited_urls": top}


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
    ap.add_argument("--prompts")
    ap.add_argument("--export-texts")
    a = ap.parse_args()
    answers = [json.loads(l) for l in open(a.answers, encoding="utf-8") if l.strip()]
    facts = json.loads(pathlib.Path(a.facts).read_text(encoding="utf-8"))
    prompts = {}
    if a.prompts:
        data = json.loads(pathlib.Path(a.prompts).read_text(encoding="utf-8"))
        prompts = {p["id"]: p for p in data.get("prompts", [])}
        result_version = data.get("version", "")
    else:
        result_version = ""
    if a.export_texts:
        export_texts(answers, a.export_texts)
    result = score(answers, facts, prompts)
    result["prompt_version"] = result_version
    result["answers"] = len(answers)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
