---
name: ai-crawler-access
description: "Use when AI bots may be blocked or unseen. Prove access."
license: MIT
compatibility: Python 3 (standard library) for the scripts; web access; server access logs for the log check.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.5
  tags: aeo, ai-crawlers, robots, cdn, logs, gptbot, claudebot, perplexitybot
  related_skills: search-program, technical-audit, ai-answer-audit, brand-facts
  provenance: coreyhaines31/marketingskills:skills/ai-seo/SKILL.md (the retrieved, cited, mentioned, recommended visibility ladder); zubair-trabzada/geo-seo-claude:scripts/fetch_page.py (detecting Cloudflare's managed robots.txt block); wespreadjam/openaeo:skills/openaeo/references/site-checks.md (checking robots.txt on every host, not only www)
---

# AI Crawler Access

**In plain terms:** Checks whether the robots that AI companies send to read websites (for ChatGPT, Claude, Perplexity, and others) are allowed in, whether your security settings block them by accident, and whether they actually visit.

Answers, for each money page: can the AI systems that matter fetch it, does the CDN let them through, do they actually come (logs), and which blocks are intentional. Read-only: reports; never edits robots.txt or CDN rules.

The only list of AI crawler tokens is `assets/ai_bots.json`. Every script reads it. When a vendor adds or renames a bot, edit that file and its `checked_on`, never the scripts.

## Current facts (re-read sources before a client report)
- OpenAI runs separate agents: `OAI-SearchBot` decides appearance in ChatGPT search, `GPTBot` is for training, and `ChatGPT-User` fetches on a user's request, where robots.txt may not apply. Robots changes for search take about 24 hours. `OAI-AdsBot` visits only landing pages submitted as ChatGPT ads, to check them against ad policies, and isn't used for training; a CDN rule that blocks it can break ad review [S:oai-bots].
- Anthropic: `ClaudeBot` (training), `Claude-SearchBot` (search), `Claude-User` (user requests). Block with robots.txt rules naming the bot; Anthropic says IP blocking is unreliable. Since 2026-10-30 it honors the IETF aipref "no AI training" signal, and rules naming ClaudeBot take priority over the general signal [S:anthropic-crawlers] [S:ietf-aipref-draft].
- Perplexity: `PerplexityBot` surfaces sites in Perplexity search and is not used for foundation-model training. `Perplexity-User` serves user requests and generally ignores robots.txt [S:pplx-crawlers].
- Google: AI Overviews and AI Mode use Googlebot. `Google-Extended` is a robots.txt token only, with no user agent of its own. It controls two things: training of Google's generative models, and grounding outside Search, meaning Google Search content fed to Gemini apps and the Gemini API on Vertex AI at prompt time. It has no effect on Google Search, including AI Overviews and AI Mode [S:g-google-extended] [S:g-ai-features]. Blocking it to opt out of training also drops the site from Gemini app grounding; say so before anyone adds it. Limit what AI features show with `nosnippet`, `data-nosnippet`, `max-snippet`, or `noindex` [S:g-snippets]. The Search Console setting Settings > Search generative AI removes a whole site from AI Overviews, AI Mode, and Discover generative features without touching other Search results; it doesn't affect training or Gemini app grounding, which `Google-Extended` covers [S:g-gsc-genai-control]. Check it whenever Google AI visibility is zero.
- Microsoft: Bingbot is the main crawler [S:bing-crawlers]. Bing pages render in a browser only; read them there.
- xAI: its training-content summary names one crawler, the "xAI Web Crawler", used to collect public web pages for training (January 2024 to June 2026). It publishes no user agent string, robots.txt token, or IP ranges, and says only that it "respects opt-out signals" [S:xai-training-summary]. Grok also runs real-time web searches and returns citations, without saying whether it fetches pages itself or uses a third-party index [S:xai-consumer-faq] [S:xai-web-search]. Third-party lists name tokens such as GrokBot or xAI-SearchBot; none appear in xAI's docs. If they show up in logs, report them as unverified. Measure Grok visibility through answer sampling (`ai-answer-audit`).
- Cloudflare can block AI crawlers by default and offers per-crawler controls [S:cf-ai-crawl-control]; verified bots are checked by IP [S:cf-verified-bots]. `Content-Signal` lines in robots.txt are a Cloudflare proposal with the keys `search`, `ai-input`, and `ai-train`, plus a `use` key Cloudflare is testing [S:content-signals] [S:cf-managed-robots]; record them, don't promise any engine obeys them. Cloudflare's managed robots.txt adds a block between `# BEGIN Cloudflare Managed content` and `# END Cloudflare Managed Content`, ahead of the origin's own rules, that disallows AI training crawlers; its Search and Agent policies can add blocks for those agents too. On a site with no robots.txt, Cloudflare serves its own [S:cf-managed-robots].

## When to Use
- "Are we blocking GPTBot / ClaudeBot / Perplexity?", "is ChatGPT crawling us?"
- Money pages missing from AI answers; before and after a CDN, WAF, or robots.txt change

Don't use for: site-wide technical audits (`technical-audit`), what AI says about the brand (`ai-answer-audit`).

## Inputs
- `urls-priority.txt` (from `search-program`).
- Logs: 30+ days in `aeo/logs/raw/`. Formats: `combined` (Nginx, Apache) or `cloudflare` (Logpush JSON with `ClientIP, EdgeStartTimestamp, ClientRequestURI, EdgeResponseStatus, ClientRequestReferer, ClientRequestUserAgent`). Edge logs beat origin logs.
- CDN dashboard access or screenshots.

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

| Command | Does |
|---|---|
| `python3 $S/robots_ai.py --site https://www.HOST --site https://docs.HOST --paths / /pricing > aeo/robots.json` | RFC 9309 verdict per registry agent; `cloudflare` (managed block, agents it disallows) and `content_signals`. One `--site` prints one report; several print `{"hosts": [...]}` with a report or an `error` per host |
| `python3 $S/ua_probe.py --url-file urls-priority.txt > aeo/ua_probe.json` | Browser vs each AI UA: OK, BLOCKED, DIFFERENT, INCONCLUSIVE, ERROR |
| `python3 $S/fetch_ranges.py --out aeo/logs/ranges` | Vendor IP lists as `<Token>.json` plus `_manifest.json` |
| `python3 $S/ai_bot_logs.py aeo/logs/raw/*.log* --format combined --ranges aeo/logs/ranges --priority urls-priority.txt --out aeo/logs/summary.json` | Verified hits per agent, status mix, never-fetched money pages, AI referrals |

## Procedure
1. **Robots.** Robots.txt rules apply only to the host, protocol, and port they are served on [S:g-robots-spec], so `blog.`, `docs.`, `help.`, and `app.` hosts each need their own check. List every host that serves money pages, docs, or pricing (from the crawl, sitemaps, and the nav), then run `robots_ai.py` with one `--site` per host. Done when every agent has a verdict for every money path on every host. A robots.txt 5xx is P0 (`technical-audit`). A block with `cloudflare_block: true` was added by Cloudflare: the change is made in the Cloudflare dashboard (AI Crawler and Agent access policies), not in the origin file, and the site owner often doesn't know it is there.
2. **Label each block by `purpose`.** `training` blocks are a business choice. Blocks on `search`, `user-fetch`, or `search+ai` agents remove the site from those answers. `ads` blocks matter only if the client runs ChatGPT ads. `control-token` entries are robots-only signals. Done when each block reads "intentional? confirm with client".
3. **CDN and WAF.** Run `ua_probe.py`, then read the CDN's own view (Cloudflare: AI Crawl Control; Security, Bots; Security Events filtered by those user agents). Done when every URL and agent has a probe verdict and a dashboard note or "dashboard not available".
4. **Text without JavaScript.** AI crawlers mostly read a page's raw HTML and skip anything that only appears after JavaScript runs. Run `technical-audit` `nojs_parity.py` on each money page with prices, limits, and integration names from `aeo/brand-facts.json` as `--must`.
5. **Logs.** Logs contain IPs, which are personal data: keep them in the client folder, never paste raw lines in chat or reports. Run `fetch_ranges.py`, then `ai_bot_logs.py`. Done when `unparsed_lines` is under 1% of total; otherwise fix `--format`.
6. **Interpret `summary.json`.** `failed` verification = spoofer, exclude everywhere. 403 or 429 = WAF blocking that agent (confirms or refutes step 3). `never_fetched` money pages. User-fetch agents' top paths are the pages AI reads to answer questions now: that is the "retrieved" rung of the ladder (retrieved, cited, mentioned, recommended); the other rungs come from `ai-answer-audit`. `ai_referrals` is a floor, not a total.

## Pitfalls
- A spoofed UA comes from your IP. `OK` does not prove the real bot gets in (CDNs verify by IP). `BLOCKED` against a 200 browser baseline strongly suggests a UA rule; confirm in the dashboard or logs. `INCONCLUSIVE` means the check was blocked as a browser too.
- Blocking `GPTBot` or `ClaudeBot` is a training opt-out, not a citation opt-out.
- Python's `urllib.robotparser` ignores `*` and `$` and uses first match. `robots_ai.py` has its own matcher. Don't swap it back.
- Anthropic publishes one IP list for all its bots: it proves "from Anthropic", not which bot.
- Origin logs miss CDN cache hits and WAF blocks. Googlebot hits serve Search and AI features alike; logs cannot separate them.
- Registry entries with `"verified": false` were not re-read on `checked_on`. Say so in reports.

## Verification
- `cd $S && pytest -q` passes.
- After a fix ships, re-run the same script on the same URLs and show the verdict changed.
- Spot-check 3 verified GPTBot log lines: their IPs fall inside `aeo/logs/ranges/GPTBot.json`.

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the ladder for AI visibility, and this skill covers its first step: the AI company's crawler has to be able to reach your pages. Zubair Trabzada's [geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) gave me the idea of spotting Cloudflare's managed robots.txt, which can block AI crawlers without the site owner knowing. The [openaeo](https://github.com/wespreadjam/openaeo) team at Jam reminded me to check robots.txt on every subdomain, not just www.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:oai-bots] [S:anthropic-crawlers] [S:ietf-aipref-draft] [S:pplx-crawlers] [S:g-google-extended] [S:g-ai-features] [S:g-snippets] [S:g-common-crawlers] [S:g-verify-requests] [S:bing-crawlers] [S:xai-web-search] [S:xai-training-summary] [S:xai-consumer-faq] [S:cf-ai-crawl-control] [S:cf-verified-bots] [S:content-signals] [S:rfc9309] [S:apple-applebot] [S:meta-crawlers] [S:ccbot] [S:g-gsc-genai-control] [S:cf-managed-robots] [S:g-robots-spec]
