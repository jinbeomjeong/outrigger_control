"""436.9 edition 9 judge tool (not sealed): the G' slot identity (edition 8 closing judgement
4.1), the base-layer A/A pair, the same-shape candidate order, the J7 closed list and the
stage 5 record mode (``ed9_design/control_d1_rule/report.md``, ``ed9_design/stats_aa_j7/
report.md``).

The end-to-end tests read the sealed held-out key file of the records checkout
(``OUTRIGGER_RECORDS_ROOT``, the main checkout; a missing file fails, never skips) and build
producer-shaped V0 lines over its jobs with the CWD elsewhere; no stored result line is read
and no value is printed.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
UNIT_DIR = Path(__file__).resolve().parent
for _path in (COUPLED_DIR, ROOT / "03_src", UNIT_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import jp3_ed8_rules as rules  # noqa: E402
import test_ed8_t8pp as t8pp  # noqa: E402

RECORDS_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", str(ROOT)))
HELDOUT_KEYS = (RECORDS_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "ed8_design"
                / "keys_seal_41e107e9" / "heldout_g_ed8.json")
KEY_LINES = 339
GYRO = "WARN_D1_IMU_GYRO_MISSING"


# ------------------------------------------------------------------------------ slot identity
def cand(layer: str = "N", *, same: bool = False, fail: bool | None = False,
         groups: list | None = None) -> dict:
    return {"layer": layer, "hash_equal": same, "aa_fail": fail, "aa_groups": groups or []}


def slot(sid: str, layer: str = "N", *, base: bool = True, candidates: list | None = None,
         record: dict | None = None) -> dict:
    candidates = [cand(layer)] if candidates is None else candidates
    return {"slot": sid, "first_alias": False, "layer": layer, "base_pass": base,
            "aa_candidates": candidates, "aa_order_length": len(candidates),
            "record": record or {}}


def test_slot_id_is_source_and_slot_and_refuses_a_bad_source() -> None:
    assert rules.slot_id("b_shape", "bottom|FL|Fs2|RE1bF|ref") == "b_shape|bottom|FL|Fs2|RE1bF|ref"
    for bad in ("", "a|b"):
        with pytest.raises(rules.RuleInputError):
            rules.slot_id(bad, "k")


def test_same_slot_name_of_two_sources_counts_as_two_slots() -> None:
    """The closing 4.1 synthetic case: one name, two sources, other layers and failures."""
    slots = [slot(f"a_phase|N{i}") for i in range(210)]
    slots.append(slot("a_phase|K", "E", candidates=[cand("E", fail=False)]))
    slots.append(slot("b_shape|K", "N", candidates=[cand("N", fail=True)]))
    slots += [slot(f"c_fs|E{i}", "E", candidates=[cand("E")]) for i in range(16)]
    record = rules.stage5_selection(slots)
    assert record["slot_count"] == len(slots) == len(record["slot_layers"])
    assert record["slot_layers"]["a_phase|K"] == "E"
    assert record["slot_layers"]["b_shape|K"] == "N"
    assert record["layers"]["E"]["x_aa"] == 0 and record["layers"]["N"]["x_aa"] == 1
    assert record["aa_pairs"]["a_phase|K"]["aa_fail"] is False


def test_repeated_slot_identity_is_an_input_error() -> None:
    with pytest.raises(rules.RuleInputError, match="repeated slot"):
        rules.stage5_selection([slot("a_phase|K"), slot("a_phase|K")])


def test_heldout_units_read_their_own_slot_layer() -> None:
    selection = rules.stage5_selection(
        [slot(f"a_phase|N{i}") for i in range(210)]
        + [slot("a_phase|K", "E", candidates=[cand("E")])]
        + [slot(f"c_fs|E{i}", "E", candidates=[cand("E")]) for i in range(16)]
        + [slot("b_shape|K", "N")])
    assert selection["status"] == "frozen"
    units = [{"id": sid, "slot": sid, "commands_sha256": f"h{sid}", "base_pass": True,
              "treatment_fail": sid == "a_phase|K"} for sid in ("a_phase|K", "b_shape|K")]
    report = rules.heldout_judgement(units, selection, [])
    assert report["unit_count"] == 2
    assert report["layers"]["E"]["failures"] == 1 and report["layers"]["N"]["failures"] == 0
    members = [member for unit in report["merged_units"] for member in unit["members"]]
    assert sorted(members) == ["a_phase|K", "b_shape|K"]


def test_repeated_heldout_slot_is_an_input_error() -> None:
    selection = rules.stage5_selection([slot(f"a_phase|N{i}") for i in range(210)])
    units = [{"id": f"u{i}", "slot": "a_phase|N0", "commands_sha256": f"h{i}",
              "base_pass": True, "treatment_fail": False} for i in range(2)]
    with pytest.raises(rules.RuleInputError, match="repeated held-out slot"):
        rules.heldout_judgement(units, selection, [])


# ------------------------------------------------------------------------------ base-layer pair
def test_base_layer_pair_is_the_first_candidate_in_the_base_layer() -> None:
    crossed = slot("s", "E", candidates=[cand("N", fail=True), cand("E", fail=False)])
    pair = rules.aa_pair_base_layer(crossed)
    assert pair["state"] == "pair" and pair["aa_fail"] is True
    assert pair["candidate_layer"] == "N" and pair["crossed"] == [1]
    assert pair["ignored_after"] == 1


def test_base_layer_same_hash_is_not_retried() -> None:
    pair = rules.aa_pair_base_layer(slot("s", candidates=[cand(same=True), cand(fail=True)]))
    assert pair["state"] == "same_hash" and "aa_fail" not in pair


def test_base_layer_candidate_not_run_is_not_judgeable_never_no_opportunity() -> None:
    missing = slot("a_phase|M", candidates=[])
    missing["aa_order_length"] = 3
    assert rules.aa_pair_base_layer(missing)["state"] == "candidate_not_run"
    empty = slot("a_phase|Z", candidates=[])
    assert rules.aa_pair_base_layer(empty)["state"] == "none_in_layer"
    record = rules.stage5_selection([slot(f"a_phase|N{i}") for i in range(210)] + [missing],
                                    pairing=rules.PAIRING_BASE_LAYER)
    assert record["status"] == "not_judgeable"
    assert record["candidate_not_run"] == ["a_phase|M"]


def test_base_layer_counts_an_e_slot_whose_candidate_is_n_in_e() -> None:
    slots = [slot(f"a_phase|N{i}") for i in range(210)]
    slots += [slot(f"c_fs|E{i}", "E", candidates=[cand("N", fail=i < 1)]) for i in range(16)]
    own = rules.stage5_selection(slots)
    base = rules.stage5_selection(slots, pairing=rules.PAIRING_BASE_LAYER)
    assert own["merged_why"] == "n_AA,E = 0"  # edition 8: every E candidate crossed
    assert base["merged"] is False and base["layers"]["E"]["n_aa"] == 16
    assert base["layers"]["E"]["x_aa"] == 1 and base["pairing"] == rules.PAIRING_BASE_LAYER


def test_unknown_pairing_is_an_input_error() -> None:
    with pytest.raises(rules.RuleInputError):
        rules.stage5_selection([], pairing="other")


# ------------------------------------------------------------------------------ record mode
def test_aa_breakdown_counts_x_and_n_per_dimension() -> None:
    record = {"source": "b_shape", "phase_condition": "o0.0875", "phase_candidate": "o0.075",
              "shape": "d0.03_r0.04->d0.03_r0.04"}
    slots = [slot("b_shape|a", candidates=[cand(fail=True, groups=["fault"])], record=record),
             slot("b_shape|b", candidates=[cand(fail=False, groups=["closed_list_warning"])],
                  record=record),
             slot("b_shape|c", base=False, candidates=[cand(fail=True)], record=record)]
    pairs = {s["slot"]: rules.aa_pair_of(s) for s in slots}
    out = rules.aa_breakdown(slots, pairs)["N"]
    assert (out["n"], out["x"]) == (2, 1)
    assert out["source"]["b_shape"] == {"n": 2, "x": 1}
    assert out["phase_condition"]["o0.0875"] == {"n": 2, "x": 1}
    assert out["item_group"] == {"fault": {"n": 2, "x": 1},
                                 "closed_list_warning": {"n": 2, "x": 1}}


# ------------------------------------------------------------------------------ J7 closed list
def _pair(candidate_events: list) -> tuple[dict, dict]:
    base = t8pp.producer_v0_event_line(t8pp.r12(0.0125), "a" * 64)
    candidate = t8pp.producer_v0_event_line(t8pp.r12(0.0375), "b" * 64)
    candidate["events"] = candidate_events
    return base, candidate


@pytest.mark.parametrize("name", ed8.J7_CLOSED_LIST)
def test_j7_closed_list_warning_is_a_record_only_with_the_list(name) -> None:
    base, candidate = _pair([[55.0, name]])
    plain = ed8.aa_pair_verdict(base, candidate, ())
    listed = ed8.aa_pair_verdict(base, candidate, (), j7_closed_list=True)
    assert plain["fail"] is True and "closed_list_warning" in plain["groups"]
    assert listed["fail"] is False and listed["groups"] == ["closed_list_warning"]


def test_j7_warning_outside_the_list_still_fails() -> None:
    base, candidate = _pair([[55.0, GYRO], [56.0, "WARN_PROBE_RETRY"]])
    listed = ed8.aa_pair_verdict(base, candidate, (), j7_closed_list=True)
    assert listed["fail"] is True
    assert listed["groups"] == ["closed_list_warning", "j7_unlisted_warning"]
    assert listed["exclusive_group"] == "j7_unlisted_warning"
    only = ed8.aa_pair_verdict(*_pair([[55.0, GYRO]]), (), j7_closed_list=True)
    assert only["exclusive_group"] == "closed_list_only"


def test_ed9_reading_names_c9_and_a_placeholder_or_sealed_spec() -> None:
    import subprocess

    ed9 = ed8.RULE_SETS["ed9"]
    assert ed9.run_commit == ed8.ED9_RUN_COMMIT and len(ed9.run_commit) == 40
    kind = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-t", ed9.run_commit],
                          capture_output=True, text=True, timeout=60, check=True).stdout
    assert kind.strip() == "commit"
    # T9'' carries the placeholder, T9''' the sealed sha (audit B2-1): both are valid
    assert ed9.spec_sha256 == ed8.ED9_SPEC_SHA256
    assert ed9.spec_sha256 == "<ED9_SPEC_SHA256>" or ed8.spec_problem(
        ed9.spec_sha256, False) is None
    assert ed9.rule_text("7.3") == "jp3_remedy_spec_v9_rules.md 7.3, T9"
    assert ed8.RULE_SETS["ed8"].rule_text("7.3 .. 7.5 (stage 5, V0 only)") == (
        "jp3_remedy_spec_v8_rules.md 7.3 .. 7.5 (stage 5, V0 only), T8")
    assert ed9.stage5_batches == ("ed9_heldout_v0", "ed9_heldout_aa2", "ed9_heldout_aa3")
    assert ed9.v0_tag == "final_C4G2_LAS_K1_CM"
    assert ed9.treatment_tags == ("final_C4G2_P3X_LAS_K1_LSB_CM_ED8",
                                  "final_C4G2_LAS_K1_LSB_CM_ED8")
    assert ed8.RULE_SETS["ed8"].run_commit == t8pp.gate.RUN_COMMIT


def test_rerun_census_v0_lines_refuse_errors_and_repeats(tmp_path: Path) -> None:
    """Edition 9 census V0 base = the ed9_census_v0 output (user decision 2026-11-28)."""
    job = t8pp.r12(0.0125)
    good = tmp_path / "good.jsonl"
    good.write_text(json.dumps(ed9_line(job, "a" * 64)) + "\n", encoding="utf-8")
    assert len(ed8.rerun_v0_rows_by_job(good)) == 1
    twice = tmp_path / "twice.jsonl"
    twice.write_text(2 * (json.dumps(ed9_line(job, "a" * 64)) + "\n"), encoding="utf-8")
    error = tmp_path / "error.jsonl"
    error.write_text(json.dumps({"job": job, "error": "x"}) + "\n", encoding="utf-8")
    for path in (twice, error):
        with pytest.raises(ed8.NotJudgeable):
            ed8.rerun_v0_rows_by_job(path)
    rule_set = ed8.RULE_SETS["ed9"]
    assert ed8.v0_identity_problems(ed9_line(job, "a" * 64), rule_set) == []
    assert ed8.v0_identity_problems(t8pp.producer_v0_event_line(job, "a" * 64), rule_set)


def _census_v0_rows(jobs: list[dict]) -> dict[str, dict]:
    import ed8_key_lists as keys

    return {keys.plain_job_key(job): ed9_line(job, "a" * 64) for job in jobs}


def test_census_v0_rerun_is_exactly_the_main_v0_jobs() -> None:
    """Control ``control_r3_check/report.md`` 7 condition 2: 100 lines, the ``main`` V0 job
    set, setting V0 only; anything else is a setting defect."""
    import run_v5

    main_v0 = [job for job in run_v5.batch_jobs("main") if job["setting"] == "V0"]
    assert len(main_v0) == ed8.CENSUS_V0_RERUN_LINES == 100
    assert ed8.check_census_v0_rerun(_census_v0_rows(main_v0))["lines"] == 100
    with pytest.raises(ed8.SettingDefect, match="99 census V0 lines"):
        ed8.check_census_v0_rerun(_census_v0_rows(main_v0[:-1]))
    stranger = {**main_v0[0], "offset_s": 9.99}
    with pytest.raises(ed8.SettingDefect, match="outside the main V0 jobs"):
        ed8.check_census_v0_rerun(_census_v0_rows([*main_v0[:-1], stranger]))
    rows = _census_v0_rows(main_v0)
    first = next(iter(rows))
    rows[first] = {**rows[first], "job": {**rows[first]["job"], "setting": "VB"}}
    with pytest.raises(ed8.SettingDefect, match="settings"):
        ed8.check_census_v0_rerun(rows)


SEALED_LOOKING_SHA = "0" * 64


@pytest.mark.parametrize(("spec", "design", "has_problem"), [
    ("<ED9_SPEC_SHA256>", False, True), ("<ED9_SPEC_SHA256>", True, False),
    (SEALED_LOOKING_SHA, False, False), (SEALED_LOOKING_SHA, True, True),
    ("0" * 63, False, True), ("G" * 64, False, True), ("A" * 64, False, True)])
def test_spec_problem_needs_a_sealed_sha_or_an_explicit_design_reading(spec, design,
                                                                       has_problem) -> None:
    """Audit M-7: only 64 lowercase hex digits are a sealed spec; ``--design-reading`` is the
    one way to run a placeholder, and never runs on a sealed spec."""
    assert (ed8.spec_problem(spec, design) is not None) is has_problem


def test_every_edition_8_reading_is_sealed() -> None:
    for name in ("ed8", "ed8_j7a"):
        assert ed8.spec_problem(ed8.RULE_SETS[name].spec_sha256, False) is None, name


def test_stage5_main_ed9_without_design_reading_is_a_setting_defect_and_judges_nothing(
        tmp_path: Path, monkeypatch, ed9_commit) -> None:
    arguments = [a for a in ed9_stage5_arguments(tmp_path, ed9_commit) if a != "--design-reading"]
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, arguments)
    assert code == 2 and report["status"] == "setting_defect"
    assert "spec_sha256" in report["status_basis"]["setting_defects"][0]
    assert "slot_count" not in report and "design_reading" not in report
    assert report["spec_sha256"] == DESIGN_SPEC


def test_stage5_main_ed9_design_reading_is_recorded(tmp_path: Path, monkeypatch,
                                                    ed9_commit) -> None:
    code, report = t8pp.run_stage5(tmp_path, monkeypatch,
                                   ed9_stage5_arguments(tmp_path, ed9_commit))
    assert report["design_reading"] is True and code in (0, 1)
    assert report["rule"] == "jp3_remedy_spec_v9_rules.md 7.3 .. 7.5 (stage 5, V0 only), T9"


def test_stage5_main_ed9_design_reading_on_a_sealed_spec_is_refused(tmp_path: Path, monkeypatch,
                                                                    ed9_sealed) -> None:
    code, report = t8pp.run_stage5(tmp_path, monkeypatch,
                                   ed9_stage5_arguments(tmp_path, ed9_sealed))
    assert code == 2 and report["status"] == "setting_defect"
    assert "--design-reading" in report["status_basis"]["setting_defects"][0]


def test_stage5_main_ed9_sealed_reading_runs_to_the_end(tmp_path: Path, monkeypatch,
                                                        ed9_sealed) -> None:
    """Audit B2-1: the T9''' state (64 hex spec) judges stage 5 without ``--design-reading``
    and reaches the same verdict shape as the design reading, with no ``design_reading``."""
    arguments = [a for a in ed9_stage5_arguments(tmp_path, ed9_sealed)
                 if a != "--design-reading"]
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, arguments)
    assert report["status"] in ("frozen", "stop") and code in (0, 1), report["status_basis"]
    assert report["slot_count"] == KEY_LINES
    assert report["status_basis"]["setting_defects"] == []
    assert report["status_basis"]["not_judgeable"] == []
    assert report["identity_defects"] == []
    assert report["run_commit"] == ed9_sealed and report["spec_sha256"] == SEALED_SPEC
    assert "design_reading" not in report


def test_stage5_main_ed8_keeps_its_report_keys(tmp_path: Path, monkeypatch) -> None:
    """A sealed edition 8 reading runs without the flag and gets no ``design_reading`` key."""
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, t8pp.stage5_arguments(tmp_path))
    assert "design_reading" not in report and code in (0, 1)
    assert report["rule"] == "jp3_remedy_spec_v8_rules.md 7.3 .. 7.5 (stage 5, V0 only), T8"


# ------------------------------------------------------------------------------ diff scope (M-6)
C8_RUN_COMMIT = "56849248371b4916e2fe683265e7abffdd6fb8d7"
RUN_PATH_LIST = ROOT / "05_tests" / "data" / "ed8_run_path_modules_56849248.json"
ED9_JUDGE_TOOLS = frozenset(f"04_scripts/04_hydraulic/coupled/{name}" for name in (
    "jp3_ed8_judge.py", "jp3_ed8_gate_judge.py", "jp3_ed8_rules.py", "jp3_tjr_judge_ed8.py",
    "jp3_12b_judge_ed8.py"))
"""The judge tools the edition 9 judge commit changes after the run commit (audit M-6 (a);
T9'' adds the 12a / 12b wrappers, user decision 2026-11-29)."""
C8_TO_ED9_RUN_PATH_CHANGES = frozenset({
    "03_src/outrigger_sim/control/c2.py", "03_src/outrigger_sim/control/two_pressure.py",
    "03_src/outrigger_sim/hydraulics/v5_options.py",
    "04_scripts/04_hydraulic/coupled/run_v5.py",
    "04_scripts/04_hydraulic/coupled/verdict_runs.py",
    "04_scripts/04_hydraulic/coupled/las_t3_dg3.py",
    "04_scripts/03_control/s8/r79_sensor_screen.py"})
"""Audit M-6 (b): the run path files C8 -> the edition 9 run commit changes (C-m, the batch
switch, the treated-arm batches, the C-m-needs-soil gate, the r79-path switch of C9'')."""


def _git_lines(*args: str) -> list[str]:
    import subprocess

    out = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True,
                         timeout=300, check=True).stdout
    return [line for line in out.splitlines() if line]


def test_this_checkout_changes_only_judge_tools_and_tests_after_the_run_commit() -> None:
    """Audit M-6 (a): the tracked files of this checkout (commits and working tree) differ from
    :data:`ED9_RUN_COMMIT` only in the judge tools and ``05_tests``. A run path change needs a
    new run commit, and then this constant changes with it."""
    changed = _git_lines("diff", "--name-only", ed8.ED9_RUN_COMMIT)
    for path in changed:
        assert path in ED9_JUDGE_TOOLS or path.startswith("05_tests/"), path


def test_c8_to_the_edition_9_run_commit_changes_only_the_known_run_path_files() -> None:
    """Audit M-6 (b): ``git diff --name-only C8 ED9_RUN_COMMIT`` restricted to ``03_src`` and
    the C8 run path list is exactly :data:`C8_TO_ED9_RUN_PATH_CHANGES`."""
    document = json.loads(RUN_PATH_LIST.read_text(encoding="utf-8"))
    run_path = {entry["path"] for entry in document["files"]}
    changed = _git_lines("diff", "--name-only", C8_RUN_COMMIT, ed8.ED9_RUN_COMMIT)
    on_path = {path for path in changed if path.startswith("03_src/") or path in run_path}
    assert on_path == C8_TO_ED9_RUN_PATH_CHANGES
    assert all(path in run_path for path in C8_TO_ED9_RUN_PATH_CHANGES
               if path.startswith("04_scripts/"))


def test_j7_closed_list_is_the_decided_list() -> None:
    assert ed8.J7_CLOSED_LIST == ("WARN_D1_IMU_GYRO_MISSING", "WARN_D1_IMU_INPUT_MISSING")
    assert ed8.RULE_SETS["ed8"].is_j7_closed_list is False
    assert ed8.RULE_SETS["ed9"].is_j7_closed_list is True
    assert ed8.DEFAULT_RULE_SET == "ed8"


def test_item_groups_of_texts() -> None:
    """Stats ``stats_impl_check/report.md`` 2: FAULT = a J7 FAULT_* or J4 ending in FAULT; J4
    otherwise = end state; continuous = J2, J3, J5, J6, J10 (+ J8 a count); J7 WARN outside the
    list apart; other = J1, J9, J11."""
    assert ed8.item_groups(["J4 fail: final fault"], []) == ["fault"]
    assert ed8.item_groups(["J4 fail: final level"], []) == ["end_state"]
    assert ed8.item_groups(["J7 fail: FAULT_HEAD_PRESSURE:FR"], []) == ["fault"]
    assert ed8.item_groups(["J7 fail: WARN_PROBE_RETRY"], []) == ["j7_unlisted_warning"]
    for name in ("J2", "J3", "J5", "J6", "J10"):
        assert ed8.item_groups([f"{name} fail: x"], []) == ["continuous"], name
    assert ed8.item_groups(["J8 fail: 3"], []) == ["continuous", "continuous_count"]
    for name in ("J1", "J9", "J11"):
        assert ed8.item_groups([f"{name} fail: x"], []) == ["other"], name
    assert ed8.item_groups([], ["J7 record: WARN_D1_IMU_GYRO_MISSING"]) == [
        "closed_list_warning"]


def _producer_metric(final: str) -> dict:
    """A non-event ``judge_stage1_r5.metrics`` row: only J4 can differ (``final``)."""
    return {"is_event": False, "class": "pass", "F_after": 100.0, "row": "R12",
            "t_ready": 5.0, "att_last5": 0.0, "p_move": 0.0, "final": final, "bad": [],
            "n_rev": 0, "post_clip": None, "lwa": None}


def _producer_j4_texts(candidate_final: str) -> list[str]:
    """The J4 item texts the real producer makes (``judge_stage1_r5.J_fails`` through
    ``ed7._item_text``) for a V0 base ending READY and a candidate ending ``candidate_final``."""
    import judge_stage1_4368 as path1

    base = _producer_metric("ready")
    fails = path1.old.J_fails(base, _producer_metric(candidate_final), [base], 0)
    return [ed7._item_text({**fail, "kind": "fail"}) for fail in fails]


@pytest.mark.parametrize(("candidate_final", "expected"), [
    ("fault", "fault"), ("fault_reground", "fault"), ("level", "end_state"),
    ("touch", "end_state")])
def test_item_groups_read_the_producer_j4_sentence(candidate_final, expected) -> None:
    """Control ``control_r3_check/report.md`` 6: the producer writes ``final ready ->
    <candidate>``; a candidate ending in FAULT / FAULT_REGROUND is ``fault`` without any new
    FAULT_* J7 item, both from the metric's ``final`` and from the sentence alone."""
    texts = _producer_j4_texts(candidate_final)
    assert texts == [f"J4 fail: final ready -> {candidate_final}"]
    assert ed8.item_groups(texts, [], candidate_final) == [expected]
    assert ed8.item_groups(texts, []) == [expected]
    assert ed8.exclusive_group(ed8.item_groups(texts, [], candidate_final)) == expected
    assert ed8.j4_candidate_phase(texts[0].split(": ", 1)[-1]) == candidate_final


def test_item_groups_take_the_candidate_final_over_the_sentence() -> None:
    """The J4 "first READY reached by V0" sentence names no phase: the candidate's ``final``
    decides."""
    text = "J4 fail: first READY reached by V0, not by the setting"
    assert ed8.item_groups([text], [], "fault_reground") == ["fault"]
    assert ed8.item_groups([text], [], "level") == ["end_state"]


@pytest.mark.parametrize(("groups", "expected"), [
    (["fault", "continuous", "closed_list_warning"], "fault"),
    (["j7_unlisted_warning", "end_state"], "j7_unlisted_warning"),
    (["end_state", "continuous"], "end_state"),
    (["continuous", "closed_list_warning"], "continuous"),
    (["closed_list_warning"], "closed_list_only"),
    (["other"], "other"), ([], None)])
def test_exclusive_group_priority(groups, expected) -> None:
    assert ed8.exclusive_group(groups) == expected


def test_j7_closed_list_on_ls_and_sensitivity_tables() -> None:
    """User decision 2026-11-28: J7 A in every comparison that counts J7 (here the table
    helper every comparison calls), recorded per setting."""
    table = {"LS1": {"items": [{"item": "J7", "kind": "fail", "detail": GYRO, "row": "R1",
                                "phase": "o0"},
                               {"item": "J7", "kind": "fail", "detail": "WARN_X", "row": "R1",
                                "phase": "o0"}]},
             "VBNslow": {"items": [{"item": "J7", "kind": "fail",
                                    "detail": "WARN_D1_IMU_INPUT_MISSING", "row": "R2",
                                    "phase": "o1"}]}}
    changed = ed8.apply_j7_closed_list(table)
    assert [(setting, item["detail"]) for setting, item in changed] == [
        ("LS1", GYRO), ("VBNslow", "WARN_D1_IMU_INPUT_MISSING")]
    assert [item["kind"] for item in table["LS1"]["items"]] == ["record", "fail"]
    assert ed8.flip_record(changed, True) == {"applied": True, "items": 2, "units": 2}


# ------------------------------------------------------------------------------ same-shape order
def _shaped(offset: float, depth: float, ramp: float) -> dict:
    job = t8pp.r12(offset)
    job["twin"].update(depth_m=depth, ramp_s=ramp)
    return job


def test_same_shape_order_keeps_the_condition_shape_in_key_order() -> None:
    line = {"source": "b_shape", "slot": "k", "v0_pair": {"job": _shaped(0.0, 0.03, 0.04)},
            "aa_order": [_shaped(0.025, 0.025, 0.05), _shaped(0.05, 0.03, 0.04),
                         _shaped(0.0125, 0.03, 0.04)]}
    assert [i for i, _ in ed8.aa_order_of(line, ed8.RULE_SETS["ed8"])] == [0, 1, 2]
    assert [i for i, _ in ed8.aa_order_of(line, ed8.RULE_SETS["ed9"])] == [1, 2]
    phase_line = {"source": "a_phase", "slot": "k", "v0_pair": {"job": t8pp.r12(0.0)},
                  "aa_order": [t8pp.r12(0.0125), t8pp.r12(0.025)]}
    assert len(ed8.aa_order_of(phase_line, ed8.RULE_SETS["ed9"])) == 2  # no shape: a no-op


# ------------------------------------------------------------------------------ end to end
def _sealed_keys() -> dict:
    assert HELDOUT_KEYS.is_file(), f"{HELDOUT_KEYS} missing (OUTRIGGER_RECORDS_ROOT)"
    return json.loads(HELDOUT_KEYS.read_text(encoding="utf-8"))


def test_sealed_key_file_has_repeated_names_but_unique_identities() -> None:
    lines = _sealed_keys()["lines"]
    assert len(lines) == KEY_LINES
    assert len({line["slot"] for line in lines}) < KEY_LINES  # the closing 4.1 premise
    assert len({ed8.line_slot_id(line) for line in lines}) == KEY_LINES


@pytest.mark.parametrize("rule_set", ["ed8", "ed8_j7a"])
def test_stage5_main_on_the_sealed_jobs_keeps_one_record_per_key_line(
        tmp_path: Path, monkeypatch, rule_set) -> None:
    code, report = t8pp.run_stage5(tmp_path, monkeypatch,
                                   [*t8pp.stage5_arguments(tmp_path), "--rule-set", rule_set])
    assert report["status"] in ("frozen", "stop") and code in (0, 1)
    assert report["rule_set"] == rule_set
    assert report["slot_count"] == KEY_LINES
    assert len(report["slot_layers"]) + len(report["first_aliases"]) == KEY_LINES
    assert len(report["aa_pairs"]) == len(report["slot_layers"])
    assert report["status_basis"]["setting_defects"] == []
    assert report["status_basis"]["not_judgeable"] == []
    assert report["identity_defects"] == []
    breakdown = report["aa_breakdown"]
    total = sum(breakdown[layer]["n"] for layer in rules.LAYERS)
    assert total == sum(report["aa_summary"][layer]["pairs"] for layer in rules.LAYERS)


ED9_TEST_COMMIT = "9" * 40
"""The run commit the edition 9 producer files of these tests name (the RuleSet's C9 is a
placeholder until T9)."""


DESIGN_SPEC = "<ED9_SPEC_SHA256>"
"""The spec of a design-reading test, set by the fixture and never read from the module
constant: the same tests pass at T9'' (placeholder) and T9''' (sealed sha; audit B2-1)."""
SEALED_SPEC = "5" * 64
"""The spec of a sealed-reading test (64 hex digits; run without ``--design-reading``)."""


@pytest.fixture
def ed9_commit(monkeypatch):
    """The ed9 reading at the test run commit with a placeholder spec (design reading)."""
    from dataclasses import replace

    monkeypatch.setitem(ed8.RULE_SETS, "ed9", replace(
        ed8.RULE_SETS["ed9"], run_commit=ED9_TEST_COMMIT, spec_sha256=DESIGN_SPEC))
    return ED9_TEST_COMMIT


@pytest.fixture
def ed9_sealed(monkeypatch):
    """The ed9 reading at the test run commit with a sealed (64 hex) spec."""
    from dataclasses import replace

    monkeypatch.setitem(ed8.RULE_SETS, "ed9", replace(
        ed8.RULE_SETS["ed9"], run_commit=ED9_TEST_COMMIT, spec_sha256=SEALED_SPEC))
    return ED9_TEST_COMMIT


def ed9_line(job: dict, sha: str) -> dict:
    """A V0 line of an edition 9 C-m batch: the ``_CM`` tag and the ``d1_settings`` record."""
    line = t8pp.producer_v0_event_line(job, sha)
    line["controller_tag"] = "final_C4G2_LAS_K1_CM"
    line["d1_settings"] = {"imu_residual_median_check": True}
    return line


def _write_batch(tmp_path: Path, batch: str, rows: list[dict], commit: str, *,
                 sidecar_batch: str | None = None, d1_median: bool = True) -> tuple[Path, Path]:
    """One producer-shaped output folder: the jsonl, its run identity sidecar and the .done."""
    folder = tmp_path / "runs" / f"{batch}_a1"
    folder.mkdir(parents=True)
    path = folder / f"{batch}.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    entry = {"head": commit, "is_clean": True, "batch": sidecar_batch or batch,
             "d1_median": d1_median}
    (folder / f"{batch}.identity.json").write_text(
        json.dumps({"start": [entry], "end": [entry]}), encoding="utf-8")
    done = tmp_path / "runs" / f"{batch}.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": commit, "folder": str(folder),
                                "codes": {"identity_end": {"head": commit, "is_clean": True}}}),
                    encoding="utf-8")
    return path, done


def ed9_stage5_arguments(tmp_path: Path, commit: str, *, edit=None, same_shape: bool = True,
                         line_of=ed9_line, sidecar_batch: str | None = None) -> list[str]:
    """The edition 9 stage 5 inputs: the three C-m batches over the sealed key jobs, and the
    same-shape batch; ``edit(batch, rows)`` may change lines before they are written."""
    import hashlib

    import run_v5

    keys = HELDOUT_KEYS
    grid_keys = t8pp.required(t8pp.GRID_KEYS)
    grid_root = tmp_path / "grid"
    for line in json.loads(grid_keys.read_text(encoding="utf-8"))["lines"]:
        path = grid_root / line["v0_pair"]["file"]
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(json.dumps({"results": []}), encoding="utf-8")
    arguments = ["stage5", "--keys", str(keys), "--grid-keys", str(grid_keys), "--grid-root",
                 str(grid_root), "--rule-set", "ed9", "--design-reading"]
    batches = [*ed8.ED9_STAGE5_BATCHES]
    if same_shape:
        batches.append(run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH)
    for batch in batches:
        if batch == run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH:
            jobs = run_v5.heldout_same_shape_jobs(keys)
        else:
            jobs = run_v5.heldout_v0_jobs(keys, ed8._edition8_role_of(batch))
        rows = [line_of(job, hashlib.sha256(run_v5.job_key(job).encode()).hexdigest())
                for job in jobs]
        if edit is not None:
            edit(batch, rows)
        path, done = _write_batch(tmp_path, batch, rows, commit, sidecar_batch=sidecar_batch)
        if batch == run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH:
            arguments += ["--same-shape-rows", str(path), "--same-shape-step-done", str(done)]
        else:
            arguments += ["--v0-rows", str(path), "--step-done", str(done)]
    return arguments


def test_stage5_main_ed9_without_the_same_shape_batch_is_not_judgeable(
        tmp_path: Path, monkeypatch, ed9_commit) -> None:
    """An ``ed9`` same-shape first candidate the three batches never ran is never read as "no
    opportunity"."""
    listing = ed8.aa_candidate_list(_sealed_keys(), ed8.RULE_SETS["ed9"])
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, ed9_stage5_arguments(
        tmp_path, ed9_commit, same_shape=False))
    assert listing["by_source"]["a_phase"]["not_run"] == 0
    assert listing["by_source"]["c_fs"]["not_run"] == 0
    assert report["status"] == "not_judgeable" and code == 2
    assert len(report["candidate_not_run"]) == listing["by_source"]["b_shape"]["not_run"] > 0
    assert report["slot_count"] == KEY_LINES


def test_stage5_ed9_refuses_edition_8_lines(tmp_path: Path, monkeypatch, ed9_commit) -> None:
    """Stats 3 condition 1: a stored C8 (C-m off) line is never counted by the ed9 reading."""
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, ed9_stage5_arguments(
        tmp_path, ed9_commit, line_of=t8pp.producer_v0_event_line))
    assert code == 2 and report["status"] == "setting_defect"
    assert len(report["identity_defects"]) == 1356 + 7
    assert "layers" not in report


def test_stage5_ed8_refuses_c_m_lines(tmp_path: Path, monkeypatch) -> None:
    def to_cm(batch, rows):
        for row in rows:
            row.update(controller_tag="final_C4G2_LAS_K1_CM",
                       d1_settings={"imu_residual_median_check": True})

    code, report = t8pp.run_stage5(tmp_path, monkeypatch, t8pp.stage5_arguments(tmp_path, to_cm))
    assert code == 2 and report["status"] == "setting_defect"
    assert len(report["identity_defects"]) == 1356


def test_stage5_ed9_refuses_a_batch_record_of_the_other_batch(tmp_path: Path, monkeypatch,
                                                              ed9_commit) -> None:
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, ed9_stage5_arguments(
        tmp_path, ed9_commit, sidecar_batch="ed8_heldout_v0"))
    assert code == 2 and report["status"] == "setting_defect"
    assert any("identity.json" in text for text in report["status_basis"]["setting_defects"])


def test_stage5_ed9_layers_and_base_pass_come_from_the_given_lines(tmp_path: Path, monkeypatch,
                                                                   ed9_commit) -> None:
    """Stats 3 condition 2: the layer and the base pass of a slot are read from the C-m
    condition line given (a re-approach start makes an E candidate slot E; a condition V0
    that ends elsewhere than READY fails the base)."""
    document = _sealed_keys()
    import run_v5

    e_slot = next(line for line in document["lines"]
                  if line["source"] == "a_phase" and "RE1bF" in line["slot"])
    n_slot = next(line for line in document["lines"]
                  if line["source"] == "c_fs" and line is not e_slot)
    e_key = run_v5.job_key(e_slot["v0_pair"]["job"])
    n_key = run_v5.job_key(n_slot["v0_pair"]["job"])
    leg = e_slot["v0_pair"]["job"]["twin"]["leg"]
    diagonal = {"FL": "RR", "RR": "FL", "FR": "RL", "RL": "FR"}[leg]

    def edit(batch, rows):
        for row in rows:
            key = run_v5.job_key(row["job"])
            if key == e_key:
                row["event_output"]["reapproach_starts"] = [[0.2, diagonal]]
            if key == n_key:  # J4: the condition V0 ends elsewhere than READY
                row["final_phase"] = "level"
                row["event_output"]["final_phase"] = "level"

    plain_code, plain = t8pp.run_stage5(tmp_path / "a", monkeypatch,
                                        ed9_stage5_arguments(tmp_path / "a", ed9_commit))
    code, edited = t8pp.run_stage5(tmp_path / "b", monkeypatch,
                                   ed9_stage5_arguments(tmp_path / "b", ed9_commit, edit=edit))
    e_id, n_id = ed8.line_slot_id(e_slot), ed8.line_slot_id(n_slot)
    assert plain["slot_layers"][e_id] == "N" and edited["slot_layers"][e_id] == "E"
    assert plain["n_before_merge"] == {"E": 0, "N": KEY_LINES}
    assert edited["n_before_merge"] == {"E": 1, "N": KEY_LINES - 2}  # e moved, n failed
    assert edited["slot_layers"][n_id] == "N"
    assert edited["status_basis"]["setting_defects"] == []
    assert code in (0, 1) and plain_code in (0, 1)


def test_harness_same_shape_batch_is_the_judge_list() -> None:
    import run_v5

    listing = ed8.aa_candidate_list(_sealed_keys(), ed8.RULE_SETS["ed9"])
    harness = run_v5.heldout_same_shape_jobs(HELDOUT_KEYS)
    assert [run_v5.job_key(job) for job in harness] == [
        run_v5.job_key(job) for job in listing["not_run_jobs"]]
    assert len(harness) == listing["by_source"]["b_shape"]["not_run"] > 0
    assert run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH in run_v5.ED8_BATCHES


def test_stage5_main_ed9_with_the_same_shape_batch_is_judgeable(tmp_path: Path, monkeypatch,
                                                               ed9_commit) -> None:
    code, report = t8pp.run_stage5(tmp_path, monkeypatch,
                                   ed9_stage5_arguments(tmp_path, ed9_commit))
    assert report["status"] in ("frozen", "stop") and code in (0, 1)
    assert "candidate_not_run" not in report
    assert report["pairing"] == rules.PAIRING_BASE_LAYER
    assert report["slot_count"] == KEY_LINES
    assert len(report["inputs"]["v0_rows"]) == 4
    assert report["status_basis"]["not_judgeable"] == []
    assert report["status_basis"]["setting_defects"] == []
    assert report["identity_defects"] == []
    assert report["run_commit"] == ed9_commit
    assert report["spec_sha256"] == DESIGN_SPEC
    assert sum(report["aa_summary"][layer]["pairs"] for layer in rules.LAYERS) == sum(
        report["aa_breakdown"][layer]["n"] for layer in rules.LAYERS)
    assert report["j7_closed_list_flips"]["applied"] is True


def test_stage5_main_same_shape_batch_missing_a_line_is_not_judgeable(
        tmp_path: Path, monkeypatch, ed9_commit) -> None:
    import run_v5

    def drop_one(batch, rows):
        if batch == run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH:
            del rows[0]

    code, report = t8pp.run_stage5(tmp_path, monkeypatch, ed9_stage5_arguments(
        tmp_path, ed9_commit, edit=drop_one))
    assert code == 2 and report["status"] == "not_judgeable"
    assert any("ed9_heldout_same_shape" in reason
               for reason in report["status_basis"]["not_judgeable"])


def test_aa_candidates_main_writes_a_list(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "list.json"
    code = ed8.main(["aa-candidates", "--keys", str(HELDOUT_KEYS), "--rule-set", "ed9",
                     "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == 0 and report["status"] == "pass" and report["slot_count"] == KEY_LINES
    assert all(len(entry["jobs"]) == 1 for entry in report["slots"])
    assert len(report["not_run_jobs"]) == sum(
        counts["not_run"] for counts in report["by_source"].values())


def test_record_count_error_is_a_tool_error(tmp_path: Path, monkeypatch) -> None:
    def short(selection, key_lines):
        raise ed8.RecordCountError("records 338, key-file lines 339")

    monkeypatch.setattr(ed8, "check_stage5_record_count", short)
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    out = tmp_path / "r.json"
    code = ed8.main([*t8pp.stage5_arguments(tmp_path), "--out", str(out)])
    assert code == 3 and not out.exists()


def test_phase_labels_of_the_record_are_the_judge_phases() -> None:
    line = {"source": "a_phase", "slot": "k", "v0_pair": {"job": t8pp.r12(0.0875)},
            "aa_order": [t8pp.r12(0.075)]}
    record = ed8._slot_record(line, line["aa_order"][0])
    assert record["phase_condition"] == ed7.phase_of(t8pp.r12(0.0875)) == "o0.0875"
    assert record["phase_candidate"] == "o0.075"
    assert record["shape"] == "d0.03_r0.05->d0.03_r0.05"
