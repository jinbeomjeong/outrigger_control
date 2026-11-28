"""Record-end check on A-type attitude records: t_end minus the first and the last READY entry.

Usage: end_rule_records.py <folder> [...]   (every ``*_imua/*.npz`` below each folder)
Prints one JSON line per record (times only).
"""

import json
import sys
from pathlib import Path

import numpy as np

for root in map(Path, sys.argv[1:]):
    for path in sorted(root.rglob("*_imua/*.npz")):
        with np.load(path, allow_pickle=False) as data:
            t, phase = data["t_s"], data["phase"].astype(str)
            meta = json.loads(str(data["meta_json"]))
        is_ready = phase == "ready"
        entries = np.flatnonzero(is_ready & ~np.concatenate(([False], is_ready[:-1])))
        first = None if not entries.size else float(t[entries[0]])
        last = None if not entries.size else float(t[entries[-1]])
        print(json.dumps({"record": f"{path.parent.name}/{path.name}",
                          "tag": meta.get("controller_tag"), "t_end_s": float(t[-1]),
                          "ready_entries": int(entries.size), "final_phase": phase[-1],
                          "t_end_minus_first_ready_s": None if first is None
                          else round(float(t[-1]) - first, 3),
                          "t_end_minus_last_ready_s": None if last is None
                          else round(float(t[-1]) - last, 3)}))
