---
name: search-console
description: "Use when pulling GSC or Bing Webmaster data. Read it right."
license: MIT
compatibility: Python 3 (standard library); a Google Search Console OAuth token in GSC_ACCESS_TOKEN; optional Bing Webmaster API key in BING_WEBMASTER_API_KEY; web access.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.6
  tags: seo, google-search-console, bing-webmaster-tools, url-inspection, indexnow, measurement
  related_skills: search-program, content-opportunities, technical-audit
  provenance: nowork-studio/notfair-plugin:skills/seo-analysis/SKILL.md (idea of pairing Search Analytics pulls with URL Inspection on top pages); AgriciDaniel/claude-seo:scripts/bing_webmaster.py (idea of a read-only Bing Webmaster API client, ideas only with no code or text used)
---

# Search Console

**In plain terms:** Pulls your own numbers from Google Search Console and Bing Webmaster Tools, the free dashboards that show what people searched to find you and which of your pages are listed, and reads them without the common mistakes. It can separate searches for your brand name from everyone else's, and pull Bing's numbers directly once you add a Bing key.

Pulls first-party search data from Google Search Console and Bing Webmaster Tools and reads it without the usual mistakes. Every pull states the property, date range, filters, data state, and comparison period. Read-only: never submits removals, sitemaps, or indexing requests without the user approving that action in chat.

## When to Use
- "Pull GSC data", "why did clicks drop", "is this page indexed", "what queries does this page get"
- Monthly reporting in `search-program`

Don't use for: deciding what to fix from the data (`content-opportunities`), crawling the site (`technical-audit`).

## Prerequisites
- GSC: the user's account has access to the property. A short-lived OAuth access token with the `webmasters.readonly` scope in `GSC_ACCESS_TOKEN` (from the user's OAuth client, a connector, or `gcloud auth print-access-token` with the right scopes). Never write the token to a file or a message.
- No API access: ask the user for Performance report exports (Queries, Pages, Dates) and Page indexing exports, and work from those.
- AI features: the Generative AI performance report export (Pages, Countries, Devices, Dates), the Generative AI features card in the Insights report (query groups and impression share; read or screenshot it, there is no export or API), and the value under Settings > Search generative AI (include, exclude, or inherit). None of these is in the API.
- Social and video: if the brand has YouTube, Instagram, TikTok, or X accounts, ask whether they are added as platform properties in Search Console [S:g-gsc-platform-properties]. Verified web and platform properties of the same brand appear together as a property group with a combined overview [S:g-blog-genai-insights].
- Bing: an API key in `BING_WEBMASTER_API_KEY`. The user makes it in Bing Webmaster Tools under Settings > API Access; there is one key per user [S:bing-wmt-api-access]. Without a key, use Webmaster Tools exports (Search Performance, Site Explorer, URL Inspection), or the user reads the screens with you.

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

| Command | Does |
|---|---|
| `python3 $S/gsc_query.py query --site sc-domain:HOST --start A --end B --dimensions query page > seo/gsc/query-page.json` | Search Analytics rows, paged, final data |
| `python3 $S/gsc_query.py query ... --dimensions page --striking 5 20 100` | Adds `striking_distance` (positions 5 to 20, 100+ impressions) |
| `python3 $S/gsc_query.py query ... --dimensions query --page-contains /pricing` | Queries for one page or section |
| `python3 $S/gsc_query.py query ... --dimensions page --branded NON_BRANDED` | Non-branded demand only, by Google's own branded classification [S:g-gsc-searchanalytics] |
| `python3 $S/gsc_query.py query ... --dimensions date brandedClassification` | Branded vs non-branded trend in one pull |
| `python3 $S/gsc_query.py query ... --countries DEU AUT CHE --devices MOBILE` | Several countries or devices in one request (3-letter country codes) |
| `python3 $S/gsc_query.py query ... --type webMultimodal --dimensions page` | Google Lens, Circle to Search, and image upload traffic |
| `python3 $S/gsc_query.py inspect --site sc-domain:HOST --url-file urls-priority.txt > seo/gsc/inspect.json` | URL Inspection verdict, coverage, canonicals, last crawl |
| `python3 $S/bing_wmt.py sites` | Sites the Bing key can read, and whether each is verified |
| `python3 $S/bing_wmt.py traffic --site https://HOST/ --since A > seo/bing/traffic.json` | Daily Bing clicks and impressions |
| `python3 $S/bing_wmt.py queries --site https://HOST/ --since A --striking 5 20 100 > seo/bing/queries.json` | Bing queries summed over the window, plus positions 5 to 20 |
| `python3 $S/bing_wmt.py pages --site https://HOST/ --since A > seo/bing/pages.json` | Bing clicks and impressions by page |
| `python3 $S/bing_wmt.py page-queries --site https://HOST/ --page URL` / `query-pages ... --query "Q"` | Queries for one page, or pages for one query |
| `python3 $S/bing_wmt.py url-info --site https://HOST/ --url-file urls-priority.txt > seo/bing/url-info.json` | Bing's discovery date, last crawl, HTTP status, and clicks for each money page |
| `python3 $S/bing_wmt.py crawl --site https://HOST/` / `issues` / `links` | Daily crawl and index counts, URLs with crawl issues, pages with inbound links |

## Procedure
1. **Pick the window.** Default: last 28 complete days of final data vs the previous 28. Year over year when the business is seasonal. Done when both windows are written in the output file name and report.
2. **Pull.** Page level (`--dimensions page`) for totals by page, query+page for diagnosis. The API returns at most 25,000 rows per request; the script pages with `startRow` [S:g-gsc-searchanalytics]. Done when the JSON exists for both windows.
3. **Read with the limits in mind.**
   - Average position is impression-weighted across every query and SERP feature. Filter to a page and a query before reading it as a position.
   - Anonymized queries are dropped from query rows, so query totals never match page totals.
   - Recent days are incomplete. `--fresh` includes them; never call a trend on them.
   - AI Overviews and AI Mode appearances are counted in the "Web" search type with everything else [S:g-ai-features]. The Generative AI performance report (Performance > Generative AI) shows them on their own: clicks, impressions, and CTR by page, country, date, and device, filterable to text or multimodal searches, with an export button and the usual 1,000-row table limit [S:g-gsc-genai-report]. It has no query dimension, and the Search Analytics API documents no AI type or filter [S:g-gsc-searchanalytics], so ask the user for that report's export. No report usually means too few AI impressions, or the site is excluded in Settings > Search generative AI.
   - Queries behind AI appearances are only shown as query groups (similar queries grouped, never single queries) on the Insights report's Generative AI features card: top, trending up, and trending down groups, each with impressions and, from 100 impressions up, an impression share band (0-20% up to 80-100%) [S:g-blog-genai-insights] [S:g-gsc-insights]. The Insights report is still rolling out, so some properties don't have it yet [S:g-gsc-insights]. Impression share is the share of AI responses for that group that linked the site at least once. A core topic in a low band is a content lead; a core topic missing from the groups is a gap [S:g-ai-optimization-guide].
   - Impressions with no clicks can mean a SERP feature, an AI Overview, a low rank, or a weak snippet. Check the live SERP before recommending anything.
4. **Inspect money pages.** Run `inspect` on `urls-priority.txt`. The API has per-property daily quotas [S:g-gsc-limits], so inspect money pages and samples, not whole sites [S:g-gsc-url-inspection]. Flag `canonical_mismatch`, any verdict other than PASS, and old `last_crawl` dates.
5. **Diagnose drops** in this order: tracking, indexing and technical changes, confirmed updates [S:g-search-updates], SERP layout and AI features, competitors [S:g-traffic-drops]. Done when each step has a note, even "checked, nothing found".
6. **Bing.** Run `bing_wmt.py traffic`, `queries`, `url-info` on `urls-priority.txt`, and `issues` [S:bing-wmt-api-methods]. Compare Bing clicks and indexed counts with Google for money pages; a money page Bing has never crawled, or crawled long ago, is a finding. Bing's index is used beyond bing.com (Microsoft Copilot, for one), so Bing-only indexing gaps are real findings. Bing's guidelines [S:bing-guidelines] render only in a browser; read them there before quoting them. IndexNow lets a site notify participating engines of changed URLs [S:indexnow]; recommend it, don't submit without approval.

## Pitfalls
- A GSC property can be domain (`sc-domain:example.com`) or URL prefix (`https://www.example.com/`); data differs. Name which.
- Do not compare a 28-day window with a calendar month.
- `--branded` returns no rows for properties Google hasn't classified (too little volume, or not a top-level property), and has no data before 2026-02-21. No rows means "not available", not "no branded traffic" [S:g-gsc-searchanalytics].
- `gsc_query.py` sleeps 1 second between inspections. Don't parallelize; respect quota.
- Exports from the UI cap at 1,000 rows. Say so when working from exports.
- Bing query and page stats refresh weekly and arrive as dated rows; `--since` picks the window. Daily traffic counts web, chat, news, images, videos, and knowledge panel together from 2023-03-24 on [S:bing-wmt-api-methods]. Don't line Bing's window up against GSC's without saying how the dates differ.
- Bing's API takes the key as a URL parameter. `bing_wmt.py` never prints request URLs; don't add debug output that does.
- `--site` must match the site exactly as verified in Bing (scheme, `www`, trailing slash). Run `sites` first when a call fails.

## Verification
- `cd $S && pytest -q` passes.
- The output JSON records `site`, `start`, `end`, `dimensions`, `data_state`, and filter; the report quotes them.

## Where the ideas came from

The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me the idea of pairing the search numbers with Google's URL Inspection check on your top pages. AgriciDaniel's [claude-seo](https://github.com/AgriciDaniel/claude-seo) gave me the idea of pulling Bing Webmaster Tools data straight into your assistant, read-only.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-gsc-searchanalytics] [S:g-gsc-url-inspection] [S:g-ai-features] [S:g-search-updates] [S:g-traffic-drops] [S:bing-guidelines] [S:bing-wmt-docs] [S:indexnow] [S:g-gsc-genai-report] [S:g-blog-genai-insights] [S:g-gsc-insights] [S:g-gsc-platform-properties] [S:g-ai-optimization-guide] [S:bing-wmt-api-access] [S:bing-wmt-api-methods]
