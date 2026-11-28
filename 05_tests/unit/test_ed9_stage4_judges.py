"""436.9 edition 9 judge commit T9'' (Q9-1 (a), user decision 2026-11-28): the stage 4 judges
``cases`` and ``l1ref`` of ``jp3_ed8_judge.py`` and the gate ``t8`` of
``jp3_ed8_gate_judge.py`` read the C-m lines of the edition 9 run commit with ``--rule-set ed9``
(run commit, ``_CM`` tags, the ``d1_settings`` record, the batch sidecar, the spec seal gate);
the edition 8 readings keep their reports.

Producer-form synthetic lines only (no stored result line); the run commit is a test value.
"""
from __future__ import annotations

import copy
import json
import os
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
UNIT_DIR = Path(__file__).resolve().parent
for _path in (COUPLED_DIR, ROOT / "03_src", UNIT_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_gate_judge as gate  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import run_v5  # noqa: E402
import test_ed8_jp3_settings as settings_tests  # noqa: E402
from test_ed7_judge import REV7_RECORD  # noqa: E402

TEST_COMMIT = "9" * 40
RECORDS_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", str(ROOT)))
MAIN_JSONL = RECORDS_ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5" / "main.jsonl"
D1_ON = {"imu_residual_median_check": True}
t4h_reads = settings_tests.t4h_reads  # the fixture of the two T4h reads


DESIGN_SPEC = "<ED9_SPEC_SHA256>"
"""The spec of a design-reading test, set by the fixture (not the module constant), so the
tests pass at T9'' and at T9''' (audit B2-1)."""
SEALED_SPEC = "5" * 64


@pytest.fixture
def ed9_commit(monkeypatch):
    """The ed9 reading at the test run commit with a placeholder spec (design reading)."""
    monkeypatch.setitem(ed8.RULE_SETS, "ed9", replace(
        ed8.RULE_SETS["ed9"], run_commit=TEST_COMMIT, spec_sha256=DESIGN_SPEC))
    return TEST_COMMIT


@pytest.fixture
def ed9_sealed(monkeypatch):
    """The ed9 reading at the test run commit with a sealed (64 hex) spec."""
    monkeypatch.setitem(ed8.RULE_SETS, "ed9", replace(
        ed8.RULE_SETS["ed9"], run_commit=TEST_COMMIT, spec_sha256=SEALED_SPEC))
    return TEST_COMMIT


def ed9_line(job: dict) -> dict:
    """A ``run_v5`` edition 9 C-m line of ``job``: the edition 8 producer line with the
    ``_CM`` tag and ``d1_settings`` on."""
    line = settings_tests.producer_line(job)
    line["controller_tag"] = ed8.RULE_SETS["ed9"].treatment_tags[
        0 if line["controller_tag"] == ed8.ED8_TAG else 1]
    line["d1_settings"] = dict(D1_ON)
    return line


def write_step(folder: Path, name: str, lines: list[dict], commit: str, batch: str | None,
               *, d1_median: bool = True) -> tuple[Path, Path]:
    """A producer-shaped step: jsonl, run identity sidecar (``batch`` given) and ``.done``."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.jsonl"
    path.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")
    if batch is not None:
        entry = {"head": commit, "is_clean": True, "batch": batch, "d1_median": d1_median}
        (folder / f"{name}.identity.json").write_text(
            json.dumps({"start": [entry], "end": [entry]}), encoding="utf-8")
    done = folder.parent / f"{name}.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": commit, "folder": str(folder),
                                "codes": {"identity_end": {"head": commit, "is_clean": True}}}),
                    encoding="utf-8")
    return path, done


def run_judge(tmp_path: Path, monkeypatch, arguments: list[str], tool=ed8) -> tuple[int, dict]:
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir(exist_ok=True)
    monkeypatch.chdir(elsewhere)
    out = tmp_path / f"report_{len(list(tmp_path.glob('report_*.json')))}.json"
    code = tool.main([*arguments, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def case_jobs() -> list[dict]:
    return run_v5.ed8_batch_jobs(run_v5.ED8_CASES_BATCH)


# ------------------------------------------------------------------------------ cases (P9-2)
def test_cases_ed9_reads_the_c_m_lines(tmp_path: Path, monkeypatch, ed9_commit,
                                       t4h_reads) -> None:
    rows, done = write_step(tmp_path / "runs" / "cases_a1", "ed9_cases",
                            [ed9_line(job) for job in case_jobs()], ed9_commit, "ed9_cases")
    code, report = run_judge(tmp_path, monkeypatch, [
        "cases", "--rows", str(rows), "--step-done", str(done), "--rule-set", "ed9",
        "--design-reading"])
    assert report["status"] == "pass" and code == 0, report["status_basis"]
    assert report["identity_defects"] == [] and report["J-P3_judged_rows"] == 10
    assert report["rule"] == "jp3_remedy_spec_v9_rules.md 12 P9-2 (cases E / F), T9"
    assert report["design_reading"] is True and report["run_commit"] == ed9_commit


def test_cases_ed9_refuses_edition_8_lines_and_a_missing_sidecar(tmp_path: Path, monkeypatch,
                                                                 ed9_commit, t4h_reads) -> None:
    rows, done = write_step(tmp_path / "runs" / "cases_a1", "ed9_cases",
                            [settings_tests.producer_line(job) for job in case_jobs()],
                            ed9_commit, None)
    code, report = run_judge(tmp_path, monkeypatch, [
        "cases", "--rows", str(rows), "--step-done", str(done), "--rule-set", "ed9",
        "--design-reading"])
    assert code == 2 and report["status"] == "setting_defect"
    assert len(report["identity_defects"]) == 10
    assert any("identity.json missing" in text
               for text in report["status_basis"]["setting_defects"])


def test_cases_ed9_without_design_reading_judges_nothing(tmp_path: Path, monkeypatch,
                                                         ed9_commit, t4h_reads) -> None:
    rows, done = write_step(tmp_path / "runs" / "cases_a1", "ed9_cases",
                            [ed9_line(job) for job in case_jobs()], ed9_commit, "ed9_cases")
    code, report = run_judge(tmp_path, monkeypatch, [
        "cases", "--rows", str(rows), "--step-done", str(done), "--rule-set", "ed9"])
    assert code == 2 and report["status"] == "setting_defect"
    assert "spec_sha256" in report["status_basis"]["setting_defects"][0]
    assert "J-P3_judged_rows" not in report


def test_cases_ed8_keeps_its_reading(tmp_path: Path, monkeypatch, t4h_reads) -> None:
    rows, done = write_step(tmp_path / "runs" / "cases_a1", "ed8_cases",
                            [settings_tests.producer_line(job) for job in case_jobs()],
                            gate.RUN_COMMIT, None)
    code, report = run_judge(tmp_path, monkeypatch, [
        "cases", "--rows", str(rows), "--step-done", str(done)])
    assert report["status"] == "pass" and code == 0, report["status_basis"]
    assert report["rule"] == "jp3_remedy_spec_v8_rules.md 12 P8-2 (cases E / F), T8"
    assert "design_reading" not in report
    code, report = run_judge(tmp_path, monkeypatch, [  # C-m lines under the edition 8 reading
        "cases", "--rows", str(write_step(
            tmp_path / "runs2" / "cases_a1", "ed8_cases", [ed9_line(job) for job in case_jobs()],
            gate.RUN_COMMIT, None)[0]),
        "--step-done", str(tmp_path / "runs2" / "ed8_cases.done")])
    assert code == 2 and len(report["identity_defects"]) == 10


# ------------------------------------------------------------------------------ l1ref
L1_KEYS = ("cand=current#L1|s0|g8|0|x0", "cand=current#L1|s0|g8|1|x0")
"""The keys of the synthetic L1 lines (r79 line keys carry the candidate prefix)."""


@pytest.fixture
def l1_key_files(tmp_path: Path, monkeypatch) -> dict[str, Path]:
    """Two synthetic L1 key files (one key per line, without the prefix) pinned in place of
    the real ones; returns name -> path."""
    import hashlib

    folder = tmp_path / "keys"
    folder.mkdir()
    files, pins = {}, {}
    for name in ("l1_keys_12b", "l1_keys_12a"):
        path = folder / f"{name}.txt"
        path.write_text("".join(key.split("#", 1)[1] + "\n" for key in L1_KEYS),
                        encoding="utf-8")
        files[name], pins[name] = path, hashlib.sha256(path.read_bytes()).hexdigest()
    monkeypatch.setattr(ed8, "L1_KEY_FILE_SHA256", pins)
    return files


def _key_arguments(files: dict[str, Path]) -> list[str]:
    return ["--l1-keys-12b", str(files["l1_keys_12b"]), "--l1-keys-12a",
            str(files["l1_keys_12a"])]


def l1_files(folder: Path, rule_set_name: str, *, sidecar_batch: str | None = "ed9_l1ref",
             d1_settings: dict | None = None,
             keys_sha256: dict[str, str] | None = None) -> list[Path]:
    """The four L1 runs in the r79 form (lines with their T4h meta), edition 9 tags and the
    r79 ``d1_settings`` record, each with its ``las_t3_dg3`` sidecar; with ``keys_sha256`` the
    ``meta.keys_file`` record of ``r79_L3L4_final``."""
    rule_set = ed8.RULE_SETS[rule_set_name]
    on_tag, off_tag = rule_set.treatment_tags
    paths = []
    for stem, setting in ed8.L1_RUNS.items():
        with ed8.ed8_identity(rule_set):
            identity = ed7.setting_identity(setting)
        t4h = folder / f"{stem}_t4h"
        t4h.mkdir(parents=True)
        lines = []
        for index in range(2):
            line = {"key": L1_KEYS[index], "v5_setting": setting,
                    "t4h_file": f"{index}.npz",
                    "controller_tag": on_tag if identity["p3_on"] else off_tag,
                    "hydraulic_options": copy.deepcopy(identity["hydraulic_options"]),
                    "head_only_declared": False}
            if d1_settings is not None:
                line["d1_settings"] = dict(d1_settings)
            if identity["p3_on"]:
                line["extend_bound_check"] = {**REV7_RECORD, "spec_edition": ed7.ED7_SPEC_EDITION}
                line["run_extend_start_revision"] = 7
            meta = {name: identity[name] for name in ed7.R79_META_FIELDS}
            np.savez(t4h / line["t4h_file"], meta_json=np.array(json.dumps(meta)))
            lines.append(line)
        path = folder / f"{stem}.json"
        meta = {} if keys_sha256 is None else {"keys_file": {
            "sha256": keys_sha256[ed8.L1_KEYS_OF_RUN[stem]], "n_keys": len(lines)}}
        path.write_text(json.dumps({"meta": meta, "results": lines}), encoding="utf-8")
        if sidecar_batch is not None:
            (folder / f"{stem}.d1_switch.json").write_text(
                json.dumps({"batch": sidecar_batch, "d1_median": True}), encoding="utf-8")
        paths.append(path)
    return paths


def _l1_done(folder: Path, commit: str) -> Path:
    done = folder.parent / "l1ref.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": commit, "folder": str(folder),
                                "codes": {"identity_end": {"head": commit, "is_clean": True}}}),
                    encoding="utf-8")
    return done


def _pins() -> dict[str, str]:
    return dict(ed8.L1_KEY_FILE_SHA256)


def _l1_arguments(paths: list[Path], done: Path, files: dict[str, Path] | None) -> list[str]:
    arguments = ["l1ref", *[item for path in paths for item in ("--rows", str(path))],
                 "--step-done", str(done), "--rule-set", "ed9", "--design-reading"]
    return arguments + ([] if files is None else _key_arguments(files))


def test_l1ref_ed9_reads_the_c_m_r79_runs(tmp_path: Path, monkeypatch, ed9_commit,
                                          l1_key_files) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", d1_settings=D1_ON, keys_sha256=_pins())
    code, report = run_judge(tmp_path, monkeypatch, _l1_arguments(
        paths, _l1_done(folder, ed9_commit), l1_key_files))
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["rule"] == "jp3_remedy_spec_v9_rules.md 8 l1ref (edition 7 erratum 1 1-9), T9"
    assert report["runs"]["L1_VBN"]["controller_tags"] == {
        "final_C4G2_P3X_LAS_K1_LSB_CM_ED8": 2}
    assert report["l1_key_check"]["problems"] == [] and len(report["l1_key_check"]["runs"]) == 4


@pytest.mark.parametrize(("d1_settings", "sidecar_batch", "expected"), [
    (None, "ed9_l1ref", "identity: 8 line problems"),
    (D1_ON, "ed9_12b", "d1_switch.json: batch 'ed9_12b'"),
    (D1_ON, None, "d1_switch.json missing")])
def test_l1ref_ed9_refuses_a_missing_record_or_another_batch(tmp_path: Path, monkeypatch,
                                                             ed9_commit, l1_key_files,
                                                             d1_settings, sidecar_batch,
                                                             expected) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", sidecar_batch=sidecar_batch, d1_settings=d1_settings,
                     keys_sha256=_pins())
    code, report = run_judge(tmp_path, monkeypatch, _l1_arguments(
        paths, _l1_done(folder, ed9_commit), l1_key_files))
    assert (code, report["status"]) == (2, "setting_defect")
    assert any(expected in text for text in report["status_basis"]["setting_defects"])


def test_l1ref_ed9_run_of_another_key_set_is_a_setting_defect(tmp_path: Path, monkeypatch,
                                                              ed9_commit, l1_key_files) -> None:
    """Audit M-6 (user decision 2026-11-29): a run without every key of its key file (here
    one line less) is an input defect, never a pass and never a counted failure."""
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", d1_settings=D1_ON, keys_sha256=_pins())
    document = json.loads(paths[0].read_text(encoding="utf-8"))
    document["results"] = document["results"][:1]
    paths[0].write_text(json.dumps(document), encoding="utf-8")
    code, report = run_judge(tmp_path, monkeypatch, _l1_arguments(
        paths, _l1_done(folder, ed9_commit), l1_key_files))
    assert (code, report["status"]) == (2, "setting_defect")
    assert report["status_basis"]["failures"] == []
    problems = report["l1_key_check"]["problems"]
    assert problems == ["L1_VBN0: 1 lines for the 2 keys of l1_keys_12b, key set not equal"]


def test_l1ref_ed9_meta_of_another_key_file_is_a_setting_defect(tmp_path: Path, monkeypatch,
                                                                ed9_commit,
                                                                l1_key_files) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", d1_settings=D1_ON,
                     keys_sha256={"l1_keys_12b": "0" * 64, "l1_keys_12a": _pins()["l1_keys_12a"]})
    code, report = run_judge(tmp_path, monkeypatch, _l1_arguments(
        paths, _l1_done(folder, ed9_commit), l1_key_files))
    assert (code, report["status"]) == (2, "setting_defect")
    assert sum("meta.keys_file sha256" in p for p in report["l1_key_check"]["problems"]) == 2


def test_l1ref_ed9_without_the_key_files_is_not_judgeable(tmp_path: Path, monkeypatch,
                                                          ed9_commit, l1_key_files) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", d1_settings=D1_ON, keys_sha256=_pins())
    code, report = run_judge(tmp_path, monkeypatch, _l1_arguments(
        paths, _l1_done(folder, ed9_commit), None))
    assert (code, report["status"]) == (2, "not_judgeable")
    assert len(report["status_basis"]["not_judgeable"]) == 2


def test_l1ref_ed9_key_file_of_another_sha256_is_a_setting_defect(tmp_path: Path, monkeypatch,
                                                                  ed9_commit,
                                                                  l1_key_files) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", d1_settings=D1_ON, keys_sha256=_pins())
    l1_key_files["l1_keys_12a"].write_text("L1|other\n", encoding="utf-8")
    code, report = run_judge(tmp_path, monkeypatch, _l1_arguments(
        paths, _l1_done(folder, ed9_commit), l1_key_files))
    assert (code, report["status"]) == (2, "setting_defect")


def test_l1_key_files_are_the_pinned_ones() -> None:
    assert ed8.L1_KEY_FILE_SHA256 == {
        "l1_keys_12b": "9f815533c0deb44925134465fe90e0f508c1819ae2c4c34bf4f3b651b6a63ca5",
        "l1_keys_12a": "eea8ed0d5f3aa79ecb5cf1cb892fa82f7d4bac780f8b3b17dbd069200765c6af"}
    prelaunch = RECORDS_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "prelaunch_j9"
    files = {"l1_keys_12b": prelaunch / "ed5_inputs" / "l1_keys_12b.txt",
             "l1_keys_12a": prelaunch / "l1_keys_d3c6c57e.json"}
    if not all(path.is_file() for path in files.values()):
        pytest.skip(f"no L1 key files under {prelaunch} (OUTRIGGER_RECORDS_ROOT)")
    import hashlib

    counts = {}
    for name, path in files.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == ed8.L1_KEY_FILE_SHA256[name]
        counts[name] = len(ed8._key_file_keys(path))
    assert counts == {"l1_keys_12b": 167, "l1_keys_12a": 102}


def test_l1ref_ed8_keeps_its_reading(tmp_path: Path, monkeypatch) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed8", sidecar_batch=None)
    code, report = run_judge(tmp_path, monkeypatch, [
        "l1ref", *[item for path in paths for item in ("--rows", str(path))], "--step-done",
        str(_l1_done(folder, gate.RUN_COMMIT))])
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["rule"] == "jp3_remedy_spec_v8_rules.md 8 l1ref (edition 7 erratum 1 1-9), T8"


# ------------------------------------------------------------------------------ gate t8 (P9-1)
def t8_lines(line_of) -> list[dict]:
    jobs = [job for _, job in run_v5.p3_hash_jobs(MAIN_JSONL)]
    lines = []
    for job in jobs:
        for setting in gate.T8_SETTINGS:
            line = line_of({**job, "setting": setting})
            line["event_names"] = ["INFO_READY"]  # no rod fallback warning (both keys read)
            line["events"] = [[1.0, "INFO_READY"]]
            lines.append(line)
    return lines


@pytest.fixture
def main_jsonl():
    if not MAIN_JSONL.exists():
        pytest.skip(f"no stored {MAIN_JSONL} (OUTRIGGER_RECORDS_ROOT)")
    return MAIN_JSONL


def test_gate_t8_ed9_reads_the_c_m_lines(tmp_path: Path, monkeypatch, ed9_commit,
                                         main_jsonl) -> None:
    rows, done = write_step(tmp_path / "runs" / "t8_a1", "ed9_t8", t8_lines(ed9_line),
                            ed9_commit, "ed9_t8")
    code, report = run_judge(tmp_path, monkeypatch, [
        "t8", "--rows", str(rows), "--step-done", str(done), "--main-jsonl", str(main_jsonl),
        "--rule-set", "ed9", "--design-reading"], tool=gate)
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["judged_pairs"] == 22 and report["rule_set"] == "ed9"
    assert report["design_reading"] is True and report["run_commit"] == ed9_commit


def test_gate_t8_ed9_refuses_edition_8_lines(tmp_path: Path, monkeypatch, ed9_commit,
                                             main_jsonl) -> None:
    rows, done = write_step(tmp_path / "runs" / "t8_a1", "ed9_t8",
                            t8_lines(settings_tests.producer_line), ed9_commit, "ed8_t8",
                            d1_median=False)
    code, report = run_judge(tmp_path, monkeypatch, [
        "t8", "--rows", str(rows), "--step-done", str(done), "--main-jsonl", str(main_jsonl),
        "--rule-set", "ed9", "--design-reading"], tool=gate)
    assert (code, report["status"]) == (2, "setting_defect")
    defects = report["status_basis"]["setting_defects"]
    assert "identity: 44 lines" in defects and any("identity.json" in text for text in defects)


def test_gate_t8_ed9_without_design_reading_judges_nothing(tmp_path: Path, monkeypatch,
                                                           ed9_commit, main_jsonl) -> None:
    rows, done = write_step(tmp_path / "runs" / "t8_a1", "ed9_t8", t8_lines(ed9_line),
                            ed9_commit, "ed9_t8")
    code, report = run_judge(tmp_path, monkeypatch, [
        "t8", "--rows", str(rows), "--step-done", str(done), "--main-jsonl", str(main_jsonl),
        "--rule-set", "ed9"], tool=gate)
    assert (code, report["status"]) == (2, "setting_defect")
    assert "judged_pairs" not in report


def test_gate_t8_ed8_report_keys_are_unchanged(tmp_path: Path, monkeypatch, main_jsonl) -> None:
    rows, done = write_step(tmp_path / "runs" / "t8_a1", "ed8_t8",
                            t8_lines(settings_tests.producer_line), gate.RUN_COMMIT, None)
    code, report = run_judge(tmp_path, monkeypatch, [
        "t8", "--rows", str(rows), "--step-done", str(done), "--main-jsonl", str(main_jsonl)],
        tool=gate)
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert not {"rule_set", "run_commit", "spec_sha256", "design_reading"} & set(report)
    assert report["rule"] == "spec v8 12 P8-1"


# ------------------------------------------------------------------------------ sealed (B2-1)
def _sealed(arguments: list[str]) -> list[str]:
    """The sealed reading's arguments: the design-reading ones without ``--design-reading``."""
    assert "--design-reading" in arguments
    return [item for item in arguments if item != "--design-reading"]


def _assert_sealed_marks(report: dict, commit: str) -> None:
    """The ed9 reading of a sealed spec: the C9 commit and spec marks, no design mark (the
    cases and l1ref reports name the reading by their ``rule`` text, t8 by ``rule_set``)."""
    assert report.get("rule_set", "ed9") == "ed9"
    assert report["rule"].endswith(", T9") or report["rule_set"] == "ed9"
    assert report["run_commit"] == commit
    assert report["spec_sha256"] == SEALED_SPEC and "design_reading" not in report


def test_cases_ed9_sealed_reading_runs_to_the_end(tmp_path: Path, monkeypatch, ed9_sealed,
                                                  t4h_reads) -> None:
    """Audit B2-1: the T9''' state (64 hex spec) judges the cases without
    ``--design-reading`` and refuses it."""
    rows, done = write_step(tmp_path / "runs" / "cases_a1", "ed9_cases",
                            [ed9_line(job) for job in case_jobs()], ed9_sealed, "ed9_cases")
    arguments = ["cases", "--rows", str(rows), "--step-done", str(done), "--rule-set", "ed9",
                 "--design-reading"]
    code, report = run_judge(tmp_path, monkeypatch, _sealed(arguments))
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["J-P3_judged_rows"] == 10
    _assert_sealed_marks(report, ed9_sealed)
    code, report = run_judge(tmp_path, monkeypatch, arguments)  # a new report file
    assert (code, report["status"]) == (2, "setting_defect")
    assert "--design-reading" in report["status_basis"]["setting_defects"][0]


def test_l1ref_ed9_sealed_reading_runs_to_the_end(tmp_path: Path, monkeypatch, ed9_sealed,
                                                  l1_key_files) -> None:
    folder = tmp_path / "runs" / "l1ref_a1"
    paths = l1_files(folder, "ed9", d1_settings=D1_ON, keys_sha256=_pins())
    code, report = run_judge(tmp_path, monkeypatch, _sealed(_l1_arguments(
        paths, _l1_done(folder, ed9_sealed), l1_key_files)))
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["l1_key_check"]["problems"] == [] and len(report["l1_key_check"]["runs"]) == 4
    _assert_sealed_marks(report, ed9_sealed)


def test_gate_t8_ed9_sealed_reading_runs_to_the_end(tmp_path: Path, monkeypatch, ed9_sealed,
                                                    main_jsonl) -> None:
    rows, done = write_step(tmp_path / "runs" / "t8_a1", "ed9_t8", t8_lines(ed9_line),
                            ed9_sealed, "ed9_t8")
    code, report = run_judge(tmp_path, monkeypatch, [
        "t8", "--rows", str(rows), "--step-done", str(done), "--main-jsonl", str(main_jsonl),
        "--rule-set", "ed9"], tool=gate)
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["judged_pairs"] == 22
    _assert_sealed_marks(report, ed9_sealed)


def test_gate_t8_rule_sets() -> None:
    assert gate.T8_RULE_SETS == ("ed8", "ed9")
    assert ed8.ED9_T8_BATCH in run_v5.D1_MEDIAN_BATCHES
    assert ed8.ED9_CASES_BATCH in run_v5.D1_MEDIAN_BATCHES
    assert ed8.ED9_L1REF_BATCH in run_v5.ED9_R79_BATCHES
