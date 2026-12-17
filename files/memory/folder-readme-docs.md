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
