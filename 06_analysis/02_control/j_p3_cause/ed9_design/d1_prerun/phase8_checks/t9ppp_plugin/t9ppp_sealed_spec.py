"""pytest plugin: run the ed9 judge tests in the T9''' state without editing a code file.

T9''' changes one thing against T9'': the module constant
``jp3_ed8_judge.ED9_SPEC_SHA256`` becomes the sealed spec sha (64 lowercase hex digits).
``RULE_SETS["ed9"]`` is built from that constant at import, so this plugin sets both after
collection (every test module and the judge are imported then) and before the first test.
No other value is derived from the constant (grep of ``04_scripts``, 2026-11-29).

Usage (``PYTHONPATH`` = this folder)::

    python -m pytest -p t9ppp_sealed_spec <test files> --junitxml <out>

Environment: ``T9PPP_RECORD`` = path of the JSON record this plugin writes (refuses to
overwrite). The sealed sha is a stand-in (sha256 of a fixed text), not the real seal.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from dataclasses import replace
from pathlib import Path

STAND_IN_TEXT = "T9''' imitation, audit B2-1, 2026-11-29"
STAND_IN_SPEC_SHA256 = hashlib.sha256(STAND_IN_TEXT.encode("utf-8")).hexdigest()
PLACEHOLDER = "<ED9_SPEC_SHA256>"

_record: dict = {"stand_in_text": STAND_IN_TEXT, "stand_in_spec_sha256": STAND_IN_SPEC_SHA256}


def pytest_collection_finish(session) -> None:
    judge = sys.modules.get("jp3_ed8_judge")
    if judge is None:
        raise RuntimeError("jp3_ed8_judge was not imported by the collected tests")
    before = (judge.ED9_SPEC_SHA256, judge.RULE_SETS["ed9"].spec_sha256)
    if before != (PLACEHOLDER, PLACEHOLDER):
        raise RuntimeError(f"not the T9'' state: {before}")
    judge.ED9_SPEC_SHA256 = STAND_IN_SPEC_SHA256
    judge.RULE_SETS["ed9"] = replace(judge.RULE_SETS["ed9"], spec_sha256=STAND_IN_SPEC_SHA256)
    after = (judge.ED9_SPEC_SHA256, judge.RULE_SETS["ed9"].spec_sha256)
    if not re.fullmatch(r"[0-9a-f]{64}", after[0]) or after[0] != after[1]:
        raise RuntimeError(f"patch failed: {after}")
    _record.update(judge_file=judge.__file__, before=list(before), after=list(after),
                   collected=len(session.items))


def pytest_sessionfinish(session, exitstatus) -> None:
    target = os.environ.get("T9PPP_RECORD")
    if not target:
        return
    reporter = session.config.pluginmanager.get_plugin("terminalreporter")
    counts = {}
    if reporter is not None:
        for key in ("passed", "failed", "error", "skipped", "xfailed", "xpassed"):
            counts[key] = len(reporter.stats.get(key, []))
    _record.update(exitstatus=int(exitstatus), counts=counts)
    with Path(target).open("x", encoding="utf-8") as handle:
        json.dump(_record, handle, indent=1)
