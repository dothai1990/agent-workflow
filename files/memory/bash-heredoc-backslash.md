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
