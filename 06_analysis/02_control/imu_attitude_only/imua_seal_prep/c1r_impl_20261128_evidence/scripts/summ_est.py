"""Print est_s / --duration of the C-5 rows of a manifest JSON, sorted per engine."""
import json
import sys

doc = json.loads(open(sys.argv[1], encoding="utf-8").read())
rows = doc["batches"]["V5-IMUA-C5"]["rows"]
for eng in ("L2b_NSC", "SCM"):
    sel = [r for r in rows if r["engine"] == eng]
    def dur(r):
        t = r["argv_tail"]
        return float(t[t.index("--duration") + 1]) if "--duration" in t else None
    for r in sorted(sel, key=lambda r: (dur(r) or 0, r["est_s"], r["case"]))[:4]:
        print(eng, r["case"], "est_s", r["est_s"], "duration", dur(r), r["controller"])
print("est sums", {b: v["est_sum_s"] for b, v in doc["batches"].items()})
