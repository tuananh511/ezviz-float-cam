"""Nút "Xoá dữ liệu trên máy": xoá thật, không ghi lại, không đụng tới video."""

from types import SimpleNamespace

import pytest

from floatcam.app import tray as tray_module
from floatcam.core import config as cfg


@pytest.fixture
def quiet(monkeypatch):
    shown = []
    for name in ("information", "warning"):
        monkeypatch.setattr(tray_module.QMessageBox, name, lambda *a, n=name: shown.append((n, a[2])))
    return shown


def make_window(config):
    window = SimpleNamespace(config=config, forget_settings=False, quit=False)
    window.request_quit = lambda: setattr(window, "quit", True)
    window.isVisible = lambda: True
    window.stream_widget = SimpleNamespace(is_playing=lambda: False)
    return window


def test_wipe_removes_config_and_autostart_then_quits(monkeypatch, tmp_path, qapp, quiet):
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    video = tmp_path / "Videos" / "a.mkv"
    video.parent.mkdir()
    video.write_bytes(b"x")
    config = cfg.load_config()
    config["recording"]["save_dir"] = str(video.parent)
    run_key = {"on": True}
    monkeypatch.setattr(tray_module.autostart, "is_autostart_enabled", lambda: run_key["on"])
    monkeypatch.setattr(tray_module.autostart, "set_autostart",
                        lambda on: run_key.update(on=on) or True)
    monkeypatch.setattr(qapp, "quit", lambda: None, raising=False)
    window = make_window(config)
    tray = tray_module.TrayIcon(window, qapp)
    tray._wipe()
    assert not (tmp_path / "roaming" / "EzvizFloatCam").exists()
    assert run_key == {"on": False}
    assert window.forget_settings and window.quit
    assert video.exists()
    [(kind, text)] = quiet
    assert kind == "information"
    assert str(video.parent) in text  # cấu hình đã mất, đây là lần cuối còn biết video ở đâu
    assert "RTSP" in text


def test_wipe_says_so_when_something_is_left(monkeypatch, tmp_path, qapp, quiet):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(tray_module.autostart, "is_autostart_enabled", lambda: True)
    monkeypatch.setattr(tray_module.autostart, "set_autostart", lambda on: False)
    monkeypatch.setattr(qapp, "quit", lambda: None, raising=False)
    tray = tray_module.TrayIcon(make_window(cfg.load_config()), qapp)
    tray._wipe()
    assert [kind for kind, _text in quiet] == ["warning"]
