"""Self-test: checks that each fixture passed or failed exactly at the expected gate.

Reads the `needs` context of the self-test workflow (env NEEDS, JSON) and tests/fixtures/expected.json.
Each self-test job id is the fixture name without the `python-tool-` / `python-service-` prefix; for
`infra-tool-<x>` it is `infra-<x>`. A fixture with `contract` must also have those keys in its portfolio-metrics.json,
read from the folder in env CONTRACTS (download-artifact with pattern `portfolio-metrics-*`: one subfolder per
artifact). Nested objects are compared key by key and `null` means the key must be absent.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

GATES = ("hygiene", "format", "lint", "types", "test", "regression", "build", "scan", "publish", "metrics")
OK_VALUES = {"pass", "warn", "n/a", ""}
EXPECTED = Path(__file__).parents[1] / "tests" / "fixtures" / "expected.json"
FIXTURES_DIR = "tests/fixtures/"


def job_id(fixture: str) -> str:
    rest = fixture.split("-", 2)[2]
    return f"infra-{rest}" if fixture.startswith("infra-") else rest


def matches(actual: object, want: object) -> bool:
    if isinstance(want, dict):
        return isinstance(actual, dict) and all(matches(actual.get(k), v) for k, v in want.items())
    return actual == want


def check_fixture(fixture: str, expected_gate: str | None, job: dict[str, object]) -> list[str]:
    outputs = job.get("outputs") or {}
    assert isinstance(outputs, dict)
    gates = {g: str(outputs.get(g, "")) for g in GATES}
    errors: list[str] = []
    if expected_gate is None:
        if job.get("result") != "success":
            errors.append(f"{fixture}: expected success, job result was {job.get('result')}")
        errors += [f"{fixture}: gate {g} = {v}" for g, v in gates.items() if v not in OK_VALUES]
        return errors
    if gates[expected_gate] != "fail":
        errors.append(f"{fixture}: expected {expected_gate} = fail, got '{gates[expected_gate]}'")
    for gate in GATES[: GATES.index(expected_gate)]:
        if gates[gate] not in OK_VALUES:
            errors.append(f"{fixture}: gate {gate} = {gates[gate]} before the expected failure at {expected_gate}")
    return errors


def contract_path(contracts: Path, fixture: str) -> Path:
    """Same suffix as the reusable workflow: the working directory with every other character turned into '-'."""
    suffix = "".join(c if c.isalnum() or c == "_" else "-" for c in FIXTURES_DIR + fixture)
    return contracts / f"portfolio-metrics-{suffix}" / "portfolio-metrics.json"


def check_contract(fixture: str, want: dict[str, object], contracts: Path | None) -> list[str]:
    path = contract_path(contracts, fixture) if contracts else None
    if path is None or not path.is_file():
        return [f"{fixture}: no portfolio-metrics.json to check ({path})"]
    data = json.loads(path.read_text(encoding="utf-8"))
    return [f"{fixture}: contract {key} = {data.get(key)!r}, expected {value!r}" for key, value in want.items()
            if not matches(data.get(key), value)]  # fmt: skip


def verify(
    needs: dict[str, dict[str, object]], expected: dict[str, dict[str, Any]], contracts: Path | None = None
) -> list[str]:
    errors: list[str] = []
    checked = 0
    for fixture, spec in expected.items():
        job = needs.get(job_id(fixture))
        if job is None:
            continue  # fixture not wired in this version of the self-test
        checked += 1
        fixture_errors = check_fixture(fixture, spec["fails_at"], job)
        if "contract" in spec:
            fixture_errors += check_contract(fixture, spec["contract"], contracts)
        errors += fixture_errors
        want = "pass" if spec["fails_at"] is None else f"fail at {spec['fails_at']}"
        print(f"{'OK' if not fixture_errors else 'BAD':>3} {fixture}: expected {want}")
    if checked == 0:
        errors.append("no fixture was checked")
    return errors


def main() -> int:
    needs = json.loads(os.environ["NEEDS"])
    expected = json.loads(EXPECTED.read_text(encoding="utf-8"))
    contracts = os.environ.get("CONTRACTS")
    errors = verify(needs, expected, Path(contracts) if contracts else None)
    for error in errors:
        print(f"::error::{error}")
    print("self-test: OK" if not errors else f"self-test: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
