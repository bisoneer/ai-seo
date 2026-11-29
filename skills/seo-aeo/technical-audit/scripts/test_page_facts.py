import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import page_facts as p  # noqa: E402

HTML = """<html><head><title>Pricing | Acme</title>
<meta name="description" content="Plans from $29.">
<link rel="canonical" href="https://acme.test/pricing">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization"},{"@type":["Product","Thing"]}]}</script>
<script type="application/ld+json">{"@type":"FAQPage"}</script>
</head><body>
<svg><title>logo icon with a very long accessible name that is not the page title</title></svg>
<h1>Pricing</h1><h2>Plans</h2><h2>FAQ</h2>
<p>Three plans for teams.</p>
<a href="/">Home</a> <a href="/demo#x">Demo</a> <a href="https://other.test/x">Out</a> <a href="mailto:a@b.c">m</a>
<img src="a.png" alt="chart"><img src="b.png">
</body></html>"""


def test_extract_scopes_title_to_head_and_ignores_svg():
    f = p.extract("https://acme.test/pricing", HTML)
    assert f["title"] == "Pricing | Acme" and f["title_length"] == 14
    assert f["meta_description"] == "Plans from $29." and f["canonical"] == "https://acme.test/pricing"
    assert f["h1"] == ["Pricing"] and f["h2_count"] == 2
    assert f["jsonld_types"] == ["FAQPage", "Organization", "Product", "Thing"]
    assert f["jsonld_errors"] == 0
    assert f["images"] == 2 and f["images_missing_alt"] == 1
    assert f["internal_links"] == ["https://acme.test/", "https://acme.test/demo"]
    assert f["external_links"] == 1
    assert f["word_count"] == 11  # Pricing Plans FAQ Three plans for teams Home Demo Out m


def test_bad_jsonld_is_counted():
    f = p.extract("https://a.test/", '<html><head><script type="application/ld+json">{bad</script></head><body></body></html>')
    assert f["jsonld_errors"] == 1 and f["jsonld_types"] == []


def test_parse_sitemap_urlset_and_index():
    urlset = ('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
              '<url><loc>https://acme.test/a</loc><lastmod>2026-11-01</lastmod></url>'
              '<url><loc> https://acme.test/b </loc></url></urlset>')
    index = ('<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
             '<sitemap><loc>https://acme.test/s1.xml</loc></sitemap></sitemapindex>')
    assert p.parse_sitemap(urlset) == ("urlset", ["https://acme.test/a", "https://acme.test/b"])
    assert p.parse_sitemap(index) == ("sitemapindex", ["https://acme.test/s1.xml"])


def test_link_graph_finds_orphans_and_unlisted():
    pages = [{"url": "https://acme.test/", "internal_links": ["https://acme.test/a", "https://acme.test/x"]},
             {"url": "https://acme.test/a", "internal_links": ["https://acme.test/"]},
             {"url": "https://acme.test/b", "internal_links": []}]
    g = p.link_graph(pages)
    assert g["inbound"] == {"https://acme.test/": 1, "https://acme.test/a": 1, "https://acme.test/b": 0}
    assert g["orphans"] == ["https://acme.test/b"]
    assert g["linked_not_in_list"] == ["https://acme.test/x"]


def test_implicit_head_close_still_counts_body():
    html = ('<!doctype html><html lang="en"><head><title>Example Domain</title>'
            '<meta name="viewport" content="width=device-width"><style>h1{font-size:1.5em}</style>'
            '<body><div><h1>Example Domain</h1><p>Docs only.<p><a href="https://iana.org/x">Learn more</a>'
            '</div></body></html>')
    f = p.extract("https://example.com/", html)
    assert f["title"] == "Example Domain" and f["h1"] == ["Example Domain"]
    assert f["word_count"] == 6  # Example Domain Docs only Learn more
