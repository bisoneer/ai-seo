# Reference

## What this is, in plain English

These are the other SEO skill sets, tools, standards, and papers I read while building ai-seo, and the core ideas I like from each. If you want to know where an idea came from, start here. For advice I ran into that the official documentation contradicts, see [Corrections](corrections.md).

Nothing in this folder is a skill, and nothing here is copied. Each entry is my own short description with a link to the original. Every project that gave me an idea for a skill is MIT licensed and credited in [NOTICE.md](../NOTICE.md) with the exact version I read.

Last checked: 2026-12-01. When I find another SEO or AI answer skill or tool worth knowing about, it goes here.

## Other people's skills

Skill sets other people wrote for Claude Code and similar AI assistants. These are smart people, and I learned a lot from them. When I liked a core idea, I went to the official documentation from Google, Bing, or the AI company and wrote my own version from scratch. Each skill says which ideas came from whom in its "Where the ideas came from" section.

| Project | What it is | Core ideas I like |
|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | Corey Haines' marketing skills for AI agents: conversion, copywriting, SEO, analytics, and growth. | The ladder for AI visibility: an AI tool finds your page, cites it, mentions you, then recommends you. Writing key claims so each sentence makes sense on its own. Keeping company facts the same everywhere. Picking structured data by page type. The order to run an audit in. Planning site sections from groups of related searches. |
| [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin) | Open source SEO and AI search skills for AI agents. | Reporting links that point to dead pages on your own site. Checking a competitor's page against yours for one search. Building a content plan from Search Console data. Asking AI tools the same questions over time. Grouping searches by what the person wants. Writing titles while looking at the live results page. Building structured data only from facts visible on the page. Reading past audits before starting a new one. Checking sitemaps. |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | An SEO skill for Claude Code with 29 sub-skills, covering everything from technical SEO to local and international SEO. | Pulling Bing Webmaster Tools data straight into your assistant. Tracking page speed for real visitors over time. Saving a snapshot of key pages so an accidental change shows up later. |
| [graphed-inc/marketing-skills](https://github.com/graphed-inc/marketing-skills) (the `ai-search` skill) | Marketing skills and templates for coding agents. | Counting the extra searches an AI tool runs behind one question. Finding pages AI answers still cite that no longer exist. Asking the same questions before and after a fix. Counting only real businesses as competitors. |
| [wespreadjam/openaeo](https://github.com/wespreadjam/openaeo) | A free, open source skill and set of write-ups on getting a product recommended in AI answers, using only free tools. | Checking robots.txt on every subdomain, not just www. Leaving out companies with the same name. Measuring visits from AI tools in analytics, plus a "how did you hear about us" option. Rules for asking AI tools questions fairly. |
| [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) | An SEO skill for Claude Code focused on AI search. | Spotting when Cloudflare quietly adds rules to a site's robots.txt that block AI crawlers. |

### On my list to look at

| Project | What it is | Core ideas I like |
|---|---|---|
| [iannuttall/seo](https://github.com/iannuttall/seo) (SEO Skill) | Ian Nuttall's open source (Apache 2.0) SEO and AI answer skill for Claude Code, Codex, ChatGPT, and Cursor, with a command line tool and a Search Console MCP server. It works from your own Search Console, analytics, Bing, and crawl data, plus Google update dates and what AI answers say. Keyword, competitor, backlink, and AI answer research runs on its hosted data account with paid plans ([seoskill.dev](https://seoskill.dev/tools/reverse-engineer-seo)), or on your own DataForSEO or Ahrefs key. I haven't tried it yet. | A "reverse engineer" report for any site: when its Google traffic grew, which kinds of pages bring it, how much is brand searches, and where its links and AI Overview citations come from. Every idea it suggests ends with a prompt that checks it against your own pages. Comparing Search Console clicks 28 days after a page goes live. |

## Tools

SEO apps an AI assistant can drive for you. These are full programs, not skills. My own tool add-ons are listed in the [main README](../README.md#tool-add-ons).

| Tool | What it is | Core ideas I like |
|---|---|---|
| [OpenSEO](https://github.com/every-app/open-seo) | A free, open source SEO app (MIT) you can run yourself or use hosted. It does keyword research, rank tracking, backlinks, site audits, and AI visibility, using DataForSEO for its data. Running your own copy needs a DataForSEO key and either a Cloudflare account or Docker. I haven't set one up. | An open source alternative to the big paid SEO suites. It ships its own agent skills and an MCP server, so an assistant can use it directly. |
| [Graphed AI SEO Tool](https://github.com/graphed-inc/marketing-skills/tree/main/skills/ai-seo-tool) | An SEO app that a coding agent installs into your Graphed account. It covers keywords, rankings, competitors, backlinks, and AI mentions, and paid lookups are billed through Graphed. I haven't tried it. | Showing Search Console and Google Analytics data next to keyword and backlink data. Saving every paid lookup in the app's database so the history is there later. An MCP server for assistants. |

## Standards and formats

The rules and file formats these skills follow or check for.

| Standard | What it is | How I use it |
|---|---|---|
| [Agent Skills](https://agentskills.io/specification) | A simple format for teaching an AI assistant a job: one folder per skill, with a `SKILL.md` file of instructions. | Every skill here follows it. |
| [Agent Plugins 1.0.0](https://agent-plugins.org/) | A package format that lets one install add skills to many different assistants. | The ai-seo repo and each tool add-on is a plugin. |
| [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) | A standard way for an AI assistant to use another program's features. | The tool add-ons explain how to use the MCP servers that Screaming Frog, Ahrefs, Profound, and DataForSEO offer. |
| [Robots exclusion protocol (RFC 9309)](https://www.rfc-editor.org/rfc/rfc9309.html) | The official standard for robots.txt, the file that tells crawlers which pages they may visit. | [`technical-audit`](../skills/technical-audit/SKILL.md) and [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) read robots.txt files the way the standard says to. |
| [schema.org](https://schema.org/) | The shared vocabulary for structured data, the labels in a page's code that say what the page is about. | [`structured-data`](../skills/structured-data/SKILL.md) uses Google's supported types for rich results, and other schema.org types only to make clear what a business or product is. |
| [IndexNow](https://www.indexnow.org/documentation) | A way for a site to tell Bing and some other search engines that a page changed. | [`search-console`](../skills/search-console/SKILL.md) can recommend it, but never sends anything without your approval. |
| [Content Signals](https://contentsignals.org/) | A proposal from Cloudflare for lines in robots.txt that say whether content may be used for search, AI answers, or AI training. | [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) writes these lines down but never promises that a search engine or AI tool obeys them. |
| [IETF AI preferences draft](https://datatracker.ietf.org/doc/draft-kelley-aipref-training-preference-signal/) | A draft standard for telling AI companies whether they may train on your content. | [`ai-crawler-access`](../skills/ai-crawler-access/SKILL.md) notes which AI companies say they honor it. |
| [llms.txt](https://llmstxt.org/) | A proposed file listing a site's key pages for AI tools. | [`search-program`](../skills/search-program/SKILL.md) treats it as optional. No major AI search engine documents using it, and Google says Google Search doesn't, so I never sell it as a way to rank. |
| [Open Knowledge Format](https://github.com/GoogleCloudPlatform/knowledge-catalog/blob/HEAD/okf/SPEC.md) | An early (version 0.1) format from a Google Cloud repo for packing site content into linked markdown files that AI agents can read. | I've read it but don't use it yet. The repo says it is not an official Google product. |

## Research and guidance

| Source | What it is | How I use it |
|---|---|---|
| [GEO: Generative Engine Optimization (arXiv 2311.09735)](https://arxiv.org/abs/2311.09735) | A 2023 research paper that tested which page changes made AI answers cite a page more often, using the researchers' own test setup. | [`search-program`](../skills/search-program/SKILL.md) treats its findings as ideas to test, not proof of how ChatGPT or Google behave. |
| [Google's guide to AI features in Search](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide) | Google's own advice for showing up in AI Overviews and AI Mode, including what not to bother with. | [`page-review`](../skills/page-review/SKILL.md), [`ai-answer-audit`](../skills/ai-answer-audit/SKILL.md), [`search-console`](../skills/search-console/SKILL.md), and [`search-program`](../skills/search-program/SKILL.md) all follow it. |
