"""C-1: the v5 paper A-type IMU on the Chrono runners (``04_scripts/02_chrono/imua_chrono.py``).

No Chrono step runs here: arguments, settings round trip, controller config and tags, the run_S9
tag table, the truth alignment rules and the attitude record. The runner parts that need pychrono
skip without it (dynamics-dev). cad 2026-11-28.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from outrigger_sim.control.c2 import C2Config
from outrigger_sim.hydraulics.v5_options import HydraulicOptions, controller_tag, with_switch_tags

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHRONO_DIR = PROJECT_ROOT / "04_scripts" / "02_chrono"
COUPLED_DIR = PROJECT_ROOT / "04_scripts" / "04_hydraulic" / "coupled"
V0_TAG, VB_TAG = "final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1_IMUA"
A_TYPE = ["--imu-model", "inclinometer", "--imu-gains", "v5_A"]


def _import(folder: Path, name: str):
    sys.path.insert(0, str(folder))
    try:
        return __import__(name)
    finally:
        sys.path.remove(str(folder))


@pytest.fixture(scope="module")
def ic():
    return _import(CHRONO_DIR, "imua_chrono")


@pytest.fixture(scope="module")
def harness():
    return _import(COUPLED_DIR, "imu_a_harness")


class _Usage:
    @staticmethod
    def error(msg: str) -> None:
        raise SystemExit(f"usage: {msg}")


def _parse(ic, argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    ic.add_arguments(parser)
    return parser.parse_args(argv)


def _tag(options, config) -> str | None:
    return controller_tag(options, config) or with_switch_tags(None, config)


# ------------------------------------------------------------------------------- arguments
def test_absent_arguments_leave_no_attribute(ic) -> None:
    args = _parse(ic, [])
    assert vars(args) == {}
    assert ic.setting_of_args(_Usage, args, None) is None


def test_names_and_choices_match_the_harness(ic, harness) -> None:
    ours, theirs = argparse.ArgumentParser(), argparse.ArgumentParser()
    ic.add_arguments(ours)
    harness.add_arguments(theirs)

    def options(parser):
        return {a.option_strings[0]: (a.dest, tuple(a.choices))
                for a in parser._actions if a.choices}

    assert options(ours) == options(theirs)


@pytest.mark.parametrize("argv, expect, message", [
    (["--imu-gains", "v5_A"], V0_TAG, "needs --imu-model inclinometer"),
    (["--imu-model", "full", "--imu-gains", "v5_A"], None, "needs --imu-model inclinometer"),
    (["--imu-model", "inclinometer"], V0_TAG, "needs --imu-gains"),
    (A_TYPE, None, "needs --expect-controller"),
])
def test_usage_errors(ic, argv, expect, message) -> None:
    with pytest.raises(SystemExit, match=message):
        ic.setting_of_args(_Usage, _parse(ic, argv), expect)


def test_full_model_alone_is_the_full_imu(ic) -> None:
    assert ic.setting_of_args(_Usage, _parse(ic, ["--imu-model", "full"]), None) is None


def test_active_setting_and_settings_round_trip(ic, harness) -> None:
    setting = ic.setting_of_args(_Usage, _parse(ic, A_TYPE), V0_TAG)
    assert setting == harness.ImuSetting("inclinometer", "v5_A")
    stored = json.loads(json.dumps(ic.to_settings(setting)))
    assert ic.from_settings(stored) == setting
    assert ic.from_settings(None) is None
    with pytest.raises(ValueError):
        ic.from_settings({"model": "full", "gains": "v5_A"})


# ------------------------------------------------------------------------- config and tags
@pytest.mark.parametrize("options, tag", [
    (None, V0_TAG), (HydraulicOptions(extend_start_tracked=True), VB_TAG)])
def test_config_last_and_tag(ic, harness, options, tag) -> None:
    setting = harness.ImuSetting("inclinometer", "v5_A")
    base = C2Config().with_10hz_d1()
    config = ic.controller_config(setting, base)
    assert config == setting.controller_config(base, rate_noise_std=0.0)
    assert str(config.imu_outputs) == "attitude"
    gains = harness.GAINS["v5_A"]
    got = (config.gains.attitude_kp_1_s, config.gains.attitude_ki_1_s2, config.gains.guard_kg_1_s)
    assert got == (gains["attitude_kp"], gains["attitude_ki"], gains["guard_kg"])
    assert _tag(options, config) == tag
    ic.check_tag("row", _tag(options, config), tag)


def test_check_tag_refuses(ic) -> None:
    with pytest.raises(SystemExit, match="no _IMUA"):
        ic.check_tag("row", "final_C4G2_LAS_K1", "final_C4G2_LAS_K1")
    with pytest.raises(SystemExit, match="!= --expect-controller"):
        ic.check_tag("row", V0_TAG, VB_TAG)
    with pytest.raises(SystemExit):
        ic.check_tag("row", V0_TAG, None)


def test_imu_grade_rule(ic) -> None:
    ic.check_imu_grade("row", "ideal")
    with pytest.raises(SystemExit, match="G-e"):
        ic.check_imu_grade("row", "normal_zeroed")


def test_imu_sensor_block_differs_in_raw_imu_only(ic, harness) -> None:
    setting = harness.ImuSetting("inclinometer", "v5_A")
    block = ic.imu_sensor_block(setting)
    want = setting.to_meta()
    assert set(block) == set(want) and "rate_noise_std" not in block
    assert [k for k in want if block[k] != want[k]] == ["raw_imu"]
    assert ic.controller_meta(setting, {"period_s": 0.1}) == {"period_s": 0.1,
                                                             "imu_sensor": block}


def test_imu_sensor_block_passes_the_expected_sensor_rule(ic, harness, tmp_path) -> None:
    expected = _import(COUPLED_DIR, "imua_expected_sensor")
    result = tmp_path / "result.json"
    meta = ic.controller_meta(harness.ImuSetting("inclinometer", "v5_A"), {})
    result.write_text(json.dumps({"controller_meta": meta}), encoding="utf-8")
    harness_c2 = expected.harness_blocks()["harness_c2"]
    assert expected.chrono_block(result, harness_c2) == json.loads(json.dumps(meta["imu_sensor"]))


def test_raw_imu_is_error_free(ic) -> None:
    from outrigger_sim.sensors.imu import ImuErrorConfig

    assert ic.raw_imu_config() == ImuErrorConfig(sample_period_s=0.01)


# ------------------------------------------------------------------------------ truth rules
def test_force_at_equals_the_replay_alignment(ic) -> None:
    replay = _import(COUPLED_DIR, "chrono_t45_replay")
    t_rows = np.round(np.arange(0.0, 2.0, 1e-3) + 8.0, 9)
    force = np.random.default_rng(1).normal(size=(t_rows.size, 4))
    low = force - 1.0
    t_s = np.array([8.0, 8.1, 8.2000004, 8.3002, 9.999, 12.0])  # 8.3002: next row 0.8 ms away
    value, minimum = ic.force_at(t_rows, force, low, t_s)
    index, has = replay.align_truth(t_rows, t_s)
    np.testing.assert_array_equal(value, np.where(has[:, None], force[index], np.nan))
    np.testing.assert_array_equal(minimum, np.where(has[:, None], low[index], np.nan))
    assert np.isnan(value[3]).all() and np.isnan(value[-1]).all()


def test_true_attitude_nearest_row(ic) -> None:
    from outrigger_sim.frames import quat_from_euler_zyx

    t_rows = np.array([0.0, 0.001, 0.002])
    roll = np.array([0.01, 0.02, 0.03])
    pitch = np.array([-0.01, -0.02, -0.03])
    quat = quat_from_euler_zyx(np.zeros(3), pitch, roll)
    out = ic.true_attitude_at(t_rows, quat, [0.0004, 0.0016, 0.0026])
    np.testing.assert_allclose(out[:2], [[0.01, -0.01], [0.03, -0.03]], atol=1e-12)
    assert np.isnan(out[2]).all()


# ------------------------------------------------------------------------------- the record
def test_attitude_record_keys_and_meta(ic, harness, tmp_path) -> None:
    from outrigger_sim.frames import quat_from_euler_zyx

    c2 = SimpleNamespace(phase=SimpleNamespace(value="level"),
                         filtered_attitude_rad=(0.001, -0.002),
                         events=[SimpleNamespace(t_s=8.05, name="INFO_X")])
    rec = ic.AttitudeRecorder(c2)
    for k in range(3):
        samples = np.column_stack([np.full(10, 0.001 * k), np.full(10, -0.002)])
        rec(SimpleNamespace(t_s=8.1 + 0.1 * k, imu_attitude_samples_rad=samples),
            SimpleNamespace(leg_speed_m_s=np.full(4, 0.001 * k)))
    t_rows = np.round(np.arange(8.0, 8.4, 1e-3), 9)
    truth = {"t": t_rows, "body_quat_wxyz": quat_from_euler_zyx(np.zeros(t_rows.size), 0.0, 0.0),
             "F_pressure": np.ones((t_rows.size, 4)),
             "F_pressure_min_interval": np.zeros((t_rows.size, 4))}
    setting = harness.ImuSetting("inclinometer", "v5_A")
    name = rec.write(tmp_path, truth, setting=setting, controller_tag=V0_TAG,
                     identity={"case": "x"}, F_min_N=9414.589)
    assert name == ic.RECORD_NAME
    with np.load(tmp_path / name, allow_pickle=False) as data:
        assert set(data.files) == {
            "t_s", "phase", "command_m_s", "attitude_filtered_deg", "attitude_true_rad",
            "inclinometer_t_s", "inclinometer_rad", "attitude_true_at_inclinometer_rad",
            "true_force_N", "true_force_min_N", "meta_json"}
        assert data["inclinometer_t_s"].shape == (30,)
        np.testing.assert_allclose(data["inclinometer_t_s"][:10],
                                   8.1 - 0.01 * np.arange(9, -1, -1))
        assert data["true_force_N"].shape == (3, 4) and np.all(data["true_force_N"] == 1.0)
        assert list(data["phase"]) == ["level"] * 3
        meta = json.loads(str(data["meta_json"]))
    assert meta["form"] == "imua_attitude/1"
    assert meta["imu_sensor"] == ic.imu_sensor_block(setting)
    assert meta["events"] == [[8.05, "INFO_X"]] and meta["controller_tag"] == V0_TAG
    with pytest.raises(FileExistsError):
        rec.write(tmp_path, truth, setting=setting, controller_tag=None, identity={}, F_min_N=None)


def test_record_keys_are_the_harness_ones(ic) -> None:
    records = _import(COUPLED_DIR, "imua_records")
    assert (ic.RECORD_FORM, ic.RECORD_FILE_KEY) == (records.RECORD_FORM, records.RECORD_FILE_KEY)
    assert ic.ATTITUDE_ROW_TOL_S == records.ATTITUDE_ROW_TOL_S


def test_record_without_attitude_samples_refused(ic) -> None:
    rec = ic.AttitudeRecorder(SimpleNamespace(phase="x", filtered_attitude_rad=(0.0, 0.0)))
    with pytest.raises(RuntimeError):
        rec(SimpleNamespace(t_s=0.1, imu_attitude_samples_rad=None),
            SimpleNamespace(leg_speed_m_s=np.zeros(4)))


def test_import_leaves_sys_path(ic, monkeypatch) -> None:
    monkeypatch.delitem(sys.modules, "imu_a_harness")
    before = list(sys.path)
    module = ic._import_harness()
    assert sys.path == before
    assert module.__file__.startswith(str(ic.COUPLED_DIR))


# -------------------------------------------------------------------- runners (pychrono)
@pytest.fixture(scope="module")
def run_s9():
    pytest.importorskip("pychrono")
    return _import(CHRONO_DIR, "run_S9")


@pytest.fixture(scope="module")
def run_s8c():
    pytest.importorskip("pychrono")
    return _import(CHRONO_DIR, "run_S8C")


@pytest.mark.parametrize("tag, options", [
    (V0_TAG, None), (VB_TAG, HydraulicOptions(extend_start_tracked=True))])
def test_run_s9_imua_tags(run_s9, harness, tag, options) -> None:
    from outrigger_sim.hydraulics.v5_options import apply_controller_options
    from outrigger_sim.params import load_params

    config = C2Config().with_10hz_d1()
    if options is not None:
        config = apply_controller_options(config, options, load_params().actuator.max_speed_m_s,
                                          0.1)
    full = run_s9.controller_expectation(config, tag)
    assert not full["ok"]
    assert {c["path"] for c in full["checks"] if not c["ok"]} == {
        "imu_outputs", "attitude_only.probe_cue", "two_pressure.step_rule",
        "two_pressure.crawler_recontact_watch"}
    a_type = harness.ImuSetting("inclinometer", "v5_A").controller_config(config,
                                                                         rate_noise_std=0.0)
    assert run_s9.controller_expectation(a_type, tag)["ok"]
    assert _tag(options, a_type) == tag


def _level_args(run_s9, extra: list[str]):
    return run_s9.build_parser().parse_args(["level", "--soil", "J1", *extra])


def test_run_s9_level_parser(run_s9) -> None:
    args = _level_args(run_s9, [])
    assert not hasattr(args, "imu_model") and not hasattr(args, "imu_gains")
    assert run_s9.level_imu_setting(args) is None
    ok = _level_args(run_s9, [*A_TYPE, "--expect-controller", V0_TAG])
    assert run_s9.level_imu_setting(ok).gains == "v5_A"


@pytest.mark.parametrize("extra", [
    ["--imu-gains", "v5_A"],
    ["--imu-model", "inclinometer", "--expect-controller", V0_TAG],
    A_TYPE,
    [*A_TYPE, "--expect-controller", V0_TAG, "--imu-grade", "normal_zeroed"],
    [*A_TYPE, "--expect-controller", V0_TAG, "--k1-forced-block", "first"],
])
def test_run_s9_level_refusals(run_s9, extra) -> None:
    with pytest.raises(SystemExit):
        run_s9.level_imu_setting(_level_args(run_s9, extra))


@pytest.mark.parametrize("argv", [
    ["list", "--set", "p1r", *A_TYPE, "--expect-controller", V0_TAG],
    ["run", "--set", "p1r", "--only", "K0_top_roll4.4_Fs0", *A_TYPE],
    ["run", "--set", "p1r", "--only", "K0_top_roll4.4_Fs0", "--imu-gains", "v5_A"],
])
def test_run_s8c_refusals(run_s8c, argv) -> None:
    with pytest.raises(SystemExit):
        run_s8c.main(argv)


def test_run_s8c_refuses_l1r_cases(run_s8c, harness, tmp_path) -> None:
    l1r = next(c for c in run_s8c.case_table().values() if c.engine != "L2b_NSC")
    setting = harness.ImuSetting("inclinometer", "v5_A")
    with pytest.raises(SystemExit, match="L2b cases only"):
        run_s8c.run_batch([l1r], tag="t", layout="p7", check=True, duration_s=0.3,
                          batch_dir=tmp_path / "b", imu_a=setting)
    assert not (tmp_path / "b").exists()
