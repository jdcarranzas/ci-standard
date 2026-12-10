"""Regression harness: compares the current output with the stored expected value."""

import sys
from pathlib import Path

from fixture_ok import checksum

EXPECTED = Path(__file__).with_name("expected.txt")


def main() -> int:
    current = str(checksum(list(range(100))))
    expected = EXPECTED.read_text(encoding="utf-8").strip()
    print(f"current={current} expected={expected}")
    return 0 if current == expected else 1


if __name__ == "__main__":
    sys.exit(main())
