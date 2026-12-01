---
name: site-structure
description: "Use when planning URLs, hubs, or internal links."
license: MIT
compatibility: Needs web access to read the live site.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.2
  tags: seo, information-architecture, internal-linking, urls, navigation, migrations
  related_skills: search-program, technical-audit, query-research, content-opportunities
  provenance: coreyhaines31/marketingskills:skills/site-architecture/SKILL.md (idea of designing page hierarchy and hub pages from query clusters)
---

# Site Structure

**In plain terms:** Plans how your pages are organized and linked to each other, so customers and Google can reach your most important pages in a few clicks.

Plans URL structure, hubs, navigation, and internal links so money pages are easy to reach for crawlers and people. Uses the link graph from `technical-audit` as the current state.

## When to Use
- "Plan our site structure", "internal linking", "where should this new section live", "URL structure for the migration"
- `technical-audit` found orphans, deep money pages, or `linked_not_in_list` URLs

Don't use for: redirects during a live migration without a plan the user approved.

## Inputs
- `seo/crawl/facts.json` from `technical-audit` (`page_facts.py`): pages, `graph.inbound`, `graph.orphans`.
- Clusters mapped to pages from `query-research`.
- Money pages from `urls-priority.txt`.

## Procedure
1. **Current state.** From `facts.json`, list: inbound internal link count for every money page, orphans, money pages linked only from the footer or sitemap. Done when each money page has its inbound count.
2. **Hubs.** One hub per major cluster: it links to every page in the cluster, and each page links back and to 2 or 3 siblings. Done when every cluster has a hub URL (existing or new).
3. **URLs.** Short, readable, lowercase, hyphens, stable. Folder paths only where they mean something to users. Never change working URLs for cosmetics; every change needs a 301 and costs time.
4. **Links that count.** Links must be `<a href>` with a resolvable URL; anchor text should describe the target [S:g-links-crawlable]. Navigation built only with JavaScript click handlers is not a crawlable link.
5. **Money-page reach.** Every money page reachable within 3 clicks of the home page, and linked from relevant content with descriptive anchors.
6. **Deliver** a table: source page or template, link to add, anchor, reason. Template-level rows first (nav, footer, related-content modules). Done when every orphan money page has at least two proposed inbound links.

## Pitfalls
- Sitewide footer links don't replace contextual links from relevant pages.
- Faceted navigation can create near-infinite URL sets. Decide which facets deserve indexable URLs; canonicalize or block crawling of the rest [S:g-canonical].
- Migrations: map old to new URL one to one, keep the map, and test with `technical-audit` `url_check.py` before and after launch.

## Verification
- Re-run `page_facts.py` after changes ship; orphans drop and money-page inbound counts rise.

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the idea of planning site sections and hub pages from groups of related searches.

I liked the idea, went to the official documentation, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-links-crawlable] [S:g-canonical] [S:g-seo-starter]
