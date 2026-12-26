# Rà soát code và bảo mật 1.42.1 — 26/12/2026

## Kết luận và phạm vi

Đã rà soát mã nguồn ứng dụng, luồng booking nhiều loại vé, phân quyền API, xử lý upload, kiểm thử hồi quy và dependency Python. Bản này sửa các vấn đề phát hiện bên dưới; không phải chứng nhận không còn lỗ hổng. Không truy cập VPS, không kiểm thử xâm nhập website thật và không gửi email/giao dịch thật trong quá trình kiểm thử.

## Các sửa đổi

- API dành cho tài khoản hạn chế quyền đã loại bỏ giá vốn/tổng vốn, VAT và lợi nhuận trong `counterLines` theo từng quyền tương ứng. Không trả lịch sử `counterHistory` có thể chứa ảnh chụp giá vốn và khoản thu. Tài khoản có toàn quyền vẫn dùng dữ liệu đầy đủ. Việc lọc không sửa dữ liệu gốc.
- Kiểm tra cấu trúc booking và các dòng vé trước khi chạy các bước tính toán/bảo vệ dữ liệu. Các dòng sai kiểu, số lượng/giá sai và danh sách dòng sai kiểu bị từ chối, không lưu và không gây lỗi 500 tại các đường dẫn đã kiểm thử.
- Lập chỉ mục giá vốn/nhà cung cấp một lần cho mỗi lần tải màn hình quầy hoặc tạo booking nhiều loại vé. Giữ quy tắc ngày hiệu lực, nguồn mặc định, nhà cung cấp đang hoạt động và dữ liệu cũ tham chiếu theo tên vé. Tránh quét lại toàn bộ giá vốn và nhà cung cấp cho mỗi loại vé.
- Duyệt tham chiếu vé bằng generator, tránh tạo danh sách phẳng trung gian khi kiểm tra vé đã phát sinh dữ liệu. Không thay đổi lịch sử tài chính.
- Nâng mức yêu cầu `sqlparse` lên 0.6.1 để nhận bản vá đã công bố. Không thay thế hoặc xóa các nhánh tương thích booking cũ chỉ vì trông giống code trùng.
- Sửa dữ liệu kiểm thử chuông thông báo sau khi menu Kế toán được thêm; thay placeholder Django bằng tên người dùng giả hợp lệ. Sửa bộ tạo video im lặng cho kiểm thử màn hình khách để chạy ổn định trên Edge. Không bỏ các khẳng định về phát video/QR và cách ly tài khoản.

## Bằng chứng kiểm tra

- Toàn bộ backend: **412/412 đạt** (435 giây). Sau khi bổ sung từ chối cả giá trị null/boolean/số/chuỗi ở danh sách dòng vé, chạy lại 5 kiểm thử bảo mật mới: **5/5 đạt**.
- 51 tệp kiểm thử giao diện: 49 đạt lượt đầu; hai tệp chuông thông báo và màn hình khách đạt sau khi sửa fixture. Bao gồm quầy, booking nhiều loại vé, thanh toán, email, bản đồ, popup, quà tặng, giao diện di động, kế toán và hỗ trợ.
- 5 kiểm thử mới: lọc dữ liệu lồng nhau theo quyền, độc lập quyền xem vốn/lợi nhuận, không sửa dữ liệu gốc, từ chối cấu trúc sai không lưu, chỉ mục giá vốn giữ kết quả tương thích.
- `makemigrations --check --dry-run`: không có thay đổi model; không có migration mới.
- `check --deploy --settings=config.settings.live` với khóa ngẫu nhiên chỉ tồn tại trong tiến trình kiểm tra: không có lỗi, còn W005/W021 (HSTS includeSubDomains/preload). Không tự bật hai tùy chọn này khi chưa xác nhận HTTPS cho toàn bộ subdomain. Kết quả này không xác nhận môi trường VPS thật.
- Dependency audit bản runtime cụ thể: 12 gói, còn một advisory Pillow. Đây là bản kiểm tra Windows và phiên bản Gunicorn khai báo cho Linux, không phải quét các gói đang cài thực tế trên VPS.

## Advisory còn cần theo dõi

Pillow 13.0.0 được báo CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9, chưa có phiên bản vá trong dữ liệu audit tại thời điểm kiểm tra. Advisory liên quan phép toán số nguyên trong ImageMath; mã ứng dụng không dùng ImageMath. Các điểm upload ảnh đang giới hạn định dạng JPEG/PNG hoặc JPEG/PNG/WebP và giới hạn dung lượng/điểm ảnh. Chưa tìm thấy đường gọi chức năng bị ảnh hưởng từ ứng dụng, nhưng dependency vẫn bị công cụ đánh dấu; không xem đây là đã vá. Theo dõi upstream và nâng Pillow ngay khi có bản sửa phù hợp. Không thực thi mã minh họa khai thác.

Nguồn chính thức:

- [Pillow advisory](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9)
- [sqlparse advisory](https://github.com/andialbrecht/sqlparse/security/advisories/GHSA-xmww-55xg-h3vc)
- [Django security release 5.2.20](https://www.djangoproject.com/weblog/2026/dec/02/security-releases/)
- [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)

## Phần cần xác minh trên hạ tầng thật

Kiểm tra TLS/proxy, firewall, quyền file, cập nhật hệ điều hành và thư viện hệ thống OCR/PDF, backup/khôi phục, log lỗi, cấu hình SMTP và các gói thực tế trên VPS. Chạy deployment check bằng đúng env của service. Giữ `SEPAY_ENABLED=0` đến khi chủ hệ thống chủ động cấu hình tài khoản mới. Các mật khẩu email và secret thanh toán từng xuất hiện trong ảnh trao đổi cần được thay tại nhà cung cấp và env; không đưa vào Git hoặc báo cáo. Chưa thực hiện thay secret trên VPS.
