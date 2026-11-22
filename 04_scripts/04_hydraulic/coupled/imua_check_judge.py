"""G0 .. G7 of the v5 A-type IMU confirmation runs (``imua_check.py``), fixed before the results.

Specifications (control-expert, 2026-11-22; exploration gates, not sealed judgements):
``06_analysis/02_control/imu_attitude_only/v5_gain/imua_check_spec.md`` with revision 1
("개정 1 (결과 전)") and revision 2 ("개정 2 (결과 뒤)", written after the A-v5 results;
revision 1 is kept as ``imua_check_spec.rev1_ca5384ab.md``), and ``imua_a2_spec.md`` (the
``v5_A2`` check, G0 and G7; its addition 1 "## 추가 1 (A-v5 결과 뒤, v5_A2 결과 전", written after
the A-v5 results and before the v5_A2 results, adds G4d). The 50 keys run in two arms of one
commit: ``R0`` (the full IMU) and the checked arm (``A-v5`` with gains ``v5_A``, or ``A2`` with
``v5_A2``). Every condition is judged on the checked line of a key against the R0 line of the
same key; R0 values are records. Each condition reports ``applied_rows`` and ``not_applied``; a
condition with 0 judged rows is 판정 불가.

Profiles (``--profile``; ``--revision 1 / 2`` = ``rev1`` / ``rev2``, default ``rev2``):

| profile | G4 E5 bound               | G5b                                   | G4d          |
|---------|---------------------------|---------------------------------------|--------------|
| rev1    | E5 <= min(T4 limit, 40 s) | |u| <= 1e-6 from the last READY entry | not_in_spec  |
| rev2    | E5 <= T4 limit (+1e-9)    | READY tail window, then |u| <= 1e-6   | not_in_spec  |
| a2.r1   | as rev2                   | as rev2                               | judged       |

| profile | frozen file                     | report                           | headings |
|---------|---------------------------------|----------------------------------|----------|
| rev1    | imua_check_judge.sha256         | imua_check_judgement.json        | 1        |
| rev2    | imua_check_judge_rev2.sha256    | imua_check_judgement_rev2.json   | 1, 2     |
| a2.r1   | imua_check_judge_a2.r1.sha256   | imua_check_judgement_a2.r1.json  | 1, 2; A1 |

Headings: revision 1 / 2 of ``imua_check_spec.md`` (the first ``--spec``); A1 = addition 1 of
``imua_a2_spec.md`` (the second ``--spec``).

``rev2`` is the A-v5 re-judgement; ``a2.r1`` is the frozen form of the ``v5_A2`` run (the
earlier ``imua_check_a2/imua_check_judge_rev2.sha256`` stays as it was and is not used).
A ``not_in_spec`` G4d is written into the report and left out of the status.

  G0  (with a pinned baseline, the ``v5_A2`` check) identity: the run identity checks below
      and the R0 ``commands_sha256`` of all 50 keys equal to the baseline R0 lines
      (``imua_check/imua_check_R0.jsonl``, verified against ``imua_check/SHA256SUMS``); any
      difference is a setting defect (``config_defect``) and nothing is judged.
  G1  No checked line ends in FAULT or IDLE or has no READY. A key whose R0 line has such an
      ending too is an exception, listed apart and not counted.
  G2  The checked lines whose last phase is READY: end attitude max(|roll|, |pitch|) + 0.02 deg
      <= 0.2 deg. Other lines are G1's. R0 values are records.
  G3  The keys whose R0 minimum leg force after lift-off is >= F_min + 5 kN (14.414589 kN): the
      checked value too, and checked - R0 >= -5 kN.
  G4  U-9 (``u9_judge_4368.per_key`` / ``classification``) of each arm's 42 U-9 lines. Per
      checked key: no saturation-caused T1 failure, T3a (k >= 3) <= 0.10 deg, T3b, T3c, and the
      E5 bound of the revision. Class A or B passes, C fails. A T1 ``stop`` / ``판정 불가`` or a
      key without its three settings is 판정 불가. R0 rows and class are records.
  G5a The keys whose checked line has a DONE: the four-leg sum of the 10 Hz command sign
      reversals in [t_DONE1 - 10 s, t_DONE1) <= the R0 sum + 4 (per-leg values recorded). An R0
      line without a DONE leaves the row 판정 불가.
  G5b The keys whose checked line has a READY (t_R = the last READY entry sample, itself not
      looked at: it still carries the previous phase's command, output delay d = 1).
      Revision 2: (a) in (t_R, t_R + 0.7 s) every non-zero command sample has the four legs
      equal (spread <= 1e-9 m/s) and 0 < u <= 0.25 v_max (+1e-9), the ``ready_heave`` tail;
      (b) in [t_R + 0.7 s, end] every |u| <= 1e-6 m/s; re-levels (READY -> LEVEL) <= R0 + 1.
      A line without the revision 2 fields is recomputed from its T4h record (``t_s``,
      ``phase``, ``command_m_s``); without one (V0) the row is 판정 불가.
  G4d (profile ``a2.r1``) A-type-only D rows: the 28 rows (U-9 (case, eps) x eta_v 0.85 /
      0.80) of the checked T1 (``per_key`` ``T1[setting]``) against the R0 T1 of the same row:

      | checked T1 | saturation-caused | R0 T1 | row                        |
      |------------|-------------------|-------|----------------------------|
      | pass       | -                 | any   | pass                       |
      | fail       | yes               | any   | pass (G4 (b) judges it)    |
      | fail       | no (D row)        | pass  | **fail**                   |
      | fail       | no (D row)        | fail  | pass, ``common_D_rows``    |
      | fail       | no (D row)        | other | 판정 불가                  |
      | other      | -                 | any   | 판정 불가                  |

      Saturation-caused: eta_v 0.80 with the checked eta_v 0.85 passing (U-9 4.1).

      A fail row fails G4d; else a 판정 불가 row (or 0 judged rows) makes it 판정 불가.
  G6  Record: the READY pair difference checked - R0 (median, max, per key) and the U-9 S5
      eta_v 0.80 READY > 100 s flags.
  G7  Record (with a pinned baseline): the READY difference checked - baseline A-v5 line
      (another commit; never judged).

Run identity (before the conditions): the key file, the judge sources, the specifications and
the baseline match the frozen sha256 file of the revision (a mismatch is an input error, exit
2); ``SHA256SUMS`` of the run matches its files; every run record has one git HEAD and
``is_clean`` true; each arm has exactly one line per key (50) and no error line; R0 tags have no
``_IMUA`` and no ``imu_sensor``; checked tags end in ``_IMUA`` with ``imu_sensor`` of the given
gains; the run records list the checked arm with these gains; every line has the G5a fields. A
defect is ``config_defect`` in revision 2 (G0) and ``not_judgeable`` in revision 1.

Status and exit codes (stdout last line: JSON with ``status``, counts and the report path only):

| status            | exit | meaning                                                       |
|-------------------|------|---------------------------------------------------------------|
| ``pass``          | 0    | every judged condition passes (G1 .. G5b, G4d in ``a2.r1``)   |
| ``fail``          | 1    | a failure: back to control-expert before the bundle           |
| ``config_defect`` | 1    | a G0 / identity defect (revision 2): nothing judged           |
| ``not_judgeable`` | 1    | a 판정 불가 row, a condition with 0 rows (rev 1: an identity defect) |
| (input error)     | 2    | missing / changed frozen files, an existing report or pin     |
| (tool error)      | 3    | an unexpected exception of this tool                          |

Precedence: fail > config_defect > not_judgeable > pass (G6, G7 are records; a
``not_in_spec`` G4d is not counted).

Usage (repo root, dynamics-dev or python-dev ``python.exe -I -B``):
  # pin a profile for an existing run folder (refused when its frozen file exists)
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check_judge.py --out-dir <dir> --pin
      --profile rev2 --spec <imua_check_spec.md> [--spec <more specs>] [--baseline <dir>]
  # judge (a frozen spec moved away: give a byte copy with --spec, matched by sha256)
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check_judge.py --out-dir <dir>
      [--profile rev2 --checked-arm A-v5 --gains v5_A | --profile a2.r1 --checked-arm A2
      --gains v5_A2] [--spec <copy>] [--report <json>]
  # dry tool check on stored results (no frozen judge file, no G0 / G7; --report required)
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check_judge.py --out-dir <imua_check>
      --profile a2.r1 --checked-arm A-v5 --gains v5_A --dry --report <json>
  Revision 1 cannot be re-run with this file: its frozen ``imua_check_judge.sha256`` pins the
  judge of commit bd06d56f (the original judgement file is the record).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

REFERENCE_ARM = "R0"
DEFAULT_CHECKED_ARM, DEFAULT_GAINS = "A-v5", "v5_A"
EXPECTED_KEYS = 50
EXPECTED_U9_LINES = 42
KEYS_FILE = "imua_check_keys.json"
KEYS_SUMS = "imua_check_keys.sha256"
RUN_SUMS = "SHA256SUMS"
RUN_RECORD_GLOB = "imua_check*.run.json"
G5_KEY = "imua_check_g5"

SPEC_RELATIVE = Path("06_analysis/02_control/imu_attitude_only/v5_gain/imua_check_spec.md")
SPEC_REVISION_MARK = "## 개정 1 (결과 전"
SPEC_REVISION2_MARK = "## 개정 2 (결과 뒤"
A2_ADDITION1_MARK = "## 추가 1 (A-v5 결과 뒤, v5_A2 결과 전"
SPEC_MARKS_OF = {1: (SPEC_REVISION_MARK,), 2: (SPEC_REVISION_MARK, SPEC_REVISION2_MARK)}
"""Headings the first frozen specification must hold for each revision."""


@dataclass(frozen=True)
class Profile:
    """One frozen judgement form: rules revision, frozen file, report and spec headings."""

    name: str
    revision: int
    sums_name: str
    report_name: str
    spec_marks: tuple[tuple[str, ...], ...]
    """Headings per frozen specification, in ``--spec`` order (more specs need none)."""
    has_g4d: bool = False


PROFILES: dict[str, Profile] = {
    "rev1": Profile(
        "rev1", 1, "imua_check_judge.sha256", "imua_check_judgement.json", (SPEC_MARKS_OF[1],)
    ),
    "rev2": Profile(
        "rev2",
        2,
        "imua_check_judge_rev2.sha256",
        "imua_check_judgement_rev2.json",
        (SPEC_MARKS_OF[2],),
    ),
    "a2.r1": Profile(
        "a2.r1",
        2,
        "imua_check_judge_a2.r1.sha256",
        "imua_check_judgement_a2.r1.json",
        (SPEC_MARKS_OF[2], (A2_ADDITION1_MARK,)),
        has_g4d=True,
    ),
}
"""``rev1``: the A-v5 run as judged first; ``rev2``: revision 2 (A-v5 re-judgement); ``a2.r1``:
revision 2 + G4d (``imua_a2_spec.md`` addition 1), the frozen form of the ``v5_A2`` run."""
PROFILE_OF_REVISION = {1: "rev1", 2: "rev2"}
JUDGE_SUMS_OF = {
    **{k: p.sums_name for k, p in PROFILES.items()},
    **{r: PROFILES[n].sums_name for r, n in PROFILE_OF_REVISION.items()},
}
REPORT_OF = {
    **{k: p.report_name for k, p in PROFILES.items()},
    **{r: PROFILES[n].report_name for r, n in PROFILE_OF_REVISION.items()},
}
JUDGE_SUMS = JUDGE_SUMS_OF[1]
"""Revision 1 frozen file (kept for the ``check`` set as it was run)."""
NOT_IN_SPEC = "not_in_spec"
SPEC_PREFIX = "spec:"
BASELINE_PREFIX = "baseline:"
"""Name prefixes in the frozen file (absolute paths): specifications, baseline SHA256SUMS."""

ATTITUDE_LIMIT_DEG = 0.2
ATTITUDE_MARGIN_DEG = 0.02
PAIR_FORCE_DROP_KN = 5.0
E5_CEILING_REV1_S = 40.0
"""Revision 1 only (removed by revision 2)."""
FAILING_U9_CLASS = "C"
PRE_DONE_WINDOW_S = 10.0
REVERSAL_ALLOWANCE_SUM = 4
RELEVEL_ALLOWANCE = 1
ZERO_COMMAND_M_S = 1e-6
"""``run_m1.command_stats``: a 10 Hz leg command at or below this is zero."""
V_MAX_M_S = 0.0209243016
"""YAML ``actuator.max_speed_m_s`` (checked by the tests against ``load_params``)."""
READY_TAIL_WINDOW_S = 0.7
"""Revision 2: 2 record-delay periods + 3 tail periods + 0.2 s settling."""
READY_TAIL_MAX_M_S = 0.25 * V_MAX_M_S
"""Revision 2: the ``ready_heave`` tail speed bound (0.25 v_max)."""
SHAPE_TOL_M_S = 1e-9
TIME_TOL_S = 1e-6
SOIL_READY_LIMIT_S = 100.0
COMPARE_EPS = 1e-9
ENDING_PHASES = ("fault", "idle")
READY_PHASE, LEVEL_PHASE, DONE_PHASE = "ready", "level", "done"
G5A_FIELDS = ("t_first_done_s", "n_rev_pre_done_by_leg", "t_last_ready_entry_s", "n_ready_relevels")
G5B_REV1_FIELDS = ("ready_tail_max_abs_command_m_s",)
G5B_REV2_FIELDS = (
    "ready_tail_shape_ok",
    "n_tail_shape_violations",
    "ready_post_tail_max_abs_command_m_s",
    "n_periods_post_tail",
)

PASS, FAIL, NOT_JUDGEABLE, CONFIG_DEFECT = "pass", "fail", "not_judgeable", "config_defect"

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
"""The files whose definitions the judgement uses (pinned by the frozen file)."""


class InputError(Exception):
    """Missing or changed frozen inputs (exit 2)."""


def profile_of(key) -> Profile:
    """The profile of a name (``rev1``, ``rev2``, ``a2.r1``), a revision number or a profile.

    Raises:
        InputError: An unknown key.
    """
    if isinstance(key, Profile):
        return key
    name = PROFILE_OF_REVISION.get(key, key)
    if name not in PROFILES:
        raise InputError(f"profile {key!r}: one of {tuple(PROFILES)} (or revision 1 / 2)")
    return PROFILES[name]


@dataclass(frozen=True)
class JudgeSetting:
    """What one judgement reads: the profile (revision) and the checked arm with its gains.

    ``profile`` None takes the plain profile of ``revision``; a profile sets the revision."""

    revision: int = 2
    checked_arm: str = DEFAULT_CHECKED_ARM
    gains: str = DEFAULT_GAINS
    profile: str | None = None

    def __post_init__(self) -> None:
        profile = profile_of(self.revision if self.profile is None else self.profile)
        object.__setattr__(self, "profile", profile.name)
        object.__setattr__(self, "revision", profile.revision)
        if self.checked_arm == REFERENCE_ARM:
            raise InputError("the checked arm cannot be R0")

    @property
    def arms(self) -> tuple[str, str]:
        return REFERENCE_ARM, self.checked_arm

    @property
    def form(self) -> Profile:
        return PROFILES[self.profile]

    @property
    def sums_name(self) -> str:
        return self.form.sums_name

    @property
    def report_name(self) -> str:
        return self.form.report_name


# --- G5 inputs (computed in the run worker, or from a T4h record) ---------------------------
def _sign_reversals_by_leg(commands: np.ndarray) -> list[int]:
    """Sign reversals per leg, the ``run_m1.command_stats`` rule."""
    counts = []
    for leg in range(commands.shape[1]):
        column = commands[:, leg]
        sign = np.sign(np.where(np.abs(column) > ZERO_COMMAND_M_S, column, 0.0))
        nonzero = sign[sign != 0.0]
        counts.append(int((nonzero[1:] != nonzero[:-1]).sum()))
    return counts


def _tail_shape_violations(commands: np.ndarray) -> int:
    """Revision 2 (a): non-zero samples that are not four equal values in (0, 0.25 v_max]."""
    violations = 0
    for sample in commands:
        if not np.any(np.abs(sample) > ZERO_COMMAND_M_S):
            continue
        is_equal = float(sample.max() - sample.min()) <= SHAPE_TOL_M_S
        is_in_band = sample.min() > 0.0 and sample.max() <= READY_TAIL_MAX_M_S + SHAPE_TOL_M_S
        violations += not (is_equal and is_in_band)
    return violations


def g5_inputs(series: dict) -> dict:
    """G5 inputs of one run from its 10 Hz controller series (``t``, ``phase``, ``command``).

    Returns:
        ``t_first_done_s`` / ``n_rev_pre_done_by_leg`` (reversals per leg in [t_DONE1 - 10 s,
        t_DONE1); None without DONE), ``n_periods_pre_done``, ``t_last_ready_entry_s``,
        ``n_ready_relevels`` (READY -> LEVEL), ``t_end_s``; revision 1
        ``ready_tail_max_abs_command_m_s`` / ``n_periods_ready_tail`` (from the last READY
        entry); revision 2 ``ready_tail_shape_ok`` / ``n_tail_shape_violations`` (window
        (t_R, t_R + 0.7 s)) and ``ready_post_tail_max_abs_command_m_s`` /
        ``n_periods_post_tail`` (window [t_R + 0.7 s, end]). The READY fields are None / 0
        without READY.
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
        "ready_tail_shape_ok": None,
        "n_tail_shape_violations": None,
        "ready_post_tail_max_abs_command_m_s": None,
        "n_periods_post_tail": 0,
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
        t_ready = float(t[start])
        tail = (t > t_ready + TIME_TOL_S) & (t < t_ready + READY_TAIL_WINDOW_S - TIME_TOL_S)
        post = t >= t_ready + READY_TAIL_WINDOW_S - TIME_TOL_S
        violations = _tail_shape_violations(commands[tail])
        out.update(
            t_last_ready_entry_s=round(t_ready, 3),
            n_periods_ready_tail=int(t.size - start),
            ready_tail_max_abs_command_m_s=float(np.abs(commands[start:]).max()),
            ready_tail_shape_ok=violations == 0,
            n_tail_shape_violations=violations,
            n_periods_post_tail=int(post.sum()),
            ready_post_tail_max_abs_command_m_s=(
                float(np.abs(commands[post]).max()) if post.any() else None
            ),
        )
    return out


def g5_inputs_from_t4h(path: Path) -> dict:
    """:func:`g5_inputs` of a T4h record (``t_s``, ``phase``, ``command_m_s``)."""
    with np.load(path, allow_pickle=False) as data:
        return g5_inputs({"t": data["t_s"], "phase": data["phase"], "command": data["command_m_s"]})


# --- frozen inputs -------------------------------------------------------------------------
def sha256_of(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def judge_source_name(path: Path) -> str:
    return str(Path(path).relative_to(ROOT)).replace("\\", "/")


def default_spec_path() -> Path:
    return ROOT / SPEC_RELATIVE


def check_spec(spec_path: Path, revision: int = 1) -> None:
    """The main specification to freeze must exist and hold the revision's headings.

    Raises:
        InputError: No file, or a heading missing.
    """
    check_marks(spec_path, SPEC_MARKS_OF[revision])


def check_marks(spec_path: Path, marks: tuple[str, ...]) -> None:
    """A specification to freeze must exist and hold ``marks``.

    Raises:
        InputError: No file, or a heading missing.
    """
    if not Path(spec_path).is_file():
        raise InputError(f"specification {spec_path} absent (give --spec)")
    text = Path(spec_path).read_text(encoding="utf-8")
    missing = [mark for mark in marks if mark not in text]
    if missing:
        raise InputError(f"{spec_path} has no {missing} section")


def check_profile_specs(profile, specs: list[Path]) -> None:
    """The specifications of a profile, in order: each holds its headings, extras exist.

    Raises:
        InputError: Too few specifications, a missing file or heading.
    """
    form = profile_of(profile)
    if len(specs) < len(form.spec_marks):
        raise InputError(
            f"profile {form.name} needs {len(form.spec_marks)} --spec files "
            "(imua_check_spec.md first, then imua_a2_spec.md)"
        )
    for index, spec in enumerate(specs):
        check_marks(spec, form.spec_marks[index] if index < len(form.spec_marks) else ())


def judge_sums_text(spec_paths, baseline_sums: Path | None = None) -> str:
    """Frozen file: ``<sha256>  <repo path>`` per judge source, ``<sha256>  spec:<path>`` per
    specification (the first is the main one) and ``<sha256>  baseline:<path>`` for the
    baseline run's ``SHA256SUMS``."""
    if isinstance(spec_paths, (str, Path)):
        spec_paths = [spec_paths]
    lines = [f"{sha256_of(p)}  {judge_source_name(p)}\n" for p in JUDGE_SOURCES]
    for spec in spec_paths:
        spec = Path(spec).resolve()
        lines.append(f"{sha256_of(spec)}  {SPEC_PREFIX}{spec.as_posix()}\n")
    if baseline_sums is not None:
        baseline = Path(baseline_sums).resolve()
        lines.append(f"{sha256_of(baseline)}  {BASELINE_PREFIX}{baseline.as_posix()}\n")
    return "".join(lines)


def _parse_sums(path: Path) -> dict[str, str]:
    sums = {}
    for text in path.read_text(encoding="utf-8").splitlines():
        if text.strip():
            digest, name = text.split(maxsplit=1)
            sums[name.strip().lstrip("*")] = digest
    return sums


def _prefixed(sums: dict[str, str], prefix: str) -> list[tuple[Path, str]]:
    return [
        (Path(name[len(prefix) :]), digest)
        for name, digest in sums.items()
        if name.startswith(prefix)
    ]


def frozen_spec_path(judge_sums: Path) -> Path | None:
    """The main (first) frozen specification of a frozen file."""
    specs = _prefixed(_parse_sums(judge_sums), SPEC_PREFIX)
    return specs[0][0] if specs else None


def frozen_baseline(out_dir: Path, revision=1) -> Path | None:
    """The baseline run folder pinned in the frozen file (None: no baseline)."""
    entries = _prefixed(_parse_sums(out_dir / profile_of(revision).sums_name), BASELINE_PREFIX)
    return entries[0][0].parent if entries else None


def frozen_judge_problem(
    out_dir: Path, revision=1, spec_copies: list[Path] | tuple[Path, ...] = ()
) -> str | None:
    """Why the frozen judge sources / specifications / baseline no longer match (None: they do).

    ``revision``: a profile name or revision number. A frozen specification that moved or
    changed may be given as a byte copy in ``spec_copies`` (matched by its sha256)."""
    path = out_dir / profile_of(revision).sums_name
    if not path.is_file():
        return f"{path.name} absent (imua_check.py freeze / imua_check_judge.py --pin)"
    frozen = _parse_sums(path)
    specs = _prefixed(frozen, SPEC_PREFIX)
    if not specs:
        return f"{path.name} has no {SPEC_PREFIX} line"
    copies = {sha256_of(p): p for p in spec_copies if Path(p).is_file()}
    changed = []
    for spec, digest in specs:
        if not (spec.is_file() and sha256_of(spec) == digest) and digest not in copies:
            changed.append(f"{SPEC_PREFIX}{spec.as_posix()}")
    for baseline, digest in _prefixed(frozen, BASELINE_PREFIX):
        if not baseline.is_file() or sha256_of(baseline) != digest:
            changed.append(f"{BASELINE_PREFIX}{baseline.as_posix()}")
    for source in JUDGE_SOURCES:
        if frozen.get(judge_source_name(source)) != sha256_of(source):
            changed.append(judge_source_name(source))
    if changed:
        return f"judge sources / specification / baseline differ from {path.name}: {changed}"
    return None


def pin(out_dir: Path, revision, specs: list[Path], baseline_dir: Path | None) -> Path:
    """Write the frozen file of the profile ``revision`` (name or number; never overwritten).

    Raises:
        InputError: An existing frozen file, a specification without the profile's headings,
            or a baseline without ``SHA256SUMS``.
    """
    path = out_dir / profile_of(revision).sums_name
    if path.exists():
        raise InputError(f"{path} exists (a frozen file is never overwritten)")
    if not specs:
        raise InputError("--spec is required")
    check_profile_specs(revision, [Path(s) for s in specs])
    baseline_sums = None
    if baseline_dir is not None:
        baseline_sums = Path(baseline_dir) / RUN_SUMS
        if not baseline_sums.is_file():
            raise InputError(f"baseline {baseline_sums} absent")
    out_dir.mkdir(parents=True, exist_ok=True)
    path.write_text(judge_sums_text(specs, baseline_sums), encoding="utf-8", newline="\n")
    return path


def check_frozen(out_dir: Path, revision=1, spec_copies=(), *, dry: bool = False) -> dict:
    """The key file, judge sources, specifications and baseline against their frozen files.

    ``dry``: no frozen judge file is read (a dry judgement records the current sources).

    Raises:
        InputError: A missing frozen file or another sha256.
    """
    keys_path, keys_sums = out_dir / KEYS_FILE, out_dir / KEYS_SUMS
    for path in (keys_path, keys_sums):
        if not path.is_file():
            raise InputError(f"{path.name} not in {out_dir} (imua_check.py freeze)")
    if _parse_sums(keys_sums).get(KEYS_FILE) != sha256_of(keys_path):
        raise InputError(f"{KEYS_FILE} differs from {KEYS_SUMS}")
    jobs = json.loads(keys_path.read_text(encoding="utf-8"))["jobs"]
    if dry:
        current = {judge_source_name(p): sha256_of(p) for p in JUDGE_SOURCES}
        return {
            "jobs": jobs,
            "keys_sha256": sha256_of(keys_path),
            "judge_sums": {"dry (not frozen)": current},
        }
    problem = frozen_judge_problem(out_dir, revision, spec_copies)
    if problem is not None:
        raise InputError(problem)
    return {
        "jobs": jobs,
        "keys_sha256": sha256_of(keys_path),
        "judge_sums": _parse_sums(out_dir / profile_of(revision).sums_name),
    }


# --- run identity --------------------------------------------------------------------------
def result_name(arm: str) -> str:
    return f"imua_check_{arm}.jsonl"


def run_sums_problems(out_dir: Path, arms=(REFERENCE_ARM, DEFAULT_CHECKED_ARM)) -> list[str]:
    """``SHA256SUMS`` of the run (written by ``imua_check.py`` at the end of a full run)."""
    path = out_dir / RUN_SUMS
    if not path.is_file():
        return [f"{RUN_SUMS} absent (the run did not finish)"]
    problems = []
    listed = _parse_sums(path)
    for arm in arms:
        if result_name(arm) not in listed:
            problems.append(f"{RUN_SUMS} does not list {result_name(arm)}")
    for name, digest in listed.items():
        target = out_dir / name
        if not target.is_file():
            problems.append(f"{name} listed in {RUN_SUMS} is absent")
        elif sha256_of(target) != digest:
            problems.append(f"{name} differs from {RUN_SUMS}")
    return problems


def run_record_problems(
    out_dir: Path, setting: JudgeSetting | None = None
) -> tuple[list[str], list[str]]:
    """Every run record: one git HEAD, ``is_clean`` true, and (when it lists its arms) the
    checked arm with the setting's gains. Returns (problems, heads)."""
    records = sorted(out_dir.glob(RUN_RECORD_GLOB))
    if not records:
        return [f"no {RUN_RECORD_GLOB} in {out_dir}"], []
    problems, heads = [], []
    for path in records:
        record = json.loads(path.read_text(encoding="utf-8"))
        git = record.get("git") or {}
        if not git.get("head"):
            problems.append(f"{path.name}: no git HEAD ({git.get('git_error')})")
        else:
            heads.append(git["head"])
            if git.get("is_clean") is not True:
                problems.append(f"{path.name}: is_clean {git.get('is_clean')}")
        arms = record.get("arms")
        if setting is not None and arms is not None:
            gains = (arms.get(setting.checked_arm) or {}).get("gains_preset")
            if gains != setting.gains:
                problems.append(
                    f"{path.name}: arm {setting.checked_arm} gains {gains}, not {setting.gains}"
                )
    if len(set(heads)) > 1:
        problems.append(f"run records of several commits: {sorted(set(heads))}")
    return problems, sorted(set(heads))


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


def line_setting_problems(arm: str, line: dict, setting: JudgeSetting | None = None) -> list[str]:
    """The tag / ``imu_sensor`` of a line must be the arm's; G5 inputs must be there."""
    from outrigger_sim.hydraulics.v5_options import is_imu_attitude_tag

    setting = setting or JudgeSetting(revision=1)
    tag, sensor = line.get("controller_tag"), line.get("imu_sensor")
    problems = []
    if arm == setting.checked_arm:
        if not is_imu_attitude_tag(tag):
            problems.append(f"tag {tag} has no _IMUA")
        if not isinstance(sensor, dict) or sensor.get("gains_preset") != setting.gains:
            problems.append(f"imu_sensor {sensor} is not gains {setting.gains}")
    else:
        if tag is None or is_imu_attitude_tag(tag):
            problems.append(f"tag {tag} is not a full-IMU tag")
        if sensor is not None:
            problems.append("R0 line with imu_sensor")
    fields = G5A_FIELDS + (G5B_REV1_FIELDS if setting.revision == 1 else ())
    g5 = line.get(G5_KEY)
    if not isinstance(g5, dict) or not set(fields) <= set(g5):
        problems.append(f"no {G5_KEY} with {fields}")
    return problems


def baseline_problems(
    baseline_dir: Path, reference: dict[str, dict], keys: list[str]
) -> tuple[list[str], dict[str, dict]]:
    """G0: the R0 lines against the baseline R0 lines (verified by the baseline SHA256SUMS).

    Returns:
        The problems and the baseline checked-arm (A-v5) lines by key (for G7).
    """
    problems = []
    listed = _parse_sums(baseline_dir / RUN_SUMS)
    baseline = {}
    for arm in (REFERENCE_ARM, DEFAULT_CHECKED_ARM):
        path = baseline_dir / result_name(arm)
        if listed.get(result_name(arm)) != (sha256_of(path) if path.is_file() else None):
            problems.append(f"baseline {path.name} differs from its {RUN_SUMS}")
            baseline[arm] = {}
            continue
        baseline[arm], arm_problems = read_arm(baseline_dir, arm, keys)
        problems += [f"baseline {p}" for p in arm_problems]
    unequal = [
        key
        for key in keys
        if (reference.get(key) or {}).get("commands_sha256")
        != (baseline[REFERENCE_ARM].get(key) or {}).get("commands_sha256")
    ]
    if unequal:
        problems.append(
            f"G0: {len(unequal)} of {len(keys)} R0 commands_sha256 differ from the "
            f"baseline R0 lines (first {unequal[:3]})"
        )
    return problems, baseline[DEFAULT_CHECKED_ARM]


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


Pairs = dict[str, dict[str, dict]]


# --- G1 .. G7 ------------------------------------------------------------------------------
def g1(pairs: Pairs, checked_arm: str = DEFAULT_CHECKED_ARM) -> dict:
    rows, fails, exceptions = [], [], []
    for key, pair in pairs.items():
        checked, reference = _ending(pair[checked_arm]), _ending(pair[REFERENCE_ARM])
        row = {"key": key, checked_arm: checked, REFERENCE_ARM: reference}
        rows.append(row)
        if checked and reference:
            exceptions.append(row)
        elif checked:
            fails.append(row)
    return _condition(rows, fails, [], [], exceptions_same_in_R0=exceptions)


def g2(pairs: Pairs, checked_arm: str = DEFAULT_CHECKED_ARM) -> dict:
    """The checked lines that end in READY only; R0 is a record."""
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        checked = pair[checked_arm]
        row = {
            "key": key,
            "A_final_phase": checked.get("final_phase"),
            "A_end_deg": _end_attitude_deg(checked),
            "R0_end_deg": _end_attitude_deg(pair[REFERENCE_ARM]),
        }
        if str(checked.get("final_phase")).lower() != READY_PHASE:
            not_applied.append({**row, "reason": "checked line does not end in READY (G1)"})
            continue
        rows.append(row)
        if row["A_end_deg"] is None:
            undecided.append({**row, "reason": "no values.attitude.end_abs_deg"})
        elif row["A_end_deg"] + ATTITUDE_MARGIN_DEG > ATTITUDE_LIMIT_DEG + COMPARE_EPS:
            fails.append(row)
    return _condition(rows, fails, undecided, not_applied)


def g3(pairs: Pairs, checked_arm: str = DEFAULT_CHECKED_ARM) -> dict:
    from judge4368_common import F_MIN_PLUS_5KN_N

    mark_kN = F_MIN_PLUS_5KN_N / 1e3
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        reference = _min_force_kN(pair[REFERENCE_ARM])
        checked = _min_force_kN(pair[checked_arm])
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
            undecided.append({**row, "reason": "no checked forces.after_liftoff.min_kN"})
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


def _u9_key_failures(row: dict, revision: int) -> list[str]:
    items = []
    if row["T1"]["VB0.85"] == "pass" and row["T1"]["VB0.8"] == "fail":
        items.append("T1 saturation-caused")
    for name in ("T3a", "T3b", "T3c"):
        if not row[f"{name}_pass"]:
            items.append(name)
    back, limit = row["T4_value_s"], row["T4_limit_s"]
    if revision == 1:
        if not row["T4_pass"]:
            items.append("T4")
        if back is None or back > min(limit, E5_CEILING_REV1_S) + COMPARE_EPS:
            items.append("E5 > min(T4 limit, 40 s)")
    elif back is None or back > limit + COMPARE_EPS:
        items.append("T4 (E5 > T4 limit)")
    return items


def g4(reference: dict, checked: dict, revision: int = 2) -> dict:
    """G4 from the two :func:`u9_summary` results (R0: records)."""
    rows, fails, undecided = [], [], []
    for arm, summary in ((REFERENCE_ARM, reference), ("checked", checked)):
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
        fails += [{**row, "item": item} for item in _u9_key_failures(row, revision)]
    checked_class = checked["class"]["class"]
    if checked_class == FAILING_U9_CLASS:
        fails.append({"item": f"class {checked_class}", "A_class": checked["class"]})
    reference_rows = [_u9_row(e) for e in reference["keys"] if "T1" in e]
    failing_keys = sorted({f["key"] for f in fails if "key" in f})
    return _condition(
        rows,
        fails,
        undecided,
        [],
        A_class=checked["class"],
        R0_class=reference["class"],
        R0_rows=reference_rows,
        failing_keys=failing_keys,
    )


def _ready_delay(entry: dict) -> float | None:
    low, high = entry["VB0.8"]["t_ready"], entry["VB0.85"]["t_ready"]
    return None if None in (low, high) else low - high


G4D_SETTINGS = ("VB0.85", "VB0.8")
G4D_FAILURE = "A-only D row (T1 fail, R0 pass)"


def _is_saturation_caused(t1: dict, setting: str) -> bool:
    """G4 (b) / U-9 4.1: eta_v 0.80 fails while eta_v 0.85 of the same arm passes."""
    return setting == "VB0.8" and t1.get("VB0.85") == "pass"


def g4d(reference_keys: list[dict], checked_keys: list[dict], checked_class=None) -> dict:
    """G4d (``imua_a2_spec.md`` addition 1): T1 failures of the checked arm that are D rows
    (not saturation-caused) while R0 passes the same (key, setting).

    Args:
        reference_keys: ``u9_judge_4368.per_key`` entries of R0.
        checked_keys: Those of the checked arm.
        checked_class: The checked arm's U-9 class (record only).

    Returns:
        The condition: 28 applied rows ((case, eps) x eta_v 0.85 / 0.80), ``failures`` (key,
        setting, ``A_T1``, ``R0_T1``, item), ``common_D_rows`` (D rows in both arms, passed),
        ``not_judgeable_rows`` (a checked or R0 T1 other than pass / fail, or a missing key).
    """
    reference = {_u9_key_name(e): (e.get("T1") or {}) for e in reference_keys}
    checked = {_u9_key_name(e): (e.get("T1") or {}) for e in checked_keys}
    rows, fails, undecided, common = [], [], [], []
    for key in sorted({*reference, *checked}):
        for setting in G4D_SETTINGS:
            mine = (checked.get(key) or {}).get(setting)
            theirs = (reference.get(key) or {}).get(setting)
            row = {"key": key, "setting": setting, "A_T1": mine, "R0_T1": theirs}
            rows.append(row)
            if mine == "pass":
                continue
            if mine != "fail":
                undecided.append({**row, "reason": f"checked T1 {mine}"})
            elif _is_saturation_caused(checked.get(key) or {}, setting):
                row["note"] = "saturation-caused: G4 (b)"
            elif theirs == "pass":
                fails.append({**row, "item": G4D_FAILURE})
            elif theirs == "fail":
                common.append(row)
            else:
                undecided.append({**row, "reason": f"D row, R0 T1 {theirs}"})
    return _condition(rows, fails, undecided, [], common_D_rows=common, A_class=checked_class)


def g5a(pairs: Pairs, checked_arm: str = DEFAULT_CHECKED_ARM) -> dict:
    """Reversals before the first DONE, four-leg sum <= R0 sum + 4."""
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        checked = pair[checked_arm][G5_KEY]["n_rev_pre_done_by_leg"]
        reference = pair[REFERENCE_ARM][G5_KEY]["n_rev_pre_done_by_leg"]
        row = {
            "key": key,
            "A_by_leg": checked,
            "R0_by_leg": reference,
            "A_sum": None if checked is None else sum(checked),
            "R0_sum": None if reference is None else sum(reference),
        }
        if checked is None:
            not_applied.append({**row, "reason": "no DONE in the checked line (G1)"})
            continue
        rows.append(row)
        if reference is None:
            undecided.append({**row, "reason": "no DONE in R0"})
        elif row["A_sum"] > row["R0_sum"] + REVERSAL_ALLOWANCE_SUM:
            fails.append(row)
    return _condition(rows, fails, undecided, not_applied)


def _relevel_items(row: dict) -> tuple[list[str], str | None]:
    """Re-levels after READY <= R0 + 1 (only when the checked line re-levels)."""
    if row["A_relevels"] <= 0:
        return [], None
    if not row["R0_has_ready"]:
        return [], "checked line re-levels, R0 has no READY"
    if row["A_relevels"] > row["R0_relevels"] + RELEVEL_ALLOWANCE:
        return ["re-levels after READY > R0 + 1"], None
    return [], None


def g5b(pairs: Pairs, checked_arm: str = DEFAULT_CHECKED_ARM, revision: int = 2) -> dict:
    """End stop after the last READY entry (the revision's definition)."""
    rows, fails, undecided, not_applied = [], [], [], []
    for key, pair in pairs.items():
        checked, reference = pair[checked_arm][G5_KEY], pair[REFERENCE_ARM][G5_KEY]
        row = {
            "key": key,
            "A_relevels": checked["n_ready_relevels"],
            "R0_relevels": reference["n_ready_relevels"],
            "R0_has_ready": reference["t_last_ready_entry_s"] is not None,
            "source": checked.get("source", "line"),
        }
        row.update(
            {
                name: checked.get(name)
                for name in (G5B_REV2_FIELDS if revision == 2 else G5B_REV1_FIELDS)
            }
        )
        if checked["t_last_ready_entry_s"] is None:
            not_applied.append({**row, "reason": "no READY in the checked line (G1)"})
            continue
        rows.append(row)
        items, reason = _relevel_items(row)
        if revision == 1:
            tail = row["ready_tail_max_abs_command_m_s"]
            if tail is None or tail > ZERO_COMMAND_M_S:
                items.append("leg command not 0 after the last READY")
        elif not set(G5B_REV2_FIELDS) <= set(checked) or row["ready_tail_shape_ok"] is None:
            reason = reason or "no revision 2 G5b fields and no T4h record"
        else:
            if not row["ready_tail_shape_ok"]:
                items.append("READY tail shape")
            post = row["ready_post_tail_max_abs_command_m_s"]
            if post is None or row["n_periods_post_tail"] == 0:
                reason = reason or "no sample after the tail window"
            elif post > ZERO_COMMAND_M_S:
                items.append("leg command not 0 after the tail window")
        fails += [{**row, "item": item} for item in items]
        if reason is not None:
            undecided.append({**row, "reason": reason})
    return _condition(rows, fails, undecided, not_applied)


def _ready_differences(
    pairs: Pairs, checked_arm: str, other: dict[str, dict] | None, other_name: str
) -> dict:
    rows, differences = [], []
    for key, pair in pairs.items():
        mine = _t_ready(pair[checked_arm])
        theirs = _t_ready(pair[REFERENCE_ARM] if other is None else other.get(key) or {})
        difference = None if None in (mine, theirs) else mine - theirs
        rows.append(
            {
                "key": key,
                f"{other_name}_t_ready_s": theirs,
                "A_t_ready_s": mine,
                "diff_s": difference,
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


def g6(pairs: Pairs, checked_arm: str = DEFAULT_CHECKED_ARM) -> dict:
    """Record only: READY pair difference, S5 eta_v 0.80 READY > 100 s."""
    out = _ready_differences(pairs, checked_arm, None, REFERENCE_ARM)
    for row in out["rows"]:
        job = pairs[row["key"]][checked_arm]["job"]
        is_s5_low = (
            job.get("u9_metrics")
            and job.get("case") == "S5"
            and job.get("eta_v") is not None
            and float(job["eta_v"]) == 0.80
        )
        row["S5_eta080_over_100s"] = (
            None
            if not is_s5_low
            else {
                REFERENCE_ARM: row[f"{REFERENCE_ARM}_t_ready_s"] is None
                or row[f"{REFERENCE_ARM}_t_ready_s"] > SOIL_READY_LIMIT_S,
                checked_arm: row["A_t_ready_s"] is None or row["A_t_ready_s"] > SOIL_READY_LIMIT_S,
            }
        )
    return out


# --- judgement -----------------------------------------------------------------------------
def _with_t4h_g5(arm_lines: dict[str, dict], result_path: Path) -> None:
    """Revision 2: fill the G5b fields of lines without them from their T4h records."""
    import judge4368_common as common

    lines = list(arm_lines.values())
    folders = tuple(common.t4h_folders(result_path, lines))
    for line in lines:
        g5 = line[G5_KEY]
        if set(G5B_REV2_FIELDS) <= set(g5):
            continue
        located = common.locate_t4h(line, folders)
        if located["status"] != common.T4H_FOUND:
            continue
        recomputed = g5_inputs_from_t4h(located["path"])
        g5.update({name: recomputed[name] for name in G5B_REV2_FIELDS}, source="t4h")


def _identity(
    out_dir: Path, setting: JudgeSetting, keys: list[str]
) -> tuple[list[str], list[str], dict[str, dict[str, dict]]]:
    problems = []
    if len(set(keys)) != EXPECTED_KEYS:
        problems.append(f"{len(set(keys))} frozen keys, {EXPECTED_KEYS} expected")
    problems += run_sums_problems(out_dir, setting.arms)
    record_problems, heads = run_record_problems(out_dir, setting)
    problems += record_problems
    arms = {}
    for arm in setting.arms:
        lines, arm_problems = read_arm(out_dir, arm, keys)
        problems += arm_problems
        for key, line in lines.items():
            problems += [f"{arm} {key}: {p}" for p in line_setting_problems(arm, line, setting)]
        arms[arm] = lines
    return problems, heads, arms


def judge(
    out_dir: Path, setting: JudgeSetting | None = None, spec_copies=(), *, dry: bool = False
) -> dict:
    """The whole judgement of one ``imua_check`` output folder.

    ``dry``: a check of the tool on stored results (no frozen judge file read, no G0 / G7);
    never the judgement of a run."""
    import run_v5

    setting = setting or JudgeSetting()
    frozen = check_frozen(out_dir, setting.profile, spec_copies, dry=dry)
    keys = [run_v5.job_key(job) for job in frozen["jobs"]]
    problems, heads, arms = _identity(out_dir, setting, keys)
    baseline_dir = None if dry else frozen_baseline(out_dir, setting.profile)
    baseline_checked = None
    if baseline_dir is not None and not problems:
        baseline_issues, baseline_checked = baseline_problems(
            baseline_dir, arms[REFERENCE_ARM], keys
        )
        problems += baseline_issues
    report: dict[str, Any] = {
        "out_dir": str(out_dir),
        "profile": setting.profile,
        "dry": dry,
        "revision": setting.revision,
        "checked_arm": setting.checked_arm,
        "gains": setting.gains,
        "git_heads": heads,
        "keys_sha256": frozen["keys_sha256"],
        "judge_sums": frozen["judge_sums"],
        "baseline": None if baseline_dir is None else str(baseline_dir),
        "input_problems": problems,
        "lines": {arm: len(arms[arm]) for arm in setting.arms},
    }
    if problems:
        report["status"] = CONFIG_DEFECT if setting.revision == 2 else NOT_JUDGEABLE
        return report
    if setting.revision == 2:
        for arm in setting.arms:
            _with_t4h_g5(arms[arm], out_dir / result_name(arm))
    checked = setting.checked_arm
    pairs = {key: {arm: arms[arm][key] for arm in setting.arms} for key in keys}
    summaries = {
        arm: u9_summary(list(arms[arm].values()), out_dir / result_name(arm))
        for arm in setting.arms
    }
    conditions = {
        "G1": g1(pairs, checked),
        "G2": g2(pairs, checked),
        "G3": g3(pairs, checked),
        "G4": g4(summaries[REFERENCE_ARM], summaries[checked], setting.revision),
        "G5a": g5a(pairs, checked),
        "G5b": g5b(pairs, checked, setting.revision),
    }
    if setting.form.has_g4d:
        conditions["G4d"] = g4d(
            summaries[REFERENCE_ARM]["keys"],
            summaries[checked]["keys"],
            summaries[checked]["class"]["class"],
        )
    else:
        conditions["G4d"] = {"status": NOT_IN_SPEC}  # not a condition of this profile
    report["conditions"] = conditions
    report["G6"] = g6(pairs, checked)
    if baseline_checked is not None:
        report["G7"] = _ready_differences(pairs, checked, baseline_checked, "baseline_A-v5")
    states = [c["status"] for c in conditions.values() if c["status"] != NOT_IN_SPEC]
    report["status"] = (
        FAIL if FAIL in states else NOT_JUDGEABLE if NOT_JUDGEABLE in states else PASS
    )
    return report


def _summary_line(report: dict, report_path: Path) -> dict:
    conditions = report.get("conditions") or {}
    judged = {name: c for name, c in conditions.items() if c["status"] != NOT_IN_SPEC}
    return {
        "status": report["status"],
        "profile": report["profile"],
        "dry": report["dry"],
        "revision": report["revision"],
        "conditions": {name: c["status"] for name, c in conditions.items()},
        "applied_rows": {name: c["applied_rows"] for name, c in judged.items()},
        "judged_rows": {name: c["judged_rows"] for name, c in judged.items()},
        "input_problems": len(report["input_problems"]),
        "lines": report["lines"],
        "report": str(report_path),
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument(
        "--revision",
        type=int,
        choices=tuple(PROFILE_OF_REVISION),
        default=2,
        help="profile rev1 / rev2 (ignored with --profile)",
    )
    parser.add_argument(
        "--profile",
        choices=tuple(PROFILES),
        default=None,
        help="the frozen form: rev1, rev2, a2.r1 (revision 2 + G4d)",
    )
    parser.add_argument(
        "--dry",
        action="store_true",
        help="tool check on stored results: no frozen judge file, no G0 / G7, needs --report",
    )
    parser.add_argument("--checked-arm", default=DEFAULT_CHECKED_ARM)
    parser.add_argument("--gains", default=DEFAULT_GAINS)
    parser.add_argument(
        "--spec",
        type=Path,
        action="append",
        default=[],
        help="--pin: the specifications to freeze (main one first); judging: "
        "byte copies of frozen specifications that moved",
    )
    parser.add_argument(
        "--baseline", type=Path, default=None, help="--pin: the baseline run folder (G0, G7)"
    )
    parser.add_argument(
        "--pin",
        action="store_true",
        help="write the revision's frozen file and stop (no judgement)",
    )
    parser.add_argument("--report", type=Path, default=None)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # messages carry Korean headings (cp949 console)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = _parser().parse_args(argv)
    try:
        setting = JudgeSetting(args.revision, args.checked_arm, args.gains, args.profile)
        if args.pin:
            path = pin(args.out_dir, setting.profile, args.spec, args.baseline)
            print(
                json.dumps(
                    {
                        "status": "pinned",
                        "profile": setting.profile,
                        "path": str(path),
                        "sha256": sha256_of(path),
                    }
                )
            )
            return 0
        if args.dry and args.report is None:
            raise InputError("--dry needs --report (a dry check never takes a judgement name)")
        report_path = args.report or args.out_dir / setting.report_name
        if report_path.exists():
            raise InputError(f"{report_path} exists (a judgement is never overwritten)")
        report = judge(args.out_dir, setting, args.spec, dry=args.dry)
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
