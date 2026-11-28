"""Summarise a worktree_tests JSON report: skipped cases with reasons, warnings by category."""
import json
import sys

doc = json.loads(open(sys.argv[1], encoding="utf-8").read())
print("tests", doc["tests"])
for c in doc["cases"]:
    print("CASE", c.get("outcome") or c.get("status"), c.get("nodeid") or c.get("name"), "|",
          (c.get("message") or c.get("reason") or "")[:160])
for f in doc["findings"]:
    if f.get("severity") in ("warning", "error"):
        print("FIND", f.get("severity"), f.get("category"), str(f.get("location") or f.get("file") or "")[:90], "|",
              str(f.get("detail") or f.get("message") or "")[:160])
print("worktree_status", {k: doc.get("worktree_status", {}).get(k) for k in ("before", "after", "new_count")})
print("pytest cmd tail", doc["pytest"]["command"][-6:])
