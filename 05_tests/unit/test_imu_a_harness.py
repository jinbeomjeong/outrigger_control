"""v5 paper A-type IMU on the harness (P-2 .. P-4): ``imu_a_harness``, ``imu_a_noise``,
``imua_check`` and the ``_IMUA`` tag suffix of ``v5_options``.

* the setting, its options and the A-type controller (inclinometer at the controller input,
  ``v5_A`` gains, D1', probe cue off, ``imu_sensor`` meta) and nothing without a setting;
* P-4: every tag predicate classifies an ``_IMUA`` tag as its base tag, counted over the known
  tag family (an ``_IMUA`` selection is never empty where the base one is not);
* the confirmation key list (42 + 8 = 50 keys x 2 arms) and its frozen file;
* end to end (subprocess, one U-9 job): the A-v5 arm runs behind the inclinometer with the
  ``_IMUA`` tag and the R0 arm of the same process family is the plain run.
"""

from __future__ import annotations

import importlib
import json
import math
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from outrigger_sim.control.c2 import C2Config, C2Controller, C2Geometry, C2Phase
from outrigger_sim.control.imu_outputs import ImuOutputs
from outrigger_sim.control.two_pressure import StepRule
from outrigger_sim.hydraulics import v5_options as v5
from outrigger_sim.params import load_params
from outrigger_sim.sensors.attitude_only import unit_gravity_specific_force
from outrigger_sim.signals import Measurements

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
S8 = ROOT / "04_scripts" / "03_control" / "s8"
for _path in (COUPLED, S8):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import imu_a_harness as imu  # noqa: E402

IMU_S = 0.01
PERIOD_S = 0.1
THREAD_ENV = {
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "NUMBA_NUM_THREADS": "1",
    "MKL_THREADING_LAYER": "TBB",
}
BASE_TAGS = (
    "final_C4G2",
    "final_C4G2_LAS",
    "final_C4G2_LAS_K1",
    "final_C4G2_LAS_K1_TCL",
    "final_C4G2_P3",
    "final_C4G2_P3_LAS",
    "final_C4G2_P3_LAS_K1",
    "final_C4G2_P3_K1",
    "final_C4G2_P3H_LAS_K1",
    "final_C4G2_P3W_LAS_K1",
    "final_C4G2_P3W_LAS_K1_TCL",
    "ABL_LAS_K1",
)
PREDICATES = (
    v5.is_liftoff_slow_tag,
    v5.is_order_gate_tag,
    v5.is_touch_creep_tag,
    v5.is_extend_start_tag,
)


@pytest.fixture(scope="module")
def geometry() -> C2Geometry:
    return C2Geometry.from_params(load_params())


def harness_preset() -> C2Config:
    """The harness preset with IMU-rate samples (``c2py_r8d1_closed_loop.preset_config``)."""
    return C2Config().with_10hz_d1()


def harness_measurements(t_s: float, tilt_rad: tuple[float, float]) -> Measurements:
    force = unit_gravity_specific_force(*tilt_rad)
    strokes = np.full(4, 0.1)
    return Measurements(
        t_s=t_s,
        specific_force_m_s2=force,
        angular_rate_rad_s=np.zeros(3),
        head_pressure_Pa=np.zeros(4),
        stroke_m=strokes,
        stroke_corrected_m=strokes,
        imu_specific_force_samples_m_s2=np.tile(force, (10, 1)),
    )


# --- setting and options -------------------------------------------------------------------
def test_setting_values_and_validation() -> None:
    assert not imu.ImuSetting().is_active
    setting = imu.ImuSetting("inclinometer", "v5_A")
    assert setting.is_active and imu.GAINS["v5_A"] == {
        "attitude_kp": 0.10,
        "attitude_ki": 0.004,
        "guard_kg": 0.08,
    }
    assert imu.GAINS["study_Ag"]["attitude_ki"] == 0.005
    sensor = setting.sensor_config()
    assert (
        sensor.kind,
        sensor.internal_filter,
        sensor.internal_filter_hz,
        sensor.delay_samples,
    ) == ("inclinometer", "bessel2", 1.0, 2)
    assert sensor.resolution_rad == pytest.approx(math.radians(0.01))
    for bad in ({"model": "ahrs"}, {"model": "inclinometer", "gains": "x"}):
        with pytest.raises(ValueError):
            imu.ImuSetting(**bad)


def test_controller_config_is_the_a_type(geometry) -> None:
    config = imu.ImuSetting("inclinometer", "v5_A").controller_config(harness_preset())
    assert config.imu_outputs is ImuOutputs.ATTITUDE
    assert config.attitude_only.resolve(config.imu_outputs).probe_cue == "off"
    assert (
        config.gains.attitude_kp_1_s,
        config.gains.attitude_ki_1_s2,
        config.gains.guard_kg_1_s,
    ) == (0.10, 0.004, 0.08)
    assert config.two_pressure.step_rule is StepRule.EXPLAINED
    with pytest.raises(ValueError, match="imu_sample_period_s"):
        no_samples = replace(
            harness_preset(), r8=replace(harness_preset().r8, imu_sample_period_s=None)
        )
        imu.ImuSetting("inclinometer", "v5_A").controller_config(no_samples)


def test_options_are_exported_and_checked(monkeypatch) -> None:
    import argparse

    for name in (imu.IMU_MODEL_ENV, imu.IMU_GAINS_ENV):
        monkeypatch.delenv(name, raising=False)
    parser = argparse.ArgumentParser()
    imu.add_arguments(parser)
    setting = imu.setting_from_arguments(
        parser, parser.parse_args(["--imu-model", "inclinometer", "--imu-gains", "v5_A"])
    )
    assert setting.is_active and imu.setting_from_environment() == setting
    full = imu.setting_from_arguments(parser, parser.parse_args([]))
    assert not full.is_active and imu.IMU_MODEL_ENV not in os.environ
    for argv in (["--imu-gains", "v5_A"], ["--imu-model", "inclinometer"]):
        with pytest.raises(SystemExit):
            imu.setting_from_arguments(parser, parser.parse_args(argv))


def test_without_a_setting_nothing_is_installed() -> None:
    from outrigger_sim.control import c2

    before = c2.C2Controller
    assert imu.install(imu.ImuSetting()) is False
    assert c2.C2Controller is before
    assert imu.line_record(imu.ImuSetting()) == {}


# --- the A-type controller -------------------------------------------------------------------
def test_a_type_controller_reads_the_inclinometer(geometry) -> None:
    setting = imu.ImuSetting("inclinometer", "v5_A")
    controller_class = imu.make_controller_class(C2Controller, setting)
    controller = controller_class(geometry, harness_preset())
    reference = imu.make_controller_class(C2Controller, setting)(geometry, harness_preset())
    assert controller.config.imu_outputs is ImuOutputs.ATTITUDE
    tilt = (math.radians(0.4), math.radians(-0.2))
    for period in range(40):
        controller.update(harness_measurements(PERIOD_S * (period + 1), tilt))
    roll, pitch = controller.filtered_attitude_rad
    assert roll == pytest.approx(tilt[0], abs=math.radians(0.006))  # 0.01 deg steps
    assert pitch == pytest.approx(tilt[1], abs=math.radians(0.006))
    assert controller.phase is not C2Phase.IDLE
    meta = controller.meta()
    assert meta[imu.RECORD_KEY]["gains_preset"] == "v5_A"
    assert meta[imu.RECORD_KEY]["sensor"]["internal_filter"] == "bessel2"
    assert meta["imu_outputs"] == "attitude"
    controller.reset()
    first = controller.update(harness_measurements(PERIOD_S, tilt)).leg_speed_m_s
    again = reference.update(harness_measurements(PERIOD_S, tilt)).leg_speed_m_s
    np.testing.assert_array_equal(first, again)  # reset restarts the sensor


def test_attitude_measurements_need_imu_samples() -> None:
    setting = imu.ImuSetting("inclinometer", "v5_A")
    from outrigger_sim.sensors.attitude_only import AttitudeSensorModel
    from outrigger_sim.sensors.imu import ImuErrorConfig

    sensor = AttitudeSensorModel(ImuErrorConfig(sample_period_s=IMU_S), setting.sensor_config())
    plain = replace(harness_measurements(0.1, (0.0, 0.0)), imu_specific_force_samples_m_s2=None)
    with pytest.raises(ValueError, match="IMU-rate"):
        imu.attitude_measurements(sensor, plain, IMU_S)
    out = imu.attitude_measurements(sensor, harness_measurements(0.1, (0.01, 0.0)), IMU_S)
    assert out.imu_specific_force_samples_m_s2 is None and out.imu_attitude_samples_rad.shape == (
        10,
        2,
    )
    np.testing.assert_array_equal(out.angular_rate_rad_s, np.zeros(3))


# --- tags (P-4) -----------------------------------------------------------------------------
def test_imua_tags_of_the_two_settings(geometry) -> None:
    config = imu.ImuSetting("inclinometer", "v5_A").controller_config(harness_preset())
    assert v5.controller_tag(None, config) == "final_C4G2_LAS_K1_IMUA"
    assert v5.with_switch_tags(v5.EXTEND_START_CONTROLLER_TAG, config) == (
        "final_C4G2_P3_LAS_K1_IMUA"
    )
    assert v5.controller_tag(None, harness_preset()) == "final_C4G2_LAS_K1"  # unchanged


def test_tag_predicates_count_imua_tags_as_their_base() -> None:
    """P-4: for every predicate the number of passing tags is the same with and without the
    ``_IMUA`` suffix, and not zero (an A-type selection is never silently empty)."""
    imua = [tag + v5.IMU_ATTITUDE_TAG_SUFFIX for tag in BASE_TAGS]
    for predicate in PREDICATES:
        base_count = sum(predicate(tag) for tag in BASE_TAGS)
        imua_count = sum(predicate(tag) for tag in imua)
        assert base_count > 0, predicate.__name__
        assert imua_count == base_count, predicate.__name__
    for tag, tagged in zip(BASE_TAGS, imua, strict=True):
        assert v5.switch_base_tag(tagged) == v5.switch_base_tag(tag)
        assert v5.extend_start_revision_of_tag(tagged) == v5.extend_start_revision_of_tag(tag)
        assert v5.is_imu_attitude_tag(tagged) and not v5.is_imu_attitude_tag(tag)
    assert sum(v5.is_extend_start_tag(t) for t in imua) == 7


def test_tag_builders_keep_the_imu_suffix_last() -> None:
    assert v5.with_liftoff_slow_tag("final_C4G2_K1_IMUA") == "final_C4G2_LAS_K1_IMUA"
    assert v5.with_order_gate_tag("final_C4G2_LAS_IMUA") == "final_C4G2_LAS_K1_IMUA"
    assert v5.with_touch_creep_tag("final_C4G2_LAS_K1_IMUA") == "final_C4G2_LAS_K1_TCL_IMUA"
    config = imu.ImuSetting("inclinometer", "v5_A").controller_config(harness_preset())
    assert v5.with_imu_tag("final_C4G2_LAS_K1_IMUA", config) == "final_C4G2_LAS_K1_IMUA"
    assert v5.with_imu_tag(None, config) == "final_C4G2_IMUA"
    assert v5.imu_tag_suffix(None) == "" and v5.with_imu_tag("x", None) == "x"


def test_j_p3_assessment_keeps_imua_vb_lines() -> None:
    """The 436.8 J-P3 entry reads an A-type VB tag as ③ (not 'not applicable')."""
    import judge4368_common as common

    for tag in ("final_C4G2_P3_LAS_K1", "final_C4G2_P3_LAS_K1_IMUA"):
        out = common.assess_j_p3(
            {}, tag=tag, rod_reading=True, rod_basis="test", head_only_declared=False
        )
        assert out["status"] != common.J_P3_NOT_APPLICABLE, tag
    v0 = common.assess_j_p3(
        {},
        tag="final_C4G2_LAS_K1_IMUA",
        rod_reading=True,
        rod_basis="test",
        head_only_declared=False,
    )
    assert v0["status"] == common.J_P3_NOT_APPLICABLE


def test_replay_tools_refuse_imua_records() -> None:
    """The harness T4h replay refuses ``_IMUA``; the Chrono replay takes it since P-8 (an
    ``_IMUA`` tag without its ``imu_sensor`` block is refused there, ``test_imua_replay``) and
    refuses ``_IMUAR``."""
    import chrono_t45_replay
    import t4h_replay

    with pytest.raises(t4h_replay.IdealRecordError):
        t4h_replay.reject_ideal_record({"controller_tag": "final_C4G2_P3_LAS_K1_IMUA"}, "x")
    chrono_t45_replay.reject_ideal_record(
        {"c2_setup": {"expect_controller": {"name": "final_C4G2_LAS_K1_IMUA"}}}, "x"
    )
    with pytest.raises(chrono_t45_replay.IdealRecordError):
        chrono_t45_replay.reject_ideal_record(
            {"c2_setup": {"expect_controller": {"name": "final_C4G2_LAS_K1_IMUAR"}}}, "x"
        )
    with pytest.raises(chrono_t45_replay.IdealRecordError):
        chrono_t45_replay.a_type_setting(
            {"c2_setup": {"expect_controller": {"name": "final_C4G2_LAS_K1_IMUA"}}}, "x"
        )


# --- noise path (P-3) and the confirmation runner ------------------------------------------
def test_noise_wrapper_installs_only_with_a_setting() -> None:
    noise = importlib.import_module("imu_a_noise")
    screen = noise.screen
    adapter, rebuild = screen.SensorAdapter, screen._rebuild_controller
    try:
        assert noise.install(imu.ImuSetting()) is False
        assert screen.SensorAdapter is adapter
        assert noise.install(imu.ImuSetting("inclinometer", "v5_A")) is True
        assert screen.SensorAdapter.keywords["attitude_sensor"].kind == "inclinometer"
        level = screen.LEVELS["L2"]
        config = noise._rebuild(imu.ImuSetting("inclinometer", "v5_A"))
        assert callable(config)
        assert noise._rate_noise_std(level, imu.ImuSetting("inclinometer", "v5_A")) > 0.0
    finally:
        screen.SensorAdapter, screen._rebuild_controller = adapter, rebuild


def test_noise_wrapper_setting_record_and_usage(tmp_path) -> None:
    noise = importlib.import_module("imu_a_noise")
    out = tmp_path / "run.json"
    setting = imu.ImuSetting("inclinometer", "v5_A")
    assert noise.write_setting_record(out, setting) is None
    record = json.loads(noise.setting_record_path(out).read_text(encoding="utf-8"))
    assert record[imu.RECORD_KEY]["gains_preset"] == "v5_A"
    assert noise.write_setting_record(out, setting) is None  # a resume, same setting
    other = imu.ImuSetting("inclinometer", "study_Ag")
    assert "another" in noise.write_setting_record(out, other)
    assert noise.main([]) == 2
    assert noise.main([str(ROOT), "run", str(tmp_path / "x.json")]) == 2  # no inclinometer
    assert (
        noise.main(
            [str(ROOT), "--imu-model", "inclinometer", "--imu-gains", "study_Ag", "run", str(out)]
        )
        == 2
    )  # another setting than the record
    os.environ.pop(imu.IMU_MODEL_ENV, None)
    os.environ.pop(imu.IMU_GAINS_ENV, None)


def test_check_jobs_and_frozen_key_file(tmp_path) -> None:
    check = importlib.import_module("imua_check")
    jobs = check.check_jobs()
    assert len(jobs) == 50
    assert sum(1 for job in jobs if job.get("u9_metrics")) == 42
    steady = [job for job in jobs if not job.get("u9_metrics")]
    assert {job["setting"] for job in steady} == {"VB"} and {job["eps"] for job in steady} == {0.0}
    assert len(check.arm_jobs(jobs)) == 100
    with pytest.raises(ValueError, match="freeze"):
        check.frozen_jobs(tmp_path)
    spec = tmp_path / "spec" / "imua_check_spec.md"
    spec.parent.mkdir()
    spec.write_text("# spec\n\n## 개정 1 (결과 전, test)\n", encoding="utf-8")
    frozen = check.freeze(tmp_path, spec)
    assert frozen["keys"] == 50 and len(check.frozen_jobs(tmp_path)[0]) == 50
    with pytest.raises(FileExistsError):
        check.freeze(tmp_path, spec)
    keys = tmp_path / check.KEYS_FILE
    keys.write_text(keys.read_text(encoding="utf-8").replace('"S2"', '"S9"', 1), encoding="utf-8")
    with pytest.raises(ValueError, match="sha256"):
        check.frozen_jobs(tmp_path)


def test_run_v5_imu_options_are_checked() -> None:
    import run_v5

    with pytest.raises(SystemExit):
        run_v5._parse_args(["u9_targeted", "--imu-gains", "v5_A"])
    with pytest.raises(SystemExit):
        run_v5._parse_args(["u9_targeted", "--imu-model", "inclinometer"])
    os.environ.pop(imu.IMU_MODEL_ENV, None)
    os.environ.pop(imu.IMU_GAINS_ENV, None)


def test_a2_vb_job_records_attitude_in_t4h(tmp_path) -> None:
    """One VB job of the a2 set (arm A2) end to end: the T4h record holds the attitude and the
    inclinometer readings; the line has the revision 2 G5b fields."""
    script = tmp_path / "one_vb_job.py"
    t4h = tmp_path / "t4h"
    script.write_text(
        "import json, sys\n"
        f"sys.path.insert(0, {str(COUPLED)!r})\n"
        "import numpy as np\n"
        "import imua_check\n"
        "job = {'case': 'R3', 'eps': 0.0, 'setting': 'VB', 'eta_v': 0.85, 'u9_metrics': True,"
        f" 'imu_arm': 'A2', 'imua_record_attitude': True, 't4h_dir': {str(t4h)!r}}}\n"
        "line = imua_check.run_arm_job(job)\n"
        "out = {k: line.get(k) for k in ('error', 'controller_tag', 'imu_sensor', 't4h_file',"
        " 'imua_check_g5')}\n"
        "if line.get('t4h_file'):\n"
        "    with np.load(imua_check.Path(job['t4h_dir']) / line['t4h_file']) as z:\n"
        "        out['arrays'] = {k: list(z[k].shape) for k in z.files}\n"
        "        true = np.isfinite(z['attitude_true_rad']).all(axis=1)\n"
        "        incl = np.isfinite(z['attitude_true_at_inclinometer_rad']).all(axis=1)\n"
        "        out['nan_true'] = int((~true).sum())\n"
        "        out['true_nan_only_after'] = bool(true[:-1].all())\n"
        "        out['nan_incl'] = int((~incl).sum())\n"
        "print(json.dumps(out))\n",
        encoding="utf-8",
    )
    done = subprocess.run(
        [sys.executable, "-I", "-B", str(script)],
        cwd=tmp_path,
        env={**os.environ, **THREAD_ENV},
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=900,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    out = json.loads(done.stdout.strip().splitlines()[-1])
    assert out["error"] is None and out["controller_tag"].endswith("_IMUA")
    assert out["imu_sensor"]["gains_preset"] == "v5_A2"
    arrays = out["arrays"]
    n_periods = arrays["t_s"][0]
    assert arrays["attitude_true_rad"] == [n_periods, 2]
    assert arrays["attitude_filtered_deg"] == [n_periods, 2]
    assert arrays["inclinometer_rad"][1] == 2 and arrays["inclinometer_rad"][0] >= 10 * n_periods
    assert arrays["inclinometer_t_s"][0] == arrays["inclinometer_rad"][0]
    # the last controller period has no 1 ms row (as T4h true_force): NaN there only
    assert out["nan_true"] <= 1 and out["true_nan_only_after"]
    assert out["nan_incl"] <= 10
    g5 = out["imua_check_g5"]
    assert {
        "ready_tail_shape_ok",
        "n_tail_shape_violations",
        "ready_post_tail_max_abs_command_m_s",
        "n_periods_post_tail",
    } <= set(g5)


def test_one_u9_job_per_arm_end_to_end(tmp_path) -> None:
    """One U-9 V0 job through ``imua_check.run_arm_job`` in its own process per arm."""
    script = tmp_path / "one_job.py"
    script.write_text(
        "import json, sys\n"
        f"sys.path.insert(0, {str(COUPLED)!r})\n"
        "import imua_check\n"
        "job = {'case': 'R3', 'eps': 0.0, 'setting': 'V0', 'u9_metrics': True,"
        " 'imu_arm': sys.argv[1]}\n"
        "line = imua_check.run_arm_job(job)\n"
        "print(json.dumps({k: line.get(k) for k in ('error', 'controller_tag', 'imu_sensor',"
        " 'commands_sha256', 'imu_arm', 'final_phase', 'imua_check_g5', 'command_stats')}))\n",
        encoding="utf-8",
    )
    lines = {}
    for arm in ("R0", "A-v5"):
        done = subprocess.run(
            [sys.executable, "-I", "-B", str(script), arm],
            cwd=tmp_path,
            env={**os.environ, **THREAD_ENV},
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=900,
        )
        assert done.returncode == 0, done.stderr[-2000:]
        lines[arm] = json.loads(done.stdout.strip().splitlines()[-1])
    assert lines["R0"]["error"] is None and lines["A-v5"]["error"] is None
    assert lines["R0"]["controller_tag"] == "final_C4G2_LAS_K1"
    assert lines["R0"]["imu_sensor"] is None
    assert lines["A-v5"]["controller_tag"] == "final_C4G2_LAS_K1_IMUA"
    assert lines["A-v5"]["imu_sensor"]["gains_preset"] == "v5_A"
    assert lines["A-v5"]["commands_sha256"] != lines["R0"]["commands_sha256"]
    for line in lines.values():  # the G5 inputs come from the run's own 10 Hz series
        g5 = line["imua_check_g5"]
        assert g5["t_first_done_s"] is not None and g5["n_periods_pre_done"] > 0
        assert 0 <= sum(g5["n_rev_pre_done_by_leg"]) <= line["command_stats"]["n_rev"]
        assert g5["t_last_ready_entry_s"] is not None and g5["n_periods_ready_tail"] > 0
        assert g5["ready_tail_max_abs_command_m_s"] is not None
        assert g5["n_ready_relevels"] >= 0
