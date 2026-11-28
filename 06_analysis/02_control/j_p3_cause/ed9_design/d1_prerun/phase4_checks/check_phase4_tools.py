"""Synthetic checks of the phase 4 changes to the d1_prerun scripts (not project tests):
compare_identity ``--expect-switch same``, compare_selection.py, scan_d1_step_rows exit 1."""
import json
import sys
import tempfile
from pathlib import Path

SCRIPTS = Path(sys.argv[1])
sys.path.insert(0, str(SCRIPTS))
import compare_identity as ci  # noqa: E402
import compare_selection as cs  # noqa: E402
import scan_d1_step_rows as rows_scan  # noqa: E402

CHECKS = []
ON = {"imu_residual_median_check": True}
TAG = "final_C4G2_LAS_K1_CM"


def check(name: str, condition: bool) -> None:
    CHECKS.append((name, bool(condition)))


def line(offset: float, *, tag=TAG, settings=ON, sha="a") -> dict:
    row = {"job": {"case": "R12", "offset_s": offset, "setting": "V0", "mask": 65535},
           "commands_sha256": sha * 64, "final_phase": "ready", "event_output": {}}
    if tag is not None:
        row["controller_tag"] = tag
    if settings is not None:
        row["d1_settings"] = settings
    return row


def write(folder: Path, name: str, rows: list[dict]) -> Path:
    path = folder / name
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    return path


def check_same_switch(tmp: Path) -> None:
    stored = write(tmp, "r3b.jsonl", [line(0.1), line(0.2)])
    replay = write(tmp, "s5.jsonl", [line(0.1), line(0.2)])
    out = tmp / "c1.json"
    check("same: a replay of the same switch is identical",
          ci.main(["--stored", str(stored), "--new", str(replay), "--expect-switch", "same",
                   "--with-d1-reasons", "--out", str(out)]) == 0)
    no_record = write(tmp, "s5b.jsonl", [line(0.1, settings=None), line(0.2)])
    check("same: a line without d1_settings differs",
          ci.main(["--stored", str(stored), "--new", str(no_record), "--expect-switch", "same",
                   "--out", str(tmp / "c2.json")]) == 1)
    off_tag = write(tmp, "s5c.jsonl", [line(0.1, tag="final_C4G2_LAS_K1"), line(0.2)])
    check("same: another tag differs",
          ci.main(["--stored", str(stored), "--new", str(off_tag), "--expect-switch", "same",
                   "--out", str(tmp / "c3.json")]) == 1)


def selection(rows_paths: list[Path], **changes) -> dict:
    report = {"status": "frozen", "layers": {"N": {"n": 312, "k": 3}}, "slot_layers": {"a": "N"},
              "spec_sha256": "<X>", "design_reading": True, "rule": "r", "judge_code": {},
              "command": "stage5",
              "inputs": {"keys": {"sha256": "k"}, "v0_rows": [
                  {"step_done": "d", "outputs": [{"path": str(p), "sha256": "x"}]}
                  for p in rows_paths]}}
    report.update(changes)
    return report


def run_selection(tmp: Path, name: str, reference: dict, new: dict, *extra: str) -> int:
    ref_path, new_path = tmp / f"{name}_ref.json", tmp / f"{name}_new.json"
    ref_path.write_text(json.dumps(reference), encoding="utf-8")
    new_path.write_text(json.dumps(new), encoding="utf-8")
    return cs.main(["--reference", str(ref_path), "--new", str(new_path), *extra,
                    "--out", str(tmp / f"{name}_out.json")])


def check_selection(tmp: Path) -> None:
    rows_a = write(tmp, "a.jsonl", [line(0.1), line(0.2)])
    rows_b = write(tmp, "b.jsonl", [line(0.2), line(0.1)])  # same jobs, other order and folder
    reference = selection([rows_a])
    new = selection([rows_b], spec_sha256="0" * 64, design_reading=None, rule="r2",
                    judge_code={"head": "h"}, command="stage5")
    new.pop("design_reading")
    check("selection: equal outside the left-out keys",
          run_selection(tmp, "s1", reference, new, "--expect-status", "frozen") == 0)
    other_k = selection([rows_b], layers={"N": {"n": 312, "k": 2}})
    check("selection: another k differs", run_selection(tmp, "s2", reference, other_k) == 1)
    rows_c = write(tmp, "c.jsonl", [line(0.1), line(0.3)])
    check("selection: other input jobs differ",
          run_selection(tmp, "s3", reference, selection([rows_c])) == 1)
    check("selection: another status differs from the expected one",
          run_selection(tmp, "s4", reference, selection([rows_b], status="stop"),
                        "--expect-status", "frozen") == 1)
    rows_twice = write(tmp, "d.jsonl", [line(0.1), line(0.1)])
    check("selection: a job twice is not judgeable",
          run_selection(tmp, "s5", reference, selection([rows_twice])) == 2)
    check("selection: a missing rows file is not judgeable",
          run_selection(tmp, "s6", reference, selection([tmp / "none.jsonl"])) == 2)
    report = json.loads((tmp / "s2_out.json").read_text(encoding="utf-8"))
    check("selection: only key paths are reported", report["differing_paths"] == ["layers.N.k"])


def check_scan(tmp: Path) -> None:
    empty = write(tmp, "empty.jsonl", [])
    check("scan: 0 lines exits 1", rows_scan.main(["--rows", str(empty), "--group", "g",
                                                  "--out", str(tmp / "e.json")]) == 1)
    error = write(tmp, "error.jsonl", [{"job": {"case": "R12"}, "error": "x"}, line(0.1)])
    check("scan: an error line exits 1", rows_scan.main(["--rows", str(error), "--group", "g",
                                                        "--out", str(tmp / "f.json")]) == 1)
    good = write(tmp, "good.jsonl", [line(0.1)])
    check("scan: a clean file exits 0", rows_scan.main(["--rows", str(good), "--group", "g",
                                                       "--out", str(tmp / "g.json")]) == 0)


def main() -> None:
    with tempfile.TemporaryDirectory(dir=sys.argv[2]) as name:
        tmp = Path(name)
        for step in (check_same_switch, check_selection, check_scan):
            folder = tmp / step.__name__
            folder.mkdir()
            step(folder)
    for name, is_ok in CHECKS:
        print(("ok  " if is_ok else "FAIL"), name)
    print(json.dumps({"checks": len(CHECKS), "failed": sum(not ok for _, ok in CHECKS)}))


if __name__ == "__main__":
    main()
