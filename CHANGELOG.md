# Nhật ký thay đổi

Phiên bản theo [SemVer](https://semver.org/lang/vi/).

## 0.13.1 - 2026-12-30

### Sửa lỗi

- Ở chế độ chỉ nổi lên khi có chuyển động, đổi cỡ hay kéo khung xong thì khung tụt xuống ngay nếu đã hết giờ. Giờ đếm lại từ đầu sau lần rê, bấm hay kéo cuối cùng.

## 0.13.0 - bản thử

### Mới

- **Chỉ nổi lên trên khi có chuyển động**, bật ở Cài đặt > Kết nối hoặc menu của icon khay. Lúc yên, cửa sổ nằm dưới các cửa sổ khác. Có chuyển động thì nổi lên mà không cướp bàn phím, rồi xuống lại sau 15 giây yên. Mặc định vẫn là luôn ở trên. Dùng được cả khi tắt tự ghi.

## 0.12.0 - 2026-12-29

Sắp xếp lại repo, làm rõ chuyện bảo mật. Cách dùng hằng ngày không đổi.

### An toàn

- Mật khẩu camera được mã hoá bằng Windows. Trước đây nằm dạng đọc được trong `config.json`; bản này tự chuyển ngay lần mở đầu.
- Trang **An toàn** trong Cài đặt: hỏi thử camera như người lạ sẽ hỏi, nhận ra mã in trên tem, mật khẩu yếu, camera nằm ở địa chỉ Internet, thư mục ghi hình bị đồng bộ lên mạng.
- Nút **Xoá dữ liệu trên máy**: xoá mật khẩu, cài đặt và mục khởi động cùng Windows, rồi cho biết video còn ở đâu.
- Lần đầu mở thì hiện Cài đặt, không tự thử kết nối tới `192.168.1.100` nữa.
- `SECURITY.md` nói rõ cách hoạt động, trường hợp xấu, và người trong Wi-Fi làm được gì với camera. Có test giữ các lời hứa.
- `docs/UNINSTALL.md` hướng dẫn gỡ từng bước, tương ứng với từng việc lúc cài, gồm cả các bản cũ.
- Thư viện khoá theo mã băm. Bản phát hành có SHA-256 và chứng nhận nguồn gốc.

### Sửa lỗi

- Mật khẩu camera có `/`, `#` hay `%` trước đây không kết nối được.
- Bật khởi động cùng Windows không có tác dụng trên tài khoản Windows chưa từng có mục khởi động nào.
- Máy chưa có VLC thì hiện lời giải thích và nút tải, thay vì hộp báo lỗi khó hiểu.
- `config.json` hỏng hoặc thiếu khoá không còn làm ứng dụng không mở được.

### Bên trong

- Push lên `main` là GitHub Actions tự build và tự tạo release, không phải đẩy tag hay tải `.exe` lên bằng tay.
- Mã chia thành `core` (không cần Qt hay VLC), `app` và `win`.
- Mô phỏng trọn luồng giao diện với camera giả trong `tools/sim`.
- Dùng `PySide6-Essentials` thay cho `PySide6`, ít thư viện phải tải hơn.
- Bỏ `build_exe.bat` (thay bằng `tools/build.py`) và mã hiệu ứng kính mờ vốn đã tắt.

## Trước đó

- **0.11.0**: ghi trước chuyển động, giữ hình khi camera xoay, ít báo nhầm hơn. **Đã rút lại**, mã nguồn quay về 0.10.0.
- **0.10.0**: giao diện mới, nút chỉ hiện khi rê chuột, Cài đặt chia tab.
- **0.9.0**: tự ghi khi có chuyển động, tên thư mục dễ đọc, tự xoá bản cũ.
- **0.8.0**: một file `.exe`, bỏ bộ cài.
