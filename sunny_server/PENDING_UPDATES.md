# Các yêu cầu đã gom vào bản 1.31.0

## 2026-12-03 — Tên công ty ở footer

Đã thực hiện trong bản 1.31.0, chờ cài đặt trên máy chủ:
- Tiếng Việt: **Công Ty TNHH Sunny Go Việt Nam**.
- Tiếng Anh: **Sunny Go Vietnam Company Limited**.
- Áp dụng footer website dùng chung tại `templates/online/company_footer.html`.

Slogan footer đã sửa trong mã nguồn thành **“Tấm lòng địa phương, đến những hành trình đáng nhớ”**, bỏ thẻ ngắt dòng để trình bày gọn trên một hàng. Bản Anh: **“Local heart, journeys worth remembering”**. Đã căn chỉnh cỡ chữ để câu nằm một hàng ở màn hình đủ rộng, tự xuống dòng trên điện thoại để không tràn ngang.

## 2026-12-03 — Thu gọn khối hướng dẫn đặt vé ở trang chủ

Trạng thái: đã thực hiện trong bản 1.31.0, kèm các trang tra cứu đơn, khiếu nại và hỗ trợ khách hàng.

Người dùng yêu cầu lưu cho lần cập nhật sau. Khối “Đặt vé nhẹ nhàng. Tận hưởng trọn vẹn.” cùng ba bước hiện chiếm quá nhiều chiều cao.

- Giảm cỡ tiêu đề, số bước và khoảng cách giữa các thành phần; giảm padding trên/dưới.
- Giữ chữ dễ đọc, giữ đủ ba bước chọn trải nghiệm, thanh toán trực tuyến, nhận vé qua email.
- Ưu tiên bố cục gọn trên điện thoại để khách ít phải cuộn mới tới phần tiếp theo; kiểm tra cả tiếng Việt/Anh và desktop.
- Giữ màu sắc đồng bộ Sunny.

Nội dung bước 02 “Thanh toán trực tuyến” đổi thành: **“Kiểm tra tổng tiền và chọn hình thức thanh toán phù hợp.”**
Bản tiếng Anh tương ứng: **“Check your total and choose a suitable payment method.”**
Thay mô tả cũ chỉ nhắc quét mã chuyển khoản SePay khi thực hiện lần cập nhật này.

Vị trí: `templates/online/home.html`, khối `.story-band.wrap` và `.steps`; CSS hiện có trong `static/css/online.css`.
Ảnh tham chiếu: `C:/Users/itm/AppData/Local/Temp/codex-clipboard-a2e7a447-0bd6-4e75-a5e1-0686f31a79f5.png` (tệp tạm trên máy người dùng).
