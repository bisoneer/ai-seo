---
name: hreflang
description: "Use when a site has language or country versions. Check."
license: MIT
compatibility: Python 3 (standard library) for the scripts; web access; optional Search Console access through the search-console skill for per-market numbers.
metadata:
  author: Justin Brock (jbrck)
  version: 0.1.1
  tags: seo, hreflang, international, multilingual, localization, x-default, canonical, sitemap
  related_skills: technical-audit, site-structure, search-console, ai-answer-audit, search-program, screaming-frog
  provenance: AgriciDaniel/claude-seo:skills/seo-hreflang/SKILL.md (checklist ideas for self links, return links, x-default, codes, and canonical and protocol consistency, plus generating tags as HTML, header, or sitemap and comparing content across versions, ideas only with no code or text used); wespreadjam/openaeo:knowledge/case-studies/multilingual-market.md (measuring each language as its own market and writing local questions natively, ideas only with no text used)
---

# Hreflang

**In plain terms:** If your site has versions in other languages or for other countries, this checks that search engines can tell which version to show to whom. It finds language versions that aren't linked to each other, links that point one way only or to broken pages, wrong language codes, pages that send people elsewhere based on their browser language, and "translated" pages that are still mostly in the original language. It can write the correct tags for a developer to ship, and it measures each country as its own market.

Maps every hreflang annotation a site gives (HTML, HTTP header, sitemap), checks it against Google's rules, and grades each problem. Read-only: never changes the site.

## When to Use
- "Check our hreflang", "the US page shows up in Germany", "Google shows the wrong country version", "we're launching /ja"
- Before and after adding, removing, or moving a language version
- When `technical-audit` or a `screaming-frog` crawl reports hreflang problems

Don't use for: choosing which markets to enter (a business call), choosing subfolders vs subdomains vs country domains (`site-structure`), or writing the translations.

## What the search engines say
- Google reads hreflang from HTML `<link>` tags, HTTP `Link` headers, or sitemaps. All three are equivalent to Google, and using more than one gives no benefit. [S:g-hreflang]
- Each version must list itself and every other version. If page B doesn't link back to page A, Google ignores that pair. [S:g-hreflang]
- Codes are a language (ISO 639-1), optionally a script (ISO 15924), optionally a region (ISO 3166-1 alpha-2). Case doesn't matter. Google names `es-419` as unsupported and says `EU`, `UN`, and `UK` have no effect. The region alone isn't valid. [S:g-hreflang] [S:iana-subtags]
- Alternate URLs must be fully qualified. `x-default` marks the fallback for everyone else, such as a language picker or a home page that redirects by language. [S:g-hreflang]
- Google decides a page's language from its visible text, not from `lang` attributes, hreflang, or the URL. [S:g-hreflang] [S:g-multi-regional]
- Localized pages count as duplicates only when the main content stays untranslated. Google still recommends hreflang when only the menus and footer are translated. [S:g-hreflang]
- Give each version a canonical in its own language. A `rel="canonical"` that carries an `hreflang` attribute isn't used. Leave `http://` URLs out of hreflang. [S:g-canonical]
- Googlebot usually crawls from the US without an `Accept-Language` header, so redirecting by guessed language can hide versions from it. Google advises links to the other versions instead. [S:g-multi-regional]
- Google documents hreflang; Bing doesn't say. Bing's webmaster guidelines don't cover it. [S:bing-guidelines]
- OpenAI, Anthropic, and Perplexity don't mention hreflang in their crawler docs. Don't promise that hreflang changes AI answers. Measure AI answers per language instead (step 6). [S:oai-bots] [S:anthropic-crawlers] [S:pplx-crawlers]

## Inputs
- The home page of each language version, and `urls-priority.txt` from `search-program`.
- The sitemap URL, when the site puts hreflang in sitemaps.
- Search Console access (`search-console`) for step 6.

## How to Run
Set `S` to this skill's `scripts` folder and run these from the engagement folder. Scripts are stdlib-only, fetch one page at a time with a 2-second pause, and never follow redirects (a hreflang target must answer 200 itself).

| Command | Does |
|---|---|
| `python3 $S/hreflang_map.py --urls https://HOST/ https://HOST/de/ --out seo/hreflang/map.json` | Status, `lang`, canonical, and every hreflang entry per page; follows alternates up to `--limit`; lists same-site links that look like language versions |
| `python3 $S/hreflang_map.py --sitemap https://HOST/sitemap.xml --limit 300 --out seo/hreflang/map.json` | The same, starting from sitemap entries that carry hreflang |
| `python3 $S/hreflang_check.py --map seo/hreflang/map.json > seo/hreflang/check.json` | Graded findings (ERROR, WARN, INFO) and each page's set; exit 1 = an ERROR |
| `python3 $S/locale_parity.py --map seo/hreflang/map.json > seo/hreflang/parity.json` | Main-text overlap per pair, and text in the wrong script or language |
| `python3 $S/locale_parity.py --pair https://HOST/ en https://HOST/de/ de` | The same for two pages that have no hreflang yet |
| `python3 $S/lang_redirect_probe.py --url-file urls-priority.txt --languages en de ja` | Status, redirect, `lang`, and title with no `Accept-Language` vs each language |
| `python3 $S/hreflang_build.py --in seo/hreflang/versions.csv --format html --x-default en` | Correct tags for every version (`html`, `header`, or `sitemap`); refuses bad input |
| `python3 $S/build_subtags.py --registry lsr.txt` | Rebuilds `assets/subtags.json` from a fresh copy of the IANA registry |

## Steps
1. **Find every version.** Run `hreflang_map.py` on the home page and on each version's home page. `UNANNOTATED_VERSIONS` lists same-site links like `/de` or `/ja` on pages with no hreflang at all. Open each one and confirm it's a real language version before calling it missing.
2. **Check the sets.** Run `hreflang_check.py`. Fix ERRORs first: Google ignores those annotations or pairs. If many `TARGET_NOT_FETCHED` rows appear, raise `--limit` and map again.
3. **Check the translations.** Run `locale_parity.py`. `UNTRANSLATED_MAIN` is a question for the client (translate the main content?), not a reason to remove hreflang. `TEXT_SCRIPT_MISMATCH` on a page labelled `ja` usually means the wrong page or the wrong code.
4. **Check language redirects.** Run `lang_redirect_probe.py` on each version's home page and a few money pages. `AUTO_REDIRECT_BY_LANGUAGE` or `CONTENT_VARIES_BY_LANGUAGE` means Googlebot may only ever see one version. The fix is a suggestion banner or picker that links to the other versions, plus `x-default` on the picker or redirecting page.
5. **Write the fix.** List the versions in `seo/hreflang/versions.csv` (`set,hreflang,url`) and run `hreflang_build.py` in the one format the site's stack makes easiest. Write the developer ticket per template (URL pattern), not per URL: current state, the generated block, and the `hreflang_check.py` command that proves it shipped.
6. **Measure each market on its own.** Pooled numbers hide a weak language. Pull Search Console per version with `gsc_query.py query --page-contains /de/` and per country with `--countries` (3-letter codes), and report each market separately. For AI answers, write the questions natively in each language (not translated word for word), run them per country with `ai-answer-audit`'s `prompt_matrix.py`, and score each country apart.
7. **Done when** every version is mapped, ERRORs are 0 or have a ticket, every WARN has a decision, and each market has its own baseline row.

## Pitfalls
- Check all three places before saying a site has no hreflang. A site can have none in its HTML and thousands of entries in its sitemaps. Take the sitemap URL from the `Sitemap:` lines in robots.txt; `/sitemap.xml` often isn't it.
- With `--sitemap` and a low `--limit`, most targets aren't fetched. Return links are still checked from their sitemap entries (as WARN, since their HTML is unchecked), but status and canonicals aren't. Fetch the money pages' sets before calling them clean.
- `/ja` and `/ja/` are different URLs. A target that redirects, even to its own slash version, is an ERROR. Point hreflang at the final 200 URL.
- `be`, `uk`, `ca`, and `se` are languages (Belarusian, Ukrainian, Catalan, Northern Sami), not Belgium, the UK, Canada, or Sweden. `CHECK_INTENT` drops itself when the target's own `<html lang>` confirms the language.
- The scripts read raw HTML. Hreflang added by JavaScript shows as missing. Confirm in a rendered browser before reporting it missing.
- A `<div>` or other body element early in `<head>` ends the head for HTML parsers. Tags after it show as `OUTSIDE_HEAD`, even though they look fine in the source.
- A country isn't a language. German pages get Austrian and Swiss traffic, and US English pages get traffic everywhere. Filter Search Console by page path for a version and by country for a market, and say which one each number is.
- `locale_parity.py` checks the writing system for most languages, but the language itself only for en, de, fr, es, it, pt, and nl, from common short words. A WARN is a reason to look, not proof. Japanese, Chinese, Korean, and Thai are compared by character, so their word counts aren't comparable with spaced languages.
- `assets/subtags.json` comes from the IANA registry dated in its `file_date`. When `tools/check_sources.py` flags `iana-subtags`, download the registry and rebuild with `build_subtags.py`.
- Run the probe sparingly. Each URL costs one request per language plus one.

## Verification
- `cd $S && pytest -q` passes.
- After a fix ships, run `hreflang_map.py` and `hreflang_check.py` on the same URLs. ERRORs for the fixed template should be gone and every pair should have a return link.
- Check the new version's impressions per country in Search Console after Google recrawls it. Use finalized days only, and compare against the same weekdays before the fix.

## Where the ideas came from

AgriciDaniel's [claude-seo](https://github.com/AgriciDaniel/claude-seo) gave me the list of things to check in a set of hreflang tags, the idea of generating tags in all three forms, and the idea of checking that each version's content really matches. The [openaeo](https://github.com/wespreadjam/openaeo) team at Jam gave me the idea of treating each language as its own market when measuring AI answers, with questions written natively in that language.

I liked these ideas, went to the official documentation from Google, Bing, IANA, and the AI companies, and wrote this skill from scratch. No text or code was copied.

## Sources
- [S:g-hreflang] [S:g-multi-regional] [S:g-canonical] [S:g-sitemaps] [S:iana-subtags] [S:bing-guidelines] [S:oai-bots] [S:anthropic-crawlers] [S:pplx-crawlers] [S:g-gsc-searchanalytics]
