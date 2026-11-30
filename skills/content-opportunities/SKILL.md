---
name: content-opportunities
description: "Use when finding pages to improve, merge, or prune."
license: MIT
compatibility: Python 3 (standard library) for the script; a Search Console export.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.1
  tags: seo, content, striking-distance, cannibalization, content-decay, pruning
  related_skills: search-program, search-console, page-review, query-research, site-structure, ahrefs, dataforseo
  provenance: nowork-studio/notfair-plugin:skills/content-planner/SKILL.md (idea of a content plan driven by Search Console data)
---

# Content Opportunities

**In plain terms:** Finds the existing pages closest to paying off (already showing up near the bottom of page 1 or on page 2 of Google) and which pages to improve, combine, or remove before anyone writes new ones.

Turns Search Console data into a ranked list of existing pages to improve, merge, or prune, before anyone writes net-new content. Pages already ranking 5 to 20 with real impressions are the cheapest wins.

## When to Use
- "What content should we work on", "content audit", "which pages are cannibalizing", "traffic to old posts is dropping"
- Monthly, after `search-console`

Don't use for: new topic discovery (`query-research`), single-page edits (`page-review`).

## Inputs
From `search-console` `gsc_query.py`, final data:
- `seo/gsc/page-now.json` and `seo/gsc/page-prev.json`: `--dimensions page`, two equal windows.
- `seo/gsc/query-page.json`: `--dimensions query page`, current window.
- Conversion data per page from analytics, if the client shares it.

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

| Command | Does |
|---|---|
| `python3 <search-console skill_dir>/scripts/gsc_query.py query ... --dimensions page --striking 5 20 100` | Striking-distance pages |
| `python3 $S/opportunities.py cannibal --gsc seo/gsc/query-page.json > seo/content/cannibal.json` | Queries where 2+ pages each take 20%+ of impressions |
| `python3 $S/opportunities.py decay --before seo/gsc/page-prev.json --after seo/gsc/page-now.json > seo/content/decay.json` | Pages that lost 30%+ of clicks (20+ clicks before) |

## Procedure
1. **Striking distance.** From the `striking_distance` list, keep pages that matter to the business (money pages, or pages that lead to them). Done when each kept page has its top 3 queries and a `page-review` queued.
2. **Cannibalization.** Run `cannibal`. For each query, check the live SERP: two pages ranking together may be fine (different intents, both on page one). Done when each case is labeled: merge (redirect weaker into stronger and combine content), differentiate (retarget one page), or leave.
3. **Decay.** Run `decay`. For each page, check in order: tracking changes, indexing (`search-console` inspect), a confirmed update in the window [S:g-search-updates], SERP changes (AI Overview, new features), competitors. Done when each page has a cause or "unknown".
4. **Prune candidates.** Pages with no clicks, no links, no conversions, and no purpose over 12 months. Options in order: improve, merge into a related page with a 301, or remove with a 404/410 when there is nothing worth keeping. Done when each candidate has an option and an owner.
5. **Rank.** Score each action with the `search-program` rules. Business value first: a decaying pricing page beats a decaying blog post.

## Pitfalls
- These scripts produce leads, not verdicts. Seasonality, updates, and tracking changes all move lines. Check before blaming.
- Never compare windows of different lengths or mix final and fresh data.
- Pruning is not a ranking trick. Remove pages because they serve nobody, and keep anything with links or conversions.
- Merges need redirects mapped page to page, not everything to the home page.

## Verification
- `cd $S && pytest -q` passes.
- After changes ship, re-run the same commands for the next equal window and report the movement for the changed pages only.

## Sources
- [S:g-helpful-content] [S:g-search-updates] [S:g-traffic-drops] [S:g-canonical]
