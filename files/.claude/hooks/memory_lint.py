"""Lint the auto-memory folder. Docs: hooks/README.md.

Usage:
  python memory_lint.py            full report, exit 1 if any ERROR
  python memory_lint.py --brief    SessionStart mode: print one short line only when
                                   there are errors/warnings, else nothing
"""
import datetime as dt
import os
import re
import sys

MEM = "{MEMORY_DIR}"
INDEX = "MEMORY.md"
SUBINDEX = "projects-index.md"  # project/domain index, listed in MEMORY.md; exempt from the size limit
TYPES = {"user", "feedback", "project", "reference"}
MAX_FILE = 2000          # bytes; target is <=1.5 KB, warn above 2 KB
MAX_INDEX = 10000        # bytes; MEMORY.md is loaded every session
MAX_INDEX_LINE = 220     # chars
STALE_DAYS = 90


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?(.*)", text, re.S)
    if not m:
        return None, text
    fm = {}
    for line in m.group(1).splitlines():
        k = re.match(r"\s*([A-Za-z_]+):\s*(.*)", line)
        if k:
            fm.setdefault(k.group(1), k.group(2).strip().strip('"'))
    return fm, m.group(2)


def main(brief):
    issues = []  # (level, file, msg)
    files = sorted(f for f in os.listdir(MEM) if f.endswith(".md") and f != INDEX)
    with open(os.path.join(MEM, INDEX), encoding="utf-8") as f:
        index = f.read()
    linked = re.findall(r"\]\(([^)]+\.md)\)", index)
    # second index (not loaded every session): its links count as listed
    sub = os.path.join(MEM, SUBINDEX)
    if os.path.exists(sub) and SUBINDEX in linked:
        with open(sub, encoding="utf-8") as f:
            linked += re.findall(r"\]\(([^)]+\.md)\)", f.read())
    names = {}

    for fn in files:
        p = os.path.join(MEM, fn)
        with open(p, encoding="utf-8", errors="replace") as f:
            text = f.read()
        fm, body = frontmatter(text)
        if fm is None:
            issues.append(("ERROR", fn, "no frontmatter"))
            continue
        for key in ("name", "description", "type"):
            if not fm.get(key):
                issues.append(("ERROR", fn, "frontmatter missing '%s'" % key))
        if fm.get("type") and fm["type"] not in TYPES:
            issues.append(("ERROR", fn, "bad type '%s'" % fm["type"]))
        if fm.get("name") and fm["name"] != fn[:-3]:
            issues.append(("WARN", fn, "name '%s' != filename" % fm["name"]))
        names[fm.get("name") or fn[:-3]] = fn
        size = len(text.encode("utf-8"))
        if size > MAX_FILE and fn != SUBINDEX:
            issues.append(("WARN", fn, "%d bytes > %d: move details to project docs, keep a pointer" % (size, MAX_FILE)))
        if fn not in linked:
            issues.append(("ERROR", fn, "not listed in MEMORY.md"))
        if fm.get("type") in ("feedback", "project") and "**Why:**" not in body:
            issues.append(("WARN", fn, "no **Why:** line"))
        mod = fm.get("modified")
        try:
            when = dt.datetime.fromisoformat(mod.replace("Z", "+00:00")).replace(tzinfo=None) if mod \
                else dt.datetime.fromtimestamp(os.path.getmtime(p))
            age = (dt.datetime.now() - when).days
            if age > STALE_DAYS:
                issues.append(("INFO", fn, "not touched for %d days: still true?" % age))
        except ValueError:
            pass

    for target in linked:
        if not os.path.exists(os.path.join(MEM, target)):
            issues.append(("ERROR", INDEX, "links missing file %s" % target))
    for fn in files:
        with open(os.path.join(MEM, fn), encoding="utf-8", errors="replace") as f:
            for ref in set(re.findall(r"\[\[([^\]]+)\]\]", f.read())):
                if ref not in names:
                    issues.append(("INFO", fn, "[[%s]] has no memory yet" % ref))
    isz = len(index.encode("utf-8"))
    if isz > MAX_INDEX:
        issues.append(("WARN", INDEX, "%d bytes > %d (loaded every session)" % (isz, MAX_INDEX)))
    for n, line in enumerate(index.splitlines(), 1):
        if len(line) > MAX_INDEX_LINE:
            issues.append(("WARN", INDEX, "line %d is %d chars > %d" % (n, len(line), MAX_INDEX_LINE)))

    err = sum(1 for i in issues if i[0] == "ERROR")
    warn = sum(1 for i in issues if i[0] == "WARN")
    if brief:
        if err or warn:
            print("memory_lint: %d error(s), %d warning(s) in auto-memory. Fix when convenient: "
                  "python {HOME}/.claude/hooks/memory_lint.py" % (err, warn))
        return 0
    for level in ("ERROR", "WARN", "INFO"):
        for lv, fn, msg in issues:
            if lv == level:
                print("%-5s %s: %s" % (lv, fn, msg))
    print("%d files, %d error(s), %d warning(s), %d info" % (len(files), err, warn, len(issues) - err - warn))
    return 1 if err else 0


if __name__ == "__main__":
    brief = "--brief" in sys.argv
    try:
        sys.exit(main(brief))
    except Exception as e:  # never break a session start
        if not brief:
            raise
        sys.exit(0)
