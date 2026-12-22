"""Genera los fixtures que deben fallar a partir de `python-tool-ok` y de `infra-tool-ok` (un defecto por gate).

Uso: python tests/fixtures/make_fixtures.py   (reescribe las carpetas de variantes)
`expected.json` dice, para cada fixture, el perfil con que se corre y el gate donde debe fallar (null = pasa todo); con
`contract`, además, qué claves debe traer su `portfolio-metrics.json` (lo revisa el job `verify` del self-test).
"""

from __future__ import annotations

import json
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).parent
BASE = HERE / "python-tool-ok"
INFRA_BASE = HERE / "infra-tool-ok"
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


WRITE_EXTRA = '''"""Writes metrics.extra.json, as a regression does with what it measured in the run."""

import json
from pathlib import Path

CONTENT = {content}


def main() -> None:
    Path("metrics.extra.json").write_text(json.dumps(CONTENT) + "\\n", encoding="utf-8")


if __name__ == "__main__":
    main()
'''


def _regression_writes(root: Path, content: str) -> None:
    _write(root / "write_extra.py", WRITE_EXTRA.format(content=content))
    _append(root / "justfile", "    uv run python write_extra.py\n")


def extra_generated(root: Path) -> None:
    # Versionado y generado a la vez: el contrato debe traer el generado (precedencia).
    _write(root / "metrics.extra.json", '{"extra": {"source": "versioned"}}\n')
    _regression_writes(root, '{"extra": {"source": "generated"}}')


def extra_invalid(root: Path) -> None:
    _regression_writes(root, '{"unknown_key": 1}')


def _replace(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text, (path, old)
    _write(path, text.replace(old, new))


def infra_hygiene(root: Path) -> None:
    _replace(root / "README.md", "## Why\n", "## Reason\n")


def infra_format(root: Path) -> None:
    _append(root / "scripts" / "render.sh", "# trailing blanks \n")


def infra_lint(root: Path) -> None:
    _append(root / "scripts" / "render.sh", "echo $1\n")  # SC2086: unquoted


def infra_types(root: Path) -> None:
    _write(root / "config" / "settings.json", '{"name": "demo", "replicas": 2,}\n')


def infra_test(root: Path) -> None:
    _write(root / "tests" / "want.txt", "replicas:3\n")


def infra_regression(root: Path) -> None:
    _write(root / "expected" / "rendered.txt", "replicas:3\n")


def infra_build(root: Path) -> None:
    _replace(root / "versions.env", "BASE_IMAGE=", "OTHER_IMAGE=")  # build-args names BASE_IMAGE: not in the file


def infra_scan(root: Path) -> None:
    _append(root / ".trivyignore", "CVE-2000-0002\nCVE-2000-0003 exp:2020-01-01\n")  # no date; expired


VARIANTS: dict[str, tuple[str, str | None, Callable[[Path], None]]] = {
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
    "python-tool-extra-generated": ("tool", None, extra_generated),
    "python-tool-extra-invalid": ("tool", "metrics", extra_invalid),
    "infra-tool-hygiene": ("tool", "hygiene", infra_hygiene),
    "infra-tool-format": ("tool", "format", infra_format),
    "infra-tool-lint": ("tool", "lint", infra_lint),
    "infra-tool-types": ("tool", "types", infra_types),
    "infra-tool-test": ("tool", "test", infra_test),
    "infra-tool-regression": ("tool", "regression", infra_regression),
    "infra-tool-build": ("tool", "build", infra_build),
    "infra-tool-scan": ("tool", "scan", infra_scan),
    "infra-tool-metrics": ("tool", "metrics", metrics),
}
# null = the key must be absent. infra-tool-ok: only reports/junit.xml is counted (4 tests, 1 skipped), no coverage.
CONTRACTS: dict[str, dict[str, object]] = {
    "python-tool-extra-generated": {"extra": {"source": "generated"}},
    "infra-tool-ok": {"quality": {"tests": 3, "coverage": None}},
}


def build(target_root: Path = HERE) -> dict[str, dict[str, object]]:
    expected: dict[str, dict[str, object]] = {
        "python-tool-ok": {"profile": "tool", "fails_at": None},
        "infra-tool-ok": {"profile": "tool", "fails_at": None, "contract": CONTRACTS["infra-tool-ok"]},
    }
    for name, (profile, gate, apply) in VARIANTS.items():
        target = target_root / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(INFRA_BASE if name.startswith("infra-") else BASE, target, ignore=IGNORED)
        apply(target)
        expected[name] = {"profile": profile, "fails_at": gate}
        if name in CONTRACTS:
            expected[name]["contract"] = CONTRACTS[name]
    _write(target_root / "expected.json", json.dumps(expected, indent=2) + "\n")
    return expected


if __name__ == "__main__":
    build()
    sys.exit(0)
