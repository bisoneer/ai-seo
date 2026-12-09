# Changelog

## 0.3.9 - 2026-12-01
- `hreflang` 0.1.1 and `search-console` 0.2.7: swapped example text in a test fixture and a usage line for neutral, made-up examples (a bakery page and the query "standing desk").

## 0.3.8 - 2026-12-01
- New skill, `hreflang`, for sites with language or country versions. `hreflang_map.py` reads hreflang from HTML tags, HTTP headers, and sitemaps; `hreflang_check.py` grades each problem against Google's rules (return links, self links, codes, targets that redirect, canonicals in another language, mixed methods); `locale_parity.py` flags versions whose main text is still untranslated; `lang_redirect_probe.py` finds pages that redirect or change by browser language; `hreflang_build.py` writes correct tags as HTML, headers, or a sitemap. Language, script, and region codes come from the IANA registry, bundled and rebuilt with `build_subtags.py`.
- `technical-audit` 0.2.8: hands language and country versions to `hreflang`.
- Sources: added Google's multi-regional sites guide and the IANA Language Subtag Registry, and re-read the localized versions, canonical, and sitemap pages.

## 0.3.7 - 2026-12-01
- `ai-crawler-access`: `OAI-AdsBot` is now in the bot list with OpenAI's published IP ranges, so `robots_ai.py`, `fetch_ranges.py`, and `ai_bot_logs.py` all recognize it. A new `ads` purpose marks it.

## 0.3.6 - 2026-12-01
- Re-read the 12 cited sources that changed since 2026-11-30 and stored their new fingerprints.
- `brand-facts`: OpenAI now says claiming a ChatGPT business profile "doesn't guarantee increased visibility", a weaker claim than the skill gave it; the skill quotes the new wording and adds that ads don't influence answers.
- `search-program`: explains llms.txt v2.1 (Lighthouse checks for the file, AI labs publish one for their developer docs) without treating it as a search signal.
- `ai-crawler-access`: adds OpenAI's new `OAI-AdsBot`.
- Google moved its ranking systems and core updates pages under `/search/docs/ranking/`; the registry follows.

## 0.3.5 - 2026-12-01
- `reference/corrections.md` no longer treats Google as the judge of AI answers in general. I removed the entries on structured data and llms.txt for AI (only Google had spoken, and Bing says structured data may help Copilot grounding), folded the passage length claim into the GEO paper entry, and added Bing's guidelines on word count, titles, and JavaScript.
- Footnotes now give one entry per project, with that project's last update date and links to every cited line at its latest commit.

## 0.3.4 - 2026-12-01
- Removed the "What this does, in plain English" heading from the top of the README, the reference page, and the corrections page; the intro now sits right under the title. The validator flags headings that describe themselves instead of naming the content.

## 0.3.3 - 2026-12-01
- New `reference/corrections.md`: common SEO and AI search misconceptions I ran into while researching other projects (word count floors, passage lengths, GEO lift numbers, title length rules, structured data and llms.txt for AI, training versus search bots, Google-Extended, JavaScript, crawl budget, and routine disavow), each with what the official documentation says, a citation, and what my skills do instead. Footnotes point to the exact lines in each project at the version I read.

## 0.3.2 - 2026-12-01
- Every skill now has a "Where the ideas came from" section that credits, in plain words, the people whose projects gave me an idea, and says I wrote the skill from scratch from the official documentation. The validator checks that each project in `metadata.provenance` is linked there.
- The reference page lists "Core ideas I like" for each project instead of what was taken, drops the "Where it shows up" column, and has an "On my list to look at" table.
- README, NOTICE, and the reference page now speak in first person, and the README explains why the skills are built the way they are.
- `ai-crawler-access` rewords its JavaScript line and says a spoofed test comes from your IP.
- README section renamed "How I built these skills" and rewritten in active voice.

## 0.3.1 - 2026-12-01
- The validator now flags stock phrases that make text sound machine-written, in any markdown file, so the docs keep sounding like a person wrote them. The list is `AI_PHRASES` in `tools/validate_skills.py`.
- New `reference/` page: other people's SEO skills, including the ones we learned from and Ian Nuttall's SEO Skill, SEO tools an assistant can drive (OpenSEO, Graphed AI SEO Tool), the standards and formats the skills follow, and the research behind them.
- The README now opens with a map of the repo, and the tool add-ons section lists a planned Semrush add-on with its placeholder repo.
- README wording made plainer: the repeated "In short:" label at the top of each section is gone, and the sentence stays.

## 0.3.0 - 2026-12-01
- Repo, plugin, and marketplace renamed from `aeo-seo` to `ai-seo`. GitHub redirects the old URL. If you installed the plugin, reinstall it: `/plugin marketplace add bisoneer/ai-seo` then `/plugin install ai-seo@ai-seo` in Claude Code, or `hermes plugins install bisoneer/ai-seo`. Skill names are unchanged.

## 0.2.17 - 2026-12-01
Google's 2026-12-01 Search Console and AI search announcements (checked against Google's blog and help pages, prompted by a Marie Haynes post).
- `search-console` 0.2.5: the Generative AI performance report now has clicks and CTR, not only impressions. The Insights report's new Generative AI features card shows query groups with an impression share band; the skill now reads it and treats a core topic in a low band, or missing, as a lead. Asks about platform properties (YouTube, Instagram, TikTok, X) and property groups.
- `search-program` 0.2.8: AI clicks are reported as part of Web traffic; impressions and impression share as visibility. The earned-mentions playbook gains a section on video and social platforms, Google's new Favorites (formerly Preferred Sources), and the Search profile, and measures impression share for target query groups.
- `ai-answer-audit` 0.2.8: uses Insights query groups and impression share to choose and check prompts.
- Sources: added `g-blog-ai-search-conversation`, `g-blog-genai-insights`, `g-gsc-insights`, `g-gsc-platform-properties`, `g-favorites`; re-read `g-gsc-genai-report` and `g-ai-optimization-guide`.

## 0.2.16 - 2026-12-01
- `technical-audit` 0.2.6: `page_drift.py compare` reports a baseline URL that wasn't in this run as info ("not checked this run"), not critical. Checking a few pages against a full baseline flagged every other page as critical, though a broken page already shows up as a status change.

## 0.2.15 - 2026-12-01
Ideas from AgriciDaniel/claude-seo (MIT), rebuilt as stdlib scripts from Microsoft's and Google's API documentation; see NOTICE.md.
- `search-console` 0.2.4: new `bing_wmt.py` reads Bing Webmaster Tools with an API key in `BING_WEBMASTER_API_KEY`: sites, daily traffic, queries and pages (summed over `--since`, position weighted by impressions, `--striking`), queries for one page and pages for one query, URL info for money pages, crawl stats, crawl issues, and inbound link counts. Read-only calls only, and the key is never printed.
- `technical-audit` 0.2.5:
  - New `crux_vitals.py` reads real-user Core Web Vitals from the CrUX API with a key in `CRUX_API_KEY`. `current` rates LCP, INP, and CLS at the 75th percentile against Google's thresholds, with the good, middle, and poor shares. `history` gives up to 40 weekly periods; `--fix-date` compares periods before and after a fix and leaves out the ones that overlap it.
  - New `page_drift.py` snapshots each money page's status, final URL, canonical, robots, title, description, H1, JSON-LD types, word count, and internal links, then compares later snapshots and grades each change critical, high, medium, or info. `compare` exits 1 on anything critical.
  - New Baseline step; the Performance step uses `crux_vitals.py`.
- `search-program` 0.2.7: the weekly money-page check runs `page_drift.py compare`.
- Sources: added `bing-wmt-api-access`, `bing-wmt-api-methods`, `crux-api`, `crux-history-api`.

## 0.2.14 - 2026-11-30
Ideas from graphed-inc/marketing-skills `skills/ai-search` (MIT), rebuilt as scripts; see NOTICE.md.
- `ai-answer-audit` 0.2.7:
  - `citation_census.py` counts `fan_out` (the searches engines ran before answering, from answer lines carrying `fan_out_queries`) and lists `own_cited`; `--own-urls FILE` writes the own pages AI cites for `url_check.py`.
  - `score_answers.py --prompt-ids` scores only the prompts a fix targets; `--baseline before.json` adds `change` with before and after rates and notes on anything that makes the runs unlike.
  - New steps: dead cited pages, fan-out searches to `query-research`, and before and after a fix. Competitors are businesses, not marketplaces or review sites.
- `technical-audit` 0.2.4: `url_check.py` flags `REDIRECT_TO_HOME` (an inner page redirected to the homepage), which Google may treat as a soft 404 [S:g-site-move].
- `query-research` 0.2.2: takes fan-out searches as seed questions.
- Pairs with dataforseo-agent-skills 0.4.4, whose `answers` now keeps `fan_out_queries`.

## 0.2.13 - 2026-11-30
- `technical-audit` 0.2.3: `nojs_parity.py` accepts a saved rendered HTML file as well as innerText, and `--must` can be repeated. Both were silent traps: a rendered HTML file inflated the word count into a false FAIL, and a repeated `--must` kept only the last phrase.
- `tools/check_sources.py`: fingerprints ignore digit runs of 15 or more (Google Help Center prints a per-request token in the page text, which flagged five sources as CHANGED on every run).
- Every script that fetches web pages decodes gzip that a server sends without being asked. One schema.org server does this, which made its page read as garbage on alternate fetches and flagged it as CHANGED.
- `sources/registry.json`: first stored baseline (page dates and fingerprints), so the weekly check reports real changes instead of NEW.

## 0.2.12 - 2026-11-30
- `search-program` 0.2.6: new `google_updates.py` reads Google's Search Status Dashboard and Search Central blog feeds. `recent` lists what changed this week; `window` lists every update or outage overlapping a traffic change. New Google updates section, weekly cadence for updates and the source check, and Google's guidance to wait a full week after a core update completes before comparing.
- `search-console` 0.2.3: `gsc_query.py` adds `--branded`, `--countries`, `--devices`, and `--type` (including `webMultimodal`), from the Search Analytics API update of 2026-11-16.
- Sources: added `g-core-updates` and `g-search-central-blog`.

## 0.2.11 - 2026-11-30
- `ai-answer-audit` 0.2.6: new `prompt_matrix.py` (`expand` writes one prompts file per country with every prompt in each persona's words, refusing persona text that names the brand; `estimate` gives calls and cost before spending). `score_answers.py` and `citation_census.py` take several prompts files and report `by_region` and `by_persona`. `paste_pack.py` warns when a pack is for another country. New template `variants.template.json` and a Countries and personas step.
- Pairs with `dataforseo-agent-skills` 0.4.2, which records the country on every answer.

## 0.2.10 - 2026-11-30
- `ai-answer-audit` 0.2.5: new `citation_census.py` (cited domains by kind, third-party pages that leave the brand out, Reddit and YouTube pages, own pages cited without a recommendation, and the pages cited by answers that repeat a stale fact). `score_answers.py` adds `average_position` from the recommendation order. New Citations step routes each list to its owner.
- `search-program` 0.2.5: `references/earned-mentions.md` gains "Getting onto the lists AI quotes": target sorting, the ask, link rules from Google's link spam policy, correction requests, review sites, threads and videos, follow-ups, measurement.
- `content-opportunities` 0.2.2: rules for honest comparison and alternatives pages. Source: Google's "Write high quality reviews".
- Source: `g-quality-reviews`.

## 0.2.9 - 2026-11-30
- `brand-facts` 0.2.3: claim and maintain the ChatGPT business profile in Business Hub (verification methods, agency access, claiming does not change visibility). Source: OpenAI Help Center article 20001635.
- `search-program` 0.2.4: monthly ChatGPT Business Hub insights (mentions, website clicks, discovery topics) reported beside the answer audit; OpenAI's mention definition differs; blank is not zero. Retired Google systems (Panda, Penguin, helpful content) and bought links added to pitfalls. Report template gains a Business Hub table.
- `ai-answer-audit` 0.2.4: Business Hub counts noted as a separate first-party measurement.
- Sources: `oai-business-hub`, `g-ranking-systems`.

## 0.2.8 - 2026-11-30
- README opens with a plain-English section: what the project does, who it is for, what you need, and what each skill does in everyday words. Each technical section starts with a one-line summary. Every `SKILL.md` has an "In plain terms" line under its title.

## 0.2.7 - 2026-11-30
- `search-program` new section, AI referral traffic: Google Analytics' default `AI Assistant` channel (medium `ai-assistant`; AI Overviews and AI Mode excluded and counted as Organic Search), reporting AI Assistant sessions and key events by landing page, `(direct) / (none)` as the reason the channel is a floor, a "how did you hear about us" option, server log fallback, and a warning not to copy Google's broad example regex for custom channel groups.
- No referral script: GA4 classifies AI assistants itself, and `ai_bot_logs.py` already covers logs. ChatGPT's `utm_source` tagging is left out because OpenAI's documentation for it could not be found.
- Sources: Google Analytics default channel group, custom channel groups, and (direct) / (none) help pages. Idea credit: wespreadjam/openaeo.

## 0.2.6 - 2026-11-30
- `ai-crawler-access`: `Google-Extended` corrected. Per Google it controls training and grounding outside Search (Gemini apps, Gemini API on Vertex AI), not training alone, so blocking it also drops a site from Gemini app grounding. It still has no effect on Search, AI Overviews, or AI Mode. The bot registry note matches.
- `ai-crawler-access` `robots_ai.py` takes `--site` and `--robots-file` more than once and reports each host, because robots.txt applies per host, protocol, and port. One host keeps the old output. Two new tests.
- `ai-answer-audit` `score_answers.py`: branded prompts (tagged `brand` or naming the brand) are kept out of a new `headline`; `by_intent` shows the category vs problem gap; warnings for discovery prompts that name the brand. Optional `recommended_brands` per answer gives `open_ground`, `share_of_voice`, `first_place`, and `untracked_competitors`. Brand mentions next to a `not_us` marker are not counted. `--compare` puts app and API answers side by side. Old answers files score as before. Six new tests.
- `ai-answer-audit` new `paste_pack.py`: prints a paste pack of prompts for the consumer apps and turns saved answers into `answers.jsonl` lines. Two new tests.
- `ai-answer-audit` procedure: clean sampling (a fresh process from an empty folder; subagent runs labeled as possibly contaminated), a 5-prompt app vs API check, buyer-word `problem` prompts, and how to act on open ground and untracked competitors.
- Idea credit: wespreadjam/openaeo (NOTICE.md).

## 0.2.5 - 2026-11-29
- README: new "How these skills are built" section (citations and the source registry, change checks, folklore and spam policy handling, skill structure, script and CI rules, idea credits).
- `page-review`: the folklore pitfall now cites Google's statement that there is no ideal page length or need to chunk content.

## 0.2.4 - 2026-11-29
- `ai-crawler-access` `robots_ai.py` reports Cloudflare's managed robots.txt block (`cloudflare.blocked_in_block`, and `cloudflare_block` per agent), so blocks added at the CDN are fixed in the Cloudflare dashboard rather than the origin file. It also parses `Content-Signal` lines, including path-scoped ones, and flags keys outside the published set. Three new tests.
- Source: Cloudflare's managed robots.txt documentation. Idea credit: zubair-trabzada/geo-seo-claude (NOTICE.md).

## 0.2.3 - 2026-11-29
- Search Console's Generative AI performance report (AI Overviews and AI Mode impressions by page, country, date, and device; UI and export only) replaces the old "no separate AI filter" note in `search-console`, `search-program`, and `ai-answer-audit`.
- New check in `technical-audit`, `ai-crawler-access`, and `search-program`: the Search Console setting Settings > Search generative AI (include, exclude, or inherit). An exclude removes a site from Google's AI features.
- `search-program` lists what Google says to skip for its AI features (llms.txt, chunking, rewriting for AI, inauthentic mentions, overfocusing on structured data) and the fan-out page warning; `page-review` adds Google's non-commodity content framing.
- Sources: Google's AI features optimization guide, attribution and factuality page, Generative AI performance report, and Search generative AI control.

## 0.2.2 - 2026-11-28
- Tool repos and plugins renamed to `screaming-frog-agent-skills`, `ahrefs-agent-skills`, `profound-agent-skills`, and `dataforseo-agent-skills`; README links and marketplace entries updated.

## 0.2.1 - 2026-11-28
- Tool repos renamed to `bisoneer/screaming-frog`, `bisoneer/ahrefs`, `bisoneer/profound`, and `bisoneer/dataforseo`; README links and marketplace entries updated.

## 0.2.0 - 2026-11-28
- Packaged as a portable plugin: root `plugin.json` (Agent Plugins 1.0.0) for Hermes Agent, Cursor, and other Agent Plugins clients, plus `.claude-plugin/plugin.json` for Claude Code.
- Skills moved to `skills/<name>/`, because plugin loaders read only immediate children of `skills/`.
- Frontmatter follows the Agent Skills spec: `author` and `version` moved under `metadata`, `compatibility` added, block-style YAML only, and `metadata` values are plain strings (tags, related skills, and provenance included), so strict loaders such as `skills-ref` and Hermes Agent's plugin loader accept every skill.
- Skill text no longer names one agent's tools; it describes the action (run in a shell, read in a real browser).
- Validator checks the plugin manifests, flat skill layout, spec fields, and agent-specific tool names.
- Install docs cover Claude Code, Codex, Cursor, Hermes Agent, and any agent that reads `SKILL.md`.
- Claude Code marketplace `.claude-plugin/marketplace.json` lists aeo-seo and the four tool plugins.

## 0.1.0 - 2026-11-28
- First release: 11 skills under `skills/seo-aeo/` (now `skills/`), source registry, source checker, validator.
- Validator finds skills in every `skills/<category>/` folder and rejects duplicate skill names.
- Tool skills for Screaming Frog, Ahrefs, Profound, and DataForSEO live in their own repos and are named in `related_skills`.
- Sources checked 2026-11-28.
