"""4.2 classification of A-type grade worsening (v5 paper rerun, P-7 part 1).

Rules draft ``v5paper_imua_rules_draft_r11.md`` (revision 11), 4.2: a line whose grade got worse
against its 436.8 pair is "explained" by an expected A-type limit E-k only when all five
conditions hold (pair passed the item, the failed item is in the E-k gate family, the E-k
mechanism signature holds in the record, the size is within the cap, and for E-2 the line is in
the opportunity set). Record fields only, no human judgement; the verdict words stay as they are.

This module holds

* the mechanism signatures that read a record (:func:`e2_signature`, :func:`e3_signature`,
  :func:`e5_signature`, :func:`e6_signature`) or the paired lines (:func:`e1_signature`,
  :func:`e4_signature`);
* the five-condition combination (:func:`classify`) with the reasons of 4.2 in their order;
* the seal-time controls (``controls`` command, 4.2 end): positive (A2 G5b lines: E-2 holds),
  negative 1 (the R0 lines: not an E-2 target), negative 2 (a positive line with a
  ``leg_reapproach_start`` after its last DONE: E-2 does not hold) and not-evaluable (the A-v5
  G5b lines without attitude arrays).

Records: the T4h records of the confirmation runs (``imua_check_<arm>_t4h/``) and the A-type
attitude records (``imua_records``, ``<stem>_imua/``) share the array names read here.

E-2 signature (rules draft revision 11 4.2.1; ``t_R`` = last READY entry, ``t_L`` = first
READY -> LEVEL after it, ``t_D`` = last DONE entry at or before ``t_R``; times are controller
periods):
  (i)   0.3 s <= t_L - t_R <= 3.0 s;
  (ii)  max(|roll|, |pitch|) of ``attitude_filtered_deg`` at t_L >= 0.065 deg;
  (iii) max over the axes of |theta_true(t_R) - theta_true(t_D)| >= 0.05 deg;
  (iv)  every inclinometer reading with |t - t_L| <= 0.1 s: |reading - true| <= 0.03 deg per
        axis; the window must hold exactly 21 readings (10 ms, both ends), else not evaluable;
  (v)   minimum ``true_force_min_N`` over the periods k_R .. k_L, all legs >= F_min + 7.5 kN
        (it covers (t_R - 0.1 s, t_L]);
  (vi)  no ``relevel_predicted``, ``probe_aborted_low_load``, ``WARN_SUPPORT_CHANGED`` or
        ``target_changed`` event in [t_R - 0.5 s, t_L + 0.5 s] and no ``leg_reapproach_start``
        event in [t_D, t_L + 0.5 s]; a window that ends after the last period of the record
        (t_L + 0.5 s > t_s[-1]) is not evaluable (events past the record end cannot be seen).
  No READY -> LEVEL after the last READY entry: not an E-2 target. A missing array, a NaN in
  a window, no DONE, or one of the two window conditions above: not evaluable (never read as a
  pass or a fail).

Usage (python-dev or dynamics-dev, ``-I -B``):
  imua_classify.py signature <record.npz> [...]
  imua_classify.py controls --data-root <main checkout> --out <new report.json>

Exit codes: 0 done (``controls``: every control as expected); 1 a control not as expected;
2 input error (missing record, existing ``--out``); 3 tool error.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import traceback
from dataclasses import asdict, dataclass, field, replace
from enum import StrEnum
from pathlib import Path
from typing import Any

import numpy as np

F_MIN_N = 9414.589
"""``control.F_min_cylinder_N`` (used when a record carries no ``F_min_N``)."""
E2_GAP_MIN_S, E2_GAP_MAX_S = 0.3, 3.0
E2_FILTERED_MIN_DEG = 0.065
E2_PROBE_CHANGE_MIN_DEG = 0.05
E2_INCLINOMETER_WINDOW_S = 0.1
E2_INCLINOMETER_READINGS = 21
"""4.2.1 (iv): 10 ms readings in t_L +- 0.1 s, both ends included."""
E2_INCLINOMETER_ERROR_MAX_DEG = 0.03
E2_FORCE_MARGIN_N = 7500.0
E2_EVENT_WINDOW_S = 0.5
E2_EXCLUDING_EVENTS = ("relevel_predicted", "probe_aborted_low_load", "WARN_SUPPORT_CHANGED",
                       "target_changed")
E2_REAPPROACH_EVENT = "leg_reapproach_start"
E1_CAP_S = {"V0": 30.0, "VB": 45.0}
"""Condition 4 of E-1: A - pair first READY delay cap per setting [s]."""
E4_CAP_S = 16.9
"""Condition 4 of E-4: U_E4 (A-v5 - R0 E5 maximum, ``imua_check_judgement_rev2.json``) [s]."""
E3_STOP_EVENT = "FAULT_LIFT_STROKE_LIMIT:soil"
E5_EVENT = "WARN_SUPPORT_CHANGED"
E6_FAULT_EVENT = "FAULT_HEAD_PRESSURE"
E6_REASON_EVENT = "INFO_HEAD_PRESSURE_FAULT_REASON"
E6_REASON_SUFFIX = ":D1_step"
TIME_TOL_S = 1e-9
READY, LEVEL, DONE = "ready", "level", "done"
E2_ARRAYS = ("attitude_filtered_deg", "attitude_true_rad", "inclinometer_t_s",
             "inclinometer_rad", "attitude_true_at_inclinometer_rad", "true_force_min_N")


class Signature(StrEnum):
    """Outcome of one mechanism signature."""

    HOLDS = "holds"
    FAILS = "fails"
    NOT_EVALUABLE = "not_evaluable"
    NOT_TARGET = "not_target"


class Reason(StrEnum):
    """4.2 outcomes of a worsened line, the 'not explained' reasons in the rules' order."""

    EXPLAINED = "explained"
    PAIR_NOT_JUDGEABLE = "pair_not_judgeable"
    PAIR_NOT_PASSED = "pair_not_passed"
    OUTSIDE_GATE = "outside_gate"
    NO_SIGNATURE = "no_signature"
    SIGNATURE_NOT_EVALUABLE = "signature_not_evaluable"
    SIZE_EXCEEDED = "size_exceeded"
    OUTSIDE_OPPORTUNITY = "outside_opportunity"
    OPPORTUNITY_UNDEFINED = "opportunity_undefined"


@dataclass(frozen=True)
class Record:
    """The arrays of one T4h / attitude record that the signatures read."""

    name: str
    t_s: np.ndarray
    phase: np.ndarray
    arrays: dict[str, np.ndarray]
    events: list[tuple[float, str]]
    F_min_N: float


@dataclass
class SignatureResult:
    """One signature: outcome, the criteria that failed, the values (record only)."""

    status: Signature
    failed: list[str] = field(default_factory=list)
    values: dict[str, Any] = field(default_factory=dict)
    note: str | None = None

    def to_dict(self) -> dict:
        return {**asdict(self), "status": self.status.value}


@dataclass(frozen=True)
class WorsenedLine:
    """The inputs of :func:`classify` for one worsened line and one E item.

    Attributes:
        pair_status: The 436.8 pair on the item: ``passed``, ``not_passed`` or
            ``not_judgeable`` (stopped, no READY, judged not judgeable).
        gate_in_family: The failed item belongs to the E item's gate family (4.4).
        signature: The E item's signature on the A line.
        size_ok: Condition 4 (None: the E item has no size cap).
        in_opportunity: Condition 5 for E-2 (None: the pair record has no
            ``probe_attitude_change_deg``, opportunity undefined; ignored for other items).
    """

    e_item: str
    pair_status: str
    gate_in_family: bool
    signature: Signature
    size_ok: bool | None = None
    in_opportunity: bool | None = None


# ------------------------------------------------------------------------------- records
def load_record(path: Path) -> Record:
    """Read a T4h or attitude record (``allow_pickle`` off).

    Raises:
        FileNotFoundError: No file.
        KeyError: No ``t_s`` / ``phase`` / ``meta_json``.
    """
    path = Path(path)
    with np.load(path, allow_pickle=False) as data:
        meta = json.loads(str(data["meta_json"]))
        arrays = {name: np.asarray(data[name]) for name in E2_ARRAYS if name in data.files}
        t_s = np.asarray(data["t_s"], float)
        phase = np.asarray(data["phase"]).astype(str)
    events = [(float(t), str(name)) for t, name in meta.get("events") or []]
    f_min = meta.get("F_min_N")
    return Record(path.name, t_s, phase, arrays, events,
                  F_MIN_N if f_min is None else float(f_min))


def with_event(record: Record, t_s: float, name: str) -> Record:
    """``record`` with one more event (the synthetic negative control 2)."""
    return replace(record, events=sorted([*record.events, (float(t_s), name)]))


def _entries(phase: np.ndarray, name: str) -> np.ndarray:
    """Period indices where ``phase`` becomes ``name``."""
    is_name = phase == name
    return np.flatnonzero(is_name & ~np.concatenate(([False], is_name[:-1])))


def ready_loss_indices(record: Record) -> tuple[int, int] | None:
    """(last READY entry, first READY -> LEVEL after it) period indices, None without such a
    loss (the line is no E-2 target)."""
    entries = _entries(record.phase, READY)
    if not entries.size:
        return None
    start = int(entries[-1])
    after = np.arange(start + 1, record.phase.size)
    losses = after[(record.phase[after - 1] == READY) & (record.phase[after] == LEVEL)]
    return None if not losses.size else (start, int(losses[0]))


def _last_done_before(record: Record, index: int) -> int | None:
    entries = _entries(record.phase, DONE)
    entries = entries[entries <= index]
    return None if not entries.size else int(entries[-1])


def _has_event(record: Record, prefixes: tuple[str, ...], start_s: float, end_s: float) -> list:
    return [(t, name) for t, name in record.events
            if start_s - TIME_TOL_S <= t <= end_s + TIME_TOL_S and name.startswith(prefixes)]


# ---------------------------------------------------------------------------- signatures
def e2_signature(record: Record) -> SignatureResult:
    """E-2 'READY lost after its declaration' (module docstring (i) .. (vi))."""
    loss = ready_loss_indices(record)
    if loss is None:
        return SignatureResult(Signature.NOT_TARGET, note="no READY -> LEVEL after the last "
                               "READY entry")
    missing = [name for name in E2_ARRAYS if name not in record.arrays]
    if missing:
        return SignatureResult(Signature.NOT_EVALUABLE, note=f"no arrays {missing}")
    k_ready, k_level = loss
    k_done = _last_done_before(record, k_ready)
    if k_done is None:
        return SignatureResult(Signature.NOT_EVALUABLE, note="no DONE before the last READY")
    t = record.t_s
    t_ready, t_level, t_done = float(t[k_ready]), float(t[k_level]), float(t[k_done])
    values: dict[str, Any] = {"t_R_s": t_ready, "t_L_s": t_level, "t_D_s": t_done,
                              "gap_s": t_level - t_ready, "t_end_s": float(t[-1])}
    if t_level + E2_EVENT_WINDOW_S > float(t[-1]) + TIME_TOL_S:  # 4.2.1 (vi), revision 11
        return SignatureResult(Signature.NOT_EVALUABLE, values=values,
                               note="event window t_L + 0.5 s ends after the record")
    measured, problem = _e2_measured(record, k_ready, k_level, k_done)
    values.update(measured)
    if problem is not None:
        return SignatureResult(Signature.NOT_EVALUABLE, values=values, note=problem)
    failed = _e2_failed(record, values)
    return SignatureResult(Signature.FAILS if failed else Signature.HOLDS, failed, values)


def _e2_measured(record: Record, k_ready: int, k_level: int, k_done: int
                 ) -> tuple[dict, str | None]:
    """(the measured values of (ii) .. (v), why they cannot be evaluated or None).

    Not evaluable: a NaN in a value or window, no force period, or an inclinometer window
    without exactly :data:`E2_INCLINOMETER_READINGS` readings (4.2.1 (iv), revision 11).
    """
    arrays = record.arrays
    t_level = float(record.t_s[k_level])
    filtered = np.abs(np.asarray(arrays["attitude_filtered_deg"], float)[k_level])
    true_deg = np.degrees(np.asarray(arrays["attitude_true_rad"], float))
    probe_change = np.abs(true_deg[k_ready] - true_deg[k_done])
    reading_t = np.asarray(arrays["inclinometer_t_s"], float)
    near = np.abs(reading_t - t_level) <= E2_INCLINOMETER_WINDOW_S + TIME_TOL_S
    error_deg = np.degrees(np.abs(np.asarray(arrays["inclinometer_rad"], float)[near]
                                  - np.asarray(arrays["attitude_true_at_inclinometer_rad"],
                                               float)[near]))
    forces = np.asarray(arrays["true_force_min_N"], float)[k_ready:k_level + 1]
    n_readings = int(near.sum())
    measured: dict[str, Any] = {"n_inclinometer_readings": n_readings}
    if n_readings != E2_INCLINOMETER_READINGS:
        return measured, (f"{n_readings} inclinometer readings in t_L +- 0.1 s "
                          f"({E2_INCLINOMETER_READINGS} needed)")
    pieces = (filtered, probe_change, error_deg, forces)
    if not forces.size or any(np.isnan(piece).any() for piece in pieces):
        return measured, "NaN in a value or window, or no force period"
    measured.update({"filtered_at_t_L_deg": float(filtered.max()),
                     "probe_change_deg": float(probe_change.max()),
                     "inclinometer_error_max_deg": float(error_deg.max()),
                     "min_true_force_N": float(forces.min())})
    return measured, None


def _e2_failed(record: Record, values: dict) -> list[str]:
    failed = []
    if not (E2_GAP_MIN_S - TIME_TOL_S <= values["gap_s"] <= E2_GAP_MAX_S + TIME_TOL_S):
        failed.append("i_gap")
    if values["filtered_at_t_L_deg"] < E2_FILTERED_MIN_DEG:
        failed.append("ii_filtered")
    if values["probe_change_deg"] < E2_PROBE_CHANGE_MIN_DEG:
        failed.append("iii_probe_change")
    if values["inclinometer_error_max_deg"] > E2_INCLINOMETER_ERROR_MAX_DEG:
        failed.append("iv_inclinometer_error")
    if values["min_true_force_N"] < record.F_min_N + E2_FORCE_MARGIN_N:
        failed.append("v_force")
    t_ready, t_level, t_done = values["t_R_s"], values["t_L_s"], values["t_D_s"]
    excluding = _has_event(record, E2_EXCLUDING_EVENTS, t_ready - E2_EVENT_WINDOW_S,
                           t_level + E2_EVENT_WINDOW_S)
    reapproach = _has_event(record, (E2_REAPPROACH_EVENT,), t_done,
                            t_level + E2_EVENT_WINDOW_S)
    if excluding or reapproach:
        failed.append("vi_events")
        values["excluding_events"] = excluding + reapproach
    return failed


def e1_signature(*, a_first_ready_s: float | None, pair_first_ready_s: float | None,
                 line_limit_s: float, setting: str) -> tuple[SignatureResult, bool]:
    """E-1 'READY delay': (signature, size condition 4).

    (i) A first READY > line limit >= pair first READY (A without READY counts as +inf);
    size: A - pair delay <= :data:`E1_CAP_S` of the setting.
    """
    if pair_first_ready_s is None:
        return SignatureResult(Signature.NOT_EVALUABLE, note="pair without READY"), False
    a_ready = math.inf if a_first_ready_s is None else float(a_first_ready_s)
    delay_s = a_ready - float(pair_first_ready_s)
    holds = a_ready > line_limit_s >= float(pair_first_ready_s)
    result = SignatureResult(Signature.HOLDS if holds else Signature.FAILS,
                             [] if holds else ["i_limit"], {"delay_s": delay_s})
    return result, delay_s <= E1_CAP_S[setting]


def e3_signature(a_record: Record, *, a_has_ready: bool, pair_has_ready: bool
                 ) -> SignatureResult:
    """E-3 'boundary slope safe stop': the soil-guard stop event, no A READY, pair READY."""
    stops = [name for _, name in a_record.events if name.startswith(E3_STOP_EVENT)]
    failed = [name for name, ok in (("stop_event", bool(stops)), ("a_no_ready", not a_has_ready),
                                    ("pair_ready", pair_has_ready)) if not ok]
    return SignatureResult(Signature.FAILS if failed else Signature.HOLDS, failed,
                           {"stop_events": stops})


def e4_signature(*, a_e5_s: float | None, pair_e5_s: float | None) -> tuple[SignatureResult, bool]:
    """E-4 'slow return after saturation': (E5 A - pair > 0, size <= :data:`E4_CAP_S`)."""
    if a_e5_s is None or pair_e5_s is None:
        return SignatureResult(Signature.NOT_EVALUABLE, note="no E5 value (no U-9 gate)"), False
    difference = float(a_e5_s) - float(pair_e5_s)
    holds = difference > 0.0
    return (SignatureResult(Signature.HOLDS if holds else Signature.FAILS,
                            [] if holds else ["e5_difference"], {"e5_difference_s": difference}),
            difference <= E4_CAP_S)


def e5_signature(a_events: list[tuple[float, str]], pair_events: list[tuple[float, str]]
                 ) -> SignatureResult:
    """E-5 'support change watch off in READY': the pair has ``WARN_SUPPORT_CHANGED``, A not."""
    pair = [name for _, name in pair_events if name.startswith(E5_EVENT)]
    a_type = [name for _, name in a_events if name.startswith(E5_EVENT)]
    holds = bool(pair) and not a_type
    return SignatureResult(Signature.HOLDS if holds else Signature.FAILS,
                           [] if holds else ["support_change_events"],
                           {"pair_events": pair, "a_events": a_type})


def e6_signature(a_record: Record, pair_events: list[tuple[float, str]]) -> SignatureResult:
    """E-6 'pressure step diagnosis on the load-sum rule only': on A, a ``FAULT_HEAD_PRESSURE``
    with its ``INFO_HEAD_PRESSURE_FAULT_REASON:<leg>:D1_step`` after the first LEVEL period
    (crawler off); none on the pair."""
    level = np.flatnonzero(a_record.phase == LEVEL)
    t_level = math.inf if not level.size else float(a_record.t_s[level[0]])
    faults = {name.split(":")[1] for t, name in a_record.events
              if name.startswith(E6_FAULT_EVENT + ":") and t >= t_level - TIME_TOL_S}
    reasons = {name.split(":")[1] for t, name in a_record.events
               if name.startswith(E6_REASON_EVENT + ":") and name.endswith(E6_REASON_SUFFIX)
               and t >= t_level - TIME_TOL_S}
    pair_faults = [name for _, name in pair_events if name.startswith(E6_FAULT_EVENT)]
    explained_legs = sorted(faults & reasons)
    holds = bool(explained_legs) and not pair_faults
    return SignatureResult(Signature.HOLDS if holds else Signature.FAILS,
                           [] if holds else ["d1_step_fault"],
                           {"legs": explained_legs, "pair_faults": pair_faults})


# -------------------------------------------------------------------------- classification
def classify(line: WorsenedLine) -> Reason:
    """4.2 outcome of one worsened line for one E item (the first failing condition decides
    the 'not explained' reason, in the rules' order; E-7 has no signature: never explained)."""
    if line.pair_status == "not_judgeable":
        return Reason.PAIR_NOT_JUDGEABLE
    if line.pair_status != "passed":
        return Reason.PAIR_NOT_PASSED
    if not line.gate_in_family:
        return Reason.OUTSIDE_GATE
    if line.signature is Signature.NOT_EVALUABLE:
        return Reason.SIGNATURE_NOT_EVALUABLE
    if line.signature is not Signature.HOLDS:
        return Reason.NO_SIGNATURE
    if line.size_ok is False:
        return Reason.SIZE_EXCEEDED
    if line.e_item == "E-2":
        if line.in_opportunity is None:
            return Reason.OPPORTUNITY_UNDEFINED
        if not line.in_opportunity:
            return Reason.OUTSIDE_OPPORTUNITY
    return Reason.EXPLAINED


# -------------------------------------------------------------------------------- controls
A2_DIR = Path("06_analysis/03_hydraulic/coupled/v5/imua_check_a2")
CHECK_DIR = Path("06_analysis/03_hydraulic/coupled/v5/imua_check")
POSITIVE_STEMS = ("S3_e0.0_VB-eta0.85", "S3_e0.002_VB-eta0.85", "S5_e0.001_VB-eta0.8",
                  "S5_e0.002_VB-eta0.8", "S4_e0.0_VB")
"""4.2 end: the five A2 G5b failure lines (S3 VB eta 0.85 eps 0 / 2e-3, S5 VB eta 0.80 eps
1e-3 / 2e-3, S4 VB)."""
NOT_EVALUABLE_STEMS = ("S5_e0.002_VB-eta0.8", "S5_e0.003_VB-eta0.8")
"""4.2 end: the two A-v5 G5b failure lines (no attitude arrays in their T4h)."""


@dataclass(frozen=True)
class Control:
    """One control line: its record, what is expected, what came out."""

    group: str
    record: str
    expected: str
    observed: str
    result: dict

    @property
    def is_as_expected(self) -> bool:
        return self.expected == self.observed


def _control(group: str, record: Record, expected: Signature, path: str) -> Control:
    result = e2_signature(record)
    return Control(group, path, expected.value, result.status.value, result.to_dict())


def run_controls(data_root: Path) -> list[Control]:
    """The four control groups of 4.2 end on the stored confirmation records.

    Raises:
        FileNotFoundError: A control record is missing.
    """
    controls = []
    for stem in POSITIVE_STEMS:
        relative = A2_DIR / "imua_check_A2_t4h" / f"{stem}.npz"
        record = load_record(data_root / relative)
        controls.append(_control("positive", record, Signature.HOLDS, relative.as_posix()))
        if stem == POSITIVE_STEMS[0]:
            controls.append(_negative_2(record, relative.as_posix()))
    for stem in POSITIVE_STEMS:
        relative = A2_DIR / "imua_check_R0_t4h" / f"{stem}.npz"
        controls.append(_control("negative_1", load_record(data_root / relative),
                                 Signature.NOT_TARGET, relative.as_posix()))
    for stem in NOT_EVALUABLE_STEMS:
        relative = CHECK_DIR / "imua_check_A-v5_t4h" / f"{stem}.npz"
        controls.append(_control("not_evaluable", load_record(data_root / relative),
                                 Signature.NOT_EVALUABLE, relative.as_posix()))
    return controls


def _negative_2(record: Record, path: str) -> Control:
    """Negative control 2: a ``leg_reapproach_start`` between the last DONE and t_L."""
    loss = ready_loss_indices(record)
    if loss is None:  # the positive control will show the mismatch; keep the line visible
        return Control("negative_2", path, Signature.FAILS.value, "no_loss", {})
    k_ready, k_level = loss
    k_done = _last_done_before(record, k_ready)
    start = record.t_s[k_ready if k_done is None else k_done]
    t_event = 0.5 * (float(start) + float(record.t_s[k_level]))
    synthetic = with_event(record, t_event, f"{E2_REAPPROACH_EVENT}:FL")
    result = e2_signature(synthetic)
    return Control("negative_2", f"{path} + {E2_REAPPROACH_EVENT}:FL @ {t_event:.3f} s",
                   Signature.FAILS.value, result.status.value, result.to_dict())


# ------------------------------------------------------------------------------------ CLI
def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    signature = commands.add_parser("signature", help="E-2 signature of records (JSON lines)")
    signature.add_argument("records", nargs="+", type=Path)
    controls = commands.add_parser("controls", help="4.2 end controls on the stored records")
    controls.add_argument("--data-root", type=Path, required=True,
                          help="main checkout (06_analysis/03_hydraulic/coupled/v5/...)")
    controls.add_argument("--out", type=Path, required=True, help="new report JSON")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    try:
        if args.command == "signature":
            for path in args.records:
                print(json.dumps({"record": str(path),
                                  **e2_signature(load_record(path)).to_dict()}))
            return 0
        if args.out.exists():
            print(json.dumps({"status": "input_error", "reason": f"{args.out} exists"}))
            return 2
        controls = run_controls(args.data_root)
    except (FileNotFoundError, KeyError) as exc:
        print(json.dumps({"status": "input_error", "reason": repr(exc)}))
        return 2
    except Exception:  # noqa: BLE001  any other failure is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "tool_error"}))
        return 3
    report = {"rule": ("v5paper_imua_rules_draft_r11.md revision 11 4.2 end (E-2 controls, "
                       "4.2.1)"),
              "controls": [asdict(c) | {"as_expected": c.is_as_expected} for c in controls]}
    mismatches = sum(not c.is_as_expected for c in controls)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(json.dumps({"status": "ok" if not mismatches else "mismatch",
                      "controls": len(controls), "mismatches": mismatches,
                      "out": str(args.out)}))
    return 0 if not mismatches else 1


if __name__ == "__main__":
    sys.exit(main())
