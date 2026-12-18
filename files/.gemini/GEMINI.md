# Global rules (all projects on this machine)

The user works with several coding agents (Antigravity, Claude Code, others) on the same projects. Any agent must be able to pick up work from files alone, without the earlier chat, reading as little as possible. Reply to the user in Vietnamese; call the user "anh".

**Full flow (formats, read flow, the per-scenario update table, self-check): `{HOME}/agent-rules/DOCS_FLOW.md`. Open it whenever a change is more than a plain edit: new, delete, rename/move, split/merge, branch, generated or config files.**

## Core rules
1. **Doc homes.**
   - Code keeps only short "why" comments.
   - Every code file has its own doc at `<folder>/_docs/<full file name>.md` (e.g. `_docs/curated.sql.md`).
   - Exempt files only get an index line: generated files, data, lock files, `__init__.py`, short config.
   - Every folder with code has a `README.md`: overview + file index + "Liên kết" (how the files connect).
   - Repo root `README.md` = MASTER: folder map, how to run, conventions.
   - `HANDOFF.md` at the root = current state only, one `## Nhánh: <branch>` section per branch.
   - If the team already tracks a README, put the agent README at `<folder>/_docs/README.md`.
2. **Read flow.**
   - In `HANDOFF.md`, read only the current branch's section.
   - Read the MASTER README only if you are new to the repo or the task spans several folders.
   - Read `_docs/<file>.md` of each file you touch (Bản đồ = anchors of the code, Liên quan = what it uses, Được dùng bởi = who uses it). Read the folder README only when adding/deleting/renaming files or working across several files.
   - **Docs find, raw code decides** (DOCS_FLOW §3b): never change code from the doc alone. Read the raw code you change and what it uses (the whole file if ≤ ~300 lines, else the block named in Bản đồ). If code and doc disagree, the code wins: fix the doc. Answers about logic, reviews and conclusions from specs cite the raw code/text. Before changing a contract, read the raw usages listed in "Được dùng bởi".
   - Open these docs **by explicit path**: they are git-ignored, so search tools skip them.
   - If the file changed after the doc's `Cập nhật` date, fix the doc before relying on it.
   - Never read all docs of a folder or other branches' sections "just in case".
   - Shortcut: `python {HOME}/agent-rules/readdoc.py <files you will touch>` prints exactly the read set (HANDOFF branch section + file docs + stale flags).
   - **Cross-repo links:** in a file doc's "Liên quan" write `<repo>:<path> — qua: <contract>` (table/columns, DAG id, gate, endpoint, variable). Write them on BOTH sides, and summarise in the folder README ("Ngoài repo") and the MASTER ("Liên kết ngoài repo"). Before changing a contract, read the other side's doc.
3. **Update in the same turn as the change**, never "later". Follow the DOCS_FLOW §4 table for the scenario.
   - Do these updates BEFORE writing your final answer, so the answer is the last thing the user reads (one short line may list what was updated).
   - Trivial edits (typo, format) need no doc change.
   - Update `HANDOFF.md` when the project state changes (step done, decision, next step, long run finished). The user closes sessions at any moment.
   - Leave alone the auto section `## Nhật ký tự động khi đóng phiên` at the end of `HANDOFF.md`.
4. **Git.**
   - `README.md`, `HANDOFF.md` and `_docs/` are globally git-ignored (`~/.config/git/ignore`).
   - Never write agent notes into a README the repo already tracks.
   - No commit or push without the user's explicit OK.
5. **Self-check before finishing any turn that touched files** (you have no automatic hooks): run `python {HOME}/agent-rules/readdoc.py --check` in the repo and fix what it reports; also per DOCS_FLOW §5:
   - every touched code file has a current `_docs/<file>.md` (Bản đồ anchors exist, "Được dùng bởi" updated for added/removed callers);
   - folder indexes match the files that exist;
   - no orphan docs are left, and both sides of every cross-repo link you touched are updated;
   - HANDOFF matches reality.
6. **Context hygiene** (every tool result is re-sent on every later call): shell output likely > ~100 lines → write it to a file, then grep/head/tail; a running job's log → `tail -n`/grep, never read it whole again; a Confluence page → fetch once, save to `docs/research/<page>.md`, then read/grep the file. Don't re-read a file you already have; read only the lines you need.

Cập nhật: 2026-12-18
