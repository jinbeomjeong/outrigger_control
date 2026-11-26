"""436.9 edition 8 T-JR-12b judge (``jp3_remedy_spec_v8_rules.md`` 8: edition 7 6.4 unchanged
- VBKN / VBKN0, P-pred seed 20261125, n_par 20000 x n_rep 10, b4 case B, input floor VBKN0
b1 / b2) and the 8절 four-case record.

``decide``, ``judge``, ``grade-judge``, ``l1-overlap``: the edition 7 wrapper
``jp3_12b_judge_ed7.py`` with the edition 8 names (arms VBKN0 / VBKN, L1 references VBN0 /
VBN), the edition 8 tags, the run commit C8 for the ``--step-done`` records and the sealed
spec v8 for ``--spec`` (its sha256 must be :data:`jp3_ed8_gate_judge.SPEC_V8_SHA256`; the
record key keeps the edition 7 name ``ed7_record`` / ``spec_v7_is_sealed``).

``four-case``: spec 8 "12b와 P8-14 사례의 겹침" (a record, never a judgement): the four
edition 5 r79 cases of the P8-14 plan (``--p814-plan``, pinned sha256
:data:`P814_PLAN_SHA256`; their seed s40 / s41 is not a 12b seed, so a case is the key without
its seed part) against the VBKN0 lines of the 12b blocks (``--vbk0 b<j>=<file>`` with
``--vbk0-t4h b<j>=<folder>``, the ``--step-done`` records): which of them lie in the 12b case
frame, the VBKN0 line counts with and without them, and the LEVEL deadlock signature (edition 7
6.2 reading) of their VBKN0 lines. Exit 0 written, 2 an input or step record problem, 3 error.

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root), e.g.
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_12b_judge_ed8.py decide --selection <x11>
      --selection-sha256 <sha> --vbk0 b1=<VBKN0_b1.json> --vbk0-t4h b1=<folder> ...
      --step-done <12b_plan.done> --step-done <12b_vbkn0.done> --spec <spec v8> --out <..>
  python -I -B ... four-case --p814-plan <P814-B-VBKM0.json> --vbk0 b1=<..> --vbk0-t4h b1=<..>
      --vbk0 b2=<..> --vbk0-t4h b2=<..> --step-done <12b_vbkn0.done> --out <record.json>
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
PLAN_KEY_PREFIX = "cand=current#"
STALL_ARRAYS = ("t_s", "phase", "motor_stroke_m")


@contextlib.contextmanager
def edition_8() -> Iterator[None]:
    """The edition 8 names inside the edition 7 wrapper (restored afterwards)."""
    import jp3_ed7_judge as ed7

    saved = {"SETTING_OF_ARM": judge7.SETTING_OF_ARM,
             "L1_SETTING_OF_ARM": judge7.L1_SETTING_OF_ARM, "RULE": judge7.RULE}
    saved_ed7 = (ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256)
    judge7.SETTING_OF_ARM, judge7.L1_SETTING_OF_ARM = SETTING_OF_ARM, L1_SETTING_OF_ARM
    judge7.RULE = RULE
    ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256 = gate.RUN_COMMIT, gate.SPEC_V8_SHA256
    judge7._identity_json.cache_clear()
    try:
        with ed8.ed8_identity():
            yield
    finally:
        for name, value in saved.items():
            setattr(judge7, name, value)
        ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256 = saved_ed7
        judge7._identity_json.cache_clear()


# ------------------------------------------------------------------------------ four-case
def case_of_key(key: str) -> str:
    """An r79 key without its seed part (``L2|s40|g6|56|...`` -> ``L2|g6|56|...``)."""
    parts = str(key).split("|")
    return "|".join(part for i, part in enumerate(parts)
                    if not (i == 1 and part.startswith("s") and part[1:].isdigit()))


def plan_cases(plan: dict) -> list[str]:
    """The cases of the P8-14 plan faults (four expected)."""
    return sorted({case_of_key(key.removeprefix(PLAN_KEY_PREFIX)) for key in plan["faults"]})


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


def four_case_record(cases: list[str], blocks: dict[str, tuple[dict, Path | None]]) -> dict:
    """The 8절 record over the VBKN0 block documents (``results`` lines) and T4h folders."""
    lines, signatures = [], []
    for block, (document, folder) in sorted(blocks.items()):
        for line in document.get("results") or []:
            case = case_of_key(line.get("key"))
            lines.append((block, case, line))
            if case in cases:
                path = None if folder is None else Path(folder) / str(line.get("t4h_file"))
                signatures.append({"block": block, "key": line.get("key"), "case": case,
                                   "error": "error" in line,
                                   "stall_signature": stall_signature(path)})
    found = sorted({case for _, case, _ in lines if case in cases})
    return {"rule": "spec v8 8 (record; the four cases' pass is no evidence of L-2)",
            "plan_cases": cases, "cases_in_12b_frame": found,
            "cases_not_found": sorted(set(cases) - set(found)),
            "vbkn0_lines": len(lines),
            "vbkn0_lines_without_four_cases": sum(case not in cases for _, case, _ in lines),
            "cases_without_four": len({case for _, case, _ in lines} - set(cases)),
            "four_case_vbkn0_lines": signatures}


def _blocks(entries: list[str], folders: list[str]) -> dict[str, tuple[dict, Path | None]]:
    paths = dict(entry.split("=", 1) for entry in entries)
    t4h = dict(entry.split("=", 1) for entry in folders)
    return {block: (json.loads(Path(path).read_text(encoding="utf-8")),
                    Path(t4h[block]) if block in t4h else None)
            for block, path in paths.items()}


def run_four_case(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="four-case")
    parser.add_argument("--p814-plan", type=Path, required=True)
    parser.add_argument("--vbk0", action="append", required=True)
    parser.add_argument("--vbk0-t4h", action="append", default=[])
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
        plan_input = gate.pinned_input(args.p814_plan, P814_PLAN_SHA256, "p814_plan")
        files = [Path(entry.split("=", 1)[1]) for entry in args.vbk0 + args.vbk0_t4h]
        problems = []
        for done in args.step_done:
            problems += gate.step_output_problems(done, [])
        folders = [json.loads(done.read_text(encoding="utf-8-sig")).get("folder")
                   for done in args.step_done if done.is_file()]
        problems += [f"{path.name} is in no given step folder" for path in files
                     if not any(folder and gate._is_inside(path, Path(folder))
                                for folder in folders)]
        if problems:
            raise gate.SettingDefect(f"run step records: {problems}")
    except (gate.SettingDefect, gate.NotJudgeable) as exc:
        record = {"status": "setting_defect" if isinstance(exc, gate.SettingDefect)
                  else "not_judgeable", "reason": str(exc)}
    else:
        plan = json.loads(Path(args.p814_plan).read_text(encoding="utf-8"))
        record = {"status": "written", "inputs": {"p814_plan": plan_input},
                  **four_case_record(plan_cases(plan), _blocks(args.vbk0, args.vbk0_t4h))}
    record["code_identity"] = gate.code_identity()
    with args.out.open("x", encoding="utf-8") as handle:
        json.dump(record, handle, indent=1)
    print(json.dumps({"status": record["status"], "out": str(args.out)}))
    return gate.EXIT_PASS if record["status"] == "written" else gate.EXIT_STOP


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if argv and argv[0] == "four-case":
            return run_four_case(argv[1:])
        with edition_8():
            return judge7.main(argv)
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return gate.EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
