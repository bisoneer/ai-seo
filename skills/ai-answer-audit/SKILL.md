---
name: ai-answer-audit
description: "Use when checking what AI says about a brand. Score it."
license: MIT
compatibility: Python 3 (standard library) for the script; a real browser or AI vendor API keys to sample answers.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.1
  tags: aeo, ai-visibility, chatgpt, perplexity, claude, gemini, grok, ai-overviews, citations
  related_skills: search-program, brand-facts, ai-crawler-access, query-research, dataforseo, profound
  provenance: coreyhaines31/marketingskills:skills/ai-seo/SKILL.md (the retrieved, cited, mentioned, recommended visibility ladder); nowork-studio/notfair-plugin:skills/geo-optimizer/SKILL.md (idea of tracking a fixed prompt set across AI engines)
---

# AI Answer Audit

Samples what AI answer engines say for a fixed set of buyer prompts and scores mentions, own-domain citations, recommendations, competitors, and wrong facts. Results are sampled observations with prompts, engines, methods, and dates attached. They vary run to run and are never reported as a rank.

## When to Use
- "Does ChatGPT recommend us?", "AI visibility report", "what does Perplexity cite for our category?"
- Monthly per `search-program`; after a fix from `brand-facts` or `ai-crawler-access`

Don't use for: crawler access (`ai-crawler-access`), fixing facts (`brand-facts`).

## Inputs
- `aeo/brand-facts.json` (verified) from `brand-facts`.
- `aeo/prompts.json`: copy `templates/prompts.template.json`; fill from `query-research`. 8 to 30 prompts across category, problem, comparison, alternative, pricing, brand, integration, trust. Version it (`"version": "YYYY-MM"`); never edit a version after sampling starts.
- `aeo/answers.jsonl`: one line per captured answer, shape in `templates/answers.template.jsonl`. Optional `"recommended": true|false` is a human judgment.

## Methods (record one per answer)
- `browser`: the consumer app, logged out or a clean profile, in a real browser. Closest to what buyers see. Captures text and cited links.
- `api`: vendor APIs with web search enabled: OpenAI's web search tool [S:oai-web-search-tool], Anthropic's web search tool [S:anthropic-web-search-tool], xAI's web search tool for Grok, which returns citations [S:xai-web-search] [S:xai-citations]. API answers differ from the consumer apps; never mix methods in one rate.
- `api` through DataForSEO: `dataforseo` samples ChatGPT, Claude, Gemini, and Perplexity at volume and converts the answers to this file's format with engine `<engine>-api`. Vendor panels such as `profound` or Ahrefs Brand Radar are separate measurements; report them beside these rates, never inside them.
- Google AI Overviews and AI Mode: capture in a browser. Their traffic is inside GSC "Web" totals [S:g-ai-features], and their impressions by page are in the Generative AI performance report [S:g-gsc-genai-report]. That report has no queries, so the prompts and the answer text still come from the SERP. Google picks links from ranked results plus related "fan-out" searches, then links pages that corroborate the answer [S:g-gen-ai-attribution].
- ChatGPT search shows sources and links when it searches the web [S:oai-chatgpt-search].

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

`python3 $S/score_answers.py --answers aeo/answers.jsonl --facts aeo/brand-facts.json --prompts aeo/prompts.json --export-texts aeo/facts/captured/answers`

Output per prompt and engine: `mention_rate`, `own_citation_rate`, `recommendation_rate` (`not judged` when no human judgment was recorded), competitors named, cited domains; plus totals per engine.

## Procedure
1. **Prompts.** Done when `aeo/prompts.json` has ids, intents, and a version.
2. **Sample.** For each prompt, each engine, 3 runs, fresh session each run. Save verbatim text and every cited URL. Done when `answers.jsonl` has `prompts x engines x 3` lines, each with `method` and `captured_on`.
3. **Judge.** For each answer, set `recommended` true only when the answer names the brand as a suggested choice, not just mentions it.
4. **Score.** Run `score_answers.py`. Done when the JSON exists and every rate is `k/n`.
5. **Wrong facts.** Run `brand-facts` `facts_drift.py --text-dir aeo/facts/captured/answers`. Each STALE answer points at a stale source; find it among the cited URLs.
6. **Ladder.** Report each prompt cluster on the ladder: retrieved (from `ai-crawler-access` logs), cited, mentioned, recommended. The lowest broken rung is the work: not retrieved = access or indexing; retrieved but not cited = page content and citability (`page-review`); cited but not recommended = third-party mentions, reviews, and comparisons (`search-program` earned mentions).
7. **Compare** only with the same prompt version, engines, method, and run count.

## Pitfalls
- 3 runs is a small sample. Report `k/n`, never percentages alone, and don't call a change from 1/3 to 2/3 a trend.
- Personalization, location, and logged-in history change answers. Record how each run was made.
- Prompt-tracking tool scores are vendor estimates with unknown prompts. Treat them as direction only.
- Never fabricate an answer or fill a missing run. A blocked engine is reported as blocked.

## Verification
- `cd $S && pytest -q` passes.
- The report table rows match `score_answers.py` output exactly.

## Sources
- [S:oai-web-search-tool] [S:anthropic-web-search-tool] [S:xai-web-search] [S:xai-citations] [S:g-ai-features] [S:oai-chatgpt-search] [S:g-gsc-genai-report] [S:g-gen-ai-attribution]
