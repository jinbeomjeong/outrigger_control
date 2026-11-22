"""G1 .. G6 of the v5 A-type IMU confirmation runs (``imua_check.py``), fixed before the results.

Specification: ``06_analysis/02_control/imu_attitude_only/v5_gain/imua_check_spec.md``
(control-expert, 2026-11-22). It is an exploration gate, not a sealed judgement. The 50 keys run
in two arms of one commit: ``R0`` (the full IMU) and ``A-v5`` (inclinometer, gains ``v5_A``).
Every condition is judged on the A-v5 line of a key against the R0 line of the same key; the R0
values are kept beside it as records.

  G1  No A-v5 line ends in FAULT or IDLE or has no READY (``final_phase`` ``fault`` / ``idle``,
      ``values.times.t_first_ready_s`` None). A key whose R0 line has such an ending too is an
      exception, listed apart and not counted.
  G2  On every A-v5 line the end attitude max(|roll|, |pitch|) of
      ``values.attitude.end_abs_deg`` + 0.02 deg <= 0.2 deg. The spec gives G2 no R0
      exception (unlike G1): a row where R0 is over the limit too still fails and carries
      ``R0_also_over`` (the stored 436.8 S8 VB safe-stop line is such a row).
  G3  On every key whose R0 line has the minimum leg force after lift-off
      (``values.forces.after_liftoff.min_kN``) >= F_min + 5 kN (14.414589 kN): the A-v5 value
      is >= 14.414589 kN too and A-v5 - R0 >= -5 kN. Other keys are records.
  G4  U-9 (``u9_judge_4368.per_key`` / ``classification``, the T1 .. T5 definitions of
      ``u9_targeted_rules_rev1.md``) on the 42 U-9 lines of each arm: the R0 class is A
      (otherwise the reference is not there: 판정 불가), the A-v5 class is A, every A-v5 key has
      T3a ``max_delta_deg`` <= 0.10 deg and T4 ``value_s`` <= 40 s. A T1 ``stop`` / ``판정 불가``
      or a key without its three settings is 판정 불가. T5 (READY delay) is a record.
  G5  No oscillation: per key, the sign reversals of the 10 Hz leg commands in the 10 s before
      the first DONE (A-v5) <= the R0 count + 2, and every A-v5 leg command is 0 (|u| <= 1e-6
      m/s, the ``run_m1.command_stats`` zero) over the last 20 s of the run. The inputs are
      ``imua_check_g5`` of each line (:func:`g5_inputs`, computed in the run worker). A key
      where neither arm has a DONE is an exception; one arm without a DONE is 판정 불가.
  G6  Record only: the READY time pair difference A-v5 - R0 (median, max, per key) and, for the
      U-9 S5 eta_v 0.80 lines, whether the first READY is later than 100 s.

Before the conditions (any defect makes the whole judgement 판정 불가, never a pass):
the key file and the judge sources match their frozen sha256 files (``imua_check_keys.sha256``,
``imua_check_judge.sha256``; a mismatch is an input error, exit 2); ``SHA256SUMS`` of the run
matches the result files; every run record has the same git HEAD and ``is_clean`` true; each arm
has exactly one line per key (50), no error line; R0 tags have no ``_IMUA`` and no
``imu_sensor``, A-v5 tags end in ``_IMUA`` with ``imu_sensor`` gains ``v5_A``; every line has
``imua_check_g5``. A condition with 0 judged rows is 판정 불가.

Status and exit codes (stdout last line: JSON with ``status``, counts and the report path only):

| status          | exit | meaning                                                         |
|-----------------|------|-----------------------------------------------------------------|
| ``pass``        | 0    | G1 .. G5 pass (G6 recorded)                                     |
| ``fail``        | 1    | a G1 .. G5 failure: back to control-expert before the bundle    |
| ``not_judgeable``| 1   | an input defect, or a condition without judged rows             |
| (input error)   | 2    | missing / changed frozen files, an existing report              |
| (tool error)    | 3    | an unexpected exception of this tool                            |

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

ATTITUDE_LIMIT_DEG = 0.2
ATTITUDE_MARGIN_DEG = 0.02
FORCE_MARGIN_KN = 5.0
PAIR_FORCE_DROP_KN = 5.0
T3A_LIMIT_DEG = 0.10
T4_LIMIT_S = 40.0
REQUIRED_U9_CLASS = "A"
PRE_DONE_WINDOW_S = 10.0
END_WINDOW_S = 20.0
REVERSAL_ALLOWANCE = 2
ZERO_COMMAND_M_S = 1e-6
"""``run_m1.command_stats``: a 10 Hz leg command at or below this is zero."""
SOIL_READY_LIMIT_S = 100.0
COMPARE_EPS = 1e-9
ENDING_PHASES = ("fault", "idle")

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
def _sign_reversals(commands: np.ndarray) -> int:
    """Sign reversals summed over the legs, the ``run_m1.command_stats`` rule."""
    total = 0
    for leg in range(commands.shape[1]):
        column = commands[:, leg]
        sign = np.sign(np.where(np.abs(column) > ZERO_COMMAND_M_S, column, 0.0))
        nonzero = sign[sign != 0.0]
        total += int((nonzero[1:] != nonzero[:-1]).sum())
    return total


def g5_inputs(series: dict) -> dict:
    """G5 inputs of one run from its 10 Hz controller series (``t``, ``phase``, ``command``).

    Returns:
        ``t_first_done_s`` (None without DONE), ``n_rev_pre_done`` (reversals in
        [t_done - 10 s, t_done), None without DONE), ``n_periods_pre_done``, ``t_end_s``,
        ``end_max_abs_command_m_s`` (over t >= t_end - 20 s) and ``n_periods_end``.
    """
    t = np.asarray(series["t"], float)
    phase = np.asarray(series["phase"]).astype(str)
    commands = np.asarray(series["command"], float).reshape(-1, 4)
    out: dict[str, Any] = {
        "t_first_done_s": None,
        "n_rev_pre_done": None,
        "n_periods_pre_done": 0,
        "t_end_s": None,
        "end_max_abs_command_m_s": None,
        "n_periods_end": 0,
    }
    if t.size == 0:
        return out
    done = np.flatnonzero(phase == "done")
    if done.size:
        t_done = float(t[done[0]])
        window = (t >= t_done - PRE_DONE_WINDOW_S - COMPARE_EPS) & (t < t_done)
        out.update(
            t_first_done_s=round(t_done, 3),
            n_periods_pre_done=int(window.sum()),
            n_rev_pre_done=_sign_reversals(commands[window]),
        )
    t_end = float(t[-1])
    end = t >= t_end - END_WINDOW_S - COMPARE_EPS
    out.update(
        t_end_s=round(t_end, 3),
        n_periods_end=int(end.sum()),
        end_max_abs_command_m_s=float(np.abs(commands[end]).max()),
    )
    return out


# --- frozen inputs -------------------------------------------------------------------------
def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def judge_source_name(path: Path) -> str:
    return str(Path(path).relative_to(ROOT)).replace("\\", "/")


def judge_sums_text() -> str:
    """``imua_check_judge.sha256`` content: one ``<sha256>  <repo path>`` line per source."""
    return "".join(f"{sha256_of(p)}  {judge_source_name(p)}\n" for p in JUDGE_SOURCES)


def _parse_sums(path: Path) -> dict[str, str]:
    sums = {}
    for text in path.read_text(encoding="utf-8").splitlines():
        if text.strip():
            digest, name = text.split(maxsplit=1)
            sums[name.strip().lstrip("*")] = digest
    return sums


def check_frozen(out_dir: Path) -> dict:
    """The key file and the judge sources against their frozen sha256 files.

    Raises:
        InputError: A missing frozen file or another sha256.
    """
    keys_path, keys_sums, judge_sums = (
        out_dir / KEYS_FILE,
        out_dir / KEYS_SUMS,
        out_dir / JUDGE_SUMS,
    )
    for path in (keys_path, keys_sums, judge_sums):
        if not path.is_file():
            raise InputError(f"{path.name} not in {out_dir} (imua_check.py freeze)")
    if _parse_sums(keys_sums).get(KEYS_FILE) != sha256_of(keys_path):
        raise InputError(f"{KEYS_FILE} differs from {KEYS_SUMS}")
    frozen = _parse_sums(judge_sums)
    current = {judge_source_name(p): sha256_of(p) for p in JUDGE_SOURCES}
    if frozen != current:
        changed = sorted(n for n in {*frozen, *current} if frozen.get(n) != current.get(n))
        raise InputError(f"judge sources differ from {JUDGE_SUMS}: {changed}")
    jobs = json.loads(keys_path.read_text(encoding="utf-8"))["jobs"]
    return {"jobs": jobs, "keys_sha256": sha256_of(keys_path), "judge_sources_sha256": current}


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
    if not isinstance(line.get(G5_KEY), dict):
        problems.append(f"no {G5_KEY}")
    return problems


# --- line values ---------------------------------------------------------------------------
def _ending(line: dict) -> list[str]:
    reasons = []
    if str(line.get("final_phase")).lower() in ENDING_PHASES:
        reasons.append(f"final {line.get('final_phase')}")
    if ((line.get("values") or {}).get("times") or {}).get("t_first_ready_s") is None:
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


def _condition(rows: list[dict], fails: list[dict], undecided: list[dict], **extra: Any) -> dict:
    """A condition's state: fail before 판정 불가 before pass; no judged row is 판정 불가."""
    judged = len(rows) - len(undecided)
    if fails:
        status = FAIL
    elif undecided or judged <= 0:
        status = NOT_JUDGEABLE
    else:
        status = PASS
    return {
        "status": status,
        "judged_rows": judged,
        "failures": fails,
        "not_judgeable_rows": undecided,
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
    return _condition(rows, fails, [], exceptions_same_in_R0=exceptions)


def g2(pairs: dict[str, dict[str, dict]]) -> dict:
    rows, fails, undecided = [], [], []
    for key, pair in pairs.items():
        value = _end_attitude_deg(pair[CHECKED_ARM])
        reference = _end_attitude_deg(pair[REFERENCE_ARM])
        row = {
            "key": key,
            "A_end_deg": value,
            "R0_end_deg": reference,
            "R0_also_over": reference is not None and _is_over_end_limit(reference),
        }
        rows.append(row)
        if value is None:
            undecided.append({**row, "reason": "no values.attitude.end_abs_deg"})
        elif _is_over_end_limit(value):
            fails.append(row)  # the spec has no R0 exception for G2 (R0_also_over: record)
    return _condition(rows, fails, undecided)


def _is_over_end_limit(end_deg: float) -> bool:
    return end_deg + ATTITUDE_MARGIN_DEG > ATTITUDE_LIMIT_DEG + COMPARE_EPS


def g3(pairs: dict[str, dict[str, dict]]) -> dict:
    from judge4368_common import F_MIN_PLUS_5KN_N

    mark_kN = F_MIN_PLUS_5KN_N / 1e3
    rows, fails, undecided, records = [], [], [], []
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
            records.append(row)  # R0 does not satisfy: not a G3 row
            continue
        rows.append(row)
        if checked is None:
            undecided.append({**row, "reason": "no A-v5 forces.after_liftoff.min_kN"})
        elif (
            checked < mark_kN - COMPARE_EPS
            or row["pair_diff_kN"] < -PAIR_FORCE_DROP_KN - COMPARE_EPS
        ):
            fails.append(row)
    return _condition(rows, fails, undecided, mark_kN=mark_kN, records_R0_below_mark=records)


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


def g4(reference: dict, checked: dict) -> dict:
    """G4 from the two :func:`u9_summary` results."""
    rows, fails, undecided = [], [], []
    for arm, summary in ((REFERENCE_ARM, reference), (CHECKED_ARM, checked)):
        if summary["n_lines"] != EXPECTED_U9_LINES:
            undecided.append({"arm": arm, "reason": f"{summary['n_lines']} U-9 lines"})
    reference_class = reference["class"]["class"]
    checked_class = checked["class"]["class"]
    if reference_class != REQUIRED_U9_CLASS:
        undecided.append(
            {"arm": REFERENCE_ARM, "reason": f"R0 class {reference_class}: no class A reference"}
        )
    for entry in checked["keys"]:
        name = _u9_key_name(entry)
        if "missing_settings" in entry:
            undecided.append({"key": name, "reason": f"missing {entry['missing_settings']}"})
            continue
        t1 = entry["T1"]
        row = {
            "key": name,
            "T1": t1,
            "T3a_max_delta_deg": entry["T3a"]["max_delta_deg"],
            "T4_value_s": entry["T4"]["value_s"],
            "T5_ready_delay_s": _ready_delay(entry),
        }
        rows.append(row)
        if {"stop", "판정 불가"} & set(t1.values()):
            undecided.append({**row, "reason": f"T1 {t1}"})
            continue
        delta, back = row["T3a_max_delta_deg"], row["T4_value_s"]
        if delta is not None and delta > T3A_LIMIT_DEG + COMPARE_EPS:
            fails.append({**row, "item": "T3a"})
        if back is None or back > T4_LIMIT_S + COMPARE_EPS:
            fails.append({**row, "item": "T4"})
    if checked_class != REQUIRED_U9_CLASS:
        fails.append({"item": "class", "A_class": checked_class, "R0_class": reference_class})
    reference_rows = [
        {
            "key": _u9_key_name(e),
            "T3a_max_delta_deg": e["T3a"]["max_delta_deg"],
            "T4_value_s": e["T4"]["value_s"],
            "T1": e["T1"],
        }
        for e in reference["keys"]
        if "T1" in e
    ]
    return _condition(
        rows,
        fails,
        undecided,
        A_class=checked["class"],
        R0_class=reference["class"],
        R0_rows=reference_rows,
    )


def _ready_delay(entry: dict) -> float | None:
    low, high = entry["VB0.8"]["t_ready"], entry["VB0.85"]["t_ready"]
    return None if None in (low, high) else low - high


def g5(pairs: dict[str, dict[str, dict]]) -> dict:
    rows, fails, undecided, exceptions = [], [], [], []
    for key, pair in pairs.items():
        checked, reference = pair[CHECKED_ARM][G5_KEY], pair[REFERENCE_ARM][G5_KEY]
        row = {"key": key, "A": checked, "R0": reference}
        rows.append(row)
        end_max = checked.get("end_max_abs_command_m_s")
        if end_max is None:
            undecided.append({**row, "reason": "no end window"})
            continue
        if end_max > ZERO_COMMAND_M_S:
            fails.append({**row, "item": "end 20 s leg command not 0"})
        n_checked, n_reference = checked.get("n_rev_pre_done"), reference.get("n_rev_pre_done")
        if n_checked is None and n_reference is None:
            exceptions.append(row)
        elif n_checked is None or n_reference is None:
            undecided.append({**row, "reason": "a DONE in one arm only"})
        elif n_checked > n_reference + REVERSAL_ALLOWANCE:
            fails.append({**row, "item": "reversals before the first DONE"})
    return _condition(rows, fails, undecided, exceptions_no_done_in_both=exceptions)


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
        rows.append(
            {
                "key": key,
                "R0_t_ready_s": reference,
                "A_t_ready_s": checked,
                "diff_s": difference,
                "S5_eta080_over_100s": (
                    None
                    if not is_s5_low
                    else {
                        arm: (t is None or t > SOIL_READY_LIMIT_S)
                        for arm, t in ((REFERENCE_ARM, reference), (CHECKED_ARM, checked))
                    }
                ),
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
        "judge_sources_sha256": frozen["judge_sources_sha256"],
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
        "G5": g5(pairs),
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
