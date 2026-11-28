"""Dry check of the edition 9 l1ref inputs at a worktree (no run): the key files read and
checked as ``r79_L3L4_final.cmd_run`` does, and the R79_D1_BATCH check of the screen.

argv: <worktree> <keys file> [<keys file> ...]; env R79_D1_BATCH / R79_V5_SETTING set.
"""
import sys
from pathlib import Path

worktree = Path(sys.argv[1])
for sub in ("04_scripts/03_control/s8", "04_scripts/04_hydraulic/coupled", "03_src"):
    sys.path.insert(0, str(worktree / sub))
import r79_L3L4_final as final  # noqa: E402

print("batch", final.screen.d1_median_batch(), "screen", Path(final.screen.__file__).parent)
for name in sys.argv[2:]:
    keys = final.read_keys_file(Path(name))
    problems = final.keys_file_problems(keys, ["L1"])
    print(Path(name).name, "keys", len(keys), "problems", len(problems))
