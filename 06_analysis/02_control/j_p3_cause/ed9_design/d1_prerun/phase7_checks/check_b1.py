"""Synthetic checks of compare_selection.py --expect-run-commit-change (audit audit_c9c B-1)."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import compare_selection as cs  # noqa: E402

C9P = "15d3a4a4f0d3244c242e98856d2228160d090b2d"
C9C = "a756d5cc0d3656bc3fde6eabe9a33903310dcecb"
CHECKS = []


def check(name: str, condition: bool) -> None:
    CHECKS.append((name, bool(condition)))


def report(rows: Path, run_commit: str | None, **changes) -> dict:
    out = {"status": "frozen", "layers": {"N": {"k": 3}}, "rule_set": "ed9",
           "spec_sha256": "<X>", "design_reading": True, "rule": "r", "judge_code": {},
           "command": "stage5",
           "inputs": {"v0_rows": [{"outputs": [{"path": str(rows), "sha256": "x"}]}]}}
    if run_commit is not None:
        out["run_commit"] = run_commit
    out.update(changes)
    return out


def run(tmp: Path, name: str, reference: dict, new: dict, *extra: str) -> tuple[int, dict]:
    ref, new_path, out = tmp / f"{name}_r.json", tmp / f"{name}_n.json", tmp / f"{name}_o.json"
    ref.write_text(json.dumps(reference), encoding="utf-8")
    new_path.write_text(json.dumps(new), encoding="utf-8")
    code = cs.main(["--reference", str(ref), "--new", str(new_path), *extra, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}


def main() -> None:
    with tempfile.TemporaryDirectory(dir=sys.argv[2]) as name:
        tmp = Path(name)
        rows = tmp / "rows.jsonl"
        rows.write_text(json.dumps({"job": {"case": "R12"}}) + "\n", encoding="utf-8")
        change = ["--expect-run-commit-change", C9P, C9C]
        code, out = run(tmp, "a", report(rows, C9P), report(rows, C9C))
        check("without the option the run_commit change differs",
              code == 1 and out["differing_paths"] == ["run_commit"])
        code, out = run(tmp, "b", report(rows, C9P), report(rows, C9C), *change)
        check("the expected change leaves run_commit out", code == 0
              and "run_commit" in out["excluded_keys"] and out["run_commit_problem"] is None)
        code, out = run(tmp, "c", report(rows, C9P), report(rows, C9P), *change)
        check("no change where one is expected differs", code == 1
              and out["run_commit_problem"] is not None)
        code, out = run(tmp, "d", report(rows, C9C), report(rows, C9P), *change)
        check("the reversed change differs", code == 1)
        code, out = run(tmp, "e", report(rows, None), report(rows, C9C), *change)
        check("a missing reference run_commit differs", code == 1)
        code, out = run(tmp, "f", report(rows, C9P), report(rows, C9C, layers={"N": {"k": 2}}),
                        *change)
        check("another value still differs with the option", code == 1
              and out["differing_paths"] == ["layers.N.k"])
        code, _ = run(tmp, "g", report(rows, C9P), report(rows, C9C),
                      "--expect-run-commit-change", C9P[:8], C9C)
        check("a short commit is an argument error (exit 2)", code == 2)
        code, out = run(tmp, "h", report(rows, C9C), report(rows, C9C))
        check("same run_commit without the option is identical", code == 0)
    for label, is_ok in CHECKS:
        print(("ok  " if is_ok else "FAIL"), label)
    print(json.dumps({"checks": len(CHECKS), "failed": sum(not ok for _, ok in CHECKS)}))


if __name__ == "__main__":
    main()
