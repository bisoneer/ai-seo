# ai-seo

When people look for a product or a service, they search Google or ask an AI assistant like ChatGPT. This collection teaches an AI assistant that can work on your computer, such as Claude Code, Cursor, Codex, or Hermes Agent, how to do the work that gets a business found in both places: checking the website for problems, finding what customers ask, correcting wrong information about the company, and checking what AI assistants say about it.

You install it once, then ask in everyday words, for example "why isn't our pricing page showing up in Google?" or "does ChatGPT recommend us?". The assistant follows the matching skill step by step, shows its evidence, and tells you what to fix first. It reports and recommends. It does not change your website unless you approve each change.

Words you will see:
- **SEO** (search engine optimization): getting your pages found in Google and Bing.
- **AEO** (answer engine optimization): getting your business mentioned and recommended in AI answers from ChatGPT, Gemini, Perplexity, Claude, and Google's AI Overviews.
- **AI SEO**: doing both together, which is what this collection is for. Google suggested the name in December 2026; others say AEO or GEO.
- **Skill**: a written set of instructions, sometimes with small programs, that an AI assistant follows to do one job well.

## What's in this repo

- [`skills/`](skills/): my skills. Each one is written from Google's, Bing's, and the AI companies' own documentation, and I test them before I call them ready. The table below says what each one does.
- [`reference/`](reference/README.md): other people's SEO skills, SEO tools an assistant can drive, the standards and formats these skills follow, and the research I read, with the core ideas I like from each. [`reference/corrections.md`](reference/corrections.md) lists common SEO and AI search misconceptions I ran into, with what the documentation actually says.
- Tool add-ons: one repo per SEO tool, named `<tool>-agent-skills`, listed [below](#tool-add-ons).

## What each skill does

| Skill | What it does |
|---|---|
| [`search-program`](skills/search-program/SKILL.md) | The project manager. It decides what to check first, what matters most for the business, how often to re-check, and writes the monthly report. It also checks every week whether Google has announced an update, so a traffic change isn't blamed on the wrong thing. Start here. |
| [`technical-audit`](skills/technical-audit/SKILL.md) | Finds problems that stop Google from finding, loading, or listing your pages, such as broken links, pages accidentally hidden from search, redirects that go nowhere, and pages that only show their content after code runs in the browser. It can also check how fast your pages load for real visitors, and warn you when a key page changes in a way that could hurt search, such as being hidden or retitled by accident. |
| [`ai-crawler-access`](skills/ai-crawler-access/SKILL.md) | Checks whether the robots that AI companies send to read websites (for ChatGPT, Claude, Perplexity, and others) are allowed in, whether your security settings block them by accident, and whether they actually visit. |
| [`search-console`](skills/search-console/SKILL.md) | Pulls your own numbers from Google Search Console and Bing Webmaster Tools, the free dashboards that show what people searched to find you and which of your pages are listed, and reads them without the common mistakes. It can separate searches for your brand name from everyone else's, and pull Bing's numbers directly once you add a Bing key. |
| [`page-review`](skills/page-review/SKILL.md) | Looks at one page next to the pages Google and AI answers prefer right now, and lists the specific edits that would make it the better answer. |
| [`structured-data`](skills/structured-data/SKILL.md) | Adds or fixes structured data: labels hidden in a page's code that tell Google exactly what the page is about, such as a product and its price, a business and its address, or an article and its author. |
| [`query-research`](skills/query-research/SKILL.md) | Finds the questions your customers actually ask, from your own search data and your sales and support notes, and matches each one to the page that should answer it. |
| [`content-opportunities`](skills/content-opportunities/SKILL.md) | Finds the existing pages closest to paying off (already showing up near the bottom of page 1 or on page 2 of Google) and which pages to improve, combine, or remove before anyone writes new ones. It also sets the rules for honest "us vs them" comparison pages. |
| [`site-structure`](skills/site-structure/SKILL.md) | Plans how your pages are organized and linked to each other, so customers and Google can reach your most important pages in a few clicks. |
| [`hreflang`](skills/hreflang/SKILL.md) | For sites with versions in other languages or for other countries: checks that search engines can tell which version to show to whom, finds versions that aren't linked to each other or still aren't really translated, writes the correct tags for a developer, and measures each country as its own market. |
| [`brand-facts`](skills/brand-facts/SKILL.md) | Keeps one checked list of facts about the company (prices, plans, features, what it does) and finds places that say something different: your own site, review sites like G2 and Capterra, directories, and AI answers. |
| [`ai-answer-audit`](skills/ai-answer-audit/SKILL.md) | Asks ChatGPT, Gemini, Perplexity, Claude, and Google's AI the questions your buyers ask, saves the answers, and scores how often you are mentioned, linked to, and actually recommended compared with competitors. It also lists the websites those answers rely on, so you know which articles, review sites, and Reddit threads to get onto, and can show how answers change from country to country and for different kinds of buyers. After a fix, it re-asks the same questions and shows what changed, and it finds pages AI still sends people to that no longer exist. |

## Tool add-ons

Each tool has its own repo, named `<tool>-agent-skills`, so you only install the tools you use. They collect data from the tool and save it where the skills above can read it.

| Skill | What it does |
|---|---|
| [`screaming-frog`](https://github.com/bisoneer/screaming-frog-agent-skills/blob/main/skills/screaming-frog/SKILL.md) | Runs Screaming Frog, a desktop program that visits every page of your website the way Google does, and turns its very large spreadsheet into a short list of real problems. |
| [`ahrefs`](https://github.com/bisoneer/ahrefs-agent-skills/blob/main/skills/ahrefs/SKILL.md) | Pulls data from Ahrefs, a paid service that estimates which websites link to yours and what people search for, and keeps track of how much each request costs. |
| [`profound`](https://github.com/bisoneer/profound-agent-skills/blob/main/skills/profound/SKILL.md) | Pulls reports from Profound, a paid service that asks AI assistants a fixed set of questions on a schedule and tracks how often they mention and recommend your brand. |
| [`dataforseo`](https://github.com/bisoneer/dataforseo-agent-skills/blob/main/skills/dataforseo/SKILL.md) | Pulls Google results, search volumes, and AI assistant answers from DataForSEO, a pay-per-use data service, and stops before it spends more than the budget you set. |
| [Semrush (planned)](https://github.com/bisoneer/semrush-agent-skills) | Not built yet. Will pull keyword, ranking, and link data from Semrush, a paid SEO data service, and save it where the skills above can read it. |

The small programs (scripts) in each skill need only Python 3, which most computers already have, and each one has its own tests.

## How I built these skills

I wanted skills that go from data to a plan to the actual fix, not another reporting dashboard. So each one starts from real data (your own search numbers, crawls, and the tools' reports), turns it into a short list of what to do first, and writes the fix so a developer can ship it. I wanted it to work in any AI assistant, use small tested scripts wherever possible, and keep each paid tool in its own repo so you only install what you use.

I also build every skill from the official documentation. When someone else's project had a good idea, I went to Google's, Bing's, or the AI company's own docs and wrote my version from scratch. Each skill credits those people in its "Where the ideas came from" section.

I link every fact about Google, the AI companies, or a vendor to the official page it came from. A script re-checks those pages, so I know when to fix a skill because the facts changed.

- Every claim about how a search engine, AI system, or vendor behaves cites its source as `[S:<id>]`. The file `sources/registry.json` lists each source with its address and the date I last checked it.
- `tools/check_sources.py` re-fetches every source and flags pages that changed or moved, so I re-read the skills that rest on them.
- The skills call out common SEO and AEO folklore (keyword density targets, ideal word counts, LSI keywords, llms.txt or special markup as a ranking lever) and quote the search engine's own statement where one exists. When a tactic risks breaking a spam policy, the skill names the policy.
- Each skill says when to use it, lists its steps (with a done check wherever one exists), warns about pitfalls, and shows how to verify the result. The skills write fixes for whole templates where they can, as handoffs a developer can ship: the URL pattern, what it does now, what it should do, and how to check.
- The scripts use only Python 3's standard library, read credentials from environment variables, and come with offline tests. CI runs the validator (`tools/validate_skills.py`) and the tests on every push.
- Each skill credits the people whose projects gave me an idea in three places: its "Where the ideas came from" section, `metadata.provenance`, and [NOTICE.md](NOTICE.md). The validator checks that all three agree.

## Install

One command adds it to Claude Code or Hermes Agent. For other AI assistants, copy or link the `skills` folder to wherever that assistant looks for skills.

The skills follow the open [Agent Skills](https://agentskills.io/specification) format, one `skills/<name>/SKILL.md` folder each, and the repo root is an [Agent Plugins](https://agent-plugins.org/) 1.0.0 package (`plugin.json`), so any agent that reads either format can use them. Nothing here is tied to one agent.

### As a plugin

Claude Code, from the `ai-seo` marketplace:

```
/plugin marketplace add bisoneer/ai-seo
/plugin install ai-seo@ai-seo
/plugin install screaming-frog-agent-skills@ai-seo
/plugin install ahrefs-agent-skills@ai-seo
/plugin install profound-agent-skills@ai-seo
/plugin install dataforseo-agent-skills@ai-seo
```

Hermes Agent:

```bash
hermes plugins install bisoneer/ai-seo --no-enable
hermes plugins enable ai-seo
```

Cursor loads Agent Plugins packages. Install from the Customize page, or clone the repo into `~/.cursor/plugins/local/ai-seo` to load it locally.

Plugin loaders may prefix skill names with the plugin name (for example `ai-seo:technical-audit`). Cross-references in `related_skills` use the bare skill name.

### As plain skills

For any agent that reads `SKILL.md` folders. Symlinks keep the skills current with `git pull`:

```bash
git clone https://github.com/bisoneer/ai-seo.git ~/ai-seo
mkdir -p ~/.agents/skills
ln -s ~/ai-seo/skills/* ~/.agents/skills/
```

| Agent | Skills folder |
|---|---|
| Codex | `~/.agents/skills/` |
| Cursor | `~/.agents/skills/`, `~/.cursor/skills/`, or `~/.claude/skills/` |
| Claude Code | `~/.claude/skills/` |
| Hermes Agent | add `~/ai-seo/skills` to `skills.external_dirs` |
| Anything else | whatever folder it reads skills from, or point it at `skills/` |

## Keeping it current

These commands re-check the official pages the skills rely on and run the tests. Run them before using the skills for client work.

```bash
python3 tools/check_sources.py
python3 tools/check_sources.py --update
python3 tools/validate_skills.py
pytest -q
```

`check_sources.py` prints SAME, CHANGED, MOVED, NEW, ERROR, or MANUAL per source and exits 1 when anything needs a look. For each CHANGED source, re-read the page, search the skills for its `[S:<id>]` citations, fix what the page no longer supports, and note it in `CHANGELOG.md`. MANUAL sources block plain fetches; read them in a browser. AI crawler user agents live only in `skills/ai-crawler-access/assets/ai_bots.json`.

## Development

This part is for people changing the skills. These commands install the test tools and check every skill against the repo's rules.

```bash
python3 -m pip install -r requirements-dev.txt
pytest -q
python3 tools/validate_skills.py
```

Rules the validator enforces: `name` matches the folder; `description` starts with "Use when", ends with a period, and is 60 characters or fewer; only Agent Skills spec fields sit at the top level, in block-style YAML; `metadata.author` is `Justin Brock (jbrck)`; `metadata.version` is semver; `license` is MIT; skills sit directly in `skills/<name>/`; `plugin.json` follows Agent Plugins 1.0.0 and `.claude-plugin/plugin.json` matches it; skill text names no agent-specific tools; every skill has a `## Sources` section and only cites ids that exist in `sources/registry.json`; scripts have tests; no machine paths or key-shaped strings; and markdown avoids the stock phrases that make text sound machine-written (the list is `AI_PHRASES` in the validator). Private strings that must never be published go one regex per line in `.local/forbidden.txt`, which git ignores.

## License

MIT. See `LICENSE`. Provenance and upstream credits are in `NOTICE.md`.
