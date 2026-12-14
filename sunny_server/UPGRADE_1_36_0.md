# 1.36.0 — Báo cáo doanh thu cá nhân tại quầy

Cấp cho nhân viên quyền legacy.counter__view và legacy.counter__view_own_revenue trong Quản trị → Người sử dụng (hoặc nhóm). Không cần cấp receipt__view, booking__view hoặc counter__report_all.

Nhân viên mở Bán vé tại quầy → Doanh thu của tôi. Mặc định xem hôm nay, có thể chọn khoảng ngày, một/nhiều phương thức và xuất CSV mở Excel. Báo cáo theo khoản tiền thực thu và ngày ghi nhận khoản thu; không phải tổng giá trị booking chưa thu tiền. Booking đã hủy không tính. Phí thẻ và thực nhận dựa trên phí đã lưu.

Máy chủ luôn giới hạn theo counterSellerId của tài khoản đăng nhập cho cả JSON và CSV; không dùng tên nhân viên để phân quyền. Báo cáo toàn hệ thống giữ quyền riêng như trước.

Cập nhật: sao lưu database, git pull, migrate --settings=config.settings.live, collectstatic --noinput --settings=config.settings.live, restart sunny-web. Đăng nhập lại sau khi cấp quyền và tải lại trang.
