"""Đọc, ghi cấu hình và mã hoá mật khẩu camera."""

import json

import pytest

from floatcam.core import config as cfg
from floatcam.win import dpapi

PASSWORD = "Mật-khẩu/thật#100%"


@pytest.fixture
def home(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    return tmp_path / "EzvizFloatCam"


@pytest.fixture
def crypto(monkeypatch):
    """Ngoài Windows thì thay DPAPI bằng bản giả đảo byte. Trên Windows dùng thật."""
    if not dpapi.available:
        monkeypatch.setattr(dpapi, "available", True)
        monkeypatch.setattr(dpapi, "protect", lambda b: b"X" + bytes(255 - c for c in b))

        def unprotect(b):
            if b[:1] != b"X":
                raise OSError("khoá của tài khoản khác")
            return bytes(255 - c for c in b[1:])

        monkeypatch.setattr(dpapi, "unprotect", unprotect)


def on_disk(home):
    return json.loads((home / "config.json").read_text(encoding="utf-8"))


def test_first_run_creates_defaults_and_asks_for_setup(home):
    config = cfg.load_config()
    assert config == cfg.DEFAULTS
    assert on_disk(home)["rtsp"]["ip"] == "192.168.1.100"
    assert cfg.needs_setup(config)


def test_password_survives_a_restart_but_is_not_readable_on_disk(home, crypto):
    config = cfg.load_config()
    config["rtsp"].update(ip="192.168.1.9", password=PASSWORD)
    cfg.save_config(config)
    text = (home / "config.json").read_text(encoding="utf-8")
    assert PASSWORD not in text and "100%" not in text
    again = cfg.load_config()
    assert again["rtsp"]["password"] == PASSWORD
    assert cfg.SECRET not in again["rtsp"]
    assert not cfg.needs_setup(again)


def test_plain_password_of_old_version_is_replaced_at_first_start(home, crypto):
    home.mkdir()
    old = {"rtsp": {"ip": "10.0.0.5", "port": 554, "username": "admin", "password": PASSWORD,
                    "stream_type": "sub", "channel": "ch1"}, "motion": {"roi": [0.5, 0, 1, 1]}}
    (home / "config.json").write_text(json.dumps(old, ensure_ascii=False), encoding="utf-8")
    config = cfg.load_config()
    assert config["rtsp"]["password"] == PASSWORD
    assert config["motion"]["roi"] == [0.5, 0, 1, 1]
    assert config["motion"]["enabled"] is True  # khoá thiếu lấy mặc định
    assert PASSWORD not in (home / "config.json").read_text(encoding="utf-8")
    assert on_disk(home)["rtsp"]["password"] == ""  # bản cũ vẫn đọc được file này
    assert not (home / "config.json.tmp").exists()


def test_password_from_another_machine_is_reported_and_kept_until_replaced(home, crypto):
    home.mkdir()
    foreign = "bGF5IHR1IG1heSBraGFj"
    (home / "config.json").write_text(
        json.dumps({"rtsp": {"ip": "10.0.0.5", cfg.SECRET: foreign}}), encoding="utf-8")
    config = cfg.load_config()
    assert config["rtsp"]["password"] == ""
    assert cfg.password_lost(config) and cfg.needs_setup(config)
    cfg.save_config(config)  # ví dụ người dùng chỉ kéo cửa sổ
    assert on_disk(home)["rtsp"][cfg.SECRET] == foreign
    config["rtsp"]["password"] = PASSWORD
    assert not cfg.password_lost(config)
    cfg.save_config(config)
    assert cfg.load_config()["rtsp"]["password"] == PASSWORD


def test_password_is_dropped_rather_than_written_plain(home, monkeypatch):
    def refuse(_data):
        raise OSError("không được")

    monkeypatch.setattr(dpapi, "available", True)
    monkeypatch.setattr(dpapi, "protect", refuse)
    cfg.save_config({"rtsp": {"ip": "10.0.0.5", "password": PASSWORD}})
    assert on_disk(home)["rtsp"] == {"ip": "10.0.0.5", "password": ""}


def test_broken_file_does_not_stop_the_app(home):
    home.mkdir()
    (home / "config.json").write_text("{ hỏng", encoding="utf-8")
    assert cfg.load_config() == cfg.DEFAULTS
    assert (home / "config.json.hong").exists()


def test_delete_removes_only_our_files(home):
    cfg.load_config()
    cfg.delete_config()
    assert not home.exists()
    cfg.load_config()
    (home / "ghi-chu.txt").write_text("của tôi", encoding="utf-8")
    cfg.delete_config()
    assert [p.name for p in home.iterdir()] == ["ghi-chu.txt"]
