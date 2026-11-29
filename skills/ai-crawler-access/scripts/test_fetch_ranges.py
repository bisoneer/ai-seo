import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import fetch_ranges as f  # noqa: E402

BOTS = [
    {"token": "GPTBot", "kind": "crawler", "ip_ranges_url": "https://openai.com/gptbot.json"},
    {"token": "ClaudeBot", "kind": "crawler", "ip_ranges_url": "https://claude.com/crawling/bots.json"},
    {"token": "Claude-User", "kind": "crawler", "ip_ranges_url": "https://claude.com/crawling/bots.json"},
    {"token": "Google-Extended", "kind": "token"},
    {"token": "CCBot", "kind": "crawler"},
]


def test_targets_skip_bots_without_ranges():
    assert [t for t, _ in f.targets(BOTS)] == ["GPTBot", "ClaudeBot", "Claude-User"]


def test_targets_only_filter_is_case_insensitive():
    assert f.targets(BOTS, only=["gptbot"]) == [("GPTBot", "https://openai.com/gptbot.json")]


def test_count_networks_nested_vendor_shapes():
    openai = {"prefixes": [{"ipv4Prefix": "20.0.0.0/24"}, {"ipv6Prefix": "2001:db8::/32"}]}
    flat = ["192.0.2.0/24", "not-an-ip", "198.51.100.7/32"]
    assert f.count_networks(openai) == 2
    assert f.count_networks(flat) == 2
    assert f.count_networks({"creationTime": "2026-11-28"}) == 0


def test_save_writes_file_and_manifest(tmp_path):
    payload = json.dumps({"prefixes": [{"ipv4Prefix": "20.0.0.0/24"}]}).encode()
    rows = f.save_all([("GPTBot", "https://x/gptbot.json")], tmp_path,
                      fetch=lambda url: payload, today="2026-11-28")
    assert rows == [{"token": "GPTBot", "url": "https://x/gptbot.json", "networks": 1,
                     "status": "ok", "fetched_on": "2026-11-28"}]
    assert (tmp_path / "GPTBot.json").read_bytes() == payload
    assert json.loads((tmp_path / "_manifest.json").read_text())[0]["token"] == "GPTBot"


def test_save_records_errors_and_empty_lists(tmp_path):
    def boom(url):
        raise OSError("403 Forbidden")
    rows = f.save_all([("A", "https://x/a.json"), ("B", "https://x/b.json")], tmp_path,
                      fetch=lambda u: boom(u) if u.endswith("a.json") else b"{}", today="2026-11-28")
    assert rows[0]["status"].startswith("error:") and not (tmp_path / "A.json").exists()
    assert rows[1]["status"] == "empty" and not (tmp_path / "B.json").exists()
