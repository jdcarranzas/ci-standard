"""Builds portfolio-metrics.json (schemas/portfolio-metrics.v1.schema.json) from the CI job results and validates it.

Usage (from the `metrics` job):
  python metrics.py --repo OWNER/REPO --commit SHA --profile tool --standard-version v1 \
      --gates '{"lint": "pass", "types": "pass", "regression": "pass", "scan": "warn"}' \
      [--junit junit.xml] [--coverage coverage.xml] [--image-ref REF --image-digest sha256:... --image-size-mb 52.1] \
      [--extra metrics.extra.json] --out portfolio-metrics.json
Exit 1 if the result does not validate against the schema.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCHEMA = Path(__file__).parents[1] / "schemas" / "portfolio-metrics.v1.schema.json"
GATES = ("lint", "types", "regression", "scan")
GATE_VALUES = {"pass", "fail", "warn", "planned", "n/a"}
EXTRA_KEYS = {"evals", "graph", "extra"}
DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")


def count_tests(junit: Path) -> int:
    root = ET.parse(junit).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    return sum(int(s.get("tests", 0)) for s in suites)


def coverage_rate(coverage: Path) -> float:
    return round(float(ET.parse(coverage).getroot().get("line-rate", 0.0)), 4)


def gate(value: str | None) -> str:
    value = (value or "").strip()
    return value if value in GATE_VALUES else "n/a"


def read_extra(path: Path | None) -> dict[str, Any]:
    if path is None or not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) - EXTRA_KEYS:
        raise ValueError(f"{path}: only the keys {sorted(EXTRA_KEYS)} are allowed")
    return data


def build_metrics(args: argparse.Namespace) -> dict[str, Any]:
    gates = json.loads(args.gates or "{}")
    quality: dict[str, Any] = {name: gate(gates.get(name)) for name in GATES}
    if args.junit and Path(args.junit).is_file():
        quality["tests"] = count_tests(Path(args.junit))
    if args.coverage and Path(args.coverage).is_file():
        quality["coverage"] = coverage_rate(Path(args.coverage))
    metrics: dict[str, Any] = {
        "schema": "portfolio-metrics/v1",
        "repo": args.repo,
        "commit": args.commit,
        "generated_at": args.generated_at or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "standard_version": args.standard_version,
        "profile": args.profile,
        "quality": quality,
    }
    if args.image_digest and DIGEST.match(args.image_digest):
        image: dict[str, Any] = {"ref": args.image_ref or f"ci-image:{args.commit}", "digest": args.image_digest}
        if args.image_size_mb:
            image["size_mb"] = float(args.image_size_mb)
        metrics["image"] = image
    metrics.update(read_extra(Path(args.extra) if args.extra else None))
    return metrics


def validate(metrics: dict[str, Any], schema_path: Path = SCHEMA) -> list[str]:
    from jsonschema import Draft202012Validator, FormatChecker

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in validator.iter_errors(metrics)]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    for name in ("--repo", "--commit", "--profile", "--out"):
        parser.add_argument(name, required=True)
    for name in ("--standard-version", "--gates", "--junit", "--coverage", "--image-ref", "--image-digest",
                 "--image-size-mb", "--extra", "--generated-at"):  # fmt: skip
        parser.add_argument(name)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        metrics = build_metrics(args)
    except (ValueError, json.JSONDecodeError, ET.ParseError) as exc:
        print(f"::error::portfolio-metrics: {exc}")
        return 1
    Path(args.out).write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    errors = validate(metrics)
    for error in errors:
        print(f"::error::portfolio-metrics.json invalid: {error}")
    print(json.dumps(metrics, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
