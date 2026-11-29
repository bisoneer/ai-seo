# aeo-seo

SEO and AI answer visibility (AEO) skills for any AI agent that reads `SKILL.md` files or Agent Plugins packages: Claude Code, Codex, Cursor, Hermes Agent, and others. Every claim about how Google, Bing, OpenAI, Anthropic, Perplexity, or xAI behave cites the publisher's own documentation, and a checker flags when those pages change.

## Skills

### SEO and AEO (`skills/`)

| Skill | Use it when |
|---|---|
| [`search-program`](skills/search-program/SKILL.md) | Running SEO and AEO for a client: intake, order of work, priorities, cadence, report |
| [`technical-audit`](skills/technical-audit/SKILL.md) | A site may have crawl, render, or index problems |
| [`ai-crawler-access`](skills/ai-crawler-access/SKILL.md) | AI crawlers may be blocked, or you need proof they visit |
| [`search-console`](skills/search-console/SKILL.md) | Pulling and reading Google Search Console or Bing Webmaster Tools data |
| [`page-review`](skills/page-review/SKILL.md) | Reviewing one page for search and AI answers |
| [`structured-data`](skills/structured-data/SKILL.md) | Adding or fixing JSON-LD |
| [`query-research`](skills/query-research/SKILL.md) | Choosing queries and buyer questions to target |
| [`content-opportunities`](skills/content-opportunities/SKILL.md) | Finding pages to improve, merge, or prune |
| [`site-structure`](skills/site-structure/SKILL.md) | Planning URLs, hubs, and internal links |
| [`brand-facts`](skills/brand-facts/SKILL.md) | Brand facts or prices are stale or inconsistent across the web |
| [`ai-answer-audit`](skills/ai-answer-audit/SKILL.md) | Checking and scoring what AI answers say about a brand |

### Tool skills (separate repos)

Each vendor tool has its own repo, so you install only the tools you pay for. They write data the skills above read, and the skills above name them in `related_skills`. Install each the same way as this repo; the Claude Code marketplace below lists all of them.

| Skill | Use it when |
|---|---|
| [`screaming-frog`](https://github.com/jbrck/screaming-frog-agent-skills/blob/main/skills/screaming-frog/SKILL.md) | Crawling a site with Screaming Frog SEO Spider (CLI or MCP) and triaging the export |
| [`ahrefs`](https://github.com/jbrck/ahrefs-agent-skills/blob/main/skills/ahrefs/SKILL.md) | Pulling Ahrefs keywords, backlinks, SERPs, or Brand Radar data, with a unit estimate first |
| [`profound`](https://github.com/jbrck/profound-agent-skills/blob/main/skills/profound/SKILL.md) | Pulling Profound AI visibility, citation, and sentiment reports |
| [`dataforseo`](https://github.com/jbrck/dataforseo-agent-skills/blob/main/skills/dataforseo/SKILL.md) | Pulling DataForSEO SERPs, keyword data, or LLM answers within a budget |

Scripts are Python 3 standard library only. Each script has offline tests next to it.

## How these skills are built

- Every claim about how a search engine, AI system, or vendor behaves cites the page it came from: `[S:<id>]` in the skill, resolved in `sources/registry.json` with the date the page was last checked.
- `tools/check_sources.py` re-fetches every source and flags pages that changed or moved, so the skills are re-read when the documentation they rest on changes.
- Common SEO and AEO folklore (keyword density targets, ideal word counts, LSI keywords, llms.txt or special markup as a ranking lever) is called out in the skills, citing the search engine's own statement where one exists. Tactics that risk a spam policy are flagged with the policy.
- Each skill states when to use it, its steps (with a done condition wherever one can be checked), its pitfalls, and how to verify the result. Fixes are written for templates where possible, and as developer handoffs: URL pattern, current state, required state, how to check.
- Scripts are Python 3 standard library only, take any credentials from environment variables, and have offline tests next to them. CI runs the validator (`tools/validate_skills.py`) and the tests on every push.
- Ideas taken from other projects are credited per skill in `metadata.provenance` and in [NOTICE.md](NOTICE.md).

## Install

The skills follow the open [Agent Skills](https://agentskills.io/specification) format, one `skills/<name>/SKILL.md` folder each, and the repo root is an [Agent Plugins](https://agent-plugins.org/) 1.0.0 package (`plugin.json`), so any agent that reads either format can use them. Nothing here is tied to one agent.

### As a plugin

Claude Code, from the `aeo-seo` marketplace:

```
/plugin marketplace add jbrck/aeo-seo
/plugin install aeo-seo@aeo-seo
/plugin install screaming-frog-agent-skills@aeo-seo
/plugin install ahrefs-agent-skills@aeo-seo
/plugin install profound-agent-skills@aeo-seo
/plugin install dataforseo-agent-skills@aeo-seo
```

Hermes Agent:

```bash
hermes plugins install jbrck/aeo-seo --no-enable
hermes plugins enable aeo-seo
```

Cursor loads Agent Plugins packages. Install from the Customize page, or clone the repo into `~/.cursor/plugins/local/aeo-seo` to load it locally.

Plugin loaders may prefix skill names with the plugin name (for example `aeo-seo:technical-audit`). Cross-references in `related_skills` use the bare skill name.

### As plain skills

For any agent that reads `SKILL.md` folders. Symlinks keep the skills current with `git pull`:

```bash
git clone https://github.com/jbrck/aeo-seo.git ~/aeo-seo
mkdir -p ~/.agents/skills
ln -s ~/aeo-seo/skills/* ~/.agents/skills/
```

| Agent | Skills folder |
|---|---|
| Codex | `~/.agents/skills/` |
| Cursor | `~/.agents/skills/`, `~/.cursor/skills/`, or `~/.claude/skills/` |
| Claude Code | `~/.claude/skills/` |
| Hermes Agent | add `~/aeo-seo/skills` to `skills.external_dirs` |
| Anything else | whatever folder it reads skills from, or point it at `skills/` |

## Keeping it current

```bash
python3 tools/check_sources.py
python3 tools/check_sources.py --update
python3 tools/validate_skills.py
pytest -q
```

`check_sources.py` prints SAME, CHANGED, MOVED, NEW, ERROR, or MANUAL per source and exits 1 when anything needs a look. For each CHANGED source, re-read the page, search the skills for its `[S:<id>]` citations, fix what the page no longer supports, and note it in `CHANGELOG.md`. MANUAL sources block plain fetches; read them in a browser. AI crawler user agents live only in `skills/ai-crawler-access/assets/ai_bots.json`.

## Development

```bash
python3 -m pip install -r requirements-dev.txt
pytest -q
python3 tools/validate_skills.py
```

Rules the validator enforces: `name` matches the folder; `description` starts with "Use when", ends with a period, and is 60 characters or fewer; only Agent Skills spec fields sit at the top level, in block-style YAML; `metadata.author` is `Justin Brock (jbrck)`; `metadata.version` is semver; `license` is MIT; skills sit directly in `skills/<name>/`; `plugin.json` follows Agent Plugins 1.0.0 and `.claude-plugin/plugin.json` matches it; skill text names no agent-specific tools; every skill has a `## Sources` section and only cites ids that exist in `sources/registry.json`; scripts have tests; no machine paths or key-shaped strings. Private strings that must never be published go one regex per line in `.local/forbidden.txt`, which git ignores.

## License

MIT. See `LICENSE`. Provenance and upstream credits are in `NOTICE.md`.
