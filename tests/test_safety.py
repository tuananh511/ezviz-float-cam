"""Địa chỉ RTSP và các kiểm tra ở trang An toàn, với camera giả."""

import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
from PySide6.QtTest import QTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "sim"))
from fake_camera import FakeCamera  # noqa: E402

from floatcam.core import safety  # noqa: E402
from floatcam.core.rtsp import build_rtsp_url, mask_credentials  # noqa: E402
from floatcam.core.safety import Level, check_settings, probe_camera  # noqa: E402

PASSWORD = "p@ss/w:rd#100% ổn"


def rtsp(**changes):
    return {"ip": "192.168.1.9", "port": 554, "username": "admin", "password": PASSWORD,
            "stream_type": "sub", "channel": "ch1", **changes}


def levels(findings):
    return [f.level for f in findings]


def test_simple_url_is_the_same_as_before():
    assert build_rtsp_url(rtsp(password="ABCDEF")) == (
        "rtsp://admin:ABCDEF@192.168.1.9:554/h264/ch1/sub/av_stream")


def test_any_password_fits_in_the_url():
    parts = urlsplit(build_rtsp_url(rtsp()))
    assert (parts.hostname, parts.port) == ("192.168.1.9", 554)
    assert unquote(parts.password) == PASSWORD


def test_mask_hides_everything_before_the_address():
    for url in (build_rtsp_url(rtsp()), f"rtsp://admin:{PASSWORD}@192.168.1.9:554/x"):
        masked = mask_credentials(url)
        assert masked.startswith("rtsp://***:***@192.168.1.9:554")
        assert "admin" not in masked and "100" not in masked


@pytest.mark.parametrize("password, level", [
    ("", Level.BAD), ("ABCDEF", Level.BAD), ("abc123", Level.WARN), ("123456789012", Level.WARN),
    ("vuonrau2026xanh", Level.OK), ("contrauditrenduongdai", Level.OK),
])
def test_password_verdicts(password, level):
    assert levels(check_settings(rtsp(password=password))) == [level]


@pytest.mark.parametrize("ip, bad", [
    ("192.168.1.9", False), ("10.0.0.2", False), ("100.101.1.1", False),
    ("camera.local", False), ("8.8.8.8", True),
])
def test_public_address_is_flagged(ip, bad):
    found = check_settings(rtsp(ip=ip, password="vuonrau2026xanh"))
    assert (Level.BAD in levels(found)) is bad


def test_cloud_folder_is_flagged(monkeypatch, tmp_path):
    monkeypatch.setenv("OneDrive", str(tmp_path / "Đám mây"))
    assert safety.cloud_folder(str(tmp_path / "Đám mây" / "Videos")) == "OneDrive"
    assert safety.cloud_folder(str(tmp_path / "Dropbox (Nhà)" / "cam")) == "Dropbox"
    assert safety.cloud_folder(str(tmp_path / "Videos")) is None
    assert safety.cloud_folder("") is None


@pytest.fixture
def camera():
    cam = FakeCamera()
    yield cam
    cam.close()


@pytest.mark.parametrize("mode, level, word", [
    ("open", Level.BAD, "KHÔNG cần mật khẩu"), ("digest", Level.OK, "có đòi mật khẩu"),
    ("basic", Level.BAD, "không che"), ("missing", Level.WARN, "404"),
    ("garbage", Level.WARN, "lạ"), ("silent", Level.WARN, "lạ"),
])
def test_probe_verdicts(camera, mode, level, word):
    camera.mode = mode
    finding = probe_camera(rtsp(ip="127.0.0.1", port=camera.port))
    assert finding.level is level
    assert word in finding.title


def test_probe_never_sends_the_password(camera):
    probe_camera(rtsp(ip="127.0.0.1", port=camera.port))
    [request] = camera.requests
    assert request.startswith("DESCRIBE rtsp://127.0.0.1:")
    for secret in (PASSWORD, "admin", "Authorization"):
        assert secret not in request


def test_probe_reports_a_camera_that_is_off(camera):
    camera.close()
    finding = probe_camera(rtsp(ip="127.0.0.1", port=camera.port), timeout=1)
    assert "Không hỏi được" in finding.title


def test_page_shows_the_answer_and_forgets_it_when_the_camera_changes(camera, tmp_path):
    from floatcam.app.page_safety import SafetyPage

    form = rtsp(ip="127.0.0.1", port=camera.port)
    page = SafetyPage(lambda: form, lambda: str(tmp_path))
    camera.mode = "open"
    page.ask_button.click()
    assert not page.ask_button.isEnabled()
    for _ in range(100):
        if page.ask_button.isEnabled():
            break
        QTest.qWait(20)
    assert "KHÔNG cần mật khẩu" in page.findings[0].title
    form["ip"] = "192.168.1.9"
    page.refresh()
    assert "KHÔNG cần mật khẩu" not in page.findings[0].title
