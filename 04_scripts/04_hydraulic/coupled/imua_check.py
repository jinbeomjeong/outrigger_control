"""Confirmation runs of the v5 A-type IMU gains on the reduced harness (100 runs, not run here).

v5 paper rerun (user decision 2026-11-22, project memory ``paper-v5-imu-inclinometer``): before
the A-type revision is sealed, the gain preset ``v5_A`` (Kp 0.10 s^-1, Ki 0.004 s^-2, K_g 0.08
s^-1, inclinometer Bessel 1 Hz / 20 ms / 0.01 deg, probe attitude cue off, no B1', D1'
``explained``) runs on 50 keys against an R0 pair of the same commit:

* keys: the U-9 targeted jobs (``run_v5.u9_targeted_jobs``: 14 (case, eps) x V0, VB eta_v 0.85,
  VB eta_v 0.80 = 42) and ``run_v5.REQUIRED_STEADY_FOUR`` x VB at eps 0 (8) = 50;
* arms: ``R0`` (the full IMU, the current controller) and ``A-v5`` (``imu_a_harness`` with
  ``inclinometer`` / ``v5_A``) = 100 runs, every run ``run_v5.run_one`` in its own spawned worker.

Outputs (``--out-dir``, default :data:`DEFAULT_OUT_DIR`; nothing is overwritten):
``imua_check_keys.json`` (the 50 jobs, ``freeze``) and ``imua_check_keys.sha256``;
``imua_check_<arm>.jsonl`` (one ``run_v5`` line per run, plus ``imu_arm``);
``imua_check.run.json`` (git HEAD / is_clean, key-file sha256, arms, sources sha256, start / end;
a ``--resume`` start writes ``imua_check.resume<k>.run.json``); ``progress.json`` (``stage``,
``done``, ``total``, ``unit`` = run, ``started_at``, ``updated_at``; no result value).

The pass conditions G1 .. G6 belong to the control-expert specification of these runs (its
section 3); they are not part of this runner.

Usage (repo root, dynamics-dev ``python.exe -I -B``, as the 436.8 harness runs):
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check.py freeze [--out-dir D]
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check.py list [--out-dir D]
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check.py run --workers N --mask 0x...
      [--out-dir D] [--resume]

Exit codes: 0 done; 1 a run ended with an error line; 2 input error (no or changed key file,
outputs already there without ``--resume``); 3 tool error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime
from multiprocessing import get_context
from pathlib import Path

for _name in ("MKL_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
os.environ.setdefault("MKL_THREADING_LAYER", "TBB")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import imu_a_harness  # noqa: E402

DEFAULT_OUT_DIR = ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5" / "imua_check"
KEYS_FILE = "imua_check_keys.json"
KEYS_SUMS = "imua_check_keys.sha256"
RUN_RECORD = "imua_check.run.json"
PROGRESS_FILE = "progress.json"
EXPECTED_KEYS = 50
ARMS: dict[str, imu_a_harness.ImuSetting] = {
    "R0": imu_a_harness.ImuSetting(),
    "A-v5": imu_a_harness.ImuSetting("inclinometer", "v5_A"),
}
"""Arm name -> IMU setting (R0 = the full IMU of the same commit)."""
ARM_KEY = "imu_arm"
SOURCES = (
    HERE / "imu_a_harness.py",
    HERE / "run_v5.py",
    HERE / "verdict_runs.py",
    ROOT / "03_src" / "outrigger_sim" / "control" / "c2.py",
    ROOT / "03_src" / "outrigger_sim" / "control" / "imu_outputs.py",
    ROOT / "03_src" / "outrigger_sim" / "sensors" / "attitude_only.py",
    ROOT / "03_src" / "outrigger_sim" / "hydraulics" / "v5_options.py",
)


def check_jobs() -> list[dict]:
    """The 50 jobs: U-9 targeted (42) and the required steady rows x VB at eps 0 (8)."""
    import run_v5

    jobs = run_v5.u9_targeted_jobs()
    jobs += [
        {**run_v5._phase_jobs(case)[0], "setting": "VB"} for case in run_v5.REQUIRED_STEADY_FOUR
    ]
    if len(jobs) != EXPECTED_KEYS:
        raise RuntimeError(f"{len(jobs)} jobs, {EXPECTED_KEYS} expected")
    return jobs


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _write_atomic(path: Path, text: str) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def freeze(out_dir: Path) -> dict:
    """Write the key file and its sha256 (refused when either exists)."""
    keys_path, sums_path = out_dir / KEYS_FILE, out_dir / KEYS_SUMS
    if keys_path.exists() or sums_path.exists():
        raise FileExistsError(f"{keys_path.name} / {sums_path.name} already in {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    jobs = check_jobs()
    keys_path.write_text(json.dumps({"jobs": jobs}, indent=1) + "\n", encoding="utf-8")
    digest = _sha256(keys_path)
    sums_path.write_text(f"{digest}  {KEYS_FILE}\n", encoding="utf-8")
    return {"keys": len(jobs), "sha256": digest, "path": str(keys_path)}


def frozen_jobs(out_dir: Path) -> tuple[list[dict], str]:
    """The jobs of the key file, checked against its sha256 file and the current job list.

    Raises:
        ValueError: No key file, another sha256, or jobs that differ from :func:`check_jobs`.
    """
    import run_v5

    keys_path, sums_path = out_dir / KEYS_FILE, out_dir / KEYS_SUMS
    if not keys_path.is_file() or not sums_path.is_file():
        raise ValueError(f"no frozen key list in {out_dir} (run 'freeze' first)")
    digest = _sha256(keys_path)
    recorded = sums_path.read_text(encoding="utf-8").split()[0]
    if digest != recorded:
        raise ValueError(f"{KEYS_FILE} sha256 {digest} != {KEYS_SUMS} {recorded}")
    jobs = json.loads(keys_path.read_text(encoding="utf-8"))["jobs"]
    if sorted(map(run_v5.job_key, jobs)) != sorted(map(run_v5.job_key, check_jobs())):
        raise ValueError(f"{KEYS_FILE} differs from the current job list")
    return jobs, digest


def arm_jobs(jobs: list[dict]) -> list[dict]:
    return [{**job, ARM_KEY: arm} for arm in ARMS for job in jobs]


def result_path(out_dir: Path, arm: str) -> Path:
    return out_dir / f"imua_check_{arm}.jsonl"


def run_arm_job(job: dict) -> dict:
    """Worker (one spawned process per job): export the arm's IMU setting, then
    ``run_v5.run_one`` (which installs it before the harness builds its controller)."""
    job = dict(job)
    arm = job.pop(ARM_KEY)
    setting = ARMS[arm]
    imu_a_harness.set_environment(setting.model, setting.gains)
    import run_v5

    line = run_v5.run_one(job)
    line[ARM_KEY] = arm
    return line


def _git_identity() -> dict:
    try:
        head = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain"],
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        return {"head": None, "is_clean": None, "git_error": repr(exc)}
    if not head:
        return {"head": None, "is_clean": None, "git_error": "empty HEAD"}
    return {"head": head, "is_clean": status.strip() == "", "dirty_paths": status.splitlines()[:50]}


def _record_path(out_dir: Path) -> Path:
    path, k = out_dir / RUN_RECORD, 1
    while path.exists():
        path = out_dir / RUN_RECORD.replace(".run.json", f".resume{k}.run.json")
        k += 1
    return path


def _done_keys(out_dir: Path) -> set[tuple[str, str]]:
    import run_v5

    done = set()
    for arm in ARMS:
        path = result_path(out_dir, arm)
        if path.exists():
            for text in path.read_text(encoding="utf-8").splitlines():
                if text.strip():
                    line = json.loads(text)
                    if "error" not in line:
                        done.add((arm, run_v5.job_key(line["job"])))
    return done


def run(out_dir: Path, workers: int, mask: str | None, resume: bool) -> int:
    import run_v5

    jobs, digest = frozen_jobs(out_dir)
    existing = [
        result_path(out_dir, arm).name for arm in ARMS if result_path(out_dir, arm).exists()
    ]
    if existing and not resume:
        raise FileExistsError(f"results already there (use --resume): {existing}")
    done = _done_keys(out_dir)
    todo = [
        job
        for job in arm_jobs(jobs)
        if (job[ARM_KEY], run_v5.job_key({k: v for k, v in job.items() if k != ARM_KEY}))
        not in done
    ]
    mask_value = None if mask is None else int(mask, 16)
    for job in todo:
        job["mask"] = mask_value
    record_path = _record_path(out_dir)
    record = {
        "script": "04_scripts/04_hydraulic/coupled/imua_check.py",
        "started_at": _now(),
        "argv": sys.argv,
        "interpreter": sys.executable,
        "git": _git_identity(),
        "keys_file": {"path": str(out_dir / KEYS_FILE), "sha256": digest, "n_keys": len(jobs)},
        "arms": {arm: setting.to_meta() for arm, setting in ARMS.items()},
        "sources_sha256": {
            str(p.relative_to(ROOT)).replace("\\", "/"): _sha256(p) for p in SOURCES
        },
        "workers": workers,
        "mask": mask,
        "env": {
            name: os.environ.get(name)
            for name in (
                "MKL_NUM_THREADS",
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "NUMBA_NUM_THREADS",
                "MKL_THREADING_LAYER",
            )
        },
        "n_runs": 2 * len(jobs),
        "n_done_before": len(done),
        "n_to_run": len(todo),
    }
    _write_atomic(record_path, json.dumps(record, indent=1))
    errors = _run_pool(out_dir, todo, workers)
    record.update(ended_at=_now(), n_errors_this_start=errors)
    _write_atomic(record_path, json.dumps(record, indent=1))
    print(
        json.dumps(
            {
                "status": "error_lines" if errors else "done",
                "runs": len(todo),
                "errors": errors,
                "out_dir": str(out_dir),
            }
        )
    )
    return 1 if errors else 0


def _run_pool(out_dir: Path, todo: list[dict], workers: int) -> int:
    import run_v5

    progress = {
        "stage": "run",
        "done": 0,
        "total": len(todo),
        "unit": "run",
        "started_at": _now(),
        "updated_at": _now(),
    }
    _write_atomic(out_dir / PROGRESS_FILE, json.dumps(progress))
    if not todo:
        return 0
    errors = 0
    handles = {}
    try:
        with get_context("spawn").Pool(max(1, min(workers, len(todo))), maxtasksperchild=1) as pool:
            for line in pool.imap_unordered(run_arm_job, todo):
                for key in run_v5.RUNTIME_JOB_KEYS:
                    line["job"].pop(key, None)
                arm = line[ARM_KEY]
                if arm not in handles:
                    handles[arm] = result_path(out_dir, arm).open("a", encoding="utf-8")
                handles[arm].write(
                    json.dumps(line, default=lambda v: v.item() if hasattr(v, "item") else str(v))
                    + "\n"
                )
                handles[arm].flush()
                errors += "error" in line
                progress.update(done=progress["done"] + 1, updated_at=_now())
                _write_atomic(out_dir / PROGRESS_FILE, json.dumps(progress))
                print(
                    f"[{progress['done']}/{len(todo)}] {arm} {line['job']}: "
                    f"{line.get('error', '')[:120] or line.get('final_phase')}",
                    flush=True,
                )
    finally:
        for handle in handles.values():
            handle.close()
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("freeze", "list", "run"):
        command = sub.add_parser(name)
        command.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
        if name == "run":
            command.add_argument("--workers", type=int, default=6)
            command.add_argument("--mask", default=None, help="hex affinity mask per worker")
            command.add_argument("--resume", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "freeze":
            print(json.dumps({"status": "frozen", **freeze(args.out_dir)}))
            return 0
        if args.command == "list":
            jobs = check_jobs()
            for job in arm_jobs(jobs):
                print(json.dumps(job, sort_keys=True))
            print(f"{len(jobs)} keys x {len(ARMS)} arms = {len(jobs) * len(ARMS)} runs")
            return 0
        return run(args.out_dir, args.workers, args.mask, args.resume)
    except (ValueError, FileExistsError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"input error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # a tool error must not read as 'a run failed' (exit 1)
        print(f"tool error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
