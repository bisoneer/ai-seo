import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import score_answers as s  # noqa: E402

FACTS = {"brand": "Acme", "aliases": ["Acme", "Acme.io"], "own_domains": ["acme.io"],
         "competitors": ["Globex", "Initech"]}
ANS = [
    {"prompt_id": "p1", "engine": "perplexity", "run": 1, "text": "Top picks: Globex, Acme, Initech.",
     "cited_urls": ["https://www.acme.io/pricing", "https://g2.com/x"]},
    {"prompt_id": "p1", "engine": "perplexity", "run": 2, "text": "Globex is best.", "cited_urls": ["https://g2.com/x"]},
    {"prompt_id": "p1", "engine": "chatgpt", "run": 1, "text": "Consider acme or Globex",
     "cited_urls": ["https://docs.acme.io/a"]},
]


def test_rates_per_cell():
    cell = next(c for c in s.score(ANS, FACTS)["cells"] if c["engine"] == "perplexity")
    assert cell["mention_rate"] == "1/2" and cell["own_citation_rate"] == "1/2"
    assert cell["competitors"] == {"Globex": 2, "Initech": 1}


def test_subdomain_is_own_and_mentions_case_insensitive():
    cell = next(c for c in s.score(ANS, FACTS)["cells"] if c["engine"] == "chatgpt")
    assert cell["mention_rate"] == "1/1" and cell["own_citation_rate"] == "1/1"


def test_top_cited_urls_flag_own():
    top = {t["url"]: t for t in s.score(ANS, FACTS)["top_cited_urls"]}
    assert top["https://g2.com/x"]["count"] == 2 and top["https://g2.com/x"]["own"] is False
    assert top["https://www.acme.io/pricing"]["own"] is True


def test_by_engine():
    assert s.score(ANS, FACTS)["by_engine"]["perplexity"] == {
        "runs": 2, "mention_rate": "1/2", "own_citation_rate": "1/2"}


def test_recommendation_rate_counts_only_judged_runs():
    ans = [dict(ANS[0], recommended=True), dict(ANS[1], recommended=False), ANS[2]]
    cells = {c["engine"]: c for c in s.score(ans, FACTS)["cells"]}
    assert cells["perplexity"]["recommendation_rate"] == "1/2"
    assert cells["chatgpt"]["recommendation_rate"] == "not judged"


PROMPTS = {"cat-1": {"id": "cat-1", "intent": "category", "prompt": "Best tools for X?"},
           "prob-1": {"id": "prob-1", "intent": "problem", "prompt": "My emails land in spam, what do I do?"},
           "price-1": {"id": "price-1", "intent": "pricing", "prompt": "How much does Acme cost?"},
           "brand-1": {"id": "brand-1", "intent": "brand", "prompt": "What is it?"},
           "alt-1": {"id": "alt-1", "intent": "alternative", "prompt": "Alternatives to Acme?"}}
JUDGED = [
    {"prompt_id": "cat-1", "engine": "chatgpt", "run": 1, "text": "Globex, then Acme.", "cited_urls": [],
     "recommended_brands": ["Globex", "acme"]},
    {"prompt_id": "cat-1", "engine": "chatgpt", "run": 2, "text": "Try Hooli or Globex.", "cited_urls": [],
     "recommended_brands": ["Hooli", "Globex"]},
    {"prompt_id": "prob-1", "engine": "chatgpt", "run": 1, "text": "Check your SPF records.", "cited_urls": [],
     "recommended_brands": []},
    {"prompt_id": "prob-1", "engine": "chatgpt", "run": 2, "text": "Hooli fixes this.", "cited_urls": [],
     "recommended_brands": ["Hooli"]},
    {"prompt_id": "price-1", "engine": "chatgpt", "run": 1, "text": "Acme costs $49.", "cited_urls": [],
     "recommended_brands": ["Acme"]},
    {"prompt_id": "brand-1", "engine": "chatgpt", "run": 1, "text": "Acme is an email API.", "cited_urls": []},
]


def test_branded_prompts_stay_out_of_headline():
    r = s.score(JUDGED, FACTS, PROMPTS)
    branded = {c["prompt_id"]: c["branded"] for c in r["cells"]}
    assert branded == {"cat-1": False, "prob-1": False, "price-1": True, "brand-1": True}
    assert r["headline"] == {"scope": "discovery prompts only", "runs": 4, "mention_rate": "1/4",
                             "own_citation_rate": "0/4", "recommendation_rate": "1/4"}


def test_by_intent_shows_category_vs_problem_gap():
    by = s.score(JUDGED, FACTS, PROMPTS)["by_intent"]
    assert by["category"]["mention_rate"] == "1/2" and by["problem"]["mention_rate"] == "0/2"
    assert by["brand"]["runs"] == 1


def test_discovery_prompt_naming_brand_is_warned():
    warn = s.score([dict(JUDGED[0], prompt_id="alt-1")], FACTS, PROMPTS)["warnings"]
    assert warn == ["alt-1: alternative prompt names the brand; it is scored as branded"]


def test_recommended_brands_set_recommendation_open_ground_and_untracked():
    r = s.score(JUDGED, FACTS, PROMPTS)
    cells = {c["prompt_id"]: c for c in r["cells"]}
    assert cells["cat-1"]["recommendation_rate"] == "1/2"
    assert cells["prob-1"]["open_ground"] == "1/2" and cells["cat-1"]["open_ground"] == "0/2"
    rec = r["recommendations"]
    assert rec["answers_judged"] == 4 and rec["open_ground"] == "1/4"
    assert rec["share_of_voice"] == {"Globex": "2/5", "Hooli": "2/5", "Acme": "1/5"}
    assert rec["first_place"] == {"Globex": 1, "Hooli": 2}
    assert rec["untracked_competitors"] == {"Hooli": 2}


def test_not_us_markers_drop_same_name_mentions():
    facts = dict(FACTS, not_us=[{"name": "Acme Corporation (anvils)", "markers": ["anvil", "road runner"]}])
    ans = [{"prompt_id": "p1", "engine": "x", "run": 1, "text": "Acme sells the anvil. Globex is best.",
            "cited_urls": []},
           {"prompt_id": "p1", "engine": "x", "run": 2, "text": "Acme sells anvils too.\nAcme.io sends email.",
            "cited_urls": []}]
    assert s.score(ans, facts)["cells"][0]["mention_rate"] == "1/2"


def test_compare_engines():
    ans = [dict(ANS[0], engine="chatgpt"), dict(ANS[0], engine="chatgpt-api", text="Globex only.")]
    rows = s.compare(s.score(ans, FACTS)["cells"], "chatgpt", "chatgpt-api")
    assert rows == [{"prompt_id": "p1", "chatgpt": {"mention_rate": "1/1", "brands": ["Acme", "Globex", "Initech"]},
                     "chatgpt-api": {"mention_rate": "0/1", "brands": ["Globex"]}, "differs": True}]


def test_average_position_from_recommendation_order():
    ans = [{"prompt_id": "p", "engine": "e", "text": "x", "recommended_brands": ["Globex", "Acme"]},
           {"prompt_id": "p", "engine": "e", "text": "x", "recommended_brands": ["Acme"]},
           {"prompt_id": "p", "engine": "e", "text": "x", "recommended_brands": ["Initech", "Globex", "Acme"]}]
    pos = s.score(ans, FACTS)["recommendations"]["average_position"]
    assert pos["Acme"] == {"answers": 3, "average": 2.0}
    assert pos["Globex"] == {"answers": 2, "average": 1.5}
    assert list(pos)[0] == "Initech"


def test_by_region_and_persona_from_expanded_prompts():
    prompts = {"c~ops~us": {"id": "c~ops~us", "base_id": "c", "intent": "category", "persona": "ops", "region": "us",
                            "prompt": "Best CRM?"},
               "c~ops~uk": {"id": "c~ops~uk", "base_id": "c", "intent": "category", "persona": "ops", "region": "uk",
                            "prompt": "Best CRM?"}}
    ans = [{"prompt_id": "c~ops~us", "engine": "e", "text": "Acme is good."},
           {"prompt_id": "c~ops~uk", "engine": "e", "text": "Globex is good."},
           {"prompt_id": "c~ops~uk", "engine": "e", "text": "Acme or Globex."}]
    r = s.score(ans, FACTS, prompts)
    assert r["by_region"]["us"]["mention_rate"] == "1/1" and r["by_region"]["uk"]["mention_rate"] == "1/2"
    assert r["by_persona"]["ops"]["mention_rate"] == "2/3"
    row = next(c for c in r["cells"] if c["prompt_id"] == "c~ops~uk")
    assert row["region"] == "uk" and row["base_id"] == "c"
    assert "by_region" not in s.score(ANS, FACTS)


def test_cli_merges_prompt_files(tmp_path):
    import json, subprocess
    (tmp_path / "a.jsonl").write_text(json.dumps({"prompt_id": "x~b~us", "engine": "e", "text": "Acme"}) + "\n" +
                                      json.dumps({"prompt_id": "x~b~uk", "engine": "e", "text": "no"}))
    (tmp_path / "f.json").write_text(json.dumps(FACTS))
    for reg in ("us", "uk"):
        (tmp_path / f"p.{reg}.json").write_text(json.dumps({"version": "2026-11", "prompts": [
            {"id": f"x~b~{reg}", "intent": "category", "region": reg, "prompt": "Best CRM?"}]}))
    out = json.loads(subprocess.run([sys.executable, str(pathlib.Path(s.__file__)), "--answers", str(tmp_path / "a.jsonl"),
                                     "--facts", str(tmp_path / "f.json"), "--prompts", str(tmp_path / "p.us.json"),
                                     str(tmp_path / "p.uk.json")], capture_output=True, text=True, check=True).stdout)
    assert out["by_region"] == {"us": {"runs": 1, "mention_rate": "1/1", "own_citation_rate": "0/1",
                                       "recommendation_rate": "not judged"},
                                "uk": {"runs": 1, "mention_rate": "0/1", "own_citation_rate": "0/1",
                                       "recommendation_rate": "not judged"}}
    assert out["prompt_version"] == "2026-11"


def test_prompt_ids_filter_and_baseline_change(tmp_path):
    import json, subprocess
    script = str(pathlib.Path(s.__file__))
    f = tmp_path / "f.json"
    f.write_text(json.dumps(FACTS))
    before = ANS + [{"prompt_id": "p2", "engine": "chatgpt", "run": 1, "text": "Initech."}]
    after = [dict(x) for x in ANS]
    after[1] = dict(after[1], text="Acme now leads.", cited_urls=["https://acme.io/guide"])
    (tmp_path / "b.jsonl").write_text("".join(json.dumps(x) + "\n" for x in before))
    (tmp_path / "a.jsonl").write_text("".join(json.dumps(x) + "\n" for x in after))
    base = ["--facts", str(f), "--prompt-ids", "p1"]
    r1 = subprocess.run([sys.executable, script, "--answers", str(tmp_path / "b.jsonl")] + base,
                        capture_output=True, text=True, check=True).stdout
    assert json.loads(r1)["answers"] == 3 and json.loads(r1)["prompt_ids"] == ["p1"]
    (tmp_path / "before.json").write_text(r1)
    out = json.loads(subprocess.run([sys.executable, script, "--answers", str(tmp_path / "a.jsonl"), "--baseline",
                                     str(tmp_path / "before.json")] + base, capture_output=True, text=True,
                                    check=True).stdout)
    cell = [c for c in out["change"]["cells"] if c["engine"] == "perplexity"][0]
    assert cell["before"]["mention_rate"] == "1/2" and cell["after"]["mention_rate"] == "2/2"
    assert cell["after"]["own_citation_rate"] == "2/2"
    assert out["change"]["notes"] == [] and out["change"]["only_before"] == []
    bad = subprocess.run([sys.executable, script, "--answers", str(tmp_path / "a.jsonl"), "--facts", str(f),
                          "--prompt-ids", "nope"], capture_output=True, text=True)
    assert bad.returncode == 2 and "nope" in bad.stderr


def test_change_notes_unlike_runs():
    before = {"prompt_version": "v1", "cells": [{"prompt_id": "p", "engine": "chatgpt", "runs": 3}]}
    after = {"prompt_version": "v2", "prompt_ids": ["p"],
             "cells": [{"prompt_id": "p", "engine": "chatgpt", "runs": 2}, {"prompt_id": "p", "engine": "gemini", "runs": 3}]}
    c = s.change(before, after)
    assert len(c["notes"]) == 4 and c["only_after"] == ["p on gemini"]
