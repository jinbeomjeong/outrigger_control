"""IMU attitude-only study: run metrics M1 .. M8, pair table, summary and figures.

Design: ``06_analysis/02_control/imu_attitude_only/imu_attitude_only_design.md`` 5 and 6.4
(control-expert 2026-11-22; an exploratory comparison, the categories are not an adoption rule).

Two parts:

* :func:`compute_run_metrics` turns the 10 Hz log of one run (:class:`RunLog`, filled by the
  study runner ``imu_attitude_study.py`` in its worker) into the M1 .. M8 values of design 5;
  the runner stores them in every result line (``run_metrics``), so the lines stay small.
* ``report`` reads the result lines of a study folder and writes
  ``imuatt_metrics_runs.json`` (every run), ``imuatt_pairs.csv`` (pair rows against R0 with the
  category), ``imuatt_summary.json`` (arm x level x case group) and PNG figures; with
  ``--compare ARM,REFERENCE`` also ``imuatt_pairs_<ARM>_vs_<REFERENCE>.csv``.

The plan is the planned keys of every ``imuatt_run*.run.json`` start in the study folder
(``planned_keys``; a start recorded before that key is re-listed with the study script's
``list`` command from its recorded options, and the count must equal its ``n_jobs``). A planned
run without a result line is missing; a summary cell with no planned run is "계획 밖" (out of
plan, not a gap); a planned cell without a pair is "판정 불가".

Truth is the harness plant state (``plant.attitude()``, true leg forces), never a sensor value.
A row of the log holds the plant state at a controller measurement and the controller state
after the previous update (the phase in effect over the period that ends there), as the
r79 truth log.

Readings of design 5 this module fixes (where the design leaves a choice):

* phase times are the first row in that phase (10 Hz rows, the same rule for every arm);
* M4 truth at the probe start is the row nearest ``t_move_start_s``; the abstain rate counts
  ``is_attitude_rippled`` over the probed legs and is None with the cue off; re-grounds are the
  rows where a re-ground starts; every probed leg keeps its Q1 ripple ratio, Q1b drift ratio and
  abstain cause (``Q1``, ``Q1b``, ``Q1+Q1b``, ``none``; revision 1, every arm, the cue off
  included: the ratios are computed there too);
* M7 command reversals: per leg, the sign changes of the attitude part above ``0.02 v_max`` in
  the 10 s before the first DONE, the largest leg reported; completion crossings: edges of the
  0.03 deg band from first DONE - 10 s to first READY + 30 s;
* pair categories: worse if any of M1 > +0.02 deg, M2 > +3 s and > +10 %, M3 < -2 kN, a risky
  misjudgement where R0 had none, or more M5 + M6 events (FAULT events, FAULT_REGROUND and IDLE
  entries, no READY, head faults, rod fallbacks); better on the mirrored conditions; worse wins;
* M6 exposure ``M6_head_steps_over_100bar``: leg-periods whose delivered head reading changed by
  more than 100 bar from the previous 10 Hz row (None for lines run before it was logged).

Usage (repo root, the study's interpreter: the plan check may call the study script):
  python -I -B 04_scripts/03_control/s8/imu_attitude_metrics.py report <study folder>
      [--out-dir <folder>] [--compare ARM,REFERENCE ...]
      (default out: the study folder; existing outputs are refused)

Exit codes: 0 written, every planned run present and every planned cell paired; 1 written with
a gap (a missing planned run, an error line or a planned cell without a pair, listed in
``imuatt_summary.json``); 2 input error (no result line or run record, an output already
there); 3 tool error (unexpected exception, e.g. the re-listing failed).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

# --- metric constants (design 5, all ASSUMPTION unless noted) -------------------------------
TRUTH_GROUNDED_FORCE_N = 1e3
"""M4: a leg is grounded at the probe start when its true force exceeds 1 kN."""
M1_WINDOW_S = 5.0
"""M1 / M3: window after the first READY."""
MOUNT_ALLOWANCE_DEG = 0.02
"""M1: the +-0.2 deg check adds the mounting budget."""
ACCURACY_LIMIT_DEG = 0.2
M3_MARGIN_N = 5e3
"""M3: second count level ``F_min + 5 kN``."""
M7_DONE_WINDOW_S = 10.0
"""M7: window before the first DONE for the command sign reversals."""
M7_COMMAND_FRACTION = 0.02
"""M7: attitude command parts below ``0.02 v_max`` are left out of the reversal count."""
M7_RELEVEL_WINDOW_S = 30.0
COMPLETION_BAND_DEG = 0.03
"""M7: completion dead band (CLAUDE.md, 0.03 deg)."""
TIME_SLACK_S = 1e-9
HEAD_STEP_EXPOSURE_PA = 100e5
"""M6 exposure: a head reading that changes more than 100 bar in one control period (the
D1'' step class of spec 218.2 / 218.4; results 3.4)."""

# --- comparison categories (design 5, ASSUMPTION, exploratory) ------------------------------
WORSE_M1_DEG = 0.02
WORSE_M2_FRACTION = 0.10
WORSE_M2_S = 3.0
WORSE_M3_KN = 2.0
CATEGORY_WORSE = "worse"
CATEGORY_BETTER = "better"
CATEGORY_EQUAL = "equal"
NOT_JUDGEABLE = "판정 불가"
REFERENCE_ARM = "R0"
CASE_GROUPS = ("g6core", "g8", "ref", "lvl")
SUPPORT_EVENT_PREFIXES = (
    "WARN_SUPPORT_CHANGED",
    "WARN_SUPPORT_CHANGE_REPEAT",
    "INFO_SUPPORT_TRIGGER_BEFORE_REFRESH",
)
"""M8: GE2 support-change events (R6-G)."""
RELEVEL_FROM_PHASES = ("ready", "done", "probe")
PROBE_RECORD_KEYS = (
    "leg",
    "t_move_start_s",
    "is_grounded",
    "attitude_response_ratio",
    "attitude_ripple_ratio",
    "attitude_drift_ratio",
    "abstain_cause",
)
"""M4 per probed leg (design revision 1 item 8): the Q1 / Q1b ratios and the abstain cause."""

OUT_OF_PLAN = "계획 밖"
"""A summary cell whose arm has no planned run at that level and case group."""
GROUP_OF_HARNESS = {"g6": "g6core", "g8": "g8", "ref": "ref", "lvl": "lvl"}
RUN_RECORD_GLOB = "imuatt_run*.run.json"
PLAN_OPTIONS = ("--arms", "--levels", "--seeds", "--set", "--filter", "--keys-file")
"""Selection options of a recorded ``run`` command (rebuilding the plan of an older start)."""
PLAN_LIST_TIMEOUT_S = 300
PAIR_COLUMNS = [
    "arm",
    "reference",
    "level",
    "seed_index",
    "case_id",
    "group",
    "d_M1_deg",
    "d_M2_s",
    "d_M3_kN",
    "risky_misjudged",
    "d_events",
    "category",
    "reasons",
]
RUNS_FILE = "imuatt_metrics_runs.json"
PAIRS_FILE = "imuatt_pairs.csv"
SUMMARY_FILE = "imuatt_summary.json"
FIGURE_FILES = ("imuatt_m1_deg.png", "imuatt_m2_s.png", "imuatt_m3_kN.png", "imuatt_m4.png")
RESULT_GLOB = "imuatt_*_*.jsonl"


@dataclass
class RunLog:
    """10 Hz log of one run (see the module docstring for the row meaning); SI units.

    Attributes:
        t_s: Row times (n,).
        phase: Controller phase in effect (n,).
        roll_rad, pitch_rad: True deck attitude (n,).
        force_N: True leg force at the row (n, 4).
        force_min_N: 1 ms minimum of the true leg force over the period (n, 4).
        geometry_valid: GE1' gate open (n,).
        completion_deviation_rad: Completion-filter deviation from the target (n,).
        attitude_command_m_s: Attitude part of the leg command (n, 4); NaN when not computed.
        regrounding: A probe re-grounding is active (n,).
        target_rad: Final (roll, pitch) target of the run.
        F_min_N: Controller ``F_min``.
        max_speed_m_s: ``v_max``.
        period_s: Control period.
        events: ``(t_s, name)`` of every controller event.
        probe_results: One dict per probed leg (``leg``, ``t_move_start_s``, ``is_grounded``,
            ``is_skipped``, ``is_attitude_rippled``, ``attitude_response_ratio``).
        probe_round_count: Probe rounds of the run.
        is_attitude_cue_on: The probe attitude cue is used (for the abstain rate).
        gyro_bias_outcome: B1' outcome (``GyroBiasOutcome`` value) or None.
        diff_sink_meta: Controller meta ``diff_sink``.
        loc_revoke_meta: Controller meta ``loc_revoke``.
        head_pressure_Pa: Delivered head pressure per leg (n, 4), the reading the D1 rule sees;
            ``None`` for runs logged before it was recorded (M6 exposure then None).
    """

    t_s: np.ndarray
    phase: np.ndarray
    roll_rad: np.ndarray
    pitch_rad: np.ndarray
    force_N: np.ndarray
    force_min_N: np.ndarray
    geometry_valid: np.ndarray
    completion_deviation_rad: np.ndarray
    attitude_command_m_s: np.ndarray
    regrounding: np.ndarray
    target_rad: tuple[float, float]
    F_min_N: float
    max_speed_m_s: float
    period_s: float
    events: list[tuple[float, str]] = field(default_factory=list)
    probe_results: list[dict[str, Any]] = field(default_factory=list)
    probe_round_count: int = 0
    is_attitude_cue_on: bool = True
    gyro_bias_outcome: str | None = None
    diff_sink_meta: dict[str, Any] = field(default_factory=dict)
    loc_revoke_meta: dict[str, Any] = field(default_factory=dict)
    head_pressure_Pa: np.ndarray | None = None


# --- helpers ------------------------------------------------------------------------------
def _first_time(log: RunLog, phase: str) -> float | None:
    rows = np.flatnonzero(log.phase == phase)
    return float(log.t_s[rows[0]]) if rows.size else None


def _transitions(log: RunLog) -> list[tuple[float, str, str]]:
    """(t, from, to) of every phase change between consecutive rows."""
    changes = []
    for i in range(1, len(log.phase)):
        if log.phase[i] != log.phase[i - 1]:
            changes.append((float(log.t_s[i]), str(log.phase[i - 1]), str(log.phase[i])))
    return changes


def _window(log: RunLog, start_s: float, end_s: float) -> np.ndarray:
    return (log.t_s >= start_s - TIME_SLACK_S) & (log.t_s <= end_s + TIME_SLACK_S)


def _event_prefix_count(events: Iterable[tuple[float, str]], prefix: str) -> int:
    return sum(1 for _, name in events if name.split(":")[0] == prefix)


def _nearest_row(log: RunLog, t_s: float) -> int:
    return int(np.argmin(np.abs(log.t_s - t_s)))


def _round_or_none(value: float | None, digits: int) -> float | None:
    if value is None or not math.isfinite(value):
        return None
    return round(float(value), digits)


def _sign_reversals(values: np.ndarray, threshold: float) -> int:
    """Sign changes of the values above ``threshold`` in magnitude (small ones skipped)."""
    signs = [math.copysign(1.0, v) for v in values if math.isfinite(v) and abs(v) > threshold]
    return sum(
        1 for previous, current in zip(signs, signs[1:], strict=False) if current != previous
    )


def _band_crossings(deviation_deg: np.ndarray, band_deg: float) -> int:
    """Times the deviation crosses the band edge (either direction)."""
    above = deviation_deg > band_deg
    return int(np.sum(above[1:] != above[:-1])) if above.size > 1 else 0


# --- M1 .. M8 --------------------------------------------------------------------------------
def _m1_m2(log: RunLog) -> dict[str, Any]:
    t_ready = _first_time(log, "ready")
    t_touch = _first_time(log, "touch")
    not_check = np.flatnonzero((log.phase != "check") & (log.phase != "none"))
    check_s = float(log.t_s[not_check[0]] - log.t_s[0]) if not_check.size else None
    out: dict[str, Any] = {
        "t_ready_s": t_ready,
        "t_touch_start_s": t_touch,
        "check_duration_s": _round_or_none(check_s, 3),
        "gyro_bias_outcome": log.gyro_bias_outcome,
    }
    if t_ready is None:
        out.update(M1_deg=None, M1_within_0p2=None, M2_s=None)
        return out
    window = _window(log, t_ready, t_ready + M1_WINDOW_S)
    roll_t, pitch_t = log.target_rad
    error = np.maximum(
        np.abs(log.roll_rad[window] - roll_t), np.abs(log.pitch_rad[window] - pitch_t)
    )
    m1_deg = math.degrees(float(error.max()))
    out["M1_deg"] = round(m1_deg, 5)
    out["M1_within_0p2"] = m1_deg + MOUNT_ALLOWANCE_DEG <= ACCURACY_LIMIT_DEG
    out["M2_s"] = None if t_touch is None else round(t_ready - t_touch, 3)
    return out


def _m3(log: RunLog) -> dict[str, Any]:
    t_level = _first_time(log, "level")
    if t_level is None:
        return {
            "M3_kN": None,
            "M3_over_F_min": None,
            "M3_below_F_min": None,
            "M3_below_F_min_plus_5kN": None,
        }
    t_ready = _first_time(log, "ready")
    end_s = float(log.t_s[-1]) if t_ready is None else t_ready + M1_WINDOW_S
    forces = log.force_min_N[_window(log, t_level, end_s)]
    lowest_N = float(forces.min())
    return {
        "M3_kN": round(lowest_N / 1e3, 4),
        "M3_over_F_min": round(lowest_N / log.F_min_N, 4),
        "M3_below_F_min": int(np.sum(forces < log.F_min_N)),
        "M3_below_F_min_plus_5kN": int(np.sum(forces < log.F_min_N + M3_MARGIN_N)),
    }


def _probe_attitude_change_deg(log: RunLog) -> float | None:
    """Largest true roll / pitch change inside a PROBE stretch, from its first row (D4)."""
    largest = None
    in_probe = log.phase == "probe"
    start = None
    for i, is_probe in enumerate(in_probe):
        if is_probe and start is None:
            start = i
        if is_probe:
            change = max(
                abs(log.roll_rad[i] - log.roll_rad[start]),
                abs(log.pitch_rad[i] - log.pitch_rad[start]),
            )
            largest = change if largest is None else max(largest, change)
        else:
            start = None
    return None if largest is None else round(math.degrees(largest), 5)


def _m4(log: RunLog) -> dict[str, Any]:
    probed = [r for r in log.probe_results if not r.get("is_skipped")]
    risky = safe = 0
    for result in probed:
        row = _nearest_row(log, float(result["t_move_start_s"]))
        is_truly_grounded = log.force_N[row, int(result["leg"])] > TRUTH_GROUNDED_FORCE_N
        if result["is_grounded"] and not is_truly_grounded:
            risky += 1
        if is_truly_grounded and not result["is_grounded"]:
            safe += 1
    abstain_rate = None
    if log.is_attitude_cue_on and probed:
        abstain_rate = round(
            sum(bool(r.get("is_attitude_rippled")) for r in probed) / len(probed), 4
        )
    regrounds = int(np.sum(log.regrounding[1:] & ~log.regrounding[:-1])) + int(
        bool(log.regrounding[:1].any())
    )
    causes = Counter(str(r.get("abstain_cause", "none")) for r in probed)
    return {
        "M4_abstain_causes": dict(sorted(causes.items())),
        "M4_probes": [{key: r.get(key) for key in PROBE_RECORD_KEYS} for r in probed],
        "M4_rounds": log.probe_round_count,
        "M4_probe_time_s": round(float(np.sum(log.phase == "probe")) * log.period_s, 2),
        "M4_probed_legs": len(probed),
        "M4_risky_misjudged": risky,
        "M4_safe_misjudged": safe,
        "M4_attitude_abstain_rate": abstain_rate,
        "M4_probe_unresolved": _event_prefix_count(log.events, "probe_unresolved"),
        "M4_regrounds": regrounds,
        "M4_probe_attitude_change_deg": _probe_attitude_change_deg(log),
    }


def _m5_m6(log: RunLog, transitions: Sequence[tuple[float, str, str]]) -> dict[str, Any]:
    names = [name for _, name in log.events]
    step_reasons = Counter(
        name.rsplit(":", 1)[-1] for name in names if name.startswith("INFO_PRESSURE_STEP:")
    )
    return {
        "M5_fault_events": sum(1 for n in names if n.startswith("FAULT")),
        "M5_fault_reground_entries": sum(1 for _, _, to in transitions if to == "fault_reground"),
        "M5_soil_stops": sum(1 for n in names if n == "FAULT_LIFT_STROKE_LIMIT:soil"),
        "M5_idle_entries": sum(1 for _, _, to in transitions if to == "idle"),
        "M5_no_ready": _first_time(log, "ready") is None,
        "M5_final_phase": str(log.phase[-1]) if len(log.phase) else None,
        "M6_head_faults": _event_prefix_count(log.events, "INFO_HEAD_PRESSURE_FAULT_REASON"),
        "M6_fallback_starts": _event_prefix_count(log.events, "WARN_ROD_PRESSURE_FALLBACK"),
        "M6_d1_step_reasons": dict(sorted(step_reasons.items())),
        "M6_imu_input_missing": _event_prefix_count(log.events, "WARN_D1_IMU_INPUT_MISSING"),
        "M6_head_steps_over_100bar": _head_step_exposure(log.head_pressure_Pa),
    }


def _head_step_exposure(head_pressure_Pa: np.ndarray | None) -> int | None:
    """Leg-periods whose delivered head reading changed by more than 100 bar from the previous
    row (either sign; NaN readings are not counted); None without the record."""
    if head_pressure_Pa is None:
        return None
    readings = np.asarray(head_pressure_Pa, dtype=float)
    if len(readings) < 2:
        return 0
    with np.errstate(invalid="ignore"):
        steps = np.abs(np.diff(readings, axis=0))
    return int(np.sum(np.nan_to_num(steps, nan=0.0) > HEAD_STEP_EXPOSURE_PA))


def _m7(log: RunLog, transitions: Sequence[tuple[float, str, str]]) -> dict[str, Any]:
    t_done = _first_time(log, "done")
    t_ready = _first_time(log, "ready")
    out: dict[str, Any] = {
        "M7_command_reversals": None,
        "M7_done_to_level": None,
        "M7_relevels_30s": None,
        "M7_completion_crossings": None,
    }
    if t_done is not None:
        before = (log.t_s >= t_done - M7_DONE_WINDOW_S - TIME_SLACK_S) & (log.t_s < t_done)
        threshold = M7_COMMAND_FRACTION * log.max_speed_m_s
        commands = log.attitude_command_m_s[before]
        out["M7_command_reversals"] = max(
            (_sign_reversals(commands[:, leg], threshold) for leg in range(commands.shape[1])),
            default=0,
        )
        out["M7_done_to_level"] = sum(
            1 for t, start, to in transitions if t >= t_done and start == "done" and to == "level"
        )
        end_s = float(log.t_s[-1]) if t_ready is None else t_ready + M7_RELEVEL_WINDOW_S
        band = _window(log, t_done - M7_DONE_WINDOW_S, end_s)
        deviation_deg = np.degrees(log.completion_deviation_rad[band])
        out["M7_completion_crossings"] = _band_crossings(deviation_deg, COMPLETION_BAND_DEG)
    if t_ready is not None:
        out["M7_relevels_30s"] = sum(
            1
            for t, start, to in transitions
            if t_ready < t <= t_ready + M7_RELEVEL_WINDOW_S + TIME_SLACK_S
            and start in RELEVEL_FROM_PHASES
            and to == "level"
        )
    return out


def _m8(log: RunLog) -> dict[str, Any]:
    ready = log.phase == "ready"
    holds = [e for e in log.diff_sink_meta.get("events") or [] if "axis" in e]
    return {
        "M8_gate_open_fraction_ready": (
            round(float(np.mean(log.geometry_valid[ready])), 4) if ready.any() else None
        ),
        "M8_support_events": sum(
            _event_prefix_count(log.events, p) for p in SUPPORT_EVENT_PREFIXES
        ),
        "M8_dsb75_holds": len(holds),
        "M8_dsb75_active_s": log.diff_sink_meta.get("active_s"),
        "M8_loc": _event_prefix_count(log.events, "crawler_liftoff_confirmed"),
        "M8_loc_revokes": log.loc_revoke_meta.get("revokes"),
    }


def compute_run_metrics(log: RunLog) -> dict[str, Any]:
    """M1 .. M8 of design 5 for one run (None where the run gives no value).

    Raises:
        ValueError: An empty log or arrays of different lengths.
    """
    row_count = len(log.t_s)
    if row_count == 0:
        raise ValueError("empty run log")
    for name in (
        "phase",
        "roll_rad",
        "pitch_rad",
        "force_N",
        "force_min_N",
        "geometry_valid",
        "completion_deviation_rad",
        "attitude_command_m_s",
        "regrounding",
    ):
        if len(getattr(log, name)) != row_count:
            raise ValueError(f"run log: {name} has {len(getattr(log, name))} rows, t_s {row_count}")
    if log.head_pressure_Pa is not None and len(log.head_pressure_Pa) != row_count:
        raise ValueError(f"run log: head_pressure_Pa has {len(log.head_pressure_Pa)} rows")
    transitions = _transitions(log)
    return {
        "rows": row_count,
        **_m1_m2(log),
        **_m3(log),
        **_m4(log),
        **_m5_m6(log, transitions),
        **_m7(log, transitions),
        **_m8(log),
    }


# --- pairs and categories ------------------------------------------------------------------
def _event_total(metrics: dict[str, Any]) -> int:
    """M5 + M6 new-event count of a run (no READY counts as one)."""
    return (
        int(metrics["M5_fault_events"])
        + int(metrics["M5_fault_reground_entries"])
        + int(metrics["M5_idle_entries"])
        + int(bool(metrics["M5_no_ready"]))
        + int(metrics["M6_head_faults"])
        + int(metrics["M6_fallback_starts"])
    )


def _difference(arm: dict[str, Any], reference: dict[str, Any], key: str) -> float | None:
    if arm.get(key) is None or reference.get(key) is None:
        return None
    return float(arm[key]) - float(reference[key])


def classify_pair(arm: dict[str, Any], reference: dict[str, Any]) -> tuple[str, list[str]]:
    """Category of one pair and the reasons (design 5 rules; worse wins over better)."""
    worse, better = [], []
    d_m1 = _difference(arm, reference, "M1_deg")
    if d_m1 is not None:
        if d_m1 > WORSE_M1_DEG:
            worse.append("M1")
        elif d_m1 < -WORSE_M1_DEG:
            better.append("M1")
    d_m2 = _difference(arm, reference, "M2_s")
    if d_m2 is not None and reference["M2_s"] > 0.0:
        fraction = d_m2 / reference["M2_s"]
        if d_m2 > WORSE_M2_S and fraction > WORSE_M2_FRACTION:
            worse.append("M2")
        elif d_m2 < -WORSE_M2_S and fraction < -WORSE_M2_FRACTION:
            better.append("M2")
    d_m3 = _difference(arm, reference, "M3_kN")
    if d_m3 is not None:
        if d_m3 < -WORSE_M3_KN:
            worse.append("M3")
        elif d_m3 > WORSE_M3_KN:
            better.append("M3")
    if arm["M4_risky_misjudged"] > 0 and reference["M4_risky_misjudged"] == 0:
        worse.append("M4")
    elif arm["M4_risky_misjudged"] == 0 and reference["M4_risky_misjudged"] > 0:
        better.append("M4")
    events_arm, events_reference = _event_total(arm), _event_total(reference)
    if events_arm > events_reference:
        worse.append("M5M6")
    elif events_arm < events_reference:
        better.append("M5M6")
    if worse:
        return CATEGORY_WORSE, worse
    if better:
        return CATEGORY_BETTER, better
    return CATEGORY_EQUAL, []


# --- report ------------------------------------------------------------------------------
def read_lines(folder: Path) -> list[dict[str, Any]]:
    """Every result line of a study folder."""
    lines = []
    for path in sorted(folder.glob(RESULT_GLOB)):
        for text in path.read_text(encoding="utf-8").splitlines():
            if text.strip():
                lines.append(json.loads(text))
    return lines


def _pair_id(line: dict[str, Any]) -> tuple[str, int, str]:
    return line["level"], int(line["seed_index"]), line["case_id"]


PlannedRun = tuple[str, str, int, str]
"""(arm, level, seed index, case id) of one planned run."""


def planned_run_of_key(key: str) -> PlannedRun:
    """``<arm>#<level>|s<k>|<harness>|<index>|<inner>`` -> (arm, level, seed, case id).

    Raises:
        ValueError: Not a study key.
    """
    arm, separator, plain = key.partition("#")
    parts = plain.split("|", 4)
    if not separator or len(parts) != 5 or not parts[1].startswith("s"):
        raise ValueError(f"not a study key: {key!r}")
    level, seed_tag, harness, _, inner = parts
    return arm, level, int(seed_tag[1:]), f"{harness}|{inner}"


def _relisted_keys(record: dict[str, Any], record_name: str) -> list[str]:
    """Keys of a run start recorded before ``planned_keys``: its selection options given to the
    study script's ``list`` command again (the count must equal the recorded ``n_jobs``)."""
    argv = list(record["argv"])
    script, root = argv[0], argv[1]
    options = argv[argv.index("run") + 1 :]
    selection = []
    for index, token in enumerate(options):
        if token in PLAN_OPTIONS and index + 1 < len(options):
            selection += [token, options[index + 1]]
    done = subprocess.run(
        [sys.executable, "-I", "-B", script, root, "list", *selection],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=PLAN_LIST_TIMEOUT_S,
    )
    if done.returncode != 0:
        raise RuntimeError(f"{record_name}: list failed: {done.stderr[-500:]}")
    keys = [line for line in done.stdout.splitlines()[:-1] if line.strip()]
    if len(keys) != int(record["n_jobs"]):
        raise ValueError(
            f"{record_name}: relisted {len(keys)} keys, recorded n_jobs {record['n_jobs']}"
        )
    return keys


def read_plan(study_dir: Path) -> tuple[set[PlannedRun], list[dict[str, Any]]]:
    """Planned runs of every run start in the folder and where each start's plan came from.

    Raises:
        ValueError: No run record, or a plan that cannot be rebuilt.
    """
    planned: set[PlannedRun] = set()
    sources = []
    for path in sorted(study_dir.glob(RUN_RECORD_GLOB)):
        record = json.loads(path.read_text(encoding="utf-8"))
        if "planned_keys" in record:
            keys, source = record["planned_keys"], "planned_keys"
        else:
            keys, source = _relisted_keys(record, path.name), "relisted from argv"
        planned |= {planned_run_of_key(key) for key in keys}
        sources.append(
            {
                "record": path.name,
                "source": source,
                "keys": len(keys),
                "keys_file": record.get("keys_file"),
            }
        )
    if not sources:
        raise ValueError(f"no {RUN_RECORD_GLOB} in {study_dir}: no plan to check against")
    return planned, sources


def plan_check(lines: list[dict[str, Any]], planned: set[PlannedRun]) -> dict[str, Any]:
    """Missing planned runs per arm, runs outside the plan, and error lines."""
    present = {
        (line["arm"], *_pair_id(line))
        for line in lines
        if "error" not in line and line.get("run_metrics")
    }
    missing: dict[str, list[str]] = {}
    for arm, level, seed, case_id in sorted(planned - present):
        missing.setdefault(arm, []).append(f"{level}|{seed}|{case_id}")
    unplanned = sorted("|".join(map(str, run)) for run in present - planned)
    return {
        "missing_keys": missing,
        "unplanned_runs": unplanned,
        "error_keys": [line["key"] for line in lines if "error" in line],
    }


def group_of_case(case_id: str) -> str:
    harness = case_id.split("|", 1)[0]
    return GROUP_OF_HARNESS.get(harness, harness)


def build_pairs(
    lines: list[dict[str, Any]],
    reference_arm: str = REFERENCE_ARM,
    arms: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    """Pair rows of every arm (or of ``arms``) against ``reference_arm``."""
    usable = [line for line in lines if "error" not in line and line.get("run_metrics")]
    by_arm: dict[str, dict[tuple, dict]] = {}
    for line in usable:
        by_arm.setdefault(line["arm"], {})[_pair_id(line)] = line
    reference = by_arm.get(reference_arm, {})
    rows = []
    for arm, runs in sorted(by_arm.items()):
        if arm == reference_arm or (arms is not None and arm not in arms):
            continue
        for pair_id, line in sorted(runs.items()):
            ref_line = reference.get(pair_id)
            if ref_line is None:
                continue
            arm_m, ref_m = line["run_metrics"], ref_line["run_metrics"]
            category, reasons = classify_pair(arm_m, ref_m)
            rows.append(
                {
                    "arm": arm,
                    "reference": reference_arm,
                    "level": pair_id[0],
                    "seed_index": pair_id[1],
                    "case_id": pair_id[2],
                    "group": line["group"],
                    "d_M1_deg": _difference(arm_m, ref_m, "M1_deg"),
                    "d_M2_s": _difference(arm_m, ref_m, "M2_s"),
                    "d_M3_kN": _difference(arm_m, ref_m, "M3_kN"),
                    "risky_misjudged": arm_m["M4_risky_misjudged"],
                    "d_events": _event_total(arm_m) - _event_total(ref_m),
                    "category": category,
                    "reasons": "+".join(reasons),
                }
            )
    return rows


def _distribution(values: list[float]) -> dict[str, Any]:
    finite = [v for v in values if v is not None and math.isfinite(v)]
    if not finite:
        return {"n": 0, "median": NOT_JUDGEABLE, "max": NOT_JUDGEABLE}
    return {"n": len(finite), "median": float(np.median(finite)), "max": float(np.max(finite))}


def summarise(
    rows: list[dict[str, Any]],
    arms: Sequence[str],
    levels: Sequence[str],
    planned: set[PlannedRun] | None = None,
    reference_arm: str = REFERENCE_ARM,
) -> dict:
    """Arm x level x case group: category counts and difference distributions.

    A cell with no planned run of the arm is :data:`OUT_OF_PLAN`; a planned cell without a
    pair is :data:`NOT_JUDGEABLE` (``planned`` None: every cell counts as planned).
    """
    summary: dict[str, Any] = {}
    for arm in arms:
        if arm == reference_arm:
            continue
        for level in levels:
            for group in (*CASE_GROUPS, "all"):
                key = f"{arm}|{level}|{group}"
                planned_runs = None
                if planned is not None:
                    planned_runs = sum(
                        1
                        for p_arm, p_level, _, case_id in planned
                        if p_arm == arm
                        and p_level == level
                        and (group == "all" or group_of_case(case_id) == group)
                    )
                    if planned_runs == 0:
                        summary[key] = OUT_OF_PLAN
                        continue
                cell = [
                    r
                    for r in rows
                    if r["arm"] == arm
                    and r["level"] == level
                    and (group == "all" or r["group"] == group)
                ]
                if not cell:
                    summary[key] = NOT_JUDGEABLE
                    continue
                counts = Counter(r["category"] for r in cell)
                summary[key] = {
                    "planned_runs": planned_runs,
                    "pairs": len(cell),
                    **{
                        c: counts.get(c, 0)
                        for c in (CATEGORY_WORSE, CATEGORY_BETTER, CATEGORY_EQUAL)
                    },
                    "d_M1_deg": _distribution([r["d_M1_deg"] for r in cell]),
                    "d_M2_s": _distribution([r["d_M2_s"] for r in cell]),
                    "d_M3_kN": _distribution([r["d_M3_kN"] for r in cell]),
                    "risky_misjudged": sum(r["risky_misjudged"] for r in cell),
                }
    return summary


def _figures(lines: list[dict[str, Any]], out_dir: Path) -> list[str]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    usable = [line for line in lines if "error" not in line and line.get("run_metrics")]
    arms = sorted({line["arm"] for line in usable})
    written = []
    for name, key, unit in zip(
        FIGURE_FILES[:3],
        ("M1_deg", "M2_s", "M3_kN"),
        (
            "M1 end attitude error [deg]",
            "M2 TOUCH start to READY [s]",
            "M3 lowest true leg force [kN]",
        ),
        strict=True,
    ):
        values_by_arm = {
            arm: [
                line["run_metrics"][key]
                for line in usable
                if line["arm"] == arm and line["run_metrics"].get(key) is not None
            ]
            for arm in arms
        }
        shown = [arm for arm in arms if values_by_arm[arm]]  # no empty box (no NaN warning)
        figure, axis = plt.subplots(figsize=(10, 4))
        if shown:
            axis.boxplot([values_by_arm[arm] for arm in shown], tick_labels=shown)
        axis.set_ylabel(unit)
        axis.set_xlabel("arm")
        axis.tick_params(axis="x", labelrotation=45)
        figure.tight_layout()
        figure.savefig(out_dir / name, dpi=120)
        plt.close(figure)
        written.append(name)
    figure, (left, right) = plt.subplots(1, 2, figsize=(12, 4))
    abstain = {}
    for arm in arms:
        rates = [
            line["run_metrics"]["M4_attitude_abstain_rate"]
            for line in usable
            if line["arm"] == arm and line["run_metrics"]["M4_attitude_abstain_rate"] is not None
        ]
        if rates:  # an arm with the cue off has no rate: no bar
            abstain[arm] = float(np.mean(rates))
    risky = [
        sum(line["run_metrics"]["M4_risky_misjudged"] for line in usable if line["arm"] == arm)
        for arm in arms
    ]
    left.bar(list(abstain), list(abstain.values()))
    left.set_ylabel("M4 attitude-cue abstain rate [-] (cue-off arms left out)")
    right.bar(arms, risky)
    right.set_ylabel("M4 risky misjudgements [count]")
    for axis in (left, right):
        axis.set_xlabel("arm")
        axis.tick_params(axis="x", labelrotation=45)
    figure.tight_layout()
    figure.savefig(out_dir / FIGURE_FILES[3], dpi=120)
    plt.close(figure)
    written.append(FIGURE_FILES[3])
    return written


def comparison_file(arm: str, reference_arm: str) -> str:
    return f"imuatt_pairs_{arm}_vs_{reference_arm}.csv"


def _write_pairs(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=PAIR_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def _comparison_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Per level and in all: pair count and the d_M2 / d_M3 distributions (arm - reference)."""
    summary = {}
    for level in (*sorted({r["level"] for r in rows}), "all"):
        cell = [r for r in rows if level == "all" or r["level"] == level]
        summary[level] = {
            "pairs": len(cell),
            "d_M2_s": _distribution([r["d_M2_s"] for r in cell]),
            "d_M3_kN": _distribution([r["d_M3_kN"] for r in cell]),
            "abs_d_M3_over_2kN": sum(
                1 for r in cell if r["d_M3_kN"] is not None and abs(r["d_M3_kN"]) > WORSE_M3_KN
            ),
            "categories": dict(Counter(r["category"] for r in cell)),
        }
    return summary


def report(study_dir: Path, out_dir: Path, comparisons: Sequence[tuple[str, str]] = ()) -> int:
    """Write the outputs; returns the exit code (module docstring).

    Args:
        study_dir: Folder of the result lines and the run records (the plan).
        out_dir: Output folder (existing outputs are refused).
        comparisons: Extra ``(arm, reference arm)`` pairings, e.g. ``("B-k", "R0-nochk")``;
            written to ``imuatt_pairs_<arm>_vs_<reference>.csv`` and the summary.
    """
    lines = read_lines(study_dir)
    if not lines:
        print(f"no result line in {study_dir}", file=sys.stderr)
        return 2
    planned, plan_sources = read_plan(study_dir)
    extra_files = [comparison_file(arm, reference) for arm, reference in comparisons]
    outputs = [RUNS_FILE, PAIRS_FILE, SUMMARY_FILE, *FIGURE_FILES, *extra_files]
    existing = [name for name in outputs if (out_dir / name).exists()]
    if existing:
        print(f"outputs already there (not overwritten): {existing}", file=sys.stderr)
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    runs = [
        {
            key: line.get(key)
            for key in (
                "key",
                "arm",
                "level",
                "seed_index",
                "case_id",
                "group",
                "error",
                "run_metrics",
            )
        }
        for line in lines
    ]
    (out_dir / RUNS_FILE).write_text(json.dumps(runs, indent=1), encoding="utf-8")
    rows = build_pairs(lines)
    _write_pairs(out_dir / PAIRS_FILE, rows)
    checks = plan_check(lines, planned)
    arms = sorted({line["arm"] for line in lines} | {run[0] for run in planned})
    levels = sorted({line["level"] for line in lines} | {run[1] for run in planned})
    summary = summarise(rows, arms, levels, planned)
    not_judgeable = sorted(key for key, value in summary.items() if value == NOT_JUDGEABLE)
    out_of_plan = sorted(key for key, value in summary.items() if value == OUT_OF_PLAN)
    comparison_summaries = {}
    for (arm, reference), name in zip(comparisons, extra_files, strict=True):
        compared = build_pairs(lines, reference_arm=reference, arms=[arm])
        _write_pairs(out_dir / name, compared)
        comparison_summaries[f"{arm} - {reference}"] = {
            "file": name,
            **_comparison_summary(compared),
        }
    figures = _figures(lines, out_dir)
    (out_dir / SUMMARY_FILE).write_text(
        json.dumps(
            {
                "cells": summary,
                "not_judgeable_cells": not_judgeable,
                "out_of_plan_cells": out_of_plan,
                "plan": plan_sources,
                "planned_runs": len(planned),
                **checks,
                "pair_rows": len(rows),
                "comparisons": comparison_summaries,
                "figures": figures,
            },
            indent=1,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    has_gap = bool(not_judgeable or checks["missing_keys"] or checks["error_keys"] or not rows)
    print(
        json.dumps(
            {
                "status": "incomplete" if has_gap else "written",
                "pair_rows": len(rows),
                "out_dir": str(out_dir),
            }
        )
    )
    return 1 if has_gap else 0


def _comparison_arg(text: str) -> tuple[str, str]:
    parts = [part.strip() for part in text.split(",")]
    if len(parts) != 2 or not all(parts) or parts[0] == parts[1]:
        raise ValueError(f"--compare needs ARM,REFERENCE (two different arms), got {text!r}")
    return parts[0], parts[1]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="IMU attitude-only study metrics (design 6.4)")
    sub = parser.add_subparsers(dest="command", required=True)
    report_parser = sub.add_parser("report", help="runs, pairs, summary and figures")
    report_parser.add_argument("study_dir", type=Path)
    report_parser.add_argument("--out-dir", type=Path, default=None)
    report_parser.add_argument(
        "--compare",
        action="append",
        default=[],
        metavar="ARM,REFERENCE",
        help="extra pairing arm - reference (repeatable), e.g. B-k,R0-nochk",
    )
    args = parser.parse_args(argv)
    try:
        comparisons = [_comparison_arg(text) for text in args.compare]
        return report(args.study_dir, args.out_dir or args.study_dir, comparisons)
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"input error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # a tool error must not read as 'not judgeable' (exit 1)
        print(f"tool error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
