"""step_check.py: run-step .done / step_record.json against the run commit (T18)."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from conftest import sha256_of, tree_hashes

TOOL = "step_check.py"
COMMIT = "56849248371b4916e2fe683265e7abffdd6fb8d7"
TREE = "ed797e8e6bb239cad6bd80a24fba3504ab4df92b"
OTHER = "41e107e98a5b0e45c3197dbfee46e8dd033eba35"
REAL_RUNS = Path(
    r"C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\j9_runs\56849248"
)
REAL_STEPS = ("ho_v0", "ho_aa2", "ho_aa3")


def _record(runs: Path, step: str) -> dict:
    """A ``Complete-Step`` record of edition 8 (``common_ed8.ps1``)."""
    identity = {"head": COMMIT, "is_clean": True, "src_tree": TREE}
    return {
        "step": step,
        "folder": str(runs / f"{step}_a1"),
        "exit_code": 0,
        "commit": COMMIT,
        "started": "2026-11-28 10:44:17 +09:00",
        "done": "2026-11-28 11:12:27 +09:00",
        "codes": {
            "identity_start": {**identity, "time": "2026-11-28 10:44:18 +09:00"},
            "run:ed8_heldout_v0": 0,
            "identity_end": {**identity, "time": "2026-11-28 11:12:27 +09:00"},
        },
        "previous_attempts": [],
        "cleared_variables": [],
        "commands": [],
    }


def _write_step(runs: Path, record: dict, record_bytes: bytes | None = None) -> Path:
    data = json.dumps(record, indent=2).encode("utf-8")
    folder = Path(record["folder"]) if isinstance(record.get("folder"), str) else None
    if folder is not None and record.get("folder"):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "step_record.json").write_bytes(record_bytes or data)
    done = runs / f"{record.get('step') or 'unnamed'}.done"
    runs.mkdir(parents=True, exist_ok=True)
    done.write_bytes(data)
    return done


@pytest.fixture
def runs(tmp_path: Path) -> Path:
    return tmp_path / "j9 runs" / "56849248"


def _categories(run_cli, done: Path, *extra: str) -> dict[str, int]:
    return run_cli(TOOL, done, "--expect-commit", "56849248", *extra).summary[
        "categories"
    ]


def test_clean_steps_pass_and_inputs_stay(run_cli, runs, tmp_path):
    for step in ("ho_v0", "ho_aa2"):
        _write_step(runs, _record(runs, step))
    before = tree_hashes(tmp_path)

    result = run_cli(
        TOOL, runs / "*.done", "--expect-commit", "56849248",
        "--expect-src-tree", TREE, "--require-steps", "ho_v0,ho_aa2", "--format", "json",
    )  # fmt: skip

    assert result.exit_code == 0, result.stdout
    assert result.summary["steps"] == 2 and result.summary["steps_ok"] == 2
    rows = result.report()["steps"]
    assert [row["record_same_bytes"] for row in rows] == [True, True]
    assert {row["folder"] for row in rows} == {"ho_v0_a1", "ho_aa2_a1"}
    assert tree_hashes(tmp_path) == before


@pytest.mark.parametrize(
    ("change", "category"),
    [
        (lambda r: r.update(exit_code=3), "exit_code_nonzero"),
        (lambda r: r.update(exit_code="0"), "exit_code_nonzero"),
        (lambda r: r.update(exit_code=False), "exit_code_nonzero"),
        (lambda r: r.pop("exit_code"), "exit_code_absent"),
        (lambda r: r.update(commit=OTHER), "commit_mismatch"),
        (lambda r: r.update(commit="56849248"), "commit_invalid"),
        (
            lambda r: r["codes"]["identity_end"].update(head=OTHER),
            "identity_head_mismatch",
        ),
        (
            lambda r: r["codes"]["identity_start"].update(is_clean=None),
            "identity_not_clean",
        ),
        (
            lambda r: r["codes"]["identity_end"].update(is_clean=False),
            "identity_not_clean",
        ),
        (
            lambda r: r["codes"]["identity_start"].update(src_tree=None),
            "src_tree_invalid",
        ),
        (
            lambda r: r["codes"]["identity_end"].update(src_tree=OTHER),
            "src_tree_changed",
        ),
        (lambda r: r["codes"].pop("identity_end"), "identity_absent"),
        (lambda r: r.pop("folder"), "folder_absent"),
        (lambda r: r.update(previous_attempts=None), "previous_attempts_invalid"),
        (lambda r: r.update(started="2026-11-28 12:00:00 +09:00"), "time_order"),
        (lambda r: r.update(done="yesterday"), "time_unreadable"),
    ],
)
def test_each_defect_is_its_own_category(run_cli, runs, change, category):
    record = _record(runs, "ho_v0")
    change(record)
    done = _write_step(runs, record)

    categories = _categories(run_cli, done)

    assert category in categories, categories


def test_folder_and_record_bytes(run_cli, runs, tmp_path):
    outside = _record(runs, "ho_v0")
    outside["folder"] = str(tmp_path / "elsewhere" / "ho_v0_a1")
    named = _record(runs, "ho_aa2")
    named["folder"] = str(runs / "ho_aa2_retry")
    differing = _record(runs, "ho_aa3")
    gone = _record(runs, "ho_l1")

    done_outside = _write_step(runs, outside)
    done_named = _write_step(runs, named)
    record_bytes = json.dumps(differing, indent=2).replace("\n", "\r\n").encode()
    done_differing = _write_step(runs, differing, record_bytes)
    done_gone = _write_step(runs, gone)
    (runs / "ho_l1_a1" / "step_record.json").unlink()
    no_folder = _record(runs, "ho_l2")
    no_folder["folder"] = str(runs / "ho_l2_a1")
    done_no_folder = runs / "ho_l2.done"
    done_no_folder.write_bytes(json.dumps(no_folder).encode())

    assert "folder_outside_runs_root" in _categories(run_cli, done_outside)
    assert "folder_name_mismatch" in _categories(run_cli, done_named)
    assert _categories(run_cli, done_differing) == {"record_bytes_differ": 1}
    assert _categories(run_cli, done_gone) == {"step_record_missing": 1}
    assert _categories(run_cli, done_no_folder) == {"folder_missing": 1}


def test_previous_attempts_names_and_missing_steps(run_cli, runs):
    retried = _record(runs, "ho_v0")
    retried["previous_attempts"] = [{"attempt": 1, "exit": 3}]
    done = _write_step(runs, retried)
    renamed = copy.deepcopy(_record(runs, "ho_aa2"))
    renamed["step"] = "ho_aa9"
    renamed_done = runs / "ho_aa2.done"
    renamed_done.write_bytes(json.dumps(renamed).encode())
    broken = runs / "ho_aa3.done"
    broken.write_bytes(b"{not json")

    info = run_cli(TOOL, done, "--expect-commit", COMMIT)
    exceeded = _categories(run_cli, done, "--max-previous", "0")
    missing = run_cli(
        TOOL, done, runs / "ho_l9.done", "--expect-commit", COMMIT,
        "--require-steps", "ho_v0,ho_aa2,ho_l9",
    )  # fmt: skip

    assert info.exit_code == 0 and info.summary["categories"] == {
        "previous_attempts": 1
    }
    assert exceeded == {"previous_attempts_exceeded": 1}
    assert "step_name_mismatch" in _categories(run_cli, renamed_done)
    assert _categories(run_cli, broken) == {"done_unreadable": 1}
    assert missing.exit_code == 1
    assert missing.summary["categories"] == {
        "done_missing": 1, "previous_attempts": 1, "step_done_missing": 2,
    }  # fmt: skip


def test_input_errors(run_cli, runs):
    done = _write_step(runs, _record(runs, "ho_v0"))
    cases = [
        [done, "--expect-commit", "5684"],
        [done, "--expect-commit", "not-hex-at-all"],
        [done, "--expect-commit", COMMIT, "--expect-src-tree", "ed797e8e"],
        [done, "--expect-commit", COMMIT, "--max-previous", "-1"],
        [runs / "none_*.done", "--expect-commit", COMMIT],
        [runs, "--expect-commit", COMMIT],
        [done, "--expect-commit", COMMIT, "--out", runs / "report.md"],
        [done],
    ]
    for arguments in cases:
        result = run_cli(TOOL, *arguments)
        assert result.exit_code == 2, arguments
    assert not (runs / "report.md").exists()


def _step_ed9_record(runs: Path, step: str) -> dict:
    """A ``step_ed9.ps1`` / ``common_r79_ed9.ps1`` record (436.9 edition 9): no src_tree, no
    previous_attempts, no step_record.json; identity_start taken before ``started``."""
    identity = {"head": COMMIT, "is_clean": True}
    return {
        "step": step,
        "folder": str(runs / f"{step}_a1"),
        "exit_code": 0,
        "commit": COMMIT,
        "started": "2026-11-29 10:00:05 +09:00",
        "done": "2026-11-29 10:20:00 +09:00",
        "codes": {
            "identity_start": {**identity, "time": "2026-11-29 10:00:04 +09:00"},
            "identity_end": {**identity, "time": "2026-11-29 10:19:59 +09:00"},
            "batch": "ed9_heldout_v0",
        },
        "commands": [],
    }


def _write_step_ed9(runs: Path, record: dict) -> Path:
    """The step_ed9 runners write the ``.done`` and the folder, never step_record.json."""
    Path(record["folder"]).mkdir(parents=True, exist_ok=True)
    runs.mkdir(parents=True, exist_ok=True)
    done = runs / f"{record['step']}.done"
    done.write_bytes(json.dumps(record, indent=2).encode("utf-8-sig"))
    return done


def test_step_ed9_form_accepts_its_records(run_cli, runs):
    done = _write_step_ed9(runs, _step_ed9_record(runs, "ho_v0"))

    default = run_cli(TOOL, done, "--expect-commit", COMMIT)
    form = run_cli(TOOL, done, "--expect-commit", COMMIT, "--form", "step_ed9")

    assert default.exit_code == 1 and set(default.summary["categories"]) == {
        "src_tree_invalid", "step_record_missing", "previous_attempts_invalid", "time_order",
    }  # fmt: skip
    assert form.exit_code == 0, form.stdout
    assert form.summary["categories"] == {} and form.summary["form"] == "step_ed9"


@pytest.mark.parametrize(
    ("change", "category"),
    [
        (lambda r: r.update(commit=OTHER), "commit_mismatch"),
        (lambda r: r.update(exit_code=4), "exit_code_nonzero"),
        (lambda r: r["codes"]["identity_end"].update(is_clean=False), "identity_not_clean"),
        (lambda r: r["codes"]["identity_end"].update(head=OTHER), "identity_head_mismatch"),
        (lambda r: r["codes"]["identity_start"].update(src_tree="x"), "src_tree_invalid"),
        (lambda r: r.update(previous_attempts=None), "previous_attempts_invalid"),
        (lambda r: r.update(started="2026-11-29 10:00:03 +09:00"), "time_order"),
        (lambda r: r.update(done="2026-11-29 10:19:58 +09:00"), "time_order"),
        (lambda r: r.update(folder=r["folder"] + "x"), "folder_name_mismatch"),
    ],
)
def test_step_ed9_form_keeps_every_other_category(run_cli, runs, change, category):
    record = _step_ed9_record(runs, "ho_v0")
    change(record)
    done = _write_step_ed9(runs, record)

    categories = _categories(run_cli, done, "--form", "step_ed9")

    assert category in categories, categories


def test_form_is_checked(run_cli, runs):
    done = _write_step_ed9(runs, _step_ed9_record(runs, "ho_v0"))
    assert run_cli(TOOL, done, "--expect-commit", COMMIT, "--form", "other").exit_code == 2


@pytest.mark.skipif(
    not all((REAL_RUNS / f"{step}.done").is_file() for step in REAL_STEPS),
    reason="edition 8 stage 5 .done files not present",
)
def test_real_stage5_done_files(run_cli):
    paths = [REAL_RUNS / f"{step}.done" for step in REAL_STEPS]
    before = {path: sha256_of(path) for path in paths}

    result = run_cli(
        TOOL, *paths, "--expect-commit", "56849248",
        "--require-steps", ",".join(REAL_STEPS), "--max-previous", "0",
    )  # fmt: skip
    other = run_cli(TOOL, *paths, "--expect-commit", OTHER[:8])

    assert result.exit_code == 0, result.stdout
    assert result.summary["steps_ok"] == 3
    assert other.summary["categories"] == {"commit_mismatch": 3}
    assert {path: sha256_of(path) for path in paths} == before
