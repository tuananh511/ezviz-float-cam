# Cài, cập nhật, xử lý khi không có hình

Không dùng nữa thì gỡ theo [UNINSTALL.md](UNINSTALL.md), có từng bước ngược lại với trang này.

Cần Windows 10 hoặc 11 bản 64-bit và [VLC](https://www.videolan.org/vlc/) bản 64-bit.

## Chuẩn bị camera

1. **Đổi mật khẩu mặc định.** App EZVIZ: Cài đặt thiết bị > Cài đặt quyền riêng tư > Đổi mật khẩu mã hoá (Change Encryption Password). Mật khẩu này dùng chung cho RTSP. Chưa đổi thì nó là sáu chữ hoa in trên tem camera.
2. **Cập nhật firmware** nếu app báo có bản mới.
3. **Bật RTSP.** Vị trí tuỳ đời máy, và có máy không hỗ trợ:
   - Ảnh hồ sơ > Cài đặt > LAN Live View > Bắt đầu quét > chọn camera > bánh răng > Cài đặt máy chủ cục bộ (Local Server Settings) > bật RTSP.
   - Hoặc Cài đặt thiết bị > Tính năng nâng cao > Địa chỉ Platform/RTSP.
4. **Lấy địa chỉ IP** của camera trong app EZVIZ hoặc trang quản lý router. Nên gán IP cố định cho camera trong router.

Tên trong app EZVIZ có thể khác đôi chút theo phiên bản.

## Cài

1. Tải `EzvizFloatCam.exe` ở [Releases](../../../releases). Để vào một thư mục cố định, ví dụ `C:\Apps`, đừng để ở Downloads nếu muốn bật khởi động cùng Windows.
2. Bấm đúp. Windows SmartScreen có thể cảnh báo vì file chưa ký số: **More info > Run anyway**, nếu bạn tin nguồn tải.
3. Lần đầu, ứng dụng mở luôn Cài đặt. Nhập IP và mật khẩu, giữ tên `admin` và cổng `554`, bấm **Kiểm tra kết nối**, rồi **Lưu**.

Không cần quyền quản trị.

## Cập nhật từ bản cũ

Thoát ứng dụng ở icon khay, chép `EzvizFloatCam.exe` mới đè lên file cũ, mở lại. Cài đặt được giữ nguyên.

Bản 0.7 cài bằng bộ cài: gỡ nó sau khi bản mới đã chạy tốt, theo [UNINSTALL.md](UNINSTALL.md#bản-cũ).

Từ bản 0.10 trở về trước: mật khẩu camera trong `config.json` được mã hoá ngay lần mở đầu. Quay lại bản cũ thì phải nhập lại mật khẩu.

Để `.exe` ở chỗ khác thì vào Cài đặt tắt rồi bật lại **Khởi động cùng Windows**, vì Windows nhớ đường dẫn cũ.

## Không có hình

| Thấy gì | Thử gì |
|---|---|
| Báo máy chưa có VLC dù đã cài | VLC đang là bản 32-bit. Gỡ đi, cài bản 64-bit |
| Kiểm tra kết nối thất bại ngay | Thường là sai mật khẩu. Đó là mật khẩu mã hoá của camera, không phải mật khẩu tài khoản EZVIZ. Chưa từng đổi thì là sáu chữ hoa trên tem |
| Hết thời gian chờ | Máy tính và camera có cùng mạng không. IP camera có đổi không. RTSP có tự tắt sau khi cập nhật firmware không |
| Hỏi thử camera thì được, xem thì không | Đổi luồng xem giữa Nhẹ và Nét. Thử đường dẫn trong VLC: Media > Open Network Stream |
| Rớt hình khi đang ghi | Camera giới hạn số kết nối. Đặt `motion.stream_type` thành `sub`, xem [CONFIG.md](CONFIG.md) |
| Báo không mở được mật khẩu đã lưu | File cấu hình chép từ máy khác, hoặc tài khoản Windows đã bị đặt lại mật khẩu. Nhập lại mật khẩu camera |
