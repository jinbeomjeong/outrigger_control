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

Usage (dynamics-dev ``python.exe -I -B``, the judge worktree root), e.g.
  python -I -B 04_scripts/04_hydraulic/coupled/jp3_tjr_judge_ed8.py t12 --bundle VBN
      --base <dg3_VBN0.json> --base-judge <..> --new <dg3_VBN.json> --new-judge <..>
      --base-judge-sha256 <..> --new-judge-sha256 <..> --new-t4h <VBN_t4h> --base-t4h <..>
      --step-done <dg3.done> --out <report.json>
"""
from __future__ import annotations

import contextlib
import sys
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import jp3_ed8_gate_judge as gate  # noqa: E402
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
def edition_8() -> Iterator[None]:
    """The edition 8 names inside the edition 7 wrapper (restored afterwards): bundle, base,
    run commit, tags and the J-P3 setting names."""
    import jp3_ed7_judge as ed7

    saved = (tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT)
    tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT = ED8_BUNDLE, ED8_BASE, gate.RUN_COMMIT
    try:
        with ed8.ed8_identity(), ed8.ed8_jp3_settings(), _tjr_judged_settings():
            yield
    finally:
        tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT = saved


def main(argv: list[str] | None = None) -> int:
    with edition_8():
        return tjr7.main(argv)


if __name__ == "__main__":
    sys.exit(main())
