# 1.37.1 — Tạo QR trước khi nhập vé

Chọn loại vé, số lượng, giá và phương thức chuyển khoản: nút Tạo QR thanh toán hiện ngay dưới phương thức. Không cần chọn file vé gốc lúc tạo QR. Server tạo booking chờ và QR, không ghi nhận tiền. Có thể mở QR để khách quét hoặc hiển thị lên màn hình khách như trước.

Sau xác nhận hợp lệ từ SePay, đóng cửa sổ QR, chọn vé gốc rồi bấm Tạo và in vé. Hệ thống dùng lại booking đã tạo, kiểm tra trạng thái thanh toán từ server lần nữa; không tạo booking hay khoản thu thứ hai. Loại vé, giá, số lượng và các thông tin đã lưu bị khóa theo booking QR. Có thể tìm booking để sửa theo quyền hiện có khi cần đối soát.

Mã booking đang thao tác được nhớ trong session trình duyệt, phục hồi bằng API có xác thực sau tải lại trang. Không lưu file vé/mật khẩu trong sessionStorage. Nếu đổi máy có thể tìm booking trong danh sách để tiếp tục. Tiền mặt và thẻ giữ quy trình hiện tại.

Cập nhật: git pull, collectstatic --noinput --settings=config.settings.live, restart sunny-web, Ctrl+Shift+R. Không có migration mới.
