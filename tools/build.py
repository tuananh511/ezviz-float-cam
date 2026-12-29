"""Build dist/EzvizFloatCam.exe rồi chạy thử nó. Chạy trên Windows, từ gốc repo:

    pip install --require-hashes -r requirements-lock.txt
    python tools/build.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "EzvizFloatCam"

# Phần của Qt mà ứng dụng không dùng: bỏ ra cho file nhỏ.
UNUSED = ["PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtOpenGL",
          "PySide6.QtTest", "PySide6.QtSql", "tkinter", "pytest"]


def main() -> int:
    icon = ROOT / "assets" / "app_icon.ico"
    command = [
        sys.executable, "-m", "PyInstaller", str(ROOT / "src" / "main.py"),
        "--name", NAME, "--onefile", "--noconsole", "--noupx", "--noconfirm", "--clean",
        "--icon", str(icon),
        "--paths", str(ROOT / "src"),
        "--add-data", f"{icon}:assets",
        "--distpath", str(ROOT / "dist"),
        "--workpath", str(ROOT / "build"),
        "--specpath", str(ROOT / "build"),
    ]
    for name in UNUSED:
        command += ["--exclude-module", name]
    subprocess.run(command, check=True)

    exe = ROOT / "dist" / (f"{NAME}.exe" if sys.platform == "win32" else NAME)
    print(f"{exe.name}: {exe.stat().st_size / 1e6:.0f} MB")
    report = ROOT / "build" / "selftest.txt"
    report.unlink(missing_ok=True)
    code = subprocess.run([str(exe), "--selftest", str(report)], timeout=180, check=False).returncode
    print(report.read_text(encoding="utf-8") if report.exists() else "Không có kết quả chạy thử")
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
