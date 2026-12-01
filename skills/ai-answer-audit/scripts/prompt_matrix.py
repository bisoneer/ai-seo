#!/usr/bin/env python3
"""Expand an ai-answer-audit prompt set into persona and region variants, and estimate a panel's cost first.

  python3 prompt_matrix.py expand --prompts aeo/prompts.json --variants aeo/variants.json --out-dir aeo/matrix
  python3 prompt_matrix.py estimate --prompts aeo/matrix/prompts.us.json --engines 4 --runs 3 --raw aeo/dfs/chatgpt-raw.jsonl
  python3 prompt_matrix.py estimate --prompts aeo/prompts.json --engines 2 --runs 3 --cost-per-call 0.01 --per-month 4

variants.json: {"personas": [{"id": "ops", "prefix": "I run operations at a 20-person agency."}],
                "regions": [{"id": "us", "country": "US"}]}
expand writes prompts.<region>.json per region, ids prompt~persona~region, keeping each prompt's intent and
adding base_id, persona, region, and country, so score_answers.py can report by region and persona. Run each
file with dataforseo dfs_api.py llm --country <country>. Personas are words in the prompt, not a real user's
history. A persona prefix that names the brand is refused: every variant would be scored as branded.
estimate takes --cost-per-call, or the mean "cost" of earlier raw DataForSEO lines (--raw).
Standard library only.
"""
import argparse
import json
import pathlib
import re
import sys

MAX_PROMPT = 500
PLACEHOLDER = re.compile(r"\[[^\]]+\]")


def _names(text, name):
    return bool(name) and re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", text.lower()) is not None


def expand(doc, variants):
    brand = doc.get("brand") or ""
    personas = variants.get("personas") or [{"id": "base", "prefix": ""}]
    regions = variants.get("regions") or [{"id": "any", "country": None}]
    files = {}
    for region in regions:
        rows = []
        for p in doc["prompts"]:
            for persona in personas:
                text = " ".join(x for x in ((persona.get("prefix") or "").strip(), p["prompt"].strip()) if x)
                pid = f'{p["id"]}~{persona["id"]}~{region["id"]}'
                if PLACEHOLDER.search(text):
                    raise ValueError(f"{pid}: fill the [placeholders] first")
                if _names(persona.get("prefix") or "", brand):
                    raise ValueError(f"{pid}: persona prefix names the brand")
                if len(text) > MAX_PROMPT:
                    raise ValueError(f"{pid}: over {MAX_PROMPT} characters")
                rows.append({"id": pid, "base_id": p["id"], "intent": p.get("intent", ""), "persona": persona["id"],
                             "region": region["id"], "country": region.get("country"), "prompt": text})
        files[region["id"]] = {"version": doc.get("version"), "brand": doc.get("brand"),
                               "country": region.get("country"), "prompts": rows}
    return files


def mean_cost(lines):
    costs = [float((x.get("response") or {}).get("cost") or 0) for x in lines]
    if not costs:
        raise ValueError("no raw responses to take a cost from")
    return round(sum(costs) / len(costs), 6)


def estimate(prompts, engines, runs, cost_per_call, per_month=4):
    calls = prompts * engines * runs
    return {"calls_per_run": calls, "usd_per_run": round(calls * cost_per_call, 2), "runs_per_month": per_month,
            "usd_per_month": round(calls * cost_per_call * per_month, 2)}


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Prompt variants and panel cost")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("expand")
    e.add_argument("--prompts", required=True)
    e.add_argument("--variants", required=True)
    e.add_argument("--out-dir", required=True)
    s = sub.add_parser("estimate")
    s.add_argument("--prompts", nargs="+", required=True)
    s.add_argument("--engines", type=int, required=True)
    s.add_argument("--runs", type=int, default=3)
    s.add_argument("--cost-per-call", type=float)
    s.add_argument("--raw", nargs="+")
    s.add_argument("--per-month", type=int, default=4)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "expand":
            out = pathlib.Path(a.out_dir)
            out.mkdir(parents=True, exist_ok=True)
            for region, doc in expand(read_json(a.prompts), read_json(a.variants)).items():
                (out / f"prompts.{region}.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
                print(f"prompts.{region}.json: {len(doc['prompts'])} prompts")
        else:
            if a.cost_per_call is None and not a.raw:
                raise ValueError("give --cost-per-call or --raw")
            cost = a.cost_per_call
            if cost is None:
                lines = [json.loads(x) for p in a.raw for x in pathlib.Path(p).read_text(encoding="utf-8").splitlines()
                         if x.strip()]
                cost = mean_cost(lines)
            count = sum(len(read_json(p)["prompts"]) for p in a.prompts)
            print(json.dumps(dict(estimate(count, a.engines, a.runs, cost, a.per_month), prompts=count,
                                  cost_per_call=cost)))
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
