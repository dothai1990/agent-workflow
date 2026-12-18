# TOOLS_FLOW: plugins, MCP servers and claude.ai connectors per project
Loaded on demand. `~/.claude/CLAUDE.md` keeps the short rules and a pointer here.
Cập nhật: 2026-12-18

## 1. Default: everything off machine-wide
- Local plugins: `enabledPlugins` false in `~/.claude/settings.json`.
- Plugins synced from the claude.ai account show as `<name>@synced` in `claude plugin list`. Only that name works: `claude plugin disable <name>@synced` (writes `"<name>@synced": false`). The marketplace name (e.g. `@knowledge-work-plugins`) has no effect on them.
- claude.ai connectors (Figma, Sheets, Claude Docs…): env `ENABLE_CLAUDEAI_MCP_SERVERS=false` in `~/.claude/settings.json`. A project that needs them sets `"true"` in `<repo>/.claude/settings.json` env.
- Built-in `claude-artifacts` (always fully loaded, ~6k tokens): `permissions.deny: ["mcp__claude-artifacts"]` in `~/.claude/settings.json`. A machine-level deny beats project settings: remove the line to use it again.
- Measure without opening a session: `MSYS_NO_PATHCONV=1 claude -p "/context"` (Git Bash rewrites a bare `/context` into a path). Tool search stays on without MCP; `ENABLE_TOOL_SEARCH` changed nothing (tested 2026-12-18). Built-in tool cost (~27k on 2.1.352) is fixed by the Claude Code version.
- MCP servers of the user: catalog `~/.claude/mcp_catalog.json` (holds secrets, this machine only).

## 2. Per project: approved list
- MASTER README section `## Plugin / MCP`, written only by `python ~/.claude/hooks/project_tools.py apply <root> --plugins .. --mcp .. --ui .. --note ..` (catalog: `project_tools.py catalog`, state: `status <root>`). It writes `<root>/.claude/settings.local.json` and `<root>/.mcp.json` (refuses if `.mcp.json` is not git-ignored). Effective from the next session.
- The SessionStart hook says what is approved in the current project.
- No section yet → before the first task propose ONCE (may be "none") with the skills that fit; apply after the user's OK. Section exists → never ask again.

## 3. Mid-project gaps
- `skill_router` flags requests that match a tool this project has not approved (rows with "tool" in `~/.claude/skill_routes.json`; add trigger words there when the user says a tool was missed).
- When a request needs something the project lacks (an MCP/plugin from the catalog, or no skill fits): stop before that part and propose in a short block: what is missing, why, the option (enable X / write skill Y + router row / install Z) and its token cost. On OK: apply (say it takes effect next session) or create the skill + router row. Don't propose when existing tools cover the need.
- UI-only items (claude.ai connectors, claude.ai skills, synced plugins) are in `mcp_catalog.json` "ui_only" with a "how" step; `skill_router` "ui" rows flag them. If the session lacks one, give the user the "how" line; record per project with `apply --ui`.
- Before saying something can't be done, check `project_tools.py catalog`: if a disabled item covers it, propose enabling it.
- Never put MCP secrets into READMEs, docs or the setup bundle.

## 4. Why
Each loaded MCP/plugin/skill costs tokens in every session prefix. Normal MCP tools load only their names (schemas fetched on demand via ToolSearch), skills only one description line; the expensive parts are server instructions, always-loaded built-ins and synced plugins with many servers. Measured 2026-12-18: preload ~50k → ~43k after disabling synced plugins and claude.ai connectors.
