import ipaddress
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ai_bot_logs as L  # noqa: E402

GPT_UA = "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; GPTBot/1.1; +https://openai.com/gptbot)"
SAMPLE = [
    f'20.171.207.1 - - [27/Nov/2026:10:00:00 +0000] "GET /pricing HTTP/1.1" 200 5120 "-" "{GPT_UA}"',
    '203.0.113.9 - - [27/Nov/2026:11:00:00 +0000] "GET /pricing?ref=x HTTP/1.1" 200 5120 "-" "Mozilla/5.0 (compatible; GPTBot/1.1)"',
    '20.171.207.2 - - [28/Nov/2026:09:00:00 +0000] "GET /old-page HTTP/1.1" 404 120 "-" "GPTBot/1.1"',
    '198.51.100.7 - - [28/Nov/2026:09:30:00 +0000] "GET /docs HTTP/1.1" 200 900 "-" "Mozilla/5.0 (compatible; ClaudeBot/1.0; +claudebot@anthropic.com)"',
    '192.0.2.1 - - [28/Nov/2026:09:31:00 +0000] "GET / HTTP/1.1" 200 900 "-" "Mozilla/5.0 (Windows NT 10.0) Chrome/131"',
    '192.0.2.5 - - [28/Nov/2026:10:00:00 +0000] "GET /pricing HTTP/1.1" 200 900 "https://chatgpt.com/" "Mozilla/5.0 Chrome/131"',
    'garbage line',
]
RANGES = {"gptbot": [ipaddress.ip_network("20.171.207.0/24")]}


def test_counts_and_verification():
    s = L.summarize(SAMPLE, RANGES)
    assert s["parsed_lines"] == 6 and s["unparsed_lines"] == 1
    assert set(s["agents"]) == {"GPTBot", "ClaudeBot"}
    g = s["agents"]["GPTBot"]
    assert g["hits"] == 3 and g["verified"] == 2 and g["failed_verification"] == 1
    assert g["status"] == {"200": 2, "404": 1}
    assert g["top_paths"][0] == ("/pricing", 2)
    assert g["top_errors"] == [("404 /old-page", 1)]
    assert g["days"] == {"2026-11-27": 2, "2026-11-28": 1}
    assert s["agents"]["ClaudeBot"]["unknown_verification"] == 1


def test_priority_coverage_and_referrals():
    s = L.summarize(SAMPLE, RANGES, priority_paths=["/pricing", "/integrations"])
    assert s["priority_coverage"]["/pricing"]["GPTBot"] == 2
    assert s["never_fetched"] == ["/integrations"]
    assert s["ai_referrals"] == {"chatgpt.com": 1}
    assert s["ai_referral_pages"] == {"/pricing": 1}


def test_load_ranges_and_verify(tmp_path):
    (tmp_path / "GPTBot.json").write_text(json.dumps(
        {"creationTime": "x", "prefixes": [{"ipv4Prefix": "20.171.207.0/24"}, {"ipv6Prefix": "2001:db8::/32"}]}))
    r = L.load_ranges(tmp_path)
    assert len(r["gptbot"]) == 2
    assert L.verify_ip("20.171.207.50", "GPTBot", r) is True
    assert L.verify_ip("8.8.8.8", "GPTBot", r) is False
    assert L.verify_ip("8.8.8.8", "ClaudeBot", r) is None


def test_ua_ordering():
    assert L.classify_ua("Mozilla/5.0; ChatGPT-User/1.0; +https://openai.com/bot") == "ChatGPT-User"
    assert L.classify_ua("compatible; OAI-SearchBot/1.0") == "OAI-SearchBot"
    assert L.classify_ua("compatible; Claude-User/1.0") == "Claude-User"
    assert L.classify_ua("Mozilla/5.0 Chrome/131") is None


def test_cloudflare_json_format():
    line = json.dumps({"ClientIP": "20.171.207.9", "EdgeStartTimestamp": 1795867200000000000,
                       "ClientRequestURI": "/pricing", "EdgeResponseStatus": 403,
                       "ClientRequestReferer": "", "ClientRequestUserAgent": "Mozilla/5.0 (compatible; GPTBot/1.1)"})
    g = L.summarize([line], RANGES, fmt="cloudflare")["agents"]["GPTBot"]
    assert g["status"] == {"403": 1} and g["verified"] == 1
