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
