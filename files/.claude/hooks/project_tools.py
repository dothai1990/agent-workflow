"""Per-project plugins / MCP: all off machine-wide, enabled per project after the user approves once.

  project_tools.py hook                 SessionStart: say what this project has enabled, or that it needs a
                                        one-time proposal (no "## Plugin / MCP" section in its MASTER README)
  project_tools.py catalog              list what can be enabled (no secrets)
  project_tools.py status [<dir>]       approved section + what is applied
  project_tools.py apply <dir> [--plugins a,b] [--mcp x,y] [--ui a,b] [--note "..."]
                                        (--ui: claude.ai connectors/skills the user switches on in the UI; recorded only)
                                        write the MASTER section and enable exactly that list for the project:
                                        <root>/.claude/settings.local.json (enabledPlugins, enabledMcpjsonServers,
                                        ) + <root>/.mcp.json (servers from catalog)
Catalog (holds secrets, local only): ~/.claude/mcp_catalog.json. Changes take effect from the next session.
Docs: hooks/_docs/project_tools.py.md
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

CLAUDE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(CLAUDE_DIR, "mcp_catalog.json")
SECTION = "## Plugin / MCP"
SELF = os.path.abspath(__file__).replace("\\", "/")


def load(p, default):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(p + ".tmp", p)


def git(args, cwd):
    r = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout.strip()


def root_of(d):
    return hl.project_root(os.path.join(os.path.abspath(d), "_"))


def master_path(root):
    """MASTER README: <root>/README.md, or <root>/_docs/README.md when the team tracks README.md."""
    plain, alt = os.path.join(root, "README.md"), os.path.join(root, "_docs", "README.md")
    code, out = git(["ls-files", "README.md"], root)
    if code == 0 and out:
        return alt
    if not os.path.exists(plain) and os.path.exists(alt):
        return alt
    return plain


def read_section(master):
    if not os.path.exists(master):
        return None
    with open(master, encoding="utf-8", errors="replace") as f:
        text = f.read()
    m = re.search(r"(?ms)^## Plugin / MCP\s*\n(.*?)(?=^## |\Z)", text)
    return m.group(1).strip() if m else None


def catalog_lines(cat):
    out = ["plugin %s: %s" % (k, v) for k, v in cat.get("plugins", {}).items()]
    out += ["mcp %s: %s" % (k, v["what"]) for k, v in cat.get("mcp", {}).items()]
    out += ["ui %s (%s): %s" % (k, v["kind"], v["what"]) for k, v in cat.get("ui_only", {}).items()]
    return out


def hook():
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
    root = root_of(data.get("cwd") or os.getcwd())
    if not root:
        return
    master = master_path(root)
    sec = read_section(master)
    cat = load(CATALOG, {})
    avail = "; ".join(catalog_lines(cat))
    if sec is None:
        print("[project tools] %s has no '%s' section in %s. Before the first task here, look at what the project "
              "does and propose ONCE which plugins / MCP / UI items (claude.ai connectors and skills) it needs (may be "
              "none) and which skills fit; wait for the user's OK, then run: python %s apply %s --plugins .. --mcp .. "
              "--ui .. --note \"..\" (UI items are only recorded: tell the user their 'how' step). "
              "Available (all off by default): %s" % (root, SECTION, master, SELF, root, avail))
    else:
        flat = " | ".join(l.strip("- ").strip() for l in sec.splitlines() if l.strip())
        print("[project tools] Approved here: %s. If a request needs a plugin/MCP/skill this project lacks, propose "
              "it (CLAUDE.md 'Tools per project'). Catalog: %s" % (flat, ", ".join(
                  list(cat.get("plugins", {})) + list(cat.get("mcp", {})) + list(cat.get("ui_only", {})))))


def apply(args):
    d = args[0]
    opt = {}
    i = 1
    while i < len(args):
        if args[i].startswith("--") and i + 1 < len(args):
            opt[args[i][2:]] = args[i + 1]
            i += 2
        else:
            i += 1
    root = root_of(d) or os.path.abspath(d)
    cat = load(CATALOG, {})
    plugins = [p for p in opt.get("plugins", "").split(",") if p]
    mcps = [m for m in opt.get("mcp", "").split(",") if m]
    uis = [u for u in opt.get("ui", "").split(",") if u]
    bad = [p for p in plugins if p not in cat.get("plugins", {})] + [m for m in mcps if m not in cat.get("mcp", {})]
    bad += [u for u in uis if u not in cat.get("ui_only", {})]
    if bad:
        print("unknown in catalog: %s" % bad)
        return 2

    # MCP servers -> <root>/.mcp.json (secrets: must be git-ignored and untracked)
    mcp_file = os.path.join(root, ".mcp.json")
    if mcps:
        if os.path.exists(os.path.join(root, ".git")):
            if git(["ls-files", ".mcp.json"], root)[1]:
                print("refused: %s is tracked by git (would leak tokens)" % mcp_file)
                return 1
            if git(["check-ignore", "-q", ".mcp.json"], root)[0] != 0:
                print("refused: .mcp.json is not git-ignored in %s (add it to the global ignore)" % root)
                return 1
        cur = load(mcp_file, {})
        cur.setdefault("mcpServers", {})
        for m in cat.get("mcp", {}):
            if m in mcps:
                cur["mcpServers"][m] = cat["mcp"][m]["config"]
            else:
                cur["mcpServers"].pop(m, None)
        save(mcp_file, cur)
    elif os.path.exists(mcp_file):
        cur = load(mcp_file, {})
        for m in cat.get("mcp", {}):
            cur.get("mcpServers", {}).pop(m, None)
        save(mcp_file, cur)

    # plugins + connectors + approve the .mcp.json servers -> <root>/.claude/settings.local.json
    sl = os.path.join(root, ".claude", "settings.local.json")
    s = load(sl, {})
    ep = s.setdefault("enabledPlugins", {})
    for p in cat.get("plugins", {}):
        if p in plugins:
            ep[p] = True
        else:
            ep.pop(p, None)  # falls back to the global "off"
    if not ep:
        s.pop("enabledPlugins")
    if mcps:
        s["enabledMcpjsonServers"] = sorted(set(s.get("enabledMcpjsonServers", [])) - set(cat.get("mcp", {})) | set(mcps))
        # 2.1.352 still shows "Pending approval" with enabledMcpjsonServers alone; .mcp.json holds only approved servers
        s["enableAllProjectMcpServers"] = True
    else:
        s.pop("enableAllProjectMcpServers", None)
    if not mcps and "enabledMcpjsonServers" in s:
        s["enabledMcpjsonServers"] = [x for x in s["enabledMcpjsonServers"] if x not in cat.get("mcp", {})]
        if not s["enabledMcpjsonServers"]:
            s.pop("enabledMcpjsonServers")
    env = s.setdefault("env", {})
    env.pop("ENABLE_CLAUDEAI_MCP_SERVERS", None)  # tried 2026-12-17: does not switch claude.ai connectors
    if not env:
        s.pop("env")
    if s or os.path.exists(sl):
        save(sl, s)

    # MASTER section
    master = master_path(root)
    body = "\n".join([
        SECTION,
        "- Plugin: %s" % (", ".join(plugins) or "không cần"),
        "- MCP: %s" % (", ".join(mcps) or "không cần"),
        "- Bật trên giao diện (claude.ai / /plugin, anh tự bật): %s" % (
            "; ".join("%s → %s" % (u, cat["ui_only"][u]["how"]) for u in uis) or "không cần"),
        "- Ghi chú: %s" % (opt.get("note") or "—"),
        "- Duyệt: %s (áp dụng từ phiên sau; bật/tắt bằng `%s apply`)" % (dt.date.today().isoformat(), "project_tools.py"),
        "",
    ])
    if os.path.exists(master):
        with open(master, encoding="utf-8", errors="replace") as f:
            text = f.read()
        if re.search(r"(?m)^## Plugin / MCP\s*$", text):
            text = re.sub(r"(?ms)^## Plugin / MCP\s*\n.*?(?=^## |\Z)", body + "\n", text)
        else:
            m = re.search(r"(?m)^Cập nhật:.*$", text)
            text = (text[:m.start()] + body + "\n" + text[m.start():]) if m else text.rstrip("\n") + "\n\n" + body
    else:
        text = "# %s\nMASTER của repo (ghi chú cho agent, local, git-ignored). (chưa mô tả)\n\n%s" % (
            os.path.basename(root), body)
    os.makedirs(os.path.dirname(master), exist_ok=True)
    with open(master + ".tmp", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(master + ".tmp", master)
    print("applied to %s\n  MASTER: %s\n  settings: %s\n  .mcp.json: %s\n(takes effect from the next session here)" % (
        root, master, sl if os.path.exists(sl) else "-", mcp_file if mcps else "-"))
    return 0


def status(d):
    root = root_of(d)
    if not root:
        print("not inside a project (no .git / HANDOFF.md above %s)" % d)
        return 1
    master = master_path(root)
    print("project: %s\nMASTER: %s\nsection:\n%s" % (root, master, read_section(master) or "  (none: propose once)"))
    print("settings.local.json:", json.dumps(load(os.path.join(root, ".claude", "settings.local.json"), {}), ensure_ascii=False))
    print(".mcp.json servers:", list(load(os.path.join(root, ".mcp.json"), {}).get("mcpServers", {})))
    return 0


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    if a[0] == "hook":
        try:
            hook()
        except Exception:
            pass
        return 0
    sys.stdout.reconfigure(encoding="utf-8")
    if a[0] == "catalog":
        print("\n".join(catalog_lines(load(CATALOG, {}))))
        return 0
    if a[0] == "status":
        return status(a[1] if len(a) > 1 else os.getcwd())
    if a[0] == "apply" and len(a) > 1:
        return apply(a[1:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
