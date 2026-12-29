# EzvizFloatCam

Cửa sổ nhỏ luôn nổi trên màn hình Windows để vừa làm việc vừa trông camera Ezviz, tự ghi hình khi có chuyển động.

*A small always-on-top Windows viewer for Ezviz cameras over RTSP, with manual and motion-triggered recording. Vietnamese UI, no account, no cloud.*

![Cửa sổ nổi đang tự ghi khi có người đi qua](docs/images/tu-ghi.png)

> Ảnh dựng bằng đúng mã của ứng dụng, cảnh là hình vẽ. Trên Windows, phông chữ là Segoe UI.

**Trạng thái: 0.12.0, chưa thử với camera thật trên Windows thật.** Đã qua test tự động. Xem [PROGRESS.md](PROGRESS.md).

## Đọc trước khi dùng

Đây là công cụ cá nhân, viết phần lớn bằng AI, chia sẻ miễn phí và **không bảo hành**.

- Hình đi **thẳng từ camera về máy bạn** trong mạng nhà. Ứng dụng không có máy chủ, không gửi gì ra Internet.
- Mật khẩu camera được mã hoá bằng Windows rồi cất trên máy bạn.
- **Hình đi trong mạng nhà không được mã hoá.** Camera Ezviz phát RTSP như vậy, ứng dụng không sửa được. Ai đã vào được Wi-Fi nhà bạn thì có cách xem trộm.
- Bật RTSP là mở thêm một cửa vào camera. Không dùng ứng dụng nữa thì tắt RTSP đi.

**Lộ mật khẩu Wi-Fi có phải là lộ camera không, và từng trường hợp xấu: [SECURITY.md](SECURITY.md).** Đọc trước khi bật RTSP.

## Có gì

| | |
|---|---|
| Xem | Cửa sổ nổi không viền, kéo thả, đổi cỡ. Tự nối lại khi mất hình. Nút chỉ hiện khi rê chuột |
| Ghi tay | Nút REC, bản nét, chia đoạn 5 phút. Không bao giờ bị tự xoá |
| Tự ghi | Khi có chuyển động, ba mức nhạy. Bản tự ghi cũ nhất bị **xoá vĩnh viễn** khi thư mục vượt 20 GB, chỉnh hoặc tắt được |
| An toàn | Hỏi thử camera như người lạ sẽ hỏi, nhận ra mật khẩu yếu, xoá dữ liệu trên máy |

<img src="docs/images/cua-so.png" width="380" alt="Cửa sổ khi rê chuột"> <img src="docs/images/an-toan.png" width="380" alt="Trang An toàn chỉ ra hai điều cần sửa">

## Cài đặt

1. Cài [VLC](https://www.videolan.org/vlc/) bản 64-bit. Ứng dụng dùng VLC để giải mã hình.
2. Bật RTSP cho camera và đổi mật khẩu mặc định, theo [docs/INSTALL.md](docs/INSTALL.md#chuẩn-bị-camera).
3. Tải `EzvizFloatCam.exe` ở [Releases](../../releases) (bản ghi **Pre-release** là bản chưa thử kỹ), để vào thư mục cố định, bấm đúp để mở.
4. Nhập IP và mật khẩu camera, bấm **Kiểm tra kết nối**, rồi **Lưu**.
5. Mở lại **Cài đặt > An toàn**, bấm **Hỏi thử camera**.

Icon ở khay hệ thống dùng để ẩn hiện, mở Cài đặt và thoát.

**Windows cảnh báo, cập nhật từ bản cũ, không có hình: [docs/INSTALL.md](docs/INSTALL.md).**

## Gỡ và xoá dữ liệu

1. **Tắt RTSP trên camera**, ở đúng chỗ đã bật.
2. **Cài đặt > An toàn > Xoá dữ liệu trên máy**: xoá mật khẩu, cài đặt và mục khởi động cùng Windows.
3. Xoá video đã ghi, file `EzvizFloatCam.exe`, và VLC nếu không dùng việc khác.

**Từng bước, gỡ tay khi ứng dụng không mở được, gỡ bản cũ, cách kiểm tra đã sạch: [docs/UNINSTALL.md](docs/UNINSTALL.md).**

## Build

Cần Python 3.12.

```sh
pip install --require-hashes -r requirements-lock.txt
python src/main.py                      # chạy từ mã nguồn, cần VLC
python -m pytest -q
python tools/sim/render.py sim-out      # chạy giao diện với camera giả, chụp ảnh
python tools/build.py                   # trên Windows: ra dist/EzvizFloatCam.exe
```

Test và mô phỏng không cần VLC hay camera.

## Phát triển tiếp

Bắt đầu từ [AGENTS.md](AGENTS.md): dùng được cho cả người mới lẫn AI ở phiên làm việc khác.

| Tài liệu | Trả lời câu hỏi |
|---|---|
| [PROGRESS.md](PROGRESS.md) | Đang ở đâu, còn gì chưa kiểm chứng, làm gì tiếp |
| [SECURITY.md](SECURITY.md) | Ứng dụng hoạt động ra sao, chuyện xấu nào có thể xảy ra, xử lý thế nào |
| [docs/INSTALL.md](docs/INSTALL.md) | Chuẩn bị camera, cài, cập nhật, xử lý khi không có hình |
| [docs/UNINSTALL.md](docs/UNINSTALL.md) | Gỡ sạch từng bước, gỡ tay, gỡ bản cũ |
| [docs/RECORDING.md](docs/RECORDING.md) | Ghi ở đâu, khi nào tự ghi, khi nào tự xoá |
| [docs/CONFIG.md](docs/CONFIG.md) | Từng khoá trong `config.json` |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Mã chia thế nào và vì sao |
| [docs/TESTING_WINDOWS.md](docs/TESTING_WINDOWS.md) | Các bước thử trên máy thật |
| [docs/RELEASING.md](docs/RELEASING.md) | Phát hành tự động khi push lên `main` |

## Giấy phép

[MIT](LICENSE). File `.exe` kèm Qt và PySide6 theo LGPL-3.0, python-vlc theo LGPL-2.1. VLC cài riêng, theo giấy phép của VideoLAN. Dự án không liên quan tới EZVIZ.
