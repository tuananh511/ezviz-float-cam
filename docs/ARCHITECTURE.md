# Kiến trúc

```
                        ┌─ VLC (phiên xem) ───> StreamWidget ──> GlassWindow
Camera Ezviz ──RTSP──>──┤                           │ khung hình
                        │                           v
                        │                  MotionRecordingController ─┐
                        └─ VLC (phiên ghi) <── EmergencyRecorder <────┴── nút REC
                                                    │
                                                    v
                              thư mục phiên: .mkv, session.json, thong-tin.txt
```

Xem, ghi tay và tự ghi là **ba phiên VLC riêng**, nên hỏng cái này không kéo theo cái kia.

| Đường dẫn (trong `src/floatcam`) | Vai trò | Phụ thuộc |
|---|---|---|
| `__main__.py` | Chọn chế độ, báo khi thiếu VLC | |
| `selftest.py` | `--selftest`: kiểm tra nhanh file `.exe` | Qt |
| `core/config.py` | Đọc, ghi, mã hoá mật khẩu, xoá cấu hình | |
| `core/rtsp.py` | Dựng địa chỉ camera, che mật khẩu khi in | |
| `core/safety.py` | Kiểm tra an toàn. File duy nhất tự mở kết nối mạng | |
| `core/motion.py` | Phát hiện chuyển động, khi nào bắt đầu và dừng ghi | |
| `core/recording/` | Phiên ghi, `session.json`, khôi phục, tự xoá | |
| `app/run.py` | Dựng ứng dụng theo thứ tự | Qt, VLC |
| `app/stream_widget.py` | Hiển thị hình, tự nối lại | Qt, VLC |
| `app/recorder.py` | Ghi một luồng ra nhiều đoạn | Qt, VLC |
| `app/glass_window.py` | Cửa sổ nổi, nút, huy hiệu | Qt |
| `app/on_top.py` | Lúc nào cửa sổ lên trên, lúc nào xuống dưới | Qt |
| `app/tray.py` | Icon khay, áp dụng cài đặt, xoá dữ liệu | Qt |
| `app/settings_dialog.py`, `page_safety.py`, `widgets.py` | Cài đặt | Qt, VLC |
| `app/motion_controller.py`, `cleanup_controller.py` | Nối phần `core` vào đồng hồ của Qt | Qt |
| `win/dpapi.py`, `win/autostart.py`, `win/zorder.py` | Mã hoá, khởi động cùng Windows, thứ tự cửa sổ | Windows |

| Ngoài `src` | |
|---|---|
| `tests/` | `pytest`, VLC giả. `test_security.py` giữ các lời hứa trong `SECURITY.md` |
| `tools/sim/` | Camera giả, VLC giả phát hình vẽ, và kịch bản bấm giao diện thật, chụp ảnh từng bước |
| `tools/build.py` | Build `.exe`, rồi chạy `--selftest` |
| `requirements-lock.txt` | Mọi thư viện kèm mã băm. CI chỉ cài từ file này |

## Thứ tự khi mở

1. Không có VLC thì báo rồi thoát, chưa đụng tới gì.
2. Đọc cấu hình. Còn mật khẩu dạng đọc được thì mã hoá và ghi đè ngay.
3. Khôi phục các phiên ghi dở của lần trước, **trước khi** tạo bất kỳ phiên ghi nào.
4. Hiện cửa sổ và icon khay.
5. Chưa nhập camera hoặc không giải mã được mật khẩu thì mở Cài đặt. Không tự kết nối tới địa chỉ mặc định, vì đó có thể là thiết bị khác.

## Những chỗ dễ sửa hỏng

- **Mật khẩu trong RAM là `rtsp.password`, trên đĩa là `rtsp.password_dpapi`.** Chỉ ghi file qua `save_config`. Mã hoá hỏng thì bỏ mật khẩu chứ không ghi dạng đọc được.
- **`password_lost` phải giữ khối mã hoá cũ** cho tới khi người dùng nhập mật khẩu mới: kéo cửa sổ cũng gọi `save_config`.
- **Mật khẩu trong URL phải mã hoá phần trăm.** Bỏ bước này thì mật khẩu có `/`, `#`, `%` không đăng nhập được, đúng loại mật khẩu mà ta khuyên dùng.
- **`probe_camera` không bao giờ được gửi hay thử mật khẩu.** Thêm vào là nó thành công cụ dò mật khẩu.
- **Sự kiện của VLC chạy trên luồng của VLC.** Chỉ phát Signal ở đó, không đụng tới giao diện.
- **Phải ép `--vout=vmem`** và tắt giải mã phần cứng, nếu không VLC mở thêm cửa sổ hoặc treo Direct3D.
- **Giữ tham chiếu tới callback ctypes** trong `StreamWidget`, nếu không Python dọn mất và VLC gọi vào vùng nhớ trống.
- **Dừng VLC xong mới đọc kích thước file**, vì VLC còn ghi nốt khi dừng.
- **Xoá dữ liệu đặt `forget_settings`** để lúc thoát cửa sổ không ghi lại `config.json`.
- **Chế độ nổi theo chuyển động không dùng cờ "luôn ở trên" của Qt**: bật tắt cờ đó là dựng lại cửa sổ, sẽ nháy và cướp bàn phím. Nó gọi thẳng Windows qua `win/zorder.py`.
- **Không hạ cửa sổ khi người dùng đang dùng nó** (`in_use`), kéo hay bấm xong thì đếm lại từ đầu, và không tự hiện cửa sổ mà họ đã ẩn ở khay.
- **Đếm chuyển động cho việc nổi lên tách khỏi việc ghi**: ghi lỗi hay tắt tự ghi thì vẫn phải nổi lên được.
- **Trang An toàn đo lại chiều cao ở vòng sự kiện sau.** Đo ngay thì Qt chưa tính dòng mới và chữ bị cắt.
- **Hiệu ứng kính mờ của Windows không tôn trọng bo góc**, đã thử và bỏ.
- `core/` không được import Qt hay VLC. Có test kiểm tra phần `recording/`.
