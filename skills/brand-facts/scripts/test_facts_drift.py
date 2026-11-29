import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import facts_drift as d  # noqa: E402

FACTS = {
    "brand": "Acme", "aliases": ["Acme"],
    "facts": [
        {"id": "pro_price", "current": ["$49/mo"], "stale": ["$39/mo"], "source_url": "https://acme.io/pricing"},
        {"id": "hipchat", "current": [], "stale": ["HipChat integration"]},
    ],
    "not_us": [{"name": "Acme Corp (anvils)", "markers": ["anvil"]}],
}


def test_stale_price_found_with_context():
    f = d.scan_text("Acme Pro costs $39/mo today.", FACTS)
    assert f[0]["type"] == "STALE" and f[0]["fact"] == "pro_price" and "$39/mo" in f[0]["context"]


def test_boundary_prevents_false_positive():
    facts = {"brand": "Acme", "facts": [{"id": "p", "current": [], "stale": ["$39"]}]}
    assert d.scan_text("Enterprise is $399 per month", facts) == []
    assert d.scan_text("Was $39.", facts)[0]["type"] == "STALE"


def test_confusion_requires_brand_and_marker():
    assert d.scan_text("Acme sells the best anvil", FACTS)[0]["type"] == "CONFUSION"
    assert d.scan_text("anvils are heavy", FACTS) == []


def test_missing_current_on_source_page():
    f = d.check_document("https://acme.io/pricing", "Pro plan: contact us", FACTS)
    assert any(x["type"] == "MISSING_ON_SOURCE" and x["fact"] == "pro_price" for x in f)
    assert d.check_document("https://acme.io/pricing/", "Pro $49/mo", FACTS) == []
