# Changelog

## 0.2.2 - 2026-11-28
- Tool repos and plugins renamed to `screaming-frog-agent-skills`, `ahrefs-agent-skills`, `profound-agent-skills`, and `dataforseo-agent-skills`; README links and marketplace entries updated.

## 0.2.1 - 2026-11-28
- Tool repos renamed to `jbrck/screaming-frog`, `jbrck/ahrefs`, `jbrck/profound`, and `jbrck/dataforseo`; README links and marketplace entries updated.

## 0.2.0 - 2026-11-28
- Packaged as a portable plugin: root `plugin.json` (Agent Plugins 1.0.0) for Hermes Agent, Cursor, and other Agent Plugins clients, plus `.claude-plugin/plugin.json` for Claude Code.
- Skills moved to `skills/<name>/`, because plugin loaders read only immediate children of `skills/`.
- Frontmatter follows the Agent Skills spec: `author` and `version` moved under `metadata`, `compatibility` added, block-style YAML only, and `metadata` values are plain strings (tags, related skills, and provenance included), so strict loaders such as `skills-ref` and Hermes Agent's plugin loader accept every skill.
- Skill text no longer names one agent's tools; it describes the action (run in a shell, read in a real browser).
- Validator checks the plugin manifests, flat skill layout, spec fields, and agent-specific tool names.
- Install docs cover Claude Code, Codex, Cursor, Hermes Agent, and any agent that reads `SKILL.md`.
- Claude Code marketplace `.claude-plugin/marketplace.json` lists aeo-seo and the four tool plugins.

## 0.1.0 - 2026-11-28
- First release: 11 skills under `skills/seo-aeo/` (now `skills/`), source registry, source checker, validator.
- Validator finds skills in every `skills/<category>/` folder and rejects duplicate skill names.
- Tool skills for Screaming Frog, Ahrefs, Profound, and DataForSEO live in their own repos and are named in `related_skills`.
- Sources checked 2026-11-28.
