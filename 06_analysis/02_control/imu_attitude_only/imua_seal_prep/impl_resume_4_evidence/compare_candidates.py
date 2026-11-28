"""The block cells of two expected-imu_sensor candidates: [A-2] JSON value equality and
canonical text equality per cell, plus each file's checkout record.

Usage: compare_candidates.py <worktree> <old candidate> <new candidate>
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "04_scripts" / "04_hydraulic" / "coupled"))

import imua_expected_sensor as expected  # noqa: E402

old = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
new = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
for cell in ("harness_c2", "harness_ind", "chrono_c2", "chrono_c2_status", "setting"):
    print(json.dumps({"cell": cell,
                      "json_value_equal": expected.json_values_equal(old[cell], new[cell]),
                      "canonical_text_equal": json.dumps(old[cell], sort_keys=True)
                      == json.dumps(new[cell], sort_keys=True)}))
print(json.dumps({"old_checkout": old["checkout"], "new_checkout": new["checkout"]}))
