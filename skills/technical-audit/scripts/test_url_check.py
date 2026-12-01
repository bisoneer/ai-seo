import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import url_check as u  # noqa: E402


def test_norm():
    assert u._norm("HTTPS://X.com") == u._norm("https://x.com/")
    assert u._norm("https://x.com/a#frag") == "https://x.com/a"
    assert u._norm("https://x.com/a") != u._norm("https://x.com/a/")


def test_noindex_header_and_canonical_elsewhere():
    body = '<html><head><link rel="canonical" href="/other"></head></html>'
    r = u.analyze("https://x.com/a", ["https://x.com/a"], 200, {"x-robots-tag": "noindex"}, body)
    assert "NOINDEX" in r["flags"] and "CANONICAL_ELSEWHERE" in r["flags"]
    assert r["canonical"] == "https://x.com/other"


def test_self_canonical_clean():
    body = '<link rel="canonical" href="https://X.com/a">'
    r = u.analyze("https://x.com/a", ["https://x.com/a"], 200, {}, body)
    assert r["flags"] == []


def test_redirect_chain_and_dead():
    chain = ["http://x.com/a", "https://x.com/a", "https://x.com/a/"]
    r = u.analyze("http://x.com/a", chain, 404, {}, "")
    assert set(r["flags"]) == {"DEAD", "REDIRECT_CHAIN"} and r["hops"] == 2


def test_meta_robots_and_link_header_canonical():
    body = '<meta name="robots" content="noindex, follow">'
    headers = {"link": '<https://x.com/a>; rel="canonical"'}
    r = u.analyze("https://x.com/a", ["https://x.com/a"], 200, headers, body)
    assert r["flags"] == ["NOINDEX"]


def test_redirect_to_home_is_flagged_only_for_inner_pages():
    body = '<link rel="canonical" href="https://x.com/">'
    r = u.analyze("https://x.com/old-guide", ["https://x.com/old-guide", "https://x.com/"], 200, {}, body)
    assert r["flags"] == ["REDIRECT_TO_HOME"]
    r = u.analyze("http://x.com", ["http://x.com", "https://x.com/"], 200, {}, body)
    assert r["flags"] == []
