"""Run the original runner judges (``run_S8C.py judge`` / ``run_S6C.py judge``) of one bundle's
L2b / L1-R rows with the TA worktree's code (rules draft r14 [정의 A-10], 3.4 J-2c, 3.5).

Copy of the R3c helper ``judge_f9bc3c7/chrono_path1/runner_judges.py`` with one change: the
runner scripts and the consistency reference come from ``<tool root>`` (the TA worktree) while
the process runs in ``<data root>`` (the main checkout, where the row folders are), so a
repository-relative row ``dir`` keeps its meaning. Output names are those of the R3c helper.

Usage: python -I -B runner_judges_ta.py <python.exe> <tool root> <data root> <judge_<B>.json>
           <prefix> <out dir>
Exit codes: 0 every runner judge exited 0, 1 one did not (or no L2b / L1-R row), 2 input missing.
"""

import json
import subprocess
import sys
from pathlib import Path

CONSISTENCY_REF = Path("06_analysis/02_control/r8_10hz/d1/bundle_c_consistency_ref.json")
"""The ``--consistency-ref`` of the L1-R runner judge (as in the R3c helper)."""


def command(python: str, tool_root: Path, engine: str, folder: Path, out: Path) -> list[str]:
    if engine == "L2b":
        return [python, "-I", "-B", "-X", "utf8", str(tool_root / "04_scripts/02_chrono/run_S8C.py"),
                "judge", "--batch", str(folder), "--out", str(out)]
    return [python, "-I", "-B", "-X", "utf8", str(tool_root / "04_scripts/02_chrono/run_S6C.py"),
            "judge", "--batch", str(folder), "--out", str(out),
            "--consistency-ref", str(tool_root / CONSISTENCY_REF)]


def main() -> int:
    if len(sys.argv) != 7:
        print(__doc__)
        return 2
    python, tool_root, data_root, judge_path, prefix, out_dir = sys.argv[1:7]
    tool_root, data_root, out_dir = Path(tool_root), Path(data_root), Path(out_dir)
    if not Path(judge_path).is_file():
        print(f"missing: {judge_path}")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = json.loads(Path(judge_path).read_text(encoding="utf-8"))
    codes = {}
    for row in doc["rows"]:
        engine = row.get("engine")
        if engine not in ("L2b", "L1R"):
            continue
        suffix = "verify_S8C" if engine == "L2b" else "verify_S6C"
        out = (out_dir / f"{prefix}_{row['case']}.{suffix}.json").resolve()
        folder = Path(row["dir"]).parent
        argv = command(python, tool_root, engine, folder, out)
        done = subprocess.run(argv, cwd=data_root, capture_output=True, text=True,  # noqa: S603
                              encoding="utf-8", errors="replace", check=False)
        (out_dir / f"{prefix}_{row['case']}.stdout.txt").write_text(
            done.stdout + done.stderr, encoding="utf-8", newline="\n")
        codes[row["case"]] = done.returncode
        print(f"{row['case']} exit {done.returncode}", flush=True)
    (out_dir / f"exit_codes_{prefix}.json").write_text(json.dumps(codes, indent=1) + "\n",
                                                       encoding="utf-8", newline="\n")
    return 0 if codes and all(code == 0 for code in codes.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
