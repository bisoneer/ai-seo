# Corrections

## What this is, in plain English

While I researched other people's SEO and AI search skills, I kept running into the same advice that the official documentation says is wrong, or only partly right. This page lists those misconceptions, what the documentation actually says, and what I do instead.

Each misconception has footnotes pointing to the exact lines where I saw it in another project, at the version I read. These are smart people, and their projects gave me many of the ideas I build on (see the [reference page](README.md)). They fix things too: claude-seo removed keyword density targets in an earlier release, and marketingskills stopped treating GPTBot and ClaudeBot as citation bots. I'm listing these so readers can check the source for themselves, not to score points.

I only list a misconception when official documentation addresses it directly. Where the documentation says nothing, I left it out, even when I think the advice is wrong.

Last checked: 2026-12-01. On that date I read every documentation page cited here, and confirmed that every footnoted line was still in each project's current version.

## Content

### "Pages need a minimum word count."

Several skills set word floors by page type, such as 1,500 words for a blog post, or 2,000+ words to get cited by ChatGPT.[^1][^2][^3][^4] Two of them add that the floors aren't a ranking factor, but all of them treat the floor as a bar a page has to clear.

**What the documentation says:** Google's guide to helpful content asks, "Are you writing to a particular word count because you've heard or read that Google has a preferred word count? (No, we don't.)" ([Creating helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)). Its guide to AI features in Search says, "There's no ideal page length" ([Optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide#mythbusting)).

**What I do instead:** I write until the page answers the searcher's question, then stop. [`page-review`](../skills/page-review/SKILL.md) starts from the searches a page already shows up for and never sets a word target.

### "AI answers quote passages of 134 to 167 words, so write in chunks that size."

One skill says research found that AI systems prefer passages of 134 to 167 words.[^5]

**What the documentation says:** Google lists "chunking" content among the things you don't need to do: "There's no requirement to break your content into tiny pieces for AI to better understand it. Google systems are able to understand the nuance of multiple topics on a page and show the relevant piece to users" ([Optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide#mythbusting)). The research paper the skill cites ([GEO, arXiv 2311.09735](https://arxiv.org/abs/2311.09735)) doesn't mention a passage length anywhere. I searched the full text of version 3.

**What I do instead:** I put key facts (price, limits, who it's for, results with dates) in plain sentences that make sense on their own, because people skim and AI answers quote. I set no length targets.

### "GEO tactics raise AI visibility by 30 to 115%."

Two skills credit the GEO paper with finding 30 to 115% more visibility in AI answers.[^5][^6] Another says a 10-point gain in its own GEO score "typically correlates with a 15-25% increase in AI citation frequency", and gives no source.[^7]

**What the documentation says:** The [GEO paper](https://arxiv.org/abs/2311.09735) reports gains of up to 40% on its own test set, and up to 37% on Perplexity when the researchers uploaded the source text as files. Its abstract notes that "the efficacy of these strategies varies across domains". The 115% figure comes from one row of a table: adding citations raised visibility 115.1% for sources ranked fifth in search, and lowered it 30.3% for sources ranked first. So the 30 in "30 to 115%" was a drop, not a gain.

**What I do instead:** [`search-program`](../skills/search-program/SKILL.md) treats results from lab studies as ideas to test, not proof of how ChatGPT or Google behave. [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md) asks AI tools the same questions before and after a change, so you see what actually moved.

## Titles and markup

### "Title tags must be 50 to 60 characters."

Several skills treat 50 to 60 characters as a hard rule, and one says never under 50 and never over 60.[^8][^9][^10]

**What the documentation says:** "While there's no limit on how long a `<title>` element can be, the title link is truncated in Google Search results as needed, typically to fit the device width." Google asks for titles that are descriptive and concise, distinct for each page, and not "unnecessarily long or verbose" ([Influencing title links](https://developers.google.com/search/docs/appearance/title-link#page-titles)).

**What I do instead:** I write titles that describe the page, put the words that matter first, and check them against the live results page. [`page-review`](../skills/page-review/SKILL.md) writes title options while looking at that page, with no character rule.

### "Structured data is how AI systems understand you, and FAQ markup still feeds AI answers."

One skill calls structured data "the primary machine-readable signal" for AI systems, and says FAQ markup "still serves GEO purposes" because AI platforms parse it.[^11][^12]

**What the documentation says:** "Structured data isn't required for generative AI search, and there's no special schema.org markup you need to add. However, it's a good idea to continue using it as part of your overall SEO strategy, as it helps with being eligible for rich results on Google Search" ([Optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide#mythbusting)). I found no documentation from OpenAI, Anthropic, or Perplexity saying their AI answers read structured data, so the claim is unverified for them.

**What I do instead:** [`structured-data`](../skills/structured-data/SKILL.md) adds markup for rich result eligibility and to make clear what a business or product is, built only from facts visible on the page.

### "llms.txt helps AI systems understand your site."

One skill calls llms.txt an emerging standard that helps AI systems understand a site, and makes it 10% of the site's overall score.[^13][^14]

**What the documentation says:** "You don't need to create new machine readable files, AI text files, markup, or Markdown to appear in Google Search (including its generative AI capabilities), as Google Search itself doesn't use them" ([Optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide#mythbusting)).

**What I do instead:** [`search-program`](../skills/search-program/SKILL.md) treats llms.txt as optional and never sells it as a way to rank or get cited.

## Crawlers and access

### "GPTBot and ClaudeBot decide whether you show up in ChatGPT and Claude answers."

One skill lists GPTBot and ClaudeBot under "search visibility".[^15]

**What the documentation says:** OpenAI says GPTBot "is used to crawl content that may be used in training our generative AI foundation models", while OAI-SearchBot "is used to surface websites in search results in ChatGPT's search features", and "each setting is independent of the others" ([OpenAI crawlers](https://developers.openai.com/api/docs/bots)). Anthropic says blocking ClaudeBot signals that a site's future content "should be excluded from our AI model training datasets", while Claude-SearchBot and Claude-User affect visibility in search and user requests ([Anthropic's bots](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler)).

**What I do instead:** [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) checks training bots and search bots separately, and treats blocking GPTBot or ClaudeBot as a training opt-out, not a citation opt-out.

### "Google-Extended controls AI Overviews."

One skill says Google-Extended controls whether Google uses your content for "Gemini model training and AI Overviews improvement".[^16]

**What the documentation says:** "Google-Extended doesn't impact a site's inclusion in Google Search nor is it used as a ranking signal in Google Search" ([Google-Extended](https://developers.google.com/crawling/docs/google-extended)). For AI features in Search, Googlebot's robots.txt rules are the control, and `nosnippet`, `data-nosnippet`, `max-snippet`, or `noindex` limit what Google shows ([AI features and your website](https://developers.google.com/search/docs/appearance/ai-features)).

**What I do instead:** [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) explains that AI Overviews and AI Mode use Googlebot, and that Google-Extended only covers Gemini training and grounding outside Search.

### "AI crawlers can't run JavaScript."

One skill states flatly that AI crawlers don't execute JavaScript.[^17] That's partly right, so this is a modification rather than a correction.

**What the documentation says:** Google's AI features use Googlebot, and "Google Search runs JavaScript with an evergreen version of Chromium" ([JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)). Google's AI guide adds that "Google is able to process content within JavaScript as long as it isn't blocked" ([Optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)). OpenAI's and Anthropic's crawler pages don't say whether their bots run JavaScript.

**What I do instead:** I still put key facts in the raw HTML, because that's the safe choice for the crawlers that don't document it. [`technical-audit`](../skills/technical-audit/SKILL.md) checks that prices, limits, and names appear without JavaScript, but doesn't tell you Google can't see the rest.

### "Every site should protect its crawl budget."

Some skills give saving crawl budget as a reason to fix broken links and messy sitemaps on any site.[^18][^19]

**What the documentation says:** "If your site doesn't have a large number of pages that change rapidly, or if your pages seem to be crawled the same day that they are published, you don't need to read this guide." Google wrote the guide for sites with 1 million+ unique pages that change about weekly, or 10,000+ pages that change daily ([Crawl budget management](https://developers.google.com/crawling/docs/crawl-budget#who-this-guide)).

**What I do instead:** I fix broken links because they break the visit for people. I bring up crawl budget only for sites at the sizes Google describes.

## Links

### "Disavow links once 'toxic' links pass a set share of your profile."

One skill recommends a disavow file when "toxic" links pass 10% of all links.[^20]

**What the documentation says:** "In most cases, Google can assess which links to trust without additional guidance, so most sites will not need to use this tool." Google says to disavow only when you have "a considerable number of spammy, artificial, or low-quality links" and they "have caused a manual action, or likely will cause a manual action" ([Disavow links](https://support.google.com/webmasters/answer/2648487)). It warns that using the tool wrongly "can potentially harm your site's performance".

**What I do instead:** I don't recommend a disavow file unless the site has a manual action for unnatural links, or a clear link scheme likely to cause one. I never treat it as routine cleanup.

[^1]: AgriciDaniel/claude-seo, [`skills/seo-content/SKILL.md`, lines 72 to 76](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo-content/SKILL.md#L72-L76).
[^2]: zubair-trabzada/geo-seo-claude, [`skills/geo-content/SKILL.md`, lines 126 to 131](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-content/SKILL.md#L126-L131).
[^3]: zubair-trabzada/geo-seo-claude, [`skills/geo-platform-optimizer/SKILL.md`, line 84](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-platform-optimizer/SKILL.md#L84).
[^4]: nowork-studio/notfair-plugin, [`seo/content-writer/WORKFLOW.md`, line 209](https://github.com/nowork-studio/notfair-plugin/blob/be3a43233c8836525fafcfdb85f78fb08e56a43f/seo/content-writer/WORKFLOW.md#L209).
[^5]: zubair-trabzada/geo-seo-claude, [`skills/geo-citability/SKILL.md`, line 17](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-citability/SKILL.md#L17).
[^6]: zubair-trabzada/geo-seo-claude, [`skills/geo-audit/SKILL.md`, line 21](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-audit/SKILL.md#L21).
[^7]: zubair-trabzada/geo-seo-claude, [`skills/geo-report/SKILL.md`, line 295](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-report/SKILL.md#L295).
[^8]: nowork-studio/notfair-plugin, [`seo/meta-tags-optimizer/WORKFLOW.md`, line 108](https://github.com/nowork-studio/notfair-plugin/blob/be3a43233c8836525fafcfdb85f78fb08e56a43f/seo/meta-tags-optimizer/WORKFLOW.md#L108).
[^9]: AgriciDaniel/claude-seo, [`skills/seo-content-brief/SKILL.md`, line 134](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo-content-brief/SKILL.md#L134).
[^10]: zubair-trabzada/geo-seo-claude, [`agents/geo-technical.md`, line 55](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/agents/geo-technical.md#L55).
[^11]: zubair-trabzada/geo-seo-claude, [`skills/geo-schema/SKILL.md`, line 14](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-schema/SKILL.md#L14).
[^12]: zubair-trabzada/geo-seo-claude, [`skills/geo-schema/SKILL.md`, line 139](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-schema/SKILL.md#L139).
[^13]: zubair-trabzada/geo-seo-claude, [`skills/geo-llmstxt/SKILL.md`, line 19](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-llmstxt/SKILL.md#L19).
[^14]: zubair-trabzada/geo-seo-claude, [`docs/scoring-methodology.md`, line 76](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/docs/scoring-methodology.md#L76).
[^15]: zubair-trabzada/geo-seo-claude, [`docs/skills-and-agents.md`, line 59](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/docs/skills-and-agents.md#L59).
[^16]: zubair-trabzada/geo-seo-claude, [`skills/geo-crawlers/SKILL.md`, line 80](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-crawlers/SKILL.md#L80).
[^17]: zubair-trabzada/geo-seo-claude, [`docs/skills-and-agents.md`, line 139](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/docs/skills-and-agents.md#L139).
[^18]: nowork-studio/notfair-plugin, [`seo/broken-link-checker/WORKFLOW.md`, line 13](https://github.com/nowork-studio/notfair-plugin/blob/be3a43233c8836525fafcfdb85f78fb08e56a43f/seo/broken-link-checker/WORKFLOW.md#L13).
[^19]: nowork-studio/notfair-plugin, [`seo/sitemap-audit/WORKFLOW.md`, line 30](https://github.com/nowork-studio/notfair-plugin/blob/be3a43233c8836525fafcfdb85f78fb08e56a43f/seo/sitemap-audit/WORKFLOW.md#L30).
[^20]: AgriciDaniel/claude-seo, [`skills/seo/references/backlink-quality.md`, lines 63 to 67](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo/references/backlink-quality.md#L63-L67).
