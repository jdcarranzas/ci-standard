"""Hygiene: fail if a tracked file under DIR is larger than the limit (default 5 MB).

Usage: python check_large_files.py [DIR] [--limit-mb N]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def tracked_files(directory: str) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z", "--", directory], capture_output=True, check=True).stdout
    return [Path(raw.decode()) for raw in out.split(b"\0") if raw]


def too_large(paths: list[Path], limit_bytes: int) -> list[tuple[Path, int]]:
    return [(p, size) for p in paths if p.is_file() and (size := p.stat().st_size) > limit_bytes]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--limit-mb", type=float, default=5.0)
    args = parser.parse_args(argv)
    found = too_large(tracked_files(args.directory), int(args.limit_mb * 1024 * 1024))
    for path, size in found:
        print(f"::error file={path}::{path} is {size / 1024 / 1024:.1f} MB (limit {args.limit_mb:g} MB)")
    if not found:
        print(f"large files: none over {args.limit_mb:g} MB")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
