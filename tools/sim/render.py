"""Chạy giao diện thật với camera giả, thao tác như người dùng, chụp ảnh.

    python tools/sim/render.py <thư mục ảnh>

Vừa là kiểm tra trọn luồng (hỏng thì thoát với mã 1), vừa để nhìn giao diện bằng mắt.
Cảnh trong ảnh là hình vẽ, không phải hình từ camera nào.
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(Path(__file__).parent)]
os.environ["APPDATA"] = tempfile.mkdtemp(prefix="floatcam-sim-")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_SCALE_FACTOR", "2")

import fake_vlc  # noqa: E402

sys.modules["vlc"] = fake_vlc

from fake_camera import FakeCamera  # noqa: E402
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer  # noqa: E402
from PySide6.QtGui import (  # noqa: E402
    QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
)
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox, QPushButton, QWidget  # noqa: E402

from floatcam.app import page_safety, tray as tray_module  # noqa: E402
from floatcam.app.glass_window import GlassWindow  # noqa: E402
from floatcam.app.settings_dialog import SettingsDialog  # noqa: E402
from floatcam.app.tray import TrayIcon  # noqa: E402
from floatcam.core import config as cfg  # noqa: E402
from floatcam.core.rtsp import build_rtsp_url  # noqa: E402
from floatcam.win import autostart, dpapi, zorder  # noqa: E402

# Chạy trên máy đang dùng thật thì không được đụng tới mục khởi động của người dùng.
_run_key = {"on": True}
autostart.is_autostart_enabled = lambda: _run_key["on"]
autostart.set_autostart = lambda on: _run_key.update(on=on) or True

if not dpapi.available:
    # Không phải Windows: đảo byte thay cho mã hoá, để thử trọn đường lưu mật khẩu.
    dpapi.available = True
    dpapi.protect = dpapi.unprotect = lambda data: bytes(255 - c for c in data)

PASSWORD = "vuonrau/2026#xanh"


def draw_scene(visitor: float | None) -> bytes:
    """Cửa trước nhà. `visitor` là vị trí ngang (0 đến 1) của người đi qua."""
    w, h = fake_vlc.WIDTH, fake_vlc.HEIGHT
    img = QImage(w, h, QImage.Format.Format_RGB32)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    wall = QLinearGradient(0, 0, w, h * 0.72)
    wall.setColorAt(0, QColor("#8f9aa0"))
    wall.setColorAt(1, QColor("#c9c4b4"))
    p.fillRect(0, 0, w, h, wall)
    floor = QLinearGradient(0, h * 0.72, 0, h)
    floor.setColorAt(0, QColor("#7d776d"))
    floor.setColorAt(1, QColor("#5b564e"))
    p.fillRect(QRectF(0, h * 0.72, w, h * 0.28), floor)
    p.setPen(QPen(QColor(0, 0, 0, 40), 1.5))
    for x in range(-300, w + 300, 80):
        p.drawLine(QPointF(w / 2 + (x - w / 2) * 0.7, h * 0.72), QPointF(x, h))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#4a3b2f"))
    p.drawRect(QRectF(356, 52, 128, 208))
    p.setBrush(QColor("#6d5441"))
    p.drawRect(QRectF(364, 60, 112, 200))
    p.setBrush(QColor("#5d4736"))
    for y in (74, 168):
        p.drawRoundedRect(QRectF(378, y, 84, 78), 3, 3)
    p.setBrush(QColor("#d8b45a"))
    p.drawEllipse(QPointF(374, 162), 4, 4)
    p.setBrush(QColor("#8a5a3c"))
    p.drawRoundedRect(QRectF(536, 226, 52, 44), 4, 4)
    p.setBrush(QColor("#3f6b45"))
    for dx, dy, r in ((562, 180, 30), (540, 198, 22), (586, 200, 22), (562, 150, 18)):
        p.drawEllipse(QPointF(dx, dy), r, r)
    p.setBrush(QColor("#9a6b43"))
    p.drawRect(QRectF(350, 262, 140, 12))
    if visitor is not None:
        x = 40 + visitor * 260
        p.setBrush(QColor("#2d3e58"))
        body = QPainterPath()
        body.addRoundedRect(QRectF(x, 128, 58, 92), 20, 20)
        p.drawPath(body)
        p.drawRoundedRect(QRectF(x + 8, 206, 17, 84), 6, 6)
        p.drawRoundedRect(QRectF(x + 33, 206, 17, 84), 6, 6)
        p.setBrush(QColor("#c99a78"))
        p.drawEllipse(QPointF(x + 29, 106), 19, 22)
        p.setBrush(QColor("#c0492f"))
        p.drawPie(QRectF(x + 9, 82, 40, 40), 0, 180 * 16)
    p.end()
    return bytes(img.constBits())


moves: list[str] = []  # thứ tự lên xuống, ghi lại trên mọi hệ điều hành
for _name in ("raise_on_top", "send_to_back"):
    setattr(zorder, _name, lambda hwnd, n=_name, real=getattr(zorder, _name): (
        moves.append(n), real(hwnd))[1])


def really_on_top(w: QWidget) -> bool:
    """Hỏi Windows. Nơi khác thì tin vào lần gọi cuối."""
    if sys.platform != "win32" or QApplication.platformName() != "windows":
        return bool(moves) and moves[-1] == "raise_on_top"
    import ctypes

    return bool(ctypes.windll.user32.GetWindowLongW(ctypes.c_void_p(int(w.winId())), -20) & 0x8)


class Sim:
    def __init__(self, out: Path):
        self.out = out
        out.mkdir(parents=True, exist_ok=True)
        self.failures = 0

    def check(self, name: str, ok) -> None:
        print(("đạt  " if ok else "HỎNG ") + name)
        self.failures += not ok

    def until(self, name: str, condition, seconds: float = 10) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end and not condition():
            QTest.qWait(20)
        self.check(name, condition())

    def shot(self, w: QWidget, name: str) -> None:
        QTest.qWait(300)  # chờ hiệu ứng trượt của thanh tab
        image = w.grab()
        if isinstance(w, GlassWindow):  # bo góc như trên Windows, nơi cửa sổ có mặt nạ
            rounded = QPixmap(image.size())
            rounded.setDevicePixelRatio(image.devicePixelRatio())
            rounded.fill(Qt.GlobalColor.transparent)
            p = QPainter(rounded)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            shape = QPainterPath()
            shape.addRoundedRect(QRectF(w.rect()), w.corner_radius, w.corner_radius)
            p.setClipPath(shape)
            p.drawPixmap(0, 0, image)
            p.end()
            image = rounded
        image.save(str(self.out / f"{name}.png"))


def click(w: QWidget) -> None:
    QTest.mouseClick(w, Qt.MouseButton.LeftButton)


def with_dialog(tray: TrayIcon, work) -> None:
    """Mở Cài đặt như từ menu khay, rồi chạy work(dialog) khi nó đang hiện."""
    errors = []

    def go():
        dialog = QApplication.activeModalWidget()
        try:
            work(dialog)
        except Exception as e:  # noqa: BLE001 - phải đóng hộp thoại thì mới báo được
            errors.append(e)
        if dialog.isVisible():
            dialog.reject()

    QTimer.singleShot(100, go)
    tray.open_settings()
    if errors:
        raise errors[0]


def run(out: Path) -> int:
    crashes = []  # lỗi trong slot của Qt không làm dừng chương trình, phải tự bắt
    sys.excepthook = lambda *e: (crashes.append(e), sys.__excepthook__(*e))
    app = QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)
    sim = Sim(out)
    camera = FakeCamera("digest")
    still = draw_scene(None)
    walk = [draw_scene(i / 23) for i in range(24)]
    moving = {"on": False}
    fake_vlc.scene.frame = lambda: walk[int(time.monotonic() * 12) % 24] if moving["on"] else still

    # --- lần đầu mở ---
    config = cfg.load_config()
    sim.check("chưa nhập camera thì phải mở Cài đặt", cfg.needs_setup(config))
    videos = Path(os.environ["APPDATA"]) / "Videos"
    config["recording"]["save_dir"] = str(videos)
    config["motion"]["post_roll_s"] = 5
    window = GlassWindow(config, build_rtsp_url(config["rtsp"]))
    window.resize(480, 270)
    window._had_saved_size = True
    window.show()
    tray = TrayIcon(window, app)
    sim.check("chưa kết nối tới đâu cả", fake_vlc.opened == [] and camera.requests == [])

    def fill(d: SettingsDialog):
        d.ip_edit.setText("127.0.0.1")
        d.port_spin.setValue(camera.port)
        d.pass_edit.setText("ABCDEF")
        d._tabs.setCurrentIndex(3)
        sim.check("nhận ra mật khẩu in trên tem", "tem camera" in d.safety.findings[0].title)
        camera.mode = "open"
        click(d.safety.ask_button)
        sim.until("hỏi camera xong", d.safety.ask_button.isEnabled)
        sim.check("camera không khoá thì báo", "KHÔNG cần" in d.safety.findings[0].title)
        sim.shot(d, "01-an-toan-can-sua")
        camera.mode = "digest"
        d.pass_edit.setText(PASSWORD)
        click(d.safety.ask_button)
        sim.until("hỏi lại xong", d.safety.ask_button.isEnabled)
        sim.check("camera có khoá, mật khẩu ổn",
                  [f.level.value for f in d.safety.findings] == ["ok", "ok"])
        d.ip_edit.setText("192.168.1.20")  # địa chỉ cho đẹp trong ảnh
        d._tabs.setCurrentIndex(0)
        sim.shot(d, "02-cai-dat-ket-noi")
        d._tabs.setCurrentIndex(1)
        sim.shot(d, "03-cai-dat-ghi-hinh")
        d._tabs.setCurrentIndex(2)
        sim.shot(d, "04-cai-dat-chuyen-dong")
        d.ip_edit.setText("127.0.0.1")
        d._tabs.setCurrentIndex(3)
        sim.shot(d, "05-an-toan-on")
        click(d.save_btn)

    with_dialog(tray, fill)
    stored = cfg.config_path().read_text(encoding="utf-8")
    sim.check("mật khẩu không nằm trong config.json", PASSWORD not in stored and cfg.SECRET in stored)
    sim.check("mở lại vẫn nhớ mật khẩu", cfg.load_config()["rtsp"]["password"] == PASSWORD)
    sim.check("camera giả không nhận được mật khẩu nào",
              len(camera.requests) == 2 and not any("ABCDEF" in r or "vuonrau" in r
                                                    for r in camera.requests))

    # --- xem hình ---
    stream = window.stream_widget
    sim.until("lưu xong là có hình", lambda: stream.get_connection_state() == "connected")
    sim.check("chỉ mở đúng camera đã nhập",
              all(f"@127.0.0.1:{camera.port}/" in u for u in fake_vlc.opened))
    window._hover_timer.stop()
    sim.shot(window, "06-cua-so")
    window._set_controls_target(1.0)
    QTest.qWait(300)
    sim.shot(window, "07-cua-so-re-chuot")
    window._set_controls_target(0.0)
    QTest.qWait(400)

    # --- ghi hình ---
    QTest.qWait(3000)  # cho phần phát hiện chuyển động học cảnh nền
    sim.check("cảnh đứng yên thì không ghi", not window.motion.is_recording())
    moving["on"] = True
    sim.until("có người đi qua thì tự ghi", window.motion.is_recording, 15)
    QTest.qWait(1200)
    sim.shot(window, "08-tu-ghi")
    window.toggle_recording()
    sim.check("ghi tay chạy cùng lúc", window.recorder.is_recording())
    QTest.qWait(1200)
    sim.shot(window, "09-ghi-tay")
    window.toggle_recording()
    moving["on"] = False
    sim.until("hết chuyển động thì dừng", lambda: not window.motion.is_recording(), 20)
    kinds = sorted(p.name.rsplit("_", 1)[1] for p in videos.iterdir())
    sim.check("hai thư mục riêng cho ghi tay và tự ghi", kinds == ["ThuCong", "TuDong"])
    texts = [p.read_text(encoding="utf-8-sig") for p in videos.rglob("*") if p.suffix in (".txt", ".json")]
    sim.check("file đi kèm video không có mật khẩu hay địa chỉ camera",
              texts and not any("vuonrau" in t or "127.0.0.1" in t for t in texts))
    sim.check("phiên ghi kết thúc đúng", all(
        json.loads(p.read_text(encoding="utf-8"))["status"].lower() == "stopped"
        for p in videos.rglob("session.json")))

    # --- chỉ nổi lên khi có chuyển động ---
    sim.check("mặc định luôn ở trên", window.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)

    def follow_motion(d: SettingsDialog):
        d.on_top_check.setChecked(True)
        d._tabs.setCurrentIndex(2)
        d.motion_check.setChecked(False)  # tắt tự ghi thì vẫn phải nổi lên được
        click(d.save_btn)

    with_dialog(tray, follow_motion)
    config["window"]["on_top_hold_s"] = 3
    window.on_top.apply()
    other = QWidget()  # một cửa sổ làm việc khác, đang được dùng
    other.setGeometry(0, 0, 900, 500)
    other.show()
    other.activateWindow()
    QTest.qWait(300)
    window._controls_target = 0.0
    sim.check("đổi xong vẫn thấy cửa sổ, và thành cửa sổ thường", window.isVisible()
              and not window.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
    sim.until("có hình lại", lambda: stream.get_connection_state() == "connected")
    QTest.qWait(3000)
    sim.check("yên thì chưa nổi lên", not really_on_top(window))
    moving["on"] = True
    sim.until("có chuyển động thì nổi lên", lambda: really_on_top(window), 15)
    sim.check("không cướp bàn phím", not window.isActiveWindow())
    sim.check("đã tắt tự ghi thì không ghi", not window.motion.is_recording())
    moving["on"] = False
    sim.until("hết chuyển động thì xuống dưới", lambda: not really_on_top(window), 20)
    sim.check("lên một lần, xuống một lần", moves == ["raise_on_top", "send_to_back"])
    tray._refresh_status()
    sim.check("menu khay khớp với Cài đặt", tray.action_on_top.isChecked())
    tray.action_on_top.setChecked(False)
    sim.check("đổi lại ở menu khay", window.windowFlags() & Qt.WindowType.WindowStaysOnTopHint
              and config["window"]["on_top"] == "always" and window.isVisible())
    other.close()
    sim.until("có hình như cũ", lambda: stream.get_connection_state() == "connected")

    # --- mất mạng ---
    fake_vlc.scene.online = False
    sim.until("mất hình thì báo", lambda: stream.get_connection_state() == "reconnecting", 15)
    sim.shot(window, "10-mat-tin-hieu")
    fake_vlc.scene.online = True
    sim.until("có lại thì tự nối", lambda: stream.get_connection_state() == "connected", 15)

    # --- xoá dữ liệu trên máy ---
    said = []
    for name in ("information", "warning"):
        setattr(tray_module.QMessageBox, name, staticmethod(lambda *a, n=name: said.append((n, a[2]))))

    def press(label):
        box = QApplication.activeModalWidget()
        sim.shot(box, "11-xac-nhan-xoa")
        next(b for b in box.findChildren(QPushButton) if b.text() == label).click()

    def keep(d):
        d._tabs.setCurrentIndex(3)
        QTimer.singleShot(100, lambda: press("Giữ lại"))
        d.safety.wipe_button.click()
        sim.check("đổi ý thì không mất gì", cfg.config_path().exists() and not d.wipe_requested)

    def wipe(d):
        d._tabs.setCurrentIndex(3)
        QTimer.singleShot(100, lambda: press("Xoá và thoát"))
        d.safety.wipe_button.click()

    assert isinstance(page_safety.QMessageBox, type(QMessageBox))
    with_dialog(tray, keep)
    with_dialog(tray, wipe)
    sim.check("xoá sạch cấu hình, kể cả sau khi thoát", not cfg.get_config_dir().exists())
    sim.check("tắt khởi động cùng Windows", not _run_key["on"])
    sim.check("video vẫn còn", any(videos.rglob("*.mkv")))
    sim.check("báo đã xoá", len(said) == 1 and said[0][0] == "information")

    camera.close()
    sim.check("không có lỗi lạ nào", not crashes)
    print(f"\n{'CÓ LỖI: ' + str(sim.failures) if sim.failures else 'Đạt hết'}. Ảnh ở {out}")
    return 1 if sim.failures else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(run(Path(sys.argv[1] if len(sys.argv) > 1 else "sim-out")))
