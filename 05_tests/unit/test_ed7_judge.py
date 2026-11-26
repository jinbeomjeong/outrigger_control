"""436.9 edition 7 judge commit T (``jp3_remedy_spec_v7.md`` 5.2, P7-11; erratum 1 1-2 / 1-3).

* ``jp3_ed7_rules``: ``grid_run_index`` (G1 ``run_id`` string, user decision 8), the fixed table
  sum (Y7-5 / Y7-6 unit tests: probe failure + unobserved failure of one row, a passing fixed
  unit adds nothing, single fixed failure + four unobserved singles, the boundary, one phase
  counted once, no unobserved unit), the two-way reproduction comparison and the G1 count with
  the D VBM fixed failures; the Q7-D3 twist records (a missing block is None, never 0).
* ``jp3_ed7_judge``: ``sens_outcome`` (fail -> pass and pass -> fail are ``setting_defect`` before
  any count, a record setting is never compared), ``g1_outcome`` (D VBM failure 1 + G1 3 fail,
  a D VBMslow failure is not counted, U832 lines are a record, FAULT, missing V0, no
  opportunity), the run step record check, the G1 V0 run by a string ``run_id``; ``main`` end to
  end on the pre-seal reproduction lines of the producer (``ed7_probe.py`` output with its
  ``<stem>_t4h`` folder and bare ``t4h_file`` names) from another working folder: ``probe-repro``
  (pass; a changed hash fails and is a fixed-table difference), ``confirm`` (the D 24 lines and
  the D VBM lines as G1 lines) and ``sens`` (the VBMslow probe units), with every status list
  asserted; the not-judgeable / defect / error branches through ``main``.
* ``jp3_12b_judge_ed7``: the decision file form of erratum 1 1-3, ``decide`` and ``judge`` end to
  end with the edition 7 identity, the ``--step-done`` refusal.
* ``jp3_tjr_judge_ed7``: the VBM bundle patches and their restoration, the identity of both
  sides from the T4h meta, the step record refusal.
* ``jp3_rev7_condition``: the report's code identity (HEAD, ``is_clean``; audit M-6).
* (Edition 8 tree: the edition 7 P7-11 run path tests are not carried over; the edition 8
  P8-11 test is ``test_ed8_run_path.py``.)

The stored reproduction (``j9_runs/b46bdf8f/repro_a2``) is read from
``OUTRIGGER_RECORDS_ROOT`` (default: this checkout); its ``spec_edition`` is the draft 85ce6e2a,
which the end-to-end tests set as the expected edition (``monkeypatch``) - at C it is 10902ffd.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (COUPLED_DIR, ROOT / "03_src", Path(__file__).resolve().parent):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_12b_judge as judge12b  # noqa: E402
import jp3_12b_judge_ed7 as judge12b7  # noqa: E402
import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed7_rules as rules  # noqa: E402
import jp3_rev7_condition as rev7  # noqa: E402
import jp3_tjr_judge as tjr  # noqa: E402
import jp3_tjr_judge_ed7 as tjr7  # noqa: E402

from outrigger_sim.control import extend_start_bound  # noqa: E402

CODE_ROOT = Path(ed7.__file__).resolve().parents[3]
"""The checkout the judge modules are imported from (the worktree; tests may run from a copy)."""
DATA_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", ROOT))
CAUSE = DATA_ROOT / "06_analysis" / "02_control" / "j_p3_cause"
REPRO = CAUSE / "j9_runs" / "b46bdf8f" / "repro_a2"
REPRO_ROWS = REPRO / "ed7_probe_a2.jsonl"
PROBE_ROWS = CAUSE / "j9_runs" / "6bfb2560" / "ed7_probe_a1" / "ed7_probe.jsonl"
FIXED_TABLE = CAUSE / "ed7_design" / "fixed_table_b46bdf8f" / "fixed_table_a2.json"
GRID_KEYS = CAUSE / "ed6_design" / "keys" / "confirm_b_grid192.json"
PROBE_KEYS = CAUSE / "ed7_design" / "tool_6bfb2560" / "keys" / "probe_keys_ed7.json"
SENS_KEYS = CAUSE / "ed7_design" / "keys_seal_b46bdf8f" / "sens_keys_ed7.json"
V0_MAIN = DATA_ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5" / "main.jsonl"
DRAFT_EDITION = "85ce6e2a"
B46 = "b46bdf8fdbad730eabf9226c5e1cfed0e980b5e9"
HAS_REPRO = all(path.is_file() for path in (REPRO_ROWS, PROBE_ROWS, FIXED_TABLE, GRID_KEYS,
                                            PROBE_KEYS, SENS_KEYS, V0_MAIN))
needs_repro = pytest.mark.skipif(not HAS_REPRO, reason="stored probe / reproduction not present")


# ------------------------------------------------------------------------------ G1 run_id
@pytest.mark.parametrize(("value", "expected"), [("5", 5), ("0", 0), (5, 5), (" 12 ", 12)])
def test_grid_run_index_reads_the_sealed_string_run_id(value, expected) -> None:
    assert rules.grid_run_index({"run_id": value}) == expected


@pytest.mark.parametrize("value", [None, True, "x", "-1", -1, 1.0, "5.0"])
def test_grid_run_index_refuses_other_values(value) -> None:
    with pytest.raises(ValueError):
        rules.grid_run_index({"run_id": value})


def test_grid_v0_run_finds_the_stored_run_by_a_string_run_id(tmp_path) -> None:
    """User decision 8: the edition 6 reader compared ``pair["run_id"] >= len(...)`` and raised
    TypeError on the sealed string; the edition 7 reader takes ``int(run_id)``."""
    runs = [{"commands_sha256": "a"}, {"commands_sha256": "b", "pass": True}]
    (tmp_path / "grid.json").write_text(json.dumps({"results": [{"key": "k", "runs": runs}]}),
                                        encoding="utf-8")
    pair = {"file": "grid.json", "key": "k", "run_id": "1", "v0_commands_sha256": "b"}
    assert ed7.grid_v0_run(tmp_path, pair)["pass"] is True
    for change in ({"v0_commands_sha256": "a"}, {"run_id": "2"}, {"run_id": "one"},
                   {"key": "other"}):
        with pytest.raises(ed7.NotJudgeable):
            ed7.grid_v0_run(tmp_path, {**pair, **change})


# ------------------------------------------------------------------------------ fixed table sum
def _unit(setting: str, row: str, phase: str, failed: bool) -> dict:
    return {"setting": setting, "row": row, "phase": phase, "failed": failed}


def test_fixed_failure_and_an_unobserved_failure_of_one_row_fail() -> None:
    result = rules.cluster_judgement_with_fixed(
        [_unit("VBMslow", "R12", "o0.025", True), _unit("VBMslow", "S1", "e0", False)],
        [("VBMslow", "R12", "o0")])
    assert result["status"] == "fail"
    assert result["multi_phase_clusters"] == ["VBMslow R12"]
    assert result["single_phase_clusters"] == []


def test_a_passing_fixed_unit_adds_nothing() -> None:
    units = [_unit("VBMfast", "R12", "o0.025", True), _unit("VBMfast", "S1", "e0", False)]
    alone = rules.cluster_judgement_with_fixed(units, [])
    assert alone["status"] == "pass" and alone["single_phase_clusters"] == ["VBMfast R12"]
    passing_fixed = [{"setting": "VBMfast", "row": "R12", "phase": "o0", "verdict": "pass"}]
    assert rules.fixed_failed_units(passing_fixed) == set()
    assert rules.cluster_judgement_with_fixed(units, rules.fixed_failed_units(passing_fixed)) \
        == alone


def test_one_fixed_single_and_four_unobserved_singles_fail_over_the_four_settings() -> None:
    """k = 4 counted over the four judged settings at once (6.2), never per setting."""
    singles = [_unit(setting, f"R{n}", "e0", True)
               for n, setting in enumerate(("VBMslow", "VBMfast", "VBMc005", "VBMc04"))]
    result = rules.cluster_judgement_with_fixed(singles, [("VBMslow", "S7", "e0.001")])
    assert result["status"] == "fail" and len(result["single_phase_clusters"]) == 5
    assert rules.cluster_judgement_with_fixed(singles[:3], [("VBMslow", "S7", "e0.001")])[
        "status"] == "pass"


def test_a_phase_failed_by_both_sources_counts_once() -> None:
    result = rules.cluster_judgement_with_fixed([_unit("VBMc04", "R12", "o0", True)],
                                                [("VBMc04", "R12", "o0")])
    assert result["single_phase_clusters"] == ["VBMc04 R12"]
    assert result["multi_phase_clusters"] == [] and result["status"] == "pass"


def test_no_unobserved_unit_is_not_judgeable_even_with_fixed_failures() -> None:
    assert rules.cluster_judgement_with_fixed([], [])["status"] == "not_judgeable"
    one = rules.cluster_judgement_with_fixed([], [("VBMslow", "S7", "e0.001")])
    assert one["status"] == "not_judgeable" and one["unobserved_units"] == 0


def test_reproduction_differences_go_both_ways() -> None:
    fixed = {"a": {"verdict": "fail", "commands_sha256": "x"},
             "b": {"verdict": "pass", "commands_sha256": "y"},
             "c": {"verdict": "pass", "commands_sha256": "z"}}
    rerun = {"a": {"verdict": "pass", "commands_sha256": "x"},
             "b": {"verdict": "fail", "commands_sha256": "y"},
             "d": {"verdict": "pass"}}
    found = rules.reproduction_differences(fixed, rerun, ("commands_sha256", "verdict"))
    assert {(d["unit"], d.get("field"), d.get("difference")) for d in found} == {
        ("a", "verdict", None), ("b", "verdict", None), ("c", None, "missing in the rerun"),
        ("d", None, "not in the fixed table")}
    assert rules.reproduction_differences(fixed, fixed, ("verdict",)) == []
    missing_field = rules.reproduction_differences({"a": {"verdict": "pass"}},
                                                   {"a": {}}, ("verdict",))
    assert missing_field[0]["missing_field"] is True


def test_confirmation_count_adds_the_d_vbm_failures() -> None:
    assert rules.confirmation_judgement(["g1", "g2", "g3"], ["d1"], 168)["status"] == "fail"
    assert rules.confirmation_judgement(["g1", "g2", "g3"], [], 168)["status"] == "pass"
    assert rules.confirmation_judgement([], [], 0)["status"] == "not_judgeable"


# ------------------------------------------------------------------------------ sens outcome
def _table(units=(), d_lines=()) -> dict:
    return {"sens40_units": list(units), "d24_lines": list(d_lines)}


def _fixed_unit(setting, row, phase, verdict, sha="h") -> dict:
    return {"setting": setting, "row": row, "phase": phase, "verdict": verdict,
            "commands_sha256": sha}


def _sens_unit(setting, row, phase, verdict, role, sha="h") -> dict:
    return {"id": ed7.unit_id(setting, row, phase), "setting": setting, "row": row,
            "phase": phase, "verdict": verdict, "role": role, "commands_sha256": sha}


def test_sens_outcome_sums_the_fixed_failure_into_the_cluster_rule() -> None:
    table = _table([_fixed_unit("VBMslow", "R12", "o0", "fail")])
    units = [_sens_unit("VBMslow", "R12", "o0", "fail", "probe_unit"),
             _sens_unit("VBMslow", "R12", "o0.025", "fail", "unobserved"),
             _sens_unit("VBMb069", "R12", "o0", "fail", "record")]
    outcome = ed7.sens_outcome(units, table)
    assert outcome["reproduction"]["differences"] == []
    assert outcome["cluster"]["multi_phase_clusters"] == ["VBMslow R12"]
    assert outcome["basis"] == {"failures": ["cluster rule (k = 4, four judged settings)"],
                                "setting_defects": [], "not_judgeable": []}
    assert outcome["record_settings_failures"] == ["VBMb069 R12 o0"]


@pytest.mark.parametrize(("fixed_verdict", "rerun_verdict"), [("fail", "pass"),
                                                              ("pass", "fail")])
def test_sens_reproduction_difference_is_a_setting_defect_before_any_count(
        fixed_verdict, rerun_verdict) -> None:
    table = _table([_fixed_unit("VBMfast", "S7", "e0.001", fixed_verdict)])
    units = [_sens_unit("VBMfast", "S7", "e0.001", rerun_verdict, "probe_unit"),
             _sens_unit("VBMfast", "R12", "o0", "fail", "unobserved"),
             _sens_unit("VBMfast", "R12", "o0.025", "fail", "unobserved")]
    outcome = ed7.sens_outcome(units, table)
    assert outcome["cluster"] is None  # no count at all
    assert outcome["basis"] == {"failures": [], "not_judgeable": [], "setting_defects": [
        "reproduction against the fixed table: 1 differences"]}


def test_sens_record_settings_are_never_compared() -> None:
    """Audit M-3: the key file's ``probe_seen`` of the six record settings is true too; the
    judge ignores it (role ``record``), so no fixed value is looked for."""
    table = _table([_fixed_unit("VBMc04", "R15", "o0", "pass")])
    units = [_sens_unit("VBMc04", "R15", "o0", "pass", "probe_unit"),
             _sens_unit("VBMd15", "R15", "o0", "fail", "record"),
             _sens_unit("VBMc04", "S1", "e0", "pass", "unobserved")]
    outcome = ed7.sens_outcome(units, table)
    assert outcome["reproduction"]["differences"] == [] and outcome["basis"]["failures"] == []
    assert outcome["cluster"]["status"] == "pass"


def test_sens_missing_probe_unit_and_missing_verdicts() -> None:
    table = _table([_fixed_unit("VBMc005", "S5", "e0", "pass")])
    missing = ed7.sens_outcome([_sens_unit("VBMc005", "S1", "e0", "pass", "unobserved")], table)
    assert missing["basis"]["setting_defects"] == [
        "reproduction against the fixed table: 1 differences"]  # the probe unit is missing
    assert missing["reproduction"]["differences"] == [
        {"unit": "VBMc005 S5 e0", "difference": "missing in the rerun"}]
    units = [_sens_unit("VBMc005", "S5", "e0", "pass", "probe_unit"),
             _sens_unit("VBMc005", "S1", "e0", "missing", "unobserved")]
    outcome = ed7.sens_outcome(units, table)
    assert outcome["basis"] == {"failures": [], "setting_defects": [],
                                "not_judgeable": ["unobserved units not judgeable: 1"]}


# ------------------------------------------------------------------------------ G1 outcome
def _g1_line(name, verdict="pass", counted=True, faults=(), opportunity=True) -> dict:
    return {"t4h_file": name, "counted_for_k": counted, "judged_fault_jp3": True,
            "is_u832": not counted, "v0_verdict": verdict, "v0_opportunity": opportunity,
            "fault_reasons": list(faults)}


def _d_line(setting, key, verdict, counted) -> dict:
    return {"setting": setting, "key": key, "t4h_file": f"{key}_{setting}.npz",
            "v0_verdict": verdict, "is_counted_for_k": counted}


def test_g1_d_vbm_failure_and_three_g1_failures_fail() -> None:
    table = _table(d_lines=[_d_line("VBM", "k1", "fail", True)])
    lines = [_g1_line(f"g{i}", "fail") for i in range(3)] + [_g1_line("g9")]
    outcome = ed7.g1_outcome(lines, table)
    assert outcome["count"]["total"] == 4 and outcome["count"]["d_fixed_vbm_failures"] == [
        "VBM k1"]
    assert outcome["basis"] == {"failures": ["G1 + D VBM failures 4 > k = 3"],
                                "setting_defects": [], "not_judgeable": []}


def test_g1_d_vbmslow_failure_and_u832_lines_are_not_counted() -> None:
    table = _table(d_lines=[_d_line("VBMslow", "k1", "fail", False)])
    lines = ([_g1_line(f"g{i}", "fail") for i in range(3)]
             + [_g1_line("u832", "fail", counted=False)])
    outcome = ed7.g1_outcome(lines, table)
    assert outcome["count"]["total"] == 3 and outcome["basis"]["failures"] == []
    assert [line["t4h_file"] for line in outcome["u832_record"]] == ["u832"]


def test_g1_fault_on_any_line_and_unjudgeable_branches() -> None:
    lines = [_g1_line("g1"), _g1_line("u832", counted=False, faults=["gate fault0"])]
    outcome = ed7.g1_outcome(lines, _table())
    assert outcome["basis"]["failures"] == ["FAULT lines: 1"]
    missing = ed7.g1_outcome([_g1_line("g1", "missing", opportunity=None)], _table())
    assert missing["basis"]["not_judgeable"] == ["G1 V0 pair not judgeable: 1",
                                                 "0 opportunity lines"]


# ------------------------------------------------------------------------------ Q7-D3 records
def _blind_line(shots, episodes, t_event=10.0, limit=15000.0) -> dict:
    return {"t_event_s": t_event, "lsb_record": {"blind": {
        "shots": shots, "twist_over_limit": {"limit_N": limit, "episodes": episodes}}}}


def _shot(start, end, before) -> dict:
    return {"start_t_s": start, "end_t_s": end, "twist_before_N": before}


def test_twist_branch_records_count_the_three_quantities() -> None:
    line = _blind_line([_shot(12.0, 13.0, 16000.0), _shot(25.0, None, -2000.0),
                        _shot(5.0, 6.0, -15500.0)],
                       [{"start_t_s": 13.5}, {"start_t_s": 14.5}, {"start_t_s": 40.0},
                        {"start_t_s": 5.5}])
    records = rules.twist_branch_records(line)
    assert records["shots_twist_before_over_limit"] == 2
    assert records["shots_within_10s_after_event"] == 1
    assert records["twist_over_limit_entries_in_shot_window"] == 3  # 13.5, 40 (open), 5.5
    assert records["open_shot_windows"] == 1 and records["twist_over_limit_entries"] == 4
    assert rules.twist_branch_records({**line, "t_event_s": None})[
        "shots_within_10s_after_event"] is None


def test_twist_branch_records_never_read_a_missing_block_as_zero() -> None:
    assert rules.twist_branch_records({}) is None
    assert rules.twist_branch_records({"lsb_record": {"blind": {"shots": []}}}) is None
    broken = _blind_line([{"start_t_s": 1.0}], [])
    assert rules.twist_branch_records(broken) is None
    default = _blind_line([_shot(1.0, 2.0, 15001.0)], [], limit=None)
    assert rules.twist_branch_records(default)["limit_N"] == rules.TWIST_LIMIT_N


# ------------------------------------------------------------------------------ step records
def _done(path: Path, folder: Path, commit: str = ed7.RUN_COMMIT, **changes) -> Path:
    record = {"step": "s", "folder": str(folder), "exit_code": 0, "commit": commit,
              "codes": {"identity_end": {"head": commit, "is_clean": True}}}
    record.update(changes)
    path.write_text(json.dumps(record), encoding="utf-8")
    return path


def test_step_output_problems(tmp_path) -> None:
    folder = tmp_path / "step_a1"
    folder.mkdir()
    rows = folder / "rows.jsonl"
    rows.write_text("", encoding="utf-8")
    done = _done(tmp_path / "s.done", folder)
    assert ed7.step_output_problems(done, [rows]) == []
    assert ed7.step_output_problems(tmp_path / "none.done", [rows]) == [
        f"step marker {tmp_path / 'none.done'} missing"]
    outside = tmp_path / "other.jsonl"
    assert ed7.step_output_problems(done, [outside]) != []
    for change, expected in (({"exit_code": 3}, "exit_code 3"),
                             ({"codes": {"identity_end": {"head": ed7.RUN_COMMIT,
                                                          "is_clean": None}}}, "is_clean None"),
                             ({"codes": {}}, "end identity None")):
        bad = _done(tmp_path / "bad.done", folder, **change)
        found = ed7.step_output_problems(bad, [rows])
        assert len(found) == 1 and expected in found[0], (change, found)
    other_commit = _done(tmp_path / "other.done", folder, commit="0" * 40)
    assert [problem.split(":")[1].split()[0]
            for problem in ed7.step_output_problems(other_commit, [rows])] == ["commit", "end"]


# ------------------------------------------------------------------------------ main branches
def _main(args: list[str], capsys) -> tuple[int, dict]:
    code = ed7.main(args)
    capsys.readouterr()
    out = Path(args[args.index("--out") + 1])
    return code, json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {}


def test_main_branches_missing_step_record_existing_out_and_tool_error(tmp_path, monkeypatch,
                                                                       capsys) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "cases_a1"
    folder.mkdir()
    rows = folder / "ed7_cases.jsonl"
    rows.write_text('{"job": {"case": "R12"}}\n', encoding="utf-8")
    code, report = _main(["cases", "--rows", str(rows), "--out", str(tmp_path / "a.json")],
                         capsys)
    assert (code, report["status"]) == (2, "not_judgeable") and "--step-done" in report["reason"]
    assert report["code_identity"]["head"] is not None
    other = _done(tmp_path / "o.done", tmp_path / "elsewhere")
    code, report = _main(["cases", "--rows", str(rows), "--step-done", str(other), "--out",
                          str(tmp_path / "b.json")], capsys)
    assert (code, report["status"]) == (2, "setting_defect")
    existing = tmp_path / "b.json"
    before = existing.read_bytes()
    assert ed7.main(["cases", "--rows", str(rows), "--step-done", str(other), "--out",
                     str(existing)]) == 2 and existing.read_bytes() == before
    rows.write_text("{broken\n", encoding="utf-8")
    good = _done(tmp_path / "g.done", folder)
    code = ed7.main(["cases", "--rows", str(rows), "--step-done", str(good), "--out",
                     str(tmp_path / "c.json")])
    assert code == 3 and not (tmp_path / "c.json").exists()


def test_main_pinned_input_of_another_sha_is_a_setting_defect(tmp_path, monkeypatch,
                                                              capsys) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "t8_a1"
    folder.mkdir()
    rows = folder / "ed7_t8.jsonl"
    rows.write_text("", encoding="utf-8")
    main_jsonl = tmp_path / "main.jsonl"
    main_jsonl.write_text("{}\n", encoding="utf-8")
    code, report = _main(["t8", "--rows", str(rows), "--step-done",
                          str(_done(tmp_path / "t.done", folder)), "--main-jsonl",
                          str(main_jsonl), "--out", str(tmp_path / "t8.json")], capsys)
    assert (code, report["status"]) == (2, "setting_defect")
    assert "main_jsonl" in report["reason"]


# ------------------------------------------------------------------------------ t8 pairs
REV7_RECORD = {"rule_revision": 7, "carry_end_rule": "inherit_when_gate_shut",
               "retract_start_rule": "with_tracker", "identity_consistent": True,
               "sensor_grade": "normal", "jp3a_breach_reads": [0] * 4,
               "jp3b_breach_over_tol_reads": [0] * 4, "jp3c_breach_reads": [0] * 4}
"""A ③ rev 7 record of the sealed identity (``spec_edition`` added at use)."""


def _identity_fields(setting: str) -> dict:
    """The 6.1 identity fields of a ``run_v5`` line of ``setting`` (③ record on a ③-on one)."""
    identity = ed7.setting_identity(setting)
    fields = {"controller_tag": ed7.ED7_TAG if identity["p3_on"] else ed7.ED7_P3_OFF_TAG,
              **{name: copy.deepcopy(identity[name]) for name in (
                  "hydraulic_options", "lsb_components", "lsb_settings", "probe_d6_settings")},
              "head_only_declared": False}
    if identity["p3_on"]:
        fields["hydraulics_record"] = {"extend_bound_check": {
            **REV7_RECORD, "spec_edition": ed7.ED7_SPEC_EDITION}}
    return fields


def _t8_rows(differ: str | None, fallback: str | None, vbm0_tag: str | None = None
             ) -> list[dict]:
    import run_v5

    jobs = [job for _, job in run_v5.p3_hash_jobs(V0_MAIN)]
    rows = []
    for job in jobs:
        for setting in ("VBM", "VBM0"):
            sha = "a" * 64
            if setting == "VBM" and job["case"] == differ:
                sha = "b" * 64
            events = [[1.0, "WARN_ROD_PRESSURE_FALLBACK:FL"]] if job["case"] == fallback else []
            row = {"job": {**job, "setting": setting}, "commands_sha256": sha,
                   "events": events, "event_names": {}, **_identity_fields(setting)}
            if setting == "VBM0" and vbm0_tag is not None:
                row["controller_tag"] = vbm0_tag
            rows.append(row)
    return rows


@pytest.mark.skipif(not V0_MAIN.is_file(), reason="stored v5/main.jsonl not present")
@pytest.mark.parametrize(("differ", "fallback", "status"), [(None, None, "pass"),
                                                            ("R12", None, "failed"),
                                                            ("R12", "R12", "pass")])
def test_t8_vbm_against_vbm0(tmp_path, monkeypatch, capsys, differ, fallback, status) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "impl_t8_a1"
    folder.mkdir()
    rows = folder / "ed7_t8.jsonl"
    rows.write_text("".join(json.dumps(row) + "\n" for row in _t8_rows(differ, fallback)),
                    encoding="utf-8")
    code, report = _main(["t8", "--rows", str(rows), "--step-done",
                          str(_done(tmp_path / "t.done", folder)), "--main-jsonl", str(V0_MAIN),
                          "--out", str(tmp_path / "t8.json")], capsys)
    assert report["status"] == status, report["status_basis"]
    assert report["status_basis"]["setting_defects"] == []
    assert report["status_basis"]["not_judgeable"] == []
    assert report["fallback_pairs_record"] == (["R12"] if fallback else [])
    assert report["identity_defects"] == []
    assert report["controller_tags"] == {"VBM": {ed7.ED7_TAG: 22},
                                         "VBM0": {ed7.ED7_P3_OFF_TAG: 22}}
    assert code == ed7.EXIT_OF_STATUS[status]


@pytest.mark.skipif(not V0_MAIN.is_file(), reason="stored v5/main.jsonl not present")
def test_t8_other_vbm0_tag_is_recorded_and_a_setting_defect(tmp_path, monkeypatch,
                                                            capsys) -> None:
    """Erratum 1 1-8: the VBM0 tags found are in the report; another one stops."""
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "impl_t8_a1"
    folder.mkdir()
    rows = folder / "ed7_t8.jsonl"
    wrong = "final_C4G2_LAS_K1_LSB_D6"
    rows.write_text("".join(json.dumps(row) + "\n"
                            for row in _t8_rows(None, None, vbm0_tag=wrong)), encoding="utf-8")
    code, report = _main(["t8", "--rows", str(rows), "--step-done",
                          str(_done(tmp_path / "t.done", folder)), "--main-jsonl", str(V0_MAIN),
                          "--out", str(tmp_path / "t8.json")], capsys)
    assert (code, report["status"]) == (2, "setting_defect")
    assert report["status_basis"] == {"failures": [], "not_judgeable": [],
                                      "setting_defects": ["identity: 22 lines"]}
    assert report["controller_tags"]["VBM0"] == {wrong: 22}
    assert report["identity_defects"][0]["problems"] == [
        f"controller_tag {wrong!r} is not {ed7.ED7_P3_OFF_TAG}"]


def test_a_p3_on_line_without_a_record_is_an_identity_problem() -> None:
    """Audit R-10: a ③-on line that is not declared head-only must carry its ③ record."""
    fields = _identity_fields("VBM")
    expected = ed7.setting_identity("VBM")
    assert ed7.ed7_identity_problems(fields, expected) == []
    without = {key: value for key, value in fields.items() if key != "hydraulics_record"}
    assert ed7.ed7_identity_problems(without, expected) == [
        "no ③ record on a ③-on line (not declared head-only)"]
    assert ed7.ed7_identity_problems({**without, "head_only_declared": True}, expected) == []


# ------------------------------------------------------------------------------ producer data
@pytest.fixture()
def draft_edition(monkeypatch):
    """The pre-seal reproduction carries the draft ``spec_edition`` 85ce6e2a (C: 10902ffd)."""
    monkeypatch.setattr(ed7, "ED7_SPEC_EDITION", DRAFT_EDITION)
    monkeypatch.setitem(extend_start_bound.JP3_SPEC_EDITION_OF_REVISION, 7, DRAFT_EDITION)


def _producer_copy(folder: Path, rows: list[dict], stem: str, names: set[str] | None = None
                   ) -> Path:
    """``<stem>.jsonl`` and ``<stem>_t4h/`` as ``ed7_probe.py`` writes them (bare names)."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{stem}.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    t4h = folder / f"{stem}_t4h"
    t4h.mkdir()
    for name in names if names is not None else {row["t4h_file"] for row in rows}:
        shutil.copyfile(REPRO / "ed7_probe_a2_t4h" / name, t4h / name)
    return path


def _repro_rows() -> list[dict]:
    return [json.loads(text) for text in REPRO_ROWS.read_text(encoding="utf-8").splitlines()
            if text.strip()]


def _repro_args(rows: Path, done: Path, out: Path) -> list[str]:
    return ["probe-repro", "--rows", str(rows), "--step-done", str(done), "--run-commit", B46,
            "--reference", str(PROBE_ROWS), "--fixed-table", str(FIXED_TABLE), "--v0",
            str(V0_MAIN), "--grid-keys", str(GRID_KEYS), "--grid-root", str(DATA_ROOT),
            "--probe-keys", str(PROBE_KEYS), "--sens-keys", str(SENS_KEYS),
            "--expect-spec-edition", DRAFT_EDITION, "--out", str(out)]


@needs_repro
def test_probe_repro_end_to_end_on_the_producer_lines(tmp_path, monkeypatch, capsys,
                                                      draft_edition) -> None:
    """The 114 reproduction lines reproduce the probe hashes and the sealed fixed table (40
    units, 24 D lines) exactly; one changed hash fails P7-3 and is a fixed table difference."""
    folder = tmp_path / "impl_probe_a1"
    rows = _producer_copy(folder, _repro_rows(), "ed7_probe_a2")
    done = _done(tmp_path / "impl_probe.done", folder, commit=B46)
    work = tmp_path / "elsewhere"
    work.mkdir()
    monkeypatch.chdir(work)
    code, report = _main(_repro_args(rows, done, tmp_path / "repro.json"), capsys)
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["status_basis"] == {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}
    assert report["hash_match"]["compared"] == ed7.EXPECTED_PROBE_LINES
    assert report["fixed_table_reproduction"] == {"units": 40, "d_lines": 24, "differences": []}
    assert report["identity_defects"] == [] and report["spec_edition_problems"] == []
    changed = _repro_rows()
    table = json.loads(FIXED_TABLE.read_text(encoding="utf-8"))
    target = table["sens40_units"][0]["t4h_file"]
    line = next(row for row in changed if row["t4h_file"] == target)
    line["commands_sha256"] = "0" * 64
    folder2 = tmp_path / "impl_probe_a2"
    rows2 = _producer_copy(folder2, changed, "ed7_probe_a2")
    done2 = _done(tmp_path / "impl_probe2.done", folder2, commit=B46)
    code, report = _main(_repro_args(rows2, done2, tmp_path / "repro2.json"), capsys)
    # user decision 15 (audit M-1): a P7-3 / P7-9 reproduction difference is a setting defect
    assert (code, report["status"]) == (2, "setting_defect")
    assert report["status_basis"] == {
        "failures": [], "not_judgeable": [],
        "setting_defects": ["P7-3 commands_sha256 differs: 1 jobs",
                            "fixed table reproduction: 1 differences"]}
    assert report["fixed_table_reproduction"]["differences"][0]["field"] == "commands_sha256"


def _d_rows() -> list[dict]:
    return [row for row in _repro_rows() if (row.get("ed7_probe") or {}).get("part") == "d"]


def _g1_key_document(d_rows: list[dict]) -> dict:
    """G1 key lines for the D VBM rows relabelled VBM (their V0 pair from the edition 6 grid
    key file with ``run_id`` as the sealed G1 file writes it: a string)."""
    grid = json.loads(GRID_KEYS.read_text(encoding="utf-8"))
    pairs = {ed7.job_without_setting(line["job"]): line["v0_pair"] for line in grid["lines"]}
    lines = []
    for row in d_rows:
        job = {**{k: v for k, v in row["job"].items() if k not in ("mask", "t4h_dir")},
               "setting": "VBM"}
        pair = dict(pairs[ed7.job_without_setting(row["job"])])
        pair["run_id"] = str(pair["run_id"])
        twin = job["twin"]
        is_u832 = rules.is_u832_cluster(twin["level"], twin["leg"], twin["fs_kN"],
                                        twin.get("event"), twin.get("timing"))
        lines.append({"job": job, "t4h_file": row["t4h_file"], "v0_pair": pair,
                      "counted_for_k": not is_u832, "judged_fault_jp3": True,
                      "head_only_declared": False})
    return {"expected_lines": len(lines), "expected_j_p3_judged_rows": len(lines),
            "lines": lines}


@needs_repro
def test_confirm_end_to_end_with_the_d_lines(tmp_path, monkeypatch, capsys,
                                             draft_edition) -> None:
    """D 24 reproduction first (no difference), then the twelve D VBM lines judged as G1 lines
    (string ``run_id``, V0 opportunity, FAULT, J-P3 12 judged rows, ③ rev 7 condition)."""
    folder = tmp_path / "confirm_a1"
    d_rows = _d_rows()
    assert len(d_rows) == ed7.EXPECTED_D_LINES
    d_path = _producer_copy(folder, d_rows, "ed7_probe_d")
    vbm = [row for row in d_rows if row["job"]["setting"] == "P7-M-a2"]
    g1_rows = [{**row, "job": {**row["job"], "setting": "VBM"}} for row in vbm]
    g1_path = _producer_copy(folder, g1_rows, "confirm_g1")
    keys = tmp_path / "keys" / "confirm_g1_grid171.json"
    keys.parent.mkdir()
    keys.write_text(json.dumps(_g1_key_document(vbm)), encoding="utf-8")
    monkeypatch.setitem(ed7.PINNED_SHA256, "g1_keys", ed7.file_sha256(keys))
    monkeypatch.setattr(ed7, "_setting_identity_json", lambda setting: ed7._probe_identity_json(
        "P7-M-a2"))  # the probe M plant of arm a2 is the VBM setting
    done = _done(tmp_path / "confirm.done", folder, commit=B46)
    work = tmp_path / "elsewhere"
    work.mkdir()
    monkeypatch.chdir(work)
    code, report = _main(["confirm", "--g1-keys", str(keys), "--g1-rows", str(g1_path),
                          "--d-rows", str(d_path), "--step-done", str(done), "--run-commit", B46,
                          "--fixed-table", str(FIXED_TABLE), "--grid-keys", str(GRID_KEYS),
                          "--grid-root", str(DATA_ROOT), "--out", str(tmp_path / "c.json")],
                         capsys)
    assert report["d_reproduction"]["differences"] == []
    assert report["d_reproduction"]["identity_defects"] == []
    assert report["status_basis"] == {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}, report["status_basis"]
    assert (code, report["status"]) == (0, "pass")
    assert report["count"]["g1_opportunities"] == 12 and report["count"]["total"] == 0
    assert report["J-P3_judged_rows"] == 12
    assert report["rev7_condition"]["summary"]["status"] == "pass"
    assert report["records"]["totals"]["lines"] == 12
    assert report["u832_record"] == [] and report["fault_lines"] == []


@needs_repro
def test_confirm_d_difference_stops_before_the_g1_count(tmp_path, monkeypatch, capsys,
                                                        draft_edition) -> None:
    folder = tmp_path / "confirm_a1"
    d_rows = _d_rows()
    d_rows[0] = {**d_rows[0], "commands_sha256": "0" * 64}
    d_path = _producer_copy(folder, d_rows, "ed7_probe_d")
    g1_path = folder / "confirm_g1.jsonl"
    g1_path.write_text("{never read\n", encoding="utf-8")
    keys = tmp_path / "confirm_g1_grid171.json"
    keys.write_text(json.dumps(_g1_key_document([])), encoding="utf-8")
    monkeypatch.setitem(ed7.PINNED_SHA256, "g1_keys", ed7.file_sha256(keys))
    monkeypatch.chdir(tmp_path)
    code, report = _main(["confirm", "--g1-keys", str(keys), "--g1-rows", str(g1_path),
                          "--d-rows", str(d_path), "--step-done",
                          str(_done(tmp_path / "c.done", folder, commit=B46)), "--run-commit",
                          B46, "--fixed-table", str(FIXED_TABLE), "--grid-keys",
                          str(GRID_KEYS), "--grid-root", str(DATA_ROOT), "--out",
                          str(tmp_path / "c.json")], capsys)
    assert (code, report["status"]) == (2, "setting_defect")
    assert report["status_basis"] == {"failures": [], "not_judgeable": [], "setting_defects": [
        "D 24 reproduction against the fixed table: 1 differences"]}
    assert "count" not in report  # the G1 lines were never read


@needs_repro
def test_sens_end_to_end_on_the_vbmslow_probe_units(tmp_path, monkeypatch, capsys,
                                                    draft_edition) -> None:
    """The ten VBMslow probe units (probe M slow lines of arm a2 relabelled VBMslow) reproduce
    their fixed table rows; with no unobserved unit the cluster rule is not judgeable."""
    sens = json.loads(SENS_KEYS.read_text(encoding="utf-8"))
    seen = {line["key"]: line for line in sens["lines"]
            if line["job"]["setting"] == "VBMslow" and line["probe_seen"] is True}
    probe_keys = json.loads(PROBE_KEYS.read_text(encoding="utf-8"))
    key_of = {json.dumps({k: v for k, v in line["job"].items()}, sort_keys=True): line["key"]
              for line in probe_keys["lines"]}
    rows, key_lines = [], []
    for row in _repro_rows():
        if row["job"]["setting"] != "P7-Mslow-a2" or row["ed7_probe"]["part"] != "main":
            continue
        key = key_of[json.dumps({k: v for k, v in row["job"].items()
                                 if k not in ("mask", "t4h_dir")}, sort_keys=True)]
        if key not in seen:
            continue
        rows.append({**row, "job": {**seen[key]["job"]}})
        key_lines.append(seen[key])
    assert len(rows) == 10
    keys = tmp_path / "sens_keys_ed7.json"
    head_only = sum(bool(line["head_only_declared"]) for line in key_lines)
    keys.write_text(json.dumps({"expected_lines": 10, "lines": key_lines,
                                "expected_j_p3_judged_rows": 10 - head_only}), encoding="utf-8")
    table = json.loads(FIXED_TABLE.read_text(encoding="utf-8"))
    table["sens40_units"] = [unit for unit in table["sens40_units"]
                             if unit["setting"] == "VBMslow"]
    fixed = tmp_path / "fixed_table_a2.json"
    fixed.write_text(json.dumps(table), encoding="utf-8")
    monkeypatch.setattr(ed7, "EXPECTED_SENS_UNITS", 10)
    monkeypatch.setitem(ed7.PINNED_SHA256, "sens_keys", ed7.file_sha256(keys))
    monkeypatch.setitem(ed7.PINNED_SHA256, "fixed_table", ed7.file_sha256(fixed))
    monkeypatch.setattr(ed7, "_setting_identity_json", lambda setting: ed7._probe_identity_json(
        "P7-Mslow-a2"))
    folder = tmp_path / "sens_a1"
    path = _producer_copy(folder, rows, "sens")
    work = tmp_path / "elsewhere"
    work.mkdir()
    monkeypatch.chdir(work)
    code, report = _main(["sens", "--keys", str(keys), "--rows", str(path), "--step-done",
                          str(_done(tmp_path / "s.done", folder, commit=B46)), "--run-commit",
                          B46, "--v0", str(V0_MAIN), "--fixed-table", str(fixed), "--out",
                          str(tmp_path / "s.json")], capsys)
    assert report["reproduction"]["differences"] == [] and report["reproduction"]["units"] == 10
    assert report["identity_defects"] == []
    assert report["status_basis"]["failures"] == []
    assert report["status_basis"]["setting_defects"] == []
    assert report["status_basis"]["not_judgeable"] == ["0 unobserved units"]
    assert (code, report["status"]) == (2, "not_judgeable")
    assert report["records"]["totals"]["lines"] == 10


@pytest.mark.parametrize(("probe", "setting"), [("P7-M-a2", "VBM"),
                                                ("P7-Mslow-a2", "VBMslow")])
def test_probe_arm_a2_plants_carry_the_judged_settings_identity(probe, setting) -> None:
    """The sealed-configuration probe arm is the judged setting (the end-to-end tests above
    judge its lines under the setting's name)."""
    assert json.loads(ed7._probe_identity_json(probe)) == ed7.setting_identity(setting)


def test_setting_identity_of_the_edition_7_settings() -> None:
    on, off = ed7.setting_identity("VBM"), ed7.setting_identity("VBKM0")
    assert on["p3_on"] is True and off["p3_on"] is False
    assert sorted(on["lsb_components"]) == list(ed7.ED7_COMPONENTS)
    assert on["hydraulic_options"]["p1_patch"]["k_ext_form"] == "b0"
    row = {"controller_tag": ed7.ED7_TAG, **{k: on[k] for k in (
        "hydraulic_options", "lsb_components", "lsb_settings", "probe_d6_settings")},
        "hydraulics_record": {"extend_bound_check": {
            "rule_revision": 7, "spec_edition": ed7.ED7_SPEC_EDITION,
            "carry_end_rule": "inherit_when_gate_shut", "retract_start_rule": "with_tracker"}}}
    assert ed7.ed7_identity_problems(row, on) == []
    stale = copy.deepcopy(row)
    stale["hydraulics_record"]["extend_bound_check"]["spec_edition"] = DRAFT_EDITION
    assert ed7.ed7_identity_problems(stale, on) == [
        f"extend_bound_check identity (spec_edition '{DRAFT_EDITION}')"]
    assert ed7.ed7_identity_problems({**row, "lsb_components": ["A_i", "A_i", "A_ii", "B3"]},
                                     on) == ["lsb_components ['A_i', 'A_i', 'A_ii', 'B3']"]
    assert "a ③ record on a ③-off line" in ed7.ed7_identity_problems(row, off)


def _vbm_rows(keys: tuple[str, ...] | None = None) -> list[dict]:
    """Probe M main lines of arm a2 relabelled VBM (the producer form of ``run_v5``: the job
    with its setting, ``t4h_file`` a bare name), optionally only the probe ``keys``."""
    probe_keys = json.loads(PROBE_KEYS.read_text(encoding="utf-8"))
    key_of = {json.dumps(line["job"], sort_keys=True): line["key"]
              for line in probe_keys["lines"]}
    rows = []
    for row in _repro_rows():
        if row["job"]["setting"] != "P7-M-a2" or row["ed7_probe"]["part"] != "main":
            continue
        job = {k: v for k, v in row["job"].items() if k not in ("mask", "t4h_dir")}
        if keys is not None and key_of[json.dumps(job, sort_keys=True)] not in keys:
            continue
        rows.append({**row, "job": {**job, "setting": "VBM"}})
    return rows


@needs_repro
def test_j9main_end_to_end_on_vbm_producer_lines(tmp_path, monkeypatch, capsys,
                                                 draft_edition) -> None:
    """``j9main --edition 7`` on the probe M lines as VBM rows (the batch narrowed to them):
    V0 pairs from the stored V0 lines, J7 6.1, J-P3 rows and the ③ rev 7 condition from the
    ``<stem>_t4h`` folder, records; the working folder elsewhere."""
    import run_v5

    rows = _vbm_rows()
    jobs = [row["job"] for row in rows]
    monkeypatch.setattr(run_v5, "ed7_batch_jobs", lambda name: [dict(job) for job in jobs])
    monkeypatch.setattr(ed7, "_setting_identity_json", lambda setting: ed7._probe_identity_json(
        "P7-M-a2"))
    event_rows = sum(not row.get("head_only_declared") for row in rows)
    monkeypatch.setattr(ed7, "J9_MAIN_JUDGED_ROWS", event_rows)
    folder = tmp_path / "j9main_a1"
    path = _producer_copy(folder, rows, "ed7_j9_main")
    work = tmp_path / "elsewhere"
    work.mkdir()
    monkeypatch.chdir(work)
    code, report = _main(["j9main", "--edition", "7", "--rows", str(path), "--step-done",
                          str(_done(tmp_path / "j9main.done", folder, commit=B46)),
                          "--run-commit", B46, "--v0", str(V0_MAIN), "--out",
                          str(tmp_path / "j9.json")], capsys)
    assert report["identity_defects"] == [] and report["no_reference"] == {}
    assert report["J-P3_judged_rows"] == event_rows
    assert report["rev7_condition"]["summary"]["status"] == "pass"
    assert report["status_basis"]["setting_defects"] == []
    assert report["status_basis"]["not_judgeable"] == []
    assert report["records"]["totals"]["lines"] == len(rows) == 15
    assert report["records"]["totals"]["twist_record_missing"] == 0
    j7 = [item for item in report["J_vs_V0"]["VB"]["items"] if item["item"] == "J7"]
    assert all("base_other_phase_has_it" in item for item in j7)  # the 6.1 comparison's items
    expected = "failed" if report["status_basis"]["failures"] else "pass"
    assert (code, report["status"]) == (ed7.EXIT_OF_STATUS[expected], expected)


@needs_repro
def test_cases_end_to_end_on_vbm_producer_lines(tmp_path, monkeypatch, capsys,
                                                draft_edition) -> None:
    import run_v5

    rows = _vbm_rows(("R12_bottom-FL-Fs4-o0.0", "R12_top-FR-Fs4-o0.0"))
    assert len(rows) == 2
    jobs = [row["job"] for row in rows]
    monkeypatch.setattr(run_v5, "ed7_batch_jobs", lambda name: [dict(job) for job in jobs])
    monkeypatch.setattr(ed7, "_setting_identity_json", lambda setting: ed7._probe_identity_json(
        "P7-M-a2"))
    monkeypatch.setattr(ed7, "CASE_ROWS", 2)
    folder = tmp_path / "impl_cases_a1"
    path = _producer_copy(folder, rows, "ed7_cases")
    work = tmp_path / "elsewhere"
    work.mkdir()
    monkeypatch.chdir(work)
    code, report = _main(["cases", "--rows", str(path), "--step-done",
                          str(_done(tmp_path / "cases.done", folder, commit=B46)),
                          "--run-commit", B46, "--out", str(tmp_path / "cases.json")], capsys)
    assert report["status_basis"] == {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}, report["status_basis"]
    assert (code, report["status"]) == (0, "pass")
    assert report["J-P3_judged_rows"] == 2
    assert report["rev7_condition"]["summary"]["judged_lines"] == 2
    monkeypatch.setattr(ed7, "CASE_ROWS", 10)  # the sealed count: another count is a defect
    code, report = _main(["cases", "--rows", str(path), "--step-done",
                          str(_done(tmp_path / "cases.done", folder, commit=B46)),
                          "--run-commit", B46, "--out", str(tmp_path / "cases10.json")], capsys)
    assert report["status_basis"] == {"failures": [], "not_judgeable": [],
                                      "setting_defects": ["J-P3 judged rows 2 != 10"]}
    assert (code, report["status"]) == (2, "setting_defect")


# ------------------------------------------------------------------------------ B-1 sens J-P3
@pytest.mark.skipif(not SENS_KEYS.is_file(), reason="sealed sens key file not present")
def test_sens_jp3_counts_the_judged_four_of_the_460_line_batch(monkeypatch) -> None:
    """User decision 13 (audit B-1): the 460-line batch form (the six record settings are ③ on
    too) - the J-P3 judged set is the key file's ``judged`` lines and meets the sealed 104; the
    record settings' J-P3 is a record that never enters the status."""
    import judge_stage1_4368 as path1

    document = json.loads(SENS_KEYS.read_text(encoding="utf-8"))
    pairs = [(line, {"job": dict(line["job"]), **_identity_fields(line["job"]["setting"]),
                     "head_only_declared": line["head_only_declared"]})
             for line in document["lines"]]
    for line, row in pairs:  # a head-only line carries no ③ record (steady path)
        if line["head_only_declared"]:
            row.pop("hydraulics_record", None)
    record_breach = next(row for line, row in pairs if not line["judged"]
                         and not line["head_only_declared"])
    record_breach["hydraulics_record"]["extend_bound_check"]["jp3a_breach_reads"] = [1, 0, 0, 0]
    # the T4h rod reading of an event-path line; a head-only (steady) line has none
    monkeypatch.setattr(path1, "rod_reading",
                        lambda row, folders: not row.get("head_only_declared"))
    monkeypatch.setattr(ed7, "condition_judgement", lambda rows, folders: {
        "summary": {"status": "pass"}, "lines": [None] * len(list(rows))})
    assert len(pairs) == 460 and document["expected_j_p3_judged_rows"] == 104
    result = ed7._sens_jp3(pairs, (), document)
    assert result["J-P3_judged_rows"] == 104
    assert result["status_basis"] == {"failures": [], "setting_defects": [], "not_judgeable": []}
    record = result["J-P3_record_settings"]
    assert record["rev7_unjudged_setting_runs"] == 6 * 46  # every record line, never judged
    assert record["rev7_record_only"]["runs_with_breach"] == 1  # published, not the status
    assert result["J-P3_record_settings_judged_rows"] == 0
    # the j_p3_inputs judged-settings table already left the record settings out of the
    # judged rows; the scope is now explicit (judged key lines only)
    assert ed7.jp3_judged_rows(ed7.jp3_of_rows([row for _, row in pairs], ())) == 104
    flagged = copy.deepcopy(pairs)
    flagged[0][0]["judged"] = not flagged[0][0]["judged"]
    assert ed7._sens_jp3(flagged, (), document)["status_basis"]["setting_defects"][0] == (
        "key lines whose judged flag is not their setting's: 1")


# ------------------------------------------------------------------------------ B-2 r79 condition
def _condition_npz(path: Path, *, arrays: bool = True, breach: bool = False,
                   meta: dict | None = None) -> None:
    """A T4h with the ③ rev 7 condition arrays: leg FL locked_ext -> moving_ext in the first
    PROBE after t = 1 s with carry_ext reads (a breach when the used bound is below the truth)."""
    import jp3_rev7_condition as condition_tool

    rows = 8
    t_s = np.arange(rows) * 0.5
    phase = np.array(["level", "level", "level", "probe", "probe", "probe", "level", "level"])
    states = np.zeros((rows, 4), np.int8)
    states[:, 0] = condition_tool.LOCKED_EXT_CODE
    states[4:, 0] = condition_tool.MOVING_EXT_CODE
    classes = np.zeros((rows, 4), np.int8)
    classes[4:6, 0] = condition_tool.CARRY_EXT_CODE
    truth = np.full((rows, 4), 50e5)
    used = np.full((rows, 4), 49e5 if breach else 60e5)
    data = {"t_s": t_s, "phase": phase, "meta_json": np.array(json.dumps(meta or {}))}
    if arrays:
        data.update(jp3_t_s=t_s, jp3_class=classes, jp3_plant_state=states, jp3_p_tr_Pa=truth,
                    jp3_used_bound_Pa=used)
    np.savez(path, **data)


def _r79_condition_line(key: str, **changes) -> dict:
    identity = ed7.setting_identity("VBKM")
    return {"key": key, "v5_setting": "VBKM", "t4h_file": f"{key}.npz",
            "hydraulic_options": identity["hydraulic_options"], "head_only_declared": False,
            "hydraulics_record": {"extend_bound_check": {**REV7_RECORD,
                                                         "spec_edition": ed7.ED7_SPEC_EDITION}},
            **changes}


def test_r79_condition_entries_and_basis(tmp_path) -> None:
    """User decision 14: no event time -> no read ("해당 없음", a record); missing arrays ->
    setting defect; an event time with a breach -> failure; a clean read -> pass."""
    for name, kwargs in (("plain", {}), ("bare", {"arrays": False}), ("breach", {"breach": True})):
        _condition_npz(tmp_path / f"{name}.npz", **kwargs)
    no_event = ed7.r79_condition_judgement([(_r79_condition_line("plain"),
                                             tmp_path / "plain.npz")])
    assert no_event["lines"][0]["state"] == ed7.NO_EVENT_STATE
    assert no_event["summary"]["no_event_lines"] == 1
    assert ed7.r79_condition_basis(no_event) == (
        [], [], ["J-P3 ③ rev 7 condition: no condition read (해당 없음, 기록)"])
    missing = ed7.r79_condition_judgement([(_r79_condition_line("bare"), tmp_path / "bare.npz"),
                                           (_r79_condition_line("gone"), tmp_path / "gone.npz")])
    assert [entry["state"] for entry in missing["lines"]] == ["setting_defect"] * 2
    assert missing["lines"][1]["missing"] == ["t4h file"]
    assert ed7.r79_condition_basis(missing)[1] == [
        "J-P3 ③ rev 7 condition setting_defect (T4h arrays or a declaration)"]
    breach = ed7.r79_condition_judgement([(_r79_condition_line("breach", t_event_s=1.0),
                                           tmp_path / "breach.npz")])
    assert breach["summary"]["judged_breach_reads"] == 2
    assert ed7.r79_condition_basis(breach)[0] == ["J-P3 ③ rev 7 condition breach"]
    clean = ed7.r79_condition_judgement([(_r79_condition_line("plain", t_event_s=1.0),
                                          tmp_path / "plain.npz")])
    assert clean["summary"]["status"] == "pass" and clean["summary"]["judged_condition_reads"] == 2
    assert ed7.r79_condition_basis(clean) == ([], [], [])


def test_12a_vbm_bundle_adds_the_condition_of_the_judged_grade_lines(tmp_path) -> None:
    folder = tmp_path / "VBM_t4h"
    folder.mkdir()
    _condition_npz(folder / "k1.npz", breach=True)
    _condition_npz(folder / "k2.npz", breach=True)
    lines = [_r79_condition_line("k1", t_event_s=1.0, v5_setting="VBM"),
             _r79_condition_line("k2", t_event_s=1.0, v5_setting="VBM")]
    lines[1]["hydraulics_record"]["extend_bound_check"] = {
        **REV7_RECORD, "spec_edition": ed7.ED7_SPEC_EDITION, "sensor_grade": "conservative"}
    new = tmp_path / "dg3_VBM.json"
    new.write_text(json.dumps({"results": lines}), encoding="utf-8")
    problems = tjr.compare.Problems()
    report: dict = {}

    class Args:
        pass

    args = Args()
    args.new, args.new_t4h = new, folder
    tjr7.add_condition(args, report, problems)
    assert report["rev7_condition"]["summary"]["judged_lines"] == 1  # the conservative line out
    assert problems.failures == ["J-P3 ③ rev 7 condition breach"]
    assert problems.setting_defects == [] and report["rev7_condition_records"] == []


# ------------------------------------------------------------------------------ B-3 l1ref
def _l1_files(folder: Path, drop_meta: str | None = None) -> list[Path]:
    paths = []
    for stem, setting in ed7.L1_RUNS.items():
        identity = ed7.setting_identity(setting)
        t4h = folder / f"{stem}_t4h"
        t4h.mkdir(parents=True)
        lines = []
        for index in range(2):
            key = f"L1|s0|g8|{index}|x0"
            line = {"key": key, "v5_setting": setting, "t4h_file": f"{index}.npz",
                    "controller_tag": ed7.ED7_TAG if identity["p3_on"] else ed7.ED7_P3_OFF_TAG,
                    "hydraulic_options": identity["hydraulic_options"],
                    "head_only_declared": False}
            if identity["p3_on"]:
                line["extend_bound_check"] = {**REV7_RECORD,
                                              "spec_edition": ed7.ED7_SPEC_EDITION}
                line["run_extend_start_revision"] = 7
            meta = {name: identity[name] for name in ed7.R79_META_FIELDS if name != drop_meta}
            np.savez(t4h / line["t4h_file"], meta_json=np.array(json.dumps(meta)))
            lines.append(line)
        path = folder / f"{stem}.json"
        path.write_text(json.dumps({"meta": {}, "results": lines}), encoding="utf-8")
        paths.append(path)
    return paths


def test_l1ref_identity_from_line_and_meta_end_to_end(tmp_path, monkeypatch, capsys) -> None:
    folder = tmp_path / "l1ref_a1"
    paths = _l1_files(folder)
    done = _done(tmp_path / "l1ref.done", folder)
    work = tmp_path / "elsewhere"
    work.mkdir()
    monkeypatch.chdir(work)
    code, report = _main(["l1ref", "--runs", *map(str, paths), "--step-done", str(done),
                          "--out", str(tmp_path / "l1ref.json")], capsys)
    assert (code, report["status"]) == (0, "pass"), report["status_basis"]
    assert report["status_basis"] == {"failures": [], "setting_defects": [], "not_judgeable": []}
    run = report["runs"]["L1a_VBM0"]
    assert run["controller_tags"] == {ed7.ED7_P3_OFF_TAG: 2}
    sources = run["identity_sources"]["lsb_settings"]
    assert [entry["count"] for entry in sources["meta"].values()] == [2]
    assert [entry["value"] for entry in sources["row"].values()] == ["<absent>"]
    assert list(report["runs"]["L1_VBM"]["identity_sources"]["extend_bound_check"]["row"]
                .values())[0]["value"]["rule_revision"] == 7


def test_l1ref_item_absent_from_both_sources_is_a_setting_defect(tmp_path, monkeypatch,
                                                                capsys) -> None:
    folder = tmp_path / "l1ref_a1"
    paths = _l1_files(folder, drop_meta="probe_d6_settings")
    monkeypatch.chdir(tmp_path)
    code, report = _main(["l1ref", "--runs", *map(str, paths[:3]), "--step-done",
                          str(_done(tmp_path / "l1ref.done", folder)), "--out",
                          str(tmp_path / "l1ref.json")], capsys)
    assert (code, report["status"]) == (2, "setting_defect")
    assert report["status_basis"]["not_judgeable"] == ["L1 run L1a_VBM not given"]
    assert report["status_basis"]["setting_defects"] == ["identity: 12 line problems"]
    assert report["runs"]["L1_VBM0"]["identity_problems"][0] == (
        "L1_VBM0 L1|s0|g8|0|x0: probe_d6_settings absent from the line and its T4h meta")


def test_12a_step_record_covers_the_t4h_folders(tmp_path, monkeypatch, capsys) -> None:
    """Audit R-11: a ``--new-t4h`` folder outside every given step folder is refused."""
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "dg3_a1"
    folder.mkdir()
    for name in ("dg3_VBM.json", "dg3_VBM0.json"):
        (folder / name).write_text("{}", encoding="utf-8")
    out = tmp_path / "t12.json"
    args = ["t12", "--out", str(out), "--bundle", "VBM", "--base", str(folder / "dg3_VBM0.json"),
            "--base-judge", str(tmp_path / "a.json"), "--new", str(folder / "dg3_VBM.json"),
            "--new-judge", str(tmp_path / "b.json"), "--new-t4h", str(tmp_path / "VBM_t4h"),
            "--base-t4h", str(folder / "VBM0_t4h"),
            "--step-done", str(_done(tmp_path / "dg3.done", folder))]
    assert tjr7.main(args) == 2
    capsys.readouterr()
    assert json.loads(out.read_text(encoding="utf-8"))["setting_defects"] == [
        "--new-t4h VBM_t4h is in no given step folder"]


# ------------------------------------------------------------------------------ rev 7 tool
def test_rev7_condition_report_carries_the_code_identity(tmp_path) -> None:
    rows = tmp_path / "rows.jsonl"
    rows.write_text("", encoding="utf-8")
    (tmp_path / "rows_t4h").mkdir()
    report = rev7.build_report(rows, tmp_path / "rows_t4h")
    identity = report["code_identity"]
    assert len(identity["head"]) == 40 and isinstance(identity["is_clean"], bool)
    assert report["summary"]["status"] == "not_judgeable"


def test_rev7_condition_git_failure_is_never_clean(monkeypatch) -> None:
    def failing(*args, **kwargs):
        return subprocess.CompletedProcess(args, 128, "", "fatal")

    monkeypatch.setattr(rev7.subprocess, "run", failing)
    identity = rev7.code_identity()
    assert identity["head"] is None and identity["is_clean"] is None and identity["git_error"]


# ------------------------------------------------------------------------------ 12b form
@pytest.mark.parametrize(("record", "problems"), [
    ({"status": "decided", "blocks": ["b1", "b2"]}, 0),
    ({"status": "needs_b4", "blocks": ["b1", "b2"]}, 0),
    ({"status": "decided", "blocks": ["b1", "b2", "b4"]}, 0),
    ({"status": "decided", "blocks": ["b1", "b3"]}, 1),
    ({"status": "decided", "blocks": []}, 1),
    ({"status": "decided"}, 1),
    ({"status": "not_judgeable", "blocks": ["b1"]}, 1),
    ({"status": "setting_defect"}, 1)])
def test_12b_decision_form_of_erratum_1_3(record, problems) -> None:
    assert len(judge12b7.decision_shape_problems(record)) == problems


def test_12b_decision_fields_are_the_run_steps_names() -> None:
    """``Read-Decision`` of ``common_ed7.ps1`` reads ``status``; ``step10c_vbkm_ed7.ps1`` reads
    ``blocks`` and allows b1 / b2 / b4 (erratum 1 1-3)."""
    steps = (CODE_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "prelaunch_j9"
             / "run_steps_ed7")
    common = (steps / "common_ed7.ps1").read_text(encoding="utf-8")
    vbkm = (steps / "step10c_vbkm_ed7.ps1").read_text(encoding="utf-8")
    assert "[string]$Document.status" in common
    assert "$Document.blocks" in vbkm and "@('b1', 'b2', 'b4')" in vbkm
    assert set(judge12b7.DECISION_STATUSES) == {"needs_b4", "decided"}
    assert "@('needs_b4')" in (steps / "step10b_vbkm0_ed7.ps1").read_text(encoding="utf-8")
    assert "@('decided')" in vbkm


def _ed7_rows(world_settings: dict):
    def apply(block, vbk0, vbk):
        for row in vbk0.rows.values():
            identity = world_settings["VBKM0"]
            row.update(controller_tag=ed7.ED7_P3_OFF_TAG,
                       lsb_components=list(identity["lsb_components"]),
                       lsb_settings=copy.deepcopy(identity["lsb_settings"]),
                       probe_d6_settings=copy.deepcopy(identity["probe_d6_settings"]),
                       hydraulic_options=copy.deepcopy(identity["hydraulic_options"]))
        for row in vbk.rows.values():
            identity = world_settings["VBKM"]
            check = row["hydraulics_record"]["extend_bound_check"]
            check.update(rule_revision=7, spec_edition=ed7.ED7_SPEC_EDITION)
            row.update(controller_tag=ed7.ED7_TAG, run_extend_start_revision=7,
                       lsb_components=list(identity["lsb_components"]),
                       lsb_settings=copy.deepcopy(identity["lsb_settings"]),
                       probe_d6_settings=copy.deepcopy(identity["probe_d6_settings"]),
                       hydraulic_options=copy.deepcopy(identity["hydraulic_options"]))
    return apply


@pytest.fixture()
def world7(tmp_path):
    import jp3_12b_plan as plan
    import test_jp3_12b_tools as tools12b

    noise = tmp_path / "noise.json"
    sha = tools12b.write_noise(noise)
    scan = tmp_path / "scan"
    scan.mkdir()
    out = tmp_path / "12b_plan_a1" / "x11"
    out.parent.mkdir()
    document = plan.select(noise, scan, out, noise_sha256=sha, edition=6)
    runs = tmp_path / "12b_vbkm0_a1"
    runs.mkdir()
    selection = out / "selection.json"
    selection_sha = hashlib.sha256(selection.read_bytes()).hexdigest()
    plan_done = _done(tmp_path / "12b_plan.done", out.parent,
                      codes={"identity_end": {"head": ed7.RUN_COMMIT, "is_clean": True},
                             "selection_sha256": selection_sha})
    runs_done = _done(tmp_path / "12b_vbkm0.done", runs)
    return {"runs": runs, "plans": out, "selection": selection, "selection_sha": selection_sha,
            "doc": document, "tools": tools12b, "dones": [plan_done, runs_done]}


def _sealed_spec(tmp_path: Path, monkeypatch) -> Path:
    """A stand-in for the sealed spec (its sha256 made the sealed value here)."""
    spec = tmp_path / "jp3_remedy_spec_v7.md"
    spec.write_text("sealed spec stand-in\n", encoding="utf-8")
    monkeypatch.setattr(ed7, "SPEC_V7_SHA256", ed7.file_sha256(spec))
    return spec


def test_12b_ed7_decide_and_judge_end_to_end(world7, capsys, tmp_path, monkeypatch) -> None:
    tools12b = world7["tools"]
    settings = {name: ed7.setting_identity(name) for name in ("VBKM0", "VBKM")}
    monkeypatch.chdir(tmp_path)
    with judge12b7.edition_7():
        written0, written1 = tools12b.build(world7, edit=_ed7_rows(settings))
    assert judge12b.SETTING_OF_ARM == {"vbk0": "VBK0", "vbk": "VBK"}  # restored
    dones = [item for done in world7["dones"] for item in ("--step-done", str(done))]
    unsealed = world7["runs"] / "unsealed.json"
    code = judge12b7.main(tools12b.decide_args(world7, written0, unsealed, expect=False) + dones)
    capsys.readouterr()
    assert (code, json.loads(unsealed.read_text(encoding="utf-8"))["status"]) == (
        2, "setting_defect")  # no --spec: the record cannot name the sealed spec
    decision = world7["runs"] / "decision.json"
    args = tools12b.decide_args(world7, written0, decision, expect=False)
    dones += ["--spec", str(_sealed_spec(tmp_path, monkeypatch))]
    code = judge12b7.main(args + dones)
    capsys.readouterr()
    record = json.loads(decision.read_text(encoding="utf-8"))
    assert (code, record["status"]) == (0, "decided"), record.get("reason")
    assert judge12b7.decision_shape_problems(record) == []
    extra = record["ed7_record"]
    assert extra["p_pred_seed"] == 20261125 and (extra["n_par"], extra["n_rep"]) == (20000, 10)
    assert extra["k_allow"] == record["allow_k"] == record["p_pred"]["k_allow"]
    assert extra["inputs_sha256"]["selection"] == world7["selection_sha"]
    assert extra["spec_v7_is_sealed"] is True and extra["code_identity"]["head"]
    bare = world7["runs"] / "judge_bare.json"
    code = judge12b7.main(tools12b.judge_args(world7, written0, written1, decision, bare)
                          + dones)
    capsys.readouterr()
    report = json.loads(bare.read_text(encoding="utf-8"))
    assert (code, report["status"]) == (2, "setting_defect")  # no ③ rev 7 condition arrays
    assert report["problems"]["setting_defects"] == [
        "J-P3 ③ rev 7 condition setting_defect (T4h arrays or a declaration)"]
    _add_condition_arrays(written1)
    out = world7["runs"] / "judge.json"
    code = judge12b7.main(tools12b.judge_args(world7, written0, written1, decision, out) + dones)
    capsys.readouterr()
    report = json.loads(out.read_text(encoding="utf-8"))
    assert (code, report["status"]) == (0, "pass"), report.get("problems")
    assert report["problems"] == {"setting_defects": [], "not_judgeable": [], "failures": []}
    assert report["code_identity"]["head"]
    summary = report["rev7_condition"]["summary"]
    assert summary["no_event_lines"] == summary["judged_lines"] > 0
    assert report["rev7_condition_records"] == [
        "J-P3 ③ rev 7 condition: no condition read (해당 없음, 기록)"]


def _add_condition_arrays(written: dict) -> None:
    """The ③ rev 7 condition arrays the r79 T4h of a VBKM run carries (all zero here)."""
    for _, t4h in written.values():
        for path in Path(t4h).glob("*.npz"):
            with np.load(path, allow_pickle=False) as data:
                arrays = {name: np.array(data[name]) for name in data.files}
            shape = (len(arrays["t_s"]), 4)
            for name in ("jp3_class", "jp3_plant_state"):
                arrays.setdefault(name, np.zeros(shape, np.int8))
            for name in ("jp3_p_tr_Pa", "jp3_used_bound_Pa"):
                arrays.setdefault(name, np.zeros(shape))
            np.savez(path, **arrays)


def test_12b_ed7_identity_defect_and_step_record_refusal(world7, capsys, tmp_path,
                                                         monkeypatch) -> None:
    tools12b = world7["tools"]
    settings = {name: ed7.setting_identity(name) for name in ("VBKM0", "VBKM")}

    def wrong(block, vbk0, vbk):
        _ed7_rows(settings)(block, vbk0, vbk)
        vbk0.rows[vbk0.key_at(2)]["lsb_components"] = ["A_i", "A_ii", "B3"]

    monkeypatch.chdir(tmp_path)
    with judge12b7.edition_7():
        written0, _ = tools12b.build(world7, edit=wrong)
    dones = [item for done in world7["dones"] for item in ("--step-done", str(done))]
    out = world7["runs"] / "d.json"
    code = judge12b7.main(tools12b.decide_args(world7, written0, out, expect=False) + dones)
    capsys.readouterr()
    assert (code, json.loads(out.read_text(encoding="utf-8"))["status"]) == (2, "setting_defect")
    refused = world7["runs"] / "r.json"
    code = judge12b7.main(tools12b.decide_args(world7, written0, refused, expect=False))
    capsys.readouterr()
    document = json.loads(refused.read_text(encoding="utf-8"))
    assert (code, document["status"]) == (2, "setting_defect")
    assert document["step_problems"] == ["no --step-done (erratum 1 1-2 condition 2)"]


# ------------------------------------------------------------------------------ 12a bundle
def test_12a_ed7_patches_are_restored_and_the_parser_takes_vbm() -> None:
    before = (dict(tjr.BUNDLE_BASE), tjr.ED6_BUNDLE, dict(tjr.compare.IDENTITY_OF_REVISION))
    with tjr7.edition_7():
        assert tjr.BUNDLE_BASE["VBM"] == "VBM0" and tjr.ED6_BUNDLE == "VBM"
        assert tjr.compare.IDENTITY_OF_REVISION[7]["spec_edition"] == ed7.ED7_SPEC_EDITION
        parser = tjr._parser()
        assert parser.parse_args(["t12", "--bundle", "VBM", "--out", "o", "--base", "b",
                                  "--base-judge", "j", "--new", "n", "--new-judge", "k"]).bundle \
            == "VBM"
        assert parser.parse_args(["l1-hash-record", "--out", "o", "--vbj-l1", "a", "--vbj0-l1",
                                  "b", "--bundle", "VBM"]).bundle == "VBM"
        assert parser.parse_args(["dg3-judge", "--out", "o", "--setting", "VBM0", "--dg3", "d",
                                  "--l1-reference", "l", "--l1-reference-sha256", "s",
                                  "--judge-out", "j"]).setting == "VBM0"
    assert (dict(tjr.BUNDLE_BASE), tjr.ED6_BUNDLE, dict(tjr.compare.IDENTITY_OF_REVISION)) \
        == before


def _r79_line(key: str, setting: str, *, p3_on: bool) -> tuple[dict, dict]:
    identity = ed7.setting_identity(setting)
    line = {"key": key, "v5_setting": setting, "t4h_file": f"{key}.npz",
            "controller_tag": ed7.ED7_TAG if p3_on else ed7.ED7_P3_OFF_TAG,
            "hydraulic_options": identity["hydraulic_options"]}
    if p3_on:
        line["hydraulics_record"] = {"extend_bound_check": {
            "rule_revision": 7, "spec_edition": ed7.ED7_SPEC_EDITION,
            "carry_end_rule": "inherit_when_gate_shut", "retract_start_rule": "with_tracker"}}
    meta = {name: identity[name] for name in ed7.R79_META_FIELDS}
    return line, meta


def _write_t4h(folder: Path, line: dict, meta: dict) -> None:
    folder.mkdir(exist_ok=True)
    np.savez(folder / line["t4h_file"], meta_json=np.array(json.dumps(meta)),
             t_s=np.zeros(1))


def test_12a_ed7_identity_of_both_sides_from_the_t4h_meta(tmp_path) -> None:
    new_line, new_meta = _r79_line("k1", "VBM", p3_on=True)
    base_line, base_meta = _r79_line("k1", "VBM0", p3_on=False)
    _write_t4h(tmp_path / "new", new_line, new_meta)
    _write_t4h(tmp_path / "base", base_line, base_meta)
    found = tjr7.bundle_problems({"results": [base_line]}, {"results": [new_line]},
                                 tmp_path / "base", tmp_path / "new")
    assert found == {"setting_defects": [], "not_judgeable": []}
    wrong_meta = {**base_meta, "lsb_components": ["A_i", "A_ii", "B3"]}
    _write_t4h(tmp_path / "base2", base_line, wrong_meta)
    found = tjr7.bundle_problems({"results": [base_line]}, {"results": [new_line]},
                                 tmp_path / "base2", tmp_path / "new")
    assert found["setting_defects"] == ["base k1: lsb_components ['A_i', 'A_ii', 'B3']"]
    found = tjr7.bundle_problems({"results": [base_line]}, {"results": [new_line]},
                                 None, tmp_path / "new")
    assert found["not_judgeable"] == ["--base-t4h missing (edition 7 identity)"]


def test_12a_ed7_step_record_refusal(tmp_path, monkeypatch, capsys) -> None:
    monkeypatch.chdir(tmp_path)
    folder = tmp_path / "dg3_a1"
    folder.mkdir()
    dg3 = folder / "dg3_VBM.json"
    dg3.write_text("{}", encoding="utf-8")
    out = tmp_path / "judge.json"
    args = ["dg3-judge", "--out", str(out), "--setting", "VBM", "--dg3", str(dg3),
            "--l1-reference", str(tmp_path / "L1_VBM.json"), "--l1-reference-sha256", "0" * 64,
            "--judge-out", str(tmp_path / "j.json"),
            "--step-done", str(_done(tmp_path / "dg3.done", folder))]
    assert tjr7.main(args) == 2
    capsys.readouterr()
    document = json.loads(out.read_text(encoding="utf-8"))
    assert document["status"] == "setting_defect"
    assert document["setting_defects"] == ["--l1-reference L1_VBM.json is in no given step "
                                           "folder"]
