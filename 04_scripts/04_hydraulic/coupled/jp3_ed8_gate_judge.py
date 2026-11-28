"""436.9 edition 8 step 4 gate judges at the judge commit T8 (``jp3_remedy_spec_v8_rules.md``,
sha256 35f9eba8...: 4 step 4, 12 P8-0, P8-1, P8-5, P8-8, P8-15, P8-16).

The run commit C8 runs the lines (``run_steps_ed8/step4_impl_ed8.ps1``); this tool judges them.
Every sub-command checks the run step record first (``--step-done``: exit 0, the run commit,
a clean end identity at that head, every output inside the step folder) and writes ``--out``
(a new path, never overwritten).

``p80``    P8-0: every ``ed7_probe.py --arms a2 --part all`` line of C8 (114) has the
           ``commands_sha256`` of the b46bdf8f reproduction line of the same job (pinned sha256
           :data:`P80_REFERENCE_SHA256`); a missing, extra, duplicated, error or hash-less run
           line fails (a gate: "다르면 멈춤"). The lines are joined by the producer's resume key
           :func:`p80_job_key` (``run_v5.job_key``: the job without ``mask`` / ``t4h_dir``;
           ``setting`` = ``P7-<plant>-a2`` names the plant and stays in the key, so do
           ``_part`` / ``_r79_plan``). A reference line problem (an error, hash-less or
           duplicated line) or a reference of not 114 distinct jobs is a setting defect (spec
           10:345, an input outside the list) and the run is not compared against it
           (``reference_compared`` false); run line problems stay failures.
``p816``   P8-16 at C8 (time point 2): ``p816_compare.compare`` against the P8-14
           ``raw/runs.jsonl`` (54 keys, completeness 27 / 27).
``p85``    P8-5: arms ``a8`` / ``a8_psw_off`` paired by (plant, row). A pair is "the same" when
           both lines have the same number of probe rounds and the same per-round
           ``twist_stiffness_scale`` (bit for bit, None included, compared as JSON text); a
           same pair must have the same ``commands_sha256``. A line without the scale record
           makes the step not judgeable; fewer than 15 same pairs: not judgeable.
``p88``    P8-8: arms ``a8`` / ``a8_h3_off``. A pair whose on-arm line (``a8``) never extended
           a short run (``ed8_record.reapproach_runs[*].short_run_extended`` all false; user
           decision 2026-11-26: the on-arm record) must have the same ``commands_sha256``;
           fewer than 5 such pairs: not judgeable.
``p815``   P8-15: arms ``a8`` / ``a8_l2_off``. A pair whose on-arm line never used the L-2
           waiver (``ed8_record.twist_waiver``: ``n_waiver_done`` 0 and ``n_waiver_periods``
           0) must have the same ``commands_sha256``; fewer than 20 such pairs: not judgeable.
           A pair whose on-arm line has no ``ed8_record`` (the four r79 keys) or a missing
           count is left out and listed as record failure (1) (``record_failures``; user
           decision 2026-11-26); a count present but not an integer is a setting defect
           (user decision 2026-11-27).
``t8``     P8-1: ``run_v5 ed8_t8`` (22 jobs x VBN, VBN0): a pair without
           ``WARN_ROD_PRESSURE_FALLBACK`` on both lines has the same ``commands_sha256``.
           ``--rule-set ed9`` (436.9 edition 9 P9-1, :data:`T8_RULE_SETS`): the same rule on
           ``run_v5 ed9_t8`` at the edition 9 run commit, with the C-m identity; a spec
           placeholder is a setting defect unless ``--design-reading``.

A record the arm-pair rules read is looked up in the line, then in the line's T4h meta
(``<rows stem>_t4h/<t4h_file>``, ``meta_json``); missing in both is "not judgeable" for that
pair and for the step (spec 10: a key never read as 0).

======  ==================  ====================================================================
exit    status              meaning
======  ==================  ====================================================================
0       ``pass``            no failure, no setting defect, no not-judgeable reason
1       ``failed``          a counted difference (the other reasons kept)
2       ``setting_defect``  no failure; a step record or a pinned input that is not the sealed one
2       ``not_judgeable``   no failure, no defect; a missing record key, too few judged pairs,
                            an existing ``--out``
3       ``error``           a tool error (every unexpected exception)
======  ==================  ====================================================================
Status order (spec 10): failed > setting_defect > not_judgeable > pass.

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root; ``--out`` outside the judge
worktree and outside every run step folder):
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_gate_judge.py p80
      --rows <impl_p80_a1/ed7_probe_a2.jsonl> --step-done <j9_runs/<C8>/impl_p80.done>
      --reference <j9_runs/b46bdf8f/repro_a2/ed7_probe_a2.jsonl> --out <report.json>
  python -I -B ... p816 --rows <impl_p816_a1/p816.jsonl> --step-done <..> --reference
      <probe_8a2a52ce/raw/runs.jsonl> --out <report.json>
  python -I -B ... p85 | p88 | p815 --rows <impl_<part>_a1/<part>.jsonl> --step-done <..>
      --out <report.json>
  python -I -B ... t8 --rows <impl_t8_a1/ed8_t8.jsonl> --step-done <..> --main-jsonl
      <v5/main.jsonl> --out <report.json>
The stdout's last line is JSON with ``status`` and the report path (no judged values).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import traceback
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _path in (HERE, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed8_rules as rules  # noqa: E402

EXIT_PASS, EXIT_FAILED, EXIT_STOP, EXIT_ERROR = 0, 1, 2, 3
EXIT_OF_STATUS = {"pass": EXIT_PASS, "failed": EXIT_FAILED, "setting_defect": EXIT_STOP,
                  "not_judgeable": EXIT_STOP}
RUN_COMMIT = "56849248371b4916e2fe683265e7abffdd6fb8d7"
"""The edition 8 run commit C8 (spec v8 11.1)."""
SPEC_V8_SHA256 = "35f9eba8f98f93ddb0fa850ff60844ebd7a443f819febcdf0906a5502c121520"
P80_REFERENCE_SHA256 = "d60306db8073b3ffba285f58e54d8fd9779867d47c4e79e9878d02974f082430"
"""P8-0: ``j9_runs/b46bdf8f/repro_a2/ed7_probe_a2.jsonl`` (114 lines)."""
MAIN_JSONL_SHA256 = "9ad749907c34c9e9efb77579a8ab6e3b1f86cdc32d36162c0029005ca545b29e"
P80_LINES = 114
T8_SETTINGS = ("VBN", "VBN0")
PROBE_BLOCK = "ed8_probe"
RUNTIME_JOB_KEYS = ("mask", "t4h_dir", "setting", "_part", "_r79_plan")
ARM_PAIRS = {"p85": ("a8", "a8_psw_off"), "p88": ("a8", "a8_h3_off"),
             "p815": ("a8", "a8_l2_off")}
"""Spec 12: (on arm, off arm) of each arm-pair gate."""
MIN_SAME_PAIRS = {"p85": 15, "p88": 5, "p815": 20}
"""Spec 12 P8-5 / P8-8 / P8-15: fewer judged pairs than this is not judgeable."""
WAIVER_USE_COUNTS = ("n_waiver_done", "n_waiver_periods")
"""확인 필요 4 (P8-15 "면제가 한 번도 쓰이지 않은 줄"; one place): every one of these
counts of the on-arm ``ed8_record.twist_waiver`` is 0 (DONEs by the waiver and completion
tests the waiver passed)."""
UNREAD_PAIRS_LEFT_OUT = frozenset({"p815"})
"""User decision 2026-11-26 (audit B-1 (가)): a P8-15 pair whose on-arm line has no
``ed8_record`` (the four r79 keys) is left out of the judged pairs and recorded as record
failure (1) of spec 10; the remaining pairs must still reach 20. P8-5 / P8-8 keep "not
judgeable" for a pair without its record."""
RULE_OF_PART = {"p85": "P8-5", "p88": "P8-8", "p815": "P8-15"}
PROBE_STIFFNESS_RECORD_KEY = "probe_stiffness_record"
ED8_RECORD_KEY = "ed8_record"


class NotJudgeable(Exception):
    """An input defect (exit 2, ``not_judgeable``)."""


class SettingDefect(Exception):
    """An input or record that is not the sealed / recorded one (exit 2, ``setting_defect``)."""


# ------------------------------------------------------------------------------ inputs
def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_rows(path: Path) -> list[dict]:
    """The JSON lines of a file (a missing file is not judgeable)."""
    if not Path(path).is_file():
        raise NotJudgeable(f"input file missing: {path}")
    text = Path(path).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def pinned_input(path: Path, expected: str, name: str) -> dict:
    """The input record of a judge-only input whose sha256 is pinned.

    Raises:
        NotJudgeable: The file is missing.
        SettingDefect: Another sha256.
    """
    if not Path(path).is_file():
        raise NotJudgeable(f"{name} missing: {path}")
    digest = file_sha256(path)
    if digest != expected:
        raise SettingDefect(f"{name} {Path(path).name}: sha256 {digest} is not {expected}")
    return {"path": str(path), "sha256": digest, "pinned": True}


def _is_inside(path: Path, folder: Path) -> bool:
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
    except ValueError:
        return False
    return True


def step_output_problems(done_path: Path, outputs: Iterable[Path],
                         run_commit: str = RUN_COMMIT) -> list[str]:
    """The run step record of the outputs (``Complete-Step`` of ``common_ed8.ps1``): exit 0,
    the run commit, an end identity at that head with a clean tree, every output in the step
    folder."""
    if not Path(done_path).is_file():
        return [f"step marker {done_path} missing"]
    record = json.loads(Path(done_path).read_text(encoding="utf-8-sig"))
    problems = []
    if record.get("exit_code") != 0:
        problems.append(f"{Path(done_path).name}: exit_code {record.get('exit_code')!r}")
    if record.get("commit") != run_commit:
        problems.append(f"{Path(done_path).name}: commit {record.get('commit')!r}")
    end = (record.get("codes") or {}).get("identity_end") or {}
    if end.get("head") != run_commit or end.get("is_clean") is not True:
        problems.append(f"{Path(done_path).name}: end identity {end.get('head')!r} / "
                        f"is_clean {end.get('is_clean')!r}")
    folder = record.get("folder")
    for output in outputs:
        if not folder or not _is_inside(Path(output), Path(folder)):
            problems.append(f"{Path(output).name} is not in the step folder {folder!r}")
    return problems


def checked_step(done_path: Path | None, outputs: list[Path],
                 run_commit: str = RUN_COMMIT) -> dict:
    """:func:`step_output_problems` as an input record (``run_commit``: C8 by default; the
    edition 9 reading of ``jp3_ed8_judge`` passes C9).

    Raises:
        NotJudgeable: No ``--step-done``.
        SettingDefect: A step record problem.
    """
    if done_path is None:
        raise NotJudgeable("no --step-done (the run step record)")
    problems = step_output_problems(done_path, outputs, run_commit)
    if problems:
        raise SettingDefect(f"run step record: {problems}")
    return {"step_done": str(done_path), "step_done_sha256": file_sha256(done_path),
            "run_commit": run_commit,
            "outputs": [{"path": str(path), "sha256": file_sha256(path)} for path in outputs]}


def code_identity() -> dict:
    """This checkout's HEAD and cleanliness; a git failure is kept apart (never "clean")."""
    def git(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                              timeout=120, check=False)

    try:
        head, status = git("rev-parse", "HEAD"), git("status", "--porcelain")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"checkout": str(ROOT), "head": None, "is_clean": None, "git_error": str(exc)}
    if head.returncode or status.returncode or not head.stdout.strip():
        return {"checkout": str(ROOT), "head": None, "is_clean": None,
                "git_error": (head.stderr or status.stderr).strip()[:300]}
    return {"checkout": str(ROOT), "head": head.stdout.strip(),
            "is_clean": not status.stdout.strip()}


# ------------------------------------------------------------------------------ helpers
def row_identity(job: Mapping) -> str:
    """The row of a job without its setting and runtime entries (sorted JSON)."""
    return json.dumps({key: value for key, value in job.items()
                       if key not in RUNTIME_JOB_KEYS}, sort_keys=True)


def _is_hash(value) -> bool:
    return isinstance(value, str) and len(value) == 64


def _basis() -> dict:
    return {"failures": [], "setting_defects": [], "not_judgeable": []}


def _finish(report: dict, basis: dict) -> dict:
    report["status_basis"] = basis
    report["status"] = rules.status_of(basis)
    return report


# ------------------------------------------------------------------------------ P8-0
def p80_job_key(job: Mapping) -> str:
    """The P8-0 line key: the producer's resume key ``run_v5.job_key`` of the job.

    Spec v8 12 P8-0 (rule line 361): the 114 ``ed7_probe.py --arms a2 --part all`` lines are
    compared line by line, one line per job. ``ed7_probe.py:228`` resumes by
    ``run_v5.job_key``, which drops only ``run_v5.RUNTIME_JOB_KEYS`` (``run_v5.py:759``:
    ``mask``, ``t4h_dir``); ``setting`` (``P7-<plant>-a2``, the plant), ``_part`` and
    ``_r79_plan`` stay in the key. :func:`row_identity` drops ``setting`` (the arm-pair key)
    and would fold the 114 jobs into 27 keys (audit B-1, 2026-11-27).
    """
    import run_v5

    return run_v5.job_key(dict(job))


def hash_table(rows: Iterable[Mapping], label: str, problems: list[str],
               key: Callable[[Mapping], str] = row_identity) -> dict[str, str]:
    """``key(job) -> commands_sha256``; an error, hash-less or repeated job is a problem of
    ``label``."""
    table: dict[str, str] = {}
    for row in rows:
        job_key = key(row.get("job") or {})
        if "error" in row or not _is_hash(row.get("commands_sha256")):
            problems.append(f"{label}: {job_key} has no command hash")
            continue
        if job_key in table:
            problems.append(f"{label}: {job_key} twice")
            continue
        table[job_key] = row["commands_sha256"]
    return table


def judge_p80(rows: list[dict], reference: list[dict]) -> dict:
    """P8-0 on the rows and the reference lines (see the module docstring).

    The run and the reference keep their line problems apart (audit M-1): a run line problem
    is a failure; a reference line problem or a reference of not :data:`P80_LINES` distinct
    jobs is a setting defect, and then no job is compared (``reference_compared`` false,
    ``equal`` / ``missing`` / ``extra`` / ``differing`` None, never 0).
    """
    def lines_per_setting(lines: list[dict]) -> dict[str, int]:
        counts: dict[str, int] = {}
        for line in lines:
            name = str((line.get("job") or {}).get("setting"))
            counts[name] = counts.get(name, 0) + 1
        return dict(sorted(counts.items()))

    basis = _basis()
    run_problems: list[str] = []
    reference_problems: list[str] = []
    run = hash_table(rows, "run", run_problems, key=p80_job_key)
    expected = hash_table(reference, "reference", reference_problems, key=p80_job_key)
    if reference_problems:
        basis["setting_defects"].append(f"reference line problems: {len(reference_problems)}")
    if len(expected) != P80_LINES:
        basis["setting_defects"].append(f"reference: {len(expected)} jobs, {P80_LINES} expected")
    basis["failures"] += [f"run line problems: {len(run_problems)}"] if run_problems else []
    is_reference_compared = not basis["setting_defects"]
    equal = missing = extra = differing = None
    if is_reference_compared:
        missing = sorted(set(expected) - set(run))
        extra = sorted(set(run) - set(expected))
        differing = sorted(key for key in set(expected) & set(run) if expected[key] != run[key])
        equal = len(set(expected) & set(run)) - len(differing)
        basis["failures"] += [f"missing jobs: {len(missing)}"] if missing else []
        basis["failures"] += [f"extra jobs: {len(extra)}"] if extra else []
        basis["failures"] += [f"differing hashes: {len(differing)}"] if differing else []
    return _finish({"rule": "spec v8 12 P8-0", "key": "run_v5.job_key (spec v8 12 P8-0)",
                    "jobs": len(expected), "run_jobs": len(run), "equal": equal,
                    "missing": missing, "extra": extra, "differing": differing,
                    "run_line_problems": run_problems,
                    "reference_line_problems": reference_problems,
                    "reference_compared": is_reference_compared,
                    "settings_reference": lines_per_setting(reference),
                    "settings_run": lines_per_setting(rows)}, basis)


# ------------------------------------------------------------------------------ arm pairs
def probe_pairs(rows: Iterable[Mapping], arms: tuple[str, str],
                problems: list[str]) -> list[tuple[dict, dict]]:
    """(on line, off line) by (plant, row) of the two ed8_probe arms; a key with not exactly
    one line per arm is a problem."""
    found: dict[tuple[str, str, str], list[dict]] = {}
    for row in rows:
        block = row.get(PROBE_BLOCK) or {}
        if block.get("arm") not in arms:
            continue
        key = (block["arm"], str(block.get("plant")), row_identity(row.get("job") or {}))
        found.setdefault(key, []).append(dict(row))
    keys = sorted({(plant, row) for _, plant, row in found})
    pairs = []
    for plant, row in keys:
        on = found.get((arms[0], plant, row), [])
        off = found.get((arms[1], plant, row), [])
        if len(on) != 1 or len(off) != 1:
            problems.append(f"{plant} {row}: {len(on)} {arms[0]} / {len(off)} {arms[1]} lines")
            continue
        pairs.append((on[0], off[0]))
    return pairs


def _scale_list(line: Mapping, lookup: Callable[[Mapping, str], object]) -> list | None:
    rounds = lookup(line, PROBE_STIFFNESS_RECORD_KEY)
    if not isinstance(rounds, list):
        return None
    if any(not isinstance(entry, Mapping) or "twist_stiffness_scale" not in entry
           for entry in rounds):
        return None
    return [entry["twist_stiffness_scale"] for entry in rounds]


def is_same_scale(on: Mapping, off: Mapping,
                  lookup: Callable[[Mapping, str], object]) -> bool | None:
    """P8-5 "같음": the same round count and per-round ``twist_stiffness_scale`` bit for bit
    (JSON text, None included); None when a line has no scale record."""
    first, second = _scale_list(on, lookup), _scale_list(off, lookup)
    if first is None or second is None:
        return None
    return json.dumps(first) == json.dumps(second)


def has_no_extension(on: Mapping, lookup: Callable[[Mapping, str], object]) -> bool | None:
    """P8-8: the on-arm line never extended a short run (None: no re-approach record)."""
    record = lookup(on, ED8_RECORD_KEY)
    if not isinstance(record, Mapping) or not isinstance(record.get("reapproach_runs"), list):
        return None
    runs = record["reapproach_runs"]
    if any(not isinstance(run, Mapping) or "short_run_extended" not in run for run in runs):
        return None
    return not any(run["short_run_extended"] for run in runs)


MALFORMED = "malformed"
"""A selector result: the record is there but its value is not of the recorded type (user
decision 2026-11-27, audit M'-2: a setting defect, never "unread")."""


def has_no_waiver(on: Mapping, lookup: Callable[[Mapping, str], object]) -> bool | str | None:
    """P8-15: the on-arm line never used the L-2 waiver. None: the waiver record or a count is
    missing (``None`` or absent: left out, record failure (1)); :data:`MALFORMED`: a count that
    is present but not an integer (a setting defect)."""
    record = lookup(on, ED8_RECORD_KEY)
    waiver = record.get("twist_waiver") if isinstance(record, Mapping) else None
    if not isinstance(waiver, Mapping):
        return None
    counts = [waiver.get(name) for name in WAIVER_USE_COUNTS]
    if any(count is None for count in counts):
        return None
    if any(isinstance(count, bool) or not isinstance(count, int) for count in counts):
        return MALFORMED
    return all(count == 0 for count in counts)


PAIR_SELECTORS = {"p85": lambda on, off, lookup: is_same_scale(on, off, lookup),
                  "p88": lambda on, off, lookup: has_no_extension(on, lookup),
                  "p815": lambda on, off, lookup: has_no_waiver(on, lookup)}


def judge_arm_pairs(part: str, rows: list[dict],
                    lookup: Callable[[Mapping, str], object]) -> dict:
    """P8-5 / P8-8 / P8-15 (module docstring) on the rows of one step."""
    arms = ARM_PAIRS[part]
    basis = _basis()
    problems: list[str] = []
    pairs = probe_pairs(rows, arms, problems)
    selected, unread, differing, hashless, malformed = 0, [], [], [], []
    for on, off in pairs:
        name = f"{(on.get(PROBE_BLOCK) or {}).get('plant')} {row_identity(on.get('job') or {})}"
        chosen = PAIR_SELECTORS[part](on, off, lookup)
        if chosen is None:
            unread.append(name)
            continue
        if chosen == MALFORMED:
            malformed.append(name)
            continue
        if not chosen:
            continue
        if not (_is_hash(on.get("commands_sha256")) and _is_hash(off.get("commands_sha256"))):
            hashless.append(name)
            continue
        selected += 1
        if on["commands_sha256"] != off["commands_sha256"]:
            differing.append(name)
    if differing:
        basis["failures"].append(f"{part}: judged pairs with other commands: {len(differing)}")
    basis["setting_defects"] += [f"pairing: {len(problems)} keys"] if problems else []
    if malformed:
        basis["setting_defects"].append(f"{part}: record counts that are not integers: "
                                        f"{len(malformed)} pairs")
    record_failures = []
    if unread and part in UNREAD_PAIRS_LEFT_OUT:
        record_failures.append(f"(1) 3.8 record key missing: {len(unread)} pairs left out of "
                               f"the judged pairs")
    elif unread:
        basis["not_judgeable"].append(f"{part}: pairs without the record: {len(unread)}")
    if hashless:
        basis["not_judgeable"].append(f"{part}: judged pairs without a hash: {len(hashless)}")
    if selected < MIN_SAME_PAIRS[part]:
        basis["not_judgeable"].append(f"{part}: {selected} judged pairs < {MIN_SAME_PAIRS[part]}")
    return _finish({"rule": f"spec v8 12 {RULE_OF_PART[part]}",
                    "arms": list(arms), "pairs": len(pairs), "judged_pairs": selected,
                    "differing": differing, "unread": unread, "hashless": hashless,
                    "malformed": malformed,
                    "pairing_problems": problems, "record_failures": record_failures}, basis)


def line_lookup(rows_path: Path) -> Callable[[Mapping, str], object]:
    """A record of a line: the line's own key, else its T4h meta (``<stem>_t4h``)."""
    folder = Path(rows_path).with_name(f"{Path(rows_path).stem}_t4h")

    def lookup(line: Mapping, key: str):
        if key in line:
            return line[key]
        name = line.get("t4h_file")
        if not name or not (folder / str(name)).is_file():
            return None
        import numpy as np

        with np.load(folder / str(name), allow_pickle=False) as data:
            if "meta_json" not in data.files:
                return None
            meta = json.loads(str(data["meta_json"]))
        return meta.get(key)

    return lookup


# ------------------------------------------------------------------------------ P8-1
def judge_t8(rows: list[dict], jobs: list[dict]) -> dict:
    """P8-1: VBN against VBN0 per job of ``run_v5.p3_hash_jobs`` (``jobs``)."""
    import jp3_t8_rules as t8_rules

    basis = _basis()
    problems: list[str] = []
    by_key: dict[str, dict] = {}
    for row in rows:
        key = json.dumps({k: v for k, v in (row.get("job") or {}).items()
                          if k not in ("mask", "t4h_dir")}, sort_keys=True)
        if key in by_key:
            problems.append(f"{key} twice")
        by_key[key] = row
    pairs, differing, records = 0, [], []
    for job in jobs:
        lines = []
        for setting in T8_SETTINGS:
            key = json.dumps({k: v for k, v in {**job, "setting": setting}.items()
                              if k not in ("mask", "t4h_dir")}, sort_keys=True)
            lines.append(by_key.get(key))
        if None in lines:
            problems.append(f"{job.get('case')}: a VBN / VBN0 line missing")
            continue
        fallback = [t8_rules.has_fallback_event(line) for line in lines]
        if None in fallback:
            problems.append(f"{job.get('case')}: a line without event_names / events")
            continue
        if any(fallback):
            records.append(job.get("case"))
            continue
        if not all(_is_hash(line.get("commands_sha256")) for line in lines):
            problems.append(f"{job.get('case')}: a line without a command hash")
            continue
        pairs += 1
        if lines[0]["commands_sha256"] != lines[1]["commands_sha256"]:
            differing.append(job.get("case"))
    if len(rows) != 2 * len(jobs):
        problems.append(f"{len(rows)} rows for {len(jobs)} jobs x 2")
    if pairs == 0:
        problems.append("no pair without a fallback (not judgeable)")
    basis["failures"] += [f"VBN != VBN0 commands: {len(differing)} pairs"] if differing else []
    basis["not_judgeable"] += problems
    return _finish({"rule": "spec v8 12 P8-1", "judged_pairs": pairs,
                    "differing_pairs": differing, "fallback_pairs_record": records}, basis)


# ------------------------------------------------------------------------------ CLI
def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("p80", "p816", "p85", "p88", "p815", "t8"):
        command = commands.add_parser(name)
        command.add_argument("--rows", type=Path, required=True)
        command.add_argument("--step-done", type=Path, default=None)
        command.add_argument("--out", type=Path, required=True,
                             help="report JSON, a new path outside the judge worktree")
        if name in ("p80", "p816"):
            command.add_argument("--reference", type=Path, required=True)
        if name == "t8":
            command.add_argument("--main-jsonl", type=Path, required=True)
            command.add_argument("--rule-set", choices=T8_RULE_SETS, default="ed8",
                                 help="ed9: the run_v5 ed9_t8 lines of C9'' (C-m on)")
            command.add_argument("--design-reading", action="store_true",
                                 help="a pre-seal measurement of a reading whose spec is a "
                                      "placeholder (jp3_ed8_judge.spec_problem)")
    return parser


T8_RULE_SETS = ("ed8", "ed9")
"""``t8 --rule-set`` (436.9 edition 9, Q9-1 (a)): ``ed8`` = P8-1 at C8 (the default, its
report keys unchanged); ``ed9`` = P9-1 on ``run_v5 ed9_t8`` at the edition 9 run commit of
``jp3_ed8_judge.RULE_SETS["ed9"]``: every line has the C-m treatment tag of its setting and
``d1_settings`` on (``jp3_ed8_judge.identity_defects``), the run identity sidecar names
``ed9_t8`` with C-m on, and the spec is sealed unless ``--design-reading``."""


def _edition9_reading(args: argparse.Namespace):
    """The ``jp3_ed8_judge`` rule set of ``t8 --rule-set ed9`` (None for the edition 8
    reading); imported here, the judge imports this module."""
    if getattr(args, "rule_set", "ed8") == "ed8":
        return None
    import jp3_ed8_judge as judge

    return judge, judge.RULE_SETS[args.rule_set]


def _edition9_t8_problems(args: argparse.Namespace, rows: list[dict], reading) -> list[str]:
    """P9-1 identity (module docstring of :data:`T8_RULE_SETS`) as setting-defect texts."""
    judge, rule_set = reading
    problems = []
    identity = judge.identity_defects([row for row in rows if "error" not in row], rule_set)
    if identity:
        problems.append(f"identity: {len(identity)} lines")
    problems += judge.batch_switch_problems(args.rows, judge.ED9_T8_BATCH, rule_set)
    return problems


def run_command(args: argparse.Namespace) -> dict:
    """The report of one sub-command (inputs, identity, status)."""
    reading = _edition9_reading(args)
    if reading is not None:  # audit M-7: nothing is judged on an unsealed (or misread) spec
        spec = reading[0].spec_problem(reading[1].spec_sha256, bool(args.design_reading))
        if spec is not None:
            raise SettingDefect(spec)
    run_commit = RUN_COMMIT if reading is None else reading[1].run_commit
    step = checked_step(args.step_done, [args.rows], run_commit)
    rows = read_rows(args.rows)
    inputs: dict = {"rows": step}
    if args.command == "p80":
        inputs["reference"] = pinned_input(args.reference, P80_REFERENCE_SHA256, "reference")
        report = judge_p80(rows, read_rows(args.reference))
    elif args.command == "p816":
        import p816_compare

        try:
            table = p816_compare.reference_table(args.reference)
        except p816_compare.InputError as exc:
            raise SettingDefect(str(exc)) from exc
        inputs["reference"] = {"path": str(args.reference),
                               "sha256": p816_compare.REFERENCE_SHA256, "pinned": True}
        compared = p816_compare.compare(table, p816_compare.run_lines(args.rows))
        basis = _basis()
        if compared["status"] != "pass":
            basis["failures"].append(f"P8-16: {compared['keys'] - compared['equal']} keys "
                                     f"not equal, {len(compared['extra_run_keys'])} extra")
        report = _finish({"rule": "spec v8 12 P8-16 (time point 2, C8)", **compared}, basis)
    elif args.command == "t8":
        import run_v5

        inputs["main_jsonl"] = pinned_input(args.main_jsonl, MAIN_JSONL_SHA256, "main_jsonl")
        report = judge_t8(rows, [job for _, job in run_v5.p3_hash_jobs(args.main_jsonl)])
        if reading is not None:
            judge, rule_set = reading
            report["status_basis"]["setting_defects"] += _edition9_t8_problems(args, rows,
                                                                               reading)
            report["status"] = rules.status_of(report["status_basis"])
            report.update(rule="spec v9 12 P9-1 (ed9_t8, C-m on)", rule_set=rule_set.name,
                          run_commit=rule_set.run_commit, spec_sha256=rule_set.spec_sha256)
            if args.design_reading:
                report["design_reading"] = True
    else:
        report = judge_arm_pairs(args.command, rows, line_lookup(args.rows))
    report["inputs"] = inputs
    return report


def _stopped(args: argparse.Namespace, exc: Exception, status: str) -> dict:
    name = "setting_defects" if status == "setting_defect" else "not_judgeable"
    basis = {**_basis(), name: [str(exc)]}
    return {"command": args.command, "status_basis": basis, "status": status}


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        if args.out.exists():
            print(json.dumps({"status": "not_judgeable", "reason": f"{args.out} exists"}))
            return EXIT_STOP
        try:
            report = run_command(args)
        except SettingDefect as exc:
            report = _stopped(args, exc, "setting_defect")
        except NotJudgeable as exc:
            report = _stopped(args, exc, "not_judgeable")
        report.update(command=args.command, spec_v8_sha256=SPEC_V8_SHA256,
                      judge_code=code_identity())
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1)
        print(json.dumps({"status": report["status"], "out": str(args.out)}))
        return EXIT_OF_STATUS[report["status"]]
    except SystemExit as exc:  # argparse: an argument error is an input stop, never a fail
        return EXIT_STOP if exc.code else EXIT_PASS
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
