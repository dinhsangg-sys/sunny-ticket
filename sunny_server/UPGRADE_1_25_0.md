# 1.25.0 — Lịch riêng của từng vé và sửa ô chọn bị cắt chữ

## Lịch từng vé / giá online

Vào **Dịch vụ online → dịch vụ → Nhóm vé & giá online → Vé & giá**.

Trong từng dòng vé, ngoài vé gốc và giá online, có thêm **Vé có hiệu lực từ ngày / đến ngày**. Hai mốc đều bao gồm ngày đầu/cuối. Để trống để theo lịch dịch vụ; có thể để trống một phía.

Sau khi lưu vé, bấm **Ngày nghỉ riêng của vé** để khai báo một hoặc nhiều khoảng ngừng vé, lý do nội bộ và trạng thái Đang khóa. Nghỉ một ngày thì ngày từ/đến giống nhau. Bỏ khóa hoặc xóa khoảng nghỉ để mở lại theo các điều kiện còn lại. Sau khi lưu, quay lại nhóm vé để quản lý giá.

Ví dụ: dịch vụ hoạt động cả năm; vé thường hoạt động theo lịch chung, vé kèm buffet chỉ có hiệu lực mùa hè. Ngày cụ thể do quản trị khai báo, hệ thống không tự áp lịch mùa hay ngày lễ.

## Quy tắc ưu tiên

Một vé chỉ được đặt khi đồng thời:

1. Ngày sử dụng trong lịch hoạt động chung của dịch vụ.
2. Không nằm trong ngày nghỉ chung của dịch vụ.
3. Vé đang bán, còn trong khoảng hiệu lực riêng.
4. Không nằm trong ngày nghỉ riêng của vé và có giá/giá vốn hợp lệ.

**Lịch chung luôn ưu tiên.** Có thể khai báo lịch riêng rộng hơn lịch chung nhưng điều đó không mở lại ngày mà dịch vụ đã khóa. Lịch riêng hết hiệu lực chỉ ngừng vé đó; các vé khác còn hợp lệ vẫn đặt bình thường.

Trang khách chỉ cho chọn các vé hợp lệ theo ngày. Ngày mà tất cả vé đều ngừng sẽ bị làm mờ trong lịch; ngày còn ít nhất một vé hợp lệ vẫn chọn được, nhưng từng dòng vé không phù hợp sẽ bị khóa. Ngày đầu được chọn là ngày mở đầu tiên, trong cửa sổ đặt trước 365 ngày hiện có. Giá giới thiệu cũng kiểm tra lịch riêng của vé được chọn.

Kiểm tra ở máy chủ tiếp tục áp dụng khi lấy giá, thêm giỏ, tính lại giỏ/thanh toán, tạo QR và yêu cầu tiền mặt; không chỉ dựa vào giao diện. Lý do nội bộ không xuất hiện trong JSON lịch công khai.

Đơn đã tạo giữ nguyên thông tin và khoản thu. Khi lịch vé đã chọn thay đổi, đơn được đánh dấu để nhân viên liên hệ xử lý; không tự hủy hoặc hoàn tiền. QR đã phát hành có thể vẫn nhận tiền từ ảnh khách đã lưu; giao dịch hợp lệ thực tế vẫn được ghi nhận để đối soát như bản trước.

## Sửa giao diện quản trị

- Ô chọn Vé từ hệ thống và Nhóm khách có đủ chiều cao và khoảng đệm, tránh cắt chữ.
- Trang nhóm vé có nút lưu ở đầu và cuối, không dùng thanh lưu nổi đè lên các trường.
- Cải thiện tương phản tên nhóm trong thanh điều hướng.
- Sửa thao tác chuyển tháng làm đóng khung lịch chọn ngày.

## Cập nhật máy chủ

Sao lưu dữ liệu/media. Dừng ứng dụng bằng Ctrl+C trong đúng cửa sổ đang chạy rồi cập nhật:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Migration **online.0015_ticket_operating_calendar** thêm khoảng hiệu lực vé và bảng ngày nghỉ riêng. Vé hiện có mặc định không giới hạn riêng, tiếp tục theo lịch dịch vụ. Không tự thay giá hoặc xóa đơn cũ. Sau cập nhật, giữ cửa sổ ứng dụng mở và Ctrl+F5 ở trang quản trị/trang khách.
