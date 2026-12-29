"""Kiểm tra nhanh trên máy thật: `EzvizFloatCam.exe --selftest ket-qua.txt`.

CI dùng cái này để chắc chắn file .exe mở được trên Windows. Không kết nối camera,
không đụng tới cấu hình thật. Máy không có VLC thì thay bằng bản giả và ghi rõ.
"""

import os
import sys
import tempfile
from pathlib import Path

from floatcam import APP_NAME, __version__


def run(out_path: str) -> int:
    from floatcam.__main__ import vlc_missing

    results = []

    def check(name, work):
        try:
            work()
            results.append(f"đạt   {name}")
        except Exception as e:  # noqa: BLE001 - ghi lại rồi chạy tiếp
            results.append(f"HỎNG  {name}: {type(e).__name__}: {e}")

    os.environ["APPDATA"] = tempfile.mkdtemp(prefix="floatcam-selftest-")
    no_vlc = vlc_missing()
    if no_vlc:
        from unittest.mock import MagicMock

        sys.modules["vlc"] = MagicMock()
    check("icon đi kèm", _icon)
    if sys.platform == "win32":
        check("mã hoá mật khẩu", _secret)
        check("bật rồi tắt khởi động cùng Windows", _autostart)
    check("mở cửa sổ và Cài đặt", lambda: _windows(Path(out_path)))
    bad = [r for r in results if r.startswith("HỎNG")]
    head = f"{APP_NAME} {__version__}: {'có lỗi' if bad else 'đạt hết'}"
    vlc_line = "VLC: máy không có, dùng bản giả" if no_vlc else "VLC: nạp được bản thật"
    Path(out_path).write_text("\n".join([head, vlc_line, *results]) + "\n", encoding="utf-8")
    return 1 if bad else 0


def _icon() -> None:
    from floatcam.core.config import get_app_icon_path

    assert get_app_icon_path().exists(), get_app_icon_path()


def _secret() -> None:
    from floatcam.core import config

    password = "bí mật/#%"
    data = config.load_config()
    data["rtsp"]["password"] = password
    config.save_config(data)
    assert password not in config.config_path().read_text(encoding="utf-8")
    assert config.load_config()["rtsp"]["password"] == password


def _autostart() -> None:
    from floatcam.win import autostart

    if autostart.is_autostart_enabled():
        return  # máy đang dùng thật, đừng đụng vào
    assert autostart.set_autostart(True) and autostart.is_autostart_enabled()
    assert autostart.set_autostart(False) and not autostart.is_autostart_enabled()


def _windows(out: Path) -> None:
    from PySide6.QtWidgets import QApplication

    from floatcam.app.settings_dialog import SettingsDialog
    from floatcam.core.config import load_config

    app = QApplication.instance() or QApplication(sys.argv[:1])
    config = load_config()
    config["motion"]["enabled"] = False
    config["retention"]["enabled"] = False
    dialog = SettingsDialog(config)
    dialog.show()
    for i in range(4):
        dialog._tabs.setCurrentIndex(i)
        app.processEvents()
        assert dialog.grab().save(str(out.with_name(f"{out.stem}-cai-dat-{i + 1}.png")))
    dialog.close()
