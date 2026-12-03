# 1.31.3 — Email xác nhận giao vé thu tiền và sửa tra cứu đơn

## Email dành cho khách chọn giao vé thu tiền mặt

Trước đây lựa chọn giao vé thu tiền chỉ gửi email thông báo quản trị; dòng “Đã thông báo quản trị” không có nghĩa khách đã nhận email.

Từ bản này, khi khách xác nhận yêu cầu giao vé và thu tiền mặt tại Đà Nẵng, hệ thống gửi riêng email tiếng Anh từ **Booking Sunny Go** đến email đặt vé. Nội dung có mã đơn, tên/email/số điện thoại, dịch vụ/loại vé, ngày sử dụng, số lượng, đơn giá, tổng tiền, thông tin giao vé và liên kết tra cứu. Email nói rõ **chưa thanh toán, đang chờ Sunny liên hệ**, không phải vé vào cửa hoặc xác nhận lịch hẹn giao vé.

Email xác nhận này không ghi thu, không đánh dấu đã giao/gửi vé và không làm đơn biến mất khỏi danh sách chờ xử lý. Email thông báo quản trị vẫn hoạt động riêng.

Đơn cũ không tự gửi hồi tố. Để gửi xác nhận lần đầu cho đơn đã tạo trước khi cập nhật:

1. Vào Đơn vé online → Duyệt / Đính kèm / Gửi vé.
2. Trong phần **Email xác nhận yêu cầu cho khách**, bấm **Gửi xác nhận yêu cầu cho khách**.
3. Kiểm tra trạng thái “Đã gửi xác nhận cho khách” (máy chủ mail đã nhận, không xác nhận khách đã đọc).

Mỗi đơn chỉ tự gửi một lần; refresh/nhấn lặp không gửi thêm. Nếu gặp timeout/lỗi, trạng thái là Chưa rõ kết quả gửi xác nhận; kiểm tra kết quả với nhà cung cấp email/khách trước khi gửi thủ công, tránh trùng thư. Tiến trình dừng giữa lúc gửi cũng cần kiểm tra, không tự retry. Thư này dùng SMTP booking hiện có, không thay cấu hình hộp thư hỗ trợ.

## Tra cứu đơn hàng

Sửa Referrer-Policy từ `no-referrer` thành `same-origin` trên trang tra cứu. Trình duyệt vẫn gửi referrer cùng website khi cần kiểm tra CSRF của form HTTPS, nhưng không gửi referrer sang website ngoài. Giữ CSRF, kiểm tra mã đơn + email và no-store. Không bỏ cơ chế xác thực để tra cứu.

Sau cập nhật, tải lại trang `/orders/lookup/` trước khi nhập lại thông tin. Nếu vẫn gặp trang lỗi CSRF, kiểm tra log máy chủ về nguyên nhân cụ thể, tên miền HTTPS tin cậy và phiên/token cũ sau đăng nhập. Lỗi CSRF xảy ra trước truy vấn, không có nghĩa mã đơn không tồn tại.

Nội dung hiển thị cho khách:

- Đã gửi vé qua email: **Vé đã được gửi về email đặt vé của bạn. Vui lòng kiểm tra hộp thư đến và thư rác.**
- Chờ giao vé thu tiền: **Đang xử lý yêu cầu giao vé và thu tiền mặt. Sunny sẽ liên hệ để xác nhận thời gian và địa điểm giao vé.**
- Đã giao vé thu tiền: **Đã giao vé và thu tiền mặt.**
- Đã thanh toán, chưa gửi vé: **Đã nhận thanh toán. Sunny đang xử lý và chuẩn bị gửi vé về email đặt vé của bạn.**

Có nội dung tương ứng bằng tiếng Anh. Trạng thái lấy từ dữ liệu đơn hiện có, không thay đổi đơn khi tra cứu.

## Cài đặt

Sao lưu dữ liệu và dừng tiến trình ứng dụng đang chạy, sau đó:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
```

Có migration **online.0017_cash_customer_confirmation** lưu kết quả gửi xác nhận riêng, không thay trạng thái thanh toán/gửi vé. Không có static mới. Khởi động lại dịch vụ ứng dụng. Nếu vẫn chạy thủ công:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu cổng 8000 đã được dùng thì tiến trình cũ chưa dừng. Không chạy thêm tiến trình mới. Với đơn cũ đang chờ giao vé, dùng nút gửi xác nhận lần đầu ở màn hình duyệt đơn sau khi cài đặt.
