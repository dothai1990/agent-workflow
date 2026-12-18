"""Memory checkpoint: get rules/decisions saved DURING the turn, so the final answer stays the last text.

  memory_checkpoint.py prompt   UserPromptSubmit: if the message looks like a rule/decision (or every EVERY_N
                                prompts), inject one line: save memory before writing the final answer.
  memory_checkpoint.py          Stop (safety net): blocks once only if the prompt-time reminder did not run for
                                this message and nothing was written to the memory folder this turn
                                (Edit/Write, or a Bash command touching the memory folder).
Fails open. Stdlib only. Docs: hooks/_docs/memory_checkpoint.py.md
"""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hooklib as hl  # noqa: E402

EVERY_N = 20
MEMORY_DIR = os.path.normcase(os.path.normpath("{MEMORY_DIR}"))
# how the memory folder appears in a shell command (case-insensitive): project slug of the home dir, e.g. d--users-me/memory
MEM_MARK = re.sub(r"[:\\/]", "-", os.path.expanduser("~")).lower() + "/memory"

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
SAVE_RULES = ("one fact per file, <=1.5 KB, update an existing file instead of duplicating, project state goes to "
              "the project's docs with only a pointer in memory, add/refresh the MEMORY.md index line")


def key(text):
    return hashlib.sha1(" ".join((text or "").split())[:300].encode("utf-8")).hexdigest()


def on_prompt(data):
    st = hl.TurnState("memory-checkpoint", data.get("session_id"))
    n = st.data.get("prompts", 0) + 1
    st.data["prompts"] = n
    prompt = data.get("prompt") or ""
    periodic = n - st.data.get("last_checkpoint", 0) >= EVERY_N
    if SIGNAL.search(prompt) or periodic:
        st.data["last_checkpoint"] = n
        st.data["prompted_key"] = key(prompt)
        sys.stdout.reconfigure(encoding="utf-8")
        why = "periodic checkpoint" if periodic and not SIGNAL.search(prompt) else "this message looks like a rule or decision"
        print("[memory] %s. While doing the task, BEFORE writing your final answer: if it states a new user rule, "
              "correction, confirmed approach or project decision not yet in memory, save it (%s). Mention it in "
              "one short line inside the final answer ('Memory: …'); if nothing new, say nothing about memory."
              % (why, SAVE_RULES))
    st.save()


def wrote_memory(rows):
    if any(os.path.normcase(p).startswith(MEMORY_DIR) for p in hl.edited_files(rows)):
        return True
    for name, inp in hl.tool_uses(rows):
        if name in ("Bash", "PowerShell") and MEM_MARK in (inp.get("command") or "").replace("\\", "/").lower():
            return True
    return False


def on_stop(data):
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
    prompt = hl.human_text(rows[start])
    if st.data.get("blocked_turn") == turn_key or st.data.get("prompted_key") == key(prompt):
        return  # already blocked, or the prompt-time reminder handled this message
    if wrote_memory(rows[start + 1:]) or not SIGNAL.search(prompt):
        return
    st.data["blocked_turn"] = turn_key
    st.save()
    reason = ("Memory checkpoint (the user's last message looks like a rule or decision). If it holds something "
              "new worth keeping, save it now (%s). Then end with ONE short block: 'Memory: …' and, on the last "
              "line, the key result of your answer again in 1-3 lines so the answer stays at the bottom. If nothing "
              "new: end with only the key result again in 1-3 lines." % SAVE_RULES)
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        on_prompt(payload) if (len(sys.argv) > 1 and sys.argv[1] == "prompt") else on_stop(payload)
    except Exception:
        pass
