# 1.27.0 — Ô cửa mở và đèn lồng lắc nhẹ

## Nội dung

- Trang chủ dùng hiệu ứng đã duyệt: cánh cửa lá chớp có chốt giữa khép kín, mở quanh bản lề để lộ bầu trời, mái nhà và chữ giới thiệu; đèn lồng tách nền sạch, lắc nhẹ một lượt rồi dừng.
- Tự chạy một lần khi mở trang, không có nút xem thử trên website. Giữ song ngữ và bố cục điện thoại/desktop. Hai đường cong và dòng chữ nhỏ nằm trong khung hình đã duyệt, không vẽ trùng.
- Chế độ giảm chuyển động hoặc không JavaScript hiện cửa mở sẵn. Lỗi tải ảnh không giữ lớp cửa đóng che nội dung. Chỉ tải hiệu ứng trên trang chủ.
- Ba ảnh mới được lưu trong static/img, không phụ thuộc đường dẫn bản test trên máy cá nhân. Không cần migration mới.

## Cập nhật máy chủ

Sao lưu và dừng đúng ứng dụng đang chạy trước. Nếu terminal cũ còn mở, Ctrl+C tại đó. Nếu cổng 8000 vẫn bận, xác định tiến trình hiện tại bằng ss/ps; không sử dụng lại PID trong ảnh cũ.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu máy chủ chạy bằng service, restart đúng service thay vì chạy thêm runserver. Giữ terminal chạy ứng dụng mở nếu vẫn dùng runserver thủ công.

## Kiểm tra

Mở lại trang chủ tiếng Việt/Anh trên điện thoại và máy tính: cửa đóng khoảng 0,65 giây sau khi ảnh tải xong, mở trong 2,7 giây; chữ hiện dần; đèn lắc nhẹ rồi dừng. Khi mở xong phải thấy cảnh và chữ rõ, không bị lớp ảnh cửa đóng che. Bật Reduce motion để kiểm tra cửa mở sẵn.

Kiểm thử được thực hiện bằng dữ liệu giả lập và trình duyệt Edge. SSH đến 172.16.150.157 đã timeout, nên GitHub và website là hai bước riêng; cần thực hiện các lệnh máy chủ trên để áp dụng.
