---
name: brand-facts
description: "Use when brand facts or pricing drift. Find stale copies."
license: MIT
compatibility: Python 3 (standard library) for the script; web access and a real browser for JavaScript pages.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.4
  tags: aeo, entity, brand, pricing, consistency, knowledge-panel
  related_skills: search-program, ai-answer-audit, structured-data, page-review
  provenance: coreyhaines31/marketingskills:skills/ai-seo/SKILL.md (idea that consistent brand facts across the web shape AI answers); wespreadjam/openaeo:skills/openaeo/SKILL.md (listing same-name companies so their mentions are not counted)
---

# Brand Facts

**In plain terms:** Keeps one checked list of facts about the company (prices, plans, features, what it does) and finds places that say something different: your own site, review sites like G2 and Capterra, directories, your Google and ChatGPT business profiles, and AI answers.

Keeps one verified source of truth for what the company is and sells, then finds stale or conflicting copies on the client's pages, third-party profiles, and captured AI answers. AI answers are built from retrieved web pages, so an old price on a directory listing can become the answer.

## When to Use
- "AI says our old price", "make our brand description consistent", "we're confused with another company"
- Before an `ai-answer-audit` (it scores against these facts); quarterly per `search-program`

Don't use for: writing marketing copy.

## Inputs
- `aeo/brand-facts.json`: copy `templates/brand-facts.template.json`. Seed it from the client's product marketing context file if one exists (for example `.agents/product-marketing.md`), then have a named person at the client verify every fact. `NEEDS CLIENT INPUT` values block the report.
- Third-party profiles the brand controls or appears on: Google Business Profile, the ChatGPT business profile (Business Hub), LinkedIn, Crunchbase, G2, Capterra, app stores, Wikipedia/Wikidata if they exist, partner directories. Save each as HTML or text in `aeo/facts/captured/` (use a real browser for JavaScript pages).

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder in a shell.

| Command | Does |
|---|---|
| `python3 $S/facts_drift.py --facts aeo/brand-facts.json --urls https://HOST/ https://HOST/pricing` | Scan own pages |
| `python3 $S/facts_drift.py --facts aeo/brand-facts.json --from-facts-file` | Scan every `check_urls` entry and each fact's `source_url` |
| `python3 $S/facts_drift.py --facts aeo/brand-facts.json --text-dir aeo/facts/captured` | Scan captured profiles and AI answer texts |

Findings: `STALE` (an old value is present), `MISSING_ON_SOURCE` (the fact's own source page lacks every current value), `CONFUSION` (the brand is named next to another entity's markers). Exit 1 when anything is found; that is a result, not a crash.

## Procedure
1. **Build the facts file.** Fill `canonical` (legal name, one-liner, category, founded, HQ, website), `facts` (prices, plan limits, integrations, certifications, each with `current`, `stale`, `source_url`, `verified_by`, `verified_on`), `competitors`, `not_us` (other companies with the same or a similar name, each with `markers`: words only they use; `ai-answer-audit` also drops brand mentions next to these markers). Done when no value reads `NEEDS CLIENT INPUT`.
2. **Own pages first.** Run the `--from-facts-file` scan. Every STALE or MISSING_ON_SOURCE on the client's own site is fixed before anything off-site.
3. **Off-site.** Capture profiles, run `--text-dir`. Done when each finding names the profile, the stale value, and who can edit it (client login, support request, nobody).
4. **Entity clarity.** The home and about pages state the one-liner in plain text; `Organization` markup with `sameAs` links to the real profiles (`structured-data`); Google Business Profile matches for local businesses [S:g-business-details]. For `CONFUSION`, add disambiguating text (category, location, founding year) on the about page.
5. **ChatGPT business profile.** In ChatGPT on the web, open Business Hub, search for the business by name, and check the matching profile's website and, for a local business, its street address and city. Someone who owns or is authorized to represent the business claims it with a method the listing offers (business phone, business email, a DNS TXT record on the website domain, or Shopify) and waits for OpenAI's approval. Once approved, update the details from `brand-facts.json`. Local listings generally can't be added, only claimed; online businesses can add a profile where verification is available. An agency gets access when a profile admin adds its ChatGPT account under Admins [S:oai-business-hub]. Done when the profile is claimed (or the blocker is recorded, such as a phone number nobody can receive codes on) and every field matches the facts file.
6. **AI answers.** After `ai-answer-audit` exports texts, scan them with `--text-dir`. Wrong facts in answers point back to the stale source the engine likely retrieved; fix the source, not the answer.

## Pitfalls
- Never fix facts on third-party sites by creating fake accounts or reviews. Only owned or legitimately claimable profiles.
- `facts_drift.py` matches strings. Add every format the price appears in (`$49/mo`, `$49 per month`, `49 USD`) to `current` and `stale`.
- Claiming the ChatGPT business profile lets the business correct its details and see insights. OpenAI says claiming "doesn't guarantee increased visibility or give you direct control over ChatGPT's independent recommendations", and that advertising doesn't influence those answers [S:oai-business-hub], so never sell it as a way to get recommended.
- Never share a verification code with anyone, OpenAI Support included [S:oai-business-hub].
- Facts need a verification date. A fact nobody re-verified in 6 months is unverified.

## Verification
- `cd $S && pytest -q` passes.
- Re-run the same scans after fixes; the finding count drops and fixed sources show no STALE rows.

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the idea that a company's facts need to match everywhere on the web, because AI answers repeat whatever they find. The [openaeo](https://github.com/wespreadjam/openaeo) team at Jam gave me the idea of listing other companies with the same name, so their mentions don't get counted as yours.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-business-details] [S:g-sd-policies] [S:g-ai-features] [S:oai-business-hub]
