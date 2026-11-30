# 1.26.7 — Thu gọn cụm ô cửa trên điện thoại

Giảm khoảng cách giữa chú thích và ô cửa, giữa ô cửa/đường cong/dòng chữ nhỏ và phần giới thiệu. Giữ kích thước hình và bố cục desktop. Giảm khoảng 64px chiều cao so với bản 1.26.6. Không có migration mới.

Dừng ứng dụng hiện tại, sau đó:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu dùng service, restart đúng service thay vì chạy thêm runserver. Tải lại website trên điện thoại.
