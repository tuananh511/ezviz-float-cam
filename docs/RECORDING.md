# Ghi hình

## Ghi ở đâu

Mặc định `Videos\EzvizFloatCam` của tài khoản Windows, đổi trong Cài đặt. Mỗi lần ghi là một thư mục:

```
2026-11-22_14-30-05_TuDong\      tự ghi khi có chuyển động
    14-30-05.mkv                 mỗi đoạn tối đa 5 phút, tên là giờ bắt đầu
    14-35-05.mkv
    thong-tin.txt                bắt đầu, kết thúc, dung lượng, trạng thái
    session.json                 để ứng dụng khôi phục khi máy tắt đột ngột
2026-11-22_16-02-11_ThuCong\     ghi bằng nút REC, không bị tự xoá
```

Dùng `.mkv` vì file ghi dở vẫn xem được khi mất điện. Ổ đĩa còn dưới 1 GiB thì ứng dụng từ chối ghi. File **không được mã hoá**.

Hai kiểu ghi độc lập, chạy cùng lúc được. Đang tự ghi thì có viền cam và `AUTO REC`, đang ghi tay thì có `REC` đỏ.

## Khi nào tự ghi

Ứng dụng xem hai khung hình mỗi giây và so với cảnh nền. Có chuyển động ở vài lần liên tiếp thì bắt đầu ghi, rồi ghi thêm 15 giây sau chuyển động cuối.

- Ghi bắt đầu **sau khi** thấy chuyển động, nên vài giây đầu có thể không có.
- Người đứng yên lâu sẽ bị coi là cảnh nền.
- Đổi sáng toàn khung và chuyển chế độ đêm không bị tính.
- Báo nhầm nhiều thì giảm độ nhạy, hoặc chỉ theo dõi một vùng bằng `motion.roi` trong [CONFIG.md](CONFIG.md).
- Lỗi khi ghi thì hiện `AUTO REC LỖI` khoảng 15 giây, một phút sau thử lại.
- Tự ghi vẫn chạy khi cửa sổ đang ẩn. Tắt nhanh ở menu của icon khay.

## Khi nào tự xoá

Khi tổng dung lượng vượt ngưỡng, mặc định 20 GB, bản **tự ghi** cũ nhất bị xoá dần tới khi còn khoảng 90% ngưỡng. **Xoá vĩnh viễn, không qua Thùng rác.**

- Bản ghi tay không bao giờ bị tự xoá, nhưng vẫn tính vào dung lượng.
- Phiên đang ghi, thư mục không có `session.json` hợp lệ, và file lạ của bạn không bị đụng tới.
- Muốn giữ một bản tự ghi: chép nó ra ngoài, hoặc đặt `"protected": true` trong `session.json` của nó.
