import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import page_drift as d  # noqa: E402

HTML = """<html><head><title>Pricing | X</title><meta name="description" content="Plans">
<link rel="canonical" href="https://x.com/pricing">
<script type="application/ld+json">{"@type": "Product", "name": "X"}</script></head>
<body><h1>Pricing</h1><p>one two three four five</p><a href="/a">a</a><a href="/b">b</a></body></html>"""


def _page(**kw):
    base = d.facts("https://x.com/pricing", ["https://x.com/pricing"], 200, {}, HTML)
    base.update(kw)
    return base


def test_facts_extracts_search_critical_fields():
    p = _page()
    assert p["title"] == "Pricing | X" and p["h1"] == ["Pricing"] and p["canonical"] == "https://x.com/pricing"
    assert p["jsonld_types"] == ["Product"] and p["noindex"] is False and p["internal_links"] == 2


def test_no_change_is_clean():
    r = d.compare({"pages": [_page()]}, {"pages": [_page()]})
    assert r["changes"] == [] and r["pages_unchanged"] == 1


def test_noindex_canonical_and_title_are_graded():
    new = _page(noindex=True, robots="noindex", canonical="https://x.com/", title="Plans | X")
    r = d.compare({"pages": [_page()]}, {"pages": [new]})
    fields = {c["field"]: c["severity"] for c in r["changes"]}
    assert fields == {"robots": "critical", "canonical": "critical", "title": "high"}
    assert r["counts"]["critical"] == 2 and r["changes"][0]["severity"] == "critical"


def test_status_redirect_and_missing_url():
    gone = _page(status=404)
    moved = _page(url="https://x.com/old", final_url="https://x.com/")
    base = {"pages": [_page(), _page(url="https://x.com/old", final_url="https://x.com/old"),
                      _page(url="https://x.com/c")]}
    r = d.compare(base, {"pages": [gone, moved, _page(url="https://x.com/new")]})
    got = {(c["url"], c["field"]): c["severity"] for c in r["changes"]}
    assert got[("https://x.com/pricing", "status")] == "critical"
    assert got[("https://x.com/old", "final_url")] == "critical"
    assert got[("https://x.com/c", "url")] == "info"
    assert got[("https://x.com/new", "url")] == "info"


def test_subset_run_raises_no_critical():
    base = {"pages": [_page(), _page(url="https://x.com/c")]}
    r = d.compare(base, {"pages": [_page()]})
    assert r["counts"] == {"critical": 0, "high": 0, "medium": 0, "info": 1}


def test_jsonld_and_size_shifts():
    new = _page(jsonld_types=["Organization"], jsonld_errors=1, word_count=2, meta_description="New")
    r = d.compare({"pages": [_page()]}, {"pages": [new]})
    got = {(c["field"], c["severity"]) for c in r["changes"]}
    assert ("jsonld_types", "high") in got and ("jsonld_types", "info") in got
    assert ("jsonld_errors", "high") in got and ("meta_description", "medium") in got
    assert ("word_count", "medium") in got


def test_small_shift_and_noindex_removed():
    old = _page(noindex=True, robots="noindex", word_count=100)
    new = _page(word_count=110)
    r = d.compare({"pages": [old]}, {"pages": [new]})
    assert [(c["field"], c["severity"]) for c in r["changes"]] == [("robots", "info")]


def test_fetch_error_is_critical_and_recovery_is_info():
    err = {"url": "https://x.com/pricing", "status": None, "error": "URLError: down", "final_url": "https://x.com/pricing"}
    assert d.compare({"pages": [_page()]}, {"pages": [err]})["counts"]["critical"] == 1
    assert d.compare({"pages": [err]}, {"pages": [_page()]})["counts"]["info"] == 1


def test_fetch_chain_follows_redirects(monkeypatch):
    responses = {"https://x.com/a": (301, {"location": "/b"}, ""), "https://x.com/b": (200, {}, HTML)}
    monkeypatch.setattr(d.url_check, "fetch_once", lambda u: responses[u])
    chain, status, headers, body, err = d.fetch_chain("https://x.com/a")
    assert chain == ["https://x.com/a", "https://x.com/b"] and status == 200 and err is None
    p = d.facts("https://x.com/a", chain, status, headers, body)
    assert p["final_url"] == "https://x.com/b" and p["hops"] == 1


def test_compare_cli_exit_code(tmp_path, monkeypatch, capsys):
    b, c = tmp_path / "b.json", tmp_path / "c.json"
    b.write_text(json.dumps({"pages": [_page()]}))
    c.write_text(json.dumps({"pages": [_page(noindex=True, robots="noindex")]}))
    monkeypatch.setattr(sys, "argv", ["page_drift.py", "compare", "--baseline", str(b), "--current", str(c)])
    assert d.main() == 1
    assert json.loads(capsys.readouterr().out)["counts"]["critical"] == 1
