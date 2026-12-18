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
