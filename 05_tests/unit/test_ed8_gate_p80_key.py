"""P8-0 line key of the edition 8 gate judge T8'''' (``jp3_ed8_gate_judge.py``; spec v8 12
P8-0, ``control_p80p85.md`` 5, audit ``verif_p80p85_postjudge.md`` B-1 / M-1).

The P8-0 lines are joined by the producer's resume key ``run_v5.job_key`` (``setting`` names
the plant and stays in the key); the T8''' key ``row_identity`` dropped ``setting`` and folded
the 114 jobs into 27 keys. The synthetic lines follow the producer plan
``ed7_probe.probe_jobs(arms=("a2",), part="all")``; their hashes are made here. T-d reads the
pinned reference blob of ``e241638d`` (not blind) and never prints a hash.
"""
from __future__ import annotations

import ast
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED_DIR) not in sys.path:
    sys.path.insert(0, str(COUPLED_DIR))

import ed7_probe  # noqa: E402  (importing it switches nothing)
import jp3_ed8_gate_judge as gate  # noqa: E402
import run_v5  # noqa: E402

T8PPP_COMMIT = "2263b2461238da7f93eda147838c01c847315561"
"""T8''' (the parent of T8'''')."""
GATE_PATH = "04_scripts/04_hydraulic/coupled/jp3_ed8_gate_judge.py"
CHANGED_DEFINITIONS = frozenset({"judge_p80", "hash_table", "p80_job_key"})
"""The only top-level definitions T8'''' changes or adds (control_p80p85.md 5)."""
REFERENCE_BLOB = ("e241638d:06_analysis/02_control/j_p3_cause/j9_runs/b46bdf8f/repro_a2/"
                  "ed7_probe_a2.jsonl")
"""The pinned P8-0 reference (not in the C8 / T8 trees; the shared object store has it)."""
RUN_PATH_LIST = ROOT / "05_tests" / "data" / "ed8_run_path_modules_56849248.json"
PLAN_SETTINGS = {"P7-M-a2": 27, "P7-Mslow-a2": 27, "P7-Mfast-a2": 15, "P7-Mc005-a2": 15,
                 "P7-Mc04-a2": 15, "P7-L-a2": 15}
SHUFFLE_SEED = 20261127
EMPTY_BASIS = {"failures": [], "setting_defects": [], "not_judgeable": []}


def _git(*args: str) -> str:
    # check=True: a git failure fails the test (never read as "no change")
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True,
                          encoding="utf-8", timeout=300, check=True).stdout


def fake_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def plan_jobs() -> list[dict]:
    """The producer plan with the worker-only entries ``main`` adds."""
    return [{**job, "mask": 255, "t4h_dir": "x_t4h"}
            for job in ed7_probe.probe_jobs(arms=("a2",), part="all")]


def producer_line(job: dict, commands: str) -> dict:
    plant, arm = ed7_probe.split_setting_name(job["setting"])
    return {"job": dict(job), "commands_sha256": commands,
            "ed7_probe": {"plant": plant, "arm": arm,
                          "part": "d" if "event" in (job.get("twin") or {}) else "main"}}


def producer_lines() -> list[dict]:
    """114 lines, a different fake hash per producer job key."""
    return [producer_line(job, fake_hash(run_v5.job_key(job))) for job in plan_jobs()]


def shuffled(lines: list[dict]) -> list[dict]:
    copy = [json.loads(json.dumps(line)) for line in lines]
    random.Random(SHUFFLE_SEED).shuffle(copy)
    return copy


def pinned_reference_bytes() -> bytes:
    shown = subprocess.run(["git", "-C", str(ROOT), "show", REFERENCE_BLOB],
                           capture_output=True, timeout=300, check=False)
    assert shown.returncode == 0, "git show of the pinned P8-0 reference failed"
    is_pinned = hashlib.sha256(shown.stdout).hexdigest() == gate.P80_REFERENCE_SHA256
    assert is_pinned, "the reference blob is not the pinned P8-0 reference"  # no hash printed
    return shown.stdout


def jsonl_lines(data: bytes) -> list[dict]:
    return [json.loads(line) for line in data.decode("utf-8").splitlines() if line.strip()]


# ------------------------------------------------------------------------------ T-a
def test_p80_key_is_the_producer_job_key() -> None:
    jobs = plan_jobs()
    assert run_v5.RUNTIME_JOB_KEYS == ("mask", "t4h_dir")
    assert all(gate.p80_job_key(job) == run_v5.job_key(job) for job in jobs)
    assert len({gate.p80_job_key(job) for job in jobs}) == gate.P80_LINES
    assert dict(Counter(job["setting"] for job in jobs)) == PLAN_SETTINGS


def test_t8ppp_row_identity_folds_the_plan_into_27_keys() -> None:
    # regression record (audit B-1): the arm-pair key drops ``setting``, the plant of P8-0
    assert len({gate.row_identity(job) for job in plan_jobs()}) == 27


# ------------------------------------------------------------------------------ T-b
def test_producer_lines_against_a_shuffled_copy_pass() -> None:
    lines = producer_lines()
    report = gate.judge_p80(lines, shuffled(lines))
    assert report["status"] == "pass" and report["status_basis"] == EMPTY_BASIS
    assert report["jobs"] == report["run_jobs"] == report["equal"] == gate.P80_LINES
    assert report["missing"] == report["extra"] == report["differing"] == []
    assert report["run_line_problems"] == report["reference_line_problems"] == []
    assert report["reference_compared"] is True
    assert report["settings_reference"] == report["settings_run"] == PLAN_SETTINGS
    assert report["key"] == "run_v5.job_key (spec v8 12 P8-0)"


def test_one_mslow_d_key_hash_differs() -> None:
    lines = producer_lines()
    index = next(i for i, line in enumerate(lines)
                 if line["job"]["setting"] == "P7-Mslow-a2" and line["ed7_probe"]["part"] == "d")
    lines[index]["commands_sha256"] = fake_hash("other")
    report = gate.judge_p80(lines, shuffled(producer_lines()))
    assert report["status"] == "failed"
    assert report["status_basis"] == {**EMPTY_BASIS, "failures": ["differing hashes: 1"]}
    assert len(report["differing"]) == 1 and '"setting": "P7-Mslow-a2"' in report["differing"][0]
    assert report["equal"] == gate.P80_LINES - 1


def test_one_case_of_one_plant_differs_when_the_plants_share_hashes() -> None:
    # a hash per row without the plant: the folded T8''' key could pair other plants' lines
    def same_hash_per_row(job: dict) -> str:
        return fake_hash(gate.row_identity(job))

    reference = [producer_line(job, same_hash_per_row(job)) for job in plan_jobs()]
    lines = [producer_line(job, same_hash_per_row(job)) for job in plan_jobs()]
    index = next(i for i, line in enumerate(lines) if line["job"]["setting"] == "P7-Mfast-a2")
    lines[index]["commands_sha256"] = fake_hash("other")
    report = gate.judge_p80(lines, shuffled(reference))
    assert report["status"] == "failed" and len(report["differing"]) == 1
    assert '"setting": "P7-Mfast-a2"' in report["differing"][0]


def test_a_missing_run_line_of_one_setting_fails() -> None:
    lines = producer_lines()
    index = next(i for i, line in enumerate(lines) if line["job"]["setting"] == "P7-Mc04-a2")
    del lines[index]
    report = gate.judge_p80(lines, producer_lines())
    assert report["status"] == "failed" and len(report["missing"]) == 1
    assert report["status_basis"] == {**EMPTY_BASIS, "failures": ["missing jobs: 1"]}
    assert report["settings_run"]["P7-Mc04-a2"] == PLAN_SETTINGS["P7-Mc04-a2"] - 1


def test_a_repeated_run_line_fails() -> None:
    lines = producer_lines()
    lines.append(json.loads(json.dumps(lines[40])))
    report = gate.judge_p80(lines, producer_lines())
    assert report["status"] == "failed"
    assert len(report["run_line_problems"]) == 1 and "twice" in report["run_line_problems"][0]
    assert report["status_basis"] == {**EMPTY_BASIS, "failures": ["run line problems: 1"]}


def test_a_run_error_line_fails() -> None:
    lines = producer_lines()
    lines[7] = {"job": lines[7]["job"], "error": "boom"}
    report = gate.judge_p80(lines, producer_lines())
    assert report["status"] == "failed"
    assert report["status_basis"]["failures"] == ["run line problems: 1", "missing jobs: 1"]
    assert report["status_basis"]["setting_defects"] == []
    assert report["reference_line_problems"] == []


# ------------------------------------------------------------------------------ T-c
def _reference_with_an_error_line() -> list[dict]:
    lines = producer_lines()
    lines[5] = {"job": lines[5]["job"], "error": "boom"}
    return lines


def _reference_without_a_hash() -> list[dict]:
    lines = producer_lines()
    del lines[60]["commands_sha256"]
    return lines


def _reference_with_a_repeated_line() -> list[dict]:
    lines = producer_lines()
    return [*lines, json.loads(json.dumps(lines[100]))]


def test_reference_line_problems_are_a_setting_defect_never_a_run_failure() -> None:
    for reference in (_reference_with_an_error_line(), _reference_without_a_hash(),
                      _reference_with_a_repeated_line()):
        report = gate.judge_p80(producer_lines(), reference)
        assert report["status"] == "setting_defect"
        assert report["status_basis"]["failures"] == []
        assert report["status_basis"]["not_judgeable"] == []
        assert "reference line problems: 1" in report["status_basis"]["setting_defects"]
        assert len(report["reference_line_problems"]) == 1
        assert report["run_line_problems"] == []
        assert report["reference_compared"] is False
        assert report["equal"] is report["missing"] is report["differing"] is None


def test_a_reference_of_113_jobs_is_a_setting_defect() -> None:
    reference = producer_lines()[:-1]
    report = gate.judge_p80(producer_lines(), reference)
    assert report["status"] == "setting_defect" and report["jobs"] == gate.P80_LINES - 1
    assert report["status_basis"] == {**EMPTY_BASIS, "setting_defects": [
        f"reference: {gate.P80_LINES - 1} jobs, {gate.P80_LINES} expected"]}
    assert report["reference_line_problems"] == report["run_line_problems"] == []
    assert report["reference_compared"] is False and report["extra"] is None


# ------------------------------------------------------------------------------ T-d
def test_pinned_reference_against_itself_passes() -> None:
    reference = jsonl_lines(pinned_reference_bytes())
    report = gate.judge_p80(reference, json.loads(json.dumps(reference)))
    assert report["status"] == "pass" and report["status_basis"] == EMPTY_BASIS
    assert report["jobs"] == report["run_jobs"] == report["equal"] == gate.P80_LINES
    assert report["run_line_problems"] == report["reference_line_problems"] == []
    assert report["settings_reference"] == PLAN_SETTINGS


def test_pinned_reference_keys_are_the_plan_keys() -> None:
    reference = jsonl_lines(pinned_reference_bytes())
    assert len(reference) == gate.P80_LINES
    reference_keys = {gate.p80_job_key(line.get("job") or {}) for line in reference}
    assert reference_keys == {run_v5.job_key(job) for job in plan_jobs()}


def _write_p80_step(tmp_path: Path, rows_bytes: bytes) -> tuple[Path, Path]:
    folder = tmp_path / "runs" / "impl_p80_a1"
    folder.mkdir(parents=True)
    rows_path = folder / "ed7_probe_a2.jsonl"
    rows_path.write_bytes(rows_bytes)
    done = tmp_path / "runs" / "impl_p80.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": gate.RUN_COMMIT, "folder": str(folder),
                                "codes": {"identity_end": {"head": gate.RUN_COMMIT,
                                                           "is_clean": True}}}),
                    encoding="utf-8")
    return rows_path, done


def _run_p80_main(tmp_path: Path, monkeypatch, rows_bytes: bytes) -> tuple[int, dict]:
    reference_path = tmp_path / "reference" / "ed7_probe_a2.jsonl"
    reference_path.parent.mkdir()
    reference_path.write_bytes(pinned_reference_bytes())
    rows_path, done = _write_p80_step(tmp_path, rows_bytes)
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)  # the inputs are not relative to the current folder
    out = tmp_path / "report.json"
    code = gate.main(["p80", "--rows", str(rows_path), "--step-done", str(done),
                      "--reference", str(reference_path), "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_main_p80_on_the_pinned_reference_itself_passes(tmp_path: Path, monkeypatch) -> None:
    code, report = _run_p80_main(tmp_path, monkeypatch, pinned_reference_bytes())
    assert code == gate.EXIT_PASS and report["status"] == "pass"
    assert report["status_basis"] == EMPTY_BASIS
    assert report["equal"] == gate.P80_LINES and report["reference_compared"] is True
    assert report["inputs"]["reference"]["pinned"] is True


def test_main_p80_with_one_other_hash_fails(tmp_path: Path, monkeypatch) -> None:
    lines = jsonl_lines(pinned_reference_bytes())
    index = next(i for i, line in enumerate(lines)
                 if (line.get("job") or {}).get("setting") == "P7-Mslow-a2")
    lines[index]["commands_sha256"] = fake_hash("other")
    rows_bytes = "".join(json.dumps(line) + "\n" for line in lines).encode("utf-8")
    code, report = _run_p80_main(tmp_path, monkeypatch, rows_bytes)
    assert code == gate.EXIT_FAILED and report["status"] == "failed"
    assert report["status_basis"] == {**EMPTY_BASIS, "failures": ["differing hashes: 1"]}


# ------------------------------------------------------------------------------ T-e
def _definitions_outside_the_change(text: str) -> list[str]:
    """The source of every top-level statement but the module docstring and the changed
    definitions (line endings normalised)."""
    text = text.replace("\r\n", "\n")
    tree = ast.parse(text)
    body = tree.body[1:] if ast.get_docstring(tree) is not None else tree.body
    sources = []
    for node in body:
        if getattr(node, "name", None) in CHANGED_DEFINITIONS:
            continue
        sources.append(ast.get_source_segment(text, node))
    return sources


def test_other_gates_are_the_t8ppp_source() -> None:
    before = _definitions_outside_the_change(_git("show", f"{T8PPP_COMMIT}:{GATE_PATH}"))
    at_head = _definitions_outside_the_change(_git("show", f"HEAD:{GATE_PATH}"))
    working = _definitions_outside_the_change((ROOT / GATE_PATH).read_text(encoding="utf-8"))
    assert before == at_head == working
    names = {getattr(node, "name", None)
             for node in ast.parse((ROOT / GATE_PATH).read_text(encoding="utf-8")).body}
    assert CHANGED_DEFINITIONS <= names


T8PPPP_COMMIT = "7ea782323c427917709ecbb365a58044449beac2"
"""The judge commit T8'''' these changes made (edition 8 closing judgement 5)."""


def test_changes_since_t8ppp_are_the_gate_and_tests_only() -> None:
    """The T8'''' commit against T8''' (a fixed range: the edition 9 branch grows from T8''''
    and changes the judge again, which is not this check's subject)."""
    changed = set(_git("diff", "--name-only", T8PPP_COMMIT, T8PPPP_COMMIT).splitlines())
    for path in sorted(path for path in changed if path):
        assert path == GATE_PATH or path.startswith("05_tests/"), path


# ------------------------------------------------------------------------------ T-f
def test_working_tree_changes_since_c8_stay_off_the_run_path() -> None:
    """P8-11 for T8'''' (``test_ed8_run_path.py`` checks the same commit; the edition 9 branch
    changes the run path on purpose, a new run commit C9)."""
    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    run_path = {entry["path"] for entry in document["files"]}
    changed = _git("diff", "--name-only", gate.RUN_COMMIT, T8PPPP_COMMIT).splitlines()
    for path in (path for path in changed if path):
        assert path.startswith(("04_scripts/", "05_tests/")), path
        assert path not in run_path, path
