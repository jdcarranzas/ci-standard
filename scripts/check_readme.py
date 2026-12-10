"""Hygiene: README with the mandatory sections of STANDARD.md §5.

Usage: python check_readme.py [DIR]   (exit 1 if README.md is missing or a section is missing)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED = ("What it is", "Why", "How to run", "How it's tested", "Project status")
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")


def normalize(text: str) -> str:
    return text.replace("\u2019", "'").strip().lower()


def missing_sections(readme: str) -> list[str]:
    headings = [normalize(m.group(1)) for line in readme.splitlines() if (m := HEADING.match(line))]
    return [s for s in REQUIRED if not any(h.startswith(normalize(s)) for h in headings)]


def main(directory: str = ".") -> int:
    path = Path(directory) / "README.md"
    if not path.is_file():
        print(f"::error file={path}::README.md not found")
        return 1
    missing = missing_sections(path.read_text(encoding="utf-8"))
    for section in missing:
        print(f"::error file={path}::README is missing the section '{section}'")
    if not missing:
        print("README: all mandatory sections present")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
