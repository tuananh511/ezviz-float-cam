"""Điểm khởi chạy cho PyInstaller và khi chạy từ mã nguồn."""

import sys

from floatcam.__main__ import main

if __name__ == "__main__":
    sys.exit(main())
