# Thử trên Windows

Cần một camera Ezviz thật. **Đừng chụp ảnh có hình trong nhà để báo lỗi.**

## Cập nhật từ 0.10

1. Mở `%APPDATA%\EzvizFloatCam\config.json` bằng Notepad: thấy mật khẩu camera. Đóng Notepad.
2. Thoát bản cũ, chép `.exe` mới đè lên, mở. Phải có hình ngay, không hỏi lại gì.
3. Mở lại `config.json`: `password` phải rỗng, chỉ còn `password_dpapi`.
4. Khởi động lại máy. Vẫn có hình.

## Lần đầu mở

1. Đổi tên thư mục `%APPDATA%\EzvizFloatCam` rồi mở ứng dụng. Cài đặt phải tự hiện ra.
2. Nhập sai mật khẩu, **Kiểm tra kết nối** phải báo lỗi. Nhập đúng thì báo thành công.
3. Đổi mật khẩu camera trong app EZVIZ sang loại dài có cả `/` hoặc `#`, nếu app cho phép. Nhập vào, phải có hình.

## An toàn

1. **Hỏi thử camera**: ghi lại nó trả lời gì, và đời máy, phiên bản firmware. Đây là điều chưa ai biết với camera Ezviz thật.
2. Nhập `ABCDEF` vào ô mật khẩu rồi sang trang An toàn: phải báo mã trên tem.
3. Tắt RTSP trong app EZVIZ rồi hỏi lại: phải báo không hỏi được.

## Xem và ghi

1. Kéo, đổi cỡ, rê chuột, tắt tiếng, ẩn và hiện từ khay.
2. Rút dây mạng một phút rồi cắm lại: tự có hình.
3. Đi qua trước camera: có viền cam, có thư mục `_TuDong`, video mở được.
4. Bấm REC khi đang tự ghi: hai thư mục riêng, không cái nào hỏng.
5. Đang ghi thì tắt ứng dụng bằng Task Manager, mở lại: có thông báo khôi phục.
6. Thử ở tỉ lệ màn hình 125% và 150%, xem trang An toàn có bị cắt chữ không.

## Gỡ

1. Bật khởi động cùng Windows, rồi làm đúng từng bước trong [UNINSTALL.md](UNINSTALL.md). Thông báo sau khi xoá phải chỉ đúng thư mục video.
2. Chạy phần kiểm tra ở bước 5: không được còn gì.
3. Cài lại, rồi thử phần **Gỡ tay** một lần, xem lệnh nào sai.

Khi báo lỗi, gửi phiên bản Windows, VLC, ứng dụng, và đời camera. **Đừng gửi `config.json`.**
