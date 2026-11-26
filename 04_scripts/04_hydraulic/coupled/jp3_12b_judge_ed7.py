"""436.9 edition 7 T-JR-12b judge (``jp3_remedy_spec_v7.md`` 6.4, 5.2 item 11; erratum 1 1-3):
the edition 5 tool ``jp3_12b_judge.py`` with the edition 6 P-pred rules and the edition 7
names and identity.

The sub-commands, arguments, exit codes and outputs are those of ``jp3_12b_judge.py``
(``decide``, ``judge``, ``grade-judge``, ``l1-overlap``); while one runs, :func:`edition_7`
replaces the edition 5 rules:

* arms VBKM0 (``--vbk0``) and VBKM (``--vbk``); L1 references VBM0 / VBM;
* ``decide``: every VBKM0 line has the 6.1 ③-off identity (tag ``final_C4G2_LAS_K1_LSB``, no ③
  record, ``p1_patch``, ``lsb_components`` {A_i, A_ib, A_ii, B3}, ``lsb_settings`` and
  ``probe_d6_settings`` of VBKM0, the last three read from the T4h meta when the line lacks
  them), else a setting defect; ``allow_k`` is the P-pred value (``jp3_12b_ppred.py``: n_par
  20000 x n_rep 10, ``numpy.random.default_rng(20261125)``, b4 case B; edition 6 6.4
  unchanged). Erratum 1 1-3: the record's ``status`` is ``needs_b4`` or ``decided`` (any other
  value stops the run steps 12 / 13), ``blocks`` a subset of {b1, b2, b4} (refused otherwise),
  and ``ed7_record`` holds the input sha256 (VBKM0 outputs, ``selection.json``, the sealed spec),
  the P-pred seed, n_par, n_rep, ``k_allow`` and this checkout's HEAD / ``is_clean``;
* ``judge``: the decision's ``allow_k`` is the P-pred value of the same VBKM0 lines (edition
  6); every VBKM line has the 6.1 ③-on identity (tag ``final_C4G2_P3X_LAS_K1_LSB``, revision 7
  in the tag, the record and ``run_extend_start_revision``, spec edition 10902ffd); the ③ rev
  7 condition of the judged VBKM lines (6.3.7 (4) pairs with a judged sensor grade; user
  decision 14): a breach fails, a missing T4h condition array is a setting defect, no condition
  read (r79 lines carry no event time so far) is "해당 없음" - a record, the rev 6 J-P3 judged
  as before (``rev7_condition``, ``rev7_condition_records``).

Two options of this wrapper (taken out before the edition 5 parser sees the arguments):
``--step-done <.done>`` (repeatable; required for ``decide``, ``judge``, ``grade-judge``; erratum
1 1-2 condition 2): every run step output named (``--selection``, ``--vbk0``, ``--vbk``,
``--runs``, ``--l1-reference``, the ``--vbk0-t4h`` / ``--vbk-t4h`` folders) lies in the folder
of one given step record (exit 0, the run
commit, a clean end identity) and ``selection.json`` has the ``selection_sha256`` its plan step
recorded - otherwise the report is ``setting_defect`` (exit 2) and nothing is judged.
``--spec <jp3_remedy_spec_v7.md>`` (``decide``): the sealed spec of the main checkout (the run
and judge commits do not carry it); a decision without it, or with another sha256, is
``setting_defect``. Every report carries this checkout's ``code_identity``. ``--out`` is meant
to lie outside the judge worktree and outside every run step folder (audit M-5).

Usage (dynamics-dev, the judge worktree root): as ``jp3_12b_judge.py``, e.g.
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_12b_judge_ed7.py decide --selection <x11>
      --selection-sha256 <sha> --vbk0 b1=<VBKM0_b1.json> --vbk0-t4h b1=<folder> ...
      --step-done <12b_plan.done> --step-done <12b_vbkm0.done> --spec <spec> --out <decision>
"""
from __future__ import annotations

import contextlib
import functools
import sys
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import jp3_12b_judge as judge  # noqa: E402
import jp3_12b_judge_ed6 as ed6_12b  # noqa: E402
import jp3_12b_ppred as ppred  # noqa: E402

SETTING_OF_ARM = {"vbk0": "VBKM0", "vbk": "VBKM"}
L1_SETTING_OF_ARM = {"vbk0": "VBM0", "vbk": "VBM"}
RULE = "jp3_remedy_spec_v7.md 6.4 (edition 7 T-JR-12b, P-pred of edition 6 6.4)"
DECISION_STATUSES = ("needs_b4", "decided")
"""Erratum 1 1-3: the two statuses the run steps act on."""
DECISION_BLOCKS = frozenset({"b1", "b2", "b4"})
SPEC_PATH: list[Path | None] = [None]
"""``--spec``: the sealed ``jp3_remedy_spec_v7.md`` (the main checkout's; the run and judge
commits do not carry it). Its sha256 goes into ``ed7_record`` and must be the sealed one."""


@functools.cache
def _identity_json(setting: str) -> str:
    import json

    import jp3_ed7_judge as ed7

    return json.dumps(ed7.setting_identity(setting))


def line_identity_problems(line, setting: str) -> list[str]:
    """Spec 6.1 identity of one r79 line of ``setting`` (T4h meta for the fields it lacks)."""
    import json

    import jp3_ed7_judge as ed7

    meta = line.meta() if line.t4h_path is not None and Path(line.t4h_path).is_file() else None
    view = ed7.r79_identity_view(line.row, meta)
    return ed7.ed7_identity_problems(view, json.loads(_identity_json(setting)),
                                     whole_options=False)


def _vbkm0_identity_problems(blocks: dict) -> list[str]:
    return [f"VBKM0 {key}: {problem}" for lines in blocks.values() for key, line in lines.items()
            for problem in line_identity_problems(line, SETTING_OF_ARM["vbk0"])]


def decision_shape_problems(record: dict) -> list[str]:
    """Erratum 1 1-3: what the run steps read - ``status`` in :data:`DECISION_STATUSES` and
    ``blocks`` a non-empty subset of {b1, b2, b4} (the decide record keeps its own status
    otherwise; this list says why the run steps would refuse it)."""
    problems = []
    if record.get("status") not in DECISION_STATUSES:
        problems.append(f"status {record.get('status')!r} is not one of {DECISION_STATUSES}")
        return problems
    blocks = record.get("blocks")
    if (not isinstance(blocks, list) or not blocks
            or not set(map(str, blocks)) <= DECISION_BLOCKS):
        problems.append(f"blocks {blocks!r} are not a subset of {sorted(DECISION_BLOCKS)}")
    return problems


def ed7_record(args, record: dict) -> dict:
    """The erratum 1 1-3 record fields (never used for the decision)."""
    import jp3_ed7_judge as ed7

    def sha(path) -> str | None:
        return ed7.file_sha256(Path(path)) if Path(path).is_file() else None

    spec_sha = None if SPEC_PATH[0] is None else sha(SPEC_PATH[0])
    p_pred = record.get("p_pred") or {}
    return {"inputs_sha256": {"vbkm0_files": {name: sha(path)
                                              for name, path in _block_paths(args.vbk0)},
                              "selection": sha(args.selection), "spec_v7": spec_sha},
            "spec_v7_is_sealed": spec_sha == ed7.SPEC_V7_SHA256,
            "p_pred_seed": ppred.P_PRED_SEED, "n_par": ppred.N_PAR, "n_rep": ppred.N_REP,
            "k_allow": record.get("allow_k", p_pred.get("k_allow")),
            "code_identity": ed7.code_identity(),
            "decision_shape_problems": decision_shape_problems(record)}


def _block_paths(entries: list[str]) -> list[tuple[str, str]]:
    return [tuple(entry.split("=", 1)) for entry in entries if "=" in entry]


def _decide(original):
    def decide(selection: dict, blocks: dict) -> dict:
        problems = _vbkm0_identity_problems(blocks)
        if problems:
            raise judge.Stop("setting_defect", f"{len(problems)} VBKM0 identity problems: "
                                               f"{problems[:3]}")
        out = original(selection, blocks)
        if out.get("status") != "decided":
            return out
        try:
            record = ed6_12b.p_pred_decision(selection, blocks, out["blocks_used"])
        except ppred.InputStop as exc:
            raise judge._with_record(judge.Stop("setting_defect", str(exc)), out) from exc
        out.update(allow_k=record["k_allow"], p_pred=record, edition=7, rule_allow_k=RULE)
        return out

    return decide


def _cmd_decide(original):
    def cmd_decide(args) -> tuple[str, dict]:
        status, record = original(args)
        record["ed7_record"] = ed7_record(args, record)
        if status not in DECISION_STATUSES:
            return status, record
        if not record["ed7_record"]["spec_v7_is_sealed"]:
            record.update(status="setting_defect",
                          reason="the sealed jp3_remedy_spec_v7.md is not the one of this "
                                 "checkout (erratum 1 1-3 record)")
        elif record["ed7_record"]["decision_shape_problems"]:
            record.update(status="setting_defect",
                          reason=f"decision shape (erratum 1 1-3): "
                                 f"{record['ed7_record']['decision_shape_problems']}")
        return record["status"], record

    return cmd_decide


def judged_condition_lines(found: dict, blocks1: dict) -> list[tuple[dict, Path]]:
    """The VBKM lines of the J-P3 judgement (6.3.7 (4): opportunity and VBKM0-READY-missing
    pairs) with a judged sensor grade, each with its T4h path."""
    import jp3_ed7_judge as ed7

    lines = []
    for pair in found["pairs"]:
        if pair["category"] not in judge.JUDGED_CATEGORIES:
            continue
        line = blocks1[pair["block"]][pair["key"]]
        if ed7.is_judged_grade(line.row):
            lines.append((line.row, line.t4h_path))
    return lines


def _with_condition(original):
    def judge_pairs(blocks0: dict, blocks1: dict, decision: dict, problems) -> dict:
        """User decision 14 (audit B-2): the ③ rev 7 condition of the judged VBKM lines; a
        breach fails, a missing T4h array is a setting defect, 0 condition reads is a record
        ("해당 없음") and the rev 6 J-P3 stays judged as before."""
        import jp3_ed7_judge as ed7

        found = original(blocks0, blocks1, decision, problems)
        condition = ed7.r79_condition_judgement(judged_condition_lines(found, blocks1))
        failures, defects, records = ed7.r79_condition_basis(condition)
        problems.failures += failures
        problems.setting_defects += defects
        found["rev7_condition"] = condition
        found["rev7_condition_records"] = records
        return found

    return judge_pairs


def _with_identity(original):
    def command(args) -> tuple[str, dict]:
        import jp3_ed7_judge as ed7

        status, record = original(args)
        record["code_identity"] = ed7.code_identity()  # spec 5.2: HEAD and is_clean of T
        return status, record

    return command


def revision_problems(line) -> list[str]:
    """Spec 6.1 on a VBKM line: revision 7 in the tag, the record and
    ``run_extend_start_revision``, and the edition 7 identity."""
    import jp3_ed7_judge as ed7

    from outrigger_sim.hydraulics.v5_options import extend_start_revision_of_tag

    row = line.row
    problems = []
    if extend_start_revision_of_tag(row.get("controller_tag")) != ed7.ED7_REVISION:
        problems.append(f"controller_tag {row.get('controller_tag')!r} is not revision 7")
    if row.get("run_extend_start_revision") != ed7.ED7_REVISION:
        problems.append(f"run_extend_start_revision {row.get('run_extend_start_revision')!r}")
    return problems + line_identity_problems(line, SETTING_OF_ARM["vbk"])


@contextlib.contextmanager
def edition_7() -> Iterator[None]:
    """The edition 7 rules inside ``jp3_12b_judge`` for one command (restored afterwards)."""
    selection_ref: list = [None]
    saved = {name: getattr(judge, name) for name in (
        "SETTING_OF_ARM", "L1_SETTING_OF_ARM", "decide", "decision_block_problems",
        "revision_problems", "judge_pairs", "expected_input_problems", "load_selection")}
    saved_commands = dict(judge.COMMANDS)
    try:
        judge.SETTING_OF_ARM = SETTING_OF_ARM
        judge.L1_SETTING_OF_ARM = L1_SETTING_OF_ARM
        judge.decide = _decide(saved["decide"])
        judge.decision_block_problems = ed6_12b._decision_block_problems
        judge.revision_problems = revision_problems
        judge.judge_pairs = _with_condition(ed6_12b._judge_pairs(saved["judge_pairs"],
                                                                 selection_ref))
        judge.expected_input_problems = lambda args, inputs: ({"edition_7": "no fixed values"},
                                                              [])
        judge.load_selection = ed6_12b._load_selection(saved["load_selection"], selection_ref)
        judge.COMMANDS["decide"] = _cmd_decide(saved_commands["decide"])
        for name in ("judge", "grade-judge"):
            judge.COMMANDS[name] = _with_identity(saved_commands[name])
        yield
    finally:
        for name, value in saved.items():
            setattr(judge, name, value)
        judge.COMMANDS.clear()
        judge.COMMANDS.update(saved_commands)


STEP_FILE_OPTIONS = ("--selection", "--vbk0", "--vbk", "--runs", "--l1-reference",
                     "--vbk0-t4h", "--vbk-t4h")
"""Run step outputs named on the command line (files and, audit R-11, T4h folders)."""
"""The options naming run step outputs (``b<j>=<path>`` or a path)."""


def split_step_done(argv: list[str]) -> tuple[list[str], list[Path], Path | None]:
    """``--step-done <.done>`` (repeatable; erratum 1 1-2 condition 2: the run step records
    the outputs are checked against) and ``--spec <sealed spec>`` taken out of the arguments."""
    rest, dones, spec = [], [], None
    items = iter(argv)
    for item in items:
        if item == "--step-done":
            dones.append(Path(next(items)))
        elif item == "--spec":
            spec = Path(next(items))
        else:
            rest.append(item)
    return rest, dones, spec


def step_files(argv: list[str]) -> list[Path]:
    files = []
    for option, value in zip(argv, argv[1:], strict=False):  # (option, its value) pairs
        if option in STEP_FILE_OPTIONS:
            files.append(Path(value.split("=", 1)[1] if "=" in value else value))
    return files


def step_problems(argv: list[str], dones: list[Path], run_commit: str) -> list[str]:
    """Every run step output of the command lies in the folder of one given ``.done`` (exit
    0, the run commit, a clean end identity); ``selection.json`` has the sha256 its plan step
    recorded (``selection_sha256``). No ``.done`` given: one problem."""
    import json

    import jp3_ed7_judge as ed7

    if not dones:
        return ["no --step-done (erratum 1 1-2 condition 2)"]
    problems = []
    records = []
    for done in dones:
        problems += ed7.step_output_problems(done, [], run_commit)
        if done.is_file():
            records.append(json.loads(done.read_text(encoding="utf-8-sig")))
    for path in step_files(argv):
        if not any(record.get("folder") and ed7._is_inside(path, Path(record["folder"]))
                   for record in records):
            problems.append(f"{path.name} is in no given step folder")
        if path.name == "selection.json":
            recorded = {(record.get("codes") or {}).get("selection_sha256") for record in records}
            if not path.is_file() or ed7.file_sha256(path) not in recorded:
                problems.append("selection.json is not the file its plan step recorded")
    return problems


def main(argv: list[str] | None = None) -> int:
    import json

    import jp3_ed7_judge as ed7

    argv = list(sys.argv[1:] if argv is None else argv)
    argv, dones, SPEC_PATH[0] = split_step_done(argv)
    if argv and argv[0] in ("decide", "judge", "grade-judge"):
        problems = step_problems(argv, dones, ed7.RUN_COMMIT)
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
        if problems and out is not None and not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("x", encoding="utf-8") as handle:
                json.dump({"status": "setting_defect", "reason": "run step records",
                           "step_problems": problems, "exit": judge.EXIT_NOT_JUDGEABLE,
                           "code_identity": ed7.code_identity()}, handle, indent=1)
            print(json.dumps({"status": "setting_defect", "out": str(out)}))
            return judge.EXIT_NOT_JUDGEABLE
    with edition_7():
        return judge.main(argv)


if __name__ == "__main__":
    sys.exit(main())
