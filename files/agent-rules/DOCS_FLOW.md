# DOCS_FLOW: how agents read and update HANDOFF.md, README.md and _docs/<file>.md

Shared by every coding agent on this machine (Claude Code, Antigravity/agy, Codex, others). Goal: any agent can pick up any task from files alone, reading as little as possible.
Loaded on demand. `~/.claude/CLAUDE.md` and `~/.gemini/GEMINI.md` hold only the short core rules plus a pointer here.
Cập nhật: 2026-12-17 (v2.2: Bản đồ + Được dùng bởi, README only when needed, read-raw rules §3b)

## 1. The doc types

| Doc | Answers | Location | Changes when |
|---|---|---|---|
| **MASTER README** | What the repo is, the folder map (one line per folder), how to run, conventions | Repo root `README.md` (if the repo already tracks one: `_docs/README.md` at the root) | A folder is added/removed/renamed, or the run/conventions change |
| **Folder README** | What this folder does, index of its files, **how the files link** (flow, who calls/reads whom) | `<folder>/README.md` (if tracked by the team: `<folder>/_docs/README.md`) | A file is added/removed/renamed in the folder, or links/flow change |
| **File doc** | Everything about ONE code file: purpose, inputs/outputs, logic, decisions + why, gotchas | `<folder>/_docs/<full file name>.md`, e.g. `models/_docs/curated.sql.md` | The file's behaviour, inputs/outputs or decisions change |
| **HANDOFF.md** | Where are we, next step, waiting on the user, how to run/verify | Repo/project root (some old projects: `docs/HANDOFF.md`) | Project **state** changes (not on every edit) |

- **Every code file has its own file doc.** Exceptions (index line in the folder README only, no file doc): generated files, data, images, lock files, `__init__.py`, and short config (≈ ≤ 15 lines). Important config may still get a file doc.
- **Every folder holding documented code files has a folder README.** A folder with only exempt files gets one line in its parent's README instead.
- File doc name = exact file name + `.md` (`base__x.v2.sql` → `_docs/base__x.v2.sql.md`). Strip `.md` to get back the code file, which makes orphan checks exact.
- **Git:** `README.md`, `HANDOFF.md` and `_docs/` are globally git-ignored (`~/.config/git/ignore`), so agent docs stay local and are never committed.
  - READMEs a repo already tracks stay tracked. Never write agent notes into them; use `<folder>/_docs/README.md` instead.
  - Do not name anything `docs/` for this purpose: many projects have a real `docs/` folder.
- Search tools skip ignored files: always open these docs **by path**.

## 2. Formats

### MASTER README
```
# <repo>
<3-5 lines: what the repo is, main flow>

| Folder | Purpose (one line) |
|---|---|
| sales_model/ | dbt project: landing → base → staging → marts |

## Chạy / kiểm tra
<exact commands, profiles, env>
## Quy ước
<naming, branching, cost limits, anything every task must respect>
## Liên kết ngoài repo
- <folder/file here> ↔ <other-repo>:<path> — qua: <contract: table / DAG id / gate / API / variable>
## Plugin / MCP                (Claude: written only by `~/.claude/hooks/project_tools.py apply` after the user approves)
- Plugin: … | MCP: … | Connector claude.ai: bật/tắt | Ghi chú | Duyệt: date
Cập nhật: YYYY-MM-DD
```

### Folder README
```
# <folder>
<3-5 lines: what this folder does>

| File | Purpose (one line) | Doc |
|---|---|---|
| curated.sql | Main table, 1 row per applicant | _docs/curated.sql.md |
| sources.yaml | Source definitions (config) | — |
| sub/ | Staging models | sub/README.md |

## Liên kết
<how the files connect: data flow, call order, who reads/writes what; cross-folder links>
Ngoài repo: <other-repo>:<path> — qua: <contract>      (one line each, if any)
Cập nhật: YYYY-MM-DD
```
Keep it short (≈ ≤ 100 lines). Details belong in file docs.

### File doc `_docs/<file>.md`
```
# <file name>
- Mục đích:
- Đầu vào / đầu ra:
- Logic chính:
- Quyết định + lý do:
- Lưu ý:
- Bản đồ:                    (files > ~300 lines; one line per function / class / CTE / block)
  - `<name>`: <what it does, one line>
- Liên quan:                 (what this file uses)
  - ../other/file.sql                                  (same repo: relative path)
  - <other-repo>:<path from that repo's root>          (other repo, e.g. other-repo:pipeline/dags/x/dag.py)
    — qua: <contract: table `schema.table`, DAG id, gate, API endpoint, variable, column names>
- Được dùng bởi:             (who calls / reads / depends on this file; same notation, incl. other repos)
  - ../marts/x.sql — qua: columns a, b
- Cập nhật: YYYY-MM-DD
```
Extra subsections are allowed (algorithm, parameters, examples, cost).
- **Bản đồ** names anchors (function, class, CTE, macro, section heading), **never line numbers**: lines move with every edit, names do not. It tells the agent which part of the code to open.
- **Được dùng bởi** lets the agent see the impact of a change without grepping the whole repo. Keep it current when you add or remove a caller (write it on the callee's doc whenever you add a "Liên quan" link elsewhere).
- Keep a file doc ≈ ≤ 80 lines. Longer → move detail into code comments' "why" or split the subsections.

#### Cross-repo links
- Notation `repo:path`. `repo` = the repo's folder name, `path` = from that repo's root. Repos are expected side by side under the same parent folder.
- Always write **"— qua: <contract>"**. The contract (table, columns, DAG id, gate, endpoint, variable) tells the next agent what breaks on the other side. Paths can change; the contract is the real dependency.
- **Write both sides:** this doc's "Liên quan", the other file's "Được dùng bởi". If the other repo has no doc for that file yet, create it (and its folder README line) when you add the link.
- Summarise in the folder README ("Ngoài repo: …") and in the MASTER's "Liên kết ngoài repo".

### HANDOFF.md
```
# HANDOFF: <project>
<1-2 lines: what the project is; link to SPEC/docs>

## Nhánh: <branch>          (non-git project: "## Trạng thái")
- Đang ở đâu:
- Bước tiếp:
- Chờ anh quyết:
- Chạy / kiểm tra: (exact commands)
- Cập nhật: YYYY-MM-DD HH:MM

## Nhật ký tự động khi đóng phiên      (written by a script, do not edit)
```
- Current state only. History, results and logs go to the project's `docs/` folder (e.g. `docs/lab/*_LOG.md`).
- One section per **active** branch. Remove a section once its branch is merged or deleted, after moving anything still useful to the target branch's section.

## 3. Read flow (start of a task)
0. **Shortcut:** `python <HOME>/agent-rules/readdoc.py <files you will touch>` prints steps 1, 3 and 6 in one call.
1. **HANDOFF:** read only the current branch's section (`git branch --show-current`; non-git: `## Trạng thái`).
2. **MASTER README:** only when the task is new to you in this repo or spans several folders.
3. **File docs** `_docs/<file>.md` of the files you will touch: purpose, decisions, Bản đồ, Liên quan, Được dùng bởi.
4. **Folder README:** only when the task adds/deletes/renames/moves files, spans several files of the folder, or the file has no file doc yet. A plain edit of one documented file does not need it.
5. **Linked files:** read their file docs only if "Liên quan" / "Được dùng bởi" points to them and the task needs them (e.g. you change a column or signature that a caller uses). If your change touches a cross-repo **contract** (table, columns, DAG id, gate, endpoint, variable), open the other side's file doc (`<parent>/<repo>/<path dir>/_docs/<file>.md`) before changing it.
6. **Staleness check:** if a file changed after its doc's `Cập nhật` date (`git log -1 --format=%cs -- <file>`, or mtime), skim the code and fix the doc **before** relying on it. This catches the user's edits, other agents, `git pull`, merges and reverts.
7. Never read all file docs of a folder, or other branches' HANDOFF sections, "just in case".
8. Then read the **raw code** you will change, per §3b.

## 3b. Docs find, raw code decides (accuracy rules)
Docs save the search, not the reading. A doc is a summary and can be incomplete, wrong or old.
1. **Never change code from the doc alone.** Read the raw text of the part you change plus what it directly uses: the whole function / CTE / macro, the names it calls, the imports or refs involved.
2. **Doc and code disagree → the code wins.** Fix the doc in the same turn.
3. **Small file (≈ ≤ 300 lines): read it whole.** Reading it all is cheaper than a wrong edit. Partial reads (by Bản đồ anchor: grep the name, read that block) are for large files only.
4. **Questions about logic** ("how is this column computed", review, compare with a spec, root cause of a bug): answer from the raw code, citing file + function/CTE. The doc only says where to look.
5. **Documents (spec, Confluence, regulations, tickets):** when you conclude or answer from them, quote the original sentence and its section. A summary is never the source.
6. **Changing a contract** (signature, column, table, gate, endpoint): open each entry of "Được dùng bởi" in raw form, at least the lines that use it, before declaring the change safe.

## 4. Update flow per scenario
Do these in the **same turn** as the change. `—` = nothing to do.

| # | Scenario | File doc `_docs/<file>.md` | Folder README | MASTER / HANDOFF |
|---|---|---|---|---|
| 1 | Edit that changes behaviour, inputs/outputs or a decision | Update + date (Bản đồ if anchors changed; callee's "Được dùng bởi" if a dependency was added/removed) | Only if links/flow or the one-line purpose changed | HANDOFF only if project state changed |
| 2 | Trivial edit (typo, format, local rename) | — | — | — |
| 3 | New code file | Create; add it to "Được dùng bởi" of the files it uses | Add index line (+ "Liên kết" if it connects to others) | HANDOFF if it completes a step / adds a run command |
| 4 | New exempt file (config, data, generated) | — | Add index line (Doc = —) | — |
| 5 | New folder with code | Create file docs | Create its README; add a line in the parent README | MASTER: add the folder line if top-level |
| 6 | New project / repo | Create | Create | Create the MASTER README + HANDOFF |
| 7 | Delete a file | Delete its doc | Remove index line; fix "Liên kết"; fix "Liên quan" / "Được dùng bởi" in other docs that mention it. Empty folder → delete its README and the parent's line | HANDOFF: one line if it reflects a decision. Failed approach → add a line under "Quyết định" in the folder README so nobody retries it |
| 8 | Rename / move a file | Rename/move the doc with it (new `_docs/`) | Fix both folders' indexes and links; fix "Liên quan" / "Được dùng bởi" mentions | Fix paths/commands in HANDOFF |
| 9 | Rename / move a folder | Its `_docs/` moves with it | Its README moves with it; fix the old and new parents | MASTER folder map; HANDOFF paths |
| 10 | Split one file into several | One doc per new file; delete the old one | Index + links; "Quyết định": why split | HANDOFF if state changed |
| 11 | Merge files into one | Merge the docs, delete the leftovers | Index + links; why merged | Same |
| 12 | Bulk change (refactor, shared rename, formatter) | Only docs whose content really changed | Only if links changed | HANDOFF one line if it was a planned step |
| 13 | Change from outside (user, `git pull`/merge, another agent) | Fixed via the §3 staleness check the next time you touch the file | Same | Fix the HANDOFF section if it no longer matches reality |
| 14 | Revert (`git restore/checkout/revert`) | Bring the doc back in line with the code | Same | Note it if it undoes a recorded step |
| 15 | Switch branch | — | — | Read the new branch's section; create it if missing |
| 16 | Create a branch | — | — | New section: base branch, purpose |
| 17 | Merge / delete a branch | Docs marked "(chỉ ở nhánh X)": drop the marker after merge, delete if dropped | Same | Fold the useful parts into the target branch's section; delete the old section |
| 18 | Branch-only behaviour | Mark "(chỉ ở nhánh X)" | — | — |
| 19 | Long run finished / result in | — | — | HANDOFF: result in one line + pointer to the result file/log |
| 20 | Decision with no code change | "Quyết định" of the affected file | — | HANDOFF: move from "Chờ anh quyết" to the state |
| 21 | Folder README grows past ≈ 100 lines | Move details into file docs | Trim to overview + index + links; or split into subfolders | — |
| 22 | New cross-repo dependency | Add `repo:path — qua: <contract>`: "Liên quan" on the user side, "Được dùng bởi" on the used side (create the other side's doc if missing) | "Ngoài repo" line on both sides | Both MASTERs: "Liên kết ngoài repo" line |
| 23 | Contract changed (rename table/column, gate, DAG id, endpoint, variable) | Update both sides' docs | Both sides if the line changes | Both MASTERs; **other repo's HANDOFF**: what must be done there (redeploy DAG, update query…) |
| 24 | Rename / move / delete a file that has cross-repo links | Fix or remove the link in the other side's doc | Fix "Ngoài repo" lines | Other repo's HANDOFF if work is needed there |

## 5. End-of-turn self-check (every agent, every turn that touched files)
1. Every created/edited code file has a current `_docs/<file>.md` (`Cập nhật` = today), unless it is exempt. Its Bản đồ still names existing anchors; "Được dùng bởi" lists the callers you added or removed (and the callee docs of any "Liên quan" link you added).
2. Every folder index lists every file that exists and nothing that doesn't. No orphan `_docs/*.md` remains after a delete/rename/move.
3. "Liên kết" / "Liên quan" still name existing files, including `repo:path` links to other repos. Both sides of every cross-repo link you touched are updated.
4. The HANDOFF branch section matches reality if the project state changed this turn.

## 6. Tools
| Tool | Status | What it does |
|---|---|---|
| Claude Stop hook `docs_freshness.py` | live | Edited code files: missing/stale `_docs/<file>.md` (exempt files: a folder-README index line is enough), file missing from the folder index, orphan `_docs/*.md` in touched folders, stale/missing HANDOFF.md, broken `repo:path` links (repos found side by side) in the docs checked or edited this turn |
| Claude SessionEnd hook `session_end_log.py` | live | No-model safety entry at the end of HANDOFF.md |
| `agent-rules/scaffold_docs.py <repo> [--write]` | live | One-time skeleton: MASTER + folder READMEs with file index, no model, never overwrites. File docs are then written on first touch |
| `agent-rules/first_run.py <root>... [--write]` | live | First run on a machine: setup check + scaffold every git repo under the roots (skips worktrees), git status checked before/after |
| `agent-rules/readdoc.py <file>... [--readme] [--master]` | live | Prints the read set in one call: HANDOFF branch section + each file doc with a STALE flag + how to read the code (whole / by Bản đồ). Folder README and MASTER only on request |
| `agent-rules/readdoc.py --check [file...]` | live | Same checks as the hook (`check_files`), for any agent; no files → every file changed per `git status` (sees shell edits). Exit 1 on problems |
| Antigravity / Codex / others | no hooks | Run `readdoc.py --check` before finishing; follow §5 |

## 7. Why this saves reading and tokens
- A task reads roughly: the HANDOFF section (~200-400 tokens), one file doc per touched file (~300-1,000), the folder README only when needed (~300-600), then only the raw code it changes (whole file if small, the named block if large). Versus 10-50k to rebuild context by searching and reading code.
- Bản đồ cuts the raw read of large files to the block that matters; Được dùng bởi replaces repo-wide greps for impact. Accuracy is kept by §3b: what is changed or concluded is always read raw.
- One doc file per code file: a direct open with no section hunting, the same for every agent; parallel agents rarely edit the same doc; rename/delete moves a pair.
- The write cost is a few lines per behaviour change, and none for trivial edits.
- Risk: a doc that is stale but trusted. Mitigations: the §3 staleness check, the §5 self-check, and the hooks.
