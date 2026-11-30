# 1.28.2 — Giữ riêng bố cục bài Việt và bài Anh

Bỏ cơ chế tự ghép ảnh popup còn thiếu xuống cuối bài Anh của 1.28.1. Mỗi bài giữ nguyên thứ tự đoạn văn và ảnh mà quản trị đã soạn; không sửa dữ liệu trong database.

Anh khai báo popup ở từng bài Việt/Anh bằng **Ảnh mở popup**, đặt đúng vị trí rồi lưu dịch vụ. Có thể dùng nút **Chèn popup đã có** ở bài Anh để chọn lại ảnh của bài Việt tại vị trí con trỏ, không cần tải ảnh lại. Đây chỉ là thao tác chủ động; hệ thống không tự ghép nội dung. Nếu ảnh đó đã có trong bài Anh, nút này di chuyển ảnh thay vì tạo bản trùng. Nội dung Anh đã chỉnh riêng được giữ.

Như trước đây, chỉ khi toàn bộ bài Anh để trống mới hiển thị bài Việt dự phòng. Khi bài Anh có nội dung, không thêm ảnh hay đoạn văn từ bài Việt.

Không có migration mới. Dừng ứng dụng hiện tại rồi cập nhật:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu dùng service, restart service hiện tại thay vì chạy thêm runserver. Tải lại quản trị và trang khách sau khi cập nhật.
