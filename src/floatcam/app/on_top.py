"""Khi nào cửa sổ camera nằm trên các cửa sổ khác.

"always": luôn ở trên, dùng cờ của Qt. "motion": là cửa sổ thường, có chuyển động thì
nổi lên trên mà không cướp bàn phím, yên một lúc thì xuống dưới cùng.
"""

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
        self._present = False
        self._retry = QTimer(self)
        self._retry.setInterval(RETRY_MS)
        self._retry.timeout.connect(self._lower)
        motion.presence_changed.connect(self._on_presence)

    def apply(self) -> None:
        """Gọi lúc mở và mỗi khi đổi cài đặt."""
        mode, hold_s = get_on_top(self._get_config())
        follow_motion = mode == ON_TOP_MOTION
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
        if self._window.in_use():
            return  # đang bấm, kéo hay mở hộp thoại: chờ xong đã
        self._retry.stop()
        zorder.send_to_back(int(self._window.winId()))
