"""Lần đầu mở, và máy chưa có VLC."""

import builtins
import io
import sys

from floatcam import __main__ as entry


def test_missing_vlc_is_explained_instead_of_crashing(monkeypatch):
    real = builtins.__import__

    def no_vlc(name, *args, **kwargs):
        if name == "vlc":
            raise FileNotFoundError("libvlc.dll")
        return real(name, *args, **kwargs)

    monkeypatch.delitem(sys.modules, "vlc", raising=False)
    monkeypatch.setattr(builtins, "__import__", no_vlc)
    monkeypatch.setattr(sys, "argv", ["EzvizFloatCam"])
    told = []
    monkeypatch.setattr(entry, "tell_vlc_missing", lambda: told.append(1))
    assert entry.main() == 1
    assert told == [1]


def test_vietnamese_log_line_does_not_crash_an_old_console(monkeypatch):
    raw = io.BytesIO()
    console = io.TextIOWrapper(raw, encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", console)
    monkeypatch.setattr(sys, "stderr", None)  # .exe không có console
    entry._safe_output()
    print("Không nạp được VLC")
    console.flush()
    assert "Không nạp được VLC" in raw.getvalue().decode("utf-8")
