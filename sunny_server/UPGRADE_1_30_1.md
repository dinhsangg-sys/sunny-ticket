# 1.30.1 — Book now nổi trên trang dịch vụ

Trang chi tiết dịch vụ có nút màu vàng với biểu tượng vé và chữ **Book now** ở phía trên bên phải. Nút luôn giữ trên màn hình khi cuộn; bấm để di chuyển đến phần chọn ngày, loại vé và số lượng. Biểu tượng vé lắc nhẹ định kỳ; tự tắt chuyển động nếu thiết bị bật giảm chuyển động. Có cả trên bài Việt và Anh; các trang khác không thêm nút này.

Không cần khai báo trong quản trị, không có migration mới. Cập nhật trên máy chủ:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
```

Khởi động lại ứng dụng bằng dịch vụ đang sử dụng. Nếu đang chạy thủ công, dừng tại cửa sổ đang chạy bằng Ctrl+C rồi chạy lại:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Không khởi chạy thêm khi cổng 8000 đang có tiến trình. Tải lại trang dịch vụ trên điện thoại để xem nút và thử cuộn đến phần đặt vé.
