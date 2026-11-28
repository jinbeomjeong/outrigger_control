"""Summarise a v5paper_imua_chrono_rows check JSON (tags built per batch)."""
import collections
import json
import sys

doc = json.loads(open(sys.argv[1], encoding="utf-8").read())
b = doc["build_checks"]
for name in ("V5-IMUA-C5", "V5-IMUA-IC", "V5-RESUME-K1-C5"):
    c = collections.Counter((x["engine"], x.get("built_tag"), x["ok"], bool(x.get("imu_setting"))) for x in b[name])
    print(name, len(b[name]), dict(c))
    dry = collections.Counter(str(x.get("run_s8c_dry_run")) for x in b[name] if x["engine"] == "L2b_NSC")
    print("   s8c dry", dict(dry))
print("threads_fixed", b["threads_fixed"], "errors", b["errors"])
rc = doc["row_checks"]
print("option diffs", collections.Counter((x["batch"], tuple(x["option_diff_vs_436_8"])) for x in rc["rows"]))
print("ic_rule", rc["ic_rule"])
