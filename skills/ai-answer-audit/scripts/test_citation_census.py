import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import citation_census as cc  # noqa: E402

FACTS = {"brand": "Acme", "aliases": ["Acme"], "own_domains": ["acme.io"], "competitors": ["Globex", "Initech"],
         "facts": [{"id": "pro_price", "current": ["$49/mo"], "stale": ["$39/mo"]}],
         "not_us": [{"name": "Acme anvils", "markers": ["anvil"]}]}
PROMPTS = {"c1": {"id": "c1", "intent": "category", "prompt": "Best email API?"},
           "c2": {"id": "c2", "intent": "alternative", "prompt": "Globex alternatives?"},
           "b1": {"id": "b1", "intent": "brand", "prompt": "How much is Acme?"}}
LIST = "https://www.bestapis.com/top-10"
ANS = [
    {"prompt_id": "c1", "engine": "chatgpt", "text": "Globex and Initech lead.", "recommended_brands": ["Globex", "Initech"],
     "cited_urls": [LIST, "https://www.reddit.com/r/email/1", "https://acme.io/features"]},
    {"prompt_id": "c1", "engine": "perplexity", "text": "Globex is the pick.", "recommended_brands": ["Globex"],
     "cited_urls": [LIST, "https://youtube.com/watch?v=1"]},
    {"prompt_id": "c2", "engine": "chatgpt", "text": "Acme and Globex both work.", "recommended_brands": ["Acme", "Globex"],
     "cited_urls": ["https://g2.com/acme", "https://acme.io/features"]},
    {"prompt_id": "b1", "engine": "chatgpt", "text": "Acme costs $39/mo.", "cited_urls": ["https://oldreviews.net/acme", LIST]},
]


def run(**kw):
    return cc.census(ANS, FACTS, PROMPTS, **kw)


def test_branded_prompts_left_out_by_default():
    r = run()
    assert r["answers"] == 3 and r["scope"] == "discovery prompts only"
    assert not any(d["domain"] == "oldreviews.net" for d in r["domains"])
    assert run(all_prompts=True)["answers"] == 4


def test_domains_ranked_and_labeled():
    r = run()
    top = r["domains"][0]
    assert top["domain"] in ("bestapis.com", "acme.io") and top["answers"] == "2/3"
    kinds = {d["domain"]: d["kind"] for d in r["domains"]}
    assert kinds["reddit.com"] == "community" and kinds["youtube.com"] == "video"
    assert kinds["g2.com"] == "reviews" and kinds["acme.io"] == "own" and kinds["bestapis.com"] == "other"


def test_outreach_is_third_party_pages_that_leave_us_out():
    out = run()["outreach"]
    assert [o["url"] for o in out] == [LIST]
    assert out[0]["competitors_recommended"] == {"Globex": 2, "Initech": 1}
    assert out[0]["mention_us"] == "0/2"


def test_community_lists_reddit_and_youtube():
    urls = {c["url"] for c in run()["community"]}
    assert urls == {"https://www.reddit.com/r/email/1", "https://youtube.com/watch?v=1"}


def test_own_page_cited_without_recommending_us():
    own = run()["own_not_recommended"]
    assert own[0]["url"] == "https://acme.io/features" and own[0]["recommend_us"] == "1/2"


def test_wrong_facts_traced_to_cited_pages_including_branded():
    w = run()["wrong_fact_sources"]
    assert w["answers"][0]["fact"] == "pro_price" and w["answers"][0]["stale_value"] == "$39/mo"
    assert {x["url"] for x in w["cited_by_wrong_answers"]} == {"https://oldreviews.net/acme", LIST}


def test_kind_override():
    r = cc.census(ANS, FACTS, PROMPTS, overrides={"bestapis.com": "list"})
    assert {d["domain"]: d["kind"] for d in r["domains"]}["bestapis.com"] == "list"
    assert r["by_kind"]["list"] == "2/3"


def test_cli(tmp_path):
    (tmp_path / "a.jsonl").write_text("\n".join(json.dumps(x) for x in ANS))
    (tmp_path / "f.json").write_text(json.dumps(FACTS))
    (tmp_path / "p.json").write_text(json.dumps({"version": "2026-11", "prompts": list(PROMPTS.values())}))
    out = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "citation_census.py"),
                          "--answers", str(tmp_path / "a.jsonl"), "--facts", str(tmp_path / "f.json"),
                          "--prompts", str(tmp_path / "p.json"), "--kind", "bestapis.com=list"],
                         capture_output=True, text=True, check=True).stdout
    assert json.loads(out)["outreach"][0]["kind"] == "list"


def test_own_cited_urls_listed_from_all_prompts_and_written(tmp_path):
    ans = ANS + [{"prompt_id": "b1", "engine": "claude", "text": "Acme.", "cited_urls": ["https://acme.io/old-pricing"]}]
    r = cc.census(ans, FACTS, PROMPTS)
    assert r["own_cited"] == [{"url": "https://acme.io/features", "count": 2},
                              {"url": "https://acme.io/old-pricing", "count": 1}]
    a, f, out = tmp_path / "a.jsonl", tmp_path / "f.json", tmp_path / "own.txt"
    a.write_text("".join(json.dumps(x) + "\n" for x in ans))
    f.write_text(json.dumps(FACTS))
    subprocess.run([sys.executable, str(pathlib.Path(cc.__file__)), "--answers", str(a), "--facts", str(f),
                    "--own-urls", str(out)], check=True, capture_output=True)
    assert out.read_text().split() == ["https://acme.io/features", "https://acme.io/old-pricing"]


def test_fan_out_queries_counted_across_answers():
    ans = [dict(x) for x in ANS]
    ans[0]["fan_out_queries"] = ["best email API 2026", "Globex pricing", "best email api 2026"]
    ans[1]["fan_out_queries"] = ["best email API 2026"]
    ans[3]["fan_out_queries"] = ["acme pricing"]
    r = cc.census(ans, FACTS, PROMPTS)
    assert r["fan_out"][0] == {"query": "best email api 2026", "answers": "2/3", "prompts": 1,
                               "engines": ["chatgpt", "perplexity"]}
    assert [f["query"] for f in r["fan_out"]] == ["best email api 2026", "globex pricing"]
    assert run()["fan_out"] == []
