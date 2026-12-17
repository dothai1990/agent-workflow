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
