import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import nojs_parity as n  # noqa: E402


def test_visible_text_skips_head_scripts_svg_keeps_noscript():
    html = ("<html><head><title>T</title><script>var x='$99'</script></head><body>"
            "<svg><title>icon</title></svg><p>Pro&nbsp;plan $49</p>"
            "<noscript>Enable JS</noscript><style>p{}</style></body></html>")
    assert n.visible_text(html) == "Pro plan $49 Enable JS"


def test_parity_fails_when_price_is_js_only():
    r = n.parity("Pricing Pro plan", "Pricing Pro plan $49/mo 10,000 calls", ["$49/mo", "10,000 calls"])
    assert r["verdict"] == "FAIL" and r["js_only_phrases"] == ["$49/mo", "10,000 calls"]


def test_parity_passes_when_all_in_raw():
    r = n.parity("Pricing Pro $49/mo extra footer", "Pricing Pro $49/mo", ["$49/MO"])
    assert r["verdict"] == "PASS" and r["phrases"][0]["in_raw"] is True


def test_parity_fails_on_low_word_ratio():
    r = n.parity("Loading", " ".join(["word"] * 100), [])
    assert r["verdict"] == "FAIL" and r["ratio"] == 0.01
