# 1.30.0 — Bản đồ tương tác trong bài giới thiệu dịch vụ

## Soạn bản đồ

1. Vào **Website & vé online → Dịch vụ online → chọn dịch vụ → nội dung giới thiệu**.
2. Đặt con trỏ ở vị trí muốn chèn trong bài, bấm **Chèn bản đồ tương tác**.
3. Nhập tên và tải ảnh bản đồ JPEG/PNG/WebP, tối đa **5 MB**. Nên dùng ảnh rõ để đọc khi phóng to.
4. Bấm lên ảnh để đặt điểm. Mỗi điểm có số riêng, tên khu vực và mô tả. Có thể thêm ảnh, **video MP4 tối đa 50 MB** hoặc **âm thanh MP3/M4A/WAV tối đa 20 MB**. Không tự chuyển mã video; nên dùng MP4 H.264/AAC.
5. Chọn điểm để sửa. Muốn đổi vị trí, chọn **Di chuyển điểm đang chọn** rồi bấm vị trí mới trên ảnh. Có nút xóa điểm. Mỗi bản đồ tối đa 100 điểm.
6. Bấm **Lưu bản đồ**, **Xem trước** để thử, sau đó **Lưu dịch vụ** để ghi bài viết vào hệ thống. Hủy hộp thiết lập sẽ bỏ các sửa đổi bản đồ chưa áp dụng.
7. Muốn sửa sau này, nhấp đúp bản đồ trong bài hoặc bấm chọn rồi **Sửa bản đồ**. Có thể chèn nhiều bản đồ trong cùng bài.

Bản đồ nằm ngay trong bài của dịch vụ đang soạn: Ký Ức có bản đồ riêng, VinWonders có bản đồ riêng. Hai bài Việt/Anh vẫn độc lập. Ở bài Anh, có thể chủ động chọn **Dùng lại bản đồ từ bài Việt** trong hộp chèn, nhập tên/mô tả tiếng Anh rồi lưu tại vị trí con trỏ; chỉnh một bài không tự sửa bài còn lại.

Khách bấm số hoặc tên trong danh sách để mở popup. Có nút phóng to/thu nhỏ, đặt lại và mở bản đồ lớn. Sau khi phóng to, kéo để di chuyển; điện thoại vẫn cuộn trang bình thường khi bản đồ ở 100%. Video/âm thanh không tự phát và dừng khi đóng popup. Không cần API bản đồ hoặc dịch vụ trả phí.

Ảnh/media dùng cơ chế upload hiện có, giới hạn quyền soạn dịch vụ và CSRF. Nội dung điểm được lọc khi lưu, chỉ nhận URL upload nội bộ. Sao lưu cả cơ sở dữ liệu và thư mục media. Nếu proxy báo 413 khi tải video, xem cấu hình giới hạn upload ở hướng dẫn 1.29.0.

## Cài đặt trên máy chủ

Không có migration mới. Sao lưu trước khi cập nhật. Dừng ứng dụng đang chạy ở cửa sổ cũ bằng Ctrl+C hoặc dùng dịch vụ đang quản lý ứng dụng; không chạy thêm tiến trình trên cùng cổng 8000.

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
```

Khởi động lại dịch vụ ứng dụng nếu đã cấu hình. Nếu hiện vẫn chạy thủ công như trước, chạy:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Tải lại trang quản trị để nhận JS/CSS mới. Kiểm tra một bản đồ trong Xem trước rồi mở trang khách trên điện thoại. Bản cập nhật mã nguồn không tự tạo bản đồ hay thay đổi bài đang xuất bản; quản trị chọn ảnh và nội dung điểm cho từng dịch vụ.
