"""Stop hook: docs of files edited this turn must exist and be current (DOCS_FLOW v2).

For each code file F edited this turn (Edit/Write/NotebookEdit; shell edits are not seen):
  - file doc   <dir>/_docs/<F name>.md  must exist and not be older than F
               (exempt files - config/data/generated/__init__.py - need only an index line)
  - folder README  <dir>/_docs/README.md or <dir>/README.md  must exist and mention F's name
For each folder touched: orphan _docs/*.md whose code file no longer exists.
For each project touched (hooklib.project_root): HANDOFF.md missing, or older than the edits and not
  edited by the agent this session within the last 2 h (so it nags once, not every turn).
Cross-repo links `repo:path` in the file docs checked, and in docs edited this turn, must resolve
when the repo sits next to this one (same parent folder); unknown repos are not checked.
Files outside any project are checked only if their folder already has a README (opt-in).
Blocks the stop once per human turn with the list. Fails open. check_files() is reused by
agent-rules/readdoc.py --check. Docs: hooks/_docs/docs_freshness.py.md.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

SKIP_PREFIXES = hl.NO_PROJECT_PREFIXES
SKIP_DIRS = {"node_modules", ".git", "__pycache__", ".venv", "venv", "dist", "build", "out", "target",
             ".idea", ".vscode", "dbt_packages", "logs", "_docs"}
SKIP_EXT = {".md", ".log", ".tmp"}
EXEMPT_EXT = {".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".csv", ".tsv", ".txt", ".lock", ".env",
              ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".xlsx", ".parquet", ".gz", ".zip"}
EXEMPT_NAMES = {"__init__.py", ".gitkeep", ".gitignore", ".user.yml"}


def skipped(p):
    n = os.path.normcase(p)
    if any(n.startswith(s) for s in SKIP_PREFIXES):
        return True
    if os.path.splitext(p)[1].lower() in SKIP_EXT:
        return True
    parts = {x.lower() for x in os.path.normpath(p).split(os.sep)}
    return bool(parts & SKIP_DIRS)


def exempt(p):
    name = os.path.basename(p)
    return name in EXEMPT_NAMES or os.path.splitext(name)[1].lower() in EXEMPT_EXT


XREF = re.compile(r"(?<![\w/\.:-])([A-Za-z0-9][\w.-]*):([\w.-]+(?:/[\w.-]+)+|[\w-]+\.[A-Za-z0-9]+)")


def git_root(p):
    d = os.path.dirname(os.path.abspath(p))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def broken_xrefs(doc):
    """`repo:path` links in a doc whose repo sits next to this repo but whose path is gone."""
    root = git_root(doc)
    if not root or not os.path.isfile(doc):
        return []
    parent = os.path.dirname(root)
    with open(doc, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    bad = []
    for repo, rel in set(XREF.findall(text)):
        other = os.path.join(parent, repo)
        if repo == os.path.basename(root) or not os.path.exists(os.path.join(other, ".git")):
            continue  # same repo, or not a sibling repo on this machine: cannot verify
        if not os.path.exists(os.path.join(other, rel.rstrip(".,;)`"))):
            bad.append("%s:%s" % (repo, rel))
    return bad


def folder_readme(d):
    for cand in (os.path.join(d, "_docs", "README.md"), os.path.join(d, "README.md")):
        if os.path.exists(cand):
            return cand
    return None


HANDOFF_QUIET_S = 2 * 3600  # HANDOFF edited this session less than 2 h ago: do not nag


def check_files(files, handoff_fresh=lambda root, h: False):
    """Problems for these edited files (paths). handoff_fresh(root, handoff_path) -> True skips the
    HANDOFF nag for that project. Used by the hook and by agent-rules/readdoc.py --check."""
    problems, dirs, roots, scan = [], set(), {}, set()
    for f in files:  # docs edited: scan their cross-repo links
        if f.lower().endswith(".md") and ("_docs" in f.replace("\\", "/").split("/") or os.path.basename(f) == "README.md"):
            scan.add(f)
    for f in files:
        if skipped(f):
            continue
        d, name = os.path.dirname(f), os.path.basename(f)
        if os.path.isdir(d):
            dirs.add(d)
        if not os.path.isfile(f):
            continue
        root = hl.project_root(f)
        if root:
            roots[root] = max(roots.get(root, 0), os.path.getmtime(f))
        if not root and folder_readme(d) is None:
            continue  # loose files outside any project, folder not opted in with a README
        if not exempt(f):
            doc = os.path.join(d, "_docs", name + ".md")
            scan.add(doc)
            if not os.path.exists(doc):
                problems.append("missing file doc: %s" % doc)
            elif os.path.getmtime(doc) + 1 < os.path.getmtime(f):
                problems.append("file doc older than code: %s" % doc)
        rd = folder_readme(d)
        if rd is None and exempt(f):
            rd = folder_readme(os.path.dirname(d))  # folder with only exempt files: parent README lists it
        if rd is None:
            problems.append("missing folder README: %s" % os.path.join(d, "README.md"))
        else:
            with open(rd, encoding="utf-8", errors="replace") as fh:
                if name not in fh.read():
                    problems.append("%s not in index of %s" % (name, rd))

    for d in dirs:
        dd = os.path.join(d, "_docs")
        if os.path.isdir(dd):
            for doc in os.listdir(dd):
                if doc.endswith(".md") and doc != "README.md" and not os.path.exists(os.path.join(d, doc[:-3])):
                    problems.append("orphan file doc (code file gone): %s" % os.path.join(dd, doc))

    for doc in sorted(scan):
        for x in broken_xrefs(doc):
            problems.append("broken cross-repo link %s in %s" % (x, doc))

    for root, newest in roots.items():
        h = os.path.join(root, hl.HANDOFF)
        if not os.path.exists(h):
            problems.append("missing HANDOFF.md: %s" % h)
        elif os.path.getmtime(h) + 1 < newest and not handoff_fresh(root, h):
            problems.append("HANDOFF.md not updated this session / > 2 h (update only if project state changed): %s" % h)
    return problems


def main():
    data = json.load(sys.stdin)
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    rows = hl.load_rows(path)
    hum = hl.human_indexes(rows)
    if not hum:
        return
    start = hum[-1]
    turn_key = rows[start].get("uuid", str(start))
    st = hl.TurnState("docs-freshness", data.get("session_id"))
    if st.data.get("blocked_turn") == turn_key:
        return

    session_edits = {os.path.normcase(os.path.abspath(f)) for f in hl.edited_files(rows)}

    def handoff_fresh(root, h):  # edited by the agent this session, and recently
        return (os.path.normcase(os.path.abspath(h)) in session_edits
                and time.time() - os.path.getmtime(h) < HANDOFF_QUIET_S)

    problems = check_files(hl.edited_files(rows[start + 1:]), handoff_fresh)
    if not problems:
        return
    st.data["blocked_turn"] = turn_key
    st.save()
    reason = (
        "Docs check ({HOME}/agent-rules/DOCS_FLOW.md): fix before you finish.\n  %s\n"
        "File doc = <folder>/_docs/<file>.md (purpose, inputs/outputs, logic, decisions + why, gotchas, Bản đồ "
        "(anchors, large files), Liên quan, Được dùng bởi, 'Cập nhật: YYYY-MM-DD'); folder README = overview + index + "
        "'Liên kết'; HANDOFF = current state of the branch section. If the change does not alter anything a doc says "
        "(typo, format), say so in one line. Next time update docs BEFORE writing the final answer. After fixing, "
        "end with the key result of your answer again in 1-3 lines, so the answer stays at the bottom."
        % "\n  ".join(problems)
    )
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
