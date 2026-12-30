# Cấu hình

File `%APPDATA%\EzvizFloatCam\config.json`. Nên chỉnh trong **Cài đặt**. Chỉ sửa tay các khoá không có trên giao diện, và thoát ứng dụng trước khi sửa. Thiếu khoá nào thì dùng mặc định. File hỏng thì được đổi tên thành `config.json.hong` và ứng dụng bắt đầu lại từ mặc định.

| Khoá | Mặc định | Ý nghĩa |
|---|---|---|
| `rtsp.ip`, `port`, `username` | `192.168.1.100`, `554`, `admin` | Địa chỉ camera |
| `rtsp.password_dpapi` | | Mật khẩu đã mã hoá. Chép sang máy khác thì không dùng được |
| `rtsp.password` | rỗng | Luôn rỗng. Ghi mật khẩu vào đây thì lần mở sau nó được mã hoá và xoá khỏi khoá này |
| `rtsp.stream_type` | `sub` | Luồng để xem: `sub` nhẹ, `main` nét |
| `rtsp.channel` | `ch1` | Kênh camera |
| `window.width`, `height`, `pos_x`, `pos_y` | `320`, `200`, tự chọn | Tự lưu khi kéo hoặc đổi cỡ |
| `window.opacity`, `corner_radius` | `0.95`, `16` | Độ đục của nền, độ bo góc |
| `window.on_top` | `always` | `always`: luôn ở trên. `motion`: chỉ nổi lên khi có chuyển động |
| `window.on_top_hold_s` | `15` | Ở lại trên cùng bao lâu sau chuyển động cuối hoặc lần dùng cửa sổ cuối, từ 3 đến 300 giây. Chỉ dùng khi `on_top` là `motion` |
| `autostart` | `false` | Chỉ để tham khảo. Trạng thái thật nằm trong registry |
| `audio.muted` | `false` | Tắt tiếng |
| `recording.save_dir` | rỗng | Thư mục ghi hình. Rỗng là `Videos\EzvizFloatCam` |
| `motion.enabled`, `sensitivity`, `post_roll_s` | `true`, `medium`, `15` | Tự ghi, độ nhạy `low` `medium` `high`, số giây ghi thêm (5 đến 300). Độ nhạy và `roi` dùng chung cho cả việc nổi lên |
| `motion.stream_type` | `main` | Luồng để tự ghi. Đổi sang `sub` nếu camera rớt khi có nhiều kết nối |
| `motion.roi` | `null` | Vùng theo dõi `[trái, trên, phải, dưới]`, tỉ lệ 0 đến 1. Ví dụ nửa phải: `[0.5, 0, 1, 1]` |
| `retention.enabled`, `max_gb` | `true`, `20` | Tự xoá bản tự ghi cũ, ngưỡng 1 đến 5000 GB |
