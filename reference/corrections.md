# Corrections

While I researched other people's SEO and AI search skills, I kept running into the same advice that the official documentation says is wrong, or only partly right. This page lists those misconceptions, what the documentation actually says, and what I do instead.

I don't treat Google as the judge of what works everywhere. When a claim is about Google, its crawlers, or its results, I cite Google, and Bing too where Bing has said something. When a claim is about AI answers in general, I list it only if the AI companies' own documentation or the source the claim cites settles it. Where only Google has spoken about AI answers, I left the claim off. I also left off anything the documentation doesn't address, even when I think the advice is wrong.

The footnotes point to the exact lines where I saw each misconception, at each project's latest commit, with the date that project was last updated. These are smart people, and their projects gave me many of the ideas I build on (see the [reference page](README.md)). They fix things too: claude-seo removed keyword density targets in an earlier release, and marketingskills stopped treating GPTBot and ClaudeBot as citation bots. When a project fixes one of these, I remove its footnote.

Last checked: 2026-12-01. On that date I read every documentation page cited here, and checked every footnoted line against each project's latest commit.

## Content and titles

### "Pages need a minimum word count."

Some skills set word floors by page type, such as 1,500 words for a blog post, or 1,000 words for any serious post.[^claude-seo][^notfair] One of them notes that word count isn't a direct ranking factor, but both treat the floor as a bar a page has to clear.

**What the documentation says:** Google's guide to helpful content asks, "Are you writing to a particular word count because you've heard or read that Google has a preferred word count? (No, we don't.)" ([Creating helpful content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)). Its guide to AI features in Search says, "There's no ideal page length" ([Optimizing for generative AI features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide#mythbusting)). Bing's guidelines ask for content that will "fully satisfy user intent" and name no word count ([Bing Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a)).

**What I do instead:** I write until the page answers the searcher's question, then stop. [`page-review`](../skills/page-review/SKILL.md) starts from the searches a page already shows up for and never sets a word target.

### "Research proves AI answers favor 134 to 167 word passages, and GEO raises visibility 30 to 115%."

One project cites a 2024 study from Princeton, Georgia Tech, and IIT Delhi for both claims, across two of its skills.[^geo-seo-claude]

**What the source says:** That study is the [GEO paper (arXiv 2311.09735)](https://arxiv.org/abs/2311.09735). It doesn't mention a passage length anywhere; I searched the full text of version 3. It reports gains of up to 40% on its own test set, and up to 37% on Perplexity when the researchers uploaded the source text as files. Its abstract notes that "the efficacy of these strategies varies across domains". The 115% figure comes from one row of a table: adding citations raised visibility 115.1% for sources ranked fifth in search, and lowered it 30.3% for sources ranked first. So the 30 in "30 to 115%" was a drop, not a gain.

**What I do instead:** [`search-program`](../skills/search-program/SKILL.md) treats results from lab studies as ideas to test, not proof of how ChatGPT or Google behave. [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md) asks AI tools the same questions before and after a change, so you see what actually moved.

### "Title tags must be 50 to 60 characters."

Several skills treat 50 to 60 characters as a hard rule, and one says never under 50 and never over 60.[^claude-seo][^notfair][^geo-seo-claude]

**What the documentation says:** "While there's no limit on how long a `<title>` element can be, the title link is truncated in Google Search results as needed, typically to fit the device width." Google asks for titles that are descriptive and concise, distinct for each page, and not "unnecessarily long or verbose" ([Influencing title links](https://developers.google.com/search/docs/appearance/title-link#page-titles)). Bing's guidelines warn against "overly short" titles and set no maximum ([Bing Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a)).

**What I do instead:** I write titles that describe the page, put the words that matter first, and check them against the live results page. [`page-review`](../skills/page-review/SKILL.md) writes title options while looking at that page, with no character rule.

## Crawlers and access

### "GPTBot and ClaudeBot decide whether you show up in ChatGPT and Claude answers."

One skill lists GPTBot and ClaudeBot under "search visibility".[^geo-seo-claude]

**What the documentation says:** OpenAI says GPTBot "is used to crawl content that may be used in training our generative AI foundation models", while OAI-SearchBot "is used to surface websites in search results in ChatGPT's search features", and "each setting is independent of the others" ([OpenAI crawlers](https://developers.openai.com/api/docs/bots)). Anthropic says blocking ClaudeBot signals that a site's future content "should be excluded from our AI model training datasets", while Claude-SearchBot and Claude-User affect visibility in search and user requests ([Anthropic's bots](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler)).

**What I do instead:** [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) checks training bots and search bots separately, and treats blocking GPTBot or ClaudeBot as a training opt-out, not a citation opt-out.

### "Google-Extended controls AI Overviews."

One skill says Google-Extended controls whether Google uses your content for "Gemini model training and AI Overviews improvement".[^geo-seo-claude]

**What the documentation says:** "Google-Extended doesn't impact a site's inclusion in Google Search nor is it used as a ranking signal in Google Search" ([Google-Extended](https://developers.google.com/crawling/docs/google-extended)). For AI features in Search, Googlebot's robots.txt rules are the control, and `nosnippet`, `data-nosnippet`, `max-snippet`, or `noindex` limit what Google shows ([AI features and your website](https://developers.google.com/search/docs/appearance/ai-features)).

**What I do instead:** [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) explains that AI Overviews and AI Mode use Googlebot, and that Google-Extended only covers Gemini training and grounding outside Search.

### "AI crawlers can't run JavaScript."

One skill states flatly that AI crawlers don't execute JavaScript.[^geo-seo-claude] That's partly right, so this is a modification rather than a correction.

**What the documentation says:** Google's AI features use Googlebot, and "Google Search runs JavaScript with an evergreen version of Chromium" ([JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)). Bing, which grounds Copilot answers, tells site owners to "Allow Bingbot to crawl and render content efficiently", and also warns against "hiding critical content behind client-side rendering" ([Bing Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a)). OpenAI's and Anthropic's crawler pages don't say whether their bots run JavaScript.

**What I do instead:** I still put key facts in the raw HTML, because both search engines warn about content that only appears after JavaScript runs, and the other AI crawlers don't document what they do. [`technical-audit`](../skills/technical-audit/SKILL.md) checks that prices, limits, and names appear without JavaScript, but doesn't tell you Google can't see the rest.

### "Every site should protect its crawl budget."

Some skills give saving crawl budget as a reason to fix broken links and messy sitemaps on any site.[^notfair]

**What the documentation says:** Google's crawl budget guide says, "If your site doesn't have a large number of pages that change rapidly, or if your pages seem to be crawled the same day that they are published, you don't need to read this guide." Google wrote it for sites with 1 million+ unique pages that change about weekly, or 10,000+ pages that change daily ([Crawl budget management](https://developers.google.com/crawling/docs/crawl-budget#who-this-guide)).

**What I do instead:** I fix broken links because they break the visit for people. I bring up crawl budget only for sites at the sizes Google describes.

## Links

### "Disavow links once 'toxic' links pass a set share of your profile."

One skill recommends a disavow file when "toxic" links pass 10% of all links.[^claude-seo]

**What the documentation says:** "In most cases, Google can assess which links to trust without additional guidance, so most sites will not need to use this tool." Google says to disavow only when you have "a considerable number of spammy, artificial, or low-quality links" and they "have caused a manual action, or likely will cause a manual action" ([Disavow links](https://support.google.com/webmasters/answer/2648487)). It warns that using the tool wrongly "can potentially harm your site's performance".

**What I do instead:** I don't recommend a disavow file unless the site has a manual action for unnatural links, or a clear link scheme likely to cause one. I never treat it as routine cleanup.

[^claude-seo]: [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo), last updated 2026-12-01, checked at commit `b209a09`: [word count floors, `skills/seo-content/SKILL.md` lines 70 to 74](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo-content/SKILL.md#L70-L74), [title length, `skills/seo-content-brief/SKILL.md` line 134](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo-content-brief/SKILL.md#L134), [disavow, `skills/seo/references/backlink-quality.md` lines 63 to 66](https://github.com/AgriciDaniel/claude-seo/blob/b209a0976b2bf5b1363c537c2505a53c2680316f/skills/seo/references/backlink-quality.md#L63-L66).
[^notfair]: [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin), last updated 2026-12-01, checked at commit `2fcc6ca`: [word count floor, `seo/content-writer/WORKFLOW.md` line 209](https://github.com/nowork-studio/notfair-plugin/blob/2fcc6ca638f3f4cd2f6a8a4d88fc81263cddeef7/seo/content-writer/WORKFLOW.md#L209), [title length, `seo/meta-tags-optimizer/WORKFLOW.md` line 108](https://github.com/nowork-studio/notfair-plugin/blob/2fcc6ca638f3f4cd2f6a8a4d88fc81263cddeef7/seo/meta-tags-optimizer/WORKFLOW.md#L108), [crawl budget, `seo/broken-link-checker/WORKFLOW.md` line 13](https://github.com/nowork-studio/notfair-plugin/blob/2fcc6ca638f3f4cd2f6a8a4d88fc81263cddeef7/seo/broken-link-checker/WORKFLOW.md#L13), [crawl budget, `seo/sitemap-audit/WORKFLOW.md` line 30](https://github.com/nowork-studio/notfair-plugin/blob/2fcc6ca638f3f4cd2f6a8a4d88fc81263cddeef7/seo/sitemap-audit/WORKFLOW.md#L30).
[^geo-seo-claude]: [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude), last updated 2026-10-05, checked at commit `989cae0`: [GEO research claims, `skills/geo-citability/SKILL.md` line 17](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-citability/SKILL.md#L17), [GEO research claims, `skills/geo-audit/SKILL.md` line 21](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-audit/SKILL.md#L21), [title length, `agents/geo-technical.md` line 55](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/agents/geo-technical.md#L55), [training versus search bots, `docs/skills-and-agents.md` line 59](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/docs/skills-and-agents.md#L59), [Google-Extended, `skills/geo-crawlers/SKILL.md` line 80](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/skills/geo-crawlers/SKILL.md#L80), [JavaScript, `docs/skills-and-agents.md` line 139](https://github.com/zubair-trabzada/geo-seo-claude/blob/989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c/docs/skills-and-agents.md#L139).
