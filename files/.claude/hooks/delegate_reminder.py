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
