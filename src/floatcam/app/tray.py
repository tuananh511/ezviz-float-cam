"""Icon khay hệ thống và menu: ẩn hiện cửa sổ, bật tắt hình, tự ghi, Cài đặt, Thoát.

Đây cũng là nơi áp dụng cài đặt mới và xoá dữ liệu trên máy. Icon vẽ bằng QPainter:
xanh khi đang phát, xám khi dừng.
"""

from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication, QDialog, QMessageBox
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction
from PySide6.QtCore import Qt, QTimer

from floatcam.core.config import ON_TOP_MOTION, delete_config, get_on_top, save_config
from floatcam.core.rtsp import build_rtsp_url
from floatcam.core.motion import get_motion_config
from floatcam.core.recording import resolve_recording_base_dir
from floatcam.app.settings_dialog import SettingsDialog
from floatcam.win import autostart


def _make_icon(color: QColor) -> QIcon:
    size = 64
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(color)
    margin = 4
    painter.drawEllipse(margin, margin, size - margin * 2, size - margin * 2)
    painter.setBrush(QColor(255, 255, 255, 60))
    painter.drawEllipse(
        margin + 10, margin + 8,
        size - margin * 2 - 28, size - margin * 2 - 28,
    )
    painter.end()
    return QIcon(pixmap)


class TrayIcon(QSystemTrayIcon):
    def __init__(self, window, app: QApplication):
        self._icon_on = _make_icon(QColor(64, 200, 110))
        self._icon_off = _make_icon(QColor(140, 140, 140))
        super().__init__(self._icon_off, app)
        self.window = window
        self.app = app
        self.setToolTip("EzvizFloatCam")

        self.menu = QMenu()

        self.action_toggle_show = QAction("Ẩn cửa sổ", self.menu)
        self.action_toggle_show.triggered.connect(self._toggle_window)
        self.menu.addAction(self.action_toggle_show)

        self.action_toggle_stream = QAction("Tắt stream", self.menu)
        self.action_toggle_stream.triggered.connect(self._toggle_stream)
        self.menu.addAction(self.action_toggle_stream)

        # Ghi tự động khi có chuyển động (bật/tắt nhanh, lưu vào config).
        self.action_motion = QAction("Tự động ghi khi có chuyển động", self.menu)
        self.action_motion.setCheckable(True)
        self.action_motion.setChecked(get_motion_config(self.window.config)["enabled"])
        self.action_motion.toggled.connect(self._toggle_motion)
        self.menu.addAction(self.action_motion)

        self.action_on_top = QAction("Chỉ nổi lên trên khi có chuyển động", self.menu)
        self.action_on_top.setCheckable(True)
        self.action_on_top.setChecked(self._on_top_only_on_motion())
        self.action_on_top.toggled.connect(self._toggle_on_top)
        self.menu.addAction(self.action_on_top)

        self.menu.addSeparator()

        # Sprint 4: mở dialog nhập IP/user/pass thật.
        self.action_settings = QAction("Cài đặt...", self.menu)
        self.action_settings.triggered.connect(self.open_settings)
        self.menu.addAction(self.action_settings)

        self.menu.addSeparator()

        self.action_quit = QAction("Thoát", self.menu)
        self.action_quit.triggered.connect(self._quit)
        self.menu.addAction(self.action_quit)

        self.setContextMenu(self.menu)
        self.activated.connect(self._on_activated)

        # đồng bộ icon + label theo trạng thái thật (stream/cửa sổ) mỗi giây,
        # vì các thay đổi này có thể tới từ nơi khác (vd Alt+F4 ẩn cửa sổ,
        # hoặc stream tự rớt kết nối) chứ không chỉ từ chính menu khay.
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._refresh_status)
        self._status_timer.start(1000)

        self.show()

    # ---------- hành động ----------

    def _toggle_window(self):
        if self.window.isVisible():
            self.window.hide()
        else:
            self.window.show()
            self.window.raise_()
            self.window.activateWindow()
        self._refresh_status()

    def _toggle_stream(self):
        if self.window.stream_widget.is_playing():
            self.window.stream_widget.stop()
        else:
            self.window.stream_widget.start()
        self._refresh_status()

    def _toggle_motion(self, checked: bool):
        self.window.set_motion_enabled(checked)

    def _toggle_on_top(self, checked: bool):
        self.window.set_on_top_only_on_motion(checked)

    def _on_top_only_on_motion(self) -> bool:
        return get_on_top(self.window.config)[0] == ON_TOP_MOTION

    def open_settings(self):
        dialog = SettingsDialog(self.window.config, parent=self.window)
        result = dialog.exec()
        if dialog.wipe_requested:
            self._wipe()
        elif result == QDialog.Accepted:
            new_rtsp = dialog.get_rtsp_config()
            self.window.config["rtsp"] = new_rtsp

            # Sprint 5: áp dụng lựa chọn autostart vào registry thật. Nếu
            # ghi registry thất bại (hiếm, vd bị chặn quyền), không chặn
            # việc lưu các cài đặt khác — chỉ lưu lại đúng trạng thái THẬT
            # đang có trong registry để config.json không "nói dối".
            autostart_wanted = dialog.is_autostart_checked()
            applied_ok = autostart.set_autostart(autostart_wanted)
            self.window.config["autostart"] = (
                autostart_wanted if applied_ok else autostart.is_autostart_enabled()
            )

            # Sprint 5.5: thư mục lưu ghi hình khẩn cấp.
            self.window.config["recording"] = dialog.get_recording_config()

            # Ngưỡng dung lượng + tự xoá bản ghi tự động cũ.
            self.window.config["retention"] = dialog.get_retention_settings()

            # Ghi tự động theo chuyển động: cập nhật ĐÚNG các khoá dialog
            # quản lý, giữ nguyên khoá khác trong config (vd roi, stream_type).
            self.window.config.setdefault("motion", {}).update(
                dialog.get_motion_config()
            )

            self.window.config.setdefault("window", {})["on_top"] = dialog.get_on_top_mode()

            save_config(self.window.config)
            new_url = build_rtsp_url(new_rtsp)
            self.window.apply_new_rtsp(new_url)
            self.window.apply_motion_config()
            self.window.on_top.apply()
            self.window.apply_retention_config()
            self._refresh_status()

    def _wipe(self):
        """Xoá mật khẩu, cài đặt và mục khởi động cùng Windows, rồi thoát. Video ghi
        hình là của người dùng nên không đụng tới."""
        self.window.forget_settings = True
        autostart_off = not autostart.is_autostart_enabled() or autostart.set_autostart(False)
        try:
            delete_config()
            gone = True
        except OSError as e:
            print(f"[WARN] Không xoá được cấu hình: {e}")
            gone = False
        videos = resolve_recording_base_dir(self.window.config.get("recording", {}).get("save_dir", ""))
        left = f"Video đã ghi vẫn còn ở:\n{videos}\n\n" if videos.exists() else ""
        if gone and autostart_off:
            QMessageBox.information(
                None, "EzvizFloatCam",
                "Đã xoá mật khẩu và cài đặt khỏi máy. Ứng dụng sẽ thoát.\n\n"
                f"{left}Muốn gỡ hẳn thì xoá file EzvizFloatCam.exe và tắt RTSP trên camera.",
            )
        else:
            QMessageBox.warning(
                None, "EzvizFloatCam",
                "Chưa xoá được hết. Xem phần Gỡ tay trong tài liệu gỡ cài đặt.",
            )
        self._quit()

    def _quit(self):
        self._status_timer.stop()
        self.hide()  # ẩn icon khay ngay, tránh icon "ma" còn sót lại
        self.window.request_quit()
        self.app.quit()

    def _on_activated(self, reason):
        # click trái / double-click trên icon khay -> hiện/ẩn cửa sổ
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self._toggle_window()

    # ---------- đồng bộ trạng thái ----------

    def _refresh_status(self):
        is_playing = self.window.stream_widget.is_playing()
        self.setIcon(self._icon_on if is_playing else self._icon_off)
        self.action_toggle_stream.setText("Tắt stream" if is_playing else "Bật stream")
        self.action_toggle_show.setText(
            "Ẩn cửa sổ" if self.window.isVisible() else "Hiện cửa sổ"
        )
        motion_enabled = get_motion_config(self.window.config)["enabled"]
        if self.action_motion.isChecked() != motion_enabled:
            self.action_motion.blockSignals(True)
            self.action_motion.setChecked(motion_enabled)
            self.action_motion.blockSignals(False)
        if self.action_on_top.isChecked() != self._on_top_only_on_motion():
            self.action_on_top.blockSignals(True)
            self.action_on_top.setChecked(self._on_top_only_on_motion())
            self.action_on_top.blockSignals(False)
