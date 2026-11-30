# 1.28.1 — Giữ ảnh popup khi chuyển tiếng Anh

## Sửa lỗi

Trước đây bài tiếng Việt và tiếng Anh hoàn toàn độc lập. Khi chỉ thêm popup vào bài Việt mà bài Anh đã có văn bản cũ, trang tiếng Anh không có ảnh popup.

Bản này tự bổ sung những ảnh popup từ bài Việt còn thiếu trong bài Anh khi hiển thị. Giữ nguyên văn bản tiếng Anh đã soạn; không ghi đè dữ liệu trong database, không tự dịch nội dung, không tải lại ảnh. Nếu bài Anh đã có popup riêng cho cùng ảnh, giữ nội dung riêng đó. Nếu đã có ảnh thường cùng nguồn, nâng thành popup thay vì thêm ảnh trùng.

## Cách nhập bản tiếng Anh của popup

1. Mở dịch vụ → phần bài tiếng Việt.
2. Bấm ảnh đã chèn → **Sửa thông tin ảnh**.
3. Mở **Nội dung tiếng Anh (không bắt buộc)**.
4. Điền **English title** và **English description**.
5. Lưu thông tin ảnh, sau đó bấm **Lưu** của dịch vụ.
6. Mở trang khách, chuyển ENG để kiểm tra.

Ảnh đã thêm trước bản sửa vẫn được lấy sang tiếng Anh tự động. Chưa có mô tả Anh thì dùng mô tả gốc; bản sửa không tự tạo bản dịch. Bài Anh vẫn có thể soạn nội dung riêng như trước.

## Cập nhật

Không cần migration mới. Dừng ứng dụng hiện tại trước khi cập nhật:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu dùng service, restart đúng service thay vì chạy thêm runserver. Tải lại cả trang quản trị và trang khách để nhận các ô nội dung tiếng Anh mới. Chỉ cần chạy migrate nếu còn thiếu các bản cập nhật cũ hơn.
