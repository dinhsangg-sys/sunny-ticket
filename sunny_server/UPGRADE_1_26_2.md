# 1.26.2 — Nút tăng giảm số lượng vé

Thêm nút − / + luôn hiển thị trên điện thoại và máy tính, vùng bấm cao 44px. Vẫn nhập số trực tiếp; giới hạn 0–20; khóa các nút khi vé không khả dụng hoặc đang tải giá. Tổng tiền, số vé trong nhóm và hai nút mua cập nhật ngay.

Không cần migration mới so với 1.26.1. Nếu chưa cập nhật 1.26.1, vẫn chạy migrate để lấy audit.0003.

Sau khi sao lưu và dừng ứng dụng hiện tại:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu chạy bằng service, restart service hiện tại thay vì chạy thêm runserver. Kiểm tra trên điện thoại: chọn ngày, mở nhóm vé, bấm +/−, kiểm tra số lượng và tổng tiền trước khi thêm giỏ/thanh toán.
