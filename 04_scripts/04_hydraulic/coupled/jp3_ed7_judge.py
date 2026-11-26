"""436.9 edition 7 path 1 judges at the judge commit T (``jp3_remedy_spec_v7.md`` revision 6,
4 step 5a, 5.2, 6.1 .. 6.3; erratum 1 1-2 / 1-3).

The run commit C (8a2a52ce) runs the lines; this tool, at T (a child of C that changes only the
judge tools of ``04_scripts`` and ``05_tests``), judges them. The edition 6 judges
(``jp3_ed6_judge.py``) stay as they are for the edition 6 replays; the readings they share are
imported from there.

Sub-commands (every one writes ``--out``, never overwritten):

``j9main``      ``--edition 7`` (spec 6.2): ``ed7_j9_main`` (VBM / LSM1 .. LSM4, 388 lines)
                against the stored V0 lines; settings VBM -> VB, LSM<n> -> LS<n> of the 436.8
                tables; the edition 6 readings (1) .. (3); J7 by the spec 6.1 comparison
                ``(name, leg, reason)`` (``jp3_ed7_rules.j7_items_ed7``) in both tables;
                J-P3 = the edition 6 judged set (200 rows, rev 7 counted) plus the ③ rev 7
                condition reads of the T4h (``jp3_rev7_condition``; 0 reads: not judgeable).
``sens``        Spec 6.2 on ``sens_keys_ed7.json`` (460 lines, sealed sha). Unit verdicts of
                every (setting, row, phase) against V0 (the fixed table's form: J7 6.1, reading
                (1), the stiffness exception on all ten sensitivity settings, R15 worsening fails
                both R15 units). The 40 probe units (judged four AND ``probe_seen``; the key
                file's ``probe_seen`` of the six record settings is ignored, audit M-3) are
                compared both ways with the fixed table (``commands_sha256``, verdict) before
                any count: a difference is ``setting_defect`` and nothing is counted. Then the
                cluster rule (k = 4, the four judged settings at once) over the unobserved units
                plus the fixed table's failed units. The six record settings are reported,
                never judged.
``confirm``     Spec 6.3: the D 24 lines (``ed7_probe.py --part d``) are compared both ways
                with the fixed table first (``commands_sha256``, V0 verdict, FAULT reasons,
                condition and line J-P3a breach reads; a difference is ``setting_defect``).
                Then G1 (171 lines of ``confirm_g1_grid171.json``): V0 pair by
                ``int(run_id)``; an opportunity line (``counted_for_k``, V0 pass) fails on
                ``event_output.pass`` not true or a ``WARN_PROBE_RETRACT_NOT_OPENED`` new
                against the stored V0 run (Q7-C4); the failures plus the D VBM fixed failures
                over k = 3 fail; FAULT 0 and J-P3 (171 rows + ③ rev 7 condition) on all 171;
                the U832 lines are a record table (gates, offset).
``t8``          P7-1: ``ed7_t8`` (22 jobs x VBM, VBM0): a pair without
                ``WARN_ROD_PRESSURE_FALLBACK`` on both lines has the same ``commands_sha256``;
                the 6.1 identity of every VBM / VBM0 line (erratum 1 1-8: the VBM0 tags found
                are recorded, another tag is a setting defect).
``l1ref``       Erratum 1 1-9 conditions 1 .. 3 on the four L1 reference runs of the l1ref step
                (``L1_VBM0``, ``L1_VBM``, ``L1a_VBM0``, ``L1a_VBM``, each with its
                ``<stem>_t4h``): every r79 line carries every 6.1 item in its line or its T4h
                meta (tag, ``p1_patch``, components, ``lsb_settings``, ``probe_d6_settings``;
                ③ on: record revision 7 / edition 10902ffd and ``run_extend_start_revision``
                7; ③ off: no record); a missing or other item is a setting defect; the values
                read per source are recorded (``identity_sources``).
``cases``       P7-2: ``ed7_cases`` (cases E and F x VBM, LSM1 .. LSM4): identity, every row a
                judged J-P3 row (10), no J-P3 breach and no ③ rev 7 condition breach.
``hash-match``  ``commands_sha256`` of ``--rows`` against ``--reference`` by job (the edition 6
                rule); ``--expect-spec-edition`` also checks the ③ rev 7 records' edition.
``probe-repro`` P7-3 / P7-9: the C probe arm a2 lines (114) against the probe 6bfb2560 a2
                lines (hash match, every job), their ③ rev 7 ``spec_edition`` (10902ffd), and
                the fixed table (40 units, 24 D lines) recomputed from the C lines against the
                sealed one, both ways; a difference of either (P7-3 hash or P7-9 row) is a
                ``setting_defect`` (user decision 15), never a judged failure.

``sens`` J-P3 counts the key file's ``judged`` lines (the four judged settings; the six record
settings' J-P3 is a record, user decision 13). ``--out`` is meant to lie outside the judge
worktree (its ``is_clean`` in later reports) and outside every run step folder (the step folder
lists, audit M-5).

Every report records the inputs' sha256 and this checkout's HEAD / ``is_clean``. Inputs only the
judge reads (fixed table, probe rows, D V0 pair key file, V0 rows, key files) are pinned here;
a run step output is checked against its step's ``.done`` marker (``--step-done``: exit 0, the
run commit, a clean end identity, the file inside the step folder); a mismatch is
``setting_defect`` (erratum 1 1-2 condition 2). Records (never judged): the LEVEL deadlock
signature (6.2) and the Q7-D3 twist records per line.

======  ==================  ====================================================================
exit    status              meaning
======  ==================  ====================================================================
0       ``pass``            no failure, no setting defect, no not-judgeable reason
1       ``failed``          a counted failure (the other reasons kept)
2       ``setting_defect``  no failure; an identity defect, another input sha256 or step record,
                            a reproduction difference against the fixed table, a J-P3 row count
2       ``not_judgeable``   no failure, no defect; a missing line / V0 pair, 0 judged rows or
                            units, no ③ rev 7 condition read, an existing ``--out``
3       ``error``           a tool error (every unexpected exception)
======  ==================  ====================================================================
Status order (spec 6.1): failed > setting_defect > not_judgeable > pass; a reproduction
difference stops before any count (``setting_defect``, the step is not judgeable).

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root):
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_ed7_judge.py j9main --edition 7
      --rows <j9main_a1/ed7_j9_main.jsonl> --step-done <j9_runs/8a2a52ce/j9main.done>
      --v0 <v5/main.jsonl> --out <report.json>
  python -I -B ... sens --keys <sens_keys_ed7.json> --rows <sens.jsonl> --step-done <..>
      --v0 <v5/main.jsonl> --fixed-table <fixed_table_a2.json> --out <report.json>
  python -I -B ... confirm --g1-keys <confirm_g1_grid171.json> --g1-rows <confirm_g1.jsonl>
      --d-rows <ed7_probe_d.jsonl> --step-done <confirm.done> --fixed-table <..>
      --grid-keys <confirm_b_grid192.json> --grid-root <repo> --out <report.json>
  python -I -B ... t8 --rows <ed7_t8.jsonl> --step-done <impl_t8.done> --main-jsonl <..> --out ..
  python -I -B ... cases --rows <ed7_cases.jsonl> --step-done <impl_cases.done> --out ..
  python -I -B ... probe-repro --rows <ed7_probe_a2.jsonl> --step-done <impl_probe.done>
      --reference <6bfb2560 ed7_probe.jsonl> --fixed-table <..> --v0 <..> --grid-keys <..>
      --grid-root <repo> --probe-keys <probe_keys_ed7.json> --sens-keys <sens_keys_ed7.json>
      --out <report.json>
The stdout's last line is JSON with ``status`` and the report path (no judged values).
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _path in (HERE, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed6_judge as ed6  # noqa: E402
import jp3_ed7_rules as rules  # noqa: E402
import jp3_j9main_judge as base  # noqa: E402

EXIT_PASS, EXIT_FAILED, EXIT_STOP, EXIT_ERROR = 0, 1, 2, 3
EXIT_OF_STATUS = {"pass": EXIT_PASS, "failed": EXIT_FAILED, "setting_defect": EXIT_STOP,
                  "not_judgeable": EXIT_STOP}
RUN_COMMIT = "8a2a52ce2c07d2af11a6212a2932d2061261f156"
"""The edition 7 run commit C (spec 5.1, erratum 1)."""
SPEC_V7_SHA256 = "10902ffdb763aa092588b1be0dd13f55874826b489f9aa9f1351dd7f48c1da45"
ED7_SPEC_EDITION = SPEC_V7_SHA256[:8]
"""``spec_edition`` of every ③ rev 7 record at C (6.1 identity)."""
ED7_REVISION = 7
ED7_TAG = "final_C4G2_P3X_LAS_K1_LSB"
ED7_P3_OFF_TAG = "final_C4G2_LAS_K1_LSB"
"""Spec 3.6 / 6.1: the ③-on judged tag and the ③-off tag (VBM0, VBKM0)."""
ED7_COMPONENTS = ("A_i", "A_ib", "A_ii", "B3")
SETTING_MAP_ED7 = {"VBM": "VB", "LSM1": "LS1", "LSM2": "LS2", "LSM3": "LS3", "LSM4": "LS4"}
"""Spec 6.2: the 436.8 table labels of the edition 7 j9_main settings."""
J9_MAIN_JUDGED_ROWS = 200
"""The edition 6 judged set of the j9_main layout (``jp3_ed6_judge.J9_MAIN_JUDGED_ROWS``: the
same jobs; the head-only declarations follow the case path, not the plant)."""
CASE_ROWS = 10
D_COUNTED_SETTING = "VBM"
"""Spec 6.3: the D lines whose V0 failures are added to the G1 count (VBMslow: a record)."""
PROBE_ARM = "a2"
PROBE_SENS_PLANTS = {"VBMslow": "Mslow", "VBMfast": "Mfast", "VBMc005": "Mc005",
                     "VBMc04": "Mc04"}
PROBE_D_PLANTS = {"VBM": "M", "VBMslow": "Mslow"}
EXPECTED_SENS_UNITS = 40
EXPECTED_D_LINES = 24
EXPECTED_PROBE_LINES = 114
PINNED_SHA256 = {
    "fixed_table": "f7754a693c75da218a0ccc0eeb42c598cd4843034f874b70e47a709eaf4554d8",
    "probe_rows": "1107b30962a038ec9ebccdd19543338f7df771261aa208ef458de6b814817ce9",
    "grid_keys": "4e80e69bd2233b994853ae3f60ed0749f2c39c7dbb6390bc012b016efa5cf85b",
    "v0": "9ad749907c34c9e9efb77579a8ab6e3b1f86cdc32d36162c0029005ca545b29e",
    "sens_keys": "be930b75a375877d07fc84fa98a9f8b0ee463f5b592319cfd6869fcc62a05b1b",
    "g1_keys": "684054abb1ad05d8f82141f58eafdfa3c096edae1c05c9a4b9e8ae9ffe5b5dec",
    "probe_keys": "189dbb1315e2267812a1a14724c1cf405c96b70e2f43735ee22da940b28053da",
    "main_jsonl": "9ad749907c34c9e9efb77579a8ab6e3b1f86cdc32d36162c0029005ca545b29e",
}
"""Erratum 1 1-2 table: the inputs the judge alone reads (setting defect on another sha256)."""
SENS_REPRO_FIELDS = ("commands_sha256", "verdict")
D_REPRO_FIELDS = ("commands_sha256", "v0_verdict", "fault_reasons", "condition_breach_reads",
                  "line_jp3a_breach_reads")
"""Spec 6.2 / 6.3 "재현": what a rerun must keep of the fixed table."""
FAILING_KINDS = ("fail", "stop")
VERDICT_PASS, VERDICT_FAIL, VERDICT_MISSING = "pass", "fail", "missing"
R15_ROW = "R15"
R15_ITEM = "R15 worsening (J2, erratum 3 3-1)"
LEGS = ("FL", "FR", "RL", "RR")
STALL_ARRAYS = ("t_s", "phase", "motor_stroke_m")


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


def require_files(*paths: Path) -> None:
    missing = [str(path) for path in paths if not Path(path).is_file()]
    if missing:
        raise NotJudgeable(f"input files missing: {missing}")


def pinned_input(path: Path, name: str) -> dict:
    """The input record of a judge-only input whose sha256 is pinned (erratum 1 1-2).

    Raises:
        NotJudgeable: The file is missing.
        SettingDefect: Another sha256.
    """
    require_files(path)
    digest = file_sha256(path)
    if digest != PINNED_SHA256[name]:
        raise SettingDefect(f"{name} {Path(path).name}: sha256 {digest} is not the pinned "
                            f"{PINNED_SHA256[name]}")
    return {"path": str(path), "sha256": digest, "pinned": True}


def step_output_problems(done_path: Path, outputs: Iterable[Path],
                         run_commit: str = RUN_COMMIT) -> list[str]:
    """Erratum 1 1-2 condition 2: a run step output is the one its step recorded - the
    ``.done`` marker (``Complete-Step`` of the edition 7 run steps) has exit 0, the run commit,
    an end identity with that head and a clean tree, and every output lies in its folder."""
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


def _is_inside(path: Path, folder: Path) -> bool:
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
    except ValueError:
        return False
    return True


def checked_step_outputs(done_path: Path | None, outputs: list[Path],
                         run_commit: str) -> dict:
    """The step record check of :func:`step_output_problems` as an input record.

    Raises:
        SettingDefect: A step record problem.
        NotJudgeable: No ``--step-done`` given.
    """
    if done_path is None:
        raise NotJudgeable("no --step-done (erratum 1 1-2 condition 2: the run step record)")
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


def read_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def status_of(basis: Mapping) -> str:
    """Spec 6.1 order: failed > setting_defect > not_judgeable > pass."""
    if basis["failures"]:
        return "failed"
    if basis["setting_defects"]:
        return "setting_defect"
    if basis["not_judgeable"]:
        return "not_judgeable"
    return "pass"


# ------------------------------------------------------------------------------ identity
def _plain(value):
    return json.loads(json.dumps(value))


def identity_of_options(options) -> dict:
    """The 6.1 identity a line of these ``HydraulicOptions`` must carry: options, components,
    ``lsb_settings``, ``probe_d6_settings``, ③ on or off (``extend_start_rev7``)."""
    import verdict_runs

    from outrigger_sim.control.ground_contact import ProbeD6Settings
    from outrigger_sim.control.lock_start_b import LockStartBSettings

    lsb = LockStartBSettings(components=options.lsb_components, **options.lsb_parameter_dict)
    d6 = ProbeD6Settings(**options.probe_d6_dict)
    return {"hydraulic_options": _plain(options.to_dict()),
            "lsb_components": list(lsb.components),
            "lsb_settings": _plain(verdict_runs.meta_for_json(lsb.to_meta())),
            "probe_d6_settings": _plain(verdict_runs.meta_for_json(d6.to_meta())),
            "p3_on": bool(options.extend_start_rev7)}


@functools.cache
def _setting_identity_json(setting: str) -> str:
    import run_v5

    options = run_v5.options_of(setting)[1]
    if options is None:
        raise SettingDefect(f"setting {setting} has no hydraulic options")
    return json.dumps(identity_of_options(options))


def setting_identity(setting: str) -> dict:
    """:func:`identity_of_options` of a ``run_v5`` setting (cached)."""
    return json.loads(_setting_identity_json(setting))


R79_META_FIELDS = ("lsb_components", "lsb_settings", "probe_d6_settings")
"""The identity fields an r79 line leaves to its T4h meta (``l1ref`` lines of edition 6)."""


def r79_identity_view(row: Mapping, meta: Mapping | None) -> dict:
    """An r79 line with the identity fields it lacks taken from its T4h meta (None: absent);
    the line's top-level ``extend_bound_check`` stands for a missing
    ``hydraulics_record.extend_bound_check``."""
    view = dict(row)
    for name in R79_META_FIELDS:
        if name not in view:
            view[name] = None if meta is None else meta.get(name)
    record = dict(view.get("hydraulics_record") or {})
    if record.get("extend_bound_check") is None and view.get("extend_bound_check") is not None:
        record["extend_bound_check"] = view["extend_bound_check"]
        view["hydraulics_record"] = record
    return view


IDENTITY_SOURCE_FIELDS = ("controller_tag", "hydraulic_options.p1_patch", "lsb_components",
                          "lsb_settings", "probe_d6_settings", "extend_bound_check",
                          "run_extend_start_revision")
"""Erratum 1 1-9 condition 3: the 6.1 identity items read per source (line, T4h meta)."""
RECORD_IDENTITY_KEYS = ("rule_revision", "spec_edition", "carry_end_rule", "retract_start_rule",
                        "identity_consistent")
"""The identity keys of a ③ record (its counts are not identity and are not recorded)."""


def _field(document: Mapping | None, dotted: str):
    node = document
    for part in dotted.split("."):
        if not isinstance(node, Mapping) or part not in node:
            return _ABSENT
        node = node[part]
    return node


_ABSENT = "<absent>"


def identity_source_values(lines: list[tuple[Mapping, Mapping | None]]) -> dict:
    """Erratum 1 1-9 condition 3: per identity item and source (``row`` / ``meta``) the
    distinct values read (sha256 of their JSON -> count and one value), so the report shows
    where every item came from (``<absent>`` when a source lacks it)."""
    out: dict[str, dict[str, dict]] = {}
    for name in IDENTITY_SOURCE_FIELDS:
        sources: dict[str, dict] = {"row": {}, "meta": {}}
        for row, meta in lines:
            for source, document in (("row", row), ("meta", meta)):
                value = _field(document, name)
                if name == "extend_bound_check" and source == "row" and value == _ABSENT:
                    value = _field(document, "hydraulics_record.extend_bound_check")
                if name == "extend_bound_check" and isinstance(value, Mapping):
                    value = {key: value.get(key, _ABSENT) for key in RECORD_IDENTITY_KEYS}
                text = json.dumps(value, sort_keys=True, default=str)
                digest = hashlib.sha256(text.encode()).hexdigest()[:16]
                entry = sources[source].setdefault(digest, {"count": 0, "value": value})
                entry["count"] += 1
        out[name] = sources
    return out


def ed7_identity_problems(row: Mapping, expected: Mapping, *,
                          whole_options: bool = True) -> list[str]:
    """Spec 6.1 identity of one edition 7 line: the tag (③ on / off), ``hydraulic_options``
    (all of them, or with ``whole_options`` False only ``p1_patch``: the r79 lines), the
    ``lsb_components`` (as a set, no repeat) and ``lsb_settings``, ``probe_d6_settings``; a ③
    record has ``rule_revision`` 7, the sealed edition 10902ffd and the default rules (a ③-off
    line has none)."""
    from outrigger_sim.control.extend_start_bound import is_default_rule_identity

    problems = []
    tag = ED7_TAG if expected["p3_on"] else ED7_P3_OFF_TAG
    if row.get("controller_tag") != tag:
        problems.append(f"controller_tag {row.get('controller_tag')!r} is not {tag}")
    options = _plain(row.get("hydraulic_options"))
    if whole_options and options != expected["hydraulic_options"]:
        problems.append("hydraulic_options differ from the setting's")
    elif not whole_options and (options or {}).get("p1_patch") != expected[
            "hydraulic_options"].get("p1_patch"):
        problems.append("hydraulic_options.p1_patch differs from the setting's")
    components = row.get("lsb_components")
    if (not isinstance(components, list) or len(set(components)) != len(components)
            or set(components) != set(expected["lsb_components"])):
        problems.append(f"lsb_components {components!r}")
    for name in ("lsb_settings", "probe_d6_settings"):
        if _plain(row.get(name)) != expected[name]:
            problems.append(f"{name} differ from the setting's")
    check = (row.get("hydraulics_record") or {}).get("extend_bound_check")
    if not expected["p3_on"]:
        if check is not None:
            problems.append("a ③ record on a ③-off line")
        return problems
    if check is None and row.get("head_only_declared") is not True:
        problems.append("no ③ record on a ③-on line (not declared head-only)")  # audit R-10
    elif check is not None and not isinstance(check, dict):
        problems.append("extend_bound_check is not an object")
    elif isinstance(check, dict):
        if check.get("rule_revision") != ED7_REVISION:
            problems.append(f"extend_bound_check.rule_revision {check.get('rule_revision')!r}")
        if check.get("spec_edition") != ED7_SPEC_EDITION or not is_default_rule_identity(check):
            problems.append(f"extend_bound_check identity (spec_edition "
                            f"{check.get('spec_edition')!r})")
    return problems


def identity_defects(rows: Iterable[Mapping], identity_of=None) -> list[dict]:
    """Every line whose 6.1 identity fails (``identity_of(row)``: its expected identity,
    default the ``run_v5`` setting of the line)."""
    identity_of = identity_of or (lambda row: setting_identity(row["job"]["setting"]))
    out = []
    for row in rows:
        problems = ed7_identity_problems(row, identity_of(row))
        if problems:
            out.append({"job": row["job"], "problems": problems})
    return out


# ------------------------------------------------------------------------------ J-P3
def jp3_judged_rows(jp3: Mapping) -> int:
    """Judged rows of the hold revision judgements (revisions 5, 6 and 7)."""
    total = 0
    for revision in (5, 6, 7):
        judgement = jp3.get(f"rev{revision}") or {}
        if judgement.get("status") in (None, "no_judged_runs"):
            continue
        total += int(judgement.get("runs_judged") or 0)
    return total


def jp3_basis(jp3: Mapping, expected_rows: int | None) -> tuple[list, list, list]:
    """``jp3_ed6_judge.jp3_basis`` with the rev 7 rows counted."""
    from j_p3_inputs import HOLD_REVISIONS, has_judged_breach

    hold = [jp3.get(f"rev{revision}") or {} for revision in HOLD_REVISIONS]
    revision_statuses = set((jp3.get("status_by_revision") or {}).values())
    own_statuses = {judgement.get("status") for judgement in hold}
    failures = ["J-P3 H-7"] if (jp3["status"] == "H-7" or "H-7" in revision_statuses
                                or any(has_judged_breach(j) for j in hold)) else []
    defects, unjudged = [], []
    if jp3["status"] == "setting_defect" or "setting_defect" in (
            own_statuses | revision_statuses) or sum(
            jp3.get(key) or 0 for key in base.JP3_ROW_DEFECT_COUNTS):
        defects.append("J-P3 setting_defect")
    judged = jp3_judged_rows(jp3)
    if judged == 0:
        unjudged.append("J-P3 0 judged rows")
    elif expected_rows is not None and judged != expected_rows:
        defects.append(f"J-P3 judged rows {judged} != {expected_rows}")
    unjudged += [f"J-P3 {s}" for s in sorted({jp3["status"], *own_statuses} - {None})
                 if s in base.JP3_NOT_JUDGEABLE]
    return failures, defects, unjudged


def jp3_of_rows(rows: list[dict], folders: tuple[Path, ...]) -> dict:
    from j_p3_inputs import j_p3_over_rows

    return j_p3_over_rows(base.j_p3_rows(rows, folders), edition5_order=True)


def condition_judgement(rows: Iterable[Mapping], folders: tuple[Path, ...]) -> dict:
    """③ rev 7 condition (spec 3.5 / 6.1) of the lines: ``jp3_rev7_condition.line_condition``
    of each line on its T4h (located like every other T4h read) and the summary."""
    import jp3_rev7_condition as rev7
    import judge4368_common as common

    entries = []
    for row in rows:
        located = common.locate_t4h(dict(row), folders)
        record = rev7.read_t4h(located["path"]) if located["status"] == common.T4H_FOUND \
            else None
        if record is None:
            entry = rev7.line_condition(dict(row), None)
        else:
            entry = rev7.line_condition(dict(row), record.arrays, record.meta,
                                        record.array_names)
        entry.pop("reads", None)  # counts only in the report (the reads stay in the T4h)
        entries.append(entry)
    return {"summary": rev7.summarize(entries), "lines": entries}


def condition_basis(condition: Mapping) -> tuple[list, list, list]:
    """(failures, setting defects, not judgeable) of a ③ rev 7 condition judgement."""
    summary = condition["summary"]
    if summary["status"] == "fail":
        return ["J-P3 ③ rev 7 condition breach"], [], []
    if summary["status"] == "setting_defect":
        return [], ["J-P3 ③ rev 7 condition setting_defect"], []
    if summary["status"] == "not_judgeable":
        return [], [], ["J-P3 ③ rev 7 condition: no condition read (판정 불가)"]
    return [], [], []


NO_EVENT_STATE = "no_event"
"""An r79 line without an event time: no "first PROBE after the event", no condition read."""


def r79_condition_entry(line: Mapping, t4h_path: Path | None) -> dict:
    """③ rev 7 condition of one r79 line (T-JR-12a / 12b, user decision 14, 2026-11-25): the
    T4h condition arrays are required (missing file or array: ``setting_defect``); a declared
    head-only line is ``head_only``; the event time is the line's ``t_event_s`` (r79 lines
    carry none so far): without one the line has no condition read (``no_event``)."""
    import jp3_rev7_condition as rev7

    view = {**dict(line), "job": {"setting": line.get("v5_setting")}}
    record = None if t4h_path is None else rev7.read_t4h(Path(t4h_path))
    base_entry = {"setting": line.get("v5_setting"), "t4h_file": line.get("t4h_file"),
                  "key": line.get("key"), "is_judged_plant": rev7.is_judged_plant(view)}
    if record is None or record.arrays is None:
        missing = ["t4h file"] if record is None else sorted(
            set(rev7.T4H_ARRAYS) - set(record.array_names))
        return {**base_entry, "head_only_declared": None, "state": "setting_defect",
                "missing": missing}
    entry = rev7.line_condition(view, record.arrays, record.meta, record.array_names)
    entry.pop("reads", None)
    if entry["state"] == "setting_defect" and entry.get("missing") == ["t_event_s"]:
        return {**entry, "key": line.get("key"), "state": NO_EVENT_STATE,
                "condition_reads": 0, "condition_breach_reads": 0}
    return {**entry, "key": line.get("key")}


def r79_condition_judgement(lines: Iterable[tuple[Mapping, Path | None]]) -> dict:
    """The r79 condition entries of the J-P3 judged lines and their summary."""
    import jp3_rev7_condition as rev7

    entries = [r79_condition_entry(line, path) for line, path in lines]
    summary = rev7.summarize(entries)
    summary["no_event_lines"] = sum(entry["state"] == NO_EVENT_STATE for entry in entries)
    return {"summary": summary, "lines": entries}


def r79_condition_basis(condition: Mapping) -> tuple[list, list, list]:
    """(failures, setting defects, records) of an r79 condition judgement: a breach fails, a
    missing input is a setting defect, 0 condition reads is "해당 없음" (a record; the rev 6
    J-P3 of the line is judged as before; user decision 14, T-JR-12a / 12b only)."""
    summary = condition["summary"]
    if summary["status"] == "fail":
        return ["J-P3 ③ rev 7 condition breach"], [], []
    if summary["status"] == "setting_defect":
        return [], ["J-P3 ③ rev 7 condition setting_defect (T4h arrays or a declaration)"], []
    if summary["status"] == "not_judgeable":
        return [], [], ["J-P3 ③ rev 7 condition: no condition read (해당 없음, 기록)"]
    return [], [], []


def is_judged_grade(line: Mapping) -> bool:
    """A J-P3 judged sensor grade (ideal / normal) of the line's ③ record."""
    from outrigger_sim.control.extend_start_bound import is_judged_sensor_grade

    check = (line.get("hydraulics_record") or {}).get("extend_bound_check") \
        or line.get("extend_bound_check") or {}
    return is_judged_sensor_grade(check.get("sensor_grade"))


# ------------------------------------------------------------------------------ records
def stall_record(row: Mapping, folders: tuple[Path, ...]) -> bool | None:
    """Spec 6.2 LEVEL deadlock signature of a line (None: its T4h arrays are not readable)."""
    import judge4368_common as common
    import numpy as np

    located = common.locate_t4h(dict(row), folders)
    if located["status"] != common.T4H_FOUND:
        return None
    with np.load(located["path"], allow_pickle=False) as data:
        if any(name not in data.files for name in STALL_ARRAYS):
            return None
        arrays = {name: np.asarray(data[name]) for name in STALL_ARRAYS}
    t_event = row.get("t_event_s")
    return rules.is_stall_signature_ed7(arrays["phase"].astype(str), arrays["t_s"],
                                        arrays["motor_stroke_m"],
                                        None if t_event is None else float(t_event))


def line_records(rows: Iterable[Mapping], folders: tuple[Path, ...]) -> dict:
    """Records of every line (never judged): the deadlock signature and the Q7-D3 twist
    records, with their totals (a line without the record is counted apart, never as 0)."""
    lines, totals = [], Counter()
    for row in rows:
        stall = stall_record(row, folders)
        twist = rules.twist_branch_records(row)
        lines.append({"job": row["job"], "t4h_file": row.get("t4h_file"),
                      "stall_signature": stall, "twist_records": twist})
        totals["lines"] += 1
        totals["stall_signature_lines"] += stall is True
        totals["stall_not_readable"] += stall is None
        totals["twist_record_missing"] += twist is None
        for name in ("shots_twist_before_over_limit", "twist_over_limit_entries_in_shot_window"):
            totals[name] += (twist or {}).get(name) or 0
        totals["shots_within_10s_after_event"] += (twist or {}).get(
            "shots_within_10s_after_event") or 0
    return {"rule": "spec 6.2 LEVEL deadlock signature; dynamics Q7-D3 records (never judged)",
            "totals": dict(totals), "lines": lines}


# ------------------------------------------------------------------------------ unit verdicts
def replace_j7(table: dict, rows_by: Mapping, reference: str) -> None:
    """Spec 6.1: the J7 items of every setting become ``j7_items_ed7`` against the line of the
    same row and phase of ``reference`` (V0, or VB for the LS table)."""
    base_rows = {(row["row"], row["phase"]): row for row in rows_by.get(reference, [])}
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows_by.get(reference, []):
        groups[row["group"]].append(row)
    for setting, part in table.items():
        items = [item for item in part["items"] if item["item"] != "J7"]
        for row in rows_by.get(setting, []):
            ref = base_rows.get((row["row"], row["phase"]))
            if ref is None:
                continue
            items += [{"row": row["row"], "phase": row["phase"], **item}
                      for item in rules.j7_items_ed7(ref, row, groups[ref["group"]])]
        part["items"] = items


def apply_stiffness_exception(table: dict, settings: Iterable[str]) -> list[dict]:
    """Spec 6.2 single condition (``rules.is_j7_stiffness_exempt``) on ``settings``, per unit."""
    exempted = []
    allowed = set(settings)
    for setting, part in table.items():
        if setting not in allowed:
            continue
        by_unit: dict[tuple, list[dict]] = defaultdict(list)
        for item in part["items"]:
            if item["item"] == "J7" and item["kind"] == "fail":
                by_unit[(item["row"], item["phase"])].append(item)
        for (row, phase), items in by_unit.items():
            if not rules.is_j7_stiffness_exempt([item["detail"] for item in items]):
                continue
            for item in items:
                item["kind"] = "record"
                item["j7_exempt"] = True
            exempted.append({"setting": setting, "row": row, "phase": phase,
                             "names": sorted({item["detail"] for item in items})})
    return exempted


def unit_table(metrics: list[dict], v0_rows: list[dict], exempt_settings: Iterable[str]) -> dict:
    """The judged items of every (setting, row, phase) against V0 (the fixed table's form)."""
    import judge_stage1_4368 as path1

    rows_by = path1._by_setting(list(metrics) + list(v0_rows))
    settings = tuple(sorted({metric["setting"] for metric in metrics}))
    table = base._full_items(rows_by, settings, base.V0_SETTING)
    replace_j7(table, rows_by, base.V0_SETTING)
    moved = ed6.apply_reading_1(table, rows_by, base.V0_SETTING)
    exempted = apply_stiffness_exception(table, exempt_settings)
    s8 = ed6.s8_items(rows_by, settings)
    r15 = ed6.sens_r15_worsening(rows_by, settings)
    return {"table": table, "reading_1_moved": moved, "j7_exempt": exempted, "S8": s8,
            "r15": r15}


def unit_verdicts(metrics: list[dict], judged: Mapping) -> dict[tuple, dict]:
    """``(setting, row, phase)`` -> verdict (pass / fail / missing) and its item texts."""
    by_unit: dict[tuple, list[dict]] = defaultdict(list)
    for setting, part in judged["table"].items():
        for item in part["items"]:
            by_unit[(setting, item["row"], str(item["phase"]))].append(item)
    for entry in (judged["S8"]["failures"] + judged["S8"]["stops"]
                  + judged["S8"]["not_judgeable"]):
        by_unit[(entry["setting"], entry["row"], str(entry["phase"]))].append(entry)
    no_reference = {(setting, row, str(phase)) for setting, part in judged["table"].items()
                    for row, phase in part["no_reference"]}
    out = {}
    for metric in metrics:
        unit = (metric["setting"], metric["row"], str(metric["phase"]))
        items = by_unit.get(unit, [])
        failed = [_item_text(item) for item in items if item["kind"] in FAILING_KINDS]
        unjudged = [_item_text(item) for item in items if item["kind"] == "not_judgeable"]
        if unit in no_reference:
            unjudged.append("no V0 line of the same row and phase")
        _add_r15(judged["r15"], metric, failed, unjudged)
        verdict = VERDICT_FAIL if failed else (VERDICT_MISSING if unjudged else VERDICT_PASS)
        out[unit] = {"verdict": verdict, "failed_items": failed, "not_judgeable_items": unjudged}
    return out


def _item_text(item: Mapping) -> str:
    detail = item.get("detail")
    if isinstance(detail, list):
        detail = ",".join(map(str, detail))
    return f"{item['item']} {item['kind']}: {detail}"


def _add_r15(r15: Mapping, metric: Mapping, failed: list, unjudged: list) -> None:
    """Erratum 3 3-1 on an R15 unit: both phases of a worse setting fail (6.2 reading (b))."""
    if metric["row"] != R15_ROW:
        return
    entry = r15.get(metric["setting"]) or {"state": "판정 불가", "worse": False,
                                           "reason": "no R15 worsening entry"}
    if entry["worse"]:
        failed.append(R15_ITEM)
    elif entry["state"] == "판정 불가":
        unjudged.append(f"{R15_ITEM}: {entry.get('reason')}")


def phase_of(job: Mapping) -> str:
    """The phase inside a row (spec 6.2): the offset of an event job, else the eps."""
    if "offset_s" in job:
        return f"o{float(job['offset_s']):g}"
    return f"e{float(job.get('eps', 0.0)):g}"


def metric_of(row: dict, folders: tuple[Path, ...], label: str) -> dict:
    """436.8 path 1 metrics of a line under ``label`` (its own setting name or a table label)."""
    import judge_stage1_4368 as path1

    metric = path1.metrics(row, folders)
    metric["setting"] = label
    metric["soil_stop_crawler"] = row.get("soil_stop_crawler")
    return metric


def v0_metrics(v0_path: Path) -> list[dict]:
    """The stored V0 metric rows (``--v0`` pinned)."""
    import judge4368_common as common

    rows = base.stored_v0_rows(v0_path, PINNED_SHA256["v0"])
    return ed6.metric_rows(rows, tuple(common.t4h_folders(v0_path, rows)), {})


def t4h_folders_of(rows_path: Path, rows: list[dict]) -> tuple[Path, ...]:
    import judge4368_common as common

    return tuple(common.t4h_folders(rows_path, rows))


# ------------------------------------------------------------------------------ j9main
def check_rows(rows: list[dict], expected_jobs: list[dict], settings: tuple[str, ...]) -> None:
    """``jp3_ed6_judge.check_rows`` (the rows are exactly the batch jobs)."""
    try:
        ed6.check_rows(rows, expected_jobs, settings)
    except ed6.NotJudgeable as exc:
        raise NotJudgeable(str(exc)) from exc


def _relabelled_metrics(rows: list[dict], folders: tuple[Path, ...]) -> list[dict]:
    return [metric_of(row, folders, SETTING_MAP_ED7.get(row["job"]["setting"],
                                                        row["job"]["setting"]))
            for row in rows]


def judge_j9main(rows_path: Path, v0_path: Path, step: dict) -> dict:
    """``j9main --edition 7`` (module docstring)."""
    import judge_stage1_4368 as path1
    import run_v5

    rows = base.read_rows(rows_path)
    check_rows(rows, run_v5.ed7_batch_jobs(run_v5.ED7_J9_MAIN_BATCH), tuple(SETTING_MAP_ED7))
    v0_input = pinned_input(v0_path, "v0")
    folders = t4h_folders_of(rows_path, rows)
    rows_by = path1._by_setting(_relabelled_metrics(rows, folders) + v0_metrics(v0_path))
    vb, ls = path1.JUDGED_SETTING, path1.LS_SETTINGS
    j_vs_v0 = base._full_items(rows_by, (vb,), base.V0_SETTING)
    ls_vs_vb = base._full_items(rows_by, ls, vb)
    replace_j7(j_vs_v0, rows_by, base.V0_SETTING)
    replace_j7(ls_vs_vb, rows_by, vb)
    moved = ed6.apply_reading_1(j_vs_v0, rows_by, base.V0_SETTING)
    moved += ed6.apply_reading_1(ls_vs_vb, rows_by, vb)
    report = _j9main_items(j_vs_v0, ls_vs_vb, rows_by)
    jp3 = jp3_of_rows(rows, folders)
    condition = condition_judgement(rows, folders)
    report.update({"rule": "jp3_remedy_spec_v7.md 6.1 / 6.2 (readings (1) .. (3), J7 6.1), "
                           "path 1, judge commit T", "edition": 7,
                   "setting_map": SETTING_MAP_ED7, "rows": len(rows),
                   "inputs": {"rows": step, "v0": v0_input},
                   "J_vs_V0": j_vs_v0, "LS_vs_VB": ls_vs_vb, "reading_1_moved": moved,
                   "identity_defects": identity_defects(rows), "J-P3": jp3,
                   "J-P3_judged_rows": jp3_judged_rows(jp3), "rev7_condition": condition,
                   "records": line_records(rows, folders)})
    report["status_basis"] = j9main_basis(report)
    report["status"] = status_of(report["status_basis"])
    return report


def _j9main_items(j_vs_v0: dict, ls_vs_vb: dict, rows_by: dict) -> dict:
    """The edition 6 j9_main item groups (VB against V0; L-a / L-b / L-c / L-e; S8; R15)."""
    import judge_stage1_4368 as path1

    vb, ls = path1.JUDGED_SETTING, path1.LS_SETTINGS
    vb_items = j_vs_v0[vb]["items"]
    vb_failed_rows = {(i["row"], i["phase"]) for i in ed6.fail_items(vb_items)}
    l_a = [dict(i, setting=s) for s, part in ls_vs_vb.items()
           for i in ed6.fail_items(part["items"])
           if i["item"] in base.L_A_ITEMS and (i["row"], i["phase"]) not in vb_failed_rows]
    l_b = [dict(i, setting=s) for s, part in ls_vs_vb.items()
           for i in ed6.fail_items(part["items"]) if i["item"] in base.L_B_ITEMS]
    l_c = base.limit_cycle_suspects(rows_by)
    stops = [dict(i, setting=s) for table in (j_vs_v0, ls_vs_vb) for s, part in table.items()
             for i in part["items"] if i["kind"] == "stop"]
    l_e = [i for i in stops if i["setting"] in ls and i["item"] == "J11"]
    s8 = ed6.s8_items(rows_by, (vb, *ls))
    stops += s8["stops"]
    r15 = base.r15_worsening(rows_by)
    unjudgeable = [dict(i, setting=s) for table in (j_vs_v0, ls_vs_vb)
                   for s, part in table.items() for i in part["items"]
                   if i["kind"] == "not_judgeable"]
    unjudgeable += s8["not_judgeable"] + l_c["not_judgeable"] + base.r15_not_judgeable(r15)
    no_reference = {f"{name} {s}": part["no_reference"]
                    for name, table in (("J_vs_V0", j_vs_v0), ("LS_vs_VB", ls_vs_vb))
                    for s, part in table.items() if part["no_reference"]}
    counted = {(vb, i["row"], str(i["phase"]), i["item"]) for i in ed6.fail_items(vb_items)}
    counted |= {(i["setting"], i["row"], str(i["phase"]), i["item"]) for i in l_a + l_b}
    return {"vb_fail_items": len(ed6.fail_items(vb_items)),
            "vb_fail_pair_items": len(ed6.pair_items(vb_items)),
            "vb_fail_by_item": dict(Counter(i["item"] for i in ed6.fail_items(vb_items))),
            "baseline_failures": ed6.baseline_record(rows_by, counted),
            "r15_worsening": r15, "S8": s8, "L-a": l_a, "L-b": l_b, "L-c": l_c["suspects"],
            "L-e": l_e, "stops": stops, "not_judgeable_items": unjudgeable,
            "no_reference": no_reference}


def j9main_basis(report: Mapping) -> dict:
    """The status basis of ``j9main`` (the edition 6 counts plus the ③ rev 7 condition)."""
    counted = {"VB J1 .. J11 (pair items)": report["vb_fail_pair_items"],
               "R15 worsening (J2)": len(report["r15_worsening"]["failures"]),
               "S8 SA-4": len(report["S8"]["failures"]), "L-a": len(report["L-a"]),
               "L-b (relative)": len(report["L-b"]), "L-c": len(report["L-c"]),
               "stops (J11 H-7 / L-e, criteria 6 F-5)": len(report["stops"])}
    failures = [f"{name}: {count}" for name, count in counted.items() if count]
    jp3_failures, defects, unjudged = jp3_basis(report["J-P3"], J9_MAIN_JUDGED_ROWS)
    cond_failures, cond_defects, cond_unjudged = condition_basis(report["rev7_condition"])
    failures += jp3_failures + cond_failures
    defects += cond_defects
    if report["identity_defects"]:
        defects.insert(0, f"identity: {len(report['identity_defects'])} lines")
    not_judgeable = []
    if report["no_reference"]:
        not_judgeable.append(f"no_reference: {sum(map(len, report['no_reference'].values()))}")
    if report["not_judgeable_items"]:
        not_judgeable.append(f"not-judgeable items: {len(report['not_judgeable_items'])}")
    if not report["J_vs_V0"].get("VB", {}).get("runs"):
        not_judgeable.append("0 judged VB rows")
    return {"failures": failures, "setting_defects": defects,
            "not_judgeable": not_judgeable + unjudged + cond_unjudged}


# ------------------------------------------------------------------------------ keys
def sealed_key_document(path: Path, name: str) -> tuple[dict, dict]:
    """A sealed edition 7 key file (pinned sha256) and its input record.

    Raises:
        SettingDefect: Another sha256 or a line count other than ``expected_lines``.
    """
    record = pinned_input(path, name)
    document = read_json(path)
    if len(document["lines"]) != document["expected_lines"]:
        raise SettingDefect(f"{Path(path).name}: {len(document['lines'])} lines, "
                            f"{document['expected_lines']} expected")
    return document, record


def matched_lines(document: Mapping, rows: list[dict]) -> list[tuple[dict, dict]]:
    """``jp3_ed6_judge.matched_lines`` (one result line per key line, nothing else)."""
    try:
        return ed6.matched_lines(dict(document), rows)
    except ed6.NotJudgeable as exc:
        raise NotJudgeable(str(exc)) from exc


def fixed_table(path: Path) -> tuple[dict, dict]:
    """The sealed fixed table (P7-9) and its input record."""
    record = pinned_input(path, "fixed_table")
    table = read_json(path)
    units, d_lines = table["sens40_units"], table["d24_lines"]
    if len(units) != EXPECTED_SENS_UNITS or len(d_lines) != EXPECTED_D_LINES:
        raise SettingDefect(f"fixed table: {len(units)} units / {len(d_lines)} D lines")
    return table, record


def unit_id(setting: str, row: str, phase: str) -> str:
    return f"{setting} {row} {phase}"


def fixed_units_by_id(table: Mapping) -> dict[str, dict]:
    return {unit_id(unit["setting"], unit["row"], unit["phase"]): unit
            for unit in table["sens40_units"]}


# ------------------------------------------------------------------------------ sens
def judge_sens(keys_path: Path, rows_path: Path, v0_path: Path, fixed_path: Path,
               step: dict) -> dict:
    """``sens`` (module docstring)."""
    document, keys_input = sealed_key_document(keys_path, "sens_keys")
    table_doc, fixed_input = fixed_table(fixed_path)
    v0_input = pinned_input(v0_path, "v0")
    rows = base.read_rows(rows_path)
    pairs = matched_lines(document, rows)
    folders = t4h_folders_of(rows_path, rows)
    own = [metric_of(row, folders, row["job"]["setting"]) for _, row in pairs]
    settings = (*rules.SENSITIVITY_JUDGED, *rules.SENSITIVITY_RECORD)
    judged = unit_table(own, v0_metrics(v0_path), settings)
    if any(part["no_reference"] for part in judged["table"].values()):
        raise NotJudgeable("a key line without its V0 pair")
    verdicts = unit_verdicts(own, judged)
    units = sens_units(pairs, own, verdicts)
    report = {"rule": "jp3_remedy_spec_v7.md 6.2 (sensitivity), 6.1 (reproduction first), "
                      "path 1, judge commit T",
              "inputs": {"keys": keys_input, "rows": step, "v0": v0_input,
                         "fixed_table": fixed_input},
              "units": units, "j7_stiffness_exempt": judged["j7_exempt"],
              "reading_1_moved": judged["reading_1_moved"], "S8": judged["S8"],
              "r15_worsening": judged["r15"],
              "identity_defects": identity_defects([row for _, row in pairs]),
              "records": line_records([row for _, row in pairs], folders)}
    outcome = sens_outcome(units, table_doc)
    report.update(reproduction=outcome["reproduction"], cluster=outcome["cluster"],
                  unobserved_missing=outcome["unobserved_missing"],
                  record_settings_failures=outcome["record_settings_failures"])
    if outcome["reproduction"]["differences"]:  # spec 6.1: before any count, not judged
        report["status_basis"] = outcome["basis"]
        report["status"] = "setting_defect"
        return report
    report.update(_sens_jp3(pairs, folders, document))
    basis = report["status_basis"]
    for name in ("failures", "setting_defects", "not_judgeable"):
        basis[name] = outcome["basis"][name] + basis[name]
    if report["identity_defects"]:
        basis["setting_defects"].insert(0, f"identity: {len(report['identity_defects'])} lines")
    report["status"] = status_of(basis)
    return report


def sens_outcome(units: list[dict], table_doc: Mapping) -> dict:
    """Spec 6.2 on the unit verdicts: the 40 probe units against the fixed table both ways
    first (a difference: ``setting_defect``, no count); then the cluster rule (k = 4) over the
    unobserved units of the judged four plus the fixed table's failed units. A record setting
    unit is never compared or counted (its ``probe_seen`` is ignored, audit M-3)."""
    observed = {unit["id"]: unit for unit in units if unit["role"] == "probe_unit"}
    differences = rules.reproduction_differences(fixed_units_by_id(table_doc), observed,
                                                 SENS_REPRO_FIELDS)
    reproduction = {"fields": list(SENS_REPRO_FIELDS), "units": len(observed),
                    "differences": differences}
    record_failures = [unit["id"] for unit in units
                       if unit["role"] == "record" and unit["verdict"] == VERDICT_FAIL]
    if differences:
        return {"reproduction": reproduction, "cluster": None, "unobserved_missing": [],
                "record_settings_failures": record_failures,
                "basis": {"failures": [], "not_judgeable": [],
                          "setting_defects": [f"reproduction against the fixed table: "
                                              f"{len(differences)} differences"]}}
    unobserved = [unit for unit in units if unit["role"] == "unobserved"]
    cluster = rules.cluster_judgement_with_fixed(
        [{**unit, "failed": unit["verdict"] == VERDICT_FAIL} for unit in unobserved],
        rules.fixed_failed_units(table_doc["sens40_units"]))
    missing = [unit["id"] for unit in unobserved if unit["verdict"] == VERDICT_MISSING]
    not_judgeable = [f"unobserved units not judgeable: {len(missing)}"] if missing else []
    if cluster["status"] == "not_judgeable":
        not_judgeable.append("0 unobserved units")
    failures = (["cluster rule (k = 4, four judged settings)"]
                if cluster["status"] == "fail" else [])
    return {"reproduction": reproduction, "cluster": cluster, "unobserved_missing": missing,
            "record_settings_failures": record_failures,
            "basis": {"failures": failures, "setting_defects": [],
                      "not_judgeable": not_judgeable}}


def sens_units(pairs: list[tuple[dict, dict]], metrics: list[dict],
               verdicts: Mapping[tuple, dict]) -> list[dict]:
    """One entry per key line: its unit, role (``probe_unit`` = judged AND ``probe_seen``,
    ``unobserved`` = judged without, ``record`` = a record setting) and verdict."""
    out = []
    for (line, row), metric in zip(pairs, metrics, strict=True):
        setting = metric["setting"]
        unit = (setting, metric["row"], str(metric["phase"]))
        if setting in rules.SENSITIVITY_JUDGED:
            role = "probe_unit" if line.get("probe_seen") is True else "unobserved"
        else:
            role = "record"
        row_name, phase = rules.row_key(row["job"]), phase_of(row["job"])
        out.append({"id": unit_id(setting, row_name, phase), "setting": setting,
                    "row": row_name, "phase": phase, "key": line.get("key"), "role": role,
                    "commands_sha256": row.get("commands_sha256"), **verdicts[unit]})
    return out


def _sens_jp3(pairs: list, folders: tuple[Path, ...], document: Mapping) -> dict:
    """J-P3 and the ③ rev 7 condition of the key file's ``judged`` lines (the four judged
    settings; ``expected_j_p3_judged_rows`` counts those lines, user decision 13). The six
    record settings' J-P3 and condition are records (published, never the status). A key
    line whose ``judged`` flag is not "its setting is one of the judged four" is a setting
    defect."""
    judged_rows = [row for line, row in pairs if line.get("judged") is True]
    record_rows = [row for line, row in pairs if line.get("judged") is not True]
    flag_problems = [line.get("key") for line, row in pairs
                     if (line.get("judged") is True)
                     != (row["job"]["setting"] in rules.SENSITIVITY_JUDGED)]
    jp3 = jp3_of_rows(judged_rows, folders)
    condition = condition_judgement(judged_rows, folders)
    jp3_failures, defects, unjudged = jp3_basis(jp3, document["expected_j_p3_judged_rows"])
    cond_failures, cond_defects, cond_unjudged = condition_basis(condition)
    if flag_problems:
        defects.insert(0, f"key lines whose judged flag is not their setting's: "
                          f"{len(flag_problems)}")
    record_jp3 = jp3_of_rows(record_rows, folders) if record_rows else None
    return {"J-P3": jp3, "J-P3_judged_rows": jp3_judged_rows(jp3), "rev7_condition": condition,
            "J-P3_record_settings": record_jp3,
            "J-P3_record_settings_judged_rows": (None if record_jp3 is None
                                                 else jp3_judged_rows(record_jp3)),
            "rev7_condition_record_settings": condition_judgement(record_rows, folders),
            "status_basis": {"failures": jp3_failures + cond_failures,
                             "setting_defects": defects + cond_defects,
                             "not_judgeable": unjudged + cond_unjudged}}


# ------------------------------------------------------------------------------ D lines
def grid_v0_run(root: Path, pair: Mapping) -> dict:
    """The stored V0 grid run of a key line, the run index read by ``int(run_id)`` (user
    decision 8), its command hash checked.

    Raises:
        NotJudgeable: The run is missing, its index is not an integer or its hash differs.
    """
    try:
        index = rules.grid_run_index(pair)
    except ValueError as exc:
        raise NotJudgeable(str(exc)) from exc
    stored = read_json(Path(root) / pair["file"])
    result = next((r for r in stored["results"] if r["key"] == pair["key"]), None)
    if result is None or index >= len(result["runs"]):
        raise NotJudgeable(f"no stored V0 grid run {pair['key']} #{index}")
    run = result["runs"][index]
    if run.get("commands_sha256") != pair["v0_commands_sha256"]:
        raise NotJudgeable(f"stored V0 grid run {pair['key']} #{index}: hash differs")
    return run


def v0_grid_comparison(record: Mapping, pair: Mapping | None, root: Path) -> dict:
    """Spec 6.3 V0 comparison of one line (the fixed table's ``_d_v0_comparison``): an
    opportunity line (V0 pass) fails on ``event_output.pass`` not true or a
    ``WARN_PROBE_RETRACT_NOT_OPENED`` new against the stored V0 run (Q7-C4); other new WARN
    names are a record."""
    if pair is None:
        return {"v0_verdict": VERDICT_MISSING, "v0_reason": "no V0 pair"}
    try:
        stored = grid_v0_run(root, pair)
    except NotJudgeable as exc:
        return {"v0_verdict": VERDICT_MISSING, "v0_reason": str(exc)}
    event = record.get("event_output")
    if not isinstance(event, dict) or "pass" not in event:
        return {"v0_verdict": VERDICT_MISSING, "v0_reason": "no event_output.pass"}
    is_opportunity = bool(pair["v0_pass"])
    stored_names = {ed6._first_token(str(w)) for w in stored.get("warnings") or []}
    new_warnings = sorted({ed6._first_token(str(w)) for w in event.get("warnings") or []}
                          - stored_names)
    line_names = {ed6._first_token(str(name)) for _, name in record.get("events") or []}
    retract_new = (rules.RETRACT_NOT_OPENED_WARNING in (line_names | set(new_warnings))
                   and rules.RETRACT_NOT_OPENED_WARNING not in stored_names)
    is_failed = is_opportunity and (event["pass"] is not True or retract_new)
    return {"v0_verdict": VERDICT_FAIL if is_failed else VERDICT_PASS,
            "v0_opportunity": is_opportunity, "event_output_pass": event["pass"],
            "failed_gates": sorted(name for name, ok in (event.get("gates") or {}).items()
                                   if ok is False),
            "retract_warn_new_q7c4": retract_new, "new_warn_names_record": new_warnings}


def leg_sum(values) -> int | None:
    """The four-leg sum; None when the list is missing or not four integers (never 0)."""
    if not isinstance(values, list) or len(values) != len(LEGS):
        return None
    if any(isinstance(value, bool) or not isinstance(value, int) for value in values):
        return None
    return sum(values)


def d_line_values(record: Mapping, pair: Mapping | None, condition: Mapping | None,
                  root: Path) -> dict:
    """J-P3a (condition and whole line), FAULT and the V0 comparison of one D line."""
    missing_keys = ed6.missing_keys(dict(record), ed6.GRID_REQUIRED_KEYS)
    check = (record.get("hydraulics_record") or {}).get("extend_bound_check") or {}
    condition = condition or {}
    return {**v0_grid_comparison(record, pair, root),
            "fault_reasons": None if missing_keys else ed6.fault_reasons(dict(record)),
            "fault_missing_keys": missing_keys,
            "condition_state": condition.get("state"),
            "condition_reads": condition.get("condition_reads"),
            "condition_breach_reads": condition.get("condition_breach_reads"),
            "line_jp3a_breach_reads": leg_sum(check.get("jp3a_breach_reads"))}


def grid_pairs(grid_keys: Mapping) -> dict[str, dict]:
    """Job (without its setting) -> V0 pair of the edition 6 grid key file."""
    return {job_without_setting(line["job"]): line["v0_pair"] for line in grid_keys["lines"]}


def job_without_setting(job: Mapping) -> str:
    return json.dumps({k: v for k, v in job.items()
                       if k not in ("setting", "mask", "t4h_dir")}, sort_keys=True)


def d_lines_of(records: list[dict], folders: tuple[Path, ...], grid_keys: Mapping,
               root: Path) -> dict[str, dict]:
    """``t4h_file`` -> the fixed table's D line values recomputed from probe D records."""
    condition = {entry["t4h_file"]: entry
                 for entry in condition_judgement(records, folders)["lines"]}
    pairs = grid_pairs(grid_keys)
    out = {}
    for record in records:
        values = d_line_values(record, pairs.get(job_without_setting(record["job"])),
                               condition.get(record.get("t4h_file")), root)
        out[str(record.get("t4h_file"))] = {**values,
                                            "commands_sha256": record.get("commands_sha256")}
    return out


def d_line_differences(table_doc: Mapping, rerun: Mapping[str, dict]) -> list[dict]:
    fixed = {str(line["t4h_file"]): line for line in table_doc["d24_lines"]}
    return rules.reproduction_differences(fixed, rerun, D_REPRO_FIELDS)


def d_vbm_fixed_failures(table_doc: Mapping) -> list[str]:
    """Spec 6.3: the D VBM opportunity lines the fixed table fails (added to the G1 count)."""
    return [f"{line['setting']} {line['key']}" for line in table_doc["d24_lines"]
            if line["is_counted_for_k"] and line["v0_verdict"] == VERDICT_FAIL]


# ------------------------------------------------------------------------------ confirm
def judge_confirm(args: argparse.Namespace, step: dict) -> dict:
    """``confirm`` (module docstring)."""
    table_doc, fixed_input = fixed_table(args.fixed_table)
    grid_input = pinned_input(args.grid_keys, "grid_keys")
    grid_keys = read_json(args.grid_keys)
    document, keys_input = sealed_key_document(args.g1_keys, "g1_keys")
    d_records = [row for row in base.read_rows(args.d_rows) if "error" not in row]
    d_folders = t4h_folders_of(args.d_rows, d_records)
    report = {"rule": "jp3_remedy_spec_v7.md 6.3 (G1 + D 24 reproduction first), path 1, "
                      "judge commit T",
              "inputs": {"g1_keys": keys_input, "fixed_table": fixed_input,
                         "grid_keys": grid_input, "rows": step}}
    d_rerun = d_lines_of(d_records, d_folders, grid_keys, args.grid_root)
    differences = d_line_differences(table_doc, d_rerun)
    report["d_reproduction"] = {"fields": list(D_REPRO_FIELDS), "lines": len(d_rerun),
                                "differences": differences,
                                "identity_defects": identity_defects(
                                    d_records, _probe_identity)}
    if differences:  # spec 6.1 / 6.3: before the G1 count; the stage is not judged
        report["status_basis"] = {"failures": [], "not_judgeable": [],
                                  "setting_defects": [f"D 24 reproduction against the fixed "
                                                      f"table: {len(differences)} differences"]}
        report["status"] = "setting_defect"
        return report
    rows = base.read_rows(args.g1_rows)
    pairs = matched_lines(document, rows)
    key_problem = ed6.grid_key_problems([row for _, row in pairs])
    if key_problem:  # before any FAULT 0 reading: a missing key never reads as "no FAULT"
        raise NotJudgeable(key_problem)
    folders = t4h_folders_of(args.g1_rows, rows)
    report.update(_g1_judgement(pairs, folders, args.grid_root, table_doc, document))
    if report["d_reproduction"]["identity_defects"]:
        report["status_basis"]["setting_defects"].insert(
            0, f"D line identity: {len(report['d_reproduction']['identity_defects'])} lines")
    report["status"] = status_of(report["status_basis"])
    return report


def _g1_lines(pairs: list[tuple[dict, dict]], root: Path) -> list[dict]:
    lines = []
    for line, row in pairs:
        twin = line["job"].get("twin") or {}
        values = v0_grid_comparison(row, line["v0_pair"], root)
        lines.append({"t4h_file": line["t4h_file"], "counted_for_k": line["counted_for_k"],
                      "judged_fault_jp3": line["judged_fault_jp3"],
                      "is_u832": rules.is_u832_cluster(
                          twin.get("level"), twin.get("leg"), twin.get("fs_kN", math.nan),
                          twin.get("event"), twin.get("timing")),
                      "offset_s": line["job"].get("offset_s"),
                      "fault_reasons": ed6.fault_reasons(row), **values})
    return lines


def g1_outcome(lines: list[dict], table_doc: Mapping) -> dict:
    """Spec 6.3 on the G1 line values: the opportunity lines (``counted_for_k``) that fail
    against V0 plus the D VBM fixed failures over k = 3; FAULT on every
    ``judged_fault_jp3`` line; a V0 comparison that cannot be made is not judgeable (never a
    pass). The U832 lines (``counted_for_k`` false) are a record table."""
    counted = [line for line in lines if line["counted_for_k"]]
    opportunity_failures = [line["t4h_file"] for line in counted
                            if line["v0_verdict"] == VERDICT_FAIL]
    count = rules.confirmation_judgement(
        opportunity_failures, d_vbm_fixed_failures(table_doc),
        sum(bool(line.get("v0_opportunity")) for line in counted))
    v0_missing = [line["t4h_file"] for line in counted if line["v0_verdict"] == VERDICT_MISSING]
    faults = [{"line": line["t4h_file"], "reasons": line["fault_reasons"]} for line in lines
              if line["judged_fault_jp3"] and line["fault_reasons"]]
    failures = ([f"G1 + D VBM failures {count['total']} > k = {count['k']}"]
                if count["status"] == "fail" else [])
    if faults:
        failures.append(f"FAULT lines: {len(faults)}")
    not_judgeable = [f"G1 V0 pair not judgeable: {len(v0_missing)}"] if v0_missing else []
    if count["status"] == "not_judgeable":
        not_judgeable.append("0 opportunity lines")
    return {"count": count, "v0_missing": v0_missing, "fault_lines": faults,
            "u832_record": [line for line in lines if not line["counted_for_k"]],
            "basis": {"failures": failures, "setting_defects": [],
                      "not_judgeable": not_judgeable}}


def _g1_judgement(pairs: list, folders: tuple[Path, ...], root: Path, table_doc: Mapping,
                  document: Mapping) -> dict:
    lines = _g1_lines(pairs, root)
    outcome = g1_outcome(lines, table_doc)
    g1_rows = [row for _, row in pairs]
    jp3 = jp3_of_rows(g1_rows, folders)
    condition = condition_judgement(g1_rows, folders)
    jp3_failures, defects, unjudged = jp3_basis(jp3, document["expected_j_p3_judged_rows"])
    cond_failures, cond_defects, cond_unjudged = condition_basis(condition)
    identity = identity_defects(g1_rows)
    if identity:
        defects.insert(0, f"identity: {len(identity)} lines")
    u832_mismatch = [line["t4h_file"] for line in lines
                     if line["is_u832"] == line["counted_for_k"]]
    if u832_mismatch:  # spec 6.3: exactly the U832 lines are out of the k count
        defects.append(f"counted_for_k is not 'not U832': {len(u832_mismatch)} lines")
    basis = outcome.pop("basis")
    return {"lines": lines, **outcome, "identity_defects": identity, "J-P3": jp3,
            "J-P3_judged_rows": jp3_judged_rows(jp3), "rev7_condition": condition,
            "records": line_records(g1_rows, folders),
            "status_basis": {"failures": basis["failures"] + jp3_failures + cond_failures,
                             "setting_defects": defects + cond_defects,
                             "not_judgeable": basis["not_judgeable"] + unjudged + cond_unjudged}}


@functools.cache
def _probe_identity_json(setting: str) -> str:
    import ed7_probe

    from outrigger_sim.hydraulics.v5_options import HydraulicOptions

    options = HydraulicOptions.from_dict(ed7_probe.probe_settings()[setting][1])
    return json.dumps(identity_of_options(options))


def _probe_identity(row: Mapping) -> dict:
    """The 6.1 identity of a probe line (``ed7_probe.probe_settings`` of its setting)."""
    return json.loads(_probe_identity_json(row["job"]["setting"]))


# ------------------------------------------------------------------------------ step 5
def judge_t8(rows_path: Path, main_jsonl: Path, step: dict) -> dict:
    """``t8`` (P7-1): VBM against VBM0 per job (``jp3_ed6_judge.judge_t8`` with these names)."""
    import jp3_t8_rules as t8_rules
    import run_v5

    main_input = pinned_input(main_jsonl, "main_jsonl")
    rows = base.read_rows(rows_path)
    jobs = [job for _, job in run_v5.p3_hash_jobs(main_jsonl)]
    problems: list[str] = []
    rows_by = ed6._rows_by_job(rows, "rows", problems)
    wanted = {run_v5.job_key({**job, "setting": setting}) for job in jobs
              for setting in ("VBM", "VBM0")}
    if set(rows_by) != wanted:
        problems.append(f"rows are not the ed7_t8 jobs ({len(wanted - set(rows_by))} missing, "
                        f"{len(set(rows_by) - wanted)} extra)")
    pairs, differing, records = 0, [], []
    for job in jobs:
        new = rows_by.get(run_v5.job_key({**job, "setting": "VBM"}))
        old = rows_by.get(run_v5.job_key({**job, "setting": "VBM0"}))
        if new is None or old is None:
            continue
        fallback = [t8_rules.has_fallback_event(line) for line in (new, old)]
        if None in fallback:
            problems.append(f"{job['case']}: a line without event_names / events")
            continue
        if any(fallback):
            records.append(job["case"])
            continue
        if not (ed6._is_hash(new.get("commands_sha256"))
                and ed6._is_hash(old.get("commands_sha256"))):
            problems.append(f"{job['case']}: a line without a 64-character commands_sha256")
            continue
        pairs += 1
        if new["commands_sha256"] != old["commands_sha256"]:
            differing.append(job["case"])
    if pairs == 0:
        problems.append("no pair without a fallback (not judgeable)")
    identity = identity_defects(row for row in rows if "error" not in row)
    defects = [f"identity: {len(identity)} lines"] if identity else []
    basis = {"failures": [f"VBM != VBM0 commands: {len(differing)} pairs"] if differing else [],
             "setting_defects": defects, "not_judgeable": problems}
    return {"rule": "jp3_remedy_spec_v7.md 5 P7-1 (T8), judge commit T; erratum 1 1-8",
            "inputs": {"rows": step, "main_jsonl": main_input},
            "judged_pairs": pairs, "differing_pairs": differing,
            "fallback_pairs_record": records, "identity_defects": identity,
            "controller_tags": {setting: dict(Counter(
                str(row.get("controller_tag")) for row in rows
                if row["job"].get("setting") == setting)) for setting in ("VBM", "VBM0")},
            "expected_tags": {"VBM": ED7_TAG, "VBM0": ED7_P3_OFF_TAG},
            "status_basis": basis, "status": status_of(basis)}


def judge_cases(rows_path: Path, step: dict) -> dict:
    """``cases`` (P7-2)."""
    import run_v5

    rows = base.read_rows(rows_path)
    problems: list[str] = []
    rows_by = ed6._rows_by_job(rows, "rows", problems)
    wanted = {run_v5.job_key(job) for job in run_v5.ed7_batch_jobs(run_v5.ED7_CASES_BATCH)}
    if set(rows_by) != wanted:
        problems.append(f"rows are not the ed7_cases jobs ({len(wanted - set(rows_by))} "
                        f"missing, {len(set(rows_by) - wanted)} extra)")
    folders = t4h_folders_of(rows_path, rows)
    jp3 = jp3_of_rows(rows, folders)
    condition = condition_judgement(rows, folders)
    identity = identity_defects(rows)
    head_only = [row["job"] for row in rows if row.get("head_only_declared")]
    failures, defects, unjudged = jp3_basis(jp3, CASE_ROWS)
    cond_failures, cond_defects, cond_unjudged = condition_basis(condition)
    if identity:
        defects.insert(0, f"identity: {len(identity)} lines")
    if head_only:
        defects.append(f"{len(head_only)} head-only lines (every case row is a judged row)")
    basis = {"failures": failures + cond_failures, "setting_defects": defects + cond_defects,
             "not_judgeable": problems + unjudged + cond_unjudged}
    return {"rule": "jp3_remedy_spec_v7.md 5 P7-2 (cases E / F), judge commit T",
            "inputs": {"rows": step}, "rows": len(rows), "identity_defects": identity,
            "J-P3": jp3, "J-P3_judged_rows": jp3_judged_rows(jp3), "rev7_condition": condition,
            "lsb_record": [{"job": row["job"], "lsb_record": row.get("lsb_record")}
                           for row in rows],
            "records": line_records(rows, folders),
            "status_basis": basis, "status": status_of(basis)}


def spec_edition_problems(rows: Iterable[Mapping], expected: str) -> list[str]:
    """P7-3: every ③ rev 7 record of the rows carries ``expected`` (6.1 identity)."""
    problems = []
    for row in rows:
        check = (row.get("hydraulics_record") or {}).get("extend_bound_check")
        if isinstance(check, dict) and check.get("rule_revision") == ED7_REVISION and (
                check.get("spec_edition") != expected):
            problems.append(f"{row.get('t4h_file') or row['job']}: spec_edition "
                            f"{check.get('spec_edition')!r}")
    return problems


def judge_hash_match(reference: list[Path], rows: list[Path], setting: str | None,
                     expect_spec_edition: str | None) -> dict:
    """``hash-match``: the edition 6 rule, plus the ③ rev 7 edition of the rows."""
    report = ed6.judge_hash_match(reference, rows, setting)
    if expect_spec_edition is not None:
        found = spec_edition_problems([row for path in rows for row in base.read_rows(path)],
                                      expect_spec_edition)
        report["spec_edition_problems"] = found
        if found:
            report["status_basis"]["setting_defects"].append(
                f"③ rev 7 spec_edition other than {expect_spec_edition}: {len(found)} lines")
            report["status"] = status_of(report["status_basis"])
    return report


# ------------------------------------------------------------------------------ probe-repro
def probe_part(job: Mapping) -> tuple[str, str] | None:
    """(plant, arm) of a probe setting ``P7-<plant>-<arm>`` (None for another setting)."""
    parts = str(job.get("setting")).split("-")
    return (parts[1], parts[2]) if len(parts) == 3 and parts[0] == "P7" else None


def stream_arm_rows(path: Path, arm: str) -> list[dict]:
    """The lines of one probe arm (streamed: the full probe file is large)."""
    out = []
    with Path(path).open(encoding="utf-8") as handle:
        for text in handle:
            if not text.strip():
                continue
            row = json.loads(text)
            part = probe_part(row.get("job") or {})
            if part is not None and part[1] == arm:
                out.append(row)
    return out


def fixed_table_scope(probe_keys: Mapping, sens_keys: Mapping) -> dict[str, tuple[str, str]]:
    """Probe job identity -> (scope, setting) of the fixed table's 40 units and 24 D lines
    (judged four settings AND ``probe_seen``; the D 12 keys x VBM, VBMslow)."""
    import ed7_condition3_adoption as adoption

    seen: dict[str, set[str]] = defaultdict(set)
    for line in sens_keys["lines"]:
        setting = line["job"]["setting"]
        if setting in PROBE_SENS_PLANTS and line["probe_seen"] is True:
            seen[setting].add(line["key"])
    sens_of = {plant: setting for setting, plant in PROBE_SENS_PLANTS.items()}
    d_of = {plant: setting for setting, plant in PROBE_D_PLANTS.items()}
    scope = {}
    for line in probe_keys["lines"]:
        plant, arm = probe_part(line["job"])
        if arm != PROBE_ARM:
            continue
        identity = adoption.job_identity(line["job"])
        if line["part"] == "main" and line["key"] in seen.get(sens_of.get(plant), set()):
            scope[identity] = ("sens40", sens_of[plant])
        elif line["part"] == "d" and plant in d_of:
            scope[identity] = ("d24", d_of[plant])
    return scope


def recomputed_fixed_table(rows: list[dict], folders: tuple[Path, ...], scope: Mapping,
                           v0_path: Path, grid_keys: Mapping, root: Path) -> dict:
    """The fixed table's 40 unit verdicts and 24 D line values recomputed from probe lines."""
    import ed7_condition3_adoption as adoption

    picked = [(scope[adoption.job_identity(row["job"])], row) for row in rows
              if adoption.job_identity(row["job"]) in scope]
    metrics = [metric_of(row, folders, setting) for (kind, setting), row in picked
               if kind == "sens40"]
    unit_rows = [row for (kind, _), row in picked if kind == "sens40"]
    judged = unit_table(metrics, v0_metrics(v0_path), tuple(PROBE_SENS_PLANTS))
    verdicts = unit_verdicts(metrics, judged)
    units = {}
    for metric, row in zip(metrics, unit_rows, strict=True):
        key = (metric["setting"], metric["row"], str(metric["phase"]))
        name = unit_id(metric["setting"], rules.row_key(row["job"]), phase_of(row["job"]))
        units[name] = {**verdicts[key], "commands_sha256": row.get("commands_sha256")}
    d_rows = [row for (kind, _), row in picked if kind == "d24"]
    return {"units": units, "d_lines": d_lines_of(d_rows, folders, grid_keys, root),
            "picked": len(picked)}


def judge_probe_repro(args: argparse.Namespace, step: dict) -> dict:
    """``probe-repro`` (P7-3 / P7-9, module docstring)."""
    table_doc, fixed_input = fixed_table(args.fixed_table)
    inputs = {"rows": step, "fixed_table": fixed_input,
              "reference": pinned_input(args.reference, "probe_rows"),
              "v0": pinned_input(args.v0, "v0"),
              "grid_keys": pinned_input(args.grid_keys, "grid_keys"),
              "probe_keys": pinned_input(args.probe_keys, "probe_keys"),
              "sens_keys": pinned_input(args.sens_keys, "sens_keys")}
    rows = base.read_rows(args.rows)
    reference = stream_arm_rows(args.reference, PROBE_ARM)
    hashes = _probe_hash_match(reference, rows)
    edition = spec_edition_problems(rows, args.expect_spec_edition)
    scope = fixed_table_scope(read_json(args.probe_keys), read_json(args.sens_keys))
    folders = t4h_folders_of(args.rows, rows)
    rerun = recomputed_fixed_table([row for row in rows if "error" not in row], folders, scope,
                                   args.v0, read_json(args.grid_keys), args.grid_root)
    differences = (rules.reproduction_differences(fixed_units_by_id(table_doc), rerun["units"],
                                                  SENS_REPRO_FIELDS)
                   + d_line_differences(table_doc, rerun["d_lines"]))
    identity = identity_defects([row for row in rows if "error" not in row], _probe_identity)
    defects = [f"③ rev 7 spec_edition other than {args.expect_spec_edition}: {len(edition)} "
               "lines"] if edition else []
    if differences:
        defects.append(f"fixed table reproduction: {len(differences)} differences")
    if identity:
        defects.insert(0, f"identity: {len(identity)} lines")
    # user decision 15 (audit M-1): a reproduction difference of P7-3 (114 lines) and P7-9 (64
    # rows) is a setting defect (spec 6.1 / P7-9), never a judged failure
    basis = {"failures": [], "setting_defects": hashes["differences"] + defects,
             "not_judgeable": hashes["not_judgeable"]}
    return {"rule": "jp3_remedy_spec_v7.md 5 P7-3 / P7-9 (C probe a2 against 6bfb2560 and the "
                    "fixed table, both ways), judge commit T",
            "inputs": inputs, "hash_match": hashes, "spec_edition_problems": edition,
            "fixed_table_reproduction": {"units": len(rerun["units"]),
                                         "d_lines": len(rerun["d_lines"]),
                                         "differences": differences},
            "identity_defects": identity, "status_basis": basis, "status": status_of(basis)}


def _probe_hash_match(reference: list[dict], rows: list[dict]) -> dict:
    """Every reference arm a2 job has one rerun line with the same ``commands_sha256``."""
    problems: list[str] = []
    reference_by = ed6._rows_by_job(reference, "reference", problems)
    rows_by = ed6._rows_by_job(rows, "rows", problems)
    missing = sorted(set(reference_by) - set(rows_by))
    extra = sorted(set(rows_by) - set(reference_by))
    if missing or extra:
        problems.append(f"{len(missing)} reference jobs without a rerun line, {len(extra)} "
                        "rerun lines outside the reference")
    if len(reference_by) != EXPECTED_PROBE_LINES:
        problems.append(f"{len(reference_by)} reference a2 lines, {EXPECTED_PROBE_LINES} "
                        "expected")
    shared = sorted(set(reference_by) & set(rows_by))
    broken = [key for key in shared if not (ed6._is_hash(rows_by[key].get("commands_sha256"))
                                            and ed6._is_hash(
                                                reference_by[key].get("commands_sha256")))]
    if broken:
        problems.append(f"{len(broken)} jobs without a 64-character commands_sha256")
    differing = [key for key in shared if key not in broken
                 and rows_by[key]["commands_sha256"] != reference_by[key]["commands_sha256"]]
    return {"compared": len(shared), "differing_jobs": differing,
            "differences": ([f"P7-3 commands_sha256 differs: {len(differing)} jobs"]
                            if differing else []),
            "not_judgeable": problems}


# ------------------------------------------------------------------------------ l1ref
L1_RUNS = {"L1_VBM0": "VBM0", "L1_VBM": "VBM", "L1a_VBM0": "VBM0", "L1a_VBM": "VBM"}
"""The l1ref step's run files (stem -> setting; ``step_l1ref_ed7.ps1``)."""


def t4h_meta(path: Path) -> dict | None:
    """The ``meta_json`` of a T4h npz (None: no file or no meta)."""
    import numpy as np

    if not Path(path).is_file():
        return None
    with np.load(path, allow_pickle=False) as data:
        if "meta_json" not in data.files:
            return None
        return json.loads(str(data["meta_json"]))


def r79_line_identity(line: Mapping, meta: Mapping | None, setting: str) -> list[str]:
    """Erratum 1 1-9 conditions 1 / 2 on one r79 line: every 6.1 item from the line or its T4h
    meta (absent from both: a problem, never a pass), the setting, and on a ③-on line
    ``run_extend_start_revision`` 7."""
    expected = setting_identity(setting)
    view = r79_identity_view(line, meta)
    problems = [] if line.get("v5_setting") == setting else [
        f"v5_setting {line.get('v5_setting')!r} is not {setting}"]
    problems += [f"{name} absent from the line and its T4h meta"
                 for name in (*R79_META_FIELDS, "controller_tag", "hydraulic_options")
                 if view.get(name) is None]
    problems += ed7_identity_problems(view, expected, whole_options=False)
    if expected["p3_on"] and line.get("run_extend_start_revision") != ED7_REVISION:
        problems.append(f"run_extend_start_revision {line.get('run_extend_start_revision')!r}")
    return problems


def judge_l1ref(paths: list[Path], step: dict) -> dict:
    """``l1ref`` (module docstring)."""
    by_stem = {Path(path).stem: Path(path) for path in paths}
    unjudged = [f"L1 run {stem} not given" for stem in L1_RUNS if stem not in by_stem]
    unjudged += [f"{stem} is not an L1 run of the l1ref step" for stem in by_stem
                 if stem not in L1_RUNS]
    runs, defects = {}, []
    for stem, path in by_stem.items():
        if stem not in L1_RUNS:
            continue
        lines = read_json(path).get("results") or []
        folder = path.with_name(f"{stem}_t4h")
        with_meta, problems = [], []
        for line in lines:
            if "error" in line:
                unjudged.append(f"{stem} {line.get('key')}: error line")
                continue
            meta = t4h_meta(folder / str(line.get("t4h_file")))
            with_meta.append((line, meta))
            problems += [f"{stem} {line.get('key')}: {problem}"
                         for problem in r79_line_identity(line, meta, L1_RUNS[stem])]
        if not lines:
            unjudged.append(f"{stem}: no line")
        defects += problems
        runs[stem] = {"setting": L1_RUNS[stem], "lines": len(lines),
                      "identity_problems": problems,
                      "controller_tags": dict(Counter(str(line.get("controller_tag"))
                                                      for line, _ in with_meta)),
                      "identity_sources": identity_source_values(with_meta)}
    basis = {"failures": [], "not_judgeable": unjudged,
             "setting_defects": [f"identity: {len(defects)} line problems"] if defects else []}
    return {"rule": "jp3_remedy_spec_v7.md 6.1; erratum 1 1-9 conditions 1 .. 3 (l1ref)",
            "inputs": {"rows": step}, "runs": runs, "status_basis": basis,
            "status": status_of(basis)}


# ------------------------------------------------------------------------------ CLI
STEP_COMMANDS = ("j9main", "sens", "confirm", "t8", "cases", "probe-repro", "l1ref")
"""The sub-commands that read run step outputs (``--step-done`` required)."""


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    commands = {name: sub.add_parser(name) for name in (*STEP_COMMANDS, "hash-match")}
    commands["j9main"].add_argument("--edition", type=int, choices=(7,), required=True)
    for name in ("j9main", "sens", "t8", "cases", "probe-repro"):
        commands[name].add_argument("--rows", type=Path, required=True)
    for name in ("j9main", "sens", "probe-repro"):
        commands[name].add_argument("--v0", type=Path, required=True,
                                    help="stored v5/main.jsonl (pinned sha256)")
    for name in ("sens", "confirm", "probe-repro"):
        commands[name].add_argument("--fixed-table", type=Path, required=True)
    for name in ("confirm", "probe-repro"):
        commands[name].add_argument("--grid-keys", type=Path, required=True,
                                    help="ed6_design/keys/confirm_b_grid192.json (pinned)")
        commands[name].add_argument("--grid-root", type=Path, required=True,
                                    help="the folder the V0 grid paths are relative to")
    for name in STEP_COMMANDS:
        commands[name].add_argument("--step-done", type=Path, default=None,
                                    help="the run step's .done marker (erratum 1 1-2)")
        commands[name].add_argument("--run-commit", default=RUN_COMMIT)
    commands["sens"].add_argument("--keys", type=Path, required=True)
    confirm = commands["confirm"]
    confirm.add_argument("--g1-keys", type=Path, required=True)
    confirm.add_argument("--g1-rows", type=Path, required=True)
    confirm.add_argument("--d-rows", type=Path, required=True)
    commands["t8"].add_argument("--main-jsonl", type=Path, required=True)
    repro = commands["probe-repro"]
    repro.add_argument("--reference", type=Path, required=True)
    repro.add_argument("--probe-keys", type=Path, required=True)
    repro.add_argument("--sens-keys", type=Path, required=True)
    repro.add_argument("--expect-spec-edition", default=ED7_SPEC_EDITION)
    hashes = commands["hash-match"]
    hashes.add_argument("--reference", type=Path, action="append", required=True)
    hashes.add_argument("--rows", type=Path, action="append", required=True)
    hashes.add_argument("--setting", default=None)
    hashes.add_argument("--expect-spec-edition", default=None)
    commands["l1ref"].add_argument("--runs", type=Path, nargs="+", required=True,
                                   help="L1_VBM0.json L1_VBM.json L1a_VBM0.json L1a_VBM.json "
                                        "of the l1ref step (each with <stem>_t4h)")
    for command in commands.values():
        command.add_argument("--out", type=Path, required=True,
                             help="new report file, outside the judge worktree and outside "
                                  "every run step folder (audit M-5)")
    return parser


def step_outputs(args: argparse.Namespace) -> list[Path]:
    """The run step outputs a sub-command reads (checked against ``--step-done``)."""
    if args.command == "confirm":
        return [args.g1_rows, args.d_rows]
    if args.command == "l1ref":
        return list(args.runs)
    return [args.rows]


def run_command(args: argparse.Namespace) -> dict:
    if args.command == "hash-match":
        return judge_hash_match(args.reference, args.rows, args.setting,
                                args.expect_spec_edition)
    outputs = step_outputs(args)
    require_files(*outputs)
    step = checked_step_outputs(args.step_done, outputs, args.run_commit)
    if args.command == "j9main":
        return judge_j9main(args.rows, args.v0, step)
    if args.command == "sens":
        return judge_sens(args.keys, args.rows, args.v0, args.fixed_table, step)
    if args.command == "confirm":
        return judge_confirm(args, step)
    if args.command == "t8":
        return judge_t8(args.rows, args.main_jsonl, step)
    if args.command == "cases":
        return judge_cases(args.rows, step)
    if args.command == "l1ref":
        return judge_l1ref(args.runs, step)
    return judge_probe_repro(args, step)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.out.exists():
        print(json.dumps({"status": "not_judgeable", "reason": "--out exists"}))
        return EXIT_STOP
    try:
        report = run_command(args)
    except (NotJudgeable, ed6.NotJudgeable, base.NotJudgeable) as exc:
        report = {"status": "not_judgeable", "reason": str(exc)}
    except SettingDefect as exc:
        report = {"status": "setting_defect", "reason": str(exc)}
    except Exception as exc:  # noqa: BLE001 (every other failure is a tool error, exit 3)
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        print(json.dumps({"status": "error"}))
        return EXIT_ERROR
    report["command"] = args.command
    report["code_identity"] = code_identity()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=1, default=str)
    print(json.dumps({"status": report["status"], "out": str(args.out)}))
    return EXIT_OF_STATUS[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
