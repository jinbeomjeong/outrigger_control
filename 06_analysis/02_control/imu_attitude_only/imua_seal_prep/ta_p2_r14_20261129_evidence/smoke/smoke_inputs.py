"""Smoke inputs for code-check / t45 gate on the local TA0' worktree: allowed list (R2..HEAD 03_src / 02_params) and a
t45_provenance-like file from git (run_S8C / t45 commit lists, HEAD blobs). Not the sealed files (main makes those)."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

R2 = "b9f5707d7f3f7a26230b25f4edbc1fec587ca612"
GATED = ("04_scripts/04_hydraulic/coupled/chrono_t45_replay.py", "03_src/outrigger_sim/control/contact_replay.py")


def git(wt, *a):
    return subprocess.run(["git", "-C", str(wt), *a], capture_output=True, text=True, check=True).stdout


def main():
    wt, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    src = sorted(git(wt, "diff", "--name-only", R2, "HEAD", "--", "03_src", "02_params").split())
    (out / "allowed.txt").write_bytes("".join(p + "\n" for p in src).encode("utf-8"))
    prov = {"form": "t45_provenance/1 (smoke, not sealed)",
            "t45_blobs": {f: git(wt, "rev-parse", f"HEAD:{f}").strip() for f in GATED},
            "t45_commits": git(wt, "log", "--format=%H", "f46b5ab..HEAD", "--", *GATED).split(),
            "run_S8C_commits": git(wt, "log", "--format=%H", f"{R2}..HEAD", "--",
                                   "04_scripts/02_chrono/run_S8C.py").split()}
    (out / "prov.json").write_text(json.dumps(prov, indent=1), encoding="utf-8")
    for n in ("allowed.txt", "prov.json"):
        print(n, hashlib.sha256((out / n).read_bytes()).hexdigest())
    print("n_src", len(src), "t45_commits", len(prov["t45_commits"]), "run_S8C_commits", prov["run_S8C_commits"])


if __name__ == "__main__":
    main()
