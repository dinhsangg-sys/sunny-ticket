# 1.32.0 — Bản rà soát và vá bảo mật

Chi tiết phát hiện/phạm vi tại [báo cáo rà soát](SECURITY_REVIEW_2026_12_03.md). Bản này có dependency và migration mới. Chưa tự cập nhật máy chủ.

## 1. Chuẩn bị và sao lưu

Chọn lúc ít giao dịch. Dừng web và lịch nhận mail hỗ trợ để không có tiến trình ghi dữ liệu khi sao lưu. Giữ bản sao riêng của SQLite, media, private_counter, private_online_tickets và `/etc/sunny-sepay.env`. Có thể dùng công cụ `backup_stable_1_10_13.py` hiện có sau khi dừng ứng dụng; env ngoài thư mục dự án phải sao lưu riêng và giữ quyền 600.

Cấu hình **live** mới giữ database SQLite và thư mục dữ liệu như hiện tại. Nếu máy đã chuyển sang PostgreSQL/production thì tiếp tục dùng production; không chuyển ngược sang live SQLite. Không chạy reset/flush hoặc xóa database.

## 2. Cập nhật và đặt khóa ký riêng

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python -m pip install --upgrade -r requirements.txt
```

Tạo khóa ký riêng nếu env chưa có, không in khóa ra màn hình/chat:

```bash
sudo .venv/bin/python - <<'PY'
from pathlib import Path
import re,secrets
p=Path('/etc/sunny-sepay.env')
text=p.read_text()
if not re.search(r'^\s*(?:export\s+)?DJANGO_SECRET_KEY\s*=',text,re.M):
    with p.open('a') as file:
        file.write("\nDJANGO_SECRET_KEY='"+secrets.token_urlsafe(64)+"'\n")
    print('Da them khoa rieng; khong hien thi gia tri.')
else:
    print('Da co DJANGO_SECRET_KEY; giu nguyen va kiem tra do manh.')
p.chmod(0o600)
PY
```

Khóa phải ngẫu nhiên, dài ít nhất 50 ký tự; không dùng chuỗi mẫu hoặc khóa từng công khai. Thay khóa ký khiến phiên đăng nhập/giỏ cũ cần mở lại; đơn và giao dịch đã lưu không bị xóa. Khách vẫn tra cứu bằng mã đơn + email. Không dùng khóa mẫu cũ làm fallback để giữ phiên.

Mở `sudo nano /etc/sunny-sepay.env` và đặt **một lần mỗi biến**, giữ các cấu hình ngân hàng/mail hiện có:

```bash
DJANGO_SETTINGS_MODULE=config.settings.live
DJANGO_DEBUG=0
DJANGO_TRUST_PROXY_HEADERS=1
```

**Chỉ bật TRUST_PROXY_HEADERS=1 khi** mọi truy cập ứng dụng đi qua Nginx/OpenResty đáng tin cậy, proxy ghi đè X-Forwarded-Proto và cổng backend bị firewall giới hạn cho proxy. Không mở 8000 công khai. Nếu proxy/app ở hai máy, sử dụng IP LAN đúng của app và cho phép đúng IP kết nối của proxy.

## 3. Migration, static và kiểm tra

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check --deploy'
```

Migration **accounts.0003_request_throttle** tạo bộ đếm giới hạn đăng nhập/yêu cầu dùng chung. WhiteNoise phục vụ CSS/JS đã collectstatic khi DEBUG=False, không phục vụ vé/media riêng tư.

Hai cảnh báo HSTS includeSubDomains/preload được giữ có chủ ý: chỉ bật sau khi chắc chắn tất cả tên miền con đều HTTPS và hiểu chính sách preload. Các cảnh báo khác cần xử lý trước khi bật dịch vụ. Khóa yếu hoặc thiếu làm live từ chối khởi động.

## 4. Dùng Gunicorn thay runserver

`deploy/gunicorn.conf.py` dùng hai worker, timeout hữu hạn và bind mặc định **127.0.0.1:8000**. Nếu reverse proxy ở máy khác, thêm env, thay IP bằng địa chỉ LAN thực tế:

```bash
SUNNY_BIND=172.16.150.157:8000
# Đặt SUNNY_TRUSTED_PROXY_IPS thành IP mà reverse proxy dùng để kết nối app.
```

Không dùng dấu `*` cho proxy tin cậy. Kiểm tra OpenResty đang gửi `Host` và `X-Forwarded-Proto` đúng; sai cấu hình có thể gây vòng lặp chuyển hướng HTTPS.

Có mẫu `deploy/sunny-existing.service.example` cho đường dẫn hiện tại. Mẫu dùng User=mapp. Trước khi cài, xác minh user đó đọc được source, ghi được SQLite và thư mục chứa SQLite, đọc/ghi được media/private_counter/private_online_tickets; điều chỉnh quyền theo tài khoản dịch vụ đang dùng. Systemd đọc EnvironmentFile bằng quyền quản lý dịch vụ, không cần mở env cho mọi người. Không tự đổi quyền hàng loạt trên toàn máy.

Khi đã kiểm tra user, IP bind, firewall, proxy và quyền dữ liệu, cài mẫu:

```bash
sudo cp deploy/sunny-existing.service.example /etc/systemd/system/sunny-web.service
sudo systemctl daemon-reload
sudo systemctl enable --now sunny-web.service
sudo systemctl status sunny-web.service --no-pager
sudo journalctl -u sunny-web.service -n 30 --no-pager
```

Tiến trình runserver cũ phải dừng trước, tránh tranh cổng 8000. Gunicorn mới phải chạy trong đúng thư mục và env trên. Nếu chưa sẵn sàng cài dịch vụ, thử khởi động foreground để xem lỗi và kiểm tra đường truy cập qua HTTPS trước khi bật service:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/gunicorn config.wsgi:application --config deploy/gunicorn.conf.py'
```

Lệnh sudo foreground chỉ dùng kiểm tra ban đầu; dịch vụ lâu dài nên chạy bằng user ứng dụng có quyền tối thiểu. Không đưa runserver/DEBUG=1 trở lại làm cấu hình chạy thật.

Mẫu OpenResty `deploy/sunnygovn.nginx.example` có giới hạn upload 60 MB và chặn file dự án/private. Chỉ hợp nhất phần cần thiết vào cấu hình proxy hiện hữu; giữ chứng chỉ, ACME và upstream đang đúng. Không thay toàn bộ cấu hình bằng placeholder. Nên thêm giới hạn riêng body 64 KB cho webhook SePay tại edge và rate limit login dựa trên IP thật của edge. Kiểm tra cấu hình trước reload.

## 5. Hoàn tất và kiểm tra thật

- Đăng nhập quản trị/nhân viên; xem booking, souvenirs, báo cáo và số công việc chờ xử lý.
- Mở dịch vụ/giỏ/tra cứu qua HTTPS; kiểm tra CSS, video/ảnh, form CSRF và gửi email thử đến hộp do quản trị kiểm soát.
- Kiểm tra mẫu vé, import Excel và xuất báo cáo. Không chuyển tiền thử thật chỉ để kiểm tra bản vá.
- Khởi động lại timer nhận mail hỗ trợ sau khi migrate và env hợp lệ. Kiểm tra timer không còn chạy với cấu hình cũ.
- Đổi mật khẩu email và khóa webhook đã xuất hiện trong ảnh trước đây, cập nhật đồng bộ ở nhà cung cấp và env. Kiểm tra webhook sau khi đổi khóa, không chỉ đổi một đầu.
- Định kỳ dọn phiên hết hạn bằng clearsessions và bộ đếm cũ bằng `manage.py prune_security_throttles`. Lệnh sau chỉ xóa bộ đếm quá hai ngày, không xóa yêu cầu/đơn/audit log.

Có thể điều chỉnh `LOGIN_ACCOUNT_LIMIT` (mặc định 10) và `LOGIN_IP_LIMIT` (mặc định 200) trong env, tính theo cửa sổ 15 phút. Khi bị giới hạn do nhập sai nhiều lần, chờ hết cửa sổ rồi thử lại; không tắt CSRF hoặc xóa dữ liệu đơn hàng để xử lý lỗi đăng nhập.

Nếu cần quay lại mã cũ, giữ nguyên dữ liệu và migration đã áp dụng; không rollback bằng xóa database. Không hạ thư viện về bản có lỗ hổng để khắc phục cấu hình proxy hoặc quyền file.
