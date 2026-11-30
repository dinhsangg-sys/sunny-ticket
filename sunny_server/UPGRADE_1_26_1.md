# 1.26.1 — Dọn và phân nhóm thông báo

- Hai tab: Đơn online chưa xử lý và Hoạt động khác, có số chưa xem từng nhóm.
- Đơn chưa gửi vé (pending/paid, chưa sent/external) chỉ có một thông báo mới nhất cho mỗi đơn. Đơn đã hủy/hoàn thành chuyển sang hoạt động khác.
- Clear all ẩn thông báo hiện có trong cả hai nhóm đối với tài khoản hiện tại, không xóa audit, không xóa/hủy đơn, không thay đổi tài khoản khác. Hoạt động mới sau mốc dọn tiếp tục xuất hiện. Không khôi phục thông báo cũ đã dọn; vẫn xem lịch sử trong audit.

## Cập nhật

Dừng ứng dụng hiện tại và sao lưu database trước, sau đó chạy:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu ứng dụng do service quản lý, restart đúng service thay vì chạy thêm runserver. Cần migration audit.0003 trước khi mở lại ứng dụng. Chi tiết môi trường và email giữ như bản 1.26.0.
