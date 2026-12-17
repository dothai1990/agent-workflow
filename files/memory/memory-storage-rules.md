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
