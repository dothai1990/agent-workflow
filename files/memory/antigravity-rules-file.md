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
