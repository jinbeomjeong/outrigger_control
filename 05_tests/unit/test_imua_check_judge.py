"""G1 .. G6 judge (specification revision 1) of the v5 A-type IMU confirmation runs.

* ``g5_inputs`` on hand-made 10 Hz series (pre-DONE window, per-leg reversals, last READY
  entry, re-levels);
* G4 from hand-made U-9 summaries (class A / B pass, C fail, T1 saturation, T3a, T3b, T4, E5
  ceiling, T1 states);
* the whole judgement on an output folder made with the real runner functions (``freeze`` with
  the revision 1 specification, ``write_run_sums``) and the producer's line form: the stored
  436.8 lines of the 50 keys (``resume_k1``: H-5 V0 and H-10, with their T4h files) as R0 and,
  with the A-type tag / ``imu_sensor``, as A-v5. Stored lines have no 10 Hz series, so the G5
  inputs follow each line's own phases (DONE / READY times of ``values.times``).
* the self pair (the same stored lines in both arms): every condition passes or does not
  apply; S8 VB is not a G2 row and is a G1 exception shared with R0;
* one failure per condition, the not-applied and 판정 불가 rows, input defects, a changed
  judge source or specification, the CLI from another folder, ``run --resume`` with nothing
  left.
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
REAL_SPEC = RECORDS_ROOT / judge.SPEC_RELATIVE
THREAD_ENV = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "MKL_THREADING_LAYER": "TBB"}
S8_VB = json.dumps({"case": "S8", "eps": 0.0, "setting": "VB"}, sort_keys=True)

needs_stored = pytest.mark.skipif(
    not (HAS_STORED and REAL_SPEC.is_file()),
    reason="stored resume_k1 lines / spec absent (run with OUTRIGGER_RECORDS_ROOT=<main>)",
)


# --- g5_inputs ------------------------------------------------------------------------------
def _series(phases: list[tuple[float, float, str]], step_s: float = 0.1) -> dict:
    t = np.round(np.arange(0.0, phases[-1][1], step_s), 3)
    phase = np.empty(t.size, dtype=object)
    for start, end, name in phases:
        phase[(t >= start - 1e-9) & (t < end - 1e-9)] = name
    return {"t": t, "phase": phase, "command": np.zeros((t.size, 4))}


def test_g5_inputs_pre_done_window_by_leg() -> None:
    series = _series([(0.0, 30.0, "level"), (30.0, 40.0, "done"), (40.0, 60.0, "ready")])
    t, command = series["t"], series["command"]
    early = (t >= 5.0) & (t < 15.0)  # before the window: not counted
    command[early, 0] = np.where(np.arange(early.sum()) % 2, 1e-3, -1e-3)
    window = (t >= 20.0) & (t < 30.0)
    command[window, 1] = np.where(t[window] < 25.0, 2e-3, -2e-3)
    command[window, 2] = np.where(t[window] < 22.0, -1e-3, 1e-3)
    command[window, 3] = 5e-7  # below the zero: no sign
    out = judge.g5_inputs(series)
    assert out["t_first_done_s"] == 30.0 and out["n_periods_pre_done"] == 100
    assert out["n_rev_pre_done_by_leg"] == [0, 1, 1, 0]
    assert out["t_last_ready_entry_s"] == 40.0 and out["n_periods_ready_tail"] == 200
    assert out["ready_tail_max_abs_command_m_s"] == 0.0 and out["n_ready_relevels"] == 0


def test_g5_inputs_last_ready_entry_and_relevels() -> None:
    series = _series(
        [
            (0.0, 20.0, "level"),
            (20.0, 25.0, "done"),
            (25.0, 40.0, "ready"),
            (40.0, 50.0, "level"),
            (50.0, 55.0, "done"),
            (55.0, 70.0, "ready"),
        ]
    )
    t, command = series["t"], series["command"]
    command[(t >= 45.0) & (t < 46.0), 0] = 3e-3  # re-level motion, before the last READY
    out = judge.g5_inputs(series)
    assert out["n_ready_relevels"] == 1
    assert out["t_last_ready_entry_s"] == 55.0
    assert out["ready_tail_max_abs_command_m_s"] == 0.0
    command[t >= 69.0, 2] = -2e-6
    assert judge.g5_inputs(series)["ready_tail_max_abs_command_m_s"] == pytest.approx(2e-6)
    no_ready = judge.g5_inputs(_series([(0.0, 30.0, "level"), (30.0, 35.0, "fault")]))
    assert no_ready["t_last_ready_entry_s"] is None and no_ready["t_first_done_s"] is None
    assert no_ready["ready_tail_max_abs_command_m_s"] is None
    assert no_ready["n_rev_pre_done_by_leg"] is None


# --- G4 ------------------------------------------------------------------------------------
def _key(
    eps: float, *, t1=("pass", "pass"), delta=0.05, t3b=True, t3c=True, back=20.0, limit=25.0
) -> dict:
    return {
        "case": "S2",
        "eps": eps,
        "T1": {"VB0.85": t1[0], "VB0.8": t1[1]},
        "T3a": {"max_delta_deg": delta, "pass": delta <= 0.10},
        "T3b": {"pass": t3b},
        "T3c": {"delta_deg": 0.01, "pass": t3c},
        "T4": {"value_s": back, "limit_s": limit, "pass": back is not None and back <= limit},
        "VB0.8": {"t_ready": 70.0},
        "VB0.85": {"t_ready": 60.0},
    }


def _summary(cls: str = "A", n_lines: int = 42, **key) -> dict:
    return {"n_lines": n_lines, "keys": [_key(0.0, **key), _key(0.001)], "class": {"class": cls}}


def _items(condition: dict) -> set[str]:
    return {f["item"] for f in condition["failures"]}


def test_g4_classes_a_and_b_pass_c_fails() -> None:
    passed = judge.g4(_summary(), _summary())
    assert passed["status"] == judge.PASS and passed["applied_rows"] == 2
    assert passed["rows"][0]["T5_ready_delay_s"] == 10.0
    assert judge.g4(_summary(), _summary(cls="B"))["status"] == judge.PASS
    assert judge.g4(_summary(cls="C"), _summary())["status"] == judge.PASS  # R0: record
    class_c = judge.g4(_summary(), _summary(cls="C"))
    assert class_c["status"] == judge.FAIL and _items(class_c) == {"class C"}


def test_g4_key_items() -> None:
    assert _items(judge.g4(_summary(), _summary(t1=("pass", "fail")))) == {"T1 saturation-caused"}
    assert _items(judge.g4(_summary(), _summary(t1=("fail", "fail")))) == set()  # D row
    assert _items(judge.g4(_summary(), _summary(delta=0.11))) == {"T3a"}
    assert _items(judge.g4(_summary(), _summary(t3b=False))) == {"T3b"}
    assert _items(judge.g4(_summary(), _summary(t3c=False))) == {"T3c"}
    assert _items(judge.g4(_summary(), _summary(back=None))) == {"T4", "E5 > min(T4 limit, 40 s)"}
    ceiling = judge.g4(_summary(), _summary(back=41.0, limit=50.0))  # T4 passes, 40 s does not
    assert _items(ceiling) == {"E5 > min(T4 limit, 40 s)"}
    assert judge.g4(_summary(), _summary(back=40.0, limit=50.0))["status"] == judge.PASS


def test_g4_not_judgeable() -> None:
    t1 = judge.g4(_summary(), _summary(t1=("판정 불가", "pass")))
    assert t1["status"] == judge.NOT_JUDGEABLE and t1["failures"] == []
    short = judge.g4(_summary(n_lines=41), _summary())
    assert short["status"] == judge.NOT_JUDGEABLE
    empty = judge.g4(_summary(), {"n_lines": 42, "keys": [], "class": {"class": "A"}})
    assert empty["status"] == judge.NOT_JUDGEABLE and empty["applied_rows"] == 0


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


def _g5_of(line: dict) -> dict:
    """G5 inputs that follow the stored line's own DONE / READY times."""
    times = line["values"]["times"]
    done, ready = times.get("t_first_done_s"), times.get("t_first_ready_s")
    return {
        "t_first_done_s": done,
        "n_rev_pre_done_by_leg": None if done is None else [1, 1, 0, 0],
        "n_periods_pre_done": 0 if done is None else 100,
        "t_last_ready_entry_s": ready,
        "ready_tail_max_abs_command_m_s": None if ready is None else 0.0,
        "n_periods_ready_tail": 0 if ready is None else 50,
        "n_ready_relevels": 0,
        "t_end_s": 200.0,
    }


def _arm_line(line: dict, arm: str) -> dict:
    new = copy.deepcopy(line)
    new[check.ARM_KEY] = arm
    new[judge.G5_KEY] = _g5_of(line)
    if arm == judge.CHECKED_ARM:
        new["controller_tag"] = f"{line['controller_tag']}_IMUA"
        new["imu_sensor"] = imu.ImuSetting("inclinometer", "v5_A").to_meta()
    return new


def build_out_dir(tmp_path: Path, mutate=None, *, is_clean: bool = True) -> Path:
    """An ``imua_check`` folder as the runner leaves it, from the stored lines."""
    out = tmp_path / "imua_check"
    check.freeze(out, REAL_SPEC)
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


@needs_stored
def test_self_pair_passes_or_does_not_apply(tmp_path) -> None:
    """The same stored lines in both arms: every condition passes or does not apply."""
    report = judge.judge(build_out_dir(tmp_path))
    assert report["input_problems"] == []
    conditions = report["conditions"]
    assert set(conditions) == {"G1", "G2", "G3", "G4", "G5a", "G5b"}
    for name, condition in conditions.items():
        assert condition["status"] == judge.PASS, (
            name,
            condition["failures"],
            condition["not_judgeable_rows"],
        )
        assert condition["failures"] == [] and condition["not_judgeable_rows"] == []
        assert condition["applied_rows"] > 0, name
        assert condition["applied_rows"] + len(condition["not_applied"]) in (
            judge.EXPECTED_KEYS,
            14,
        ), name
    assert report["status"] == judge.PASS
    assert [row["key"] for row in conditions["G2"]["not_applied"]] == [S8_VB]
    assert [row["key"] for row in conditions["G1"]["exceptions_same_in_R0"]] == [S8_VB]
    assert conditions["G2"]["applied_rows"] == judge.EXPECTED_KEYS - 1
    assert conditions["G1"]["applied_rows"] == judge.EXPECTED_KEYS
    assert conditions["G4"]["applied_rows"] == 14
    assert conditions["G4"]["A_class"]["class"] in ("A", "B")
    assert report["G6"]["n_pairs"] > 0 and report["G6"]["diff_max_s"] == 0.0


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
            line["values"]["forces"]["after_liftoff"]["min_kN"] -= 6.0
        if job["case"] == "R2" and "decision" not in job:  # G5a: R0 sum 2 + 5
            line[judge.G5_KEY]["n_rev_pre_done_by_leg"] = [3, 2, 1, 1]
        if job["case"] == "S7":  # G5b: motion after the last READY, two re-levels (R0 0)
            line[judge.G5_KEY].update(ready_tail_max_abs_command_m_s=2e-3, n_ready_relevels=2)
        return line

    report = judge.judge(build_out_dir(tmp_path, mutate))
    conditions = report["conditions"]
    assert report["status"] == judge.FAIL
    assert [row["A-v5"] for row in conditions["G1"]["failures"]] == [["no READY"]]
    assert [row["A_end_deg"] for row in conditions["G2"]["failures"]] == [0.19]
    assert len(conditions["G3"]["failures"]) == 1
    assert conditions["G3"]["failures"][0]["pair_diff_kN"] == pytest.approx(-6.0)
    (g5a,) = conditions["G5a"]["failures"]
    assert (g5a["A_sum"], g5a["R0_sum"], g5a["A_by_leg"]) == (7, 2, [3, 2, 1, 1])
    assert _items(conditions["G5b"]) == {
        "leg command not 0 after the last READY",
        "re-levels after READY > R0 + 1",
    }
    assert conditions["G4"]["failures"] == []


@needs_stored
def test_g5_bounds_and_not_applied_rows(tmp_path) -> None:
    def mutate(arm, key, line):
        job, g5 = line["job"], line[judge.G5_KEY]
        if job["case"] == "R2" and "decision" not in job and arm == judge.CHECKED_ARM:
            g5["n_rev_pre_done_by_leg"] = [2, 2, 1, 1]  # R0 2 + 4 = 6: at the bound
        if job["case"] == "S7" and arm == judge.CHECKED_ARM:
            g5["n_ready_relevels"] = 1  # R0 0 + 1: at the bound
        if job["case"] == "S5" and job["setting"] == "VB" and "eta_v" not in job:
            if arm == judge.CHECKED_ARM:  # no DONE / READY in A-v5: G5a, G5b do not apply
                g5.update(
                    t_first_done_s=None,
                    n_rev_pre_done_by_leg=None,
                    t_last_ready_entry_s=None,
                    ready_tail_max_abs_command_m_s=None,
                )
        if job["case"] == "S1" and job["setting"] == "VB" and arm == judge.REFERENCE_ARM:
            g5.update(t_first_done_s=None, n_rev_pre_done_by_leg=None)  # R0 without DONE
        return line

    conditions = judge.judge(build_out_dir(tmp_path, mutate))["conditions"]
    g5a, g5b = conditions["G5a"], conditions["G5b"]
    assert g5a["failures"] == [] and g5b["failures"] == []
    assert [row["reason"] for row in g5a["not_judgeable_rows"]] == ["no DONE in R0"]
    assert g5a["status"] == judge.NOT_JUDGEABLE
    assert {json.loads(r["key"])["case"] for r in g5a["not_applied"]} == {"S5", "S8"}
    assert {json.loads(r["key"])["case"] for r in g5b["not_applied"]} == {"S5", "S8"}
    assert g5b["status"] == judge.PASS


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
            del line[judge.G5_KEY]["n_ready_relevels"]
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
def test_changed_judge_source_or_spec_is_an_input_error(tmp_path) -> None:
    out = build_out_dir(tmp_path)
    sums = out / judge.JUDGE_SUMS
    original = sums.read_text(encoding="utf-8")
    sums.write_text(original.replace("0", "1", 1), encoding="utf-8")
    with pytest.raises(judge.InputError, match="differ"):
        judge.judge(out)
    with pytest.raises(ValueError, match="differ"):
        check.run(out, workers=1, mask=None, resume=True)
    spec_copy = tmp_path / "spec.md"  # a frozen spec that changes afterwards
    spec_copy.write_bytes(REAL_SPEC.read_bytes())
    sums.write_text(judge.judge_sums_text(spec_copy), encoding="utf-8")
    assert check.judge_sums_problem(out) is None
    spec_copy.write_text(spec_copy.read_text(encoding="utf-8") + "\nedit\n", encoding="utf-8")
    assert "spec:" in check.judge_sums_problem(out)


def test_freeze_needs_the_revision_1_spec(tmp_path) -> None:
    old = tmp_path / "old_spec.md"
    old.write_text("# spec without its revision\n", encoding="utf-8")
    with pytest.raises(judge.InputError, match="개정 1"):
        check.freeze(tmp_path / "x", old)
    with pytest.raises(judge.InputError, match="absent"):
        check.freeze(tmp_path / "x", tmp_path / "none.md")
    assert not (tmp_path / "x").exists()
    spec = tmp_path / "spec.md"
    spec.write_text(f"# spec\n\n{judge.SPEC_REVISION_MARK}, 2026-11-22)\n", encoding="utf-8")
    frozen = check.freeze(tmp_path / "x", spec)
    sums = (tmp_path / "x" / judge.JUDGE_SUMS).read_text(encoding="utf-8")
    assert frozen["judge_sha256"] and frozen["spec_sha256"] == judge.sha256_of(spec)
    assert "imua_check_judge.py" in sums and "u9_judge_4368.py" in sums
    assert f"{judge.SPEC_PREFIX}{spec.resolve().as_posix()}" in sums
    assert check.judge_sums_problem(tmp_path / "x") is None
    with pytest.raises(FileExistsError):
        check.freeze(tmp_path / "x", spec)


@needs_stored
def test_real_spec_holds_revision_1() -> None:
    judge.check_spec(REAL_SPEC)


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

    def run_cli(argv):
        return subprocess.run(
            argv,
            cwd=elsewhere,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=600,
            env={**os.environ, **THREAD_ENV},
        )

    done = run_cli(command)
    assert done.returncode == 0, (done.stdout[-2000:], done.stderr[-2000:])
    summary = json.loads(done.stdout.strip().splitlines()[-1])
    assert summary["status"] == judge.PASS
    assert set(summary["conditions"]) == {"G1", "G2", "G3", "G4", "G5a", "G5b"}
    assert summary["applied_rows"]["G2"] == judge.EXPECTED_KEYS - 1
    report = json.loads((out / judge.REPORT_NAME).read_text(encoding="utf-8"))
    assert report["status"] == judge.PASS
    assert run_cli(command).returncode == 2  # the report is never overwritten
    assert run_cli([*command[:-1], str(tmp_path / "none")]).returncode == 2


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
