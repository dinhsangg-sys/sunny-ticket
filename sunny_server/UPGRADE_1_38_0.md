# 1.38.0 — Rà soát, tăng an toàn và tối ưu

Ngày kiểm tra: 14/12/2026. Đây là kiểm tra mã nguồn và môi trường local; chưa triển khai hay quét trực tiếp VPS đang phục vụ khách.

## Đã sửa

- API và giao diện chặn in lại PDF đã bị thay thế hoặc không còn đúng phiên bản booking. Báo cáo đối chiếu có quyền riêng vẫn giữ bản lưu để đối soát.
- Gửi email quầy kiểm tra lại thanh toán, phiên bản vé và hash PDF trong giao dịch database trước khi giữ quyền gửi. Các thay đổi/hủy/điều chỉnh booking bị chặn trong lúc email vé đang gửi. Trạng thái SMTP chưa rõ vẫn không được tự gửi lại. Nếu tiến trình bị ngắt khi còn trạng thái sending, cần quản trị đối soát hộp thư/trạng thái trước khi thay đổi booking; không tự đặt lại idle để gửi lặp.
- Dữ liệu JSON sai kiểu và trang vé kiểu boolean được trả lỗi hợp lệ thay vì gây lỗi máy chủ.
- Tổng trang/ảnh của toàn bộ đợt import được giới hạn 50 trước khi giải mã/OCR, tránh nhiều PDF cộng dồn vượt giới hạn. Giữ giới hạn dung lượng và số vé hiện có.
- Bộ giải mã ảnh chỉ mở JPEG/PNG hoặc JPEG/PNG/WebP theo đúng chức năng; không thử các định dạng khác rồi mới kiểm tra hậu kỳ.
- Nhãn thông báo cho quy trình checkout mới có tên tiếng Việt rõ ràng.

## Tối ưu có kiểm chứng

- Kiểm tra loại vé đã phát sinh: lập chỉ mục tham chiếu một lần. Độ phức tạp giảm từ quét các bản ghi cho từng loại vé xuống gần O(số vé + số tham chiếu). Giữ cách nhận diện mã vé, tên vé cũ và dấu vết lịch sử.
- Đo local với 500 loại vé và 10.000 tham chiếu (nhiều vé không có tham chiếu): 3,6917 giây trước tối ưu; 0,0141 giây sau tối ưu, kết quả bằng nhau. Đây là phép đo riêng của hàm, không phải benchmark toàn website.
- Báo cáo đối chiếu gom truy vấn bộ vé theo lô tối đa 500 booking. Kiểm thử 30 booking chỉ dùng một truy vấn bộ vé thay vì một truy vấn cho mỗi booking.
- Đồng bộ đại lý chỉ tạo mới hoặc ghi tên đã đổi, giữ nguyên khóa chính. Kiểm thử 150 đại lý không đổi chỉ có một truy vấn đọc, không ghi lại toàn bộ danh sách khi lưu booking.
- Chỉ đọc trường cần thiết khi tìm mã vé; dùng chung dữ liệu mẫu email khi đọc nhiều phiên bản bộ vé.
- Loại bỏ biến và truy vấn không dùng; giữ migration và các bảng lịch sử để bảo toàn dữ liệu.

## Kiểm tra

- Lượt cuối: 371/371 kiểm thử Django đạt (`manage.py test apps --noinput`).
- 48/48 kịch bản giao diện đã chạy đạt; các trường hợp lỗi fixture cũ được sửa và chạy lại riêng.
- 55/55 file JavaScript kiểm tra cú pháp, 64/64 template Django biên dịch thành công.
- Ruff kiểm tra lỗi cú pháp, tham chiếu chưa khai báo, import/biến không dùng ở mã ứng dụng: đạt.
- `makemigrations --check --dry-run`: không có thay đổi schema.


Xem `deploy/security-review-2026-12-14.json` cho phiên bản runtime và giới hạn kiểm tra. `pip-audit` không trả advisory đã biết cho 41 gói môi trường local; Gunicorn 27.0.1 kiểm tra riêng vì môi trường chạy Windows. `pip check` không có xung đột dependency. Django đang dùng 5.2.20, đối chiếu bản vá chính thức: https://www.djangoproject.com/weblog/2026/dec/02/security-releases/

Đã kiểm tra cú pháp 55 file JavaScript, biên dịch 64 template và rà lỗi Python nghiêm trọng, biến/import thừa. Những kiểm thử giao diện cũ được chỉnh theo tên nút/quy trình mới, chọn đúng tháng dữ liệu mẫu, mở menu điện thoại và mô phỏng thư viện Excel thiếu đúng cách. Fixture video có các frame VP8 rõ ràng để kiểm tra màn hình khách.

Hai cảnh báo `security.W005` và `security.W021` vẫn được báo vì chưa bật HSTS cho toàn bộ tên miền phụ/preload. Chỉ bật sau khi xác minh toàn bộ subdomain phục vụ HTTPS. Kiểm tra deploy local dùng khóa ngẫu nhiên tạm, không dùng hay hiển thị khóa máy chủ.

Chưa kiểm tra cấu hình thực của reverse proxy, bản vá Ubuntu/Tesseract, hộp thư SMTP/IMAP, hoặc giao dịch ngân hàng thật. Cần thay các mật khẩu email/khóa webhook từng xuất hiện trong ảnh chụp nếu vẫn dùng giá trị cũ. Kết quả kiểm tra không bảo đảm không có lỗ hổng chưa được công bố.

## Cập nhật máy chủ

Sao lưu database trước khi cập nhật. Bản này không có migration mới và không thay đổi các khoản thu đã lưu.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl restart sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Dừng nếu `git pull` hoặc `collectstatic` lỗi. Sau khi dịch vụ active/running, Ctrl+Shift+R trên máy nhân viên. Nếu chưa cập nhật các bản trước, chạy migrate theo hướng dẫn bản trước trước khi restart.
