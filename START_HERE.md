# START HERE: cài luồng tài liệu / HANDOFF / memory cho agent

**Agent:** đọc file `SETUP_AGENT_WORKFLOW.md` trong thư mục này và làm đúng theo các bước, theo thứ tự.
- Nội dung các file cần tạo đã có sẵn trong `files/` (giống hệt Phụ lục A–C của SETUP). **Chép từ `files/`, đừng gõ lại.**
- Trước khi chép, thay mọi `{HOME}` và `{MEMORY_DIR}` bằng giá trị thật của máy này (SETUP §1). Sau khi chép, kiểm tra không còn chuỗi `{HOME}` / `{MEMORY_DIR}` nào trong các file đích.
- File gộp vào file có sẵn, không ghi đè: `files/CLAUDE.append.md` → thêm vào `{HOME}/.claude/CLAUDE.md`; `files/memory/MEMORY.append.md` → thêm vào `{MEMORY_DIR}/MEMORY.md`.

| Trong `files/` | Chép tới |
|---|---|
| agent-rules/ | {HOME}/agent-rules/ |
| .claude/hooks/ | {HOME}/.claude/hooks/ |
| .claude/skill_routes.json | {HOME}/.claude/skill_routes.json |
| .claude/skills/ (skill dùng chung) | {HOME}/.claude/skills/ (chỉ có trong zip, không có trong SETUP) |
| .gemini/GEMINI.md | {HOME}/.gemini/GEMINI.md (chỉ khi máy có Antigravity) |
| memory/*.md (trừ MEMORY.append.md) | {MEMORY_DIR}/ |
| CLAUDE.append.md | thêm vào cuối {HOME}/.claude/CLAUDE.md |

Xong thì chạy kiểm tra §8, chạy lần đầu §8b (`first_run.py`: chạy thử trước, chờ người dùng OK rồi mới `--write`), và báo cáo theo §9.
Tạo ngày 2026-12-17 từ máy chính bằng `agent-rules/build_setup_bundle.py`.
