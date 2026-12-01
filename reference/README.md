# Reference

## What this is, in plain English

These are the other SEO skill sets, tools, standards, and papers we read while building ai-seo, and what we took from each. If you want to know where an idea came from, start here.

Nothing in this folder is a skill, and nothing here is copied. Each entry is our own short description with a link to the original. Every project we took ideas from is MIT licensed and credited in [NOTICE.md](../NOTICE.md) with the exact commit we read.

Last checked: 2026-12-01. When we find another SEO or AI answer skill or tool worth knowing about, it goes here.

## Other people's skills

Skill sets other people wrote for Claude Code and similar AI assistants. When we took an idea from one, we rebuilt it from the search engines' own documentation and wrote down in that skill's `metadata.provenance` exactly where it came from.

| Project | What it is | What we took | Where it shows up |
|---|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | Corey Haines' marketing skills for AI agents: conversion, copywriting, SEO, analytics, and growth. | The ladder for AI visibility (an AI tool finds your page, cites it, mentions you, then recommends you). Writing key claims so each sentence makes sense on its own. Keeping company facts the same everywhere. Picking structured data by page type. The order to run an audit in. Planning site sections from groups of related searches. | [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md), [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md), [`brand-facts`](../skills/brand-facts/SKILL.md), [`page-review`](../skills/page-review/SKILL.md), [`search-program`](../skills/search-program/SKILL.md), [`site-structure`](../skills/site-structure/SKILL.md), [`structured-data`](../skills/structured-data/SKILL.md), [`technical-audit`](../skills/technical-audit/SKILL.md) |
| [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin) | Open source SEO and AI search skills for AI agents. | Reporting links that point to dead pages on your own site. Checking a competitor's page against yours for one search. Building a content plan from Search Console data. Asking AI tools the same fixed questions over time. Grouping searches by what the person wants. Writing titles while looking at the live results page. Building structured data only from facts visible on the page. Reading past audits before starting a new one. Checking sitemaps. | [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md), [`content-opportunities`](../skills/content-opportunities/SKILL.md), [`page-review`](../skills/page-review/SKILL.md), [`query-research`](../skills/query-research/SKILL.md), [`search-console`](../skills/search-console/SKILL.md), [`search-program`](../skills/search-program/SKILL.md), [`structured-data`](../skills/structured-data/SKILL.md), [`technical-audit`](../skills/technical-audit/SKILL.md) |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | An SEO skill for Claude Code with 29 sub-skills, covering everything from technical SEO to local and international SEO. | Three ideas, rebuilt from scratch with no code used: pulling Bing Webmaster Tools data, pulling real-visitor page speed history from Google, and saving a snapshot of key pages to compare later. | [`search-console`](../skills/search-console/SKILL.md), [`technical-audit`](../skills/technical-audit/SKILL.md) |
| [graphed-inc/marketing-skills](https://github.com/graphed-inc/marketing-skills) (the `ai-search` skill) | Marketing skills and templates for coding agents. | Counting the extra searches an AI tool runs behind one question. Finding pages AI answers still cite that no longer exist. Asking the same questions before and after a fix. Counting only real businesses as competitors. No code used. | [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md) |
| [wespreadjam/openaeo](https://github.com/wespreadjam/openaeo) | A free, open source skill and set of write-ups on getting a product recommended in AI answers, using only free tools. | Checking robots.txt on every subdomain, not just www. Leaving out companies with the same name. Measuring visits from AI tools in analytics, plus a "how did you hear about us" option. Rules for asking AI tools questions fairly. | [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md), [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md), [`brand-facts`](../skills/brand-facts/SKILL.md), [`search-program`](../skills/search-program/SKILL.md) |
| [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) | An SEO skill for Claude Code focused on AI search. | Spotting when Cloudflare quietly adds rules to a site's robots.txt that block AI crawlers. | [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) |

### Read about, nothing taken yet

| Project | What it is | Notes |
|---|---|---|
| [iannuttall/seo](https://github.com/iannuttall/seo) (SEO Skill) | Ian Nuttall's open source (Apache 2.0) SEO and AI answer skill for Claude Code, Codex, ChatGPT, and Cursor, with a command line tool and a Search Console MCP server. It works from your own Search Console, analytics, Bing, and crawl data, plus Google update dates and what AI answers say. Keyword, competitor, backlink, and AI answer research runs on its hosted data account with paid plans ([seoskill.dev](https://seoskill.dev/tools/reverse-engineer-seo)), or on your own DataForSEO or Ahrefs key. | Its "reverse engineer" report looks at any site: when its Google traffic grew, which kinds of pages bring it, how much is brand searches, where its links and AI Overview citations come from, and ideas you could copy. Each idea ends with a prompt that checks it against your own pages, and it suggests comparing Search Console clicks 28 days after a page goes live. We haven't tried it yet. |

## Tools

SEO apps an AI assistant can drive for you. These are full programs, not skills. We've read about them but haven't taken anything from them yet. Our own tool add-ons are listed in the [main README](../README.md#tool-add-ons).

| Tool | What it is | Notes |
|---|---|---|
| [OpenSEO](https://github.com/every-app/open-seo) | A free, open source SEO app (MIT) you can run yourself or use hosted. It does keyword research, rank tracking, backlinks, site audits, and AI visibility, using DataForSEO for its data. | It comes with its own agent skills and an MCP server, so an assistant can use it directly. Running your own copy needs a DataForSEO key and either a Cloudflare account or Docker. We haven't set one up. |
| [Graphed AI SEO Tool](https://github.com/graphed-inc/marketing-skills/tree/main/skills/ai-seo-tool) | An SEO app that a coding agent installs into your Graphed account. It covers keywords, rankings, competitors, backlinks, and AI mentions, and can show Search Console and Google Analytics data next to them. | Paid lookups are billed through Graphed, and every one is saved in the app's database. It has an MCP server too. We haven't tried it. |

## Standards and formats

The rules and file formats these skills follow or check for.

| Standard | What it is | How we use it |
|---|---|---|
| [Agent Skills](https://agentskills.io/specification) | A simple format for teaching an AI assistant a job: one folder per skill, with a `SKILL.md` file of instructions. | Every skill here follows it. |
| [Agent Plugins 1.0.0](https://agent-plugins.org/) | A package format that lets one install add skills to many different assistants. | The ai-seo repo and each tool add-on is a plugin. |
| [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) | A standard way for an AI assistant to use another program's features. | The tool add-ons explain how to use the MCP servers that Screaming Frog, Ahrefs, Profound, and DataForSEO offer. |
| [Robots exclusion protocol (RFC 9309)](https://www.rfc-editor.org/rfc/rfc9309.html) | The official standard for robots.txt, the file that tells crawlers which pages they may visit. | [`technical-audit`](../skills/technical-audit/SKILL.md) and [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) read robots.txt files the way the standard says to. |
| [schema.org](https://schema.org/) | The shared vocabulary for structured data, the labels in a page's code that say what the page is about. | [`structured-data`](../skills/structured-data/SKILL.md) uses Google's supported types for rich results, and other schema.org types only to make clear what a business or product is. |
| [IndexNow](https://www.indexnow.org/documentation) | A way for a site to tell Bing and some other search engines that a page changed. | [`search-console`](../skills/search-console/SKILL.md) can recommend it, but never sends anything without your approval. |
| [Content Signals](https://contentsignals.org/) | A proposal from Cloudflare for lines in robots.txt that say whether content may be used for search, AI answers, or AI training. | [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) writes these lines down but never promises that a search engine or AI tool obeys them. |
| [IETF AI preferences draft](https://datatracker.ietf.org/doc/draft-kelley-aipref-training-preference-signal/) | A draft standard for telling AI companies whether they may train on your content. | [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) notes which AI companies say they honor it. |
| [llms.txt](https://llmstxt.org/) | A proposed file listing a site's key pages for AI tools. | [`search-program`](../skills/search-program/SKILL.md) treats it as optional. No major AI search engine documents using it, and Google says Google Search doesn't, so we never sell it as a way to rank. |
| [Open Knowledge Format](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/HEAD/okf/SPEC.md) | An early (version 0.1) format from a Google Cloud repo for packing site content into linked markdown files that AI agents can read. | We read it but don't use it yet. The repo says it is not an official Google product. |

## Research and guidance

| Source | What it is | How we use it |
|---|---|---|
| [GEO: Generative Engine Optimization (arXiv 2311.09735)](https://arxiv.org/abs/2311.09735) | A 2023 research paper that tested which page changes made AI answers cite a page more often, using the researchers' own test setup. | [`search-program`](../skills/search-program/SKILL.md) treats its findings as ideas to test, not proof of how ChatGPT or Google behave. |
| [Google's guide to AI features in Search](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) | Google's own advice for showing up in AI Overviews and AI Mode, including what not to bother with. | [`page-review`](../skills/page-review/SKILL.md), [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md), [`search-console`](../skills/search-console/SKILL.md), and [`search-program`](../skills/search-program/SKILL.md) all follow it. |
