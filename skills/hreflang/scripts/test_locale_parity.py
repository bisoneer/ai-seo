import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import locale_parity as lp  # noqa: E402

EN_TEXT = ("Our bakery opens at seven every morning and bakes bread, rolls, and pastries by hand. You can order "
           "a cake for a birthday or a wedding, pick it up at the shop, or ask us to deliver it across the city. "
           "We use flour from a mill nearby, and the menu changes with the seasons, so there is always something "
           "new to try when you stop by for coffee and a croissant with a friend. ") * 3
DE_TEXT = ("Unsere Bäckerei öffnet jeden Morgen um sieben und backt Brot, Brötchen und Gebäck von Hand. Sie "
           "können eine Torte für einen Geburtstag oder eine Hochzeit bestellen, sie im Laden abholen oder von "
           "uns in der ganzen Stadt liefern lassen. Wir verwenden Mehl aus einer Mühle in der Nähe, und die "
           "Karte wechselt mit den Jahreszeiten. ") * 3
JA_TEXT = ("当店のベーカリーは毎朝七時に開店し、パンやロールパン、焼き菓子をすべて手作りしています。"
           "誕生日や結婚式のケーキを注文して、お店で受け取るか、市内への配達をご依頼いただけます。") * 3


def page(main, nav="Home Pricing Docs Login"):
    return (f"<html><body><header><nav>{nav}</nav></header><main><h1>Title</h1><p>{main}</p></main>"
            f"<footer>Copyright</footer><script>var x = 1;</script></body></html>")


class Fake:
    def __init__(self, site):
        self.site = site

    def get(self, url, headers=None, use_cache=True):
        return {"status": 200, "headers": {}, "body": self.site[url], "error": None}


def test_main_text_drops_navigation_and_scripts():
    t = lp.main_text(page(EN_TEXT))
    assert "Pricing Docs" not in t and "var x" not in t and "Copyright" not in t
    assert t.startswith("Title Our bakery")


def test_untranslated_pair_is_flagged_and_translated_pair_is_not():
    site = {"https://x.com/": page(EN_TEXT), "https://x.com/de": page(EN_TEXT, "Start Preise"),
            "https://x.com/ja": page(JA_TEXT), "https://x.com/de2": page(DE_TEXT)}
    res = lp.run(Fake(site), [(("https://x.com/", "en"), ("https://x.com/de", "de")),
                              (("https://x.com/", "en"), ("https://x.com/ja", "ja")),
                              (("https://x.com/", "en"), ("https://x.com/de2", "de"))])
    flags = {(r["flag"], r["url"]) for r in res["findings"]}
    assert ("UNTRANSLATED_MAIN", "https://x.com/") in flags
    assert ("TEXT_LANGUAGE_MISMATCH", "https://x.com/de") in flags
    assert not any(u == "https://x.com/ja" for _, u in flags)
    assert not any(u == "https://x.com/de2" for _, u in flags)
    sims = {p["b"]: p["similarity"] for p in res["pairs"]}
    assert sims["https://x.com/de"] > 0.9 and sims["https://x.com/ja"] == 0.0 and sims["https://x.com/de2"] < 0.1


def test_script_mismatch_for_japanese_label():
    rows = lp.text_flags("https://x.com/ja", "ja", lp.main_text(page(EN_TEXT)))
    assert [r["flag"] for r in rows] == ["TEXT_SCRIPT_MISMATCH"]
    assert lp.text_flags("https://x.com/ja", "ja", JA_TEXT) == []


def test_thin_main_is_info_only():
    rows = lp.text_flags("https://x.com/", "en", "Just a few words here")
    assert [(r["level"], r["flag"]) for r in rows] == [("INFO", "THIN_MAIN")]


def test_pairs_from_map_uses_200_targets_and_skips_x_default():
    def p(url, status=200):
        return {"url": url, "status": status, "html": [], "header": [], "sitemap": []}
    pages = {u: p(u) for u in ("https://x.com/", "https://x.com/de")}
    pages["https://x.com/ja"] = p("https://x.com/ja", 404)
    pages["https://x.com/"]["html"] = [{"code": c, "abs": u, "href": u} for c, u in
                                        (("en", "https://x.com/"), ("de", "https://x.com/de"),
                                         ("ja", "https://x.com/ja"), ("x-default", "https://x.com/"))]
    pairs = lp.pairs_from_map({"pages": pages})
    assert pairs == [(("https://x.com/", "en"), ("https://x.com/de", "de"))]
