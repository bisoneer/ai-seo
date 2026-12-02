import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lang_redirect_probe as p  # noqa: E402


class Fake:
    """Answers by Accept-Language: {lang or None: (status, headers, body)}."""

    def __init__(self, table):
        self.table, self.calls = table, []

    def get(self, url, headers=None, use_cache=True):
        lang = (headers or {}).get("Accept-Language")
        self.calls.append(lang)
        status, hdrs, body = self.table.get(lang, self.table[None])
        return {"status": status, "headers": hdrs, "body": body, "error": None}


def doc(lang, title):
    return f'<html lang="{lang}"><head><title>{title}</title></head><body></body></html>'


def test_language_redirect_is_flagged():
    f = Fake({None: (200, {}, doc("en", "Home")), "de": (302, {"location": "https://x.com/de"}, "")})
    _, rows = p.probe(f, "https://x.com/", ["en", "de"])
    assert [r["flag"] for r in rows] == ["AUTO_REDIRECT_BY_LANGUAGE"]
    assert "de: 302 https://x.com/de" in rows[0]["detail"]
    assert f.calls == [None, "en", "de"]


def test_locale_adaptive_content_and_vary():
    f = Fake({None: (200, {"vary": "Accept-Encoding, Accept-Language"}, doc("en", "Home")),
              "ja": (200, {}, doc("ja", "ホーム"))})
    _, rows = p.probe(f, "https://x.com/", ["ja"])
    assert sorted(r["flag"] for r in rows) == ["CONTENT_VARIES_BY_LANGUAGE", "VARY_ACCEPT_LANGUAGE"]


def test_baseline_redirect_is_info_and_stable_redirect_is_not_a_warning():
    f = Fake({None: (301, {"location": "https://x.com/en/"}, "")})
    _, rows = p.probe(f, "https://x.com/", ["de", "ja"])
    assert [(r["level"], r["flag"]) for r in rows] == [("INFO", "BASELINE_REDIRECTS")]


def test_clean_page_has_no_findings():
    f = Fake({None: (200, {}, doc("en", "Home"))})
    _, rows = p.probe(f, "https://x.com/", ["de", "ja"])
    assert rows == []
