# Cập nhật 1.42.1 — kiểm tra code, phân quyền và hiệu năng

Bản này không có migration mới. Giữ nguyên dữ liệu booking/khách hàng và trạng thái khóa SePay. Không chạy lệnh xóa booking.

Trên VPS, thực hiện lần lượt:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd /home/sunny-ticket/sunny_server
sudo .venv/bin/python -m pip install -r requirements.txt
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check --deploy --settings=config.settings.live'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager
```

Nếu bước cài package hoặc kiểm tra có lỗi, xử lý trước khi restart. Hai cảnh báo HSTS W005/W021 được giải thích trong báo cáo; không bật preload/includeSubDomains chỉ để xóa cảnh báo. Sau khi service hoạt động, nhấn **Ctrl + Shift + R**, kiểm tra tạo một booking thử theo quy trình nội bộ và xem quyền của tài khoản nhân viên. Không tạo giao dịch chuyển khoản thật trong khi SePay đang khóa.

Xem [báo cáo rà soát](SECURITY_REVIEW_1_42_1.md) về phạm vi kiểm thử và advisory Pillow còn theo dõi. Hạ tầng/secret và việc gửi email thật cần kiểm tra trên VPS, không được xác nhận chỉ bằng kiểm thử local.
