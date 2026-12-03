# Rà soát Sunny Go — 03/12/2026 — bản 1.32.0

## Phạm vi và kết luận

Rà soát mã ứng dụng Django trong sáu app accounts, agencies, audit, legacy, online, souvenirs; cấu hình, routes, quyền truy cập, webhook thanh toán, upload/download vé, form công khai, email, HTML/JS và thư viện. Kiểm thử trên Windows với dữ liệu tạm; không quét tấn công hoặc thay đổi máy chủ thật, hộp thư thật hay giao dịch thật.

Đã có các phát hiện cụ thể và bản vá dưới đây. Đây không phải bảo đảm không còn lỗi hoặc lỗ hổng chưa được công bố. Hạ tầng Ubuntu/OpenResty, chứng chỉ, firewall, tài khoản SMTP/SePay và quyền file trên máy chủ cần được kiểm tra tại nơi triển khai.

## Các phát hiện đã xử lý

| Phát hiện | Thay đổi |
|---|---|
| Django 5.2.18 thiếu các bản vá mới | Nâng và đặt mức tối thiểu 5.2.20; không chuyển sang nhánh Django lớn khác. Bản vá bao gồm các vấn đề SQL/XSS/cache/admin được upstream công bố; không mặc định mọi đường khai thác này đều được ứng dụng sử dụng. |
| Pillow 12.3.0 có cảnh báo bảo mật | Nâng lên 13.0.0; kiểm tra hồi quy xử lý ảnh/PDF/QR. Công cụ ban đầu trả 42 mục cảnh báo cho Pillow, có thể gồm các bản ghi liên quan/alias; không tính đây là 42 đường khai thác độc lập trong Sunny. |
| SheetJS xlsx 0.18.5 từ CDN npm cũ | Thay bằng 0.20.3 từ nguồn chính thức, lưu trong static/vendor cùng giấy phép và hash. Kiểm tra đọc/ghi XLSX tiếng Việt. Giới hạn nhập 10 MB và 10.000 dòng. Thay cả tham chiếu thư viện trong bản HTML offline lịch sử. |
| Quản lý user được phân quyền có thể nhắm vào tài khoản đặc quyền qua đổi mật khẩu/xóa | Hạn chế queryset và quyền đối tượng; không được quản lý superuser, staff, admin/operator, user có quyền riêng/nhóm. Chặn cả thao tác hàng loạt. Superuser tiếp tục quản lý tài khoản đặc quyền. |
| Quản lý group có thể sửa/xóa nhóm đặc quyền | Lọc nhóm có tài khoản đặc quyền hoặc quyền vượt phạm vi người quản lý; giữ nguyên quyền khi có POST cố sửa/xóa trực tiếp/hàng loạt. |
| Chưa có giới hạn thử mật khẩu chung giữa worker/phiên | Giới hạn cả login và admin/login bằng bộ đếm DB theo tài khoản và IP kết nối. Cookie mới không xóa giới hạn. Không tin X-Forwarded-For do khách tự gửi. |
| Form hỗ trợ có thể đổi cookie để né giới hạn phiên | Chuyển giới hạn IP sang DB dùng chung, giữ giới hạn email riêng. Giới hạn IP cao hơn để chấp nhận nhiều khách dùng chung proxy. |
| Dữ liệu nội bộ có thể bị browser/proxy giữ cache | Thêm no-store/private/no-cache và Vary Cookie cho tài khoản đăng nhập và các đường nội bộ quan trọng. |
| Một số ID/ngày được ghép vào HTML/onclick của UI cũ | Kiểm tra dữ liệu ở server, mã hóa đối số JS bằng JSON + HTML escape và escape hiển thị. Thử ID có dấu nháy/HTML và xác nhận không thực thi mã. Không thay đổi dữ liệu kinh doanh đang có. |
| Ô CSV có thể được Excel hiểu thành công thức | Chuẩn hóa xuất CSV legacy/Zalo và xử lý cả khoảng trắng đầu chuỗi trong CSV souvenirs. Chuỗi bắt đầu bằng =, +, -, @ hoặc ký tự điều khiển được giữ dưới dạng văn bản; số âm thực vẫn giữ số. |
| Thuộc tính HTML thiếu giá trị có thể gây lỗi 500 ở bộ lọc rich text | Chuẩn hóa thuộc tính và giữ allowlist; thêm xử lý JSON quá sâu ở dữ liệu bản đồ. |
| DEBUG mặc định bật, SECRET_KEY mẫu công khai | Development mặc định tắt DEBUG; thay khóa mẫu bằng khóa ngẫu nhiên cục bộ không đưa vào Git. Live/production yêu cầu khóa riêng đủ mạnh. |
| Chạy thật bằng runserver, cấu hình production cũ buộc PostgreSQL | Thêm config.settings.live giữ SQLite/media hiện tại, cookie Secure và HTTPS, cấu hình Gunicorn/systemd cho đường dẫn đang dùng. WhiteNoise phục vụ static khi DEBUG tắt. Production PostgreSQL vẫn là cấu hình riêng. |

Có thêm CSP giới hạn base-uri/object/frame/form; chưa áp CSP script nghiêm ngặt vì UI legacy còn inline handlers. Không coi CSP này là thay thế cho escape dữ liệu hoặc kiểm tra quyền.

## Kiểm tra đã thực hiện

- Toàn bộ test backend của sáu app; kiểm tra riêng takeover tài khoản/nhóm và bulk delete, rate limit qua cookie mới, reset sau login đúng, cache riêng tư, khóa ký, ID/ngày chứa mã, rich text, tiền/QR/vé và phân quyền hiện có.
- Ruff kiểm tra lỗi cú pháp/tên không xác định; Django check, kiểm tra migration và pip check.
- Playwright/Edge kiểm tra đối số booking có payload vẫn là chuỗi dữ liệu, không sinh ảnh/script; SheetJS local đọc/ghi đúng Unicode và giá. Kiểm tra lại module đối tác và nguồn giá nhập tay.
- collectstatic và yêu cầu CSS khi DEBUG=False trả HTTP 200.
- pip-audit trước/sau; tập phiên bản runtime kiểm tra bao gồm Gunicorn 27.0.1 riêng cho Linux. Không tìm thấy cảnh báo đã biết trong tập phiên bản sau nâng cấp ở thời điểm quét. Đây không thay thế audit thư viện native/OS hoặc kiểm thử Gunicorn thực trên Linux.
- check --deploy với live: hai cảnh báo HSTS includeSubDomains/preload được giữ có chủ ý. Không ép các miền con vào HTTPS vĩnh viễn khi chưa xác minh toàn bộ miền con đang dùng.

## Mã dư thừa

Loại 10 import không dùng và bộ thu thập PopupFigures cũ không còn đường gọi trong ứng dụng sau khi hai bài Việt/Anh tách riêng. Giữ kiểm tra thứ tự popup trực tiếp trên nội dung đã soạn. Các script UI legacy vẫn được tải theo chức năng nên không xóa theo cảm tính. Các tệp thử/nguyên mẫu không được Git theo dõi không đưa vào bản phát hành này.

## Việc phải làm ở máy chủ

1. Cài dependency mới, chạy migration accounts.0003_request_throttle, collectstatic và restart đúng tiến trình. Làm theo UPGRADE_1_32_0.md.
2. Chuyển sang live với khóa riêng, HTTPS proxy được xác minh, Gunicorn và tài khoản dịch vụ không phải root. Đừng chuyển nhầm database sang PostgreSQL.
3. Đổi các mật khẩu email và khóa webhook đã xuất hiện trong ảnh chat trước đây. Cập nhật khóa webhook đồng bộ ở SePay và ứng dụng. Không đưa khóa cũ công khai vào SECRET_KEY_FALLBACKS.
4. Chỉ cho reverse proxy truy cập cổng ứng dụng; không mở cổng 8000 ra Internet. Proxy phải ghi đè X-Forwarded-Proto và chặn truy cập file dự án/database/backup/private.
5. Cập nhật OS/OpenResty/Tesseract, kiểm tra quyền sao lưu, dịch vụ mail/timer và chạy thử thực tế trên Linux. IMAP chỉ nhập chữ, không thực thi lệnh/thay tiền theo email; vẫn có rủi ro giả mạo email nếu hộp thư hoặc danh tính gửi bị xâm phạm.

Giới hạn mặc định đăng nhập là 10 lần/tài khoản và 200 lần/IP mỗi 15 phút; IP là địa chỉ kết nối thực tới Django. Khi dùng proxy chung, giới hạn IP áp cho lưu lượng đi qua proxy đó; giới hạn tài khoản vẫn riêng. Quy mô lớn cần cân chỉnh và bổ sung rate limit tại edge dựa trên IP thật đã xác minh.

## Nguồn chính thức

- Django 5.2.20: https://www.djangoproject.com/weblog/2026/dec/02/security-releases/
- Pillow 13.0.0: https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html
- Pillow bundled OpenJPEG advisory: https://github.com/python-pillow/Pillow/security/advisories/GHSA-78g4-xqwv-q3g8
- SheetJS: https://docs.sheetjs.com/docs/getting-started/installation/standalone/
- SheetJS ReDoS: https://cdn.sheetjs.com/advisories/CVE-2024-22363
- Gunicorn: https://github.com/benoitc/gunicorn/releases

Các đường dẫn trên là tài liệu đối chiếu, không phải chứng nhận bảo mật cho website đang chạy.

Bản HTML offline ở thư mục gốc là hiện vật lịch sử, không có cơ chế phân quyền máy chủ của ứng dụng Django; không dùng tệp này để triển khai website công khai hoặc thay thế server đã vá.
