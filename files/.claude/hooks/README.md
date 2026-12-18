# ~/.claude/hooks
Hook của Claude Code (đăng ký trong `~/.claude/settings.json`) và công cụ đi kèm. Chỉ dùng thư viện chuẩn của Python. Mọi hook **fail open**: lỗi gì cũng thoát 0. Hook Stop chặn tối đa 1 lần mỗi lượt người dùng. Bản sao settings trước khi thêm hook mới: `~/.claude/settings.json.bak-20261216`.

| File | Sự kiện | Mục đích (một dòng) | Doc |
|---|---|---|---|
| hooklib.py | — | Hàm dùng chung: đọc transcript, file đã sửa, gốc dự án, state theo lượt | _docs/hooklib.py.md |
| memory_checkpoint.py | UserPromptSubmit `prompt` + Stop (lưới an toàn) | Nhắc lưu memory ngay khi nhận tin có quy tắc/quyết định (và mỗi 20 prompt), để câu trả lời vẫn nằm cuối | _docs/memory_checkpoint.py.md |
| docs_freshness.py | Stop | Kiểm tra `_docs/<file>.md`, mục lục README, doc mồ côi, HANDOFF | _docs/docs_freshness.py.md |
| session_end_log.py | SessionEnd | Ghi mục bàn giao máy móc vào HANDOFF.md | _docs/session_end_log.py.md |
| memory_lint.py | SessionStart (`--brief`) | Kiểm tra thư mục memory | _docs/memory_lint.py.md |
| agent_model_guard.py | PreToolUse (Agent/Task/Workflow) | Chặn agent thiếu `model` hoặc dùng fable | — (có từ trước, chưa mô tả) |
| project_tools.py | SessionStart + lệnh tay | Plugin/MCP theo dự án: báo đã duyệt gì, hoặc nhắc đề xuất một lần; `apply` ghi MASTER + cấu hình dự án | _docs/project_tools.py.md |
| skill_router.py | UserPromptSubmit + PostToolUse Edit/Write | Gợi ý đúng skill theo bảng `../skill_routes.json`; nhắc đề xuất MCP/plugin/connector khi dự án chưa bật; mỗi mục tối đa 1 lần/phiên | _docs/skill_router.py.md |
| delegate_reminder.py | UserPromptSubmit | Nhắc quy tắc giao việc, prompt đầu rồi mỗi 10 prompt | _docs/delegate_reminder.py.md |
| context_budget.py | PostToolUse (mọi công cụ) | Nhắc giữ ngữ cảnh gọn: agent con ~60 lượt thì báo cáo, phiên chính ~300 lượt thì HANDOFF + phiên mới; cảnh báo lệnh shell ra > 3k token, đọc lại log/file, trang Confluence đọc nguyên hoặc đọc lại | _docs/context_budget.py.md |
| bg_wait_guard.py | Stop | Không cho hứa "sẽ báo khi xong" khi việc nền chưa xong | — (có từ trước, chưa mô tả) |
| wait_bg.py | — | Chờ việc nền ở tiền cảnh | — (có từ trước, chưa mô tả) |

## Liên kết
- `memory_checkpoint`, `docs_freshness`, `session_end_log`, `skill_router` import `hooklib`. `skill_router` đọc bảng `../skill_routes.json` và import `project_tools` để biết dự án đã duyệt gì. `project_tools` đọc kho `../mcp_catalog.json` (có token, chỉ trên máy).
- `docs_freshness.check_files` được `agent-rules/readdoc.py --check` dùng lại. `docs_freshness` thực thi `{HOME}/agent-rules/DOCS_FLOW.md` §5. `session_end_log` ghi vào phần cuối HANDOFF mà DOCS_FLOW §2 mô tả.
- `bg_wait_guard` hướng Claude sang `wait_bg.py`.
- Bộ cài cho máy khác (`agent-rules/build_setup_bundle.py`) nhúng 5 file đầu.
Cập nhật: 2026-12-17
