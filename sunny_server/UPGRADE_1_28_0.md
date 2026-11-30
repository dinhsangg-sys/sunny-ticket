# 1.28.0 — Ảnh mở popup giới thiệu dịch vụ

## Cách soạn

1. Vào Website & vé online → Dịch vụ online → chọn dịch vụ → phần Nội dung.
2. Trong bài tiếng Việt hoặc tiếng Anh, đặt con trỏ rồi bấm **Ảnh mở popup** và chọn ảnh JPEG/PNG/WebP (tối đa 5 MB).
3. Nhập **Tiêu đề** và **Giới thiệu chi tiết**, bấm **Lưu thông tin ảnh**. Trang khách chỉ hiện ảnh, tiêu đề và gợi ý Xem chi tiết.
4. Bấm **Xem trước**, rồi bấm vào ảnh để thử popup. Tiêu đề và mô tả nằm trên ảnh lớn; nội dung dài có vùng cuộn riêng.
5. Muốn sửa: bấm chọn ảnh trong bài, chọn **Sửa thông tin ảnh**, hoặc nhấp đúp vào ảnh. Ảnh thường cũng có thể chuyển thành ảnh popup bằng cách này.
6. Bấm **Lưu** của dịch vụ để lưu bài lên hệ thống. Nút Lưu thông tin ảnh chỉ cập nhật trong trình soạn, chưa thay cho việc lưu dịch vụ.
7. Soạn riêng phần tiếng Anh; popup dùng đúng nội dung trong bài của ngôn ngữ khách đang xem.

Ảnh thường đã chèn trước đây giữ nguyên. Muốn giới thiệu theo từng cảnh, có thể chèn nhiều ảnh mở popup, ví dụ Màn 1: Sinh Mệnh, Màn 2: Đám Cưới. Không tự thêm nội dung cho các cảnh; người quản trị quyết định ảnh và mô tả.

## Hành vi popup

Nền tối, tiêu đề và mô tả cuộn được phía trên, ảnh lớn phía dưới theo mẫu tham khảo. Đóng bằng ×, Escape hoặc bấm ngoài popup. Khóa cuộn trang nền và trả tiêu điểm về ảnh khi đóng. Ảnh popup dùng nút thật để thao tác bằng bàn phím. Nội dung mô tả là văn bản thường, có xuống dòng, không chạy HTML/script.

Metadata được lưu trong phần HTML đã lọc của bài viết; không cần migration mới, không tạo mô hình dữ liệu riêng.

## Cập nhật máy chủ

Sao lưu và dừng đúng ứng dụng hiện tại. Không chạy thêm runserver nếu cổng 8000 còn có tiến trình.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu chạy bằng service, restart đúng service thay vì thêm runserver. Tải lại trang quản trị để nhận các nút soạn ảnh mới. Không tự cập nhật website chỉ bằng việc đẩy GitHub; cần thực hiện bước máy chủ.
