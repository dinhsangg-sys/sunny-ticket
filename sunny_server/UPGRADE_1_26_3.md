# 1.26.3 — Menu ba gạch trên điện thoại

Bốn mục Trải nghiệm & vé, Chuyện Hội An, Quà lưu niệm và Đăng nhập/Khu vực làm việc nằm trong menu ☰ ở góc trên bên phải khi màn hình <=900px. Ngôn ngữ và giỏ hàng vẫn ở ngoài. Menu hỗ trợ bàn phím, Escape, bấm ngoài để đóng và tự đóng khi đổi sang desktop. Trình duyệt không bật JavaScript vẫn thấy liên kết.

Không có migration mới. Sau khi dừng đúng ứng dụng hiện tại:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu ứng dụng do service quản lý, restart service hiện tại thay vì mở thêm runserver. Migrate đảm bảo không thiếu các migration từ bản cũ hơn. Tải lại trang trên điện thoại sau cập nhật.
