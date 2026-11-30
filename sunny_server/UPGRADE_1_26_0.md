# 1.26.0 — Thông báo quản trị và khai báo hệ thống

## Đã thay đổi

- Chuông góc phải trên trang quản lý và Django Admin: hoạt động bán vé/thu tiền/sửa/hủy, thao tác quản trị và đơn online mới. Số chưa xem lưu riêng theo tài khoản; mở bảng chưa đánh dấu đọc, bấm từng hoạt động mới đánh dấu. Có phân trang lịch sử và tự kiểm tra mỗi 30 giây khi trang đang hiển thị.
- Chỉ superuser hoặc tài khoản vai trò admin có quyền toàn bộ workspace được xem. Nhân viên không đọc được API thông báo toàn hệ thống. Dữ liệu hiển thị từ audit đang có; các hoạt động mới có mô tả mã booking. Không theo dõi thao tác rê chuột hay từng lần xem trang.
- Email tiếng Anh gửi sau khi tạo đơn hoàn chỉnh và giao dịch cơ sở dữ liệu đã commit. Đơn mới ghi Awaiting payment; yêu cầu giao vé và thanh toán thành công vẫn có email riêng. Không ghi doanh thu chỉ vì tạo đơn hoặc gửi email. Lỗi SMTP không làm mất đơn hay khoản thu.
- Email nhận mặc định info@sunnygovn.com; ONLINE_ADMIN_EMAIL đã cấu hình riêng vẫn được ưu tiên. Email gửi vẫn theo DEFAULT_FROM_EMAIL, khuyến nghị booking@sunnygovn.com.
- Menu Khai báo hệ thống có 9 mục: Loại vé; Đối tác & bảng giá; Bảng giá chung; Giá vốn; Chi phí khác; Nhà cung cấp; Loại đối tác; Quản lý phí thẻ; Mẫu email gửi vé. Tự mở khi truy cập mục con và giữ liên kết trình duyệt.
- Giao diện quản trị dùng xanh Sunny, vàng và nền kem; giữ chế độ tối của Django.

## Cập nhật máy chủ

Sao lưu cơ sở dữ liệu và media trước. Dừng đúng tiến trình ứng dụng hiện tại; không chạy thêm một runserver khi cổng 8000 còn sử dụng. Nếu ứng dụng chạy trong terminal, Ctrl+C tại terminal đó.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo nano /etc/sunny-sepay.env
```

Đặt hoặc sửa đúng một dòng sau, giữ nguyên các thông số SMTP và bí mật khác:

```ini
ONLINE_ADMIN_EMAIL=info@sunnygovn.com
```

Sau đó:

```bash
cd /home/sunny-ticket/sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Giữ terminal cuối đang chạy, hoặc khởi động lại bằng trình quản lý dịch vụ nếu máy chủ đã chuyển sang service. Không chạy migrate trong khi phục vụ phiên bản cũ để tránh thao tác ghi thiếu cột.

## Kiểm tra sau triển khai

1. Đăng nhập sangdv, mở /management/ và /admin/. Kiểm tra chuông, số chưa xem, bấm một hoạt động. Tài khoản quản trị khác có trạng thái riêng.
2. Tạo đơn thử trên website mà chưa thanh toán: kiểm tra chuông và hộp thư info@sunnygovn.com (cả Spam). Thư phải ghi Awaiting payment, có đúng các dòng vé, tổng tiền và liên kết đăng nhập quản trị.
3. Kiểm tra yêu cầu tiền mặt và thanh toán thật theo quy trình đối soát hiện có; không xác nhận thu nếu chưa nhận tiền.
4. Nếu không thấy thư, xem notification_state của đơn và log máy chủ. Log mới chỉ ghi mã đơn và lớp lỗi SMTP, không in mật khẩu. Kiểm tra SMTP sender, quyền gửi và recipient hiệu lực. Trạng thái sent nghĩa là SMTP chấp nhận, không bảo đảm thư đã tới Inbox.

GitHub được cập nhật riêng; cần thực hiện các bước máy chủ trên để website nhận bản mới. Kiểm thử tự động dùng SQLite và hộp thư giả lập, chưa xác nhận gửi thư thật tới info@sunnygovn.com.
