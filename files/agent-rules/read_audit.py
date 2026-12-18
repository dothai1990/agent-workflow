"""Audit how much context Claude Code sessions spend on tool output (reads, shell output, agents).

Usage: python read_audit.py [--days 30] [--top 15] [--root ~/.claude/projects]
Reads only local session logs (*.jsonl, incl. subagent logs). Docs: _docs/read_audit.py.md
"""
import argparse
import collections
import glob
import json
import os
import time

CPT = 3.5  # chars per token, rough for mixed code / Vietnamese


def text_of(content):
    if isinstance(content, str):
        return content
    out = []
    for c in content or []:
        if isinstance(c, dict) and c.get("type") == "text":
            out.append(c.get("text", ""))
    return "\n".join(out)


def audit_file(path):
    """One transcript -> dict of facts. A tool result stays in context for every later API call,
    so its real cost ~ size * (1.25 write + 0.1 * later calls)."""
    uses, results, calls, seen = {}, [], [], set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            t = d.get("type")
            msg = d.get("message") or {}
            if t == "assistant":
                mid = msg.get("id")
                u = msg.get("usage") or {}
                if mid and mid not in seen and u:
                    seen.add(mid)
                    calls.append(u.get("input_tokens", 0) + 1.25 * u.get("cache_creation_input_tokens", 0)
                                 + 0.1 * u.get("cache_read_input_tokens", 0))
                for c in msg.get("content") or []:
                    if isinstance(c, dict) and c.get("type") == "tool_use":
                        uses[c["id"]] = (c.get("name"), c.get("input") or {})
            elif t == "user" and isinstance(msg.get("content"), list):
                for c in msg["content"]:
                    if isinstance(c, dict) and c.get("type") == "tool_result":
                        name, inp = uses.get(c.get("tool_use_id"), ("?", {}))
                        txt = text_of(c.get("content"))
                        results.append((len(calls), name, inp, len(txt) / CPT, txt.count("\n") + 1))
    n = len(calls)
    rows = []
    for at, name, inp, tok, lines in results:
        later = max(n - at, 0)
        rows.append({"name": name, "inp": inp, "tok": tok, "lines": lines, "later": later,
                     "cost": tok * (1.25 + 0.1 * later)})
    return {"path": path, "calls": n, "billed": sum(calls), "rows": rows}


def short(inp, name):
    if name == "Read":
        s = inp.get("file_path", "")
        if inp.get("offset") or inp.get("limit"):
            s += " [%s+%s]" % (inp.get("offset", ""), inp.get("limit", ""))
        return s
    if name in ("Bash", "PowerShell"):
        return (inp.get("command") or "").replace("\n", " ")[:90]
    if name in ("Grep", "Glob"):
        return "%s @ %s" % (inp.get("pattern"), inp.get("path", "."))
    if name == "Agent":
        return "%s/%s: %s" % (inp.get("subagent_type", ""), inp.get("model", ""), inp.get("description", ""))
    return json.dumps(inp, ensure_ascii=False)[:90]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=30)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    a = ap.parse_args()
    cut = time.time() - a.days * 86400
    files = [p for p in glob.glob(os.path.join(a.root, "**", "*.jsonl"), recursive=True) if os.path.getmtime(p) >= cut]
    sessions = [audit_file(p) for p in files]
    sessions = [s for s in sessions if s["calls"]]
    allrows = [dict(r, path=s["path"]) for s in sessions for r in s["rows"]]
    billed = sum(s["billed"] for s in sessions)
    tool_cost = sum(r["cost"] for r in allrows)
    sub = [s for s in sessions if os.sep + "subagents" + os.sep in s["path"] or "/subagents/" in s["path"]]
    print("Logs: %d (%d subagent) in last %g days, API calls %d" % (len(sessions), len(sub), a.days, sum(s["calls"] for s in sessions)))
    print("Input billed (cache-weighted): %.1fM tok; tool output carried: %.1fM tok (%.0f%%)"
          % (billed / 1e6, tool_cost / 1e6, 100 * tool_cost / max(billed, 1)))
    print("Subagent logs billed: %.1fM tok (%.0f%%)\n" % (sum(s["billed"] for s in sub) / 1e6,
                                                          100 * sum(s["billed"] for s in sub) / max(billed, 1)))

    by = collections.defaultdict(lambda: [0, 0.0, 0.0])
    for r in allrows:
        b = by[r["name"]]
        b[0] += 1; b[1] += r["tok"]; b[2] += r["cost"]
    print("By tool: calls | output tok | carried cost tok")
    for k, (n, t, c) in sorted(by.items(), key=lambda kv: -kv[1][2])[:12]:
        print("  %-22s %6d %10.0f %12.0f" % (k, n, t, c))

    print("\nTop %d results by carried cost (tok out, later calls, cost):" % a.top)
    for r in sorted(allrows, key=lambda r: -r["cost"])[:a.top]:
        print("  %6.0f x%-4d %9.0f  %-10s %s" % (r["tok"], r["later"], r["cost"], r["name"], short(r["inp"], r["name"])[:110]))

    reads = [r for r in allrows if r["name"] == "Read"]
    whole_big = [r for r in reads if not (r["inp"].get("offset") or r["inp"].get("limit")) and r["lines"] > 300]
    print("\nRead: %d calls; whole reads of files > 300 lines: %d (%.0f tok out, %.0f carried)"
          % (len(reads), len(whole_big), sum(r["tok"] for r in whole_big), sum(r["cost"] for r in whole_big)))
    rere = collections.Counter()
    rere_cost = collections.Counter()
    for s in sessions:
        cnt = collections.Counter(r["inp"].get("file_path") for r in s["rows"] if r["name"] == "Read")
        for fp, n in cnt.items():
            if n >= 3:
                rere[(os.path.basename(s["path"]), fp)] = n
                rere_cost[(os.path.basename(s["path"]), fp)] = sum(r["cost"] for r in s["rows"]
                                                                   if r["name"] == "Read" and r["inp"].get("file_path") == fp)
    print("Same file read >= 3 times in one log: %d cases, %.0f carried" % (len(rere), sum(rere_cost.values())))
    for k, n in rere.most_common(8):
        print("  %2dx %s" % (n, k[1]))
    big_sh = [r for r in allrows if r["name"] in ("Bash", "PowerShell") and r["tok"] > 3000]
    print("\nShell outputs > 3k tok: %d (%.0f tok out, %.0f carried)"
          % (len(big_sh), sum(r["tok"] for r in big_sh), sum(r["cost"] for r in big_sh)))
    ag = [r for r in allrows if r["name"] == "Agent"]
    print("Agent calls: %d; models: %s" % (len(ag), dict(collections.Counter(r["inp"].get("model", "none") for r in ag))))


if __name__ == "__main__":
    main()
