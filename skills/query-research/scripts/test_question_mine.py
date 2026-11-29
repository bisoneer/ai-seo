import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import question_mine as q  # noqa: E402


def test_intent():
    assert q.classify_intent("acme vs globex") == "comparison"
    assert q.classify_intent("acme alternatives") == "alternative"
    assert q.classify_intent("how much does acme cost") == "pricing"
    assert q.classify_intent("does acme integrate with slack") == "integration"
    assert q.classify_intent("is acme soc 2 compliant") == "trust"
    assert q.classify_intent("best crm for agencies") == "fit"
    assert q.classify_intent("how to set up a crm") == "how-to"
    assert q.classify_intent("what is a crm") == "definition"


def test_buyer_filter():
    assert q.is_buyer_question("acme pricing") is True
    assert q.is_buyer_question("acme jobs") is False
    assert q.is_buyer_question("acme login") is False
    assert q.is_buyer_question("acme") is False


def test_parse_suggest():
    assert q.parse_suggest('["acme",["acme pricing","acme vs globex"]]') == ["acme pricing", "acme vs globex"]
    assert q.parse_suggest("[]") == []
    assert q.parse_suggest("not json") == []


def test_gsc_and_notes(tmp_path):
    p = tmp_path / "Queries.csv"
    p.write_text("Top queries,Clicks,Impressions,CTR,Position\nacme pricing,3,120,2.5%,8.1\nacme,40,900,4%,1.2\n")
    assert q.from_gsc_csv(p) == [{"question": "acme pricing", "intent": "pricing", "source": "gsc",
                                  "seed": "", "impressions": "120"}]
    n = tmp_path / "notes.txt"
    n.write_text("Call 1\nCan it sync with HubSpot?\nok\n")
    assert q.from_notes(n)[0]["question"] == "can it sync with hubspot?"


def test_dedupe_merges_sources():
    rows = [{"question": "acme pricing", "intent": "pricing", "source": "google", "seed": "acme", "impressions": ""},
            {"question": "Acme  Pricing", "intent": "pricing", "source": "gsc", "seed": "", "impressions": "120"}]
    out = q.dedupe(rows)
    assert len(out) == 1 and out[0]["source"] == "google+gsc" and out[0]["impressions"] == "120"
