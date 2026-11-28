"""``run_v5 d1 --d1-lines``: the D-1 key subset of the v5 paper I-H identity sample (Q-P1-2).

* the file forms (``lines``, the ``imua_identity_sample`` ``sample`` with other bundles) and
  the refusals (no list, missing fields, repeats, no D-1 line, a line outside the batch);
* the selection keeps the full-batch job dicts, in file order;
* the CLI: only with the d1 batch and ``--out``; ``--list`` end to end from another folder.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED) not in sys.path:
    sys.path.insert(0, str(COUPLED))

import run_v5  # noqa: E402

G1_FLAT = "D1|H-S-0|G1|T|flat|K1"
J1_FLAT = "D1|H-S-0|J1|T|flat|K1"


@pytest.fixture(scope="module")
def d1_jobs() -> list[dict]:
    return run_v5.batch_jobs(run_v5.D1_BATCH)


def _write(path: Path, document: dict) -> Path:
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def test_lines_and_sample_forms(tmp_path) -> None:
    lines = _write(tmp_path / "lines.json", {"lines": [
        {"key": J1_FLAT, "setting": "V0", "eps": 0.0},
        {"key": G1_FLAT, "setting": "VB", "eps": 0.002}]})
    assert run_v5.requested_d1_lines(lines) == [(J1_FLAT, "V0", 0.0), (G1_FLAT, "VB", 0.002)]
    sample = _write(tmp_path / "sample.json", {"sample": [
        {"bundle": "U-3", "key": "H1|G1|B|top|flat", "setting": "V0", "eps": None},
        {"bundle": "D-1", "key": G1_FLAT, "setting": "V0", "eps": 0.0}]})
    assert run_v5.requested_d1_lines(sample) == [(G1_FLAT, "V0", 0.0)]


@pytest.mark.parametrize("document", [
    {"jobs": []},
    {"lines": [{"key": G1_FLAT, "setting": "V0"}]},
    {"lines": [{"key": G1_FLAT, "setting": "V0", "eps": 0.0}] * 2},
    {"sample": [{"bundle": "U-6", "key": "A1-rigid", "setting": "VB", "eps": None}]},
])
def test_unusable_files_are_refused(tmp_path, document) -> None:
    with pytest.raises(SystemExit):
        run_v5.requested_d1_lines(_write(tmp_path / "x.json", document))


def test_selection_keeps_the_batch_job_dicts_in_file_order(d1_jobs) -> None:
    wanted = [(J1_FLAT, "V0", 0.0), (G1_FLAT, "VB", 0.002)]
    picked = run_v5.select_d1_lines(d1_jobs, wanted)
    assert [(j["d1"]["key"], j["setting"], j["eps"]) for j in picked] == wanted
    assert all(any(job is full for full in d1_jobs) for job in picked)
    with pytest.raises(SystemExit, match="match no d1 job"):
        run_v5.select_d1_lines(d1_jobs, [(G1_FLAT, "V0", 0.001)])


def test_cli_belongs_to_d1_with_out(tmp_path) -> None:
    lines = _write(tmp_path / "l.json", {"lines": [{"key": G1_FLAT, "setting": "V0", "eps": 0.0}]})
    for argv in (["u9_targeted", "--d1-lines", str(lines), "--out", str(tmp_path / "o.jsonl")],
                 ["d1", "--d1-lines", str(lines)]):
        with pytest.raises(SystemExit):
            run_v5._parse_args(argv)


def test_list_end_to_end_from_another_folder(tmp_path) -> None:
    lines = _write(tmp_path / "l.json", {"lines": [
        {"key": G1_FLAT, "setting": "V0", "eps": 0.0},
        {"key": J1_FLAT, "setting": "V0", "eps": 0.0}]})
    done = subprocess.run(
        [sys.executable, "-I", "-B", str(COUPLED / "run_v5.py"), "d1", "--d1-lines", str(lines),
         "--list", "--out", str(tmp_path / "out" / "h1.jsonl")],
        cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert done.returncode == 0, done.stdout[-2000:] + done.stderr[-2000:]
    assert "d1: 2 runs, 2 to do" in done.stdout
    assert not (tmp_path / "out").exists()  # --list writes nothing
