"""infra.yml copies jobs from python.yml; these checks keep the copies from drifting apart."""

import re
from pathlib import Path

WORKFLOWS = Path(__file__).parents[1] / ".github" / "workflows"
JOBS = ("hygiene", "format", "lint", "types", "test", "regression", "build", "scan", "publish", "metrics")


def job_blocks(name: str) -> dict[str, str]:
    text = (WORKFLOWS / name).read_text(encoding="utf-8")
    body = text[text.index("\njobs:\n") :]
    return {m.group(1): m.group(0) for m in re.finditer(r"^  ([a-z-]+):\n.*?(?=^  [a-z-]+:\n|\Z)", body, re.S | re.M)}


def pins(text: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for action, ref in re.findall(r"uses: ([\w.-]+/[\w./-]+)@(\S+)", text):
        found.setdefault(action, set()).add(ref)
    return found


def test_same_job_names() -> None:
    assert tuple(job_blocks("python.yml")) == JOBS
    assert tuple(job_blocks("infra.yml")) == JOBS


def test_hygiene_and_publish_are_exact_copies() -> None:
    python, infra = job_blocks("python.yml"), job_blocks("infra.yml")
    for job in ("hygiene", "publish"):
        assert infra[job] == python[job], job


def test_shared_actions_use_the_same_pinned_sha() -> None:
    python = pins((WORKFLOWS / "python.yml").read_text(encoding="utf-8"))
    infra = pins((WORKFLOWS / "infra.yml").read_text(encoding="utf-8"))
    assert set(infra) <= set(python), "infra.yml uses an action python.yml does not pin"
    for action, refs in infra.items():
        assert refs == python[action], action
        assert all(re.fullmatch(r"[0-9a-f]{40}", r) for r in refs), action


def test_permissions_are_minimal() -> None:
    for job, block in job_blocks("infra.yml").items():
        if job == "publish":
            assert "permissions:" not in block  # inherits the caller's token, as in python.yml
        else:
            assert "    permissions:\n      contents: read\n    outputs:" in block, job
