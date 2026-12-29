"""Trang An toàn trong Cài đặt: nói thật tình trạng, và cho xoá dữ liệu trên máy."""

import threading

from PySide6.QtCore import QObject, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QPainter
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from floatcam import REPO_URL
from floatcam.core.safety import Finding, Level, check_settings, probe_camera
from floatcam.win import dpapi

SECURITY_DOC = f"{REPO_URL}/blob/main/SECURITY.md"

_COLORS = {Level.OK: "#30d158", Level.WARN: "#ff9f0a", Level.BAD: "#ff453a"}
_WORDS = {Level.OK: "Ổn", Level.WARN: "Nên xem lại", Level.BAD: "Cần sửa"}


class _Probe(QObject):
    """Chạy probe_camera ở luồng phụ. Tín hiệu đưa kết quả về luồng giao diện."""

    done = Signal(object)

    def start(self, rtsp_cfg: dict) -> None:
        threading.Thread(target=self._work, args=(rtsp_cfg,), daemon=True).start()

    def _work(self, rtsp_cfg: dict) -> None:
        finding = probe_camera(rtsp_cfg)
        try:
            self.done.emit(finding)
        except RuntimeError:
            pass  # hộp thoại đã đóng trong lúc chờ


class _Dot(QWidget):
    def __init__(self, level: Level):
        super().__init__()
        self._color = QColor(_COLORS[level])
        self.setFixedSize(10, 18)
        self.setAccessibleName(_WORDS[level])
        self.setToolTip(_WORDS[level])

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(self._color)
        p.drawEllipse(0, 4, 10, 10)


class SafetyPage(QWidget):
    wipe_confirmed = Signal()

    def __init__(self, get_rtsp, get_save_dir):
        super().__init__()
        self._get_rtsp = get_rtsp
        self._get_save_dir = get_save_dir
        self._probe: _Probe | None = None
        self._asked: tuple | None = None  # camera đã hỏi
        self._answer: Finding | None = None
        self.findings: list[Finding] = []

        self._card = QFrame()
        self._card.setObjectName("card")
        self._rows = QVBoxLayout(self._card)
        self._rows.setContentsMargins(14, 12, 14, 12)
        self._rows.setSpacing(12)

        self.ask_button = QPushButton("Hỏi thử camera")
        self.ask_button.clicked.connect(self.ask)
        ask_note = _note("Xin xem hình mà không đưa mật khẩu, như người lạ sẽ thử. "
                         "Chỉ hỏi camera bạn đã nhập.")
        ask_row = QHBoxLayout()
        ask_row.setContentsMargins(4, 0, 4, 0)
        ask_row.setSpacing(12)
        ask_row.addWidget(self.ask_button)
        ask_row.addWidget(ask_note, 1)

        truth = QLabel(
            "Hình từ camera về máy này không được mã hoá, và ứng dụng không đổi được điều đó. "
            "Nên ai đã vào được Wi-Fi nhà bạn thì vẫn có cách xem trộm, dù mật khẩu camera mạnh."
        )
        truth.setWordWrap(True)
        worst = QPushButton("Đọc các trường hợp xấu")
        worst.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(SECURITY_DOC)))
        truth_card = _card(truth, _buttons(worst))

        stored = QLabel(
            "Mật khẩu camera được mã hoá bằng Windows, chỉ tài khoản Windows này mở được."
            if dpapi.available else
            "Hệ điều hành này không mã hoá được, nên mật khẩu không được lưu."
        )
        stored.setWordWrap(True)
        self.wipe_button = QPushButton("Xoá dữ liệu trên máy…")
        self.wipe_button.clicked.connect(self._confirm_wipe)
        stored_card = _card(stored, _buttons(self.wipe_button))

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        lay.addWidget(_section("Tình trạng"))
        lay.addWidget(self._card)
        lay.addLayout(ask_row)
        lay.addWidget(_section("Điều nên biết"))
        lay.addWidget(truth_card)
        lay.addWidget(_section("Trên máy này"))
        lay.addWidget(stored_card)
        lay.addStretch(1)
        self.refresh()

    def refresh(self) -> None:
        rtsp = self._get_rtsp()
        self.findings = check_settings(rtsp, self._get_save_dir())
        if self._answer and self._asked == _camera(rtsp):
            self.findings.insert(0, self._answer)
        while self._rows.count():
            self._rows.takeAt(0).widget().deleteLater()
        for finding in self.findings:
            self._rows.addWidget(_finding_row(finding))
        # Qt chỉ tính dòng mới sau khi nó hiện ra, tức là ở vòng sự kiện sau.
        QTimer.singleShot(0, self, self._fit)

    def _fit(self) -> None:
        """Chữ xuống dòng làm trang cao lên: đòi đủ chỗ, không thì các dòng đè nhau."""
        self.setMinimumHeight(self.layout().heightForWidth(self.width()))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit()

    def ask(self) -> None:
        rtsp = self._get_rtsp()
        if not rtsp["ip"]:
            self._answer = Finding(Level.WARN, "Chưa có địa chỉ camera", "Nhập ở tab Kết nối.")
            self._asked = _camera(rtsp)
            self.refresh()
            return
        self.ask_button.setEnabled(False)
        self.ask_button.setText("Đang hỏi…")
        self._asked, self._answer = _camera(rtsp), None
        self._probe = _Probe()
        self._probe.done.connect(self._answered)
        self._probe.start({k: v for k, v in rtsp.items() if k != "password"})

    def _answered(self, finding: Finding) -> None:
        self._answer = finding
        self.ask_button.setEnabled(True)
        self.ask_button.setText("Hỏi lại")
        self.refresh()

    def _confirm_wipe(self) -> None:
        box = QMessageBox(
            QMessageBox.Icon.Warning, "Xoá dữ liệu trên máy",
            "Xoá mật khẩu camera, mọi cài đặt và mục khởi động cùng Windows?", parent=self,
        )
        box.setInformativeText("Ứng dụng sẽ thoát sau khi xoá. Video đã ghi được giữ nguyên.")
        wipe = box.addButton("Xoá và thoát", QMessageBox.ButtonRole.DestructiveRole)
        keep = box.addButton("Giữ lại", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(keep)
        box.exec()
        if box.clickedButton() is wipe:
            self.wipe_confirmed.emit()


def _camera(rtsp: dict) -> tuple:
    return rtsp["ip"], rtsp["port"], rtsp["channel"], rtsp["stream_type"]


def _section(text: str) -> QLabel:
    label = QLabel(text.upper())
    label.setObjectName("section")
    return label


def _note(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("rowHint")
    label.setWordWrap(True)
    return label


def _buttons(*buttons: QPushButton) -> QWidget:
    box = QWidget()
    row = QHBoxLayout(box)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(8)
    for b in buttons:
        row.addWidget(b)
    row.addStretch(1)
    return box


def _card(*widgets: QWidget) -> QFrame:
    card = QFrame()
    card.setObjectName("card")
    lay = QVBoxLayout(card)
    lay.setContentsMargins(14, 12, 14, 12)
    lay.setSpacing(10)
    for w in widgets:
        lay.addWidget(w)
    return card


def _finding_row(finding: Finding) -> QWidget:
    row = QWidget()
    lay = QHBoxLayout(row)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(10)
    lay.addWidget(_Dot(finding.level), 0, Qt.AlignmentFlag.AlignTop)
    text = QVBoxLayout()
    text.setSpacing(2)
    title = QLabel(finding.title)
    title.setWordWrap(True)
    text.addWidget(title)
    text.addWidget(_note(finding.detail))
    lay.addLayout(text, 1)
    return row
