# 1.26.5 — Đưa vùng ô cửa lên trước trên điện thoại

Trên màn hình <=640px, ô cửa, dòng chữ nhỏ và hai đường cong nằm ngay dưới header, trước phần giới thiệu. Desktop giữ nguyên. Không có migration mới.

Dừng ứng dụng đang chạy trước khi cập nhật:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu dùng service, restart service thay vì chạy thêm runserver. Nếu chưa áp dụng các bản cũ, chạy migrate với env như hướng dẫn 1.26.3. Không tái sử dụng PID trong ảnh cũ; phải xác định tiến trình hiện tại trước khi dừng.
