import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import opportunities as o  # noqa: E402

DIMS = ["query", "page"]


def row(q, p, clicks, impr, pos):
    return {"keys": [q, p], "clicks": clicks, "impressions": impr, "ctr": clicks / impr if impr else 0,
            "position": pos}


def test_cannibalization_needs_two_meaningful_pages():
    rows = [row("crm pricing", "/pricing", 10, 600, 6.0), row("crm pricing", "/blog/crm-cost", 2, 400, 9.5),
            row("crm pricing", "/about", 0, 20, 40.0), row("crm demo", "/demo", 5, 300, 3.0)]
    out = o.cannibalization(rows, DIMS, min_impressions=100, min_share=0.2)
    assert out == [{"query": "crm pricing", "impressions": 1020, "pages": [
        {"page": "/pricing", "impressions": 600, "share": 0.588, "position": 6.0, "clicks": 10},
        {"page": "/blog/crm-cost", "impressions": 400, "share": 0.392, "position": 9.5, "clicks": 2}]}]


def test_cannibalization_ignores_single_page_queries():
    assert o.cannibalization([row("a", "/x", 1, 500, 3.0)], DIMS) == []


def test_decay_compares_pages_across_periods():
    before = [{"keys": ["/a"], "clicks": 100, "impressions": 2000, "ctr": 0.05, "position": 4.0},
              {"keys": ["/b"], "clicks": 10, "impressions": 100, "ctr": 0.1, "position": 3.0},
              {"keys": ["/c"], "clicks": 50, "impressions": 900, "ctr": 0.05, "position": 5.0}]
    after = [{"keys": ["/a"], "clicks": 40, "impressions": 1800, "ctr": 0.022, "position": 7.5},
             {"keys": ["/b"], "clicks": 9, "impressions": 100, "ctr": 0.09, "position": 3.1}]
    out = o.decay(before, after, ["page"], min_clicks=20, min_drop=0.3)
    assert [d["page"] for d in out] == ["/c", "/a"]
    assert out[1] == {"page": "/a", "clicks_before": 100, "clicks_after": 40, "change": -0.6,
                      "position_before": 4.0, "position_after": 7.5}
    assert out[0]["clicks_after"] == 0 and out[0]["position_after"] is None
