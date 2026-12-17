"""Stop hook: ask Claude to save memory when a turn likely produced a rule/decision.

Blocks the stop (at most once per human turn) when either:
  - the latest human prompt contains rule/decision words (VN + EN), or
  - EVERY_N human prompts have passed since the last checkpoint.
Skipped when Claude already wrote to the memory folder this turn.
Fails open. Stdlib only. Docs: hooks/README.md.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

EVERY_N = 20
MEMORY_DIR = os.path.normcase(os.path.normpath("{MEMORY_DIR}"))

SIGNAL = re.compile(
    r"|".join([
        r"từ (giờ|nay|lần sau)", r"lần sau", r"luôn luôn", r"\bluôn\b", r"không bao giờ", r"đừng\b",
        r"\bnhớ\b", r"ghi nhớ", r"quy tắc", r"nguyên tắc", r"\bchốt\b", r"quyết định", r"đồng ý",
        r"\bbỏ (quy tắc|cái|việc)", r"\bkhông (được|cần) ",
        r"\balways\b", r"\bnever\b", r"from now on", r"\bremember\b", r"\bstop doing\b",
        r"\bagreed?\b", r"\bdecid(e|ed)\b",
    ]),
    re.I,
)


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

    st = hl.TurnState("memory-checkpoint", data.get("session_id"))
    if st.data.get("blocked_turn") == turn_key:
        return
    last_cp = st.data.get("last_checkpoint_human_count", 0)

    turn = rows[start + 1:]
    if any(os.path.normcase(p).startswith(MEMORY_DIR) for p in hl.edited_files(turn)):
        st.data["last_checkpoint_human_count"] = len(hum)
        st.save()
        return

    prompt = hl.human_text(rows[start])
    periodic = len(hum) - last_cp >= EVERY_N
    if not (SIGNAL.search(prompt) or periodic):
        return

    st.data.update(blocked_turn=turn_key, last_checkpoint_human_count=len(hum))
    st.save()
    why = "periodic checkpoint (%d prompts)" % EVERY_N if periodic else "the user's last message looks like a rule or decision"
    reason = (
        "Memory checkpoint (%s). Check whether this turn%s produced something worth keeping: a user rule, "
        "a correction, a confirmed approach, or a project decision that is not in memory yet. "
        "If yes: save it now per the memory rules (one fact per file, <=1.5 KB, update an existing file "
        "instead of duplicating, project state goes to the project's docs with only a pointer in memory, "
        "add/refresh the MEMORY.md index line), then end with one short line saying what you saved. "
        "If nothing is worth saving, end with exactly one short line: 'Memory: không có gì mới cần lưu.'"
        % (why, " or the recent conversation" if periodic else "")
    )
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
