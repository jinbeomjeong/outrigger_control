"""G1 .. G6 judge of the v5 A-type IMU confirmation runs (``imua_check_judge.py``).

* ``g5_inputs`` on a hand-made 10 Hz series;
* G4 from hand-made U-9 summaries (class, T3a, T4, T1 states, no class A reference);
* the whole judgement on an output folder made with the real runner functions (``freeze``,
  ``write_run_sums``) and the producer's line form: the stored 436.8 lines of the 50 keys
  (``resume_k1``: H-5 V0 and H-10, with their T4h files) as R0 and, with the A-type tag /
  ``imu_sensor``, as A-v5; the G5 inputs are set by the test (stored lines have no series).
  The CLI runs end to end from another current folder. Each G and each input defect is
  asserted by its status, failures, 판정 불가 rows and exceptions.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED) not in sys.path:
    sys.path.insert(0, str(COUPLED))

import imu_a_harness as imu  # noqa: E402
import imua_check as check  # noqa: E402
import imua_check_judge as judge  # noqa: E402

RECORDS_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", str(ROOT)))
STORED = RECORDS_ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5" / "resume_k1"
STORED_FILES = ("h5_u9_v0.jsonl", "h10_reuse_rerun.jsonl")
HAS_STORED = all((STORED / name).is_file() for name in STORED_FILES)
THREAD_ENV = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "MKL_THREADING_LAYER": "TBB"}
G5_QUIET = {
    "t_first_done_s": 30.0,
    "n_rev_pre_done": 3,
    "n_periods_pre_done": 100,
    "t_end_s": 120.0,
    "end_max_abs_command_m_s": 0.0,
    "n_periods_end": 201,
}


# --- g5_inputs ------------------------------------------------------------------------------
def test_g5_inputs_windows_and_reversals() -> None:
    t = np.round(np.arange(0.0, 60.0, 0.1), 3)
    phase = np.where(t < 30.0, "level", "done").astype(object)
    command = np.zeros((t.size, 4))
    early = (t >= 5.0) & (t < 15.0)
    command[early, 0] = np.where(np.arange(early.sum()) % 2, 1e-3, -1e-3)  # before the window
    window = (t >= 20.0) & (t < 30.0)
    command[window, 1] = np.where(t[window] < 25.0, 2e-3, -2e-3)  # one reversal
    command[window, 2] = np.where(t[window] < 22.0, -1e-3, 1e-3)  # one reversal
    command[(t >= 50.0) & (t < 50.15), 3] = 5e-4  # inside the last 20 s
    out = judge.g5_inputs({"t": t, "phase": phase, "command": command})
    assert out["t_first_done_s"] == 30.0
    assert out["n_rev_pre_done"] == 2
    assert out["n_periods_pre_done"] == 100
    assert out["end_max_abs_command_m_s"] == pytest.approx(5e-4)
    no_done = judge.g5_inputs(
        {"t": t, "phase": np.full(t.size, "level", object), "command": np.zeros((t.size, 4))}
    )
    assert no_done["t_first_done_s"] is None and no_done["n_rev_pre_done"] is None
    assert no_done["end_max_abs_command_m_s"] == 0.0


# --- G4 ------------------------------------------------------------------------------------
def _summary(
    cls: str = "A",
    delta: float = 0.05,
    back: float | None = 20.0,
    t1: str = "pass",
    n_lines: int = 42,
) -> dict:
    keys = [
        {
            "case": "S2",
            "eps": eps,
            "T1": {"VB0.85": t1, "VB0.8": t1},
            "T3a": {"max_delta_deg": delta},
            "T4": {"value_s": back},
            "VB0.8": {"t_ready": 70.0},
            "VB0.85": {"t_ready": 60.0},
        }
        for eps in (0.0, 0.001)
    ]
    return {"n_lines": n_lines, "keys": keys, "class": {"class": cls}}


def test_g4_pass_and_failures() -> None:
    passed = judge.g4(_summary(), _summary())
    assert passed["status"] == judge.PASS and passed["judged_rows"] == 2
    assert passed["rows"][0]["T5_ready_delay_s"] == 10.0
    class_b = judge.g4(_summary(), _summary(cls="B"))
    assert class_b["status"] == judge.FAIL and class_b["failures"][-1]["item"] == "class"
    t3a = judge.g4(_summary(), _summary(delta=0.11))
    assert {f["item"] for f in t3a["failures"]} == {"T3a"} and len(t3a["failures"]) == 2
    t4_missing = judge.g4(_summary(), _summary(back=None))
    assert {f["item"] for f in t4_missing["failures"]} == {"T4"}
    t4_late = judge.g4(_summary(), _summary(back=40.5))
    assert t4_late["status"] == judge.FAIL
    assert judge.g4(_summary(), _summary(back=40.0))["status"] == judge.PASS


def test_g4_not_judgeable() -> None:
    no_reference = judge.g4(_summary(cls="C"), _summary())
    assert no_reference["status"] == judge.NOT_JUDGEABLE and not no_reference["failures"]
    t1 = judge.g4(_summary(), _summary(t1="판정 불가"))
    assert t1["status"] == judge.NOT_JUDGEABLE and t1["judged_rows"] == 0
    short = judge.g4(_summary(n_lines=41), _summary())
    assert short["status"] == judge.NOT_JUDGEABLE
    empty = judge.g4(_summary(), {"n_lines": 42, "keys": [], "class": {"class": "A"}})
    assert empty["status"] == judge.NOT_JUDGEABLE and empty["judged_rows"] == 0


# --- whole judgement on stored lines -------------------------------------------------------
def _stored_lines() -> dict[str, dict]:
    import run_v5

    wanted = {run_v5.job_key(job) for job in check.check_jobs()}
    lines = {}
    for name in STORED_FILES:
        for text in (STORED / name).read_text(encoding="utf-8").splitlines():
            if text.strip():
                line = json.loads(text)
                line["job"] = {
                    k: v for k, v in line["job"].items() if k not in run_v5.RUNTIME_JOB_KEYS
                }
                key = run_v5.job_key(line["job"])
                if key in wanted and "error" not in line:
                    lines.setdefault(key, line)
    assert len(lines) == judge.EXPECTED_KEYS
    return lines


def _arm_line(line: dict, arm: str) -> dict:
    new = copy.deepcopy(line)
    new[check.ARM_KEY] = arm
    new[judge.G5_KEY] = dict(G5_QUIET)
    if arm == judge.CHECKED_ARM:
        new["controller_tag"] = f"{line['controller_tag']}_IMUA"
        new["imu_sensor"] = imu.ImuSetting("inclinometer", "v5_A").to_meta()
    return new


def build_out_dir(tmp_path: Path, mutate=None, *, is_clean: bool = True) -> Path:
    """An ``imua_check`` folder as the runner leaves it, from the stored lines."""
    out = tmp_path / "imua_check"
    check.freeze(out)
    stored = _stored_lines()
    for arm in judge.ARMS:
        folder = check.t4h_dir(out, arm)
        folder.mkdir(parents=True)
        with check.result_path(out, arm).open("w", encoding="utf-8") as handle:
            for key, line in stored.items():
                new = _arm_line(line, arm)
                if mutate is not None:
                    new = mutate(arm, key, new)
                if new is None:
                    continue
                if "t4h_file" in new:
                    shutil.copy2(STORED / "h10_reuse_rerun_t4h" / new["t4h_file"], folder)
                handle.write(json.dumps(new) + "\n")
    record = {"git": {"head": "a" * 40, "is_clean": is_clean}}
    (out / check.RUN_RECORD).write_text(json.dumps(record), encoding="utf-8")
    check.write_run_sums(out)
    return out


def _statuses(report: dict) -> dict[str, str]:
    return {name: c["status"] for name, c in report["conditions"].items()}


needs_stored = pytest.mark.skipif(
    not HAS_STORED,
    reason="stored resume_k1 lines absent (run with OUTRIGGER_RECORDS_ROOT=<main checkout>)",
)


@needs_stored
def test_same_lines_in_both_arms(tmp_path) -> None:
    """R0 = A-v5 (the stored lines): G1 .. G5 take every key; nothing differs between arms."""
    report = judge.judge(build_out_dir(tmp_path))
    assert report["input_problems"] == []
    conditions = report["conditions"]
    assert conditions["G1"]["failures"] == []
    # G2 has no R0 exception in the spec: the S8 VB safe stop is over 0.18 deg in both arms
    g2_failures = conditions["G2"]["failures"]
    assert [json.loads(row["key"])["case"] for row in g2_failures] == ["S8"]
    assert all(row["R0_also_over"] for row in g2_failures)
    assert report["status"] == judge.FAIL
    assert conditions["G3"]["failures"] == []
    assert conditions["G5"]["failures"] == [] and conditions["G5"]["status"] == judge.PASS
    assert conditions["G5"]["judged_rows"] == judge.EXPECTED_KEYS
    assert conditions["G4"]["judged_rows"] == 14 and conditions["G4"]["not_judgeable_rows"] == []
    assert conditions["G4"]["A_class"]["class"] == conditions["G4"]["R0_class"]["class"]
    assert report["G6"]["n_pairs"] > 0 and report["G6"]["diff_max_s"] == 0.0
    for name in ("G1", "G2", "G3", "G4"):
        assert conditions[name]["judged_rows"] > 0, name
    exceptions = conditions["G1"]["exceptions_same_in_R0"]
    assert all(row["A-v5"] == row["R0"] for row in exceptions)


@needs_stored
def test_each_condition_fails_on_its_own(tmp_path) -> None:
    def mutate(arm, key, line):
        if arm != judge.CHECKED_ARM:
            return line
        job = line["job"]
        if job["case"] == "S4" and job["setting"] == "VB":  # G1: no READY, R0 has READY
            line["values"]["times"]["t_first_ready_s"] = None
        if job["case"] == "S1" and job["setting"] == "VB":  # G2
            line["values"]["attitude"]["end_abs_deg"] = {"roll": 0.19, "pitch": 0.0}
        if job["case"] == "R7":  # G3: 6 kN below R0
            after = line["values"]["forces"]["after_liftoff"]
            after["min_kN"] = after["min_kN"] - 6.0
        if job["case"] == "R2" and "decision" not in job:  # G5: reversals and end motion
            line[judge.G5_KEY] = {**G5_QUIET, "n_rev_pre_done": 6, "end_max_abs_command_m_s": 2e-3}
        return line

    report = judge.judge(build_out_dir(tmp_path, mutate))
    conditions = report["conditions"]
    assert report["status"] == judge.FAIL
    assert [row["A-v5"] for row in conditions["G1"]["failures"]] == [["no READY"]]
    new_g2 = [row for row in conditions["G2"]["failures"] if not row["R0_also_over"]]
    assert [row["A_end_deg"] for row in new_g2] == [0.19]
    assert len(conditions["G3"]["failures"]) == 1
    assert conditions["G3"]["failures"][0]["pair_diff_kN"] == pytest.approx(-6.0)
    assert sorted(f["item"] for f in conditions["G5"]["failures"]) == [
        "end 20 s leg command not 0",
        "reversals before the first DONE",
    ]
    assert conditions["G4"]["failures"] == []


@needs_stored
def test_g5_done_in_one_arm_and_in_neither(tmp_path) -> None:
    def mutate(arm, key, line):
        job = line["job"]
        if job["case"] == "S7":  # no DONE in A-v5 only
            if arm == judge.CHECKED_ARM:
                line[judge.G5_KEY] = {**G5_QUIET, "t_first_done_s": None, "n_rev_pre_done": None}
        if job["case"] == "S8":  # no DONE in both
            line[judge.G5_KEY] = {**G5_QUIET, "t_first_done_s": None, "n_rev_pre_done": None}
        return line

    g5 = judge.judge(build_out_dir(tmp_path, mutate))["conditions"]["G5"]
    assert g5["status"] == judge.NOT_JUDGEABLE and g5["failures"] == []
    assert [row["reason"] for row in g5["not_judgeable_rows"]] == ["a DONE in one arm only"]
    assert len(g5["exceptions_no_done_in_both"]) == 1


@pytest.mark.parametrize("defect", ["missing", "error", "tag", "sensor", "g5", "dirty", "sums"])
@needs_stored
def test_input_defects_are_not_judgeable(tmp_path, defect) -> None:
    def mutate(arm, key, line):
        if arm != judge.CHECKED_ARM or line["job"]["case"] != "R7":
            return line
        if defect == "missing":
            return None
        if defect == "error":
            return {"job": line["job"], "error": "RuntimeError()", "imu_arm": arm}
        if defect == "tag":
            line["controller_tag"] = line["controller_tag"].removesuffix("_IMUA")
        if defect == "sensor":
            line["imu_sensor"] = imu.ImuSetting("inclinometer", "study_Ag").to_meta()
        if defect == "g5":
            del line[judge.G5_KEY]
        return line

    out = build_out_dir(tmp_path, mutate, is_clean=defect != "dirty")
    if defect == "sums":
        with check.result_path(out, judge.REFERENCE_ARM).open("a", encoding="utf-8") as handle:
            handle.write("\n")
    report = judge.judge(out)
    assert report["status"] == judge.NOT_JUDGEABLE
    assert len(report["input_problems"]) >= 1
    assert "conditions" not in report  # no condition is judged on defective inputs


@needs_stored
def test_frozen_judge_change_is_an_input_error(tmp_path) -> None:
    out = build_out_dir(tmp_path)
    sums = out / judge.JUDGE_SUMS
    sums.write_text(sums.read_text(encoding="utf-8").replace("0", "1", 1), encoding="utf-8")
    with pytest.raises(judge.InputError, match="judge sources"):
        judge.judge(out)
    assert check.judge_sums_problem(out) is not None
    with pytest.raises(ValueError, match="judge sources"):
        check.run(out, workers=1, mask=None, resume=True)


@needs_stored
def test_cli_end_to_end_from_another_folder(tmp_path) -> None:
    out = build_out_dir(tmp_path)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    command = [
        sys.executable,
        "-I",
        "-B",
        str(COUPLED / "imua_check_judge.py"),
        "--out-dir",
        str(out),
    ]
    done = subprocess.run(
        command,
        cwd=elsewhere,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        env={**os.environ, **THREAD_ENV},
    )
    assert done.returncode in (0, 1), done.stderr[-2000:]
    summary = json.loads(done.stdout.strip().splitlines()[-1])
    assert summary["status"] in (judge.PASS, judge.FAIL, judge.NOT_JUDGEABLE)
    assert set(summary["conditions"]) == {"G1", "G2", "G3", "G4", "G5"}
    assert (done.returncode == 0) == (summary["status"] == judge.PASS)
    report = json.loads((out / judge.REPORT_NAME).read_text(encoding="utf-8"))
    assert report["status"] == summary["status"]
    again = subprocess.run(
        command,
        cwd=elsewhere,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        env={**os.environ, **THREAD_ENV},
    )
    assert again.returncode == 2  # the report is never overwritten
    missing = subprocess.run(
        [*command[:-1], str(tmp_path / "none")],
        cwd=elsewhere,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        env={**os.environ, **THREAD_ENV},
    )
    assert missing.returncode == 2


@needs_stored
def test_runner_resume_with_nothing_left(tmp_path, capsys) -> None:
    """``run --resume`` on a full folder: no job, a resume record, ``SHA256SUMS.1``, exit 0."""
    out = build_out_dir(tmp_path)
    assert check.run(out, workers=1, mask=None, resume=True) == 0
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert summary["status"] == "done" and summary["runs"] == 0
    assert (out / "imua_check.resume1.run.json").is_file()
    assert summary["sha256sums"].endswith("SHA256SUMS.1")
    assert judge.run_sums_problems(out) == []
    with pytest.raises(FileExistsError):
        check.run(out, workers=1, mask=None, resume=False)


def test_runner_freeze_writes_the_judge_sums(tmp_path) -> None:
    frozen = check.freeze(tmp_path / "x")
    sums = (tmp_path / "x" / judge.JUDGE_SUMS).read_text(encoding="utf-8")
    assert frozen["judge_sha256"] and "imua_check_judge.py" in sums
    assert "u9_judge_4368.py" in sums and check.judge_sums_problem(tmp_path / "x") is None
    with pytest.raises(FileExistsError):
        check.freeze(tmp_path / "x")
