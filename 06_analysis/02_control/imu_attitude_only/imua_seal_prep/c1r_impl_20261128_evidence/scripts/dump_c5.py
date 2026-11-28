"""Dump the 436.8 V5-RESUME-K1-C5 rows (full dicts) of a checkout (no simulation)."""
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
out = Path(sys.argv[2])
sys.path.insert(0, str(root / "04_scripts" / "02_chrono"))
import s9_batch as sb  # noqa: E402

b = sb.batches()
rows = b["V5-RESUME-K1-C5"]
out.write_text(json.dumps(rows, indent=1, default=str), "utf-8")
for r in rows:
    tail = r["argv"][r["argv"].index(next(t for t in r["argv"] if t.endswith((".py",)))) + 1:]
    print(r["case"], r["r4368"]["engine"], r.get("controller"), r.get("v5_setting"), "s8c" if r.get("s8c") else "",
          r.get("s8c_case_id", ""), r.get("start_env"))
    print("   ", " ".join(tail))
print("keys", sorted({k for r in rows for k in r}))
