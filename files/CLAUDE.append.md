## Docs beside files (all repos, incl. company repos) — full flow: `{HOME}/agent-rules/DOCS_FLOW.md`
- Every code file has `<folder>/_docs/<full file name>.md` (exempt: generated/data/lock/`__init__.py`/short config); every code folder a `README.md` (overview, file index, "Liên kết"); repo root `README.md` = MASTER; root `HANDOFF.md` = current state, one `## Nhánh: <branch>` per branch. Team-tracked README → agent README at `<folder>/_docs/README.md`. README/HANDOFF/_docs are globally git-ignored; never write agent notes into a tracked team README. Code keeps only short "why" comments.
- Read: `python {HOME}/agent-rules/readdoc.py <files>` (HANDOFF branch section + file docs, DOCS_FLOW §3); a doc older than its file → fix the doc first.
- Docs find, raw decides (§3b): never change code from the doc alone; read raw what you change + what it uses (whole file if ≤ ~300 lines, else the Bản đồ block); code beats doc; logic answers/reviews cite raw code/text; before changing a contract read the raw usages in "Được dùng bởi". Cross-repo links `<repo>:<path> — qua: <contract>` on BOTH sides (§4 rows 22-24).
- Update docs in the SAME turn as the change (§4 table); self-check §5 (`readdoc.py --check` after shell edits). Update HANDOFF.md whenever project state changes: the user closes sessions anytime. Every agent brief names the docs to read and update.
- Reply order: doc / README / HANDOFF / memory updates BEFORE the final answer; the final answer is the last text, with at most one short line on what was updated. If a Stop hook forces work after it, restate the key result in 1-3 lines.
- When these rules change: sync `~/.gemini/GEMINI.md`, then rerun `python {HOME}/agent-rules/build_setup_bundle.py`.

## Skills
- Hook `skill_router.py` suggests skills from `~/.claude/skill_routes.json`: load a suggested skill unless it clearly does not fit; say "Dùng skill: <name>" whenever one is used. No "1% chance" rule (superpowers off since 2026-12-17).
- User says a skill was missed, wrong or unneeded → add/fix/remove its row in `skill_routes.json` the same turn.

## Tools per project (plugins / MCP / claude.ai connectors) — details: `{HOME}/agent-rules/TOOLS_FLOW.md`
- All off machine-wide; a project enables only its approved list (MASTER `## Plugin / MCP`, written by `python {HOME}/.claude/hooks/project_tools.py apply`). The SessionStart hook says what is approved here.
- No section yet → propose ONCE before the first task, apply after OK; section exists → never ask again. A request needs a missing tool → stop before that part and propose (what, why, option, token cost). Check `project_tools.py catalog` before saying something can't be done. Never put MCP secrets in docs or the bundle.

## Memory
- Memory = user rules, corrections, confirmed approaches, standing decisions, pointers. One fact per file ≤1.5 KB, index line ≤200 chars; update, don't duplicate. Project state goes to project docs (HANDOFF); memory keeps a pointer. Project/domain memories are indexed in `projects-index.md`, not MEMORY.md.
- Save the moment the user states a rule or decision (Stop hook `memory_checkpoint.py` reminds; `memory_lint.py` checks, SessionStart --brief).
