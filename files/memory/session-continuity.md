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
