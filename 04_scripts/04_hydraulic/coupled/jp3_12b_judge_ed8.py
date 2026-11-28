"""436.9 edition 8 T-JR-12b judge (``jp3_remedy_spec_v8_rules.md`` 8: edition 7 6.4 unchanged
- VBKN / VBKN0, P-pred seed 20261125, n_par 20000 x n_rep 10, b4 case B, input floor VBKN0
b1 / b2) and the 8절 four-case record.

``decide``, ``judge``, ``grade-judge``, ``l1-overlap``: the edition 7 wrapper
``jp3_12b_judge_ed7.py`` with the edition 8 names (arms VBKN0 / VBKN, L1 references VBN0 /
VBN), the edition 8 tags, the run commit C8 for the ``--step-done`` records and the sealed
spec v8 for ``--spec`` (its sha256 must be :data:`jp3_ed8_gate_judge.SPEC_V8_SHA256`; the
record key keeps the edition 7 name ``ed7_record`` / ``spec_v7_is_sealed``).

``four-case``: spec 8 "12b와 P8-14 사례의 겹침" (a record, never a judgement; control-expert
decision 2026-11-26 2.3 / 2.5). The four cases are the P8-14 plan faults (``--p814-plan``,
pinned sha256 :data:`P814_PLAN_SHA256`) as ``jp3_12b_judge.case_of`` names (the
``cand=...#`` prefix and the seed token off; the line keys are read with the same functions,
audit F-1). Inputs: the ``decide`` record (``--decision``, status ``decided``), the
``selection.json`` it read (``--selection``, ``--selection-sha256``) and the VBKN0 blocks of
its ``blocks_used`` (``--vbk0 b<j>=<file>``, ``--vbk0-t4h b<j>=<folder>``; their sha256 must be
the decision's), inside the given ``--step-done`` folders. Record: the four cases in the 167
case frame, the case count without them, the P-pred inputs (``jp3_12b_ppred.input_statistics``
and the b4 input) for all lines, without the four cases and of the four cases (``k_allow`` is
not computed again), and the LEVEL deadlock signature of the four cases' VBKN0 lines (None =
record failure (3)). "all" must equal the decision's ``p_pred`` inputs.

======  ==================  ====================================================================
exit    status              meaning
======  ==================  ====================================================================
0       ``written``         the record (``record_failures`` may hold signature failures)
2       ``setting_defect``  a pinned / recorded sha256, a step record, not four cases, a frame
                            other than 167 or without a four case, a "not latched" line, "all"
                            other than the decision's inputs (the 12b judgement is unchanged)
2       ``not_judgeable``   the decision record or a block file missing, a missing / repeated /
                            error line
3       ``error``           a tool error
======  ==================  ====================================================================

Edition 9 (user decision 2026-11-29): ``--rule-set ed9`` (default ``ed8``) reads the r79 runs
of the edition 9 run commit (``jp3_ed8_judge.RULE_SETS["ed9"]``: C9'' for every
``--step-done``, the ``_CM`` tags, the r79 ``d1_settings`` record, ``ED9_SPEC_SHA256`` as the
sealed spec of ``decide`` and :data:`RULE_ED9`) and first checks the spec seal
(``--design-reading`` for a placeholder spec; not for the ``four-case`` record) and every run
file's ``las_t3_dg3`` sidecar (:data:`BATCH_OF_OPTION`); a problem is a ``setting_defect``
report (exit 2) with nothing judged. Before the seal an edition 9 ``decide`` stays
``setting_defect`` (``spec_v7_is_sealed`` false: no file has the placeholder's sha256). The
edition 8 reading is unchanged.

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root), e.g.
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_12b_judge_ed8.py decide --selection <x11>
      --selection-sha256 <sha> --vbk0 b1=<VBKN0_b1.json> --vbk0-t4h b1=<folder> ...
      --step-done <12b_plan.done> --step-done <12b_vbkn0.done> --spec <spec v8> --out <..>
  python -I -B ... four-case --p814-plan <P814-B-VBKM0.json> --selection <x11/selection.json>
      --selection-sha256 <sha> --decision <decision.json> --vbk0 b1=<..> --vbk0-t4h b1=<..>
      --vbk0 b2=<..> --vbk0-t4h b2=<..> --step-done <12b_plan.done>
      --step-done <12b_vbkn0.done> --out <record.json>
"""
from __future__ import annotations

import argparse
import contextlib
import json
import sys
import traceback
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import jp3_12b_judge_ed7 as judge7  # noqa: E402
import jp3_ed8_gate_judge as gate  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402

SETTING_OF_ARM = {"vbk0": "VBKN0", "vbk": "VBKN"}
L1_SETTING_OF_ARM = {"vbk0": "VBN0", "vbk": "VBN"}
RULE = "jp3_remedy_spec_v8_rules.md 8 (T-JR-12b = edition 7 6.4, P-pred of edition 6 6.4)"
P814_PLAN_SHA256 = "99e506534669f4779dd4f44c31b90836b4f5f23a955bae374c83afc82597a463"
STALL_ARRAYS = ("t_s", "phase", "motor_stroke_m")


RULE_ED9 = f"{ed8.ED9_RULE_DOCUMENT} 8 (T-JR-12b = edition 7 6.4, P-pred of edition 6 6.4)"
"""The ``rule_allow_k`` of an edition 9 decision, made from ``jp3_ed8_judge.ED9_RULE_DOCUMENT``
(audit ``audit_c9c`` M-5: the seal changes that one constant only)."""
BATCH_OF_OPTION = {"--vbk0": "ed9_12b", "--vbk": "ed9_12b", "--runs": "ed9_12b",
                   "--l1-reference": "ed9_l1ref"}
"""Edition 9: the r79 run file options and the batch each run must name (the VBKN0 / VBKN
blocks and the grade-judge runs of T-JR-12b, the L1 references; ``las_t3_dg3`` sidecar)."""


def _reading_constants(rule_set: ed8.RuleSet) -> tuple[str, str, str]:
    """(run commit, sealed spec sha256, rule text) of a reading: the edition 8 ones (C8, spec v8)
    or the rule set's (``ed9``: C9'', the ``ED9_SPEC_SHA256`` placeholder until the seal, so an
    edition 9 ``decide`` stays ``setting_defect`` before it)."""
    if not rule_set.is_d1_median:
        return gate.RUN_COMMIT, gate.SPEC_V8_SHA256, RULE
    return rule_set.run_commit, rule_set.spec_sha256, RULE_ED9


@contextlib.contextmanager
def edition_8(rule_set: ed8.RuleSet | None = None) -> Iterator[None]:
    """The edition 8 names inside the edition 7 wrapper (restored afterwards); ``rule_set``
    (default the edition 8 reading) gives the run commit, the sealed spec, the rule text and
    the tags (``ed9``: C9'', ``_CM`` and the r79 ``d1_settings``)."""
    import jp3_ed7_judge as ed7

    rule_set = rule_set or ed8.RULE_SETS[ed8.DEFAULT_RULE_SET]
    run_commit, spec_sha256, rule = _reading_constants(rule_set)
    saved = {"SETTING_OF_ARM": judge7.SETTING_OF_ARM,
             "L1_SETTING_OF_ARM": judge7.L1_SETTING_OF_ARM, "RULE": judge7.RULE}
    saved_ed7 = (ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256)
    judge7.SETTING_OF_ARM, judge7.L1_SETTING_OF_ARM = SETTING_OF_ARM, L1_SETTING_OF_ARM
    judge7.RULE = rule
    ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256 = run_commit, spec_sha256
    judge7._identity_json.cache_clear()
    try:
        with ed8.ed8_identity(rule_set):
            yield
    finally:
        for name, value in saved.items():
            setattr(judge7, name, value)
        ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256 = saved_ed7
        judge7._identity_json.cache_clear()


# ------------------------------------------------------------------------------ four-case
FOUR_CASES = 4
FOUR_CASE_RULE = ("spec v8 8 (record): the four P8-14 cases against the 12b case frame; the case "
                  "count and the P-pred inputs (jp3_12b_ppred.input_statistics: K_c, N_c, a30, "
                  "n_both, per-case k / n, left-out lines, replay lines, b4) with and without "
                  "them; k_allow is not computed again (control-expert decision 2026-11-26 2.3); "
                  "the four cases' pass is no evidence of L-2")


def plan_cases(plan: dict) -> list[str]:
    """The cases of the P8-14 plan faults (``jp3_12b_judge.case_of``: prefix and seed off)."""
    import jp3_12b_judge as judge

    return sorted({judge.case_of(key) for key in plan["faults"]})


def stall_signature(t4h_path: Path | None) -> bool | None:
    """The edition 7 6.2 LEVEL deadlock signature of one r79 line (None: not readable)."""
    import jp3_ed7_rules as rules7
    import numpy as np

    if t4h_path is None or not Path(t4h_path).is_file():
        return None
    with np.load(t4h_path, allow_pickle=False) as data:
        if any(name not in data.files for name in STALL_ARRAYS):
            return None
        arrays = {name: np.asarray(data[name]) for name in STALL_ARRAYS}
    return rules7.is_stall_signature_ed7(arrays["phase"].astype(str), arrays["t_s"],
                                         arrays["motor_stroke_m"], None)


def p_pred_inputs(stats, b4) -> dict:
    """The input fields of ``jp3_12b_ppred.decision_record`` (no output field)."""
    import jp3_12b_ppred as ppred

    record = {"K_c": {cell: stats.K(cell) for cell in ppred.CELLS},
              "N_c": {cell: stats.N(cell) for cell in ppred.CELLS},
              "a30": stats.a30, "n_both": stats.n_both,
              "cases": {case.case: {"k": case.k, "n": case.n} for case in stats.cases.values()},
              "left_out_lines": dict(stats.left_out),
              "replay_lines": int(ppred._replay_cases(stats).k.size
                                  + (0 if b4 is None else b4.opportunities))}
    if b4 is not None:
        record["b4"] = {"K_TRw": b4.stalled, "N_TRw": b4.kept,
                        "opportunities": b4.opportunities, "left_out_lines": dict(b4.left_out)}
    return record


DECISION_INPUT_FIELDS = ("K_c", "N_c", "a30", "n_both", "cases", "left_out_lines",
                         "replay_lines", "b4")


def without_cases(selection: dict, blocks: dict, cases: set[str]) -> tuple[dict, dict]:
    """The selection and the blocks with the given cases left out."""
    import jp3_12b_judge as judge

    table = [row for row in selection["cell_table"] if row["case"] not in cases]
    kept = {block: {key: line for key, line in lines.items() if judge.case_of(key) not in cases}
            for block, lines in blocks.items()}
    return {**selection, "cell_table": table}, kept


def four_case_record(cases: list[str], selection: dict, blocks: dict, decision: dict) -> dict:
    """The 8절 record (control-expert decision 2.3 / 2.5) over the loaded VBKN0 blocks
    (``{block: {plain key: jp3_12b_judge.Line}}``) and the ``decide`` record.

    Raises:
        gate.SettingDefect: Not four distinct cases, a frame other than 167 cases or one
            without a four case, a "not latched" line, or "all" inputs other than the
            decision's ``p_pred`` inputs.
    """
    import jp3_12b_judge as judge
    import jp3_12b_ppred as ppred

    four = set(cases)
    frame = {row["case"] for row in selection["cell_table"]}
    if len(four) != FOUR_CASES:
        raise gate.SettingDefect(f"{len(four)} distinct P8-14 cases, {FOUR_CASES} expected")
    if len(frame) != judge.CASES_PER_BLOCK:
        raise gate.SettingDefect(f"12b frame of {len(frame)} cases, {judge.CASES_PER_BLOCK} "
                                 f"expected")
    if four - frame:
        raise gate.SettingDefect(f"P8-14 cases outside the 12b frame: {sorted(four - frame)}")
    used = list(decision.get("blocks_used") or [])
    base = {block: blocks[block] for block in ppred.BASE_BLOCKS}
    selection_minus, base_minus = without_cases(selection, base, four)
    has_b4 = ppred.B4_BLOCK in used
    try:
        stats_all = ppred.input_statistics(selection, base)
        stats_minus = ppred.input_statistics(selection_minus, base_minus)
        b4_all = ppred.b4_input(blocks[ppred.B4_BLOCK]) if has_b4 else None
        b4_minus = (ppred.b4_input(without_cases(selection, {"b4": blocks["b4"]}, four)[1]["b4"])
                    if has_b4 else None)
        categories = {(block, key): ppred._line_category(block, key, line)
                      for block in used for key, line in blocks[block].items()
                      if judge.case_of(key) in four}
    except ppred.InputStop as exc:
        raise gate.SettingDefect(f"P-pred input: {exc}") from exc
    inputs_all = p_pred_inputs(stats_all, b4_all)
    p_pred = decision.get("p_pred") or {}
    differing = [name for name in DECISION_INPUT_FIELDS
                 if (name in inputs_all or name in p_pred)
                 and inputs_all.get(name) != p_pred.get(name)]
    if differing:
        raise gate.SettingDefect(f"P-pred inputs other than the decision's: {differing}")
    four_lines, record_failures = [], []
    for (block, key), category in sorted(categories.items()):
        line = blocks[block][key]
        signature = stall_signature(line.t4h_path)
        if signature is None:
            record_failures.append(f"(3) deadlock signature not computable: {block} {key}")
        four_lines.append({"block": block, "key": key, "case": judge.case_of(key),
                           "category": category, "error": bool(line.row.get("error")),
                           "stall_signature": signature})
    all_lines = [(block, key) for block in used for key in blocks[block]]
    return {"rule": FOUR_CASE_RULE, "four_cases": sorted(four),
            "frame": {"n_cases": len(frame), "cases_in_frame": sorted(four & frame),
                      "cases_not_in_frame": sorted(four - frame)},
            "n_cases_without_four": len(frame - four), "blocks_used": used,
            "p_pred_inputs": {
                "all": inputs_all, "without_four": p_pred_inputs(stats_minus, b4_minus),
                "four": {case: {"cell": stats_all.cases[case].cell,
                                "k": stats_all.cases[case].k, "n": stats_all.cases[case].n}
                         for case in sorted(four)},
                **({} if has_b4 else {"b4": "not used"})},
            "all_equals_decision": True,
            "four_case_vbkn0_lines": four_lines, "vbkn0_lines": len(all_lines),
            "vbkn0_lines_without_four_cases": sum(judge.case_of(key) not in four
                                                  for _, key in all_lines),
            "record_failures": record_failures}


def _block_paths(entries: list[str]) -> dict[str, Path]:
    return {block: Path(path) for block, path in
            (entry.split("=", 1) for entry in entries)}


def _decision_problems(decision: dict, selection_sha: str, files: dict[str, Path]) -> list[str]:
    """The decide record must be ``decided`` and name these inputs (control 2.5)."""
    problems = []
    if decision.get("status") != "decided":
        problems.append(f"decision status {decision.get('status')!r} is not decided")
    if not isinstance(decision.get("blocks_used"), list):  # audit R'-4
        problems.append("decision without the blocks_used list")
    shas = ((decision.get("ed7_record") or {}).get("inputs_sha256") or {})
    if shas.get("selection") != selection_sha:
        problems.append("selection.json is not the decision's")
    recorded = shas.get("vbkm0_files") or {}
    for block, path in files.items():
        if recorded.get(block) != gate.file_sha256(path):
            problems.append(f"VBKN0 {block} file is not the decision's")
    for block in decision.get("blocks_used") or []:
        if block not in files:
            problems.append(f"VBKN0 {block} of blocks_used not given")
    return problems


def load_blocks(selection: dict, files: dict[str, Path], folders: dict[str, Path],
                rule_set: ed8.RuleSet | None = None) -> dict:
    """``jp3_12b_judge.load_lines`` of the VBKN0 blocks (the edition 8 names; the tags of
    ``rule_set``).

    Raises:
        gate.NotJudgeable: A missing, repeated, error or other-setting line.
    """
    import jp3_12b_judge as judge

    problems = judge.Problems()
    with edition_8(rule_set), judge7.edition_7():
        blocks = {block: judge.load_lines(path, folders[block], judge.block_keys(selection, block),
                                          "vbk0", problems)
                  for block, path in sorted(files.items())}
    if problems.setting_defects:
        raise gate.SettingDefect(f"VBKN0 lines: {problems.setting_defects[:3]}")
    if problems.not_judgeable:
        raise gate.NotJudgeable(f"VBKN0 lines: {problems.not_judgeable[:3]}")
    return blocks


def run_four_case(argv: list[str], rule_set: ed8.RuleSet | None = None,
                  markers: dict | None = None) -> int:
    rule_set = rule_set or ed8.RULE_SETS[ed8.DEFAULT_RULE_SET]
    parser = argparse.ArgumentParser(prog="four-case")
    parser.add_argument("--p814-plan", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--selection-sha256", required=True)
    parser.add_argument("--decision", type=Path, required=True)
    parser.add_argument("--vbk0", action="append", required=True)
    parser.add_argument("--vbk0-t4h", action="append", required=True)
    parser.add_argument("--step-done", type=Path, action="append", required=True)
    parser.add_argument("--out", type=Path, required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return gate.EXIT_STOP if exc.code else gate.EXIT_PASS
    if args.out.exists():
        print(json.dumps({"status": "not_judgeable", "reason": f"{args.out} exists"}))
        return gate.EXIT_STOP
    try:
        record = {"status": "written", **four_case_inputs_and_record(args, rule_set)}
    except gate.SettingDefect as exc:
        record = {"status": "setting_defect", "reason": str(exc)}
    except gate.NotJudgeable as exc:
        record = {"status": "not_judgeable", "reason": str(exc)}
    record["code_identity"] = gate.code_identity()
    record.update(markers or {})
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    print(json.dumps({"status": record["status"], "out": str(args.out)}))
    return gate.EXIT_PASS if record["status"] == "written" else gate.EXIT_STOP


def four_case_inputs_and_record(args: argparse.Namespace,
                                rule_set: ed8.RuleSet | None = None) -> dict:
    """The checked inputs of ``four-case`` and the record (status written; the run commit and
    the tags of ``rule_set``, the edition 8 reading by default)."""
    rule_set = rule_set or ed8.RULE_SETS[ed8.DEFAULT_RULE_SET]
    run_commit = _reading_constants(rule_set)[0]
    plan_input = gate.pinned_input(args.p814_plan, P814_PLAN_SHA256, "p814_plan")
    selection_input = gate.pinned_input(args.selection, args.selection_sha256, "selection")
    files, folders = _block_paths(args.vbk0), _block_paths(args.vbk0_t4h)
    if set(files) != set(folders):
        raise gate.NotJudgeable("one --vbk0-t4h per --vbk0 block")
    if not args.decision.is_file() or any(not path.is_file() for path in files.values()):
        raise gate.NotJudgeable("decision record or a VBKN0 block file missing")
    problems = []
    for done in args.step_done:
        problems += gate.step_output_problems(done, [], run_commit)
    step_folders = [json.loads(done.read_text(encoding="utf-8-sig")).get("folder")
                    for done in args.step_done if done.is_file()]
    for path in [*files.values(), *folders.values(), args.selection]:
        if not any(folder and gate._is_inside(path, Path(folder)) for folder in step_folders):
            problems.append(f"{path.name} is in no given step folder")
    decision = json.loads(args.decision.read_text(encoding="utf-8"))
    problems += _decision_problems(decision, selection_input["sha256"], files)
    if problems:
        raise gate.SettingDefect(f"inputs: {problems}")
    selection = json.loads(args.selection.read_text(encoding="utf-8"))
    plan = json.loads(args.p814_plan.read_text(encoding="utf-8"))
    blocks = load_blocks(selection, files, folders, rule_set)
    record = four_case_record(plan_cases(plan), selection, blocks, decision)
    record["inputs"] = {"p814_plan": plan_input, "selection": selection_input,
                        "decision": {"path": str(args.decision),
                                     "sha256": gate.file_sha256(args.decision)}}
    return record


@contextlib.contextmanager
def marked_reports(markers: dict) -> Iterator[None]:
    """Audit ``audit_c9c`` M-5: every document ``jp3_12b_judge.main`` writes (``_write_new``:
    a command's record and a ``Stop`` record) gets the reading marks
    (``jp3_ed8_judge.reading_markers``); nothing changes without marks. The edition 7
    wrapper's step-record stop report carries none."""
    import jp3_12b_judge as judge

    if not markers:
        yield
        return
    original = judge._write_new

    def write_marked(path: Path, document: dict) -> str:
        return original(path, {**document, **markers})

    judge._write_new = write_marked
    try:
        yield
    finally:
        judge._write_new = original


def _stop_before_judging(argv: list[str], problems: list[str], markers: dict) -> int:
    """A ``setting_defect`` report (the edition 7 wrapper's step-record form) and exit 2;
    nothing is judged."""
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
    if out is not None and not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("x", encoding="utf-8") as handle:
            json.dump({"status": "setting_defect", "reason": "edition 9 reading",
                       "setting_defects": problems, "command": argv[0] if argv else None,
                       "code_identity": gate.code_identity(), **markers}, handle, indent=1)
        print(json.dumps({"status": "setting_defect", "out": str(out)}))
    return gate.EXIT_STOP


def main(argv: list[str] | None = None) -> int:
    """``--rule-set ed8 | ed9`` and ``--design-reading`` (edition 9, user decision
    2026-11-29) are read here; ``ed9`` checks the spec seal and the r79 batch sidecars before
    anything is judged (``four-case``, a record, takes the sidecar check only)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        try:
            argv, name, is_design = ed8.split_reading_options(argv)
        except SystemExit as exc:
            return int(exc.code or 0)
        rule_set = ed8.RULE_SETS[name]
        markers = ed8.reading_markers(rule_set, is_design)
        is_record = bool(argv) and argv[0] == "four-case"
        problems = ed8.r79_reading_problems(argv, rule_set, is_design, BATCH_OF_OPTION,
                                            is_judgement=not is_record)
        if problems:
            return _stop_before_judging(argv, problems, markers)
        if is_record:
            return run_four_case(argv[1:], rule_set, markers)
        with edition_8(rule_set), marked_reports(markers):
            return judge7.main(argv)
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return gate.EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
