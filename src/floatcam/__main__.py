"""Chọn chế độ chạy, và báo cho dễ hiểu khi máy chưa có VLC."""

import sys

VLC_URL = "https://www.videolan.org/vlc/"


def _safe_output() -> None:
    """Dòng nhật ký tiếng Việt không được làm sập ứng dụng khi console dùng bảng mã cũ."""
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def vlc_missing() -> bool:
    """python-vlc nạp libvlc.dll ngay khi import, thiếu VLC là lỗi ngay tại đó."""
    try:
        import vlc  # noqa: F401
    except Exception as e:  # noqa: BLE001 - mỗi máy hỏng một kiểu: thiếu file, sai 32/64 bit
        print(f"[WARN] Không nạp được VLC: {type(e).__name__}: {e}")
        return True
    return False


def tell_vlc_missing() -> None:
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtWidgets import QApplication, QMessageBox

    from floatcam import APP_NAME

    _app = QApplication.instance() or QApplication(sys.argv[:1])
    box = QMessageBox(QMessageBox.Icon.Warning, APP_NAME, "Máy chưa có VLC media player bản 64-bit.")
    box.setInformativeText(f"{APP_NAME} dùng VLC để giải mã hình. Cài VLC rồi mở lại ứng dụng.")
    download = box.addButton("Mở trang tải VLC", QMessageBox.ButtonRole.AcceptRole)
    box.addButton("Đóng", QMessageBox.ButtonRole.RejectRole)
    box.exec()
    if box.clickedButton() is download:
        QDesktopServices.openUrl(QUrl(VLC_URL))


def main() -> int:
    _safe_output()
    if len(sys.argv) == 3 and sys.argv[1] == "--selftest":
        from floatcam.selftest import run as selftest

        return selftest(sys.argv[2])
    if vlc_missing():
        tell_vlc_missing()
        return 1
    from floatcam.app.run import main as run_app

    return run_app() or 0


if __name__ == "__main__":
    sys.exit(main())
