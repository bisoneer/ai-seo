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
