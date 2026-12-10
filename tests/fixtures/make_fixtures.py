"""Genera los fixtures que deben fallar a partir de `python-tool-ok` (un defecto por gate).

Uso: python tests/fixtures/make_fixtures.py   (reescribe las carpetas de variantes)
`expected.json` dice, para cada fixture, el perfil con que se corre y el gate donde debe fallar (null = pasa todo).
"""

from __future__ import annotations

import json
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).parent
BASE = HERE / "python-tool-ok"
IGNORED = shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".coverage", "coverage.xml")
SIX_MB = 6 * 1024 * 1024
OLD_IMAGE = "python:3.7.0-slim@sha256:9d7187226f875b77adb835036936f93718174638132adcdfa1629844a4f26fa2"


def _append(path: Path, text: str) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def secret(root: Path) -> None:
    # Clave falsa con forma de clave genérica (gitleaks: generic-api-key). No es una credencial real.
    _write(root / "src" / "fixture_ok" / "settings.py", 'api_key = "Xq7vT2mL9pR4sW8zK1nB6cJ3hF5dG0yA"\n')


def bigfile(root: Path) -> None:
    path = root / "data" / "blob.bin"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\0" * SIX_MB)


def readme(root: Path) -> None:
    text = (root / "README.md").read_text(encoding="utf-8")
    _write(root / "README.md", text.replace("## How it's tested\n\n`just check` and `just regression`.\n\n", ""))


def format_(root: Path) -> None:
    _append(root / "src" / "fixture_ok" / "__init__.py", "\n\ndef mul(a:int,b:int)->int:\n    return a*b\n")


def lint(root: Path) -> None:
    path = root / "src" / "fixture_ok" / "__init__.py"
    text = path.read_text(encoding="utf-8")
    _write(path, text.replace('"""Fixture package: a couple of pure functions."""\n', '"""Fixture package."""\n\nimport os\n'))


def types(root: Path) -> None:
    _append(root / "src" / "fixture_ok" / "__init__.py", '\n\ndef broken() -> int:\n    return "not an int"\n')


def test(root: Path) -> None:
    _append(root / "tests" / "test_fixture.py", "\n\ndef test_fails_on_purpose() -> None:\n    assert add(2, 2) == 5\n")


def regression(root: Path) -> None:
    _write(root / "src" / "fixture_ok" / "expected.txt", "4190\n")


def vuln(root: Path) -> None:
    dockerfile = (
        f"FROM {OLD_IMAGE}\n"
        "COPY src /app/src\n"
        "ENV PYTHONPATH=/app/src\n"
        "USER nobody\n"
        'CMD ["python", "-c", "print(1)"]\n'
    )
    _write(root / "Dockerfile", dockerfile)


def metrics(root: Path) -> None:
    _write(root / "metrics.extra.json", '{"unknown_key": 1}\n')


VARIANTS: dict[str, tuple[str, str, Callable[[Path], None]]] = {
    "python-tool-secret": ("tool", "hygiene", secret),
    "python-tool-bigfile": ("tool", "hygiene", bigfile),
    "python-tool-readme": ("tool", "hygiene", readme),
    "python-tool-format": ("tool", "format", format_),
    "python-tool-lint": ("tool", "lint", lint),
    "python-tool-types": ("tool", "types", types),
    "python-tool-test": ("tool", "test", test),
    "python-tool-regression": ("tool", "regression", regression),
    "python-service-vuln": ("service", "scan", vuln),
    "python-tool-metrics": ("tool", "metrics", metrics),
}


def build(target_root: Path = HERE) -> dict[str, dict[str, str | None]]:
    expected: dict[str, dict[str, str | None]] = {"python-tool-ok": {"profile": "tool", "fails_at": None}}
    for name, (profile, gate, apply) in VARIANTS.items():
        target = target_root / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(BASE, target, ignore=IGNORED)
        apply(target)
        expected[name] = {"profile": profile, "fails_at": gate}
    _write(target_root / "expected.json", json.dumps(expected, indent=2) + "\n")
    return expected


if __name__ == "__main__":
    build()
    sys.exit(0)
