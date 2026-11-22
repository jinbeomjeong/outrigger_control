"""G1 .. G6 of the v5 A-type IMU confirmation runs (``imua_check.py``), fixed before the results.

Specification: ``06_analysis/02_control/imu_attitude_only/v5_gain/imua_check_spec.md``
(control-expert, 2026-11-22) with its revision 1 ("개정 1 (결과 전)", which replaces G2, G4 and
G5). It is an exploration gate, not a sealed judgement. The 50 keys run in two arms of one
commit: ``R0`` (the full IMU) and ``A-v5`` (inclinometer, gains ``v5_A``). Every condition is
judged on the A-v5 line of a key against the R0 line of the same key; R0 values are records.
Each condition reports its applied rows (``applied_rows``) and the rows it does not apply to
(``not_applied``); a condition with 0 applied rows is 판정 불가.

  G1  No A-v5 line ends in FAULT or IDLE or has no READY (``final_phase`` ``fault`` / ``idle``,
      ``values.times.t_first_ready_s`` None). A key whose R0 line has such an ending too is an
      exception, listed apart and not counted. Applies to every key.
  G2  (rev 1) Applies to the A-v5 lines whose last phase is READY (``final_phase`` ``ready``):
      end attitude max(|roll|, |pitch|) of ``values.attitude.end_abs_deg`` + 0.02 deg <= 0.2
      deg. Other lines (safe stop, FAULT, no READY) are G1's. R0 values are records only.
  G3  On every key whose R0 line has the minimum leg force after lift-off
      (``values.forces.after_liftoff.min_kN``) >= F_min + 5 kN (14.414589 kN): the A-v5 value
      is >= 14.414589 kN too and A-v5 - R0 >= -5 kN. Other keys are records.
  G4  (rev 1) U-9 (``u9_judge_4368.per_key`` / ``classification``, ``u9_targeted_rules_rev1.md``)
      on the 42 U-9 lines of each arm. Per A-v5 key: no saturation-caused T1 failure (VB eta_v
      0.85 pass, 0.80 fail), T3a (k >= 3 runs, ``max_abs_delta_deg`` <= 0.10 deg), T3b, T4, and
      E5 ``back_in_band_after_saturation_s`` <= min(T4 limit, 40 s). T3c (same arm, eta_v 0.80
      vs 0.85) is a fail through class C. The A-v5 class A or B passes, C fails. A T1 ``stop`` /
      ``판정 불가`` or a key without its three settings is 판정 불가. R0 rows and class are
      records; T5 (READY delay) is a record.
  G5a (rev 1) Applies to the keys whose A-v5 line has a DONE: the sign reversals of the 10 Hz
      leg commands (|u| > 1e-6 m/s, the ``run_m1.command_stats`` rule) in [t_DONE1 - 10 s,
      t_DONE1), summed over the four legs, <= the R0 sum + 4; per-leg values are recorded. An R0
      line without a DONE leaves the row 판정 불가.
  G5b (rev 1) Applies to the keys whose A-v5 line has a READY: from the last READY entry to the
      run end every leg command is |u| <= 1e-6 m/s, and the READY -> LEVEL re-levels of A-v5 <=
      the R0 count + 1 (checked when A-v5 has re-levels; an R0 line without READY then leaves
      the row 판정 불가).
  G6  Record only: the READY time pair difference A-v5 - R0 (median, max, per key) and, for the
      U-9 S5 eta_v 0.80 lines, whether the first READY is later than 100 s.

The G5 inputs are ``imua_check_g5`` of each line (:func:`g5_inputs`, from the run's 10 Hz
series in the run worker).

Before the conditions (any defect makes the whole judgement 판정 불가, never a pass):
the key file, the judge sources and the specification match their frozen sha256 files
(``imua_check_keys.sha256``, ``imua_check_judge.sha256``; a mismatch is an input error, exit 2);
``SHA256SUMS`` of the run matches the result files; every run record has the same git HEAD and
``is_clean`` true; each arm has exactly one line per key (50), no error line; R0 tags have no
``_IMUA`` and no ``imu_sensor``, A-v5 tags end in ``_IMUA`` with ``imu_sensor`` gains ``v5_A``;
every line has ``imua_check_g5`` with the revision 1 fields.

Status and exit codes (stdout last line: JSON with ``status``, counts and the report path only):

| status            | exit | meaning                                                       |
|-------------------|------|---------------------------------------------------------------|
| ``pass``          | 0    | G1, G2, G3, G4, G5a, G5b pass (G6 recorded)                   |
| ``fail``          | 1    | a failure: back to control-expert before the bundle           |
| ``not_judgeable`` | 1    | an input defect, a 판정 불가 row, or a condition with 0 rows  |
| (input error)     | 2    | missing / changed frozen files, an existing report            |
| (tool error)      | 3    | an unexpected exception of this tool                          |

Usage (repo root, dynamics-dev or python-dev ``python.exe -I -B``):
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check_judge.py --out-dir <imua_check dir>
      [--report <json>]   (default <out-dir>/imua_check_judgement.json; never overwritten)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

ARMS = ("R0", "A-v5")
REFERENCE_ARM, CHECKED_ARM = ARMS
EXPECTED_KEYS = 50
EXPECTED_U9_LINES = 42
KEYS_FILE = "imua_check_keys.json"
KEYS_SUMS = "imua_check_keys.sha256"
JUDGE_SUMS = "imua_check_judge.sha256"
RUN_SUMS = "SHA256SUMS"
RUN_RECORD_GLOB = "imua_check*.run.json"
REPORT_NAME = "imua_check_judgement.json"
G5_KEY = "imua_check_g5"
IMUA_GAINS = "v5_A"

SPEC_RELATIVE = Path("06_analysis/02_control/imu_attitude_only/v5_gain/imua_check_spec.md")
SPEC_REVISION_MARK = "## 개정 1 (결과 전"
"""The heading the frozen specification must hold (revision 1, written before the results)."""
SPEC_PREFIX = "spec:"
"""Name prefix of the specification line in ``imua_check_judge.sha256`` (absolute path)."""

ATTITUDE_LIMIT_DEG = 0.2
ATTITUDE_MARGIN_DEG = 0.02
PAIR_FORCE_DROP_KN = 5.0
T3A_LIMIT_DEG = 0.10
E5_CEILING_S = 40.0
FAILING_U9_CLASS = "C"
PRE_DONE_WINDOW_S = 10.0
REVERSAL_ALLOWANCE_SUM = 4
RELEVEL_ALLOWANCE = 1
ZERO_COMMAND_M_S = 1e-6
"""``run_m1.command_stats``: a 10 Hz leg command at or below this is zero."""
SOIL_READY_LIMIT_S = 100.0
COMPARE_EPS = 1e-9
ENDING_PHASES = ("fault", "idle")
READY_PHASE, LEVEL_PHASE, DONE_PHASE = "ready", "level", "done"
G5_FIELDS = (
    "t_first_done_s",
    "n_rev_pre_done_by_leg",
    "t_last_ready_entry_s",
    "ready_tail_max_abs_command_m_s",
    "n_ready_relevels",
)

PASS, FAIL, NOT_JUDGEABLE = "pass", "fail", "not_judgeable"

JUDGE_SOURCES = (
    HERE / "imua_check_judge.py",
    HERE / "u9_judge_4368.py",
    HERE / "judge_stage1_4368.py",
    HERE / "judge4368_common.py",
    ROOT
    / "06_analysis"
    / "03_hydraulic"
    / "coupled"
    / "v5"
    / "paper_runs"
    / "scripts"
    / "judge_stage1_r5.py",
    ROOT / "03_src" / "outrigger_sim" / "hydraulics" / "v5_options.py",
)
"""The files whose definitions the judgement uses (pinned by ``imua_check_judge.sha256``)."""


class InputError(Exception):
    """Missing or changed frozen inputs (exit 2)."""


# --- G5 inputs (computed in the run worker) ------------------------------------------------
def _sign_reversals_by_leg(commands: np.ndarray) -> list[int]:
    """Sign reversals per leg, the ``run_m1.command_stats`` rule."""
    counts = []
    for leg in range(commands.shape[1]):
        column = commands[:, leg]
        sign = np.sign(np.where(np.abs(column) > ZERO_COMMAND_M_S, column, 0.0))
        nonzero = sign[sign != 0.0]
        counts.append(int((nonzero[1:] != nonzero[:-1]).sum()))
    return counts


def g5_inputs(series: dict) -> dict:
    """G5a / G5b inputs of one run from its 10 Hz controller series (``t``, ``phase``,
    ``command``).

    Returns:
        ``t_first_done_s`` and ``n_rev_pre_done_by_leg`` (reversals per leg in [t_DONE1 - 10 s,
        t_DONE1); both None without DONE), ``n_periods_pre_done``, ``t_last_ready_entry_s``,
        ``ready_tail_max_abs_command_m_s`` (from the last READY entry to the end) and
        ``n_periods_ready_tail`` (None / 0 without READY), ``n_ready_relevels`` (READY -> LEVEL
        transitions) and ``t_end_s``.
    """
    t = np.asarray(series["t"], float)
    phase = np.asarray(series["phase"]).astype(str)
    commands = np.asarray(series["command"], float).reshape(-1, 4)
    out: dict[str, Any] = {
        "t_first_done_s": None,
        "n_rev_pre_done_by_leg": None,
        "n_periods_pre_done": 0,
        "t_last_ready_entry_s": None,
        "ready_tail_max_abs_command_m_s": None,
        "n_periods_ready_tail": 0,
        "n_ready_relevels": 0,
        "t_end_s": None,
    }
    if t.size == 0:
        return out
    out["t_end_s"] = round(float(t[-1]), 3)
    done = np.flatnonzero(phase == DONE_PHASE)
    if done.size:
        t_done = float(t[done[0]])
        window = (t >= t_done - PRE_DONE_WINDOW_S - COMPARE_EPS) & (t < t_done)
        out.update(
            t_first_done_s=round(t_done, 3),
            n_periods_pre_done=int(window.sum()),
            n_rev_pre_done_by_leg=_sign_reversals_by_leg(commands[window]),
        )
    is_ready = phase == READY_PHASE
    out["n_ready_relevels"] = int((is_ready[:-1] & (phase[1:] == LEVEL_PHASE)).sum())
    entries = np.flatnonzero(is_ready & ~np.concatenate(([False], is_ready[:-1])))
    if entries.size:
        start = int(entries[-1])
        out.update(
            t_last_ready_entry_s=round(float(t[start]), 3),
            n_periods_ready_tail=int(t.size - start),
            ready_tail_max_abs_command_m_s=float(np.abs(commands[start:]).max()),
        )
    return out


# --- frozen inputs -------------------------------------------------------------------------
def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def judge_source_name(path: Path) -> str:
    return str(Path(path).relative_to(ROOT)).replace("\\", "/")


def default_spec_path() -> Path:
    return ROOT / SPEC_RELATIVE


def check_spec(spec_path: Path) -> None:
    """The specification to freeze must exist and hold revision 1.

    Raises:
        InputError: No file, or no revision 1 heading.
    """
    if not Path(spec_path).is_file():
        raise InputError(f"specification {spec_path} absent (give --spec)")
    if SPEC_REVISION_MARK not in Path(spec_path).read_text(encoding="utf-8"):
        raise InputError(f"{spec_path} has no '{SPEC_REVISION_MARK}' section")


def judge_sums_text(spec_path: Path) -> str:
    """``imua_check_judge.sha256``: ``<sha256>  <repo path>`` per judge source, then
    ``<sha256>  spec:<absolute path>`` for the specification."""
    lines = [f"{sha256_of(p)}  {judge_source_name(p)}\n" for p in JUDGE_SOURCES]
    spec = Path(spec_path).resolve()
    lines.append(f"{sha256_of(spec)}  {SPEC_PREFIX}{spec.as_posix()}\n")
    return "".join(lines)


def _parse_sums(path: Path) -> dict[str, str]:
    sums = {}
    for text in path.read_text(encoding="utf-8").splitlines():
        if text.strip():
            digest, name = text.split(maxsplit=1)
            sums[name.strip().lstrip("*")] = digest
    return sums


def frozen_spec_path(judge_sums: Path) -> Path | None:
    names = [n for n in _parse_sums(judge_sums) if n.startswith(SPEC_PREFIX)]
    return Path(names[0][len(SPEC_PREFIX) :]) if len(names) == 1 else None


def frozen_judge_problem(out_dir: Path) -> str | None:
    """Why the frozen judge sources / specification no longer match (None: they do)."""
    path = out_dir / JUDGE_SUMS
    if not path.is_file():
        return f"{JUDGE_SUMS} absent (imua_check.py freeze)"
    spec = frozen_spec_path(path)
    if spec is None:
        return f"{JUDGE_SUMS} has no single {SPEC_PREFIX} line"
    if not spec.is_file():
        return f"frozen specification {spec} absent"
    frozen, current = _parse_sums(path), {}
    for text in judge_sums_text(spec).splitlines():
        digest, name = text.split(maxsplit=1)
        current[name] = digest
    changed = sorted(n for n in {*frozen, *current} if frozen.get(n) != current.get(n))
    return (
        None
        if not changed
        else f"judge sources / specification differ from {JUDGE_SUMS}: {changed}"
    )


def check_frozen(out_dir: Path) -> dict:
    """The key file, the judge sources and the specification against their frozen sha256 files.

    Raises:
        InputError: A missing frozen file or another sha256.
    """
    keys_path, keys_sums = out_dir / KEYS_FILE, out_dir / KEYS_SUMS
    for path in (keys_path, keys_sums):
        if not path.is_file():
            raise InputError(f"{path.name} not in {out_dir} (imua_check.py freeze)")
    if _parse_sums(keys_sums).get(KEYS_FILE) != sha256_of(keys_path):
        raise InputError(f"{KEYS_FILE} differs from {KEYS_SUMS}")
    problem = frozen_judge_problem(out_dir)
    if problem is not None:
        raise InputError(problem)
    jobs = json.loads(keys_path.read_text(encoding="utf-8"))["jobs"]
    return {
        "jobs": jobs,
        "keys_sha256": sha256_of(keys_path),
        "judge_sums": _parse_sums(out_dir / JUDGE_SUMS),
    }


# --- run identity --------------------------------------------------------------------------
def run_sums_problems(out_dir: Path) -> list[str]:
    """``SHA256SUMS`` of the run (written by ``imua_check.py`` at the end of a full run)."""
    path = out_dir / RUN_SUMS
    if not path.is_file():
        return [f"{RUN_SUMS} absent (the run did not finish)"]
    problems = []
    listed = _parse_sums(path)
    for arm in ARMS:
        if result_name(arm) not in listed:
            problems.append(f"{RUN_SUMS} does not list {result_name(arm)}")
    for name, digest in listed.items():
        target = out_dir / name
        if not target.is_file():
            problems.append(f"{name} listed in {RUN_SUMS} is absent")
        elif sha256_of(target) != digest:
            problems.append(f"{name} differs from {RUN_SUMS}")
    return problems


def run_record_problems(out_dir: Path) -> tuple[list[str], list[str]]:
    """Every run record: one git HEAD, ``is_clean`` true. Returns (problems, heads)."""
    records = sorted(out_dir.glob(RUN_RECORD_GLOB))
    if not records:
        return [f"no {RUN_RECORD_GLOB} in {out_dir}"], []
    problems, heads = [], []
    for path in records:
        git = json.loads(path.read_text(encoding="utf-8")).get("git") or {}
        if not git.get("head"):
            problems.append(f"{path.name}: no git HEAD ({git.get('git_error')})")
            continue
        heads.append(git["head"])
        if git.get("is_clean") is not True:
            problems.append(f"{path.name}: is_clean {git.get('is_clean')}")
    if len(set(heads)) > 1:
        problems.append(f"run records of several commits: {sorted(set(heads))}")
    return problems, sorted(set(heads))


def result_name(arm: str) -> str:
    return f"imua_check_{arm}.jsonl"


def read_arm(out_dir: Path, arm: str, keys: list[str]) -> tuple[dict[str, dict], list[str]]:
    """The lines of one arm by job key, and the problems (missing, repeated, error lines)."""
    import run_v5

    path = out_dir / result_name(arm)
    if not path.is_file():
        return {}, [f"{path.name} absent"]
    lines: dict[str, dict] = {}
    problems = []
    for text in path.read_text(encoding="utf-8").splitlines():
        if not text.strip():
            continue
        line = json.loads(text)
        key = run_v5.job_key(line["job"])
        if "error" in line:
            problems.append(f"{arm} {key}: error line {str(line['error'])[:120]}")
            continue
        if key in lines:
            problems.append(f"{arm} {key}: two lines")
        lines[key] = line
    missing = [k for k in keys if k not in lines]
    extra = [k for k in lines if k not in set(keys)]
    problems += [f"{arm} {k}: no line" for k in missing]
    problems += [f"{arm} {k}: not a frozen key" for k in extra]
    return lines, problems


def line_setting_problems(arm: str, line: dict) -> list[str]:
    """The tag / ``imu_sensor`` of a line must be the arm's; G5 inputs must be there."""
    from outrigger_sim.hydraulics.v5_options import is_imu_attitude_tag

    tag, sensor = line.get("controller_tag"), line.get("imu_sensor")
    problems = []
    if arm == CHECKED_ARM:
        if not is_imu_attitude_tag(tag):
            problems.append(f"tag {tag} has no _IMUA")
        if not isinstance(sensor, dict) or sensor.get("gains_preset") != IMUA_GAINS:
            problems.append(f"imu_sensor {sensor} is not gains {IMUA_GAINS}")
    else:
        if tag is None or is_imu_attitude_tag(tag):
            problems.append(f"tag {tag} is not a full-IMU tag")
        if sensor is not None:
            problems.append("R0 line with imu_sensor")
    g5 = line.get(G5_KEY)
    if not isinstance(g5, dict) or not set(G5_FIELDS) <= set(g5):
        problems.append(f"no {G5_KEY} with {G5_FIELDS}")
    return problems


# --- line values ---------------------------------------------------------------------------
def _ending(line: dict) -> list[str]:
    reasons = []
    if str(line.get("final_phase")).lower() in ENDING_PHASES:
        reasons.append(f"final {line.get('final_phase')}")
    if _t_ready(line) is None:
        reasons.append("no READY")
    return reasons


def _end_attitude_deg(line: dict) -> float | None:
    end = ((line.get("values") or {}).get("attitude") or {}).get("end_abs_deg")
    if not isinstance(end, dict) or not {"roll", "pitch"} <= set(end):
        return None
    if end["roll"] is None or end["pitch"] is None:
        return None
    return max(abs(float(end["roll"])), abs(float(end["pitch"])))


def _min_force_kN(line: dict) -> float | None:
    after = ((line.get("values") or {}).get("forces") or {}).get("after_liftoff")
    if not isinstance(after, dict) or after.get("min_kN") is None:
        return None
    return float(after["min_kN"])


def _t_ready(line: dict) -> float | None:
    return ((line.get("values") or {}).get("times") or {}).get("t_first_ready_s")


def _condition(
    rows: list[dict],
    fails: list[dict],
    undecided: list[dict],
    not_applied: list[dict],
    **extra: Any,
) -> dict:
    """A condition's state: fail before 판정 불가 before pass; 0 applied rows is 판정 불가."""
    applied = len(rows)
    judged = applied - len(undecided)
    if fails:
        status = FAIL
    elif undecided or applied == 0 or judged <= 0:
        status = NOT_JUDGEABLE
    else:
        status = PASS
    return {
        "status": status,
        "applied_rows": applied,
        "judged_rows": judged,
        "failures": fails,
        "not_judgeable_rows": undecided,
        "not_applied": not_applied,
        "rows": rows,
        **extra,
    }


# --- G1 .. G6 ------------------------------------------------------------------------------
def g1(pairs: dict[str, dict[str, dict]]) -> dict:
    rows, fails, exceptions = [], [], []
    for key, pair in pairs.items():
        checked, reference = _ending(pair[CHECKED_ARM]), _ending(pair[REFERENCE_ARM])
        row = {"key": key, CHECKED_ARM: checked, REFERENCE_ARM: reference}
        rows.append(row)
        if checked and reference:
            exceptions.append(row)
        elif checked:
            fails.append(row)
    return _condition(rows, fails, [], [], exceptions_same_in_R0=exceptions)


def g2(pairs: dict[str, dict[str, dict]]) -> dict:
    """Revision 1: the A-v5 lines that end in READY only; R0 is a record."""
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        checked = pair[CHECKED_ARM]
        row = {
            "key": key,
            "A_final_phase": checked.get("final_phase"),
            "A_end_deg": _end_attitude_deg(checked),
            "R0_end_deg": _end_attitude_deg(pair[REFERENCE_ARM]),
        }
        if str(checked.get("final_phase")).lower() != READY_PHASE:
            not_applied.append({**row, "reason": "A-v5 does not end in READY (G1)"})
            continue
        rows.append(row)
        if row["A_end_deg"] is None:
            undecided.append({**row, "reason": "no values.attitude.end_abs_deg"})
        elif row["A_end_deg"] + ATTITUDE_MARGIN_DEG > ATTITUDE_LIMIT_DEG + COMPARE_EPS:
            fails.append(row)
    return _condition(rows, fails, undecided, not_applied)


def g3(pairs: dict[str, dict[str, dict]]) -> dict:
    from judge4368_common import F_MIN_PLUS_5KN_N

    mark_kN = F_MIN_PLUS_5KN_N / 1e3
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        reference = _min_force_kN(pair[REFERENCE_ARM])
        checked = _min_force_kN(pair[CHECKED_ARM])
        row = {
            "key": key,
            "R0_min_kN": reference,
            "A_min_kN": checked,
            "pair_diff_kN": None if None in (reference, checked) else checked - reference,
        }
        if reference is None or reference < mark_kN - COMPARE_EPS:
            not_applied.append({**row, "reason": "R0 below F_min + 5 kN (record)"})
            continue
        rows.append(row)
        if checked is None:
            undecided.append({**row, "reason": "no A-v5 forces.after_liftoff.min_kN"})
        elif (
            checked < mark_kN - COMPARE_EPS
            or row["pair_diff_kN"] < -PAIR_FORCE_DROP_KN - COMPARE_EPS
        ):
            fails.append(row)
    return _condition(rows, fails, undecided, not_applied, mark_kN=mark_kN)


def u9_summary(lines: list[dict], result_path: Path) -> dict:
    """``u9_judge_4368`` per key and class of one arm's 42 U-9 lines (T4h: the arm's folder)."""
    import judge4368_common as common
    import u9_judge_4368 as u9

    u9_lines = [line for line in lines if u9.is_u9_line(line)]
    folders = tuple(common.t4h_folders(result_path, u9_lines))
    keys = u9.per_key([(line, folders) for line in u9_lines])
    return {"n_lines": len(u9_lines), "keys": keys, "class": u9.classification(keys)}


def _u9_key_name(entry: dict) -> str:
    return f"{entry['case']}|{entry['eps']}"


def _u9_row(entry: dict) -> dict:
    return {
        "key": _u9_key_name(entry),
        "T1": entry["T1"],
        "T3a_max_delta_deg": entry["T3a"]["max_delta_deg"],
        "T3a_pass": entry["T3a"]["pass"],
        "T3b_pass": entry["T3b"]["pass"],
        "T3c_delta_deg": entry["T3c"]["delta_deg"],
        "T3c_pass": entry["T3c"]["pass"],
        "T4_value_s": entry["T4"]["value_s"],
        "T4_limit_s": entry["T4"]["limit_s"],
        "T4_pass": entry["T4"]["pass"],
        "T5_ready_delay_s": _ready_delay(entry),
    }


def _u9_key_failures(row: dict) -> list[str]:
    items = []
    if row["T1"]["VB0.85"] == "pass" and row["T1"]["VB0.8"] == "fail":
        items.append("T1 saturation-caused")
    for name in ("T3a", "T3b", "T3c", "T4"):
        if not row[f"{name}_pass"]:
            items.append(name)
    back = row["T4_value_s"]
    if back is None or back > min(row["T4_limit_s"], E5_CEILING_S) + COMPARE_EPS:
        items.append("E5 > min(T4 limit, 40 s)")
    return items


def g4(reference: dict, checked: dict) -> dict:
    """Revision 1 G4 from the two :func:`u9_summary` results (R0: records)."""
    rows, fails, undecided = [], [], []
    for arm, summary in ((REFERENCE_ARM, reference), (CHECKED_ARM, checked)):
        if summary["n_lines"] != EXPECTED_U9_LINES:
            undecided.append({"arm": arm, "reason": f"{summary['n_lines']} U-9 lines"})
    for entry in checked["keys"]:
        if "missing_settings" in entry:
            undecided.append(
                {"key": _u9_key_name(entry), "reason": f"missing {entry['missing_settings']}"}
            )
            continue
        row = _u9_row(entry)
        rows.append(row)
        if {"stop", "판정 불가"} & set(row["T1"].values()):
            undecided.append({**row, "reason": f"T1 {row['T1']}"})
            continue
        fails += [{**row, "item": item} for item in _u9_key_failures(row)]
    checked_class = checked["class"]["class"]
    if checked_class == FAILING_U9_CLASS:
        fails.append({"item": f"class {checked_class}", "A_class": checked["class"]})
    reference_rows = [_u9_row(e) for e in reference["keys"] if "T1" in e]
    return _condition(
        rows,
        fails,
        undecided,
        [],
        A_class=checked["class"],
        R0_class=reference["class"],
        R0_rows=reference_rows,
    )


def _ready_delay(entry: dict) -> float | None:
    low, high = entry["VB0.8"]["t_ready"], entry["VB0.85"]["t_ready"]
    return None if None in (low, high) else low - high


def g5a(pairs: dict[str, dict[str, dict]]) -> dict:
    """Revision 1: reversals before the first DONE, four-leg sum <= R0 sum + 4."""
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        checked = pair[CHECKED_ARM][G5_KEY]["n_rev_pre_done_by_leg"]
        reference = pair[REFERENCE_ARM][G5_KEY]["n_rev_pre_done_by_leg"]
        row = {
            "key": key,
            "A_by_leg": checked,
            "R0_by_leg": reference,
            "A_sum": None if checked is None else sum(checked),
            "R0_sum": None if reference is None else sum(reference),
        }
        if checked is None:
            not_applied.append({**row, "reason": "no DONE in A-v5 (G1)"})
            continue
        rows.append(row)
        if reference is None:
            undecided.append({**row, "reason": "no DONE in R0"})
        elif row["A_sum"] > row["R0_sum"] + REVERSAL_ALLOWANCE_SUM:
            fails.append(row)
    return _condition(rows, fails, undecided, not_applied)


def g5b(pairs: dict[str, dict[str, dict]]) -> dict:
    """Revision 1: zero commands after the last READY entry; re-levels <= R0 + 1."""
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        checked, reference = pair[CHECKED_ARM][G5_KEY], pair[REFERENCE_ARM][G5_KEY]
        row = {
            "key": key,
            "A_tail_max_abs_command_m_s": checked["ready_tail_max_abs_command_m_s"],
            "A_relevels": checked["n_ready_relevels"],
            "R0_relevels": reference["n_ready_relevels"],
            "R0_has_ready": reference["t_last_ready_entry_s"] is not None,
        }
        if checked["t_last_ready_entry_s"] is None:
            not_applied.append({**row, "reason": "no READY in A-v5 (G1)"})
            continue
        rows.append(row)
        tail = row["A_tail_max_abs_command_m_s"]
        if tail is None or tail > ZERO_COMMAND_M_S:
            fails.append({**row, "item": "leg command not 0 after the last READY"})
        if row["A_relevels"] > 0:
            if not row["R0_has_ready"]:
                undecided.append({**row, "reason": "A-v5 re-levels, R0 has no READY"})
            elif row["A_relevels"] > row["R0_relevels"] + RELEVEL_ALLOWANCE:
                fails.append({**row, "item": "re-levels after READY > R0 + 1"})
    return _condition(rows, fails, undecided, not_applied)


def g6(pairs: dict[str, dict[str, dict]]) -> dict:
    """Record only."""
    rows, differences = [], []
    for key, pair in pairs.items():
        reference, checked = _t_ready(pair[REFERENCE_ARM]), _t_ready(pair[CHECKED_ARM])
        difference = None if None in (reference, checked) else checked - reference
        job = pair[CHECKED_ARM]["job"]
        is_s5_low = (
            job.get("u9_metrics")
            and job.get("case") == "S5"
            and job.get("eta_v") is not None
            and float(job["eta_v"]) == 0.80
        )
        over = None
        if is_s5_low:
            over = {
                arm: (t is None or t > SOIL_READY_LIMIT_S)
                for arm, t in ((REFERENCE_ARM, reference), (CHECKED_ARM, checked))
            }
        rows.append(
            {
                "key": key,
                "R0_t_ready_s": reference,
                "A_t_ready_s": checked,
                "diff_s": difference,
                "S5_eta080_over_100s": over,
            }
        )
        if difference is not None:
            differences.append(difference)
    return {
        "status": "record",
        "rows": rows,
        "n_pairs": len(differences),
        "diff_median_s": statistics.median(differences) if differences else None,
        "diff_max_s": max(differences) if differences else None,
    }


# --- judgement -----------------------------------------------------------------------------
def judge(out_dir: Path) -> dict:
    """The whole judgement of one ``imua_check`` output folder."""
    import run_v5

    frozen = check_frozen(out_dir)
    keys = [run_v5.job_key(job) for job in frozen["jobs"]]
    problems = []
    if len(set(keys)) != EXPECTED_KEYS:
        problems.append(f"{len(set(keys))} frozen keys, {EXPECTED_KEYS} expected")
    problems += run_sums_problems(out_dir)
    record_problems, heads = run_record_problems(out_dir)
    problems += record_problems
    arms = {}
    for arm in ARMS:
        lines, arm_problems = read_arm(out_dir, arm, keys)
        problems += arm_problems
        for key, line in lines.items():
            problems += [f"{arm} {key}: {p}" for p in line_setting_problems(arm, line)]
        arms[arm] = lines
    report: dict[str, Any] = {
        "out_dir": str(out_dir),
        "git_heads": heads,
        "keys_sha256": frozen["keys_sha256"],
        "judge_sums": frozen["judge_sums"],
        "input_problems": problems,
        "lines": {arm: len(arms[arm]) for arm in ARMS},
    }
    if problems:
        report["status"] = NOT_JUDGEABLE
        return report
    pairs = {key: {arm: arms[arm][key] for arm in ARMS} for key in keys}
    summaries = {
        arm: u9_summary(list(arms[arm].values()), out_dir / result_name(arm)) for arm in ARMS
    }
    conditions = {
        "G1": g1(pairs),
        "G2": g2(pairs),
        "G3": g3(pairs),
        "G4": g4(summaries[REFERENCE_ARM], summaries[CHECKED_ARM]),
        "G5a": g5a(pairs),
        "G5b": g5b(pairs),
    }
    report["conditions"] = conditions
    report["G6"] = g6(pairs)
    states = [condition["status"] for condition in conditions.values()]
    report["status"] = (
        FAIL if FAIL in states else NOT_JUDGEABLE if NOT_JUDGEABLE in states else PASS
    )
    return report


def _summary_line(report: dict, report_path: Path) -> dict:
    conditions = report.get("conditions") or {}
    return {
        "status": report["status"],
        "conditions": {name: c["status"] for name, c in conditions.items()},
        "applied_rows": {name: c["applied_rows"] for name, c in conditions.items()},
        "judged_rows": {name: c["judged_rows"] for name, c in conditions.items()},
        "input_problems": len(report["input_problems"]),
        "lines": report["lines"],
        "report": str(report_path),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args(argv)
    report_path = args.report or args.out_dir / REPORT_NAME
    try:
        if report_path.exists():
            raise InputError(f"{report_path} exists (a judgement is never overwritten)")
        report = judge(args.out_dir)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
        print(json.dumps(_summary_line(report, report_path)))
        return 0 if report["status"] == PASS else 1
    except (InputError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"input error: {type(exc).__name__}: {exc}", file=sys.stderr)
        print(json.dumps({"status": "input_error", "error": str(exc)}))
        return 2
    except Exception as exc:  # a tool error must not read as a judged failure (exit 1)
        print(f"tool error: {type(exc).__name__}: {exc}", file=sys.stderr)
        print(json.dumps({"status": "tool_error", "error": f"{type(exc).__name__}: {exc}"}))
        return 3


if __name__ == "__main__":
    sys.exit(main())
