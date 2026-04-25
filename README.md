# HakyFood - Ứng dụng Quản lý Đặt đồ ăn (Desktop App)

HakyFood là một ứng dụng desktop quản lý đặt đồ ăn được viết bằng Python sử dụng giao diện Tkinter. Ứng dụng cung cấp giao diện trực quan cho khách hàng gọi món và tính năng quản trị cơ bản để theo dõi doanh thu.

## Tính năng nổi bật

### Dành cho Khách hàng:
- **Đăng nhập nhanh chóng**: Chỉ cần nhập Tên và Số điện thoại hợp lệ (Ví dụ: `09...`, `+84...`).
- **Hệ thống ưu đãi & Tích điểm**:
  - Giảm giá 10% tổng hóa đơn cho khách hàng mua lần đầu tiên.
  - Tích luỹ voucher: Mỗi đơn hàng hoàn thành sẽ tích lũy được 1 vé (voucher) cho lần mua sau.
  - Áp dụng giảm giá: Có thể dùng voucher khi thanh toán (mỗi voucher tương ứng giảm 5%).
- **Gợi ý thông minh**: Tự động nhận diện khách hàng cũ và gợi ý đặt lại các món ăn yêu thích dựa trên lịch sử mua hàng.
- **Danh mục món ăn đa dạng**: Menu hiển thị rõ ràng theo từng danh mục (Thịt heo, Thịt gà, Thịt bò, Cơm rang, Mỳ, Đồ ăn vặt, Trà sữa...) hỗ trợ cuộn ngang/dọc dễ nhìn.
- **Tìm kiếm dễ dàng**: Hỗ trợ tìm kiếm món ăn bằng tiếng Việt (nhận diện cả có dấu và không dấu).
- **Quản lý giỏ hàng**: Thêm, điều chỉnh số lượng suất ăn, xem trước hóa đơn và tính tổng tiền chi tiết trước khi thanh toán.

### Dành cho Quản trị viên (Admin):
- Chuyển đổi linh hoạt sang chế độ Quản trị ngay từ màn hình đăng nhập.
- Đăng nhập bảo mật (Tài khoản mặc định: `admin` / Mật khẩu: `12345`).
- **Thống kê tổng quan**: Xem tổng số đơn hàng đã bán, tổng doanh thu và món ăn bán chạy nhất trong hệ thống.
- Nhật ký hoạt động được lưu lại an toàn trong file định dạng `.log`.

## Yêu cầu hệ thống
- **Môi trường**: Python 2.x (Sử dụng thư viện `Tkinter`, `tkMessageBox`).

## Hướng dẫn sử dụng

1. **Mở ứng dụng**:
   Mở Terminal / Command Prompt, di chuyển đến thư mục chứa mã nguồn và chạy lệnh:
   ```bash
   python BookingFoodApp.py
   ```
2. **Vai trò Khách hàng**: 
   - Điền Tên và Số điện thoại tại màn hình chính rồi nhấn "Bắt đầu gọi món".
   - Thêm món vào giỏ, kiểm tra hóa đơn và nhấn "Thanh toán".
3. **Vai trò Admin**:
   - Ở màn hình khởi động, chọn "Chuyển sang quyền quản trị".
   - Đăng nhập bằng tài khoản admin để xem số liệu thống kê doanh thu.

## Cấu trúc dữ liệu
- `BookingFoodApp.py`: Chứa toàn bộ mã nguồn chương trình, giao diện (UI) và logic hệ thống.
- `system.log`: File lưu trữ cơ sở dữ liệu dạng log (tự động tạo khi có phát sinh). Dữ liệu voucher, doanh thu và gợi ý khách hàng đều được đọc/ghi từ file này. Vui lòng không xóa để tránh mất dữ liệu khách hàng.
