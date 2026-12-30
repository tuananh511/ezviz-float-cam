# Cách hoạt động và rủi ro

EzvizFloatCam là công cụ cá nhân, viết phần lớn bằng AI ("vibe code"), chia sẻ miễn phí. **Không có công ty nào đứng sau, chưa ai kiểm định bảo mật, và không có bảo hành.** Trang này để bạn hiểu rõ rồi tự quyết định có dùng hay không.

## Ứng dụng hoạt động thế nào

1. Bạn nhập địa chỉ và mật khẩu camera. Mật khẩu được mã hoá bằng Windows (DPAPI) và cất ở `%APPDATA%\EzvizFloatCam\config.json`.
2. Ứng dụng nhờ VLC trên máy bạn mở luồng RTSP, **thẳng từ camera về máy** qua mạng nhà.
3. Khung hình được so với nhau ngay trên máy để biết có chuyển động. Có thì ghi ra file `.mkv` trong thư mục Videos.
4. Trang **An toàn** chỉ gửi một câu hỏi tới đúng camera bạn đã nhập, không kèm mật khẩu, khi bạn bấm nút.

Ứng dụng không có máy chủ, không cần tài khoản EZVIZ, không thống kê, không tự kiểm tra cập nhật, không quét mạng, không mở cổng nào trên máy bạn. Nó chỉ mở trang web khi bạn bấm vào link.

**Bản thân camera thì vẫn nói chuyện với máy chủ của EZVIZ** như trước giờ. Ứng dụng này không thay đổi và không bảo vệ phần đó.

## Trường hợp xấu có thể xảy ra

| Chuyện gì | Hậu quả với bạn | Làm gì |
|---|---|---|
| **Người lạ vào được Wi-Fi nhà bạn** | Tìm ra camera, và có thể xem được hình, cả tiếng. Xem [phần dưới](#lộ-mật-khẩu-wi-fi-có-phải-là-lộ-camera) | **Ứng dụng không chặn được.** Không chấp nhận được rủi ro này thì đừng bật RTSP |
| **Router mở cổng cho camera** (port forwarding) | Cả Internet gõ cửa camera được, không cần tới gần nhà | Tắt mở cổng trên router |
| **Camera có lỗ hổng** chưa vá | Từng có lỗi cho người trong cùng mạng chiếm camera mà không cần mật khẩu: [CVE-2023-34552](https://nvd.nist.gov/vuln/detail/CVE-2023-34552), [CVE-2022-2472](https://nvd.nist.gov/vuln/detail/CVE-2022-2472) | Cập nhật firmware trong app EZVIZ |
| **Máy tính nhiễm mã độc** | Lấy được mật khẩu camera, vì mã độc chạy bằng tài khoản Windows của bạn cũng nhờ Windows giải mã được. Lấy được cả video đã ghi | Diệt mã độc, rồi đổi mật khẩu camera |
| **Tải nhầm `EzvizFloatCam.exe` giả**, hoặc bản thật bị chèn mã | Nặng nhất: một file `.exe` làm được mọi thứ tài khoản Windows của bạn làm được | Chỉ tải ở trang Releases của repo này. Lỡ chạy thì coi như máy nhiễm mã độc |
| **Ai đó dùng chung máy**, hoặc mang ổ cứng đi | Xem được video đã ghi, vì file `.mkv` không mã hoá. Không đọc được mật khẩu nếu không vào được tài khoản Windows của bạn | Đặt mật khẩu Windows, bật BitLocker nếu có |
| **Thư mục Videos được đồng bộ** lên OneDrive hay Dropbox | Video trong nhà nằm trên mạng | Chọn thư mục khác. Trang An toàn có nhắc nếu thư mục bạn chọn nằm trong vùng đồng bộ |
| **Chia sẻ màn hình** khi họp | Cửa sổ camera nổi lên trên, cả phòng họp nhìn thấy nhà bạn | Ẩn cửa sổ ở icon khay trước khi chia sẻ, hoặc chỉ chia sẻ một cửa sổ. Chế độ chỉ nổi lên khi có chuyển động **không** thay được việc này: nó có thể bật lên giữa buổi họp |
| **Ứng dụng không ghi được** đúng lúc cần | Mất bằng chứng. Tự ghi còn bắt đầu chậm vài giây và có thể bỏ sót | Đừng dùng nó làm hệ thống an ninh duy nhất. Giữ thẻ nhớ trong camera |
| **Bản tự ghi bị tự xoá** | Mất vĩnh viễn, không qua Thùng rác | Chép bản cần giữ ra chỗ khác, hoặc tắt tự xoá |

Ghi hình nơi có người khác, như người giúp việc, khách thuê, hay lối đi chung, có thể cần báo cho họ biết theo luật nơi bạn ở.

## Lộ mật khẩu Wi-Fi có phải là lộ camera?

**Gần như vậy.** Vào được Wi-Fi thì quét mạng là thấy camera, việc đó ai cũng làm được. Thấy rồi thì camera còn hỏi mật khẩu của riêng nó, nên tuỳ vào camera của bạn:

| Camera của bạn | Người lạ trong Wi-Fi |
|---|---|
| Không đòi mật khẩu | Xem được ngay |
| Mật khẩu vẫn là **mã sáu chữ hoa trên tem**, mặc định của EZVIZ | Xem được nếu từng thấy tem, hộp, hay ảnh chụp tem. Chưa thấy thì vẫn dò được: chỉ có khoảng 309 triệu khả năng |
| Mật khẩu riêng, dài | Không mở camera ra xem được. Nhưng người rành kỹ thuật có thể **nghe lén** luồng hình đang chạy về máy bạn, vì RTSP không mã hoá hình |
| Như trên, nhưng firmware cũ | Ở một số đời máy, có thể chiếm camera qua lỗ hổng, không cần mật khẩu nào |

Nghe lén chỉ được khi EzvizFloatCam đang chạy, kể cả lúc ẩn dưới khay. Thoát ứng dụng là hết luồng này.

Người ở xa, không vào được Wi-Fi, thì không làm được những việc trên, trừ khi router đang mở cổng cho camera.

Ứng dụng không tự mã hoá hình được, vì muốn vậy thì camera cũng phải làm cùng, mà camera Ezviz chỉ phát RTSP thường.

## Bản 0.10 trở về trước

Các bản đó ghi mật khẩu camera **dạng đọc được** trong `config.json`. Lần đầu mở bản này, mật khẩu được mã hoá và file cũ bị ghi đè. Nếu bạn từng sao lưu, đồng bộ hay gửi file đó cho ai thì hãy đổi mật khẩu camera.

## Khi nghi có người xem trộm

1. **Rút nguồn camera** hoặc che ống kính. Đây là cách duy nhất chắc chắn ngay lập tức.
2. **Đổi mật khẩu Wi-Fi.** Mọi thiết bị phải vào lại, kể cả kẻ lạ.
3. **Đổi mật khẩu camera** và **cập nhật firmware**, theo [docs/INSTALL.md](docs/INSTALL.md#chuẩn-bị-camera).
4. **Đổi mật khẩu tài khoản EZVIZ**, xem lại những người bạn đã chia sẻ camera.
5. Nghi camera đã bị chiếm thì khôi phục cài đặt gốc rồi mới cắm lại vào mạng.

## Tự giảm rủi ro

- Đừng để mật khẩu camera là mã in trên tem.
- Đừng đặt camera ở phòng ngủ hay phòng tắm. Không cách nào ở trên chặn được mọi thứ.
- Tắt RTSP khi không dùng ứng dụng nữa, theo [docs/UNINSTALL.md](docs/UNINSTALL.md#1-tắt-rtsp-trên-camera).
- Giữ VLC ở bản mới nhất, vì nó đọc dữ liệu do camera gửi về.
- Biết lập trình thì đọc [`safety.py`](src/floatcam/core/safety.py), file duy nhất tự mở kết nối, và [`config.py`](src/floatcam/core/config.py), nơi cất mật khẩu, rồi [tự build](README.md#build). Phần còn lại của mạng là do VLC.
- Muốn chắc `.exe` được build từ repo này: `gh attestation verify .\EzvizFloatCam.exe --repo tuananh511/ezviz-float-cam` (cần [GitHub CLI](https://cli.github.com), và chỉ có từ bản 0.12).

Thấy lỗi thì mở issue. Đừng dán mật khẩu, địa chỉ có mật khẩu, `config.json` hay ảnh chụp từ camera.
