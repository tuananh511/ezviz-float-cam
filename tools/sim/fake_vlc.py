"""libVLC giả: phát hình bằng đúng cơ chế callback mà StreamWidget dùng.

Khung hình đi qua ctypes và một luồng riêng, như libVLC thật, nên phần hiển thị và
phát hiện chuyển động được chạy thật. Không giải mã gì và không dùng mạng.
"""

import ctypes
import threading
import time
import types
from pathlib import Path

WIDTH, HEIGHT = 640, 360
scene = types.SimpleNamespace(frame=None, online=True)  # frame() trả về bytes RV32
opened: list[str] = []  # mọi địa chỉ được mở


class State:
    NothingSpecial, Opening, Playing, Stopped, Error = range(5)


class EventType:
    MediaPlayerEncounteredError = "error"
    MediaPlayerEndReached = "end"


cb = types.SimpleNamespace(
    VideoLockCb=ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)),
    VideoUnlockCb=ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p,
                                   ctypes.POINTER(ctypes.c_void_p)),
    VideoDisplayCb=ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p),
)


class Media:
    def __init__(self, url):
        self.url = url
        self.options = []

    def add_option(self, option):
        self.options.append(option)

    def release(self):
        pass


class MediaPlayer:
    def __init__(self):
        self._callbacks = self._format = self._media = self._thread = None
        self._stop = threading.Event()
        self._events = {}
        self._muted = False
        self._state = State.NothingSpecial

    def video_set_callbacks(self, *callbacks):
        self._callbacks = callbacks

    def video_set_format_callbacks(self, *callbacks):
        self._format = callbacks

    def event_manager(self):
        return types.SimpleNamespace(event_attach=self._events.__setitem__)

    def set_media(self, media):
        self._media = media

    def play(self):
        self.stop()
        opened.append(self._media.url)
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread and self._thread is not threading.current_thread():
            self._thread.join(2)
        self._thread = None
        self._state = State.Stopped

    def release(self):
        pass

    def get_state(self):
        return self._state

    def is_playing(self):
        return self._state == State.Playing

    def audio_set_mute(self, muted):
        self._muted = muted

    def audio_get_mute(self):
        return self._muted

    def _run(self):
        if not scene.online:
            self._state = State.Error
            if EventType.MediaPlayerEncounteredError in self._events:
                self._events[EventType.MediaPlayerEncounteredError](None)
            return
        target = next((o for o in self._media.options if ":sout=" in o), None)
        if target:
            self._record(Path(target.split("dst=")[1].rstrip("}")))
        elif self._callbacks:
            self._show()
        else:
            self._state = State.Playing

    def _record(self, path):
        self._state = State.Playing
        with path.open("wb") as f:
            while not self._stop.wait(0.05):
                f.write(b"khong phai video" * 256)

    def _show(self):
        lock, unlock, display, _opaque = self._callbacks
        chroma = ctypes.create_string_buffer(4)
        width, height = ctypes.c_uint(WIDTH), ctypes.c_uint(HEIGHT)
        pitch, lines = ctypes.c_uint(), ctypes.c_uint()
        opaque = ctypes.c_void_p()
        self._format[0](ctypes.byref(opaque), ctypes.cast(chroma, ctypes.c_void_p),
                        ctypes.byref(width), ctypes.byref(height), ctypes.byref(pitch),
                        ctypes.byref(lines))
        assert chroma.raw == b"RV32" and pitch.value == WIDTH * 4
        self._state = State.Playing
        while not self._stop.wait(0.08):
            if not scene.online:
                time.sleep(0.05)
                continue
            planes = (ctypes.c_void_p * 1)()
            lock(None, planes)
            frame = scene.frame()
            ctypes.memmove(planes[0], frame, len(frame))
            unlock(None, None, planes)
            display(None, None)
        self._format[1](None)


class Instance:
    def __init__(self, *_args):
        pass

    def media_player_new(self):
        return MediaPlayer()

    def media_new(self, url):
        return Media(url)

    def release(self):
        pass
