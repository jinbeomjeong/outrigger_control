"""436.9 edition 9 T-JR-12a / T-JR-12b judges (user decision 2026-11-29): ``--rule-set ed9`` of
``jp3_tjr_judge_ed8.py`` and ``jp3_12b_judge_ed8.py`` - the run commit and tags of
``jp3_ed8_judge.RULE_SETS["ed9"]``, the r79 ``d1_settings`` record, the ``las_t3_dg3`` batch
sidecars and the spec seal gate, checked before anything is judged; the edition 8 readings
keep their names, strings and keys.

Synthetic r79 lines only (no stored result line).
"""
from __future__ import annotations

import copy
import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
UNIT_DIR = Path(__file__).resolve().parent
for _path in (COUPLED_DIR, ROOT / "03_src", UNIT_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_12b_judge_ed7 as judge7  # noqa: E402
import jp3_12b_judge_ed8 as judge12b  # noqa: E402
import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_gate_judge as gate  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import jp3_tjr_judge_ed7 as tjr7  # noqa: E402
import jp3_tjr_judge_ed8 as tjr8  # noqa: E402
from test_ed7_judge import REV7_RECORD  # noqa: E402

TEST_COMMIT = "9" * 40
D1_ON = {"imu_residual_median_check": True}
ED9_TAGS = ("final_C4G2_P3X_LAS_K1_LSB_CM_ED8", "final_C4G2_LAS_K1_LSB_CM_ED8")
DESIGN_SPEC = "<ED9_SPEC_SHA256>"
"""The spec of a design-reading test (set by the fixture, not read from the module constant:
the same tests pass at T9'' and at T9''' where the constant is the sealed sha; audit B2-1)."""
SEALED_SPEC = "5" * 64
"""The spec of a sealed-reading test (64 hex digits; no ``--design-reading``)."""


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


# ------------------------------------------------------------------------------ options
def test_reading_options_are_taken_out() -> None:
    rest, name, is_design = ed8.split_reading_options(
        ["t12", "--bundle", "VBN", "--rule-set", "ed9", "--design-reading", "--out", "x"])
    assert rest == ["t12", "--bundle", "VBN", "--out", "x"]
    assert (name, is_design) == ("ed9", True)
    assert ed8.split_reading_options(["t12"]) == (["t12"], "ed8", False)
    for bad in (["--rule-set", "ed8_j7a"], ["--rule-set"]):
        with pytest.raises(SystemExit):
            ed8.split_reading_options(bad)


def _run_file(folder: Path, name: str, batch: str | None) -> Path:
    path = folder / f"{name}.json"
    path.write_text(json.dumps({"meta": {}, "results": []}), encoding="utf-8")
    if batch is not None:
        (folder / f"{name}.d1_switch.json").write_text(
            json.dumps({"batch": batch, "d1_median": True}), encoding="utf-8")
    return path


def test_reading_problems_check_the_spec_and_every_sidecar(tmp_path: Path, ed9_commit) -> None:
    ed9 = ed8.RULE_SETS["ed9"]
    good = _run_file(tmp_path, "dg3_VBN", "ed9_12a")
    other = _run_file(tmp_path, "dg3_VBN0", "ed9_12b")
    none = _run_file(tmp_path, "L1a_VBN", None)
    argv = ["t12", "--new", str(good), "--base", str(other), "--l1-reference", str(none)]
    problems = ed8.r79_reading_problems(argv, ed9, True, tjr8.BATCH_OF_OPTION)
    assert len(problems) == 2
    assert any("dg3_VBN0.d1_switch.json: batch 'ed9_12b'" in p for p in problems)
    assert any("L1a_VBN.d1_switch.json missing" in p for p in problems)
    without_design = ed8.r79_reading_problems(argv, ed9, False, tjr8.BATCH_OF_OPTION)
    assert "spec_sha256" in without_design[0]
    block = _run_file(tmp_path, "VBKN0_b1", "ed9_12b")
    assert ed8.r79_reading_problems(["decide", "--vbk0", f"b1={block}"], ed9, True,
                                    judge12b.BATCH_OF_OPTION) == []
    record_only = ed8.r79_reading_problems(["four-case", "--vbk0", f"b1={block}"], ed9, False,
                                           judge12b.BATCH_OF_OPTION, is_judgement=False)
    assert record_only == []  # a record: no spec seal asked
    assert ed8.r79_reading_problems(argv, ed8.RULE_SETS["ed8"], False,
                                    tjr8.BATCH_OF_OPTION) == []


# ------------------------------------------------------------------------------ 12a
def test_tjr_edition_9_names_and_restore(ed9_commit) -> None:
    before = (tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT, ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG)
    with tjr8.edition_8(ed8.RULE_SETS["ed9"]):
        assert (tjr7.ED7_BUNDLE, tjr7.ED7_BASE) == ("VBN", "VBN0")
        assert ed7.RUN_COMMIT == ed9_commit
        assert (ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG) == ED9_TAGS
    assert (tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT, ed7.ED7_TAG,
            ed7.ED7_P3_OFF_TAG) == before


def _write_report_args(tmp_path: Path, command: list[str]) -> tuple[list[str], Path]:
    out = tmp_path / "report.json"
    return [*command, "--out", str(out)], out


@pytest.mark.parametrize(("tool", "command"), [
    (tjr8, ["t12", "--bundle", "VBN"]),
    (judge12b, ["decide", "--selection", "s.json", "--selection-sha256", "x"])])
def test_ed9_without_design_reading_judges_nothing(tmp_path: Path, tool, command,
                                                   ed9_commit) -> None:
    argv, out = _write_report_args(tmp_path, [*command, "--rule-set", "ed9"])
    code = tool.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == 2 and report["status"] == "setting_defect"
    assert any("spec_sha256" in p for p in report["setting_defects"])


def test_tjr_ed9_refuses_runs_without_their_sidecar(tmp_path: Path, ed9_commit) -> None:
    new = _run_file(tmp_path, "dg3_VBN", None)
    base = _run_file(tmp_path, "dg3_VBN0", "ed9_12a")
    argv, out = _write_report_args(tmp_path, [
        "t12", "--bundle", "VBN", "--new", str(new), "--base", str(base), "--rule-set", "ed9",
        "--design-reading"])
    code = tjr8.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == 2 and report["setting_defects"] == [
        "dg3_VBN.d1_switch.json missing (the batch and C-m record of the r79 run)"]


def test_tjr_ed9_step_records_need_the_edition_9_run_commit(tmp_path: Path, ed9_commit) -> None:
    folder = tmp_path / "dg3_a1"
    folder.mkdir()
    new = _run_file(folder, "dg3_VBN", "ed9_12a")
    done = tmp_path / "dg3.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": gate.RUN_COMMIT, "folder": str(folder),
                                "codes": {"identity_end": {"head": gate.RUN_COMMIT,
                                                           "is_clean": True}}}),
                    encoding="utf-8")
    argv, out = _write_report_args(tmp_path, [
        "t12", "--bundle", "VBN", "--new", str(new), "--step-done", str(done),
        "--rule-set", "ed9", "--design-reading"])
    code = tjr8.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code != 0 and report["status"] == "setting_defect"
    assert any("commit" in p for p in report["setting_defects"])  # C8 is not the ed9 commit


# ------------------------------------------------------------------------------ 12b
def test_12b_edition_9_names_and_restore(ed9_commit) -> None:
    before = (dict(judge7.SETTING_OF_ARM), judge7.RULE, ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256,
              ed7.ED7_TAG)
    with judge12b.edition_8(ed8.RULE_SETS["ed9"]):
        assert judge7.SETTING_OF_ARM == {"vbk0": "VBKN0", "vbk": "VBKN"}
        assert judge7.RULE == judge12b.RULE_ED9
        assert ed7.RUN_COMMIT == ed9_commit
        assert ed7.SPEC_V7_SHA256 == ed8.RULE_SETS["ed9"].spec_sha256 == DESIGN_SPEC
        assert ed7.ED7_TAG == ED9_TAGS[0]
    assert (judge7.SETTING_OF_ARM, judge7.RULE, ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256,
            ed7.ED7_TAG) == before


def test_12b_edition_8_rule_text_is_unchanged() -> None:
    with judge12b.edition_8():
        assert judge7.RULE == ("jp3_remedy_spec_v8_rules.md 8 (T-JR-12b = edition 7 6.4, "
                               "P-pred of edition 6 6.4)")
        assert ed7.SPEC_V7_SHA256 == gate.SPEC_V8_SHA256


class _Line:
    """An r79 line of ``jp3_12b_judge.load_lines`` (row, T4h path, meta)."""

    def __init__(self, row: dict, meta: dict) -> None:
        self.row, self._meta = row, meta
        self.t4h_path = None

    def meta(self) -> dict:
        return self._meta


def _r79_line(setting: str, rule_set: ed8.RuleSet, *, d1_settings: dict | None) -> dict:
    with ed8.ed8_identity(rule_set):
        identity = ed7.setting_identity(setting)
    on_tag, off_tag = rule_set.treatment_tags
    row = {"key": "L2|s0|g8|0|x0", "v5_setting": setting, "t4h_file": "0.npz",
           "controller_tag": on_tag if identity["p3_on"] else off_tag,
           "hydraulic_options": copy.deepcopy(identity["hydraulic_options"]),
           "head_only_declared": False,
           **{name: copy.deepcopy(identity[name]) for name in ed7.R79_META_FIELDS}}
    if d1_settings is not None:
        row["d1_settings"] = dict(d1_settings)
    if identity["p3_on"]:
        row["extend_bound_check"] = {**REV7_RECORD, "spec_edition": ed7.ED7_SPEC_EDITION}
        row["run_extend_start_revision"] = 7
    return row


@pytest.mark.parametrize("setting", ["VBKN0", "VBKN"])
def test_12b_line_identity_of_the_edition_9_reading(setting) -> None:
    """Under ``ed9`` an r79 line needs the ``_CM`` tag and ``d1_settings``; under ``ed8`` the
    edition 8 line passes and a ``_CM`` line fails."""
    ed9, ed8_reading = ed8.RULE_SETS["ed9"], ed8.RULE_SETS["ed8"]
    good = _r79_line(setting, ed9, d1_settings=D1_ON)
    with judge12b.edition_8(ed9):
        assert judge7.line_identity_problems(_Line(good, {}), setting) == []
        no_record = _r79_line(setting, ed9, d1_settings=None)
        assert judge7.line_identity_problems(_Line(no_record, {}), setting)
        ed8_line = _r79_line(setting, ed8_reading, d1_settings=None)
        assert judge7.line_identity_problems(_Line(ed8_line, {}), setting)
    with judge12b.edition_8():
        assert judge7.line_identity_problems(_Line(ed8_line, {}), setting) == []
        assert judge7.line_identity_problems(_Line(good, {}), setting)


def test_12b_ed9_refuses_blocks_without_their_sidecar(tmp_path: Path, ed9_commit) -> None:
    block = _run_file(tmp_path, "VBKN0_b1", "ed9_l1ref")
    argv, out = _write_report_args(tmp_path, [
        "decide", "--selection", "s.json", "--selection-sha256", "x", "--vbk0", f"b1={block}",
        "--rule-set", "ed9", "--design-reading"])
    code = judge12b.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == 2 and report["status"] == "setting_defect"
    assert report["setting_defects"] == [
        "VBKN0_b1.d1_switch.json: batch 'ed9_l1ref', d1_median True"]


# ------------------------------------------------------------------------------ marks (M-5)
def test_reading_markers_of_the_two_readings(ed9_commit) -> None:
    assert ed8.reading_markers(ed8.RULE_SETS["ed8"], True) == {}
    assert ed8.reading_markers(ed8.RULE_SETS["ed9"], False) == {
        "rule_set": "ed9", "run_commit": ed9_commit, "spec_sha256": DESIGN_SPEC}
    assert ed8.reading_markers(ed8.RULE_SETS["ed9"], True)["design_reading"] is True


def test_rule_ed9_is_made_from_the_rule_document() -> None:
    assert judge12b.RULE_ED9 == (f"{ed8.ED9_RULE_DOCUMENT} 8 (T-JR-12b = edition 7 6.4, "
                                 "P-pred of edition 6 6.4)")


def test_tjr_marked_reports_add_the_marks_to_every_run_report(monkeypatch) -> None:
    from types import SimpleNamespace

    monkeypatch.setattr(tjr7.tjr, "_run",
                        lambda args: ({"base": 1}, tjr7.tjr.compare.Problems(), []))
    markers = ed8.reading_markers(ed8.RULE_SETS["ed9"], True)
    args = SimpleNamespace(command="dg3-judge", bundle=None)
    with tjr8.marked_reports(markers), tjr7.edition_7():
        report, _, _ = tjr7.tjr._run(args)
    assert {key: report[key] for key in markers} == markers and report["base"] == 1
    with tjr8.marked_reports({}), tjr7.edition_7():  # the edition 8 reading: no mark
        report, _, _ = tjr7.tjr._run(args)
    assert not set(markers) & set(report)
    assert tjr7.edition_7.__name__ == "edition_7"  # restored


def test_12b_marked_reports_add_the_marks_to_every_written_document(tmp_path: Path) -> None:
    import jp3_12b_judge as judge

    markers = ed8.reading_markers(ed8.RULE_SETS["ed9"], False)
    original = judge._write_new
    with judge12b.marked_reports(markers):
        judge._write_new(tmp_path / "a.json", {"status": "decided"})
    assert judge._write_new is original
    written = json.loads((tmp_path / "a.json").read_text(encoding="utf-8"))
    assert written == {"status": "decided", **markers} and "design_reading" not in written
    with judge12b.marked_reports({}):
        judge._write_new(tmp_path / "b.json", {"status": "decided"})
    assert json.loads((tmp_path / "b.json").read_text(encoding="utf-8")) == {"status": "decided"}


def test_ed9_stop_reports_carry_the_marks(tmp_path: Path, ed9_commit) -> None:
    new = _run_file(tmp_path, "dg3_VBN", None)
    argv, out = _write_report_args(tmp_path, [
        "t12", "--bundle", "VBN", "--new", str(new), "--rule-set", "ed9", "--design-reading"])
    assert tjr8.main(argv) == 2
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["rule_set"] == "ed9" and report["run_commit"] == ed9_commit
    assert report["design_reading"] is True


# ------------------------------------------------------------------------------ sealed (B2-1)
def _step_done(folder: Path, name: str, commit: str, **codes) -> Path:
    done = folder.parent / f"{name}.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": commit, "folder": str(folder),
                                "codes": {"identity_end": {"head": commit, "is_clean": True},
                                          **codes}}), encoding="utf-8")
    return done


def _l1a_run(folder: Path, stem: str, commands: str) -> Path:
    """An L1a r79 run file of ``l1-hash-record`` (harness, inner, base command hash) with its
    ``las_t3_dg3`` sidecar."""
    lines = [{"key": f"L1|s0|g8|{index}|x0", "harness": "g8", "inner": f"x{index}",
              "base": {"commands_sha256": commands}} for index in range(2)]
    path = folder / f"{stem}.json"
    path.write_text(json.dumps({"meta": {}, "results": lines}), encoding="utf-8")
    (folder / f"{stem}.d1_switch.json").write_text(
        json.dumps({"batch": "ed9_l1ref", "d1_median": True}), encoding="utf-8")
    return path


def test_12a_sealed_reading_runs_to_the_end_without_design_reading(tmp_path: Path,
                                                                   ed9_sealed) -> None:
    """Audit B2-1: the sealed reading (64 hex spec, the T9''' state) needs no
    ``--design-reading``; the 12a wrapper reaches the edition 7 judge and its report carries
    the reading marks without ``design_reading``."""
    folder = tmp_path / "runs" / "l1ref_a1"
    folder.mkdir(parents=True)
    vbn, vbn0 = _l1a_run(folder, "L1a_VBN", "a" * 64), _l1a_run(folder, "L1a_VBN0", "a" * 64)
    done = _step_done(folder, "l1ref", ed9_sealed)
    argv, out = _write_report_args(tmp_path, [
        "l1-hash-record", "--bundle", "VBN", "--vbj-l1", str(vbn), "--vbj0-l1", str(vbn0),
        "--step-done", str(done), "--rule-set", "ed9"])
    code = tjr8.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert (code, report["status"]) == (0, "pass"), report
    assert report["pairs"] == 2 and report["same_command_hash"] == 2
    assert report["spec_sha256"] == SEALED_SPEC and report["run_commit"] == ed9_sealed
    assert "design_reading" not in report
    argv2, out2 = _write_report_args(tmp_path / "b", [*argv[:-2], "--design-reading"])
    assert tjr8.main(argv2) == 2  # a sealed spec refuses --design-reading
    assert "--design-reading" in json.loads(out2.read_text(encoding="utf-8"))[
        "setting_defects"][0]


def test_12b_sealed_reading_reaches_the_edition_5_judge(tmp_path: Path, ed9_sealed) -> None:
    """Audit B2-1: the sealed reading passes the wrapper (spec, sidecars) and the edition 7
    step records, and the edition 5 ``decide`` itself writes the record (here it stops on the
    synthetic selection: a judge input, never the spec) with the reading marks and no
    ``design_reading``. The whole decide / judge: the next test section (audit M3-1)."""
    import hashlib

    plan = tmp_path / "runs" / "12b_plan_a1"
    plan.mkdir(parents=True)
    selection = plan / "selection.json"
    selection.write_text(json.dumps({  # one block: the edition 5 decide stops on b2
        "blocks": {"b1": {"seed_index": 0, "plan": "b1_plan.json", "phase": "tau_C"}},
        "outputs": {"b1_plan.json": "0" * 64}, "cell_table": []}), encoding="utf-8")
    selection_sha = hashlib.sha256(selection.read_bytes()).hexdigest()
    plan_done = _step_done(plan, "12b_plan", ed9_sealed, selection_sha256=selection_sha)
    blocks = tmp_path / "runs" / "12b_vbkn0_a1"
    blocks.mkdir(parents=True)
    block = _run_file(blocks, "VBKN0_b1", "ed9_12b")
    blocks_done = _step_done(blocks, "12b_vbkn0", ed9_sealed)
    spec = tmp_path / "spec.md"
    spec.write_text("sealed", encoding="utf-8")
    argv, out = _write_report_args(tmp_path, [
        "decide", "--selection", str(selection), "--selection-sha256", selection_sha,
        "--vbk0", f"b1={block}", "--vbk0-t4h", f"b1={blocks}", "--step-done", str(plan_done),
        "--step-done", str(blocks_done), "--spec", str(spec), "--rule-set", "ed9"])
    code = judge12b.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == 2 and "step_problems" not in report, report
    assert report["reason"] == "decide needs the VBK0 blocks b1 and b2"  # the edition 5 judge
    assert report["spec_sha256"] == SEALED_SPEC and report["rule_set"] == "ed9"
    assert "design_reading" not in report
    assert "spec_sha256" not in json.dumps(report.get("setting_defects") or [])


# ------------------------------------------------------------------------------ sealed, whole
#                                                                               (audit M3-1)
def _sealed_spec(tmp_path: Path, monkeypatch) -> tuple[Path, str]:
    """A stand-in sealed spec document and the ed9 reading (test run commit) whose
    ``spec_sha256`` is its sha256: the edition 7 ``decide`` compares the two."""
    import hashlib

    spec = tmp_path / "spec" / ed8.ED9_RULE_DOCUMENT
    spec.parent.mkdir(parents=True)
    spec.write_text("edition 9 sealed spec stand-in\n", encoding="utf-8")
    sha = hashlib.sha256(spec.read_bytes()).hexdigest()
    monkeypatch.setitem(ed8.RULE_SETS, "ed9", replace(
        ed8.RULE_SETS["ed9"], run_commit=TEST_COMMIT, spec_sha256=sha))
    return spec, sha


def _sidecar(run_file: Path, batch: str) -> None:
    run_file.with_name(f"{run_file.stem}.d1_switch.json").write_text(
        json.dumps({"batch": batch, "d1_median": True}), encoding="utf-8")


T12_KEYS = tuple(f"L{2 if index == 0 else 3}|s0|g6|{index}|x{index}"
                 for index in range(135))
"""The 135 Dg-3 pairs of T-JR-12a: one L2 line (the J-P3 judged one), 134 L3 lines; the g6
family keeps the P4 evidence multiplier k = 1."""
T12_CONDITION_ARRAYS = ("jp3_class", "jp3_plant_state", "jp3_p_tr_Pa", "jp3_used_bound_Pa")


def _t12_side(folder: Path, setting: str, rule_set: ed8.RuleSet) -> tuple[Path, Path]:
    """One r79 Dg-3 side of the ed9 reading in the producer's form: 135 lines with the ``_CM``
    tag, the ``d1_settings`` record and the setting's options (the LSB / probe identity in the
    T4h meta), meta ``keys_file`` of the stored H-6, the ``ed9_12a`` sidecar."""
    import numpy as np

    with ed8.ed8_identity(rule_set):
        identity = ed7.setting_identity(setting)
    on_tag, off_tag = rule_set.treatment_tags
    t4h = folder / f"{setting}_t4h"
    t4h.mkdir(parents=True)
    lines = []
    for index, key in enumerate(T12_KEYS):
        level = key.split("|", 1)[0]
        line = {"key": key, "level": level, "v5_setting": setting, "t4h_file": f"{index}.npz",
                "controller_tag": on_tag if identity["p3_on"] else off_tag,
                "hydraulic_options": copy.deepcopy(identity["hydraulic_options"]),
                "base": {"t_ready_s": 50.0},
                "r79": {"warn_fault": []},
                "hydraulics_record": {"rod_reading_truth_calls": 4, "two_pressure_reads": 4}}
        if rule_set.is_d1_median:  # the r79 line record of C-m (r79_sensor_screen)
            line["d1_settings"] = dict(D1_ON)
        arrays = {"t_s": np.arange(3) * 0.1, "phase": np.array(["level"] * 3)}
        if identity["p3_on"]:
            grade = "normal" if level == "L2" else "conservative"  # one J-P3 judged row
            line["hydraulics_record"]["extend_bound_check"] = {
                **REV7_RECORD, "spec_edition": ed7.ED7_SPEC_EDITION, "sensor_grade": grade,
                "jp3_judged_row": level == "L2"}
            line["run_extend_start_revision"] = 7
            arrays["jp3_t_s"] = arrays["t_s"]
            for name in T12_CONDITION_ARRAYS:
                arrays[name] = np.zeros((3, 4))
        meta = {name: copy.deepcopy(identity[name]) for name in ed7.R79_META_FIELDS}
        meta["controller_tag"] = line["controller_tag"]
        np.savez(t4h / line["t4h_file"], meta_json=np.array(json.dumps(meta)), **arrays)
        lines.append(line)
    keys_file = {"sha256": tjr7.tjr.fixed.H6_SHA256, "n_keys": len(T12_KEYS)}
    run_file = folder / f"dg3_{setting}.json"
    run_file.write_text(json.dumps({"meta": {"keys_file": keys_file}, "results": lines}),
                        encoding="utf-8")
    _sidecar(run_file, "ed9_12a")
    return run_file, t4h


def _t12_judge_file(path: Path, run_file: Path) -> tuple[Path, str]:
    """A ``dg3-judge`` judge file that names every line of the run (4a-8 5; the grades come
    from the patched ``grade_lines``)."""
    import hashlib

    document = json.loads(run_file.read_text(encoding="utf-8"))
    path.write_text(json.dumps({"runs": [{"key": line["key"]} for line in document["results"]],
                                "unmatched": [], "errors": []}), encoding="utf-8")
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def t12_pass_grades(monkeypatch):
    """Every graded line passes: the r79 grading is not this test's subject (the edition 5
    stored-data tests use the same patch)."""
    import h8_noise_judge_4368 as h8

    monkeypatch.setattr(h8, "grade_lines", lambda results, judge: {
        h8.plain_key(run["key"]): {"grade": h8.GRADE_PASS, "level": run["level"]}
        for run in results if "error" not in run})


def test_12a_t12_sealed_reading_judges_the_bundle_to_the_end(tmp_path: Path, monkeypatch,
                                                             t12_pass_grades) -> None:
    """Audit M3-1 (가): ``t12 --bundle VBN`` of VBN against VBN0 in the producer's form (the
    ``_CM`` lines, the ``ed9_12a`` sidecars, a C9 step record) under the sealed reading, no
    ``--design-reading``: the whole edition 4a / 6 / 7 judgement runs (135 pairs, 1 J-P3
    judged row > 0, the ③ rev 7 condition "해당 없음" record) and passes with the marks."""
    _, sha = _sealed_spec(tmp_path, monkeypatch)
    rule_set = ed8.RULE_SETS["ed9"]
    folder = tmp_path / "runs" / "dg3_a1"
    new, new_t4h = _t12_side(folder, "VBN", rule_set)
    base, base_t4h = _t12_side(folder, "VBN0", rule_set)
    done = _step_done(folder, "dg3", TEST_COMMIT)
    judges = tmp_path / "judge"
    judges.mkdir()
    new_judge, new_sha = _t12_judge_file(judges / "dg3_VBN_judge.json", new)
    base_judge, base_sha = _t12_judge_file(judges / "dg3_VBN0_judge.json", base)
    (tmp_path / "cwd").mkdir()
    monkeypatch.chdir(tmp_path / "cwd")  # tool rule (가): the working folder elsewhere
    argv, out = _write_report_args(tmp_path, [
        "t12", "--bundle", "VBN", "--base", str(base), "--base-judge", str(base_judge),
        "--base-judge-sha256", base_sha, "--new", str(new), "--new-judge", str(new_judge),
        "--new-judge-sha256", new_sha, "--new-t4h", str(new_t4h), "--base-t4h", str(base_t4h),
        "--step-done", str(done), "--rule-set", "ed9"])
    code = tjr8.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    basis = {kind: report[kind] for kind in ("failures", "setting_defects", "not_judgeable")}
    assert (code, report["status"]) == (0, "pass"), basis
    assert basis == {"failures": [], "setting_defects": [], "not_judgeable": []}
    assert report["bundle"] == "VBN" and report["base"] == "VBN0" and report["pairs"] == 135
    assert report["J-P3"]["runs_judged"] == 1 and report["jp3_outcome"] == "pass"
    assert report["rev7_condition"]["summary"]["judged_lines"] == 1
    assert report["rev7_condition_records"] == [
        "J-P3 ③ rev 7 condition: no condition read (해당 없음, 기록)"]
    assert report["record_failures"] == []
    assert (report["rule_set"], report["run_commit"], report["spec_sha256"]) == (
        "ed9", TEST_COMMIT, sha)
    assert "design_reading" not in report


def _l1_reference_run(folder: Path, setting: str, keys_file: Path) -> Path:
    """The 4a-8 4.3 L1 reference run of ``setting`` (``rejudge.L1_KEY_COUNT`` plant-truth L1
    lines on the key file, meta ``keys_file``) with its ``ed9_l1ref`` sidecar."""
    import hashlib

    keys = [row["key"] for row in json.loads(keys_file.read_text(encoding="utf-8"))["results"]]
    lines = [{"key": key, "level": "L1", "rod_model": "plant_truth", "v5_setting": setting,
              "candidate": "current", "harness": key.split("|")[2],
              "inner": key.split("|", 4)[4]} for key in keys]
    meta = {"keys_file": {"sha256": hashlib.sha256(keys_file.read_bytes()).hexdigest(),
                          "n_keys": len(keys)}}
    run_file = folder / f"L1_{setting}.json"
    run_file.write_text(json.dumps({"meta": meta, "results": lines}), encoding="utf-8")
    _sidecar(run_file, "ed9_l1ref")
    return run_file


def test_12a_dg3_judge_sealed_reading_writes_the_judge_file(tmp_path: Path,
                                                            monkeypatch) -> None:
    """Audit M3-1 (가), "dg3-judge도 가능하면": ``dg3-judge --setting VBN`` under the sealed
    reading, no ``--design-reading``, on the producer-form Dg-3 run and its L1 reference run
    (C9 step records, sidecars) writes the judge file of every line. The r79 grading
    subprocess (``h8_noise_judge_4368.run_r79_judge``) is replaced by one that names every
    input line: its grades are not this test's subject."""
    import hashlib

    import h8_noise_judge_4368 as h8

    def fake_r79_judge(judge_out: Path, inputs: list[Path]) -> dict:
        dg3 = json.loads(Path(inputs[0]).read_text(encoding="utf-8"))
        runs = [{"key": line["key"]} for line in dg3["results"] if line.get("level") != "L1"]
        Path(judge_out).write_text(json.dumps({"runs": runs, "unmatched": [], "errors": []}),
                                   encoding="utf-8")
        return {"exit_code": 0, "inputs": [str(path) for path in inputs]}

    monkeypatch.setattr(h8, "run_r79_judge", fake_r79_judge)
    _, sha = _sealed_spec(tmp_path, monkeypatch)
    folder = tmp_path / "runs" / "dg3_a1"
    dg3, _ = _t12_side(folder, "VBN", ed8.RULE_SETS["ed9"])
    keys_file = tmp_path / "l1_keys.json"
    count = tjr7.tjr.rejudge.L1_KEY_COUNT
    keys_file.write_text(json.dumps({"results": [{"key": f"L1|s0|g6|{index}|x{index}"}
                                                 for index in range(count)]}),
                         encoding="utf-8")
    l1_folder = tmp_path / "runs" / "l1ref_a1"
    l1_folder.mkdir(parents=True)
    l1 = _l1_reference_run(l1_folder, "VBN", keys_file)
    dones = ["--step-done", str(_step_done(folder, "dg3", TEST_COMMIT)),
             "--step-done", str(_step_done(l1_folder, "l1ref", TEST_COMMIT))]
    judge_out = tmp_path / "judge" / "dg3_VBN_judge.json"
    judge_out.parent.mkdir()
    (tmp_path / "cwd").mkdir()
    monkeypatch.chdir(tmp_path / "cwd")
    argv, out = _write_report_args(tmp_path, [
        "dg3-judge", "--setting", "VBN", "--dg3", str(dg3), "--l1-reference", str(l1),
        "--l1-reference-sha256", hashlib.sha256(l1.read_bytes()).hexdigest(),
        "--l1-keys-file", str(keys_file), "--judge-out", str(judge_out), *dones,
        "--rule-set", "ed9"])
    code = tjr8.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    basis = {kind: report[kind] for kind in ("failures", "setting_defects", "not_judgeable")}
    assert (code, report["status"]) == (0, "pass"), basis
    assert report["judge_rows"] == {"runs": 135, "unmatched": 0, "errors": 0, "lines": 135}
    assert report["judge_sha256"] == hashlib.sha256(judge_out.read_bytes()).hexdigest()
    assert (report["rule_set"], report["run_commit"], report["spec_sha256"]) == (
        "ed9", TEST_COMMIT, sha)
    assert "design_reading" not in report


def test_12a_t12_sealed_reading_refuses_edition_8_lines(tmp_path: Path, monkeypatch,
                                                        t12_pass_grades) -> None:
    """The same bundle made of edition 8 lines (no ``_CM``, no ``d1_settings``) is a setting
    defect under the sealed ed9 reading, never a pass."""
    _sealed_spec(tmp_path, monkeypatch)
    folder = tmp_path / "runs" / "dg3_a1"
    new, new_t4h = _t12_side(folder, "VBN", ed8.RULE_SETS["ed8"])
    base, base_t4h = _t12_side(folder, "VBN0", ed8.RULE_SETS["ed8"])
    done = _step_done(folder, "dg3", TEST_COMMIT)
    new_judge, new_sha = _t12_judge_file(tmp_path / "new_judge.json", new)
    base_judge, base_sha = _t12_judge_file(tmp_path / "base_judge.json", base)
    argv, out = _write_report_args(tmp_path, [
        "t12", "--bundle", "VBN", "--base", str(base), "--base-judge", str(base_judge),
        "--base-judge-sha256", base_sha, "--new", str(new), "--new-judge", str(new_judge),
        "--new-judge-sha256", new_sha, "--new-t4h", str(new_t4h), "--base-t4h", str(base_t4h),
        "--step-done", str(done), "--rule-set", "ed9"])
    code = tjr8.main(argv)
    report = json.loads(out.read_text(encoding="utf-8"))
    assert (code, report["status"]) == (2, "setting_defect")
    assert len(report["setting_defects"]) >= 2 * len(T12_KEYS)  # every line of both sides


def _ed9_12b_rows(rule_set: ed8.RuleSet):
    """``test_jp3_12b_tools.build`` edit: the VBKN0 / VBKN rows in the ed9 producer's form
    (the ``_CM`` tags, the ``d1_settings`` record, the settings' options and LSB / probe
    identity; VBKN with a ③ rev 7 record)."""
    with ed8.ed8_identity(rule_set):
        identities = {name: ed7.setting_identity(name) for name in ("VBKN0", "VBKN")}
    on_tag, off_tag = rule_set.treatment_tags

    def identity_fields(name: str) -> dict:
        identity = identities[name]
        fields = {"lsb_components": list(identity["lsb_components"]),
                  "lsb_settings": copy.deepcopy(identity["lsb_settings"]),
                  "probe_d6_settings": copy.deepcopy(identity["probe_d6_settings"]),
                  "hydraulic_options": copy.deepcopy(identity["hydraulic_options"])}
        if rule_set.is_d1_median:  # the r79 line record of C-m
            fields["d1_settings"] = dict(D1_ON)
        return fields

    def apply(block, vbk0, vbk):
        for row in vbk0.rows.values():
            row.update(controller_tag=off_tag, **identity_fields("VBKN0"))
        for row in vbk.rows.values():
            row["hydraulics_record"]["extend_bound_check"].update(
                rule_revision=7, spec_edition=ed7.ED7_SPEC_EDITION)
            row.update(controller_tag=on_tag, run_extend_start_revision=7,
                       **identity_fields("VBKN"))

    return apply


@pytest.fixture
def world9(tmp_path: Path):
    """The 12b world of the edition 7 tests (``test_ed7_judge.world7``) with the C9 step
    records of the test run commit: the x11 plan step and one VBKN0 / VBKN run step."""
    import hashlib

    import jp3_12b_plan as plan
    import test_jp3_12b_tools as tools12b
    from test_ed7_judge import _done

    noise = tmp_path / "noise.json"
    noise_sha = tools12b.write_noise(noise)
    scan = tmp_path / "scan"
    scan.mkdir()
    out = tmp_path / "12b_plan_a1" / "x11"
    out.parent.mkdir()
    document = plan.select(noise, scan, out, noise_sha256=noise_sha, edition=6)
    runs = tmp_path / "12b_vbkn0_a1"
    runs.mkdir()
    selection = out / "selection.json"
    selection_sha = hashlib.sha256(selection.read_bytes()).hexdigest()
    plan_done = _done(tmp_path / "12b_plan.done", out.parent, TEST_COMMIT,
                      codes={"identity_end": {"head": TEST_COMMIT, "is_clean": True},
                             "selection_sha256": selection_sha})
    runs_done = _done(tmp_path / "12b_vbkn0.done", runs, TEST_COMMIT)
    return {"runs": runs, "plans": out, "selection": selection, "selection_sha": selection_sha,
            "doc": document, "tools": tools12b, "dones": [plan_done, runs_done]}


def _ed9_12b_build(world9, rule_set: ed8.RuleSet) -> tuple[dict, dict]:
    """Both arms of b1 / b2 in the ed9 form, each run file with its ``ed9_12b`` sidecar."""
    with judge12b.edition_8(rule_set), judge7.edition_7():
        written0, written1 = world9["tools"].build(world9, edit=_ed9_12b_rows(rule_set))
    for result, _ in [*written0.values(), *written1.values()]:
        _sidecar(result, "ed9_12b")
    return written0, written1


def _run_12b(args: list[str], capsys) -> tuple[int, dict]:
    code = judge12b.main(args)
    capsys.readouterr()
    out = Path(args[args.index("--out") + 1])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_12b_sealed_reading_decides_and_judges_to_the_end(world9, tmp_path: Path, monkeypatch,
                                                          capsys) -> None:
    """Audit M3-1 (가): under the sealed ed9 reading (``--spec`` = a document whose sha256 is
    the reading's ``spec_sha256``), no ``--design-reading``: ``decide`` of VBKN0 b1 / b2 is
    ``decided`` (the edition 7 ``_cmd_decide`` spec comparison, ``spec_v7_is_sealed`` true,
    P-pred), and ``judge`` of VBKN against VBKN0 with that decision passes; a spec document of
    another sha256 makes the decision a setting defect."""
    from test_ed7_judge import _add_condition_arrays

    spec, sha = _sealed_spec(tmp_path, monkeypatch)
    rule_set = ed8.RULE_SETS["ed9"]
    tools12b = world9["tools"]
    monkeypatch.chdir(tmp_path)
    written0, written1 = _ed9_12b_build(world9, rule_set)
    dones = [item for done in world9["dones"] for item in ("--step-done", str(done))]
    reading = ["--rule-set", "ed9"]

    other = tmp_path / "other_spec.md"
    other.write_text("another document\n", encoding="utf-8")
    refused = world9["runs"] / "decision_other_spec.json"
    code, record = _run_12b(tools12b.decide_args(world9, written0, refused, expect=False)
                            + dones + ["--spec", str(other)] + reading, capsys)
    assert (code, record["status"]) == (2, "setting_defect")
    assert record["ed7_record"]["spec_v7_is_sealed"] is False
    assert record["reason"].startswith("the sealed jp3_remedy_spec_v7.md is not the one")

    decision = world9["runs"] / "decision.json"
    code, record = _run_12b(tools12b.decide_args(world9, written0, decision, expect=False)
                            + dones + ["--spec", str(spec)] + reading, capsys)
    assert (code, record["status"]) == (0, "decided"), record.get("reason")
    extra = record["ed7_record"]
    assert extra["spec_v7_is_sealed"] is True and extra["inputs_sha256"]["spec_v7"] == sha
    assert extra["decision_shape_problems"] == [] and record["blocks"] == ["b1", "b2"]
    assert extra["k_allow"] == record["allow_k"] == record["p_pred"]["k_allow"]
    assert record["rule_allow_k"] == judge12b.RULE_ED9
    assert (record["rule_set"], record["run_commit"], record["spec_sha256"]) == (
        "ed9", TEST_COMMIT, sha)
    assert "design_reading" not in record

    _add_condition_arrays(written1)
    out = world9["runs"] / "judge.json"
    code, report = _run_12b(tools12b.judge_args(world9, written0, written1, decision, out)
                            + dones + reading, capsys)
    assert (code, report["status"]) == (0, "pass"), report.get("problems")
    assert report["problems"] == {"setting_defects": [], "not_judgeable": [], "failures": []}
    assert report["n_opp"] > 0 and report["ready_rule"]["verdict"] == "pass"
    summary = report["rev7_condition"]["summary"]
    assert summary["no_event_lines"] == summary["judged_lines"] > 0
    assert (report["rule_set"], report["run_commit"], report["spec_sha256"]) == (
        "ed9", TEST_COMMIT, sha)
    assert "design_reading" not in report


def test_12b_sealed_reading_refuses_edition_8_rows(world9, tmp_path: Path, monkeypatch,
                                                   capsys) -> None:
    """The same world made of edition 8 rows (no ``_CM``, no ``d1_settings``) never decides
    under the sealed ed9 reading: a VBKN0 identity setting defect."""
    spec, _ = _sealed_spec(tmp_path, monkeypatch)
    monkeypatch.chdir(tmp_path)
    ed8_reading = ed8.RULE_SETS["ed8"]
    with judge12b.edition_8(ed8_reading), judge7.edition_7():
        written0, _ = world9["tools"].build(world9, edit=_ed9_12b_rows(ed8_reading))
    for result, _ in written0.values():
        _sidecar(result, "ed9_12b")
    dones = [item for done in world9["dones"] for item in ("--step-done", str(done))]
    out = world9["runs"] / "decision.json"
    code, record = _run_12b(world9["tools"].decide_args(world9, written0, out, expect=False)
                            + dones + ["--spec", str(spec), "--rule-set", "ed9"], capsys)
    assert (code, record["status"]) == (2, "setting_defect")
    assert "VBKM0 identity problems" in record["reason"]


def test_batch_maps_name_the_r79_batches() -> None:
    import run_v5

    for mapping in (tjr8.BATCH_OF_OPTION, judge12b.BATCH_OF_OPTION):
        assert set(mapping.values()) <= set(run_v5.ED9_R79_BATCHES)
    assert ed8.R79_RULE_SETS == ("ed8", "ed9")
