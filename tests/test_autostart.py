"""Khởi động cùng Windows, với registry thật nhưng ở một khoá riêng cho test."""

import sys

import pytest

from floatcam.win import autostart

KEY = r"Software\EzvizFloatCam-Test\Run"

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="cần registry của Windows")


@pytest.fixture(autouse=True)
def own_key(monkeypatch):
    import winreg

    def clean():
        for path in (KEY, KEY.rpartition("\\")[0]):
            try:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, path)
            except FileNotFoundError:
                pass

    monkeypatch.setattr(autostart, "_RUN_KEY_PATH", KEY)
    clean()
    yield
    clean()


def test_works_when_windows_has_no_run_key_yet():
    assert not autostart.is_autostart_enabled()
    assert autostart.set_autostart(False)  # vốn đã tắt, không phải lỗi
    assert autostart.set_autostart(True)
    assert autostart.is_autostart_enabled()


def test_on_then_off_twice():
    assert autostart.set_autostart(True) and autostart.set_autostart(True)
    assert autostart.set_autostart(False) and autostart.set_autostart(False)
    assert not autostart.is_autostart_enabled()
