#!/usr/bin/env python3
"""Count which websites AI answers cite, and which cited pages leave the brand out.

Usage:
  python3 citation_census.py --answers answers.jsonl --facts brand-facts.json [--prompts prompts.json]
      [--all-prompts] [--min 2] [--kind DOMAIN=KIND ...] [--own-urls FILE]

Reads the same answers.jsonl and brand-facts.json as score_answers.py. Discovery prompts only by
default (prompts tagged "brand", or whose text names the brand, are left out); --all-prompts keeps them.

Output (JSON):
  domains        each cited domain: answers citing it (k/n), prompts, engines, kind, own
  by_kind        answers citing at least one domain of each kind (community, video, reviews, ...)
  outreach       third-party pages cited in --min or more answers that never mention the brand
  community      forum and video pages cited (Reddit, YouTube, Quora, ...)
  own_not_recommended  own pages cited in answers that do not recommend the brand
  wrong_fact_sources   answers repeating a "stale" value from brand-facts.json (all prompts,
                 branded included) and the pages they cited: candidates for the stale source
  own_cited      every own-domain URL the answers cite (all prompts); --own-urls FILE also writes
                 them one per line, for technical-audit url_check.py to find dead or redirected ones
  fan_out        searches the engines ran before answering (answer lines carrying "fan_out_queries",
                 e.g. from dataforseo dfs_api.py answers), counted across answers in scope, most frequent first
Counts are sampled observations from the captured answers, not a rank.
"""
import argparse
import collections
import json
import pathlib
import sys
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from score_answers import _rate, domain, is_own, mentions  # noqa: E402

KINDS = {
    "community": ["reddit.com", "quora.com", "news.ycombinator.com", "stackoverflow.com", "stackexchange.com"],
    "video": ["youtube.com", "youtu.be", "vimeo.com", "tiktok.com"],
    "reviews": ["g2.com", "capterra.com", "trustradius.com", "getapp.com", "softwareadvice.com",
                "trustpilot.com", "yelp.com", "producthunt.com"],
    "code": ["github.com", "gitlab.com", "npmjs.com", "pypi.org"],
    "reference": ["wikipedia.org", "wikidata.org"],
    "social": ["linkedin.com", "x.com", "twitter.com", "facebook.com", "instagram.com"],
    "blog-platform": ["medium.com", "substack.com", "dev.to"],
}
COMMUNITY = {"community", "video"}


def kind_of(dom, own, overrides):
    if is_own(dom, own):
        return "own"
    for d, k in overrides.items():
        if dom == d or dom.endswith("." + d):
            return k
    for k, doms in KINDS.items():
        if any(dom == d or dom.endswith("." + d) for d in doms):
            return k
    return "other"


def census(answers, facts, prompts=None, all_prompts=False, min_answers=2, overrides=None):
    prompts, overrides = prompts or {}, overrides or {}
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

    stale = [(f.get("id", ""), v) for f in facts.get("facts", []) for v in f.get("stale", []) if v]
    n = 0
    def new_domain() -> dict[str, Any]:
        return {"answers": 0, "prompts": set(), "engines": set()}

    def new_page() -> dict[str, Any]:
        return {"answers": 0, "mention_us": 0, "recommend_us": 0, "judged": 0, "prompts": set(), "engines": set(),
                "competitors_named": collections.Counter(), "recommended": collections.Counter()}

    dom_stats: dict[str, dict[str, Any]] = collections.defaultdict(new_domain)
    page: dict[str, dict[str, Any]] = collections.defaultdict(new_page)
    kinds_hit = collections.Counter()
    wrong, wrong_urls = [], collections.Counter()
    own_cited = collections.Counter()
    fan: dict[str, dict[str, Any]] = {}
    for a in answers:
        pid, eng = a["prompt_id"], a["engine"]
        text, urls = a.get("text", ""), list(dict.fromkeys(a.get("cited_urls", [])))
        own_cited.update(u for u in urls if is_own(domain(u), own))
        low = text.lower()
        for fid, value in stale:
            if value.lower() in low:
                wrong.append({"prompt_id": pid, "engine": eng, "run": a.get("run"), "fact": fid,
                              "stale_value": value, "cited_urls": urls})
                wrong_urls.update(urls)
        if is_branded(pid) and not all_prompts:
            continue
        n += 1
        for q in dict.fromkeys(str(x).strip().lower() for x in a.get("fan_out_queries") or [] if str(x).strip()):
            f = fan.setdefault(q, {"query": q, "answers": 0, "prompts": set(), "engines": set()})
            f["answers"] += 1
            f["prompts"].add(pid)
            f["engines"].add(eng)
        us = bool(mentions(text, aliases, not_us))
        rivals = mentions(text, comps)
        recs = a.get("recommended_brands")
        names = None
        if isinstance(recs, list):
            names = list(dict.fromkeys(canon.get(str(b).strip().lower(), str(b).strip()) for b in recs))
        verdict = a.get("recommended")
        if not isinstance(verdict, bool) and names is not None:
            verdict = brand in names
        doms = {domain(u) for u in urls}
        kinds_hit.update({kind_of(d, own, overrides) for d in doms})
        for d in doms:
            s = dom_stats[d]
            s["answers"] += 1
            s["prompts"].add(pid)
            s["engines"].add(eng)
        for u in urls:
            p = page[u]
            p["answers"] += 1
            p["mention_us"] += us
            p["prompts"].add(pid)
            p["engines"].add(eng)
            p["competitors_named"].update(rivals)
            if isinstance(verdict, bool):
                p["judged"] += 1
                p["recommend_us"] += verdict
            if names:
                p["recommended"].update(x for x in names if x != brand)

    def page_row(u, p):
        d = domain(u)
        return {"url": u, "domain": d, "kind": kind_of(d, own, overrides),
                "answers": _rate(p["answers"], n), "prompts": len(p["prompts"]), "engines": sorted(p["engines"]),
                "mention_us": _rate(p["mention_us"], p["answers"]),
                "competitors_named": dict(p["competitors_named"].most_common()),
                "competitors_recommended": dict(p["recommended"].most_common())}

    ranked = sorted(page.items(), key=lambda kv: (-kv[1]["answers"], kv[0]))
    domains = [{"domain": d, "kind": kind_of(d, own, overrides), "own": is_own(d, own),
                "answers": _rate(s["answers"], n), "prompts": len(s["prompts"]), "engines": sorted(s["engines"])}
               for d, s in sorted(dom_stats.items(), key=lambda kv: (-kv[1]["answers"], kv[0]))]
    outreach = [page_row(u, p) for u, p in ranked
                if not is_own(domain(u), own) and p["answers"] >= min_answers and p["mention_us"] == 0]
    community = [page_row(u, p) for u, p in ranked if kind_of(domain(u), own, overrides) in COMMUNITY]
    own_nr = []
    for u, p in ranked:
        if not is_own(domain(u), own):
            continue
        row = page_row(u, p)
        if p["judged"]:
            if p["recommend_us"] < p["judged"]:
                own_nr.append(row | {"recommend_us": _rate(p["recommend_us"], p["judged"])})
        elif p["mention_us"] < p["answers"]:
            own_nr.append(row | {"recommend_us": "not judged"})
    return {
        "scope": "all prompts" if all_prompts else "discovery prompts only",
        "answers": n,
        "domains": domains,
        "by_kind": {k: _rate(v, n) for k, v in kinds_hit.most_common()},
        "outreach": outreach,
        "community": community,
        "own_not_recommended": own_nr,
        "own_cited": [{"url": u, "count": k} for u, k in sorted(own_cited.items(), key=lambda kv: (-kv[1], kv[0]))],
        "fan_out": [{"query": f["query"], "answers": _rate(f["answers"], n), "prompts": len(f["prompts"]),
                     "engines": sorted(f["engines"])}
                    for f in sorted(fan.values(), key=lambda f: (-f["answers"], -len(f["prompts"]), f["query"]))],
        "wrong_fact_sources": {
            "answers": wrong,
            "cited_by_wrong_answers": [{"url": u, "count": c, "own": is_own(domain(u), own)}
                                       for u, c in wrong_urls.most_common()]},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--prompts", nargs="+", help="one or more prompts files (merged by id)")
    ap.add_argument("--all-prompts", action="store_true", help="keep branded prompts in the census")
    ap.add_argument("--min", type=int, default=2, help="answers a page needs to be an outreach target")
    ap.add_argument("--kind", action="append", default=[], metavar="DOMAIN=KIND",
                    help="label a domain, e.g. --kind bestemailtools.com=list")
    ap.add_argument("--own-urls", help="also write every own-domain URL cited, one per line, to this file")
    a = ap.parse_args()
    overrides = {}
    for item in a.kind:
        d, _, k = item.partition("=")
        if not d or not k:
            ap.error(f"--kind needs DOMAIN=KIND, got {item!r}")
        overrides[d.lower().removeprefix("www.")] = k
    answers = [json.loads(l) for l in open(a.answers, encoding="utf-8") if l.strip()]
    facts = json.loads(pathlib.Path(a.facts).read_text(encoding="utf-8"))
    prompts = {}
    for path in a.prompts or []:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        prompts.update({p["id"]: p for p in data.get("prompts", [])})
    result = census(answers, facts, prompts, a.all_prompts, a.min, overrides)
    if a.own_urls:
        pathlib.Path(a.own_urls).write_text("".join(r["url"] + "\n" for r in result["own_cited"]), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
