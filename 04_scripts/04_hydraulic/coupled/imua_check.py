"""Confirmation runs of the v5 A-type IMU gains on the reduced harness (100 runs per set).

v5 paper rerun (user decision 2026-11-22, project memory ``paper-v5-imu-inclinometer``): an
A-type gain preset (inclinometer Bessel 1 Hz / 20 ms / 0.01 deg, probe attitude cue off, no B1',
D1' ``explained``) runs on 50 keys against an R0 pair of the same commit:

* keys: the U-9 targeted jobs (``run_v5.u9_targeted_jobs``: 14 (case, eps) x V0, VB eta_v 0.85,
  VB eta_v 0.80 = 42) and ``run_v5.REQUIRED_STEADY_FOUR`` x VB at eps 0 (8) = 50;
* sets (``--set``, :data:`SETS`):
  - ``check``: arms ``R0`` and ``A-v5`` (gains ``v5_A``), folder ``v5/imua_check/``, judge
    profile ``rev1`` (``imua_check_spec.md`` revision 1);
  - ``a2``: arms ``R0`` and ``A2`` (gains ``v5_A2``, ``imua_a2_spec.md``), folder
    ``v5/imua_check_a2/``, judge profile ``a2.r1`` (revision 2 + G4d of ``imua_a2_spec.md``
    addition 1) with the ``check`` folder as the pinned baseline (G0: the R0 hashes; G7), the
    same key file (its sha256 must equal the baseline's), and T4h records that also hold the
    attitude and the inclinometer readings (record only).
  Every run is ``run_v5.run_one`` in its own spawned worker.

Outputs (``--out-dir``, default the set's folder; nothing is overwritten or removed):
``freeze``: ``imua_check_keys.json`` (the 50 jobs) and ``imua_check_keys.sha256`` (kept when the
folder holds them already) and the frozen file of the set's profile (``rev1``
``imua_check_judge.sha256``, ``a2.r1`` ``imua_check_judge_a2.r1.sha256``: the judge sources, the
specifications and, for ``a2``, the baseline ``SHA256SUMS``; ``run`` reads only this file and
refuses to start when any of them changed);
``run``: ``imua_check_<arm>.jsonl`` (one ``run_v5`` line per run, plus ``imu_arm`` and
``imua_check_g5``, the G5 inputs of ``imua_check_judge.g5_inputs`` from the run's 10 Hz series),
``imua_check_<arm>_t4h/`` (the T4h records of the VB runs, ``run_v5`` convention; ``a2`` adds
``attitude_true_rad`` and ``attitude_filtered_deg`` at the controller periods and, for the A
arm, ``inclinometer_t_s`` / ``inclinometer_rad`` / ``attitude_true_at_inclinometer_rad``),
``imua_check.run.json`` (set, git HEAD / is_clean, key-file and judge sha256, arms, sources
sha256, start / end; a ``--resume`` start writes ``imua_check.resume<k>.run.json``),
``progress.json`` (``stage``, ``done``, ``total``, ``unit`` = run, ``started_at``, ``updated_at``;
no result value) and, once all 100 lines are there, ``SHA256SUMS`` (result, record, frozen and
T4h files; an existing one is kept and ``SHA256SUMS.<k>`` written).

The pass conditions are ``imua_check_judge.py``; this runner does not judge.

Usage (repo root, dynamics-dev ``python.exe -I -B``, as the 436.8 harness runs):
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check.py freeze [--set check|a2]
      [--out-dir D] --spec <main checkout>/06_analysis/02_control/imu_attitude_only/v5_gain/
      imua_check_spec.md [--spec <...>/imua_a2_spec.md] [--baseline <v5/imua_check>]
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check.py list [--set ...]
  python -I -B 04_scripts/04_hydraulic/coupled/imua_check.py run [--set ...] --workers N
      --mask 0x... [--out-dir D] [--resume]

Then the judgement (once, after the run): ``imua_check_judge.py --out-dir D`` with the set's
``--profile`` / ``--checked-arm`` / ``--gains`` (``a2``: ``--profile a2.r1 --checked-arm A2
--gains v5_A2``).

Exit codes: 0 done (all 100 lines, ``SHA256SUMS`` written); 1 a run ended with an error line or
lines are still missing; 2 input error (no or changed key file, judge sources / specifications /
baseline changed since ``freeze``, outputs already there without ``--resume``); 3 tool error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from dataclasses import dataclass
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
import imua_check_judge as check_judge  # noqa: E402

V5_DIR = ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5"
DEFAULT_OUT_DIR = V5_DIR / "imua_check"
KEYS_FILE = check_judge.KEYS_FILE
KEYS_SUMS = check_judge.KEYS_SUMS
JUDGE_SUMS = check_judge.JUDGE_SUMS
RUN_SUMS = check_judge.RUN_SUMS
RUN_RECORD = "imua_check.run.json"
PROGRESS_FILE = "progress.json"
EXPECTED_KEYS = 50
ARMS: dict[str, imu_a_harness.ImuSetting] = {
    "R0": imu_a_harness.ImuSetting(),
    "A-v5": imu_a_harness.ImuSetting("inclinometer", "v5_A"),
    "A2": imu_a_harness.ImuSetting("inclinometer", "v5_A2"),
}
"""Arm name -> IMU setting (R0 = the full IMU of the same commit)."""
ARM_KEY = "imu_arm"
RECORD_ATTITUDE_KEY = "imua_record_attitude"
"""Worker-only job entry: write the attitude / inclinometer arrays into the T4h record."""
ATTITUDE_ROW_TOL_S = 5e-4
"""Attitude at a time: the 1 ms limiter row nearest to it within half a row step (else NaN)."""
SOURCES = (
    HERE / "imu_a_harness.py",
    HERE / "run_v5.py",
    HERE / "verdict_runs.py",
    ROOT / "03_src" / "outrigger_sim" / "control" / "c2.py",
    ROOT / "03_src" / "outrigger_sim" / "control" / "imu_outputs.py",
    ROOT / "03_src" / "outrigger_sim" / "sensors" / "attitude_only.py",
    ROOT / "03_src" / "outrigger_sim" / "hydraulics" / "v5_options.py",
)


@dataclass(frozen=True)
class RunSet:
    """One confirmation set: its arms, folder, judge profile and baseline."""

    name: str
    arms: tuple[str, str]
    out_dir: Path
    profile: str
    """``imua_check_judge.PROFILES`` key: the frozen file ``freeze`` writes and ``run`` checks."""
    baseline_dir: Path | None = None
    records_attitude: bool = False

    @property
    def revision(self) -> int:
        return check_judge.PROFILES[self.profile].revision

    @property
    def judge_sums(self) -> str:
        return check_judge.PROFILES[self.profile].sums_name


SETS: dict[str, RunSet] = {
    "check": RunSet("check", ("R0", "A-v5"), DEFAULT_OUT_DIR, profile="rev1"),
    "a2": RunSet(
        "a2",
        ("R0", "A2"),
        V5_DIR / "imua_check_a2",
        profile="a2.r1",
        baseline_dir=DEFAULT_OUT_DIR,
        records_attitude=True,
    ),
}
"""``a2`` uses profile ``a2.r1`` (``imua_check_judge_a2.r1.sha256``: revision 2 + G4d). The
earlier ``imua_check_a2/imua_check_judge_rev2.sha256`` (frozen before addition 1) is kept as it
is; neither ``run`` nor the judge reads it."""
DEFAULT_SET = SETS["check"]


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


def freeze(
    out_dir: Path, spec_path=None, run_set: RunSet = DEFAULT_SET, baseline_dir: Path | None = None
) -> dict:
    """Write the key file, its sha256 and the set profile's frozen file.

    A folder that already holds the frozen key file (both files, matching each other and the
    current job list) keeps it and gets only the profile's frozen file; nothing existing is
    overwritten or removed.

    Args:
        out_dir: The output folder.
        spec_path: The specification(s): one path or a list, in the profile's order
            (``imua_check_spec.md`` first, then ``imua_a2_spec.md`` for ``a2``; default: the
            repo path, absent in a worktree; give the main checkout's).
        run_set: The set (its judge profile decides the frozen file and the headings).
        baseline_dir: The baseline run folder (default: the set's; ``a2``: ``v5/imua_check``).

    Raises:
        FileExistsError: The profile's frozen file exists, or only one key file does.
        ValueError: The key file differs from the baseline's or from the job list.
        imua_check_judge.InputError: No specification, a missing heading, no baseline sums.
    """
    specs = _spec_list(spec_path)
    check_judge.check_profile_specs(run_set.profile, specs)
    baseline = run_set.baseline_dir if baseline_dir is None else Path(baseline_dir)
    if baseline is not None:
        for name in (KEYS_SUMS, RUN_SUMS):
            if not (baseline / name).is_file():
                raise check_judge.InputError(f"baseline {baseline / name} absent")
    keys_path, sums_path, judge_file = (
        out_dir / n for n in (KEYS_FILE, KEYS_SUMS, run_set.judge_sums)
    )
    if judge_file.exists():
        raise FileExistsError(f"{judge_file} exists (a frozen file is never overwritten)")
    if keys_path.exists() != sums_path.exists():
        raise FileExistsError(f"only one of {KEYS_FILE} / {KEYS_SUMS} in {out_dir}")
    jobs = check_jobs()
    if keys_path.exists():
        digest = frozen_jobs(out_dir)[1]  # kept as it is (checked against the job list)
        is_new_keys = False
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        keys_path.write_text(json.dumps({"jobs": jobs}, indent=1) + "\n", encoding="utf-8")
        digest, is_new_keys = _sha256(keys_path), True
    if baseline is not None:
        baseline_digest = (baseline / KEYS_SUMS).read_text(encoding="utf-8").split()[0]
        if baseline_digest != digest:
            if is_new_keys:
                keys_path.unlink()
            raise ValueError(f"{KEYS_FILE} sha256 {digest} != baseline {baseline_digest}")
    if is_new_keys:
        sums_path.write_text(f"{digest}  {KEYS_FILE}\n", encoding="utf-8")
    judge_path = check_judge.pin(out_dir, run_set.profile, specs, baseline)
    return {
        "profile": run_set.profile,
        "keys_kept": not is_new_keys,
        "set": run_set.name,
        "keys": len(jobs),
        "sha256": digest,
        "path": str(keys_path),
        "judge_sums": judge_path.name,
        "judge_sha256": _sha256(judge_path),
        "specs": {str(Path(s).resolve()): _sha256(Path(s)) for s in specs},
        "baseline": None if baseline is None else str(baseline),
    }


def _spec_list(spec_path) -> list[Path]:
    if spec_path is None:
        return [check_judge.default_spec_path()]
    if isinstance(spec_path, (str, Path)):
        return [Path(spec_path)]
    return [Path(p) for p in spec_path] or [check_judge.default_spec_path()]


def judge_sums_problem(out_dir: Path, run_set: RunSet = DEFAULT_SET) -> str | None:
    """Why the frozen judge sources / specifications / baseline no longer match (None: ok)."""
    return check_judge.frozen_judge_problem(out_dir, run_set.profile)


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


def arm_jobs(jobs: list[dict], run_set: RunSet = DEFAULT_SET) -> list[dict]:
    extra = {RECORD_ATTITUDE_KEY: True} if run_set.records_attitude else {}
    return [{**job, ARM_KEY: arm, **extra} for arm in run_set.arms for job in jobs]


def result_path(out_dir: Path, arm: str) -> Path:
    return out_dir / check_judge.result_name(arm)


def t4h_dir(out_dir: Path, arm: str) -> Path:
    """``<result stem>_t4h/``: the folder ``judge4368_common.t4h_folders`` reads."""
    path = result_path(out_dir, arm)
    return path.with_name(f"{path.stem}_t4h")


def _capture_series(store: dict) -> None:
    """Wrap ``run_m1.command_stats`` (``run_v5.run_one`` imports it at call time) so the run's
    10 Hz series reaches :func:`imua_check_judge.g5_inputs`; the statistics are unchanged."""
    import run_m1

    original = run_m1.command_stats

    def command_stats(series: dict) -> dict:
        store[check_judge.G5_KEY] = check_judge.g5_inputs(series)
        return original(series)

    run_m1.command_stats = command_stats


def _attitude_at(rows, times):
    """True roll / pitch [rad] of the 1 ms limiter rows nearest to ``times`` (NaN off-row)."""
    import numpy as np
    from harness_flow import COLUMN

    row_t = rows[:, COLUMN["t"]]
    attitude = rows[:, [COLUMN["roll"], COLUMN["pitch"]]]
    times = np.asarray(times, float)
    out = np.full((times.size, 2), np.nan)
    if row_t.size == 0:
        return out
    index = np.clip(np.searchsorted(row_t, times), 1, row_t.size - 1)
    nearest = np.where(
        np.abs(row_t[index - 1] - times) <= np.abs(row_t[index] - times), index - 1, index
    )
    is_on_row = np.abs(row_t[nearest] - times) <= ATTITUDE_ROW_TOL_S
    out[is_on_row] = attitude[nearest[is_on_row]]
    return out


def attitude_arrays(plant, controller, period: dict) -> dict:
    """Record-only T4h arrays: the attitude and, for an A-type controller, its readings."""
    import numpy as np

    rows = plant.flow_limiter.rows()
    arrays = {
        "attitude_true_rad": _attitude_at(rows, period["t"]),
        "attitude_filtered_deg": np.asarray(period["filtered_deg"], float),
        "attitude_record_rule": np.array(
            "true roll/pitch of the 1 ms limiter row nearest to the time (within 0.5 ms, "
            "else NaN); filtered = controller filter; inclinometer = A-type sensor output "
            "at its 10 ms sample times (record only)"
        ),
    }
    log = controller.__dict__.get(imu_a_harness.READING_LOG_KEY)
    if log:
        readings = np.asarray(log, float).reshape(-1, 3)
        arrays.update(
            inclinometer_t_s=readings[:, 0],
            inclinometer_rad=readings[:, 1:],
            attitude_true_at_inclinometer_rad=_attitude_at(rows, readings[:, 0]),
        )
    return arrays


def _record_attitude_in_t4h() -> None:
    """Wrap ``verdict_runs.write_t4h_record`` so the T4h record gets :func:`attitude_arrays`
    (``verdict_runs._finish`` calls it by its module name; nothing else changes)."""
    import verdict_runs

    original = verdict_runs.write_t4h_record

    def write_t4h_record(path, plant, controller, period, meta, extra_arrays=None):
        extra = {**(extra_arrays or {}), **attitude_arrays(plant, controller, period)}
        return original(path, plant, controller, period, meta, extra_arrays=extra)

    verdict_runs.write_t4h_record = write_t4h_record


def run_arm_job(job: dict) -> dict:
    """Worker (one spawned process per job): export the arm's IMU setting, then
    ``run_v5.run_one`` (which installs it before the harness builds its controller)."""
    job = dict(job)
    arm = job.pop(ARM_KEY)
    records_attitude = bool(job.pop(RECORD_ATTITUDE_KEY, False))
    setting = ARMS[arm]
    imu_a_harness.set_environment(setting.model, setting.gains)
    import run_v5

    captured: dict = {}
    _capture_series(captured)
    if records_attitude:
        _record_attitude_in_t4h()
    line = run_v5.run_one(job)
    line[ARM_KEY] = arm
    if "error" not in line:
        line[check_judge.G5_KEY] = captured.get(check_judge.G5_KEY)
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


def _done_keys(out_dir: Path, run_set: RunSet = DEFAULT_SET) -> set[tuple[str, str]]:
    import run_v5

    done = set()
    for arm in run_set.arms:
        path = result_path(out_dir, arm)
        if path.exists():
            for text in path.read_text(encoding="utf-8").splitlines():
                if text.strip():
                    line = json.loads(text)
                    if "error" not in line:
                        done.add((arm, run_v5.job_key(line["job"])))
    return done


def _job_identity(job: dict) -> dict:
    return {k: v for k, v in job.items() if k not in (ARM_KEY, RECORD_ATTITUDE_KEY)}


def run(
    out_dir: Path, workers: int, mask: str | None, resume: bool, run_set: RunSet = DEFAULT_SET
) -> int:
    import run_v5

    jobs, digest = frozen_jobs(out_dir)
    problem = judge_sums_problem(out_dir, run_set)
    if problem is not None:
        raise ValueError(problem)
    existing = [
        result_path(out_dir, arm).name for arm in run_set.arms if result_path(out_dir, arm).exists()
    ]
    if existing and not resume:
        raise FileExistsError(f"results already there (use --resume): {existing}")
    done = _done_keys(out_dir, run_set)
    todo = [
        job
        for job in arm_jobs(jobs, run_set)
        if (job[ARM_KEY], run_v5.job_key(_job_identity(job))) not in done
    ]
    mask_value = None if mask is None else int(mask, 16)
    for job in todo:
        job["mask"] = mask_value
        folder = t4h_dir(out_dir, job[ARM_KEY])
        folder.mkdir(parents=True, exist_ok=True)
        job["t4h_dir"] = str(folder)
    record_path = _record_path(out_dir)
    judge_sums = out_dir / run_set.judge_sums
    record = {
        "script": "04_scripts/04_hydraulic/coupled/imua_check.py",
        "set": run_set.name,
        "started_at": _now(),
        "argv": sys.argv,
        "interpreter": sys.executable,
        "git": _git_identity(),
        "keys_file": {"path": str(out_dir / KEYS_FILE), "sha256": digest, "n_keys": len(jobs)},
        "judge_sums": {"path": str(judge_sums), "sha256": _sha256(judge_sums)},
        "arms": {arm: ARMS[arm].to_meta() for arm in run_set.arms},
        "records_attitude_in_t4h": run_set.records_attitude,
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
    is_complete = len(_done_keys(out_dir, run_set)) == 2 * len(jobs)
    sums = write_run_sums(out_dir, run_set) if is_complete else None
    print(
        json.dumps(
            {
                "status": "error_lines" if errors else "done" if is_complete else "incomplete",
                "set": run_set.name,
                "runs": len(todo),
                "errors": errors,
                "out_dir": str(out_dir),
                "sha256sums": None if sums is None else str(sums),
            }
        )
    )
    return 0 if is_complete and not errors else 1


def write_run_sums(out_dir: Path, run_set: RunSet = DEFAULT_SET) -> Path:
    """``SHA256SUMS`` of the finished run (``SHA256SUMS.<k>`` when one is already there)."""
    files = [out_dir / KEYS_FILE, out_dir / KEYS_SUMS, out_dir / run_set.judge_sums]
    # every other frozen file in the folder too (e.g. a2's earlier, unused rev2 file)
    files += [p for p in sorted(out_dir.glob("imua_check_judge*.sha256")) if p not in files]
    files += [result_path(out_dir, arm) for arm in run_set.arms]
    files += sorted(out_dir.glob("imua_check*.run.json"))
    for arm in run_set.arms:
        files += sorted(t4h_dir(out_dir, arm).glob("*.npz"))
    lines = "".join(f"{_sha256(path)}  {path.relative_to(out_dir).as_posix()}\n" for path in files)
    target, k = out_dir / RUN_SUMS, 1
    while target.exists():
        target, k = out_dir / f"{RUN_SUMS}.{k}", k + 1
    target.write_text(lines, encoding="utf-8")
    return target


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
    for stream in (sys.stdout, sys.stderr):  # messages carry Korean headings (cp949 console)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("freeze", "list", "run"):
        command = sub.add_parser(name)
        command.add_argument("--set", choices=tuple(SETS), default=DEFAULT_SET.name)
        command.add_argument("--out-dir", type=Path, default=None, help="default: the set's folder")
        if name == "freeze":
            command.add_argument(
                "--spec",
                type=Path,
                action="append",
                default=[],
                help="imua_check_spec.md first (with the set's revision "
                "headings), then e.g. imua_a2_spec.md",
            )
            command.add_argument(
                "--baseline",
                type=Path,
                default=None,
                help="baseline run folder (default: the set's)",
            )
        if name == "run":
            command.add_argument("--workers", type=int, default=6)
            command.add_argument("--mask", default=None, help="hex affinity mask per worker")
            command.add_argument("--resume", action="store_true")
    args = parser.parse_args(argv)
    run_set = SETS[args.set]
    out_dir = args.out_dir or run_set.out_dir
    try:
        if args.command == "freeze":
            frozen = freeze(out_dir, args.spec or None, run_set, args.baseline)
            print(json.dumps({"status": "frozen", **frozen}))
            return 0
        if args.command == "list":
            jobs = check_jobs()
            for job in arm_jobs(jobs, run_set):
                print(json.dumps(job, sort_keys=True))
            print(
                f"{len(jobs)} keys x {len(run_set.arms)} arms = "
                f"{len(jobs) * len(run_set.arms)} runs"
            )
            return 0
        return run(out_dir, args.workers, args.mask, args.resume, run_set)
    except (
        ValueError,
        FileExistsError,
        FileNotFoundError,
        json.JSONDecodeError,
        check_judge.InputError,
    ) as exc:
        print(f"input error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # a tool error must not read as 'a run failed' (exit 1)
        print(f"tool error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
