# 1.24.0 — Lịch dịch vụ và giao diện quản trị Sunny

## Giao diện quản trị theo Sunny

Django Admin dùng logo Sunny và nền kem, xanh đậm, vàng giống sunnygovn.com. Trang tổng quan chia thành các thẻ chức năng; thanh điều hướng có lối vào dịch vụ, xử lý đơn và bán vé. Các biểu mẫu, bảng dữ liệu, nút lưu/xóa và trang đăng nhập quản trị được định dạng đồng bộ; hỗ trợ điện thoại và chế độ tối.

Bấm logo để mở trang chủ Sunny; bấm Sunny Admin/Tổng quan để về trang quản trị. Các quyền truy cập, dữ liệu và thao tác Django vẫn theo cấu hình hiện có.

## Khai báo trong từng dịch vụ

Vào **Website & vé online → Dịch vụ online → chọn dịch vụ → Lịch hoạt động**.

1. **Hoạt động từ ngày / Hoạt động đến ngày**: giới hạn ngày sử dụng, bao gồm cả ngày đầu và ngày cuối. Có thể để trống một hoặc cả hai nếu không giới hạn phía đó.
2. **Các khoảng ngày ngừng phục vụ**: thêm ngày nghỉ từ/đến, lý do nội bộ và tick **Đang khóa**. Nghỉ một ngày thì hai ngày giống nhau. Có thể khai báo nhiều khoảng, kể cả chồng nhau; ngày nghỉ được ưu tiên khóa dù nằm trong thời gian hoạt động.
3. **Lưu**. Bỏ tick Đang khóa hoặc xóa khoảng nghỉ sẽ mở lại các ngày đó nếu vẫn trong thời gian hoạt động.

Ví dụ minh họa: dịch vụ hoạt động 01/01–31/12 nhưng khóa 05/02–09/02. Đây là ngày do quản trị lựa chọn, không phải lịch nghỉ chính thức được hệ thống tự xác định.

Lịch áp dụng cho toàn bộ các nhóm và lựa chọn vé của dịch vụ online. Quyền quản lý lịch dùng quyền thêm/sửa dịch vụ hiện có; superuser có sẵn quyền.

## Trang khách và kiểm tra máy chủ

- Lịch chọn ngày Việt/Anh hiển thị ngày nghỉ/ngoài khoảng hoạt động màu xám và không chọn được.
- Ngày ban đầu là ngày mở đầu tiên trong phạm vi cho phép. Nếu không có ngày phù hợp thì không mở chọn vé/thanh toán.
- Vẫn giữ giới hạn đặt trước trong 365 ngày như trước; có thể khai báo lịch hoạt động dài hơn, nhưng khách chưa đặt vượt cửa sổ này.
- Kiểm tra ngày sử dụng khi lấy giá, thêm giỏ, tính lại giỏ/thanh toán, tạo QR hoặc yêu cầu tiền mặt. Sửa dữ liệu gửi lên không bỏ qua kiểm tra phía máy chủ.
- Giá giới thiệu chỉ lấy từ ngày còn hoạt động, có giá và giá vốn hợp lệ; hết lịch thì không hiện giá của ngày đã khóa.
- Lý do nội bộ không được gửi ra JSON lịch/ngày nghỉ ở trang khách.

## Đơn đã tạo trước khi khóa

Không tự xóa/hủy đơn, đổi ngày, xóa khoản thu hoặc tự hoàn tiền. Đơn bị ảnh hưởng có cảnh báo trong danh sách xử lý, chi tiết đơn và trang khách. Nhân viên liên hệ khách để thống nhất phương án.

Đơn chưa thanh toán không được tạo thêm QR hoặc yêu cầu mới cho ngày đã khóa. Với QR đã phát hành, hệ thống ẩn QR trên trang đơn khi lịch thay đổi; một ảnh QR khách đã lưu vẫn có thể nhận chuyển khoản. Nếu có giao dịch thực tế hợp lệ tới sau khi khóa, hệ thống vẫn ghi nhận tiền và đánh dấu cần xử lý lịch, không làm mất giao dịch. Việc giao/gửi vé và xử lý đổi ngày/hoàn tiền vẫn do nhân viên thực hiện sau đối soát.

Polling trạng thái trang đơn nhận biết lịch bị khóa để tải lại thông báo. Đơn đã hủy không bị đưa thêm vào danh sách cảnh báo lịch.

## Cập nhật máy chủ

Sao lưu dữ liệu và media. Dừng ứng dụng bằng Ctrl+C trong đúng terminal đang chạy, rồi:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
cd sunny_server
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate'
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py check'
sudo .venv/bin/python manage.py collectstatic --noinput
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; exec .venv/bin/python manage.py runserver 0.0.0.0:8000'
```

Migration **online.0014_service_operating_calendar** thêm mốc ngày và bảng nghỉ. Dịch vụ hiện có mặc định chưa giới hạn và chưa có ngày nghỉ; không tự khóa ngày hay sửa đơn cũ. Giữ cửa sổ ứng dụng mở; Ctrl+F5 ở trang quản trị và trang khách sau cập nhật.
