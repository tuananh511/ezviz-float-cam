# Gỡ và xoá dữ liệu

Mỗi việc đã làm lúc cài có một việc tương ứng lúc gỡ:

| Lúc cài | Lúc gỡ |
|---|---|
| Bật RTSP trên camera | **Tắt RTSP**, bước 1. Quan trọng nhất, vì gỡ ứng dụng không đóng được cửa này |
| Nhập mật khẩu, chỉnh cài đặt | Bước 2, ứng dụng tự xoá |
| Bật khởi động cùng Windows | Bước 2, ứng dụng tự xoá |
| Ứng dụng ghi video | Bước 3, bạn tự xoá, vì có thể còn cần |
| Tải `EzvizFloatCam.exe` | Bước 4 |
| Cài VLC | Bước 4, nếu không dùng việc khác |
| Gán IP cố định cho camera trong router | Để nguyên cũng không sao |
| Đổi mật khẩu camera | Để nguyên, đừng đổi lại mã trên tem |

## 1. Tắt RTSP trên camera

Tắt ở đúng chỗ đã bật trong app EZVIZ:

- Ảnh hồ sơ > Cài đặt > LAN Live View > Bắt đầu quét > chọn camera > bánh răng > Cài đặt máy chủ cục bộ (Local Server Settings) > tắt RTSP.
- Hoặc Cài đặt thiết bị > Tính năng nâng cao > Địa chỉ Platform/RTSP.

Muốn chắc đã tắt: trước khi làm bước 2, vào **Cài đặt > An toàn > Hỏi thử camera**. Phải báo **Không hỏi được camera**.

App EZVIZ vẫn xem camera bình thường sau khi tắt.

## 2. Xoá mật khẩu và cài đặt

**Cài đặt > An toàn > Xoá dữ liệu trên máy > Xoá và thoát.** Ứng dụng xoá mật khẩu camera, mọi cài đặt và mục khởi động cùng Windows, hiện cho bạn biết video nằm ở đâu, rồi thoát.

Ứng dụng không mở được thì làm phần [Gỡ tay](#gỡ-tay).

## 3. Xoá video đã ghi

Mặc định ở `Videos\EzvizFloatCam`, hoặc thư mục bạn đã chọn trong Cài đặt. Từng đổi thư mục thì xem cả thư mục cũ. Xoá xong nhớ dọn **Thùng rác**, và thùng rác của OneDrive hay Dropbox nếu thư mục đó được đồng bộ.

## 4. Xoá chương trình

- **`EzvizFloatCam.exe`**: xoá file, và shortcut bạn tự tạo nếu có. Ứng dụng không có mục trong Settings > Apps.
- **VLC**: Settings > Apps > Installed apps > VLC media player > Uninstall.

## 5. Kiểm tra đã sạch chưa

Dán vào PowerShell. Lệnh này chỉ xem, không xoá gì. Không hiện gì là sạch.

```powershell
Get-Process EzvizFloatCam -ErrorAction SilentlyContinue
Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -Name EzvizFloatCam -ErrorAction SilentlyContinue
Get-Item "$env:APPDATA\EzvizFloatCam" -ErrorAction SilentlyContinue
Get-Item "$env:USERPROFILE\Videos\EzvizFloatCam" -ErrorAction SilentlyContinue
Get-ChildItem "$env:TEMP\_MEI*\assets\app_icon.ico" -ErrorAction SilentlyContinue
```

Dòng cuối tìm thư mục tạm còn sót khi ứng dụng bị tắt đột ngột. Có hiện ra thì xoá thư mục `_MEI...` chứa nó, sau khi đã thoát ứng dụng.

## Gỡ tay

Dùng khi ứng dụng không mở được. Không cần quyền quản trị.

**Xem trước**, để biết `.exe` và video nằm đâu. Phải làm trước khi xoá, vì hai chỗ này được ghi trong chính những thứ sắp xoá:

```powershell
(Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -ErrorAction SilentlyContinue).EzvizFloatCam
(Get-Content "$env:APPDATA\EzvizFloatCam\config.json" -Raw -Encoding UTF8 -ErrorAction SilentlyContinue | ConvertFrom-Json).recording.save_dir
```

Dòng đầu trống nghĩa là chưa bật khởi động cùng Windows. Dòng sau trống nghĩa là video ở `Videos\EzvizFloatCam`.

**Rồi xoá:**

```powershell
Stop-Process -Name EzvizFloatCam -ErrorAction SilentlyContinue
Remove-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run' -Name EzvizFloatCam -ErrorAction SilentlyContinue
Remove-Item "$env:APPDATA\EzvizFloatCam\config.json*" -ErrorAction SilentlyContinue
```

Thư mục `%APPDATA%\EzvizFloatCam` còn lại thì xem bên trong có gì của bạn không rồi xoá. Sau đó làm tiếp các bước 1, 3, 4 và 5.

## Bản cũ

**0.7 cài bằng bộ cài** (`EzvizFloatCam-Setup`): Settings > Apps > Installed apps > EzvizFloatCam > Uninstall. Khi được hỏi có xoá cấu hình không, chọn **Yes** để xoá mật khẩu, trừ khi bạn đang dùng bản mới: hai bản dùng chung cấu hình và mục khởi động cùng Windows, nên sau khi gỡ bản 0.7 hãy mở bản mới và bật lại mục này.

**0.8 đến 0.10**: chưa có nút xoá. Dùng phần [Gỡ tay](#gỡ-tay). Các bản này ghi mật khẩu dạng đọc được, nên nếu từng sao lưu hay đồng bộ `config.json` thì xoá cả bản sao đó, hoặc đổi mật khẩu camera.

**Chạy từ mã nguồn**: thêm việc xoá thư mục repo, trong đó có cả môi trường ảo (`.venv` hoặc `venv`).
