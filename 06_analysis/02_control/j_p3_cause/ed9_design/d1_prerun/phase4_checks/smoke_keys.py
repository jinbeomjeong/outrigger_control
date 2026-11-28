"""Identity keys of the r79 smoke outputs (tag, d1_settings, error, hash equality; no values)."""
import json
import sys
from pathlib import Path

folder = Path(sys.argv[1])
rows = {}
for name in ("on_VBN", "off_VBN"):
    document = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
    row = document["results"][0]
    rows[name] = row
    sidecar = folder / f"{name}.d1_switch.json"
    print(name, "error" in row, row.get("controller_tag"), row.get("d1_settings"),
          "sidecar", json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.exists() else None,
          "has_hash", isinstance(row.get("commands_sha256"), str), "t4h", bool(row.get("t4h_file")))
print("same commands", rows["on_VBN"].get("commands_sha256") == rows["off_VBN"].get("commands_sha256"))
