---
name: tu-ngu-giao-dien
description: Quy tắc viết chữ hiện trên giao diện tiếng Việt (app, web, prototype, trang demo, thông báo, nút, nhãn, lỗi, hướng dẫn trong app). Dùng TRƯỚC khi viết hoặc sửa bất kỳ chữ nào người dùng cuối nhìn thấy trong sản phẩm tiếng Việt, kể cả khi giao việc UI cho agent khác (chép các quy tắc vào prompt). Mục tiêu: từ ngữ phổ thông, ngắn, tự nhiên, không gượng gạo, không giải thích thừa.
---

# Từ ngữ giao diện tiếng Việt

User đã chốt các quy tắc này (2026-12-02), sau khi chê chữ trên giao diện "cứng nhắc, mất thiện cảm, gượng gạo, quá chi tiết".

## Quy tắc
1. **Từ phổ thông.** Viết như người bán hàng hoặc nhân viên văn phòng nói với nhau. Không dùng từ kế toán, kỹ thuật hay hành chính khi đã có từ thường.
2. **Không viết HOA cả câu.** Chỉ viết hoa chữ đầu câu và tên riêng.
3. **Không thông báo gượng ép.**
   - Không thêm dòng giải thích, ghi chú, ngoặc chú thích hay banner khi người dùng không cần làm gì.
   - Chỉ báo khi có việc cần làm hoặc có lỗi.
   - Dải báo hiệu bắt buộc (ví dụ bản dùng thử) thì nhỏ, nhẹ, ngắn: "Bản dùng thử · dữ liệu mẫu".
4. **Ngắn.**
   - Nhãn ô là danh từ ngắn ("Giá nhập", "Ni tay").
   - Nút là động từ ngắn ("Nhập kho", "Lưu", "Bán hàng").
   - Không kèm "(chỉ đọc)", "(bắt buộc)", "(tùy chọn)". Bắt buộc thì đánh dấu * là đủ.
5. **Ô trống** thì để trống hoặc "—". Không viết câu kiểu "Chưa có (chọn … để …)".
6. **Lỗi: một câu, nói cần làm gì.**
   - Viết "Nhập giá nhập.", "Dòng 2 thiếu dấu :".
   - Không viết "Trường X không hợp lệ", không đưa mã lỗi (`PIECE_NOT_AVAILABLE`) ra màn hình.
7. **Không lộ chữ nội bộ.**
   - Không để mã mốc (J2, M5), tên biến, tên quyền (`doc.void`) hay mã trạng thái hiện trên giao diện.
   - Tính năng chưa có thì ghi "Sắp có".
8. **Xưng hô và giọng:**
   - Trung tính, lịch sự, không ra lệnh gắt.
   - Không dùng dấu chấm than thừa, không dùng emoji.
   - Không đùa cợt.
9. **Nhất quán:** một khái niệm chỉ dùng một từ trên toàn app. Đã gọi "phiếu" thì không chỗ thì "phiếu", chỗ thì "chứng từ".
10. **Chỉ đổi chữ hiển thị.** Không đổi tên biến, mã, đường dẫn hay giá trị lưu trong dữ liệu khi sửa từ ngữ.

## Đổi từ hay gặp
| Tránh | Dùng |
|---|---|
| Giá vốn thực tế | Giá nhập |
| Giá vốn kế hoạch / định mức | Giá dự kiến |
| Chứng từ | Phiếu |
| Hủy chứng từ | Hủy phiếu |
| Thất thoát / chênh lệch kiểm kê | Lệch kho |
| Xem lại & xác nhận | Kiểm tra lại |
| Hoàn tất nhập kho | Nhập kho |
| Nghiệp vụ | Việc |
| Cài đặt nghiệp vụ | Quy định |
| Mẫu hàng | Mẫu |
| Thao tác thành công | Đã lưu / Đã bán / Đã nhập kho (nói rõ việc gì) |
| Vui lòng … | (bỏ, nói thẳng việc cần làm) |
| Hệ thống đang xử lý, vui lòng chờ | Đang lưu… |

## Cách làm
- **Viết mới:** viết xong thì đọc lại từng chữ, hỏi "người bán hàng có nói thế không?", "bỏ chữ này có mất ý không?". Bỏ được thì bỏ.
- **Sửa màn có sẵn:** đi hết nhãn, nút, gợi ý, thông báo, lỗi, màn trống, chân trang.
- **Giao việc UI cho agent khác:** chép mục "Quy tắc" và bảng "Đổi từ" vào prompt.
- **Dự án có file từ ngữ riêng** (ví dụ `docs/UI-COPY.md` của POS trang sức): file đó bổ sung cho skill này. Hai bên khác nhau thì theo file của dự án.
