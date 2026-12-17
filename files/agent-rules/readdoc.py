"""Print just enough docs to work on some files (DOCS_FLOW §3), or check the docs (§5) for any agent.

Usage:
  python readdoc.py <file> [<file> ...]           read set: HANDOFF section of the current branch +
                                                   each file's _docs/<file>.md + staleness + how to read the code
      --readme     also print the folder README of each file (add/delete/rename or multi-file work)
      --master     also print the repo MASTER README (new to the repo / cross-folder work)
  python readdoc.py --check [<file> ...]          same checks as the Claude Stop hook docs_freshness.py;
                                                   no files -> every file changed per `git status` in the
                                                   current repo (catches shell edits too). Exit 1 if problems.
Docs: agent-rules/_docs/readdoc.py.md
"""
import datetime as dt
import os
import re
import subprocess
import sys

SMALL_LINES = 300  # DOCS_FLOW §3b: read the whole file up to this size
HOOKS = os.path.join(os.path.expanduser("~"), ".claude", "hooks")
DATE = re.compile(r"Cập nhật:\s*(\d{4}-\d{2}-\d{2})")


def git(args, cwd):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else ""


def repo_root(path):
    d = path if os.path.isdir(path) else os.path.dirname(path)
    while True:
        if os.path.exists(os.path.join(d, ".git")) or os.path.exists(os.path.join(d, "HANDOFF.md")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def handoff_section(root):
    h = os.path.join(root, "HANDOFF.md")
    if not os.path.exists(h):
        return "(no HANDOFF.md)"
    text = read(h)
    branch = git(["branch", "--show-current"], root)
    heads = [m for m in re.finditer(r"(?m)^## .*$", text)]
    want = ("## Nhánh: %s" % branch) if branch else "## Trạng thái"
    for i, m in enumerate(heads):
        line = m.group(0).strip()
        if line == want or line.startswith(want + " ") or (not branch and line.startswith("## Trạng thái")):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            return text[m.start():end].strip()
    names = ", ".join(m.group(0)[3:] for m in heads if "Nhật ký tự động" not in m.group(0))
    return "(no section '%s' in %s; sections: %s)" % (want, h, names or "none")


def code_date(root, f):
    """Date of the file's last change: mtime if it has uncommitted changes, else last commit date."""
    rel = os.path.relpath(f, root)
    if git(["status", "--porcelain", "--", rel], root) or not git(["log", "-1", "--format=%cs", "--", rel], root):
        return dt.date.fromtimestamp(os.path.getmtime(f)).isoformat()
    return git(["log", "-1", "--format=%cs", "--", rel], root)


def folder_readme(d):
    for c in (os.path.join(d, "_docs", "README.md"), os.path.join(d, "README.md")):
        if os.path.exists(c):
            return c
    return None


def read_set(files, with_readme, with_master):
    out, seen_roots = [], set()
    for f in files:
        f = os.path.abspath(f)
        root = repo_root(f) or os.path.dirname(f)
        if root not in seen_roots:
            seen_roots.add(root)
            out.append("==== %s (branch: %s)" % (root, git(["branch", "--show-current"], root) or "-"))
            out.append(handoff_section(root))
            if with_master:
                m = folder_readme(root)
                out.append("---- MASTER %s\n%s" % (m, read(m).strip()) if m else "---- (no MASTER README)")
        d, name = os.path.dirname(f), os.path.basename(f)
        if not os.path.isfile(f):
            out.append("---- %s: file not found (new file? create it + its doc, DOCS_FLOW §4 row 3)" % f)
            continue
        with open(f, "rb") as fh:
            n = fh.read().count(b"\n") + 1
        how = "read the whole file" if n <= SMALL_LINES else "large: read only the blocks named in Bản đồ (grep the anchor)"
        doc = os.path.join(d, "_docs", name + ".md")
        if os.path.exists(doc):
            body = read(doc).strip()
            m = DATE.search(body)
            cd = code_date(root, f)
            state = "STALE: code changed %s, doc %s -> skim code, fix doc first" % (cd, m.group(1)) \
                if m and cd > m.group(1) else ("ok" if m else "no 'Cập nhật' date")
            out.append("---- %s (%d lines; %s)\ndoc %s [%s]\n%s" % (f, n, how, doc, state, body))
        else:
            rd = folder_readme(d)
            line = next((l for l in read(rd).splitlines() if name in l), "") if rd else ""
            out.append("---- %s (%d lines; %s)\nNO file doc (%s): read the code, then create it.%s" % (
                f, n, how, doc, ("\nIndex line: " + line.strip()) if line else ""))
        if with_readme:
            rd = folder_readme(d)
            out.append("---- folder README %s\n%s" % (rd, read(rd).strip()) if rd else "---- (no folder README in %s)" % d)
    return "\n".join(out)


def changed_files(cwd):
    root = repo_root(os.path.abspath(cwd))
    if not root:
        return []
    files = []
    for l in git(["status", "--porcelain", "--untracked-files=all"], root).splitlines():
        path = l[3:].split(" -> ")[-1].strip('"')
        files.append(os.path.join(root, path))
    return files


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--check" in sys.argv:
        sys.path.insert(0, HOOKS)
        try:
            import docs_freshness as df
        except ImportError:
            print("docs_freshness.py not found in %s (install the setup bundle)" % HOOKS)
            return 2
        files = [os.path.abspath(a) for a in args] or changed_files(os.getcwd())
        recent = lambda root, h: (dt.datetime.now().timestamp() - os.path.getmtime(h)) < 2 * 3600  # noqa: E731
        problems = df.check_files(files, recent)
        print("checked %d file(s): %s" % (len(files), "OK" if not problems else "%d problem(s)" % len(problems)))
        for p in problems:
            print("  " + p)
        return 1 if problems else 0
    if not args:
        print(__doc__)
        return 2
    print(read_set(args, "--readme" in sys.argv, "--master" in sys.argv))
    return 0


if __name__ == "__main__":
    sys.exit(main())
