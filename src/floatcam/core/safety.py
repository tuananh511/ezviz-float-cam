"""Những điều ứng dụng tự kiểm được về độ an toàn của camera.

Hai phần: `check_settings` chỉ nhìn cấu hình, không dùng mạng. `probe_camera` hỏi
đúng camera người dùng đã nhập một câu, như người lạ trong mạng sẽ hỏi: "cho xem hình,
tôi không có mật khẩu". Không gửi mật khẩu, không thử mật khẩu, không quét máy khác.
"""

import ipaddress
import os
import re
import socket
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from floatcam.core.rtsp import stream_path

TIMEOUT_S = 5
MAX_REPLY = 16 * 1024


class Level(Enum):
    OK = "ok"
    WARN = "warn"
    BAD = "bad"


@dataclass(frozen=True)
class Finding:
    level: Level
    title: str
    detail: str


# ---------- chỉ nhìn cấu hình ----------


def check_settings(rtsp_cfg: dict, save_dir: str = "") -> list[Finding]:
    found = [_password(rtsp_cfg.get("password") or "")]
    address = _address(rtsp_cfg.get("ip") or "")
    if address:
        found.append(address)
    cloud = cloud_folder(save_dir)
    if cloud:
        found.append(Finding(
            Level.WARN, f"Bản ghi nằm trong {cloud}",
            "Video sẽ được tải lên mạng. Không muốn vậy thì chọn thư mục khác ở tab Ghi hình.",
        ))
    return found


def _password(password: str) -> Finding:
    if not password:
        return Finding(Level.BAD, "Chưa có mật khẩu camera", "Nhập ở tab Kết nối.")
    if re.fullmatch(r"[A-Z]{6}", password):
        return Finding(
            Level.BAD, "Có vẻ đang dùng mã in trên tem camera",
            "Ai từng thấy tem hoặc hộp đều biết mã này, và sáu chữ hoa thì máy tính dò ra nhanh. "
            "Đổi trong app EZVIZ: Cài đặt thiết bị > Cài đặt quyền riêng tư > Đổi mật khẩu mã hoá.",
        )
    kinds = sum(bool(re.search(p, password)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^a-zA-Z\d]"))
    if len(password) < 10 or (kinds < 2 and len(password) < 16):
        return Finding(
            Level.WARN, "Mật khẩu camera còn ngắn hoặc đơn giản",
            "Nên từ 12 ký tự, có cả chữ và số, và không dùng lại ở nơi khác.",
        )
    return Finding(Level.OK, "Mật khẩu camera đủ dài", "Nhớ đừng dùng lại nó ở nơi khác.")


def _address(ip: str) -> Finding | None:
    try:
        public = ipaddress.ip_address(ip).is_global
    except ValueError:
        return None  # tên máy, không đoán
    if not public:
        return None
    return Finding(
        Level.BAD, "Camera đang ở địa chỉ Internet",
        "Cả thế giới gõ cửa được, không cần biết Wi-Fi. Tắt mở cổng (port forwarding) trên router.",
    )


def cloud_folder(save_dir: str) -> str | None:
    """Tên dịch vụ đám mây nếu thư mục nằm trong vùng được đồng bộ."""
    if not save_dir:
        return None
    folder = Path(save_dir)
    for name in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        root = os.environ.get(name)
        if root and folder.is_relative_to(root):
            return "OneDrive"
    for part in folder.parts:
        for service in ("OneDrive", "Dropbox", "Google Drive", "iCloudDrive"):
            if part.lower().startswith(service.lower()):
                return service
    return None


# ---------- hỏi camera ----------


def probe_camera(rtsp_cfg: dict, timeout: float = TIMEOUT_S) -> Finding:
    """Xin xem hình mà không đưa mật khẩu. Gọi từ luồng phụ vì có thể chờ vài giây."""
    ip, port = rtsp_cfg.get("ip", ""), int(rtsp_cfg.get("port", 554))
    url = f"rtsp://{ip}:{port}{stream_path(rtsp_cfg)}"
    request = f"DESCRIBE {url} RTSP/1.0\r\nCSeq: 1\r\nAccept: application/sdp\r\n\r\n"
    try:
        with socket.create_connection((ip, port), timeout=timeout) as s:
            s.sendall(request.encode("utf-8"))
            reply = _read_head(s)
    except (OSError, UnicodeError):
        return Finding(
            Level.WARN, "Không hỏi được camera",
            "Xem lại địa chỉ IP, và camera đã bật RTSP chưa.",
        )
    return judge_reply(reply)


def _read_head(s: socket.socket) -> str:
    data = b""
    while b"\r\n\r\n" not in data and len(data) < MAX_REPLY:
        chunk = s.recv(4096)
        if not chunk:
            break
        data += chunk
    return data.decode("latin-1")


def judge_reply(reply: str) -> Finding:
    first = re.match(r"RTSP/\d\.\d (\d{3})", reply)
    if not first:
        return Finding(
            Level.WARN, "Thiết bị trả lời lạ",
            "Địa chỉ này có thể không phải camera, hoặc sai cổng.",
        )
    status = first[1]
    if status == "200":
        return Finding(
            Level.BAD, "Camera cho xem mà KHÔNG cần mật khẩu",
            "Ai vào được Wi-Fi là xem được ngay. Tắt RTSP trong app EZVIZ cho tới khi đặt được mật khẩu.",
        )
    if status == "401":
        ways = {w.lower() for w in re.findall(r"^WWW-Authenticate:\s*(\w+)", reply, re.M | re.I)}
        if "digest" in ways:
            return Finding(
                Level.OK, "Camera có đòi mật khẩu",
                "Mật khẩu không bị gửi nguyên văn, nhưng hình thì vẫn không mã hoá.",
            )
        return Finding(
            Level.BAD, "Camera đòi mật khẩu nhưng nhận kiểu không che",
            "Ai nghe được mạng là đọc được mật khẩu. Cập nhật firmware, và đừng dùng mật khẩu này ở nơi khác.",
        )
    return Finding(
        Level.WARN, f"Chưa kết luận được (camera trả lời mã {status})",
        "Kiểm tra kết nối ở tab Kết nối trước, rồi thử lại.",
    )
