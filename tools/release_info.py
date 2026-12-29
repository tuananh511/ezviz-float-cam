"""Đọc phiên bản và ghi chú phát hành, để GitHub Actions tự tạo release.

    python tools/release_info.py <file ghi chú>

Dòng đầu mỗi mục trong CHANGELOG.md quyết định loại release:

    ## 0.12.0 - bản thử        -> pre-release
    ## 0.12.0 - 2027-01-05     -> bản chính thức

In ra `version=...` và `final=...` theo định dạng của $GITHUB_OUTPUT.
"""

import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRIAL = "bản thử"


def read(version: str, changelog: str) -> tuple[bool, str]:
    """Trả về (có phải bản chính thức, ghi chú). Báo ValueError nếu CHANGELOG chưa sẵn sàng."""
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"__version__ phải có dạng X.Y.Z, đang là {version!r}")
    match = re.search(
        rf"^## {re.escape(version)} - (.+?)[ \t]*\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    if not match:
        raise ValueError(f"CHANGELOG.md chưa có mục '## {version} - {TRIAL}'")
    state, notes = match[1], match[2].strip()
    if not notes:
        raise ValueError(f"Mục {version} trong CHANGELOG.md còn trống")
    if state == TRIAL:
        return False, notes
    try:
        date.fromisoformat(state)
    except ValueError:
        raise ValueError(
            f"Sau '## {version} - ' phải là '{TRIAL}' hoặc ngày dạng 2027-01-05, "
            f"đang là {state!r}") from None
    return True, notes


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    from floatcam import __version__

    try:
        final, notes = read(__version__, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    except ValueError as e:
        print(f"::error::{e}", file=sys.stderr)
        return 1
    Path(sys.argv[1]).write_text(notes + "\n", encoding="utf-8")
    print(f"version={__version__}")
    print(f"final={'true' if final else 'false'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
