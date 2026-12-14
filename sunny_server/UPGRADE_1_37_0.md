# 1.37.0 — Quy trình quầy gọn và tìm lại vé

Đã lưu mốc trước thử nghiệm: backup-before-counter-booking-2026-12-14 (71a285b).

Form mới: chọn vé, số lượng, giá, phương thức, email/VAT nếu cần, vé gốc và ghi chú. Tiền mặt/thẻ được ghi nhận đã thu đủ ngay khi tạo booking. Chỉ tạo sau khi thực tế thu đủ tiền. Với thẻ chọn loại thẻ và nơi phát hành; server lưu ảnh chụp biểu phí tại thời điểm thu. Chuyển khoản tạo booking và phiên QR trong cùng giao dịch database, không tạo khoản thu trước webhook hợp lệ. Sau xác nhận SePay tự mở bộ vé để kiểm tra/in. Không tự in hoặc bỏ kiểm tra vé. Nếu OCR thiếu thông tin cần bổ sung theo vé gốc trước khi xuất.

Nhập vé lỗi sau khi tạo booking không tạo lại khoản thu; dùng Nhập/In/Gửi trong danh sách để nhập lại. Booking cũ giữ trạng thái thu tiền và bộ vé hiện có. API cũ không gửi checkout vẫn hoạt động như trước để tránh thay đổi lịch sử hoặc ứng dụng cũ.

Tìm mã booking hoặc mã vé gốc trong Booking của tôi. Server tìm trên toàn bộ booking của đúng nhân viên trước khi giới hạn 100 kết quả. Nút In / In lại / Gửi vé mở bộ vé đã lưu, không tạo booking/khoản thu mới. Vé cũ đã thay và QR đã dùng không thể hủy từ xa; in lại không sinh quyền vào cổng mới.

Triển khai: sao lưu database, pull main, migrate nếu chưa cập nhật 1.36.0, collectstatic và restart sunny-web; Ctrl+Shift+R. Không có migration mới trong 1.37.0. Nếu quay lại phiên bản cũ, các khoản thu đã phát sinh phải được giữ nguyên, không xóa database.
