"""Chế độ "chỉ nổi lên khi có chuyển động": luật lúc nào lên, lúc nào xuống."""

import sys

import pytest
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QWidget

from floatcam.app import on_top as on_top_module
from floatcam.app.motion_controller import ERROR_BACKOFF_S, MotionRecordingController
from floatcam.core.config import get_on_top
from test_motion_controller import CONFIG, Clock, FakeRecorder, FakeStream, make_frame


@pytest.mark.parametrize("window, expected", [
    ({}, ("always", 15)), ({"on_top": "motion", "on_top_hold_s": 60}, ("motion", 60)),
    ({"on_top": "lạ", "on_top_hold_s": "x"}, ("always", 15)), ({"on_top_hold_s": 0}, ("always", 3)),
])
def test_config_values(window, expected):
    assert get_on_top({"window": window}) == expected


# ---------- phát hiện ----------


def controller(enabled):
    stream, recorder, clock = FakeStream(), FakeRecorder(), Clock()
    config = {**CONFIG, "motion": {**CONFIG["motion"], "enabled": enabled}}
    ctrl = MotionRecordingController(stream, recorder, lambda: config, clock=clock)
    seen = []
    ctrl.presence_changed.connect(seen.append)

    def ticks(n, moving):
        for i in range(n):
            stream.frame = make_frame(100, (20 + 30 * (i % 3), 20, 50, 60) if moving else None)
            clock.advance(0.5)
            ctrl._tick()

    return ctrl, recorder, seen, ticks


def test_presence_works_with_auto_recording_off():
    ctrl, recorder, seen, ticks = controller(enabled=False)
    ctrl.watch(True, 5)
    ticks(6, moving=False)
    assert seen == []
    ticks(4, moving=True)
    assert seen == [True]
    ticks(8, moving=False)
    assert seen == [True]  # còn trong 5 giây
    ticks(6, moving=False)
    assert seen == [True, False]
    assert recorder.start_calls == []


def test_no_presence_signal_unless_asked():
    _ctrl, recorder, seen, ticks = controller(enabled=True)
    ticks(6, moving=False)
    ticks(4, moving=True)
    assert seen == [] and len(recorder.start_calls) == 1


def test_presence_still_works_while_recording_is_failing():
    ctrl, recorder, seen, ticks = controller(enabled=True)
    ctrl.watch(True, 5)
    recorder.fail_start = True
    ticks(6, moving=False)
    ticks(4, moving=True)
    ticks(14, moving=False)
    ticks(4, moving=True)
    assert 14 < ERROR_BACKOFF_S
    assert seen == [True, False, True]
    assert len(recorder.start_calls) == 1  # vẫn đang nghỉ sau lỗi


# ---------- cửa sổ ----------


class FakeMotion(QObject):
    presence_changed = Signal(bool)
    watching = None

    def watch(self, on, hold_s):
        self.watching = (on, hold_s)


class FakeWindow(QWidget):
    busy = False

    def in_use(self):
        return self.busy


@pytest.fixture
def setup(monkeypatch, qapp):
    calls = []
    for name in ("raise_on_top", "send_to_back", "restore"):
        monkeypatch.setattr(on_top_module.zorder, name, lambda _h, n=name: calls.append(n))
    window, motion = FakeWindow(), FakeMotion()
    window.setWindowFlags(Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
    config = {"window": {"on_top": "motion"}}
    on_top = on_top_module.OnTop(window, motion, lambda: config)
    on_top.apply()
    window.show()
    yield window, motion, config, on_top, calls
    window.close()


def test_rises_with_motion_and_sinks_after(setup):
    window, motion, _config, _on_top, calls = setup
    assert motion.watching == (True, 15)
    assert not window.windowFlags() & Qt.WindowStaysOnTopHint
    motion.presence_changed.emit(True)
    motion.presence_changed.emit(False)
    assert calls == ["raise_on_top", "send_to_back"]


@pytest.fixture
def clock(monkeypatch):
    clock = Clock()
    monkeypatch.setattr(on_top_module.time, "monotonic", clock)
    return clock


def test_time_starts_over_after_the_user_is_done(setup, clock):
    window, motion, _config, on_top, calls = setup
    motion.presence_changed.emit(True)
    window.busy = True
    motion.presence_changed.emit(False)  # hết giờ giữa lúc đang đổi cỡ
    clock.advance(60)
    on_top._retry.timeout.emit()
    window.busy = False
    clock.advance(14)
    on_top._retry.timeout.emit()
    assert calls == ["raise_on_top"] and on_top._retry.isActive()
    clock.advance(2)
    on_top._retry.timeout.emit()
    assert calls == ["raise_on_top", "send_to_back"] and not on_top._retry.isActive()


def test_resizing_a_quiet_window_keeps_it_up_for_a_while(setup, clock):
    _window, _motion, _config, on_top, calls = setup
    on_top.used()
    clock.advance(14)
    on_top._retry.timeout.emit()
    assert calls == ["raise_on_top"]
    clock.advance(2)
    on_top._retry.timeout.emit()
    assert calls == ["raise_on_top", "send_to_back"]


def test_using_the_window_changes_nothing_in_always_mode(setup):
    _window, _motion, config, on_top, calls = setup
    config["window"]["on_top"] = "always"
    on_top.apply()
    on_top.used()
    assert calls == [] and not on_top._retry.isActive()


def test_new_motion_cancels_the_pending_drop(setup):
    window, motion, _config, on_top, _calls = setup
    window.busy = True
    motion.presence_changed.emit(True)
    motion.presence_changed.emit(False)
    motion.presence_changed.emit(True)
    assert not on_top._retry.isActive()


def test_hidden_window_stays_hidden_but_rises_when_shown(setup):
    window, motion, _config, on_top, calls = setup
    window.hide()
    motion.presence_changed.emit(True)
    assert calls == [] and not window.isVisible()
    window.show()
    on_top.shown()
    assert calls == ["raise_on_top"]


def test_minimized_window_is_restored(setup):
    window, motion, _config, _on_top, calls = setup
    window.showMinimized()
    motion.presence_changed.emit(True)
    assert calls == ["restore", "raise_on_top"]


def test_switching_back_to_always(setup):
    window, motion, config, on_top, calls = setup
    config["window"]["on_top"] = "always"
    on_top.apply()
    assert motion.watching[0] is False
    assert window.windowFlags() & Qt.WindowStaysOnTopHint
    assert window.isVisible()
    assert calls == []


# ---------- Windows thật ----------


@pytest.mark.skipif(sys.platform != "win32", reason="cần Windows")
def test_real_windows_change_order_without_taking_focus():
    import ctypes
    from ctypes import wintypes

    from floatcam.win import zorder

    user32 = ctypes.WinDLL("user32")
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.GetWindow.restype = wintypes.HWND
    user32.GetForegroundWindow.restype = wintypes.HWND

    def make(title):
        # WS_POPUP | WS_VISIBLE, WS_EX_NOACTIVATE để test không cướp bàn phím
        return user32.CreateWindowExW(
            0x08000000, "STATIC", title, 0x90000000, 0, 0, 80, 60, None, None, None, None)

    def topmost(hwnd):
        return bool(user32.GetWindowLongW(wintypes.HWND(hwnd), -20) & 0x8)

    def above(a, b):
        while a:
            a = user32.GetWindow(wintypes.HWND(a), 2)
            if a == b:
                return True
        return False

    camera, other = make("camera"), make("other")
    try:
        focus = user32.GetForegroundWindow()
        assert zorder.raise_on_top(camera)
        assert topmost(camera) and above(camera, other)
        assert zorder.send_to_back(camera)
        assert not topmost(camera) and above(other, camera)
        assert user32.GetForegroundWindow() == focus
    finally:
        for hwnd in (camera, other):
            user32.DestroyWindow(wintypes.HWND(hwnd))
