"""Khởi động cùng Windows: một giá trị trong khoá Run của HKCU, không cần quyền quản trị.

Trên hệ điều hành khác, mọi hàm trả về False và không làm gì.
"""

import os
import sys

from floatcam import APP_NAME

_RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _get_startup_command() -> str:
    """Đã đóng gói thì gọi thẳng .exe. Chạy từ mã nguồn thì gọi src/main.py bằng
    pythonw.exe, để không hiện cửa sổ console đen mỗi lần mở máy."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'

    python_dir = os.path.dirname(sys.executable)
    pythonw = os.path.join(python_dir, "pythonw.exe")
    if not os.path.exists(pythonw):
        pythonw = sys.executable  # fallback: vẫn chạy được, chỉ là có console đen

    main_script = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "main.py")
    )
    return f'"{pythonw}" "{main_script}"'


def is_autostart_enabled() -> bool:
    """Đọc trạng thái THẬT từ registry (không đọc từ config.json) — đây là
    nguồn chân lý duy nhất, phòng trường hợp người dùng tự xoá key bằng tay
    (vd qua Task Manager > Startup) mà không thông qua app, khiến config.json
    và registry lệch nhau."""
    if not _is_windows():
        return False

    import winreg

    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, _RUN_KEY_PATH, 0, winreg.KEY_READ
        )
    except OSError:
        return False

    try:
        winreg.QueryValueEx(key, APP_NAME)
        return True
    except FileNotFoundError:
        return False
    finally:
        winreg.CloseKey(key)


def set_autostart(enabled: bool) -> bool:
    """Bật/tắt khởi động cùng Windows. Trả về True nếu ghi/xoá registry
    thành công, False nếu thất bại (vd bị chặn quyền, hoặc không phải
    Windows) — nơi gọi (tray.py) nên xử lý trường hợp False bằng cách đọc
    lại is_autostart_enabled() để lưu đúng trạng thái thật, không chặn việc
    lưu các cài đặt khác."""
    if not _is_windows():
        return False

    import winreg

    # Tài khoản Windows mới có thể chưa có khoá Run: bật thì tạo, tắt thì khỏi làm gì.
    open_key = winreg.CreateKeyEx if enabled else winreg.OpenKey
    try:
        key = open_key(winreg.HKEY_CURRENT_USER, _RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE)
    except FileNotFoundError:
        return not enabled
    except OSError:
        return False

    try:
        if enabled:
            winreg.SetValueEx(
                key, APP_NAME, 0, winreg.REG_SZ, _get_startup_command()
            )
        else:
            try:
                winreg.DeleteValue(key, APP_NAME)
            except FileNotFoundError:
                pass  # đã không có sẵn từ trước -> coi như thành công
        return True
    except OSError:
        return False
    finally:
        winreg.CloseKey(key)
