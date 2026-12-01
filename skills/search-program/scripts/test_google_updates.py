import datetime as dt
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import google_updates as g  # noqa: E402

INC = json.dumps([
    {"external_desc": "December 2026 core update", "begin": "2026-11-24T15:02:00+00:00", "created": "2026-11-24T15:03:11+00:00",
     "modified": "2026-11-24T15:03:11+00:00", "uri": "incidents/AAA", "severity": "low",
     "affected_products": [{"title": "Ranking"}],
     "updates": [{"when": "2026-11-24T15:03:11+00:00", "text": "Preannounced the December 2026 core update."}]},
    {"external_desc": "September 2026 spam update", "begin": "2026-09-24T10:00:00+00:00", "end": "2026-10-08T10:00:00+00:00",
     "created": "2026-09-24T10:00:00+00:00", "modified": "2026-10-08T10:00:00+00:00", "uri": "incidents/BBB",
     "affected_products": [{"title": "Ranking"}],
     "updates": [{"when": "2026-10-08T10:00:00+00:00", "text": "The rollout was complete."},
                 {"when": "2026-09-24T10:00:00+00:00", "text": "Released."}]},
    {"external_desc": "Serving was experiencing an issue", "begin": "2026-02-25T08:00:00+00:00",
     "end": "2026-02-25T12:00:00+00:00", "created": "2026-02-25T08:00:00+00:00", "modified": "2026-02-25T12:00:00+00:00",
     "affected_products": [{"title": "Serving"}], "updates": []},
])
BLOG = """<?xml version="1.0"?><rss version="2.0"><channel><title>Google Search Central Blog</title>
<item><title>New filtering in the Search Analytics API</title><link>https://developers.google.com/search/blog/x</link>
<pubDate>Mon, 16 Nov 2026 00:00:00 +0000</pubDate></item>
<item><title>Old post</title><link>https://developers.google.com/search/blog/y</link>
<pubDate>Fri, 28 Aug 2026 00:00:00 +0000</pubDate></item></channel></rss>"""
TODAY = dt.date(2026, 11, 30)


def test_incidents_parsed_and_classified():
    incs = g.incidents(INC)
    assert [i["kind"] for i in incs] == ["core", "spam", "other"]
    dec, spam, serving = incs
    assert dec["status"] == "ongoing" and dec["end"] is None and dec["url"].endswith("/incidents/AAA")
    assert spam["status"] == "completed" and spam["end"] == "2026-10-08"
    assert spam["latest_update"] == "The rollout was complete."
    assert serving["products"] == ["Serving"] and serving["latest_update"] == ""


def test_recent_window_for_weekly_check():
    r = g.recent(g.incidents(INC), g.blog(BLOG), TODAY, 8)
    assert [i["name"] for i in r["incidents"]] == ["December 2026 core update"]
    assert r["since"] == "2026-11-22" and r["blog_posts"] == []
    r = g.recent(g.incidents(INC), g.blog(BLOG), TODAY, 15)
    assert [p["date"] for p in r["blog_posts"]] == ["2026-11-16"]


def test_window_overlap_includes_ongoing():
    incs = g.incidents(INC)
    names = lambda r: [i["name"] for i in r["incidents"]]  # noqa: E731
    assert names(g.window(incs, dt.date(2026, 10, 1), dt.date(2026, 10, 31), TODAY)) == ["September 2026 spam update"]
    assert names(g.window(incs, dt.date(2026, 11, 29), dt.date(2026, 11, 30), TODAY)) == ["December 2026 core update"]
    assert names(g.window(incs, dt.date(2026, 3, 1), dt.date(2026, 3, 31), TODAY)) == []


def test_cli_offline(tmp_path, capsys):
    (tmp_path / "i.json").write_text(INC)
    (tmp_path / "b.xml").write_text(BLOG)
    assert g.main(["recent", "--days", "20", "--incidents-file", str(tmp_path / "i.json"),
                   "--blog-file", str(tmp_path / "b.xml"), "--today", "2026-11-30"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert len(out["incidents"]) == 1 and len(out["blog_posts"]) == 1
    assert g.main(["window", "--start", "2026-02-01", "--end", "2026-02-28", "--incidents-file",
                   str(tmp_path / "i.json"), "--today", "2026-11-30"]) == 0
    assert json.loads(capsys.readouterr().out)["incidents"][0]["products"] == ["Serving"]


def test_bad_feed_is_reported_not_raised(tmp_path, capsys):
    (tmp_path / "i.json").write_text("not json")
    assert g.main(["window", "--start", "2026-01-01", "--end", "2026-01-02", "--incidents-file",
                   str(tmp_path / "i.json")]) == 2
    assert "error" in json.loads(capsys.readouterr().out)
