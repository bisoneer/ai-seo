import io
import json
import pathlib
import sys
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bing_wmt as b  # noqa: E402


def test_parse_date_uses_stated_offset():
    assert b.parse_date("/Date(1316156400000-0700)/") == "2011-09-16"
    assert b.parse_date("/Date(1316156400000)/") == "2011-09-16T07:00:00"
    assert b.parse_date("query") == "query"


def test_clean_drops_type_and_converts_dates():
    raw = {"d": [{"__type": "QueryStats:#Microsoft.Bing.Webmaster.Api", "Clicks": 15,
                  "Date": "/Date(1316156400000-0700)/"}]}
    assert b.clean(raw["d"]) == [{"Clicks": 15, "Date": "2011-09-16"}]


def test_build_url_quotes_text_not_site_or_numbers():
    u = b.build_url("GetUrlInfo", "k", siteUrl="https://x.com/", url="https://x.com/a")
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(u).query)
    assert q["siteUrl"] == ["https://x.com/"] and q["url"] == ['"https://x.com/a"']
    u = b.build_url("GetLinkCounts", "k", siteUrl="https://x.com/", page=2)
    assert urllib.parse.parse_qs(urllib.parse.urlsplit(u).query)["page"] == ["2"]
    u = b.build_url("GetPageQueryStats", "k", siteUrl="https://x.com/", page="https://x.com/p")
    assert urllib.parse.parse_qs(urllib.parse.urlsplit(u).query)["page"] == ['"https://x.com/p"']


def test_aggregate_weights_position_by_impressions():
    rows = [{"Query": "a", "Clicks": 1, "Impressions": 100, "AvgImpressionPosition": 10},
            {"Query": "a", "Clicks": 3, "Impressions": 300, "AvgImpressionPosition": 6},
            {"Query": "b", "Clicks": 0, "Impressions": 0, "AvgImpressionPosition": 0}]
    out = b.aggregate(rows)
    assert out[0] == {"query": "a", "clicks": 4, "impressions": 400, "weeks": 2, "position": 7.0, "ctr": 0.01}
    assert out[1]["position"] is None
    assert b.striking(out, 5, 20, 100) == [out[0]]


def test_since_filter():
    rows = [{"Date": "2026-08-30"}, {"Date": "2026-09-06"}]
    assert b.since_filter(rows, "2026-09-01") == [{"Date": "2026-09-06"}]
    assert b.since_filter(rows, None) == rows


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_queries_command_end_to_end(monkeypatch, capsys):
    seen = []

    def fake(req, timeout=60):
        seen.append(req.full_url)
        body = {"d": [{"__type": "QueryStats:#x", "Query": "logs", "Clicks": 2, "Impressions": 50,
                       "AvgImpressionPosition": 8, "AvgClickPosition": 7, "Date": "/Date(1789369200000-0700)/"}]}
        return _Resp(json.dumps(body).encode())

    monkeypatch.setattr(b.urllib.request, "urlopen", fake)
    monkeypatch.setenv(b.ENV, "secret-key")
    monkeypatch.setattr(sys, "argv", ["bing_wmt.py", "queries", "--site", "https://x.com/"])
    b.main()
    out = json.loads(capsys.readouterr().out)
    assert out["rows"][0]["query"] == "logs" and out["rows"][0]["position"] == 8.0
    assert "GetQueryStats" in seen[0] and "secret-key" not in json.dumps(out)


def test_http_error_never_shows_key(monkeypatch):
    def fake(req, timeout=60):
        raise b.urllib.error.HTTPError(req.full_url, 400, "Error", {},
                                       io.BytesIO(b'{"ErrorCode":3,"Message":"InvalidApiKey"}'))

    monkeypatch.setattr(b.urllib.request, "urlopen", fake)
    try:
        b.call("GetUserSites", "secret-key")
    except SystemExit as e:
        assert "InvalidApiKey" in str(e) and "secret-key" not in str(e)
    else:
        raise AssertionError("expected SystemExit")
