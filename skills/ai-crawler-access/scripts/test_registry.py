import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import _registry as reg  # noqa: E402


def test_registry_shape():
    data = reg.load_registry()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["checked_on"])
    tokens = [b["token"] for b in data["bots"]]
    assert len(tokens) == len(set(t.lower() for t in tokens)), "duplicate token"
    for b in data["bots"]:
        assert b["purpose"] in reg.PURPOSES, b
        assert b["kind"] in reg.KINDS, b
        assert isinstance(b["verified"], bool), b
        assert b.get("note"), b


def test_control_tokens_have_no_ua_or_ranges():
    for b in reg.bots():
        if b["kind"] == "token":
            assert b["purpose"] == "control-token"
            assert "ua" not in b and "ip_ranges_url" not in b, b


def test_ua_contains_its_token():
    for b in reg.bots():
        if b.get("ua"):
            assert b["token"].lower() in b["ua"].lower(), b["token"]


def test_ranges_are_https():
    for b in reg.bots():
        if b.get("ip_ranges_url"):
            assert b["ip_ranges_url"].startswith("https://"), b["token"]


def test_google_extended_is_not_a_search_blocker():
    ge = next(b for b in reg.bots() if b["token"] == "Google-Extended")
    assert ge["kind"] == "token" and "no effect on Google Search" in ge["note"]
    assert "grounding outside Search" in ge["note"]


def test_scripts_read_the_registry():
    import ai_bot_logs
    import robots_ai
    import ua_probe
    crawlers = {b["token"] for b in reg.bots() if b["kind"] == "crawler"}
    assert {a[0] for a in robots_ai.AGENTS} == {b["token"] for b in reg.bots()}
    assert set(ai_bot_logs.AGENT_TOKENS) == crawlers
    assert set(ua_probe.AI_UAS) == {b["token"] for b in reg.bots() if b.get("ua")}


def test_openai_ads_bot_is_listed_as_ads():
    b = {x["token"]: x for x in reg.bots()}["OAI-AdsBot"]
    assert b["purpose"] == "ads" and b["operator"] == "OpenAI"
    assert b["ip_ranges_url"] == "https://openai.com/adsbot.json"
