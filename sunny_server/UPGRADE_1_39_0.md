# 1.39.0 — Thu gọn menu quản lý

- Bỏ module Chăm sóc KH / Zalo, các màn hình chiến dịch/nhắc công nợ thủ công và các hook tương ứng. API nghiệp vụ phân quyền không còn cung cấp tài nguyên chiến dịch Zalo. Các chiến dịch cũ vẫn được giữ trong dữ liệu/bản sao lưu.
- Góc trên bên phải hiển thị tên người đang đăng nhập và tài khoản của phiên làm việc. Menu xổ xuống chứa Quản trị, Dữ liệu & sao lưu, Đăng xuất. Đăng xuất vẫn dùng POST với CSRF.
- Sổ quỹ / Thu chi và Báo cáo nằm trong nhóm xổ xuống Kế toán. Nhóm tự mở khi truy cập trang con, kể cả URL trực tiếp hoặc nút Back/Forward.
- Các liên kết giữ URL thật cho mở tab mới/Ctrl+click. Menu tài khoản đóng bằng Escape hoặc khi bấm ra ngoài, hỗ trợ màn hình hẹp.
- Không có migration mới. Cập nhật code, collectstatic theo config.settings.live, restart sunny-web và Ctrl+Shift+R.
