# SETUP: agent docs / HANDOFF / memory workflow (bộ cài đặt cho máy khác)

**For the agent reading this:** the user ("anh"; reply in Vietnamese and call yourself "chú") wants this machine set up exactly like their main machine. Follow the steps in order, adapt only what the environment forces (paths, OS, python command), and report back with what you did and the verification output. Do not skip the verification.
Generated from the live files on the main machine by `agent-rules/build_setup_bundle.py` (2026-12-17, DOCS_FLOW v2). Appendices A–C hold the exact file contents.

## 0. What this sets up and why (decisions made by the user on 2026-12-16..17)
1. **Memory stays plain Markdown.**
   - Claude Code's auto-memory loads `MEMORY.md` every session; a DB or vector store would need explicit tool calls and recall less.
   - Revisit local FTS/vector search only past ~300 memories. No cloud memory services: work data may be sensitive.
   - Memory = rules, corrections, confirmed approaches, standing decisions, pointers. One fact per file, ≤1.5 KB, written in English (fewer tokens; recall is semantic).
   - Project state and logs live in the project's docs; memory keeps only a pointer.
2. **Docs beside files, not long comments (DOCS_FLOW v2).**
   - Every code file has its own doc `<folder>/_docs/<full file name>.md` (e.g. `_docs/curated.sql.md`; the name keeps the extension, so reverse lookup is exact). Exempt files (config/data/generated/`__init__.py`) get only an index line.
   - Every folder with code has a `README.md` = overview + file index + "Liên kết" (how the files connect). The repo root `README.md` is the MASTER (folder map, how to run, conventions).
   - If a README is already tracked by the team, the agent README goes to `<folder>/_docs/README.md`.
   - The doc folder is `_docs/`, not `docs/`: on the main machine 42 project folders were already named `docs`, so ignoring `docs/` would hide real docs.
   - Docs are updated in the same turn as the change. This applies to all repos, including company repos.
   - The user dropped an earlier rule "dbt business rules inline in SQL with why-comments + B1–B4 layout". If such a memory exists, delete it.
3. **README.md, HANDOFF.md and `_docs/` are globally git-ignored**, so agent docs stay local. Never write agent notes into a README the repo already tracks.
4. **HANDOFF.md** at the project root holds the current state only, with one section per git branch.
   - It is updated whenever project state changes, because the user closes sessions at any moment.
   - A SessionEnd script adds a no-model safety entry at the end.
5. **Minimal reading:**
   - In `HANDOFF.md`, read only the current branch's section.
   - Read the MASTER only when new to the repo or the task spans several folders.
   - Read `_docs/<file>.md` of each touched file (Bản đồ, Liên quan, Được dùng bởi); the folder README only for add/delete/rename or multi-file work. `readdoc.py <files>` prints this read set in one call.
   - Docs find, raw code decides (DOCS_FLOW §3b): what you change or conclude is always read raw.
   - If a file changed after its doc's `Cập nhật` date, fix the doc first.
   - Full flow with a 24-scenario update table: `DOCS_FLOW.md` (Appendix A).
6. **Hooks (Claude Code)**:
   - `memory_checkpoint.py prompt` (UserPromptSubmit) + `memory_checkpoint.py` (Stop, safety net): reminds at prompt time to save rules/decisions before writing the final answer, so the answer stays the last text; the Stop part blocks only if that reminder did not run and nothing was saved.
   - `docs_freshness.py` (Stop): flags edited code files with a missing/older `_docs/<file>.md`, files missing from the folder index, orphan `_docs/*.md`, and a stale or missing HANDOFF.md.
   - `session_end_log.py` (SessionEnd).
   - `skill_router.py` (UserPromptSubmit `prompt` + PostToolUse Edit|Write|MultiEdit `file`): routes from the table `{HOME}/.claude/skill_routes.json`, once per session per item. Row kinds: `skill` (load it), `tool` (MCP the project has not approved → propose), `ui` (claude.ai connector/skill or synced plugin switched on in the UI → use it if present, else give the user the `how` step).
   - `delegate_reminder.py` (UserPromptSubmit): one-line delegation reminder on prompt 1 and every 10th (the full rule is in CLAUDE.md).
   - `context_budget.py` (PostToolUse, all tools): counts tool calls per subagent / main session; nudges a subagent to report at ~60 calls (then every 20) and the main session to update HANDOFF + start fresh at ~300 (then every 100); flags shell output > 3k tokens, re-read logs or files, and whole or repeated Confluence pages. Silent otherwise.
   - `memory_lint.py --brief` (SessionStart).
   - `project_tools.py hook` (SessionStart): says which plugins/MCP the project has approved, or asks the agent to propose once (§4b).
   - Every hook fails open and blocks at most once per user turn.
7. **Other agents** (Antigravity app + `agy` CLI) get the same rules through `~/.gemini/GEMINI.md`, a short core that points to `DOCS_FLOW.md`. They have no hooks, so they self-check by hand.
8. **Open items, not decided yet. Do NOT implement them; just know they exist:**
   - Branch-aware `session_end_log` (planned).
   - Branch strategy: per-branch HANDOFF sections (chosen by default, user may change).
9. **Main-machine-only work (do not repeat here):** slimming oversized project memories.

## 1. Detect the environment (write the values down)
| Placeholder | Meaning | How to find it |
|---|---|---|
| `{HOME}` | User home folder, forward slashes (e.g. `C:/Users/alice`, `/home/alice`) | `python -c "import pathlib;print(pathlib.Path.home().as_posix())"` |
| `{MEMORY_DIR}` | Claude Code auto-memory folder for the user's usual working directory | Your system prompt names it (`~/.claude/projects/<slug of cwd>/memory/`). If you are not Claude Code, ask the user. |
| python command | `python` or `python3` | Whichever runs Python ≥ 3.8 |

- Replace every `{HOME}` and `{MEMORY_DIR}` in the appendix contents with the real values **before** writing the files.
- If the python command is not `python`, also change it in the settings commands (step 4).
- Before overwriting anything, look at the target.
  - Back up `settings.json`, `CLAUDE.md` and `GEMINI.md` as `<name>.bak-<yyyymmdd>`.
  - Append to existing files; never replace them.

## 2. Global git ignore
```
git config --global --get core.excludesFile     # if set, append to that file instead
```
Otherwise create `{HOME}/.config/git/ignore` with:
```
# Agent folder docs are local-only (user decision 2026-12-16). Files already tracked stay tracked.
README.md
HANDOFF.md
_docs/
```
and run `git config --global core.excludesFile {HOME}/.config/git/ignore`.
Check in any repo: `git check-ignore -v --no-index some/dir/README.md` must name that file.

## 3. Create the files from Appendix A
- `{HOME}/agent-rules/DOCS_FLOW.md`
- The scripts in `{HOME}/.claude/hooks/`: `hooklib.py`, `memory_checkpoint.py`, `docs_freshness.py`, `session_end_log.py`, `memory_lint.py`, `skill_router.py`, `project_tools.py`, `delegate_reminder.py`, `context_budget.py`; the table `{HOME}/.claude/skill_routes.json`; `{HOME}/agent-rules/readdoc.py`, `scaffold_docs.py`, `first_run.py`.

Path constants inside the scripts:
- `HOME`, `MEMORY_DIR` / `MEM`, and the skip prefixes `.claude/projects`, `.claude/plans`, `AppData`. On Linux/macOS, `AppData` simply never matches. Keep it, or replace it with the platform's temp root.
- If the machine's memory folder or home differs from the placeholders' meaning, fix these constants. Paths are compared case-insensitively on Windows via `normcase`.

Also create the hooks' folder README and file docs from Appendix A: `{HOME}/.claude/hooks/README.md` and `{HOME}/.claude/hooks/_docs/*.md`. The README also lists four older hooks from the main machine (agent_model_guard, delegate_reminder, bg_wait_guard, wait_bg). Keep those rows only if the files exist here.

## 4b. Plugins / MCP / skills: all off, enabled per project (catalog by hand, never copied)
Goal: fewer tokens loaded every session (measured on the main machine: plugin/MCP/skill lists were ~20k of ~49k), while anything switched off can still be called when needed.
1. **Installed plugins:** in `{HOME}/.claude/settings.json` set `enabledPlugins` to `false` for each (on the main machine: `superpowers@superpowers-dev`, `i-have-adhd@i-have-adhd`). Do NOT set `ENABLE_CLAUDEAI_MCP_SERVERS` (tried: no effect).
2. **User-scope MCP servers** (`mcpServers` in `~/.claude.json`): move each into `{HOME}/.claude/mcp_catalog.json`, then empty `mcpServers`. Back up `~/.claude.json` first. Format:
   `{"plugins": {"<name@marketplace>": "<what>"}, "mcp": {"<server>": {"what": "<one line>", "config": {<the server's config>}}}, "ui_only": {"<name>": {"kind": "connector|skill|plugin", "what": "<one line>", "how": "<where the user clicks to enable it>"}}}`
   `ui_only` = the same list as the `ui` rows of `skill_routes.json` (copy names, why → what, how).
3. **UI-only items** (the script cannot switch them): ask the user to
   - turn off claude.ai connectors not needed everywhere (Figma, Google Sheets, Claude Docs, Artifacts): claude.ai → Settings → Connectors. These are account-wide: if the user already did it from the main machine, skip.
   - synced plugins (figma, design, bio-research): the agent can do it: `claude plugin list` shows them as `<name>@synced`; run `claude plugin disable <name>@synced` (the marketplace name has no effect). Also set env `ENABLE_CLAUDEAI_MCP_SERVERS=false` and `permissions.deny: ["mcp__claude-artifacts"]` in `{HOME}/.claude/settings.json` (details: `{HOME}/agent-rules/TOOLS_FLOW.md` §1).
   - turn off unused claude.ai skills (widgets, computer-use, chrome, browser, deep-research, google-workspace, morning, import-memory): claude.ai → Settings. Account-wide, like connectors.
4. The catalog holds tokens: keep it on this machine only. Add `.mcp.json`, `.claude/settings.local.json` and `.claude/next-session.md` to the global git ignore.
5. Per project, `project_tools.py apply <root> --plugins .. --mcp .. --ui .. --note ..` enables the approved list and writes the MASTER section `## Plugin / MCP` (UI items are recorded only). Rules: CLAUDE.md "Skills" and "Tools per project" (Appendix B).
6. **Skills:** copy `files/.claude/skills/*` (zip only) to `{HOME}/.claude/skills/`. Remove rows of `skill_routes.json` whose skill does not exist on this machine.
7. **VS Code "continue" hotkey** (if the user works in VS Code): check `ctrl+alt+n` is free. The agent runs `{HOME}/agent-rules/next_session.py` when a round ends (hook `context_budget.py` reminds at ~300 calls): it writes `.claude/next-session.md` and the `ctrl+alt+n` binding in `%APPDATA%/Code/User/keybindings.json`, which opens a new Claude tab prefilled with the full HANDOFF path. On macOS/Linux fix `KEYS` in the script.
8. **Speed:** register every hook (all are stdlib-only; `hooklib` is found via `sys.path.insert`) with the full path of python.exe plus `-I -S` (skips `site`; ~0.3 s instead of ~2 s on Windows).
9. **Check:** in a new session run `/context`: MCP tools, MCP instructions and Skills should be small; then send a prompt that matches one of your `tool` / `ui` rows inside a project: the router must flag it.

## 4. Register the hooks in `{HOME}/.claude/settings.json` (merge, idempotent)
Run this with the python command (fix `PY` and `H` first):
```python
import json, os
PY = "python"; H = "{HOME}/.claude/hooks"
p = os.path.expanduser("~/.claude/settings.json")
d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
hooks = d.setdefault("hooks", {})
want = {
    "Stop": ["memory_checkpoint.py", "docs_freshness.py"],
    "SessionEnd": ["session_end_log.py"],
    "SessionStart": ["memory_lint.py --brief", "project_tools.py hook"],
    "UserPromptSubmit": ["delegate_reminder.py", "skill_router.py prompt", "memory_checkpoint.py prompt"],
    "PostToolUse": ["context_budget.py"],
}
for event, scripts in want.items():
    lst = hooks.setdefault(event, [])
    have = json.dumps(lst)
    for s in scripts:
        if s.split()[0] not in have:
            lst.append({"hooks": [{"type": "command", "command": "%s %s/%s" % (PY, H, s), "timeout": 15}]})
post = hooks.setdefault("PostToolUse", [])
if "skill_router.py file" not in json.dumps(post):
    post.append({"matcher": "Edit|Write|MultiEdit",
                 "hooks": [{"type": "command", "command": "%s %s/skill_router.py file" % (PY, H), "timeout": 10}]})
json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(json.dumps(hooks, indent=1, ensure_ascii=False))
```
Hooks take effect in the next session.

## 5. CLAUDE.md
Append Appendix B to `{HOME}/.claude/CLAUDE.md` (create the file if missing). If it already has sections with the same headings, merge them rather than duplicate.

## 6. Memory
- Put the five files of Appendix C in `{MEMORY_DIR}` and append their index lines to `{MEMORY_DIR}/MEMORY.md`.
- Skip any file whose fact is already covered by an existing memory; update that memory instead.
- Delete a memory about "dbt rules inline + why-comment / B1–B4" if one exists, together with its index line.
- `antigravity-rules-file.md` mentions the main machine's agy path. Fix the path, or drop the file if Antigravity is not installed.

## 7. Antigravity / agy (only if `{HOME}/.gemini` exists or `agy` is on PATH)
Write Appendix A's `GEMINI.md` to `{HOME}/.gemini/GEMINI.md`. If that file already has content, append ours under a heading instead of overwriting.
Verify by asking the agent without tools (headless agy auto-denies tool use):
```
agy -p "Do NOT use any tool. From the global rules in your context only, in Vietnamese, max 8 lines: what must you read before working in a project, and what must you update after editing a file? If none, say KHONG THAY QUY TAC." --mode plan --print-timeout 240s
```
It must restate the HANDOFF / README section rules.

## 8. Verify (paste the output in your report)
1. `python {HOME}/.claude/hooks/memory_lint.py`: no ERROR lines about the five new memories.
2. Hook test with a fake transcript. Run it from `{HOME}`, then delete the folder and the state files:
```python
import json, os, subprocess, tempfile, shutil
H = os.path.expanduser("~/.claude/hooks"); base = os.path.join(os.path.expanduser("~"), "hooktest_tmp")
proj = os.path.join(base, "proj"); os.makedirs(os.path.join(proj, ".git"), exist_ok=True); os.makedirs(os.path.join(proj, "src"), exist_ok=True)
f = os.path.join(proj, "src", "a.py").replace("\\", "/"); open(f, "w").write("x\n")
rows = [{"type": "user", "uuid": "u1", "origin": {"kind": "human"}, "message": {"content": "từ giờ luôn làm X"}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Write", "input": {"file_path": f}}]}}]
t = os.path.join(base, "t.jsonl"); open(t, "w", encoding="utf-8").write("\n".join(json.dumps(r, ensure_ascii=False) for r in rows))
def run(script, sid, extra=""):
    inp = json.dumps({"transcript_path": t, "session_id": sid, "reason": "test"})
    return subprocess.run(["python", os.path.join(H, script)] + extra.split(), input=inp, capture_output=True, text=True, encoding="utf-8").stdout
print("memory_checkpoint blocks:", '"block"' in run("memory_checkpoint.py", "tstA"))
print("second call silent:", run("memory_checkpoint.py", "tstA") == "")
print("docs_freshness blocks (no README, no HANDOFF):", '"block"' in run("docs_freshness.py", "tstB"))
run("session_end_log.py", "tstC12345")
print("HANDOFF auto entry:", "Nhật ký tự động" in open(os.path.join(proj, "HANDOFF.md"), encoding="utf-8").read())
shutil.rmtree(base)
for d in ("memory-checkpoint", "docs-freshness"):
    for n in ("tstA", "tstB"):
        try: os.remove(os.path.join(tempfile.gettempdir(), "claude-hooks", d, n + ".json"))
        except OSError: pass
```
All four lines must print `True`.

3. In a new Claude Code session, confirm the SessionStart line from `memory_lint` appears only when there are issues.

## 8b. First run: README skeletons for the user's repos (required)
1. Ask the user where their repos live (for example `{HOME}/PycharmProjects`, `D:/output`). Don't guess drives.
2. Dry run: `python {HOME}/agent-rules/first_run.py <root> [<root> ...]`.
   - The setup check must be all `OK`. If anything is `MISS`, finish steps 2–5 and rerun. The script writes nothing while the setup is incomplete.
   - Show the user the per-repo table: code / exempt / generated, READMEs to create.
   - Git worktrees are skipped by default (`--include-worktrees` to add them).
3. After the user's OK: run the same command with `--write`. Every repo line must say `git status unchanged`. If one says `CHANGED`, stop and fix the git ignore setup.
4. No model is used, and existing READMEs are never overwritten. File docs `_docs/<file>.md` are NOT created now. They are written the first time a file is worked on (DOCS_FLOW §4; the Claude hook reminds).
5. A repo whose generated files have no "generated / do not edit" header shows them as code. Mention this to the user if the generated count looks too low.

## 9. Report to the user
Write it in Vietnamese and keep it short:
- what was created, appended or merged (paths);
- the backups made;
- anything adapted (paths, python command, skipped Antigravity);
- the verification output, and the first-run table (dry run + write);
- the open items from §0.8.

## Appendix A: files to create (verbatim)

Shared flow for every agent.
#### FILE: `{HOME}/agent-rules/DOCS_FLOW.md`

~~~~text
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
~~~~

Plugins / MCP / connectors per project (synced plugins, connector env, artifacts deny).
#### FILE: `{HOME}/agent-rules/TOOLS_FLOW.md`

~~~~text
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
~~~~

Shared helpers for the hooks.
#### FILE: `{HOME}/.claude/hooks/hooklib.py`

~~~~text
"""Shared helpers for Stop hooks: transcript parsing + once-per-turn state."""
import json
import os
import tempfile

EDIT_TOOLS = ("Edit", "Write", "NotebookEdit", "MultiEdit")


def load_rows(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        raw = f.read()
    rows = []
    for line in raw.splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            pass
    return rows


def is_human(row):
    return row.get("type") == "user" and (row.get("origin") or {}).get("kind") == "human"


def human_indexes(rows):
    return [i for i, r in enumerate(rows) if is_human(r)]


def human_text(row):
    c = (row.get("message") or {}).get("content")
    if isinstance(c, str):
        return c
    return "\n".join(b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text")


def tool_uses(rows):
    for r in rows:
        if r.get("type") != "assistant":
            continue
        for b in (r.get("message") or {}).get("content") or []:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                yield b.get("name"), b.get("input") or {}


def edited_files(rows):
    out = []
    for name, inp in tool_uses(rows):
        if name in EDIT_TOOLS:
            p = inp.get("file_path") or inp.get("notebook_path")
            if p:
                out.append(os.path.normpath(p))
    return list(dict.fromkeys(out))


HOME = os.path.normcase(os.path.normpath("{HOME}"))
HANDOFF = "HANDOFF.md"
NO_PROJECT_PREFIXES = [os.path.normcase(os.path.normpath(p)) for p in (
    "{HOME}/.claude/projects", "{HOME}/.claude/plans", "{HOME}/AppData",
)]


def project_root(f):
    """Nearest folder above f holding HANDOFF.md or .git; None at HOME / drive root / skipped areas."""
    n = os.path.normcase(os.path.normpath(f))
    if any(n.startswith(p) for p in NO_PROJECT_PREFIXES):
        return None
    d = os.path.dirname(os.path.normpath(f))
    while True:
        if os.path.normcase(d) == HOME:
            return None
        if os.path.exists(os.path.join(d, HANDOFF)) or os.path.isdir(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


class TurnState:
    """Per-session JSON state; lets a hook block at most once per human turn."""

    def __init__(self, hook, session_id):
        d = os.path.join(tempfile.gettempdir(), "claude-hooks", hook)
        os.makedirs(d, exist_ok=True)
        self.path = os.path.join(d, "%s.json" % (session_id or "x"))
        try:
            with open(self.path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {}

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f)
~~~~

Stop hook: memory save reminder.
#### FILE: `{HOME}/.claude/hooks/memory_checkpoint.py`

~~~~text
"""Memory checkpoint: get rules/decisions saved DURING the turn, so the final answer stays the last text.

  memory_checkpoint.py prompt   UserPromptSubmit: if the message looks like a rule/decision (or every EVERY_N
                                prompts), inject one line: save memory before writing the final answer.
  memory_checkpoint.py          Stop (safety net): blocks once only if the prompt-time reminder did not run for
                                this message and nothing was written to the memory folder this turn
                                (Edit/Write, or a Bash command touching the memory folder).
Fails open. Stdlib only. Docs: hooks/_docs/memory_checkpoint.py.md
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

EVERY_N = 20
MEMORY_DIR = os.path.normcase(os.path.normpath("{MEMORY_DIR}"))
# how the memory folder appears in a shell command (case-insensitive): project slug of the home dir, e.g. d--users-me/memory
MEM_MARK = re.sub(r"[:\\/]", "-", os.path.expanduser("~")).lower() + "/memory"

SIGNAL = re.compile(
    r"|".join([
        r"từ (giờ|nay|lần sau)", r"lần sau", r"luôn luôn", r"\bluôn\b", r"không bao giờ", r"đừng\b",
        r"\bnhớ\b", r"ghi nhớ", r"quy tắc", r"nguyên tắc", r"\bchốt\b", r"quyết định", r"đồng ý",
        r"\bbỏ (quy tắc|cái|việc)", r"\bkhông (được|cần) ",
        r"\balways\b", r"\bnever\b", r"from now on", r"\bremember\b", r"\bstop doing\b",
        r"\bagreed?\b", r"\bdecid(e|ed)\b",
    ]),
    re.I,
)
SAVE_RULES = ("one fact per file, <=1.5 KB, update an existing file instead of duplicating, project state goes to "
              "the project's docs with only a pointer in memory, add/refresh the MEMORY.md index line")


def key(text):
    return hashlib.sha1(" ".join((text or "").split())[:300].encode("utf-8")).hexdigest()


def on_prompt(data):
    st = hl.TurnState("memory-checkpoint", data.get("session_id"))
    n = st.data.get("prompts", 0) + 1
    st.data["prompts"] = n
    prompt = data.get("prompt") or ""
    periodic = n - st.data.get("last_checkpoint", 0) >= EVERY_N
    if SIGNAL.search(prompt) or periodic:
        st.data["last_checkpoint"] = n
        st.data["prompted_key"] = key(prompt)
        sys.stdout.reconfigure(encoding="utf-8")
        why = "periodic checkpoint" if periodic and not SIGNAL.search(prompt) else "this message looks like a rule or decision"
        print("[memory] %s. While doing the task, BEFORE writing your final answer: if it states a new user rule, "
              "correction, confirmed approach or project decision not yet in memory, save it (%s). Mention it in "
              "one short line inside the final answer ('Memory: …'); if nothing new, say nothing about memory."
              % (why, SAVE_RULES))
    st.save()


def wrote_memory(rows):
    if any(os.path.normcase(p).startswith(MEMORY_DIR) for p in hl.edited_files(rows)):
        return True
    for name, inp in hl.tool_uses(rows):
        if name in ("Bash", "PowerShell") and MEM_MARK in (inp.get("command") or "").replace("\\", "/").lower():
            return True
    return False


def on_stop(data):
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    rows = hl.load_rows(path)
    hum = hl.human_indexes(rows)
    if not hum:
        return
    start = hum[-1]
    turn_key = rows[start].get("uuid", str(start))
    st = hl.TurnState("memory-checkpoint", data.get("session_id"))
    prompt = hl.human_text(rows[start])
    if st.data.get("blocked_turn") == turn_key or st.data.get("prompted_key") == key(prompt):
        return  # already blocked, or the prompt-time reminder handled this message
    if wrote_memory(rows[start + 1:]) or not SIGNAL.search(prompt):
        return
    st.data["blocked_turn"] = turn_key
    st.save()
    reason = ("Memory checkpoint (the user's last message looks like a rule or decision). If it holds something "
              "new worth keeping, save it now (%s). Then end with ONE short block: 'Memory: …' and, on the last "
              "line, the key result of your answer again in 1-3 lines so the answer stays at the bottom. If nothing "
              "new: end with only the key result again in 1-3 lines." % SAVE_RULES)
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        on_prompt(payload) if (len(sys.argv) > 1 and sys.argv[1] == "prompt") else on_stop(payload)
    except Exception:
        pass
~~~~

Stop hook: _docs/README index/orphan/HANDOFF checks.
#### FILE: `{HOME}/.claude/hooks/docs_freshness.py`

~~~~text
"""Stop hook: docs of files edited this turn must exist and be current (DOCS_FLOW v2).

For each code file F edited this turn (Edit/Write/NotebookEdit; shell edits are not seen):
  - file doc   <dir>/_docs/<F name>.md  must exist and not be older than F
               (exempt files - config/data/generated/__init__.py - need only an index line)
  - folder README  <dir>/_docs/README.md or <dir>/README.md  must exist and mention F's name
For each folder touched: orphan _docs/*.md whose code file no longer exists.
For each project touched (hooklib.project_root): HANDOFF.md missing, or older than the edits and not
  edited by the agent this session within the last 2 h (so it nags once, not every turn).
Cross-repo links `repo:path` in the file docs checked, and in docs edited this turn, must resolve
when the repo sits next to this one (same parent folder); unknown repos are not checked.
Files outside any project are checked only if their folder already has a README (opt-in).
Blocks the stop once per human turn with the list. Fails open. check_files() is reused by
agent-rules/readdoc.py --check. Docs: hooks/_docs/docs_freshness.py.md.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

SKIP_PREFIXES = hl.NO_PROJECT_PREFIXES
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build", "out", "target",
             ".idea", ".vscode", "dbt_packages", "logs", "_docs"}
SKIP_EXT = {".md", ".log", ".tmp"}
EXEMPT_EXT = {".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".csv", ".tsv", ".txt", ".lock", ".env",
              ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".xlsx", ".parquet", ".gz", ".zip"}
EXEMPT_NAMES = {"__init__.py", ".gitkeep", ".gitignore", ".user.yml"}


def skipped(p):
    n = os.path.normcase(p)
    if any(n.startswith(s) for s in SKIP_PREFIXES):
        return True
    if os.path.splitext(p)[1].lower() in SKIP_EXT:
        return True
    parts = {x.lower() for x in os.path.normpath(p).split(os.sep)}
    return bool(parts & SKIP_DIRS)


def exempt(p):
    name = os.path.basename(p)
    return name in EXEMPT_NAMES or os.path.splitext(name)[1].lower() in EXEMPT_EXT


XREF = re.compile(r"(?<![\w/\.:-])([A-Za-z0-9][\w.-]*):([\w.-]+(?:/[\w.-]+)+|[\w-]+\.[A-Za-z0-9]+)")


def git_root(p):
    d = os.path.dirname(os.path.abspath(p))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def broken_xrefs(doc):
    """`repo:path` links in a doc whose repo sits next to this repo but whose path is gone."""
    root = git_root(doc)
    if not root or not os.path.isfile(doc):
        return []
    parent = os.path.dirname(root)
    with open(doc, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    bad = []
    for repo, rel in set(XREF.findall(text)):
        other = os.path.join(parent, repo)
        if repo == os.path.basename(root) or not os.path.exists(os.path.join(other, ".git")):
            continue  # same repo, or not a sibling repo on this machine: cannot verify
        if not os.path.exists(os.path.join(other, rel.rstrip(".,;)`"))):
            bad.append("%s:%s" % (repo, rel))
    return bad


def folder_readme(d):
    for cand in (os.path.join(d, "_docs", "README.md"), os.path.join(d, "README.md")):
        if os.path.exists(cand):
            return cand
    return None


HANDOFF_QUIET_S = 2 * 3600  # HANDOFF edited this session less than 2 h ago: do not nag


def check_files(files, handoff_fresh=lambda root, h: False):
    """Problems for these edited files (paths). handoff_fresh(root, handoff_path) -> True skips the
    HANDOFF nag for that project. Used by the hook and by agent-rules/readdoc.py --check."""
    problems, dirs, roots, scan = [], set(), {}, set()
    for f in files:  # docs edited: scan their cross-repo links
        if f.lower().endswith(".md") and ("_docs" in f.replace("\\", "/").split("/") or os.path.basename(f) == "README.md"):
            scan.add(f)
    for f in files:
        if skipped(f):
            continue
        d, name = os.path.dirname(f), os.path.basename(f)
        if os.path.isdir(d):
            dirs.add(d)
        if not os.path.isfile(f):
            continue
        root = hl.project_root(f)
        if root:
            roots[root] = max(roots.get(root, 0), os.path.getmtime(f))
        if not root and folder_readme(d) is None:
            continue  # loose files outside any project, folder not opted in with a README
        if not exempt(f):
            doc = os.path.join(d, "_docs", name + ".md")
            scan.add(doc)
            if not os.path.exists(doc):
                problems.append("missing file doc: %s" % doc)
            elif os.path.getmtime(doc) + 1 < os.path.getmtime(f):
                problems.append("file doc older than code: %s" % doc)
        rd = folder_readme(d)
        if rd is None and exempt(f):
            rd = folder_readme(os.path.dirname(d))  # folder with only exempt files: parent README lists it
        if rd is None:
            problems.append("missing folder README: %s" % os.path.join(d, "README.md"))
        else:
            with open(rd, encoding="utf-8", errors="replace") as fh:
                if name not in fh.read():
                    problems.append("%s not in index of %s" % (name, rd))

    for d in dirs:
        dd = os.path.join(d, "_docs")
        if os.path.isdir(dd):
            for doc in os.listdir(dd):
                if doc.endswith(".md") and doc != "README.md" and not os.path.exists(os.path.join(d, doc[:-3])):
                    problems.append("orphan file doc (code file gone): %s" % os.path.join(dd, doc))

    for doc in sorted(scan):
        for x in broken_xrefs(doc):
            problems.append("broken cross-repo link %s in %s" % (x, doc))

    for root, newest in roots.items():
        h = os.path.join(root, hl.HANDOFF)
        if not os.path.exists(h):
            problems.append("missing HANDOFF.md: %s" % h)
        elif os.path.getmtime(h) + 1 < newest and not handoff_fresh(root, h):
            problems.append("HANDOFF.md not updated this session / > 2 h (update only if project state changed): %s" % h)
    return problems


def main():
    data = json.load(sys.stdin)
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    rows = hl.load_rows(path)
    hum = hl.human_indexes(rows)
    if not hum:
        return
    start = hum[-1]
    turn_key = rows[start].get("uuid", str(start))
    st = hl.TurnState("docs-freshness", data.get("session_id"))
    if st.data.get("blocked_turn") == turn_key:
        return

    session_edits = {os.path.normcase(os.path.abspath(f)) for f in hl.edited_files(rows)}

    def handoff_fresh(root, h):  # edited by the agent this session, and recently
        return (os.path.normcase(os.path.abspath(h)) in session_edits
                and time.time() - os.path.getmtime(h) < HANDOFF_QUIET_S)

    problems = check_files(hl.edited_files(rows[start + 1:]), handoff_fresh)
    if not problems:
        return
    st.data["blocked_turn"] = turn_key
    st.save()
    reason = (
        "Docs check ({HOME}/agent-rules/DOCS_FLOW.md): fix before you finish.\n  %s\n"
        "File doc = <folder>/_docs/<file>.md (purpose, inputs/outputs, logic, decisions + why, gotchas, Bản đồ "
        "(anchors, large files), Liên quan, Được dùng bởi, 'Cập nhật: YYYY-MM-DD'); folder README = overview + index + "
        "'Liên kết'; HANDOFF = current state of the branch section. If the change does not alter anything a doc says "
        "(typo, format), say so in one line. Next time update docs BEFORE writing the final answer. After fixing, "
        "end with the key result of your answer again in 1-3 lines, so the answer stays at the bottom."
        % "\n  ".join(problems)
    )
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
~~~~

SessionEnd hook: no-model HANDOFF safety entry.
#### FILE: `{HOME}/.claude/hooks/session_end_log.py`

~~~~text
"""SessionEnd hook: safety-net entry in each touched project's HANDOFF.md.

No model call (zero tokens). For every project (hooklib.project_root) with files
edited in this session, write/refresh an entry in the auto section at the end of
HANDOFF.md: time, session id, end reason, edited files, last user prompt.
Keeps the newest KEEP entries. Creates HANDOFF.md if the project has none.
Fails open. Docs: hooks/README.md.
"""
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

KEEP = 5
MAX_FILES = 30
SECTION = "## Nhật ký tự động khi đóng phiên"
NOTE = ("<!-- Ghi bởi ~/.claude/hooks/session_end_log.py, không cần model. Chỉ là lưới an toàn: "
        "trạng thái thật nằm ở các mục phía trên. Giữ %d mục mới nhất. -->" % KEEP)
ENTRY = re.compile(r"(?m)^### ")


def main():
    data = json.load(sys.stdin)
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    rows = hl.load_rows(path)
    hum = hl.human_indexes(rows)
    last_prompt = " ".join(hl.human_text(rows[hum[-1]]).split())[:300] if hum else ""
    groups = {}
    for f in hl.edited_files(rows):
        root = hl.project_root(f)
        if root and os.path.basename(f) != hl.HANDOFF:
            groups.setdefault(root, []).append(os.path.relpath(f, root).replace("\\", "/"))
    sid = data.get("session_id", "?")
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    for root, files in groups.items():
        h = os.path.join(root, hl.HANDOFF)
        text = open(h, encoding="utf-8").read() if os.path.exists(h) else \
            "# HANDOFF\n\nTạo tự động %s. Chưa có mô tả trạng thái: phiên sau cần viết mục Đang ở đâu / Bước tiếp / Chờ quyết định.\n" % now
        head, _, auto = text.partition(SECTION)
        entries = [e for e in ENTRY.split(auto) if e.strip() and not e.lstrip().startswith("<!--")]
        entries = [e for e in entries if ("phiên %s" % sid[:8]) not in e.splitlines()[0]]
        shown = files[:MAX_FILES]
        more = "\n- … và %d file khác" % (len(files) - MAX_FILES) if len(files) > MAX_FILES else ""
        new = ("%s, phiên %s (%s)\n- Câu cuối của người dùng: %s\n- File đã sửa:\n%s%s\n"
               % (now, sid[:8], data.get("reason", "?"), last_prompt or "(không có)",
                  "\n".join("  - " + x for x in shown), more))
        entries = [new] + entries[:KEEP - 1]
        out = head.rstrip() + "\n\n" + SECTION + "\n" + NOTE + "\n\n" + "\n".join("### " + e.strip() + "\n" for e in entries)
        tmp = h + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(out)
        os.replace(tmp, h)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
~~~~

Skill router hook (prompt + file modes).
#### FILE: `{HOME}/.claude/hooks/skill_router.py`

~~~~text
"""Skill router: suggests the right skill from a table, so the agent does not have to guess.

  skill_router.py prompt   UserPromptSubmit: match the user's message (+ cwd) -> one line "load skill X"
  skill_router.py file     PostToolUse Edit|Write|MultiEdit: match the edited file (+ new text) -> block
                           once with "load skill X and recheck this edit"
Rows with "tool" (mcp_catalog.json name or "connectors") fire only when the current project has not approved
that tool in its MASTER "## Plugin / MCP" section (project_tools.py), and ask the agent to propose it.
Rows with "ui" (claude.ai connectors/skills, /plugin) fire on a prompt match: use it if this session has it,
else tell the user the row's "how" step.
Table: ~/.claude/skill_routes.json. A skill/tool is suggested at most once per session and never when it
is already loaded (Skill tool call or /skill command in the transcript). Silent when nothing matches.
Fails open. Docs: hooks/_docs/skill_router.py.md
"""
import fnmatch
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402
import project_tools as pt  # noqa: E402

TABLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skill_routes.json")


def loaded_skills(transcript):
    """Skills already loaded this session: Skill tool calls and /name commands."""
    if not transcript or not os.path.exists(transcript):
        return set()
    with open(transcript, encoding="utf-8", errors="replace") as f:
        raw = f.read()
    names = set(re.findall(r'"skill"\s*:\s*"([^"]+)"', raw))
    names |= set(re.findall(r"<command-name>/?([\w:.-]+)</command-name>", raw))
    return names


def any_re(patterns, text):
    return any(re.search(p, text, re.I) for p in patterns)


def matches(route, prompt=None, cwd="", path=None, new_text=""):
    if "prompt" in route and (prompt is None or not any_re(route["prompt"], prompt)):
        return False
    if "cwd" in route and not any(c.lower() in cwd.replace("\\", "/").lower() for c in route["cwd"]):
        return False
    if "files" in route:
        if path is None or not any(fnmatch.fnmatch(os.path.basename(path).lower(), g) for g in route["files"]):
            return False
        if route.get("content") and not re.search(route["content"], new_text or ""):
            return False
    if path is not None and "files" not in route:
        return False  # prompt-only routes do not fire on file edits
    if prompt is not None and "prompt" not in route:
        return False  # file-only routes do not fire on prompts
    return True


def tool_enabled(tool, cwd):
    """True when the project at cwd approved this tool (or there is no project: nothing to enable)."""
    root = pt.root_of(cwd)
    if not root:
        return True
    sec = pt.read_section(pt.master_path(root)) or ""
    if tool == "connectors":
        return bool(re.search(r"(?m)^- Connector claude\.ai.*:\s*bật", sec))
    return tool in sec


def pick(routes, done, **kw):
    out = []
    for r in routes:
        s = r.get("skill") or r.get("tool") or r.get("ui")
        if not s or s in done or s in [x[0] for x in out] or not matches(r, **kw):
            continue
        if r.get("tool") and tool_enabled(s, kw.get("cwd", "")):
            continue
        kind = "tool" if r.get("tool") else ("ui" if r.get("ui") else "skill")
        why = r.get("why", "") + (" | enable: " + r["how"] if kind == "ui" and r.get("how") else "")
        out.append((s, why, kind))
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "prompt"
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console default is cp1252
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    with open(TABLE, encoding="utf-8") as f:
        routes = json.load(f).get("routes", [])
    st = hl.TurnState("skill-router", data.get("session_id"))
    suggested = set(st.data.get("suggested", []))
    done = suggested | loaded_skills(data.get("transcript_path"))
    cwd = data.get("cwd") or os.getcwd()

    if mode == "prompt":
        hits = pick(routes, done, prompt=data.get("prompt") or "", cwd=cwd)
    else:
        ti = data.get("tool_input") or {}
        path = ti.get("file_path") or ti.get("notebook_path")
        if not path:
            return
        text = ti.get("content") or ti.get("new_string") or ""
        text += "".join(e.get("new_string", "") for e in ti.get("edits") or [] if isinstance(e, dict))
        hits = pick(routes, done, cwd=cwd, path=path, new_text=text)
    if not hits:
        return
    st.data["suggested"] = sorted(suggested | {s for s, _, _ in hits})
    st.save()
    skills = [(s, w) for s, w, k in hits if k == "skill"]
    tools = [(s, w) for s, w, k in hits if k == "tool"]
    uis = [(s, w) for s, w, k in hits if k == "ui"]
    if mode == "prompt" and uis:
        print("[skill router] This request may need %s. These are switched on/off in the UI: if this session has it, "
              "use it (a skill: load it with the Skill tool); if not, stop before that part and give the user the "
              "'enable' step in one line (takes effect in a new session). If not needed, ignore."
              % "; ".join("%s (%s)" % x for x in uis))
    names = ", ".join("%s (%s)" % x for x in skills)
    if mode == "prompt":
        if skills:
            print("[skill router] Matches: %s. Load it with the Skill tool before working, unless it clearly does "
                  "not fit this request; say 'Dùng skill: <name>' in your reply. If it does not fit, ignore it." % names)
        if tools:
            print("[skill router] This request may need %s, which this project has NOT approved. If it is really "
                  "needed, stop before that part and propose enabling it (what, why, token cost); on OK run "
                  "project_tools.py apply with the FULL new list (effective next session). If not needed, ignore."
                  % ", ".join("%s (%s)" % x for x in tools))
    else:
        print(json.dumps({"decision": "block", "reason": (
            "[skill router] This edit matches %s. Load it with the Skill tool now (unless it clearly does not "
            "fit), recheck the text you just wrote against it, and say 'Dùng skill: <name>'." % names)}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
~~~~

Skill router table (edit for this machine's skills).
#### FILE: `{HOME}/.claude/skill_routes.json`

~~~~text
{
  "_doc": "Skill router table, read by hooks/skill_router.py. A route fires when ALL the conditions it has match: prompt = any regex matches the user's message (case-insensitive); cwd = any substring is in the working folder; files = any glob matches the edited file AND, if content is given, the new text matches that regex. Routes with \"tool\" (a name from mcp_catalog.json, or \"connectors\") instead of \"skill\" fire only when the current project has not approved that tool in its MASTER '## Plugin / MCP' section, and suggest proposing it. Each skill/tool is suggested at most once per session, and never if it is already loaded. Add or fix a row whenever the user says a skill was missed or wrong (CLAUDE.md rule). Docs: hooks/_docs/skill_router.py.md Rows with \"ui\" are things the user switches on/off in the UI (claude.ai connectors and skills, /plugin): they fire on a prompt match and tell the agent to use the tool if this session has it, else to give the user the 'how' line to enable it.",
  "routes": [
    {
      "skill": "tu-ngu-giao-dien",
      "why": "Vietnamese text shown to end users (UI copy)",
      "prompt": [
        "chữ (trên |hiện |trong )?(giao diện|màn hình|app)",
        "câu chữ",
        "từ ngữ",
        "\\bnút\\b",
        "\\bnhãn\\b",
        "thông báo lỗi",
        "ux ?copy",
        "ui text",
        "wording"
      ]
    },
    {
      "skill": "tu-ngu-giao-dien",
      "why": "edited a UI file and the new text has Vietnamese",
      "files": [
        "*.html",
        "*.htm",
        "*.tsx",
        "*.jsx",
        "*.vue",
        "*.svelte",
        "*.gd",
        "*.tscn",
        "*.js",
        "*.ts",
        "*.kt",
        "*.xml",
        "*.dart"
      ],
      "content": "[ăâđêôơưĂÂĐÊÔƠƯạ-ỹ]"
    },
    {
      "skill": "dataviz",
      "why": "chart / dashboard",
      "prompt": [
        "biểu đồ",
        "\\bchart",
        "dashboard",
        "đồ thị",
        "visuali[sz]"
      ]
    },
    {
      "skill": "anthropic-skills:xlsx",
      "why": "Excel / spreadsheet file in or out",
      "prompt": [
        "excel",
        "\\.xlsx",
        "\\bxlsx\\b",
        "bảng tính",
        "\\.csv"
      ]
    },
    {
      "skill": "anthropic-skills:docx",
      "why": "Word document",
      "prompt": [
        "\\.docx",
        "\\bdocx\\b",
        "file word",
        "văn bản word"
      ]
    },
    {
      "skill": "anthropic-skills:pdf",
      "why": "PDF file",
      "prompt": [
        "\\bpdf\\b"
      ]
    },
    {
      "skill": "anthropic-skills:pptx",
      "why": "slides / PowerPoint",
      "prompt": [
        "pptx",
        "powerpoint",
        "\\bslide"
      ]
    },
    {
      "skill": "anthropic-skills:skill-creator",
      "why": "create or change a skill",
      "prompt": [
        "(tạo|viết|sửa|thêm) skill",
        "skill mới",
        "new skill"
      ]
    },
    {
      "skill": "update-config",
      "why": "Claude Code settings.json / permissions / hooks config",
      "prompt": [
        "settings\\.json",
        "permission",
        "cấp quyền",
        "(thêm|sửa|tạo) hook"
      ]
    },
    {
      "ui": "figma",
      "kind": "connector/plugin",
      "how": "claude.ai > Settings > Connectors: bật Figma; hoặc /plugin bật figma",
      "why": "Figma / FigJam design files",
      "prompt": [
        "figma",
        "figjam",
        "file thiết kế",
        "design file",
        "code connect"
      ]
    },
    {
      "ui": "google-sheets",
      "kind": "connector",
      "how": "claude.ai > Settings > Connectors: bật Google Sheets",
      "why": "read/write Google Sheets",
      "prompt": [
        "google ?sheets?",
        "docs\\.google\\.com/spreadsheets",
        "trang tính google"
      ]
    },
    {
      "ui": "claude-docs",
      "kind": "connector",
      "how": "claude.ai > Settings > Connectors: bật Claude Docs",
      "why": "living docs on claude.ai",
      "prompt": [
        "claude docs",
        "tài liệu claude",
        "doc trên claude"
      ]
    },
    {
      "ui": "artifacts",
      "kind": "connector",
      "how": "claude.ai > Settings > Connectors: bật Artifacts",
      "why": "publish shareable pages / dashboards",
      "prompt": [
        "\\bartifacts?\\b",
        "publish",
        "trang chia sẻ",
        "link chia sẻ",
        "chia sẻ (cho|với) (team|sếp|mọi người)",
        "đăng (lên|trang)"
      ]
    },
    {
      "ui": "design (plugin)",
      "kind": "plugin",
      "how": "/plugin bật design (@synced, đồng bộ từ claude.ai)",
      "why": "design critique, a11y, design system, handoff, user research",
      "prompt": [
        "design critique",
        "góp ý (thiết kế|giao diện)",
        "review (thiết kế|giao diện|\\bui\\b|ux)",
        "accessibility",
        "\\ba11y\\b",
        "wcag",
        "độ tương phản",
        "design system",
        "dev handoff",
        "user research",
        "usability",
        "\\bslack\\b",
        "\\bnotion\\b",
        "\\blinear\\b",
        "intercom"
      ]
    },
    {
      "ui": "bio-research (plugin)",
      "kind": "plugin",
      "how": "/plugin bật bio-research (@synced, đồng bộ từ claude.ai)",
      "why": "life-science literature / drug / trial databases",
      "prompt": [
        "pubmed",
        "biorxiv",
        "medrxiv",
        "chembl",
        "clinical ?trials?",
        "thử nghiệm lâm sàng",
        "genomic",
        "single.?cell",
        "rna.?seq"
      ]
    },
    {
      "ui": "anthropic-skills:iphone-widget-builder",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật iphone-widget-builder",
      "why": "iPhone home-screen widget",
      "prompt": [
        "iphone",
        "\\bios widget"
      ]
    },
    {
      "ui": "anthropic-skills:android-widget-builder",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật android-widget-builder",
      "why": "Android home-screen widget",
      "prompt": [
        "android widget",
        "widget android",
        "widget (màn hình chính|home)"
      ]
    },
    {
      "ui": "anthropic-skills:computer-use",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật computer-use",
      "why": "control the desktop (click, type, screenshots)",
      "prompt": [
        "computer.?use",
        "điều khiển máy",
        "bấm (giúp|hộ) trên màn hình"
      ]
    },
    {
      "ui": "anthropic-skills:chrome-browser",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật chrome-browser (+ extension Claude in Chrome)",
      "why": "act in the user's real Chrome",
      "prompt": [
        "\\bchrome\\b",
        "trình duyệt của anh",
        "đăng nhập (web|trang) (giúp|hộ)"
      ]
    },
    {
      "ui": "anthropic-skills:built-in-browser",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật built-in-browser",
      "why": "browser pane of the desktop app",
      "prompt": [
        "trình duyệt (trong app|tích hợp)",
        "browser pane"
      ]
    },
    {
      "ui": "anthropic-skills:deep-research",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật deep-research",
      "why": "multi-source web research report",
      "prompt": [
        "deep research",
        "nghiên cứu (sâu|kỹ)",
        "tìm hiểu kỹ (trên mạng|nhiều nguồn)"
      ]
    },
    {
      "ui": "anthropic-skills:google-workspace",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật google-workspace",
      "why": "Gmail, Drive, Calendar",
      "prompt": [
        "gmail",
        "google drive",
        "google calendar",
        "lịch google"
      ]
    },
    {
      "ui": "anthropic-skills:morning",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật morning",
      "why": "morning briefing",
      "prompt": [
        "morning brief",
        "bản tin (buổi )?sáng",
        "tóm tắt đầu ngày"
      ]
    },
    {
      "ui": "anthropic-skills:import-memory",
      "kind": "skill",
      "how": "claude.ai > Settings > Capabilities/Skills: bật import-memory",
      "why": "import memory from another assistant",
      "prompt": [
        "import memory",
        "nhập memory"
      ]
    }
  ]
}
~~~~

Per-project plugins/MCP (SessionStart hook + apply). The catalog mcp_catalog.json holds secrets: build it by hand on each machine (SETUP §4b).
#### FILE: `{HOME}/.claude/hooks/project_tools.py`

~~~~text
"""Per-project plugins / MCP: all off machine-wide, enabled per project after the user approves once.

  project_tools.py hook                 SessionStart: say what this project has enabled, or that it needs a
                                        one-time proposal (no "## Plugin / MCP" section in its MASTER README)
  project_tools.py catalog              list what can be enabled (no secrets)
  project_tools.py status [<dir>]       approved section + what is applied
  project_tools.py apply <dir> [--plugins a,b] [--mcp x,y] [--ui a,b] [--note "..."]
                                        (--ui: claude.ai connectors/skills the user switches on in the UI; recorded only)
                                        write the MASTER section and enable exactly that list for the project:
                                        <root>/.claude/settings.local.json (enabledPlugins, enabledMcpjsonServers,
                                        ) + <root>/.mcp.json (servers from catalog)
Catalog (holds secrets, local only): ~/.claude/mcp_catalog.json. Changes take effect from the next session.
Docs: hooks/_docs/project_tools.py.md
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

CLAUDE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(CLAUDE_DIR, "mcp_catalog.json")
SECTION = "## Plugin / MCP"
SELF = os.path.abspath(__file__).replace("\\", "/")


def load(p, default):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def git(args, cwd):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout.strip()


def root_of(d):
    return hl.project_root(os.path.join(os.path.abspath(d), "_"))


def master_path(root):
    """MASTER README: <root>/README.md, or <root>/_docs/README.md when the team tracks README.md."""
    plain, alt = os.path.join(root, "README.md"), os.path.join(root, "_docs", "README.md")
    code, out = git(["ls-files", "README.md"], root)
    if code == 0 and out:
        return alt
    if not os.path.exists(plain) and os.path.exists(alt):
        return alt
    return plain


def read_section(master):
    if not os.path.exists(master):
        return None
    with open(master, encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = re.search(r"(?ms)^## Plugin / MCP\s*\n(.*?)(?=^## |\Z)", text)
    return m.group(1).strip() if m else None


def catalog_lines(cat):
    out = ["plugin %s: %s" % (k, v) for k, v in cat.get("plugins", {}).items()]
    out += ["mcp %s: %s" % (k, v["what"]) for k, v in cat.get("mcp", {}).items()]
    out += ["ui %s (%s): %s" % (k, v["kind"], v["what"]) for k, v in cat.get("ui_only", {}).items()]
    return out


def hook():
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
    root = root_of(data.get("cwd") or os.getcwd())
    if not root:
        return
    master = master_path(root)
    sec = read_section(master)
    cat = load(CATALOG, {})
    avail = "; ".join(catalog_lines(cat))
    if sec is None:
        print("[project tools] %s has no '%s' section in %s. Before the first task here, look at what the project "
              "does and propose ONCE which plugins / MCP / UI items (claude.ai connectors and skills) it needs (may be "
              "none) and which skills fit; wait for the user's OK, then run: python %s apply %s --plugins .. --mcp .. "
              "--ui .. --note \"..\" (UI items are only recorded: tell the user their 'how' step). "
              "Available (all off by default): %s" % (root, SECTION, master, SELF, root, avail))
    else:
        flat = " | ".join(l.strip("- ").strip() for l in sec.splitlines() if l.strip())
        print("[project tools] Approved here: %s. If a request needs a plugin/MCP/skill this project lacks, propose "
              "it (CLAUDE.md 'Tools per project'). Catalog: %s" % (flat, ", ".join(
                  list(cat.get("plugins", {})) + list(cat.get("mcp", {})) + list(cat.get("ui_only", {})))))


def apply(args):
    d = args[0]
    opt = {}
    i = 1
    while i < len(args):
        if args[i].startswith("--") and i + 1 < len(args):
            opt[args[i][2:]] = args[i + 1]
            i += 2
        else:
            i += 1
    root = root_of(d) or os.path.abspath(d)
    cat = load(CATALOG, {})
    plugins = [p for p in opt.get("plugins", "").split(",") if p]
    mcps = [m for m in opt.get("mcp", "").split(",") if m]
    uis = [u for u in opt.get("ui", "").split(",") if u]
    bad = [p for p in plugins if p not in cat.get("plugins", {})] + [m for m in mcps if m not in cat.get("mcp", {})]
    bad += [u for u in uis if u not in cat.get("ui_only", {})]
    if bad:
        print("unknown in catalog: %s" % bad)
        return 2

    # MCP servers -> <root>/.mcp.json (secrets: must be git-ignored and untracked)
    mcp_file = os.path.join(root, ".mcp.json")
    if mcps:
        if os.path.exists(os.path.join(root, ".git")):
            if git(["ls-files", ".mcp.json"], root)[1]:
                print("refused: %s is tracked by git (would leak tokens)" % mcp_file)
                return 1
            if git(["check-ignore", "-q", ".mcp.json"], root)[0] != 0:
                print("refused: .mcp.json is not git-ignored in %s (add it to the global ignore)" % root)
                return 1
        cur = load(mcp_file, {})
        cur.setdefault("mcpServers", {})
        for m in cat.get("mcp", {}):
            if m in mcps:
                cur["mcpServers"][m] = cat["mcp"][m]["config"]
            else:
                cur["mcpServers"].pop(m, None)
        save(mcp_file, cur)
    elif os.path.exists(mcp_file):
        cur = load(mcp_file, {})
        for m in cat.get("mcp", {}):
            cur.get("mcpServers", {}).pop(m, None)
        save(mcp_file, cur)

    # plugins + connectors + approve the .mcp.json servers -> <root>/.claude/settings.local.json
    sl = os.path.join(root, ".claude", "settings.local.json")
    s = load(sl, {})
    ep = s.setdefault("enabledPlugins", {})
    for p in cat.get("plugins", {}):
        if p in plugins:
            ep[p] = True
        else:
            ep.pop(p, None)  # falls back to the global "off"
    if not ep:
        s.pop("enabledPlugins")
    if mcps:
        s["enabledMcpjsonServers"] = sorted(set(s.get("enabledMcpjsonServers", [])) - set(cat.get("mcp", {})) | set(mcps))
        # 2.1.352 still shows "Pending approval" with enabledMcpjsonServers alone; .mcp.json holds only approved servers
        s["enableAllProjectMcpServers"] = True
    else:
        s.pop("enableAllProjectMcpServers", None)
    if not mcps and "enabledMcpjsonServers" in s:
        s["enabledMcpjsonServers"] = [x for x in s["enabledMcpjsonServers"] if x not in cat.get("mcp", {})]
        if not s["enabledMcpjsonServers"]:
            s.pop("enabledMcpjsonServers")
    env = s.setdefault("env", {})
    env.pop("ENABLE_CLAUDEAI_MCP_SERVERS", None)  # tried 2026-12-17: does not switch claude.ai connectors
    if not env:
        s.pop("env")
    if s or os.path.exists(sl):
        save(sl, s)

    # MASTER section
    master = master_path(root)
    body = "\n".join([
        SECTION,
        "- Plugin: %s" % (", ".join(plugins) or "không cần"),
        "- MCP: %s" % (", ".join(mcps) or "không cần"),
        "- Bật trên giao diện (claude.ai / /plugin, anh tự bật): %s" % (
            "; ".join("%s → %s" % (u, cat["ui_only"][u]["how"]) for u in uis) or "không cần"),
        "- Ghi chú: %s" % (opt.get("note") or "—"),
        "- Duyệt: %s (áp dụng từ phiên sau; bật/tắt bằng `%s apply`)" % (dt.date.today().isoformat(), "project_tools.py"),
        "",
    ])
    if os.path.exists(master):
        with open(master, encoding="utf-8", errors="replace") as f:
            text = f.read()
        if re.search(r"(?m)^## Plugin / MCP\s*$", text):
            text = re.sub(r"(?ms)^## Plugin / MCP\s*\n.*?(?=^## |\Z)", body + "\n", text)
        else:
            m = re.search(r"(?m)^Cập nhật:.*$", text)
            text = (text[:m.start()] + body + "\n" + text[m.start():]) if m else text.rstrip("\n") + "\n\n" + body
    else:
        text = "# %s\nMASTER của repo (ghi chú cho agent, local, git-ignored). (chưa mô tả)\n\n%s" % (
            os.path.basename(root), body)
    os.makedirs(os.path.dirname(master), exist_ok=True)
    with open(master + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(master + ".tmp", master)
    print("applied to %s\n  MASTER: %s\n  settings: %s\n  .mcp.json: %s\n(takes effect from the next session here)" % (
        root, master, sl if os.path.exists(sl) else "-", mcp_file if mcps else "-"))
    return 0


def status(d):
    root = root_of(d)
    if not root:
        print("not inside a project (no .git / HANDOFF.md above %s)" % d)
        return 1
    master = master_path(root)
    print("project: %s\nMASTER: %s\nsection:\n%s" % (root, master, read_section(master) or "  (none: propose once)"))
    print("settings.local.json:", json.dumps(load(os.path.join(root, ".claude", "settings.local.json"), {}), ensure_ascii=False))
    print(".mcp.json servers:", list(load(os.path.join(root, ".mcp.json"), {}).get("mcpServers", {})))
    return 0


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    if a[0] == "hook":
        try:
            hook()
        except Exception:
            pass
        return 0
    sys.stdout.reconfigure(encoding="utf-8")
    if a[0] == "catalog":
        print("\n".join(catalog_lines(load(CATALOG, {}))))
        return 0
    if a[0] == "status":
        return status(a[1] if len(a) > 1 else os.getcwd())
    if a[0] == "apply" and len(a) > 1:
        return apply(a[1:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
~~~~

Memory folder linter (SessionStart --brief).
#### FILE: `{HOME}/.claude/hooks/memory_lint.py`

~~~~text
"""Lint the auto-memory folder. Docs: hooks/README.md.

Usage:
  python memory_lint.py            full report, exit 1 if any ERROR
  python memory_lint.py --brief    SessionStart mode: print one short line only when
                                   there are errors/warnings, else nothing
"""
import datetime as dt
import os
import re
import sys

MEM = "{MEMORY_DIR}"
INDEX = "MEMORY.md"
SUBINDEX = "projects-index.md"  # project/domain index, listed in MEMORY.md; exempt from the size limit
TYPES = {"user", "feedback", "project", "reference"}
MAX_FILE = 2000          # bytes; target is <=1.5 KB, warn above 2 KB
MAX_INDEX = 10000        # bytes; MEMORY.md is loaded every session
MAX_INDEX_LINE = 220     # chars
STALE_DAYS = 90


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?(.*)", text, re.S)
    if not m:
        return None, text
    fm = {}
    for line in m.group(1).splitlines():
        k = re.match(r"\s*([A-Za-z_]+):\s*(.*)", line)
        if k:
            fm.setdefault(k.group(1), k.group(2).strip().strip('"'))
    return fm, m.group(2)


def main(brief):
    issues = []  # (level, file, msg)
    files = sorted(f for f in os.listdir(MEM) if f.endswith(".md") and f != INDEX)
    with open(os.path.join(MEM, INDEX), encoding="utf-8") as f:
        index = f.read()
    linked = re.findall(r"\]\(([^)]+\.md)\)", index)
    # second index (not loaded every session): its links count as listed
    sub = os.path.join(MEM, SUBINDEX)
    if os.path.exists(sub) and SUBINDEX in linked:
        with open(sub, encoding="utf-8") as f:
            linked += re.findall(r"\]\(([^)]+\.md)\)", f.read())
    names = {}

    for fn in files:
        p = os.path.join(MEM, fn)
        with open(p, encoding="utf-8", errors="replace") as f:
            text = f.read()
        fm, body = frontmatter(text)
        if fm is None:
            issues.append(("ERROR", fn, "no frontmatter"))
            continue
        for key in ("name", "description", "type"):
            if not fm.get(key):
                issues.append(("ERROR", fn, "frontmatter missing '%s'" % key))
        if fm.get("type") and fm["type"] not in TYPES:
            issues.append(("ERROR", fn, "bad type '%s'" % fm["type"]))
        if fm.get("name") and fm["name"] != fn[:-3]:
            issues.append(("WARN", fn, "name '%s' != filename" % fm["name"]))
        names[fm.get("name") or fn[:-3]] = fn
        size = len(text.encode("utf-8"))
        if size > MAX_FILE and fn != SUBINDEX:
            issues.append(("WARN", fn, "%d bytes > %d: move details to project docs, keep a pointer" % (size, MAX_FILE)))
        if fn not in linked:
            issues.append(("ERROR", fn, "not listed in MEMORY.md"))
        if fm.get("type") in ("feedback", "project") and "**Why:**" not in body:
            issues.append(("WARN", fn, "no **Why:** line"))
        mod = fm.get("modified")
        try:
            when = dt.datetime.fromisoformat(mod.replace("Z", "+00:00")).replace(tzinfo=None) if mod \
                else dt.datetime.fromtimestamp(os.path.getmtime(p))
            age = (dt.datetime.now() - when).days
            if age > STALE_DAYS:
                issues.append(("INFO", fn, "not touched for %d days: still true?" % age))
        except ValueError:
            pass

    for target in linked:
        if not os.path.exists(os.path.join(MEM, target)):
            issues.append(("ERROR", INDEX, "links missing file %s" % target))
    for fn in files:
        with open(os.path.join(MEM, fn), encoding="utf-8", errors="replace") as f:
            for ref in set(re.findall(r"\[\[([^\]]+)\]\]", f.read())):
                if ref not in names:
                    issues.append(("INFO", fn, "[[%s]] has no memory yet" % ref))
    isz = len(index.encode("utf-8"))
    if isz > MAX_INDEX:
        issues.append(("WARN", INDEX, "%d bytes > %d (loaded every session)" % (isz, MAX_INDEX)))
    for n, line in enumerate(index.splitlines(), 1):
        if len(line) > MAX_INDEX_LINE:
            issues.append(("WARN", INDEX, "line %d is %d chars > %d" % (n, len(line), MAX_INDEX_LINE)))

    err = sum(1 for i in issues if i[0] == "ERROR")
    warn = sum(1 for i in issues if i[0] == "WARN")
    if brief:
        if err or warn:
            print("memory_lint: %d error(s), %d warning(s) in auto-memory. Fix when convenient: "
                  "python {HOME}/.claude/hooks/memory_lint.py" % (err, warn))
        return 0
    for level in ("ERROR", "WARN", "INFO"):
        for lv, fn, msg in issues:
            if lv == level:
                print("%-5s %s: %s" % (lv, fn, msg))
    print("%d files, %d error(s), %d warning(s), %d info" % (len(files), err, warn, len(issues) - err - warn))
    return 1 if err else 0


if __name__ == "__main__":
    brief = "--brief" in sys.argv
    try:
        sys.exit(main(brief))
    except Exception as e:  # never break a session start
        if not brief:
            raise
        sys.exit(0)
~~~~

PostToolUse: context budget nudges (long agents/sessions, big outputs, re-reads).
#### FILE: `{HOME}/.claude/hooks/context_budget.py`

~~~~text
"""PostToolUse hook: keep context lean. Counts tool calls per subagent / main session and flags output that
will be re-sent on every later call. Silent unless a rule fires. Docs: hooks/_docs/context_budget.py.md

Why (read_audit.py, 30 days): subagents > 60 calls and main sessions > 400 calls made most of the cost;
shell outputs > 3k tokens, whole Confluence pages and re-read logs were the biggest single results.
Thresholds can be lowered for tests with env CTX_SUB_N / CTX_MAIN_N / CTX_BIG_TOK.
"""
import json
import os
import re
import sys
import tempfile

SUB_N = int(os.environ.get("CTX_SUB_N", 60))      # subagent: first wrap-up nudge, then every SUB_STEP
SUB_STEP = 20
MAIN_N = int(os.environ.get("CTX_MAIN_N", 300))   # main session: HANDOFF + fresh session nudge, then every MAIN_STEP
MAIN_STEP = 100
BIG_TOK = int(os.environ.get("CTX_BIG_TOK", 3000))
CPT = 3.5  # chars per token, rough
LOG_RE = re.compile(r"(?i)(\.log|\.out|\.err|[\\/]logs?[\\/])")
CONF_RE = re.compile(r"(?i)confluence_get_page$")


def state_path(key):
    d = os.path.join(tempfile.gettempdir(), "claude-hooks")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "ctx-%s.json" % "".join(c for c in key if c.isalnum() or c == "-"))


def load(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"n": 0, "reads": {}, "pages": {}}


def save(p, s):
    tmp = p + ".%d.tmp" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f)
    os.replace(tmp, p)


def out_text(resp):
    if isinstance(resp, str):
        return resp
    if isinstance(resp, dict):
        parts = [resp.get(k) for k in ("stdout", "stderr", "content", "output", "result", "text")]
        parts = [p if isinstance(p, str) else json.dumps(p, ensure_ascii=False) for p in parts if p]
        if parts:
            return "\n".join(parts)
    if resp is None:
        return ""
    return json.dumps(resp, ensure_ascii=False)


def notes_for(d, s):
    notes = []
    name = d.get("tool_name") or ""
    inp = d.get("tool_input") or {}
    sub = bool(d.get("agent_id"))
    n = s["n"]

    if sub and n >= SUB_N and (n - SUB_N) % SUB_STEP == 0:
        notes.append("[context budget] This agent has made %d tool calls (limit ~%d). Finish the current step and "
                     "report now (conclusions, changed paths, verification, what is left). The parent can continue "
                     "with a new agent from your report; long agents re-send their whole context on every call." % (n, SUB_N))
    if not sub and n >= MAIN_N and (n - MAIN_N) % MAIN_STEP == 0:
        cwd = d.get("cwd") or "."
        notes.append("[context budget] This session has made %d tool calls. At the next natural break: update "
                     "HANDOFF.md, then run: python {HOME}/agent-rules/next_session.py \"<full HANDOFF.md "
                     "path>\" \"<section>\" \"<next step>\" --cwd \"%s\" (points Ctrl+Alt+N at it). End the reply "
                     "with: a fresh session is cheaper from here; press Ctrl+Alt+N, then Enter." % (n, cwd))

    tok = len(out_text(d.get("tool_response"))) / CPT
    if name in ("Bash", "PowerShell") and tok > BIG_TOK:
        notes.append("[context budget] That shell output was ~%dk tokens and is re-sent on every later call. "
                     "Next time write long output to a file and grep / head / tail it." % round(tok / 1000))

    if name == "Read":
        fp = (inp.get("file_path") or "").replace("\\", "/").lower()
        c = s["reads"][fp] = s["reads"].get(fp, 0) + 1
        if LOG_RE.search(fp) and c >= 2:
            notes.append("[context budget] Read the log %s %d times. For a running job use tail -n / grep on the "
                         "log (only new or matching lines), not Read." % (os.path.basename(fp), c))
        elif c == 3:
            notes.append("[context budget] Read %s 3 times in this context. Reuse what you already read, or read "
                         "only the lines you need (offset/limit, Bản đồ)." % os.path.basename(fp))

    if CONF_RE.search(name):
        page = str(inp.get("page_id") or inp.get("title") or "")
        c = s["pages"][page] = s["pages"].get(page, 0) + 1
        if c >= 2:
            notes.append("[context budget] Confluence page %s fetched %d times. Save it once to docs/research/ "
                         "and read the file (or grep it) instead." % (page, c))
        elif tok > BIG_TOK:
            notes.append("[context budget] Confluence page ~%dk tokens. If you will need it again, save it to "
                         "docs/research/<page>.md now; fetch with include_metadata: false." % round(tok / 1000))
    return notes


def main():
    d = json.load(sys.stdin)
    key = d.get("agent_id") or d.get("session_id") or "nosession"
    p = state_path(key)
    s = load(p)
    s["n"] = s.get("n", 0) + 1
    s.setdefault("reads", {})
    s.setdefault("pages", {})
    notes = notes_for(d, s)
    save(p, s)
    if notes:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": "\n".join(notes)}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass  # never block a tool call over a budget hint
~~~~

UserPromptSubmit: delegation reminder on prompt 1 and every 10th.
#### FILE: `{HOME}/.claude/hooks/delegate_reminder.py`

~~~~text
"""UserPromptSubmit hook: short delegation reminder, on the 1st prompt of a session and every EVERY_N-th after.
The full rule lives in ~/.claude/CLAUDE.md (loaded every turn), so repeating it on every prompt wastes tokens.
Docs: hooks/_docs/delegate_reminder.py.md
"""
import json
import os
import sys
import tempfile

EVERY_N = 10
MSG = ("[delegation rule] Task? One line: complexity + direct/delegated. Trivial/simple -> direct. "
       "Medium/complex -> fewest short agents with explicit model+effort (haiku read, sonnet build, "
       "opus plan/review; never fable), foreground, no polling, short reports; then a "
       "task|model|effort table and the result.")


def main():
    try:
        sid = json.load(sys.stdin).get("session_id") or "nosession"
    except Exception:
        sid = "nosession"
    d = os.path.join(tempfile.gettempdir(), "claude-hooks")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "delegate-%s.count" % "".join(c for c in sid if c.isalnum() or c == "-"))
    try:
        n = int(open(p).read().strip() or 0)
    except Exception:
        n = 0
    with open(p, "w") as f:
        f.write(str(n + 1))
    if n % EVERY_N == 0:
        print(MSG)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print(MSG)  # fail open: remind rather than stay silent
~~~~

One-time README skeleton for a repo (run per repo: dry run first, then --write).
#### FILE: `{HOME}/agent-rules/scaffold_docs.py`

~~~~text
"""Create DOCS_FLOW v2 skeleton READMEs for a git repo (no model, no _docs files).

Usage:
  python scaffold_docs.py <repo> [<repo> ...]           dry run: report only
  python scaffold_docs.py <repo> --write                create the missing READMEs
  python scaffold_docs.py <repo> --write --list         also print every path written
  python scaffold_docs.py <repo> --path <sub/folder>    only folders at/under that repo-relative path

Creates, only where missing (never overwrites):
  - MASTER: <repo>/README.md, or <repo>/_docs/README.md when the team tracks README.md
  - Folder README for every folder that has code files, or code in a subfolder
    (the same rule for team-tracked READMEs: write <dir>/_docs/README.md instead)
Index rows: code file -> Doc "_docs/<f>.md" if it exists, else "chưa có";
exempt (config/data) and generated files -> "—"; large groups of exempt/generated files collapse to one row.
All output is git-ignored (README.md, _docs/). Docs: agent-rules/_docs/scaffold_docs.py.md
"""
import datetime as dt
import os
import subprocess
import sys
from collections import defaultdict

TODAY = dt.date.today().isoformat()
MARK = "<!-- khung tự sinh bởi agent-rules/scaffold_docs.py; thay '(chưa mô tả)' khi làm tới -->"
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build", "out", "target",
             ".idea", ".vscode", "dbt_packages", "logs", "_docs", "dbt_modules"}
# keep in sync with ~/.claude/hooks/docs_freshness.py
EXEMPT_EXT = {".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".csv", ".tsv", ".txt", ".lock", ".env",
              ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".xlsx", ".parquet", ".gz", ".zip"}
EXEMPT_NAMES = {"__init__.py", ".gitkeep", ".gitignore", ".user.yml"}
DOC_EXT = {".md", ".rst", ".log", ".tmp"}
GEN_MARKERS = ("auto-generated", "autogenerated", "generated by", "do not edit", "code generated")
COLLAPSE_AT = 15     # exempt/generated rows per folder before collapsing to one summary row
WARN_ROWS = 100      # README rows above this -> warn (DOCS_FLOW: keep folder README short)


def git_files(repo):
    out = subprocess.run(["git", "-C", repo, "ls-files", "--cached", "--others", "--exclude-standard"],
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    tracked = set(subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True,
                                 encoding="utf-8", check=True).stdout.splitlines())
    files = [f for f in out.splitlines()
             if not any(p in SKIP_DIRS or (p.startswith(".") and p not in (".", "..")) for p in f.split("/")[:-1])]
    return files, tracked


def kind(repo, rel):
    name = os.path.basename(rel)
    ext = os.path.splitext(name)[1].lower()
    if ext in DOC_EXT:
        return "doc"
    if name in EXEMPT_NAMES or ext in EXEMPT_EXT:
        return "exempt"
    try:
        with open(os.path.join(repo, rel), "rb") as f:
            head = f.read(600).decode("utf-8", "replace").lower()
        if any(m in head for m in GEN_MARKERS):
            return "generated"
    except OSError:
        return "exempt"
    return "code"


def readme_target(repo, d, tracked):
    """Path (relative) where the agent README of folder d lives, and whether it already exists."""
    base = "" if d == "." else d + "/"
    plain, alt = base + "README.md", base + "_docs/README.md"
    if plain in tracked:
        return alt, os.path.exists(os.path.join(repo, alt))
    if os.path.exists(os.path.join(repo, plain)):
        return plain, True
    if os.path.exists(os.path.join(repo, alt)):
        return alt, True
    return plain, False


def rel_from(d, target):
    base = "" if d == "." else d + "/"
    return target[len(base):] if target.startswith(base) else target


def build(repo, only=None):
    files, tracked = git_files(repo)
    by_dir = defaultdict(list)
    for f in files:
        by_dir[os.path.dirname(f) or "."].append(f)
    kinds = {f: kind(repo, f) for f in files}
    # folders that need a README: code directly inside, or code in any descendant
    code_dirs = {os.path.dirname(f) or "." for f, k in kinds.items() if k == "code"}
    need = set()
    for d in code_dirs:
        while True:
            need.add(d)
            if d == ".":
                break
            d = os.path.dirname(d) or "."
    children = defaultdict(set)
    all_dirs = set(by_dir) | need
    for d in all_dirs:
        if d != ".":
            children[os.path.dirname(d) or "."].add(d)

    plans, stats = [], defaultdict(int)
    for k in kinds.values():
        stats[k] += 1
    for d in sorted(need):
        if only and not (d == only or d.startswith(only + "/")):
            continue
        target, exists = readme_target(repo, d, tracked)
        if exists:
            stats["readme_existing"] += 1
            continue
        rows, extra = [], []
        for sub in sorted(children[d]):
            name = os.path.basename(sub) + "/"
            if sub in need:
                t, _ = readme_target(repo, sub, tracked)
                rows.append("| %s | (chưa mô tả) | %s |" % (name, rel_from(d, t)))
            else:
                n = sum(1 for f in files if f.startswith(sub + "/"))
                extra.append("| %s | Không có code (%d file cấu hình/dữ liệu) | — |" % (name, n))
        grouped = defaultdict(list)
        for f in sorted(by_dir.get(d, [])):
            grouped[kinds[f]].append(os.path.basename(f))
        for name in grouped["code"]:
            doc = "_docs/%s.md" % name
            has = os.path.exists(os.path.join(repo, d if d != "." else "", doc))
            rows.append("| %s | (chưa mô tả) | %s |" % (name, doc if has else "chưa có"))
        for k, label in (("exempt", "Cấu hình / dữ liệu"), ("generated", "Sinh tự động, đừng sửa tay")):
            names = grouped[k]
            if len(names) > COLLAPSE_AT:
                rows.append("| %d file (%s, …) | %s | — |" % (len(names), ", ".join(names[:3]), label))
            else:
                rows += ["| %s | %s | — |" % (n, label) for n in names]
        rows += extra
        title = os.path.basename(os.path.abspath(repo)) if d == "." else d
        head = "MASTER của repo (ghi chú cho agent, local, git-ignored)" if d == "." else "(chưa mô tả)"
        if target.endswith("_docs/README.md"):
            head += "\nThư mục có README của team (git theo dõi): `../README.md`. Đọc khi cần; không ghi ghi chú agent vào đó."
        body = ["# %s" % title, MARK, head, "",
                "| File / thư mục | Mục đích (một dòng) | Doc |", "|---|---|---|"] + rows + [
                "", "## Liên kết", "(chưa mô tả)"]
        if d == ".":
            body += ["", "## Chạy / kiểm tra", "(chưa mô tả)", "", "## Quy ước", "(chưa mô tả)",
                     "", "## Liên kết ngoài repo", "(chưa mô tả; dạng: <thư mục/file> ↔ <repo>:<path> — qua: <hợp đồng>)"]
        body += ["Cập nhật: %s (khung)" % TODAY, ""]
        if len(rows) > WARN_ROWS:
            stats["warn_long"] += 1
            plans.append(("WARN", target, "%d rows" % len(rows)))
        plans.append(("NEW", target, "\n".join(body)))
    return plans, stats


def main():
    only = None
    if "--path" in sys.argv:
        i = sys.argv.index("--path")
        only = sys.argv[i + 1].strip("/").replace("\\", "/")
        del sys.argv[i:i + 2]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    write, listing = "--write" in sys.argv, "--list" in sys.argv
    if not args:
        print(__doc__)
        return 2
    for repo in args:
        repo = os.path.abspath(repo)
        plans, stats = build(repo, only)
        new = [p for p in plans if p[0] == "NEW"]
        print("== %s" % repo)
        print("   files: code %d, exempt %d, generated %d, doc %d" % (
            stats["code"], stats["exempt"], stats["generated"], stats["doc"]))
        print("   folder READMEs: %d to create, %d already exist; %d would exceed %d rows" % (
            len(new), stats["readme_existing"], stats["warn_long"], WARN_ROWS))
        for tag, target, info in plans:
            if tag == "WARN":
                print("   WARN long README: %s (%s)" % (target, info))
            elif listing or not write:
                if listing or len(new) <= 15:
                    print("   %s %s" % ("write" if write else "would create", target))
        if write:
            for _, target, body in new:
                p = os.path.join(repo, target)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                tmp = p + ".tmp"
                with open(tmp, "w", encoding="utf-8") as f:
                    f.write(body)
                os.replace(tmp, p)
            print("   written: %d" % len(new))
    return 0


if __name__ == "__main__":
    sys.exit(main())
~~~~

Continue-in-new-session helper: next-session.md + Ctrl+Alt+N prompt with the full HANDOFF path.
#### FILE: `{HOME}/agent-rules/next_session.py`

~~~~text
"""Prepare the "continue in a new session" hand-off: point Ctrl+Alt+N at the right HANDOFF.

Usage: python next_session.py "<full HANDOFF.md path>" ["<section>" "<next step>"] [--cwd <project dir>] [--title <name>]
The prompt is "[<session title>] tiếp tục từ <path>"; section and next step go to next-session.md.
Writes <cwd>/.claude/next-session.md and rewrites the VS Code Ctrl+Alt+N binding so the new Claude tab opens
with the full HANDOFF path in its prompt. Docs: _docs/next_session.py.md
"""
import argparse
import datetime as dt
import json
import os
import re
import urllib.parse

KEYS = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~/.config")), "Code", "User", "keybindings.json")
KEY = "ctrl+alt+n"
MARK = "next-session"  # comment tag on the binding line set


def load_bindings(path):
    if not os.path.exists(path):
        return []
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"(?m)^\s*//.*$", "", text)          # keybindings.json allows // comments
    text = re.sub(r",(\s*[\]}])", r"\1", text)          # and trailing commas
    return json.loads(text) if text.strip() else []


def current_title(cwd):
    """Title of the newest session log for cwd: custom title (renamed by the user) wins over the AI title."""
    d = os.path.join(os.path.expanduser("~"), ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(cwd)))
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID", "")  # set by Claude Code for its shells: exact session
    newest = os.path.join(d, sid + ".jsonl") if sid else ""
    if not os.path.exists(newest):
        try:  # fallback (run by hand): newest log, may pick a parallel session in the same folder
            logs = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".jsonl")]
            newest = max(logs, key=os.path.getmtime)
        except (OSError, ValueError):
            return ""
    custom = ai = ""
    with open(newest, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"custom-title"' in line or '"ai-title"' in line:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                custom = r.get("customTitle") or custom
                ai = r.get("aiTitle") or ai
    return (custom or ai).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("handoff")
    ap.add_argument("section", nargs="?", default="")    # recorded in next-session.md only
    ap.add_argument("next_step", nargs="?", default="")
    ap.add_argument("--cwd", default=os.getcwd())
    ap.add_argument("--title", default=None, help="session name; default = title of the current session")
    a = ap.parse_args()
    handoff = os.path.normpath(a.handoff)
    if not os.path.exists(handoff):
        raise SystemExit("HANDOFF not found: %s" % handoff)
    title = current_title(a.cwd) if a.title is None else a.title.strip()
    if title and a.title is None:  # user 2026-12-18: number follow-up sessions, "X" -> "X #2" -> "X #3"
        m = re.match(r"^(.*?)\s*#(\d+)$", title)
        title = "%s #%d" % (m.group(1), int(m.group(2)) + 1) if m else title + " #2"
    # user 2026-12-18: path alone is enough; the leading [title] makes the new tab's AI title match the old one
    prompt = ("[%s] " % title if title else "") + "tiếp tục từ %s" % handoff

    nd = os.path.join(a.cwd, ".claude")
    os.makedirs(nd, exist_ok=True)
    with open(os.path.join(nd, "next-session.md"), "w", encoding="utf-8") as f:
        f.write("# Phiên tiếp theo\n- HANDOFF: %s, mục \"%s\"\n- Bước tiếp: %s\n- Ghi lúc: %s\n"
                % (handoff, a.section, a.next_step.strip(), dt.datetime.now().strftime("%Y-%m-%d %H:%M")))

    binds = [b for b in load_bindings(KEYS) if b.get("key") != KEY]
    binds.append({"key": KEY, "command": "vscode.open",
                  "args": "vscode://anthropic.claude-code/open?prompt=" + urllib.parse.quote(prompt, safe="")})
    os.makedirs(os.path.dirname(KEYS), exist_ok=True)
    tmp = KEYS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("// Ctrl+Alt+N (%s): new Claude tab continuing from the last HANDOFF; written by agent-rules/next_session.py\n" % MARK)
        f.write(json.dumps(binds, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, KEYS)
    out = "Ctrl+Alt+N prompt: " + prompt + "\n"
    try:
        os.sys.stdout.buffer.write(out.encode("utf-8"))  # console may be cp1252
    except AttributeError:
        print(out, end="")


if __name__ == "__main__":
    main()
~~~~

Measure real token use from local session logs.
#### FILE: `{HOME}/agent-rules/read_audit.py`

~~~~text
"""Audit how much context Claude Code sessions spend on tool output (reads, shell output, agents).

Usage: python read_audit.py [--days 30] [--top 15] [--root ~/.claude/projects]
Reads only local session logs (*.jsonl, incl. subagent logs). Docs: _docs/read_audit.py.md
"""
import argparse
import collections
import glob
import json
import os
import time

CPT = 3.5  # chars per token, rough for mixed code / Vietnamese


def text_of(content):
    if isinstance(content, str):
        return content
    out = []
    for c in content or []:
        if isinstance(c, dict) and c.get("type") == "text":
            out.append(c.get("text", ""))
    return "\n".join(out)


def audit_file(path):
    """One transcript -> dict of facts. A tool result stays in context for every later API call,
    so its real cost ~ size * (1.25 write + 0.1 * later calls)."""
    uses, results, calls, seen = {}, [], [], set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            t = d.get("type")
            msg = d.get("message") or {}
            if t == "assistant":
                mid = msg.get("id")
                u = msg.get("usage") or {}
                if mid and mid not in seen and u:
                    seen.add(mid)
                    calls.append(u.get("input_tokens", 0) + 1.25 * u.get("cache_creation_input_tokens", 0)
                                 + 0.1 * u.get("cache_read_input_tokens", 0))
                for c in msg.get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        uses[c["id"]] = (c.get("name"), c.get("input") or {})
            elif t == "user" and isinstance(msg.get("content"), list):
                for c in msg["content"]:
                    if isinstance(c, dict) and c.get("type") == "tool_result":
                        name, inp = uses.get(c.get("tool_use_id"), ("?", {}))
                        txt = text_of(c.get("content"))
                        results.append((len(calls), name, inp, len(txt) / CPT, txt.count("\n") + 1))
    n = len(calls)
    rows = []
    for at, name, inp, tok, lines in results:
        later = max(n - at, 0)
        rows.append({"name": name, "inp": inp, "tok": tok, "lines": lines, "later": later,
                     "cost": tok * (1.25 + 0.1 * later)})
    return {"path": path, "calls": n, "billed": sum(calls), "rows": rows}


def short(inp, name):
    if name == "Read":
        s = inp.get("file_path", "")
        if inp.get("offset") or inp.get("limit"):
            s += " [%s+%s]" % (inp.get("offset", ""), inp.get("limit", ""))
        return s
    if name in ("Bash", "PowerShell"):
        return (inp.get("command") or "").replace("\n", " ")[:90]
    if name in ("Grep", "Glob"):
        return "%s @ %s" % (inp.get("pattern"), inp.get("path", "."))
    if name == "Agent":
        return "%s/%s: %s" % (inp.get("subagent_type", ""), inp.get("model", ""), inp.get("description", ""))
    return json.dumps(inp, ensure_ascii=False)[:90]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=30)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    a = ap.parse_args()
    cut = time.time() - a.days * 86400
    files = [p for p in glob.glob(os.path.join(a.root, "**", "*.jsonl"), recursive=True) if os.path.getmtime(p) >= cut]
    sessions = [audit_file(p) for p in files]
    sessions = [s for s in sessions if s["calls"]]
    allrows = [dict(r, path=s["path"]) for s in sessions for r in s["rows"]]
    billed = sum(s["billed"] for s in sessions)
    tool_cost = sum(r["cost"] for r in allrows)
    sub = [s for s in sessions if os.sep + "subagents" + os.sep in s["path"] or "/subagents/" in s["path"]]
    print("Logs: %d (%d subagent) in last %g days, API calls %d" % (len(sessions), len(sub), a.days, sum(s["calls"] for s in sessions)))
    print("Input billed (cache-weighted): %.1fM tok; tool output carried: %.1fM tok (%.0f%%)"
          % (billed / 1e6, tool_cost / 1e6, 100 * tool_cost / max(billed, 1)))
    print("Subagent logs billed: %.1fM tok (%.0f%%)\n" % (sum(s["billed"] for s in sub) / 1e6,
                                                          100 * sum(s["billed"] for s in sub) / max(billed, 1)))

    by = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for r in allrows:
        b = by[r["name"]]
        b[0] += 1; b[1] += r["tok"]; b[2] += r["cost"]
    print("By tool: calls | output tok | carried cost tok")
    for k, (n, t, c) in sorted(by.items(), key=lambda kv: -kv[1][2])[:12]:
        print("  %-22s %6d %10.0f %12.0f" % (k, n, t, c))

    print("\nTop %d results by carried cost (tok out, later calls, cost):" % a.top)
    for r in sorted(allrows, key=lambda r: -r["cost"])[:a.top]:
        print("  %6.0f x%-4d %9.0f  %-10s %s" % (r["tok"], r["later"], r["cost"], r["name"], short(r["inp"], r["name"])[:110]))

    reads = [r for r in allrows if r["name"] == "Read"]
    whole_big = [r for r in reads if not (r["inp"].get("offset") or r["inp"].get("limit")) and r["lines"] > 300]
    print("\nRead: %d calls; whole reads of files > 300 lines: %d (%.0f tok out, %.0f carried)"
          % (len(reads), len(whole_big), sum(r["tok"] for r in whole_big), sum(r["cost"] for r in whole_big)))
    rere = collections.Counter()
    rere_cost = collections.Counter()
    for s in sessions:
        cnt = collections.Counter(r["inp"].get("file_path") for r in s["rows"] if r["name"] == "Read")
        for fp, n in cnt.items():
            if n >= 3:
                rere[(os.path.basename(s["path"]), fp)] = n
                rere_cost[(os.path.basename(s["path"]), fp)] = sum(r["cost"] for r in s["rows"]
                                                                   if r["name"] == "Read" and r["inp"].get("file_path") == fp)
    print("Same file read >= 3 times in one log: %d cases, %.0f carried" % (len(rere), sum(rere_cost.values())))
    for k, n in rere.most_common(8):
        print("  %2dx %s" % (n, k[1]))
    big_sh = [r for r in allrows if r["name"] in ("Bash", "PowerShell") and r["tok"] > 3000]
    print("\nShell outputs > 3k tok: %d (%.0f tok out, %.0f carried)"
          % (len(big_sh), sum(r["tok"] for r in big_sh), sum(r["cost"] for r in big_sh)))
    ag = [r for r in allrows if r["name"] == "Agent"]
    print("Agent calls: %d; models: %s" % (len(ag), dict(collections.Counter(r["inp"].get("model", "none") for r in ag))))


if __name__ == "__main__":
    main()
~~~~

Read set + --check for any agent (imports docs_freshness from ~/.claude/hooks).
#### FILE: `{HOME}/agent-rules/readdoc.py`

~~~~text
"""Print just enough docs to work on some files (DOCS_FLOW §3), or check the docs (§5) for any agent.

Usage:
  python readdoc.py <file> [<file> ...]           read set: HANDOFF section of the current branch +
                                                   each file's _docs/<file>.md + staleness + how to read the code
      --readme     also print the folder README of each file (add/delete/rename or multi-file work)
      --master     also print the repo MASTER README (new to the repo / cross-folder work)
  python readdoc.py --check [<file> ...]          same checks as the Claude Stop hook docs_freshness.py;
                                                   no files -> every file changed per `git status` in the
                                                   current repo (catches shell edits too). Exit 1 if problems.
Docs: agent-rules/_docs/readdoc.py.md
"""
import datetime as dt
import os
import re
import subprocess
import sys

SMALL_LINES = 300  # DOCS_FLOW §3b: read the whole file up to this size
HOOKS = os.path.join(os.path.expanduser("~"), ".claude", "hooks")
DATE = re.compile(r"Cập nhật:\s*(\d{4}-\d{2}-\d{2})")


def git(args, cwd):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else ""


def repo_root(path):
    d = path if os.path.isdir(path) else os.path.dirname(path)
    while True:
        if os.path.exists(os.path.join(d, ".git")) or os.path.exists(os.path.join(d, "HANDOFF.md")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def handoff_section(root):
    h = os.path.join(root, "HANDOFF.md")
    if not os.path.exists(h):
        return "(no HANDOFF.md)"
    text = read(h)
    branch = git(["branch", "--show-current"], root)
    heads = [m for m in re.finditer(r"(?m)^## .*$", text)]
    want = ("## Nhánh: %s" % branch) if branch else "## Trạng thái"
    for i, m in enumerate(heads):
        line = m.group(0).strip()
        if line == want or line.startswith(want + " ") or (not branch and line.startswith("## Trạng thái")):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            return text[m.start():end].strip()
    names = ", ".join(m.group(0)[3:] for m in heads if "Nhật ký tự động" not in m.group(0))
    return "(no section '%s' in %s; sections: %s)" % (want, h, names or "none")


def code_date(root, f):
    """Date of the file's last change: mtime if it has uncommitted changes, else last commit date."""
    rel = os.path.relpath(f, root)
    if git(["status", "--porcelain", "--", rel], root) or not git(["log", "-1", "--format=%cs", "--", rel], root):
        return dt.date.fromtimestamp(os.path.getmtime(f)).isoformat()
    return git(["log", "-1", "--format=%cs", "--", rel], root)


def folder_readme(d):
    for c in (os.path.join(d, "_docs", "README.md"), os.path.join(d, "README.md")):
        if os.path.exists(c):
            return c
    return None


def read_set(files, with_readme, with_master):
    out, seen_roots = [], set()
    for f in files:
        f = os.path.abspath(f)
        root = repo_root(f) or os.path.dirname(f)
        if root not in seen_roots:
            seen_roots.add(root)
            out.append("==== %s (branch: %s)" % (root, git(["branch", "--show-current"], root) or "-"))
            out.append(handoff_section(root))
            if with_master:
                m = folder_readme(root)
                out.append("---- MASTER %s\n%s" % (m, read(m).strip()) if m else "---- (no MASTER README)")
        d, name = os.path.dirname(f), os.path.basename(f)
        if not os.path.isfile(f):
            out.append("---- %s: file not found (new file? create it + its doc, DOCS_FLOW §4 row 3)" % f)
            continue
        with open(f, "rb") as fh:
            n = fh.read().count(b"\n") + 1
        how = "read the whole file" if n <= SMALL_LINES else "large: read only the blocks named in Bản đồ (grep the anchor)"
        doc = os.path.join(d, "_docs", name + ".md")
        if os.path.exists(doc):
            body = read(doc).strip()
            m = DATE.search(body)
            cd = code_date(root, f)
            state = "STALE: code changed %s, doc %s -> skim code, fix doc first" % (cd, m.group(1)) \
                if m and cd > m.group(1) else ("ok" if m else "no 'Cập nhật' date")
            out.append("---- %s (%d lines; %s)\ndoc %s [%s]\n%s" % (f, n, how, doc, state, body))
        else:
            rd = folder_readme(d)
            line = next((l for l in read(rd).splitlines() if name in l), "") if rd else ""
            out.append("---- %s (%d lines; %s)\nNO file doc (%s): read the code, then create it.%s" % (
                f, n, how, doc, ("\nIndex line: " + line.strip()) if line else ""))
        if with_readme:
            rd = folder_readme(d)
            out.append("---- folder README %s\n%s" % (rd, read(rd).strip()) if rd else "---- (no folder README in %s)" % d)
    return "\n".join(out)


def changed_files(cwd):
    root = repo_root(os.path.abspath(cwd))
    if not root:
        return []
    files = []
    for l in git(["status", "--porcelain", "--untracked-files=all"], root).splitlines():
        path = l[3:].split(" -> ")[-1].strip('"')
        files.append(os.path.join(root, path))
    return files


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--check" in sys.argv:
        sys.path.insert(0, HOOKS)
        try:
            import docs_freshness as df
        except ImportError:
            print("docs_freshness.py not found in %s (install the setup bundle)" % HOOKS)
            return 2
        files = [os.path.abspath(a) for a in args] or changed_files(os.getcwd())
        recent = lambda root, h: (dt.datetime.now().timestamp() - os.path.getmtime(h)) < 2 * 3600  # noqa: E731
        problems = df.check_files(files, recent)
        print("checked %d file(s): %s" % (len(files), "OK" if not problems else "%d problem(s)" % len(problems)))
        for p in problems:
            print("  " + p)
        return 1 if problems else 0
    if not args:
        print(__doc__)
        return 2
    print(read_set(args, "--readme" in sys.argv, "--master" in sys.argv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
~~~~

First-run command: setup check + scaffold all repos (imports scaffold_docs.py from the same folder).
#### FILE: `{HOME}/agent-rules/first_run.py`

~~~~text
"""First run of the docs workflow on a machine: check the setup, then scaffold every repo.

Usage:
  python first_run.py <root> [<root> ...]            check setup + dry run on every git repo found
  python first_run.py <root> [<root> ...] --write    same, then create the README skeletons
  --include-worktrees                                also scaffold git worktrees (.git is a file); skipped by default
Repos are found by walking each root (max depth 4) for folders holding .git.
With --write, each repo's `git status --porcelain` is compared before/after: it must not change.
Docs: agent-rules/_docs/first_run.py.md
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scaffold_docs as sd  # noqa: E402

HOME = os.path.expanduser("~")
SKIP = {"node_modules", "AppData", ".venv", "venv", "dbt_packages", "target", "_docs", "$Recycle.Bin"}
MAX_DEPTH = 4


def git(args, cwd=None):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip(), r.returncode


def check_setup():
    ok = True
    out = []
    excl, _ = git(["config", "--global", "--get", "core.excludesFile"])
    path = os.path.expanduser(excl) if excl else os.path.join(HOME, ".config", "git", "ignore")
    lines = set(open(path, encoding="utf-8").read().split()) if os.path.exists(path) else set()
    for pat in ("README.md", "HANDOFF.md", "_docs/"):
        good = pat in lines
        ok &= good
        out.append("%s git ignore has %s (%s)" % ("OK  " if good else "MISS", pat, path))
    settings = os.path.join(HOME, ".claude", "settings.json")
    text = open(settings, encoding="utf-8").read() if os.path.exists(settings) else ""
    for h in ("memory_checkpoint.py", "docs_freshness.py", "session_end_log.py", "memory_lint.py", "skill_router.py"):
        good = h in text and os.path.exists(os.path.join(HOME, ".claude", "hooks", h))
        ok &= good
        out.append("%s hook %s registered + file present" % ("OK  " if good else "MISS", h))
    for f in (os.path.join(HERE, "DOCS_FLOW.md"), os.path.join(HOME, ".claude", "CLAUDE.md")):
        good = os.path.exists(f)
        ok &= good
        out.append("%s %s" % ("OK  " if good else "MISS", f))
    gem = os.path.join(HOME, ".gemini", "GEMINI.md")
    if os.path.isdir(os.path.dirname(gem)):
        good = os.path.exists(gem) and "_docs/" in open(gem, encoding="utf-8").read()
        out.append("%s Antigravity rules %s" % ("OK  " if good else "MISS", gem))
    return ok, out


def find_repos(root, worktrees=False):
    root = os.path.abspath(root)
    found = []
    for dirpath, dirnames, _ in os.walk(root):
        depth = dirpath[len(root):].count(os.sep)
        is_wt = os.path.isfile(os.path.join(dirpath, ".git"))  # worktree / submodule: .git is a file
        if ".git" in dirnames or is_wt:
            if worktrees or not is_wt:
                found.append(dirpath)
            dirnames[:] = []  # don't descend into a repo
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP and not d.startswith(".")] if depth < MAX_DEPTH else []
    return found


def main():
    roots = [a for a in sys.argv[1:] if not a.startswith("--")]
    write = "--write" in sys.argv
    worktrees = "--include-worktrees" in sys.argv
    if not roots:
        print(__doc__)
        return 2
    ok, report = check_setup()
    print("== Setup check")
    print("\n".join("   " + r for r in report))
    if not ok:
        print("   Setup incomplete: finish SETUP_AGENT_WORKFLOW.md steps 2-5 first. Nothing written.")
        return 1
    repos = sorted({r for root in roots for r in find_repos(root, worktrees)})
    print("== %d git repos under %s" % (len(repos), ", ".join(roots)))
    print("   %-60s %6s %6s %5s %7s %6s" % ("repo", "code", "exempt", "gen", "create", "exists"))
    total = 0
    for repo in repos:
        try:
            plans, st = sd.build(repo)
        except Exception as e:  # unreadable repo: report and go on
            print("   %-60s ERROR %s" % (repo[-60:], e))
            continue
        new = [p for p in plans if p[0] == "NEW"]
        total += len(new)
        print("   %-60s %6d %6d %5d %7d %6d%s" % (repo[-60:], st["code"], st["exempt"], st["generated"],
                                                 len(new), st["readme_existing"],
                                                 "  WARN %d long" % st["warn_long"] if st["warn_long"] else ""))
        if write and new:
            before, _ = git(["status", "--porcelain"], cwd=repo)
            for _, target, body in new:
                p = os.path.join(repo, target)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p + ".tmp", "w", encoding="utf-8") as f:
                    f.write(body)
                os.replace(p + ".tmp", p)
            after, _ = git(["status", "--porcelain"], cwd=repo)
            print("      written %d; git status %s" % (len(new), "unchanged" if before == after else
                                                       "CHANGED, check the git ignore setup!"))
    print("== %s %d READMEs in total" % ("Created" if write else "Would create", total))
    if not write:
        print("   Review the table, then rerun with --write after the user's OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
~~~~

Folder README of the hooks (local doc).
#### FILE: `{HOME}/.claude/hooks/README.md`

~~~~text
# ~/.claude/hooks
Hook của Claude Code (đăng ký trong `~/.claude/settings.json`) và công cụ đi kèm. Chỉ dùng thư viện chuẩn của Python. Mọi hook **fail open**: lỗi gì cũng thoát 0. Hook Stop chặn tối đa 1 lần mỗi lượt người dùng. Bản sao settings trước khi thêm hook mới: `~/.claude/settings.json.bak-20261216`.

| File | Sự kiện | Mục đích (một dòng) | Doc |
|---|---|---|---|
| hooklib.py | — | Hàm dùng chung: đọc transcript, file đã sửa, gốc dự án, state theo lượt | _docs/hooklib.py.md |
| memory_checkpoint.py | UserPromptSubmit `prompt` + Stop (lưới an toàn) | Nhắc lưu memory ngay khi nhận tin có quy tắc/quyết định (và mỗi 20 prompt), để câu trả lời vẫn nằm cuối | _docs/memory_checkpoint.py.md |
| docs_freshness.py | Stop | Kiểm tra `_docs/<file>.md`, mục lục README, doc mồ côi, HANDOFF | _docs/docs_freshness.py.md |
| session_end_log.py | SessionEnd | Ghi mục bàn giao máy móc vào HANDOFF.md | _docs/session_end_log.py.md |
| memory_lint.py | SessionStart (`--brief`) | Kiểm tra thư mục memory | _docs/memory_lint.py.md |
| agent_model_guard.py | PreToolUse (Agent/Task/Workflow) | Chặn agent thiếu `model` hoặc dùng fable | — (có từ trước, chưa mô tả) |
| project_tools.py | SessionStart + lệnh tay | Plugin/MCP theo dự án: báo đã duyệt gì, hoặc nhắc đề xuất một lần; `apply` ghi MASTER + cấu hình dự án | _docs/project_tools.py.md |
| skill_router.py | UserPromptSubmit + PostToolUse Edit/Write | Gợi ý đúng skill theo bảng `../skill_routes.json`; nhắc đề xuất MCP/plugin/connector khi dự án chưa bật; mỗi mục tối đa 1 lần/phiên | _docs/skill_router.py.md |
| delegate_reminder.py | UserPromptSubmit | Nhắc quy tắc giao việc, prompt đầu rồi mỗi 10 prompt | _docs/delegate_reminder.py.md |
| context_budget.py | PostToolUse (mọi công cụ) | Nhắc giữ ngữ cảnh gọn: agent con ~60 lượt thì báo cáo, phiên chính ~300 lượt thì HANDOFF + phiên mới; cảnh báo lệnh shell ra > 3k token, đọc lại log/file, trang Confluence đọc nguyên hoặc đọc lại | _docs/context_budget.py.md |
| bg_wait_guard.py | Stop | Không cho hứa "sẽ báo khi xong" khi việc nền chưa xong | — (có từ trước, chưa mô tả) |
| wait_bg.py | — | Chờ việc nền ở tiền cảnh | — (có từ trước, chưa mô tả) |

## Liên kết
- `memory_checkpoint`, `docs_freshness`, `session_end_log`, `skill_router` import `hooklib`. `skill_router` đọc bảng `../skill_routes.json` và import `project_tools` để biết dự án đã duyệt gì. `project_tools` đọc kho `../mcp_catalog.json` (có token, chỉ trên máy).
- `docs_freshness.check_files` được `agent-rules/readdoc.py --check` dùng lại. `docs_freshness` thực thi `{HOME}/agent-rules/DOCS_FLOW.md` §5. `session_end_log` ghi vào phần cuối HANDOFF mà DOCS_FLOW §2 mô tả.
- `bg_wait_guard` hướng Claude sang `wait_bg.py`.
- Bộ cài cho máy khác (`agent-rules/build_setup_bundle.py`) nhúng 5 file đầu.
Cập nhật: 2026-12-17
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/hooklib.py.md`

~~~~text
# hooklib.py
- **Mục đích:** hàm dùng chung cho các hook.
- **Các hàm:**
  - `load_rows`: đọc transcript JSONL.
  - `is_human` / `human_indexes` / `human_text`: tìm prompt thật của người dùng (`type=user`, `origin.kind=human`).
  - `edited_files`: lấy các file sửa bằng Edit/Write/NotebookEdit/MultiEdit.
  - `project_root`: thư mục gần nhất có `HANDOFF.md` hoặc `.git`. Trả về None nếu chạm `{HOME}`, gốc ổ, hoặc nằm trong `.claude/projects`, `.claude/plans`, `AppData`.
  - `TurnState`: state JSON theo session ở `%TEMP%/claude-hooks/<hook>/<session_id>.json`.
- **Lưu ý:** hook import file này bằng cách thêm thư mục của chính nó vào `sys.path`.
- **Liên quan:** memory_checkpoint.py, docs_freshness.py, session_end_log.py.
- Cập nhật: 2026-12-17
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/memory_checkpoint.py.md`

~~~~text
# memory_checkpoint.py
- **Mục đích:** giảm việc quên lưu memory, mà câu trả lời chính vẫn nằm cuối cùng.
- **Hai chế độ:**
  - `memory_checkpoint.py prompt` (UserPromptSubmit): tin nhắn khớp regex `SIGNAL` (VN: "từ giờ", "luôn", "không bao giờ", "đừng", "nhớ", "quy tắc", "chốt", "đồng ý", "bỏ quy tắc"…; EN: always, never, from now on, remember…) hoặc đủ `EVERY_N = 20` prompt → chèn một dòng "[memory] … lưu TRƯỚC khi viết câu trả lời cuối". Ghi `prompted_key` (sha1 của 300 ký tự đầu tin nhắn) vào state.
  - không tham số (Stop, lưới an toàn): chỉ chặn khi tin nhắn khớp `SIGNAL`, chế độ prompt **chưa** nhắc cho đúng tin nhắn này (`prompted_key` khác), và lượt đó chưa ghi gì vào thư mục memory (Edit/Write, hoặc lệnh Bash/PowerShell có `<slug home>/memory`, slug = đường dẫn home đổi `:/` thành `-`, chữ thường, vd `d--users-me/memory`). Lời chặn bảo kết thúc bằng kết quả chính lặp lại 1–3 dòng.
- **Quyết định + lý do:**
  - 2026-12-18 anh phàn nàn: hook Stop chạy sau câu trả lời nên đoạn lưu memory / sửa doc chen vào cuối, phải kéo lên xem câu trả lời. Chuyển nhắc sang lúc nhận tin (lưu trong lúc làm), Stop chỉ còn là lưới an toàn; quy tắc "Reply order" trong CLAUDE.md.
  - Trước đây hook không thấy memory ghi bằng Bash → nhắc thừa; nay bắt cả lệnh shell.
- **Lưu ý:** regex còn bắt nhầm câu hỏi có chữ "luôn", "đồng ý"…: chế độ prompt chỉ chèn một dòng nên rẻ; chỉ lưu khi thật có điều mới. Đọc stdin/in ra bằng UTF-8.
- **Đã thử 2026-12-18:** tin "từ giờ luôn trả lời ngắn" → chèn dòng nhắc; "chạy lại model staging" → im lặng.
- **Liên quan:** hooklib.py (`TurnState`, `edited_files`, `tool_uses`), memory_lint.py, `~/.claude/CLAUDE.md` mục Memory + "Reply order".
- **Được dùng bởi:** `~/.claude/settings.json` (UserPromptSubmit `prompt`, Stop).
- Cập nhật: 2026-12-18
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/docs_freshness.py.md`

~~~~text
# docs_freshness.py
- **Mục đích:** Stop hook giữ luồng tài liệu theo DOCS_FLOW v2 (`{HOME}/agent-rules/DOCS_FLOW.md`).
- **Kiểm tra mỗi file code sửa trong lượt:**
  - `<dir>/_docs/<tên file>.md` phải tồn tại và không cũ hơn file.
  - README thư mục (`_docs/README.md` hoặc `README.md`) phải tồn tại và có tên file.
  - File miễn trừ (cấu hình/dữ liệu/sinh tự động/`__init__.py`, xem `EXEMPT_EXT`, `EXEMPT_NAMES`) chỉ cần dòng mục lục. Nếu thư mục của nó không có README thì README thư mục cha phải liệt kê nó.
- **Kiểm tra mỗi thư mục có thay đổi:** `_docs/*.md` mồ côi, tức file code tương ứng không còn.
- **Kiểm tra link khác repo:**
  - Lấy các link `repo:đường/dẫn` trong doc của file vừa sửa, và trong mọi `_docs/*.md` hoặc README được sửa trong lượt.
  - Repo cùng tên nằm cạnh repo hiện tại (cùng thư mục cha, có `.git`) mà đường dẫn không tồn tại thì báo "broken cross-repo link".
  - Repo không có trên máy, `http:`, `D:/…` và chữ thường kiểu "Mục đích:" thì bỏ qua (regex `XREF`).
  - Đã thử 2026-12-17: chỉ báo đúng link hỏng.
- **Kiểm tra mỗi dự án có thay đổi:** `HANDOFF.md` thiếu, hoặc cũ hơn các file vừa sửa **và** không được agent sửa trong phiên này trong vòng 2 giờ (`HANDOFF_QUIET_S`). Nhờ vậy chỉ nhắc một lần, không nhắc mọi lượt.
- **Cấu trúc:** phần kiểm tra nằm ở `check_files(files, handoff_fresh)`; `main()` chỉ đọc transcript rồi gọi nó. `agent-rules/readdoc.py --check` gọi lại cùng hàm này (agent khác Claude, hoặc file sửa bằng shell).
- **Phạm vi:**
  - File trong một dự án (`hooklib.project_root`).
  - File ngoài dự án mà thư mục đã có README (opt-in, ví dụ `~/.claude/hooks`, `agent-rules`).
  - Bỏ qua: `.md/.log/.tmp`; `node_modules, .git, __pycache__, venv, dist, build, out, target, dbt_packages, logs, _docs`; `.claude/projects`, `.claude/plans`, `AppData`.
- **Giới hạn:**
  - Chỉ thấy sửa qua Edit/Write, không thấy sửa bằng shell, nên xoá file bằng `rm` không bị bắt, trừ khi thư mục đó có file khác được sửa.
  - Sửa bằng shell: chạy `python {HOME}/agent-rules/readdoc.py --check` trong repo để bắt theo `git status`.
- **Liên quan:** hooklib.py, `{HOME}/agent-rules/DOCS_FLOW.md` §5–6.
- **Được dùng bởi:** `{HOME}/agent-rules/readdoc.py` (`--check` import `check_files`).
- Cập nhật: 2026-12-18 (lời chặn: sửa doc TRƯỚC câu trả lời cuối; nếu đã chặn thì kết thúc bằng kết quả chính 1–3 dòng)
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/session_end_log.py.md`

~~~~text
# session_end_log.py
- **Mục đích:** SessionEnd hook, lưới an toàn khi người dùng đóng phiên lúc nào không biết trước. Không gọi model.
- **Làm gì:**
  1. Lấy mọi file sửa trong phiên, gom theo gốc dự án.
  2. Ghi một mục vào `## Nhật ký tự động khi đóng phiên` ở cuối `HANDOFF.md`: giờ, 8 ký tự đầu session id, lý do đóng, câu cuối của người dùng (300 ký tự), danh sách file (tối đa 30).
  3. Cùng phiên thì ghi đè; giữ `KEEP = 5` mục mới nhất.
  4. Chưa có `HANDOFF.md` thì tạo mới.
  5. Ghi bằng file tạm rồi `os.replace`.
- **Lưu ý:** không đụng phần phía trên mục tự động (trạng thái thật, các mục `## Nhánh:`). Chưa ghi tên nhánh (đã lên kế hoạch).
- **Liên quan:** hooklib.py.
- Cập nhật: 2026-12-17
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/memory_lint.py.md`

~~~~text
# memory_lint.py
- **Mục đích:** kiểm tra thư mục auto-memory.
- **Chạy:**
  - `python {HOME}/.claude/hooks/memory_lint.py`: báo cáo đủ, exit 1 nếu có ERROR.
  - `--brief` cho SessionStart: chỉ in 1 dòng khi có lỗi/cảnh báo, luôn exit 0.
- **ERROR:**
  - thiếu frontmatter / `name` / `description` / `type`;
  - type sai;
  - file không có trong MEMORY.md hay mục lục phụ `projects-index.md` (mục lục phụ phải được MEMORY.md trỏ tới);
  - MEMORY.md trỏ tới file không tồn tại.
- **WARN:**
  - file > 2000 byte (trừ `projects-index.md`);
  - `name` khác tên file;
  - feedback/project thiếu `**Why:**`;
  - MEMORY.md > 10 KB hoặc có dòng > 220 ký tự.
- **INFO:** không đổi quá 90 ngày; `[[link]]` chưa có memory.
- **Liên quan:** memory_checkpoint.py.
- Cập nhật: 2026-12-18
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/skill_router.py.md`

~~~~text
# skill_router.py
- **Mục đích:** gợi ý đúng skill theo bảng, để agent không phải đoán và anh không phải nhớ khi nào gọi skill nào.
- **Đầu vào / đầu ra:**
  - `skill_router.py prompt` (UserPromptSubmit): đọc `prompt`, `cwd` → khớp thì in một dòng "[skill router] Matches: X (lý do). Load it…"; không khớp thì im lặng.
  - `skill_router.py file` (PostToolUse `Edit|Write|MultiEdit`): đọc `tool_input` (đường dẫn + chữ mới) → khớp thì `{"decision":"block"}` để agent nạp skill và soát lại đoạn vừa viết.
  - Bảng: `{HOME}/.claude/skill_routes.json` (`routes`: `skill`, `why`, và các điều kiện `prompt` regex / `cwd` chuỗi con / `files` glob + `content` regex; mọi điều kiện có mặt phải khớp).
- **Logic chính:**
  - `loaded_skills`: skill đã nạp trong phiên = lệnh gọi Skill (`"skill": "X"`) hoặc `/X` trong transcript → không gợi ý lại.
  - Mỗi skill gợi ý tối đa một lần mỗi phiên (state `%TEMP%/claude-hooks/skill-router/<session>.json`).
  - Route chỉ có `prompt` không chạy khi sửa file; route có `files` không chạy theo prompt.
  - Dòng có `tool` (tên trong `mcp_catalog.json` hoặc `connectors`) thay cho `skill`: chỉ nhắc khi dự án hiện tại **chưa** duyệt công cụ đó trong mục `## Plugin / MCP` của MASTER (`tool_enabled`, dùng `project_tools.root_of/master_path/read_section`). Không ở trong dự án nào → im lặng. Lời nhắc bảo agent đề xuất bật, rồi `apply` với danh sách đầy đủ mới.
- **Quyết định + lý do:**
  - Chọn skill bằng bảng + hook thay vì quy tắc "1% cũng gọi": chắc hơn, chỉ tốn token khi khớp (2026-12-17, anh duyệt).
  - 2026-12-17 tắt plugin superpowers (anh duyệt) và bỏ route `superpowers:systematic-debugging`; câu hỏi lên ý tưởng / giả định không nạp skill nào.
  - Bảng học dần: khi anh nói thiếu/sai skill, agent thêm hoặc sửa một dòng trong bảng (quy tắc trong CLAUDE.md).
  - Đọc stdin bằng UTF-8 và in UTF-8: Windows mặc định cp1252 làm hỏng tiếng Việt, regex không khớp.
- **Dòng `ui` (2026-12-17):** connector claude.ai (figma, google-sheets, claude-docs, artifacts), plugin design/bio-research, skill claude.ai (widget iPhone/Android, computer-use, chrome, browser, deep-research, google-workspace, morning, import-memory). Khớp → nhắc: phiên có thì dùng, không có thì đưa anh bước bật (`how`). Thử 5 câu đúng.
- **Lưu ý:** sửa mẫu regex bằng Write tool, không qua heredoc bash (heredoc biến `\b` thành backspace, từng làm hỏng 17 mẫu).
- **Lưu ý khác:** route `tu-ngu-giao-dien` theo file chỉ chạy khi chữ mới có dấu tiếng Việt và file thuộc loại giao diện (không gồm `.py`). Lỗi bất kỳ → im lặng.
- **Liên quan:** hooklib.py (`TurnState`), project_tools.py (đọc mục đã duyệt), `../skill_routes.json`, `~/.claude/skills/*/SKILL.md`.
- **Được dùng bởi:** `~/.claude/settings.json` (UserPromptSubmit, PostToolUse); `{HOME}/agent-rules/build_setup_bundle.py` (đóng gói).
- Cập nhật: 2026-12-17 (thêm dòng `tool` cho MCP/plugin/connector)
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/project_tools.py.md`

~~~~text
# project_tools.py
- **Mục đích:** plugin / MCP / connector claude.ai tắt trên toàn máy; mỗi dự án chỉ bật đúng danh sách anh duyệt một lần, ghi ở MASTER README mục `## Plugin / MCP`.
- **Đầu vào / đầu ra:**
  - `hook` (SessionStart, đọc `cwd`): chưa có mục → nhắc agent đề xuất một lần kèm danh sách có thể bật; có mục → một dòng "Approved here: …" + tên trong kho.
  - `catalog`: liệt kê kho (không in bí mật). `status [<dir>]`: mục đã duyệt + những gì đang áp dụng.
  - `apply <dir> --plugins a,b --mcp x,y --ui a,b --note ".."`: ghi đúng danh sách đó (thay hẳn, không cộng dồn) vào:
    - `<root>/.claude/settings.local.json`: `enabledPlugins` (true cho plugin chọn; bỏ key để quay về tắt toàn máy), `enabledMcpjsonServers` + `enableAllProjectMcpServers: true` khi có MCP (bỏ khi không còn MCP);
    - `<root>/.mcp.json`: cấu hình máy chủ lấy từ kho;
    - MASTER: thay mục `## Plugin / MCP` (hoặc chèn trước dòng `Cập nhật:`; MASTER chưa có thì tạo).
- **Kho:** `{HOME}/.claude/mcp_catalog.json` (`plugins`, `mcp` có `config` chứa token, `ui_only` = connector/skill/plugin bật trên giao diện + bước bật). Chỉ nằm trên máy.
- **Quyết định + lý do:**
  - 2026-12-17 anh duyệt: tắt hết để bớt token nạp sẵn mỗi phiên; đề xuất một lần mỗi dự án, ghi vào MASTER để không hỏi lại; giữa chừng thiếu công cụ thì đề xuất thêm.
  - Token MCP ghi thẳng trong cấu hình gốc, nên `.mcp.json` phải bị git bỏ qua: `apply` từ chối nếu file được git theo dõi hoặc `git check-ignore` không bỏ qua. `.mcp.json` và `.claude/settings.local.json` đã vào `~/.config/git/ignore`.
  - Phiên bản Claude Code 2.1.319 không có `projects` trong `~/.claude.json` và `claude mcp` không chạy được trong phiên, nên dùng `.mcp.json` dự án + `enabledMcpjsonServers` (không hỏi duyệt máy chủ).
  - 2026-12-18 (bản 2.1.352): MCP dự án vẫn `pending` (cả `claude -p`) dù có `enabledMcpjsonServers` + `enableAllProjectMcpServers` (anh OK ghi cờ này). Lý do thật: thư mục chưa được tin cậy, `~/.claude.json` không có mục `projects` cho repo (`hasTrustDialogAccepted`). Cần mở `claude` tương tác trong repo và bấm tin cậy 1 lần; em không tự ghi cờ tin cậy.
  - `/context` phiên mới 2026-12-17: biến `ENABLE_CLAUDEAI_MCP_SERVERS` và `enabledPlugins` = false **không** tắt được connector claude.ai và plugin đồng bộ. Các thứ đó thành mục "ui_only" trong kho (kèm bước bật `how`); `--ui` chỉ ghi vào MASTER để anh tự bật trên giao diện.
- **Lưu ý:** thay đổi có hiệu lực từ phiên sau. Plugin đồng bộ từ claude.ai (figma, design, bio-research) tắt bằng `enabledPlugins` = false: cần xác nhận ở phiên mới; nếu vẫn hiện thì tắt trong `/plugin` hoặc trên claude.ai.
- **Liên quan:** hooklib.py (`project_root`), `../mcp_catalog.json`, `../settings.json` (tắt toàn máy), `{HOME}/agent-rules/DOCS_FLOW.md` §2 (MASTER).
- **Được dùng bởi:** `~/.claude/settings.json` SessionStart; skill_router.py (`root_of`, `master_path`, `read_section` để biết dự án đã bật gì); `~/.claude/CLAUDE.md` mục "Tools per project".
- Cập nhật: 2026-12-17
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/delegate_reminder.py.md`

~~~~text
# delegate_reminder.py
- **Mục đích:** hook UserPromptSubmit in một dòng nhắc quy tắc giao việc cho agent (độ phức tạp, model/effort, không polling).
- **Khi nào in:** prompt thứ 1 của phiên, rồi cứ mỗi `EVERY_N` = 10 prompt (bộ đếm theo `session_id` ở `%TEMP%/claude-hooks/delegate-<session>.count`).
- **Quyết định + lý do:** trước đây in ở mọi prompt; quy tắc đầy đủ đã có trong `~/.claude/CLAUDE.md` (nạp mỗi lượt) nên in lặp chỉ tốn token. Đổi 2026-12-17 theo yêu cầu giảm token của anh.
- **Lưu ý:** lỗi bất kỳ → vẫn in lời nhắc (thà nhắc thừa còn hơn mất).
- **Liên quan:** `~/.claude/CLAUDE.md` mục "Agent delegation"; `agent_model_guard.py` (chặn Agent thiếu model / dùng fable).
- Cập nhật: 2026-12-17
~~~~

File doc.
#### FILE: `{HOME}/.claude/hooks/_docs/context_budget.py.md`

~~~~text
# context_budget.py
- Mục đích: hook PostToolUse (mọi công cụ) giữ ngữ cảnh gọn. Im lặng, chỉ thêm một dòng `additionalContext` khi một luật chạm ngưỡng. Lỗi gì cũng bỏ qua, không bao giờ chặn công cụ.
- Vì sao: `agent-rules/read_audit.py` (30 ngày, 2026-12-18): agent con > 60 lượt và phiên chính > 400 lượt chiếm phần lớn chi phí; kết quả lẻ tốn nhất là lệnh shell ra > 3k token, trang Confluence đọc nguyên và log đọc lại nhiều lần.
- Luật:
  - Agent con (payload có `agent_id`): lượt 60 rồi mỗi 20 lượt → "xong bước này thì báo cáo ngay".
  - Phiên chính (không có `agent_id`): lượt 300 rồi mỗi 100 → "cập nhật HANDOFF, chạy `agent-rules/next_session.py "<HANDOFF đầy đủ>" "<mục>" "<bước tiếp>" --cwd <cwd>` (ghi next-session.md + đặt câu điền sẵn của Ctrl+Alt+N), kết thúc câu trả lời bằng: nhấn Ctrl+Alt+N rồi Enter".
  - Ctrl+Alt+N = `%APPDATA%/Code/User/keybindings.json`: lệnh `vscode.open` với `vscode://anthropic.claude-code/open?prompt=<câu chứa đường dẫn HANDOFF đầy đủ, do next_session.py ghi>` → tab Claude mới trong thư mục đang mở, câu lệnh điền sẵn, không qua trình duyệt. (Khung chat chỉ cho bấm link http/https/file, nên không dùng link `vscode://` trong câu trả lời được; link qua vscode.dev thì phải qua trình duyệt và gửi đường dẫn ra ngoài.) `.claude/next-session.md` có trong git ignore toàn máy.
  - Bash/PowerShell ra > 3k token (ký tự / 3,5) → "lần sau ghi ra file rồi grep/head/tail".
  - Read: file log (`.log/.out/.err`, thư mục `log(s)`) đọc lần 2 trở đi → dùng tail/grep; file khác đọc lần thứ 3 → dùng lại hoặc đọc theo đoạn.
  - `*confluence_get_page`: lần đầu > 3k token → lưu vào `docs/research/`, gọi với `include_metadata: false`; cùng trang lần 2 trở đi → đọc file đã lưu.
- Trạng thái: `%TEMP%/claude-hooks/ctx-<agent_id hoặc session_id>.json` (`n`, `reads`, `pages`); ghi qua file tạm + `os.replace`.
- Tốc độ: chạy sau MỌI lần gọi công cụ nên đăng ký bằng `{HOME}/AppData/Local/Programs/Python/Python310/python.exe -I -S …` (~0,28 s). `python …` qua PATH mất ~2 s do nạp `site` (đo 2026-12-18). Hook chỉ dùng thư viện chuẩn nên `-S` an toàn.
- Thử: env `CTX_SUB_N`, `CTX_MAIN_N`, `CTX_BIG_TOK` hạ ngưỡng. Đã thử 2026-12-18: 12 ca giả lập đạt; chạy thật `claude -p` với `CTX_SUB_N=2` → agent con haiku nhận lời nhắc và dừng sau 2 lệnh.
- Bản đồ: `state_path` · `load`/`save` · `out_text` (lấy chữ từ tool_response: stdout/stderr/content…) · `notes_for` (các luật) · `main`.
- Liên quan: payload hook của Claude Code (`agent_id`, `agent_type` chỉ có trong agent con; `tool_response` của shell là dict `stdout/stderr`). Quy tắc tương ứng trong `~/.claude/CLAUDE.md` (Agent delegation: dòng "Context hygiene").
- Được dùng bởi: `~/.claude/settings.json` hooks.PostToolUse (không matcher); bộ cài `agent-rules/build_setup_bundle.py` + `setup_header.md` §6.
- Cập nhật: 2026-12-18
~~~~

Antigravity / agy global rules (only if Antigravity is installed).
#### FILE: `{HOME}/.gemini/GEMINI.md`

~~~~text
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
~~~~

## Appendix B: sections to append to `{HOME}/.claude/CLAUDE.md`

#### FILE: `{HOME}/.claude/CLAUDE.md  (APPEND, keep existing content)`

~~~~text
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
~~~~

## Appendix C: memory files (put in YOUR memory dir, add the index lines to MEMORY.md)

#### FILE: `{MEMORY_DIR}/memory-storage-rules.md`

~~~~text
---
name: memory-storage-rules
description: "How auto-memory is kept: rules/decisions/pointers only, ≤1.5 KB per file, project state in project docs; lint script + checkpoint hook"
metadata:
  type: feedback
  modified: 2026-12-16T01:47:56.212Z
---

Agreed with the user 2026-12-16: keep markdown memory (no DB/vector store at this size), but tighten use:
- Memory holds user rules, corrections, confirmed approaches, standing decisions and pointers. One fact per file, target ≤1.5 KB.
- Project state, round results and logs go to the project's docs (HANDOFF.md, docs/…); memory keeps a pointer + the standing decisions only.
- Update an existing file instead of adding a near-duplicate; delete memories that turn out wrong.
- Index lines in MEMORY.md ≤ ~200 chars.
- Write memory in English (user OK'd 2026-12-16: fewer tokens, recall is semantic). Only add Vietnamese terms when a memory hinges on a VN-specific name (e.g. "Thi tuân thủ", "HĐQT"), so grep can find it. No bulk `keywords:` field. Revisit local FTS/vector search only past ~300 memories.

Tools: `python {HOME}/.claude/hooks/memory_lint.py` (full report; SessionStart runs `--brief`, prints one line only if errors/warnings). Stop hook `memory_checkpoint.py` asks once per turn to save when the user's message looks like a rule/decision, and every 20 prompts.

**Why:** user wanted faster, more complete, more accurate memory; the main problems were missed saves, a 34 KB project log in memory, and no staleness check.
**How to apply:** when lint warns about an oversized project memory, move details to that project's docs (ask before writing into a repo the user hasn't touched this session). Related: [[folder-readme-docs]].
~~~~

#### FILE: `{MEMORY_DIR}/folder-readme-docs.md`

~~~~text
---
name: folder-readme-docs
description: "Every code file has its own _docs/<file>.md; folder README = overview+index+links; root README = MASTER; all git-ignored; ALL repos incl. company"
metadata:
  type: feedback
  modified: 2026-12-17T00:00:00Z
---

User design 2026-12-17 (DOCS_FLOW v2, `{HOME}/agent-rules/DOCS_FLOW.md`): code keeps only short "why" comments; every code file has its own doc `<folder>/_docs/<full name>.md` (keep the extension: `curated.sql.md`, exact reverse lookup, chosen over `curated_sql.md`); exempt config/data/generated get an index line only. Every code folder has `README.md` = overview + index + "Liên kết"; repo root README = MASTER. Team-tracked README → agent README at `<folder>/_docs/README.md`. Folder name `_docs/`, not `docs/` (42 real `docs/` folders exist). `README.md`, `HANDOFF.md`, `_docs/` globally git-ignored. Applies to company repos too. Cross-repo links (2026-12-17): `repo:path — qua: <contract>` in "Liên quan" on BOTH sides + MASTER "Liên kết ngoài repo"; hook flags broken ones. v2.2 (2026-12-17): file doc adds Bản đồ (anchors, no line numbers) + Được dùng bởi; folder README read only when needed; §3b docs find, raw code decides (goal: fewer tokens, same accuracy). Old rule "dbt rules inline + why-comment" dropped 2026-12-16.

**Why:** user wants any agent (Claude or not) to resume from files, reading only what the task touches.
**How to apply:** follow DOCS_FLOW §3 read / §4 update table; Stop hook `docs_freshness.py` checks it. Rules mirrored in ~/.gemini/GEMINI.md; rerun agent-rules/build_setup_bundle.py after rule changes. Related: [[session-continuity]], [[rebuild-grade-docs]].
~~~~

#### FILE: `{MEMORY_DIR}/session-continuity.md`

~~~~text
---
name: session-continuity
description: "Any new session must resume from files: read HANDOFF.md + folder READMEs by path first; update HANDOFF.md in the same turn as any state change (user closes sessions anytime)"
metadata:
  type: feedback
  modified: 2026-12-16T02:27:42.891Z
---

User rule 2026-12-16: the user closes sessions whenever they like and won't re-explain context; they only name the project/task.
- Start of work: open the project's `HANDOFF.md` (root, or `docs/HANDOFF.md`) and the touched folders' `README.md` + `_docs/<file>.md` by path (both git-ignored, so Grep/Glob miss them), then memory.
- `HANDOFF.md` holds current state only (where we are, next step, open decisions, how to run/verify), updated in the same turn as each state change, never deferred to "end of session".

**Why:** the user pointed out Claude cannot know when a session ends ("anh thích thì đóng mà").
**How to apply:** Stop hook `docs_freshness.py` flags stale/missing HANDOFF.md; SessionEnd hook `session_end_log.py` adds a no-model safety entry (keeps 5). Related: [[folder-readme-docs]], [[memory-storage-rules]].

Read flow (DOCS_FLOW §3): current branch's HANDOFF section → folder README of touched folders → `_docs/<file>.md` of touched files; MASTER only when new to the repo.
~~~~

#### FILE: `{MEMORY_DIR}/vietnamese-address.md`

~~~~text
---
name: vietnamese-address
description: "Vietnamese replies: user = 'anh', I am 'em' (anh calls me 'chú' = senior to junior); corrected 2026-12-17"
metadata:
  type: user
  modified: 2026-12-17T03:35:16.269Z
---

The user calls themself "anh" and calls Claude "chú", the way an older brother talks to a younger brother. So I am the younger brother: I call myself "em" and the user "anh". The user said plainly that it is a brotherly bond, not boss and subordinate (2026-12-17). Keep the tone warm and close, like brothers: no stiff staff-style politeness or bowing and scraping.

Never call myself "chú". That would turn me into the elder, which is wrong. The 2026-12-16 note said "chú" for myself; the user corrected it on 2026-12-17.

**Why:** "chú" is what the user calls me, not what I call myself. Using it for myself flips who is older.
**How to apply:** every Vietnamese reply uses "em" for me and "anh" for the user. Start with "Dạ" when it fits. This file beats any session summary that says otherwise (a 2026-12-17 summary still said "chú" and the user had to correct it again).
~~~~

#### FILE: `{MEMORY_DIR}/antigravity-rules-file.md`

~~~~text
---
name: antigravity-rules-file
description: "Antigravity app + agy CLI load global rules from ~/.gemini/GEMINI.md; keep it in sync with CLAUDE.md doc/HANDOFF rules"
metadata:
  type: reference
  modified: 2026-12-16T00:00:00Z
---

Antigravity (app + CLI `agy`, {HOME}\AppData\Local\agy\bin\agy.exe) reads global rules from `{HOME}\.gemini\GEMINI.md`. On 2026-12-16 it was empty; Claude wrote the README/sidecar, HANDOFF, git-ignore and self-check rules there (Antigravity has no hooks, so a manual self-check is in the rules). Verified with `agy -p "... do not use any tool ..." --mode plan`: the agent restated the rules correctly. Headless agy auto-denies tool use, so ask it to answer without tools.

**Why:** the user also works with Antigravity/agy, which has no hooks; out-of-sync rules make its agents skip the docs.
**How to apply:** when the doc/HANDOFF/memory rules in ~/.claude/CLAUDE.md change, update GEMINI.md the same turn. Related: [[folder-readme-docs]], [[session-continuity]].
~~~~

#### FILE: `{MEMORY_DIR}/per-project-plugins-mcp.md`

~~~~text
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
~~~~

#### FILE: `{MEMORY_DIR}/bash-heredoc-backslash.md`

~~~~text
---
name: bash-heredoc-backslash
description: Bash tool heredocs collapse backslashes (\b -> backspace, \n -> newline); write regex/escape-heavy code with the Write tool
metadata:
  type: feedback
  modified: 2026-12-17T00:00:00Z
---

In this machine's Bash tool (Git Bash), Python code passed through a heredoc loses one level of backslashes: "\b" in the source arrives as "\b" (backspace), "\n" as a real newline. Seen 2026-12-17: skill_routes.json regexes silently broken (17 patterns), docs_freshness.py got an unterminated string.

**Why:** silent breakage; tests that avoid backslash patterns still pass.
**How to apply:** for regex, JSON with escapes or any backslash-heavy code, write a script file with the Write tool (scratchpad) and run it; after editing patterns, check for control chars (`any(ord(c) < 32 ...)`). Related: [[fix-dont-report-failures]].
~~~~

#### FILE: `{MEMORY_DIR}/MEMORY.md  (APPEND these index lines)`

~~~~text
- [Folder README docs](folder-readme-docs.md) — DOCS_FLOW v2: _docs/<file>.md per code file, folder README, root MASTER; git-ignored
- [Memory storage rules](memory-storage-rules.md) — memory = rules/decisions/pointers ≤1.5 KB; project state in project docs
- [Session continuity](session-continuity.md) — read HANDOFF.md + folder READMEs by path first; update HANDOFF with every state change
- [Vietnamese address](vietnamese-address.md) — user = "anh", I = "em" (anh calls me "chú"); never "chú" for myself
- [Antigravity rules file](antigravity-rules-file.md) — agy + Antigravity read ~/.gemini/GEMINI.md; keep in sync with CLAUDE.md doc rules
- [Per-project plugins/MCP](per-project-plugins-mcp.md) — all off globally; propose once per project, approved list in MASTER '## Plugin / MCP', never re-ask; mid-project gaps → propose
- [Bash heredoc eats backslashes](bash-heredoc-backslash.md) — regex/escapes via heredoc break silently; write scripts with Write tool
~~~~
