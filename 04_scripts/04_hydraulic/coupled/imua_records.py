"""Record-only fields of the v5 paper A-type IMU lines on the harness (P-5).

Rules draft ``v5paper_imua_rules_draft.md`` revision 10, 3 P-5 and 4.2: every A-type line
(H-1 D-1 ``run_v5``; H-3 U-3 and H-4 U-6 screens through ``v5_rerun``) carries what the E-2
classification reads, whatever its setting (V0 and VB alike):

* :data:`G5_KEY` (``imua_check_g5``): :func:`imua_check_judge.g5_inputs` of the run's 10 Hz
  controller series (revision 2 fields: last READY entry, READY -> LEVEL count, tail shape);
* :data:`RECORD_FILE_KEY` (``imua_record_file``): the name of the run's attitude record in
  ``<output stem>_imua/`` (:func:`record_dir_of`), a T4h-form npz (:data:`RECORD_FORM`):

  ============================== ===================================================
  ``t_s``, ``phase``,            controller periods (10 Hz), phase as the C2 value,
  ``command_m_s``                issued leg speed command (n, 4)
  ``attitude_filtered_deg``      the controller's attitude filter (n, 2), roll / pitch
  ``attitude_true_rad``          true roll / pitch of the 1 ms plant row nearest to
                                 each period (within 0.5 ms, else NaN) (n, 2)
  ``inclinometer_t_s``,          every inclinometer reading the controller got (m,),
  ``inclinometer_rad``,          (m, 2), and the true attitude at those times (m, 2)
  ``attitude_true_at_inclinometer_rad``
  ``true_force_N``,              the T4h truth (``verdict_runs`` rule): limiter oil
  ``true_force_min_N``           force at the period row and its minimum over the
                                 period (n, 4) [N]
  ``meta_json``                  form, controller tag, ``imu_sensor``, F_min, every
                                 controller event (t, name), the line identity
  ============================== ===================================================

The folder is the T4h folder's sibling, never the T4h folder itself (the 436.8 judges scan
``<stem>_t4h/``). The parent names it for the workers (:data:`RECORD_DIR_ENV`,
:func:`prepare_record_dir`); a non-empty folder is refused and a record file is never
overwritten. Nothing here runs without the A-type setting, and nothing here feeds the commands.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

RECORD_DIR_ENV = "V5_IMUA_RECORD_DIR"
"""Folder of the attitude records of this run (set by the parent, read by the workers)."""
RECORD_DIR_SUFFIX = "_imua"
RECORD_FORM = "imua_attitude/1"
G5_KEY = "imua_check_g5"
"""Same key and fields as the confirmation runs (``imua_check_judge.G5_KEY``)."""
RECORD_FILE_KEY = "imua_record_file"
ATTITUDE_ROW_TOL_S = 5e-4
"""True attitude at a time: the 1 ms plant row nearest to it within half a row step."""
LABEL_UNSAFE = re.compile(r"[^A-Za-z0-9.+@=-]+")
IDENTITY_DIGITS = 12
ATTITUDE_RULE = (
    "true roll/pitch of the 1 ms limiter row nearest to the time (within 0.5 ms, else NaN); "
    "filtered = controller attitude filter; inclinometer = A-type sensor output at its 10 ms "
    "sample times (record only)"
)


# ------------------------------------------------------------------------------ the folder
def record_dir_of(out_path: Path) -> Path:
    """``<output folder>/<output stem>_imua``."""
    out_path = Path(out_path)
    return out_path.with_name(f"{out_path.stem}{RECORD_DIR_SUFFIX}")


def prepare_record_dir(out_path: Path, *, allow_existing: bool = False) -> Path:
    """Parent, before the workers start: name the record folder of ``out_path`` for them.

    Args:
        out_path: The run's output file.
        allow_existing: A resumed run (``run_v5`` appends to its output): records of the done
            lines may be there already; new ones are still written exclusively.

    Raises:
        SystemExit: The folder exists and holds files without ``allow_existing`` (records are
            never replaced; remove it or choose another output).
    """
    folder = record_dir_of(out_path)
    if not allow_existing and folder.is_dir() and any(folder.iterdir()):
        raise SystemExit(f"{folder} holds A-type records already (never overwritten); remove "
                         "it or choose another output")
    os.environ[RECORD_DIR_ENV] = str(folder.resolve())
    return folder


def record_dir_from_environment() -> Path | None:
    value = os.environ.get(RECORD_DIR_ENV)
    return Path(value) if value else None


def record_file_name(label: str, identity: Any) -> str:
    """``<label, file-safe>_<12 hex of the identity digest>.npz``; the digest is over the JSON
    of the full line identity, so two lines of one output never share a name."""
    text = json.dumps(identity, sort_keys=True, default=str)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:IDENTITY_DIGITS]
    return f"{LABEL_UNSAFE.sub('_', label).strip('_')}_{digest}.npz"


# ------------------------------------------------------------------------------ the series
def period_series(controller) -> dict | None:
    """The 10 Hz series of a run's controller: the ``verdict_runs`` log of a C2 controller, the
    A-type log of a C8 one (``HarnessIndustry.inner``); None without either."""
    import imu_a_harness

    inner = getattr(controller, "inner", None)
    log = None if inner is None else inner.__dict__.get(imu_a_harness.INDUSTRY_PERIOD_LOG_KEY)
    if log is not None:
        return _industry_series(log)
    if not hasattr(controller, "__dict__") or "period_log" not in controller.__dict__:
        return None
    import verdict_runs

    return verdict_runs.period_arrays(controller)


def _industry_series(log: list) -> dict:
    return {
        "t": np.array([row[0] for row in log], float),
        "phase": np.array([row[1] for row in log], dtype=object),
        "command": np.array([row[2] for row in log], float).reshape(-1, 4),
        "filtered_deg": np.degrees(np.array([row[3] for row in log], float).reshape(-1, 2)),
    }


def g5_inputs(series: dict) -> dict:
    """G5 inputs of the confirmation runs (``imua_check_judge.g5_inputs``, unchanged)."""
    import imua_check_judge

    return imua_check_judge.g5_inputs(series)


# ------------------------------------------------------------------------------ the record
def _plant_rows(plant) -> np.ndarray | None:
    limiter = getattr(plant, "flow_limiter", None)
    return None if limiter is None else limiter.rows()


def true_attitude_at(rows: np.ndarray | None, times) -> np.ndarray:
    """True roll / pitch [rad] of the 1 ms plant rows nearest to ``times`` (NaN off-row)."""
    times = np.asarray(times, float)
    out = np.full((times.size, 2), np.nan)
    if rows is None or rows.size == 0:
        return out
    from harness_flow import COLUMN

    row_t = rows[:, COLUMN["t"]]
    attitude = rows[:, [COLUMN["roll"], COLUMN["pitch"]]]
    if row_t.size == 1:
        nearest = np.zeros(times.size, int)
    else:
        index = np.clip(np.searchsorted(row_t, times), 1, row_t.size - 1)
        is_left_nearer = np.abs(row_t[index - 1] - times) <= np.abs(row_t[index] - times)
        nearest = np.where(is_left_nearer, index - 1, index)
    is_on_row = np.abs(row_t[nearest] - times) <= ATTITUDE_ROW_TOL_S
    out[is_on_row] = attitude[nearest[is_on_row]]
    return out


def _inclinometer_readings(controller) -> np.ndarray:
    import imu_a_harness

    owner = getattr(controller, "inner", controller)
    log = owner.__dict__.get(imu_a_harness.READING_LOG_KEY) or []
    return np.asarray(log, float).reshape(-1, 3)


def _true_force(rows: np.ndarray | None, t_s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    if rows is None or rows.size == 0:
        nan = np.full((t_s.size, 4), np.nan)
        return nan, nan.copy()
    import verdict_runs

    return verdict_runs._true_force_at_samples(rows, t_s)  # the T4h truth rule


def record_arrays(plant, controller, series: dict) -> dict[str, np.ndarray]:
    """The arrays of one attitude record (module docstring table, without ``meta_json``)."""
    rows = _plant_rows(plant)
    t_s = np.asarray(series["t"], float)
    readings = _inclinometer_readings(controller)
    true_force, true_force_min = _true_force(rows, t_s)
    return {
        "t_s": t_s,
        "phase": np.asarray(series["phase"]).astype(str),
        "command_m_s": np.asarray(series["command"], float).reshape(-1, 4),
        "attitude_filtered_deg": np.asarray(series["filtered_deg"], float).reshape(-1, 2),
        "attitude_true_rad": true_attitude_at(rows, t_s),
        "inclinometer_t_s": readings[:, 0],
        "inclinometer_rad": readings[:, 1:],
        "attitude_true_at_inclinometer_rad": true_attitude_at(rows, readings[:, 0]),
        "true_force_N": true_force,
        "true_force_min_N": true_force_min,
    }


def _events(controller) -> list[tuple[float, str]]:
    return [(float(event.t_s), str(event.name)) for event in getattr(controller, "events", [])]


def write_record(folder: Path, name: str, arrays: dict, meta: dict) -> Path:
    """Write ``<folder>/<name>`` (exclusive: an existing file is never replaced).

    Raises:
        FileExistsError: The file exists.
    """
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    with path.open("xb") as handle:
        np.savez_compressed(handle, meta_json=np.array(json.dumps(meta, default=str)), **arrays)
    return path


RECORD_SOURCE_KEY = "imua_record_source"
"""A reused D-1 record (``u3_reuse``): the name of the H-1 record folder (``h1_d1_imua``)."""
RECORD_COMPLETE = "complete"
RECORD_MISSING = "missing"
RECORD_TAG_MISMATCH = "tag_mismatch"
RECORD_KEYS_ABSENT = "keys_absent"


def locate_record(result_path: Path, block: dict, *, h1_result_path: Path | None = None
                  ) -> Path | None:
    """The record file of one line (rules draft revision 11, 2.2).

    Args:
        result_path: The line's result file (``run_v5`` jsonl or a screen's json).
        block: The line's A-type keys: the ``run_v5`` line itself or a screen record's ``v5``.
        h1_result_path: The H-1 result file, for a reused D-1 line (``imua_record_source``):
            its record is ``<H-1 result folder>/<imua_record_source>/<imua_record_file>``.

    Returns:
        The path, or None when the line has no ``imua_record_file`` or a reused line has no H-1
        result path to resolve against.
    """
    name = block.get(RECORD_FILE_KEY)
    if not name:
        return None
    source = block.get(RECORD_SOURCE_KEY)
    if source is None:
        return record_dir_of(Path(result_path)) / name
    return None if h1_result_path is None else Path(h1_result_path).parent / source / name


def record_status(path: Path | None, line_tag: str | None) -> str:
    """2.2 key rule of one line: ``keys_absent`` (no record key: the 4.2 classification is
    'signature not evaluable'), ``missing`` or ``tag_mismatch`` (record incomplete: a record
    failure, not a judgement), else ``complete``."""
    if path is None:
        return RECORD_KEYS_ABSENT
    if not Path(path).is_file():
        return RECORD_MISSING
    with np.load(path, allow_pickle=False) as data:
        meta = json.loads(str(data["meta_json"]))
    return RECORD_COMPLETE if meta.get("controller_tag") == line_tag else RECORD_TAG_MISMATCH


def line_fields(plant, controller, *, label: str, identity: Any, controller_tag: str | None,
                imu_sensor: dict, folder: Path | None) -> dict:
    """The A-type keys of one line: :data:`G5_KEY` and, with a record folder, the record.

    Args:
        plant: The run's harness plant (its 1 ms rows give the truth; None = NaN truth).
        controller: The run's controller (C2 with the ``verdict_runs`` log, or the
            ``HarnessIndustry`` of an A-type C8).
        label: Readable part of the record name (key, controller).
        identity: The full line identity (job, or study + key + controller + setting).
        controller_tag: The line's tag (meta only).
        imu_sensor: The line's ``imu_sensor`` block (meta only).
        folder: The record folder; None writes no record (the ``imua_check`` runner keeps its
            own T4h records).

    Raises:
        ValueError: The controller has no 10 Hz series.
    """
    series = period_series(controller)
    if series is None:
        raise ValueError(f"A-type record of {label}: the controller has no 10 Hz series")
    fields: dict[str, Any] = {G5_KEY: g5_inputs(series)}
    if folder is None:
        return fields
    import verdict_runs

    name = record_file_name(label, identity)
    geometry = getattr(controller, "geometry", None)
    meta = {"form": RECORD_FORM, "identity": identity, "controller_tag": controller_tag,
            "imu_sensor": imu_sensor, "attitude_record_rule": ATTITUDE_RULE,
            "true_force_rule": "limiter oil_force at the 1 ms row t == t_k (NaN without one) "
                               "and its minimum over (t_k-1, t_k] (verdict_runs T4h rule)",
            "F_min_N": None if geometry is None else float(geometry.F_min_N),
            "has_plant_rows": _plant_rows(plant) is not None,
            "events": _events(controller)}
    write_record(folder, name, record_arrays(plant, controller, series),
                 verdict_runs.meta_for_json(meta))
    fields[RECORD_FILE_KEY] = name
    return fields
