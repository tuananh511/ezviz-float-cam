"""Khi nào cửa sổ camera nằm trên các cửa sổ khác.

"always": luôn ở trên, dùng cờ của Qt. "motion": là cửa sổ thường, có chuyển động thì
nổi lên trên mà không cướp bàn phím. Sau chuyển động cuối hoặc lần dùng cuối một lúc
thì xuống dưới cùng.
"""

import time

from PySide6.QtCore import QObject, Qt, QTimer

from floatcam.core.config import ON_TOP_MOTION, get_on_top
from floatcam.win import zorder

RETRY_MS = 500


class OnTop(QObject):
    def __init__(self, window, motion, get_config):
        super().__init__(window)
        self._window = window
        self._motion = motion
        self._get_config = get_config
        self._follow_motion = False
        self._hold_s = 0
        self._present = False
        self._last_use = float("-inf")  # lần cuối người dùng rê, bấm, kéo cửa sổ
        self._retry = QTimer(self)
        self._retry.setInterval(RETRY_MS)
        self._retry.timeout.connect(self._lower)
        motion.presence_changed.connect(self._on_presence)

    def apply(self) -> None:
        """Gọi lúc mở và mỗi khi đổi cài đặt."""
        mode, hold_s = get_on_top(self._get_config())
        follow_motion = mode == ON_TOP_MOTION
        self._follow_motion, self._hold_s = follow_motion, hold_s
        self._retry.stop()
        self._present = False
        self._motion.watch(follow_motion, hold_s)
        flag = Qt.WindowType.WindowStaysOnTopHint
        if bool(self._window.windowFlags() & flag) == (not follow_motion):
            return
        shown = self._window.isVisible()
        self._window.setWindowFlag(flag, not follow_motion)  # Qt ẩn cửa sổ ở bước này
        if shown:
            self._window.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
            self._window.show()
            self._window.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, False)

    def used(self) -> None:
        """Người dùng vừa bấm hay thả chuột trên cửa sổ, ví dụ để kéo hoặc đổi cỡ."""
        if not self._follow_motion:
            return
        self._last_use = time.monotonic()
        self._raise()
        if not self._present:
            self._retry.start()

    def shown(self) -> None:
        """Cửa sổ vừa hiện lại từ khay trong lúc đang có chuyển động."""
        if self._present:
            self._raise()

    def _on_presence(self, present: bool) -> None:
        self._present = present
        if present:
            self._retry.stop()
            self._raise()
        else:
            self._retry.start()
            self._lower()

    def _raise(self) -> None:
        if not self._window.isVisible():
            return  # người dùng đã ẩn ở khay: tôn trọng, đừng tự hiện ra
        if self._window.isMinimized():
            zorder.restore(int(self._window.winId()))
        zorder.raise_on_top(int(self._window.winId()))

    def _lower(self) -> None:
        now = time.monotonic()
        if self._window.in_use():
            self._last_use = now
        if now - self._last_use < self._hold_s:
            return  # đang dùng hoặc vừa dùng xong: thử lại ở nhịp sau
        self._retry.stop()
        zorder.send_to_back(int(self._window.winId()))
