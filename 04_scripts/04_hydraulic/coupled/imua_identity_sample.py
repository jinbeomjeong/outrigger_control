"""I-H identity sample of the v5 paper A-type rerun (P-7 part 2, rules draft revision 10 3).

The 50 harness lines that run again with the current IMU and the 436.8 tags on the A-type run
commit; their ``commands_sha256`` must equal the 436.8 stored lines (identity gate 2).

Population (the 436.8 H-1 / H-3 / H-4 lines, 4,064):
  D-1  ``run_v5.batch_jobs("d1")``: 868 lines = 217 keys x (eps 0, 2e-3) x (V0, VB); cell =
       family (second key field, 11) x setting -> 22 cells;
  U-3  the nine studies (``resume_k1_steps.FIX_SUITES`` + C + D) from their pad-B key files,
       1,114 keys x (V0, VB) -> 18 cells;
  U-6  VB, controllers C2 / ABL / IND / IND_LAS on the 242 cases (wide 226 + main 16) -> 4 cells.
Selection (seed 20261114, ``numpy.random.default_rng``, in this order):
  1. units = (cell, key); per cell in sorted order one unit (``integers(0, n)``);
  2. six more units from all units not chosen yet (``choice(..., replace=False)``);
  3. per chosen unit in the order of 1 and 2, one of its lines (one eps per D-1 key).
The output lists the 50 lines sorted by (cell, key, eps) and the SHA-256 of that list's
canonical JSON (fixed before the run, rules 3 identity gate 1).

Usage (dynamics-dev ``python.exe -I -B``, repo root of the run commit):
  imua_identity_sample.py --out <new sample.json> [--data-root <folder with 06_analysis>]

Exit codes: 0 written; 2 input error (existing ``--out``, a population count that differs from
the rules); 3 tool error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _path in (HERE, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

SEED = 20261114
N_CELL_LINES = 44
N_RANDOM_LINES = 6
EXPECTED_LINES = {"D-1": 868, "U-3": 2228, "U-6": 968}
"""Rules draft 2: H-1 868, H-3 2,228, H-4 968 (726 judged + 242 IND_LAS record)."""
EXPECTED_CELLS = {"D-1": 22, "U-3": 18, "U-6": 4}
RV85 = Path("06_analysis/02_control/s9/rev85")
RV84 = Path("06_analysis/02_control/s9/rev84")
U3_STUDIES = (
    ("slope", "finB2_harness.json", ("slope",)),
    ("h9", "finB2_h9.json", ("h9",)),
    ("h6", "finB2_harness.json", ("h6",)),
    ("g6", "finB2_p0.json", ("g6",)),
    ("g8", "finB2_p0.json", ("g8",)),
    ("p3b", "finB2_p0.json", ("p3b",)),
    ("x426b", "finB2_x426b.json", ("x426b",)),
    ("C", "fin_x426_C.json", None),
    ("D", "fin_x426_D.json", None),
)
"""(study, key file under ``rev85/``, fix-candidates suite filter): ``resume_k1_steps``
H-3 commands, pad B."""
U6_KEY_FILES = ((RV84 / "fin2_b5_wide_official.json", "B"), (RV84 / "fin_b5_main.json", None))
U6_CONTROLLERS = ("C2", "ABL", "IND", "IND_LAS")
SETTINGS = ("V0", "VB")


class InputError(Exception):
    """A population that differs from the rules, or an output that exists (exit 2)."""


def d1_lines() -> list[dict]:
    import run_v5

    return [{"bundle": "D-1", "cell": f"D-1|{job['d1']['key'].split('|')[1]}|{job['setting']}",
             "setting": job["setting"], "key": job["d1"]["key"],
             "eps": float(job.get("eps", 0.0)), "controller": "C2"}
            for job in run_v5.batch_jobs("d1")]


def u3_lines(data_root: Path) -> list[dict]:
    import v5_rerun

    lines = []
    for study, file_name, suites in U3_STUDIES:
        keys = v5_rerun.ids_from(data_root / RV85 / file_name, "B", suites)
        for setting in SETTINGS:
            lines += [{"bundle": "U-3", "cell": f"U-3|{study}|{setting}", "setting": setting,
                       "key": key, "eps": None, "controller": "C2", "study": study}
                      for key in keys]
    return lines


def u6_lines(data_root: Path) -> list[dict]:
    import v5_rerun

    cases: list[str] = []
    for relative, pad in U6_KEY_FILES:
        cases += v5_rerun.ids_from(data_root / relative, pad)
    return [{"bundle": "U-6", "cell": f"U-6|{controller}|VB", "setting": "VB", "key": case,
             "eps": None, "controller": controller}
            for controller in U6_CONTROLLERS for case in cases]


def population(data_root: Path) -> list[dict]:
    """The 4,064 lines.

    Raises:
        InputError: A bundle's line or cell count differs from the rules.
    """
    lines = d1_lines() + u3_lines(data_root) + u6_lines(data_root)
    for bundle, expected in EXPECTED_LINES.items():
        found = [line for line in lines if line["bundle"] == bundle]
        cells = {line["cell"] for line in found}
        if len(found) != expected or len(cells) != EXPECTED_CELLS[bundle]:
            raise InputError(f"{bundle}: {len(found)} lines / {len(cells)} cells, rules "
                             f"{expected} / {EXPECTED_CELLS[bundle]}")
    identities = [_identity(line) for line in lines]
    if len(set(identities)) != len(identities):
        raise InputError("two population lines share one identity (bundle, cell, key, eps, "
                         "controller)")
    return lines


def _identity(line: dict) -> tuple:
    return (line["bundle"], line["cell"], line["key"], line["eps"], line["controller"])


def select(lines: list[dict], seed: int = SEED) -> list[dict]:
    """The 50 lines (module docstring steps 1 .. 3)."""
    rng = np.random.default_rng(seed)
    units: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for line in lines:
        units[(line["cell"], line["key"])].append(line)
    by_cell: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for unit in sorted(units):
        by_cell[unit[0]].append(unit)
    chosen = [by_cell[cell][int(rng.integers(0, len(by_cell[cell])))] for cell in sorted(by_cell)]
    rest = sorted(set(units) - set(chosen))
    picks = rng.choice(len(rest), size=N_RANDOM_LINES, replace=False)
    chosen += [rest[int(index)] for index in picks]
    sample = []
    for unit in chosen:
        variants = sorted(units[unit], key=lambda line: (line["eps"] is not None, line["eps"]))
        sample.append(variants[int(rng.integers(0, len(variants)))])
    return sorted(sample, key=lambda line: (line["cell"], line["key"], line["eps"] or 0.0))


def canonical_sha256(sample: list[dict]) -> str:
    text = json.dumps(sample, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, default=ROOT,
                        help="folder holding 06_analysis/02_control/s9/rev84, rev85 (default: "
                             "this checkout)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    try:
        if args.out.exists():
            raise InputError(f"{args.out} exists (never overwritten)")
        lines = population(args.data_root)
        sample = select(lines)
    except (InputError, FileNotFoundError) as exc:
        print(json.dumps({"status": "input_error", "reason": str(exc)}))
        return 2
    except Exception:  # noqa: BLE001  any other failure is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "tool_error"}))
        return 3
    cells = {line["cell"] for line in lines}
    if len(sample) != N_CELL_LINES + N_RANDOM_LINES or {s["cell"] for s in sample} != cells:
        print(json.dumps({"status": "tool_error", "reason": "the sample misses a cell"}))
        return 3
    document = {"rule": "v5paper_imua_rules_draft.md revision 10, 3 identity gate 1",
                "seed": SEED, "population_lines": len(lines), "cells": len(cells),
                "sample_lines": len(sample), "sample_sha256": canonical_sha256(sample),
                "sample": sample}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(document, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "sample_lines": len(sample),
                      "sample_sha256": document["sample_sha256"], "out": str(args.out)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
