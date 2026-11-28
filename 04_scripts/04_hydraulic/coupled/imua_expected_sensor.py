"""Expected ``imu_sensor`` blocks of the v5 paper A-type rerun (rules draft revision 11, 1.1).

The A-type judgement compares each line's whole ``imu_sensor`` block (keys and values, as JSON
values) with ``v5paper_imua/imua_expected_imu_sensor.json``; this script writes that file from
the code of the checkout it runs in (the run commit RA), never by hand. Cells:

* ``harness_c2``: ``imu_a_harness.ImuSetting("inclinometer", "v5_A").to_meta()`` (V0, VB, ABL);
* ``harness_ind``: the same setting's ``industry_meta()`` (IND, IND_LAS);
* ``chrono_c2``: the block a C-1 Chrono record writes in ``controller_meta.imu_sensor``. Until
  C-1 exists it is ``null`` with ``chrono_c2_status`` ``"pending C-1"``. With
  ``--chrono-result <case>/result.json`` it is that record's block, accepted only when it
  differs from ``harness_c2`` in ``raw_imu`` alone (1.1) and holds no ``rate_noise_std`` (the
  run has no GE1' noise).

The file also records the checkout (HEAD, clean or not), this script's SHA-256 (LF form) and the
source record of ``chrono_c2``. Comparing a line: :func:`blocks_equal`, the rules draft
revision 14 [definition A-2] "JSON value equality" (user decision Q-U18: key order free,
``1`` equals ``1.0``, ``true`` is not ``1``); the ``chrono_c2`` key check uses the same.

Usage (dynamics-dev or python-dev ``python.exe -I -B``, repo root of the run commit):
  imua_expected_sensor.py --out <new json> [--chrono-result <C-1 case>/result.json]

Exit codes: 0 written; 1 the Chrono block differs from ``harness_c2`` beyond ``raw_imu`` (or
has ``rate_noise_std``), nothing written; 2 input error (existing ``--out``, unreadable or
block-less ``--chrono-result``); 3 tool error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import traceback
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import imu_a_harness  # noqa: E402

MODEL = "inclinometer"
GAINS_PRESET = "v5_A"
"""User decision 2026-11-26: the v5 paper A-type gains."""
CHRONO_ALLOWED_DIFFERENCES = ("raw_imu",)
"""1.1: the only key in which ``chrono_c2`` may differ from ``harness_c2``."""
FORBIDDEN_KEYS = ("rate_noise_std",)
PENDING = "pending C-1"


class InputError(Exception):
    """An existing output or an unusable ``--chrono-result`` (exit 2)."""


class BlockMismatch(Exception):
    """The Chrono block differs from ``harness_c2`` beyond ``raw_imu`` (exit 1)."""


def as_json_value(block: Any) -> Any:
    """``block`` as JSON reads it back (tuples become lists, numbers stay JSON numbers)."""
    return json.loads(json.dumps(block))


def json_values_equal(left: Any, right: Any) -> bool:
    """Rules draft revision 14 [definition A-2] 'JSON value equality' of two JSON values.

    The JSON types must match (object, array, string, number, true/false, null); objects
    have the same key set and equal values per key (order free), arrays the same length and
    equal items in place, strings the same text, numbers the same value (``1`` equals
    ``1.0``), booleans only booleans (``true`` is not ``1``), null only null. Python's ``==``
    is not used on the values because it takes ``True == 1``.
    """
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left is right
    if left is None or right is None:
        return left is None and right is None
    if isinstance(left, dict) or isinstance(right, dict):
        return (isinstance(left, dict) and isinstance(right, dict) and set(left) == set(right)
                and all(json_values_equal(left[key], right[key]) for key in left))
    if isinstance(left, list) or isinstance(right, list):
        return (isinstance(left, list) and isinstance(right, list) and len(left) == len(right)
                and all(json_values_equal(a, b) for a, b in zip(left, right, strict=True)))
    if isinstance(left, str) or isinstance(right, str):
        return isinstance(left, str) and isinstance(right, str) and left == right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return left == right
    raise TypeError(f"not a JSON value: {type(left).__name__} / {type(right).__name__}")


def blocks_equal(left: Any, right: Any) -> bool:
    """Whole-block comparison of 1.1: [definition A-2] JSON value equality
    (:func:`json_values_equal`) of the two blocks as JSON reads them back."""
    return json_values_equal(as_json_value(left), as_json_value(right))


def harness_blocks() -> dict[str, dict]:
    setting = imu_a_harness.ImuSetting(MODEL, GAINS_PRESET)
    return {"harness_c2": as_json_value(setting.to_meta()),
            "harness_ind": as_json_value(setting.industry_meta())}


def chrono_block(result_path: Path, harness_c2: dict) -> dict:
    """The ``controller_meta.imu_sensor`` block of a C-1 record, checked against 1.1.

    Raises:
        InputError: No file, no JSON, or no block.
        BlockMismatch: A key other than ``raw_imu`` differs, or a forbidden key is there.
    """
    try:
        result = json.loads(Path(result_path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise InputError(f"--chrono-result {result_path}: {exc}") from exc
    block = (result.get("controller_meta") or {}).get(imu_a_harness.RECORD_KEY)
    if not isinstance(block, dict):
        raise InputError(f"--chrono-result {result_path}: no controller_meta."
                         f"{imu_a_harness.RECORD_KEY} block")
    block = as_json_value(block)
    forbidden = [key for key in FORBIDDEN_KEYS if key in block]
    differing = sorted(key for key in set(block) | set(harness_c2)
                       if key not in CHRONO_ALLOWED_DIFFERENCES
                       and not (key in block and key in harness_c2
                                and json_values_equal(block[key], harness_c2[key])))
    if forbidden or differing:
        raise BlockMismatch(f"chrono_c2 differs from harness_c2 in {differing}, forbidden keys "
                            f"{forbidden}")
    return block


def _git(args: list[str]) -> str | None:
    try:
        done = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                              encoding="utf-8", check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return done.stdout.strip()


def checkout_identity() -> dict:
    """HEAD and cleanliness of this checkout; a git failure is ``None``, never 'clean'."""
    head = _git(["rev-parse", "HEAD"])
    status = _git(["status", "--porcelain"])
    return {"head": head or None,
            "is_clean": None if head is None or status is None else status == "",
            "script_sha256_lf": hashlib.sha256(
                Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()}


def expected_document(chrono_result: Path | None) -> dict:
    blocks = harness_blocks()
    document: dict[str, Any] = {
        "rule": "v5paper_imua_rules_draft_r11.md revision 11, 1.1 (whole-block comparison)",
        "setting": {"model": MODEL, "gains_preset": GAINS_PRESET},
        **blocks, "chrono_c2": None, "chrono_c2_status": PENDING, "chrono_c2_source": None,
        "checkout": checkout_identity()}
    if chrono_result is not None:
        document["chrono_c2"] = chrono_block(chrono_result, blocks["harness_c2"])
        document["chrono_c2_status"] = "from C-1 record"
        document["chrono_c2_source"] = {"path": str(chrono_result), "sha256": hashlib.sha256(
            Path(chrono_result).read_bytes()).hexdigest()}
    return document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--chrono-result", type=Path, default=None)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    try:
        if args.out.exists():
            raise InputError(f"{args.out} exists (never overwritten)")
        document = expected_document(args.chrono_result)
    except InputError as exc:
        print(json.dumps({"status": "input_error", "reason": str(exc)}))
        return 2
    except BlockMismatch as exc:
        print(json.dumps({"status": "mismatch", "reason": str(exc)}))
        return 1
    except Exception:  # noqa: BLE001  any other failure is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "tool_error"}))
        return 3
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(document, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "chrono_c2": document["chrono_c2_status"],
                      "out": str(args.out)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
