# 1.31.1 — Tên người gửi email Sunny Go

Thư mới dùng tên người gửi:

- Email booking, thông báo đơn và gửi vé quầy/online: **Booking Sunny Go**, giữ địa chỉ `DJANGO_DEFAULT_FROM_EMAIL` đang cấu hình.
- Email tiếp nhận/phản hồi hỗ trợ: **Info Sunnygo**, giữ địa chỉ `SUPPORT_EMAIL` (info@sunnygovn.com).

Không đổi tài khoản, mật khẩu, máy chủ SMTP hoặc cơ chế nhận phản hồi. Nếu `DJANGO_DEFAULT_FROM_EMAIL` đã có tên dạng `Custom Name <booking@sunnygovn.com>`, giữ tên đã cấu hình. Có thể tùy chỉnh trong `/etc/sunny-sepay.env`:

```bash
BOOKING_SENDER_NAME='Booking Sunny Go'
SUPPORT_SENDER_NAME='Info Sunnygo'
```

Không cần khai báo hai biến nếu dùng tên mặc định trên. Các email đã gửi không được sửa lại; Gmail cũng có thể ưu tiên tên liên hệ khách đã lưu cho địa chỉ đó.

## Cập nhật

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
```

Không có migration hoặc static mới. Dừng đúng tiến trình ứng dụng cũ bằng Ctrl+C ở cửa sổ đang chạy, rồi khởi động lại để nạp mã và env mới:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu dùng dịch vụ quản lý ứng dụng, restart dịch vụ đó. Nếu báo cổng 8000 đang được dùng, tiến trình cũ chưa dừng; không chạy thêm tiến trình mới. Sau cập nhật, thử một phản hồi hỗ trợ mới để xem tên người gửi. Email cũ lỗi không tự gửi lại.

Đã sửa lỗi đánh máy hostname trong hướng dẫn 1.31.0: host nhà cung cấp là **mail90119.maychuemail.com**, có chữ **l** trong `mail`.
