"""Supplement to worktree_tests: the three test_s9_final checks that stay skipped there because s9_batch resolves
the former runs from its own checkout root (module global ROOT and the ``root=ROOT`` defaults), not from the test
file. Worktree code (s9_batch, run_S9, run_S6C, run_S8C of --worktree), former runs of --data-root (main checkout).

Same assertions as 05_tests/unit/test_s9_final.py:
  test_source_args_check_on_the_former_runs, test_final_r_s6_rows_match_their_former_batch (first part),
  test_final_rep_x_check_sources.
Usage: python -I -B -X utf8 s9_final_sources.py <worktree> <data root> <out.json>
"""
import json
import sys
from pathlib import Path

wt, data, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(wt / "04_scripts" / "02_chrono"))
sys.path.insert(0, str(wt / "03_src"))
import s9_batch  # noqa: E402

assert Path(s9_batch.__file__).resolve().is_relative_to(wt.resolve()), s9_batch.__file__
SOIL = ("RV6", "FINAL1", "FINAL2", "FINAL3", "FINAL4", "FINAL5", "FINAL6")
b = s9_batch.batches()  # built with the worktree root, as in the test fixture
# data root for the source checks only
s9_batch.ROOT = data
s9_batch.s6c_source_check.__defaults__ = (data,)
s9_batch.v5_rigid_source_check.__defaults__ = (data,)
res = {"worktree": wt.as_posix(), "data_root": data.as_posix(), "s9_batch": Path(s9_batch.__file__).as_posix(),
       "tests": {}}
checked = 0
soil = {}
for name in SOIL:
    doc = s9_batch.check_sources(name, b[name])
    soil[name] = {"ok": doc["ok"], "statuses": [r["status"] for r in doc["rows"]],
                  "differs": [r for r in doc["rows"] if r["status"] == "differs"]}
    checked += sum(1 for r in doc["rows"] if r["status"] == "ok")
res["tests"]["test_source_args_check_on_the_former_runs"] = {
    "pass": all(v["ok"] for v in soil.values()) and checked > 0, "ok_rows": checked, "batches": soil}
s6 = [r for r in b["FINAL-R"] if r.get("s6c")]
src = data / s9_batch.FINAL_R_S6_SOURCE / "batch_meta.json"
doc = s9_batch.check_sources("FINAL-R", s6)
res["tests"]["test_final_r_s6_rows_match_their_former_batch"] = {
    "source_present": src.is_file(), "pass": src.is_file() and doc["ok"]
    and [r["status"] for r in doc["rows"]] == ["ok"] * 4, "statuses": [r["status"] for r in doc["rows"]]}
doc = s9_batch.check_sources("FINAL-REP-X", b["FINAL-REP-X"])
st = doc["rows"][0]["status"]
res["tests"]["test_final_rep_x_check_sources"] = {"status": st, "pass": doc["ok"] and st == "ok_expected_diff"}
out.write_text(json.dumps(res, indent=1, default=str) + "\n", "utf-8")
ok = all(v["pass"] for v in res["tests"].values())
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "batches"} for k, v in res["tests"].items()}, indent=1))
print(f"errors {0 if ok else 1}")
raise SystemExit(0 if ok else 1)
