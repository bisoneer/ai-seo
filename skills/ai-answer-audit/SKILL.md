---
name: ai-answer-audit
description: "Use when checking what AI says about a brand. Score it."
license: MIT
compatibility: Python 3 (standard library) for the script; a real browser or AI vendor API keys to sample answers.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.9
  tags: aeo, ai-visibility, chatgpt, perplexity, claude, gemini, grok, ai-overviews, citations
  related_skills: search-program, brand-facts, ai-crawler-access, query-research, dataforseo, profound
  provenance: coreyhaines31/marketingskills:skills/ai-seo/SKILL.md (the retrieved, cited, mentioned, recommended visibility ladder); nowork-studio/notfair-plugin:skills/geo-optimizer/SKILL.md (idea of tracking a fixed prompt set across AI engines); wespreadjam/openaeo:skills/openaeo/SKILL.md (sampling from a clean folder, app vs API spot checks, buyer-word prompts, open ground, untracked competitors, same-name confusion, paste pack); graphed-inc/marketing-skills:skills/ai-search/SKILL.md (fan-out query counts, dead cited pages, before and after a fix, competitors as businesses only, ideas only with no code or text used)
---

# AI Answer Audit

**In plain terms:** Asks ChatGPT, Gemini, Perplexity, Claude, and Google's AI the questions your buyers ask, saves the answers, and scores how often you are mentioned, linked to, and actually recommended compared with competitors. It also lists the websites those answers rely on, so you know which articles, review sites, and Reddit threads to get onto, and can show how answers change from country to country and for different kinds of buyers. After a fix, it re-asks the same questions and shows what changed, and it finds pages AI still sends people to that no longer exist.

Samples what AI answer engines say for a fixed set of buyer prompts and scores mentions, own-domain citations, recommendations, competitors, and wrong facts. Results are sampled observations with prompts, engines, methods, and dates attached. They vary run to run and are never reported as a rank.

## When to Use
- "Does ChatGPT recommend us?", "AI visibility report", "what does Perplexity cite for our category?"
- Monthly per `search-program`; after a fix from `brand-facts` or `ai-crawler-access`

Don't use for: crawler access (`ai-crawler-access`), fixing facts (`brand-facts`).

## Inputs
- `aeo/brand-facts.json` (verified) from `brand-facts`.
- `aeo/prompts.json`: copy `templates/prompts.template.json`; fill from `query-research`. 8 to 30 prompts across category, problem, comparison, alternative, pricing, brand, integration, trust. Version it (`"version": "YYYY-MM"`); never edit a version after sampling starts.
  - `category` prompts use the words of buyers who already know the category ("best email API for startups"). `problem` prompts describe the pain in the buyer's own words with no product or category words ("my password reset emails land in spam"). Write both for the same need: a brand that shows up for one and not the other has a vocabulary gap, often the main finding.
  - Discovery prompts never name the brand. A prompt tagged `brand`, or any prompt whose text names the brand, is scored as branded and kept out of the headline; the scorer warns when a discovery prompt names it.
- `aeo/variants.json` (optional): copy `templates/variants.template.json`. Personas are a sentence put before each prompt; put role, budget, team size, and use case there, never the brand. Regions are the countries to test, as two-letter codes.
- `aeo/answers.jsonl`: one line per captured answer, shape in `templates/answers.template.jsonl`. Optional human judgments: `"recommended": true|false`, or better, `"recommended_brands": [...]`, every brand the answer presents as a good choice in its order (`[]` when it recommends no vendor). `recommended_brands` also sets `recommended`.
- `competitors` in `brand-facts.json` are businesses a buyer could choose instead of the client. Marketplaces, review sites, and directories (G2, Capterra, Amazon, Yelp) are where buyers compare vendors, not rivals: keep them out of `competitors`; the census reports them as cited sources.
- `not_us` in `brand-facts.json`: other companies sharing the brand's name, with words only they use. Brand mentions in a sentence holding one of those markers are not counted.

## Methods (record one per answer)
- `browser`: the consumer app, logged out or a clean profile, in a real browser. Closest to what buyers see. Captures text and cited links.
- Every run starts clean: a new chat, logged out or a clean profile, memory and custom instructions off. When an agent samples a model it runs as a fresh process from an empty temporary folder with no project instructions, memory, or brand files loaded (in Claude Code: `claude -p` from a `mktemp -d` folder). A subagent of the working session inherits its instructions and memory and can name the brand; record those runs as `method: agent-subagent` and report them apart as possibly contaminated.
- Paste pack, for no API budget (records method `browser`). `paste_pack.py pack` prints every prompt ready to paste into each app; save each answer with its sources as `aeo/pasted/<engine>/<prompt_id>.md` (`<prompt_id>__2.md` for run 2), then `paste_pack.py collect` writes the `answers.jsonl` lines.
- `api`: vendor APIs with web search enabled: OpenAI's web search tool [S:oai-web-search-tool], Anthropic's web search tool [S:anthropic-web-search-tool], xAI's web search tool for Grok, which returns citations [S:xai-web-search] [S:xai-citations]. API answers differ from the consumer apps; never mix methods in one rate.
- `api` through DataForSEO: `dataforseo` samples ChatGPT, Claude, Gemini, and Perplexity at volume and converts the answers to this file's format with engine `<engine>-api`. Vendor panels such as `profound` or Ahrefs Brand Radar are separate measurements; report them beside these rates, never inside them.
- Google AI Overviews and AI Mode: capture in a browser. Their traffic is inside GSC "Web" totals [S:g-ai-features], and their clicks and impressions by page are in the Generative AI performance report [S:g-gsc-genai-report]. The Insights report adds query groups with an impression share band, which is Google's own measure of how often AI answers on a topic link the site [S:g-blog-genai-insights]. Use those groups to choose and check prompts. Neither shows single queries or answer text, so the prompts and answers still come from the SERP. Google picks links from ranked results plus related "fan-out" searches, then links pages that corroborate the answer [S:g-gen-ai-attribution].
- ChatGPT search shows sources and links when it searches the web [S:oai-chatgpt-search].
- ChatGPT Business Hub: once the business profile is claimed, OpenAI reports its own mention and website click counts. For an online business its mention means ChatGPT referenced the website, not just the name [S:oai-business-hub]. It is first-party data with a different definition: report it beside these rates (`search-program`), never inside them.

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

| Command | Does |
|---|---|
| `python3 $S/score_answers.py --answers aeo/answers.jsonl --facts aeo/brand-facts.json --prompts aeo/prompts.json --export-texts aeo/facts/captured/answers` | Scores every answer |
| `python3 $S/score_answers.py ... --compare chatgpt chatgpt-api` | Adds `compare`: per prompt, the brands each engine label named and whether they differ |
| `python3 $S/citation_census.py --answers aeo/answers.jsonl --facts aeo/brand-facts.json --prompts aeo/prompts.json > aeo/census.json` | Which sites the answers cite, which cited pages leave the brand out, and where wrong facts came from |
| `python3 $S/citation_census.py ... --own-urls aeo/own-cited.txt > aeo/census.json` | Also writes every own page the answers cite, for `technical-audit` `url_check.py --url-file aeo/own-cited.txt` |
| `python3 $S/score_answers.py --answers aeo/answers.jsonl --facts aeo/brand-facts.json --prompts aeo/prompts.json --prompt-ids c3 c7 > aeo/fixes/YYYY-MM-DD-name.before.json` | Baseline for the prompts one fix targets, saved before the fix ships |
| `python3 $S/score_answers.py ... --prompt-ids c3 c7 --baseline aeo/fixes/YYYY-MM-DD-name.before.json` | Re-score the same prompts after; adds `change` with before and after rates and notes on anything unlike |
| `python3 $S/prompt_matrix.py expand --prompts aeo/prompts.json --variants aeo/variants.json --out-dir aeo/matrix` | One prompts file per country, every prompt in every persona's words |
| `python3 $S/prompt_matrix.py estimate --prompts aeo/matrix/prompts.*.json --engines 4 --runs 3 --cost-per-call 0.01` | Calls and cost per run and per month, before spending (`--raw` takes the real cost from an earlier DataForSEO run) |
| `python3 $S/paste_pack.py pack --prompts aeo/prompts.json --engines chatgpt gemini perplexity copilot > aeo/paste-pack.md` | Prompts ready to paste, discovery first |
| `python3 $S/paste_pack.py collect --dir aeo/pasted --captured-on YYYY-MM-DD >> aeo/answers.jsonl` | Saved answers to `answers.jsonl` lines; every URL in a file becomes a cited URL |

Score output:
- `headline`: discovery prompts only (branded prompts excluded): `mention_rate`, `own_citation_rate`, `recommendation_rate`.
- `by_intent`: the same rates per intent, so category vs problem shows the vocabulary gap.
- `by_region` and `by_persona` (discovery prompts only), when the prompts came from `prompt_matrix.py`. Pass every country's file to `--prompts` at once.
- `recommendations` (from `recommended_brands`, discovery prompts only): `open_ground` (answers that recommend no vendor), `share_of_voice` (each brand's share of all recommendations), `first_place`, `average_position` (each brand's average place in the recommendation order, 1 = first, with the number of answers), and `untracked_competitors` (brands recommended in 2 or more answers that aren't in `competitors`).
- Census output (`citation_census.py`, discovery prompts only unless `--all-prompts`): `domains` (every cited site, how many answers cite it, and a kind: own, community, video, reviews, code, reference, social, blog-platform, or other; label others with `--kind DOMAIN=list`), `outreach` (third-party pages cited in 2 or more answers that never mention the brand), `community` (Reddit, YouTube, Quora, and similar pages), `own_not_recommended` (own pages cited in answers that don't recommend the brand), `own_cited` (every own page cited, branded prompts included), `fan_out` (the searches engines ran before answering, when answer lines carry `fan_out_queries`; DataForSEO responses do), and `wrong_fact_sources` (answers repeating a `stale` value from `brand-facts.json`, branded prompts included, with the pages each one cited).
- `cells`: per prompt and engine, with `branded`, `open_ground`, competitors, `brands_named`, and cited domains. `by_engine` totals. `warnings` for discovery prompts that name the brand.

## Procedure
1. **Prompts.** Done when `aeo/prompts.json` has ids, intents, and a version.
2. **Sample.** For each prompt, each engine, 3 runs, clean session each run (see Methods). Save verbatim text and every cited URL. Done when `answers.jsonl` has `prompts x engines x 3` lines, each with `method` and `captured_on`.
3. **Countries and personas (optional).** Answers change with the searcher's country and with how the question is put. Start small: 5 to 10 discovery prompts, 2 or 3 personas, and every country the client sells in. Run `prompt_matrix.py expand`, then `estimate`, and agree the cost before sampling. Sample each country's file with `dataforseo` `dfs_api.py llm --country <code>`, which sets the country the engine searches from (ChatGPT, Claude, and Perplexity Sonar models; Gemini's endpoint has no country setting, so its answers can't be split by country this way). A browser run shows the answer for the sampler's own location, so for another country use the API or someone who is there; never label a run with a country it wasn't run from. Done when `by_region` and `by_persona` exist and the report says whether they differ. Expand to the full prompt set only for the countries and personas that differ.
4. **App vs API check.** When the bulk of sampling runs through an API, also run 5 discovery prompts in the consumer app and label the engines apart (`chatgpt` and `chatgpt-api`). Run `--compare`. Done when the report states how many of the 5 differ; if most differ, the API rates describe the API, not what buyers see.
5. **Judge.** For each answer, fill `recommended_brands` with every brand presented as a good choice, in order, or `[]`. A brand only mentioned, or mentioned to be dismissed, is not recommended. Done when every discovery answer has the field.
6. **Score.** Run `score_answers.py`. Done when the JSON exists, every rate is `k/n`, and `warnings` is empty or each warning is resolved (rewrite the prompt in the next version, or retag it `brand`).
7. **Read it.** Open ground prompts, where the answer recommends no vendor, have no incumbent to displace. Target them first with a page or third-party mention that answers the prompt directly, then re-sample to see whether anything moved. Add each `untracked_competitors` brand to `competitors` in `brand-facts.json` for the next version. A gap between `category` and `problem` rates goes to `query-research` and `page-review`: the site needs pages in the buyer's own words.
8. **Citations.** Run `citation_census.py`. Done when the report names the 5 domains cited most, by kind, and these lists have an owner:
   - `outreach` pages go to `search-program` `references/earned-mentions.md` (getting onto the lists AI quotes).
   - `community` threads and videos: the client answers there as a named employee, or makes the missing video (same reference).
   - `own_not_recommended` pages go to `page-review`: the engine read the page and still recommended someone else, so compare it with the competitor pages cited for the same prompts and note what they state that this page doesn't (prices, limits, who it is for, evidence).
   - For the competitor or third-party pages cited most, run `page-review` on them next to the client's matching page. That is the evidence for "why AI trusts their pages over ours". Report what they have, never a guess about the model.
   - `fan_out` searches go to `query-research`: map each frequent one to the page that should answer it, and note the ones no page answers. They show what the engine looked up, not what buyers typed. Cover them in existing pages or one page per real buyer need; pages made for each fan-out search mainly to manipulate rankings or AI answers break Google's scaled content abuse policy [S:g-ai-optimization-guide].
   - Dead cited pages: run `technical-audit` `url_check.py` on `aeo/own-cited.txt`. Every DEAD or REDIRECT_TO_HOME page AI cites sends that reader nowhere useful; 301 each to its closest live replacement. Done when every flagged URL has a target or a reason.
9. **Wrong facts.** Run `brand-facts` `facts_drift.py --text-dir aeo/facts/captured/answers`. Each STALE answer points at a stale source: `wrong_fact_sources.cited_by_wrong_answers` lists the pages those answers cited, most frequent first. An own page there is fixed first; a third-party page goes to `brand-facts` step 3 for a correction request.
10. **Ladder.** Report each prompt cluster on the ladder: retrieved (from `ai-crawler-access` logs), cited, mentioned, recommended. The lowest broken rung is the work: not retrieved = access or indexing; retrieved but not cited = page content and citability (`page-review`); cited but not recommended = third-party mentions, reviews, and comparisons (`search-program` earned mentions).
11. **Compare** only with the same prompt version, engines, method, and run count.
12. **Before and after a fix.** Before a fix ships (a rewritten page, a redirect, a new third-party mention), list the prompt ids it targets and save a baseline with `--prompt-ids`. After the change is live and recrawled, re-sample those prompts with the same engines, method, and runs, and score with `--baseline`. Done when the report shows the `change` cells and every `notes` line is resolved or stated. A move from 1/3 to 3/3 on a few prompts is a sampled observation; repeat it once more before calling it a result, and never credit the fix alone when an update or a competitor change overlaps.

## Pitfalls
- Every persona and country multiplies the calls. Add a persona only when buyers in that role ask differently, and keep 3 runs per variant; fewer runs across more variants measures noise.
- 3 runs is a small sample. Report `k/n`, never percentages alone, and don't call a change from 1/3 to 2/3 a trend.
- Personalization, location, and logged-in history change answers. Record how each run was made.
- Prompt-tracking tool scores are vendor estimates with unknown prompts. Treat them as direction only.
- Never fabricate an answer or fill a missing run. A blocked engine is reported as blocked.
- Share of voice counts recommendations in the sampled answers only. It is not market share and shifts with the prompt set.
- The census counts citations, not influence. A page cited often is worth checking, not proof it decided the answer.
- `paste_pack.py collect` takes every URL in a saved file as a citation. Paste the answer and its own sources only, nothing else.

## Verification
- `cd $S && pytest -q` passes.
- The report table rows match `score_answers.py` output exactly.

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the ladder this skill scores against: an AI tool finds your page, cites it, mentions you, then recommends you. The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me the idea of asking AI tools the same set of questions over time. The [openaeo](https://github.com/wespreadjam/openaeo) team at Jam gave me rules for asking fairly: start each run fresh, spot-check the apps against the APIs, use the words buyers actually use, and watch for competitors you aren't tracking and for companies with the same name. Graphed's [marketing skills](https://github.com/graphed-inc/marketing-skills) gave me the ideas of counting the extra searches an AI tool runs behind one question, finding pages AI answers cite that no longer exist, asking again after a fix, and counting only real businesses as competitors.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:oai-web-search-tool] [S:anthropic-web-search-tool] [S:xai-web-search] [S:xai-citations] [S:g-ai-features] [S:oai-chatgpt-search] [S:g-gsc-genai-report] [S:g-gen-ai-attribution] [S:oai-business-hub] [S:g-ai-optimization-guide] [S:g-blog-genai-insights]
