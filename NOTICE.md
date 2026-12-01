# Provenance

This repository is an original skill set written by Justin Brock. The skill text, scripts, tests, and tools here were written for this repository. No skill file was copied from another project.

Other people's skill projects gave me some of the core ideas: a section order, a checklist item, a way to measure something. I liked those ideas, went to the official documentation, and wrote each skill from scratch. Each skill credits the people behind those ideas in its "Where the ideas came from" section, and in its frontmatter under `metadata.provenance` with the project, file, and idea. Those projects:

| Project | License | Copyright | Commit reviewed |
|---|---|---|---|
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | MIT | Copyright (c) 2025 Corey Haines | `2bf95edb4ebd37198ab7fd18b99ba95c2145ec64` |
| [nowork-studio/notfair-plugin](https://github.com/nowork-studio/notfair-plugin) | MIT | Copyright (c) 2026 Toprank Contributors | `be3a43233c8836525fafcfdb85f78fb08e56a43f` |
| [zubair-trabzada/geo-seo-claude](https://github.com/zubair-trabzada/geo-seo-claude) | MIT | Copyright (c) 2026 Zubair Trabzada | `989cae01e8ebbc42a9ec798eb9e7cb423f5ec89c` |
| [wespreadjam/openaeo](https://github.com/wespreadjam/openaeo) | MIT | Copyright (c) 2026 openaeo contributors | `7a580e6483da95d94522f4256ea52c9a9561b562` |
| [graphed-inc/marketing-skills](https://github.com/graphed-inc/marketing-skills) | MIT | Copyright (c) 2026 Graphed Inc. | `a06d78a49b3e1aa7f566c567234ffeef8436511e` |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | MIT | Copyright (c) 2026 agricidaniel | `b209a0976b2bf5b1363c537c2505a53c2680316f` |

All six projects are MIT licensed. If text from any of them is ever quoted here, the quote must be marked, the source file named in the skill's `metadata.provenance`, and the upstream copyright and permission notice added to this file.

## Documentation sources

Facts about search engines and AI crawlers come from the publishers' own documentation, listed with URLs and check dates in `sources/registry.json`. Skills cite them inline as `[S:<id>]`. Google Search Central documentation is published under CC BY 4.0, with code samples under Apache 2.0. Other publishers' pages are cited and summarized, not copied. Product names belong to their owners; this project is not affiliated with or endorsed by them.

## What's here

| Path | What it is |
|---|---|
| `skills/` | 11 skills, one folder each |
| `reference/` | Other people's skills, tools, standards, and research I read, with the core ideas I like from each |
| `plugin.json` | Agent Plugins 1.0.0 manifest |
| `.claude-plugin/` | Claude Code plugin manifest and the `ai-seo` marketplace |
| `sources/registry.json` | Every cited source, with the date it was last checked |
| `tools/check_sources.py` | Flags sources that changed since they were last read |
| `tools/validate_skills.py` | Checks frontmatter, citations, provenance, and private strings |
