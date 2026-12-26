# 1.41.0 — Bán nhiều loại vé cùng dịch vụ tại quầy

## Cách dùng

1. Chọn loại vé đầu tiên (ví dụ Eco người lớn), số lượng và giá bán. Tệp vé gốc đầu tiên nằm ngay cạnh nhóm thông tin này.
2. Bấm **＋ Thêm loại vé cùng dịch vụ**, chọn Eco trẻ em hoặc loại khác của cùng dịch vụ; nhập số lượng, giá bán và tệp vé gốc riêng. Có thể xóa dòng, tối đa 20 loại vé. Mỗi loại chỉ chọn một lần.
3. Email, ghi chú, VAT và phương thức thanh toán áp dụng chung cho cả giao dịch. Tổng tiền là tổng các dòng, máy chủ kiểm tra lại.
4. Tiền mặt/thẻ: đã thu đủ tiền mới bấm Tạo booking. Sau khi nhập các bộ vé, giao diện liệt kê từng booking để Kiểm tra / In / Gửi vé.
5. Chuyển khoản: bấm Tạo QR trước khi nhập file. Một QR cho tổng tiền tất cả loại vé. Số lượng/giá bán được khóa sau khi tạo QR. Chỉ khi SePay xác nhận đủ tiền cả giao dịch mới tiếp tục nhập file và in. Đóng/mở lại trang giữ giao dịch chuyển khoản trong cùng phiên trình duyệt; tệp chưa gửi cần chọn lại.

## Dữ liệu và đối soát

Mỗi loại vé vẫn là một booking riêng, có mã ST riêng, giá vốn, nhà cung cấp, khoản thu và bộ vé riêng. Các booking liên kết bằng mã giao dịch nội bộ, không tạo một booking tổng để tránh cộng doanh thu hai lần. Danh sách Booking của tôi, báo cáo doanh thu, tìm mã vé và in lại hoạt động như trước.

Gửi lại cùng yêu cầu tạo không tạo thêm booking. Nếu một dòng không hợp lệ, toàn bộ giao dịch được hoàn tác. Phí thẻ tính trên tổng giao dịch rồi phân bổ về các booking theo tỷ trọng tiền bán, giữ đúng tổng phí và lịch sử.

QR tổng chỉ ghi nhận khi đủ tiền, đúng tài khoản, đúng thời hạn và tất cả booking không bị đổi/hủy. Nếu một phần đã đổi/hủy, khoản chuyển được đưa vào đối soát, không tự ghi nhận một phần. Khi giao dịch nhiều loại vé còn chờ, không sửa từng booking hoặc xác nhận thủ công từng dòng; dùng QR tổng. Hủy một booking không tự hoàn tiền hoặc vô hiệu QR tại ngân hàng.

Chọn đúng tệp vé của từng loại. Nếu nhập file bị lỗi sau khi booking đã tạo, dùng nút mở booking trong bảng kết quả/danh sách để nhập lại; không tạo lại giao dịch.

## Cập nhật

Không có migration mới. Cập nhật code, chạy collectstatic, restart sunny-web, rồi Ctrl+Shift+R.
