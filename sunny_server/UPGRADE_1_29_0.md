# 1.29.0 — Video và âm thanh trong popup, sửa thời tiết điện thoại

## Cách sử dụng media

1. Mở Website & vé online → Dịch vụ online → dịch vụ → bài tiếng Việt hoặc tiếng Anh.
2. Đặt con trỏ rồi bấm **Video mở popup** hoặc **Âm thanh mở popup**.
3. Chọn tệp: **MP4 tối đa 50 MB**, hoặc **MP3/M4A/WAV tối đa 20 MB**. Tệp MOV cần chuyển sang MP4, không chỉ đổi đuôi. MP4 mã hóa H.264 với âm thanh AAC phù hợp cho nhiều trình duyệt; hệ thống lưu và phát tệp gốc, không tự chuyển mã.
4. Nhập tiêu đề, mô tả; có thể tải **ảnh đại diện** JPEG/PNG/WebP tối đa 5 MB. Không có ảnh đại diện thì dùng ô Video/Âm thanh có biểu tượng phát.
5. Bấm **Lưu popup**, **Xem trước** để thử, rồi **Lưu dịch vụ** để ghi dữ liệu.
6. Bấm chọn popup trong trình soạn và chọn **Sửa popup** để đổi thông tin hoặc ảnh đại diện. Hai bài Việt/Anh vẫn tách riêng; nút Chèn popup đã có chỉ dùng khi quản trị chủ động chọn.

Khách bấm thẻ → popup có mô tả và trình phát. Media chỉ bắt đầu tải khi khách thao tác phát, không tải video/âm thanh khi chỉ lướt bài. Có nút phát/tạm dừng, âm lượng, tua theo trình phát trình duyệt; video hỗ trợ hiển thị trong trang trên điện thoại. Đóng bằng ×, Escape hoặc bấm ngoài sẽ dừng phát và hủy nguồn tệp. Có liên kết tải tệp nếu trình duyệt không phát được định dạng đó. Không tự phát có âm thanh.

## Lưu trữ và giới hạn máy chủ

Media được lưu trên máy chủ trong media/online/inline-media, ảnh đại diện dùng nơi lưu ảnh nội dung hiện có. Sao lưu media cùng cơ sở dữ liệu như trước. Chỉ người có quyền soạn dịch vụ được upload, có kiểm tra giới hạn và định dạng đầu tệp. Endpoint phát hỗ trợ HEAD và byte ranges (206), cần cho tua và phát trên Safari/iPhone. Tệp lưu theo mã ngẫu nhiên, không dùng tên gốc của khách.

Nếu tải lên gặp **413**, giới hạn tại reverse proxy thấp hơn dung lượng tệp. Trên server block phục vụ sunnygovn.com của OpenResty, đặt giới hạn phù hợp, ví dụ:

```nginx
client_max_body_size 60m;
```

Sau đó kiểm tra và reload cấu hình bằng công cụ đang quản lý proxy hiện tại. Cấu hình này nằm ở máy proxy; không phải lệnh Django. Không cần thay đổi nếu proxy đã cho phép tệp 50 MB. Giới hạn ứng dụng vẫn là video 50 MB/âm thanh 20 MB.

## Thời tiết

Trang chủ trước đây chưa bật khối thời tiết nên iPhone ở trang chủ không thấy (khác trang dịch vụ). Đã bật thời tiết cho trang chủ. Mô tả trên điện thoại dùng chữ lớn hơn và bỏ dấu cắt ..., vẫn căn dưới logo. Cụm Partly cloudy giữ trọn trên một dòng để tiết kiệm chiều cao; mô tả dài hơn có thể xuống dòng để không mất chữ. Dữ liệu thời tiết không đổi nguồn và không thêm phí API.

## Cập nhật ứng dụng

Không có migration mới. Sao lưu và dừng ứng dụng hiện tại, sau đó:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Nếu ứng dụng chạy bằng service, restart đúng service thay vì chạy thêm runserver. Tải lại trang quản trị và trang khách để nhận các nút mới. Bản cập nhật trên GitHub cần được triển khai bằng các bước máy chủ này mới có hiệu lực trên website.
