---
name: technical-audit
description: "Use when a site may have crawl or index problems. Audit."
license: MIT
compatibility: Python 3 (standard library) for the scripts; curl; a real browser for rendered text; optional Chrome UX Report API key in CRUX_API_KEY; web access.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.8
  tags: seo, technical, crawl, indexing, canonical, sitemap, rendering, core-web-vitals
  related_skills: search-program, ai-crawler-access, search-console, structured-data, site-structure, hreflang, screaming-frog
  provenance: coreyhaines31/marketingskills:skills/seo-audit/SKILL.md (checklist coverage ideas for crawlability, indexation, and speed); nowork-studio/notfair-plugin:skills/sitemap-audit/SKILL.md (idea of checking sitemap hosts and listed-URL status); nowork-studio/notfair-plugin:skills/broken-link-checker/SKILL.md (idea of reporting links to dead internal URLs); AgriciDaniel/claude-seo:scripts/crux_history.py (idea of pulling CrUX history for trends, ideas only with no code or text used); AgriciDaniel/claude-seo:scripts/drift_compare.py (idea of snapshotting key page elements and comparing later, ideas only with no code or text used)
---

# Technical Audit

**In plain terms:** Finds problems that stop Google from finding, loading, or listing your pages, such as broken links, pages accidentally hidden from search, redirects that go nowhere, and pages that only show their content after code runs in the browser. It can also check how fast your pages load for real visitors, and warn you when a key page changes in a way that could hurt search, such as being hidden or retitled by accident.

Finds what stops pages from being crawled, rendered, or indexed, starting with money pages. Produces evidence files and a triaged list, not a dump of crawler warnings. Read-only: never changes the site.

## When to Use
- "Technical SEO audit", "why isn't this page indexed", "check our sitemap / canonicals / redirects"
- Before and after a migration, redesign, CMS or CDN change
- Quarterly, per `search-program`

Don't use for: AI crawler and robots questions (`ai-crawler-access`), GSC data pulls (`search-console`), schema design (`structured-data`), language and country versions (`hreflang`).

## Inputs
- `urls-priority.txt` from `search-program`.
- Optional: `seo/crawls/sf-triage.json` from `screaming-frog`, when the client has a Screaming Frog licence and the site is too big to fetch page by page.
- The sitemap URL (from robots.txt `Sitemap:` lines, or `/sitemap.xml`).
- GSC access, if any, for URL Inspection (`search-console`).

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell. Scripts are stdlib-only and fetch sequentially with a pause.

| Command | Does |
|---|---|
| `python3 $S/url_check.py --url-file urls-priority.txt > seo/crawl/url_check.json` | Status, redirect chain, redirect to the homepage, canonical, meta and header noindex |
| `python3 $S/page_facts.py --sitemap https://HOST/sitemap.xml --limit 300 > seo/crawl/facts.json` | Title, description, H1, JSON-LD types, word count, link graph, orphans |
| `python3 $S/nojs_parity.py --url URL --rendered FILE --must "PHRASE" "PHRASE 2"` | Raw HTML text vs rendered text; exit 1 = FAIL |
| `python3 $S/crux_vitals.py current --origin https://HOST --form-factor PHONE > seo/crawl/crux.json` | Real-user LCP, INP, CLS at the 75th percentile, rated against Google's thresholds |
| `python3 $S/crux_vitals.py current --url-file urls-priority.txt --form-factor PHONE` | The same per money page; pages with too little traffic return `no_data` |
| `python3 $S/crux_vitals.py history --origin https://HOST --periods 40 --fix-date YYYY-MM-DD` | Weekly trend, and before and after a speed fix |
| `python3 $S/page_drift.py snapshot --url-file urls-priority.txt > seo/drift/YYYY-MM-DD.json` | Baseline of status, canonical, robots, title, H1, JSON-LD types per money page |
| `python3 $S/page_drift.py compare --baseline seo/drift/OLD.json --url-file urls-priority.txt --save seo/drift/NEW.json` | What changed since the baseline, graded critical to info; exit 1 = something critical |

## Procedure
1. **Hosts and protocol.** In a shell: `curl -sI https://HOST/`, `curl -sI https://www.HOST/`, `curl -sI http://HOST/`. Done when one canonical host serves 200 and the others redirect to it in one hop. An apex on a registrar forwarder with no TLS makes every apex HTTPS URL in a sitemap unfetchable: P0.
2. **robots.txt.** `curl -s -o /dev/null -w '%{http_code}' https://HOST/robots.txt`. A 5xx makes Google treat the site as fully disallowed for a while; a 4xx means no restrictions [S:g-robots-spec]. Per-path verdicts come from `ai-crawler-access` `robots_ai.py`, which follows RFC 9309 matching [S:rfc9309]. Done when status and verdicts for every money path are recorded.
3. **Money pages.** Run `url_check.py`. Done when every DEAD, NOINDEX, CANONICAL_ELSEWHERE, REDIRECT_CHAIN, REDIRECT_TO_HOME row is either explained or listed as a finding. Redirecting old pages to an unrelated page such as the homepage may be treated as a soft 404; send each to its closest replacement [S:g-site-move]. Canonical is a hint, not a directive; Google may choose another URL [S:g-canonical]. A noindex only works if the page is crawlable [S:g-block-indexing]. Then record the value under Search Console Settings > Search generative AI (include, exclude, or inherit, and the parent property's value when inheriting). Exclude removes the site's links and content from AI Overviews, AI Mode, and Discover generative features within days; it isn't a ranking signal elsewhere [S:g-gsc-genai-control]. An exclude nobody can explain, on a site that wants AI visibility: P0, and the owner decides.
4. **Sitemap and site facts.** Run `page_facts.py --sitemap`. From `facts.json`, record: sitemap URL count, non-200 listed URLs, listed URLs on the wrong host, orphans (listed but not linked from listed pages), `linked_not_in_list` (linked but missing from the sitemap), duplicate titles, missing or multiple H1s, missing descriptions, `jsonld_errors`. Sitemaps should list only canonical URLs you want indexed [S:g-sitemaps]. Links must be `<a href>` to be followed [S:g-links-crawlable].
5. **Rendering.** For each money page, capture rendered text in a real browser (the value of `document.body.innerText`, or the saved rendered HTML) to `seo/crawl/<slug>.rendered.txt`, then `nojs_parity.py --must <price, plan limits, key claims>`. Google renders JavaScript, but rendering can be delayed and content that needs user actions is not seen [S:g-js-seo]; other crawlers often do not render at all. Confirm absence of JSON-LD or H1s in the rendered DOM before reporting them missing.
6. **Duplicates.** Probe `/index.html`, `.html` vs extensionless, trailing slash, uppercase path, a random path (must return a real 404), and parameters. Done when each pair either redirects, canonicalizes, or is a finding. Treat duplicates as a consolidation problem, not a penalty [S:g-canonical].
7. **International.** Only if the site has locales: every hreflang set is reciprocal, self-referencing, uses valid codes, and points at canonical 200 URLs [S:g-hreflang].
8. **Performance.** Field data first. Run `crux_vitals.py current` for the origin and for money pages, phone and desktop separately [S:crux-api]; without a key, read the CrUX data in PageSpeed Insights or the GSC Core Web Vitals report. LCP, INP, and CLS at the 75th percentile; good is LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less, and a page passes when all three are good [S:webdev-vitals] [S:g-cwv]. Each CrUX number covers the last 28 days, so a fix shipped last week barely shows yet. For before and after, use `history --fix-date`: history periods are weekly, updated on Mondays, and each covers 28 days, so periods that overlap the fix date are left out [S:crux-history-api]. Lab numbers (Lighthouse, your own measurements) are labeled lab. Page experience is not a single ranking score [S:g-page-experience]; rank CWV fixes below indexing blockers.
9. **Baseline.** Run `page_drift.py snapshot` on `urls-priority.txt` and keep it in `seo/drift/`. The weekly check in `search-program` runs `compare` against it; after an intended change (new titles, a migration), take a new baseline.
10. **Triage.** Group findings by template (URL pattern), not by URL. Score them with the `search-program` rules. Done when every finding has affected pattern and count, evidence file, impact, fix, verify step.

## Pitfalls
- Self-checks: re-load `facts.json` and recount every number in the report. A mismatch means the report is wrong.
- `page_facts.py` reads raw HTML. JS-injected titles, canonicals, and JSON-LD show as missing there. Confirm in a rendered browser before calling them missing.
- An SVG `<title>` is not the page title; `page_facts.py` ignores it. Don't swap in a parser that doesn't.
- Search tools in agent sandboxes often return canned or captcha results. If two unrelated queries return identical results, the backend is unusable. Never substitute guessed rankings.
- Crawler "issues" with no affected money page and no template reach are Low. Don't pad reports with them.
- `crux_vitals.py` `no_data` means too few Chrome visits for CrUX to publish that page or origin, not a failure. Fall back to the origin, or to lab tests labeled lab.
- Without `--form-factor`, CrUX combines phones, desktops, and tablets. Report phone and desktop separately when they differ.
- `page_drift.py` reads raw HTML, like `page_facts.py`. A drift on a JavaScript-built page must be confirmed in a rendered browser. Its grades rank what a change can do to search; they don't judge whether the new title or text is better.

## Verification
- `cd $S && pytest -q` passes.
- After a fix ships, re-run the same command on the same URLs and show the flag is gone. For speed fixes, wait until at least 4 history periods start after the fix date before calling a change. For indexing fixes, re-check URL Inspection (`search-console`) after recrawl.

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me a checklist of what to cover for crawling, indexing, and speed. The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me the ideas of checking the hosts and pages listed in sitemaps, and reporting links that point to dead pages on your own site. AgriciDaniel's [claude-seo](https://github.com/AgriciDaniel/claude-seo) gave me the ideas of tracking page speed for real visitors over time, and saving a snapshot of key pages so an accidental change shows up later.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-technical-reqs] [S:g-robots-spec] [S:rfc9309] [S:g-canonical] [S:g-block-indexing] [S:g-sitemaps] [S:g-links-crawlable] [S:g-js-seo] [S:g-hreflang] [S:webdev-vitals] [S:g-cwv] [S:g-page-experience] [S:g-gsc-genai-control] [S:g-site-move] [S:crux-api] [S:crux-history-api]
