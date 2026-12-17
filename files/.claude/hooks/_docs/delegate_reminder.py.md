# delegate_reminder.py
- **Mục đích:** hook UserPromptSubmit in một dòng nhắc quy tắc giao việc cho agent (độ phức tạp, model/effort, không polling).
- **Khi nào in:** prompt thứ 1 của phiên, rồi cứ mỗi `EVERY_N` = 10 prompt (bộ đếm theo `session_id` ở `%TEMP%/claude-hooks/delegate-<session>.count`).
- **Quyết định + lý do:** trước đây in ở mọi prompt; quy tắc đầy đủ đã có trong `~/.claude/CLAUDE.md` (nạp mỗi lượt) nên in lặp chỉ tốn token. Đổi 2026-12-17 theo yêu cầu giảm token của anh.
- **Lưu ý:** lỗi bất kỳ → vẫn in lời nhắc (thà nhắc thừa còn hơn mất).
- **Liên quan:** `~/.claude/CLAUDE.md` mục "Agent delegation"; `agent_model_guard.py` (chặn Agent thiếu model / dùng fable).
- Cập nhật: 2026-12-17
