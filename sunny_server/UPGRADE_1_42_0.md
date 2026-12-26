# 1.42.0 — Một booking chứa nhiều loại vé

Chọn Eco người lớn và Eco trẻ em tại quầy sẽ tạo **một mã ST**, có các dòng loại vé/số lượng/giá bán riêng. Tổng booking là tổng tiền của tất cả dòng, chỉ có một khoản thanh toán. Tạo lại cùng mã lần lưu không nhân đôi booking.

- Các tệp vé gốc riêng từng dòng được nhập chung vào một bộ vé của booking. Kiểm tra tổng số vé, tạo/in một bộ PDF và gửi email dưới cùng mã booking. Email ghi cả loại vé và số lượng; có thể gửi toàn bộ vé gốc như trước.
- Tiền mặt/thẻ được ghi nhận một lần trên tổng booking; phí thẻ tính một lần. QR (khi SePay được bật) cũng chỉ cho tổng booking. Cấu hình `SEPAY_ENABLED=0` vẫn khóa chuyển khoản; bản cập nhật không bật lại SePay.
- Giá vốn và nhà cung cấp được chốt riêng trong từng dòng. Tổng vốn, VAT, phí thẻ và lợi nhuận tính trên số tiền chính xác, không nhân lại giá bình quân. Dashboard phân tách doanh thu theo từng loại vé; sổ quỹ ghi một khoản thu.
- Booking có nhiều nhà cung cấp được tách riêng theo booking khi đối soát chi tiền, không gộp tùy tiện vào nhà cung cấp của dòng đầu. Kế toán kiểm tra từng nguồn đã lưu và chỉ ghi nhận tổng chi sau khi thực trả; các khoản chi vẫn ở cấp booking.
- Chi tiết hiển thị các dòng đã chốt. Được sửa email/ghi chú theo quyền hiện có. Nếu cần đổi loại vé/số lượng/giá của booking nhiều dòng, hủy/đối soát và tạo lại; biểu mẫu sửa một loại vé không được làm mất các dòng khác.
- Booking tạo bằng bản cũ vẫn giữ lịch sử và các mã cũ; không tự ghép các khoản thanh toán đã ghi nhận. Chỉ các giao dịch nhiều loại vé tạo mới sau cập nhật dùng một mã.

Không có migration mới. Cập nhật code, collectstatic, restart sunny-web và Ctrl+Shift+R.
