"""The r79 dry-run inputs of the edition 9 l1ref step: one key of each L1 key file (the first,
a job definition only) and a runs file of the four L1 runs, 1 worker each on its own core.

argv: <out folder> <l1_keys_12b.txt> <l1_keys_d3c6c57e.json>
"""
import json
import sys
from pathlib import Path

out = Path(sys.argv[1])
keys_12b, keys_12a = Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
first_12b = next(line.strip() for line in keys_12b.read_text(encoding="utf-8").splitlines()
                 if line.strip())
first_12a = str(json.loads(keys_12a.read_text(encoding="utf-8"))["results"][0]["key"])
(out / "one_key_12b.txt").write_text(first_12b + "\n", encoding="utf-8")
(out / "one_key_12a.txt").write_text(first_12a + "\n", encoding="utf-8")
runs = [{"label": label, "setting": setting, "levels": "L1", "mask": mask, "workers": 1,
         "keys_file": str(out / keys)}
        for label, setting, keys, mask in (
            ("L1_VBN0", "VBN0", "one_key_12b.txt", "0x0100"),
            ("L1_VBN", "VBN", "one_key_12b.txt", "0x0200"),
            ("L1a_VBN0", "VBN0", "one_key_12a.txt", "0x0400"),
            ("L1a_VBN", "VBN", "one_key_12a.txt", "0x0800"))]
(out / "runs_l1ref_dry.json").write_text(json.dumps(runs, indent=1), encoding="utf-8")
print("runs", len(runs), "keys files 2")
