"""Edition 9 P9-S5 step (4) (spec v9 draft 12.1, Y9-1): two ``stage5`` reports
(``ho_k_selection.json``) of the same judge reading are equal outside the keys a re-judgement
may change.

Left out: :data:`EXCLUDED_KEYS` (spec v9 draft 11.2: ``spec_sha256``, ``design_reading``,
``rule``, ``judge_code``, ``command``) and ``inputs``. Of ``inputs`` only the job sets are
compared: every file of ``inputs.v0_rows[*].outputs[*].path`` is read and its job keys (the job
without ``mask`` / ``t4h_dir``) are pooled per report; the two pools must be equal sets with no
job twice. Everything else (``status``, ``layers``, ``aa_summary``, ``first_aliases``,
``identity_defects``, ``slot_layers``, ``aa_pairs``, ``aa_breakdown`` ...) must be equal JSON.

No value is printed or written: the report names the differing key paths only.

Usage (python-dev ``python.exe -I -B``)::

    python compare_selection.py --reference <R4 ho_k_selection.json>
        --new <stage 5 ho_k_selection.json> [--expect-status frozen] --out <report.json>

Exit codes:

====  =================  ===================================================================
exit  status             meaning
====  =================  ===================================================================
0     ``identical``      equal outside the left-out keys, the same job sets (and the expected
                         status when ``--expect-status``)
1     ``differs``        a differing key path, other job sets, or another status
2     ``not_judgeable``  a missing report or input rows file, a job twice, 0 jobs, an existing
                         ``--out``
3     ``error``          a tool error
====  =================  ===================================================================
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

EXIT_IDENTICAL, EXIT_DIFFERS, EXIT_NOT_JUDGEABLE, EXIT_ERROR = 0, 1, 2, 3
EXCLUDED_KEYS = ("spec_sha256", "design_reading", "rule", "judge_code", "command")
INPUTS_KEY = "inputs"
RUN_ONLY_JOB_FIELDS = ("mask", "t4h_dir")
MAX_LISTED_PATHS = 50


class InputError(ValueError):
    """A missing file, a job twice or an existing output."""


def _sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _read_json(path: Path) -> dict:
    if not Path(path).is_file():
        raise InputError(f"missing: {path}")
    return json.loads(Path(path).read_text(encoding="utf-8"))


def job_key(job: dict) -> str:
    return json.dumps({k: v for k, v in job.items() if k not in RUN_ONLY_JOB_FIELDS},
                      sort_keys=True)


def input_job_set(report: dict, name: str) -> set[str]:
    """The job keys of every ``inputs.v0_rows`` output file of a report.

    Raises:
        InputError: No input file listed, a file missing, or a job twice.
    """
    paths = [Path(output["path"]) for step in (report.get(INPUTS_KEY) or {}).get("v0_rows") or []
             for output in step.get("outputs") or []]
    if not paths:
        raise InputError(f"{name}: no inputs.v0_rows outputs")
    jobs: set[str] = set()
    for path in paths:
        if not path.is_file():
            raise InputError(f"{name}: input rows missing: {path}")
        with path.open(encoding="utf-8") as handle:
            for text in handle:
                if not text.strip():
                    continue
                key = job_key(json.loads(text).get("job") or {})
                if key in jobs:
                    raise InputError(f"{name}: a job twice in its input rows")
                jobs.add(key)
    return jobs


def differing_paths(left: object, right: object, path: str = "") -> Iterator[str]:
    """The key paths where two JSON values differ (a list compares item by item)."""
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(set(left) | set(right)):
            child = f"{path}.{key}" if path else str(key)
            if key not in left or key not in right:
                yield child
            else:
                yield from differing_paths(left[key], right[key], child)
        return
    if isinstance(left, list) and isinstance(right, list):
        if len(left) != len(right):
            yield f"{path}[len]"
            return
        for index, (a, b) in enumerate(zip(left, right, strict=True)):
            yield from differing_paths(a, b, f"{path}[{index}]")
        return
    if json.dumps(left, sort_keys=True) != json.dumps(right, sort_keys=True):
        yield path or "<root>"


def _compared_part(report: dict) -> dict:
    return {key: value for key, value in report.items()
            if key not in EXCLUDED_KEYS and key != INPUTS_KEY}


def compare(args: argparse.Namespace) -> dict:
    started = datetime.now().astimezone().isoformat(timespec="seconds")
    reference, new = _read_json(args.reference), _read_json(args.new)
    reference_jobs = input_job_set(reference, "reference")
    new_jobs = input_job_set(new, "new")
    if not reference_jobs or not new_jobs:
        raise InputError("0 input jobs")
    paths = list(differing_paths(_compared_part(reference), _compared_part(new)))
    is_same_jobs = reference_jobs == new_jobs
    is_status_ok = args.expect_status is None or new.get("status") == args.expect_status
    status = "identical" if not paths and is_same_jobs and is_status_ok else "differs"
    return {"rule": "spec v9 draft 12.1 step (4), Y9-1 (module docstring)",
            "started_at": started,
            "finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "inputs": {"reference": {"path": str(args.reference),
                                     "sha256": _sha256(args.reference)},
                       "new": {"path": str(args.new), "sha256": _sha256(args.new)}},
            "excluded_keys": [*EXCLUDED_KEYS, INPUTS_KEY], "status": status,
            "counts": {"differing_paths": len(paths), "reference_jobs": len(reference_jobs),
                       "new_jobs": len(new_jobs),
                       "jobs_only_reference": len(reference_jobs - new_jobs),
                       "jobs_only_new": len(new_jobs - reference_jobs)},
            "expect_status": args.expect_status, "status_as_expected": is_status_ok,
            "differing_paths": paths[:MAX_LISTED_PATHS],
            "differing_paths_listed": min(len(paths), MAX_LISTED_PATHS)}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--new", type=Path, required=True)
    parser.add_argument("--expect-status", default=None,
                        help="the new report's status (e.g. frozen); another one differs")
    parser.add_argument("--out", type=Path, required=True)
    return parser


EXIT_OF_STATUS = {"identical": EXIT_IDENTICAL, "differs": EXIT_DIFFERS}


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        if args.out.exists():
            raise InputError(f"{args.out} exists")
        report = compare(args)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1)
        print(json.dumps({"status": report["status"], "counts": report["counts"],
                          "out": str(args.out)}))
        return EXIT_OF_STATUS[report["status"]]
    except SystemExit as exc:
        return EXIT_NOT_JUDGEABLE if exc.code else EXIT_IDENTICAL
    except InputError as exc:
        print(json.dumps({"status": "not_judgeable", "reason": str(exc)}))
        return EXIT_NOT_JUDGEABLE
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
