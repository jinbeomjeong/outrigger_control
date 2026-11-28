"""v5 paper A-type IMU (inclinometer, attitude only) on the Chrono runners (C-1; cad 2026-11-28).

Interface: ``06_analysis/02_control/imu_attitude_only/imua_seal_prep/impl_resume_20261128.md`` 7
(python-expert hand-off), rules draft ``verif_matrix/v5paper_imua_rules_draft.md`` revision 10
(1, 3 C-1) and the seal-prep report G-d / G-e. The harness side is
``04_scripts/04_hydraulic/coupled/imu_a_harness.py`` (python-expert); this module only uses it
(names, choices, presets, ``ImuSetting``), it does not change it.

What a runner does with an active setting (nothing below runs without ``--imu-model
inclinometer``; the run, its argument namespace and its files are then the ones of before):

* arguments ``--imu-model {full,inclinometer}`` / ``--imu-gains {study_Ag,v5_A,v5_A2}`` (names
  and choices of ``imu_a_harness.add_arguments``; here ``argparse.SUPPRESS`` defaults, so a run
  without them has no attribute and ``vars(args)`` is unchanged). An inclinometer needs a preset
  and ``--expect-controller``; a preset without the inclinometer is a usage error
  (:func:`setting_of_args`).
* the controller config: every other setting first (preset, settle map, engine fallback ratio,
  lock window, v5 options and ③, LAS-off / re-approach variant), then **last**
  ``ImuSetting.controller_config(config, rate_noise_std=0.0)`` (:func:`controller_config`;
  ``chrono_t45_replay`` rebuilds it in the same order).
* the tag: ``v5_options.with_switch_tags`` adds ``_IMUA`` from the built config
  (``final_C4G2_LAS_K1_IMUA`` / ``final_C4G2_P3_LAS_K1_IMUA``); ``--expect-controller`` must be
  that string (:func:`check_tag`).
* the sensors: ``SensorSuite(raw IMU, legs, seed, attitude_sensor=AttitudeSensorConfig(
  INCLINOMETER))`` (:func:`sensor_suite`). Raw IMU = ``ImuErrorConfig(sample_period_s=0.01)``,
  error-free (G-e ASSUMPTION: the inclinometer of the v5 paper has filter, delay and resolution
  only, as the harness). Only rows whose own IMU grade is ``ideal`` take the A-type
  (:func:`check_imu_grade`); the leg sensors stay the row's. The controller gets
  ``Measurements.imu_attitude_samples_rad`` (10 x 10 ms per 0.1 s); ``pychrono.sensor`` is not
  used.
* records: ``controller_meta.imu_sensor`` = ``ImuSetting.to_meta()`` with only ``raw_imu`` naming
  the Chrono raw IMU (:func:`imu_sensor_block`, rules draft revision 11 1.1), and the attitude
  record :data:`RECORD_NAME` in the case folder (:class:`AttitudeRecorder`, form
  ``imua_attitude/1`` with the keys of ``imua_records``), named in ``result.json`` under
  :data:`RECORD_FILE_KEY`.

Truth of the record (rule of ``imua_records`` / ``chrono_t45_replay``, record only):

* ``attitude_true_rad``: roll / pitch (``frames.roll_pitch_from_quat``) of the 1 ms truth row
  nearest to the time, within 0.5 ms, else NaN; L2b rows from ``pads.npz`` ``body_quat_wxyz``,
  SCM rows from :class:`TruthRows`;
* ``true_force_N`` / ``true_force_min_N``: net oil (pressure) force ``F_pressure`` and its minimum
  over the record interval at ``j = searchsorted(t_rows, t_k - 1e-9)`` when
  ``|t_rows[j] - t_k| <= 0.5 ms`` (else NaN); L2b from ``pads.npz`` ``F_pressure`` /
  ``F_pressure_min_interval``, SCM from :class:`TruthRows` (same quantity,
  ``s8_plant_adapter.pressure_force_N``, minimum over the physics steps of each 1 ms interval).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"


def _import_harness():
    """``imu_a_harness`` (python-expert; used, not changed) with ``COUPLED_DIR`` on ``sys.path``
    only for the import (the runner's ``sys.path`` is left as it was; ``03_src`` is on it)."""
    import importlib

    module = sys.modules.get("imu_a_harness")
    if module is None:
        sys.path.insert(0, str(COUPLED_DIR))
        try:
            module = importlib.import_module("imu_a_harness")
        finally:
            sys.path.remove(str(COUPLED_DIR))
    if Path(module.__file__).resolve().parent != COUPLED_DIR.resolve():
        raise ImportError(f"imu_a_harness from {module.__file__}, not this checkout's "
                          f"{COUPLED_DIR}")
    return module


imu_a_harness = _import_harness()

IMU_MODEL_OPTION, IMU_GAINS_OPTION = "--imu-model", "--imu-gains"
FULL_MODEL = imu_a_harness.FULL_MODEL
IMU_SENSOR_KEY = imu_a_harness.RECORD_KEY
"""``imu_sensor``: the ``controller_meta`` key (``chrono_t45_replay.IMU_SENSOR_KEY``)."""
RECORD_NAME = "imua_attitude.npz"
RECORD_FORM = "imua_attitude/1"
"""``imua_records.RECORD_FORM``."""
RECORD_FILE_KEY = "imua_record_file"
"""``imua_records.RECORD_FILE_KEY`` (result.json: the record file name in the case folder)."""
SETTING_KEY = "imu_a"
"""Batch / case settings key of the setting (``{"model", "gains"}``); absent for the full IMU."""
IMU_SAMPLE_PERIOD_S = 0.01
"""``run_S6C.IMU_SAMPLE_PERIOD_S`` / ``run_S9.IMU_SAMPLE_PERIOD_S`` (10 per control period)."""
ALIGN_TOL_S = 0.5e-3
ALIGN_EPS_S = 1.0e-9
"""``chrono_t45_replay.ALIGN_TOL_S`` / ``ALIGN_EPS_S`` (truth at a control sample)."""
ATTITUDE_ROW_TOL_S = 5e-4
"""``imua_records.ATTITUDE_ROW_TOL_S`` (true attitude: nearest 1 ms row within half a row)."""
IDEAL_GRADE = "ideal"
RAW_IMU_NOTE = ("error-free ImuErrorConfig(sample_period_s=0.01) under the inclinometer (G-e "
                "ASSUMPTION: filter, delay and resolution only); the row's own IMU grade must be "
                "ideal")
ATTITUDE_RULE = ("true roll/pitch (frames.roll_pitch_from_quat of the superstructure) of the 1 ms "
                 "truth row nearest to the time (within 0.5 ms, else NaN); filtered = controller "
                 "attitude filter (C2Controller.filtered_attitude_rad); inclinometer = A-type "
                 "sensor output at its 10 ms sample times (record only)")
FORCE_RULE = ("net oil force F_pressure = F - f_seal (s8_plant_adapter.pressure_force_N) at j = "
              "searchsorted(t_rows, t_k - 1e-9) when |t_rows[j] - t_k| <= 0.5 ms (NaN otherwise) "
              "and its minimum over the record interval (chrono_t45_replay truth rule)")
CHRONO_RAW_IMU = ("error-free (the Chrono IMU truth samples: 10 ms means at the IMU mount "
                  "point), ImuErrorConfig(sample_period_s=0.01); G-e ASSUMPTION")
"""``imu_sensor.raw_imu`` of a Chrono row (the harness block says ``the harness IMU samples``)."""
COMMAND_RULE = ("command of the controller chain at the control instant (run_closed_loop "
                "on_control, = s8_series / r8_series issued_u)")


# ------------------------------------------------------------------------------- arguments
def add_arguments(parser: argparse.ArgumentParser) -> None:
    """``--imu-model`` / ``--imu-gains`` with the names and choices of
    ``imu_a_harness.add_arguments``; absent = no attribute (``argparse.SUPPRESS``)."""
    parser.add_argument(
        IMU_MODEL_OPTION, dest="imu_model", choices=imu_a_harness.IMU_MODELS,
        default=argparse.SUPPRESS,
        help="full = the current six-axis IMU (default, unchanged); inclinometer = the A-type IMU "
             "of the v5 paper rerun (C-1: L2b / SCM rows with an ideal IMU grade, needs "
             "--imu-gains and --expect-controller <tag>_IMUA). Absent = no attribute, the run is "
             "unchanged")
    parser.add_argument(
        IMU_GAINS_OPTION, dest="imu_gains", choices=tuple(imu_a_harness.GAINS),
        default=argparse.SUPPRESS,
        help="A-type gain preset (study_Ag: Ki 0.005; v5_A: Ki 0.004; v5_A2: Kp 0.11, Ki 0.0055); "
             "required with --imu-model inclinometer, refused without it")


def setting_of_args(parser: Any, args: argparse.Namespace, expect_controller: str | None) -> Any:
    """The active ``imu_a_harness.ImuSetting`` of the parsed arguments, or None (full IMU).

    Same rules as ``imu_a_harness.setting_from_arguments`` (no silent default), without exporting
    environment variables (the Chrono runners pass the setting in their case settings,
    :data:`SETTING_KEY`); an inclinometer also needs ``--expect-controller`` (the row names its
    ``_IMUA`` tag). Usage errors go through ``parser.error`` (argparse: exit 2)."""
    model = getattr(args, "imu_model", FULL_MODEL)
    gains = getattr(args, "imu_gains", None)
    if model == FULL_MODEL:
        if gains is not None:
            parser.error(f"{IMU_GAINS_OPTION} needs {IMU_MODEL_OPTION} inclinometer")
        return None
    if gains is None:
        parser.error(f"{IMU_MODEL_OPTION} inclinometer needs {IMU_GAINS_OPTION} "
                     f"(one of {tuple(imu_a_harness.GAINS)})")
    if not expect_controller:
        parser.error(f"{IMU_MODEL_OPTION} inclinometer needs --expect-controller <tag>"
                     f"{_imu_suffix()} (the row names its A-type tag)")
    return imu_a_harness.ImuSetting(model, gains)


def _imu_suffix() -> str:
    from outrigger_sim.hydraulics.v5_options import IMU_ATTITUDE_TAG_SUFFIX

    return IMU_ATTITUDE_TAG_SUFFIX


def to_settings(setting: Any) -> dict[str, str]:
    """``{"model", "gains"}`` of an active setting (batch / case settings, JSON)."""
    return {"model": setting.model, "gains": setting.gains}


def from_settings(value: dict[str, Any] | None) -> Any:
    """The ``ImuSetting`` of :func:`to_settings` (None for None); a full-IMU value is refused
    (never stored)."""
    if value is None:
        return None
    setting = imu_a_harness.ImuSetting(value["model"], value["gains"])
    if not setting.is_active:
        raise ValueError(f"{SETTING_KEY} {value!r}: the full IMU has no A-type settings")
    return setting


# ------------------------------------------------------------------------- controller, tag
def controller_config(setting: Any, config: Any) -> Any:
    """``config`` (every other setting applied) as the A-type controller, last:
    ``ImuSetting.controller_config(config, rate_noise_std=0.0)`` (attitude only, probe cue off,
    D1' ``explained``, the preset gains; error-free raw IMU, so no GE1' noise)."""
    return setting.controller_config(config, rate_noise_std=0.0)


def check_tag(case_id: str, built_tag: str | None, expect_controller: str | None) -> None:
    """The built tag ends with ``_IMUA`` and equals ``--expect-controller`` as a string.

    Raises:
        SystemExit: Otherwise (before the closed loop).
    """
    suffix = _imu_suffix()
    if built_tag is None or not built_tag.endswith(suffix):
        raise SystemExit(f"{case_id}: A-type controller built with tag {built_tag!r} (no "
                         f"{suffix})")
    if expect_controller != built_tag:
        raise SystemExit(f"{case_id}: A-type controller tag {built_tag} != --expect-controller "
                         f"{expect_controller}")


def check_imu_grade(case_id: str, grade: str) -> None:
    """Only rows with the ideal IMU grade take the A-type (G-e: the inclinometer replaces their raw
    IMU by an error-free one; another grade would need its own rule).

    Raises:
        SystemExit: Another grade.
    """
    if str(grade) != IDEAL_GRADE:
        raise SystemExit(f"{case_id}: {IMU_MODEL_OPTION} inclinometer on a row with IMU grade "
                         f"{grade!r} (only {IDEAL_GRADE!r}; G-e)")


def imu_sensor_block(setting: Any) -> dict[str, Any]:
    """The ``imu_sensor`` block of a Chrono A-type row: ``ImuSetting.to_meta()`` with ``raw_imu``
    naming the Chrono raw IMU (:data:`CHRONO_RAW_IMU`); every other key as it is (rules draft
    revision 11 1.1: ``raw_imu`` is the only key in which it may differ from the harness block)."""
    return {**setting.to_meta(), "raw_imu": CHRONO_RAW_IMU}


def controller_meta(setting: Any, meta: dict[str, Any]) -> dict[str, Any]:
    """``meta`` (``C2Controller.meta()``) with ``imu_sensor`` = :func:`imu_sensor_block`."""
    return {**meta, IMU_SENSOR_KEY: imu_sensor_block(setting)}


# ------------------------------------------------------------------------------- sensors
def raw_imu_config(sample_period_s: float = IMU_SAMPLE_PERIOD_S) -> Any:
    from outrigger_sim.sensors.imu import ImuErrorConfig

    return ImuErrorConfig(sample_period_s=sample_period_s)


def sensor_suite(setting: Any, leg_config: Any, seed: int | None,
                 sample_period_s: float = IMU_SAMPLE_PERIOD_S) -> Any:
    """``SensorSuite`` with the inclinometer on the error-free raw IMU and the row's leg sensors
    and seed."""
    from outrigger_sim.sensors.suite import SensorSuite

    return SensorSuite(raw_imu_config(sample_period_s), leg_config, seed=seed,
                       attitude_sensor=setting.sensor_config())


# ---------------------------------------------------------------------------- truth rows
class TruthRows:
    """SCM truth rows every ``every_steps`` physics steps (a ``step_hook``, read only): time,
    superstructure quaternion (w, x, y, z) and the net oil force per leg with its minimum over
    the steps of the interval."""

    def __init__(self, model: Any, every_steps: int) -> None:
        self.model = model
        self.every = max(1, int(every_steps))
        self._k = 0
        self._fp_min = np.full(4, np.inf)
        self.rows: dict[str, list[Any]] = {"t": [], "body_quat_wxyz": [], "F_pressure": [],
                                           "F_pressure_min_interval": []}

    def __call__(self, engine: Any = None) -> None:
        from outrigger_sim.chrono import s8_plant_adapter as plant

        act = self.model.actuator
        fp = np.asarray(plant.pressure_force_N(act, act.acting_force_N), float)
        self._fp_min = np.minimum(self._fp_min, fp)
        self._k += 1
        if self._k % self.every:
            return
        q = self.model.superstructure.GetRot()
        self.rows["t"].append(float(self.model.system.GetChTime()))
        self.rows["body_quat_wxyz"].append(np.array([q.e0, q.e1, q.e2, q.e3], float))
        self.rows["F_pressure"].append(fp.copy())
        self.rows["F_pressure_min_interval"].append(self._fp_min.copy())
        self._fp_min[:] = np.inf

    def arrays(self) -> dict[str, np.ndarray]:
        out = {k: np.asarray(v, float) for k, v in self.rows.items()}
        out["body_quat_wxyz"] = out["body_quat_wxyz"].reshape(-1, 4)
        for key in ("F_pressure", "F_pressure_min_interval"):
            out[key] = out[key].reshape(-1, 4)
        return out


def chain_hooks(*hooks: Any) -> Any:
    """One ``step_hook`` calling the given ones in order (None entries skipped)."""
    active = [h for h in hooks if h is not None]

    def hook(engine: Any = None) -> None:
        for h in active:
            h(engine)

    return hook


# ------------------------------------------------------------------------------ the record
def true_attitude_at(t_rows: np.ndarray, quat_rows: np.ndarray, times: Any) -> np.ndarray:
    """True roll / pitch [rad] of the rows nearest to ``times`` within
    :data:`ATTITUDE_ROW_TOL_S` (NaN off-row)."""
    from outrigger_sim.frames import roll_pitch_from_quat

    times = np.asarray(times, float)
    out = np.full((times.size, 2), np.nan)
    t_rows = np.asarray(t_rows, float)
    if t_rows.size == 0 or times.size == 0:
        return out
    if t_rows.size == 1:
        nearest = np.zeros(times.size, int)
    else:
        index = np.clip(np.searchsorted(t_rows, times), 1, t_rows.size - 1)
        is_left_nearer = np.abs(t_rows[index - 1] - times) <= np.abs(t_rows[index] - times)
        nearest = np.where(is_left_nearer, index - 1, index)
    on_row = np.abs(t_rows[nearest] - times) <= ATTITUDE_ROW_TOL_S
    if on_row.any():
        roll, pitch = roll_pitch_from_quat(np.asarray(quat_rows, float)[nearest[on_row]])
        out[on_row, 0] = roll
        out[on_row, 1] = pitch
    return out


def force_at(t_rows: np.ndarray, force: np.ndarray, force_min: np.ndarray,
             t_s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """``(F_pressure, F_pressure_min_interval)`` at the control samples, :data:`FORCE_RULE`
    (n, 4) [N]."""
    t_rows = np.asarray(t_rows, float)
    t_s = np.asarray(t_s, float)
    if t_rows.size == 0:
        nan = np.full((t_s.size, 4), np.nan)
        return nan, nan.copy()
    index = np.searchsorted(t_rows, t_s - ALIGN_EPS_S)
    clipped = np.clip(index, 0, len(t_rows) - 1)
    has = (index < len(t_rows)) & (np.abs(t_rows[clipped] - t_s) <= ALIGN_TOL_S)
    value = np.where(has[:, None], np.asarray(force, float).reshape(-1, 4)[clipped], np.nan)
    low = np.where(has[:, None], np.asarray(force_min, float).reshape(-1, 4)[clipped], np.nan)
    return value, low


class AttitudeRecorder:
    """``on_control`` observer of an A-type run (record only, nothing feeds the commands): per
    control period the time, C2 phase value, the controller chain's command and the controller
    attitude filter; every inclinometer reading the controller got (``imu_a_harness.log_readings``
    rule: sample ``i`` of ``n`` at ``t - (n - 1 - i) h``)."""

    def __init__(self, c2: Any, sample_period_s: float = IMU_SAMPLE_PERIOD_S) -> None:
        self.c2 = c2
        self.sample_period_s = float(sample_period_s)
        self.t: list[float] = []
        self.phase: list[str] = []
        self.command: list[np.ndarray] = []
        self.filtered: list[tuple[float, float]] = []

    def __call__(self, meas: Any, command: Any) -> None:
        if meas.imu_attitude_samples_rad is None:
            raise RuntimeError("A-type record: the delivered measurements carry no attitude "
                               "samples")
        imu_a_harness.log_readings(self, meas, self.sample_period_s)
        phase = getattr(self.c2, "phase", None)
        self.t.append(float(meas.t_s))
        self.phase.append(str(getattr(phase, "value", phase)))
        self.command.append(np.array(command.leg_speed_m_s, float))
        self.filtered.append(tuple(float(a) for a in self.c2.filtered_attitude_rad))

    def readings(self) -> np.ndarray:
        log = self.__dict__.get(imu_a_harness.READING_LOG_KEY) or []
        return np.asarray(log, float).reshape(-1, 3)

    def arrays(self, truth: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        """The record arrays (``imua_records`` table) with the 1 ms ``truth`` rows (``t``,
        ``body_quat_wxyz``, ``F_pressure``, ``F_pressure_min_interval``)."""
        t_s = np.asarray(self.t, float)
        readings = self.readings()
        force, force_min = force_at(truth["t"], truth["F_pressure"],
                                    truth["F_pressure_min_interval"], t_s)
        quat = truth["body_quat_wxyz"]
        return {
            "t_s": t_s,
            "phase": np.asarray(self.phase, dtype=str),
            "command_m_s": np.asarray(self.command, float).reshape(-1, 4),
            "attitude_filtered_deg": np.degrees(np.asarray(self.filtered, float).reshape(-1, 2)),
            "attitude_true_rad": true_attitude_at(truth["t"], quat, t_s),
            "inclinometer_t_s": readings[:, 0],
            "inclinometer_rad": readings[:, 1:],
            "attitude_true_at_inclinometer_rad": true_attitude_at(truth["t"], quat,
                                                                  readings[:, 0]),
            "true_force_N": force,
            "true_force_min_N": force_min,
        }

    def write(self, case_dir: Path, truth: dict[str, np.ndarray], *, setting: Any,
              controller_tag: str | None, identity: dict[str, Any],
              F_min_N: float | None) -> str:
        """Write :data:`RECORD_NAME` into ``case_dir`` (exclusive: an existing file is never
        replaced); returns the file name (``result.json`` :data:`RECORD_FILE_KEY`).

        Raises:
            FileExistsError: The record exists already.
        """
        arrays = self.arrays(truth)
        events = [(float(e.t_s), str(e.name)) for e in getattr(self.c2, "events", [])]
        meta = {"form": RECORD_FORM, "identity": identity, "controller_tag": controller_tag,
                "imu_sensor": imu_sensor_block(setting), "raw_imu": RAW_IMU_NOTE,
                "attitude_record_rule": ATTITUDE_RULE, "true_force_rule": FORCE_RULE,
                "command_rule": COMMAND_RULE,
                "F_min_N": None if F_min_N is None else float(F_min_N),
                "truth_rows": int(np.asarray(truth["t"]).size), "events": events}
        path = Path(case_dir) / RECORD_NAME
        with path.open("xb") as handle:
            text = json.dumps(meta, default=_json_default)
            np.savez_compressed(handle, meta_json=np.array(text), **arrays)
        return path.name


def _json_default(value: Any) -> Any:
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return str(value)


__all__ = ["RECORD_FILE_KEY", "RECORD_FORM", "RECORD_NAME", "SETTING_KEY", "AttitudeRecorder",
           "TruthRows", "add_arguments", "chain_hooks", "check_imu_grade", "check_tag",
           "controller_config", "controller_meta", "force_at", "from_settings", "imu_sensor_block",
           "raw_imu_config",
           "sensor_suite", "setting_of_args", "to_settings", "true_attitude_at"]
