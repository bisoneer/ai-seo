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

## Measure (after 60 to 90 days)
- Citations by prompt in `ai-answer-audit`.
- New linking domains in the GSC Links report.
- Unlinked mentions found by search.
- One spike is not causation; compare with the same period before.

## Pitfalls
- Small n with big claims gets torn apart. Publish ranges or confidence intervals when n is under 1,000.
- Survey panels vary in quality. Disclose the panel source and screening.
