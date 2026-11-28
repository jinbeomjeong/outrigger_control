"""IMU attitude-only study runner and metrics (``04_scripts/03_control/s8/imu_attitude_*.py``).

Design ``06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md`` 6.3 / 6.4 /
6.5 item 6:

* the arm table, the study keys and the controller setting of every arm;
* M1 .. M8 on a synthetic 10 Hz log, the pair categories, the report outputs and their
  'not judgeable' cells, the H0 comparison, the replay tools refusing ``_IMUATT-`` tags;
* end to end in subprocesses (CWD outside the project, the real CLIs): the R0 arm's
  ``commands_sha256`` equals a direct ``r79_sensor_screen.py`` run of the same key, and the A /
  B arms run without ``WARN_D1_IMU_INPUT_MISSING``.
"""

from __future__ import annotations

import importlib
import json
import math
import os
import subprocess
import sys
import warnings
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
S8_DIR = ROOT / "04_scripts" / "03_control" / "s8"
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
STUDY_SCRIPT = S8_DIR / "imu_attitude_study.py"
METRICS_SCRIPT = S8_DIR / "imu_attitude_metrics.py"
R79_SCRIPT = S8_DIR / "r79_sensor_screen.py"
E2E_KEY = "L1|s0|g8|0|slope|edge|top|4.0|ref|none|0"
E2E_FILTER = "|g8|0|"
E2E_TIMEOUT_S = 900
THREAD_ENV = {
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "NUMBA_NUM_THREADS": "1",
    "MKL_THREADING_LAYER": "TBB",
}


@pytest.fixture(scope="module")
def study():
    """The runner module; its thread defaults are taken out of this process again."""
    saved = dict(os.environ)
    for path in (S8_DIR, COUPLED_DIR):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    module = importlib.import_module("imu_attitude_study")
    os.environ.clear()
    os.environ.update(saved)
    return module


@pytest.fixture(scope="module")
def metrics(study):
    return study.metrics


def _run(args: list[str], cwd: Path, env_changes: dict | None = None, timeout: float = 300):
    env = {**os.environ, **THREAD_ENV, **(env_changes or {})}
    return subprocess.run(
        [sys.executable, "-I", "-B", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
    )


# --- arms and keys --------------------------------------------------------------------------
def test_arm_table_is_the_design(study) -> None:
    arms = study.ARMS
    assert list(arms) == [
        "R0",
        "R0-d1p",
        "R0-nochk",
        "A-k",
        "A-g",
        "B-k",
        "B-r",
        "C-k",
        "A-g-bw5",
        "A-g-2x1",
        "B-r-q10",
        "B-r-cold",
        "C-r",
    ]
    assert arms["R0"].is_reference and not arms["R0-d1p"].is_reference
    a_g = arms["A-g"]
    assert a_g.sensor.kind == "inclinometer" and a_g.sensor.delay_samples == 2
    assert a_g.sensor.internal_filter == "bessel2" and a_g.sensor.internal_filter_hz == 1.0
    assert a_g.sensor.resolution_rad == pytest.approx(math.radians(0.01))
    assert (a_g.attitude_kp, a_g.attitude_ki, a_g.guard_kg) == (0.10, 0.005, 0.08)
    assert arms["A-k"].probe_cue == "off" and arms["A-k"].attitude_kp is None
    b_k = arms["B-k"].sensor
    assert (b_k.complementary_hz, b_k.resolution_rad, b_k.delay_samples, b_k.start) == (
        0.032,
        1e-4,
        1,
        "warm",
    )
    assert arms["B-r"].attitude_time_constant_s == 0.4
    assert arms["C-k"].outputs == "attitude_rate" and arms["C-k"].sensor.delivers_rate
    bw5 = arms["A-g-bw5"]
    assert (bw5.sensor.internal_filter, bw5.sensor.internal_filter_hz) == ("butter2", 5.0)
    two_stage = arms["A-g-2x1"]
    assert (
        two_stage.sensor.internal_filter,
        two_stage.sensor.internal_filter_hz,
        two_stage.sensor.internal_filter_stages,
    ) == ("first_order_x2", 1.0, 2)
    for name in ("A-g-bw5", "A-g-2x1"):
        assert (arms[name].attitude_kp, arms[name].attitude_ki, arms[name].guard_kg) == (
            0.10,
            0.005,
            0.08,
        )
    assert arms["B-r-q10"].sensor.resolution_rad == pytest.approx(math.radians(0.01))
    assert arms["B-r-cold"].sensor.start == "cold"
    assert arms["C-r"].attitude_time_constant_s == 0.4


def test_study_keys_and_lvl_cases(study) -> None:
    cases = study.lvl_cases()
    assert len(cases) == 10 and {c.inner.split("|")[-1] for c in cases} == {"middle", "bottom"}
    arm, level, seed, case = study.parse_study_key("B-r#L2|s1|lvl|6|rigid|B|3,0|bottom")
    assert (arm.name, level, seed, case.index, case.group) == ("B-r", "L2", 1, 6, "lvl")
    assert study.r79_key(level, seed, case) == "L2|s1|lvl|6|ref|rigid|bottom|Fs4"
    assert study.lvl_slope_deg(case) == (3.0, 0.0)
    plain = study.StudyCase("g8", "slope|edge|top|4.0|ref|none|0", 0)
    assert study.r79_key("L1", 0, plain) == E2E_KEY
    for bad in ("X#L1|s0|g8|0|a", "R0#L3|s0|g8|0|a", "R0|L1|s0|g8|0|a", "R0#L1|s0|zz|0|a"):
        with pytest.raises(ValueError):
            study.parse_study_key(bad)


def test_arm_controller_configs(study) -> None:
    from outrigger_sim.control.c2 import C2Config
    from outrigger_sim.control.two_pressure import StepRule

    level = study.screen.LEVELS["L2"]
    base = study.screen.level_config(C2Config().with_10hz_d1(), level)
    arms = study.ARMS
    assert arms["R0"].controller_config(base, 0.0) is base
    d1p = arms["R0-d1p"].controller_config(base, 0.0)
    assert d1p.imu_outputs == "full" and d1p.two_pressure.step_rule is StepRule.EXPLAINED
    nochk_arm = arms["R0-nochk"]
    assert not nochk_arm.is_reference and nochk_arm.sensor is None
    nochk = nochk_arm.controller_config(base, 0.0)
    assert nochk.target.check_max_s == nochk.target.check_time_s == base.target.check_time_s
    assert nochk == replace(base, target=replace(base.target, check_max_s=base.target.check_time_s))
    a_g = arms["A-g"].controller_config(base, 2e-4)
    assert a_g.imu_outputs == "attitude" and a_g.gains.attitude_kp_1_s == 0.10
    assert (a_g.gains.attitude_ki_1_s2, a_g.gains.guard_kg_1_s) == (0.005, 0.08)
    assert a_g.attitude_only.standstill_rate_noise_std_rad_s == 2e-4
    assert a_g.filters.attitude_time_constant_s == base.filters.attitude_time_constant_s
    assert arms["B-r"].controller_config(base, 1e-4).filters.attitude_time_constant_s == 0.4
    c_k = arms["C-k"].controller_config(base, 1e-4)
    assert c_k.attitude_only.standstill_rate_noise_std_rad_s == 0.0
    assert c_k.target.gyro_noise_std_rad_s == base.target.gyro_noise_std_rad_s > 0.0


def test_abstain_cause_follows_the_q1_gates(study) -> None:
    from outrigger_sim.control.ground_contact import ProbeSettings

    settings = ProbeSettings()  # Q1 0.15, Q1b 0.25
    assert study.abstain_cause(0.2, 0.1, settings) == "Q1"
    assert study.abstain_cause(0.1, 0.3, settings) == "Q1b"
    assert study.abstain_cause(0.2, 0.3, settings) == "Q1+Q1b"
    assert study.abstain_cause(0.15, 0.25, settings) == "none"  # at the gate: no abstain
    assert study.abstain_cause(math.nan, math.nan, settings) == "none"


def test_keys_file_fixes_the_job_list(study, tmp_path) -> None:
    keys = ["R0-nochk#L2|s1|lvl|6|rigid|B|3,0|bottom", "R0-nochk#L1|s0|lvl|0|rigid|B|0,0|middle"]
    good = tmp_path / "keys.txt"
    good.write_text("\n".join(keys) + "\n\n", encoding="utf-8")
    assert study.read_keys_file(good) == keys
    listed = _run([str(STUDY_SCRIPT), str(ROOT), "list", "--keys-file", str(good)], cwd=tmp_path)
    assert listed.returncode == 0, listed.stderr
    assert listed.stdout.strip().splitlines() == [*keys, "2 jobs"]
    for name, text in (
        ("repeat.txt", keys[0] + "\n" + keys[0]),
        ("bad.txt", "R9#L1|s0|g8|0|a"),
        ("empty.txt", "\n"),
    ):
        (tmp_path / name).write_text(text, encoding="utf-8")
        with pytest.raises(ValueError):
            study.read_keys_file(tmp_path / name)
    both = _run(
        [str(STUDY_SCRIPT), str(ROOT), "list", "--keys-file", str(good), "--filter", "x"],
        cwd=tmp_path,
    )
    assert both.returncode == 2


def test_rate_noise_sigma_per_arm_and_level(study) -> None:
    assert study.rate_noise_std_rad_s("B-k", "L2") > 0.0
    assert study.rate_noise_std_rad_s("B-k", "L1") == 0.0  # ideal IMU, still: no difference
    assert study.rate_noise_std_rad_s("C-k", "L2") == 0.0
    assert study.rate_noise_std_rad_s("R0", "L2") == 0.0


def test_list_counts_the_imuatt_set(tmp_path) -> None:
    done = _run(
        [str(STUDY_SCRIPT), str(ROOT), "list", "--arms", "R0,A-k", "--levels", "L1,L2"],
        cwd=tmp_path,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout.strip().splitlines()[-1] == f"{2 * 2 * 129} jobs"
    bad = _run([str(STUDY_SCRIPT), str(ROOT), "list", "--arms", "R9"], cwd=tmp_path)
    assert bad.returncode == 2 and "unknown arm" in bad.stderr


# --- metrics --------------------------------------------------------------------------------
def _log(metrics, phases: list[str], **changes):
    n = len(phases)
    values = {
        "t_s": np.arange(1, n + 1) * 0.1,
        "phase": np.array(phases),
        "roll_rad": np.zeros(n),
        "pitch_rad": np.zeros(n),
        "force_N": np.full((n, 4), 50e3),
        "force_min_N": np.full((n, 4), 50e3),
        "geometry_valid": np.zeros(n, dtype=bool),
        "completion_deviation_rad": np.zeros(n),
        "attitude_command_m_s": np.zeros((n, 4)),
        "regrounding": np.zeros(n, dtype=bool),
        "target_rad": (0.0, 0.0),
        "F_min_N": 9415.0,
        "max_speed_m_s": 0.0209,
        "period_s": 0.1,
    }
    values.update(changes)
    return metrics.RunLog(**values)


def test_run_metrics_on_a_synthetic_log(metrics) -> None:
    phases = ["check"] * 20 + ["touch"] * 30 + ["level"] * 100 + ["done"] * 10 + ["probe"] * 10
    phases += ["ready"] * 80 + ["level"] * 5 + ["ready"] * 45
    n = len(phases)
    t = np.arange(1, n + 1) * 0.1
    roll = np.zeros(n)
    roll[(t > 18.05) & (t < 18.35)] = math.radians(0.12)  # inside 5 s after the first READY
    roll[(t > 24.05)] = math.radians(0.5)  # after the M1 window: not counted
    roll[165] = math.radians(0.07)  # PROBE stretch (rows 160 .. 169)
    force_min = np.full((n, 4), 50e3)
    force_min[60, 2] = 8e3  # below F_min in LEVEL
    force_min[70, 1] = 12e3  # below F_min + 5 kN only
    command = np.zeros((n, 4))  # the 10 s before the first DONE (row 150)
    command[140:150, 0] = [0.002, -0.002, 0.002, 0.0001, -0.002, 0.0, 0.0, 0.0, 0.0, 0.0]
    deviation = np.zeros(n)
    deviation[160:166] = math.radians(0.05)
    log = _log(
        metrics,
        phases,
        roll_rad=roll,
        force_min_N=force_min,
        attitude_command_m_s=command,
        completion_deviation_rad=deviation,
        geometry_valid=np.array([p == "ready" for p in phases]) & (t > 19.05),
        events=[
            (5.0, "probe_unresolved"),
            (6.0, "FAULT_HEAD_PRESSURE:FL"),
            (6.0, "INFO_HEAD_PRESSURE_FAULT_REASON:FL:D1_jump"),
            (7.0, "INFO_PRESSURE_STEP:FL:head:lock_load_regain"),
            (8.0, "WARN_ROD_PRESSURE_FALLBACK:RR"),
        ],
        probe_results=[
            {
                "leg": 0,
                "t_move_start_s": 16.5,
                "is_grounded": True,
                "is_skipped": False,
                "is_attitude_rippled": True,
                "attitude_ripple_ratio": 0.1,
                "attitude_drift_ratio": 0.4,
                "abstain_cause": "Q1b",
            },
            {
                "leg": 3,
                "t_move_start_s": 16.8,
                "is_grounded": True,
                "is_skipped": False,
                "is_attitude_rippled": False,
                "attitude_ripple_ratio": 0.05,
                "attitude_drift_ratio": 0.1,
                "abstain_cause": "none",
            },
            {
                "leg": 2,
                "t_move_start_s": math.nan,
                "is_grounded": True,
                "is_skipped": True,
                "is_attitude_rippled": False,
            },
        ],
        probe_round_count=1,
        gyro_bias_outcome="no_gyro",
    )
    log.force_N[_row(t, 16.5), 0] = 500.0  # lifted in truth, judged grounded: risky
    values = metrics.compute_run_metrics(log)
    assert values["t_ready_s"] == pytest.approx(17.1) and values["t_touch_start_s"] == 2.1
    assert values["M2_s"] == pytest.approx(15.0)
    assert values["check_duration_s"] == pytest.approx(2.0)
    assert values["M1_deg"] == pytest.approx(0.12)
    assert values["M1_within_0p2"] is True
    assert values["M3_kN"] == pytest.approx(8.0)
    assert (values["M3_below_F_min"], values["M3_below_F_min_plus_5kN"]) == (1, 2)
    assert values["M4_risky_misjudged"] == 1 and values["M4_safe_misjudged"] == 0
    assert values["M4_attitude_abstain_rate"] == 0.5
    assert values["M4_abstain_causes"] == {"Q1b": 1, "none": 1}
    assert [p["attitude_drift_ratio"] for p in values["M4_probes"]] == [0.4, 0.1]
    assert values["M4_probes"][0]["abstain_cause"] == "Q1b"
    assert values["M4_probe_unresolved"] == 1 and values["M4_probe_time_s"] == pytest.approx(1.0)
    assert values["M4_probe_attitude_change_deg"] == pytest.approx(0.07)
    assert values["M5_fault_events"] == 1 and values["M5_no_ready"] is False
    assert values["M6_head_faults"] == 1 and values["M6_fallback_starts"] == 1
    assert values["M6_d1_step_reasons"] == {"lock_load_regain": 1}
    assert values["M7_command_reversals"] == 3  # 0.0001 is below 0.02 v_max
    assert values["M7_relevels_30s"] == 1
    assert values["M7_completion_crossings"] == 2
    assert values["M8_gate_open_fraction_ready"] == pytest.approx(105 / 125)


def _row(t: np.ndarray, t_s: float) -> int:
    return int(np.argmin(np.abs(t - t_s)))


def test_run_metrics_without_ready(metrics) -> None:
    values = metrics.compute_run_metrics(_log(metrics, ["check"] * 5 + ["touch"] * 5))
    assert values["M1_deg"] is None and values["M2_s"] is None and values["M5_no_ready"] is True
    assert values["M3_kN"] is None and values["M7_relevels_30s"] is None
    with pytest.raises(ValueError, match="rows"):
        metrics.compute_run_metrics(_log(metrics, ["check"] * 3, roll_rad=np.zeros(2)))


def _metric_row(**changes) -> dict:
    row = {
        "M1_deg": 0.05,
        "M2_s": 40.0,
        "M3_kN": 30.0,
        "M4_risky_misjudged": 0,
        "M5_fault_events": 0,
        "M5_fault_reground_entries": 0,
        "M5_idle_entries": 0,
        "M5_no_ready": False,
        "M6_head_faults": 0,
        "M6_fallback_starts": 0,
    }
    row.update(changes)
    return row


@pytest.mark.parametrize(
    ("arm_changes", "category", "reasons"),
    [
        ({}, "equal", []),
        ({"M1_deg": 0.075}, "worse", ["M1"]),
        ({"M1_deg": 0.065}, "equal", []),
        ({"M2_s": 44.5}, "worse", ["M2"]),
        ({"M2_s": 43.5}, "equal", []),
        ({"M2_s": 35.0}, "better", ["M2"]),
        ({"M3_kN": 27.5}, "worse", ["M3"]),
        ({"M4_risky_misjudged": 1}, "worse", ["M4"]),
        ({"M5_no_ready": True}, "worse", ["M5M6"]),
        ({"M1_deg": 0.0, "M3_kN": 27.0}, "worse", ["M3"]),
    ],
)
def test_pair_categories(metrics, arm_changes, category, reasons) -> None:
    assert metrics.classify_pair(_metric_row(**arm_changes), _metric_row()) == (category, reasons)


def _key(arm: str, case_id: str, level: str = "L1", seed: int = 0) -> str:
    harness, inner = case_id.split("|", 1)
    return f"{arm}#{level}|s{seed}|{harness}|0|{inner}"


def _line(arm: str, case_id: str, group: str, level: str = "L1", **metric_changes) -> dict:
    metric_values = {"M4_attitude_abstain_rate": 0.1, **_metric_row(**metric_changes)}
    return {
        "key": _key(arm, case_id, level),
        "arm": arm,
        "level": level,
        "seed_index": 0,
        "case_id": case_id,
        "group": group,
        "run_metrics": metric_values,
    }


def _write_study(folder: Path, lines: list[dict], plans: list[list[str]]) -> None:
    """Result lines (one file per arm and level) and one run record per planned key list."""
    folder.mkdir(parents=True, exist_ok=True)
    by_file: dict[str, list[dict]] = {}
    for line in lines:
        by_file.setdefault(f"imuatt_{line['arm']}_{line['level']}.jsonl", []).append(line)
    for name, rows in by_file.items():
        (folder / name).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    for index, keys in enumerate(plans):
        name = "imuatt_run.run.json" if index == 0 else f"imuatt_run.resume{index}.run.json"
        record = {"planned_keys": keys, "n_jobs": len(keys)}
        (folder / name).write_text(json.dumps(record), encoding="utf-8")


def test_report_judges_against_the_plan(metrics, tmp_path) -> None:
    """Every planned run there: exit 0; cells without a planned run are out of plan."""
    lines = [
        _line("R0", "g8|a", "g8"),
        _line("A-k", "g8|a", "g8", M1_deg=0.2, M4_attitude_abstain_rate=None),  # cue off
        _line("R0", "ref|b", "ref"),
        _line("A-k", "ref|b", "ref", M4_attitude_abstain_rate=None),
    ]
    _write_study(tmp_path, lines, [[line["key"] for line in lines]])
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # no 'Mean of empty slice' for the cue-off arm
        assert metrics.main(["report", str(tmp_path)]) == 0
    summary = json.loads((tmp_path / metrics.SUMMARY_FILE).read_text(encoding="utf-8"))
    assert summary["cells"]["A-k|L1|g8"]["worse"] == 1
    assert summary["cells"]["A-k|L1|g6core"] == metrics.OUT_OF_PLAN
    assert "A-k|L1|lvl" in summary["out_of_plan_cells"] and summary["not_judgeable_cells"] == []
    assert summary["missing_keys"] == {} and summary["pair_rows"] == 2
    for name in (metrics.RUNS_FILE, metrics.PAIRS_FILE, *metrics.FIGURE_FILES):
        assert (tmp_path / name).stat().st_size > 0
    assert metrics.main(["report", str(tmp_path)]) == 2  # outputs are not overwritten


def test_report_h3_like_plan_leaves_the_other_level_out_of_plan(metrics, tmp_path) -> None:
    """An arm planned at L2 only (H3): its L1 cells are out of plan, not missing (exit 0)."""
    lines = [
        _line("R0", "g8|a", "g8", "L1"),
        _line("R0", "g8|a", "g8", "L2"),
        _line("A-k", "g8|a", "g8", "L1"),
        _line("A-k", "g8|a", "g8", "L2"),
        _line("C-r", "g8|a", "g8", "L2"),
    ]
    plans = [[line["key"] for line in lines if line["arm"] != "C-r"], [_key("C-r", "g8|a", "L2")]]
    _write_study(tmp_path, lines, plans)
    assert metrics.main(["report", str(tmp_path)]) == 0
    summary = json.loads((tmp_path / metrics.SUMMARY_FILE).read_text(encoding="utf-8"))
    assert summary["cells"]["C-r|L1|g8"] == metrics.OUT_OF_PLAN
    assert summary["cells"]["C-r|L1|all"] == metrics.OUT_OF_PLAN
    assert summary["cells"]["C-r|L2|g8"]["pairs"] == 1
    assert summary["missing_keys"] == {} and summary["planned_runs"] == 5


def test_report_lists_missing_planned_runs(metrics, tmp_path) -> None:
    lines = [_line("R0", "g8|a", "g8"), _line("R0", "g8|b", "g8"), _line("A-k", "g8|a", "g8")]
    keys = [line["key"] for line in lines] + [_key("A-k", "g8|b")]
    _write_study(tmp_path, lines, [keys])
    out = tmp_path / "out"
    assert metrics.main(["report", str(tmp_path), "--out-dir", str(out)]) == 1
    summary = json.loads((out / metrics.SUMMARY_FILE).read_text(encoding="utf-8"))
    assert summary["missing_keys"] == {"A-k": ["L1|0|g8|b"]}
    assert metrics.main(["report", str(tmp_path / "empty")]) == 2


def test_report_without_a_run_record_is_an_input_error(metrics, tmp_path) -> None:
    (tmp_path / "imuatt_R0_L1.jsonl").write_text(
        json.dumps(_line("R0", "g8|a", "g8")) + "\n", encoding="utf-8"
    )
    assert metrics.main(["report", str(tmp_path)]) == 2


def test_report_compares_two_arms(metrics, tmp_path) -> None:
    lines = [
        _line("R0", "g8|a", "g8"),
        _line("R0-nochk", "g8|a", "g8", M3_kN=20.0, M2_s=42.0),
        _line("B-k", "g8|a", "g8", M3_kN=21.0, M2_s=41.0),
    ]
    _write_study(tmp_path, lines, [[line["key"] for line in lines]])
    assert metrics.main(["report", str(tmp_path), "--compare", "B-k,R0-nochk"]) == 0
    summary = json.loads((tmp_path / metrics.SUMMARY_FILE).read_text(encoding="utf-8"))
    compared = summary["comparisons"]["B-k - R0-nochk"]["all"]
    assert compared["pairs"] == 1 and compared["d_M3_kN"]["median"] == pytest.approx(1.0)
    assert compared["d_M2_s"]["median"] == pytest.approx(-1.0)
    assert (tmp_path / metrics.comparison_file("B-k", "R0-nochk")).exists()
    assert metrics.main(["report", str(tmp_path / "x"), "--compare", "B-k"]) == 2


def test_plan_of_an_older_record_is_relisted(metrics, study, tmp_path) -> None:
    """A run record without ``planned_keys``: the recorded options listed again (10 lvl keys)."""
    lines = [_line("R0", case.case_id, "lvl") for case in study.lvl_cases()]
    _write_study(tmp_path, lines, [])
    argv = [
        str(STUDY_SCRIPT),
        str(ROOT),
        "run",
        "--arms",
        "R0",
        "--levels",
        "L1",
        "--seeds",
        "0",
        "--set",
        "lvl",
        "--workers",
        "6",
        "--out-dir",
        str(tmp_path),
    ]
    (tmp_path / "imuatt_run.run.json").write_text(
        json.dumps({"argv": argv, "n_jobs": 10}), encoding="utf-8"
    )
    planned, sources = metrics.read_plan(tmp_path)
    assert len(planned) == 10 and sources[0]["source"] == "relisted from argv"
    (tmp_path / "imuatt_run.run.json").write_text(
        json.dumps({"argv": argv, "n_jobs": 11}), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="relisted 10"):
        metrics.read_plan(tmp_path)


def test_head_step_exposure(metrics) -> None:
    head = np.full((5, 4), 50e5)
    head[2, 1] = 160e5  # +110 bar, then -110 bar: two steps
    head[4, 3] = 140e5  # +90 bar: no step
    log = _log(metrics, ["check"] * 5, head_pressure_Pa=head)
    assert metrics.compute_run_metrics(log)["M6_head_steps_over_100bar"] == 2
    assert (
        metrics.compute_run_metrics(_log(metrics, ["check"] * 5))["M6_head_steps_over_100bar"]
        is None
    )


# --- H0 comparison and replay refusal ---------------------------------------------------------
def test_compare_h0_cli(tmp_path) -> None:
    study_dir = tmp_path / "study"
    study_dir.mkdir()
    r79 = {
        "results": [
            {"key": "L1|s0|g8|0|x", "commands_sha256": "aa"},
            {"key": "L2|s0|g8|0|x", "commands_sha256": "bb"},
        ]
    }
    (tmp_path / "r79.json").write_text(json.dumps(r79), encoding="utf-8")
    rows = [
        {"key": "R0#L1|s0|g8|0|x", "r79_key": "L1|s0|g8|0|x", "commands_sha256": "aa"},
        {"key": "R0#L2|s0|g8|0|x", "r79_key": "L2|s0|g8|0|x", "commands_sha256": "bb"},
    ]
    (study_dir / "imuatt_R0_L1.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"
    )
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir()

    def compare(name: str):
        return _run(
            [
                str(STUDY_SCRIPT),
                str(ROOT),
                "compare-h0",
                "--r79",
                str(tmp_path / "r79.json"),
                "--study-dir",
                str(study_dir),
                "--out",
                str(tmp_path / name),
            ],
            cwd=elsewhere,
        )

    assert compare("h0_equal.json").returncode == 0
    assert compare("h0_equal.json").returncode == 2  # an existing report is kept
    rows[1]["commands_sha256"] = "cc"
    (study_dir / "imuatt_R0_L1.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"
    )
    done = compare("h0_diff.json")
    assert done.returncode == 1
    report = json.loads((tmp_path / "h0_diff.json").read_text(encoding="utf-8"))
    assert (report["equal"], report["not_equal"]) == (1, 1)


def test_replay_tools_refuse_study_tags(study) -> None:
    for path in (COUPLED_DIR,):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    import chrono_t45_replay
    import t4h_replay

    tag = f"final_C4G2_LAS_K1{study.TAG_INFIX}B-r"
    with pytest.raises(t4h_replay.IdealRecordError):
        t4h_replay.reject_ideal_record({"controller_tag": tag}, "x")
    t4h_replay.reject_ideal_record({"controller_tag": "final_C4G2_LAS_K1"}, "x")
    with pytest.raises(chrono_t45_replay.IdealRecordError):
        chrono_t45_replay.reject_ideal_record(
            {"c2_setup": {"expect_controller": {"name": tag}}}, "x"
        )


# --- end to end ------------------------------------------------------------------------------
def test_r0_matches_r79_and_attitude_arms_have_no_d1_warning(tmp_path) -> None:
    """Item 6: one identity key, L1 s0; the study CLI and the r79 CLI in their own processes."""
    out_dir = tmp_path / "study"
    r79_out = tmp_path / "r79.json"
    study_run = subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-B",
            str(STUDY_SCRIPT),
            str(ROOT),
            "run",
            "--arms",
            "R0,A-k,B-k",
            "--levels",
            "L1",
            "--seeds",
            "0",
            "--set",
            "identity",
            "--filter",
            E2E_FILTER,
            "--workers",
            "3",
            "--out-dir",
            str(out_dir),
        ],
        cwd=tmp_path,
        env={**os.environ, **THREAD_ENV},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
    )
    r79_env = {
        "R79_SET": "identity",
        "R79_LEVELS": "L1",
        "R79_SEEDS": "0",
        "R79_FILTER": E2E_FILTER,
        "R79_V5_SETTING": "V0",
        "R72_PATH": "per_leg",
    }
    r79_run = _run(
        [str(R79_SCRIPT), str(ROOT), str(r79_out), "1"],
        cwd=tmp_path,
        env_changes=r79_env,
        timeout=E2E_TIMEOUT_S,
    )
    study_output, _ = study_run.communicate(timeout=E2E_TIMEOUT_S)
    assert r79_run.returncode == 0, r79_run.stdout[-2000:] + r79_run.stderr[-2000:]
    assert study_run.returncode == 0, study_output[-3000:]
    r79_rows = json.loads(r79_out.read_text(encoding="utf-8"))["results"]
    assert [row["key"] for row in r79_rows] == [E2E_KEY]
    lines = {}
    for path in out_dir.glob("imuatt_*_L1.jsonl"):
        for text in path.read_text(encoding="utf-8").splitlines():
            line = json.loads(text)
            lines[line["arm"]] = line
    assert set(lines) == {"R0", "A-k", "B-k"}
    assert all("error" not in line for line in lines.values())
    assert lines["R0"]["r79_key"] == E2E_KEY
    for line in lines.values():  # revision 1 item 8: every arm, R0 included
        probes = line["run_metrics"]["M4_probes"]
        assert probes and all(p["abstain_cause"] in ("Q1", "Q1b", "Q1+Q1b", "none") for p in probes)
        assert all("attitude_ripple_ratio" in p and "attitude_drift_ratio" in p for p in probes)
    assert lines["R0"]["commands_sha256"] == r79_rows[0]["commands_sha256"] is not None
    for arm in ("A-k", "B-k"):
        assert lines[arm]["commands_sha256"] != lines["R0"]["commands_sha256"]
        assert lines[arm]["run_metrics"]["M6_imu_input_missing"] == 0
        assert "WARN_D1_IMU_INPUT_MISSING" not in lines[arm]["event_counts"]
        assert lines[arm]["controller"]["imu_outputs"] == "attitude"
        assert lines[arm]["controller_tag"].endswith(f"_IMUATT-{arm}")
    assert (out_dir / "imuatt_run.run.json").exists() and (out_dir / "imuatt_run.sha256").exists()
    record = json.loads((out_dir / "imuatt_run.run.json").read_text(encoding="utf-8"))
    assert record["r79_sensor_screen_sha256"] and record["n_errors_this_start"] == 0
    rerun = _run(
        [
            str(STUDY_SCRIPT),
            str(ROOT),
            "run",
            "--arms",
            "R0",
            "--levels",
            "L1",
            "--set",
            "identity",
            "--filter",
            E2E_FILTER,
            "--out-dir",
            str(out_dir),
        ],
        cwd=tmp_path,
    )
    assert rerun.returncode == 2 and "--resume" in rerun.stderr
