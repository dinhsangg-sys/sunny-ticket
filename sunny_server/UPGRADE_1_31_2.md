# 1.31.2 — Số công việc chờ xử lý trong menu

Thêm huy hiệu đỏ cạnh **Hỗ trợ khách hàng** và **Đơn vé online** trong sidebar quản lý, đồng thời trong thanh điều hướng Django.

- Hỗ trợ: số yêu cầu **Cần phản hồi** (open). Gửi email thành công chuyển sang Chờ khách và giảm số đếm; gửi lỗi vẫn cần phản hồi. Khách trả lời qua email sau đồng bộ IMAP sẽ mở lại yêu cầu và tăng số đếm. Yêu cầu đã hoàn tất không tính.
- Vé online: số đơn đã thanh toán chờ xử lý/gửi vé và yêu cầu giao vé/thu tiền mặt chưa hoàn tất, tương ứng danh sách chờ xử lý hiện có. Không tính đơn QR chưa thanh toán, đơn hủy hoặc đã gửi/giao vé. Đơn theo định dạng cũ cần xử lý/đối soát cũng được tính; các dòng vé trong cùng giỏ hàng không bị tính thành nhiều đơn.
- Hiển thị ngay khi tải trang, cập nhật mỗi 30 giây khi trang mở hoặc khi quay lại tab. Số 0 ẩn huy hiệu; trên 99 hiển thị 99+, rê chuột hoặc trình đọc màn hình vẫn đọc số thật. Đếm công việc độc lập với trạng thái đã đọc/Clear all của chuông thông báo.
- Chỉ trả về số đếm của chức năng người dùng có quyền sử dụng; không công khai số đơn/yêu cầu cho khách.

Không có migration mới. Cập nhật trên máy chủ:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
```

Restart dịch vụ ứng dụng đang dùng. Nếu vẫn chạy thủ công: Ctrl+C ở cửa sổ chạy ứng dụng cũ rồi khởi động lại:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu báo cổng 8000 đã được dùng, tiến trình cũ chưa dừng. Tải lại trang quản lý sau khi cập nhật.
