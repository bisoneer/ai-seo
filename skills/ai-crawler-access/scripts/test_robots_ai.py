import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import robots_ai as r  # noqa: E402

ROBOTS = """
User-agent: *
Disallow: /admin/
Allow: /admin/public$

User-agent: GPTBot
User-agent: CCBot
Disallow: /

User-agent: PerplexityBot
Disallow: /*.pdf$
Allow: /
"""


def test_specific_group_blocks_listed_agents():
    g = r.parse_robots(ROBOTS)
    assert r.is_allowed(g, "GPTBot", "/pricing") is False
    assert r.is_allowed(g, "CCBot", "/") is False


def test_star_group_applies_to_unlisted_agent():
    g = r.parse_robots(ROBOTS)
    assert r.is_allowed(g, "ClaudeBot", "/pricing") is True
    assert r.is_allowed(g, "ClaudeBot", "/admin/x") is False


def test_dollar_anchor_and_longest_match():
    g = r.parse_robots(ROBOTS)
    assert r.is_allowed(g, "ClaudeBot", "/admin/public") is True
    assert r.is_allowed(g, "ClaudeBot", "/admin/public/2") is False


def test_wildcard_pdf_block_only_for_perplexity():
    g = r.parse_robots(ROBOTS)
    assert r.is_allowed(g, "PerplexityBot", "/files/report.pdf") is False
    assert r.is_allowed(g, "PerplexityBot", "/files/report.pdf?x=1") is True
    assert r.is_allowed(g, "PerplexityBot", "/pricing") is True


def test_case_insensitive_agent_and_empty_disallow():
    g = r.parse_robots("User-agent: claudebot\nDisallow:\n\nUser-agent: *\nDisallow: /\n")
    assert r.is_allowed(g, "ClaudeBot", "/anything") is True
    assert r.is_allowed(g, "GPTBot", "/anything") is False


def test_no_rules_means_allowed():
    assert r.is_allowed(r.parse_robots(""), "GPTBot", "/") is True


def test_comments_ignored():
    g = r.parse_robots("User-agent: GPTBot # openai\nDisallow: /private # keep out\n")
    assert r.is_allowed(g, "GPTBot", "/private/a") is False
    assert r.is_allowed(g, "GPTBot", "/public") is True


def test_evaluate_reports_group_kind():
    rows = {row["agent"]: row for row in r.evaluate(ROBOTS, ["/"])}
    assert rows["GPTBot"]["group"] == "specific"
    assert rows["ClaudeBot"]["group"] == "*"
    assert rows["GPTBot"]["allowed"] == {"/": False}
    assert rows["Google-Extended"]["kind"] == "token"


CLOUDFLARE = """# As a condition of accessing this website, you agree to abide by the
# following content signals:
# BEGIN Cloudflare Managed content

User-Agent: *
Content-signal: search=yes, ai-train=no, use=reference
Allow: /

User-agent: ClaudeBot
Disallow: /

User-agent: Google-Extended
Disallow: /

User-agent: GPTBot
Disallow: /

# END Cloudflare Managed Content
User-agent: *
Disallow: /lp
Content-Signal: /blog/ ai-input=no, ai-retrieval=yes
"""


def test_cloudflare_managed_block():
    cf = r.cloudflare(CLOUDFLARE)
    assert cf == {"managed_block": True, "policy_text": True,
                  "blocked_in_block": ["ClaudeBot", "GPTBot", "Google-Extended"]}
    rows = {row["agent"]: row for row in r.evaluate(CLOUDFLARE, ["/", "/lp"])}
    assert rows["GPTBot"]["cloudflare_block"] is True and rows["GPTBot"]["allowed"] == {"/": False, "/lp": False}
    assert rows["OAI-SearchBot"]["cloudflare_block"] is False
    assert rows["OAI-SearchBot"]["allowed"] == {"/": True, "/lp": False}


def test_content_signals():
    assert r.content_signals(r.parse_robots(CLOUDFLARE)) == [
        {"agents": ["*"], "path": None, "signals": {"search": "yes", "ai-train": "no", "use": "reference"},
         "unknown": []},
        {"agents": ["*"], "path": "/blog/", "signals": {"ai-input": "no", "ai-retrieval": "yes"},
         "unknown": ["ai-retrieval"]}]


def test_no_cloudflare_or_signals():
    assert r.cloudflare(ROBOTS) == {"managed_block": False, "policy_text": False, "blocked_in_block": []}
    assert r.content_signals(r.parse_robots(ROBOTS)) == []
    assert all(row["cloudflare_block"] is False for row in r.evaluate(ROBOTS, ["/"]))


def _run(*args):
    import json
    import subprocess
    out = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "robots_ai.py"), *args],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def test_one_host_keeps_flat_output(tmp_path):
    f = tmp_path / "robots.txt"
    f.write_text(ROBOTS, encoding="utf-8")
    out = _run("--robots-file", str(f))
    assert "results" in out and "hosts" not in out


def test_several_hosts_report_each(tmp_path):
    a, b = tmp_path / "www.txt", tmp_path / "docs.txt"
    a.write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    b.write_text("User-agent: GPTBot\nDisallow: /\n", encoding="utf-8")
    out = _run("--robots-file", str(a), "--robots-file", str(b))
    assert [h["robots_url"] for h in out["hosts"]] == [str(a), str(b)]
    gpt = [next(r for r in h["results"] if r["agent"] == "GPTBot")["allowed"]["/"] for h in out["hosts"]]
    assert gpt == [True, False]
