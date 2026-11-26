"""436.9 edition 7 T-JR-12a (``jp3_remedy_spec_v7.md`` 6.4 = edition 6 6.5, 5.2 item 11): the
edition 4a tool ``jp3_tjr_judge.py`` with the edition 7 bundle ``VBM`` (VBM against VBM0).

The sub-commands, arguments, exit codes and outputs are those of ``jp3_tjr_judge.py``; while
one runs, :func:`edition_7` makes ``VBM`` the bundle that the edition 6 ``VBL`` was (the
edition 6 paths stay as they are outside this tool):

* ``dg3-judge --setting VBM | VBM0``: the r79 judge file of a Dg-3 run with its L1 reference run
  of the same setting (``plant_truth``, the 4a-8 4.3 checks);
* ``t12 --bundle VBM``: as the edition 6 VBL bundle (13.9 indicators, exactly 1 judged J-P3
  row, other counts a setting defect, 0 not judgeable) with the edition 7 identity of both
  sides (``jp3_ed7_judge.ed7_identity_problems``; ``lsb_components`` / ``lsb_settings`` /
  ``probe_d6_settings`` from the T4h meta when the line lacks them, ``--new-t4h`` /
  ``--base-t4h`` required; ``hydraulic_options.p1_patch``; VBM: revision 7 and spec edition
  10902ffd; VBM0: no ③ record) and the revision 7 record identity
  (``IDENTITY_OF_REVISION[7]``); the ③ rev 7 condition of the new side's judged lines (judged
  sensor grade; user decision 14): a breach fails, a missing T4h condition array is a setting
  defect, no condition read (r79 lines carry no event time so far) is "해당 없음" - a record,
  the rev 6 J-P3 judged as before (``rev7_condition``, ``rev7_condition_records``);
* ``l1-hash-record --bundle VBM`` names the VBM / VBM0 L1a runs.

``--step-done <.done>`` (repeatable, erratum 1 1-2 condition 2): every run step output the
command reads (``--dg3``, ``--l1-reference``, ``--base``, ``--new``, ``--vbj-l1``,
``--vbj0-l1``, the ``--new-t4h`` / ``--base-t4h`` folders) must lie in the folder of one given
step record (exit 0, the run commit, a clean end identity); otherwise the report is
``setting_defect`` (exit 2) and nothing is judged. ``--out`` is meant to lie outside the judge
worktree and outside every run step folder (audit M-5).

Usage (dynamics-dev, the judge worktree root): as ``jp3_tjr_judge.py``, e.g.
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_tjr_judge_ed7.py t12 --bundle VBM
      --base <dg3_VBM0.json> --base-judge <..> --new <dg3_VBM.json> --new-judge <..>
      --base-judge-sha256 <..> --new-judge-sha256 <..> --new-t4h <VBM_t4h> --base-t4h <..>
      --step-done <dg3.done> --out <report.json>
"""
from __future__ import annotations

import contextlib
import json
import sys
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import jp3_tjr_judge as tjr  # noqa: E402

ED7_BUNDLE = "VBM"
ED7_BASE = "VBM0"
STEP_FILE_OPTIONS = ("--dg3", "--l1-reference", "--base", "--new", "--vbj-l1", "--vbl-l1",
                     "--vbj0-l1", "--vbl0-l1", "--new-t4h", "--base-t4h")
"""The options naming run step outputs and, audit R-11, their T4h folders (the judge files
are made by ``dg3-judge`` at T)."""


def bundle_problems(base: dict, new: dict, base_t4h: Path | None,
                    new_t4h: Path | None) -> dict[str, list[str]]:
    """Spec 6.1 identity of the VBM bundle: every VBM line the ③-on edition 7 identity, every
    VBM0 line the ③-off one (no ③ record); the identity fields a line lacks are read from its
    T4h meta (a folder, file or field missing: not judgeable)."""
    import jp3_ed7_judge as ed7

    out: dict[str, list[str]] = {"setting_defects": [], "not_judgeable": []}
    for side, document, folder, setting in (("new", new, new_t4h, ED7_BUNDLE),
                                            ("base", base, base_t4h, ED7_BASE)):
        if folder is None or not Path(folder).is_dir():
            out["not_judgeable"].append(f"--{side}-t4h missing (edition 7 identity)")
            continue
        expected = ed7.setting_identity(setting)
        for line in document.get("results") or []:
            if "error" in line:
                continue  # an error line is reported by _dg3_lines
            meta = tjr._t4h_meta(Path(folder), line)
            if meta is None:
                out["not_judgeable"].append(f"{side} {line.get('key')}: no T4h meta")
                continue
            view = ed7.r79_identity_view(line, meta)
            out["setting_defects"] += [
                f"{side} {line.get('key')}: {problem}"
                for problem in ed7.ed7_identity_problems(view, expected, whole_options=False)]
    return out


def _parser(original):
    def parser():
        built = original()
        for action in built._subparsers._group_actions:  # noqa: SLF001 (argparse layout)
            command = action.choices.get("l1-hash-record")
            if command is None:
                continue
            for option in command._actions:  # noqa: SLF001
                if option.dest == "bundle":
                    option.choices = ("VBJ", "VBL", ED7_BUNDLE)
        return built

    return parser


def condition_lines(new: dict, new_t4h: Path | None) -> list[tuple[dict, Path | None]]:
    """The VBM lines of the J-P3 judgement with a judged sensor grade, each with its T4h."""
    import jp3_ed7_judge as ed7

    lines = []
    for line in new.get("results") or []:
        if "error" in line or not ed7.is_judged_grade(line):
            continue
        path = None if new_t4h is None else Path(new_t4h) / str(line.get("t4h_file"))
        lines.append((line, path))
    return lines


def add_condition(args, report: dict, problems) -> None:
    """User decision 14 (audit B-2) on ``t12 --bundle VBM``: the ③ rev 7 condition of the new
    side's judged lines; a breach fails, a missing T4h condition array is a setting defect, no
    condition read is "해당 없음" (a record; the rev 6 J-P3 stays judged as before)."""
    import jp3_ed7_judge as ed7

    new = json.loads(Path(args.new).read_text(encoding="utf-8"))
    condition = ed7.r79_condition_judgement(condition_lines(new, args.new_t4h))
    failures, defects, records = ed7.r79_condition_basis(condition)
    problems.failures += failures
    problems.setting_defects += defects
    report["rev7_condition"] = condition
    report["rev7_condition_records"] = records


def _with_identity(original):
    def run(args):
        import jp3_ed7_judge as ed7

        report, problems, files = original(args)
        if args.command == "t12" and args.bundle == ED7_BUNDLE:
            add_condition(args, report, problems)
        report["code_identity"] = ed7.code_identity()  # spec 5.2: HEAD and is_clean of T
        return report, problems, files

    return run


@contextlib.contextmanager
def edition_7() -> Iterator[None]:
    """The edition 7 bundle inside ``jp3_tjr_judge`` for one command (restored afterwards)."""
    import jp3_ed7_judge as ed7

    names = ("BUNDLE_BASE", "BUNDLE_BASE_SETTING", "RUN_BASE_BUNDLES", "ED6_BUNDLE",
             "ED6_LINE_SETTINGS", "PLANT_TRUTH_SETTINGS", "DG3_JUDGE_SETTINGS",
             "ed6_bundle_problems", "_parser", "_run")
    saved = {name: getattr(tjr, name) for name in names}
    saved_identity = dict(tjr.compare.IDENTITY_OF_REVISION)
    try:
        tjr.BUNDLE_BASE = {**saved["BUNDLE_BASE"], ED7_BUNDLE: ED7_BASE}
        tjr.BUNDLE_BASE_SETTING = {**saved["BUNDLE_BASE_SETTING"], ED7_BUNDLE: ED7_BASE}
        tjr.RUN_BASE_BUNDLES = (*saved["RUN_BASE_BUNDLES"], ED7_BUNDLE)
        tjr.ED6_BUNDLE = ED7_BUNDLE
        tjr.ED6_LINE_SETTINGS = (*saved["ED6_LINE_SETTINGS"], ED7_BUNDLE, ED7_BASE)
        tjr.PLANT_TRUTH_SETTINGS = (*saved["PLANT_TRUTH_SETTINGS"], ED7_BUNDLE, ED7_BASE)
        tjr.DG3_JUDGE_SETTINGS = (*saved["DG3_JUDGE_SETTINGS"], ED7_BUNDLE, ED7_BASE)
        tjr.ed6_bundle_problems = bundle_problems
        tjr._parser = _parser(saved["_parser"])
        tjr._run = _with_identity(saved["_run"])
        tjr.compare.IDENTITY_OF_REVISION[ed7.ED7_REVISION] = {
            **tjr.compare.DEFAULT_IDENTITY, "spec_edition": ed7.ED7_SPEC_EDITION}
        yield
    finally:
        for name, value in saved.items():
            setattr(tjr, name, value)
        tjr.compare.IDENTITY_OF_REVISION.clear()
        tjr.compare.IDENTITY_OF_REVISION.update(saved_identity)


def split_step_done(argv: list[str]) -> tuple[list[str], list[Path]]:
    """``--step-done <.done>`` (repeatable) taken out of the arguments."""
    rest, dones = [], []
    items = iter(argv)
    for item in items:
        if item == "--step-done":
            dones.append(Path(next(items)))
        else:
            rest.append(item)
    return rest, dones


def step_problems(argv: list[str], dones: list[Path], run_commit: str) -> list[str]:
    """Every run step output named in ``argv`` lies in the folder of one given step record."""
    import jp3_ed7_judge as ed7

    if not dones:
        return ["no --step-done (erratum 1 1-2 condition 2)"]
    problems, folders = [], []
    for done in dones:
        problems += ed7.step_output_problems(done, [], run_commit)
        if done.is_file():
            folders.append(json.loads(done.read_text(encoding="utf-8-sig")).get("folder"))
    for option, value in zip(argv, argv[1:], strict=False):  # (option, its value) pairs
        if option in STEP_FILE_OPTIONS and not any(
                folder and ed7._is_inside(Path(value), Path(folder)) for folder in folders):
            problems.append(f"{option} {Path(value).name} is in no given step folder")
    return problems


RUN_STEP_COMMANDS = ("dg3-judge", "t12", "l1-hash-record")


def main(argv: list[str] | None = None) -> int:
    import jp3_ed7_judge as ed7

    argv = list(sys.argv[1:] if argv is None else argv)
    argv, dones = split_step_done(argv)
    if argv and argv[0] in RUN_STEP_COMMANDS:
        problems = step_problems(argv, dones, ed7.RUN_COMMIT)
        out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
        if problems and out is not None and not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("x", encoding="utf-8") as handle:
                json.dump({"status": tjr.compare.STATUS_SETTING_DEFECT,
                           "setting_defects": problems, "command": argv[0],
                           "code_identity": ed7.code_identity()}, handle, indent=1)
            print(json.dumps({"status": tjr.compare.STATUS_SETTING_DEFECT, "out": str(out)}))
            return tjr.compare.STATUS_EXIT[tjr.compare.STATUS_SETTING_DEFECT]
    with edition_7():
        return tjr.main(argv)


if __name__ == "__main__":
    sys.exit(main())
