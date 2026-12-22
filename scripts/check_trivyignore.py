"""Checks a .trivyignore: every exception needs a review date in Trivy's syntax (`exp:YYYY-MM-DD`) that has not passed.

Usage: python check_trivyignore.py [.trivyignore] [--today YYYY-MM-DD]
No file means no exceptions: exit 0. Exit 1 with one error per bad line.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import UTC, date, datetime
from pathlib import Path

EXP = re.compile(r"(?:^|\s)exp:(\S+)")


def problems(text: str, today: date) -> list[str]:
    errors: list[str] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        found = EXP.search(line)
        if found is None:
            errors.append(f"line {number}: '{line}' has no review date (add exp:YYYY-MM-DD)")
            continue
        try:
            expires = date.fromisoformat(found.group(1))
        except ValueError:
            errors.append(f"line {number}: '{line}' has an invalid date '{found.group(1)}' (use exp:YYYY-MM-DD)")
            continue
        if expires < today:
            errors.append(f"line {number}: '{line}' expired on {expires} (review it, then renew or delete it)")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", nargs="?", default=".trivyignore")
    parser.add_argument("--today", type=date.fromisoformat, default=datetime.now(UTC).date())
    args = parser.parse_args(argv)
    path = Path(args.path)
    if not path.is_file():
        print(f"{path}: not found, no exceptions")
        return 0
    errors = problems(path.read_text(encoding="utf-8"), args.today)
    for error in errors:
        print(f"::error file={path}::{error}")
    print(f"{path}: {'OK' if not errors else f'{len(errors)} invalid exception(s)'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
