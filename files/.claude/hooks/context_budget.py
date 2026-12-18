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
