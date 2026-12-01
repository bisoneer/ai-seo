import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gsc_query as g  # noqa: E402


def test_build_body_defaults_to_final_web_data():
    body = g.build_body("2026-10-01", "2026-10-28", ["query", "page"], row_limit=25000, start_row=0)
    assert body == {"startDate": "2026-10-01", "endDate": "2026-10-28", "dimensions": ["query", "page"],
                    "type": "web", "rowLimit": 25000, "startRow": 0, "dataState": "final"}


def test_build_body_page_filter():
    body = g.build_body("2026-10-01", "2026-10-28", ["query"], page_contains="/pricing")
    assert body["dimensionFilterGroups"] == [{"filters": [
        {"dimension": "page", "operator": "contains", "expression": "/pricing"}]}]


def test_row_limit_is_capped():
    assert g.build_body("a", "b", ["query"], row_limit=99999)["rowLimit"] == 25000


def test_site_url_encoding():
    assert g.query_url("sc-domain:example.com").endswith("/sites/sc-domain%3Aexample.com/searchAnalytics/query")
    assert "https%3A%2F%2Fwww.example.com%2F" in g.query_url("https://www.example.com/")


def test_paginate_stops_on_short_page():
    pages = [[{"keys": [str(i)]} for i in range(3)], [{"keys": ["x"]}]]
    seen = []

    def fetch(body):
        seen.append(body["startRow"])
        return {"rows": pages[len(seen) - 1]}
    rows = g.paginate(fetch, g.build_body("a", "b", ["query"], row_limit=3), max_rows=100)
    assert len(rows) == 4 and seen == [0, 3]


def test_paginate_respects_max_rows_and_empty():
    assert g.paginate(lambda b: {}, g.build_body("a", "b", ["query"]), max_rows=10) == []
    rows = g.paginate(lambda b: {"rows": [{"keys": ["q"]}] * b["rowLimit"]},
                      g.build_body("a", "b", ["query"], row_limit=5), max_rows=12)
    assert len(rows) == 12


def test_striking_distance_filters_and_sorts():
    rows = [
        {"keys": ["a", "/p1"], "clicks": 1, "impressions": 900, "ctr": 0.001, "position": 8.2},
        {"keys": ["b", "/p2"], "clicks": 0, "impressions": 40, "ctr": 0, "position": 9.0},
        {"keys": ["c", "/p3"], "clicks": 50, "impressions": 2000, "ctr": 0.025, "position": 2.1},
        {"keys": ["d", "/p4"], "clicks": 3, "impressions": 1500, "ctr": 0.002, "position": 14.9},
    ]
    out = g.striking_distance(rows, ["query", "page"], lo=5, hi=20, min_impressions=100)
    assert [r["query"] for r in out] == ["d", "a"]
    assert out[0] == {"query": "d", "page": "/p4", "clicks": 3, "impressions": 1500, "ctr": 0.002,
                      "position": 14.9}


def test_inspect_body():
    assert g.inspect_body("https://x.com/a", "sc-domain:x.com") == {
        "inspectionUrl": "https://x.com/a", "siteUrl": "sc-domain:x.com", "languageCode": "en-US"}


def test_summarize_inspection():
    resp = {"inspectionResult": {"indexStatusResult": {
        "verdict": "NEUTRAL", "coverageState": "Excluded by 'noindex' tag", "robotsTxtState": "ALLOWED",
        "indexingState": "BLOCKED_BY_META_TAG", "googleCanonical": "https://x.com/a",
        "userCanonical": "https://x.com/b", "lastCrawlTime": "2026-11-20T10:00:00Z"}}}
    s = g.summarize_inspection("https://x.com/a", resp)
    assert s["verdict"] == "NEUTRAL" and s["canonical_mismatch"] is True
    assert s["indexing_state"] == "BLOCKED_BY_META_TAG"
    json.dumps(s)


def test_build_body_branded_countries_devices_and_type():
    body = g.build_body("a", "b", ["query"], page_contains="/blog", search_type="webMultimodal",
                        branded="NON_BRANDED", countries=["usa", "GBR"], devices=["mobile"])
    assert body["type"] == "webMultimodal"
    assert body["dimensionFilterGroups"] == [{
        "filters": [{"dimension": "page", "operator": "contains", "expression": "/blog"},
                    {"dimension": "brandedClassification", "operator": "equals", "expression": "NON_BRANDED"}],
        "filterLists": [{"dimension": "country", "expressions": ["USA", "GBR"]},
                        {"dimension": "device", "expressions": ["MOBILE"]}]}]


def test_build_body_lists_only():
    body = g.build_body("a", "b", ["page"], countries=["DEU", "AUT", "CHE"])
    assert body["dimensionFilterGroups"] == [{"filterLists": [{"dimension": "country",
                                                               "expressions": ["DEU", "AUT", "CHE"]}]}]
