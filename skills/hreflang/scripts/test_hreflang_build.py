import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _hreflang as h  # noqa: E402
import hreflang_build as b  # noqa: E402

CSV = """set,hreflang,url
home,en,https://example.com/
home,de-de,https://example.com/de/
home,ja,https://example.com/ja/
pricing,en,https://example.com/pricing
pricing,de-DE,https://example.com/de/preise
"""


def test_html_gives_every_version_the_full_set_including_itself():
    out, problems = b.build(CSV, "html", x_default="en")
    assert problems == []
    block = out.split("<!-- https://example.com/de/ -->")[1].split("<!--")[0]
    assert '<link rel="alternate" hreflang="de-DE" href="https://example.com/de/" />' in block
    assert '<link rel="alternate" hreflang="en" href="https://example.com/" />' in block
    assert '<link rel="alternate" hreflang="x-default" href="https://example.com/" />' in block
    assert out.count("<!-- ") == 5


def test_sitemap_output_round_trips_through_the_parser():
    out, _ = b.build(CSV, "sitemap")
    kind, urls = h.parse_sitemap(out)
    assert kind == "urlset" and len(urls) == 5
    assert [a["code"] for a in urls["https://example.com/de/preise"]] == ["en", "de-DE"]


def test_header_output_round_trips_through_the_parser():
    out, _ = b.build(CSV, "header")
    line = [x for x in out.splitlines() if x.startswith("Link: ")][0]
    alts, _ = h.parse_link_header(line[len("Link: "):])
    assert [a["code"] for a in alts] == ["en", "de-DE", "ja"]


def test_refuses_bad_input_and_lists_every_problem():
    bad = """set,hreflang,url
home,en-UK,https://example.com/
home,de,/de/
home,ja,https://example.com/ja/
home,ja,https://example.com/jp/
other,fr,https://example.com/ja/
other,es-419,https://example.com/es/
"""
    out, problems = b.build(bad, "html")
    assert out is None
    text = " ".join(problems)
    assert "IGNORED_REGION" in text and "not a fully qualified URL" in text
    assert "already has ja" in text and "in set 'home' and set 'other'" in text and "NUMERIC_REGION" in text


def test_x_default_needs_that_language_in_the_set():
    _, problems = b.build("set,hreflang,url\na,de,https://x.com/de\na,fr,https://x.com/fr\n", "html", "en")
    assert problems == ["set 'a': no 'en' version to use as x-default"]
