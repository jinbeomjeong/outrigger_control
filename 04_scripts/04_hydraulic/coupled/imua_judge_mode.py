"""v5 paper A-type judgement mode of the path 1 tools (TA, P1A; rules draft r11 / r12 3.3.1).

Shared by ``resume4368_judge.py``, ``u3_judge_4368.py`` and ``chrono_bundle_grade_4368.py`` so
that the A-type readings cannot drift apart (``u3_judge_k1.py`` stays the rules 7.1 copy of
``u3_judge.py`` and has no A-type mode):

* [정의 A-2] the expected ``imu_sensor`` cells (:func:`read_expected_imu_sensor`), the cell of a
  harness line (:func:`imu_sensor_cell`) and the whole-block comparison
  (:func:`imu_sensor_problem`, JSON values: :func:`json_values_equal`);
* [정의 A-3] / [A-4] the judged rows and the bundle scope (:data:`IMUA_JUDGED_ROWS`);
* [정의 A-5] the ``--allowed-src-changes`` list (:func:`read_allowed_src_changes`).

The module only reads; it is not imported by the A-type run code (2.1 commands). Errors are
``judge4368_common.InputError`` (exit 2 in every caller).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.append(str(HERE))

import judge4368_common as common  # noqa: E402

InputError = common.InputError

IMUA_RULES = "v5paper_imua_rules_draft_r11.md 3.3.1"
"""The [정의 A-1] .. [A-8] block (unchanged in revision 12) the ``imua`` mode implements."""
IMU_SENSOR_KEY = "imu_sensor"
CELL_HARNESS_C2, CELL_HARNESS_IND, CELL_CHRONO_C2 = "harness_c2", "harness_ind", "chrono_c2"
IMU_SENSOR_CELLS = (CELL_HARNESS_C2, CELL_HARNESS_IND, CELL_CHRONO_C2)
"""[정의 A-2]: the cells of ``v5paper_imua/imua_expected_imu_sensor.json`` (C2 / ABL harness
lines, IND / IND_LAS harness lines, Chrono rows)."""
IND_CONTROLLERS = ("IND", "IND_LAS")
"""U-6 controllers whose lines are compared with :data:`CELL_HARNESS_IND`."""
IMUA_JUDGED_ROWS = {"H-1": 868, "H-3": 2228, "H-4": 726, "C-5": 35}
IMUA_IND_LAS_RECORD_ROWS = 242
"""[정의 A-3]: judged rows per bundle in ``imua`` mode (H-4 without the 242 IND_LAS record
lines, counted on their own); another number is a setting defect, 0 is never a pass."""
IMUA_BUNDLES = tuple(IMUA_JUDGED_ROWS)
"""[정의 A-4]: the only bundles of the ``imua`` mode."""
ALLOWED_SRC_ROOTS = ("03_src/", "02_params/")


def imu_sensor_cell(controller: str | None) -> str:
    """[정의 A-2]: the expected-block cell of a harness line (IND / IND_LAS or the rest)."""
    return CELL_HARNESS_IND if controller in IND_CONTROLLERS else CELL_HARNESS_C2


def read_expected_imu_sensor(path: Path) -> dict[str, dict | None]:
    """The three cells of the sealed expected-block file ([정의 A-2], rules draft 1.1).

    ``chrono_c2`` may be null (the generator writes null until it is given a C-1 record); the
    Chrono grader refuses such a file itself.

    Raises:
        InputError: The file is missing or not JSON, a cell is absent, a harness cell is not an
            object, or ``chrono_c2`` is neither an object nor null.
    """
    document = common.read_json(path)
    if not isinstance(document, dict):
        raise InputError(f"{path}: not a JSON object (expected imu_sensor blocks)")
    missing = [cell for cell in IMU_SENSOR_CELLS if cell not in document]
    if missing:
        raise InputError(f"{path}: cells {missing} missing ({IMUA_RULES} [정의 A-2])")
    for cell in (CELL_HARNESS_C2, CELL_HARNESS_IND):
        if not isinstance(document[cell], dict):
            raise InputError(f"{path}: {cell} is not an object")
    if document[CELL_CHRONO_C2] is not None and not isinstance(document[CELL_CHRONO_C2], dict):
        raise InputError(f"{path}: {CELL_CHRONO_C2} is neither an object nor null")
    return {cell: document[cell] for cell in IMU_SENSOR_CELLS}


def json_values_equal(left: Any, right: Any) -> bool:
    """Equality of two parsed JSON values ([정의 A-2] / 1.1: keys and values, key order free).

    Numbers are compared as JSON numbers (``1`` equals ``1.0``); ``true`` / ``false`` never equal
    a number and ``null`` equals only ``null`` (Python's ``True == 1`` is not used); arrays are
    compared element by element in order.
    """
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left is right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(
            json_values_equal(left[key], right[key]) for key in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(
            json_values_equal(a, b) for a, b in zip(left, right, strict=True))
    if left is None or right is None:
        return left is None and right is None
    return type(left) is type(right) and left == right


def imu_sensor_problem(container: Any, expected: dict, cell: str, where: str) -> str | None:
    """[정의 A-2] for one line / row: the ``imu_sensor`` block of ``container`` (the dict that
    holds it) against the expected cell; None when equal, else the reason of the S-2."""
    if not isinstance(container, dict) or IMU_SENSOR_KEY not in container:
        return f"{where}.{IMU_SENSOR_KEY} missing ({IMUA_RULES} [정의 A-2])"
    if not json_values_equal(container[IMU_SENSOR_KEY], expected):
        return f"{where}.{IMU_SENSOR_KEY} differs from the {cell} cell ([정의 A-2])"
    return None


def read_allowed_src_changes(path: Path) -> list[str]:
    """[정의 A-5]: the ``--allowed-src-changes`` list (UTF-8, LF, one repository-relative POSIX
    path per line under ``03_src/`` or ``02_params/``, sorted by code point, no blank or
    repeated line, final LF).

    Raises:
        InputError: The file is missing, empty, not UTF-8, or breaks the form above.
    """
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        raise InputError(f"--allowed-src-changes {path}: {exc}") from exc
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise InputError(f"--allowed-src-changes {path}: not UTF-8 ({exc})") from exc
    if not text:  # an empty list would allow nothing: the caller gives no argument instead
        raise InputError(f"--allowed-src-changes {path}: empty file ({IMUA_RULES} [정의 A-5])")
    problems = []
    if text.startswith("﻿") or "\r" in text:
        problems.append("BOM or CR in the file (LF only)")
    if not text.endswith("\n"):
        problems.append("no final LF")
    lines = text.removesuffix("\n").split("\n")
    if any(not line or line != line.strip() for line in lines):
        problems.append("blank line or surrounding spaces")
    if any("\\" in line or not line.startswith(ALLOWED_SRC_ROOTS) for line in lines):
        problems.append(f"a path outside {ALLOWED_SRC_ROOTS} or with a backslash")
    if lines != sorted(set(lines)):
        problems.append("not sorted by code point or a repeated line")
    if problems:
        raise InputError(f"--allowed-src-changes {path}: {'; '.join(problems)} "
                         f"({IMUA_RULES} [정의 A-5])")
    return lines


def allowed_src_record(path: Path, allowed: list[str], changed: list[str]) -> dict:
    """The head-check record of a given ``--allowed-src-changes`` list ([정의 A-5])."""
    return {"file": str(path), "sha256": common.file_sha256(Path(path)), "paths": allowed,
            "equal_to_changed": sorted(changed) == allowed,
            "changed_not_listed": sorted(set(changed) - set(allowed)),
            "listed_not_changed": sorted(set(allowed) - set(changed))}
