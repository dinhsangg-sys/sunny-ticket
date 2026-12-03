# 1.32.0 — Rà soát toàn ứng dụng và vá bảo mật

- 326 tests backend trên cả sáu app đạt sau bản vá: phân quyền user/group và bulk delete, brute force dùng bộ đếm DB, privacy/cache, khóa ký, dữ liệu HTML/JS, hỗ trợ, booking, tiền mặt, SePay, vé, souvenirs và báo cáo. Dữ liệu thử dùng database/media tạm; các lỗi SMTP trong test là trường hợp giả lập có chủ ý.
- Ruff E9/F63/F7/F82, Django check, makemigrations --check --dry-run và pip check đạt. Có migration accounts.0003_request_throttle.
- Dependency audit sau nâng cấp không phát hiện advisory đã biết trong tập runtime đã kiểm tra; bản ghi tại deploy/security-runtime-audit.json. Django 5.2.20, Pillow 13.0.0, SheetJS 0.20.3; Gunicorn 27.0.1 được kiểm tra advisory riêng nhưng chưa chạy thực trên Linux.
- Playwright/Edge: ID chứa dấu nháy/HTML giữ nguyên là dữ liệu, không thực thi script; CSV chống công thức (kể cả khoảng trắng đầu); SheetJS local đọc/ghi XLSX đúng Unicode/giá. Hồi quy luồng quầy, giỏ hàng 320/390px, huy hiệu công việc, form hỗ trợ/hội thoại và email tiền mặt đạt; nguồn giá nhập tay/đối tác đạt. collectstatic và CSS khi DEBUG=False trả 200.
- check --deploy live chỉ còn hai cảnh báo HSTS includeSubDomains/preload giữ có chủ ý, chưa xác minh mọi subdomain để bật. Chưa pentest máy chủ thật, kiểm tra firewall/OpenResty/Linux/Tesseract, SMTP/IMAP thật hoặc giao dịch thật. Phải triển khai theo UPGRADE_1_32_0.md; không có bảo đảm loại trừ mọi lỗi/zero-day.

# 1.31.3 — Email xác nhận giao vé thu tiền và tra cứu

- 121 tests apps.online/apps.audit đạt. Email khách gửi sau xác nhận tiền mặt, chỉ một lần; gửi lỗi giữ đơn chưa thanh toán, không tự retry; không ảnh hưởng thông báo quản trị, gửi vé hoặc doanh thu; có gửi lần đầu cho đơn cũ với quyền xử lý đơn, HTML được escape.
- Tra cứu HTTPS với CSRF thực được kiểm tra: same-origin referrer + token hợp lệ tra cứu được đơn cash_pending; origin khác bị chặn 403. Nội dung Việt/Anh phân biệt đã gửi email, đang xử lý giao vé thu tiền và đã giao vé thu tiền.
- Playwright/Edge: mẫu email ở 320/390/640px không tràn ngang, có NOT PAID và không có liên kết quản trị; tra cứu mobile hiển thị đúng nội dung đang xử lý, form gửi same-origin Referer. Đã xem ảnh render email/trang tra cứu. Không kiểm thử Gmail/iPhone vật lý hoặc SMTP thật.
- Django check và makemigrations --check --dry-run đạt. Có migration 0017_cash_customer_confirmation. Test dùng cơ sở dữ liệu/media tạm và mail locmem, không gửi thư thật hoặc tạo đơn kinh doanh.

# 1.31.2 — Huy hiệu công việc chờ xử lý

- 27 tests đạt cho số đếm, hỗ trợ và thông báo: trạng thái cần phản hồi/chờ khách/đã đóng, đơn trả tiền/chờ giao vé thu tiền, gửi lỗi, đã gửi/hủy, không tính trùng dòng giỏ hàng, quyền truy cập, không cache, hiển thị 0/99+ và số thật cho trợ năng. Kiểm tra thêm vé theo phiên bản booking cũ/đã gửi đúng phiên bản.
- Playwright/Edge đạt cho menu quản lý và Django: cả hai số đếm, tự cập nhật khi focus/quay lại tab, ẩn khi 0 và hiển thị 99+ khi lớn. Không gửi email hoặc tạo đơn kinh doanh thật.
- Django check, JS syntax và makemigrations --check --dry-run đạt. Không có migration mới.

# 1.31.1 — Tên người gửi email

- 33 tests đạt: tên hiển thị giữ đúng mailbox, giữ tên khai báo rõ ràng, email hỗ trợ/booking và vé tại quầy, quyền/CSRF và luồng phản hồi email. Email hỗ trợ có From “Info Sunnygo <info@sunnygovn.com>”, Reply-To vẫn dùng mailbox info. Không gửi email thật trong kiểm thử. Không có migration hay static mới.

# 1.31.0 — Tra cứu đơn và hỗ trợ khách hàng

- 108 tests của apps.online và apps.audit đạt, gồm 16 tests hỗ trợ mới: form bắt buộc/điện thoại/chống lặp, SMTP acknowledgement/reply, quyền và CSRF, notification, ghép email theo References và người gửi, loại autoreply/unknown thread, chống lặp Message-ID, HTML thành chữ an toàn, SMTP timeout, phản hồi đồng thời, đóng/mở lại, tra cứu đúng email và mã, không lộ dữ liệu/link riêng, JSON hội thoại riêng tư, IMAP UID cursor/PEEK và lỗi fetch không mất thư.
- Playwright/Edge đạt ở 320/390/1366px: form Việt/Anh, gửi form và xác nhận, tra cứu, hướng dẫn khiếu nại, hội thoại cập nhật không mất bản nháp, không tràn ngang. Đã xem ảnh render form/khung chat/footer/khối hướng dẫn gọn; khối ba bước desktop dưới 300px.
- Django check, JS syntax và makemigrations --check --dry-run đạt. Có migration 0016_customer_support. Đã sửa kiểm tra email cũ vốn gán cứng tháng Nov thành tháng tiếng Anh theo ngày tạo đơn, để test vẫn đúng khi chuyển tháng.
- Dữ liệu thử dùng test database/SQLite và media tạm, email backend locmem, IMAP mock. Không gửi email thật, không đọc hộp thư thật, không tạo đơn kinh doanh. SMTP/IMAP thật và timer trên máy chủ cần được cấu hình/kiểm tra sau cài đặt; chưa kiểm tra iPhone vật lý.

# 1.30.1 — Nút Book now nổi

- Django check đạt. Kiểm tra Playwright/Edge ở 390px và desktop: nút cố định khi cuộn, bấm đến phần chọn vé, không tràn ngang; chế độ giảm chuyển động dừng hiệu ứng lắc. Đã xem ảnh render mobile. Không có thay đổi dữ liệu hoặc migration.

# 1.30.0 — Bản đồ tương tác

- 12 tests backend đạt: tọa độ, số/ID điểm, giới hạn 100 điểm, metadata/URL nội bộ, lọc HTML và roundtrip; bài/dịch vụ độc lập; hồi quy richtext và media upload/ranges.
- Playwright/Edge đạt ở 320/390/1366px: vị trí điểm, không tràn ngang, mở popup ảnh/mô tả/âm thanh, zoom/đặt lại, bản đồ lớn và popup lồng, bài Anh không tự kế thừa bản đồ.
- Editor: upload ảnh, thêm/sửa/di chuyển điểm, hủy không đổi nội dung, lưu vào bài, xem trước nhiều bản đồ; chủ động dùng lại bản đồ Việt trong bài Anh.
- Hồi quy popup video/âm thanh đạt. JS syntax và makemigrations --check --dry-run đạt; không có migration mới. Đã xem ảnh render mobile và trình soạn với bản đồ mẫu. Chưa kiểm tra trên iPhone vật lý.
- Fixture dùng SQLite/media tạm; không sửa dữ liệu kinh doanh, tạo đơn hay gửi email thật. Ảnh bản đồ người dùng chỉ dùng kiểm thử cục bộ, không đưa vào repository.

# 1.29.0 — Popup video/âm thanh và thời tiết

- 9 tests đạt: media permission/CSRF, loại tệp/giới hạn, MP4/MP3/M4A/WAV, public GET/HEAD, byte range 206 đầu/đuôi/tua, 416 sai/tràn/range quá dài, MIME/nosniff và metadata allowlist; richtext và bài Việt/Anh độc lập; thời tiết trang chủ/dịch vụ.
- Playwright/Edge đạt: không tải media khi lướt bài, preload none và không autoplay; phát MP4 thật bằng video mẫu người dùng trên máy kiểm thử và WAV thử; dừng/hủy src khi đóng hoặc Escape; editor upload video/audio, ảnh đại diện và xem trước. Video mẫu không được đưa vào mã nguồn/website.
- Kiểm tra hồi quy ảnh popup đạt: sửa/chèn ảnh, thứ tự bài Anh, song ngữ, focus/đóng và ảnh thường.
- Thời tiết kiểm tra ở 320/390/430px, Việt/Anh, trang chủ/dịch vụ, Partly cloudy/Thunderstorms possible: đầy đủ chữ, không cắt/không tràn; Partly cloudy chỉ chiếm một dòng. Kiểm thử bằng Edge theo kích thước điện thoại, chưa kiểm tra trên iPhone vật lý.
- Đã xem ảnh render trình phát video/audio và header. JS syntax, Django check và makemigrations --check --dry-run đạt; không có migration mới. Dữ liệu thử dùng SQLite và media tạm, không tạo đơn hoặc gửi email thật.

# 1.28.2 — Vị trí popup trong bài Anh

- 4 tests richtext đạt: bài Anh không bị tự thêm ảnh; popup giữa đoạn mở đầu và đoạn tiếp theo giữ nguyên thứ tự, không sửa dữ liệu gốc; ảnh/mã và metadata vẫn được lọc an toàn.
- Playwright/Edge đạt: chèn lại popup đã có vào vị trí con trỏ trong bài Anh, di chuyển ảnh cũ không tạo trùng, thứ tự trước đoạn tiếp theo; sửa ảnh/xem trước/upload, popup song ngữ và mobile tiếp tục đạt.
- Không có migration mới. Không đọc hoặc sửa database kinh doanh.

# 1.28.1 — Popup ở trang tiếng Anh

- 4 tests richtext đạt: bài Anh cũ vẫn giữ văn bản và nhận popup còn thiếu, không trùng ảnh, giữ popup Anh riêng, fallback khi chưa có bài Anh, không đổi dữ liệu gốc, escape/allowlist metadata Anh và tương thích ảnh cũ.
- Playwright/Edge đạt với đúng tình huống lỗi: bài Việt có popup song ngữ nhưng body_en chỉ có văn bản. Trang Anh vẫn hiện một ảnh và mở đúng English title/description. Kiểm tra lại sửa/chèn ảnh trong editor, preview, đóng popup/focus và mobile đều đạt.
- Django check và JS syntax đạt. Không có migration mới; không truy cập dữ liệu kinh doanh.

# 1.28.0 — Popup ảnh giới thiệu dịch vụ

- Đã xem video mẫu 7 giây và ảnh chụp: popup tiêu đề/mô tả có cuộn ở trên, ảnh lớn ở dưới, nút đóng góc phải.
- 3 tests richtext đạt: tương thích văn bản cũ, lọc nội dung/mã lạ, giữ/escape metadata popup và giới hạn tiêu đề, upload và phân quyền ảnh.
- Playwright/Edge đạt: mobile 390px không tràn ngang, mô tả dài cuộn riêng, ảnh/tiêu đề/nội dung đúng; đóng bằng nút, Escape và backdrop; trả focus/khóa nền; English; quản trị sửa metadata, xem trước mở popup, không thực thi HTML trong mô tả, chèn ảnh mới qua upload giả lập.
- Django check và JS syntax đạt. Không dùng cơ sở dữ liệu kinh doanh, không đăng bài thật hoặc gửi email.

# 1.27.0 — Ô cửa động chính thức

- Playwright/Edge: trạng thái đóng ban đầu, lớp che được bỏ khỏi DOM khi mở, cảnh/chữ hiện rõ, 320/390px không tràn ngang, desktop và bố cục trên mobile.
- Kiểm tra giảm chuyển động, không JavaScript và ảnh cánh cửa trả 404: luôn có cảnh mở, không bị kẹt lớp đóng. Đã xem ảnh render desktop/mobile.
- Django check, JS syntax đạt. Ảnh đã duyệt được đưa vào static/img. Không có migration mới.
- Chưa triển khai trực tiếp: SSH máy chủ timeout. Không gửi email hoặc tạo đơn kinh doanh trong kiểm thử.

# 1.26.7 — Thu gọn khoảng cách

- Playwright/Edge đạt 320/390px: chú thích/hình/đường cong/dòng nhỏ đúng thứ tự, không chồng chữ, không tràn ngang; desktop giữ nguyên. Đã kiểm tra ảnh render sau khi giảm khoảng cách khoảng 64px.

# 1.26.6 — Chú thích ô cửa

- Playwright/Edge đạt 320/390px: chú thích nằm trên hình, hai dòng nhỏ nằm dưới đường cong và trước phần giới thiệu, không tràn ngang; desktop giữ thứ tự cũ. Đã xem ảnh render.

# 1.26.5 — Vùng ô cửa lên đầu

- Playwright/Edge đạt trên 320/390px: hình và hai đường cong nằm trước phần chữ, không tràn ngang; desktop dùng đường cong và thứ tự cũ.

# 1.26.4 — Căn thời tiết

- Playwright/Edge 320px đạt: tâm khối thời tiết trùng tâm logo (sai lệch dưới 2px), thời tiết nằm dưới logo, không tràn ngang; menu điện thoại và chuyển về desktop vẫn hoạt động. Lịch vé và số lượng tiếp tục đạt.

# 1.26.3 — Menu điện thoại

- Playwright/Edge trên 320px: nút menu hiện, liên kết ẩn khi đóng và hiện khi mở; ngôn ngữ và giỏ vẫn hiển thị; Escape đóng menu; chuyển 1300px hiển thị liên kết và ẩn nút menu. Không tràn ngang, không có lỗi JS. Kiểm tra hồi quy chọn ngày và nút số lượng vẫn đạt.
- Đã xem ảnh output/mobile-navigation.png. JS syntax đạt, không có migration mới.

# 1.26.2 — Số lượng vé trên điện thoại

- Playwright/Edge đạt trên 320px: nút −/+ hiển thị, tăng/giảm đúng, giới hạn 0 và 20, nhập tay vẫn hoạt động, vé nghỉ không bấm được, vé khác vẫn chọn và tổng tiền cập nhật. Đồng thời kiểm tra lại lịch chung/riêng và ô chọn admin.
- Đã xem ảnh output/ticket-quantity-mobile.png: không tràn ngang; giá nằm phía trên bộ chọn số lượng. JS syntax đạt. Không cần migration mới.

# 1.26.1 — Clear all và hai nhóm thông báo

- 6 kiểm thử audit đạt: phân quyền/CSRF, từng người đọc, phân trang, rollback, nhóm online chỉ một dòng mỗi đơn và chuyển nhóm khi hủy, Clear all riêng tài khoản và giữ hoạt động mới sau mốc dọn.
- Playwright/Edge đạt: chuyển hai nhóm, Clear all dọn danh sách không mở đơn, badge, menu 9 mục, quay lại, Escape và mobile. Đã xem ảnh render.
- JS syntax và makemigrations --check --dry-run đạt. Dùng dữ liệu giả lập, không xóa đơn thực tế.

# 1.26.0 — Thông báo, email và menu hệ thống

- 23 tests: audit (phân quyền, CSRF, từng người đọc, phân trang, rollback, admin signals, render chuông), email đơn mới sau commit/không gửi lặp khi submit lại, SMTP lỗi giữ nguyên đơn, mặc định info, nội dung pending/cash/paid, giỏ và thanh toán.
- 18 tests hồi quy: xác nhận thu tiền, sửa xác nhận thu tiền và hủy booking có thanh toán đều đạt.
- Playwright/Edge: Django Admin dashboard, dịch vụ/lịch, danh sách user, dark, login và 390px đạt. Đã xem ảnh render.
- Playwright/Edge: đủ 9 liên kết trong nhóm, tự mở nhóm theo route/back, badge chưa xem, mở bảng không tự đánh dấu đọc, click hoạt động mới POST, Escape, nội dung hiển thị an toàn và mobile đạt.
- Django check và makemigrations --check --dry-run đạt. JS syntax check đạt. Không dùng cơ sở dữ liệu kinh doanh hoặc gửi email thật.

# 1.25.0 — Lịch riêng từng vé và ô chọn quản trị

- 103 tests apps.online/apps.souvenirs đạt; 5 kiểm thử lịch vé được chạy lại sau chỉnh điều hướng lưu và đạt.
- Kiểm tra mới: lịch dịch vụ ưu tiên dù vé có khoảng rộng hơn; khoảng riêng gồm cả ngày đầu/cuối; nghỉ riêng chỉ ngừng một vé; lịch chọn ngày lấy hợp các vé còn hoạt động; API khóa từng dòng vé; giá giới thiệu theo lịch; giỏ và tạo QR không bỏ qua lịch riêng; trang quản trị lưu lịch/ngày nghỉ không cần trường vé ẩn.
- Playwright/Edge đạt: ngày nghỉ chung bị vô hiệu hóa, ngày nghỉ riêng vẫn chọn được khi có vé khác; vé ngừng không nhập số lượng nhưng vé khác vẫn đặt; lịch không tự đóng khi chuyển tháng; ô select đủ chiều cao cho chữ; quản trị và 320px. Ảnh output/ticket-calendar-admin.png, output/ticket-calendar-public.png.
- Bộ browser quản trị hiện có cũng đạt. check, makemigrations --check --dry-run và git diff --check đạt.
- Migration online.0015 bổ sung lịch vé; dữ liệu cũ không có giới hạn riêng. Không triển khai máy chủ hoặc tạo giao dịch thật trong kiểm thử.

# 1.24.0 — Lịch hoạt động và giao diện quản trị Sunny

- Bộ apps.online/apps.souvenirs: 98 tests đạt. Sau tích hợp theme, 27 tests online core/management/calendar đạt.
- Kiểm tra lịch: giới hạn ngày có tính ngày đầu/cuối; khoảng nghỉ một/nhiều ngày và bỏ khóa; ngày sai; giá API/giỏ bị chặn; giữ đơn cũ nhưng chặn QR/cash mới; giao dịch ngân hàng hợp lệ tới sau khi khóa vẫn ghi nhận và được đánh dấu; giá giới thiệu tìm ngày còn hoạt động.
- Playwright/Edge lịch đạt: ngày nghỉ bị vô hiệu hóa, chọn ngày mở, kiểm tra giá lại, lý do nội bộ không lộ, tab lịch ở admin, English và 320px.
- Theme Sunny Admin: tổng quan, biểu mẫu dịch vụ/lịch, danh sách người dùng, chế độ tối, trang đăng nhập và 390px đã kiểm tra. Ảnh output/sunny-admin-dashboard.png, output/sunny-admin-service.png và output/service-calendar-desktop.png.
- makemigrations --check --dry-run, system check và git diff --check đạt. Migration online.0014 thêm lịch; không sửa khoản thu/đơn cũ.
- Tất cả preview và tests dùng dữ liệu tách biệt; không giao dịch/ngắt hay triển khai máy chủ thật.

# 1.23.3 — Hủy đơn chưa thu tiền và kiểm tra bắt buộc

- 93 tests apps.online và apps.souvenirs đạt. Kiểm thử hủy được chạy lại sau khi thêm thông báo thành công: 3 tests đạt.
- Kiểm tra mới: quản trị hủy cash chưa thu, lưu lý do/người/thời gian, chuyển các dòng vé, lịch sử hủy và trạng thái khách, không tạo QR lại; nhân viên không có quyền; thiếu lý do/xác nhận bị chặn; đơn có QR/đã thu không bị hủy.
- Kiểm tra bắt buộc từng trường họ tên/email/mã quốc gia/điện thoại/đồng ý ở browser và server. Fixtures gửi mã quốc gia rõ ràng thay cho tự suy đoán.
- Playwright/Edge đạt: nút Hủy đơn và mở mục xác nhận, required lý do, required thông tin khách, bố cục 390px. Ảnh output/cancel-order-admin.png và output/required-checkout-fields.png.
- makemigrations --check --dry-run, check và git diff --check đạt. Migration online.0013 thêm metadata hủy; không tự hủy/xóa đơn thật.

# 1.23.2 — Email booking tiếng Anh

- 20 kiểm thử luồng cart/phương thức thanh toán hiện có đạt; 2 kiểm thử email mới đạt (cash chưa thu, paid, không gửi nhầm pending QR, đúng nơi nhận, cấu trúc HTML/text, tiếng Anh/ngày tháng khi ngôn ngữ ứng dụng là Việt, escape dữ liệu khách).
- Playwright/Edge: render mẫu cash/paid và không tràn ngang ở 390/320px. Ảnh output/booking-email-desktop.png, output/booking-email-mobile.png; HTML mẫu output/booking-email-cash.html.
- Email dùng locmem trong kiểm thử, không gửi email thật. Không đổi tài chính hay người nhận, không migration mới. git diff --check đạt.

# 1.23.1 — Nhấn mạnh thông tin kiểm tra đơn

- Chữ đậm cho thông tin khách, ngày dùng, số lượng và số tiền; các vùng màu phân biệt thông tin/dịch vụ/tổng đơn.
- Playwright/Edge hiện có đạt cho VI/EN, phương thức thanh toán, checkbox, trạng thái cash và màn hình 390/320px; kiểm tra trực quan ảnh output/order-details-desktop.png.
- Thay đổi giao diện, không đổi dữ liệu/tính tiền, không migration mới. git diff --check đạt.

# 1.23.0 — Đơn hàng và lựa chọn thanh toán

- 87 tests apps.online và apps.souvenirs đạt, system check không có lỗi.
- Kiểm thử mới: yêu cầu tiền mặt giữ pending, không có doanh thu/QR; giới hạn phiên riêng tư; lặp yêu cầu không lặp thu; thẻ Visa/Mastercard bị từ chối ở server; không đổi sang cash sau khi tạo QR; không tạo QR sau khi yêu cầu cash; hết hạn giữ giá; quyền thu tiền, xác nhận giao vé, đúng số tiền; tạo booking Digital và khoản thu cash một lần.
- CSRF HTTPS với token hợp lệ và Referer cùng nguồn được chấp nhận; Origin không tin cậy bị từ chối. Trang đơn có Referrer-Policy same-origin.
- Playwright/Edge: chi tiết khách/dịch vụ/số lượng/giá/tổng VI/EN, lựa chọn phương thức, thẻ chưa khả dụng, xác nhận cash, ô tick trước nội dung, trạng thái chờ giao, không tràn ngang 390/320px, không lỗi JavaScript. Ảnh output/order-details-desktop.png và order-details-mobile.png.
- makemigrations --check --dry-run và git diff --check đạt. Migration online.0012 bổ sung trường cash và quyền collect_cash_orders.
- Toàn bộ email, đơn hàng, thanh toán trong kiểm thử dùng dữ liệu tách biệt; không triển khai máy chủ, không gửi email/call/thanh toán thật.

# 1.22.2 — Tìm/chọn mã quốc gia cho điện thoại

- Mặc định +1, điều khiển tìm theo tên/mã và danh sách cuộn, chọn bằng chuột/bàn phím.
- 36 tests (phone, cart, online core) đạt: chuẩn hóa số VN/US/Italy, số quốc tế khớp mã đã chọn, từ chối mã/số sai, biểu mẫu song ngữ, giá/giỏ/thanh toán và xử lý đơn.
- Playwright/Edge đạt: +1 mặc định, danh sách cuộn, lọc +84 hoặc tên Mỹ, chọn và nhập số, không tràn ngang ở 390/320px, không lỗi JavaScript. Ảnh output/phone-country-desktop.png.
- makemigrations --check --dry-run: không thiếu migration. git diff --check đạt.
- Không gọi dịch vụ tra số, không thực hiện cuộc gọi hoặc thanh toán thật; không sửa số ở đơn cũ.

# 1.22.1 — Giá công bố dưới tên vé

- Playwright/Edge kiểm tra giao diện, giá công bố gạch ngang và không tràn ngang màn hình 390px; không lỗi JavaScript.
- Giá công bố nằm trong cột tên vé; giá online và số lượng ở cột phải.
- Không thay đổi cách tính tiền hoặc dữ liệu. git diff --check đạt.

# 1.22.0 — Thu gọn quản lý website và vé online

- 78 tests apps.online và apps.souvenirs đạt; system check không có lỗi.
- Kiểm thử mới: lưu vé và giá Digital trong nhóm qua admin, giá mặc định ưu tiên kỳ giá cũ, giá công bố/gạch ngang, giá không hợp lệ, vé dừng bán, nhóm sai dịch vụ, giới hạn quyền, migration giữ giá kỳ cũ và chuyển lựa chọn giá giới thiệu, đường đặt vé cũ không bỏ qua giá nhóm mới.
- Playwright/Edge: tab quản lý dịch vụ, trường giá trong nhóm, gạch ngang giá công bố, mobile và không lỗi JavaScript. Ảnh trong output/online-management-service.png, output/online-management-group.png và output/online-published-price-mobile.png.
- Bộ Playwright hiện có: bộ chọn vé, tổng tiền, giỏ hàng, thanh toán ngay, trường khách hàng, 390/320px và lỗi tải giá đều đạt.
- makemigrations --check --dry-run: không thiếu migration. git diff --check đạt.
- Không triển khai lên máy chủ thật hoặc thực hiện thanh toán thật trong kiểm thử.

# 1.21.5 — Soạn bài dịch vụ có ảnh

- Trình soạn trực quan cho body và body_en: định dạng, chèn ảnh, liên kết, xem trước.
- Kiểm tra escaping nội dung cũ, HTML allowlist, chặn thuộc tính thực thi / URL không an toàn, quyền upload, ảnh không hợp lệ và phục vụ ảnh đã mã hóa lại.
- Playwright/Edge: tiêu đề, đồng bộ textarea, xem trước, không tràn ngang ở 390px; ảnh chụp output/service-editor-desktop.png.
- Bộ test apps.online.test_richtext và apps.online.tests: 19 tests.
- Không thay đổi cấu trúc dữ liệu hay tính tiền.

## 1.21.4 — Loại vé xổ xuống theo nhóm khách

- 71 kiểm thử online/Souvenirs đạt: ECO gom Người lớn/Trẻ em/Người cao tuổi; giá và số lượng từng dòng riêng, tổng tiền đúng; không cho khai báo hai lựa chọn đang bán trùng nhóm + nhóm khách.
- Migration nhận diện tên cũ Eco NL / Eco TE / High NCT, giữ nguyên ID/giá và tên gốc; tên chưa rõ không tự đoán. Giỏ/đơn mới hiển thị đủ nhóm loại vé và nhóm khách, đơn cũ giữ snapshot cũ.
- Browser template thật đạt: nhóm mặc định thu gọn, mở/đóng giữ số lượng/tổng, dấu số vé đã chọn trên nhóm, giá nằm phía trên số lượng, desktop/mobile/320px, Thêm vào giỏ và Thanh toán ngay. Hình và giá minh họa chỉ ở database tạm.
- Check Django, model/migration và git diff --check đạt. Có migration online.0010; chưa triển khai trực tiếp Ubuntu.

## 1.21.3 — Header gọn hơn

- Browser template thật trang chính/Souvenirs đạt desktop/mobile/320px, không tràn ngang; hồi quy điều hướng, checkout và Souvenirs đạt. Logo header giảm còn 84px desktop / 64px mobile, footer giữ nguyên. Thời tiết/header và bộ chọn ngôn ngữ tiếp tục hoạt động.
- git diff --check đạt; không có migration mới, chưa triển khai trực tiếp Ubuntu.

## 1.21.2 — Hai đường cong sát chân ô cửa

- Browser template thật desktop/mobile/320px và hồi quy điều hướng/checkout đạt. Quan sát desktop: hai đường cong sát chân ô cửa, chú thích phải nằm phía dưới không chồng nét.
- Cập nhật kiểm tra liên hệ theo footer vì bản chat đã có thêm nút WhatsApp/Zalo riêng. git diff --check đạt. Không có migration mới; chưa triển khai trực tiếp Ubuntu.

## 1.21.1 — Đối tượng Digital cho booking online

- 38 kiểm thử online/cart/báo cáo phương thức đạt: booking thanh toán qua SePay có agent Digital, báo cáo khoản thu hiện Digital và số tiền vẫn đúng, khóa sửa nhãn đối tượng ở booking online.
- Migration dữ liệu được kiểm tra: đổi đúng nhãn của booking salesChannel=online, giữ nguyên tên/email, doanh thu/khoản thu/phiên bản vé và booking thủ công; revision tăng một lần khi có thay đổi, chạy lại không đổi.
- Kiểm tra helper JS báo cáo: online hiện Digital, khách lẻ/đại lý thông thường giữ tên. Migration/model và git diff --check đạt. Chưa triển khai trực tiếp Ubuntu.

## 1.21.0 — Chat dịch vụ theo FAQ, không dùng API trả phí

- 68 kiểm thử online/Souvenirs đạt. Chat: chỉ dịch vụ công khai và FAQ được bật, không lẫn dịch vụ, nhận tiếng Việt không dấu/cụm từ/tiếng Anh, xử lý câu hỏi mơ hồ bằng gợi ý và ưu tiên câu hỏi chọn chính xác.
- Câu hỏi chưa biết/booking riêng/hoàn tiền hướng WhatsApp/Zalo; giá dẫn đến bộ chọn giá thật. Không đọc booking, giá vốn hoặc gửi thư/tin nhắn. Không có mã gọi API AI, không có API key hoặc model trong cấu hình chatbot.
- Kiểm tra CSRF, payload/độ dài, giới hạn tần suất, tắt widget, nội dung HTML chỉ là chuỗi; thử chặn mọi urlopen vẫn trả lời FAQ thành công.
- Browser template thật đạt chọn dịch vụ bắt buộc, gửi đúng dịch vụ/CSRF, nội dung an toàn bằng textContent, nút liên hệ, Enter/Escape, đổi dịch vụ xóa lịch sử hiển thị, 390px/320px không tràn.
- Django check/migration khớp, git diff --check đạt. Migration online.0008 chỉ tạo ServiceFAQ. Dữ liệu kiểm thử độc lập; không gọi AI, không gửi WhatsApp/Zalo hoặc thay dữ liệu thật. Chưa triển khai trực tiếp Ubuntu; cần nhập FAQ thực trước khi trả lời khách.

## 1.20.4 — Hai đường cong dưới phần mở đầu

- Browser template thật desktop/mobile/320px và hồi quy điều hướng/checkout đạt; quan sát desktop có đúng hai nét cong mảnh chạy ngang, không còn nét cong ngắn riêng dưới ô cửa. git diff --check đạt.
- Không có migration mới; chưa triển khai trực tiếp Ubuntu.

## 1.20.3 — Bỏ dải thông điệp trang chủ

- Render template thật bằng database tạm đạt cho Việt/Anh: không còn dải promise, các thẻ dịch vụ vẫn có mặt. git diff --check đạt.
- Không có migration mới; chưa triển khai trực tiếp Ubuntu.

## 1.20.2 — Giá giới thiệu gọn và chọn theo loại vé

- Hai kiểm thử giá giới thiệu đạt: bỏ tên loại vé/ghi chú trên thẻ Việt/Anh, chọn loại 700.000 đ vẫn hiện 700.000 đ dù có loại 300.000 đ; kiểm tra giá không hợp lệ/tương lai giữ nguyên.
- Model/migration khớp, không có migration mới. Chưa triển khai trực tiếp Ubuntu.

## 1.20.1 — Giá giới thiệu trên thẻ dịch vụ

- 29 kiểm thử online/cart đạt; xác minh tự lấy giá thấp nhất, chọn vé mặc định hoặc một lựa chọn thuộc dịch vụ, giá tương lai có thể đặt, ẩn vé ngừng bán/giá hết hạn. Không đổi giá checkout/đơn cũ.
- Browser template thật desktop/mobile/320px và hồi quy điều hướng/checkout đạt. Django check và migration/model khớp.
- Có migration online.0007; chưa cập nhật trực tiếp Ubuntu.

## 1.20.0 — Dịch vụ, giỏ hàng, thanh toán ngay và gửi vé

- 60 kiểm thử online/Souvenirs đạt: giá mặc định và lựa chọn độc lập, dữ liệu giá tại máy chủ, chọn/bỏ mục trong giỏ, giá thay đổi trước checkout, giới hạn số lượng, CSRF, đơn riêng theo phiên, checkout lặp không tạo đơn mới, thanh toán ngay giữ nguyên giỏ khác.
- SePay giỏ nhiều dịch vụ: callback sai tiền không tạo booking, callback đúng tạo các booking và phân bổ khoản thu đúng tổng, callback lặp không tạo thêm booking/thông báo. Báo cáo phương thức thu tiền đúng tổng.
- 32 kiểm thử hồi quy SePay, báo cáo phương thức và bộ vé tại quầy đạt. Các đơn một loại vé trước đây giữ luồng cũ.
- Vé riêng: kiểm tra PDF/PNG/JPEG, quyền tải/đính kèm/gửi, chặn gửi khi chưa thanh toán, gửi một lần và trạng thái chưa rõ cần đối soát; ghi nhận thư bên ngoài có xác nhận/ghi chú. Hai kiểm thử lỗi email và khôi phục trạng thái gửi bị ngắt đạt sau chỉnh sửa cuối; không tự gửi lại.
- Browser template thật đạt: bố cục bài/chọn vé, giá/tổng trực tiếp, Thêm vào giỏ, Thanh toán ngay, biểu tượng số vé, tên/email/SĐT ở checkout, 390px/320px, chặn thao tác khi không tải được giá; hồi quy web chính và Souvenirs đạt.
- Migration/model khớp. Check Django thường đạt. `check --deploy` trên cấu hình development cục bộ vẫn có cảnh báo HTTPS/cookie/DEBUG/khóa mặc định; không thay cấu hình production trong tác vụ này.
- Kiểm thử dùng database/media tạm và email locmem, không gửi thư thật hoặc chuyển tiền thật. Chưa xác minh SMTP, webhook thực hoặc triển khai trực tiếp Ubuntu. Có migration mới online.0006; cần khai báo nội dung, lựa chọn và giá thực trước khi bán.

## 1.19.9 — Ô cửa sổ Hội An

- Browser template thật desktop/mobile/320px và hồi quy Souvenirs đạt. Quan sát ảnh trang chủ: cửa gỗ, tường vàng, đèn lồng, mái phố cổ và chữ Việt/Anh đặt trên web, không có chữ bị lặp trong nền. Phối nền kem ấm, chữ xanh đậm, nút vàng dịu; bỏ nền vuông ngoài ô cửa.
- Ảnh WebP nền trong suốt khoảng 243 KB lưu cùng static; không thay đổi đặt vé, thanh toán hoặc quyền. Không có migration mới; chưa triển khai trực tiếp Ubuntu.

## 1.19.8 — Biểu tượng footer và nút hỗ trợ cố định

- Browser template thật trang chính/Souvenirs đạt desktop/mobile/320px; kiểm tra đường dẫn gọi hotline và neo về đầu trang, không thực hiện cuộc gọi thật.
- Quan sát footer desktop: địa chỉ một dòng và bốn biểu tượng công ty/vị trí/email/điện thoại; giữ song ngữ và liên kết liên hệ.
- Cụm nút position:fixed luôn xuất hiện khi cuộn, điện thoại rung nhẹ; giảm chuyển động theo prefers-reduced-motion. Kiểm tra điều hướng Souvenirs đợi trang tải xong trước khi đo bố cục.
- Không có migration mới; chưa triển khai trực tiếp Ubuntu.

## 1.19.7 — Footer: thông tin công ty dưới slogan

- Browser trang chính và Souvenirs đạt desktop/mobile/320px; thông tin công ty xuất hiện một lần, email/hotline giữ đúng liên kết.
- Tăng chữ nội dung lên 16px, tên công ty 19px và đặt dưới slogan, không còn hàng riêng ở đáy footer. Không có migration mới; chưa cập nhật trực tiếp Ubuntu.

## 1.19.6 — Thông tin công ty ở footer

- Browser template thật desktop/mobile/320px đạt, có liên kết mailto/tel đúng và không tràn ngang; hồi quy Souvenirs đạt.
- Thông tin dùng chung cho hai footer, Việt/Anh theo lựa chọn ngôn ngữ. Không đổi dữ liệu nghiệp vụ, không có migration mới; chưa triển khai trực tiếp Ubuntu.

## 1.19.5 — Logo Sunny chính thức

- Browser template thật kiểm tra ảnh PNG tải đúng, hai vị trí logo, bấm logo header về /discover/, desktop/mobile/320px và hồi quy Souvenirs đạt.
- Giữ ảnh gốc trong suốt, không sửa mẫu vé. Footer Souvenirs có nền sáng sau logo để bảo đảm tương phản. Chưa cập nhật trực tiếp Ubuntu.

## 1.19.4 — Cờ tròn ENG / VN và footer gọn

- Biểu tượng SVG đơn sắc dùng currentColor; giữ nhãn hỗ trợ truy cập và liên kết cũ.

- Browser template thật kiểm tra cờ tròn, nhãn ENG/VN, menu đổi ngôn ngữ ở 320px, desktop/mobile; hồi quy Souvenirs đạt.
- Bỏ Staff login ở footer; giữ nút đăng nhập header. Không có migration mới hoặc thay đổi quyền. Chưa triển khai trực tiếp Ubuntu.

## 1.19.3 — Cờ ngôn ngữ và Google Maps

- 50 kiểm thử online/Souvenirs đạt: mặc định tiếng Anh cả với header tiếng Việt, chọn thủ công và cookie tiếp tục hoạt động; URL Google được hiển thị trên cả hai trang, chặn host giả mạo.
- Browser template thật đạt desktop/mobile/320px, mở bộ chọn cờ và đổi Việt/Anh, biểu tượng Google Maps dưới logo; hồi quy Souvenirs/giỏ hàng/thu tiền/báo cáo đạt.
- Không thao tác thanh toán thật hoặc cập nhật trực tiếp Ubuntu. Có migration 0005 điền Google Maps khi trống.

## 1.19.2 — Footer chỉ có biểu tượng dưới logo

- Kiểm tra backend cấu hình kênh, liên kết hợp lệ và nhãn hỗ trợ truy cập đạt. Không đổi quyền/đường dẫn liên hệ hoặc dữ liệu nghiệp vụ.
- Browser dùng template thật kiểm tra biểu tượng nằm trong cụm thương hiệu footer, không có tên/mũi tên ngoài SVG, liên kết vẫn có accessible name; bố cục desktop/mobile/320px và hồi quy Souvenirs đạt. Chữ Zalo bên trong chính logo SVG là một phần hình logo, không phải nhãn bên cạnh.
- Không có migration mới so với 1.19.1; chưa cập nhật trực tiếp Ubuntu.

## 1.19.1 — Biểu tượng kênh và thời tiết trong header

- 21 kiểm thử online/thời tiết đạt, migration khớp model. Kiểm tra biểu tượng đủ các kênh khi khai báo, LINE không hiển thị mặc định, không đưa số LINE cũ ra website.
- Browser desktop/mobile/320px đạt: biểu tượng Facebook/TikTok/WhatsApp/Zalo, không có LINE, ô thời tiết nằm trong header; popup dự báo mở/đóng bằng click ngoài và Escape, lỗi nguồn có fallback. Hồi quy Souvenirs/giỏ hàng/thu tiền/báo cáo đạt.
- Không tích hợp WeatherAPI hoặc phần trăm mưa theo yêu cầu hủy bổ sung đó. Không gửi tin nhắn/email/thanh toán thật. Chưa thay cấu hình trực tiếp trên Ubuntu.

## 1.19.0 — Việt/Anh, thời tiết và kênh liên hệ

- 54 kiểm thử online/Souvenirs/đăng nhập và thời tiết đạt trước bổ sung số LINE/WhatsApp/Zalo; 21 kiểm thử online/thời tiết đạt sau thay đổi cuối, cùng browser có đầy đủ menu Souvenirs, liên hệ và 320px. Các phiên bản giá/đơn/SePay giữ nguyên khi đổi ngôn ngữ.
- Kiểm tra ngôn ngữ ưu tiên/cookie/query/English mặc định, nội dung Anh/fallback Việt/escape, biểu mẫu và trạng thái đơn, trường quản trị, liên kết chính thức và chặn URL giả mạo. Migration thêm trường/bảng, seed các liên hệ do người dùng cung cấp, không xóa dữ liệu.
- Weather: cache/Expires/304, nguồn cố định Hội An, dữ liệu quá cũ hoặc hỏng, timeout/backoff và fallback không tạo số liệu giả; khách không gửi tọa độ hay truy cập nguồn trực tiếp. Không xác minh nguồn sống bằng Python tại Windows do thiếu chứng chỉ CA; cần kiểm tra HTTPS đi ra từ Ubuntu.
- Browser template thật đạt Việt/Anh, menu và form, trạng thái paid, thời tiết thành công và lỗi, 320/390px không tràn ngang; hồi quy Souvenirs/giỏ hàng/báo cáo đạt. Dữ liệu thời tiết và dịch vụ trong ảnh QA là fixture, không ghi vào business DB. Không gửi email, tin nhắn hoặc chuyển tiền thật.

## 1.18.1 — Liên kết về trang chính

- Backend kiểm tra cả catalog/chi tiết, tiếng Việt/Anh, domain chính dùng đường dẫn tương đối và subdomain riêng dùng PUBLIC_SITE_URL.
- Browser trên template thật kiểm tra bấm liên kết đầu/chân trang về đúng trang giới thiệu Sunny, bố cục 390/320px không tràn ngang và hồi quy giỏ hàng/thu tiền/báo cáo Souvenirs.

## 1.18.0 — Website Sunny và đặt vé online

- 204 kiểm thử backend hồi quy online/legacy/Souvenirs/đăng nhập đạt trước chốt bảo vệ cuối; 38 kiểm tra tập trung sau đó đạt cho online, phí thẻ, quầy, sửa booking và hủy. Có thêm kiểm tra bảo vệ khoản thu online và gửi PDF bằng email backend thử.
- Kiểm tra webhook HMAC, ngân hàng/tài khoản/số tiền/thời gian, trùng giao dịch, giá do server tính, snapshot, request id chống đặt trùng, phiên khách riêng tư, quyền nhận đơn, email qua luồng quầy và giá trùng/kỳ không hợp lệ. Gửi email dùng locmem, không gửi thư thật; QR ở test không chuyển tiền thật.
- Browser trên template thật đạt desktop/mobile/320px, điều hướng dịch vụ → đặt vé, trường email/ngày/số lượng, QR test và tự cập nhật khi paid. Đã xem ảnh render và sửa font dùng bộ chữ tiếng Việt đầy đủ. Hồi quy giao diện quầy và báo cáo chạy đạt.
- Có migration online.0001_initial, không xóa dữ liệu cũ. Không tạo nội dung/vé mẫu trong database thật. Chưa cấu hình DNS/Nginx/HTTPS trên máy chủ, chưa thử ngân hàng/SMTP thật. Thanh toán mới mặc định tắt, cần quản trị khai báo giá/dịch vụ/người phụ trách trước khi mở.

## 1.17.1 — Chọn nhiều phương thức

- 13 kiểm thử báo cáo/thu hàng loạt đạt, bao gồm hợp nhiều phương thức, CSV cùng bộ lọc và khoản thu thủ công quản trị mặc định unknown.
- Browser kiểm tra chọn thẻ + tiền mặt, tổng hợp và CSV, đóng danh sách khi click ngoài, báo cáo Souvenirs và điện thoại đạt. Hồi quy frontend bộ chọn ngày đạt. Không có migration mới.

## 1.17.0 — Thu tiền theo phương thức

- 38 kiểm thử backend đạt: báo cáo thu hỗn hợp/nhiều lần, ngày thu Việt Nam, quyền riêng từng nguồn, dữ liệu cũ thiếu phương thức/ngày/phí, CSV và hồi quy Souvenirs/đăng nhập. Migration khớp model, không có migration mới.
- Browser đạt cho tab báo cáo bán vé, báo cáo Souvenirs, bộ lọc ngày/phương thức, tổng/phí/thực nhận, xuất CSV đúng bộ lọc, chặn khoảng ngày sai và giao diện điện thoại. Hồi quy bán hàng Souvenirs đạt.
- Không ghi thay đổi dữ liệu nghiệp vụ, không thực hiện giao dịch ngân hàng thật hoặc cập nhật trực tiếp Ubuntu.

## 1.16.1 — Chỉnh trang đăng nhập

- 4 kiểm tra backend đăng nhập/CSRF/next và xử lý lỗi đạt; kiểm tra template không có thẻ ảnh/ảnh Hội An và có slogan mới.
- Browser desktop/mobile/320px kiểm tra không tràn ngang, khoảng cách chữ normal, slogan, hiện/ẩn mật khẩu, lỗi/focus và fallback không JS. Nền vẽ bằng CSS, không có ảnh địa điểm.

## 1.16.0 — Đăng nhập Sunny

- 4 kiểm tra backend đạt: biểu mẫu và static, đăng nhập/next, chặn chuyển hướng ngoài miền, lỗi an toàn và CSRF.
- Browser dùng template Django thật kiểm tra desktop/mobile/320px, không tràn ngang, hiện/ẩn mật khẩu, lỗi/focus, trường next và sử dụng khi không có JS. Đã xem ảnh render trên máy tính/điện thoại.
- Không đổi đăng nhập phía máy chủ, tài khoản, phân quyền hoặc dữ liệu nghiệp vụ. Không có migration mới; cần collectstatic. Ảnh Hội An do người dùng cung cấp được dùng nguyên bản.

## 1.15.1 — Hủy booking có thanh toán

- 7 kiểm thử hủy booking đạt: quyền/phạm vi, quản trị mặc định, snapshot và file giữ nguyên, bảo vệ lịch sử phí/mã booking/lần tạo, giữ phí thực tế thành chi phí đúng một lần, đầu vào sai và phiên bản cũ, SePay live cần đối soát hoàn tiền, QR chờ hủy, chặn truy cập booking hủy, quyền xử lý và bảo mật khoản chi nhà cung cấp.
- 180 kiểm tra backend legacy + Souvenirs hồi quy đạt trong lần chạy đầy đủ; kiểm tra bổ sung hủy booking/biểu phí/quy tắc loại vé đạt sau thay đổi cuối. Browser quy trình hủy/hồ sơ hủy và tạo booking đạt. Migration khớp model.
- Không thực hiện giao dịch/hoàn tiền ngân hàng/POS thật; không thay đổi trực tiếp Ubuntu. Booking bị loại khỏi báo cáo hoạt động, giữ bản gốc trong bảng hồ sơ hủy; PDF/QR đã giao không thể thu hồi từ xa.

## 1.15.0 — Quyền sửa/xóa đơn, ngày giờ tạo và SePay Souvenirs

- 23 kiểm thử Souvenirs chính + 5 kiểm thử SePay Souvenirs đạt: quyền riêng, quản trị mặc định, operator full workspace không tự có quyền, phạm vi đơn của nhân viên, xóa có lưu hồ sơ, sửa báo cáo/giá vốn/phí thẻ lịch sử, chống ghi đè và thu tiền trên phiên bản cũ.
- Webhook kiểm tra chữ ký, đúng số tiền/tài khoản/ngân hàng/thời gian, ghi nhận một lần, giao dịch lặp/sai cần đối soát, QR cũ vô hiệu sau sửa/xóa/thu thủ công, quyền xem QR và phiên bản đơn. Live QR VietinBank có tiền tố SEVQR; không thực hiện chuyển tiền thật.
- Kiểm tra browser trên template thật: ngày/giờ Việt Nam dù máy đặt múi giờ Mỹ, nút sửa/xóa, modal sửa và cập nhật báo cáo, QR trong modal và mở màn hình phụ, đồng bộ paid từ endpoint; hồi quy tạo đơn và phí thẻ đạt. Luồng ngân hàng được mô phỏng, chưa kiểm tra giao dịch thật trên Ubuntu.
- Bộ backend legacy + Souvenirs được chạy hồi quy đạt; migration kiểm tra khớp model. Có migration souvenirs.0004, không xóa dữ liệu cũ.

## 1.14.5 — Ngôn ngữ khách tự động

- 17 kiểm thử Souvenirs đạt. Kiểm tra vi-VN/en-US/ngôn ngữ khác, trọng số q, q=0, header thiếu/lỗi, lựa chọn URL/cookie ưu tiên, nhớ lựa chọn khi vào lại, Content-Language và Vary.
- QR 1.14.4 giữ nguyên, không có migration. Ngôn ngữ trình duyệt không được diễn giải thành quốc tịch.

## 1.14.3 — Video giới thiệu ưu tiên

- 16 kiểm thử Souvenirs đạt; video đầu tiên nằm trước ảnh/mô tả, không lặp video; nút Việt/Anh; trang không video giữ bố cục cũ.
- Browser kiểm tra vị trí video trong viewport desktop/mobile; mô phỏng play() cho trường hợp cho phép âm thanh, chặn âm thanh và lỗi tệp; kiểm tra fallback chạy muted và bấm bật tiếng. Không chứng nhận âm thanh thực tế hoặc chính sách của mọi thiết bị; cần kiểm tra video thật trên điện thoại.
- Không thay model/migration. Kiểm tra hồi quy catalog/đơn hàng/phí thẻ/báo cáo bằng template thật.

# Kết quả kiểm thử bản chuyển đổi

## 1.14.0 — Souvenirs và bán hàng tại quầy

- 159 kiểm tra backend đạt, migration khớp model. Quyền nội dung/bán hàng/báo cáo tách riêng; khách chỉ đọc sản phẩm đã công khai, không thấy giá vốn/đơn hàng.
- Template thật kiểm tra desktop/mobile, menu nhân viên, tạo đơn một lần, xác nhận một lần, phí thẻ và doanh thu đồng bộ từ cùng database. QR PNG giải mã đúng URL, ảnh/video ẩn khi ngừng hiển thị, stream hỗ trợ Range.
- Dữ liệu vé cũ không bị chuyển đổi; module mới tắt mặc định. DNS/SSL/Ubuntu chưa thay trực tiếp. Không thực hiện giao dịch hoặc email thật.

## 1.13.0 — Phí thanh toán thẻ bên bán chịu

- 146 kiểm tra backend đạt; kiểm tra bổ sung bảo vệ snapshot/lịch sử và khoản thu bị gửi trùng đạt. Migration khớp model.
- Kiểm tra 10 mức phí theo ảnh, hiệu lực/chồng kỳ, báo phí trước thu, đúng số tiền gross/fee/net, lợi nhuận không trừ hai lần, snapshot bất biến khi đổi biểu phí, sửa thu nhầm và bảo vệ khoản thu/lịch sử phí.
- Playwright kiểm tra nạp mẫu, khóa trường mức phí đã dùng, chọn đủ loại thẻ/nơi phát hành, báo phí lỗi/chặn xác nhận, một lần thu, báo cáo Phí thẻ/Excel, thu đủ và một chi phí tự động trong sổ quỹ. Hồi quy thu tiền thủ công, sửa booking, báo cáo VAT/nhà cung cấp và SePay đạt.
- Cần migration 0014; không áp phí hồi tố cho giao dịch cũ, không chạy POS/ngân hàng/email thật.

## 1.12.7 — Khoảng ngày Tổng quan

- Kiểm tra 6 chỉ tiêu theo ngày booking, một ngày/nhiều ngày, đầu/cuối mốc, giữ lựa chọn qua tab, bỏ giới hạn, không có booking và ngày đảo ngược.
- Không thay công thức/backend/schema hoặc xuất Excel VAT.

## 1.12.6 — Xuất Excel VAT

- Dùng chung bộ lọc ngày/thuế suất và hàm tính tổng giữa báo cáo hiển thị và dữ liệu Excel.
- Kiểm tra trình duyệt loại booking không VAT, mốc ngày lịch sử, thuế suất, tổng cộng, dạng số/tiền/tỷ lệ, Unicode, không xuất khi không có dữ liệu/ngày sai/thiếu thư viện.
- Không thay API/schema/công thức VAT. Dữ liệu xuất được kiểm tra ở đầu vào thư viện XLSX, không gửi email hoặc sửa booking.

## 1.12.5 — Booking lịch sử và điều kiện thời gian

- Playwright đạt: khôi phục tháng 11 cùng khoảng ngày tháng 10, chọn khoảng ngày sau tháng, chọn tháng sau khoảng ngày, tổng hợp đúng booking cũ và xóa bộ lọc về toàn thời gian.
- Không thay dữ liệu/backend/schema; không cần migration.

## 1.12.4 — Tổng tiền trong form booking

- Kiểm tra trình duyệt vị trí dưới VAT/trên ghi chú, số lượng nhân giá bán, giá đại lý tự động, giá 0 và booking đang sửa. Dòng tổng không tự cộng VAT/trừ chi phí.
- Thay đổi giao diện, không thay API/schema/nghiệp vụ lưu booking.
- Tổng hợp theo ngày và tổng cộng lấy đúng danh sách đã lọc; kiểm tra hai ngày, lọc số lượng, kết hợp trạng thái không có kết quả và xóa bộ lọc.

## 1.12.3 — Hủy xác nhận thu thủ công nhầm

- 138 kiểm tra backend đạt, migration khớp model. Playwright đạt luồng hủy xác nhận, quyền/lý do, chọn phương thức, xác nhận thủ công và sửa booking.
- Quyền riêng counter__reopen_payment, mặc định không cấp nhóm. Giữ lịch sử khoản thu trước/sau và lý do, chặn khoản thu SePay/dữ liệu cũ.
- Kiểm tra sửa/xác nhận lại, retry, xung đột, phiên thanh toán cũ, quyền riêng/CSRF và khóa PDF khi chờ thu lại.
- Không thay đổi nội dung vé; migration 0013 chỉ thêm quyền.

## 1.12.2 — Tiền tố VietinBank

- Kiểm tra QR thật bằng phân tích URL, không gọi dịch vụ QR/ngân hàng: des khớp paymentContent và có SEVQR cho VietinBank/ICB/970415; ngân hàng khác không đổi.
- Webhook có tham chiếu ngân hàng và SEVQR, code trống vẫn đối chiếu đúng; gửi trùng không ghi thu lần hai. Màn hình phụ hiển thị toàn bộ nội dung chuyển khoản.
- SePay vẫn tắt mặc định; chưa kích hoạt ngân hàng thật/triển khai Ubuntu.

## 1.12.1 — SePay đã thử, giữ tắt trên bản chính

- 130 kiểm tra backend đạt, migration 0012 khớp model. Trình duyệt kiểm tra hai màn hình, mất mạng/phục hồi, cập nhật thanh toán và các luồng quầy hiện có đạt.
- Người dùng xác nhận thử xong và yêu cầu đưa vào phiên bản chính. Mặc định SEPAY_ENABLED=0; chưa liên kết ngân hàng, chưa thực hiện thanh toán thật.
- Không chuyển dữ liệu test sang production. Xem UPGRADE_1_12_1.md.

## 1.10.13 — Tất cả nhà cung cấp và click ngoài dropdown

- 77 test backend hồi quy đạt; backend và schema không thay đổi.
- Edge headless/Playwright với frontend thật/API giả lập đạt: mặc định tất cả nguồn, chọn riêng và quay về tất cả, kết hợp sản phẩm/loại vé, đổi nguồn bỏ tick, tick nhiều bên nhận bị chặn trước khi gọi API, thanh toán một bên từ chế độ tất cả gửi đúng supplier và sổ quỹ ghi đúng một khoản.
- Kiểm tra click vào tiêu đề không nhận focus hoặc nhãn của dropdown đều đóng được, giữ nguồn đã chọn; danh sách không tự mở lại do label kích hoạt nút. Các regression thu khách hàng hàng loạt, dropdown tích hợp, nhập tay, báo cáo/Excel, picker và bảng Booking đạt.
- Không có migration mới. Chưa nghiệm thu trên web online.

## 1.10.12 — Sản phẩm trong chi tiền vé hàng loạt

- 77 test backend hồi quy đạt; không thay đổi API hoặc schema dữ liệu.
- Edge headless/Playwright với toàn bộ frontend và API giả lập đạt: kết hợp đúng nhà cung cấp/sản phẩm, danh sách loại vé giới hạn theo sản phẩm, chọn Tất cả chỉ trong tập hiển thị; đổi sản phẩm bỏ tick cũ, nhóm Chưa xác định tách riêng; xác nhận có tên sản phẩm và đúng bên nhận, chi đúng một booking và sổ quỹ không cộng trùng.
- Hồi quy báo cáo/Excel, click ngoài/Escape, nguồn giá, đối tác, nhập tay và date picker đạt. Không có migration mới. Chưa nghiệm thu trên web online.

## 1.10.11 — Sản phẩm báo cáo và nhà cung cấp thanh toán

- 77 test Django đạt, gồm các regression thu khách và bốn ca mới cho chi nhà cung cấp: lọc đúng supplierId đã lưu, nguồn ngừng hoạt động vẫn trả được, nhiều loại vé/mức giá, tính phần còn nợ, giữ khoản chi cũ và khoản thu khách; trộn nhà cung cấp/nguồn nhập tay hoặc booking trùng bị chặn toàn bộ; revision cũ bị chặn, gửi lại cùng mã đợt không chi trùng, kiểm tra quyền giá vốn và chi tiền.
- Edge headless/Playwright với toàn bộ frontend và API giả lập: sản phẩm Hội An lọc đúng booking/tổng 300 và Excel cùng tập dữ liệu; nhóm chưa xác định tách riêng và nhớ lựa chọn khi mở lại báo cáo. Nhà cung cấp a chỉ hiển thị các booking a dù có cùng vé Eco ở b; đổi nhà cung cấp bỏ tick; lọc Eco, xác nhận đúng bên nhận và chi đúng 60, sổ quỹ ghi một khoản tương ứng.
- Kiểm tra click ngoài/Escape đóng dropdown loại vé, giữ tìm kiếm/lựa chọn và popup chính; regression thu khách hàng hàng loạt và các test JavaScript trước đó đạt.
- Không có migration mới. Chưa nghiệm thu Ubuntu/proxy online. Các bộ lọc mới trên giao diện nghiệp vụ đầy đủ; màn hình hạn chế vẫn dùng editor riêng.

## 1.10.10 — Thu tiền khách hàng hàng loạt

- 73 test backend đạt, gồm năm ca mới: danh sách đúng định danh, preview không ghi, thu đúng phần còn nợ và giữ khoản cũ, retry cùng mã đợt không thu trùng, mã đợt trùng nội dung khác bị từ chối, chọn nhầm khách/booking trùng/không tồn tại/đã tất toán bị chặn toàn bộ, ngày sai, revision đổi sau preview và kiểm tra quyền.
- Edge headless/Playwright chạy toàn bộ frontend với API giả lập: chọn đúng Nhân, tick hai booking, xem trước 280, thay ghi chú hủy preview, xác nhận lưu một lần, booking khách khác không bị ảnh hưởng; tổng đã thu và sổ quỹ cùng là 300 (gồm 20 đã thu trước đó), không tạo khoản thu tổng bị trùng.
- API dùng transaction/CAS và quyền booking.view + receipt.view + receipt.create. Không có migration mới. Chưa nghiệm thu trực tiếp Ubuntu/online.

## 1.10.9 — Luồng lưu, tiếng Việt và cửa sổ

- 68 test Django đạt. Bổ sung 15 lần lưu liên tiếp qua API cho đối tác, loại vé, nhà cung cấp, chi phí và bảng giá chung; xác nhận dữ liệu chuẩn hóa/revision phản hồi đúng, không cache dữ liệu trạng thái, revision cũ vẫn bị chặn.
- Edge headless/Playwright tải toàn bộ script giao diện thật trên server giả lập: thêm liên tiếp ba đối tác, ba loại vé và ba nhà cung cấp; lưu giá vốn; phục hồi khi lệch revision nhưng trạng thái không đổi; chặn khi trạng thái đã thay bởi phiên khác và giữ form. Đây không phải kết nối server online thực tế.
- Kiểm tra composition tiếng Việt bằng sự kiện trình duyệt: không thay node input, giữ chữ Cáp và tìm cap; Enter trong composition không tự chọn. Tìm giá vốn, chọn đúng vé; kéo popup bằng chuột và mở lại về giữa; liên kết chức năng mở đúng trang và tải lại giữ chức năng.
- Các regression JavaScript hiện có đạt. Không có migration mới. Chưa thử bộ gõ Telex/VNI vật lý trên máy người dùng hoặc reverse proxy online; cần kiểm tra sau cập nhật.

## 1.10.8 — Booking gọn và bộ lọc cột

- Kiểm thử trình duyệt Edge headless bằng Playwright trên fixture cục bộ đạt: lọc số, kết hợp điều kiện, kết quả rỗng, xóa toàn bộ bộ lọc, tìm không dấu, tách Xóa, hàng cao 38px và Thanh toán/Sửa nằm trong vùng rộng 850px; mở form về đầu, reset tìm đối tác khi đổi trang, giữ khi cùng trang, chọn đúng ID trong dropdown tích hợp.
- Script test_ui_1_10_8.cjs cần Playwright và browser tương ứng; dùng BROWSER_CHANNEL=msedge với môi trường Windows đã kiểm tra. Fixture dùng các hàm render/lọc Booking thực tế nhưng không phải nghiệm thu toàn bộ ứng dụng online.
- Các regression JavaScript về đối tác, giá, nhập tay, picker và thông báo lỗi đạt. Backend không thay đổi trong bản này; 67 test đã đạt ở 1.10.7. Không có migration mới.

## 1.10.7 — Giá vốn nhập tay và giao diện Booking

- Toàn bộ 67 test Django đạt, gồm giá nhập tay không cần danh mục nguồn, giá 0 hợp lệ, từ chối giá trống/âm/sai định dạng, kiểm tra quyền, tính lại tổng tiền và bảo vệ nguồn đã chi tiền.
- Node test_booking_updates.cjs đạt: lưu nguồn nhập tay, giá 0/không hợp lệ, nguồn đã thanh toán và tìm không dấu. Các regression test_partners.cjs, test_pricing.cjs, test_frontend.cjs và kiểm tra cú pháp script mới đều đạt.
- Không có migration mới. Chưa nghiệm thu bố cục bằng trình duyệt online hoặc thử trên Ubuntu; cần kiểm tra sau triển khai theo hướng dẫn.

## 1.10.6 — Sao chép giá và sidebar

- Toàn bộ 61 test backend ban đầu của đợt cập nhật đạt; sau bổ sung kiểm tra tên đối tác trùng, chạy lại 10 test của module sao chép đều đạt (tổng 62 ca riêng biệt được kiểm tra trong đợt).
- Kiểm tra preview không ghi, sao chép độc lập, chỉ vé được chọn, giá riêng/kế thừa, bỏ qua trùng/chồng kỳ, gán bảng chung có chủ đích, quyền nguồn/đích và revision.
- Kiểm tra cú pháp copy_prices.js/restricted.js và các regression JavaScript giá/đối tác đạt. Không có migration mới. Sidebar sửa bằng CSS responsive, chưa nghiệm thu hình ảnh trên trình duyệt online.

## 1.10.5 — Loại đối tác

- 52 test backend đạt. Bổ sung phân loại hồ sơ độc lập giá và lịch sử, nhóm mặc định, loại ngừng/không hợp lệ, bảo vệ nhóm có liên kết, kiểm tra quyền quản lý nhóm và phân loại.
- Node test_partners.cjs đạt: lọc hồ sơ, báo cáo/Excel, người nhận Zalo, bổ sung người nhận đúng nhóm và backup danh mục mới. Các kiểm tra JavaScript cũ cũng đạt.
- Migration bổ sung quyền; không yêu cầu reset. Chưa nghiệm thu giao diện trên trình duyệt online.

## 1.10.4 — Thứ tự giá vốn và nhãn mặc định

- 45 test backend đạt; bổ sung kiểm tra quyền sắp xếp, vị trí đầu/cuối, giữ mức mặc định và giá booking khi đổi thứ tự.
- JavaScript kiểm tra thứ tự hiển thị, nhãn ⭐ Mặc định và danh sách chọn giá không đổi đạt; cú pháp pricing.js/restricted.js hợp lệ.
- Migration bổ sung cost_price.reorder. Chưa nghiệm thu GUI trên trình duyệt online.

## 1.10.3 — Xóa loại vé có điều kiện

- 42 test backend đạt; bổ sung xóa vé chưa dùng, chặn vé có tham chiếu, chặn xóa dây chuyền trong cùng payload, dừng giữ lịch sử, lưu dấu đã phát sinh và kiểm tra API tài khoản phân quyền.
- Kiểm tra JavaScript điều kiện sử dụng, các luồng giá/Zalo/backup và cú pháp đạt. Có migration bổ sung quyền xóa; chưa nghiệm thu GUI online.

## 1.10.2 — Nhiều mức giá vốn

- 36 test Django đạt, gồm nhiều giá cùng nhà cung cấp/loại vé/cùng hiệu lực, lấy mặc định hoặc chọn costPriceId cụ thể, chặn chọn sai nguồn/ngày và giữ giá của booking khác.
- JavaScript pricing và cú pháp pricing.js/restricted.js đạt. Không có migration, không yêu cầu xóa dữ liệu. Chờ người dùng test giao diện online sau cập nhật.

## 1.10.1 — Khởi tạo mới

- 33 test Django thành công, gồm xóa nghiệp vụ/media, giữ user/mật khẩu/nhóm, gỡ liên kết đại lý, tăng revision và vô hiệu hóa phiên; chế độ preview không xóa dữ liệu; API ánh xạ đã trả 404.
- Kiểm tra JavaScript về bảng giá/nguồn vé, Zalo, backup và picker đạt; không còn menu/luồng ánh xạ trong frontend đang chạy.
- Không có migration mới; chưa chạy reset trên máy Ubuntu của người dùng, cần chạy lệnh theo UPGRADE_1_10_1.md. Chưa nghiệm thu GUI hoặc production và không coi các phần phân quyền còn thiếu đã hoàn tất.

## Bản test 1.10.0

- 34 kiểm thử Django thành công trên Windows/Python 3.14/SQLite; giữ các regression 1.9.8.1 và bổ sung giá chung/giá riêng, kỳ hiệu lực, hai nguồn cùng giá, ánh xạ và chặn xung đột, bảo toàn booking, chặn API toàn bộ cho tài khoản hạn chế, quyền nhóm/thu hồi, không rò giá vốn/lợi nhuận, chống chèn trường và tự cấp quyền qua nhóm quản trị, server tính giá booking và kiểm tra revision.
- Node: kiểm tra giá bán độc lập nguồn, nguồn bằng giá không bị gộp, ưu tiên giá riêng, giữ lịch sử, khôi phục danh mục mới, kiểm tra link Zalo và picker đều thành công. Các file legacy.js/pricing.js/restricted.js được kiểm tra cú pháp.
- Django check không có lỗi; makemigrations --check không có thay đổi thiếu migration. Giữ đủ 180 khai báo hàm gốc.
- Chưa chạy nghiệm thu GUI trình duyệt, ứng dụng Zalo, Ubuntu/PostgreSQL hoặc proxy online. Không đánh dấu hoàn thành tất cả yêu cầu phân quyền; xem giới hạn UPGRADE_1_10_0.md.

## Bản cập nhật 1.9.8.1

- 14 kiểm thử Django thành công trên Windows/Python 3.14/SQLite, gồm các ca cũ và regression HTTPS origin, logout, tạo user/nhóm quyền/gán permission, chặn origin lạ và thiếu CSRF token.
- Node kiểm tra cú pháp JavaScript thành công; `node test_frontend.cjs` kiểm tra listener picker, fallback và thông báo lỗi thành công.
- `verify_legacy.py`: giữ đủ 180 khai báo hàm gốc (178 tên).
- Chưa kiểm thử trực tiếp trình duyệt, Ubuntu/PostgreSQL hay máy chủ online. Cần nghiệm thu theo UPGRADE_1_9_8_1.md.

Môi trường kiểm tra: Windows, Python 3.14, Django 5.2.18, SQLite.

- Django system check: không có lỗi.
- 8 kiểm thử backend thành công: yêu cầu đăng nhập, lưu/đọc dữ liệu, chặn revision cũ, giới hạn dữ liệu đại lý, chặn đại lý ghi, chặn trường hợp trùng tên đại lý, kiểm tra CSRF, từ chối cấu trúc nhập sai, tải/xóa file và render trang nội bộ.
- Node `--check`: JavaScript hợp lệ về cú pháp.
- Có `verify_legacy.py` để đối chiếu tất cả khai báo hàm JavaScript gốc vẫn còn trong bản tách.

Chưa kiểm thử trên Ubuntu/PostgreSQL/Nginx, chưa kiểm thử giao diện bằng trình duyệt và chưa nghiệm thu toàn bộ nghiệp vụ bằng dữ liệu thực tế. Xem CHECKLIST_TEST.md và các giới hạn trong README.md.
