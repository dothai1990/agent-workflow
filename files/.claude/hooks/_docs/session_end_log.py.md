# session_end_log.py
- **Mục đích:** SessionEnd hook, lưới an toàn khi người dùng đóng phiên lúc nào không biết trước. Không gọi model.
- **Làm gì:**
  1. Lấy mọi file sửa trong phiên, gom theo gốc dự án.
  2. Ghi một mục vào `## Nhật ký tự động khi đóng phiên` ở cuối `HANDOFF.md`: giờ, 8 ký tự đầu session id, lý do đóng, câu cuối của người dùng (300 ký tự), danh sách file (tối đa 30).
  3. Cùng phiên thì ghi đè; giữ `KEEP = 5` mục mới nhất.
  4. Chưa có `HANDOFF.md` thì tạo mới.
  5. Ghi bằng file tạm rồi `os.replace`.
- **Lưu ý:** không đụng phần phía trên mục tự động (trạng thái thật, các mục `## Nhánh:`). Chưa ghi tên nhánh (đã lên kế hoạch).
- **Liên quan:** hooklib.py.
- Cập nhật: 2026-12-17
