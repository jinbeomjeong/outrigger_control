"""Attitude-only IMU outputs: inclinometer and AHRS on top of the raw IMU (engine independent).

Design: ``06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md`` 2 and 6.1
with revision 1 (control-expert 2026-11-22; every value of 2.2 / revision 1 is an ASSUMPTION
until a product is chosen).

Every model runs the existing :class:`~outrigger_sim.sensors.imu.ImuModel` (same grade, same
seed stream, six normal draws per sample) and puts its on-board processing on the raw
accelerometer and gyro samples, so the noise sequence is the one of the six-axis IMU (common
random numbers) and the leg-sensor stream of :class:`~outrigger_sim.sensors.suite.SensorSuite`
is untouched.

Per 10 ms sample, ``h`` = sample period, angles in rad:

* **A, inclinometer** (:attr:`AttitudeSensorKind.INCLINOMETER`): the accelerometer tilt
  through the internal low-pass (:class:`InternalFilter`, started at the first tilt), quantised,
  then delayed ``p`` samples. ``bessel2`` (default, revision 1) and ``butter2`` are
  ``y'' + a_1 y' + a_0 y = a_0 u`` with ``omega = 2 pi f_s``, discretised exactly with a zero-order
  hold over ``h`` (:class:`SecondOrderLowPass`): Bessel ``k = omega / sqrt((-3 + sqrt 45) / 2)``,
  ``a_1 = 3 k``, ``a_0 = 3 k^2`` (-3 dB at ``f_s``); Butterworth ``a_1 = sqrt(2) omega``,
  ``a_0 = omega^2``. ``first_order_x2`` is ``internal_filter_stages`` first-order stages of
  ``tau_s = 1 / (2 pi f_s)`` (forward Euler, ``a = h / tau_s``,
  :class:`~outrigger_sim.sensors.attitude.CascadedLowPass`).
* **B, AHRS** (:attr:`AttitudeSensorKind.AHRS`): small-angle complementary filter per axis,
  ``e = tilt - est``, ``bias <- bias - k_I e h``, ``est <- est + (gyro - bias + k_P e) h`` with
  ``k_P = 2 omega_c``, ``k_I = omega_c^2`` (zeta = 1, ``omega_c = 2 pi f_c``); roll uses gyro x,
  pitch gyro y. Warm start: ``est`` = first tilt, ``bias`` = the grade gyro bias (converged
  before the levelling); cold start: ``bias`` = 0. Then quantised and delayed ``p`` samples.
  A constant gyro bias is removed by the integrator, so the attitude zero error is the
  accelerometer's.
* **C, AHRS with rate** (:attr:`AttitudeSensorKind.AHRS_RATE`): B, plus the raw gyro sample of
  the IMU as it is (not delayed by ``p``; the delay belongs to the attitude processing).

No model delivers a specific force: the D1'' head-step rule and the crawler re-contact watch
have no input with these sensors.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

import numpy as np
from numpy.typing import ArrayLike, NDArray

from outrigger_sim.frames import roll_pitch_from_specific_force
from outrigger_sim.sensors.attitude import CascadedLowPass
from outrigger_sim.sensors.imu import STANDARD_GRAVITY_M_S2, ImuErrorConfig, ImuModel

ATTITUDE_SAMPLE_PERIOD_S = 0.01
"""Output period of every model (100 Hz, the current IMU sample period)."""
INCLINOMETER_DELAY_SAMPLES = 2
"""A: processing and CAN transfer 20 ms (ASSUMPTION, design 2.2)."""
AHRS_DELAY_SAMPLES = 1
"""B / C: 10 ms (ASSUMPTION, design 2.2)."""
INCLINOMETER_RESOLUTION_RAD = math.radians(0.01)
"""A: output step 0.01 deg (industrial inclinometer, ASSUMPTION)."""
AHRS_RESOLUTION_RAD = 1e-4
"""B / C: output step 1e-4 rad (0.0057 deg, an AHRS CAN output; revision 1, ASSUMPTION). The
0.001 deg requirement of design 4.2 was withdrawn in revision 1."""
AHRS_COMPLEMENTARY_HZ = 0.032
"""B / C: accelerometer-correction crossover 0.032 Hz, matching a 5 s time constant (the SICK
default; revision 1, ASSUMPTION)."""
INTERNAL_FILTER_HZ = 1.0
"""A: corner of the internal low-pass (design 2.2, ASSUMPTION)."""
BESSEL2_CUTOFF_FACTOR = math.sqrt((-3.0 + math.sqrt(45.0)) / 2.0)
"""-3 dB frequency of the normalised Bessel polynomial ``s^2 + 3 s + 3`` (rad/s)."""
RATE_NOISE_SEED = 0
"""Seed of the standstill run behind :meth:`AttitudeSensorModel.rate_noise_std_rad_s`."""
RATE_NOISE_STANDSTILL_S = 60.0
"""Length of that standstill run (design 4.3)."""
SAMPLE_COUNT_TOLERANCE = 1e-9
"""A control period must hold a whole number of attitude samples."""


class AttitudeSensorKind(StrEnum):
    """Attitude-only sensor types of design 2."""

    INCLINOMETER = "inclinometer"
    AHRS = "ahrs"
    AHRS_RATE = "ahrs_rate"


class InternalFilter(StrEnum):
    """Internal low-pass of the inclinometer (revision 1)."""

    BESSEL2 = "bessel2"
    BUTTER2 = "butter2"
    FIRST_ORDER_X2 = "first_order_x2"


class AttitudeSensorStart(StrEnum):
    """Start state of the AHRS bias estimate (design 2.2)."""

    WARM = "warm"
    """Bias estimate = the grade gyro bias (the sensor ran before the levelling)."""
    COLD = "cold"
    """Bias estimate = 0."""


def _positive(value: float, name: str) -> float:
    if not (math.isfinite(value) and value > 0.0):
        raise ValueError(f"{name}: expected a finite value > 0, got {value!r}")
    return float(value)


@dataclass(frozen=True)
class AttitudeSensorConfig:
    """Processing parameters of one attitude-only sensor (design 2.2, all ASSUMPTION).

    Attributes:
        kind: Sensor type.
        sample_period_s: Output period ``h``; must equal the IMU sample period.
        internal_filter_hz: A: corner ``f_s`` of the internal low-pass (of each stage for
            ``first_order_x2``).
        internal_filter_stages: A, ``first_order_x2`` only: number of first-order stages.
        complementary_hz: B / C: crossover ``f_c`` of the accelerometer correction.
        bias_estimation: B / C: integrate the gyro bias (``k_I = omega_c^2``); ``False`` keeps
            the start bias.
        delay_samples: Output delay ``p`` in samples; ``None`` = the type default (A 2, B / C 1).
        resolution_rad: Output step ``q``, 0 = none; ``None`` = the type default (A 0.01 deg,
            B / C 1e-4 rad).
        start: B / C: warm or cold bias start.
        internal_filter: A: internal low-pass type (:class:`InternalFilter`).
    """

    kind: AttitudeSensorKind
    sample_period_s: float = ATTITUDE_SAMPLE_PERIOD_S
    internal_filter_hz: float = INTERNAL_FILTER_HZ
    internal_filter_stages: int = 2
    complementary_hz: float = AHRS_COMPLEMENTARY_HZ
    bias_estimation: bool = True
    delay_samples: int | None = None
    resolution_rad: float | None = None
    start: AttitudeSensorStart = AttitudeSensorStart.WARM
    internal_filter: InternalFilter = InternalFilter.BESSEL2

    def __post_init__(self) -> None:
        kind = AttitudeSensorKind(self.kind)
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "start", AttitudeSensorStart(self.start))
        object.__setattr__(self, "internal_filter", InternalFilter(self.internal_filter))
        for name in ("sample_period_s", "internal_filter_hz", "complementary_hz"):
            object.__setattr__(self, name, _positive(getattr(self, name), name))
        if isinstance(self.internal_filter_stages, bool) or self.internal_filter_stages < 1:
            raise ValueError(
                f"internal_filter_stages must be >= 1, got {self.internal_filter_stages!r}"
            )
        is_inclinometer = kind is AttitudeSensorKind.INCLINOMETER
        if self.delay_samples is None:
            default_delay = INCLINOMETER_DELAY_SAMPLES if is_inclinometer else AHRS_DELAY_SAMPLES
            object.__setattr__(self, "delay_samples", default_delay)
        if isinstance(self.delay_samples, bool) or not isinstance(self.delay_samples, int):
            raise ValueError(f"delay_samples: expected an int, got {self.delay_samples!r}")
        if self.delay_samples < 0:
            raise ValueError(f"delay_samples must be >= 0, got {self.delay_samples}")
        if self.resolution_rad is None:
            default_step = INCLINOMETER_RESOLUTION_RAD if is_inclinometer else AHRS_RESOLUTION_RAD
            object.__setattr__(self, "resolution_rad", default_step)
        if not (math.isfinite(self.resolution_rad) and self.resolution_rad >= 0.0):
            raise ValueError(f"resolution_rad must be >= 0, got {self.resolution_rad!r}")

    @property
    def delivers_rate(self) -> bool:
        """C: the raw gyro rate is delivered beside the attitude."""
        return self.kind is AttitudeSensorKind.AHRS_RATE

    @property
    def internal_time_constant_s(self) -> float:
        """A: ``tau_s = 1 / (2 pi f_s)``."""
        return 1.0 / (2.0 * math.pi * self.internal_filter_hz)

    @property
    def second_order_coefficients(self) -> tuple[float, float]:
        """A, ``bessel2`` / ``butter2``: ``(a_1, a_0)`` of ``y'' + a_1 y' + a_0 y = a_0 u``.

        Raises:
            ValueError: The internal filter is ``first_order_x2``.
        """
        omega = 2.0 * math.pi * self.internal_filter_hz
        if self.internal_filter is InternalFilter.BESSEL2:
            k = omega / BESSEL2_CUTOFF_FACTOR
            return 3.0 * k, 3.0 * k * k
        if self.internal_filter is InternalFilter.BUTTER2:
            return math.sqrt(2.0) * omega, omega * omega
        raise ValueError("first_order_x2 has no second-order coefficients")

    @property
    def complementary_gains(self) -> tuple[float, float]:
        """B / C: ``(k_P, k_I)``; ``k_I = 0`` without bias estimation."""
        omega_c = 2.0 * math.pi * self.complementary_hz
        integral_gain = omega_c * omega_c if self.bias_estimation else 0.0
        return 2.0 * omega_c, integral_gain

    def to_meta(self) -> dict[str, Any]:
        """JSON-ready settings for the run meta (``SensorSuite.setup``)."""
        meta: dict[str, Any] = {
            "kind": str(self.kind),
            "sample_period_s": self.sample_period_s,
            "delay_samples": self.delay_samples,
            "resolution_rad": self.resolution_rad,
            "resolution_deg": math.degrees(self.resolution_rad),
        }
        if self.kind is AttitudeSensorKind.INCLINOMETER:
            meta["internal_filter"] = str(self.internal_filter)
            meta["internal_filter_hz"] = self.internal_filter_hz
            if self.internal_filter is InternalFilter.FIRST_ORDER_X2:
                meta["internal_filter_stages"] = self.internal_filter_stages
                meta["internal_time_constant_s"] = self.internal_time_constant_s
            else:
                a_1, a_0 = self.second_order_coefficients
                meta["a_1_1_s"], meta["a_0_1_s2"] = a_1, a_0
        else:
            proportional_gain, integral_gain = self.complementary_gains
            meta["complementary_hz"] = self.complementary_hz
            meta["bias_estimation"] = self.bias_estimation
            meta["start"] = str(self.start)
            meta["k_P_1_s"] = proportional_gain
            meta["k_I_1_s2"] = integral_gain
        return meta


@dataclass(frozen=True, eq=False)
class AttitudeReading:
    """One delivered sample: attitude (rad) and, for C only, the raw gyro rate (rad/s)."""

    t_s: float
    roll_rad: float
    pitch_rad: float
    rate_rad_s: NDArray[np.float64] | None = None


def unit_gravity_specific_force(
    roll_rad: float, pitch_rad: float, gravity_m_s2: float = STANDARD_GRAVITY_M_S2
) -> NDArray[np.float64]:
    """``g (-sin pitch, sin roll cos pitch, cos roll cos pitch)``: the specific force of a body
    at rest with this attitude (a synthesised value, not a measurement)."""
    return gravity_m_s2 * np.array(
        [
            -math.sin(pitch_rad),
            math.sin(roll_rad) * math.cos(pitch_rad),
            math.cos(roll_rad) * math.cos(pitch_rad),
        ]
    )


def quantize_angles(values: NDArray[np.float64], resolution_rad: float) -> NDArray[np.float64]:
    """Round to whole output steps (0 = no quantisation)."""
    if resolution_rad == 0.0:
        return values
    return np.round(values / resolution_rad) * resolution_rad


@dataclass
class _SampleDelay:
    """Fixed delay in samples; before it fills, the first sample stands for the past."""

    delay_samples: int
    _samples: deque[NDArray[np.float64]] = field(default_factory=deque)

    def push(self, sample: NDArray[np.float64]) -> NDArray[np.float64]:
        if not self._samples:
            self._samples.extend([sample] * self.delay_samples)
        self._samples.append(sample)
        return self._samples.popleft()

    def clear(self) -> None:
        self._samples.clear()


class SecondOrderLowPass:
    """``y'' + a_1 y' + a_0 y = a_0 u`` per channel, exact zero-order-hold discretisation.

    State ``x = (y, y')``: ``x[k+1] = A_d x[k] + B_d u[k]`` with ``A_d = exp(A h)`` and
    ``B_d = A^-1 (A_d - I) B`` (``A = [[0, 1], [-a_0, -a_1]]``, ``B = (0, a_0)``); the output
    is ``y`` after the update. The first input starts every channel at rest on it (DC gain 1).

    Args:
        a_1: Damping coefficient (1/s).
        a_0: Stiffness coefficient (1/s^2).
        sample_period_s: Hold length ``h``.
    """

    def __init__(self, a_1: float, a_0: float, sample_period_s: float) -> None:
        from scipy.linalg import expm

        continuous = np.array([[0.0, 1.0], [-a_0, -a_1]])
        self.state_matrix = expm(continuous * sample_period_s)
        self.input_vector = np.linalg.solve(
            continuous, (self.state_matrix - np.eye(2)) @ np.array([0.0, a_0])
        )
        self._state: NDArray[np.float64] | None = None  # (2, *channel shape): y, y'

    def reset(self) -> None:
        self._state = None

    def update(self, value: ArrayLike) -> NDArray[np.float64]:
        """Filter one sample (scalar or array, every element a channel); returns ``y``."""
        sample = np.array(value, dtype=np.float64, copy=True)
        if self._state is None:
            self._state = np.stack([sample, np.zeros_like(sample)])
            return sample
        self._state = np.tensordot(self.state_matrix, self._state, axes=1) + np.multiply.outer(
            self.input_vector, sample
        )
        return self._state[0].copy()


class _ComplementaryFilter:
    """B / C on-board attitude per axis (module docstring), started at the first tilt."""

    def __init__(self, config: AttitudeSensorConfig, start_bias_rad_s: NDArray[np.float64]):
        self.proportional_gain, self.integral_gain = config.complementary_gains
        self.sample_period_s = config.sample_period_s
        self._start_bias = np.array(start_bias_rad_s, dtype=float)
        self._attitude: NDArray[np.float64] | None = None
        self._bias = self._start_bias.copy()

    def reset(self) -> None:
        self._attitude = None
        self._bias = self._start_bias.copy()

    def update(
        self, tilt_rad: NDArray[np.float64], rate_rad_s: NDArray[np.float64]
    ) -> NDArray[np.float64]:
        if self._attitude is None:
            self._attitude = tilt_rad.copy()
            return self._attitude.copy()
        h = self.sample_period_s
        error = tilt_rad - self._attitude
        self._bias = self._bias - self.integral_gain * error * h
        self._attitude = (
            self._attitude + (rate_rad_s - self._bias + self.proportional_gain * error) * h
        )
        return self._attitude.copy()


def _internal_low_pass(config: AttitudeSensorConfig) -> CascadedLowPass | SecondOrderLowPass:
    if config.internal_filter is InternalFilter.FIRST_ORDER_X2:
        return CascadedLowPass(
            config.internal_time_constant_s, config.internal_filter_stages, config.sample_period_s
        )
    a_1, a_0 = config.second_order_coefficients
    return SecondOrderLowPass(a_1, a_0, config.sample_period_s)


class AttitudeSensorModel:
    """Attitude-only sensor: true specific force and rate -> delivered attitude (design 2.1).

    Args:
        imu_config: Error parameters of the raw IMU inside (grade values, common random
            numbers); its ``sample_period_s`` must equal ``att_config.sample_period_s``.
        att_config: On-board processing.
        seed: Noise seed of the raw IMU (as :class:`ImuModel`).

    Raises:
        ValueError: The two sample periods differ.
    """

    def __init__(
        self,
        imu_config: ImuErrorConfig,
        att_config: AttitudeSensorConfig,
        seed: int | np.random.SeedSequence | None = None,
    ) -> None:
        if not math.isclose(imu_config.sample_period_s, att_config.sample_period_s, rel_tol=1e-12):
            raise ValueError(
                f"attitude sensor period {att_config.sample_period_s} s differs from the IMU "
                f"sample period {imu_config.sample_period_s} s"
            )
        self.config = att_config
        self.imu = ImuModel(imu_config, seed)
        self._low_pass: CascadedLowPass | SecondOrderLowPass | None = None
        self._complementary: _ComplementaryFilter | None = None
        if att_config.kind is AttitudeSensorKind.INCLINOMETER:
            self._low_pass = _internal_low_pass(att_config)
        else:
            self._complementary = _ComplementaryFilter(att_config, self._start_bias_rad_s())
        self._delay = _SampleDelay(att_config.delay_samples)

    def _start_bias_rad_s(self) -> NDArray[np.float64]:
        if self.config.start is AttitudeSensorStart.COLD:
            return np.zeros(2)
        return np.array(self.imu.config.gyro_bias_rad_s[:2], dtype=float)

    def reset(self) -> None:
        """Restart the raw-IMU noise, the on-board filter and the output delay."""
        self.imu.reset()
        if self._low_pass is not None:
            self._low_pass.reset()
        if self._complementary is not None:
            self._complementary.reset()
        self._delay.clear()

    def measure(
        self, t_s: float, specific_force_m_s2: ArrayLike, angular_rate_rad_s: ArrayLike
    ) -> AttitudeReading:
        """Delivered sample at ``t_s`` for the true values (one raw IMU sample inside).

        Args:
            t_s: Sample time (s); the delayed output carries this time stamp.
            specific_force_m_s2: True specific force at the sensor (sample-period mean).
            angular_rate_rad_s: True angular rate, sensor axes.
        """
        raw = self.imu.measure(t_s, specific_force_m_s2, angular_rate_rad_s)
        tilt = np.array(roll_pitch_from_specific_force(raw.specific_force_m_s2), dtype=float)
        if self._low_pass is not None:
            attitude = self._low_pass.update(tilt)
        else:
            assert self._complementary is not None
            attitude = self._complementary.update(tilt, np.asarray(raw.angular_rate_rad_s[:2]))
        delivered = self._delay.push(quantize_angles(attitude, self.config.resolution_rad))
        rate = None
        if self.config.delivers_rate:
            rate = np.array(raw.angular_rate_rad_s, dtype=float)
        return AttitudeReading(
            t_s=float(t_s),
            roll_rad=float(delivered[0]),
            pitch_rad=float(delivered[1]),
            rate_rad_s=rate,
        )

    def rate_noise_std_rad_s(
        self,
        period_s: float,
        *,
        duration_s: float = RATE_NOISE_STANDSTILL_S,
        gravity_m_s2: float = STANDARD_GRAVITY_M_S2,
    ) -> float:
        """GE1' ``sigma`` of the attitude-difference rate (design 4.3).

        A fresh model of the same configuration (seed :data:`RATE_NOISE_SEED`) stands level
        and still for ``duration_s``; the rate ``(mean_k - mean_{k-1}) / period_s`` of the
        period means of the delivered samples is formed per axis, and the result is the root
        of the mean of the two axis variances (``ddof = 1``; the axes are statistically alike).
        This model's own noise stream is not touched.

        Raises:
            ValueError: ``period_s`` is not a whole number of samples, or too short a run.
        """
        sample_period_s = self.config.sample_period_s
        samples_per_period = round(period_s / sample_period_s)
        if samples_per_period < 1 or abs(samples_per_period * sample_period_s - period_s) > (
            SAMPLE_COUNT_TOLERANCE
        ):
            raise ValueError(f"period_s {period_s} is not a whole number of {sample_period_s} s")
        period_count = round(duration_s / period_s)
        if period_count < 3:
            raise ValueError(f"duration_s {duration_s} gives fewer than 3 periods")
        model = AttitudeSensorModel(self.imu.config, self.config, RATE_NOISE_SEED)
        level_force = np.array([0.0, 0.0, gravity_m_s2])
        no_rate = np.zeros(3)
        period_means = np.empty((period_count, 2))
        for period in range(period_count):
            block = np.empty((samples_per_period, 2))
            for index in range(samples_per_period):
                t_s = (period * samples_per_period + index + 1) * sample_period_s
                reading = model.measure(t_s, level_force, no_rate)
                block[index] = (reading.roll_rad, reading.pitch_rad)
            period_means[period] = block.mean(axis=0)
        rates = np.diff(period_means, axis=0) / period_s
        return float(np.sqrt(np.mean(np.var(rates, axis=0, ddof=1))))
