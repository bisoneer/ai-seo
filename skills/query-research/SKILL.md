---
name: query-research
description: "Use when choosing queries or buyer questions to target."
license: MIT
compatibility: Python 3 (standard library) for the script; web access.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.3
  tags: seo, aeo, keyword-research, buyer-questions, autocomplete, intent, competitors
  related_skills: search-program, search-console, content-opportunities, site-structure, ai-answer-audit, ahrefs, dataforseo
  provenance: nowork-studio/notfair-plugin:skills/keyword-research/SKILL.md (idea of clustering queries by intent and mapping clusters to pages); nowork-studio/notfair-plugin:skills/competitor-pages/SKILL.md (idea of a competitor page gap check for a target query)
---

# Query Research

**In plain terms:** Finds the questions your customers actually ask, from your own search data and your sales and support notes, and matches each one to the page that should answer it.

Finds the queries and buyer questions worth targeting, with demand evidence, intent, and the page each one maps to. Evidence comes first-party first (GSC, sales and support notes), then public autocomplete, then third-party tools labeled as estimates.

## When to Use
- "Keyword research", "what questions do buyers ask", "what prompts should we track in AI answers"
- `content-opportunities` or `ai-answer-audit` shows a gap with no page to fix

Don't use for: improving pages that already rank (`content-opportunities`, `page-review`).

## Inputs
- 3 to 10 seed terms: category, product, problem, competitor names.
- GSC Queries export (CSV from the Performance report) or `search-console` JSON.
- Sales call notes, support tickets, or chat logs as plain text, if the client has them. Strip personal data first.
- `fan_out` from `ai-answer-audit` `aeo/census.json`, if answers were captured through DataForSEO: the searches AI engines ran before answering the client's prompts. Treat them like seed questions: map each frequent one to an existing page or a gap. They are what the engine looked up, not buyer demand; never build a page per fan-out search.

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

`python3 $S/question_mine.py --seeds "crm for agencies" "acme" --gsc-csv Queries.csv --text-file notes.txt > seo/questions.csv`

Output columns: `question,intent,source,seed,impressions`. Autocomplete sources are Google and Bing public suggest endpoints; they show that demand exists and rough relative popularity, not search volume.

## Procedure
1. **Mine.** Run `question_mine.py`. Done when `seo/questions.csv` has rows from at least two sources.
2. **Read the traps.** Seeds whose suggestions are dominated by jobs, salary, certification, free, or another vendor's product have the wrong intent. A client's own coined term returning zero suggestions is a finding: nobody searches for it.
3. **Intent per cluster.** Group rows into clusters of one intent each (know, compare, buy, do, go). Check the live SERP for the head query of each cluster in a browser. Done when each cluster names the format that ranks.
4. **Map to pages.** One primary page per cluster. Existing page: name it. No page: mark "new" with the reason. Two pages for one cluster: that is cannibalization; send to `content-opportunities`.
5. **Competitor gap (optional).** For a cluster the client must win, list the top 3 ranking pages and what they cover that the client page doesn't. Use what you saw on the SERP, not tool guesses.
6. **AI prompt set.** Turn the top buyer questions into prompts for `ai-answer-audit` (category, problem, comparison, alternative, pricing, brand, integration, trust). Done when each prompt has an id and intent.
7. **Volumes.** If the user has a third-party tool, add its volume as `est_volume` and label it an estimate. Never invent volumes.

## Pitfalls
- Autocomplete is a demand signal, not volume. Say that in every deliverable.
- GSC queries show only what the site already ranks for; it can't show demand the site misses.
- Don't build one page per keyword variant. Scaled near-duplicate pages are a spam policy risk [S:g-spam-policies].
- Search endpoints block bursty traffic: the script pauses between calls. Don't parallelize it.

## Verification
- `cd $S && pytest -q` passes.
- Every cluster in the deliverable has evidence (source column), intent, SERP format, and a mapped page.

## Where the ideas came from

The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me two ideas: group searches by what the person wants and match each group to one page, and check a competitor's page against yours for a single search.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-helpful-content] [S:g-spam-policies] [S:g-seo-starter]
