import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _hreflang as h  # noqa: E402


def flags(value):
    return [p[1] for p in h.check_code(value)[1]]


def test_valid_codes_normalize_case():
    assert h.check_code("en-gb") == ("en-GB", [])
    assert h.check_code("DE") == ("de", [])
    assert h.check_code("zh-hant") == ("zh-Hant", [])
    assert h.check_code("zh-Hans-US") == ("zh-Hans-US", [])
    assert h.check_code("X-Default") == ("x-default", [])


def test_codes_google_names_as_wrong():
    assert flags("es-419") == ["NUMERIC_REGION"]
    assert flags("en-UK") == ["IGNORED_REGION"]
    assert flags("en-EU") == ["IGNORED_REGION"]
    assert flags("fr-UN") == ["IGNORED_REGION"]
    assert flags("GB") == ["REGION_ONLY"]
    assert flags("jp") == ["REGION_ONLY"]
    assert flags("be") == ["CHECK_INTENT"] and h.check_code("be")[0] == "be"


def test_other_bad_codes():
    assert flags("en_US") == ["BAD_SEPARATOR"]
    assert flags("iw") == ["WITHDRAWN_LANGUAGE"]
    assert flags("eng") == ["INVALID_LANGUAGE"]
    assert flags("en-ZZ") == ["PRIVATE_REGION"]
    assert flags("de-DD") == ["WITHDRAWN_REGION"]
    assert flags("en-QQ") == ["PRIVATE_REGION"]
    assert flags("en-XY") == ["PRIVATE_REGION"]
    assert flags("en-US-x-foo") == ["EXTRA_PARTS"]
    assert flags("zh-Abcd") == ["INVALID_SCRIPT"]
    assert flags("") == ["EMPTY_CODE"]
    assert flags("uk") == ["CHECK_INTENT"]


def test_page_parser_head_canonical_and_combined_attrs():
    html = """<html lang="de-DE"><head>
    <link rel="canonical" href="https://x.com/de">
    <link rel="alternate" hreflang="en" href="https://x.com/">
    <link rel="alternate" hreflang="de" href="https://x.com/de" media="only screen">
    </head><body><a href="/ja">JA</a>
    <link rel="alternate" hreflang="ja" href="https://x.com/ja"></body></html>"""
    p = h.parse_page(html)
    assert p.lang == "de-DE" and p.canonical == "https://x.com/de"
    assert [(a["code"], a["in_head"]) for a in p.alternates] == [("en", True), ("de", True), ("ja", False)]
    assert p.alternates[1]["extra_attrs"] == ["media"]
    assert p.anchors == ["/ja"]


def test_div_in_head_closes_head():
    p = h.parse_page('<head><div>x</div><link rel="alternate" hreflang="en" href="https://x.com/"></head>')
    assert p.alternates[0]["in_head"] is False


def test_canonical_with_hreflang_attribute():
    p = h.parse_page('<head><link rel="canonical" hreflang="en" href="https://x.com/"></head>')
    assert p.canonical_has_hreflang


def test_link_header():
    value = ('<https://example.com/file.pdf>; rel="alternate"; hreflang="en", '
             '<https://de-ch.example.com/file.pdf>; rel="alternate"; hreflang="de-CH", '
             '<https://example.com/c>; rel="canonical"')
    alts, canon = h.parse_link_header(value)
    assert [(a["code"], a["href"]) for a in alts] == [
        ("en", "https://example.com/file.pdf"), ("de-CH", "https://de-ch.example.com/file.pdf")]
    assert canon == "https://example.com/c"
    assert h.parse_link_header("") == ([], None)


def test_sitemap_urlset_and_index():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url><loc>https://www.example.com/english/page.html</loc>
    <xhtml:link rel="alternate" hreflang="de" href="https://www.example.de/deutsch/page.html"/>
    <xhtml:link rel="alternate" hreflang="en" href="https://www.example.com/english/page.html"/>
  </url>
  <url><loc>https://www.example.com/plain</loc></url>
</urlset>"""
    kind, urls = h.parse_sitemap(xml)
    assert kind == "urlset"
    assert [a["code"] for a in urls["https://www.example.com/english/page.html"]] == ["de", "en"]
    assert urls["https://www.example.com/plain"] == []
    idx = ('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           '<sitemap><loc>https://x.com/a.xml</loc></sitemap></sitemapindex>')
    assert h.parse_sitemap(idx) == ("index", ["https://x.com/a.xml"])


def test_norm_url_keeps_path_exact():
    assert h.norm_url("HTTPS://X.com/a#top") == "https://x.com/a"
    assert h.norm_url("https://x.com/ja") != h.norm_url("https://x.com/ja/")
    assert h.is_absolute("https://x.com/a") and not h.is_absolute("//x.com/a") and not h.is_absolute("/a")
