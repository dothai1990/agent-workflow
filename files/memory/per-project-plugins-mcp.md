---
name: per-project-plugins-mcp
description: Plugins/MCP off globally; propose once per project, record approved list in MASTER README "## Plugin / MCP", never re-ask
metadata:
  type: feedback
  modified: 2026-12-17T00:00:00Z
---

User rule 2026-12-17: turn off all plugins and MCP servers machine-wide. For each project, propose the plugins/MCP it needs ONCE; after the user approves, record the list in the project's MASTER README section `## Plugin / MCP` and enable them only for that project (local scope, not committed). If the section exists, do not ask again; change it only when the user asks.
Implemented 2026-12-17: catalog ~/.claude/mcp_catalog.json, `hooks/project_tools.py` (hook/catalog/status/apply), rules in CLAUDE.md 'Tools per project'. Mid-project gaps (missing MCP/plugin/skill) → propose, apply after OK (user approved); skill_router `tool` rows auto-flag unapproved tools; UI-only items (claude.ai connectors/skills, synced plugins) are catalog `ui_only` + router `ui` rows with a 'how' step; the user switches them in the UI.

**Why:** cut the fixed per-session tokens of unused tool lists/skills without re-asking the user every session.
**How to apply:** at the start of work in a project, open its MASTER README by path; no `## Plugin / MCP` section → propose once; never write MCP secrets into READMEs or the setup bundle. Related: [[folder-readme-docs]], [[optimize-not-cap-tokens]].
