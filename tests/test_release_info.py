"""CHANGELOG quyết định release nào được tạo, nên đọc sai là phát hành sai."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from release_info import read  # noqa: E402

from floatcam import __version__  # noqa: E402

LOG = """# Nhật ký

## 1.2.0 - {state}

Mới nhất.

### Sửa lỗi

- Một lỗi.

## 1.1.0 - 2026-01-02

Cũ.
"""


def test_trial_and_final():
    assert read("1.2.0", LOG.format(state="bản thử")) == (
        False, "Mới nhất.\n\n### Sửa lỗi\n\n- Một lỗi.")
    assert read("1.2.0", LOG.format(state="2027-01-05"))[0] is True
    assert read("1.1.0", LOG.format(state="bản thử")) == (True, "Cũ.")


@pytest.mark.parametrize("version, state", [
    ("1.3.0", "bản thử"), ("1.2.0", "chưa phát hành"), ("1.2.0", "2027-13-05"), ("1.2", "bản thử"),
])
def test_unclear_changelog_stops_the_release(version, state):
    with pytest.raises(ValueError):
        read(version, LOG.format(state=state))


def test_this_repo_is_ready():
    read(__version__, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
