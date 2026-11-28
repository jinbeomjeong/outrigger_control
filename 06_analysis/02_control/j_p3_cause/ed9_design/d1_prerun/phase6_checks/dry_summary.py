"""Identity summary of the r79 l1ref dry run and the judge reports (status and reasons only; no
line value).

argv: <step root> <out json> [<judge report> ...]
"""
import json
import sys
from pathlib import Path

root, out = Path(sys.argv[1]), Path(sys.argv[2])
done = json.loads((root / "l1ref.done").read_text(encoding="utf-8-sig"))
codes = done["codes"]
folder = Path(done["folder"])
runs = []
for run in codes["runs"]:
    document = json.loads((folder / f"{run['label']}.json").read_text(encoding="utf-8"))
    lines = document["results"]
    sidecar = folder / f"{run['label']}.d1_switch.json"
    runs.append({
        "label": run["label"], "setting": run["setting"], "exit": run["exit"],
        "mask": run["mask"], "workers": run["workers"], "lines": len(lines),
        "error_lines": sum("error" in line for line in lines),
        "controller_tags": sorted({str(line.get("controller_tag")) for line in lines}),
        "d1_settings": sorted({json.dumps(line.get("d1_settings")) for line in lines}),
        "sidecar": json.loads(sidecar.read_text(encoding="utf-8")) if sidecar.exists() else None,
        "meta_git_head": document["meta"].get("git_head"),
        "t4h_files": len(list((folder / f"{run['label']}_t4h").glob("*.npz")))})
reports = []
for name in sys.argv[3:]:
    report = json.loads(Path(name).read_text(encoding="utf-8"))
    basis = report.get("status_basis") or {}
    reports.append({"report": Path(name).name, "status": report.get("status"),
                    "command": report.get("command"),
                    "setting_defects": basis.get("setting_defects", report.get("setting_defects")),
                    "not_judgeable": basis.get("not_judgeable"),
                    "failures_count": len(basis.get("failures") or []),
                    "run_commit": report.get("run_commit"),
                    "design_reading": report.get("design_reading"),
                    "judge_head": (report.get("judge_code") or report.get("code_identity")
                                   or {}).get("head")})
summary = {"step": done["step"], "exit_code": done["exit_code"], "commit": done["commit"],
           "identity_start": codes["identity_start"], "identity_end": codes["identity_end"],
           "batch": codes["batch"], "d1_median": codes["d1_median"], "runs": runs,
           "judges": reports}
out.write_text(json.dumps(summary, indent=1), encoding="utf-8")
for run in runs:
    print(run["label"], "exit", run["exit"], "lines", run["lines"], "errors", run["error_lines"],
          run["controller_tags"], run["d1_settings"], run["sidecar"], "t4h", run["t4h_files"])
for report in reports:
    print(report["report"], report["status"], report["setting_defects"], report["not_judgeable"],
          "failures", report["failures_count"], "head", report["judge_head"])
