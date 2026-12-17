"""First run of the docs workflow on a machine: check the setup, then scaffold every repo.

Usage:
  python first_run.py <root> [<root> ...]            check setup + dry run on every git repo found
  python first_run.py <root> [<root> ...] --write    same, then create the README skeletons
  --include-worktrees                                also scaffold git worktrees (.git is a file); skipped by default
Repos are found by walking each root (max depth 4) for folders holding .git.
With --write, each repo's `git status --porcelain` is compared before/after: it must not change.
Docs: agent-rules/_docs/first_run.py.md
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scaffold_docs as sd  # noqa: E402

HOME = os.path.expanduser("~")
SKIP = {"node_modules", "AppData", ".venv", "venv", "dbt_packages", "target", "_docs", "$Recycle.Bin"}
MAX_DEPTH = 4


def git(args, cwd=None):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip(), r.returncode


def check_setup():
    ok = True
    out = []
    excl, _ = git(["config", "--global", "--get", "core.excludesFile"])
    path = os.path.expanduser(excl) if excl else os.path.join(HOME, ".config", "git", "ignore")
    lines = set(open(path, encoding="utf-8").read().split()) if os.path.exists(path) else set()
    for pat in ("README.md", "HANDOFF.md", "_docs/"):
        good = pat in lines
        ok &= good
        out.append("%s git ignore has %s (%s)" % ("OK  " if good else "MISS", pat, path))
    settings = os.path.join(HOME, ".claude", "settings.json")
    text = open(settings, encoding="utf-8").read() if os.path.exists(settings) else ""
    for h in ("memory_checkpoint.py", "docs_freshness.py", "session_end_log.py", "memory_lint.py", "skill_router.py"):
        good = h in text and os.path.exists(os.path.join(HOME, ".claude", "hooks", h))
        ok &= good
        out.append("%s hook %s registered + file present" % ("OK  " if good else "MISS", h))
    for f in (os.path.join(HERE, "DOCS_FLOW.md"), os.path.join(HOME, ".claude", "CLAUDE.md")):
        good = os.path.exists(f)
        ok &= good
        out.append("%s %s" % ("OK  " if good else "MISS", f))
    gem = os.path.join(HOME, ".gemini", "GEMINI.md")
    if os.path.isdir(os.path.dirname(gem)):
        good = os.path.exists(gem) and "_docs/" in open(gem, encoding="utf-8").read()
        out.append("%s Antigravity rules %s" % ("OK  " if good else "MISS", gem))
    return ok, out


def find_repos(root, worktrees=False):
    root = os.path.abspath(root)
    found = []
    for dirpath, dirnames, _ in os.walk(root):
        depth = dirpath[len(root):].count(os.sep)
        is_wt = os.path.isfile(os.path.join(dirpath, ".git"))  # worktree / submodule: .git is a file
        if ".git" in dirnames or is_wt:
            if worktrees or not is_wt:
                found.append(dirpath)
            dirnames[:] = []  # don't descend into a repo
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP and not d.startswith(".")] if depth < MAX_DEPTH else []
    return found


def main():
    roots = [a for a in sys.argv[1:] if not a.startswith("--")]
    write = "--write" in sys.argv
    worktrees = "--include-worktrees" in sys.argv
    if not roots:
        print(__doc__)
        return 2
    ok, report = check_setup()
    print("== Setup check")
    print("\n".join("   " + r for r in report))
    if not ok:
        print("   Setup incomplete: finish SETUP_AGENT_WORKFLOW.md steps 2-5 first. Nothing written.")
        return 1
    repos = sorted({r for root in roots for r in find_repos(root, worktrees)})
    print("== %d git repos under %s" % (len(repos), ", ".join(roots)))
    print("   %-60s %6s %6s %5s %7s %6s" % ("repo", "code", "exempt", "gen", "create", "exists"))
    total = 0
    for repo in repos:
        try:
            plans, st = sd.build(repo)
        except Exception as e:  # unreadable repo: report and go on
            print("   %-60s ERROR %s" % (repo[-60:], e))
            continue
        new = [p for p in plans if p[0] == "NEW"]
        total += len(new)
        print("   %-60s %6d %6d %5d %7d %6d%s" % (repo[-60:], st["code"], st["exempt"], st["generated"],
                                                 len(new), st["readme_existing"],
                                                 "  WARN %d long" % st["warn_long"] if st["warn_long"] else ""))
        if write and new:
            before, _ = git(["status", "--porcelain"], cwd=repo)
            for _, target, body in new:
                p = os.path.join(repo, target)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p + ".tmp", "w", encoding="utf-8") as f:
                    f.write(body)
                os.replace(p + ".tmp", p)
            after, _ = git(["status", "--porcelain"], cwd=repo)
            print("      written %d; git status %s" % (len(new), "unchanged" if before == after else
                                                       "CHANGED, check the git ignore setup!"))
    print("== %s %d READMEs in total" % ("Created" if write else "Would create", total))
    if not write:
        print("   Review the table, then rerun with --write after the user's OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
