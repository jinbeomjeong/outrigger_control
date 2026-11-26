"""436.9 edition 8 selection-used keys (``jp3_remedy_spec_v8_rules.md`` 5.2, 5.3, 13 13; control-
expert decision 2026-11-26 3.3, audit M-1): the census record "선택 사용 키 / 그 밖".

The run_v5 jobs of the P8-9, P8-9' and P8-14 raw lines (``SOURCES``, each sha256 pinned) with
their plant mapped to the census setting (``PLANT_TO_CENSUS``: VBM -> VBN, VBMslow -> VBNslow,
LSM4 -> LSN4; another plant is refused), the probe arm prefix dropped, ``mask`` / ``t4h_dir``
left out and duplicates removed (``run_v5.job_key``, sorted). r79 lines (no ``job``) are skipped
and counted. Every job is then matched to the sealed census key file (``census_keys_ed8.json``,
sha256 pinned) by setting **and** plain job: ``unit:<stage>`` (a census unit: C-J VBN, C-S
judged setting, C-D VBN, C-G), ``line:<stage> <role>`` (a census line that is no unit) or
``absent``. The counts must be the decided ones (``EXPECTED``); otherwise nothing is written.

Only job keys are read from the raw lines (no judged value is read or printed).

======  ==============================================================================
exit    meaning
======  ==============================================================================
0       written (``--out`` and the ``SHA256SUMS`` beside it)
2       input error: an existing ``--out`` or ``SHA256SUMS``, a missing source, another
        sha256, an unknown plant, other counts than ``EXPECTED``
3       tool error
======  ==============================================================================

Usage (dynamics-dev or python-dev ``python.exe -I -B``; ``--root`` = the main checkout):
  python -I -B 04_scripts/04_hydraulic/coupled/ed8_selection_keys.py --root <main checkout>
      --out <main>/06_analysis/02_control/j_p3_cause/ed8_design/keys_selection_ed8/
      selection_keys_ed8.json
The stdout's last line is JSON with ``status``, the counts, the sha256 and the path.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from collections import Counter
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

EXIT_WRITTEN, EXIT_INPUT, EXIT_TOOL = 0, 2, 3
DESIGN = "06_analysis/02_control/j_p3_cause/ed8_design"
SOURCES = {
    "P8-9": (f"{DESIGN}/control_early_handover/probe_8a2a52ce/raw/runs.jsonl",
             "3c0979f57000dd2236908d0e08df4fa6776e16a7d58458701ccae10345fd6aeb"),
    "P8-9p": (f"{DESIGN}/control_early_handover/probe_8a2a52ce/h3p/raw/runs.jsonl",
              "06b9d8fcb40f44d054f7fbfda922f5032c096c9750974183457d0fa7064b95e5"),
    "P8-14": (f"{DESIGN}/control_level_deadlock/probe_8a2a52ce/raw/runs.jsonl",
              "89efe66fc521f6d58c8c90304a9258747eef45d422ef43666a53f5ddd7fa9418"),
}
"""Spec v8 header table: the three probe raw files (sha256)."""
CENSUS_KEYS = (f"{DESIGN}/keys_seal_41e107e9/census_keys_ed8.json",
               "278b332f694405d5f9be432467e294b64492d5ffd638a76986e819460c88c535")
PLANT_TO_CENSUS = {"VBM": "VBN", "VBMslow": "VBNslow", "LSM4": "LSN4"}
RUNTIME_JOB_KEYS = ("setting", "mask", "t4h_dir")
UNIT_ROLES = {("C-J", "VBN"), ("C-D", "VBN")}
"""(stage, setting) of the census lines that are units besides every C-S ``judged_vs_V0``
line and every C-G line (``jp3_ed8_judge``: C-J (i) units, C-D VBN units)."""
EXPECTED = {"jobs": 23, "unit_matches": 18,
            "by_stage": {"C-J": 11, "C-S": 1, "C-D": 0, "C-G": 6},
            "non_unit_census_lines": 1, "absent_from_census": 4,
            "r79_lines_skipped": {"P8-9": 0, "P8-9p": 0, "P8-14": 13}}
"""Control-expert decision 3.2 / 3.3 (counted on the raw job keys only)."""
RULE = "jp3_remedy_spec_v8_rules.md 5.2, 5.3, 13 13 (selection-used keys, record)"


class InputError(ValueError):
    """An input the generator refuses (exit 2)."""


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def checked_path(root: Path, source: tuple[str, str]) -> Path:
    path = Path(root) / source[0]
    if not path.is_file():
        raise InputError(f"missing source {source[0]}")
    if sha256_of(path) != source[1]:
        raise InputError(f"{source[0]}: another sha256 than {source[1][:12]}")
    return path


def raw_jobs(path: Path) -> Iterator[dict | None]:
    """The ``job`` of every raw line (None for a line without one: an r79 line)."""
    with Path(path).open(encoding="utf-8") as handle:
        for text in handle:
            if text.strip():
                job = json.loads(text).get("job")
                yield job if isinstance(job, dict) else None


def census_job(job: dict) -> tuple[dict, str]:
    """(the run_v5 job with its census setting, the probe arm) of one probe job.

    Raises:
        InputError: A plant outside :data:`PLANT_TO_CENSUS`.
    """
    arm, _, plant = str(job.get("setting")).rpartition("-")
    if plant not in PLANT_TO_CENSUS:
        raise InputError(f"plant {plant!r} has no census setting")
    plain = {key: value for key, value in job.items() if key not in RUNTIME_JOB_KEYS}
    return {**plain, "setting": PLANT_TO_CENSUS[plant]}, arm


def collect_jobs(root: Path) -> tuple[dict[str, dict], dict[str, int]]:
    """``job_key -> {"job", "sources", "probe_arms"}`` over the three sources and the r79
    lines skipped per source."""
    import run_v5

    entries: dict[str, dict] = {}
    skipped: dict[str, int] = {}
    for name, source in SOURCES.items():
        skipped[name] = 0
        for job in raw_jobs(checked_path(root, source)):
            if job is None:
                skipped[name] += 1
                continue
            mapped, arm = census_job(job)
            entry = entries.setdefault(run_v5.job_key(mapped),
                                       {"job": mapped, "sources": set(), "probe_arms": set()})
            entry["sources"].add(name)
            entry["probe_arms"].add(arm)
    return entries, skipped


def is_census_unit(line: dict) -> bool:
    stage, setting = line["stage"], line["job"]["setting"]
    if stage == "C-S":
        return line.get("role") == "judged_vs_V0"
    return stage == "C-G" or (stage, setting) in UNIT_ROLES


def census_role(job: dict, census: dict[tuple[str, str], dict]) -> str:
    import ed8_key_lists as keys

    line = census.get((job["setting"], keys.plain_job_key(job)))
    if line is None:
        return "absent"
    if is_census_unit(line):
        return f"unit:{line['stage']}"
    return f"line:{line['stage']} {line.get('role')}"


def selection_document(root: Path) -> dict:
    """The selection-key document (sorted, the counts checked against :data:`EXPECTED`).

    Raises:
        InputError: As :func:`checked_path` / :func:`census_job`, or other counts.
    """
    import ed8_key_lists as keys

    census_doc = json.loads(checked_path(root, CENSUS_KEYS).read_text(encoding="utf-8"))
    census = {(line["job"]["setting"], keys.plain_job_key(line["job"])): line
              for line in census_doc["lines"]}
    entries, skipped = collect_jobs(root)
    rows = []
    for key in sorted(entries):
        entry = entries[key]
        rows.append({"job_key": key, "sources": sorted(entry["sources"]),
                     "probe_arms": sorted(entry["probe_arms"]),
                     "census_role": census_role(entry["job"], census)})
    roles = Counter(row["census_role"] for row in rows)
    by_stage = {stage: roles.get(f"unit:{stage}", 0) for stage in ("C-J", "C-S", "C-D", "C-G")}
    counted = {"jobs": len(rows), "unit_matches": sum(by_stage.values()), "by_stage": by_stage,
               "non_unit_census_lines": sum(n for role, n in roles.items()
                                            if role.startswith("line:")),
               "absent_from_census": roles.get("absent", 0), "r79_lines_skipped": skipped}
    if counted != EXPECTED:
        raise InputError(f"counts {counted} are not the decided {EXPECTED}")
    return {"rule": RULE,
            "sources": {name: {"path": path, "sha256": sha} for name, (path, sha)
                        in SOURCES.items()},
            "census_keys_sha256": CENSUS_KEYS[1], "plant_to_census": dict(PLANT_TO_CENSUS),
            "r79_lines_skipped": skipped,
            "jobs": [entries[key]["job"] for key in sorted(entries)],
            "entries": rows, "expected": counted}


def document_bytes(document: dict) -> bytes:
    """UTF-8, LF, sorted keys, indent 1, a trailing newline (the writer and the test)."""
    return (json.dumps(document, indent=1, sort_keys=True, ensure_ascii=False)
            + "\n").encode("utf-8")


def write_new(out: Path, data: bytes) -> str:
    """``out`` and its folder's ``SHA256SUMS`` (both new); returns the sha256."""
    sums = out.parent / "SHA256SUMS"
    if out.exists() or sums.exists():
        raise InputError(f"{out} or {sums} exists (never overwritten)")
    out.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(data).hexdigest()
    with out.open("xb") as handle:
        handle.write(data)
    with sums.open("xb") as handle:
        handle.write(f"{digest} *{out.name}\n".encode())
    return digest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, required=True, help="the checkout with the sources")
    parser.add_argument("--out", type=Path, required=True, help="the key file (a new path)")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return EXIT_INPUT if exc.code else EXIT_WRITTEN
    try:
        document = selection_document(args.root)
        digest = write_new(args.out, document_bytes(document))
    except InputError as exc:
        print(json.dumps({"status": "input_error", "reason": str(exc)}))
        return EXIT_INPUT
    except Exception:  # noqa: BLE001 - every unexpected exception is a tool error (exit 3)
        traceback.print_exc()
        print(json.dumps({"status": "error"}))
        return EXIT_TOOL
    print(json.dumps({"status": "written", **document["expected"], "sha256": digest,
                      "out": str(args.out)}))
    return EXIT_WRITTEN


if __name__ == "__main__":
    sys.exit(main())
