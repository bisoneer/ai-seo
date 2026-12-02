---
name: search-program
description: "Use when running SEO/AEO for a client. Plan and report."
license: MIT
compatibility: Needs web access to read live pages and SERPs.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.9
  tags: seo, aeo, program, prioritization, reporting, cadence
  related_skills: technical-audit, ai-crawler-access, search-console, page-review, structured-data, query-research, content-opportunities, site-structure, brand-facts, ai-answer-audit, screaming-frog, ahrefs, profound, dataforseo
  provenance: coreyhaines31/marketingskills:skills/seo-audit/SKILL.md (idea of an audit priority order (crawl, technical, on-page, content, authority)); nowork-studio/notfair-plugin:skills/seo-analysis/SKILL.md (idea of loading prior audit history before a new pass); wespreadjam/openaeo:skills/openaeo/SKILL.md (measuring AI referrals in analytics and a "how did you hear about us" option)
---

# Search Program

**In plain terms:** The project manager. It decides what to check first, what matters most for the business, how often to re-check, and writes the monthly report. It also checks every week whether Google has announced an update, so a traffic change isn't blamed on the wrong thing. Start here.

Runs search and AI-answer visibility work for one client as a program, not a pile of audits. Owns intake, the engagement folder, the order work happens in, how findings are prioritized, the cadence, the report, and how this skill set stays current. Read-only toward the client's site: it recommends; it never edits robots.txt, redirects, canonicals, or a CMS without the user approving that specific change in chat.

## When to Use
- "Start SEO for <client>", "what should we work on first", "monthly SEO report"
- Any request that touches more than one sibling skill
- A cited source changed (see Keeping this set current)

Don't use for: a single page review (`page-review`), a single robots question (`ai-crawler-access`).

## Intake (before any audit)
Get these from the user. Do not audit without the first three. Done when every line is filled or marked "unknown, asked on <date>".
1. Property: the domain(s), the GSC property (`sc-domain:` or URL prefix), Bing Webmaster Tools access.
2. Business model and the pages that make money: pricing, demo, signup, product, location, contact. These become `urls-priority.txt` (10 to 40 URLs).
3. Goal for the next 90 days, in business terms (qualified leads, trials, calls), and who ships fixes (dev, CMS editor, nobody).
4. Known changes: migrations, redesigns, CMS or CDN changes, tracking changes, with dates.
5. Brand facts owner: who can confirm pricing, plan limits, integrations, legal name (`brand-facts`).
6. Prior audits or reports, so findings are not repeated without status.
7. Who can claim or already manages the ChatGPT business profile in Business Hub, and whether the team can be added as an admin (`brand-facts`).

## Engagement folder
Work from one folder per client. Every sibling skill reads and writes here.
```
<engagement>/
  urls-priority.txt          money pages, one URL per line
  seo/gsc/                   search-console exports (JSON)
  seo/crawl/                 technical-audit output (facts.json, url_check.json)
  seo/content/               content-opportunities output
  aeo/brand-facts.json       brand-facts source of truth
  aeo/robots.json            ai-crawler-access output
  aeo/logs/                  raw logs, ranges/, summary.json
  aeo/prompts.json           ai-answer-audit prompt set
  aeo/answers.jsonl          captured answers
  aeo/business-hub/          ChatGPT Business Hub insights, one file per month
  report/YYYY-MM-report.md   from templates/report.md
```

## Order of work
Crawl, render, index, rank, in that order. If a page cannot be crawled, rendered, or indexed, nothing downstream matters. Google says pages need no extra technical work to appear in AI Overviews or AI Mode beyond being indexed and eligible for a snippet [S:g-ai-features], so the same order serves AI answers. One extra gate: the site must be included under Search Console Settings > Search generative AI, which is the default; an excluded site gets no AI Overviews or AI Mode links [S:g-gsc-genai-control].
1. `technical-audit` and `ai-crawler-access` on `urls-priority.txt`. Blockers on money pages are P0.
2. `search-console`: 28 days vs the previous 28 days, final data only. Index coverage for money pages.
3. `content-opportunities`: striking distance (positions 5 to 20 with real impressions), cannibalization, decay.
4. `brand-facts`, then `ai-answer-audit` for the category and brand prompts.
5. `query-research` and `site-structure` only when the gaps above point at missing pages.

## Prioritize
Score every finding before it goes in a report. Sort by the score, not by the order found.
- Impact: High = money page blocked, deindexed, or losing clicks; template issue across many URLs. Medium = ranking 5 to 20 page with real impressions. Low = pages that never convert.
- Confidence: High = first-party data (GSC, logs, rendered page). Medium = direct observation (crawl, fetch, SERP checked). Low = third-party tool estimate or inference. Say which.
- Effort: S = under a day, one owner. M = a sprint. L = needs a project.
- Template fixes beat page fixes. One fix across 4,000 URLs beats 40 hand edits.
- A developer ticket names the URL pattern, the current state, the required state, and how to verify. Done when a developer could ship it without a meeting.

## Evidence rules
- GSC average position is impression-weighted, not a rank. Query rows hide anonymized queries, so they never sum to page totals [S:g-gsc-searchanalytics]. The last 2 to 3 days are incomplete; use final data for trends.
- AI Overviews and AI Mode traffic is inside the GSC Performance report, "Web" search type [S:g-ai-features]. They also have their own Generative AI performance report with clicks, impressions, and CTR by page, country, date, and device (no queries, no API) [S:g-gsc-genai-report], and the Insights report shows the query groups behind them with an impression share band [S:g-blog-genai-insights]. Report AI clicks as part of Web traffic, not on top of it, and report impressions and impression share as visibility, not traffic.
- AI answer results are sampled observations with prompts, engines, and dates attached, never a rank.
- Before blaming or crediting a change, check tracking, then indexing and technical changes, then confirmed Google updates [S:g-search-updates] [S:g-status-dashboard], then SERP layout, then competitors [S:g-traffic-drops]. For the update check run `python3 scripts/google_updates.py window --start <first day of the change> --end <last day>`; it lists every dashboard incident (core, spam, and other ranking updates, plus crawling, indexing, and serving problems) that overlaps those dates. An overlap is a candidate cause, not proof: compare the affected pages and queries with what the update targets before saying so.
- After a core update, wait at least a full week after the dashboard marks it complete, then compare that week with a week before the update began [S:g-core-updates]. Judging mid-rollout reads noise as a result.
- Unverified claims are labeled "unverified" with what would confirm them.

## Cadence
| When | What | Skill |
|---|---|---|
| Weekly | Money-page status and indexing spot check (`page_drift.py compare` against the baseline); robots.txt diff | `technical-audit`, `ai-crawler-access` |
| Weekly | Confirmed Google updates and Search Central posts (`scripts/google_updates.py recent`); cited-source check (`tools/check_sources.py`) | this skill |
| Monthly | 28-day GSC report vs previous 28 days; striking distance list | `search-console`, `content-opportunities` |
| Monthly | AI answer sample, same prompt set, 3 runs per engine | `ai-answer-audit` |
| Monthly | ChatGPT Business Hub 28-day insights | this skill |
| Quarterly | Full technical audit; brand facts drift; log review | `technical-audit`, `brand-facts`, `ai-crawler-access` |

## Report
Copy `templates/report.md` to `report/YYYY-MM-report.md`. Fill every section. Done when every headline number has been re-read from the evidence file it came from (a mismatch means the report is wrong, not the data) and the evidence-limits table names everything that could not be checked.

## AI referral traffic
- Google Analytics has a default `AI Assistant` channel for visits from assistants such as ChatGPT, Gemini, DeepSeek, Copilot, and Grok. GA4 sets the medium to `ai-assistant` when the referrer is on Google's list. The channel excludes AI Overviews and AI Mode, which count as Organic Search [S:ga4-default-channels]; for those, use Search Console's Generative AI report.
- Report AI Assistant sessions and key events by landing page and source, next to the answer audit for the same month. Done when the report names which AI sources send visits and whether any convert.
- Visits that arrive with no referral source are counted as `(direct) / (none)` [S:ga4-direct], so an AI app click that passes no referrer is not in the AI Assistant channel. Treat the channel as a floor, not a total.
- Add an "AI assistant (ChatGPT, Gemini, Perplexity, and so on)" option to the "How did you hear about us?" field on demo and signup forms. It is self-reported, but it catches visits that analytics cannot attribute.
- No GA4: `ai-crawler-access` `ai_bot_logs.py` reports `ai_referrals` and `ai_referral_pages` from server logs.
- A custom channel group is only needed for engines Google's list misses. Match exact referrer domains and place the channel above Referral. Google's own example regex begins with `^.*ai|`, which matches any source containing "ai" (mail providers included), so don't copy it [S:ga4-custom-channels].

## ChatGPT Business Hub insights
Once the ChatGPT business profile is claimed (`brand-facts`), Business Hub shows OpenAI's own counts for the business over 7 or 28 days: mentions, website clicks, and discovery topics (themes of answers that mentioned or cited it) [S:oai-business-hub].
- Record the 28-day figures, the date range, and the topics in `aeo/business-hub/YYYY-MM.json` each month, and report them beside the answer audit and the AI Assistant channel. Never add them together: each counts something different.
- OpenAI's "mention" is not the answer audit's. For an online business it counts only when ChatGPT references the website, and the brand name alone doesn't count. For a local business it counts when ChatGPT shows that location as a result [S:oai-business-hub]. The answer audit counts the brand name in sampled text.
- A blank figure can mean activity under the reporting threshold, data still being collected, or reporting unavailable. Report it as "not reported", never as zero [S:oai-business-hub].
- Discovery topics are grouped themes, not prompts. Use them to suggest new prompts for `ai-answer-audit` and pages for `query-research`, not as search volume.

## Earned mentions and original research
AI answers and journalists cite specific, sourced numbers. When the answer audit shows competitors cited for facts the client could own, or the citation census lists pages that leave the client out, follow `references/earned-mentions.md` (original research, and getting onto the lists AI quotes). No paid links, link exchanges, or scaled pages built to manipulate rankings [S:g-spam-policies].

## Google updates
`scripts/google_updates.py` reads Google's own feeds: the Search Status Dashboard incident list [S:g-status-dashboard] and the Search Central blog [S:g-search-central-blog]. No third-party "algorithm weather" tools; they estimate volatility and can't confirm an update.
| Command | Output |
|---|---|
| `python3 scripts/google_updates.py recent --days 8` | Incidents started or updated, and blog posts published, in the last 8 days |
| `python3 scripts/google_updates.py window --start 2026-11-01 --end 2026-11-30` | Every incident overlapping a date range, with begin, end, and status (`ongoing` until Google marks it done) |
For each new item, write one line for the client: what Google announced, whether it is finished, which of the client's pages or reports it could touch, and when to look (after the rollout completes). A blog post that changes a documented behavior (a new API field, a crawler control) is a source change: handle it as in Keeping this set current.

## Keeping this set current
Every external claim in these skills cites a source id like `[S:g-ai-features]` that resolves in the repo's `sources/registry.json`.
1. Weekly, from the repo root, run `python3 tools/check_sources.py`. Done when every source shows SAME or has been handled.
2. For each CHANGED or MOVED id: re-read the page, then search the skills for `[S:<id>]` with `search_files` and fix any statement the page no longer supports. Record what changed in `CHANGELOG.md`.
3. For each MANUAL id: read it in a real browser and compare with the skills that cite it.
4. Run `python3 tools/check_sources.py --update`, then `python3 tools/validate_skills.py` and `pytest -q`. Commit and push to main.
5. AI crawler tokens live only in `ai-crawler-access/assets/ai_bots.json`. Update `checked_on` there when the vendor pages were re-read.

## Pitfalls
- Third-party "authority" scores are vendor estimates, not Google metrics. Never present them as ground truth.
- llms.txt is a proposal; no major AI search engine documents using it [S:llmstxt], and Google says Google Search doesn't use it [S:g-ai-optimization-guide]. Don't sell it as a ranking lever. Expect clients to ask anyway: Chrome's Lighthouse now checks for the file in its agentic browsing audits, and OpenAI, Anthropic, and Google publish one for their developer docs [S:llmstxt]. Those show that coding agents and docs tools read it, not that a search engine ranks or cites with it.
- Google lists things you can skip for its AI features: llms.txt and other "special" markup, chunking content into small pieces, rewriting content just for AI, seeking inauthentic mentions, and overfocusing on structured data. Pages made for each fan-out query mainly to manipulate rankings or AI responses break the scaled content abuse policy [S:g-ai-optimization-guide]. That covers Google only; other engines document their own behavior.
- Advice aimed at "the Panda update", "Penguin", or "the Helpful Content Update" is out of date. Google lists all three as retired: each became part of its core ranking systems (Panda in 2015, Penguin in 2016, helpful content in March 2024) [S:g-ranking-systems].
- Buying links that pass ranking credit breaks Google's link spam policy, whatever a vendor says the city or niche "needs" [S:g-spam-policies]. A Domain Rating or Domain Authority target is a vendor score, not a Google threshold.
- "GEO ranking factors" from lab studies [S:geo-paper] are hypotheses for production engines, not proof.
- Do not start net-new content while money pages have P0 blockers.

## Verification
- The report's priority table has impact, confidence, effort, owner on every row.
- Each fix has a verification step and a date to check (GSC changes need 2 to 4 weeks of final data).

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the order an audit runs in: can Google crawl it, then the technical setup, then the pages, the content, and finally links. The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me the idea of reading past audits before starting a new one. The [openaeo](https://github.com/wespreadjam/openaeo) team at Jam gave me the idea of measuring visits from AI tools in analytics, and adding "AI assistant" as an answer to "how did you hear about us".

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-ai-features] [S:g-gsc-searchanalytics] [S:g-search-updates] [S:g-status-dashboard] [S:g-traffic-drops] [S:g-spam-policies] [S:llmstxt] [S:geo-paper] [S:g-gsc-genai-report] [S:g-gsc-genai-control] [S:g-ai-optimization-guide] [S:ga4-default-channels] [S:ga4-custom-channels] [S:ga4-direct] [S:oai-business-hub] [S:g-ranking-systems] [S:g-core-updates] [S:g-search-central-blog] [S:g-blog-genai-insights] [S:g-favorites] [S:g-blog-ai-search-conversation] [S:g-gsc-platform-properties]
