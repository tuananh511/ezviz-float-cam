# Hướng dẫn cho người (hoặc AI) tiếp quản repo

Đọc theo thứ tự: file này, `PROGRESS.md`, `docs/ARCHITECTURE.md`. Ba file là đủ để bắt đầu; các tài liệu khác mở khi cần.

## Dự án là gì

Ứng dụng Windows (Python, PySide6, libVLC) hiện camera Ezviz trong một cửa sổ nhỏ luôn nổi. Mục tiêu, theo thứ tự:

1. Vừa làm việc vừa trông được camera, mất mạng thì tự nối lại.
2. Ghi tay và tự ghi khi có chuyển động, máy tắt đột ngột vẫn còn video.
3. Người dùng yên tâm: hiểu ứng dụng làm gì với camera, chuyện xấu nào có thể xảy ra và chặn thế nào.
4. Mọi thao tác thường gặp làm được bằng giao diện.
5. Repo công khai, ai clone về cũng làm tiếp được mà không cần hỏi lại.

Đây là công cụ cá nhân, không phải sản phẩm thương mại: ưu tiên đơn giản và nói thật hơn là làm cho đủ quy trình.

## Kiểm tra trước khi sửa

```sh
pip install --require-hashes -r requirements-lock.txt
python -m pytest -q                          # phải đạt hết
python tools/sim/render.py sim-out           # phải "Đạt hết"
python tools/build.py                        # trên Windows, phải "đạt hết"
```

Hai lệnh giữa chạy được trên mọi hệ điều hành, không cần VLC hay camera. Không có Windows thì đẩy lên GitHub, Action chạy đủ cả ba. Muốn thử RTSP gần thật thì dùng [MediaMTX](https://github.com/bluenviron/mediamtx) làm camera.

## Nguyên tắc bắt buộc

- **Không bao giờ đưa hình từ camera thật vào repo**, kể cả ảnh debug, kể cả tạm. Đã push rồi thì xoá file không xoá được lịch sử. Ảnh trong tài liệu chỉ lấy từ `tools/sim`. `.gitignore` chặn `*.mkv` và `debug_*.png`, nhưng hãy tự nhìn `git status` trước khi commit.
- **Mật khẩu camera không bao giờ nằm trên đĩa ở dạng đọc được**, không vào nhật ký, thông báo lỗi hay test.
- **Những gì `SECURITY.md` hứa phải luôn đúng.** `tests/test_security.py` giữ các lời hứa đó: test đỏ thì sửa mã, không sửa test cho qua. Đổi lời hứa thì phải đổi cả hai và ghi vào `CHANGELOG.md`.
- **Chỉ nói chuyện với đúng camera người dùng đã nhập.** Không quét mạng, không thử mật khẩu, không thống kê, không tự kiểm tra cập nhật, không mở cổng.
- **Không nói "an toàn" khi không chắc.** Trang An toàn chỉ nói điều nó kiểm được, và luôn nhắc rằng hình không được mã hoá.
- **Tự xoá chỉ đụng bản tự ghi**, và chỉ những file ứng dụng đã tạo. Bản ghi tay là của người dùng.
- **Không cần quyền quản trị.** Chỉ ghi vào `%APPDATA%\EzvizFloatCam`, thư mục ghi hình và khoá Run của `HKCU`. Tạo thêm chỗ mới thì phải thêm vào phần xoá dữ liệu và `docs/UNINSTALL.md`.
- `src/floatcam/core` không import Qt hay VLC, để test chạy được ở mọi máy.
- Việc phải chờ mạng không được chạy trên luồng giao diện.

## Việc thường gặp

| Muốn | Làm |
|---|---|
| Thêm một tuỳ chọn | `DEFAULTS` trong `core/config.py`, hàng mới trong `app/settings_dialog.py`, áp dụng ở `app/tray.py`, `docs/CONFIG.md`, test |
| Thêm một kiểm tra an toàn | `core/safety.py`, test với `tools/sim/fake_camera.py` |
| Chỉnh độ nhạy, luật bắt đầu và dừng ghi | `core/motion.py` |
| Đổi luật tự xoá | `core/recording/retention.py` và `cleanup.py`, `docs/RECORDING.md` |
| Hỗ trợ camera hãng khác | `core/rtsp.py`: chỉ có đường dẫn luồng là riêng của Ezviz |
| Sửa giao diện | Sửa trong `app/`, chạy `tools/sim/render.py` rồi **nhìn ảnh bằng mắt** |
| Nâng thư viện | Sửa `requirements.txt`, chạy lệnh ghi ở đầu `requirements-lock.txt`, rồi cả ba lệnh kiểm tra |
| Ra phiên bản mới | `__version__` và mục mới trong `CHANGELOG.md`, cùng một lần push |
| Cập nhật ảnh trong README | Chép từ `sim-out/` sang `docs/images/` |

Đừng đổi `APP_NAME` trong `src/floatcam/__init__.py`: nó là tên thư mục cấu hình và khoá registry của người đang dùng.

## Phát hành và đóng gói

Push lên `main` với `__version__` mới là GitHub Actions **tự phát hành**, theo [docs/RELEASING.md](docs/RELEASING.md). Mặc định ghi `bản thử` trong `CHANGELOG.md`; chỉ chủ repo mới đổi thành ngày, sau khi đã thử trên máy thật. Không đẩy tag, không commit `.exe`.

Đóng gói mã nguồn để chuyển sang phiên làm việc khác: `git archive --format=zip -o ezviz-float-cam.zip HEAD` (chỉ gồm file đã commit, không lẫn file riêng tư).

## Khi kết thúc một phiên làm việc

Cập nhật `PROGRESS.md`: việc đã xong, điều đã **kiểm chứng** (bằng cách nào) và điều mới chỉ **suy đoán**. Không ghi "chạy được với camera thật" nếu mới chỉ chạy với camera giả.
