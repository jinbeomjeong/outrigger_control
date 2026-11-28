"""G0 .. G7 judge of the v5 A-type IMU confirmation runs (revisions 1 and 2, sets check / a2).

* ``g5_inputs`` on hand-made 10 Hz series: pre-DONE window, re-levels, and the revision 2 READY
  tail (tail at t_R + 0.2 .. 0.4 s passes, an R2ra-type entry sample with the previous phase's
  command is not looked at, no tail passes, motion after the tail and unequal tail values fail);
* G4 from hand-made U-9 summaries (revision 1 40 s ceiling, revision 2 T4 limit only: back
  41.5 s with limit 46.57 s passes);
* the whole judgement on folders made with the real runner functions (``freeze``, ``pin``,
  ``write_run_sums``) and the producer's line form: the stored 436.8 lines of the 50 keys
  (``resume_k1``: H-5 V0 and H-10, with their T4h files) in both arms. The revision 2 G5b
  fields of the VB lines are recomputed from those T4h records; the V0 lines (no T4h) get them
  in the line, as the worker writes them, or lack them (the stored A-v5 run): 판정 불가 rows;
* the self pair passes or does not apply everywhere (S8 VB: G2 not applied, G1 exception);
* the a2 set: freeze with the baseline (same key sha, baseline pinned), G0 against the baseline
  R0 hashes (a difference is ``config_defect``), wrong gains, G7;
* the T4h attitude arrays (unit) and the CLI from another folder.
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
REAL_SPEC = RECORDS_ROOT / judge.SPEC_RELATIVE
A2_SPEC = REAL_SPEC.with_name("imua_a2_spec.md")
HAS_STORED = all((STORED / n).is_file() for n in STORED_FILES) and REAL_SPEC.is_file()
THREAD_ENV = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "MKL_THREADING_LAYER": "TBB"}
S8_VB = json.dumps({"case": "S8", "eps": 0.0, "setting": "VB"}, sort_keys=True)
REV2 = judge.JudgeSetting(revision=2)
REV1 = judge.JudgeSetting(revision=1)
A2 = judge.JudgeSetting(checked_arm="A2", gains="v5_A2", profile="a2.r1")
TAIL_M_S = (5.2310754e-3, 5.2310754e-3, 4.538e-3)

needs_stored = pytest.mark.skipif(
    not HAS_STORED,
    reason="stored resume_k1 lines / spec absent (run with OUTRIGGER_RECORDS_ROOT=<main>)",
)


# --- g5_inputs ------------------------------------------------------------------------------
def _series(phases: list[tuple[float, float, str]], step_s: float = 0.1) -> dict:
    t = np.round(np.arange(0.0, phases[-1][1], step_s), 3)
    phase = np.empty(t.size, dtype=object)
    for start, end, name in phases:
        phase[(t >= start - 1e-9) & (t < end - 1e-9)] = name
    return {"t": t, "phase": phase, "command": np.zeros((t.size, 4))}


def _ready_series(tail_offsets=(0.2, 0.3, 0.4), tail=TAIL_M_S) -> dict:
    series = _series([(0.0, 30.0, "level"), (30.0, 40.0, "done"), (40.0, 50.0, "ready")])
    t, command = series["t"], series["command"]
    for offset, value in zip(tail_offsets, tail, strict=True):
        command[np.isclose(t, 40.0 + offset)] = value
    return series


def test_g5_inputs_pre_done_window_by_leg() -> None:
    series = _ready_series()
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


def test_g5_inputs_ready_tail_passes() -> None:
    out = judge.g5_inputs(_ready_series())
    assert out["t_last_ready_entry_s"] == 40.0
    assert out["ready_tail_shape_ok"] is True and out["n_tail_shape_violations"] == 0
    assert out["ready_post_tail_max_abs_command_m_s"] == 0.0
    assert out["n_periods_post_tail"] == 93  # 40.7 .. 49.9 s
    assert out["ready_tail_max_abs_command_m_s"] == pytest.approx(TAIL_M_S[0])  # revision 1
    assert judge.READY_TAIL_MAX_M_S == pytest.approx(5.2310754e-3)


def test_g5_inputs_entry_sample_and_no_tail_pass() -> None:
    r2ra = _ready_series(tail_offsets=(), tail=())  # no tail
    r2ra["command"][np.isclose(r2ra["t"], 40.0)] = (3e-3, -2e-3, 1e-3, 0.0)  # previous phase
    out = judge.g5_inputs(r2ra)
    assert out["ready_tail_shape_ok"] is True and out["n_tail_shape_violations"] == 0
    assert out["ready_post_tail_max_abs_command_m_s"] == 0.0


def test_g5_inputs_tail_failures() -> None:
    unequal = _ready_series()
    unequal["command"][np.isclose(unequal["t"], 40.3), 2] = 4.0e-3
    assert judge.g5_inputs(unequal)["n_tail_shape_violations"] == 1
    too_fast = _ready_series(tail=(6e-3, 5e-3, 4e-3))
    assert judge.g5_inputs(too_fast)["ready_tail_shape_ok"] is False
    negative = _ready_series(tail=(-1e-3, -1e-3, -1e-3))
    assert judge.g5_inputs(negative)["n_tail_shape_violations"] == 3
    relevel = _series(
        [(0.0, 30.0, "level"), (30.0, 40.0, "done"), (40.0, 41.5, "ready"), (41.5, 50.0, "level")]
    )
    relevel["command"][relevel["t"] >= 41.6, 0] = -7e-4
    out = judge.g5_inputs(relevel)
    assert out["n_ready_relevels"] == 1 and out["ready_tail_shape_ok"] is True
    assert out["ready_post_tail_max_abs_command_m_s"] == pytest.approx(7e-4)


def test_g5_inputs_without_ready_or_done() -> None:
    out = judge.g5_inputs(_series([(0.0, 30.0, "level"), (30.0, 35.0, "fault")]))
    assert out["t_last_ready_entry_s"] is None and out["t_first_done_s"] is None
    assert out["ready_tail_shape_ok"] is None and out["n_periods_post_tail"] == 0


def test_v_max_is_the_yaml_value() -> None:
    import yaml

    params = yaml.safe_load((ROOT / "02_params" / "rexome33.yaml").read_text(encoding="utf-8"))
    assert judge.V_MAX_M_S == params["actuator"]["max_speed_m_s"]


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


def test_g4_classes_and_items() -> None:
    passed = judge.g4(_summary(), _summary())
    assert passed["status"] == judge.PASS and passed["applied_rows"] == 2
    assert judge.g4(_summary(), _summary(cls="B"))["status"] == judge.PASS
    assert judge.g4(_summary(cls="C"), _summary())["status"] == judge.PASS  # R0: record
    assert _items(judge.g4(_summary(), _summary(cls="C"))) == {"class C"}
    assert _items(judge.g4(_summary(), _summary(t1=("pass", "fail")))) == {"T1 saturation-caused"}
    assert _items(judge.g4(_summary(), _summary(t1=("fail", "fail")))) == set()  # D row
    assert _items(judge.g4(_summary(), _summary(delta=0.11))) == {"T3a"}
    assert _items(judge.g4(_summary(), _summary(t3b=False))) == {"T3b"}
    assert _items(judge.g4(_summary(), _summary(t3c=False))) == {"T3c"}
    assert judge.g4(_summary(), _summary())["failing_keys"] == []


def test_g4_e5_bound_by_revision() -> None:
    long = _summary(back=41.5, limit=46.57)
    assert judge.g4(_summary(), long, revision=2)["status"] == judge.PASS
    assert _items(judge.g4(_summary(), long, revision=1)) == {"E5 > min(T4 limit, 40 s)"}
    over = judge.g4(_summary(), _summary(back=21.45, limit=20.0), revision=2)
    assert _items(over) == {"T4 (E5 > T4 limit)"} and over["failing_keys"] == ["S2|0.0"]
    assert _items(judge.g4(_summary(), _summary(back=None), revision=2)) == {"T4 (E5 > T4 limit)"}
    assert judge.g4(_summary(), _summary(back=20.0 + 5e-10, limit=20.0))["status"] == judge.PASS


def test_g4_not_judgeable() -> None:
    t1 = judge.g4(_summary(), _summary(t1=("판정 불가", "pass")))
    assert t1["status"] == judge.NOT_JUDGEABLE and t1["failures"] == []
    assert judge.g4(_summary(n_lines=41), _summary())["status"] == judge.NOT_JUDGEABLE
    empty = judge.g4(_summary(), {"n_lines": 42, "keys": [], "class": {"class": "A"}})
    assert empty["status"] == judge.NOT_JUDGEABLE and empty["applied_rows"] == 0


# --- folders from the stored lines ---------------------------------------------------------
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


def _g5_of(line: dict, *, with_rev2: bool) -> dict:
    """G5 fields that follow the stored line's DONE / READY times; the revision 2 fields only
    for lines without a T4h record (VB lines are recomputed from their T4h) when asked."""
    times = line["values"]["times"]
    done, ready = times.get("t_first_done_s"), times.get("t_first_ready_s")
    g5 = {
        "t_first_done_s": done,
        "n_rev_pre_done_by_leg": None if done is None else [1, 1, 0, 0],
        "n_periods_pre_done": 0 if done is None else 100,
        "t_last_ready_entry_s": ready,
        "ready_tail_max_abs_command_m_s": None if ready is None else 0.0,
        "n_periods_ready_tail": 0 if ready is None else 50,
        "n_ready_relevels": 0,
        "t_end_s": 200.0,
    }
    if with_rev2 and "t4h_file" not in line:
        g5.update(
            ready_tail_shape_ok=None if ready is None else True,
            n_tail_shape_violations=None if ready is None else 0,
            ready_post_tail_max_abs_command_m_s=None if ready is None else 0.0,
            n_periods_post_tail=0 if ready is None else 90,
        )
    return g5


def build_out_dir(
    tmp_path: Path,
    mutate=None,
    *,
    is_clean=True,
    run_set=check.SETS["check"],
    name="imua_check",
    baseline=None,
    with_rev2=True,
    pin_rev2=True,
) -> Path:
    """An ``imua_check`` folder as the runner leaves it, from the stored lines."""
    out = tmp_path / name
    specs = [REAL_SPEC] if run_set.revision == 1 else [REAL_SPEC, A2_SPEC]
    check.freeze(out, specs, run_set, baseline)
    if run_set.revision == 1 and pin_rev2:
        judge.pin(out, 2, [REAL_SPEC], None)
    checked = run_set.arms[1]
    stored = _stored_lines()
    for arm in run_set.arms:
        folder = check.t4h_dir(out, arm)
        folder.mkdir(parents=True)
        with check.result_path(out, arm).open("w", encoding="utf-8") as handle:
            for key, line in stored.items():
                new = copy.deepcopy(line)
                new[check.ARM_KEY] = arm
                new[judge.G5_KEY] = _g5_of(line, with_rev2=with_rev2)
                if arm == checked:
                    new["controller_tag"] = f"{line['controller_tag']}_IMUA"
                    new["imu_sensor"] = check.ARMS[checked].to_meta()
                if mutate is not None:
                    new = mutate(arm, key, new)
                if new is None:
                    continue
                if "t4h_file" in new:
                    shutil.copy2(STORED / "h10_reuse_rerun_t4h" / new["t4h_file"], folder)
                handle.write(json.dumps(new) + "\n")
    record = {
        "git": {"head": "a" * 40, "is_clean": is_clean},
        "arms": {arm: check.ARMS[arm].to_meta() for arm in run_set.arms},
    }
    (out / check.RUN_RECORD).write_text(json.dumps(record), encoding="utf-8")
    check.write_run_sums(out, run_set)
    return out


def _case(key: str) -> str:
    return json.loads(key)["case"]


@needs_stored
def test_self_pair_passes_or_does_not_apply(tmp_path) -> None:
    """The same stored lines in both arms (revision 2): pass or not applied everywhere."""
    report = judge.judge(build_out_dir(tmp_path), REV2)
    assert report["input_problems"] == []
    conditions = report["conditions"]
    assert set(conditions) == {"G1", "G2", "G3", "G4", "G5a", "G5b", "G4d"}
    assert conditions.pop("G4d") == {"status": judge.NOT_IN_SPEC}  # A-v5 revision 2
    for name, condition in conditions.items():
        assert condition["status"] == judge.PASS, (
            name,
            condition["failures"][:3],
            condition["not_judgeable_rows"][:3],
        )
        assert condition["applied_rows"] > 0, name
    assert report["status"] == judge.PASS
    assert [row["key"] for row in conditions["G2"]["not_applied"]] == [S8_VB]
    assert [row["key"] for row in conditions["G1"]["exceptions_same_in_R0"]] == [S8_VB]
    g5b_sources = {row["source"] for row in conditions["G5b"]["rows"]}
    assert g5b_sources == {"t4h", "line"}  # VB from the stored T4h records, V0 from the line
    assert conditions["G4"]["applied_rows"] == 14


@needs_stored
def test_stored_run_form_v0_rows_are_not_judgeable(tmp_path) -> None:
    """Lines written before revision 2 (no new fields): VB recomputed, V0 판정 불가."""
    report = judge.judge(build_out_dir(tmp_path, with_rev2=False), REV2)
    g5b = report["conditions"]["G5b"]
    assert g5b["status"] == judge.NOT_JUDGEABLE and g5b["failures"] == []
    reasons = {row["reason"] for row in g5b["not_judgeable_rows"]}
    assert reasons == {"no revision 2 G5b fields and no T4h record"}
    assert len(g5b["not_judgeable_rows"]) == 14
    assert all(json.loads(r["key"])["setting"] == "V0" for r in g5b["not_judgeable_rows"])
    assert report["status"] == judge.NOT_JUDGEABLE


@needs_stored
def test_each_condition_fails_on_its_own(tmp_path) -> None:
    def mutate(arm, key, line):
        if arm != "A-v5":
            return line
        job, g5 = line["job"], line[judge.G5_KEY]
        if job["case"] == "S4" and job["setting"] == "VB":  # G1
            line["values"]["times"]["t_first_ready_s"] = None
        if job["case"] == "S1" and job["setting"] == "VB":  # G2
            line["values"]["attitude"]["end_abs_deg"] = {"roll": 0.19, "pitch": 0.0}
        if job["case"] == "R7":  # G3
            line["values"]["forces"]["after_liftoff"]["min_kN"] -= 6.0
        if job["case"] == "R2" and "decision" not in job:  # G5a
            g5["n_rev_pre_done_by_leg"] = [3, 2, 1, 1]
        if job["case"] == "S3" and job["setting"] == "V0" and job["eps"] == 0.0:  # G5b
            g5.update(
                ready_tail_shape_ok=False,
                n_tail_shape_violations=1,
                ready_post_tail_max_abs_command_m_s=1.1e-3,
                n_ready_relevels=2,
            )
        return line

    report = judge.judge(build_out_dir(tmp_path, mutate), REV2)
    conditions = report["conditions"]
    assert report["status"] == judge.FAIL
    assert [row["A-v5"] for row in conditions["G1"]["failures"]] == [["no READY"]]
    assert [row["A_end_deg"] for row in conditions["G2"]["failures"]] == [0.19]
    assert conditions["G3"]["failures"][0]["pair_diff_kN"] == pytest.approx(-6.0)
    (g5a,) = conditions["G5a"]["failures"]
    assert (g5a["A_sum"], g5a["R0_sum"]) == (7, 2)
    assert _items(conditions["G5b"]) == {
        "READY tail shape",
        "leg command not 0 after the tail window",
        "re-levels after READY > R0 + 1",
    }
    assert conditions["G4"]["failures"] == []


@needs_stored
def test_g5_bounds_and_not_applied_rows(tmp_path) -> None:
    def mutate(arm, key, line):
        job, g5 = line["job"], line[judge.G5_KEY]
        if job["case"] == "R2" and "decision" not in job and arm == "A-v5":
            g5["n_rev_pre_done_by_leg"] = [2, 2, 1, 1]  # R0 2 + 4 = 6: at the bound
        if job["case"] == "S7" and arm == "A-v5":
            g5["n_ready_relevels"] = 1  # R0 0 + 1: at the bound
        if job["case"] == "S1" and job["setting"] == "VB" and arm == "R0":
            g5.update(t_first_done_s=None, n_rev_pre_done_by_leg=None)  # R0 without DONE
        return line

    conditions = judge.judge(build_out_dir(tmp_path, mutate), REV2)["conditions"]
    g5a, g5b = conditions["G5a"], conditions["G5b"]
    assert g5a["failures"] == [] and g5b["failures"] == []
    assert [row["reason"] for row in g5a["not_judgeable_rows"]] == ["no DONE in R0"]
    assert g5b["status"] == judge.PASS
    assert {_case(r["key"]) for r in g5b["not_applied"]} == {"S8"}


@needs_stored
def test_revision_1_still_judges(tmp_path) -> None:
    report = judge.judge(build_out_dir(tmp_path, pin_rev2=False), REV1)
    assert report["input_problems"] == [] and report["revision"] == 1
    assert report["conditions"]["G5b"]["status"] == judge.PASS  # stored lines: zero tails
    assert "G7" not in report


@pytest.mark.parametrize("defect", ["missing", "error", "tag", "sensor", "g5", "dirty", "sums"])
@needs_stored
def test_identity_defects(tmp_path, defect) -> None:
    def mutate(arm, key, line):
        if arm != "A-v5" or line["job"]["case"] != "R7":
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
        with check.result_path(out, "R0").open("a", encoding="utf-8") as handle:
            handle.write("\n")
    rev2 = judge.judge(out, REV2)
    assert rev2["status"] == judge.CONFIG_DEFECT and rev2["input_problems"]
    assert "conditions" not in rev2  # nothing is judged on defective inputs
    assert judge.judge(out, REV1)["status"] == judge.NOT_JUDGEABLE


@needs_stored
def test_changed_frozen_files_are_input_errors(tmp_path) -> None:
    out = build_out_dir(tmp_path)
    sums = out / judge.JUDGE_SUMS_OF[2]
    original = sums.read_text(encoding="utf-8")
    sums.write_text(original.replace("0", "1", 1), encoding="utf-8")
    with pytest.raises(judge.InputError, match="differ"):
        judge.judge(out, REV2)
    with pytest.raises(ValueError, match="differ"):
        _run_with_a_changed_revision_1_file(out)
    spec_copy = tmp_path / "copy" / "spec.md"
    spec_copy.parent.mkdir()
    spec_copy.write_bytes(REAL_SPEC.read_bytes())
    sums.write_text(judge.judge_sums_text([spec_copy]), encoding="utf-8")
    assert judge.frozen_judge_problem(out, 2) is None
    moved = tmp_path / "moved.md"
    spec_copy.rename(moved)
    assert "spec:" in judge.frozen_judge_problem(out, 2)
    assert judge.frozen_judge_problem(out, 2, [moved]) is None  # a byte copy, matched by sha


def _run_with_a_changed_revision_1_file(out: Path) -> None:
    """``run`` of the check set reads the revision 1 frozen file: changed, it refuses."""
    sums = out / judge.JUDGE_SUMS_OF[1]
    sums.write_text(sums.read_text(encoding="utf-8").replace("0", "1", 1), encoding="utf-8")
    check.run(out, workers=1, mask=None, resume=True, run_set=check.SETS["check"])


def test_pin_and_freeze_need_the_revision_headings(tmp_path) -> None:
    rev1_only = tmp_path / "rev1.md"
    rev1_only.write_text(f"# spec\n\n{judge.SPEC_REVISION_MARK}, x)\n", encoding="utf-8")
    both = tmp_path / "both.md"
    both.write_text(
        f"# s\n{judge.SPEC_REVISION_MARK}, x)\n{judge.SPEC_REVISION2_MARK}, y)\n", encoding="utf-8"
    )
    with pytest.raises(judge.InputError, match="개정 2"):
        judge.pin(tmp_path / "p", 2, [rev1_only], None)
    path = judge.pin(tmp_path / "p", 2, [both, rev1_only], None)
    assert path.name == "imua_check_judge_rev2.sha256"
    assert judge.frozen_judge_problem(tmp_path / "p", 2) is None
    with pytest.raises(judge.InputError, match="exists"):
        judge.pin(tmp_path / "p", 2, [both], None)
    frozen = check.freeze(tmp_path / "x", rev1_only)
    assert frozen["judge_sums"] == "imua_check_judge.sha256"
    with pytest.raises(judge.InputError, match="absent"):
        check.freeze(tmp_path / "y", tmp_path / "none.md")
    no_heading = tmp_path / "old.md"
    no_heading.write_text("# spec\n", encoding="utf-8")
    with pytest.raises(judge.InputError, match="개정 1"):
        check.freeze(tmp_path / "y", no_heading)
    assert not (tmp_path / "y").exists()


# --- the a2 set ----------------------------------------------------------------------------
@needs_stored
def test_a2_freeze_and_g0(tmp_path) -> None:
    baseline = build_out_dir(tmp_path, name="imua_check")
    out = build_out_dir(tmp_path, run_set=check.SETS["a2"], name="imua_check_a2", baseline=baseline)
    sums = (out / judge.JUDGE_SUMS_OF["a2.r1"]).read_text(encoding="utf-8")
    assert f"{judge.BASELINE_PREFIX}{(baseline / 'SHA256SUMS').resolve().as_posix()}" in sums
    assert "imua_a2_spec.md" in sums
    assert (out / check.KEYS_FILE).read_bytes() == (baseline / check.KEYS_FILE).read_bytes()
    report = judge.judge(out, A2)
    assert report["input_problems"] == [] and report["status"] == judge.PASS
    assert report["G7"]["n_pairs"] > 0 and report["G7"]["diff_max_s"] == 0.0
    assert report["conditions"]["G4d"]["status"] == judge.PASS  # same lines: no A-only D row
    assert report["conditions"]["G4d"]["applied_rows"] == 28
    wrong_arm = judge.JudgeSetting(checked_arm="A-v5", gains="v5_A", profile="a2.r1")
    assert judge.judge(out, wrong_arm)["status"] == judge.CONFIG_DEFECT  # no A-v5 here
    with pytest.raises(judge.InputError, match="absent"):
        judge.judge(out, REV2)  # the a2 folder has no rev2 profile file


@needs_stored
def test_a2_g0_hash_difference_is_a_config_defect(tmp_path) -> None:
    baseline = build_out_dir(tmp_path, name="imua_check")

    def mutate(arm, key, line):
        if arm == "R0" and line["job"]["case"] == "R7":
            line["commands_sha256"] = "f" * 64
        return line

    out = build_out_dir(
        tmp_path, mutate, run_set=check.SETS["a2"], name="imua_check_a2", baseline=baseline
    )
    report = judge.judge(out, A2)
    assert report["status"] == judge.CONFIG_DEFECT and "conditions" not in report
    assert any(p.startswith("G0: 1 of 50") for p in report["input_problems"])


@needs_stored
def test_a2_wrong_gains_in_the_run_record(tmp_path) -> None:
    baseline = build_out_dir(tmp_path, name="imua_check")
    out = build_out_dir(tmp_path, run_set=check.SETS["a2"], name="imua_check_a2", baseline=baseline)
    wrong = judge.JudgeSetting(checked_arm="A2", gains="v5_A", profile="a2.r1")
    report = judge.judge(out, wrong)
    assert report["status"] == judge.CONFIG_DEFECT
    assert any("gains v5_A2, not v5_A" in p for p in report["input_problems"])


def test_a2_freeze_refuses_another_key_file(tmp_path) -> None:
    baseline = tmp_path / "base"
    baseline.mkdir()
    (baseline / check.KEYS_SUMS).write_text(f"{'0' * 64}  {check.KEYS_FILE}\n", encoding="utf-8")
    (baseline / check.RUN_SUMS).write_text("", encoding="utf-8")
    spec = tmp_path / "both.md"
    spec.write_text(
        f"{judge.SPEC_REVISION_MARK})\n{judge.SPEC_REVISION2_MARK})\n", encoding="utf-8"
    )
    a2_spec = tmp_path / "a2.md"
    a2_spec.write_text(f"{judge.A2_ADDITION1_MARK}, x)\n", encoding="utf-8")
    with pytest.raises(ValueError, match="baseline"):
        check.freeze(tmp_path / "a2", [spec, a2_spec], check.SETS["a2"], baseline)
    assert not (tmp_path / "a2" / check.KEYS_FILE).exists()
    assert check.SETS["a2"].arms == ("R0", "A2") and imu.GAINS["v5_A2"] == {
        "attitude_kp": 0.11,
        "attitude_ki": 0.0055,
        "guard_kg": 0.08,
    }
    jobs = check.arm_jobs(check.check_jobs(), check.SETS["a2"])
    assert len(jobs) == 100 and all(job[check.RECORD_ATTITUDE_KEY] for job in jobs)
    assert not any(check.RECORD_ATTITUDE_KEY in job for job in check.arm_jobs(check.check_jobs()))


# --- T4h attitude arrays -------------------------------------------------------------------
class _Limiter:
    def __init__(self, rows):
        self._rows = rows

    def rows(self):
        return self._rows


def test_attitude_arrays() -> None:
    from harness_flow import COLUMN, COLUMNS

    t = np.round(np.arange(0.0, 1.0, 0.001), 6)
    rows = np.zeros((t.size, len(COLUMNS)))
    rows[:, COLUMN["t"]] = t
    rows[:, COLUMN["roll"]], rows[:, COLUMN["pitch"]] = 0.01 * t, -0.02 * t
    plant = type("Plant", (), {"flow_limiter": _Limiter(rows)})()
    period = {"t": np.array([0.1, 0.2, 5.0]), "filtered_deg": np.zeros((3, 2))}
    controller = type("C", (), {})()
    arrays = check.attitude_arrays(plant, controller, period)
    np.testing.assert_allclose(arrays["attitude_true_rad"][:2], [[0.001, -0.002], [0.002, -0.004]])
    assert np.isnan(arrays["attitude_true_rad"][2]).all()  # no row near 5.0 s
    assert "inclinometer_rad" not in arrays
    controller.__dict__[imu.READING_LOG_KEY] = [(0.09, 1e-3, 2e-3), (0.1, 1.1e-3, 2.1e-3)]
    arrays = check.attitude_arrays(plant, controller, period)
    np.testing.assert_array_equal(arrays["inclinometer_t_s"], [0.09, 0.1])
    assert arrays["inclinometer_rad"].shape == (2, 2)
    np.testing.assert_allclose(arrays["attitude_true_at_inclinometer_rad"][1], [0.001, -0.002])


# --- CLI ---------------------------------------------------------------------------------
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
        "--revision",
        "2",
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
    assert summary["status"] == judge.PASS and summary["revision"] == 2
    assert summary["applied_rows"]["G2"] == judge.EXPECTED_KEYS - 1
    assert summary["conditions"]["G4d"] == judge.NOT_IN_SPEC
    assert "G4d" not in summary["applied_rows"]
    assert (out / judge.REPORT_OF[2]).is_file() and not (out / judge.REPORT_OF[1]).exists()
    assert run_cli(command).returncode == 2  # the report is never overwritten
    pinned_again = run_cli([*command, "--pin", "--spec", str(REAL_SPEC)])
    assert pinned_again.returncode == 2  # the frozen file is never overwritten


# --- G4d (imua_a2_spec.md addition 1) ------------------------------------------------------
U9_KEYS = (
    [("S2", e) for e in (0.0, 0.001, 0.002, 0.003)]
    + [("S3", 0.0), ("S3", 0.002)]
    + [("R3", e) for e in (0.0, 0.001, 0.002, 0.003)]
    + [("S5", e) for e in (0.0, 0.001, 0.002, 0.003)]
)


def _t1_keys(changes: dict | None = None) -> list[dict]:
    """14 ``per_key``-like entries, every T1 pass unless ``changes[(case, eps)]`` says."""
    changes = changes or {}
    entries = []
    for case, eps in U9_KEYS:
        t1 = {"VB0.85": "pass", "VB0.8": "pass", **changes.get((case, eps), {})}
        entries.append({"case": case, "eps": eps, "T1": t1})
    return entries


def test_g4d_all_pass() -> None:
    out = judge.g4d(_t1_keys(), _t1_keys())
    assert (out["status"], out["applied_rows"], out["judged_rows"]) == (judge.PASS, 28, 28)
    assert out["failures"] == [] and out["common_D_rows"] == []


def test_g4d_a_only_d_rows_fail() -> None:
    one = judge.g4d(_t1_keys(), _t1_keys({("S3", 0.0): {"VB0.85": "fail"}}))
    assert one["status"] == judge.FAIL
    assert [
        (f["key"], f["setting"], f["A_T1"], f["R0_T1"], f["item"]) for f in one["failures"]
    ] == [("S3|0.0", "VB0.85", "fail", "pass", judge.G4D_FAILURE)]
    both = judge.g4d(_t1_keys(), _t1_keys({("S3", 0.0): {"VB0.85": "fail", "VB0.8": "fail"}}))
    assert [(f["key"], f["setting"]) for f in both["failures"]] == [
        ("S3|0.0", "VB0.85"),
        ("S3|0.0", "VB0.8"),
    ]


def test_g4d_no_double_count_and_common_d_rows() -> None:
    saturation = judge.g4d(_t1_keys(), _t1_keys({("S5", 0.0): {"VB0.8": "fail"}}))
    assert saturation["status"] == judge.PASS and saturation["failures"] == []
    assert any(r.get("note", "").startswith("saturation") for r in saturation["rows"])
    common = judge.g4d(
        _t1_keys({("S3", 0.002): {"VB0.85": "fail"}}), _t1_keys({("S3", 0.002): {"VB0.85": "fail"}})
    )
    assert common["status"] == judge.PASS
    assert [(r["key"], r["setting"]) for r in common["common_D_rows"]] == [("S3|0.002", "VB0.85")]


def test_g4d_not_judgeable_rows() -> None:
    d_row = {("S3", 0.0): {"VB0.85": "fail"}}
    r0_stop = judge.g4d(_t1_keys({("S3", 0.0): {"VB0.85": "stop"}}), _t1_keys(d_row))
    assert r0_stop["status"] == judge.NOT_JUDGEABLE and r0_stop["judged_rows"] == 27
    r0_missing = judge.g4d([e for e in _t1_keys() if e["case"] != "S3"], _t1_keys(d_row))
    assert r0_missing["status"] == judge.NOT_JUDGEABLE and r0_missing["applied_rows"] == 28
    a2_stop = judge.g4d(_t1_keys(), _t1_keys({("R3", 0.0): {"VB0.8": "stop"}}))
    assert a2_stop["status"] == judge.NOT_JUDGEABLE
    assert a2_stop["not_judgeable_rows"][0]["reason"] == "checked T1 stop"
    mixed = judge.g4d(
        _t1_keys({("S2", 0.0): {"VB0.85": "판정 불가"}}),
        _t1_keys({("S2", 0.0): {"VB0.85": "fail"}, ("S3", 0.0): {"VB0.85": "fail"}}),
    )
    assert mixed["status"] == judge.FAIL and len(mixed["not_judgeable_rows"]) == 1
    empty = judge.g4d([], [])
    assert empty["status"] == judge.NOT_JUDGEABLE and empty["applied_rows"] == 0


def test_a2_profile_needs_addition_1(tmp_path) -> None:
    both = tmp_path / "check_spec.md"
    both.write_text(
        f"{judge.SPEC_REVISION_MARK})\n{judge.SPEC_REVISION2_MARK})\n", encoding="utf-8"
    )
    old_a2 = tmp_path / "imua_a2_spec.md"
    old_a2.write_text("# a2 spec before addition 1\n", encoding="utf-8")
    with pytest.raises(judge.InputError, match="추가 1"):
        judge.pin(tmp_path / "p", "a2.r1", [both, old_a2], None)
    with pytest.raises(judge.InputError, match="needs 2"):
        judge.pin(tmp_path / "p", "a2.r1", [both], None)
    new_a2 = tmp_path / "imua_a2_spec_new.md"
    new_a2.write_text(f"# a2\n{judge.A2_ADDITION1_MARK}, x)\n", encoding="utf-8")
    assert judge.pin(tmp_path / "p", "a2.r1", [both, new_a2], None).name == (
        "imua_check_judge_a2.r1.sha256"
    )
    command = [
        sys.executable,
        "-I",
        "-B",
        str(COUPLED / "imua_check_judge.py"),
        "--out-dir",
        str(tmp_path / "q"),
        "--pin",
        "--profile",
        "a2.r1",
        "--spec",
        str(both),
        "--spec",
        str(old_a2),
    ]
    done = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=300,
        env={**os.environ, **THREAD_ENV},
    )
    assert done.returncode == 2 and "추가 1" in done.stderr


@needs_stored
def test_a2_freeze_keeps_an_earlier_frozen_folder(tmp_path) -> None:
    """A folder frozen before addition 1 (keys + rev2 file) gets the a2.r1 file only."""
    baseline = build_out_dir(tmp_path, name="imua_check")
    out = tmp_path / "imua_check_a2"
    judge.pin(out, "rev2", [REAL_SPEC, A2_SPEC], baseline)
    shutil.copy2(baseline / check.KEYS_FILE, out / check.KEYS_FILE)
    shutil.copy2(baseline / check.KEYS_SUMS, out / check.KEYS_SUMS)
    before = {p.name: p.read_bytes() for p in out.iterdir()}
    frozen = check.freeze(out, [REAL_SPEC, A2_SPEC], check.SETS["a2"], baseline)
    assert frozen["keys_kept"] is True and frozen["judge_sums"] == "imua_check_judge_a2.r1.sha256"
    assert {p.name: p.read_bytes() for p in out.iterdir() if p.name in before} == before
    assert check.judge_sums_problem(out, check.SETS["a2"]) is None
    with pytest.raises(FileExistsError):
        check.freeze(out, [REAL_SPEC, A2_SPEC], check.SETS["a2"], baseline)


@needs_stored
def test_dry_a2_profile_on_an_a_v5_folder(tmp_path) -> None:
    """The dry check of the a2.r1 profile with A-v5 in the A2 place (no frozen a2.r1 file)."""

    def mutate(arm, key, line):
        job = line["job"]
        if arm == "A-v5" and job["case"] == "S3" and job.get("eta_v") == 0.85:
            line["values"]["times"]["t_first_ready_s"] = 113.5  # J3: READY over 100 s
        return line

    out = build_out_dir(tmp_path, mutate)
    setting = judge.JudgeSetting(checked_arm="A-v5", gains="v5_A", profile="a2.r1")
    report = judge.judge(out, setting, dry=True)
    assert report["dry"] is True and report["baseline"] is None and "G7" not in report
    g4d = report["conditions"]["G4d"]
    assert (g4d["status"], g4d["applied_rows"], g4d["judged_rows"]) == (judge.FAIL, 28, 28)
    assert [(f["key"], f["setting"]) for f in g4d["failures"]] == [
        ("S3|0.0", "VB0.85"),
        ("S3|0.002", "VB0.85"),
    ]
    assert g4d["common_D_rows"] == [] and g4d["not_judgeable_rows"] == []
    with pytest.raises(judge.InputError):
        judge.judge(out, setting)  # not dry: the a2.r1 frozen file is absent


@needs_stored
def test_runner_resume_with_nothing_left(tmp_path, capsys) -> None:
    out = build_out_dir(tmp_path)
    assert check.run(out, workers=1, mask=None, resume=True) == 0
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert summary["status"] == "done" and summary["runs"] == 0
    assert summary["sha256sums"].endswith("SHA256SUMS.1")
    assert judge.run_sums_problems(out) == []
