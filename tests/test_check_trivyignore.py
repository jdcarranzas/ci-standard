from datetime import date
from pathlib import Path

import check_trivyignore

TODAY = date(2026, 12, 22)


def test_valid_exceptions_and_comments_pass() -> None:
    text = "# reason, owner\nCVE-2026-1 exp:2027-01-21\n\nCVE-2026-2 exp:2026-12-22  # due today: still valid\n"
    assert check_trivyignore.problems(text, TODAY) == []


def test_missing_invalid_and_expired_dates_fail() -> None:
    text = (
        "CVE-2026-1\nCVE-2026-2 exp:2026-13-01\nCVE-2026-3 exp:2026-12-21\n"
        "CVE-2026-4 # exp:2099-01-01 only in a comment\n"
    )
    errors = check_trivyignore.problems(text, TODAY)
    assert [e.split(":")[0] for e in errors] == ["line 1", "line 2", "line 3", "line 4"]
    assert "no review date" in errors[0] and "invalid date" in errors[1] and "expired on 2026-12-21" in errors[2]


def test_main(tmp_path: Path) -> None:
    assert check_trivyignore.main([str(tmp_path / ".trivyignore")]) == 0  # no file, no exceptions
    (tmp_path / ".trivyignore").write_text("CVE-2026-1 exp:2026-01-01\n", encoding="utf-8")
    assert check_trivyignore.main([str(tmp_path / ".trivyignore"), "--today", "2026-12-22"]) == 1
    assert check_trivyignore.main([str(tmp_path / ".trivyignore"), "--today", "2025-12-22"]) == 0
