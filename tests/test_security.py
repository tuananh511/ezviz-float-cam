"""Mỗi test ở đây giữ một lời hứa trong SECURITY.md. Test đỏ thì sửa mã, đừng sửa test."""

import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
SOURCES = {p.relative_to(SRC).as_posix(): p.read_text(encoding="utf-8") for p in SRC.rglob("*.py")}


def users(pattern):
    return {name for name, text in SOURCES.items() if re.search(pattern, text, re.M)}


def test_only_the_safety_check_opens_its_own_connection():
    libraries = r"socket|ssl|http|urllib\.request|requests|httpx|ftplib|smtplib|telnetlib|asyncio"
    assert users(rf"^\s*(?:import|from) (?:{libraries})\b") == {"floatcam/core/safety.py"}
    assert users(r"QtNetwork|QtWebEngine") == set()


def test_only_vlc_receives_the_camera_password():
    """Địa chỉ có mật khẩu chỉ được dựng ở nơi đưa thẳng cho VLC."""
    assert users(r"\bbuild_rtsp_url\(") == {
        "floatcam/core/rtsp.py",  # nơi định nghĩa
        "floatcam/app/run.py",  # xem hình
        "floatcam/app/tray.py",  # xem hình sau khi đổi cài đặt
        "floatcam/app/recorder.py",  # ghi hình
        "floatcam/app/settings_dialog.py",  # nút Kiểm tra kết nối
    }


def test_every_web_address_is_known():
    known = {"github.com", "www.videolan.org"}  # cả hai chỉ mở bằng trình duyệt khi bấm
    found = {h for text in SOURCES.values() for h in re.findall(r"https?://([\w.-]+)", text)}
    assert found == known


def test_password_is_never_printed():
    for name, text in SOURCES.items():
        for line in re.findall(r"print\(.*", text):
            assert not re.search(r"password|rtsp_url\b(?!\))|_encrypt|secret", line), (name, line)


def test_no_listening_port_and_no_scan():
    """Ứng dụng không mở cổng cho máy khác vào và không quét mạng."""
    assert users(r"\.listen\(|\.bind\(|socketserver|HTTPServer") == set()
    assert SOURCES["floatcam/core/safety.py"].count("create_connection(") == 1


def test_no_admin_rights():
    assert users(r"HKEY_LOCAL_MACHINE|runas|ShellExecute") == set()
