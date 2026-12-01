# Earned mentions and original research

Links and AI citations are earned by publishing things worth citing. This file covers how to pick, package, and measure that work. Data collection, legal review, and publishing belong to the client.

## Pick the question
- It must be a question buyers or journalists already ask (from `query-research` or `ai-answer-audit` gaps) that only the client's data answers well.
- Write it as one sentence plus the buyer decision it helps. If you can't, stop.

## Feasibility gate (every line filled, or stop and say why)
- Data source and sample size (n)
- Time period
- Privacy: aggregate only; the customer terms allow it; legal sign-off
- Can an outsider reproduce it

## Benchmarks
- Publish the harness, versions, configs, hardware, and dates.
- Include tests where competitors win.
- Name the competitor version tested; never test an outdated version without saying so.

## Package for citation
- Headline findings as standalone sentences: number, scope, date. Example: "Across 1,240 B2B accounts in Q3 2026, median onboarding took 9 days."
- Charts backed by an HTML table, not image-only. Offer a CSV download.
- `Dataset` JSON-LD only when the data is downloadable (`structured-data`).
- One stable URL. Refreshes go on the same URL with a dated changelog. Only change `dateModified` when the data changed.
- The findings must be in the initial HTML: check with `technical-audit` `nojs_parity.py --must "<headline number>"`.

## Distribution
- Pitch one finding per pitch to reporters and newsletters who cover the topic.
- Partner co-marketing, and relevant communities posting as the company.
- Reclaim unlinked brand mentions and broken links that pointed at the client.
- No paid links without `rel="sponsored"`, no link exchanges, no mass guest posting for anchors (Google spam policies, `g-spam-policies` in the registry).

## Getting onto the lists AI quotes
Start from `ai-answer-audit` `citation_census.py`: `outreach` lists third-party pages that answers cite for buyer questions without naming the client; `community` lists the forum threads and videos they cite.
1. **Sort the targets.** For each `outreach` page record in `aeo/outreach.md`: URL, kind (list article, review site, comparison, news, directory), answers citing it, competitors it recommends, last updated date, who writes or edits it, and how it takes submissions (form, email, none). Done when every page has an owner on the client side or is marked "skip" with a reason.
2. **Check the client belongs there.** If the list's criteria don't fit the product, skip it. A pitch that doesn't fit wastes the relationship.
3. **The ask.** One short email to the author or editor: what the product does in one sentence, who it is for and who it isn't for, 2 or 3 verified facts from `brand-facts.json` with their source pages, and an offer of access to try it. Never make coverage, a link, or a rating a condition. Sending someone a product in exchange for writing about it with a link is listed as link spam, and paid links must be marked `rel="sponsored"` or `rel="nofollow"` [S:g-spam-policies]. If a list sells placements, the client may buy one only if the link is marked that way and the listing is labeled as paid.
4. **Wrong facts on a list.** If the page states an old price or a missing feature (`brand-facts` STALE on the captured page), send a correction request with the current fact and the page that proves it. That is a different email from a pitch; keep it to the correction.
5. **Review sites** (G2, Capterra, and similar): claim the profile and keep it current (`brand-facts`). Ask real customers for reviews through the site's own process. Never write, buy, or filter reviews.
6. **Threads and videos.** Where the census shows Reddit, Quora, or YouTube pages cited for a buyer question, a named employee answers in the thread, says where they work, and follows that community's rules; or the client publishes a video that answers the question better than the cited one. No fake accounts, no posting through third parties pretending to be customers. Google lists seeking inauthentic mentions among things not to do [S:g-ai-optimization-guide].
7. **Follow-ups.** One follow-up after 7 to 10 days, then stop. Record replies and outcomes in `aeo/outreach.md`.
8. **Measure.** After the next monthly sample, re-run the census. A target page that changed shows the client in `mention_us`; an answer that changed shows it in `score_answers.py`. Report each separately; one month of movement is not a trend.

## Platforms, Favorites, and Search profile
Google's own advice for AI answers includes being present beyond the website [S:g-blog-ai-search-conversation]. Check these once per engagement:
- **Video and social platforms.** Where the census shows YouTube or social posts cited for buyer questions, publishing there is part of the work, and first-hand posts on platforms can appear in Google's AI answers [S:g-blog-ai-search-conversation]. Ask the user to add those accounts in Search Console as platform properties (YouTube, Instagram, TikTok, and X are supported) to see their Search and AI numbers [S:g-gsc-platform-properties].
- **Favorites.** Google merged Preferred Sources and Discover Follows into Favorites. For people who favorite a site, its pages are more likely to show as a supporting link in AI Mode and AI Overviews, and in Top Stories, with a "Favorite" badge [S:g-favorites]. Rules: domains and subdomains only, not subfolders; the site must be included in Search generative AI features in Search Console; first check the site appears in the favorites tool. The ways to ask for it are Google's button (a script tag plus one element, a site-wide code change that needs approval and a developer ticket) or a plain link to the favorites tool in newsletters and social posts [S:g-favorites]. It only affects people who choose the site, so it helps returning readers, not new reach. Worth it for publishers and sites with a loyal audience; low priority for lead-generation sites, where the newsletter link is enough.
- **Search profile.** Google says a claimed Search profile gathers a brand's accounts, videos, and posts in one place [S:g-blog-ai-search-conversation]. If one exists for the client, keep it consistent with `brand-facts.json`.

## Measure (after 60 to 90 days)
- Citations by prompt in `ai-answer-audit`.
- Impression share bands for the target query groups in the Search Console Insights report [S:g-blog-genai-insights].
- New linking domains in the GSC Links report.
- Unlinked mentions found by search.
- One spike is not causation; compare with the same period before.

## Pitfalls
- Small n with big claims gets torn apart. Publish ranges or confidence intervals when n is under 1,000.
- Survey panels vary in quality. Disclose the panel source and screening.
- Outreach volume is not the goal. Ten well-matched asks to pages AI already cites beat a hundred cold emails.
