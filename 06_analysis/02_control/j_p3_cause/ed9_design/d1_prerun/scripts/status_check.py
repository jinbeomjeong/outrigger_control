"""Edition 9 pre-seal 2 (spec v9 draft 2, 7.5.2 "명령표 판독" 1; re-audit 4 M4-2): check the
``status`` and the count cells of the comparison reports against an expected table, without
printing or writing any report value.

7.5.2 reading 1: the C9'' comparisons are judged by each report's ``status`` and the counts
the 7.5.1 conditions name, not by the exit code alone (``compare_identity`` exits 0 for both
``identical`` and ``as_expected``). This tool reads the reports a table names, compares each
named cell (a dotted key path such as ``status`` or ``counts.compared``) with the table's
expected value, and writes per cell only whether it matched.

Expected table (JSON, ``expected_status_r2.json``)::

    {"schema": "ed9_status_check/1",
     "rows": [{"name": "c1", "report": "c1.json", "basis": "<rule lines>",
               "cells": {"status": "identical", "counts.compared": 1356, ...}}, ...]}

``report`` is a path relative to ``--reports-root`` (no absolute path, no ``..``). Rows are
checked in table order; ``--through <name>`` checks the rows up to and including that row
(the runner calls the tool after each stage). Equality is exact JSON equality (``1`` is not
``1.0`` and not ``true``).

Output (``--out``, a new file; an existing one is refused): the expected table's and every
report's sha256, and per row and cell ``match`` true / false, or ``null`` with a problem when
the report or the cell is missing. No actual value is written or printed, not even for a
mismatch. The stdout's last line is JSON with ``status``, counts, the names of mismatched
cells and ``out``.

Usage (python-dev ``python.exe -I -B``)::

    python status_check.py --expected <expected_status_r2.json> --reports-root <$R\\cmp>
        [--through <row name>] --out <status_check.json>

Exit codes:

====  ===============  =========================================================================
exit  status           meaning
====  ===============  =========================================================================
0     ``match``        every checked cell equals its expected value
1     ``mismatch``     a cell differs; every report and cell was found
2     ``input_error``  a report or a cell is missing (report written), or the table is invalid,
                       ``--through`` names no row, ``--out`` exists (nothing written)
3     ``error``        a tool error
====  ===============  =========================================================================
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

EXIT_MATCH, EXIT_MISMATCH, EXIT_INPUT, EXIT_ERROR = 0, 1, 2, 3
TABLE_SCHEMA = "ed9_status_check/1"
RULE = ("spec v9 draft 2 7.5.2 '명령표 판독' 1, re-audit 4 M4-2 (module docstring); "
        "values are never written")
MISSING = object()
"""Sentinel of a key path that is not in the report (distinct from a JSON null)."""


class InputError(ValueError):
    """An invalid table, an unknown ``--through`` row or an existing ``--out``."""


@dataclass(frozen=True)
class ExpectedRow:
    name: str
    report: str
    basis: str
    cells: dict


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True)


def _checked_report_path(report: object, row_name: str) -> str:
    if not isinstance(report, str) or not report:
        raise InputError(f"row {row_name}: 'report' must be a non-empty string")
    relative = Path(report)
    if relative.is_absolute() or relative.drive or ".." in relative.parts:
        raise InputError(f"row {row_name}: 'report' must be relative to --reports-root "
                         "without '..'")
    return report


def _parsed_row(raw: object, index: int) -> ExpectedRow:
    if not isinstance(raw, dict):
        raise InputError(f"row {index}: not an object")
    name = raw.get("name")
    if not isinstance(name, str) or not name:
        raise InputError(f"row {index}: 'name' must be a non-empty string")
    cells = raw.get("cells")
    if not isinstance(cells, dict) or not cells:
        raise InputError(f"row {name}: 'cells' must be a non-empty object")
    if any(not isinstance(cell, str) or not cell for cell in cells):
        raise InputError(f"row {name}: every cell name must be a non-empty string")
    basis = raw.get("basis")
    if not isinstance(basis, str) or not basis:
        raise InputError(f"row {name}: 'basis' (the rule lines of the expected values) "
                         "is required")
    return ExpectedRow(name=name, report=_checked_report_path(raw.get("report"), name),
                       basis=basis, cells=dict(cells))


def load_table(path: Path) -> list[ExpectedRow]:
    """The rows of an expected table, in table order.

    Raises:
        InputError: A missing or unreadable file, another schema, a malformed row, or a
            repeated row name or report path.
    """
    if not path.is_file():
        raise InputError(f"expected table missing: {path}")
    try:
        table = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InputError(f"expected table is not JSON: {path}") from exc
    if not isinstance(table, dict) or table.get("schema") != TABLE_SCHEMA:
        raise InputError(f"expected table schema is not {TABLE_SCHEMA}")
    raw_rows = table.get("rows")
    if not isinstance(raw_rows, list) or not raw_rows:
        raise InputError("expected table has no rows")
    rows = [_parsed_row(raw, index) for index, raw in enumerate(raw_rows)]
    for field in ("name", "report"):
        values = [getattr(row, field) for row in rows]
        if len(set(values)) != len(values):
            raise InputError(f"expected table repeats a row {field}")
    return rows


def rows_through(rows: list[ExpectedRow], through: str | None) -> list[ExpectedRow]:
    """The rows up to and including ``through`` (all rows without it)."""
    if through is None:
        return rows
    names = [row.name for row in rows]
    if through not in names:
        raise InputError(f"--through {through!r} names no row of the expected table")
    return rows[: names.index(through) + 1]


def value_at(document: object, cell: str) -> object:
    """The value at a dotted key path, or :data:`MISSING`."""
    current = document
    for key in cell.split("."):
        if not isinstance(current, dict) or key not in current:
            return MISSING
        current = current[key]
    return current


def _read_report(path: Path) -> tuple[dict | None, str | None]:
    """(the report, None) or (None, the problem); the problem text holds no report value."""
    if not path.is_file():
        return None, "report missing"
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None, "report is not JSON"
    if not isinstance(document, dict):
        return None, "report is not a JSON object"
    return document, None


def check_row(row: ExpectedRow, reports_root: Path) -> dict:
    """One row's cell results; ``match`` is None where the report or the cell is missing."""
    path = reports_root / row.report
    document, problem = _read_report(path)
    record = {"name": row.name, "report": row.report, "basis": row.basis,
              "sha256": _sha256(path) if path.is_file() else None, "problem": problem}
    cells = []
    for cell, expected in row.cells.items():
        if document is None:
            cells.append({"cell": cell, "match": None, "problem": problem})
            continue
        actual = value_at(document, cell)
        if actual is MISSING:
            cells.append({"cell": cell, "match": None, "problem": "cell missing"})
        else:
            cells.append({"cell": cell, "match": _canonical(actual) == _canonical(expected)})
    record["cells"] = cells
    found = [entry["match"] for entry in cells]
    record["row_match"] = None if None in found else all(found)
    return record


def _summary(records: list[dict]) -> dict:
    cells = [(record["name"], entry) for record in records for entry in record["cells"]]
    mismatched = [f"{name}:{entry['cell']}" for name, entry in cells if entry["match"] is False]
    unresolved = [f"{name}:{entry['cell']}" for name, entry in cells if entry["match"] is None]
    status = "match"
    if unresolved:  # a missing report or cell outranks a mismatch (exit 2, not 1)
        status = "input_error"
    elif mismatched:
        status = "mismatch"
    return {"status": status,
            "counts": {"rows": len(records), "cells": len(cells),
                       "matched": sum(entry["match"] is True for _, entry in cells),
                       "mismatched": len(mismatched), "unresolved": len(unresolved),
                       "missing_reports": sum(record["problem"] is not None
                                              for record in records)},
            "mismatched_cells": mismatched, "unresolved_cells": unresolved}


def check(args: argparse.Namespace) -> dict:
    started = _now()
    rows = rows_through(load_table(args.expected), args.through)
    records = [check_row(row, args.reports_root) for row in rows]
    summary = _summary(records)
    return {"tool": "status_check", "rule": RULE, "started_at": started,
            "finished_at": _now(),
            "inputs": {"expected": {"path": str(args.expected),
                                    "sha256": _sha256(args.expected)},
                       "reports_root": str(args.reports_root), "through": args.through,
                       "tool_sha256": _sha256(Path(__file__))},
            **summary, "rows": records}


EXIT_OF_STATUS = {"match": EXIT_MATCH, "mismatch": EXIT_MISMATCH, "input_error": EXIT_INPUT}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--expected", type=Path, required=True,
                        help="expected table JSON (schema ed9_status_check/1)")
    parser.add_argument("--reports-root", type=Path, required=True,
                        help="folder the table's report paths are relative to")
    parser.add_argument("--through", default=None,
                        help="check the rows up to and including this row name")
    parser.add_argument("--out", type=Path, required=True,
                        help="a new report file (an existing one is refused, exit 2)")
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        if args.out.exists():
            raise InputError(f"{args.out} exists (never rewritten)")
        if not args.reports_root.is_dir():
            raise InputError(f"--reports-root is not a folder: {args.reports_root}")
        report = check(args)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1, ensure_ascii=False)
        print(json.dumps({"status": report["status"], "counts": report["counts"],
                          "mismatched_cells": report["mismatched_cells"],
                          "unresolved_cells": report["unresolved_cells"],
                          "out": str(args.out)}))
        return EXIT_OF_STATUS[report["status"]]
    except SystemExit as exc:  # argparse: an argument error is an input error
        return EXIT_INPUT if exc.code else EXIT_MATCH
    except InputError as exc:
        print(json.dumps({"status": "input_error", "reason": str(exc)}))
        return EXIT_INPUT
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
