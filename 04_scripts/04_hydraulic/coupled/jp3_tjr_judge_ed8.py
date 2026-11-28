"""436.9 edition 8 T-JR-12a (``jp3_remedy_spec_v8_rules.md`` 8 = edition 7 6.4): the edition 7
wrapper ``jp3_tjr_judge_ed7.py`` with the edition 8 bundle ``VBN`` (VBN against VBN0), the
edition 8 tags (``final_C4G2_P3X_LAS_K1_LSB_ED8`` / ``final_C4G2_LAS_K1_LSB_ED8``) and the run
commit C8 for the ``--step-done`` records.

Sub-commands, arguments, exit codes and outputs are those of ``jp3_tjr_judge_ed7.py``
(``dg3-judge --setting VBN | VBN0``, ``t12 --bundle VBN``, ``l1-hash-record --bundle VBN``); the
③ rev 7 identity (revision 7, edition 10902ffd) is unchanged in edition 8.

T8''' (``control_d1_settings.md`` 4, D-1c): inside :func:`edition_8` the J-P3 setting names of
edition 8 (``jp3_ed8_judge.ed8_jp3_settings``) hold for ``j_p3_inputs`` and for the name
``REV5_JUDGED_SETTINGS`` that ``jp3_tjr_judge`` imported from it, so ``t12 --bundle VBN`` checks
the J-P3 judged-line P4 evidence of the VBN lines (``jp3_tjr_judge._check_lines``).

Edition 9 (user decision 2026-11-29): ``--rule-set ed9`` (default ``ed8``) reads the r79 runs
of the edition 9 run commit (``jp3_ed8_judge.RULE_SETS["ed9"]``: the run commit C9'' for every
``--step-done``, the ``_CM`` tags, the r79 ``d1_settings`` record), and before anything is
judged checks the spec seal (``--design-reading`` for a placeholder spec) and every run file's
``las_t3_dg3`` sidecar ``<stem>.d1_switch.json`` (:data:`BATCH_OF_OPTION`: ``ed9_12a`` for the
Dg-3 runs, ``ed9_l1ref`` for the L1 references); a problem is a ``setting_defect`` report
(exit 2). The edition 8 reading is unchanged.

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root), e.g.
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_tjr_judge_ed8.py t12 --bundle VBN
      --base <dg3_VBN0.json> --base-judge <..> --new <dg3_VBN.json> --new-judge <..>
      --base-judge-sha256 <..> --new-judge-sha256 <..> --new-t4h <VBN_t4h> --base-t4h <..>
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

import jp3_ed8_judge as ed8  # noqa: E402
import jp3_tjr_judge_ed7 as tjr7  # noqa: E402

ED8_BUNDLE = "VBN"
ED8_BASE = "VBN0"


@contextlib.contextmanager
def _tjr_judged_settings() -> Iterator[None]:
    """``jp3_tjr_judge.REV5_JUDGED_SETTINGS`` (its own binding of the ``j_p3_inputs`` tuple,
    made at import) set to the tuple ``j_p3_inputs`` holds now; the old binding is restored."""
    import j_p3_inputs

    saved = tjr7.tjr.REV5_JUDGED_SETTINGS
    try:
        tjr7.tjr.REV5_JUDGED_SETTINGS = j_p3_inputs.REV5_JUDGED_SETTINGS
        yield
    finally:
        tjr7.tjr.REV5_JUDGED_SETTINGS = saved


@contextlib.contextmanager
def edition_8(rule_set: ed8.RuleSet | None = None) -> Iterator[None]:
    """The edition 8 names inside the edition 7 wrapper (restored afterwards): bundle, base,
    run commit, tags and the J-P3 setting names; ``rule_set`` (default the edition 8 reading)
    gives the run commit and the tags (``ed9``: C9'' and ``_CM``, the r79 ``d1_settings``)."""
    import jp3_ed7_judge as ed7

    rule_set = rule_set or ed8.RULE_SETS[ed8.DEFAULT_RULE_SET]
    saved = (tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT)
    tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT = ED8_BUNDLE, ED8_BASE, rule_set.run_commit
    try:
        with ed8.ed8_identity(rule_set), ed8.ed8_jp3_settings(), _tjr_judged_settings():
            yield
    finally:
        tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT = saved


BATCH_OF_OPTION = {"--dg3": "ed9_12a", "--base": "ed9_12a", "--new": "ed9_12a",
                   "--l1-reference": "ed9_l1ref", "--vbj-l1": "ed9_l1ref",
                   "--vbl-l1": "ed9_l1ref", "--vbj0-l1": "ed9_l1ref", "--vbl0-l1": "ed9_l1ref"}
"""Edition 9: the r79 run file options and the batch each run must name (the Dg-3 runs of
T-JR-12a, the L1a references; ``las_t3_dg3`` sidecar ``<stem>.d1_switch.json``)."""


@contextlib.contextmanager
def marked_reports(markers: dict) -> Iterator[None]:
    """Audit ``audit_c9c`` M-5: every report the edition 7 wrapper's ``_run`` makes gets the
    reading marks (``jp3_ed8_judge.reading_markers``); nothing changes without marks. The
    wrapper's own step-record stop report and a tool error report carry none."""
    if not markers:
        yield
        return
    original = tjr7.edition_7

    @contextlib.contextmanager
    def edition_7_marked() -> Iterator[None]:
        with original():
            run = tjr7.tjr._run

            def marked(args):
                report, problems, files = run(args)
                report.update(markers)
                return report, problems, files

            tjr7.tjr._run = marked
            try:
                yield
            finally:
                tjr7.tjr._run = run

    tjr7.edition_7 = edition_7_marked
    try:
        yield
    finally:
        tjr7.edition_7 = original


def _stop_before_judging(argv: list[str], problems: list[str], markers: dict) -> int:
    """A ``setting_defect`` report (the edition 7 wrapper's step-record form) and its exit;
    nothing is judged."""
    import jp3_ed7_judge as ed7

    status = tjr7.tjr.compare.STATUS_SETTING_DEFECT
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else None
    if out is not None and not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("x", encoding="utf-8") as handle:
            json.dump({"status": status, "setting_defects": problems,
                       "command": argv[0] if argv else None,
                       "code_identity": ed7.code_identity(), **markers}, handle, indent=1)
        print(json.dumps({"status": status, "out": str(out)}))
    return tjr7.tjr.compare.STATUS_EXIT[status]


def main(argv: list[str] | None = None) -> int:
    """``--rule-set ed8 | ed9`` and ``--design-reading`` (edition 9, user decision
    2026-11-29) are read here; the rest goes to the edition 7 wrapper. ``ed9``: the spec seal
    and the r79 batch sidecars are checked first (a problem stops before any judging)."""
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        argv, name, is_design = ed8.split_reading_options(argv)
    except SystemExit as exc:
        return int(exc.code or 0)
    rule_set = ed8.RULE_SETS[name]
    markers = ed8.reading_markers(rule_set, is_design)
    problems = ed8.r79_reading_problems(argv, rule_set, is_design, BATCH_OF_OPTION)
    if problems:
        return _stop_before_judging(argv, problems, markers)
    with edition_8(rule_set), marked_reports(markers):
        return tjr7.main(argv)


if __name__ == "__main__":
    sys.exit(main())
