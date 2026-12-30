# Tiến độ

Cập nhật: 2026-12-30. Phiên bản: 0.13.0. Nền tảng: Windows 10 và 11, 64-bit.

## Tình trạng một câu

0.12.0 đã phát hành chính thức. 0.13.0 thêm chế độ chỉ nổi lên khi có chuyển động, qua test tự động. **Bước tiếp theo là thử chế độ này trên Windows với camera thật** theo `docs/TESTING_WINDOWS.md`, rồi mới đổi `bản thử` thành ngày trong `CHANGELOG.md`.

## Đã kiểm chứng

| Điều | Bằng cách nào |
|---|---|
| Ghi hình, chia đoạn, khôi phục, tự xoá không đổi so với 0.10.0 | 368 test cũ vẫn đạt sau khi chuyển chỗ. Chỉ sửa đường dẫn import, và cho một test hiệu ứng chờ lâu hơn trên máy chậm |
| Mã hoá mật khẩu, chuyển từ file của bản cũ, file chép từ máy khác, xoá dữ liệu | `tests/`, trên Linux với mã hoá giả và trong Wine 9 với DPAPI **của Wine** |
| Trọn luồng giao diện: lần đầu mở, An toàn, xem, tự ghi, ghi tay, mất hình rồi có lại, xoá dữ liệu | `tools/sim/render.py` trên Linux và trong Wine 9, với VLC giả và camera giả |
| Hỏi thử camera phân biệt đúng: không khoá, khoá kiểu Digest, khoá kiểu Basic | Máy chủ RTSP thật (MediaMTX 1.9.3), **không phải camera Ezviz** |
| Địa chỉ có mật khẩu chứa ký tự đặc biệt đăng nhập được | ffmpeg với MediaMTX. Với VLC thì mới đọc mã nguồn 3.0.20: nó giải mã phần trăm và bỏ mật khẩu khỏi yêu cầu gửi đi |
| Build ra `.exe` 37 MB, tự kiểm tra đạt, máy không có VLC thì báo rõ | Wine 9, **không phải Windows thật** |
| Test, mô phỏng giao diện, build `.exe`, mã hoá mật khẩu bằng DPAPI thật | GitHub Actions trên Windows Server 2025, lần chạy đầu ngày 2026-12-29. Lần đó hỏng ở bước khởi động cùng Windows vì khoá `Run` chưa có, đã sửa |
| Luật tự phát hành: tạo mới, để yên, chuyển thành chính thức, dừng khi mất mạng hay sai CHANGELOG | Chạy đúng đoạn lệnh trong workflow với `gh` **giả**, và `tests/test_release_info.py` |
| Tự tạo release dạng Pre-release | GitHub, v0.12.0: tag đúng commit, SHA-256 khớp |
| Nổi lên khi có chuyển động, không cướp bàn phím, tự xuống, chờ khi đang dùng, tắt tự ghi vẫn chạy | `tests/test_on_top.py` và `tools/sim/render.py`, với cửa sổ Windows thật trong Wine 9, **không phải Windows thật** |
| Các lời hứa về an toàn: một file duy nhất tự mở kết nối, không cổng, không quét, không in mật khẩu | `tests/test_security.py`. Do chính tác giả viết, **không phải kiểm định độc lập** |

## Chưa kiểm chứng

- [ ] **Bản này với camera Ezviz thật và VLC thật.** Phần nối VLC không đổi so với 0.10.0, trừ cách viết mật khẩu trong địa chỉ.
- [ ] Camera Ezviz thật trả lời câu hỏi không mật khẩu thế nào. Có thể khác nhau theo đời máy và firmware.
- [ ] Đổi mật khẩu mã hoá trong app EZVIZ có đổi luôn mật khẩu RTSP không. Trang hỗ trợ của EZVIZ nói có.
- [ ] Mật khẩu EZVIZ cho phép dài bao nhiêu, dùng ký tự gì.
- [ ] Tên mục tiếng Việt trong app EZVIZ. Tài liệu đang dịch từ bản tiếng Anh.
- [ ] Cập nhật từ 0.10.0 trên máy đang dùng: giữ cài đặt, mã hoá mật khẩu bằng DPAPI thật.
- [ ] Chế độ nổi theo chuyển động trên Windows thật: khi đang gõ, khi xem toàn màn hình, khi có hai màn hình.
- [ ] Phần mềm diệt virus phản ứng thế nào với `.exe` chưa ký.
- [ ] Màn hình tỉ lệ 125%, 150%.

## Hạn chế đã biết

- Hình đi trong mạng nhà không được mã hoá, do camera. Người trong Wi-Fi làm được gì: xem `SECURITY.md`.
- File video không được mã hoá.
- Mã độc chạy bằng tài khoản Windows của người dùng giải mã được mật khẩu camera. DPAPI không chặn được việc này.
- Tự ghi bắt đầu chậm vài giây, chưa có phần ghi trước chuyển động.
- Mỗi lần chỉ một camera.
- Chú thích trong `app/recorder.py` và `core/recording/` còn dài và nhắc nhiều tới "Task" của các đợt làm cũ. Mã thì ổn, chưa viết lại vì rủi ro lớn hơn lợi ích.

## Việc tiếp theo, theo thứ tự

1. **Thử trên Windows với camera thật**, sửa những gì vỡ, đánh dấu danh sách trên.
2. Bật quét bí mật (secret scanning) và chặn push có bí mật trong phần cài đặt repo trên GitHub.
3. Ẩn cửa sổ camera khỏi chia sẻ màn hình bằng `SetWindowDisplayAffinity`. Phải thử trên Windows thật vì cửa sổ này trong suốt.
4. Tự tắt luồng khi khoá máy, để bớt thời gian hình chạy trong mạng.
5. Xem lại vì sao 0.11.0 bị rút, rồi mới làm lại phần ghi trước chuyển động.

## Quyết định đã chốt

| Quyết định | Vì sao |
|---|---|
| Nói thẳng là hình không được mã hoá, cả trong ứng dụng | Ứng dụng không sửa được điều đó. Để người dùng tưởng đã kín thì hại hơn |
| Tài liệu nói rõ rủi ro mạng, không hướng dẫn cấu hình router (mạng khách, VLAN, VPN) | Chủ repo đánh giá là không khả quan. Đừng thêm lại |
| Không làm máy trung gian mã hoá hình | Cần thêm một máy cắm dây vào camera, quá nặng cho một công cụ cá nhân |
| Trang An toàn không thử mật khẩu và không quét mạng | Thử hay quét thì biết thêm được, nhưng cũng biến ứng dụng thành công cụ cho kẻ xấu |
| Mã hoá không được thì bỏ mật khẩu | Hỏi lại một lần phiền ít hơn là để lộ |
| Để `password` rỗng trong file thay vì bỏ khoá | Bản 0.10 đòi phải có khoá này, nhờ vậy quay lại bản cũ vẫn mở được |
| Giữ tên `EzvizFloatCam`, thư mục cấu hình và khoá Run | Người đang dùng chỉ cần chép đè `.exe` |
| Hết chuyển động thì xuống dưới cùng, không phải chỉ thôi ghim | Chỉ thôi ghim thì cửa sổ vẫn che việc đang làm cho tới khi bấm vào cửa sổ khác |
| Mặc định vẫn là luôn ở trên | Người đang dùng cập nhật lên không thấy gì khác |
| Push lên `main` là tự phát hành, mặc định là bản thử | Bớt việc tay. Nhãn Pre-release giữ cho người dùng không nhận nhầm bản chưa ai thử với camera |
| Chuyển bản thử thành chính thức thì giữ nguyên `.exe` | Phải đúng là file đã được thử |
| Không tự cài như Todo Kit | Đang là một file chạy được ở đâu cũng được, không có lịch nào phải trỏ tới |
| Số phiên bản nhảy lên 0.12.0 | 0.11.0 đã dùng rồi rút lại |
| Giữ `pytest` | 368 test đã viết bằng nó |
