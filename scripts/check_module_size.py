"""Lint (warning only): Python modules over N lines and functions over M lines.

Usage: python check_module_size.py [DIR] [--max-lines 400] [--max-function-lines 60]
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

SKIP = {".venv", "venv", ".git", "node_modules", "__pycache__", "build", "dist"}


def python_files(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.py") if not SKIP & set(p.relative_to(root).parts))


def warnings_for(path: Path, max_lines: int, max_function_lines: int) -> list[str]:
    text = path.read_text(encoding="utf-8")
    found: list[str] = []
    n_lines = len(text.splitlines())
    if n_lines > max_lines:
        found.append(f"::warning file={path}::{path} has {n_lines} lines (> {max_lines})")
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return found
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.end_lineno is not None:
            length = node.end_lineno - node.lineno + 1
            if length > max_function_lines:
                found.append(
                    f"::warning file={path},line={node.lineno}::{node.name} has {length} lines (> {max_function_lines})"
                )
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", nargs="?", default=".")
    parser.add_argument("--max-lines", type=int, default=400)
    parser.add_argument("--max-function-lines", type=int, default=60)
    args = parser.parse_args(argv)
    found = [
        w for p in python_files(Path(args.directory)) for w in warnings_for(p, args.max_lines, args.max_function_lines)
    ]
    print("\n".join(found) if found else "module size: ok")
    print(f"{len(found)} size warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
