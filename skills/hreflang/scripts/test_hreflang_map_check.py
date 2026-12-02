import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import hreflang_check as c  # noqa: E402
import hreflang_map as m  # noqa: E402


class FakeFetcher:
    def __init__(self, site):
        self.site, self.calls = site, []

    def get(self, url, headers=None, use_cache=True):
        self.calls.append(url)
        status, body, hdrs = self.site.get(url, (404, "", {}))
        hdrs = dict({"content-type": "text/html; charset=utf-8"}, **hdrs)
        return {"status": status, "headers": hdrs, "body": body, "error": None}


def head(lang, canonical, links, extra=""):
    tags = "".join(f'<link rel="alternate" hreflang="{c_}" href="{u}">' for c_, u in links)
    return (f'<html lang="{lang}"><head><link rel="canonical" href="{canonical}">{tags}</head>'
            f"<body>{extra}</body></html>")


EN, DE, JA = "https://x.com/", "https://x.com/de", "https://x.com/ja"
GOOD = [("en", EN), ("de", DE), ("ja", JA), ("x-default", EN)]


def run(site, urls, **kw):
    data = m.build_map(FakeFetcher(site), urls, [], today="2026-12-01", **kw)
    return data, c.check(data)


def flags(result, level=None):
    return sorted({r["flag"] for r in result["findings"] if level is None or r["level"] == level})


def test_clean_set_follows_alternates_and_passes():
    site = {u: (200, head(lang, u, GOOD), {}) for u, lang in ((EN, "en"), (DE, "de"), (JA, "ja"))}
    data, res = run(site, [EN])
    assert set(data["pages"]) == {EN, DE, JA}
    assert res["summary"]["errors"] == 0 and res["summary"]["warnings"] == 0
    assert flags(res) == []


def test_missing_return_redirecting_target_and_no_self():
    site = {
        EN: (200, head("en", EN, GOOD), {}),
        DE: (200, head("de", DE, [("de", DE), ("ja", JA)]), {}),
        JA: (301, "", {"location": "https://x.com/ja/"}),
    }
    _, res = run(site, [EN])
    errs = flags(res, "ERROR")
    assert "MISSING_RETURN" in errs and "TARGET_NOT_200" in errs
    rows = [r for r in res["findings"] if r["flag"] == "TARGET_NOT_200"]
    assert "https://x.com/ja/" in rows[0]["detail"]


def test_codes_markup_and_canonical_conflicts():
    links = [("en-UK", EN), ("de", "/de"), ("de", DE), ("ja", JA)]
    site = {
        EN: (200, head("en", EN, links), {}),
        DE: (200, head("de", EN, GOOD), {}),
        JA: (200, head("ja", "https://x.com/ja?ref=1", GOOD), {}),
    }
    _, res = run(site, [EN])
    errs, warns = flags(res, "ERROR"), flags(res, "WARN")
    assert {"IGNORED_REGION", "RELATIVE_URL", "NO_SELF", "CANONICAL_OTHER_LANGUAGE"} <= set(errs)
    assert "TARGET_CANONICAL_ELSEWHERE" in warns


def test_unannotated_versions_found_from_links():
    site = {EN: (200, head("en", EN, [], '<a href="/ja">日本語</a><a href="/de/">Deutsch</a><a href="/docs">Docs</a>'), {})}
    _, res = run(site, [EN])
    rows = [r for r in res["findings"] if r["flag"] == "UNANNOTATED_VERSIONS"]
    assert rows and "https://x.com/ja" in rows[0]["detail"] and "https://x.com/de" in rows[0]["detail"]
    assert "docs" not in rows[0]["detail"]


def test_header_and_html_disagree_and_outside_head():
    hdr = {"link": f'<{EN}>; rel="alternate"; hreflang="en", <{DE}>; rel="alternate"; hreflang="de"'}
    body = head("en", EN, GOOD).replace("</body>", f'<link rel="alternate" hreflang="fr" href="https://x.com/fr"></body>')
    site = {EN: (200, body, hdr)}
    _, res = run(site, [EN], follow=False)
    assert "METHODS_DISAGREE" in flags(res, "WARN")
    assert "OUTSIDE_HEAD" in flags(res, "ERROR")
    assert "TARGET_NOT_FETCHED" in flags(res, "INFO")


def test_no_x_default_and_no_generic_language():
    links = [("en-US", EN), ("en-GB", "https://x.com/gb")]
    site = {EN: (200, head("en", EN, links), {}), "https://x.com/gb": (200, head("en", "https://x.com/gb", links), {})}
    _, res = run(site, [EN])
    assert {"NO_X_DEFAULT", "NO_GENERIC_LANGUAGE"} <= set(flags(res, "INFO"))
    assert res["summary"]["errors"] == 0


def test_sitemap_annotations_attach_to_pages():
    sm = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
          f'<url><loc>{EN}</loc><xhtml:link rel="alternate" hreflang="en" href="{EN}"/>'
          f'<xhtml:link rel="alternate" hreflang="de" href="{DE}"/></url>'
          f'<url><loc>{DE}</loc><xhtml:link rel="alternate" hreflang="en" href="{EN}"/>'
          f'<xhtml:link rel="alternate" hreflang="de" href="{DE}"/></url></urlset>')
    site = {"https://x.com/sitemap.xml": (200, sm, {"content-type": "application/xml"}),
            EN: (200, head("en", EN, []), {}), DE: (200, head("de", DE, []), {})}
    data = m.build_map(FakeFetcher(site), [], ["https://x.com/sitemap.xml"], today="2026-12-01")
    assert [a["code"] for a in data["pages"][EN]["sitemap"]] == ["en", "de"]
    res = c.check(data)
    assert res["summary"]["errors"] == 0 and res["summary"]["annotated_pages"] == 2


def test_unannotated_self_exclusion_is_by_path_segment():
    body = head("en", "https://x.com/delta", [], '<a href="/de">Deutsch</a><a href="/delta/x">self</a>')
    _, res = run({"https://x.com/delta": (200, body, {})}, ["https://x.com/delta"])
    rows = [r for r in res["findings"] if r["flag"] == "UNANNOTATED_VERSIONS"]
    assert rows and "https://x.com/de" in rows[0]["detail"]


def test_noise_is_collapsed():
    be = "https://x.com/be"
    links = GOOD + [("be", be), ("ca", "https://x.com/ca")]
    site = {u: (200, head(lang, u, links), {}) for u, lang in ((EN, "en"), (DE, "de"), (JA, "ja"), (be, "be"))}
    _, res = run(site, [EN], limit=4)
    intent = [r for r in res["findings"] if r["flag"] == "CHECK_INTENT"]
    assert [r["code"] for r in intent] == ["ca"]
    nf = [r for r in res["findings"] if r["flag"] == "TARGET_NOT_FETCHED"]
    assert len(nf) == 4 and "1 targets" in nf[0]["detail"]


def test_set_differs_names_the_difference():
    site = {EN: (200, head("en", EN, GOOD), {}), DE: (200, head("de", DE, GOOD[:3]), {}),
            JA: (200, head("ja", JA, GOOD), {})}
    _, res = run(site, [EN])
    rows = [r for r in res["findings"] if r["flag"] == "SET_DIFFERS"]
    assert rows and "only this page has x-default" in rows[0]["detail"]


def test_sitemap_only_targets_still_get_return_link_checks():
    def ent(loc, alts):
        return (f'<url><loc>{loc}</loc>' + "".join(
            f'<xhtml:link rel="alternate" hreflang="{c_}" href="{u}"/>' for c_, u in alts) + "</url>")
    sm = ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
          + ent(EN, [("en", EN), ("de", DE), ("ja", JA)]) + ent(DE, [("en", EN), ("de", DE), ("ja", JA)])
          + ent(JA, [("ja", JA), ("de", DE)]) + "</urlset>")
    site = {"https://x.com/sitemap.xml": (200, sm, {"content-type": "application/xml"}),
            EN: (200, head("en", EN, []), {})}
    data = m.build_map(FakeFetcher(site), [], ["https://x.com/sitemap.xml"], limit=1, follow=False, today="2026-12-01")
    res = c.check(data)
    miss = [(r["level"], r["url"], r["target"]) for r in res["findings"] if r["flag"] == "MISSING_RETURN"]
    assert miss == [("WARN", EN, JA)]
    assert not any(r["flag"] == "TARGET_NOT_200" for r in res["findings"])
