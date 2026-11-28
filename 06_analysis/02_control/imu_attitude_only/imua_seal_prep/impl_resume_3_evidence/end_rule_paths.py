"""Harness path of every D-1 row (by family) and the U-6 cases with a READY hold override.

Read only; prints JSON. Usage: end_rule_paths.py <worktree>
"""

import json
import sys
from collections import Counter
from pathlib import Path

WORKTREE = Path(sys.argv[1])
for sub in ("04_scripts/04_hydraulic/coupled", "04_scripts/03_control/s9", "03_src"):
    sys.path.insert(0, str(WORKTREE / sub))

import d1_rows  # noqa: E402

rows = d1_rows.all_rows()
paths = Counter((row.group, row.path) for row in rows)
print(json.dumps({"d1_rows": len(rows),
                  "family_paths": {f"{g}|{p}": n for (g, p), n in sorted(paths.items())}}))

import b5_baseline_compare as b5  # noqa: E402
import v5_rerun  # noqa: E402

cases = []
for relative, pad in (("06_analysis/02_control/s9/rev84/fin2_b5_wide_official.json", "B"),
                      ("06_analysis/02_control/s9/rev84/fin_b5_main.json", None)):
    cases += v5_rerun.ids_from(WORKTREE / relative, pad)
specs = {case: b5.case_spec(case) for case in cases}
print(json.dumps({"u6_cases": len(cases),
                  "harness": dict(Counter(spec["harness"] for spec in specs.values())),
                  "hold_s": {case: spec["hold_s"] for case, spec in specs.items()
                             if "hold_s" in spec}}))
