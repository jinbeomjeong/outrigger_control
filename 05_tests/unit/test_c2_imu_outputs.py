"""C2 with an attitude-only IMU (``control/imu_outputs.py``, imu_attitude_only design 6.2 / 6.5 5).

* the default (``full``) adds nothing to the config or the meta, ``with_imu_outputs("full")``
  returns an equal config, and a config needing the specific force is rejected (no silent
  fallback);
* the attitude filter on the delivered angles equals ``AttitudeEstimator.update_angles``;
* B1' without a gyro ends CHECK at ``check_time_s`` (``NO_GYRO``, one INFO event), where the
  normal-grade gyro extends it to 10 s;
* the sensor-attitude probe cue reads a 0.0236 deg step as a ratio of 1 (AHRS samples), the cue
  off leaves the band / stiffness verdict;
* DSb75 takes the least-squares slope of the sensor roll, GE1' the period-mean difference.
"""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest

from outrigger_sim.control.c2 import NO_GYRO_EVENT, C2Config, C2Controller, C2Geometry, C2Phase
from outrigger_sim.control.ground_contact import LoadBand, ProbeSample, evaluate_probe
from outrigger_sim.control.imu_outputs import (
    AttitudeOnlySettings,
    ImuOutputs,
    ProbeCue,
    attitude_difference_rate_rad_s,
    check_imu_outputs,
    d1_prime_two_pressure,
    least_squares_slope,
)
from outrigger_sim.control.standstill import (
    GyroBiasOutcome,
    StandstillGate,
    StandstillGateSettings,
)
from outrigger_sim.control.two_pressure import StepRule
from outrigger_sim.control.zero_calibration import ZeroCalibrationMode
from outrigger_sim.params import load_params
from outrigger_sim.sensors.attitude import CascadedLowPass
from outrigger_sim.sensors.attitude_only import (
    AttitudeSensorConfig,
    AttitudeSensorKind,
    AttitudeSensorModel,
    unit_gravity_specific_force,
)
from outrigger_sim.sensors.imu import ImuErrorConfig, imu_config_for_grade
from outrigger_sim.signals import Measurements

PERIOD_S = 0.1
IMU_S = 0.01
SAMPLES = 10
PROBE_STEP_RAD = math.radians(0.0236)
PROBE_RATIO_TOLERANCE = 0.02
PROBE_DEPTH_M = 2e-3
RAMP_RATE_RAD_S = math.radians(0.05)
NORMAL_B1_WINDOW_S = 10.0


@pytest.fixture(scope="module")
def geometry() -> C2Geometry:
    return C2Geometry.from_params(load_params())


def preset() -> C2Config:
    return C2Config().with_10hz_d1()


def attitude_config(**changes) -> C2Config:
    return preset().with_imu_outputs(ImuOutputs.ATTITUDE, **changes)


def reading(t_s: float, attitudes: np.ndarray, *, strokes=None, rates=None) -> Measurements:
    strokes = np.full(4, 0.1) if strokes is None else strokes
    return Measurements(
        t_s=t_s,
        specific_force_m_s2=unit_gravity_specific_force(*attitudes[-1]),
        angular_rate_rad_s=np.zeros(3) if rates is None else rates.mean(axis=0),
        head_pressure_Pa=np.zeros(4),
        stroke_m=strokes,
        stroke_corrected_m=strokes,
        imu_angular_rate_samples_rad_s=rates,
        imu_attitude_samples_rad=attitudes,
    )


def ramp_samples(period: int, rate_rad_s: float, start_rad=(0.0, 0.0)) -> np.ndarray:
    times = (period * SAMPLES + np.arange(1, SAMPLES + 1)) * IMU_S
    return np.column_stack([start_rad[0] + rate_rad_s * times, np.full(SAMPLES, start_rad[1])])


# --- defaults and validation ---------------------------------------------------------------
def test_default_config_and_meta_are_unchanged(geometry) -> None:
    for config in (C2Config(), preset()):
        assert config.imu_outputs is ImuOutputs.FULL
        assert config.with_imu_outputs("full") == config
        meta = C2Controller(geometry, config).meta()
        assert "imu_outputs" not in meta and "attitude_only" not in meta
        assert "attitude_cue" not in meta["probe"]


def test_attitude_meta_names_the_resolved_rules(geometry) -> None:
    meta = C2Controller(geometry, attitude_config(probe_cue=ProbeCue.OFF)).meta()
    assert meta["imu_outputs"] == "attitude"
    assert meta["attitude_only"]["probe_cue_resolved"] == "off"
    assert meta["attitude_only"]["attitude_cue"] is False
    assert meta["attitude_only"]["diff_sink_roll_rate_resolved"] == "attitude_lsq_slope"


def test_with_imu_outputs_sets_d1_prime_and_gains() -> None:
    config = attitude_config(
        attitude_kp=0.12,
        attitude_ki=0.006,
        guard_kg=0.10,
        attitude_time_constant_s=0.4,
        rate_noise_std=1e-4,
    )
    assert config.two_pressure == d1_prime_two_pressure(preset().two_pressure)
    assert config.two_pressure.step_rule is StepRule.EXPLAINED
    assert not config.two_pressure.crawler_recontact_watch
    assert config.two_pressure.imu_mass_before_ready is None
    assert (
        config.gains.attitude_kp_1_s,
        config.gains.attitude_ki_1_s2,
        config.gains.guard_kg_1_s,
    ) == (0.12, 0.006, 0.10)
    assert config.filters.attitude_time_constant_s == 0.4
    assert config.attitude_only.standstill_rate_noise_std_rad_s == 1e-4


@pytest.mark.parametrize(
    ("two_pressure_changes", "match"),
    [
        ({}, "explained_imu"),
        ({"step_rule": StepRule.EXPLAINED}, "crawler_recontact_watch"),
        (
            {"step_rule": StepRule.EXPLAINED, "crawler_recontact_watch": False},
            "imu_mass_before_ready",
        ),
    ],
)
def test_attitude_without_the_d1_prime_settings_is_rejected(two_pressure_changes, match) -> None:
    base = preset()
    two_pressure = replace(base.two_pressure, **two_pressure_changes)
    with pytest.raises(ValueError, match=match):
        replace(base, imu_outputs=ImuOutputs.ATTITUDE, two_pressure=two_pressure)


def test_other_invalid_combinations_are_rejected() -> None:
    config = attitude_config()
    with pytest.raises(ValueError, match="imu_sample_period_s"):
        replace(config, r8=replace(config.r8, imu_sample_period_s=None))
    with pytest.raises(ValueError, match="needs a gyro"):
        attitude_config(probe_cue=ProbeCue.RATE_INTEGRAL)
    with pytest.raises(ValueError, match="act only with"):
        replace(preset(), attitude_only=AttitudeOnlySettings(probe_cue="off"))
    with pytest.raises(ValueError, match="only with imu_outputs 'attitude'"):
        preset().with_imu_outputs(ImuOutputs.ATTITUDE_RATE, rate_noise_std=1e-4)
    with pytest.raises(ValueError):
        check_imu_outputs(
            ImuOutputs.ATTITUDE,
            AttitudeOnlySettings(diff_sink_roll_rate="gyro_mean"),
            IMU_S,
            d1_prime_two_pressure(preset().two_pressure),
        )


def test_attitude_needs_the_attitude_samples(geometry) -> None:
    controller = C2Controller(geometry, attitude_config())
    plain = replace(reading(0.1, np.zeros((SAMPLES, 2))), imu_attitude_samples_rad=None)
    with pytest.raises(ValueError, match="imu_attitude_samples_rad"):
        controller.update(plain)


# --- attitude filter ------------------------------------------------------------------------
def test_attitude_filter_runs_on_the_delivered_angles(geometry) -> None:
    config = attitude_config()
    controller = C2Controller(geometry, config)
    reference = CascadedLowPass(
        config.filters.attitude_time_constant_s, config.filters.attitude_stage_count, IMU_S
    )
    for period in range(20):
        roll = math.radians(1.0) if period >= 4 else 0.0
        samples = np.column_stack(
            [np.full(SAMPLES, roll), np.linspace(0.0, 1e-3, SAMPLES) + period * 1e-3]
        )
        for sample in samples:
            expected = reference.update(list(sample))
        controller.update(reading(PERIOD_S * (period + 1), samples))
        np.testing.assert_allclose(controller.filtered_attitude_rad, expected, rtol=0, atol=0)


# --- B1' without a gyro ------------------------------------------------------------------
def check_config(outputs: ImuOutputs) -> C2Config:
    """Preset, zero calibration off, normal-grade gyro sigma (B1' window 10 s with a gyro)."""
    base = preset()
    sigma = imu_config_for_grade("normal_zeroed", sample_period_s=PERIOD_S).gyro_noise_std_rad_s
    base = replace(
        base,
        target=replace(base.target, gyro_noise_std_rad_s=sigma),
        zero_calibration=replace(base.zero_calibration, mode=ZeroCalibrationMode.OFF),
    )
    return base if outputs is ImuOutputs.FULL else base.with_imu_outputs(outputs)


def check_end_s(geometry, outputs: ImuOutputs) -> tuple[float, C2Controller]:
    controller = C2Controller(geometry, check_config(outputs))
    attitudes = np.zeros((SAMPLES, 2))
    for period in range(200):
        t_s = PERIOD_S * (period + 1)
        measurement = reading(t_s, attitudes)
        if outputs is ImuOutputs.FULL:
            forces = np.tile(unit_gravity_specific_force(0.0, 0.0), (SAMPLES, 1))
            measurement = replace(
                measurement,
                imu_attitude_samples_rad=None,
                imu_specific_force_samples_m_s2=forces,
                imu_angular_rate_samples_rad_s=np.zeros((SAMPLES, 3)),
            )
        controller.update(measurement)
        if controller.phase is not C2Phase.CHECK:
            return t_s, controller
    raise AssertionError("CHECK did not end")


def test_b1_without_gyro_ends_check_at_check_time(geometry) -> None:
    t_end_s, controller = check_end_s(geometry, ImuOutputs.ATTITUDE)
    check_time_s = controller.config.target.check_time_s
    assert t_end_s == pytest.approx(PERIOD_S + check_time_s)
    assert controller.gyro_bias_estimate.outcome is GyroBiasOutcome.NO_GYRO
    assert controller.gyro_bias_rad_s is None
    assert [e.name for e in controller.events].count(NO_GYRO_EVENT) == 1
    t_full_s, full = check_end_s(geometry, ImuOutputs.FULL)
    assert t_full_s >= PERIOD_S + NORMAL_B1_WINDOW_S - 1e-9
    assert NO_GYRO_EVENT not in [e.name for e in full.events]


# --- probe attitude cue ---------------------------------------------------------------------
def _ahrs_probe_windows() -> tuple[tuple, tuple, float]:
    """Period means of AHRS samples over a still hold, a 0.92 s ramp of PROBE_STEP_RAD along
    roll and a hold; the 0.3 s windows before and at the end of the hold (spacing in s)."""
    # Output step 0: the 1e-4 rad default of revision 1 (0.0057 deg) alone would move a
    # 0.0236 deg step by up to half a step; the cue mechanism is what is tested here.
    model = AttitudeSensorModel(
        ImuErrorConfig(sample_period_s=IMU_S),
        AttitudeSensorConfig(AttitudeSensorKind.AHRS, resolution_rad=0.0),
    )
    ramp_start_s, ramp_s, end_s = 1.0, 0.92, 2.72

    def true_roll(t_s: float) -> float:
        return PROBE_STEP_RAD * min(max((t_s - ramp_start_s) / ramp_s, 0.0), 1.0)

    means, period = [], []
    for k in range(round(end_s / IMU_S)):
        t_s = (k + 1) * IMU_S
        # the gyro sees the true rotation of the sample (its Euler sum is the step)
        rate = (true_roll(t_s) - true_roll(t_s - IMU_S)) / IMU_S
        sample = model.measure(
            t_s, unit_gravity_specific_force(true_roll(t_s), 0.0), np.array([rate, 0.0, 0.0])
        )
        period.append((sample.roll_rad, sample.pitch_rad))
        if len(period) == SAMPLES:
            means.append(tuple(np.mean(period, axis=0)))
            period = []
    before = tuple(means[7:10])  # periods ending 0.8 .. 1.0 s, centre 0.9 s
    after = tuple(means[-3:])  # the last three periods, centre one period before the end
    spacing_s = (len(means) - 1) * PERIOD_S - 0.9
    return before, after, spacing_s


def _probe_sample(before, after, spacing_s) -> ProbeSample:
    return ProbeSample(
        leg_index=0,
        start_force_N=40e3,
        start_rod_stroke_m=0.3,
        start_motor_stroke_m=0.3,
        extended_force_N=40e3,
        extended_rod_stroke_m=0.3 + PROBE_DEPTH_M,
        extended_motor_stroke_m=0.3 + PROBE_DEPTH_M,
        retracted_force_N=40e3,
        retracted_rod_stroke_m=0.3,
        retracted_motor_stroke_m=0.3,
        attitude_before_rad=tuple(np.mean(before, axis=0)),
        attitude_extended_rad=tuple(np.mean(after, axis=0)),
        start_load_band=LoadBand.AMBIGUOUS,
        attitude_window_before_rad=before,
        attitude_window_after_rad=after,
        window_spacing_s=spacing_s,
        window_period_s=PERIOD_S,
    )


def test_sensor_attitude_cue_reads_a_probe_step(geometry) -> None:
    before, after, spacing_s = _ahrs_probe_windows()
    sample = _probe_sample(before, after, spacing_s)
    kinematic = np.array([PROBE_STEP_RAD / PROBE_DEPTH_M, 0.0])
    settings = preset().probe
    result = evaluate_probe(sample, 1e8, kinematic, settings)
    assert result.attitude_response_ratio == pytest.approx(1.0, abs=PROBE_RATIO_TOLERANCE)
    assert not result.is_grounded_by_stiffness and result.is_grounded  # the attitude cue
    off = evaluate_probe(sample, 1e8, kinematic, replace(settings, attitude_cue=False))
    assert math.isnan(off.attitude_response_ratio)
    assert off.is_attitude_consistent is None
    assert off.is_grounded is (off.is_grounded_by_stiffness or off.load_band is LoadBand.ABOVE)
    assert off.is_grounded is False


def test_probe_cue_off_reaches_the_probe_round(geometry) -> None:
    cue_off = C2Controller(geometry, attitude_config(probe_cue=ProbeCue.OFF))
    assert cue_off._effective_probe_settings().attitude_cue is False
    controller = C2Controller(geometry, attitude_config())
    assert controller._effective_probe_settings() is controller.config.probe


def test_sensor_attitude_cue_is_the_period_mean(geometry) -> None:
    controller = C2Controller(geometry, attitude_config())
    for period in range(3):
        samples = ramp_samples(period, RAMP_RATE_RAD_S, (0.01, -0.02))
        controller.update(reading(PERIOD_S * (period + 1), samples))
        assert controller.rate_attitude_rad == pytest.approx(tuple(samples.mean(axis=0)))


@pytest.mark.parametrize("probe_cue", [ProbeCue.SENSOR_ATTITUDE, ProbeCue.OFF])
def test_probe_cue_sample_is_the_period_mean_not_the_last_sample(geometry, probe_cue) -> None:
    """Revision 1 item 4: a last sample far from the rest does not set the cue sample."""
    controller = C2Controller(geometry, attitude_config(probe_cue=probe_cue))
    samples = np.zeros((SAMPLES, 2))
    samples[-1] = (math.radians(0.05), math.radians(-0.03))
    controller.update(reading(PERIOD_S, samples))
    mean = tuple(samples.mean(axis=0))
    assert controller.rate_attitude_rad == mean
    assert controller.rate_attitude_rad != tuple(samples[-1])


# --- DSb75 and GE1' -------------------------------------------------------------------------
def test_diff_sink_roll_rate_is_the_least_squares_slope(geometry) -> None:
    controller = C2Controller(geometry, attitude_config())
    assert controller.config.diff_sink.enable
    for period in range(12):
        samples = ramp_samples(period, RAMP_RATE_RAD_S)
        controller._diff_sink_feed_gyro(reading(PERIOD_S * (period + 1), samples))
    sink = controller._diff_sink_state()
    assert sink.gyro_roll is None and len(sink.attitude_roll) == round(1.0 / IMU_S)
    assert controller._diff_sink_roll_rate_rad_s(sink) == pytest.approx(RAMP_RATE_RAD_S, rel=1e-9)
    assert least_squares_slope([0.0, 1.0, 2.0], [1.0, 3.0, 5.0]) == pytest.approx(2.0)


def _gate_after(rates: list[tuple[float, float]], sigma: float) -> bool:
    gate = StandstillGate(StandstillGateSettings(), sigma, PERIOD_S)
    is_open = False
    for period, rate in enumerate(rates):
        is_open = gate.update(PERIOD_S * (period + 1), rate, 2.0, True)
    return is_open


@pytest.mark.parametrize(("ramp_rad_s", "opens"), [(0.0, True), (RAMP_RATE_RAD_S, False)])
def test_standstill_gate_on_the_attitude_difference(geometry, ramp_rad_s, opens) -> None:
    sigma = 1e-4
    controller = C2Controller(geometry, attitude_config(rate_noise_std=sigma))
    assert controller._standstill_rate_noise_std_rad_s() == sigma
    rates = []
    for period in range(30):
        controller.update(reading(PERIOD_S * (period + 1), ramp_samples(period, ramp_rad_s)))
        rates.append(controller._state.gyro_rate_rad_s)
    assert rates[0] == (0.0, 0.0)
    np.testing.assert_allclose([r[0] for r in rates[1:]], ramp_rad_s, rtol=0, atol=1e-12)
    assert _gate_after(rates, sigma) is opens


def test_attitude_difference_rate() -> None:
    assert attitude_difference_rate_rad_s(None, (0.1, 0.2), PERIOD_S) == (0.0, 0.0)
    assert attitude_difference_rate_rad_s((0.1, 0.2), (0.11, 0.18), PERIOD_S) == pytest.approx(
        (0.1, -0.2)
    )


def test_attitude_rate_keeps_the_gyro_rules(geometry) -> None:
    controller = C2Controller(geometry, preset().with_imu_outputs(ImuOutputs.ATTITUDE_RATE))
    rates = np.tile([0.002, -0.001, 0.0], (SAMPLES, 1))
    controller.update(reading(PERIOD_S, np.zeros((SAMPLES, 2)), rates=rates))
    assert controller._state.gyro_rate_rad_s == pytest.approx((0.002, -0.001))
    assert controller.rate_attitude_rad == pytest.approx((0.002 * PERIOD_S, -0.001 * PERIOD_S))
