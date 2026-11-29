# aeo-seo

SEO and AI answer visibility (AEO) skills for AI agents that read `SKILL.md` files: Hermes Agent, Claude Code, Grok, Cursor, and others. Every claim about how Google, Bing, OpenAI, Anthropic, Perplexity, or xAI behave cites the publisher's own documentation, and a checker flags when those pages change.

## Skills

### SEO and AEO (`skills/seo-aeo/`)

| Skill | Use it when |
|---|---|
| `search-program` | Running SEO and AEO for a client: intake, order of work, priorities, cadence, report |
| `technical-audit` | A site may have crawl, render, or index problems |
| `ai-crawler-access` | AI crawlers may be blocked, or you need proof they visit |
| `search-console` | Pulling and reading Google Search Console or Bing Webmaster Tools data |
| `page-review` | Reviewing one page for search and AI answers |
| `structured-data` | Adding or fixing JSON-LD |
| `query-research` | Choosing queries and buyer questions to target |
| `content-opportunities` | Finding pages to improve, merge, or prune |
| `site-structure` | Planning URLs, hubs, and internal links |
| `brand-facts` | Brand facts or prices are stale or inconsistent across the web |
| `ai-answer-audit` | Checking and scoring what AI answers say about a brand |

### Tool skills (separate repos)

Each vendor tool has its own repo, so you install only the tools you pay for. They write data the skills above read, and the skills above name them in `related_skills`. Clone each next to this repo and add its `skills` folder to `external_dirs`.

| Skill | Use it when |
|---|---|
| [`screaming-frog`](https://github.com/jbrck/aeo-seo-screaming-frog) | Crawling a site with Screaming Frog SEO Spider (CLI or MCP) and triaging the export |
| [`ahrefs`](https://github.com/jbrck/aeo-seo-ahrefs) | Pulling Ahrefs keywords, backlinks, SERPs, or Brand Radar data, with a unit estimate first |
| [`profound`](https://github.com/jbrck/aeo-seo-profound) | Pulling Profound AI visibility, citation, and sentiment reports |
| [`dataforseo`](https://github.com/jbrck/aeo-seo-dataforseo) | Pulling DataForSEO SERPs, keyword data, or LLM answers within a budget |

Scripts are Python 3 standard library only. Each script has offline tests next to it.

## Quick start

Hermes Agent, linked so `git pull` updates the skills:

```bash
git clone git@github.com:jbrck/aeo-seo.git ~/aeo-seo
hermes config set skills.external_dirs '["~/aeo-seo/skills"]'
hermes skills list
```

Other agents, copied:

```bash
cp -r skills/seo-aeo ~/.claude/skills/
cp -r skills/seo-aeo ~/.grok/skills/
cp -r skills/seo-aeo ~/.cursor/skills/
```

## Keeping it current

```bash
python3 tools/check_sources.py
python3 tools/check_sources.py --update
python3 tools/validate_skills.py
pytest -q
```

`check_sources.py` prints SAME, CHANGED, MOVED, NEW, ERROR, or MANUAL per source and exits 1 when anything needs a look. For each CHANGED source, re-read the page, search the skills for its `[S:<id>]` citations, fix what the page no longer supports, and note it in `CHANGELOG.md`. MANUAL sources block plain fetches; read them in a browser. AI crawler user agents live only in `skills/seo-aeo/ai-crawler-access/assets/ai_bots.json`.

## Development

```bash
python3 -m pip install -r requirements-dev.txt
pytest -q
python3 tools/validate_skills.py
```

Rules the validator enforces: `name` matches the folder; `description` starts with "Use when", ends with a period, and is 60 characters or fewer; `author` is `Justin Brock (jbrck)`; `license` is MIT; every skill has a `## Sources` section and only cites ids that exist in `sources/registry.json`; scripts have tests; no machine paths or key-shaped strings. Private strings that must never be published go one regex per line in `.local/forbidden.txt`, which git ignores.

## License

MIT. See `LICENSE`. Provenance and upstream credits are in `NOTICE.md`.
