"""SessionEnd hook: safety-net entry in each touched project's HANDOFF.md.

No model call (zero tokens). For every project (hooklib.project_root) with files
edited in this session, write/refresh an entry in the auto section at the end of
HANDOFF.md: time, session id, end reason, edited files, last user prompt.
Keeps the newest KEEP entries. Creates HANDOFF.md if the project has none.
Fails open. Docs: hooks/README.md.
"""
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

KEEP = 5
MAX_FILES = 30
SECTION = "## Nhật ký tự động khi đóng phiên"
NOTE = ("<!-- Ghi bởi ~/.claude/hooks/session_end_log.py, không cần model. Chỉ là lưới an toàn: "
        "trạng thái thật nằm ở các mục phía trên. Giữ %d mục mới nhất. -->" % KEEP)
ENTRY = re.compile(r"(?m)^### ")


def main():
    data = json.load(sys.stdin)
    path = data.get("transcript_path")
    if not path or not os.path.exists(path):
        return
    rows = hl.load_rows(path)
    hum = hl.human_indexes(rows)
    last_prompt = " ".join(hl.human_text(rows[hum[-1]]).split())[:300] if hum else ""
    groups = {}
    for f in hl.edited_files(rows):
        root = hl.project_root(f)
        if root and os.path.basename(f) != hl.HANDOFF:
            groups.setdefault(root, []).append(os.path.relpath(f, root).replace("\\", "/"))
    sid = data.get("session_id", "?")
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    for root, files in groups.items():
        h = os.path.join(root, hl.HANDOFF)
        text = open(h, encoding="utf-8").read() if os.path.exists(h) else \
            "# HANDOFF\n\nTạo tự động %s. Chưa có mô tả trạng thái: phiên sau cần viết mục Đang ở đâu / Bước tiếp / Chờ quyết định.\n" % now
        head, _, auto = text.partition(SECTION)
        entries = [e for e in ENTRY.split(auto) if e.strip() and not e.lstrip().startswith("<!--")]
        entries = [e for e in entries if ("phiên %s" % sid[:8]) not in e.splitlines()[0]]
        shown = files[:MAX_FILES]
        more = "\n- … và %d file khác" % (len(files) - MAX_FILES) if len(files) > MAX_FILES else ""
        new = ("%s, phiên %s (%s)\n- Câu cuối của người dùng: %s\n- File đã sửa:\n%s%s\n"
               % (now, sid[:8], data.get("reason", "?"), last_prompt or "(không có)",
                  "\n".join("  - " + x for x in shown), more))
        entries = [new] + entries[:KEEP - 1]
        out = head.rstrip() + "\n\n" + SECTION + "\n" + NOTE + "\n\n" + "\n".join("### " + e.strip() + "\n" for e in entries)
        tmp = h + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(out)
        os.replace(tmp, h)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
