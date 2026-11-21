"""IMU attitude-only study (inclinometer / AHRS against the six-axis IMU) on the r79 harnesses.

Design: ``06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md`` 6.3 and 7
(control-expert 2026-11-22; exploratory comparison, not a sealed judgement).

Every job goes through ``r79_sensor_screen.run_job`` (imported, the file is not changed; its
sha256 is in the run record). In the worker the module attributes below are swapped for the
job and put back afterwards:

* ``SensorAdapter``: the arm's sensor (``SensorSuite(attitude_sensor=...)``, same seed, so the
  IMU noise draws and the leg-sensor stream are the r79 ones);
* ``_rebuild_controller``: the r79 order (``level_config``), then the arm's controller setting
  (``C2Config.with_imu_outputs`` or the D1' switch); R0 calls the r79 function itself;
* ``ActiveRun``: the r79 run plus a 10 Hz log of the true deck attitude and the controller
  state, turned into M1 .. M8 (``imu_attitude_metrics.compute_run_metrics``);
* ``_place_worker``: nothing (the worker is pinned to one E core here; EcoQoS is not touched).

Arms (design revision 1): R0 (current IMU, v5 preset), R0-d1p (current IMU, D1'), R0-nochk
(R0 with ``target.check_max_s = check_time_s``: no CHECK extension; H5 of the results), A-k / A-g
(inclinometer, 2nd-order Bessel 1 Hz, 20 ms, 0.01 deg; gains kept / Kp 0.10, Ki 0.005,
Kg 0.08), B-k / B-r (AHRS 0.032 Hz, 10 ms, 1e-4 rad, warm; tau 0.8 / 0.4), C-k (AHRS + gyro,
tau 0.8) and the H3 sensitivity arms A-g-bw5 (Butterworth 5 Hz), A-g-2x1 (two first-order
stages 1 Hz), B-r-q10 (0.01 deg), B-r-cold, C-r (tau 0.4). Levels L1 / L2 of r79; seeds =
r79 H-4 (independent of the arm, so the arms pair). Sets: ``imuatt`` = g6core 48 + g8 50 +
ref 21 + lvl 10 = 129 (lvl: rigid floor, pad B, auger middle / bottom x five floor slopes, seed
group 3) and every r79 set.

Records: ``<out>/imuatt_<arm>_<level>.jsonl`` (one line per run: the r79 result plus ``arm``,
``case_id``, ``group``, ``controller_tag`` = ``<base tag>_IMUATT-<arm>`` (the replay tools
refuse it), ``controller``, ``run_metrics``, ``peak_wset_MB``), ``imuatt_run.run.json`` (commit,
is_clean, c2.py / r79 / this script sha256, start / end, the planned keys of the start
``planned_keys``, the key file if any) and ``imuatt_run.sha256`` (the jsonl
files); a ``--resume`` start writes ``imuatt_run.resume<k>.run.json`` / ``.sha256`` beside them.
Progress: ``<out>/progress.json`` (``stage``, ``done``, ``total``, ``unit`` = run,
``started_at``, ``updated_at``; no result values).

Usage (repo root as the first argument, Chrono-dev or dynamics-dev ``python.exe -I -B``):
  imu_attitude_study.py <root> list [--arms ...] [--levels ...] [--seeds ...] [--set ...]
  imu_attitude_study.py <root> run --arms R0,A-k --levels L1,L2 --seeds 0,1,2 --set imuatt
      --workers 12 --affinity 0x0FFF0000 --pool E --out-dir <folder> [--resume] [--filter ...]
  imu_attitude_study.py <root> run --keys-file <study keys, one per line> --out-dir <folder> ...
      (a fixed key list, e.g. H5; its path, sha256 and count go into the run record)
      [--v5-setting V0]
  imu_attitude_study.py <root> compare-h0 --r79 <r79 json> --study-dir <folder> --out <json>

Exit codes: run / list: 0 done, 1 a run ended with an error line, 2 input error (unknown arm
or level, output already there without ``--resume``); compare-h0: 0 every R0 hash equals the
r79 one (at least one pair), 1 a mismatch, a missing line or no pair, 2 input error; any
command: 3 tool error (unexpected exception).

Interpreter and threads: the H0 identity holds for one interpreter and one way of calling it
(``python.exe`` directly here); thread variables default to 1 as in the H-8 runs. Run H1 .. H3
with the interpreter and call of H0.
"""

from __future__ import annotations

import os

# one BLAS thread per worker, as the r79 H-8 runs (the pool gives the parallelism)
for _name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
os.environ.setdefault("MKL_THREADING_LAYER", "TBB")

import argparse  # noqa: E402
import ctypes  # noqa: E402
import functools  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from dataclasses import asdict, dataclass, field, replace  # noqa: E402
from datetime import datetime  # noqa: E402
from multiprocessing import Pool, Value  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
S8_DIR = ROOT / "04_scripts" / "03_control" / "s8"
for _path in (ROOT / "03_src", S8_DIR):
    if str(_path) not in sys.path:  # python -I does not put the script folder on sys.path
        sys.path.insert(0, str(_path))

import imu_attitude_metrics as metrics  # noqa: E402
import r79_sensor_screen as screen  # noqa: E402

from outrigger_sim.control.imu_outputs import (  # noqa: E402
    ImuOutputs,
    ProbeCue,
    d1_prime_two_pressure,
)
from outrigger_sim.sensors.attitude_only import (  # noqa: E402
    AttitudeSensorConfig,
    AttitudeSensorKind,
    AttitudeSensorModel,
    AttitudeSensorStart,
    InternalFilter,
)
from outrigger_sim.sensors.imu import ImuErrorConfig, imu_config_for_grade  # noqa: E402
from outrigger_sim.sensors.suite import SensorSuite  # noqa: E402

SCRIPT_PATH = Path(__file__).resolve()
R79_SOURCE = S8_DIR / "r79_sensor_screen.py"
C2_SOURCE = ROOT / "03_src" / "outrigger_sim" / "control" / "c2.py"
EXTRA_SOURCES = (
    ROOT / "03_src" / "outrigger_sim" / "control" / "imu_outputs.py",
    ROOT / "03_src" / "outrigger_sim" / "sensors" / "attitude_only.py",
    ROOT / "03_src" / "outrigger_sim" / "sensors" / "suite.py",
    S8_DIR / "imu_attitude_metrics.py",
)
STUDY_KEY_SEPARATOR = "#"
TAG_INFIX = "_IMUATT-"
"""``controller_tag`` infix of every study line: no replay tool rebuilds a controller from it."""
ALLOWED_LEVELS = ("L1", "L2")
DEFAULT_V5_SETTING = "V0"
"""r79 ``R79_V5_SETTING`` of the runs (the H-8 V0 path: flow-limited plant, command log)."""
LVL_GROUP_INDEX = 3
"""H-4 seed group of the lvl cases (r79 has g6 0, g8 1, ref 2)."""
LVL_AUGER_LEVELS = ("middle", "bottom")
LVL_SLOPES_DEG = ((0.0, 0.0), (3.0, 0.0), (0.0, 2.5), (0.0, -2.5), (2.0, 2.0))
"""(roll, pitch) floor slopes of the lvl cases (design 6.3)."""
LVL_HARNESS = "lvl"
STUDY_SET = "imuatt"
RESULT_PREFIX = "imuatt"
RUN_RECORD = "imuatt_run.run.json"
SUMS_RECORD = "imuatt_run.sha256"
PROGRESS_FILE = "progress.json"
GROUP_OF_HARNESS = {"g6": "g6core", "g8": "g8", "ref": "ref", LVL_HARNESS: "lvl"}
R8_PERIOD_S = 0.1
"""Controller period of the v5 preset (GE1' sigma of the attitude-difference rate)."""

INCLINOMETER = AttitudeSensorConfig(AttitudeSensorKind.INCLINOMETER)
AHRS = AttitudeSensorConfig(AttitudeSensorKind.AHRS)
AHRS_RATE = AttitudeSensorConfig(AttitudeSensorKind.AHRS_RATE)


@dataclass(frozen=True)
class Arm:
    """One sensor and controller setting of the study (design 6.3 table, all ASSUMPTION).

    ``outputs`` None = the controller keeps ``imu_outputs = full``; ``d1_prime`` switches the
    D1' settings on that controller (R0-d1p); ``no_check_extension`` sets
    ``target.check_max_s = check_time_s``, so B1' never extends CHECK (R0-nochk, H5).
    """

    name: str
    sensor: AttitudeSensorConfig | None
    outputs: ImuOutputs | None = None
    probe_cue: ProbeCue = ProbeCue.AUTO
    attitude_time_constant_s: float | None = None
    attitude_kp: float | None = None
    attitude_ki: float | None = None
    guard_kg: float | None = None
    d1_prime: bool = False
    no_check_extension: bool = False

    @property
    def is_reference(self) -> bool:
        return (
            self.sensor is None
            and self.outputs is None
            and not self.d1_prime
            and not self.no_check_extension
        )

    def controller_config(self, config, rate_noise_std: float):
        """The arm's C2 config from the r79 level config."""
        if self.no_check_extension:
            target = replace(config.target, check_max_s=config.target.check_time_s)
            config = replace(config, target=target)
        if self.outputs is None:
            if self.d1_prime:
                return replace(config, two_pressure=d1_prime_two_pressure(config.two_pressure))
            return config
        return config.with_imu_outputs(
            self.outputs,
            probe_cue=self.probe_cue,
            attitude_time_constant_s=self.attitude_time_constant_s,
            attitude_kp=self.attitude_kp,
            attitude_ki=self.attitude_ki,
            guard_kg=self.guard_kg,
            rate_noise_std=rate_noise_std if self.outputs is ImuOutputs.ATTITUDE else 0.0,
        )


_A_GAINS = {"attitude_kp": 0.10, "attitude_ki": 0.005, "guard_kg": 0.08}
"""Design revision 1 (the 0.12 / 0.006 / 0.10 of the first edition miss with the Bessel filter)."""
_B_FAST_FILTER_S = 0.4
_ARM_LIST = (
    Arm("R0", None),
    Arm("R0-d1p", None, d1_prime=True),
    Arm("R0-nochk", None, no_check_extension=True),  # H5: CHECK timing check (results 3.1)
    Arm("A-k", INCLINOMETER, ImuOutputs.ATTITUDE, ProbeCue.OFF),
    Arm("A-g", INCLINOMETER, ImuOutputs.ATTITUDE, ProbeCue.OFF, **_A_GAINS),
    Arm("B-k", AHRS, ImuOutputs.ATTITUDE, ProbeCue.SENSOR_ATTITUDE),
    Arm("B-r", AHRS, ImuOutputs.ATTITUDE, ProbeCue.SENSOR_ATTITUDE, _B_FAST_FILTER_S),
    Arm("C-k", AHRS_RATE, ImuOutputs.ATTITUDE_RATE),
    # H3 sensitivity arms
    Arm(
        "A-g-bw5",
        replace(INCLINOMETER, internal_filter=InternalFilter.BUTTER2, internal_filter_hz=5.0),
        ImuOutputs.ATTITUDE,
        ProbeCue.OFF,
        **_A_GAINS,
    ),
    Arm(
        "A-g-2x1",
        replace(INCLINOMETER, internal_filter=InternalFilter.FIRST_ORDER_X2),
        ImuOutputs.ATTITUDE,
        ProbeCue.OFF,
        **_A_GAINS,
    ),
    Arm(
        "B-r-q10",
        replace(AHRS, resolution_rad=math.radians(0.01)),
        ImuOutputs.ATTITUDE,
        ProbeCue.SENSOR_ATTITUDE,
        _B_FAST_FILTER_S,
    ),
    Arm(
        "B-r-cold",
        replace(AHRS, start=AttitudeSensorStart.COLD),
        ImuOutputs.ATTITUDE,
        ProbeCue.SENSOR_ATTITUDE,
        _B_FAST_FILTER_S,
    ),
    Arm("C-r", AHRS_RATE, ImuOutputs.ATTITUDE_RATE, attitude_time_constant_s=_B_FAST_FILTER_S),
)
ARMS = {arm.name: arm for arm in _ARM_LIST}


# --------------------------------------------------------------------------------------- keys
@dataclass(frozen=True)
class StudyCase:
    """One study case: an r79 case, or a lvl case (``rigid|B|<roll>,<pitch>|<auger level>``)."""

    harness: str
    inner: str
    index: int

    @property
    def case_id(self) -> str:
        return f"{self.harness}|{self.inner}"

    @property
    def group(self) -> str:
        return GROUP_OF_HARNESS[self.harness]


def lvl_cases() -> list[StudyCase]:
    cases = []
    for auger in LVL_AUGER_LEVELS:
        for roll, pitch in LVL_SLOPES_DEG:
            cases.append(StudyCase(LVL_HARNESS, f"rigid|B|{roll:g},{pitch:g}|{auger}", len(cases)))
    return cases


def cases_for_set(name: str) -> list[StudyCase]:
    """Cases of ``imuatt``, ``lvl`` or any r79 set (r79 order and case indices)."""
    if name == LVL_HARNESS:
        return lvl_cases()
    r79_name = "core" if name == STUDY_SET else name
    cases = [StudyCase(c.harness, c.inner, c.index) for c in screen.cases_for_set(r79_name)]
    if name == STUDY_SET:
        cases += lvl_cases()
    return cases


def job_keys(
    arms: list[str],
    levels: list[str],
    seeds: list[int],
    set_name: str,
    filters: list[str] | None = None,
) -> list[str]:
    keys = []
    for arm in arms:
        for level in levels:
            for seed in seeds:
                for case in cases_for_set(set_name):
                    keys.append(
                        f"{arm}{STUDY_KEY_SEPARATOR}{level}|s{seed}|{case.harness}|"
                        f"{case.index}|{case.inner}"
                    )
    if filters:
        keys = [key for key in keys if any(token in key for token in filters)]
    return keys


def parse_study_key(key: str) -> tuple[Arm, str, int, StudyCase]:
    """(arm, level, seed index, case) of ``<arm>#<level>|s<k>|<harness>|<index>|<inner>``."""
    arm_name, separator, plain = key.partition(STUDY_KEY_SEPARATOR)
    if not separator or arm_name not in ARMS:
        raise ValueError(f"not a study key (unknown arm): {key!r}")
    level, seed_tag, harness, index, inner = plain.split("|", 4)
    if level not in ALLOWED_LEVELS or harness not in GROUP_OF_HARNESS:
        raise ValueError(f"not a study key (level / harness): {key!r}")
    return ARMS[arm_name], level, int(seed_tag[1:]), StudyCase(harness, inner, int(index))


def r79_key(level: str, seed_index: int, case: StudyCase) -> str:
    """The key ``r79_sensor_screen.run_job`` runs (lvl: the r72 key of its auger level)."""
    if case.harness != LVL_HARNESS:
        return f"{level}|s{seed_index}|{case.harness}|{case.index}|{case.inner}"
    _, _, _, auger = case.inner.split("|")
    return f"{level}|s{seed_index}|{LVL_HARNESS}|{case.index}|ref|rigid|{auger}|Fs4"


def lvl_slope_deg(case: StudyCase) -> tuple[float, float]:
    _, _, slope, _ = case.inner.split("|")
    roll, pitch = (float(value) for value in slope.split(","))
    return roll, pitch


# --------------------------------------------------------------------------------------- sensors
def level_imu_config(level: screen.SensorLevel) -> ImuErrorConfig:
    """The IMU config ``SensorAdapter`` builds for a level."""
    if level.imu_grade is None:
        return ImuErrorConfig(sample_period_s=screen.IMU_SAMPLE_S)
    return imu_config_for_grade(level.imu_grade, sample_period_s=screen.IMU_SAMPLE_S)


@functools.cache
def rate_noise_std_rad_s(arm_name: str, level_name: str) -> float:
    """GE1' sigma of an ``attitude`` arm at a level (design 4.3; 0 for the other arms)."""
    arm = ARMS[arm_name]
    if arm.outputs is not ImuOutputs.ATTITUDE:
        return 0.0
    model = AttitudeSensorModel(level_imu_config(screen.LEVELS[level_name]), arm.sensor)
    return model.rate_noise_std_rad_s(R8_PERIOD_S)


class StudySensorAdapter(screen.SensorAdapter):
    """The r79 adapter whose suite carries the arm's attitude-only sensor (None = unchanged)."""

    def __init__(
        self,
        level,
        seed,
        split_pressures=None,
        always_split=False,
        *,
        attitude_sensor: AttitudeSensorConfig | None = None,
    ) -> None:
        super().__init__(level, seed, split_pressures, always_split)
        if attitude_sensor is not None:
            self.suite = SensorSuite(
                self.suite.imu.config, self.suite.legs.config, seed, attitude_sensor=attitude_sensor
            )


# --------------------------------------------------------------------------------------- run log
_LAST_RUN: list = [None]


@dataclass
class StudyRun(screen.ActiveRun):
    """The r79 run plus the 10 Hz study log (read only: plant attitude, controller state)."""

    t_s: list[float] = field(default_factory=list)
    roll_rad: list[float] = field(default_factory=list)
    pitch_rad: list[float] = field(default_factory=list)
    geometry_valid: list[bool] = field(default_factory=list)
    completion_deviation_rad: list[float] = field(default_factory=list)
    attitude_command_m_s: list[np.ndarray] = field(default_factory=list)
    regrounding: list[bool] = field(default_factory=list)
    head_pressure_Pa: list[np.ndarray] = field(default_factory=list)
    """Delivered head pressure per leg at every row (the reading the D1 rule sees; M6 exposure)."""

    def __post_init__(self) -> None:
        _LAST_RUN[0] = self

    def after_period(self, plant, ideal, head_area):
        self._log_row(plant)
        delivered = super().after_period(plant, ideal, head_area)
        self.head_pressure_Pa.append(np.array(delivered.head_pressure_Pa, dtype=float))
        return delivered

    def _log_row(self, plant) -> None:
        roll, pitch = plant.attitude()
        self.t_s.append(float(plant.t))
        self.roll_rad.append(float(roll))
        self.pitch_rad.append(float(pitch))
        state = None if self.ctrl is None else self.ctrl._state
        components = None if state is None else state.command_components
        self.geometry_valid.append(bool(state is not None and state.is_geometry_valid))
        self.completion_deviation_rad.append(
            math.nan if self.ctrl is None else float(self.ctrl._completion_deviation_rad())
        )
        self.attitude_command_m_s.append(
            np.full(4, math.nan)
            if components is None
            else np.array(components["attitude"], dtype=float)
        )
        self.regrounding.append(bool(state is not None and state.reground is not None))

    def run_log(self) -> metrics.RunLog:
        ctrl = self.ctrl
        truth = self.truth.arrays()
        meta = ctrl.meta()
        estimate = ctrl._state.gyro_bias_estimate
        return metrics.RunLog(
            t_s=np.asarray(self.t_s),
            phase=truth["phase"],
            roll_rad=np.asarray(self.roll_rad),
            pitch_rad=np.asarray(self.pitch_rad),
            force_N=truth["force_N"],
            force_min_N=truth["force_min_N"],
            geometry_valid=np.asarray(self.geometry_valid, dtype=bool),
            completion_deviation_rad=np.asarray(self.completion_deviation_rad),
            attitude_command_m_s=np.asarray(self.attitude_command_m_s).reshape(-1, 4),
            regrounding=np.asarray(self.regrounding, dtype=bool),
            head_pressure_Pa=np.asarray(self.head_pressure_Pa, dtype=float).reshape(-1, 4),
            target_rad=ctrl._target_rad(),
            F_min_N=float(ctrl.geometry.F_min_N),
            max_speed_m_s=float(ctrl.geometry.max_speed_m_s),
            period_s=float(ctrl.period_s),
            events=[(float(e.t_s), e.name) for e in ctrl.events],
            probe_results=probe_results(ctrl),
            probe_round_count=int(ctrl._state.probe_round_count),
            is_attitude_cue_on=bool(ctrl._effective_probe_settings().attitude_cue),
            gyro_bias_outcome=None if estimate is None else str(estimate.outcome),
            diff_sink_meta=meta.get("diff_sink") or {},
            loc_revoke_meta=meta.get("loc_revoke") or {},
        )


def _finite_or_none(value: float) -> float | None:
    return float(value) if math.isfinite(value) else None


def abstain_cause(ripple_ratio: float, drift_ratio: float, settings) -> str:
    """Which window gate made the attitude cue abstain (``ground_contact`` Q1 / Q1b rule):
    ``Q1``, ``Q1b``, ``Q1+Q1b`` or ``none``."""

    def exceeds(value: float, gate: float | None) -> bool:
        return gate is not None and math.isfinite(value) and value > gate

    causes = [
        name
        for name, value, gate in (
            ("Q1", ripple_ratio, settings.attitude_ripple_ratio),
            ("Q1b", drift_ratio, settings.attitude_drift_ratio),
        )
        if exceeds(value, gate)
    ]
    return "+".join(causes) or "none"


def probe_results(ctrl) -> list[dict]:
    """Every probed leg of the run with its verdict, the Q1 / Q1b window ratios and the abstain
    cause (design revision 1 item 8, every arm)."""
    settings = ctrl._effective_probe_settings()
    rows = []
    for round_results in ctrl._state.probe_history:
        for result in round_results:
            ripple, drift = result.attitude_ripple_ratio, result.attitude_drift_ratio
            rows.append(
                {
                    "leg": int(result.leg_index),
                    "t_move_start_s": result.t_move_start_s,
                    "is_grounded": bool(result.is_grounded),
                    "is_skipped": bool(result.is_skipped),
                    "is_attitude_rippled": bool(result.is_attitude_rippled),
                    "attitude_response_ratio": _finite_or_none(result.attitude_response_ratio),
                    "attitude_ripple_ratio": _finite_or_none(ripple),
                    "attitude_drift_ratio": _finite_or_none(drift),
                    "abstain_cause": abstain_cause(ripple, drift, settings),
                }
            )
    return [row for row in rows if row["is_skipped"] or math.isfinite(row["t_move_start_s"])]


def controller_record(ctrl) -> dict:
    """The study-relevant controller settings of a run (record only)."""
    config = ctrl.config
    meta = ctrl.meta()
    return {
        "imu_outputs": str(config.imu_outputs),
        "attitude_only": meta.get("attitude_only"),
        "gains": asdict(config.gains),
        "attitude_filter": {
            "time_constant_s": config.filters.attitude_time_constant_s,
            "stage_count": config.filters.attitude_stage_count,
        },
        "probe_attitude_cue": bool(ctrl._effective_probe_settings().attitude_cue),
        "two_pressure": {
            "step_rule": str(config.two_pressure.step_rule),
            "crawler_recontact_watch": config.two_pressure.crawler_recontact_watch,
            "imu_mass_before_ready": config.two_pressure.imu_mass_before_ready,
        },
        "standstill_noise_std_rad_s": ctrl._standstill_rate_noise_std_rad_s(),
        "target_gyro_noise_std_rad_s": config.target.gyro_noise_std_rad_s,
        "check_time_s": config.target.check_time_s,
    }


def event_counts(ctrl) -> dict[str, int]:
    """Count per event class (``INFO_PRESSURE_STEP`` per reason, else the name before ':')."""
    counts: Counter = Counter()
    for event in ctrl.events:
        name = event.name
        if name.startswith("INFO_PRESSURE_STEP:"):
            counts[f"INFO_PRESSURE_STEP:{name.rsplit(':', 1)[-1]}"] += 1
        else:
            counts[name.split(":")[0]] += 1
    return dict(sorted(counts.items()))


# --------------------------------------------------------------------------------------- worker
class _SwappedAttributes:
    """Module attributes swapped for one job and put back afterwards."""

    def __init__(self) -> None:
        self._saved: list[tuple[object, str, object, bool]] = []

    def set(self, owner, name: str, value) -> None:
        self._saved.append((owner, name, getattr(owner, name), False))
        setattr(owner, name, value)

    def set_item(self, mapping: dict, key, value) -> None:
        self._saved.append((mapping, key, mapping.get(key), key in mapping))
        mapping[key] = value

    def restore(self) -> None:
        for owner, name, value, had_key in reversed(self._saved):
            if isinstance(owner, dict):
                if had_key:
                    owner[name] = value
                else:
                    owner.pop(name, None)
            else:
                setattr(owner, name, value)
        self._saved.clear()


def _arm_rebuild(arm: Arm, level_name: str):
    original = screen._rebuild_controller

    def rebuild(cl, c2, ctrl, level):
        if arm.is_reference:
            return original(cl, c2, ctrl, level)
        if not level.check_enabled:
            raise ValueError(f"level {level.name}: the study needs CHECK (L1 / L2)")
        config = arm.controller_config(
            screen.level_config(ctrl.config, level), rate_noise_std_rad_s(arm.name, level_name)
        )
        rebuilt = c2.C2Controller.from_params(cl.PARAMS, config)
        rebuilt.reset()
        return rebuilt

    return rebuild


def _install_lvl_slope(swaps: _SwappedAttributes, case: StudyCase) -> None:
    import s9_soil_closed_loop as sl

    roll, pitch = lvl_slope_deg(case)
    run_case = sl.run_case

    def run_case_with_slope(case_dict):
        return run_case({**case_dict, "pad": "B", "slope": (roll, pitch)})

    swaps.set(sl, "run_case", run_case_with_slope)
    swaps.set_item(screen.GROUP_INDEX, LVL_HARNESS, LVL_GROUP_INDEX)


def _peak_wset_MB() -> float | None:
    try:
        import psutil

        info = psutil.Process().memory_info()
        return round(getattr(info, "peak_wset", info.rss) / 2**20, 1)
    except (ImportError, OSError) as exc:  # memory record only
        print(f"peak working set not read: {exc!r}", file=sys.stderr)
        return None


def run_study_job(key: str) -> dict:
    """One study run (module docstring); never raises, an error ends up in the line."""
    t_wall = time.perf_counter()
    try:
        arm, level, seed_index, case = parse_study_key(key)
    except ValueError as exc:
        return {"key": key, "error": f"ValueError: {exc}"}
    swaps = _SwappedAttributes()
    _LAST_RUN[0] = None
    try:
        swaps.set(
            screen,
            "SensorAdapter",
            functools.partial(StudySensorAdapter, attitude_sensor=arm.sensor),
        )
        swaps.set(screen, "ActiveRun", StudyRun)
        swaps.set(screen, "_rebuild_controller", _arm_rebuild(arm, level))
        swaps.set(screen, "_place_worker", lambda: None)
        if case.harness == LVL_HARNESS:
            _install_lvl_slope(swaps, case)
        out = screen.run_job(r79_key(level, seed_index, case))
        run = _LAST_RUN[0]
        out = _study_line(out, key, arm, case, run)
    except Exception as exc:  # keep the batch going; the line carries the error
        import traceback

        out = {
            "key": key,
            "error": f"{type(exc).__name__}: {exc}",
            "trace": traceback.format_exc()[-3000:],
        }
    finally:
        swaps.restore()
        _LAST_RUN[0] = None
    out.update(
        key=key,
        arm=arm.name,
        level=level,
        seed_index=seed_index,
        case_id=case.case_id,
        group=case.group,
    )
    out["wall_s"] = round(time.perf_counter() - t_wall, 1)
    out["peak_wset_MB"] = _peak_wset_MB()
    return out


def _study_line(out: dict, key: str, arm: Arm, case: StudyCase, run) -> dict:
    out = {**out, "r79_key": out.get("key")}
    if case.harness == LVL_HARNESS:
        out["lvl_slope_deg"] = list(lvl_slope_deg(case))
    if "error" in out:
        return out
    if run is None or run.ctrl is None:
        return {**out, "error": "no study run captured"}
    base_tag = out.get("controller_tag")
    out["base_controller_tag"] = base_tag
    out["controller_tag"] = f"{base_tag}{TAG_INFIX}{arm.name}"
    out["controller"] = controller_record(run.ctrl)
    out["event_counts"] = event_counts(run.ctrl)
    out["probe_results"] = probe_results(run.ctrl)
    out["run_metrics"] = metrics.compute_run_metrics(run.run_log())
    return out


_CORE_COUNTER = None
_CORES: list[int] = []


def _init_worker(cores: list[int], counter) -> None:
    """Pin this worker to one core of the mask (round robin over the workers)."""
    with counter.get_lock():
        index = counter.value
        counter.value += 1
    if cores and sys.platform == "win32":
        _set_affinity(1 << cores[index % len(cores)])


def _set_affinity(mask: int) -> None:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    kernel32.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    if not kernel32.SetProcessAffinityMask(kernel32.GetCurrentProcess(), mask):
        raise OSError(f"SetProcessAffinityMask({mask:#x}) failed: {ctypes.get_last_error()}")


def mask_cores(mask: int) -> list[int]:
    return [bit for bit in range(mask.bit_length()) if mask >> bit & 1]


# --------------------------------------------------------------------------------------- records
def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_identity() -> dict:
    """HEAD and cleanliness; a failing git call is recorded as such, never as 'clean'."""
    try:
        head = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain"],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        return {"head": None, "is_clean": None, "git_error": repr(exc)}
    if not head:
        return {"head": None, "is_clean": None, "git_error": "empty HEAD"}
    return {"head": head, "is_clean": status.strip() == "", "dirty_paths": status.splitlines()[:50]}


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _write_atomic(path: Path, text: str) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def _record_names(out_dir: Path) -> tuple[Path, Path]:
    """Run record and sums of this start: the plain names, or ``resume<k>`` ones."""
    run_path, sums_path = out_dir / RUN_RECORD, out_dir / SUMS_RECORD
    k = 1
    while run_path.exists() or sums_path.exists():
        run_path = out_dir / RUN_RECORD.replace(".run.json", f".resume{k}.run.json")
        sums_path = out_dir / SUMS_RECORD.replace(".sha256", f".resume{k}.sha256")
        k += 1
    return run_path, sums_path


def result_path(out_dir: Path, arm: str, level: str) -> Path:
    return out_dir / f"{RESULT_PREFIX}_{arm}_{level}.jsonl"


def _done_keys(paths: list[Path]) -> set[str]:
    done = set()
    for path in paths:
        if path.exists():
            for text in path.read_text(encoding="utf-8").splitlines():
                if text.strip():
                    done.add(json.loads(text)["key"])
    return done


# --------------------------------------------------------------------------------------- commands
def _parse_list(text: str) -> list[str]:
    return [item for item in text.split(",") if item]


def _check_selection(arms: list[str], levels: list[str]) -> None:
    unknown = [a for a in arms if a not in ARMS] + [lv for lv in levels if lv not in ALLOWED_LEVELS]
    if unknown:
        raise ValueError(
            f"unknown arm / level: {unknown} (arms {list(ARMS)}, levels {list(ALLOWED_LEVELS)})"
        )


def read_keys_file(path: Path) -> list[str]:
    """Study keys of a key file (one per line, blank lines skipped), checked and unrepeated.

    Raises:
        ValueError: A line that is no study key, a repeated key or an empty file.
    """
    keys = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not keys:
        raise ValueError(f"{path}: no key")
    repeated = sorted(key for key, count in Counter(keys).items() if count > 1)
    if repeated:
        raise ValueError(f"{path}: repeated keys {repeated[:5]}")
    for key in keys:
        parse_study_key(key)
    return keys


def _selected_keys(args) -> list[str]:
    """``--keys-file`` as it is, or the arms x levels x seeds x set selection (and filter)."""
    keys_file = getattr(args, "keys_file", None)
    if keys_file:
        if args.filter:
            raise ValueError("--filter and --keys-file exclude each other")
        return read_keys_file(Path(keys_file))
    arms, levels = _parse_list(args.arms), _parse_list(args.levels)
    _check_selection(arms, levels)
    seeds = [int(s) for s in _parse_list(args.seeds)]
    return job_keys(arms, levels, seeds, args.set, _parse_list(args.filter or ""))


def _keys_file_record(keys_file: str | None) -> dict | None:
    if not keys_file:
        return None
    path = Path(keys_file)
    return {"path": str(path), "sha256": sha256_of(path), "n_keys": len(read_keys_file(path))}


def cmd_list(args) -> int:
    keys = _selected_keys(args)
    print("\n".join(keys))
    print(len(keys), "jobs")
    return 0


def cmd_run(args) -> int:
    keys = _selected_keys(args)
    if not keys:
        raise ValueError("no job selected")
    out_dir = Path(args.out_dir)
    paths = sorted(
        {result_path(out_dir, parse_study_key(k)[0].name, parse_study_key(k)[1]) for k in keys}
    )
    existing = [p.name for p in paths if p.exists()]
    if existing and not args.resume:
        raise FileExistsError(f"results already there (use --resume): {existing}")
    out_dir.mkdir(parents=True, exist_ok=True)
    os.environ["R79_V5_SETTING"] = args.v5_setting
    screen.normalise_r72_path()
    mask = int(args.affinity, 16) if args.affinity else 0
    if mask and sys.platform == "win32":
        _set_affinity(mask)
    done = _done_keys(paths)
    todo = [k for k in keys if k not in done]
    run_path, sums_path = _record_names(out_dir)
    record = {
        "script": str(SCRIPT_PATH.relative_to(ROOT)).replace("\\", "/"),
        "design": "06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md",
        "started_at": _now(),
        "argv": sys.argv,
        "interpreter": sys.executable,
        "git": git_identity(),
        "c2_py_sha256": sha256_of(C2_SOURCE),
        "r79_sensor_screen_sha256": sha256_of(R79_SOURCE),
        "study_script_sha256": sha256_of(SCRIPT_PATH),
        "sources_sha256": {
            str(p.relative_to(ROOT)).replace("\\", "/"): sha256_of(p) for p in EXTRA_SOURCES
        },
        "pool": args.pool,
        "affinity": args.affinity,
        "workers": args.workers,
        "env": {
            name: os.environ.get(name)
            for name in (
                "R79_V5_SETTING",
                "R72_PATH",
                "OMP_NUM_THREADS",
                "MKL_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "NUMBA_NUM_THREADS",
                "MKL_THREADING_LAYER",
            )
        },
        "n_jobs": len(keys),
        "n_done_before": len(done),
        "n_to_run": len(todo),
        "planned_keys": keys,
        "keys_file": _keys_file_record(getattr(args, "keys_file", None)),
    }
    _write_atomic(run_path, json.dumps(record, indent=1))
    errors = _run_pool(todo, out_dir, args, mask)
    record.update(ended_at=_now(), n_errors_this_start=errors)
    _write_atomic(run_path, json.dumps(record, indent=1))
    sums = "".join(f"{sha256_of(p)}  {p.name}\n" for p in paths if p.exists())
    sums_path.write_text(sums, encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "error_lines" if errors else "done",
                "runs": len(todo),
                "errors": errors,
                "out_dir": str(out_dir),
            }
        )
    )
    return 1 if errors else 0


def _run_pool(todo: list[str], out_dir: Path, args, mask: int) -> int:
    progress = {
        "stage": "run",
        "done": 0,
        "total": len(todo),
        "unit": "run",
        "started_at": _now(),
        "updated_at": _now(),
    }
    _write_atomic(out_dir / PROGRESS_FILE, json.dumps(progress))
    if not todo:
        return 0
    errors = 0
    counter = Value("i", 0)
    workers = max(1, min(args.workers, len(todo)))
    handles: dict[Path, object] = {}
    try:
        with Pool(workers, initializer=_init_worker, initargs=(mask_cores(mask), counter)) as pool:
            for line in pool.imap_unordered(run_study_job, todo, chunksize=1):
                path = result_path(out_dir, line["arm"], line["level"])
                if path not in handles:
                    handles[path] = path.open("a", encoding="utf-8")
                handles[path].write(json.dumps(line, default=float) + "\n")
                handles[path].flush()
                errors += "error" in line
                progress.update(done=progress["done"] + 1, updated_at=_now())
                _write_atomic(out_dir / PROGRESS_FILE, json.dumps(progress))
                status = "ERROR " + line["error"] if "error" in line else f"wall {line['wall_s']}"
                print(f"[{progress['done']}/{len(todo)}] {line['key']} {status}", flush=True)
    finally:
        for handle in handles.values():
            handle.close()
    return errors


def cmd_compare_h0(args) -> int:
    """H0: every R0 study line against the r79 line of the same key (``commands_sha256``)."""
    r79 = json.loads(Path(args.r79).read_text(encoding="utf-8"))["results"]
    r79_hash = {row["key"]: row.get(screen.COMMANDS_SHA256_KEY) for row in r79}
    study = []
    for path in sorted(Path(args.study_dir).glob(f"{RESULT_PREFIX}_R0_*.jsonl")):
        study += [json.loads(t) for t in path.read_text(encoding="utf-8").splitlines() if t.strip()]
    rows, missing = [], sorted(set(r79_hash) - {line.get("r79_key") for line in study})
    for line in study:
        expected = r79_hash.get(line.get("r79_key"))
        actual = line.get(screen.COMMANDS_SHA256_KEY)
        rows.append(
            {
                "key": line["key"],
                "r79_key": line.get("r79_key"),
                "r79": expected,
                "study": actual,
                "is_equal": expected is not None and expected == actual,
            }
        )
    matched = sum(row["is_equal"] for row in rows)
    status = "equal" if rows and matched == len(rows) and not missing else "not_equal"
    report = {
        "status": status,
        "pairs": len(rows),
        "equal": matched,
        "not_equal": len(rows) - matched,
        "missing_study_lines": missing,
        "r79_file": str(args.r79),
        "r79_sha256": sha256_of(Path(args.r79)),
        "study_dir": str(args.study_dir),
        "rows": rows,
    }
    out = Path(args.out)
    if out.exists():
        raise FileExistsError(f"{out} already there")
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(json.dumps({"status": status, "pairs": len(rows), "equal": matched, "out": str(out)}))
    return 0 if status == "equal" else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="IMU attitude-only study (design 6.3)")
    parser.add_argument("root", help="project root (also sys.argv[1] for the r72 harness)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("list", "run"):
        command = sub.add_parser(name)
        command.add_argument("--arms", default="R0")
        command.add_argument("--levels", default="L1")
        command.add_argument("--seeds", default="0")
        command.add_argument(
            "--keys-file",
            default=None,
            help="fixed study key list (one per line); replaces --arms/--levels/--seeds/--set",
        )
        command.add_argument("--set", default=STUDY_SET)
        command.add_argument("--filter", default=None, help="comma list; any substring keeps")
        if name == "run":
            command.add_argument("--out-dir", required=True)
            command.add_argument("--workers", type=int, default=12)
            command.add_argument("--affinity", default="0x0FFF0000")
            command.add_argument("--pool", default="E", choices=("E", "P"))
            command.add_argument("--resume", action="store_true")
            command.add_argument("--v5-setting", default=DEFAULT_V5_SETTING)
    compare = sub.add_parser("compare-h0")
    compare.add_argument("--r79", required=True)
    compare.add_argument("--study-dir", required=True)
    compare.add_argument("--out", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if Path(args.root).resolve() != ROOT:
        print(f"root {args.root} is not this script's project {ROOT}", file=sys.stderr)
        return 2
    commands = {"list": cmd_list, "run": cmd_run, "compare-h0": cmd_compare_h0}
    try:
        return commands[args.command](args)
    except (ValueError, KeyError, FileExistsError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"input error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # a tool error must not read as 'a run failed' (exit 1)
        print(f"tool error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
