"""C2 settings for an IMU that delivers attitude only (inclinometer / AHRS; engine independent).

Design: ``06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md`` 4 and 6.2
(control-expert 2026-11-22, an exploratory comparison, not a sealed judgement).

:class:`ImuOutputs` says what the IMU delivers to :class:`~outrigger_sim.control.c2.C2Controller`:

* ``full`` (default): raw specific force and gyro samples, every rule as before (bit for bit);
* ``attitude`` (A, B): (roll, pitch) samples only. The attitude filter takes them as they are;
  the probe attitude cue is the period mean of the sensor attitude (or off); B1' has no gyro
  (``GyroBiasOutcome.NO_GYRO``, CHECK not extended); GE1' takes the period-mean difference
  ``(mean_k - mean_{k-1}) / T``; DSb75 the 1 s least-squares slope of the sensor roll;
* ``attitude_rate`` (C): the attitude samples plus the raw gyro, the gyro rules as before.

Neither delivers the specific force, so D1'' (``step_rule = explained_imu``), the crawler
re-contact watch and the IMU mass before READY must be off; a config that leaves them on is
rejected (no silent fallback to the D1' sum rule with ``WARN_D1_IMU_INPUT_MISSING``).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any

import numpy as np

from outrigger_sim.control.two_pressure import StepRule, TwoPressureSettings


class ImuOutputs(StrEnum):
    """What the IMU delivers to C2 (design 6.2)."""

    FULL = "full"
    ATTITUDE = "attitude"
    ATTITUDE_RATE = "attitude_rate"


class ProbeCue(StrEnum):
    """Source of the probe attitude response (``ProbeReading.rate_attitude_rad``)."""

    AUTO = "auto"
    """``rate_integral`` with a gyro (full, attitude_rate), ``sensor_attitude`` without."""
    RATE_INTEGRAL = "rate_integral"
    """Bias-removed gyro integrated every period (the current rule)."""
    SENSOR_ATTITUDE = "sensor_attitude"
    """Period mean of the delivered attitude samples (design 4.2 B)."""
    OFF = "off"
    """No attitude cue (``ProbeSettings.attitude_cue = False``): band or stiffness decide."""


class DiffSinkRollRate(StrEnum):
    """Roll rate of the DSb75 axis rates (P-S8-35)."""

    AUTO = "auto"
    """``gyro_mean`` with a gyro, ``attitude_lsq_slope`` without."""
    GYRO_MEAN = "gyro_mean"
    """1 s mean of the raw gyro roll samples (the current rule)."""
    ATTITUDE_LSQ_SLOPE = "attitude_lsq_slope"
    """Least-squares slope of the last 1 s of sensor roll samples (design 4.5)."""


@dataclass(frozen=True)
class ResolvedAttitudeOnly:
    """The ``auto`` choices of :class:`AttitudeOnlySettings` for one :class:`ImuOutputs`."""

    probe_cue: ProbeCue
    diff_sink_roll_rate: DiffSinkRollRate

    @property
    def is_attitude_cue_on(self) -> bool:
        return self.probe_cue is not ProbeCue.OFF


@dataclass(frozen=True)
class AttitudeOnlySettings:
    """Replacement rules for an attitude-only IMU (design 4, 6.2; defaults = 'auto').

    Attributes:
        probe_cue: Probe attitude cue (:class:`ProbeCue`).
        standstill_rate_noise_std_rad_s: GE1' ``sigma`` of the attitude-difference rate with
            ``attitude`` (``AttitudeSensorModel.rate_noise_std_rad_s``); must stay 0 otherwise.
        diff_sink_roll_rate: DSb75 roll rate (:class:`DiffSinkRollRate`).
    """

    probe_cue: ProbeCue = ProbeCue.AUTO
    standstill_rate_noise_std_rad_s: float = 0.0
    diff_sink_roll_rate: DiffSinkRollRate = DiffSinkRollRate.AUTO

    def __post_init__(self) -> None:
        object.__setattr__(self, "probe_cue", ProbeCue(self.probe_cue))
        object.__setattr__(self, "diff_sink_roll_rate", DiffSinkRollRate(self.diff_sink_roll_rate))
        sigma = self.standstill_rate_noise_std_rad_s
        if not (math.isfinite(sigma) and sigma >= 0.0):
            raise ValueError(f"standstill_rate_noise_std_rad_s must be >= 0, got {sigma!r}")

    def resolve(self, outputs: ImuOutputs) -> ResolvedAttitudeOnly:
        """The settings with ``auto`` replaced for ``outputs``.

        Raises:
            ValueError: A choice that needs an input ``outputs`` does not deliver.
        """
        outputs = ImuOutputs(outputs)
        has_gyro = outputs is not ImuOutputs.ATTITUDE
        probe_cue = self.probe_cue
        if probe_cue is ProbeCue.AUTO:
            probe_cue = ProbeCue.RATE_INTEGRAL if has_gyro else ProbeCue.SENSOR_ATTITUDE
        roll_rate = self.diff_sink_roll_rate
        if roll_rate is DiffSinkRollRate.AUTO:
            roll_rate = (
                DiffSinkRollRate.GYRO_MEAN if has_gyro else DiffSinkRollRate.ATTITUDE_LSQ_SLOPE
            )
        if not has_gyro and probe_cue is ProbeCue.RATE_INTEGRAL:
            raise ValueError("probe_cue 'rate_integral' needs a gyro: imu_outputs is 'attitude'")
        if not has_gyro and roll_rate is DiffSinkRollRate.GYRO_MEAN:
            raise ValueError(
                "diff_sink_roll_rate 'gyro_mean' needs a gyro: imu_outputs is 'attitude'"
            )
        return ResolvedAttitudeOnly(probe_cue, roll_rate)


DEFAULT_ATTITUDE_ONLY = AttitudeOnlySettings()


def d1_prime_two_pressure(two_pressure: TwoPressureSettings) -> TwoPressureSettings:
    """Design 4.4: D1' sum rule, no crawler re-contact watch, no IMU mass before READY."""
    return replace(
        two_pressure,
        step_rule=StepRule.EXPLAINED,
        crawler_recontact_watch=False,
        imu_mass_before_ready=None,
    )


def check_imu_outputs(
    outputs: ImuOutputs,
    settings: AttitudeOnlySettings,
    imu_sample_period_s: float | None,
    two_pressure: TwoPressureSettings,
) -> None:
    """Reject a config whose rules need an input the IMU does not deliver (design 6.2).

    Raises:
        ValueError: ``full`` with non-default attitude-only settings; an attitude-only output
            without IMU-rate samples (``r8.imu_sample_period_s``), with D1'', the crawler
            re-contact watch or the IMU mass before READY on, or with a choice
            :meth:`AttitudeOnlySettings.resolve` rejects.
    """
    if outputs is ImuOutputs.FULL:
        resolved = settings.resolve(outputs)
        is_default = (
            resolved.probe_cue is ProbeCue.RATE_INTEGRAL
            and resolved.diff_sink_roll_rate is DiffSinkRollRate.GYRO_MEAN
            and settings.standstill_rate_noise_std_rad_s == 0.0
        )
        if not is_default:
            raise ValueError("attitude_only settings act only with imu_outputs != 'full'")
        return
    settings.resolve(outputs)
    if imu_sample_period_s is None:
        raise ValueError(f"imu_outputs '{outputs}' needs r8.imu_sample_period_s (IMU-rate samples)")
    if outputs is not ImuOutputs.ATTITUDE and settings.standstill_rate_noise_std_rad_s != 0.0:
        raise ValueError("standstill_rate_noise_std_rad_s acts only with imu_outputs 'attitude'")
    missing_specific_force = []
    if two_pressure.step_rule is StepRule.EXPLAINED_IMU:
        missing_specific_force.append("two_pressure.step_rule 'explained_imu' (D1'')")
    if two_pressure.crawler_recontact_watch:
        missing_specific_force.append("two_pressure.crawler_recontact_watch")
    if two_pressure.imu_mass_before_ready is not None:
        missing_specific_force.append("two_pressure.imu_mass_before_ready")
    if missing_specific_force:
        raise ValueError(
            f"imu_outputs '{outputs}' delivers no specific force; turn off: "
            + ", ".join(missing_specific_force)
            + " (d1_prime_two_pressure, design 4.4)"
        )


def period_mean_attitude_rad(samples: Any) -> tuple[float, float]:
    """Mean (roll, pitch) of the attitude samples of one period."""
    mean = np.mean(np.asarray(samples, dtype=float), axis=0)
    return float(mean[0]), float(mean[1])


def attitude_difference_rate_rad_s(
    previous_mean_rad: tuple[float, float] | None,
    mean_rad: tuple[float, float],
    period_s: float,
) -> tuple[float, float]:
    """GE1' input ``(mean_k - mean_{k-1}) / T`` per axis; zero for the first period."""
    if previous_mean_rad is None:
        return 0.0, 0.0
    return (
        (mean_rad[0] - previous_mean_rad[0]) / period_s,
        (mean_rad[1] - previous_mean_rad[1]) / period_s,
    )


def least_squares_slope(times_s: Sequence[float], values: Sequence[float]) -> float:
    """Least-squares slope of ``values`` over ``times_s`` (the DSb75 stroke-slope estimator)."""
    times = np.asarray(times_s, dtype=float)
    centred_t = times - times.mean()
    centred_values = np.asarray(values, dtype=float) - float(np.mean(values))
    return float(centred_t @ centred_values / (centred_t @ centred_t))


def attitude_only_meta(outputs: ImuOutputs, settings: AttitudeOnlySettings) -> dict[str, Any]:
    """Controller meta keys of an attitude-only config; empty for ``full`` (old meta kept)."""
    if outputs is ImuOutputs.FULL:
        return {}
    resolved = settings.resolve(outputs)
    return {
        "imu_outputs": str(outputs),
        "attitude_only": {
            "probe_cue": str(settings.probe_cue),
            "probe_cue_resolved": str(resolved.probe_cue),
            "attitude_cue": resolved.is_attitude_cue_on,
            "standstill_rate_noise_std_rad_s": settings.standstill_rate_noise_std_rad_s,
            "diff_sink_roll_rate": str(settings.diff_sink_roll_rate),
            "diff_sink_roll_rate_resolved": str(resolved.diff_sink_roll_rate),
        },
    }
