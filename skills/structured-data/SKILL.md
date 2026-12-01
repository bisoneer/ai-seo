---
name: structured-data
description: "Use when adding or fixing JSON-LD. Match visible content."
license: MIT
compatibility: Needs web access to read the live page.
metadata:
  author: Justin Brock (jbrck)
  version: 0.2.2
  tags: seo, aeo, schema-org, json-ld, rich-results, entity
  related_skills: search-program, technical-audit, page-review, brand-facts
  provenance: coreyhaines31/marketingskills:skills/schema/SKILL.md (idea of choosing schema types per page type); nowork-studio/notfair-plugin:skills/schema-markup-generator/SKILL.md (idea of generating JSON-LD from the page's visible facts)
---

# Structured Data

**In plain terms:** Adds or fixes structured data: labels hidden in a page's code that tell Google exactly what the page is about, such as a product and its price, a business and its address, or an article and its author.

Chooses, writes, and checks JSON-LD so it makes pages eligible for supported search features and states the brand's entity facts clearly. Markup must describe what the visible page says; it is never a place for claims the page doesn't make.

## When to Use
- "Add schema", "fix structured data errors", "Organization / Product / FAQ markup"
- `technical-audit` found `jsonld_errors` or missing markup on a template

Don't use for: rankings promises. Structured data makes a page eligible for features; it does not guarantee them [S:g-sd-policies].

## Procedure
1. **Inventory.** From `technical-audit` `facts.json`, list `jsonld_types` per template. Confirm in a rendered browser for JS-injected markup: `js("[...document.querySelectorAll('script[type=\"application/ld+json\"]')].map(s=>s.textContent)")`. Done when each template has its current types recorded.
2. **Choose types.** Only from Google's supported list for feature eligibility [S:g-sd-gallery]; other schema.org types [S:schema-org] can still clarify entities but earn no feature. Typical map:
   | Page | Types |
   |---|---|
   | Home / about | `Organization` (or a subtype such as `LocalBusiness`), `WebSite` |
   | Product or plan | `Product` with `offers` when prices are on the page; `SoftwareApplication` for software |
   | Article / guide | `Article`, `BreadcrumbList` |
   | Location | `LocalBusiness` with address, hours, phone matching the Business Profile [S:g-business-details] |
   | Event, recipe, job, video, and others | only if the page is that thing |
3. **Write from visible facts.** Every value must be visible on the page or be standard metadata (URLs, IDs). Take entity facts (legal name, logo, `sameAs` profiles, prices) from `aeo/brand-facts.json` so markup, page, and third-party profiles agree. Done when no field holds a claim the page does not show.
4. **Template, not page.** Write it as a template rule (which CMS fields fill which properties) so one fix covers every URL of the type.
5. **Validate.** Rich Results Test for Google features and the Schema Markup Validator for syntax, both in a browser. Done when there are zero errors and every warning is either fixed or noted as optional.
6. **Hand off** to the developer: URL pattern, current markup, required markup, verify step.

## Pitfalls
- Markup for content hidden from users, fake reviews, or self-serving review stars on your own business violates Google's guidelines and can cost eligibility [S:g-sd-policies].
- FAQ and HowTo rich results are limited; don't promise them. Use FAQ markup only where the page really is Q and A, for clarity, not for a feature.
- `Dataset` only when the data is downloadable.
- Google says structured data must match the visible text, and this applies to AI features too [S:g-ai-features].
- `page_facts.py` reads raw HTML; JS-injected JSON-LD needs the rendered check in step 1.

## Verification
- Rich Results Test passes on one URL per template after deploy.
- GSC enhancement reports show the type with no new errors after recrawl (1 to 4 weeks).

## Where the ideas came from

Corey Haines' [marketingskills](https://github.com/coreyhaines31/marketingskills) gave me the idea of choosing structured data by page type. The [NotFair plugin](https://github.com/nowork-studio/notfair-plugin) gave me the idea of building it only from facts that are visible on the page.

I liked these ideas, went to the official documentation from Google, Bing, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-sd-policies] [S:g-sd-gallery] [S:schema-org] [S:g-business-details] [S:g-ai-features]
