"""Đưa cửa sổ lên trên cùng hoặc xuống dưới cùng mà không cướp bàn phím.

Qt chỉ bật tắt được "luôn ở trên" bằng cách dựng lại cửa sổ, làm nó nháy một cái. Ở
đây gọi thẳng Windows nên đổi được liên tục. Hệ điều hành khác thì không làm gì.
"""

import ctypes
import sys
from ctypes import wintypes

_TOPMOST = -1
_BOTTOM = 1  # cửa sổ đang "luôn ở trên" cũng thôi ở trên
_KEEP = 0x0001 | 0x0002 | 0x0010  # giữ kích thước, giữ vị trí, không lấy tiêu điểm
_SHOW_NO_FOCUS = 4  # SW_SHOWNOACTIVATE: mở lại từ thu nhỏ, không lấy tiêu điểm


def raise_on_top(hwnd: int) -> bool:
    return _place(hwnd, _TOPMOST)


def send_to_back(hwnd: int) -> bool:
    return _place(hwnd, _BOTTOM)


def restore(hwnd: int) -> None:
    if sys.platform == "win32":
        show = ctypes.WinDLL("user32").ShowWindow
        show.argtypes = [wintypes.HWND, ctypes.c_int]
        show(hwnd, _SHOW_NO_FOCUS)


def _place(hwnd: int, after: int) -> bool:
    if sys.platform != "win32":
        return False
    move = ctypes.WinDLL("user32").SetWindowPos
    move.argtypes = [wintypes.HWND, wintypes.HWND, *[ctypes.c_int] * 4, wintypes.UINT]
    move.restype = wintypes.BOOL
    return bool(move(hwnd, after, 0, 0, 0, 0, _KEEP))
