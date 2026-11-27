"""436.9 edition 8 D-1 / D-1b / D-1c at the judge commit T8''' (``control_d1_settings.md`` 4):
the J-P3 judged and ③-off setting names of edition 8 inside the edition 8 judges only.

The shared module ``j_p3_inputs.py`` is a run path module of the run commit C8 and stays
byte-identical; ``jp3_ed8_judge.ed8_jp3_settings`` adds the edition 8 names for one call and
restores the C8 tuples afterwards. T-c judges producer-form lines with the real J-P3 path
(``jp3_of`` -> ``jp3_ed7_judge.jp3_of_rows`` -> ``jp3_j9main_judge.j_p3_rows`` ->
``j_p3_inputs.j_p3_over_rows`` -> ``extend_start_bound.j_p3_judgement_rev5``); only the two T4h
reads are replaced. No stored result line is read.
"""
from __future__ import annotations

import ast
import copy
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (COUPLED_DIR, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import j_p3_inputs  # noqa: E402
import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import jp3_tjr_judge as tjr  # noqa: E402
import jp3_tjr_judge_ed8 as tjr8  # noqa: E402
import run_v5  # noqa: E402

RUN_COMMIT = "56849248371b4916e2fe683265e7abffdd6fb8d7"
T8PP_COMMIT = "5955f25baa2bc0ebc8d7587747752d46def8cbb4"
T8PPP_COMMIT = "2263b2461238da7f93eda147838c01c847315561"
J_P3_INPUTS_PATH = "04_scripts/04_hydraulic/coupled/j_p3_inputs.py"
C8_P3_OFF_SETTINGS = ("VBJ0", "VBK0", "VBL0", "VBKL0", "VBM0", "VBKM0")
C8_REV5_JUDGED_SETTINGS = (
    "VBJ", "LSJ1", "LSJ2", "LSJ3", "LSJ4", "VBK",
    "VBL", "LSL1", "LSL2", "LSL3", "LSL4", "VBKL", "VBLc005", "VBLc04", "VBLv05", "VBLv15",
    "VBM", "LSM1", "LSM2", "LSM3", "LSM4", "VBKM", "VBMslow", "VBMfast", "VBMc005", "VBMc04")
"""The two ``j_p3_inputs`` tuples of C8 (``j_p3_inputs.py:39`` and ``:67-68``)."""
ED8_RULE_JUDGED = ("VBN", "LSN1", "LSN2", "LSN3", "LSN4", "VBKN", "VBNslow", "VBNfast",
                   "VBNc005", "VBNc04")
"""Spec v8 3.6:154-157, 5.1, 5.2, 9:332 (``control_d1_settings.md`` 1): written out here, apart
from the tool constant, so a changed constant fails."""
ED8_RULE_P3_OFF = ("VBN0", "VBKN0")
CS_JUDGED = ("VBNslow", "VBNfast", "VBNc005", "VBNc04")
CD_SETTINGS = ("VBN", "VBNslow")
CD_LINES_PER_SETTING = 12
LEG_COUNT = 4
JP3_TOLERANCE_PA = 0.6e5
CLEAN_BASIS = {"failures": [], "setting_defects": [], "not_judgeable": []}
JUDGED_LINE_EVIDENCE_TEXT = "J-P3 judged event line"
"""``jp3_baseline_compare.judged_line_evidence_problems`` on an event line without rod reads."""
EDITION_7_AND_6_ENTRY_MODULES = ("jp3_ed6_judge.py", "jp3_ed7_judge.py", "jp3_tjr_judge_ed7.py",
                                 "jp3_12b_judge_ed7.py", "jp3_j9main_judge.py",
                                 "jp3_tjr_judge.py", "j_p3_inputs.py")
EDITION_8_MODULES = ("jp3_ed8_judge.py", "jp3_tjr_judge_ed8.py")
T8PPP_CHANGED_PATHS = ("04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py",
                       "04_scripts/04_hydraulic/coupled/jp3_tjr_judge_ed8.py")


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                          timeout=300, check=True).stdout


# ------------------------------------------------------------------------------ producer lines
def rev7_record(sensor_grade: str = "normal") -> dict:
    """An ``extend_bound_check`` made by the 03_src ③ rev 7 code: the identity of
    ``ExtendStartBound(revision=7)`` (rule revision 7, spec edition 10902ffd) on one extending
    read without a breach, through ``ExtendBoundCheckRev5.record`` and a JSON round trip (the
    form of a stored line)."""
    from outrigger_sim.control import extend_start_bound as esb

    identity = esb.ExtendStartBound(revision=esb.EXTEND_SEED_FIX_REVISION).identity()
    check = esb.ExtendBoundCheckRev5(np.full(LEG_COUNT, JP3_TOLERANCE_PA), sensor_grade)
    check.add(0.1, [esb.PeriodClass.EXT] * LEG_COUNT, np.full(LEG_COUNT, 50.0e5),
              np.full(LEG_COUNT, 40.0e5), ["moving_ext"] * LEG_COUNT, {"identity": identity})
    return json.loads(json.dumps(check.record()))


def producer_line(job: dict) -> dict:
    """A ``run_v5`` edition 8 line of ``job`` (its setting's identity fields, tag, top-level
    ``ed8_settings``; a ③-on line with its rev 7 record, a ③-off line without one)."""
    with ed8.ed8_identity():
        identity = ed7.setting_identity(job["setting"])
    line = {"job": dict(job),
            "controller_tag": ed8.ED8_TAG if identity["p3_on"] else ed8.ED8_P3_OFF_TAG,
            **{name: copy.deepcopy(identity[name]) for name in (
                "hydraulic_options", "lsb_components", "lsb_settings", "probe_d6_settings")},
            "ed8_settings": copy.deepcopy(ed8.ED8_SETTINGS_EXPECTED),
            "head_only_declared": False,
            "event_output": {"reapproach_starts": [12.5]},
            "hydraulics_record": {"rod_reading_truth_calls": 3, "two_pressure_reads": 3},
            "commands_sha256": "a" * 64, "t4h_file": f"{job['setting']}_{job['case']}.npz"}
    if identity["p3_on"]:
        line["hydraulics_record"]["extend_bound_check"] = rev7_record()
    return line


def case_lines() -> list[dict]:
    return [producer_line(job) for job in run_v5.ed8_batch_jobs(run_v5.ED8_CASES_BATCH)]


def lines_of(settings: tuple[str, ...], per_setting: int = 1) -> list[dict]:
    """``per_setting`` lines of each setting on the case E / F jobs (eps varied for distinct
    jobs; J-P3 reads no job field but the setting)."""
    base_jobs = [job for job in run_v5.ed8_batch_jobs(run_v5.ED8_CASES_BATCH)
                 if job["setting"] == "VBN"]
    lines = []
    for setting in settings:
        for index in range(per_setting):
            job = {**base_jobs[index % len(base_jobs)], "setting": setting,
                   "eps": 0.001 * index}
            lines.append(producer_line(job))
    return lines


@pytest.fixture()
def t4h_reads(monkeypatch):
    """The two T4h reads only (no T4h file here): the rod reading of an event line
    (``judge_stage1_4368.rod_reading``) is present, the ③ rev 7 condition
    (``jp3_ed7_judge.condition_judgement``) is a pass summary. J-P3 itself is not stubbed."""
    import judge_stage1_4368 as path1

    monkeypatch.setattr(path1, "rod_reading", lambda row, folders: True)
    monkeypatch.setattr(ed7, "condition_judgement", lambda rows, folders: {
        "summary": {"status": "pass"}, "lines": []})


# ------------------------------------------------------------------------------ T-a
def test_a_judged_names_are_the_rule_and_run_v5_sets() -> None:
    judged = set(ed8.ED8_JP3_JUDGED_SETTINGS)
    record = set(run_v5.ED8_SENSITIVITY_RECORD_SETTINGS)
    p3_off = set(ed8.ED8_P3_OFF_SETTINGS)
    assert judged == set(ED8_RULE_JUDGED)
    assert p3_off == set(ED8_RULE_P3_OFF)
    assert judged == (set(run_v5.ED8_JUDGED_SETTINGS) | {"VBKN"}
                      | set(run_v5.ED8_SENSITIVITY_SETTINGS))
    assert not judged & record and not judged & p3_off and not record & p3_off
    assert judged | record | p3_off == set(run_v5.ED8_SETTINGS)
    assert len(run_v5.ED8_SETTINGS) == 18
    for name in sorted(judged | record):
        assert run_v5.ED8_SETTINGS[name][1].get("extend_start_rev7") is True, name
    for name in sorted(p3_off):
        assert "extend_start_rev7" not in run_v5.ED8_SETTINGS[name][1], name


# ------------------------------------------------------------------------------ T-b
def test_b_override_inside_and_c8_tuples_outside() -> None:
    saved_judged, saved_off = j_p3_inputs.REV5_JUDGED_SETTINGS, j_p3_inputs.P3_OFF_SETTINGS
    assert (saved_judged, saved_off) == (C8_REV5_JUDGED_SETTINGS, C8_P3_OFF_SETTINGS)
    with ed8.ed8_jp3_settings():
        for setting in ED8_RULE_P3_OFF:
            assert j_p3_inputs.is_p3_expected(ed8.ED8_P3_OFF_TAG, setting) is False
        for setting in ED8_RULE_JUDGED:
            assert j_p3_inputs.is_p3_expected(ed8.ED8_TAG, setting) is True
            assert setting in j_p3_inputs.REV5_JUDGED_SETTINGS
        assert j_p3_inputs.REV5_JUDGED_SETTINGS[:len(saved_judged)] == saved_judged
        assert j_p3_inputs.P3_OFF_SETTINGS[:len(saved_off)] == saved_off
    assert j_p3_inputs.REV5_JUDGED_SETTINGS is saved_judged
    assert j_p3_inputs.P3_OFF_SETTINGS is saved_off
    assert tjr.REV5_JUDGED_SETTINGS is j_p3_inputs.REV5_JUDGED_SETTINGS
    assert j_p3_inputs.is_p3_expected(ed8.ED8_P3_OFF_TAG, "VBN0") is True  # the C8 reading


def test_b_override_restored_after_an_exception() -> None:
    saved_judged, saved_off = j_p3_inputs.REV5_JUDGED_SETTINGS, j_p3_inputs.P3_OFF_SETTINGS
    with pytest.raises(RuntimeError), ed8.ed8_jp3_settings():
        raise RuntimeError
    assert j_p3_inputs.REV5_JUDGED_SETTINGS is saved_judged
    assert j_p3_inputs.P3_OFF_SETTINGS is saved_off


def test_b_nested_override_adds_each_name_once() -> None:
    with ed8.ed8_jp3_settings(), ed8.ed8_jp3_settings():
        judged = j_p3_inputs.REV5_JUDGED_SETTINGS
        assert len(judged) == len(set(judged)) == len(C8_REV5_JUDGED_SETTINGS) + 10
    assert j_p3_inputs.REV5_JUDGED_SETTINGS == C8_REV5_JUDGED_SETTINGS


def test_b_shared_module_is_the_c8_blob() -> None:
    c8_blob = _git("rev-parse", f"{RUN_COMMIT}:{J_P3_INPUTS_PATH}").strip()
    assert _git("hash-object", str(ROOT / J_P3_INPUTS_PATH)).strip() == c8_blob


def test_b_tjr_binding_inside_edition_8_and_restored() -> None:
    saved = tjr.REV5_JUDGED_SETTINGS
    with tjr8.edition_8():
        assert "VBN" in tjr.REV5_JUDGED_SETTINGS and "VBN0" not in tjr.REV5_JUDGED_SETTINGS
        assert tjr.REV5_JUDGED_SETTINGS is j_p3_inputs.REV5_JUDGED_SETTINGS
    assert tjr.REV5_JUDGED_SETTINGS is saved is j_p3_inputs.REV5_JUDGED_SETTINGS
    with pytest.raises(RuntimeError), tjr8.edition_8():
        raise RuntimeError
    assert tjr.REV5_JUDGED_SETTINGS is saved
    assert j_p3_inputs.REV5_JUDGED_SETTINGS == C8_REV5_JUDGED_SETTINGS
    assert j_p3_inputs.P3_OFF_SETTINGS == C8_P3_OFF_SETTINGS


# ------------------------------------------------------------------------------ T-c
def test_c_producer_lines_are_edition_8_lines() -> None:
    """The T-c lines carry the edition 8 identity (the judge's own reading) and a rev 7
    record made by the 03_src code."""
    lines = case_lines()
    assert len(lines) == 10
    assert ed8.identity_defects(lines) == []
    record = lines[0]["hydraulics_record"]["extend_bound_check"]
    assert (record["rule_revision"], record["spec_edition"]) == (7, "10902ffd")
    assert record["jp3_judged_row"] is True


def test_c_cases_lines_are_ten_judged_rows(t4h_reads) -> None:
    lines = case_lines()
    jp3 = ed8.jp3_of(lines, ())
    assert jp3["J-P3_judged_rows"] == 10
    assert jp3["basis"] == CLEAN_BASIS
    not_judgeable = jp3["basis"]["not_judgeable"]
    assert "J-P3 0 judged rows" not in not_judgeable
    assert "J-P3 no_judged_runs" not in not_judgeable
    assert jp3["J-P3"]["rev7"]["status"] == "pass"
    # regression watch: the same lines outside the edition 8 context judge 0 rows (the C8
    # tuples know no edition 8 name; T8'' read every edition 8 run like this)
    assert ed7.jp3_judged_rows(ed7.jp3_of_rows(lines, ())) == 0


@pytest.mark.parametrize(("settings", "per_setting", "judged"), [
    (CS_JUDGED, 1, 4),
    (CD_SETTINGS, CD_LINES_PER_SETTING, 24),
])
def test_c_stage_line_sets_are_judged(t4h_reads, settings, per_setting, judged) -> None:
    jp3 = ed8.jp3_of(lines_of(settings, per_setting), ())
    assert jp3["J-P3_judged_rows"] == judged
    assert jp3["basis"] == CLEAN_BASIS


def test_c_record_settings_are_never_judged(t4h_reads) -> None:
    jp3 = ed8.jp3_of(lines_of(tuple(run_v5.ED8_SENSITIVITY_RECORD_SETTINGS)), ())
    assert jp3["J-P3_judged_rows"] == 0
    assert jp3["J-P3"]["rev7_unjudged_setting_runs"] == 6
    assert jp3["basis"]["setting_defects"] == []
    assert jp3["basis"]["failures"] == []
    assert "J-P3 0 judged rows" in jp3["basis"]["not_judgeable"]


def test_c_p3_off_line_is_no_expected_row(t4h_reads) -> None:
    """D-1b: a VBN0 line (③-off tag, no ③ record) with the cases lines is not a J-P3 row."""
    vbn0 = producer_line({**run_v5.ed8_batch_jobs(run_v5.ED8_CASES_BATCH)[0], "setting": "VBN0"})
    assert vbn0["controller_tag"] == ed8.ED8_P3_OFF_TAG
    assert "extend_bound_check" not in vbn0["hydraulics_record"]
    jp3 = ed8.jp3_of([*case_lines(), vbn0], ())
    assert jp3["J-P3_judged_rows"] == 10
    assert jp3["J-P3"]["runs_expected"] == 10
    assert jp3["J-P3"]["rule_missing_runs"] == 0
    assert jp3["basis"] == CLEAN_BASIS


# ------------------------------------------------------------------------------ T-d
def _vbn_line_without_rod_reads() -> dict:
    """A 12a VBN new line (r79 event line, level L2) whose P4 evidence has no rod read."""
    return {"key": "L2|s1|g4|R12", "level": "L2", "v5_setting": "VBN",
            "hydraulics_record": {"extend_bound_check": rev7_record(),
                                  "rod_reading_truth_calls": 0, "two_pressure_reads": 0}}


def _judged_line_texts(problems) -> list[str]:
    return [text for text in problems.setting_defects if JUDGED_LINE_EVIDENCE_TEXT in text]


def test_d_check_lines_reads_the_vbn_judged_line_evidence() -> None:
    import jp3_baseline_compare as compare

    problems = compare.Problems()
    with tjr8.edition_8(), tjr8.tjr7.edition_7():
        assert "VBN" in tjr.REV5_JUDGED_SETTINGS and "VBN0" not in tjr.REV5_JUDGED_SETTINGS
        tjr._check_lines("VBN", {}, {"k1": _vbn_line_without_rod_reads()}, problems)
    texts = _judged_line_texts(problems)
    assert len(texts) == 1 and texts[0].startswith("new k1: ")


def test_d_without_the_edition_8_names_the_check_is_skipped(monkeypatch) -> None:
    """T8'' reproduced: the VBN bundle inside the edition 7 wrapper without the edition 8 J-P3
    names skips the judged-line evidence check silently."""
    import jp3_baseline_compare as compare

    monkeypatch.setattr(tjr8.tjr7, "ED7_BUNDLE", tjr8.ED8_BUNDLE)
    monkeypatch.setattr(tjr8.tjr7, "ED7_BASE", tjr8.ED8_BASE)
    problems = compare.Problems()
    with tjr8.tjr7.edition_7():
        tjr._check_lines("VBN", {}, {"k1": _vbn_line_without_rod_reads()}, problems)
    assert _judged_line_texts(problems) == []


# ------------------------------------------------------------------------------ T-e
def test_e_changes_since_t8pp_are_the_two_judges_and_tests() -> None:
    """The tracked paths that T8''' changed against T8'' (the fixed commit range; T8''''
    ``test_ed8_gate_p80_key.py`` checks its own change against T8''')."""
    changed = [path for path in _git("diff", "--name-only", T8PP_COMMIT, T8PPP_COMMIT)
               .splitlines() if path]
    for path in changed:
        assert path in T8PPP_CHANGED_PATHS or path.startswith("05_tests/"), path


def _python_files(folder: Path) -> list[Path]:
    return sorted(path for path in folder.rglob("*.py") if "__pycache__" not in path.parts)


def test_e_override_is_used_by_the_edition_8_judges_only() -> None:
    users = sorted(path.name for folder in (ROOT / "04_scripts", ROOT / "03_src")
                   for path in _python_files(folder)
                   if "ed8_jp3_settings" in path.read_text(encoding="utf-8"))
    assert users == sorted(EDITION_8_MODULES)


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


@pytest.mark.parametrize("name", EDITION_7_AND_6_ENTRY_MODULES)
def test_e_older_editions_never_import_the_edition_8_judges(name) -> None:
    imported = _imported_modules(COUPLED_DIR / name)
    assert not imported & {"jp3_ed8_judge", "jp3_tjr_judge_ed8"}, name
