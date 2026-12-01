---
name: page-review
description: "Use when reviewing one page for search and AI answers."
license: MIT
compatibility: Needs web access and a real browser to check the live page and SERP.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.4
  tags: seo, aeo, on-page, title, meta-description, content-quality, intent
  related_skills: search-program, technical-audit, structured-data, search-console, brand-facts
  provenance: nowork-studio/notfair-plugin:skills/seo-page/SKILL.md (idea of a single-page review that starts from the queries the page already gets); nowork-studio/notfair-plugin:skills/meta-tags-optimizer/SKILL.md (idea of writing title and description options against the live SERP); coreyhaines31/marketingskills:skills/ai-seo/SKILL.md (idea of making key claims extractable as standalone sentences)
---

# Page Review

**In plain terms:** Looks at one page next to the pages Google and AI answers prefer right now, and lists the specific edits that would make it the better answer.

Reviews one URL against the queries it should win, in Google and in AI answers, and returns specific edits. The page is judged against what currently ranks and what AI answers currently cite, not against a checklist score.

## When to Use
- "Review this page", "why isn't this page ranking", "rewrite the title and meta description"
- A striking-distance page from `content-opportunities`

Don't use for: site-wide audits (`technical-audit`), schema writing (`structured-data`).

## Inputs
- The URL, and its target queries: from `search-console` (`--page-contains <path>`) or the user.
- The live SERP for the top 1 to 3 queries, checked in a real browser, plus the AI Overview if one shows.

## Procedure
1. **Indexable first.** Run `technical-audit` `url_check.py --urls <url>`. Done when status, canonical, and robots are clean or the blocker is the finding (stop there).
2. **Intent.** From the SERP, write the dominant intent (know, compare, buy, do, go) and the formats that rank (lists, tools, product pages, guides). Done when the page's format matches or the mismatch is the first finding.
3. **Title and description.** The title should describe this page, lead with the main topic, and avoid boilerplate repeated across pages; Google may rewrite titles that don't [S:g-title-links]. Meta descriptions are snippet candidates, not ranking inputs; Google often builds the snippet from page text [S:g-snippets]. Write 2 options each, sized for the SERP you saw. Done when each option names the page's specific offer.
4. **Content against the SERP.** List what the top results cover that this page doesn't, and what this page has that they don't (first-hand data, product specifics, pricing). Use Google's people-first questions as the frame: original information, expertise, would a reader leave satisfied [S:g-helpful-content]. Google's AI features guide calls this non-commodity content: first-hand or expert takes beyond common knowledge, not a restatement of what already ranks [S:g-ai-optimization-guide]. Done when each gap is a concrete edit (section to add, claim to support, outdated fact to fix).
5. **Make claims citable.** AI answers quote specific, self-contained statements. Put key facts (price, limits, who it's for, outcome numbers with dates) in plain sentences in the initial HTML, near the top, without needing surrounding context. Check them with `technical-audit` `nojs_parity.py --must`. Facts must match `aeo/brand-facts.json`.
6. **Structure.** One H1 that matches the topic; H2s that follow the questions searchers ask (from `query-research`). Important content in text, not only in images or video [S:g-ai-features].
7. **Internal links.** At least 2 relevant pages link to this one with descriptive anchors, and it links to the next step (pricing, demo) [S:g-links-crawlable].
8. **Structured data.** Hand off to `structured-data` if the page type has a supported feature or the entity is unclear.
9. **Deliver** a table: element, current, proposed, why (with the SERP or source evidence). Done when every row is something an editor can paste.

## Pitfalls
- No keyword density targets, exact word counts, or "LSI keywords". They are folklore; Google says there is no ideal page length and no need to break content into small pieces [S:g-ai-optimization-guide].
- AI-generated text is not a problem by itself; content made mainly to manipulate rankings is [S:g-gen-ai-content]. Never propose scaled page variants.
- Don't change a title that already wins clicks (high CTR for its position) without a reason.
- `dateModified` changes without content changes are not "freshness".

## Verification
- After edits ship: `search-console` page-level clicks, impressions, and CTR for the target queries, 28 days before vs 28 days after, final data. Note any update in that window before crediting the edit.

## Where the ideas came from

The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me two ideas: start a page review from the searches the page already shows up for, and write title and description options while looking at the live results page. Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the idea of writing key claims so each sentence makes sense on its own, which makes them easy for AI answers to quote.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-title-links] [S:g-snippets] [S:g-helpful-content] [S:g-ai-features] [S:g-links-crawlable] [S:g-gen-ai-content] [S:g-seo-starter] [S:g-ai-optimization-guide]
