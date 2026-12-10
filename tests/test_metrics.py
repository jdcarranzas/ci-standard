import json
from pathlib import Path

import metrics

JUNIT = '<testsuites><testsuite name="a" tests="3"/><testsuite name="b" tests="2"/></testsuites>'
COVERAGE = '<coverage line-rate="0.91234" branch-rate="0.8"></coverage>'
DIGEST = "sha256:" + "a" * 64


def args(tmp_path: Path, *extra: str) -> list[str]:
    (tmp_path / "junit.xml").write_text(JUNIT, encoding="utf-8")
    (tmp_path / "coverage.xml").write_text(COVERAGE, encoding="utf-8")
    return [
        "--repo", "someone/demo", "--commit", "abc1234", "--profile", "tool", "--standard-version", "v1",
        "--gates", '{"lint": "pass", "types": "pass", "regression": "fail", "scan": "warn"}',
        "--junit", str(tmp_path / "junit.xml"), "--coverage", str(tmp_path / "coverage.xml"),
        "--out", str(tmp_path / "m.json"), "--generated-at", "2026-12-10T00:00:00Z", *extra,
    ]  # fmt: skip


def test_builds_valid_metrics(tmp_path: Path) -> None:
    assert metrics.main(args(tmp_path, "--image-digest", DIGEST, "--image-size-mb", "52.1")) == 0
    data = json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))
    assert data["quality"] == {
        "lint": "pass", "types": "pass", "regression": "fail", "scan": "warn", "tests": 5, "coverage": 0.9123,
    }  # fmt: skip
    assert data["image"] == {"ref": "ci-image:abc1234", "digest": DIGEST, "size_mb": 52.1}
    assert metrics.validate(data) == []


def test_missing_gates_are_na_and_no_image_without_digest(tmp_path: Path) -> None:
    data = metrics.build_metrics(metrics.parse_args([*args(tmp_path)[:8], "--out", "x", "--gates", "{}"]))
    assert data["quality"] == {"lint": "n/a", "types": "n/a", "regression": "n/a", "scan": "n/a"}
    assert "image" not in data


def test_extra_file(tmp_path: Path) -> None:
    extra = tmp_path / "metrics.extra.json"
    extra.write_text(json.dumps({"extra": {"planted_truth_recovered": 6}, "evals": [{"name": "f1", "value": 0.9}]}))
    assert metrics.main(args(tmp_path, "--extra", str(extra))) == 0
    data = json.loads((tmp_path / "m.json").read_text(encoding="utf-8"))
    assert data["extra"] == {"planted_truth_recovered": 6}
    extra.write_text(json.dumps({"unknown": 1}))
    assert metrics.main(args(tmp_path, "--extra", str(extra))) == 1


def test_invalid_metrics_fail(tmp_path: Path) -> None:
    bad = args(tmp_path)
    bad[bad.index("--commit") + 1] = "NOT-A-SHA"
    assert metrics.main(bad) == 1
