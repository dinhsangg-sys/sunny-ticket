# 1.26.6 — Sửa chú thích quanh ô cửa trên điện thoại

Dòng Hiểu địa phương · Chăm chút từng hành trình nằm trên cùng ô cửa. Hai dòng A little slower / A little closer nằm bên dưới đường cong, có khoảng cách riêng. Desktop giữ nguyên.

Không có migration mới. Dừng ứng dụng hiện tại rồi cập nhật:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu dùng service, restart đúng service thay vì mở thêm runserver. Tải lại trang trên điện thoại sau cập nhật.
