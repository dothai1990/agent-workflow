# memory_checkpoint.py
- **Mục đích:** Stop hook, giảm việc quên lưu memory.
- **Khi nào chặn (tối đa 1 lần mỗi lượt người dùng):**
  - Prompt cuối khớp regex `SIGNAL` về quy tắc/quyết định. VN: "từ giờ", "luôn", "không bao giờ", "đừng", "nhớ", "quy tắc", "chốt", "đồng ý", "bỏ quy tắc"…; EN: always, never, from now on, remember…
  - Hoặc đã qua `EVERY_N = 20` prompt kể từ lần checkpoint trước.
- **Bỏ qua:** lượt đó đã ghi vào thư mục memory.
- **Kết quả:** block, yêu cầu Claude tự xét có gì cần lưu. Nếu không có thì trả lời đúng 1 dòng "Memory: không có gì mới cần lưu." (không được để trống, vì Claude Code bắt mỗi lượt phải có câu trả lời hiển thị).
- **Lưu ý:** mỗi lần chặn tốn thêm 1 lượt model. Regex còn bắt nhầm (ví dụ câu hỏi có chữ "từ giờ"). Hẹp lại `SIGNAL` nếu bị nhắc thừa nhiều.
- **Liên quan:** hooklib.py, memory_lint.py.
- Cập nhật: 2026-12-17
