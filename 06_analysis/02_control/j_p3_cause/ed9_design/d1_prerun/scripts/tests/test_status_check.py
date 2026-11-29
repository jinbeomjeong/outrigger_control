"""Tests of ``status_check.py`` on synthetic reports (no stored result is read).

The producer-shape tests make the reports with the real ``compare_identity.py``,
``compare_selection.py``, ``scan_d1_step_rows.py`` and ``tools/verif/step_check.py``
(subprocess, CWD elsewhere), so the cell names of ``expected_status_r2.json`` are checked
against the keys the producers write.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
import status_check  # noqa: E402

TOOL = SCRIPTS / "status_check.py"
REAL_TABLE = SCRIPTS / "expected_status_r2.json"
SENTINEL = 987654321
"""An actual value no expected table holds; it must never reach stdout or the report."""
STEP_CHECK = Path(r"C:\Users\jinbeom\.claude\tools\verif\step_check.py")
"""The shared verif tool the runner calls (read and run only, never changed here)."""
RUNNER_ROW_ORDER = [
    "step_check_r3a_off_a756d5cc", "step_check_r3b_on_a756d5cc",
    "scan_same_shape_off", "c1", "c2", "c3", "c4", "c5", "c6a", "c6b", "c6c", "c7", "c8",
    "c9", "x1", "x2", "x3_off_plain", "x3_on_plain", "x3_on_trace", "x4"]
REF_COMMIT, NEW_COMMIT = "1" * 40, "2" * 40


def _run(script: Path, args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(script), *map(str, args)],
                          cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          check=False)


def _write_json(path: Path, document: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def _table(rows: list[dict]) -> dict:
    return {"schema": status_check.TABLE_SCHEMA, "rows": rows}


def _row(name: str, report: str, cells: dict) -> dict:
    return {"name": name, "report": report, "basis": "test", "cells": cells}


@pytest.fixture
def world(tmp_path: Path) -> dict:
    """A reports root with two hand-made reports and a CWD apart from it."""
    root = tmp_path / "cmp"
    _write_json(root / "a.json", {"status": "identical",
                                  "counts": {"compared": 7, "differing": 0,
                                             "other": SENTINEL}})
    _write_json(root / "b.json", {"status": "as_expected",
                                  "counts": {"compared": 59, "allowed": None}})
    cwd = tmp_path / "elsewhere"
    cwd.mkdir()
    return {"root": root, "cwd": cwd, "tmp": tmp_path}


def _check(world: dict, rows: list[dict], *extra: str) -> tuple[int, str, Path]:
    table = _write_json(world["tmp"] / "table.json", _table(rows))
    out = world["tmp"] / "out" / "status_check.json"
    done = _run(TOOL, ["--expected", table, "--reports-root", world["root"], *extra,
                       "--out", out], world["cwd"])
    return done.returncode, done.stdout, out


def test_all_cells_match(world: dict) -> None:
    code, stdout, out = _check(world, [
        _row("a", "a.json", {"status": "identical", "counts.compared": 7,
                             "counts.differing": 0}),
        _row("b", "b.json", {"status": "as_expected", "counts.allowed": None})])
    assert code == status_check.EXIT_MATCH
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["status"] == "match"
    assert report["counts"] == {"rows": 2, "cells": 5, "matched": 5, "mismatched": 0,
                                "unresolved": 0, "missing_reports": 0}
    assert [row["row_match"] for row in report["rows"]] == [True, True]
    assert all(len(row["sha256"]) == 64 for row in report["rows"])
    assert json.loads(stdout.splitlines()[-1])["status"] == "match"


def test_mismatch_names_the_cell_and_never_the_value(world: dict) -> None:
    code, stdout, out = _check(world, [
        _row("a", "a.json", {"status": "identical", "counts.other": 5}),
        _row("b", "b.json", {"status": "identical"})])
    assert code == status_check.EXIT_MISMATCH
    report_text = out.read_text(encoding="utf-8")
    report = json.loads(report_text)
    assert report["status"] == "mismatch"
    assert report["mismatched_cells"] == ["a:counts.other", "b:status"]
    assert report["unresolved_cells"] == []
    for text in (stdout, report_text):
        assert str(SENTINEL) not in text
        assert "as_expected" not in text  # b's actual status
    last = json.loads(stdout.splitlines()[-1])
    assert last["mismatched_cells"] == ["a:counts.other", "b:status"]


@pytest.mark.parametrize("expected", [7.0, True, "7", [7]])
def test_equality_is_exact_json(world: dict, expected: object) -> None:
    code, _, _ = _check(world, [_row("a", "a.json", {"counts.compared": expected})])
    assert code == status_check.EXIT_MISMATCH


def test_missing_report_and_cell_are_input_errors_with_a_record(world: dict) -> None:
    code, stdout, out = _check(world, [
        _row("a", "a.json", {"counts.nothing_here": 0, "status": "identical"}),
        _row("c", "c.json", {"status": "identical"})])
    assert code == status_check.EXIT_INPUT
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["status"] == "input_error"
    assert report["unresolved_cells"] == ["a:counts.nothing_here", "c:status"]
    assert report["counts"]["missing_reports"] == 1
    problems = {(row["name"], cell["cell"]): cell.get("problem")
                for row in report["rows"] for cell in row["cells"]}
    assert problems[("a", "counts.nothing_here")] == "cell missing"
    assert problems[("c", "status")] == "report missing"
    assert report["rows"][0]["row_match"] is None
    assert json.loads(stdout.splitlines()[-1])["status"] == "input_error"


def test_a_mismatch_beside_a_missing_cell_is_still_an_input_error(world: dict) -> None:
    code, _, out = _check(world, [_row("a", "a.json", {"status": "differs",
                                                       "counts.none": 1})])
    assert code == status_check.EXIT_INPUT
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["mismatched_cells"] == ["a:status"]
    assert report["unresolved_cells"] == ["a:counts.none"]


def test_through_checks_the_rows_up_to_that_row(world: dict) -> None:
    rows = [_row("a", "a.json", {"status": "identical"}),
            _row("later", "not_yet.json", {"status": "identical"})]
    code, _, out = _check(world, rows, "--through", "a")
    assert code == status_check.EXIT_MATCH
    report = json.loads(out.read_text(encoding="utf-8"))
    assert [row["name"] for row in report["rows"]] == ["a"]
    assert report["inputs"]["through"] == "a"


def test_unknown_through_writes_nothing(world: dict) -> None:
    code, stdout, out = _check(world, [_row("a", "a.json", {"status": "identical"})],
                               "--through", "zz")
    assert code == status_check.EXIT_INPUT
    assert not out.exists()
    assert "names no row" in json.loads(stdout.splitlines()[-1])["reason"]


def test_existing_out_is_refused_and_kept(world: dict) -> None:
    rows = [_row("a", "a.json", {"status": "identical"})]
    first, _, out = _check(world, rows)
    assert first == status_check.EXIT_MATCH
    before = out.read_bytes()
    again, stdout, _ = _check(world, rows)
    assert again == status_check.EXIT_INPUT
    assert out.read_bytes() == before
    assert "exists" in json.loads(stdout.splitlines()[-1])["reason"]


@pytest.mark.parametrize("bad_table", [
    {"schema": "other/1", "rows": [_row("a", "a.json", {"status": "identical"})]},
    _table([]),
    _table([_row("a", "a.json", {})]),
    _table([{"name": "a", "report": "a.json", "cells": {"status": "identical"}}]),
    _table([_row("a", "C:/abs/a.json", {"status": "identical"})]),
    _table([_row("a", "../a.json", {"status": "identical"})]),
    _table([_row("a", "a.json", {"status": "identical"}),
            _row("a", "b.json", {"status": "identical"})]),
    _table([_row("a", "a.json", {"status": "identical"}),
            _row("b", "a.json", {"status": "identical"})]),
])
def test_invalid_tables_write_nothing(world: dict, bad_table: dict) -> None:
    table = _write_json(world["tmp"] / "bad.json", bad_table)
    out = world["tmp"] / "out" / "bad_out.json"
    done = _run(TOOL, ["--expected", table, "--reports-root", world["root"], "--out", out],
                world["cwd"])
    assert done.returncode == status_check.EXIT_INPUT
    assert not out.exists()


def test_reports_root_must_exist(world: dict) -> None:
    table = _write_json(world["tmp"] / "t.json",
                        _table([_row("a", "a.json", {"status": "identical"})]))
    out = world["tmp"] / "out" / "o.json"
    done = _run(TOOL, ["--expected", table, "--reports-root", world["tmp"] / "no_such",
                       "--out", out], world["cwd"])
    assert done.returncode == status_check.EXIT_INPUT
    assert not out.exists()


def test_real_table_rows_follow_the_runner_order() -> None:
    rows = status_check.load_table(REAL_TABLE)
    assert [row.name for row in rows] == RUNNER_ROW_ORDER
    assert all(row.report == f"{row.name}.json" for row in rows)
    assert all(row.basis for row in rows)


# --- producer shape: reports written by the real producers ------------------------------

def _line(seed: int, commands: str, *, is_step_line: bool = False) -> dict:
    warnings = ["INFO_HEAD_PRESSURE_FAULT_REASON:FL:D1_step"] if is_step_line else []
    return {"job": {"setting": "V0", "seed": seed, "mask": "0xFFFF", "t4h_dir": "x"},
            "commands_sha256": commands, "final_phase": "DONE",
            "events": [[1.0, "WARN_SLOW:FL"]], "event_names": ["WARN_SLOW"],
            "event_output": {"warnings": warnings, "fault_events": []},
            "controller_tag": "final_C4G2_LAS_K1_ED8"}


def _jsonl(path: Path, lines: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    return path


@pytest.fixture
def producer_world(tmp_path: Path) -> dict:
    """scan / compare_identity / compare_selection reports from the real scripts."""
    data, cmp, cwd = tmp_path / "data", tmp_path / "cmp", tmp_path / "elsewhere"
    cwd.mkdir()
    off_lines = [_line(seed, f"h{seed}", is_step_line=seed == 0) for seed in range(4)]
    off = _jsonl(data / "off.jsonl", off_lines)
    off_copy = _jsonl(data / "off_copy.jsonl", off_lines)
    on = _jsonl(data / "on.jsonl", [_line(0, "changed")] + off_lines[1:])
    steps = [
        (SCRIPTS / "scan_d1_step_rows.py",
         ["--rows", off, "--group", "g", "--out", cmp / "scan.json"]),
        (SCRIPTS / "compare_identity.py",
         ["--stored", off, "--new", off_copy, "--out", cmp / "ident.json"]),
        (SCRIPTS / "compare_identity.py",
         ["--stored", off, "--new", on, "--allowed-from", cmp / "scan.json",
          "--allowed-group", "g", "--require-allowed-change", "--out", cmp / "allowed.json"]),
    ]
    for commit, name in ((REF_COMMIT, "ref_sel.json"), (NEW_COMMIT, "new_sel.json")):
        _write_json(data / name, {"status": "frozen", "run_commit": commit, "layers": {},
                                  "inputs": {"v0_rows": [{"outputs": [{"path": str(off)}]}]}})
    steps.append((SCRIPTS / "compare_selection.py",
                  ["--reference", data / "ref_sel.json", "--new", data / "new_sel.json",
                   "--expect-status", "frozen", "--expect-run-commit-change", REF_COMMIT,
                   NEW_COMMIT, "--out", cmp / "selection.json"]))
    for script, args in steps:
        done = _run(script, args, cwd)
        assert done.returncode == 0, done.stdout + done.stderr
    _write_step_check_report(data, cmp, cwd)
    return {"cmp": cmp, "cwd": cwd, "tmp": tmp_path}


def _write_step_check_report(data: Path, cmp: Path, cwd: Path) -> None:
    """A step_check report of one unreadable ``.done`` with a second required step missing.

    step_check writes its report and exits 1 on findings; the runner then stops at the exit
    code, and a resumed run stops at the report's cells (re-audit 5 M5-1)."""
    step_root = data / "r3x"
    step_root.mkdir(parents=True)
    (step_root / "ho_v0.done").write_text("{}", encoding="utf-8")
    done = _run(STEP_CHECK, [step_root / "*.done", "--form", "step_ed9", "--expect-commit",
                             "a" * 40, "--require-steps", "ho_v0,ho_aa2",
                             "--out", cmp / "step_check.json", "--format", "json",
                             "--no-clobber"], cwd)
    assert done.returncode == 1, done.stdout + done.stderr


def test_producer_reports_match_their_expected_counts(producer_world: dict) -> None:
    rows = [
        _row("scan", "scan.json", {"groups.g.lines": 4, "groups.g.error_lines": 0,
                                   "groups.g.d1_step_lines": 1}),
        _row("ident", "ident.json", {"status": "identical", "counts.compared": 4,
                                     "counts.differing": 0}),
        _row("allowed", "allowed.json", {
            "status": "as_expected", "counts.compared": 4, "counts.differing": 1,
            "counts.allowed": 1, "counts.allowed_unchanged": 0,
            "counts.differing_outside_allowed": 0}),
        _row("selection", "selection.json", {"status": "identical",
                                             "counts.reference_jobs": 4,
                                             "counts.new_jobs": 4})]
    table = _write_json(producer_world["tmp"] / "table.json", _table(rows))
    out = producer_world["tmp"] / "check" / "status_check.json"
    done = _run(TOOL, ["--expected", table, "--reports-root", producer_world["cmp"],
                       "--out", out], producer_world["cwd"])
    assert done.returncode == status_check.EXIT_MATCH, done.stdout
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["counts"]["matched"] == report["counts"]["cells"] == 15


def test_producer_report_with_a_wrong_count_is_a_mismatch(producer_world: dict) -> None:
    table = _write_json(producer_world["tmp"] / "wrong.json", _table([
        _row("allowed", "allowed.json", {"status": "identical", "counts.differing": 0})]))
    out = producer_world["tmp"] / "check" / "wrong_out.json"
    done = _run(TOOL, ["--expected", table, "--reports-root", producer_world["cmp"],
                       "--out", out], producer_world["cwd"])
    assert done.returncode == status_check.EXIT_MISMATCH
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["mismatched_cells"] == ["allowed:status", "allowed:counts.differing"]


def test_step_check_report_with_a_missing_step_mismatches(producer_world: dict) -> None:
    """The step_check cells of the real table on a real step_check report whose required
    step ``ho_aa2`` has no ``.done``: every cell exists, the counts mismatch (exit 1)."""
    report = json.loads((producer_world["cmp"] / "step_check.json").read_text(encoding="utf-8"))
    assert report["summary"]["categories"].get("step_done_missing") == 1
    step_row = status_check.load_table(REAL_TABLE)[0]
    table = _write_json(producer_world["tmp"] / "steps.json", _table([
        _row("steps", "step_check.json", step_row.cells)]))
    out = producer_world["tmp"] / "check" / "steps_out.json"
    done = _run(TOOL, ["--expected", table, "--reports-root", producer_world["cmp"],
                       "--out", out], producer_world["cwd"])
    assert done.returncode == status_check.EXIT_MISMATCH, done.stdout
    checked = json.loads(out.read_text(encoding="utf-8"))
    assert checked["unresolved_cells"] == []
    assert "steps:summary.steps" in checked["mismatched_cells"]
    assert "steps:summary.error" in checked["mismatched_cells"]
    assert "steps:form" not in checked["mismatched_cells"]


def _producer_kind(row_name: str) -> str:
    if row_name.startswith("step_check"):
        return "step_check"
    if row_name.startswith("scan"):
        return "scan"
    if row_name == "x4":
        return "selection"
    return "identity"


def test_real_table_cells_exist_in_the_producer_reports(producer_world: dict) -> None:
    """Every cell of ``expected_status_r2.json`` is a key path its producer writes (the scan
    row reads group ``same_shape_off``; the synthetic scan wrote group ``g``)."""
    cmp = producer_world["cmp"]
    reports = {kind: json.loads((cmp / name).read_text(encoding="utf-8"))
               for kind, name in (("scan", "scan.json"), ("identity", "allowed.json"),
                                  ("selection", "selection.json"),
                                  ("step_check", "step_check.json"))}
    for row in status_check.load_table(REAL_TABLE):
        kind = _producer_kind(row.name)
        for cell in row.cells:
            probe = cell.replace("groups.same_shape_off.", "groups.g.")
            assert status_check.value_at(reports[kind], probe) is not status_check.MISSING, (
                row.name, cell)
