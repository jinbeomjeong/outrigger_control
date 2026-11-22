"""A-type IMU (inclinometer, attitude only) on the v5 reduced harness (P-2 of the v5 paper rerun).

User decision 2026-11-22 (project memory ``paper-v5-imu-inclinometer``): the v5 paper results
run again with an IMU that delivers roll and pitch only. Design: ``06_analysis/02_control/
imu_attitude_only/`` (study design revision 1, ``v5_gain/``, ``v5paper_evidence_20261122/``).

What it does, in this worker process only (nothing changes without a setting):

* ``c2.C2Controller`` becomes a subclass (installed before ``verdict_runs`` wraps it with its
  record-only log, so the log stays the outermost layer) whose
  - constructor turns the config into the A-type one: ``C2Config.with_imu_outputs("attitude",
    probe_cue="off", attitude_kp, attitude_ki, guard_kg)`` (D1' ``explained``, no crawler
    re-contact watch, no IMU mass before READY; B1' has no gyro, so CHECK is not extended);
  - ``update`` passes the harness IMU samples (10 ms mean specific forces,
    ``Measurements.imu_specific_force_samples_m_s2``) through its own
    :class:`~outrigger_sim.sensors.attitude_only.AttitudeSensorModel` (inclinometer: 2nd-order
    Bessel 1 Hz, 20 ms, 0.01 deg; error-free raw IMU, as the harness sensors), so the
    controller receives attitude samples only (``imu_attitude_samples_rad``);
  - ``reset`` restarts the sensor; ``meta`` adds ``imu_sensor``.
  Every harness path that builds its controller through ``c2.C2Controller`` (``verdict_runs``
  steady / event cases, ``fb_targeted``, ``d1_runs``; the ``c2py_r8d1_closed_loop``,
  ``s9_soil_closed_loop`` and ``r51_reapp_closed_loop`` periods feed it) gets the sensor at the
  controller input, where the real sensor sits; no harness file is changed.
* The controller tag gets ``_IMUA`` (``v5_options.with_switch_tags``): V0
  ``final_C4G2_LAS_K1_IMUA``, VB ``final_C4G2_P3_LAS_K1_IMUA``.

Settings travel to spawned workers as environment variables (:data:`IMU_MODEL_ENV`,
:data:`IMU_GAINS_ENV`): the runner's parent sets them from ``--imu-model`` / ``--imu-gains``
(:func:`set_environment`) and every worker calls :func:`install_from_environment`.

Gains (ASSUMPTION, control-expert 2026-11-22): ``study_Ag`` = IMU study arm A-g (Kp 0.10 s^-1,
Ki 0.005 s^-2, K_g 0.08 s^-1), ``v5_A`` = the v5 paper preset (Ki 0.004 s^-2, the rest equal),
``v5_A2`` = the boundary preset after the A-v5 check (Kp 0.11 s^-1, Ki 0.0055 s^-2, K_g 0.08
s^-1; ``imua_a2_spec.md``).

Record only: the A-type controller keeps its inclinometer readings in ``imu_a_log`` (sample
time, roll, pitch; cleared by ``reset``), which ``imua_check`` writes into the T4h record. The
commands do not read it.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, replace
from typing import Any

import numpy as np

IMU_MODEL_ENV = "V5_IMU_MODEL"
IMU_GAINS_ENV = "V5_IMU_GAINS"
IMU_MODELS = ("full", "inclinometer")
FULL_MODEL = "full"
DEFAULT_GAINS = "v5_A"
GAINS: dict[str, dict[str, float]] = {
    "study_Ag": {"attitude_kp": 0.10, "attitude_ki": 0.005, "guard_kg": 0.08},
    "v5_A": {"attitude_kp": 0.10, "attitude_ki": 0.004, "guard_kg": 0.08},
    "v5_A2": {"attitude_kp": 0.11, "attitude_ki": 0.0055, "guard_kg": 0.08},
}
"""C2 attitude PI and F_min guard gains of the A-type controller (s^-1, s^-2, s^-1)."""
RECORD_KEY = "imu_sensor"
"""Result-line and controller-meta key of the A-type setting (absent for the full IMU)."""
READING_LOG_KEY = "imu_a_log"
"""Controller attribute with the inclinometer readings (record only)."""
_INSTALLED: dict[str, Any] = {}


@dataclass(frozen=True)
class ImuSetting:
    """IMU model and gain preset of a run (``full`` = the current six-axis IMU, no change)."""

    model: str = FULL_MODEL
    gains: str = DEFAULT_GAINS

    def __post_init__(self) -> None:
        if self.model not in IMU_MODELS:
            raise ValueError(f"imu model must be one of {IMU_MODELS}, got {self.model!r}")
        if self.gains not in GAINS:
            raise ValueError(f"imu gains must be one of {tuple(GAINS)}, got {self.gains!r}")

    @property
    def is_active(self) -> bool:
        return self.model != FULL_MODEL

    def sensor_config(self):
        """The inclinometer of the v5 paper (design revision 1 defaults)."""
        from outrigger_sim.sensors.attitude_only import AttitudeSensorConfig, AttitudeSensorKind

        return AttitudeSensorConfig(AttitudeSensorKind.INCLINOMETER)

    def controller_config(self, config, rate_noise_std: float = 0.0):
        """``config`` as the A-type controller (probe attitude cue off, D1', the gains).

        Args:
            config: The harness preset (with IMU-rate samples).
            rate_noise_std: GE1' sigma of the attitude-difference rate; 0 for the error-free
                harness IMU, the grade's value on the r79 noise path (``imu_a_noise.py``).

        Raises:
            ValueError: A config without IMU-rate samples (``r8.imu_sample_period_s``) or one
                :func:`~outrigger_sim.control.imu_outputs.check_imu_outputs` rejects.
        """
        from outrigger_sim.control.imu_outputs import ImuOutputs, ProbeCue

        return config.with_imu_outputs(
            ImuOutputs.ATTITUDE,
            probe_cue=ProbeCue.OFF,
            rate_noise_std=rate_noise_std,
            **GAINS[self.gains],
        )

    def to_meta(self) -> dict[str, Any]:
        meta: dict[str, Any] = {
            "model": self.model,
            "gains_preset": self.gains,
            **GAINS[self.gains],
        }
        if self.is_active:
            meta["sensor"] = self.sensor_config().to_meta()
            meta["raw_imu"] = "error-free (the harness IMU samples), ImuErrorConfig()"
            meta["controller"] = {
                "imu_outputs": "attitude",
                "probe_cue": "off",
                "two_pressure": "D1' explained (d1_prime_two_pressure)",
            }
        return meta


def setting_from_environment() -> ImuSetting:
    """The setting the parent put in the environment (unset = ``full``)."""
    return ImuSetting(
        os.environ.get(IMU_MODEL_ENV) or FULL_MODEL, os.environ.get(IMU_GAINS_ENV) or DEFAULT_GAINS
    )


def set_environment(model: str, gains: str) -> ImuSetting:
    """Validate and export the setting for the spawned workers; ``full`` clears it."""
    setting = ImuSetting(model, gains)
    if setting.is_active:
        os.environ[IMU_MODEL_ENV] = setting.model
        os.environ[IMU_GAINS_ENV] = setting.gains
    else:
        os.environ.pop(IMU_MODEL_ENV, None)
        os.environ.pop(IMU_GAINS_ENV, None)
    return setting


def attitude_measurements(sensor, measurements, sample_period_s: float):
    """``measurements`` with the IMU part replaced by the sensor's attitude output.

    The sensor runs once per harness IMU sample (10 ms mean specific force, the gyro sample
    = the period-end rate the harness gives, unused by an inclinometer); the specific force
    becomes the unit gravity of the last attitude (synthesised, design 6.1) and the rate 0.

    Raises:
        ValueError: The harness gave no IMU-rate samples.
    """
    from outrigger_sim.sensors.attitude_only import unit_gravity_specific_force

    samples = measurements.imu_specific_force_samples_m_s2
    if samples is None:
        raise ValueError("A-type IMU: the harness measurements carry no IMU-rate samples")
    rate = np.asarray(measurements.angular_rate_rad_s, dtype=float)
    last_index = len(samples) - 1
    attitudes = np.empty((len(samples), 2))
    for index, force in enumerate(samples):
        sample_t_s = measurements.t_s - (last_index - index) * sample_period_s
        reading = sensor.measure(sample_t_s, force, rate)
        attitudes[index] = (reading.roll_rad, reading.pitch_rad)
    return replace(
        measurements,
        specific_force_m_s2=unit_gravity_specific_force(*attitudes[-1]),
        angular_rate_rad_s=np.zeros(3),
        imu_specific_force_samples_m_s2=None,
        imu_angular_rate_samples_rad_s=None,
        imu_attitude_samples_rad=attitudes,
    )


def make_controller_class(base, setting: ImuSetting):
    """A ``base`` subclass with the A-type config and sensor (module docstring)."""
    from outrigger_sim.sensors.attitude_only import AttitudeSensorModel
    from outrigger_sim.sensors.imu import ImuErrorConfig

    class ImuAController(base):
        """C2 behind the A-type IMU (``imu_a_harness``)."""

        def __init__(self, geometry, config=None):
            from outrigger_sim.control.c2 import C2Config

            super().__init__(geometry, setting.controller_config(config or C2Config()))
            sample_period_s = self.config.r8.imu_sample_period_s
            sensor_config = setting.sensor_config()
            self._imu_a_sample_period_s = sample_period_s
            self._imu_a_sensor = AttitudeSensorModel(
                ImuErrorConfig(sample_period_s=sample_period_s), sensor_config
            )

        def reset(self):
            super().reset()
            self._imu_a_sensor.reset()
            self.__dict__.pop(READING_LOG_KEY, None)

        def update(self, measurements):
            delivered = attitude_measurements(
                self._imu_a_sensor, measurements, self._imu_a_sample_period_s
            )
            self._log_readings(delivered)
            return super().update(delivered)

        def _log_readings(self, delivered) -> None:
            """Record only: (sample time, roll, pitch) of each inclinometer reading."""
            readings = delivered.imu_attitude_samples_rad
            last_index = len(readings) - 1
            log = self.__dict__.setdefault(READING_LOG_KEY, [])
            for index, (roll, pitch) in enumerate(readings):
                sample_t_s = delivered.t_s - (last_index - index) * self._imu_a_sample_period_s
                log.append((float(sample_t_s), float(roll), float(pitch)))

        def meta(self):
            return {**super().meta(), RECORD_KEY: setting.to_meta()}

    ImuAController.__name__ = f"ImuA{base.__name__}"
    return ImuAController


def install(setting: ImuSetting) -> bool:
    """Swap ``c2.C2Controller`` for the A-type subclass in this process (once); False = the
    full IMU, nothing installed.

    Raises:
        RuntimeError: Another A-type setting was installed already in this process.
    """
    if not setting.is_active:
        return False
    installed = _INSTALLED.get("setting")
    if installed is not None:
        if installed != setting:
            raise RuntimeError(f"A-type IMU {installed} installed already, not {setting}")
        return True
    from outrigger_sim.control import c2

    c2.C2Controller = make_controller_class(c2.C2Controller, setting)
    _INSTALLED["setting"] = setting
    return True


def install_from_environment() -> ImuSetting:
    """Worker side: :func:`install` the environment's setting; returns it."""
    setting = setting_from_environment()
    install(setting)
    return setting


def line_record(setting: ImuSetting) -> dict[str, Any]:
    """Result-line keys of the setting: ``{imu_sensor: ...}``, or nothing for the full IMU (the
    lines of a run without the option stay as before)."""
    return {RECORD_KEY: setting.to_meta()} if setting.is_active else {}


def add_arguments(parser) -> None:
    """``--imu-model`` and ``--imu-gains`` of a runner CLI."""
    parser.add_argument(
        "--imu-model",
        choices=IMU_MODELS,
        default=FULL_MODEL,
        help="full = the current six-axis IMU (default, unchanged); "
        "inclinometer = the A-type IMU of the v5 paper rerun",
    )
    parser.add_argument(
        "--imu-gains",
        choices=tuple(GAINS),
        default=None,
        help="A-type gain preset (study_Ag: Ki 0.005; v5_A: Ki 0.004; v5_A2: Kp 0.11, Ki 0.0055); "
        "required with --imu-model inclinometer, refused without it",
    )


def setting_from_arguments(parser, args) -> ImuSetting:
    """The setting of the parsed ``--imu-model`` / ``--imu-gains``, exported to the workers
    (:func:`set_environment`); a gain preset without the inclinometer, or the inclinometer
    without a preset, is a usage error (no silent default)."""
    if args.imu_model == FULL_MODEL:
        if args.imu_gains is not None:
            parser.error("--imu-gains needs --imu-model inclinometer")
        return set_environment(FULL_MODEL, DEFAULT_GAINS)
    if args.imu_gains is None:
        parser.error(f"--imu-model inclinometer needs --imu-gains (one of {tuple(GAINS)})")
    return set_environment(args.imu_model, args.imu_gains)
