import json
from pathlib import Path

import check_large_files
import check_module_size
import check_readme
import make_fixtures
import verify_self_test

FIXTURES = Path(__file__).parent / "fixtures"


def test_readme_sections() -> None:
    ok = (FIXTURES / "python-tool-ok" / "README.md").read_text(encoding="utf-8")
    assert check_readme.missing_sections(ok) == []
    broken = (FIXTURES / "python-tool-readme" / "README.md").read_text(encoding="utf-8")
    assert check_readme.missing_sections(broken) == ["How it's tested"]
    assert (
        check_readme.missing_sections(
            "# x\n## WHAT IT IS\n## why\n## How to run it\n## How it’s tested\n## Project status"
        )
        == []
    )


def test_readme_main(tmp_path: Path) -> None:
    assert check_readme.main(str(tmp_path)) == 1
    assert check_readme.main(str(FIXTURES / "python-tool-ok")) == 0


def test_large_files(tmp_path: Path) -> None:
    small, big = tmp_path / "a.txt", tmp_path / "b.bin"
    small.write_bytes(b"x" * 10)
    big.write_bytes(b"\0" * 2048)
    assert check_large_files.too_large([small, big], 1024) == [(big, 2048)]


def test_module_size_warns_only(tmp_path: Path) -> None:
    body = "\n".join(f"    x{i} = {i}" for i in range(70))
    (tmp_path / "m.py").write_text("def long():\n" + body + "\n", encoding="utf-8")
    warnings = check_module_size.warnings_for(tmp_path / "m.py", max_lines=400, max_function_lines=60)
    assert len(warnings) == 1 and "long has 71 lines" in warnings[0]
    assert check_module_size.main([str(tmp_path)]) == 0


def test_fixtures_are_in_sync(tmp_path: Path) -> None:
    """The committed variants are exactly what make_fixtures.py generates."""
    expected = make_fixtures.build(tmp_path)
    assert json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8")) == expected
    for name in make_fixtures.VARIANTS:
        generated = {
            p.relative_to(tmp_path / name): p.read_bytes() for p in (tmp_path / name).rglob("*") if p.is_file()
        }
        committed = {
            p.relative_to(FIXTURES / name): p.read_bytes() for p in (FIXTURES / name).rglob("*") if p.is_file()
        }
        assert generated == committed, name


def test_verify_self_test() -> None:
    expected = {
        "python-tool-ok": {"profile": "tool", "fails_at": None},
        "python-tool-lint": {"profile": "tool", "fails_at": "lint"},
    }
    good = {
        "ok": {"result": "success", "outputs": {"hygiene": "pass", "format": "pass", "lint": "pass"}},
        "lint": {
            "result": "success",
            "outputs": {"hygiene": "pass", "format": "pass", "lint": "fail", "types": "fail"},
        },
    }
    assert verify_self_test.verify(good, expected) == []
    wrong_gate = {"lint": {"result": "success", "outputs": {"hygiene": "pass", "format": "fail", "lint": "fail"}}}
    assert verify_self_test.verify(wrong_gate, expected) == [
        "python-tool-lint: gate format = fail before the expected failure at lint"
    ]
    not_failing = {"lint": {"result": "success", "outputs": {"hygiene": "pass", "format": "pass", "lint": "pass"}}}
    assert "expected lint = fail" in verify_self_test.verify(not_failing, expected)[0]
    red_ok = {"ok": {"result": "failure", "outputs": {"hygiene": "fail"}}}
    assert len(verify_self_test.verify(red_ok, expected)) == 2


def test_verify_self_test_checks_the_contract(tmp_path: Path) -> None:
    expected = {
        "python-tool-extra-generated": {
            "profile": "tool",
            "fails_at": None,
            "contract": {"extra": {"source": "generated"}},
        }
    }
    needs = {"extra-generated": {"result": "success", "outputs": {"metrics": "pass"}}}
    assert verify_self_test.verify(needs, expected, tmp_path) == [
        f"python-tool-extra-generated: no portfolio-metrics.json to check "
        f"({verify_self_test.contract_path(tmp_path, 'python-tool-extra-generated')})"
    ]
    path = tmp_path / "portfolio-metrics-tests-fixtures-python-tool-extra-generated" / "portfolio-metrics.json"
    assert verify_self_test.contract_path(tmp_path, "python-tool-extra-generated") == path
    path.parent.mkdir()
    path.write_text(json.dumps({"extra": {"source": "versioned"}}), encoding="utf-8")
    assert verify_self_test.verify(needs, expected, tmp_path) == [
        "python-tool-extra-generated: contract extra = {'source': 'versioned'}, expected {'source': 'generated'}"
    ]
    path.write_text(json.dumps({"extra": {"source": "generated"}}), encoding="utf-8")
    assert verify_self_test.verify(needs, expected, tmp_path) == []


def test_infra_job_ids_and_nested_contracts(tmp_path: Path) -> None:
    assert verify_self_test.job_id("infra-tool-ok") == "infra-ok"
    assert verify_self_test.job_id("python-service-vuln") == "vuln"
    expected = {
        "infra-tool-ok": {"profile": "tool", "fails_at": None, "contract": {"quality": {"tests": 3, "coverage": None}}}
    }
    needs = {"infra-ok": {"result": "success", "outputs": {"metrics": "pass"}}}
    path = verify_self_test.contract_path(tmp_path, "infra-tool-ok")
    path.parent.mkdir()
    path.write_text(json.dumps({"quality": {"tests": 3, "lint": "pass"}}), encoding="utf-8")
    assert verify_self_test.verify(needs, expected, tmp_path) == []
    path.write_text(json.dumps({"quality": {"tests": 6, "coverage": 0.5}}), encoding="utf-8")
    assert len(verify_self_test.verify(needs, expected, tmp_path)) == 1
