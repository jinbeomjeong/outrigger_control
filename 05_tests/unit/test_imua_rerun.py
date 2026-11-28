"""v5 paper A-type IMU on the U-3 / U-6 screens and the records (P-2, P-5, P-6).

* P-2 ``v5_rerun``: ``--imu-model`` / ``--imu-gains`` parsed (argparse and the positional r72
  CLI), checked, exported for the workers; a full-IMU parse clears them;
* P-6: the C8 skeleton behind the inclinometer (``imu_a_harness.make_industry_class``) and the
  attitude-sample path of ``b5_baseline_compare.IndustryC8``; the IND tags;
* P-5 ``imua_records``: names, folder refusal, the true attitude rule, exclusive writes, one
  record of a logged C2 controller with the T4h array names;
* ``u3_reuse``: the A-type tag and ``imu_sensor`` checks of a reused D-1 line.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pytest

from outrigger_sim.control.c2 import C2Config, C2Geometry
from outrigger_sim.params import load_params
from outrigger_sim.sensors.attitude_only import unit_gravity_specific_force
from outrigger_sim.signals import Measurements

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
S9 = ROOT / "04_scripts" / "03_control" / "s9"
for _path in (COUPLED, S9):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import imu_a_harness as imu  # noqa: E402
import imua_records  # noqa: E402
import u3_reuse  # noqa: E402
import v5_rerun  # noqa: E402

V5_A = imu.ImuSetting("inclinometer", "v5_A")
IMU_S = 0.01
PERIOD_S = 0.1
ENV_NAMES = (imu.IMU_MODEL_ENV, imu.IMU_GAINS_ENV, imua_records.RECORD_DIR_ENV)


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Every test starts and ends without the A-type environment."""
    for name in ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    yield
    for name in ENV_NAMES:
        os.environ.pop(name, None)


@pytest.fixture(scope="module")
def geometry() -> C2Geometry:
    return C2Geometry.from_params(load_params())


def tilted_measurements(t_s: float, tilt_rad: tuple[float, float]) -> Measurements:
    force = unit_gravity_specific_force(*tilt_rad)
    strokes = np.full(4, 0.1)
    return Measurements(
        t_s=t_s,
        specific_force_m_s2=force,
        angular_rate_rad_s=np.zeros(3),
        head_pressure_Pa=np.full(4, 50e5),
        stroke_m=strokes,
        stroke_corrected_m=strokes,
        imu_specific_force_samples_m_s2=np.tile(force, (10, 1)),
    )


# --- P-2: options ------------------------------------------------------------------------------
def _parsed(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    v5_rerun.add_arguments(parser, with_reuse=True)
    return parser.parse_args(argv)


def test_options_take_the_a_type_and_export_it() -> None:
    options = v5_rerun.options_from_args(
        _parsed(["--v5-setting", "VB", "--imu-model", "inclinometer", "--imu-gains", "v5_A"])
    )
    assert options.imu == V5_A and options.setting == "VB"
    assert imu.setting_from_environment() == V5_A
    full = v5_rerun.options_from_args(_parsed(["--v5-setting", "VB"]))
    assert not full.imu.is_active
    assert imu.IMU_MODEL_ENV not in os.environ  # a full-IMU parse clears the parent's export


@pytest.mark.parametrize(
    "argv",
    [
        ["--imu-model", "inclinometer", "--imu-gains", "v5_A"],  # no --v5-setting
        ["--v5-setting", "V0", "--imu-model", "inclinometer"],  # no preset
        ["--v5-setting", "V0", "--imu-gains", "v5_A"],  # preset without the inclinometer
    ],
)
def test_options_refuse_incomplete_a_type_requests(argv) -> None:
    with pytest.raises(SystemExit):
        v5_rerun.options_from_args(_parsed(argv))


def test_split_argv_takes_the_imu_options() -> None:
    argv = ["r72.py", "root", "out.json", "4", "--v5-setting", "V0", "--imu-model",
            "inclinometer", "--imu-gains", "v5_A"]
    rest, options = v5_rerun.split_argv(argv)
    assert rest == ["r72.py", "root", "out.json", "4"]
    assert options.imu == V5_A and imu.setting_from_environment() == V5_A
    with pytest.raises(SystemExit):
        v5_rerun.split_argv(["r72.py", "--imu-model", "inclinometer", "--imu-gains", "v5_A"])
    with pytest.raises(SystemExit):
        v5_rerun.split_argv(["r72.py", "--v5-setting", "V0", "--imu-gains"])  # no value


def test_check_out_path_names_and_guards_the_record_folder(tmp_path) -> None:
    out = tmp_path / "u3_slope_VB.json"
    options = v5_rerun.RerunOptions(setting="VB", imu=V5_A)
    v5_rerun.check_out_path(out, options)
    assert imua_records.record_dir_from_environment() == (tmp_path / "u3_slope_VB_imua")
    (tmp_path / "u3_slope_VB_imua").mkdir()
    (tmp_path / "u3_slope_VB_imua" / "x.npz").write_bytes(b"")
    with pytest.raises(SystemExit, match="never overwritten"):
        v5_rerun.check_out_path(out, v5_rerun.RerunOptions(setting="VB", imu=V5_A,
                                                           overwrite=True))
    os.environ.pop(imua_records.RECORD_DIR_ENV)
    v5_rerun.check_out_path(tmp_path / "other.json", v5_rerun.RerunOptions(setting="VB"))
    assert imua_records.RECORD_DIR_ENV not in os.environ  # nothing behind the full IMU


def test_file_meta_adds_the_a_type_blocks_only_for_the_a_type() -> None:
    plain = v5_rerun.file_meta(v5_rerun.RerunOptions(setting="V0"), ["k"])
    assert imu.RECORD_KEY not in plain and "imua_record_dir" not in plain
    a_type = v5_rerun.file_meta(v5_rerun.RerunOptions(setting="V0", imu=V5_A), ["k"])
    assert a_type[imu.RECORD_KEY]["gains_preset"] == "v5_A"
    assert "gains_preset" not in a_type["imu_sensor_industry"]
    assert {k: v for k, v in a_type.items() if k not in plain} .keys() == {
        imu.RECORD_KEY, "imu_sensor_industry", "imua_record_dir"}


def test_a_type_record_is_empty_behind_the_full_imu() -> None:
    assert v5_rerun.a_type_record(None, object(), tag="IND", controller_name="IND",
                                  record_key=None) == {}


# --- P-6: the C8 skeleton behind the inclinometer -------------------------------------------
@pytest.fixture(scope="module")
def b5():
    import b5_baseline_compare

    return b5_baseline_compare


def _phase_values(b5) -> dict[str, str]:
    return {phase: value.value for phase, value in b5.IND_PHASE_AS_C2.items()}


def test_industry_attitude_samples_go_into_the_same_low_pass(b5) -> None:
    params = load_params()
    reference = b5.IndustryC8.from_params(params)
    angles = b5.IndustryC8.from_params(params)
    tilt = (math.radians(0.3), math.radians(-0.15))
    for period in range(30):
        measured = tilted_measurements(PERIOD_S * (period + 1), tilt)
        reference.update(measured)
        delivered = imu.attitude_measurements(_ideal_sensor(), measured, IMU_S)
        as_angles = Measurements(**{**delivered.__dict__,
                                    "imu_attitude_samples_rad": np.tile(tilt, (10, 1))})
        angles.update(as_angles)
    # same filter, same raw tilt: the angle path and the specific-force path agree
    assert angles._roll_rad == pytest.approx(reference._roll_rad, abs=1e-12)
    assert angles._pitch_rad == pytest.approx(reference._pitch_rad, abs=1e-12)


def _ideal_sensor():
    from outrigger_sim.sensors.attitude_only import AttitudeSensorModel
    from outrigger_sim.sensors.imu import ImuErrorConfig

    return AttitudeSensorModel(ImuErrorConfig(sample_period_s=IMU_S), V5_A.sensor_config())


def test_industry_class_reads_the_inclinometer_and_logs(b5) -> None:
    a_type = imu.make_industry_class(b5.IndustryC8, V5_A, IMU_S, _phase_values(b5))
    controller = b5.HarnessIndustry(a_type.from_params(load_params()))
    tilt = (math.radians(0.4), math.radians(-0.2))
    for period in range(60):
        controller.update(tilted_measurements(PERIOD_S * (period + 1), tilt))
    inner = controller.inner
    assert inner._roll_rad == pytest.approx(tilt[0], abs=math.radians(0.01))
    assert len(inner.__dict__[imu.READING_LOG_KEY]) == 600
    log = inner.__dict__[imu.INDUSTRY_PERIOD_LOG_KEY]
    assert len(log) == 60 and log[0][1] in set(_phase_values(b5).values())
    assert inner.meta()[imu.RECORD_KEY]["model"] == "inclinometer"
    assert "gains_preset" not in inner.meta()[imu.RECORD_KEY]
    assert imu.a_type_setting_of(controller) == V5_A
    assert imu.with_industry_imu_tag("IND", controller) == "IND_IMUA"
    plain = b5.HarnessIndustry(b5.IndustryC8.from_params(load_params()))
    assert imu.a_type_setting_of(plain) is None
    assert imu.with_industry_imu_tag("IND_LAS", plain) == "IND_LAS"
    inner.reset()
    assert imu.INDUSTRY_PERIOD_LOG_KEY not in inner.__dict__


def test_industry_las_subclass_keeps_its_slowdown_settings(b5) -> None:
    a_type = imu.make_industry_class(b5.IndustryC8Las, V5_A, IMU_S, _phase_values(b5))
    controller = a_type.from_params(load_params())
    assert controller.slow_settings == b5.IndustryLiftoffSlowSettings()
    assert "liftoff_approach_slow" in controller.meta()


def test_industry_class_follows_the_environment(b5) -> None:
    phases = _phase_values(b5)
    assert v5_rerun.industry_class(b5.IndustryC8, IMU_S, phases) is b5.IndustryC8
    imu.set_environment("inclinometer", "v5_A")
    a_type = v5_rerun.industry_class(b5.IndustryC8, IMU_S, phases)
    assert a_type is not b5.IndustryC8 and issubclass(a_type, b5.IndustryC8)
    assert v5_rerun.industry_class(b5.IndustryC8, IMU_S, phases) is a_type  # cached


# --- P-5: records -----------------------------------------------------------------------------
def test_record_names_are_safe_and_unique() -> None:
    first = imua_records.record_file_name("g6|G1+J1@FL|top|Fs8_C2", {"key": 1})
    second = imua_records.record_file_name("g6|G1+J1@FL|top|Fs8_C2", {"key": 2})
    assert first != second and first.endswith(".npz") and "|" not in first
    assert first.startswith("g6_G1+J1@FL_top_Fs8_C2_")


def test_true_attitude_takes_the_nearest_row_within_half_a_step() -> None:
    from harness_flow import COLUMN

    rows = np.zeros((3, max(COLUMN.values()) + 1))
    rows[:, COLUMN["t"]] = (0.0, 0.001, 0.002)
    rows[:, COLUMN["roll"]] = (1.0, 2.0, 3.0)
    rows[:, COLUMN["pitch"]] = (-1.0, -2.0, -3.0)
    out = imua_records.true_attitude_at(rows, [0.0011, 0.0019, 0.0030])
    np.testing.assert_array_equal(out[:2], [[2.0, -2.0], [3.0, -3.0]])
    assert np.isnan(out[2]).all()  # 1 ms past the last row
    assert np.isnan(imua_records.true_attitude_at(None, [0.0])).all()


def test_write_record_never_replaces_a_file(tmp_path) -> None:
    arrays = {"t_s": np.zeros(2)}
    imua_records.write_record(tmp_path, "a.npz", arrays, {"form": imua_records.RECORD_FORM})
    with pytest.raises(FileExistsError):
        imua_records.write_record(tmp_path, "a.npz", arrays, {})


def test_line_fields_of_a_logged_a_type_c2_run(tmp_path, geometry) -> None:
    """One logged A-type C2 controller (no plant): the G5 inputs, the record with the T4h array
    names and the NaN truth without plant rows."""
    import verdict_runs

    from outrigger_sim.control import c2

    original = c2.C2Controller
    try:
        c2.C2Controller = imu.make_controller_class(original, V5_A)
        logged = verdict_runs.install_logged_controller().C2Controller
        controller = logged(geometry, C2Config().with_10hz_d1())
    finally:
        c2.C2Controller = original
        verdict_runs._ORIGINALS.pop("controller", None)
    tilt = (math.radians(0.3), 0.0)
    for period in range(20):
        controller.update(tilted_measurements(PERIOD_S * (period + 1), tilt))
    fields = imua_records.line_fields(None, controller, label="k_C2", identity={"key": "k"},
                                      controller_tag="final_C4G2_LAS_K1_IMUA",
                                      imu_sensor=V5_A.to_meta(), folder=tmp_path)
    assert set(fields) == {imua_records.G5_KEY, imua_records.RECORD_FILE_KEY}
    assert fields[imua_records.G5_KEY]["t_end_s"] == pytest.approx(2.0)
    with np.load(tmp_path / fields[imua_records.RECORD_FILE_KEY], allow_pickle=False) as data:
        assert {"t_s", "phase", "command_m_s", "attitude_filtered_deg", "attitude_true_rad",
                "inclinometer_t_s", "inclinometer_rad", "attitude_true_at_inclinometer_rad",
                "true_force_N", "true_force_min_N", "meta_json"} == set(data.files)
        assert data["t_s"].shape == (20,) and data["inclinometer_rad"].shape == (200, 2)
        assert np.isnan(data["attitude_true_rad"]).all()
        meta = json.loads(str(data["meta_json"]))
    assert meta["form"] == imua_records.RECORD_FORM and meta["has_plant_rows"] is False
    no_folder = imua_records.line_fields(None, controller, label="k", identity={},
                                         controller_tag=None, imu_sensor={}, folder=None)
    assert set(no_folder) == {imua_records.G5_KEY}
    with pytest.raises(ValueError, match="10 Hz series"):
        imua_records.line_fields(None, object(), label="x", identity={}, controller_tag=None,
                                 imu_sensor={}, folder=None)


# --- u3_reuse: the A-type D-1 line -------------------------------------------------------------
def _d1_line(tag: str, imu_sensor: dict | None = None) -> dict:
    line = {"controller_tag": tag}
    if imu_sensor is not None:
        line[imu.RECORD_KEY] = json.loads(json.dumps(imu_sensor))
    return line


def test_reuse_tag_check_follows_the_a_type_setting() -> None:
    plain = _d1_line("final_C4G2_P3_LAS_K1")
    assert u3_reuse._tag_problem(plain, "VB") == ""
    imu.set_environment("inclinometer", "v5_A")
    assert u3_reuse._tag_problem(plain, "VB").startswith("Q-6")
    a_type = _d1_line("final_C4G2_P3_LAS_K1_IMUA", V5_A.to_meta())
    assert u3_reuse._tag_problem(a_type, "VB") == ""
    other_preset = _d1_line("final_C4G2_P3_LAS_K1_IMUA",
                            imu.ImuSetting("inclinometer", "v5_A2").to_meta())
    assert u3_reuse._tag_problem(other_preset, "VB").startswith("Q-7")
