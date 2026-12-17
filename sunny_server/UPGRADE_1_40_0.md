# 1.40.0 — Khuyến mãi quà tặng theo dịch vụ

## Khai báo chương trình

Vào Quản trị → Dịch vụ online → chọn dịch vụ → tab Quà tặng → Khuyến mãi & quà tặng. Có thể mở trực tiếp Quản trị → Khuyến mãi & quà tặng.

Mỗi dịch vụ có một cấu hình chương trình hiện hành, gồm bật/tắt, tên chương trình, số vé tối thiểu do quản trị bắt buộc nhập (không điền sẵn 2), khoảng ngày đặt được áp dụng, địa chỉ quầy/hướng dẫn nhận bằng tiếng Việt và tiếng Anh. Ngày hiệu lực theo ngày đặt, không phải ngày sử dụng vé.

Thêm các loại quà như nón, lồng đèn; tên tiếng Việt/Anh, ảnh tùy chọn, giá trị tham khảo thực tế, thứ tự và trạng thái cho phép chọn. Chương trình đang bật cần ít nhất một quà hoạt động. Quà đã dùng được giữ lịch sử; ngừng bằng checkbox, không xóa dữ liệu đã gắn booking.

Quy tắc: số quà = phần nguyên của tổng vé hợp lệ của cùng dịch vụ trong đơn / số vé tối thiểu. Ví dụ cấu hình 3 vé: 2 vé không có quà; 3 vé có 1 quà; 6 hoặc 7 vé có 2 quà; 9 hoặc 10 vé có 3 quà. Vé của dịch vụ khác không cộng vào ngưỡng. Tất cả loại vé đang bán thuộc cùng dịch vụ được cộng chung. Khách chọn một loại quà, hệ thống nhân số lượng theo quyền lợi; chưa có chức năng chia số quà thành nhiều loại trong cùng dịch vụ.

## Khách đặt vé

Nút có biểu tượng và chữ Chọn quà tặng ngay dưới phần chọn vé. Chưa đủ ngưỡng: mờ và không bấm được. Đủ ngưỡng: sáng màu Sunny và cho chọn quà. Mỗi quà hiển thị giá trị tham khảo gạch ngang, giá 0 đ. Giảm số vé dưới ngưỡng sẽ bỏ lựa chọn quà. Giỏ hàng/checkout tính lại điều kiện từ server, có thể chọn lại hoặc chọn Không nhận quà.

Giá quà không cộng vào tiền vé. Mua ngay và giỏ hàng đều hỗ trợ; nhiều nhóm vé cùng dịch vụ cộng chung, nhưng không cộng các đơn riêng lẻ. Thay đổi chương trình/giá trị quà khi checkout làm token báo giá cũ hết hiệu lực. Lặp lại request đặt đơn không tạo quyền lợi hoặc booking trùng.

Quà, số lượng, giá trị tham khảo và địa điểm nhận được chốt trong booking. Sửa chương trình sau này không làm thay đổi quyền lợi đã lưu. Booking và các email xác nhận/gửi vé đều nêu quà, số lượng, giá 0 đ, mã booking và hướng dẫn nhận tại quầy sau khi thanh toán. Vé điện tử vẫn được gửi qua email.

## Nhân viên giao quà

Cấp quyền online.redeem_gifts — Tra cứu booking và xác nhận giao quà tặng — cho tài khoản/nhóm nhân viên. Giao diện có mục Tra cứu & giao quà. Nhập mã SC-..., kiểm tra tên khách, dịch vụ, loại quà, số lượng và tình trạng đã giao. Chỉ booking đã thanh toán, chưa hủy và không đang cần đối soát mới được giao. Nhân viên xác nhận đã giao đủ số lượng, hệ thống lưu người giao và giờ giao; hai lượt xác nhận không giao thêm hoặc ghi lặp. Không tự giao cho đơn thu tiền mặt còn chờ thu.

Quyền này không tự cấp quyền sửa chương trình hoặc xem dữ liệu quản trị. Có thể cấp nhóm quản trị các quyền giftpromotion/giftchoice tương ứng khi cần. Ảnh quà là ảnh quảng bá công khai; thông tin booking/giao quà yêu cầu đăng nhập và đúng quyền.

Chưa quản lý tồn kho quà hoặc giữ chỗ số lượng quà. Quản trị cần bật/tắt quà theo khả năng cung cấp; quyền lợi đã chốt được giữ nguyên. Chương trình áp dụng cho đơn online qua giỏ hàng/Thanh toán ngay; không tự áp dụng cho booking bán tại quầy hoặc đơn đã tạo trước bản cập nhật.

## Cập nhật máy chủ — bắt buộc migrate

Sao lưu database trước khi cập nhật, sau đó:

```bash
cd /home/sunny-ticket
sudo git pull --ff-only origin main
sudo systemctl stop sunny-web
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py migrate --settings=config.settings.live'
```

Chỉ khi migrate thành công, chạy tiếp:

```bash
sudo bash -c 'set -a; . /etc/sunny-sepay.env; set +a; cd /home/sunny-ticket/sunny_server; .venv/bin/python manage.py collectstatic --noinput --settings=config.settings.live'
sudo systemctl start sunny-web
sudo systemctl status sunny-web --no-pager -l
```

Migration online.0020 tạo các bảng chương trình, quà và lịch sử giao quà; không sửa tiền hoặc booking cũ. Ctrl+Shift+R sau cập nhật. Chưa có chương trình/quà nào tự bật; cần quản trị khai báo trước khi khách thấy nút quà tặng.
