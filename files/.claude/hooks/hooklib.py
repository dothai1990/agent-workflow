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
