# 1.31.0 — Tra cứu đơn và hỗ trợ khách hàng theo luồng email

## Chức năng mới

Footer có thêm **Tra cứu đơn hàng**, **Hỗ trợ & tiếp nhận khiếu nại**, **Liên hệ**.

- `/orders/lookup/`: nhập mã SC-/ON- và email đặt vé để xem đơn đã được ghi nhận, thanh toán, xử lý hay gửi/giao vé. Không công khai tên, số điện thoại, link thanh toán hoặc file vé qua mã đơn đơn lẻ. Tra cứu được giới hạn số lượt theo phiên. Không tự ghi nhận doanh thu hoặc thay đổi đơn khi tra cứu.
- `/help/complaints/`: hướng dẫn gửi yêu cầu, chuẩn bị mã đơn và theo dõi phản hồi; đổi/hủy/hoàn tiền vẫn cần kiểm tra điều kiện vé.
- `/contact/`: bắt buộc họ tên, email, số điện thoại, vấn đề và nội dung. Sau khi gửi, khách nhận mã SP-; hệ thống lưu yêu cầu trước khi gửi email xác nhận.
- **Hỗ trợ khách hàng** trong menu quản lý và thanh điều hướng Django: danh sách Cần phản hồi / Chờ khách / Đã hoàn tất; mỗi yêu cầu có lịch sử như khung chat, trả lời qua email, đóng/mở lại. Quản trị đầy đủ có quyền mặc định. Có thể cấp quyền **online → Quản lý và phản hồi yêu cầu hỗ trợ khách hàng** cho người được giao xử lý.
- Yêu cầu mới và email khách phản hồi tạo hoạt động trên chuông của quản trị trong nhóm **Hoạt động khác**, kèm liên kết tới đúng yêu cầu. Khung trao đổi kiểm tra tin mới mỗi 20 giây khi mở trang, không xóa bản nháp đang soạn. Khi IMAP đã bật, email được nhận ở lượt đồng bộ kế tiếp (khuyến nghị mỗi phút).

Thư hỗ trợ gửi từ và nhận trả lời tại **info@sunnygovn.com** theo lựa chọn của quản trị. Cấu hình này tách riêng email booking hiện có. Chức năng nhận email trả lời chỉ hoạt động sau khi cấu hình IMAP và chạy lịch đồng bộ bên dưới. Không cần dịch vụ AI hoặc gói hỗ trợ trả phí mới; dùng hộp thư doanh nghiệp hiện có.

## Cập nhật mã nguồn và dữ liệu

Sao lưu cơ sở dữ liệu, media và env. Dừng ứng dụng bằng dịch vụ đang dùng hoặc Ctrl+C ở cửa sổ chạy hiện tại, rồi:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
```

Có migration **online.0016_customer_support** tạo yêu cầu, tin nhắn và mốc đồng bộ hộp thư; không đổi dữ liệu booking. Khởi động lại dịch vụ ứng dụng. Nếu vẫn chạy thủ công như trước:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Không khởi chạy tiến trình thứ hai khi cổng 8000 đang được dùng.

## Cấu hình hộp thư info@sunnygovn.com

Chỉnh trên máy chủ bằng `sudo nano /etc/sunny-sepay.env`. Không gửi mật khẩu qua chat, không đưa env vào GitHub. Thay host bằng máy chủ mail mà nhà cung cấp cấp cho hộp thư info. Ví dụ theo cấu hình SSL trước đây của nhà cung cấp (cần kiểm tra vẫn đúng cho hộp thư này):

```bash
SUPPORT_EMAIL='info@sunnygovn.com'
SUPPORT_SMTP_HOST='mail90119.maychuemail.com'
SUPPORT_SMTP_PORT=465
SUPPORT_SMTP_USE_SSL=1
SUPPORT_SMTP_USE_TLS=0
SUPPORT_SMTP_USER='info@sunnygovn.com'
SUPPORT_SMTP_PASSWORD='DIEN_MAT_KHAU_HOP_THU_INFO_TAI_MAY_CHU'
SUPPORT_IMAP_HOST='mail90119.maychuemail.com'
SUPPORT_IMAP_PORT=993
SUPPORT_IMAP_USER='info@sunnygovn.com'
SUPPORT_IMAP_PASSWORD='DIEN_MAT_KHAU_HOP_THU_INFO_TAI_MAY_CHU'
SUPPORT_IMAP_FOLDER='INBOX'
```

Nếu dùng SMTP 587 STARTTLS, đặt PORT=587, USE_TLS=1 và USE_SSL=0. Không bật TLS và SSL cùng lúc. Cần bật quyền IMAP nếu nhà cung cấp yêu cầu. Biến SMTP hỗ trợ có thể dùng host/tài khoản chung khi để trống, nhưng nên khai báo riêng hộp info để tránh lỗi quyền gửi thay địa chỉ. Cấu hình email booking@ đang dùng vẫn giữ nguyên. Khởi động lại ứng dụng sau khi sửa env.

Thử gửi một yêu cầu qua trang Liên hệ bằng email cá nhân, kiểm tra thư tiếp nhận từ info, quản trị trả lời, rồi khách Reply lại ngay email đó. Chạy thử nhận mail:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py sync_support_mail --limit 50'
```

Kết quả `added` là số thư thêm vào yêu cầu, `duplicate` là thư đã có, `ignored` là thư không thuộc luồng hỗ trợ hoặc không được nhập. Khi hộp thư nhiều email cũ, chạy lại đến khi bắt kịp. Không xóa hay đánh dấu đã đọc thư trên hộp mail.

## Bật đồng bộ mỗi phút bằng systemd

Tạo `/etc/systemd/system/sunny-support-mail.service` bằng sudo nano:

```ini
[Unit]
Description=Sunny support email sync
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
WorkingDirectory=/home/sunny-ticket/sunny_server
ExecStart=/bin/bash -c 'set -a; . /etc/sunny-sepay.env; set +a; exec /home/sunny-ticket/sunny_server/.venv/bin/python /home/sunny-ticket/sunny_server/manage.py sync_support_mail --limit 50'
TimeoutStartSec=25min
```

Service này dùng quyền mặc định của systemd, phù hợp cách chạy sudo hiện tại. Nếu ứng dụng đã được triển khai bằng tài khoản dịch vụ riêng, dùng cùng tài khoản và bảo đảm tài khoản đó đọc được env, ghi được cơ sở dữ liệu.

Tạo `/etc/systemd/system/sunny-support-mail.timer`:

```ini
[Unit]
Description=Check Sunny support replies every minute

[Timer]
OnBootSec=90s
OnUnitActiveSec=60s
Unit=sunny-support-mail.service

[Install]
WantedBy=timers.target
```

Sau đó:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now sunny-support-mail.timer
sudo systemctl start sunny-support-mail.service
sudo systemctl status sunny-support-mail.timer --no-pager
sudo journalctl -u sunny-support-mail.service -n 20 --no-pager
```

## Quy tắc luồng email và vận hành

Chỉ ghép thư có `In-Reply-To`/`References` trỏ tới email đã gửi của yêu cầu, đồng thời địa chỉ From khớp email khách trong yêu cầu. Không ghép theo tiêu đề hay mã SP- đơn lẻ. Email tự trả lời được bỏ qua để tránh vòng lặp. Khách cần dùng Reply trong cùng thư; email mới hoàn toàn gửi thẳng tới info không tự tạo task (quản lý vẫn đọc trong hộp thư). Thư từ địa chỉ khác cũng không tự ghép.

Đồng bộ nhập phần chữ, không tải file đính kèm vào task; các file vẫn nằm trong hộp thư để quản lý mở. Giới hạn mỗi email được xử lý là 25 MB, nội dung hiển thị tối đa 10.000 ký tự; thư quá lớn bị bỏ qua. Khi khách phản hồi yêu cầu đã đóng, task mở lại và có thông báo mới. Không tự thay đổi tiền hoặc tình trạng booking từ nội dung email.

SMTP timeout có thể xảy ra sau khi server đã nhận thư. Vì vậy tin nhắn vẫn lưu, báo **Chưa rõ kết quả gửi**, không tự retry. Quản lý kiểm tra nhật ký của nhà cung cấp email hoặc xác nhận với khách trước khi chủ động gửi một phản hồi mới (SMTP không bảo đảm có bản sao trong thư mục Sent); việc SMTP nhận thư không bảo đảm khách đã nhận/đọc. Nếu tiến trình dừng giữa lúc gửi, tin ở trạng thái Đang gửi cũng cần kiểm tra tương tự.

Đợt này cũng áp dụng các yêu cầu đã lưu: thu gọn khối hướng dẫn ba bước trên trang chủ; bước 02 đổi thành “Kiểm tra tổng tiền và chọn hình thức thanh toán phù hợp.”; footer dùng **Công Ty TNHH Sunny Go Việt Nam** và slogan **“Tấm lòng địa phương, đến những hành trình đáng nhớ”**, bỏ ngắt dòng bắt buộc. Trên điện thoại slogan tự xuống dòng khi cần để không tràn ngang.
