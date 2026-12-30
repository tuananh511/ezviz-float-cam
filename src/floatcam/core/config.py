"""Đọc và ghi %APPDATA%\\EzvizFloatCam\\config.json.

Trong RAM, config["rtsp"]["password"] là mật khẩu thật. Trên đĩa thì không bao giờ:
file chỉ có "password_dpapi", là mật khẩu đã mã hoá bằng Windows. File của bản 0.10
trở về trước ghi mật khẩu dạng đọc được, load_config() tự chuyển ngay lần mở đầu.

Ở hệ điều hành khác Windows không có DPAPI nên mật khẩu không được lưu.
"""

import base64
import copy
import json
import os
import sys
from pathlib import Path

from floatcam import APP_NAME
from floatcam.win import dpapi

DEFAULTS = {
    "rtsp": {
        "ip": "192.168.1.100",
        "port": 554,
        "username": "admin",
        "password": "",
        "stream_type": "sub",
        "channel": "ch1",
    },
    "window": {
        "width": 320,
        "height": 200,
        "pos_x": None,
        "pos_y": None,
        "opacity": 0.95,
        "corner_radius": 16,
        "on_top": "always",
        "on_top_hold_s": 15,
    },
    "autostart": False,
    "audio": {"muted": False},
    "recording": {"save_dir": ""},
    "motion": {
        "enabled": True,
        "sensitivity": "medium",
        "post_roll_s": 15,
        "stream_type": "main",
        "roi": None,
    },
    "retention": {"enabled": True, "max_gb": 20},
}

ON_TOP_ALWAYS = "always"
ON_TOP_MOTION = "motion"  # chỉ nổi lên khi có chuyển động

SECRET = "password_dpapi"  # tên khoá trên đĩa


def get_config_dir() -> Path:
    appdata = os.getenv("APPDATA")
    if appdata:
        return Path(appdata) / APP_NAME
    return Path.home() / f".{APP_NAME.lower()}"


def config_path() -> Path:
    return get_config_dir() / "config.json"


def get_app_icon_path() -> Path:
    """Icon đi kèm mã nguồn, hoặc nằm trong .exe (PyInstaller bung ra _MEIPASS)."""
    base = getattr(sys, "_MEIPASS", None) or Path(__file__).resolve().parents[3]
    return Path(base) / "assets" / "app_icon.ico"


def load_config() -> dict:
    """Đọc cấu hình, thiếu khoá nào thì lấy mặc định. File hỏng không làm chết ứng dụng."""
    path = config_path()
    stored = _read(path)
    config = _merge(DEFAULTS, stored)
    rtsp = config["rtsp"]
    if rtsp.get("password"):
        # File của bản cũ còn mật khẩu dạng đọc được: mã hoá rồi ghi đè ngay.
        rtsp.pop(SECRET, None)
        if dpapi.available:
            save_config(config)
    elif rtsp.get(SECRET):
        rtsp["password"] = _decrypt(rtsp[SECRET])
        if rtsp["password"]:
            del rtsp[SECRET]
    if not path.exists():
        save_config(config)
    return config


def get_on_top(config: dict) -> tuple[str, int]:
    """(chế độ nổi, số giây ở lại trên cùng sau chuyển động cuối), đã sửa giá trị lạ."""
    window = config.get("window", {})
    mode = ON_TOP_MOTION if window.get("on_top") == ON_TOP_MOTION else ON_TOP_ALWAYS
    try:
        hold_s = int(window.get("on_top_hold_s", 15))
    except (TypeError, ValueError):
        hold_s = 15
    return mode, max(3, min(300, hold_s))


def password_lost(config: dict) -> bool:
    """Có mật khẩu đã lưu nhưng không giải mã được, ví dụ chép config từ máy khác."""
    rtsp = config.get("rtsp", {})
    return bool(rtsp.get(SECRET)) and not rtsp.get("password")


def needs_setup(config: dict) -> bool:
    """Chưa từng nhập camera, hoặc phải nhập lại mật khẩu."""
    rtsp = config.get("rtsp", {})
    untouched = not rtsp.get("password") and rtsp.get("ip") == DEFAULTS["rtsp"]["ip"]
    return password_lost(config) or untouched


def save_config(config: dict) -> None:
    """Ghi ra file tạm rồi đổi tên, để mất điện giữa chừng không làm hỏng file cũ."""
    data = copy.deepcopy(config)
    rtsp = data.setdefault("rtsp", {})
    password = rtsp.get("password", "")
    rtsp["password"] = ""  # bản cũ đòi phải có khoá này
    if password:
        rtsp.pop(SECRET, None)
        secret = _encrypt(password)
        if secret:
            rtsp[SECRET] = secret
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, path)


def delete_config() -> None:
    """Xoá mọi thứ ứng dụng tự ghi trong thư mục cấu hình, và chỉ những thứ đó."""
    folder = get_config_dir()
    for name in ("config.json", "config.json.tmp", "config.json.hong"):
        (folder / name).unlink(missing_ok=True)
    try:
        folder.rmdir()  # chỉ xoá được khi đã trống: file lạ của người dùng được giữ
    except OSError:
        pass


def _read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("không phải một object")
        return data
    except FileNotFoundError:
        return {}
    except ValueError as e:  # gồm cả JSONDecodeError và UnicodeDecodeError
        print(f"[WARN] config.json hỏng, dùng mặc định: {type(e).__name__}")
        os.replace(path, path.with_name("config.json.hong"))
        return {}


def _merge(defaults: dict, stored: dict) -> dict:
    result = copy.deepcopy(defaults)
    for key, value in stored.items():
        if isinstance(result.get(key), dict):
            if isinstance(value, dict):
                result[key] = {**result[key], **value}
        else:
            result[key] = value
    return result


def _encrypt(password: str) -> str | None:
    if not dpapi.available:
        return None
    try:
        return base64.b64encode(dpapi.protect(password.encode("utf-8"))).decode("ascii")
    except OSError as e:
        # Thà lần sau hỏi lại mật khẩu còn hơn ghi nó ra đĩa dạng đọc được.
        print(f"[WARN] Windows không mã hoá được, mật khẩu không được lưu: {e}")
        return None


def _decrypt(secret: str) -> str:
    if not dpapi.available:
        return ""
    try:
        return dpapi.unprotect(base64.b64decode(secret)).decode("utf-8")
    except (OSError, ValueError, TypeError) as e:
        print(f"[WARN] Không giải mã được mật khẩu đã lưu: {type(e).__name__}")
        return ""
