"""Attitude-only IMU outputs (``sensors/attitude_only.py``) and their ``SensorSuite`` path.

Design ``06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md`` 2 and 6.5
items 1-4 with revision 1: the suite without an attitude sensor is the raw-IMU suite bit for
bit, the leg readings do not change when the attitude sensor is on (common random numbers), the
inclinometer filters (2nd-order Bessel / Butterworth ZOH against scipy, two forward-Euler
stages) with their delay and step, and the AHRS
removes a constant gyro bias, passes the rocking as ``|1 + (G - 1) H_acc|`` and differs between
a warm and a cold start.
"""

from __future__ import annotations

import math
import types
from dataclasses import replace

import numpy as np
import pytest

from outrigger_sim.frames import roll_pitch_from_specific_force
from outrigger_sim.sensors.attitude_only import (
    AHRS_DELAY_SAMPLES,
    AHRS_RESOLUTION_RAD,
    INCLINOMETER_DELAY_SAMPLES,
    INCLINOMETER_RESOLUTION_RAD,
    AttitudeSensorConfig,
    AttitudeSensorKind,
    AttitudeSensorModel,
    AttitudeSensorStart,
    InternalFilter,
    SecondOrderLowPass,
    unit_gravity_specific_force,
)
from outrigger_sim.sensors.hydraulic import LegSensorModel, wika_a10_leg_sensor_config
from outrigger_sim.sensors.imu import (
    STANDARD_GRAVITY_M_S2,
    ImuErrorConfig,
    ImuModel,
    imu_config_for_grade,
)
from outrigger_sim.sensors.suite import SensorSuite
from outrigger_sim.signals import InvalidSignalError, Measurements

SAMPLE_S = 0.01
PERIOD_SAMPLES = 10
SEED = 20261122
TILT_RAD = (math.radians(1.2), math.radians(-0.7))
CONVERGED_INCLINOMETER_RAD = 1e-9
CONVERGED_AHRS_RAD = 1e-6
ROCKING_HZ = 1.78
ROCKING_GAIN = 27.0
ROCKING_AMPLITUDE_RAD = math.radians(0.001)
ROCKING_TOLERANCE = 0.02
INCLINOMETER = AttitudeSensorConfig(AttitudeSensorKind.INCLINOMETER)
AHRS = AttitudeSensorConfig(AttitudeSensorKind.AHRS)
AHRS_RATE = AttitudeSensorConfig(AttitudeSensorKind.AHRS_RATE)


def _no_step(config: AttitudeSensorConfig) -> AttitudeSensorConfig:
    return replace(config, resolution_rad=0.0)


def _bias_only_imu(grade: str) -> ImuErrorConfig:
    """The grade's zero error and gyro bias without noise (convergence tests)."""
    config = imu_config_for_grade(grade, sample_period_s=SAMPLE_S)
    return replace(config, accel_noise_density_m_s2_rtHz=0.0, gyro_noise_density_rad_s_rtHz=0.0)


def _still(model: AttitudeSensorModel, seconds: float, tilt=TILT_RAD) -> list:
    force = unit_gravity_specific_force(*tilt)
    return [
        model.measure((k + 1) * SAMPLE_S, force, np.zeros(3))
        for k in range(round(seconds / SAMPLE_S))
    ]


def _period_samples(period: int, tilt_of_t) -> types.SimpleNamespace:
    """10 IMU-rate true samples of one 0.1 s period."""
    times = np.array([(period * PERIOD_SAMPLES + k + 1) * SAMPLE_S for k in range(PERIOD_SAMPLES)])
    forces = np.array([unit_gravity_specific_force(*tilt_of_t(t)) for t in times])
    rates = np.zeros((PERIOD_SAMPLES, 3))
    return types.SimpleNamespace(
        sample_t_s=times, sample_specific_force_m_s2=forces, sample_angular_rate_rad_s=rates
    )


def _ideal(t_s: float, forces_N: float = 80e3) -> Measurements:
    head = np.full(4, forces_N / 0.0133)
    strokes = np.full(4, 0.3)
    return Measurements(
        t_s=t_s,
        specific_force_m_s2=np.array([0.0, 0.0, STANDARD_GRAVITY_M_S2]),
        angular_rate_rad_s=np.zeros(3),
        head_pressure_Pa=head,
        stroke_m=strokes,
        stroke_corrected_m=strokes - 0.004,
        rod_pressure_Pa=np.full(4, 2e5),
    )


def _run_suite(suite: SensorSuite, periods: int = 20) -> list[Measurements]:
    def tilt(t):
        return (TILT_RAD[0] + 0.01 * math.sin(2.0 * t), TILT_RAD[1])

    return [suite.apply(_ideal(0.1 * (p + 1)), _period_samples(p, tilt)) for p in range(periods)]


# --- configuration ----------------------------------------------------------------------------
def test_kind_defaults_of_delay_and_step() -> None:
    assert INCLINOMETER.delay_samples == INCLINOMETER_DELAY_SAMPLES == 2
    assert INCLINOMETER.resolution_rad == INCLINOMETER_RESOLUTION_RAD
    assert AHRS.delay_samples == AHRS_RATE.delay_samples == AHRS_DELAY_SAMPLES == 1
    assert AHRS.resolution_rad == AHRS_RESOLUTION_RAD == 1e-4  # revision 1
    assert AHRS.complementary_hz == 0.032  # revision 1
    assert INCLINOMETER.internal_filter == "bessel2" and INCLINOMETER.internal_filter_hz == 1.0
    assert AHRS_RATE.delivers_rate and not AHRS.delivers_rate
    proportional, integral = AHRS.complementary_gains
    omega_c = 2.0 * math.pi * 0.032
    assert (proportional, integral) == pytest.approx((2.0 * omega_c, omega_c**2))
    assert replace(AHRS, bias_estimation=False).complementary_gains[1] == 0.0


@pytest.mark.parametrize(
    "changes",
    [
        {"internal_filter_hz": 0.0},
        {"internal_filter_stages": 0},
        {"delay_samples": -1},
        {"resolution_rad": -1e-6},
        {"complementary_hz": math.nan},
        {"kind": "gyro"},
        {"start": "hot"},
        {"internal_filter": "bessel4"},
    ],
)
def test_invalid_settings_are_rejected(changes) -> None:
    with pytest.raises(ValueError):
        AttitudeSensorConfig(**{"kind": AttitudeSensorKind.AHRS, **changes})


def test_sample_periods_must_agree() -> None:
    with pytest.raises(ValueError, match="sample period"):
        AttitudeSensorModel(ImuErrorConfig(sample_period_s=0.02), AHRS)


def test_meta_names_the_processing() -> None:
    meta = INCLINOMETER.to_meta()
    assert meta["kind"] == "inclinometer" and meta["resolution_deg"] == pytest.approx(0.01)
    assert meta["internal_filter"] == "bessel2" and "a_0_1_s2" in meta
    first_order = replace(INCLINOMETER, internal_filter=InternalFilter.FIRST_ORDER_X2).to_meta()
    assert first_order["internal_time_constant_s"] == pytest.approx(1.0 / (2.0 * math.pi))
    assert AHRS.to_meta()["start"] == "warm" and "k_I_1_s2" in AHRS.to_meta()


# --- inclinometer ---------------------------------------------------------------------------
def test_inclinometer_converges_to_tilt_plus_zero_error() -> None:
    imu = _bias_only_imu("normal_zeroed")
    model = AttitudeSensorModel(imu, _no_step(INCLINOMETER), SEED)
    last = _still(model, 20.0)[-1]
    expected = roll_pitch_from_specific_force(
        unit_gravity_specific_force(*TILT_RAD) + np.asarray(imu.accel_bias_m_s2)
    )
    assert abs(last.roll_rad - expected[0]) <= CONVERGED_INCLINOMETER_RAD
    assert abs(last.pitch_rad - expected[1]) <= CONVERGED_INCLINOMETER_RAD
    assert abs(expected[0] - TILT_RAD[0]) > 1e-4  # the zero error is really there


@pytest.mark.parametrize("internal_filter", list(InternalFilter))
def test_inclinometer_converges_with_every_internal_filter(internal_filter) -> None:
    imu = _bias_only_imu("good_zeroed")
    config = replace(_no_step(INCLINOMETER), internal_filter=internal_filter)
    last = _still(AttitudeSensorModel(imu, config, SEED), 20.0)[-1]
    expected = roll_pitch_from_specific_force(
        unit_gravity_specific_force(*TILT_RAD) + np.asarray(imu.accel_bias_m_s2)
    )
    assert abs(last.roll_rad - expected[0]) <= CONVERGED_INCLINOMETER_RAD


@pytest.mark.parametrize(
    ("internal_filter", "scipy_design"),
    [(InternalFilter.BESSEL2, "bessel"), (InternalFilter.BUTTER2, "butter")],
)
@pytest.mark.parametrize("corner_hz", [1.0, 5.0])
def test_second_order_filter_matches_scipy(internal_filter, scipy_design, corner_hz) -> None:
    """Revision 1: the coefficients against scipy (relative difference <= 1e-9), DC gain 1 and
    -3 dB at the corner (1/sqrt 2 +- 1e-3) of the ZOH-discretised filter, and the ZOH
    discretisation against ``scipy.signal.cont2discrete``."""
    from scipy import signal

    config = replace(INCLINOMETER, internal_filter=internal_filter, internal_filter_hz=corner_hz)
    a_1, a_0 = config.second_order_coefficients
    omega = 2.0 * math.pi * corner_hz
    if scipy_design == "bessel":
        b, a = signal.bessel(2, omega, analog=True, norm="mag")
    else:
        b, a = signal.butter(2, omega, analog=True)
    np.testing.assert_allclose(
        [a[1] / a[0], a[2] / a[0], b[-1] / a[0]], [a_1, a_0, a_0], rtol=1e-9, atol=0
    )
    low_pass = SecondOrderLowPass(a_1, a_0, SAMPLE_S)
    numerator, denominator, _ = signal.cont2discrete(([a_0], [1.0, a_1, a_0]), SAMPLE_S, "zoh")
    impulse = [1.0] + [0.0] * 199
    low_pass.update(0.0)  # start at rest on 0
    response = [float(low_pass.update(u)) for u in impulse]
    reference = signal.lfilter(np.ravel(numerator), denominator, impulse)
    # the model's output after sample k already holds input k (lfilter: one sample later)
    np.testing.assert_allclose(response[:-1], reference[1:], rtol=0, atol=1e-12)
    assert max(abs(r) for r in response) > 1e-3  # the impulse really came through
    _, gain = signal.freqz(np.ravel(numerator), denominator, worN=[0.0, omega * SAMPLE_S])
    assert abs(gain[0]) == pytest.approx(1.0, abs=1e-12)
    _, continuous_gain = signal.freqs([a_0], [1.0, a_1, a_0], worN=[omega])
    assert abs(continuous_gain[0]) == pytest.approx(1.0 / math.sqrt(2.0), rel=1e-9)
    if corner_hz == 1.0:  # the default; at 5 Hz the hold itself moves it by 2.8e-3
        assert abs(gain[1]) == pytest.approx(1.0 / math.sqrt(2.0), abs=1e-3)


def test_inclinometer_step_is_the_two_stage_filter_delayed_two_samples() -> None:
    config = replace(_no_step(INCLINOMETER), internal_filter=InternalFilter.FIRST_ORDER_X2)
    model = AttitudeSensorModel(ImuErrorConfig(sample_period_s=SAMPLE_S), config)
    gain = SAMPLE_S / config.internal_time_constant_s
    step_sample = 5
    roll_in = [0.0 if k < step_sample else math.radians(0.5) for k in range(80)]
    outputs = [
        model.measure(
            (k + 1) * SAMPLE_S, unit_gravity_specific_force(roll, 0.0), np.zeros(3)
        ).roll_rad
        for k, roll in enumerate(roll_in)
    ]
    first, second, expected = roll_in[0], roll_in[0], []
    for k, roll in enumerate(roll_in):
        if k > 0:
            first += gain * (roll - first)
            second += gain * (first - second)
        expected.append(second)
    delayed = [expected[0]] * INCLINOMETER_DELAY_SAMPLES + expected[:-INCLINOMETER_DELAY_SAMPLES]
    np.testing.assert_allclose(outputs, delayed, rtol=0, atol=1e-15)
    assert outputs[step_sample + INCLINOMETER_DELAY_SAMPLES] > 0.0
    assert outputs[step_sample + INCLINOMETER_DELAY_SAMPLES - 1] == 0.0


def test_inclinometer_output_is_whole_steps() -> None:
    model = AttitudeSensorModel(
        imu_config_for_grade("normal_zeroed", sample_period_s=SAMPLE_S), INCLINOMETER, SEED
    )
    steps = np.array([[r.roll_rad, r.pitch_rad] for r in _still(model, 3.0)]) / (
        INCLINOMETER.resolution_rad
    )
    np.testing.assert_allclose(steps, np.round(steps), rtol=0, atol=1e-9)


# --- AHRS -----------------------------------------------------------------------------------
def test_ahrs_removes_a_constant_gyro_bias_from_a_cold_start() -> None:
    imu = _bias_only_imu("normal_zeroed")
    config = replace(_no_step(AHRS), start=AttitudeSensorStart.COLD)
    model = AttitudeSensorModel(imu, config, SEED)
    last = _still(model, 120.0)[-1]
    expected = roll_pitch_from_specific_force(
        unit_gravity_specific_force(*TILT_RAD) + np.asarray(imu.accel_bias_m_s2)
    )
    assert abs(last.roll_rad - expected[0]) <= CONVERGED_AHRS_RAD
    assert abs(last.pitch_rad - expected[1]) <= CONVERGED_AHRS_RAD


def test_ahrs_passes_rocking_as_the_complementary_filter() -> None:
    """Apparent tilt G x true at 1.78 Hz (design 3.1): amplitude |1 + (G - 1) H_acc|."""
    config = _no_step(AHRS)
    model = AttitudeSensorModel(ImuErrorConfig(sample_period_s=SAMPLE_S), config)
    omega = 2.0 * math.pi * ROCKING_HZ
    times = np.arange(1, 6001) * SAMPLE_S
    rolls = []
    for t in times:
        true_roll = ROCKING_AMPLITUDE_RAD * math.sin(omega * t)
        rate = np.array([ROCKING_AMPLITUDE_RAD * omega * math.cos(omega * t), 0.0, 0.0])
        force = unit_gravity_specific_force(ROCKING_GAIN * true_roll, 0.0)
        rolls.append(model.measure(t, force, rate).roll_rad)
    tail = times > 40.0
    basis = np.column_stack([np.sin(omega * times[tail]), np.cos(omega * times[tail])])
    coefficients, *_ = np.linalg.lstsq(basis, np.asarray(rolls)[tail], rcond=None)
    measured = float(np.hypot(*coefficients)) / ROCKING_AMPLITUDE_RAD
    proportional, integral = config.complementary_gains
    s = 1j * omega
    accel_path = (proportional * s + integral) / (s * s + proportional * s + integral)
    expected = abs(1.0 + (ROCKING_GAIN - 1.0) * accel_path)
    assert measured == pytest.approx(expected, rel=ROCKING_TOLERANCE)
    assert expected < 0.2 * ROCKING_GAIN  # the filter really suppresses the apparent tilt


def test_warm_start_starts_without_the_bias_transient() -> None:
    imu = _bias_only_imu("normal_zeroed")

    def largest_error(start: AttitudeSensorStart) -> float:
        model = AttitudeSensorModel(imu, replace(_no_step(AHRS), start=start), SEED)
        readings = _still(model, 10.0)
        first = readings[0].roll_rad
        return max(abs(r.roll_rad - first) for r in readings)

    warm, cold = largest_error(AttitudeSensorStart.WARM), largest_error(AttitudeSensorStart.COLD)
    assert warm < 1e-9
    assert cold > 1e-5


def test_ahrs_rate_delivers_the_raw_gyro_sample() -> None:
    imu = imu_config_for_grade("normal_zeroed", sample_period_s=SAMPLE_S)
    model = AttitudeSensorModel(imu, AHRS_RATE, SEED)
    raw = ImuModel(imu, SEED)
    rate = np.array([0.001, -0.002, 0.0])
    force = unit_gravity_specific_force(*TILT_RAD)
    for k in range(5):
        reading = model.measure((k + 1) * SAMPLE_S, force, rate)
        expected = raw.measure((k + 1) * SAMPLE_S, force, rate).angular_rate_rad_s
        np.testing.assert_array_equal(reading.rate_rad_s, expected)
    assert AttitudeSensorModel(imu, AHRS, SEED).measure(0.01, force, rate).rate_rad_s is None


def test_rate_noise_std_is_repeatable_and_leaves_the_stream() -> None:
    imu = imu_config_for_grade("normal_zeroed", sample_period_s=SAMPLE_S)
    model = AttitudeSensorModel(imu, AHRS, SEED)
    sigma = model.rate_noise_std_rad_s(0.1)
    assert sigma > 0.0 and sigma == model.rate_noise_std_rad_s(0.1)
    fresh = AttitudeSensorModel(imu, AHRS, SEED)
    assert _still(model, 0.5)[-1].roll_rad == _still(fresh, 0.5)[-1].roll_rad
    ideal = AttitudeSensorModel(ImuErrorConfig(sample_period_s=SAMPLE_S), AHRS)
    assert ideal.rate_noise_std_rad_s(0.1) == 0.0
    with pytest.raises(ValueError, match="whole number"):
        model.rate_noise_std_rad_s(0.105)


def test_reset_repeats_the_output() -> None:
    model = AttitudeSensorModel(
        imu_config_for_grade("normal_zeroed", sample_period_s=SAMPLE_S), INCLINOMETER, SEED
    )
    first = [r.roll_rad for r in _still(model, 1.0)]
    model.reset()
    assert [r.roll_rad for r in _still(model, 1.0)] == first


# --- suite --------------------------------------------------------------------------------
def _suites(attitude_sensor):
    imu = imu_config_for_grade("normal_zeroed", sample_period_s=SAMPLE_S)
    legs = wika_a10_leg_sensor_config("normal")
    return SensorSuite(imu, legs, SEED, attitude_sensor=attitude_sensor), imu, legs


def test_suite_without_attitude_sensor_is_the_raw_suite() -> None:
    """Item 1: the IMU and leg models of the documented seed split, sample by sample."""
    suite, imu, legs = _suites(None)
    imu_seed, leg_seed = np.random.SeedSequence(SEED).spawn(2)
    raw_imu, raw_legs = ImuModel(imu, imu_seed), LegSensorModel(legs, leg_seed)
    for period, delivered in enumerate(_run_suite(suite)):
        samples = _period_samples(
            period, lambda t: (TILT_RAD[0] + 0.01 * math.sin(2.0 * t), TILT_RAD[1])
        )
        forces = [
            raw_imu.measure(t, f, w).specific_force_m_s2
            for t, f, w in zip(
                samples.sample_t_s,
                samples.sample_specific_force_m_s2,
                samples.sample_angular_rate_rad_s,
                strict=True,
            )
        ]
        ideal = _ideal(0.1 * (period + 1))
        leg = raw_legs.measure(
            ideal.head_pressure_Pa,
            ideal.stroke_m,
            ideal.stroke_corrected_m,
            ideal.rod_pressure_Pa,
            t_s=ideal.t_s,
        )
        np.testing.assert_array_equal(delivered.imu_specific_force_samples_m_s2, np.array(forces))
        np.testing.assert_array_equal(delivered.head_pressure_Pa, leg.head_pressure_Pa)
        np.testing.assert_array_equal(delivered.rod_pressure_Pa, leg.rod_pressure_Pa)
        assert delivered.imu_attitude_samples_rad is None
    assert "attitude_sensor" not in suite.setup().config


@pytest.mark.parametrize("sensor", [INCLINOMETER, AHRS, AHRS_RATE])
def test_leg_readings_do_not_change_with_the_attitude_sensor(sensor) -> None:
    """Item 2: common random numbers, the leg stream is spawn second."""
    plain = _run_suite(_suites(None)[0])
    attitude = _run_suite(_suites(sensor)[0])
    for left, right in zip(plain, attitude, strict=True):
        np.testing.assert_array_equal(left.head_pressure_Pa, right.head_pressure_Pa)
        np.testing.assert_array_equal(left.rod_pressure_Pa, right.rod_pressure_Pa)
        np.testing.assert_array_equal(left.stroke_m, right.stroke_m)
        np.testing.assert_array_equal(left.stroke_corrected_m, right.stroke_corrected_m)


@pytest.mark.parametrize("sensor", [INCLINOMETER, AHRS, AHRS_RATE])
def test_attitude_suite_fields(sensor) -> None:
    suite = _suites(sensor)[0]
    delivered = _run_suite(suite, periods=3)[-1]
    attitudes = delivered.imu_attitude_samples_rad
    assert attitudes.shape == (PERIOD_SAMPLES, 2) and not attitudes.flags.writeable
    assert delivered.imu_specific_force_samples_m_s2 is None
    np.testing.assert_allclose(
        delivered.specific_force_m_s2, unit_gravity_specific_force(*attitudes[-1]), rtol=0, atol=0
    )
    if sensor.delivers_rate:
        assert delivered.imu_angular_rate_samples_rad_s.shape == (PERIOD_SAMPLES, 3)
        np.testing.assert_array_equal(
            delivered.angular_rate_rad_s, delivered.imu_angular_rate_samples_rad_s.mean(axis=0)
        )
    else:
        assert delivered.imu_angular_rate_samples_rad_s is None
        np.testing.assert_array_equal(delivered.angular_rate_rad_s, np.zeros(3))
    assert suite.setup().config["attitude_sensor"] == sensor.to_meta()


def test_attitude_suite_needs_imu_rate_samples_and_resets() -> None:
    suite = _suites(AHRS)[0]
    with pytest.raises(ValueError, match="IMU-rate"):
        suite.apply(_ideal(0.1))
    first = _run_suite(suite, periods=4)
    suite.reset()
    again = _run_suite(suite, periods=4)
    for left, right in zip(first, again, strict=True):
        np.testing.assert_array_equal(left.imu_attitude_samples_rad, right.imu_attitude_samples_rad)
        np.testing.assert_array_equal(left.head_pressure_Pa, right.head_pressure_Pa)


def test_attitude_samples_are_validated() -> None:
    base = {
        "t_s": 0.1,
        "specific_force_m_s2": np.zeros(3),
        "angular_rate_rad_s": np.zeros(3),
        "head_pressure_Pa": np.zeros(4),
        "stroke_m": np.zeros(4),
    }
    reading = Measurements(**base, imu_attitude_samples_rad=np.zeros((10, 2)))
    assert reading.imu_attitude_samples_rad.shape == (10, 2)
    for bad in (np.zeros((0, 2)), np.zeros((10, 3)), np.full((2, 2), np.nan)):
        with pytest.raises(InvalidSignalError):
            Measurements(**base, imu_attitude_samples_rad=bad)
