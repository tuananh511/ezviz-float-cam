"""Địa chỉ RTSP của camera Ezviz."""

import re
from urllib.parse import quote


def stream_path(rtsp_cfg: dict) -> str:
    channel = rtsp_cfg.get("channel", "ch1")
    stream_type = rtsp_cfg.get("stream_type", "sub")
    return f"/h264/{channel}/{stream_type}/av_stream"


def build_rtsp_url(rtsp_cfg: dict) -> str:
    """Ví dụ: rtsp://admin:matkhau@192.168.1.100:554/h264/ch1/sub/av_stream

    Tên và mật khẩu được mã hoá phần trăm, VLC giải mã lại. Không làm vậy thì mật
    khẩu có dấu "/", "#" hay "%" không đăng nhập được. VLC tự bỏ phần này khỏi yêu
    cầu gửi đi, và trả lời kiểu Digest nếu camera hỗ trợ.
    """
    username = quote(rtsp_cfg.get("username") or "", safe="")
    password = quote(rtsp_cfg.get("password") or "", safe="")
    auth = f"{username}:{password}@" if username else ""
    return f"rtsp://{auth}{rtsp_cfg['ip']}:{rtsp_cfg.get('port', 554)}{stream_path(rtsp_cfg)}"


def mask_credentials(url: str) -> str:
    """Bỏ tên và mật khẩu trước khi in ra, phòng khi người dùng dán log để báo lỗi."""
    return re.sub(r"://.*@", "://***:***@", url)
