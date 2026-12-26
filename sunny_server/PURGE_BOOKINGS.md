# Xóa booking vé, giữ dữ liệu khách hàng

Lệnh `purge_bookings` mặc định chỉ xem trước, không thay đổi dữ liệu. Không dùng `reset_business_data` vì lệnh đó xóa cả dữ liệu đối tác/cấu hình nghiệp vụ.

## Phạm vi

- Xóa booking vé trong Workspace, đơn online/giỏ hàng, lịch sử hủy booking, bản ghi bộ vé nhập/in/gửi và quyền lợi quà đã gắn booking.
- Xóa các lô thu/chi hàng loạt của booking và phí thẻ hủy booking tự sinh. Giữ thu/chi thủ công khác, vốn đầu kỳ và chi phí độc lập.
- Giữ nguyên khách hàng/đối tác đã khai báo, Agency, tài khoản/mật khẩu/quyền, bảng giá, loại vé, nhà cung cấp, dịch vụ/bài viết, cấu hình khuyến mãi, yêu cầu hỗ trợ và đơn lưu niệm.
- Tên/email/số điện thoại khách chỉ có trong booking được chép sang `Workspace.data.bookingCustomerContacts` và `customers.json` riêng tư. Đây là danh sách lưu giữ, chưa bổ sung màn hình tra cứu danh bạ mới.
- Giữ nhật ký kiểm toán và mã giao dịch SePay để chống nhận trùng webhook. QR của booking đã xóa bị vô hiệu trong ứng dụng. Không tự hoàn tiền hoặc hủy vé ở nhà cung cấp.
- Giữ tệp vé riêng tư trên ổ đĩa để phục hồi, không còn bản ghi booking để truy cập/in/gửi qua ứng dụng. Bản sao database vẫn chứa lịch sử cũ để khôi phục khi cần.
- Đăng xuất toàn bộ phiên, tăng revision chống tab cũ lưu đè dữ liệu. Mã ST tự sinh tiếp tục sau số lớn nhất đã dùng trong ngày.

## Cập nhật và xem trước

Sau khi lấy code mới:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py purge_bookings --settings=config.settings.live'
```

## Thực hiện xóa

Chỉ chạy khi chắc chắn muốn xóa booking đang có. Dừng website và mọi tiến trình đang ghi/gửi email booking. Lệnh từ chối nếu vẫn có bản ghi email ở trạng thái đang gửi; cần đối soát trước.

```bash
sudo systemctl stop sunny-web
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py purge_bookings --execute --maintenance --confirm DELETE-ALL-BOOKINGS --settings=config.settings.live'
```

Lệnh tự sao lưu SQLite đầy đủ và danh sách liên hệ trước khi xóa vào `/home/sunny-ticket/sunny_server/private_backups/purge-bookings-.../`. Nếu sao lưu thất bại, không xóa. Xóa database nằm trong một transaction. Không có migration mới. Không đặt bản sao trong media/static hoặc đưa lên GitHub.

Kiểm tra thông báo thành công rồi mở website:

```bash
sudo systemctl start sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Đăng nhập lại. Nếu lệnh báo lỗi, đọc thông báo và kiểm tra trạng thái trước khi chạy lại. Lệnh này chỉ hỗ trợ SQLite hiện đang dùng; với database khác, lệnh từ chối xóa.
