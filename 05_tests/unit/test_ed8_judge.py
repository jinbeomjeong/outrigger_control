"""Synthetic tests of the edition 8 judge tools (``jp3_ed8_judge.py``, ``jp3_tjr_judge_ed8.py``,
``jp3_12b_judge_ed8.py``; spec v8 5 .. 10). No stored result line is read: the inputs are made
here, and the 436.8 / edition 7 readings that need full producer lines are replaced by stubs
where a test is about the edition 8 assembly."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (COUPLED_DIR, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_12b_judge_ed8 as judge12b  # noqa: E402
import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_gate_judge as gate  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import jp3_ed8_rules as rules  # noqa: E402
import jp3_tjr_judge_ed8 as tjr8  # noqa: E402


def unit(uid: str, stage: str, *, fail: bool = False, base: bool = True, layer: str = "N",
         sha: str | None = None, setting: str = "VBN") -> dict:
    return {"id": uid, "stage": stage, "setting": setting, "row": uid, "phase": "o0.05",
            "commands_sha256": sha or f"h-{uid}", "base_pass": base, "treatment_fail": fail,
            "layer": layer, "job": {"case": "R12", "offset_s": 0.05, "setting": setting,
                                     "twin": {"leg": uid}}}


def clean_stage(units: list[dict]) -> dict:
    return {"units": units, "basis": {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}}


def stages_with(**units) -> dict:
    out = {}
    for stage in rules.STAGES:
        key = stage.replace("-", "_")
        out[stage] = clean_stage(units.get(key, [unit(f"{key}0", stage)]))
    return out


# ------------------------------------------------------------------------------ identity
def test_ed8_identity_patches_and_restores_the_tags() -> None:
    before = (ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG)
    with ed8.ed8_identity():
        assert (ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG) == (ed8.ED8_TAG, ed8.ED8_P3_OFF_TAG)
    assert (ed7.ED7_TAG, ed7.ED7_P3_OFF_TAG) == before


def test_ed8_identity_restores_after_an_exception() -> None:
    before = ed7.ED7_TAG
    with pytest.raises(RuntimeError), ed8.ed8_identity():
        raise RuntimeError
    assert ed7.ED7_TAG == before


def test_edition_8_tags_are_the_run_v5_tags() -> None:
    import run_v5

    from outrigger_sim.hydraulics.v5_options import extend_start_revision_of_tag

    assert extend_start_revision_of_tag(ed8.ED8_TAG) == 7
    assert extend_start_revision_of_tag(ed8.ED8_P3_OFF_TAG) is None
    assert set(ed8.CJ_LABEL) == set(run_v5.ED8_JUDGED_SETTINGS)


# ------------------------------------------------------------------------------ base pass
def test_base_pass_reads_only_failing_states(monkeypatch) -> None:
    import jp3_j9main_judge as base

    entries: list[dict] = []
    monkeypatch.setattr(base, "own_item_failures", lambda row: list(entries))
    assert ed8.is_base_pass({"row": "R3"}) is True
    entries.append({"item": "J3", "state": "flag"})
    entries.append({"item": "J6", "state": "undetermined"})
    assert ed8.is_base_pass({"row": "R3"}) is True
    entries.append({"item": "J1", "state": "fail"})
    assert ed8.is_base_pass({"row": "R3"}) is False


def test_base_pass_ignores_the_r15_j2_of_v0(monkeypatch) -> None:
    import jp3_j9main_judge as base

    monkeypatch.setattr(base, "own_item_failures",
                        lambda row: [{"item": "J2", "state": "fail"}])
    assert ed8.is_base_pass({"row": "R15"}) is True
    assert ed8.is_base_pass({"row": "R14"}) is False


# ------------------------------------------------------------------------------ census assembly
def test_census_outcome_passes_with_clean_units() -> None:
    outcome = ed8.census_outcome(stages_with(), [])
    assert rules.status_of(outcome["basis"]) == "pass"
    assert outcome["cells"]["stage_status"] == {"C-J": "pass", "C-S": "pass", "C-G": "pass"}


def test_census_c_d_failure_fails_the_c_g_cell() -> None:
    outcome = ed8.census_outcome(stages_with(C_D=[unit("d", "C-D", fail=True, layer="E")]), [])
    assert outcome["cells"]["cells"]["C-G"]["E"]["failures"] == 1
    assert rules.status_of(outcome["basis"]) == "failed"
    assert any("C-G merged failures" in text for text in outcome["basis"]["failures"])


def test_census_stage_basis_is_carried_with_its_stage_name() -> None:
    stages = stages_with()
    stages["C-S"]["basis"]["setting_defects"].append("identity")
    outcome = ed8.census_outcome(stages, [])
    assert outcome["basis"]["setting_defects"] == ["C-S: identity"]
    assert rules.status_of(outcome["basis"]) == "setting_defect"


def test_census_stage_without_opportunity_is_not_judgeable() -> None:
    outcome = ed8.census_outcome(stages_with(C_S=[unit("s", "C-S", base=False, fail=True)]), [])
    assert outcome["cells"]["stage_status"]["C-S"] == "not_judgeable"
    assert rules.status_of(outcome["basis"]) == "not_judgeable"


def test_census_error_unit_makes_its_stage_not_judgeable() -> None:
    error = unit("e", "C-J")
    error["commands_sha256"] = None
    outcome = ed8.census_outcome(stages_with(C_J=[error, unit("j", "C-J")]), [])
    assert outcome["cells"]["stage_status"]["C-J"] == "not_judgeable"
    assert [u["id"] for u in outcome["merge"]["error_units"]] == ["e"]


def test_census_hash_merge_across_stages() -> None:
    stages = stages_with(C_J=[unit("j", "C-J", sha="same")],
                         C_G=[unit("g", "C-G", sha="same", fail=True)])
    outcome = ed8.census_outcome(stages, [])
    merged = [m for m in outcome["merge"]["merged"] if set(m["members"]) == {"j", "g"}]
    assert merged and merged[0]["owner_stage"] == "C-J" and merged[0]["failure"] is True
    assert outcome["cells"]["cells"]["C-J"]["N"]["failures"] == 1


def test_selection_unit_ids_match_the_setting_too() -> None:
    # control-expert decision 3.3 5: the same plain job of another setting is not selected
    units = [unit("a", "C-S", setting="VBNfast"), unit("b", "C-S", setting="VBNslow")]
    units[0]["job"] = dict(units[1]["job"], setting="VBNfast")
    jobs = [dict(units[1]["job"], setting="VBNslow")]
    assert ed8.selection_unit_ids(units, jobs) == ["b"]


def test_selection_cells_in_the_outcome() -> None:
    outcome = ed8.census_outcome(stages_with(), ["C_J0"])
    assert outcome["selection_cells"]["selection_used"]["opportunities"] == 1
    assert outcome["selection_cells"]["other"]["opportunities"] == 3


def test_waiver_lines_record() -> None:
    rows = [{"job": {"case": "R1"}, gate.ED8_RECORD_KEY: {
                "twist_waiver": {"n_waiver_done": 1, "n_waiver_periods": 2}}},
            {"job": {"case": "R2"}, gate.ED8_RECORD_KEY: {
                "twist_waiver": {"n_waiver_done": 0, "n_waiver_periods": 0}}},
            {"job": {"case": "R3"}}]
    assert [line["job"]["case"] for line in ed8.waiver_lines(rows)] == ["R1"]


def test_fault_basis_missing_keys_are_not_judgeable_never_no_fault() -> None:
    basis = {"failures": [], "setting_defects": [], "not_judgeable": []}
    faults = ed8.fault_basis("C-G", [{"fault_reasons": None}, {"fault_reasons": []},
                                     {"fault_reasons": ["fault0"]}], basis)
    assert len(faults) == 1 and basis["failures"] == ["C-G FAULT lines: 1"]
    assert basis["not_judgeable"] == ["C-G: a line without the FAULT keys"]


# ------------------------------------------------------------------------------ inputs
def test_layer_input_errors_are_setting_defects() -> None:
    with pytest.raises(ed8.SettingDefect):
        ed8.layer_of({"case": "NOPE"}, None)
    with pytest.raises(ed8.SettingDefect):  # an E candidate without reapproach_starts
        ed8.layer_of({"case": "R12", "twin": {"event": "RE1bF", "leg": "FL"}}, None)
    assert ed8.layer_of({"case": "R12", "twin": {"event": "RE1bF", "leg": "FL"}},
                        [[0.3, "RR"]]) == "E"


def test_grid_store_missing_file_is_not_judgeable(tmp_path: Path) -> None:
    with pytest.raises(ed8.NotJudgeable):
        ed8.GridStore(tmp_path).document("absent.json")


def test_match_rows_problems() -> None:
    jobs = [{"case": "R1", "setting": "VBN"}, {"case": "R2", "setting": "VBN"}]
    rows = [{"job": jobs[0]}, {"job": jobs[0]}, {"job": {"case": "X", "setting": "VBN"}}]
    matched, problems = ed8.match_rows(jobs, rows)
    assert matched == [None, None] and len(problems) == 3


def test_match_rows_keeps_an_error_line() -> None:
    jobs = [{"case": "R1", "setting": "VBN"}]
    matched, problems = ed8.match_rows(jobs, [{"job": jobs[0], "error": "boom"}])
    assert problems == [] and matched[0]["error"] == "boom"


def test_sealed_lines_checks_sha_and_count(tmp_path: Path, monkeypatch) -> None:
    path = tmp_path / "keys.json"
    path.write_text(json.dumps({"expected_lines": 2, "lines": [{}]}), encoding="utf-8")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    monkeypatch.setitem(ed8.PINNED_SHA256, "census_keys", digest)
    with pytest.raises(ed8.SettingDefect, match="1 lines, 2 expected"):
        ed8.sealed_lines(path, "census_keys")
    monkeypatch.setitem(ed8.PINNED_SHA256, "census_keys", "0" * 64)
    with pytest.raises(gate.SettingDefect):
        ed8.sealed_lines(path, "census_keys")


# ------------------------------------------------------------------------------ G' stage 5 inputs
def v0_line(job: dict, sha: str, starts: list) -> dict:
    return {"job": job, "commands_sha256": sha, "event_output": {"reapproach_starts": starts}}


def r12(offset: float, setting: str = "V0", leg: str = "FL", event: str = "RE1bF") -> dict:
    return {"case": "R12", "eps": 0.0, "offset_s": offset, "setting": setting,
            "twin": {"level": "bottom", "leg": leg, "fs_kN": 0.0, "event": event,
                     "timing": "ref"}}


@pytest.fixture()
def stubbed(monkeypatch):
    """The layer and pair-order logic of ``slot_inputs`` alone (the metric reading and the A/A
    pair verdict stubbed); the real A/A reading is ``test_ed8_t8pp.py`` (no stub)."""
    calls: list[str] = []
    monkeypatch.setattr(ed7, "metric_of",
                        lambda row, folders, label: {"row": "r", "phase": "p", "group": "g"})
    monkeypatch.setattr(ed8, "is_base_pass", lambda metric: True)

    def fake_pair(base_row, candidate_row, folders, *, j7_closed_list=False):
        calls.append(candidate_row["commands_sha256"])
        return {"fail": candidate_row["commands_sha256"] == "fail", "j11_state": "입력 없음"}

    monkeypatch.setattr(ed8, "aa_pair_verdict", fake_pair)
    return calls


def slot_line(n_candidates: int = 3) -> dict:
    return {"source": "a_phase", "slot": "s1", "job": r12(0.0125, "VBN"),
            "v0_pair": {"job": r12(0.0125)},
            "aa_order": [r12(0.025 * (i + 1)) for i in range(n_candidates)]}


def rows_by_of(lines: list[dict]) -> dict:
    import run_v5

    return {run_v5.job_key(line["job"]): line for line in lines}


def test_slot_inputs_recomputes_candidate_layers_and_judges_only_the_decided(stubbed) -> None:
    line = slot_line()
    rows = [v0_line(line["v0_pair"]["job"], "c", [[0.2, "RR"]]),  # E
            v0_line(line["aa_order"][0], "x1", []),                # N: crossed
            v0_line(line["aa_order"][1], "fail", [[0.1, "RR"]]),   # E: the pair
            v0_line(line["aa_order"][2], "x3", [[0.1, "RR"]])]     # E: run beyond, ignored
    slot = ed8.slot_inputs(line, rows_by_of(rows), (), {})
    assert slot["layer"] == "E" and slot["aa_order_length"] == 3
    assert [c["layer"] for c in slot["aa_candidates"]] == ["N", "E", "E"]
    assert stubbed == ["fail"]  # only the decided candidate is judged
    pair = rules.aa_pair_of(slot)
    assert pair["state"] == "pair" and pair["aa_fail"] is True and pair["ignored_after"] == 1


def test_slot_inputs_missing_needed_candidate_is_refused_by_the_rules(stubbed) -> None:
    line = slot_line()
    rows = [v0_line(line["v0_pair"]["job"], "c", [[0.2, "RR"]]),
            v0_line(line["aa_order"][0], "x1", []), v0_line(line["aa_order"][1], "x2", [])]
    slot = ed8.slot_inputs(line, rows_by_of(rows), (), {})
    with pytest.raises(rules.RuleInputError, match="2 A/A candidates provided, 3 needed"):
        rules.aa_pair_of(slot)


def test_slot_inputs_same_hash_stops_and_later_runs_are_not_judged(stubbed) -> None:
    line = slot_line()
    rows = [v0_line(line["v0_pair"]["job"], "c", []),
            v0_line(line["aa_order"][0], "c", []), v0_line(line["aa_order"][1], "fail", [])]
    slot = ed8.slot_inputs(line, rows_by_of(rows), (), {})
    assert stubbed == []
    pair = rules.aa_pair_of(slot)
    assert pair["state"] == "same_hash" and pair["same_layer_after"] is True


def test_slot_inputs_first_alias_and_missing_condition(stubbed) -> None:
    import ed8_key_lists as keys

    line = slot_line(1)
    rows = [v0_line(line["v0_pair"]["job"], "stored", []), v0_line(line["aa_order"][0], "y", [])]
    cluster = keys._cluster_of(line["v0_pair"]["job"]).key
    assert ed8.slot_inputs(line, rows_by_of(rows), (), {cluster: {"stored"}})["first_alias"]
    with pytest.raises(ed8.NotJudgeable):
        ed8.slot_inputs(line, {}, (), {})


# ------------------------------------------------------------------------------ main
def test_main_refuses_an_existing_out(tmp_path: Path) -> None:
    out = tmp_path / "r.json"
    out.write_text("{}", encoding="utf-8")
    assert ed8.main(["cases", "--rows", "x", "--step-done", "y", "--out", str(out)]) == 2
    assert out.read_text(encoding="utf-8") == "{}"


def test_main_rule_input_error_is_a_setting_defect(tmp_path: Path, monkeypatch) -> None:
    def raise_rule(args):
        raise rules.RuleInputError("slot s: 2 A/A candidates provided, 3 needed")

    monkeypatch.setitem(ed8.COMMANDS, "cases", raise_rule)
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "sub" / "r.json"
    code = ed8.main(["cases", "--rows", "x", "--step-done", "y", "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == gate.EXIT_STOP and report["status"] == "setting_defect"
    basis = report["status_basis"]
    assert basis["failures"] == [] and basis["not_judgeable"] == []


def test_main_step_record_missing_is_not_judgeable(tmp_path: Path) -> None:
    rows = tmp_path / "rows.jsonl"
    rows.write_text("", encoding="utf-8")
    out = tmp_path / "r.json"
    code = ed8.main(["cases", "--rows", str(rows), "--step-done", str(tmp_path / "no.done"),
                     "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == gate.EXIT_STOP and report["status"] == "setting_defect"


def test_main_unexpected_exception_is_a_tool_error(tmp_path: Path, monkeypatch) -> None:
    def boom(args):
        raise KeyError("unexpected")

    monkeypatch.setitem(ed8.COMMANDS, "cases", boom)
    out = tmp_path / "r.json"
    assert ed8.main(["cases", "--rows", "x", "--step-done", "y", "--out", str(out)]) == 3
    assert not out.exists()


@pytest.mark.parametrize(("status", "code"), [("frozen", 0), ("stop", 1), ("pass", 0),
                                              ("failed", 1), ("not_judgeable", 2),
                                              ("setting_defect", 2)])
def test_exit_codes_of_statuses(status, code) -> None:
    assert ed8.EXIT_OF_STATUS[status] == code


def producer_v0_line(job: dict, sha: str, starts: list) -> dict:
    """The run_v5 V0 line form (``run_one`` keys; control-expert decision 1.5)."""
    return {"job": job, "commands_sha256": sha, "controller_tag": ed8.V0_CONTROLLER_TAG,
            "hydraulic_options": None, "hydraulics_record": None,
            "head_only_declared": False, "resume_k1": {}, "review_record": {},
            "event_output": {"reapproach_starts": starts}}


def write_stage5_inputs(tmp_path: Path, monkeypatch, n_slots: int = 230,
                        edit=None) -> list[str]:
    """Key file (registered in run_v5's sealed table for the test), grid keys, the three
    stage 5 outputs with their step records; returns the stage5 arguments."""
    import run_v5

    slots = []
    for index in range(n_slots):
        line = slot_line(3)
        line["slot"] = f"s{index:03d}"
        for job in (line["v0_pair"]["job"], line["job"]):
            job["offset_s"] = 0.0125 + index
        for rank, job in enumerate(line["aa_order"]):
            job["offset_s"] = 0.025 * (rank + 1) + index
        slots.append(line)
    keys_path = tmp_path / "heldout_g_ed8.json"
    keys_path.write_text(json.dumps({"expected_lines": len(slots), "lines": slots}),
                         encoding="utf-8")
    keys_sha = hashlib.sha256(keys_path.read_bytes()).hexdigest()
    monkeypatch.setitem(ed8.PINNED_SHA256, "heldout_keys", keys_sha)
    monkeypatch.setattr(run_v5, "ED8_KEY_FILE_SHA256", {keys_path.name: keys_sha})
    grid_keys = tmp_path / "grid.json"
    grid_keys.write_text(json.dumps({"lines": []}), encoding="utf-8")
    monkeypatch.setitem(ed8.PINNED_SHA256, "grid_keys",
                        hashlib.sha256(grid_keys.read_bytes()).hexdigest())
    outputs = {"ed8_heldout_v0": [], "ed8_heldout_aa2": [], "ed8_heldout_aa3": []}
    for index, line in enumerate(slots):
        outputs["ed8_heldout_v0"] += [
            producer_v0_line(line["v0_pair"]["job"], f"c{index}", []),
            producer_v0_line(line["aa_order"][0], f"a{index}", [])]
        outputs["ed8_heldout_aa2"].append(producer_v0_line(line["aa_order"][1], f"b{index}", []))
        outputs["ed8_heldout_aa3"].append(producer_v0_line(line["aa_order"][2], f"d{index}", []))
    if edit is not None:
        edit(outputs)
    arguments = ["stage5", "--keys", str(keys_path), "--grid-keys", str(grid_keys),
                 "--grid-root", str(tmp_path)]
    for name, rows in outputs.items():
        folder = tmp_path / "runs" / f"{name}_a1"
        folder.mkdir(parents=True)
        path = folder / f"{name}.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        done = tmp_path / "runs" / f"{name}.done"
        done.write_text(json.dumps({"exit_code": 0, "commit": gate.RUN_COMMIT,
                                    "folder": str(folder),
                                    "codes": {"identity_end": {"head": gate.RUN_COMMIT,
                                                               "is_clean": True}}}),
                        encoding="utf-8")
        arguments += ["--v0-rows", str(path), "--step-done", str(done)]
    return arguments


def run_stage5(tmp_path: Path, monkeypatch, arguments: list[str]) -> tuple[int, dict]:
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir(exist_ok=True)
    monkeypatch.chdir(elsewhere)
    out = tmp_path / f"ho_{len(list(tmp_path.glob('ho_*.json')))}.json"
    code = ed8.main([*arguments, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_stage5_main_end_to_end_with_the_real_identity(tmp_path: Path, monkeypatch,
                                                       stubbed) -> None:
    """Producer-shaped files (key file, three run_v5 V0 outputs, step records, grid files)
    with the CWD elsewhere; the identity is the real one (audit B-3), only the 436.8 metric
    reading and the A/A item judgement are stubs."""
    code, report = run_stage5(tmp_path, monkeypatch,
                              write_stage5_inputs(tmp_path, monkeypatch))
    assert code == 0 and report["status"] == "frozen" and report["merged"] is True
    assert report["identity_defects"] == []
    assert report["layers"]["N"]["n"] == 230 and report["layers"]["N"]["n_aa"] == 230
    assert report["mde80_definition"] == rules.MDE80_DEFINITION
    assert report["aa_summary"]["N"]["pairs"] == 230
    assert report["run_commit"] == gate.RUN_COMMIT
    assert len(report["inputs"]["v0_rows"]) == 3


def test_stage5_identity_problem_is_a_setting_defect_and_k_is_not_frozen(
        tmp_path: Path, monkeypatch, stubbed) -> None:
    def tag_one(outputs):
        outputs["ed8_heldout_aa2"][5]["controller_tag"] = ed8.ED8_P3_OFF_TAG

    code, report = run_stage5(tmp_path, monkeypatch,
                              write_stage5_inputs(tmp_path, monkeypatch, edit=tag_one))
    assert code == 2 and report["status"] == "setting_defect"
    assert "layers" not in report and len(report["identity_defects"]) == 1
    assert stubbed == []  # no A/A pair was judged


@pytest.mark.parametrize("case", ["missing", "repeated", "extra"])
def test_stage5_incomplete_outputs_are_not_judgeable(tmp_path: Path, monkeypatch, stubbed,
                                                     case) -> None:
    def change(outputs):
        rows = outputs["ed8_heldout_aa3"]
        if case == "missing":
            rows.pop()
        elif case == "repeated":
            rows.append(dict(rows[0]))
        else:
            rows.append(producer_v0_line(r12(99.0), "x", []))

    code, report = run_stage5(tmp_path, monkeypatch,
                              write_stage5_inputs(tmp_path, monkeypatch, edit=change))
    assert code == 2 and report["status"] == "not_judgeable"
    assert report["status_basis"]["setting_defects"] == [] and "layers" not in report


def test_stage5_two_files_are_not_judgeable(tmp_path: Path, monkeypatch, stubbed) -> None:
    arguments = write_stage5_inputs(tmp_path, monkeypatch)
    cut = arguments.index("--v0-rows", arguments.index("--v0-rows") + 1)
    arguments = arguments[:cut] + arguments[cut + 4:]  # drop the aa2 file and its record
    code, report = run_stage5(tmp_path, monkeypatch, arguments)
    assert code == 2 and report["status"] == "not_judgeable"


def test_stage5_identity_and_completeness_together_is_a_setting_defect(
        tmp_path: Path, monkeypatch, stubbed) -> None:
    def both(outputs):
        outputs["ed8_heldout_aa3"].pop()
        outputs["ed8_heldout_v0"][0]["ed8_settings"] = {}

    code, report = run_stage5(tmp_path, monkeypatch,
                              write_stage5_inputs(tmp_path, monkeypatch, edit=both))
    assert code == 2 and report["status"] == "setting_defect"
    assert report["status_basis"]["not_judgeable"]


# ------------------------------------------------------------------------------ 12a / 12b
def test_tjr_edition_8_names_and_restore() -> None:
    import jp3_tjr_judge_ed7 as tjr7

    before = (tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT, ed7.ED7_TAG)
    with tjr8.edition_8():
        assert (tjr7.ED7_BUNDLE, tjr7.ED7_BASE) == ("VBN", "VBN0")
        assert ed7.RUN_COMMIT == gate.RUN_COMMIT and ed7.ED7_TAG == ed8.ED8_TAG
    assert (tjr7.ED7_BUNDLE, tjr7.ED7_BASE, ed7.RUN_COMMIT, ed7.ED7_TAG) == before


def test_tjr_edition_8_parser_accepts_the_vbn_bundle() -> None:
    import jp3_tjr_judge as tjr
    import jp3_tjr_judge_ed7 as tjr7

    with tjr8.edition_8(), tjr7.edition_7():
        parser = tjr._parser()
        found = {}
        for action in parser._subparsers._group_actions:  # noqa: SLF001
            for name, command in action.choices.items():
                for option in command._actions:  # noqa: SLF001
                    if option.dest in ("bundle", "setting") and option.choices:
                        found[(name, option.dest)] = set(option.choices)
    for key, choices in found.items():
        assert {"VBN"} <= choices or key[1] == "setting" and "VBN" in choices, key
    assert found, "no bundle / setting choices found"


def test_tjr_step_records_need_the_run_commit_c8(tmp_path: Path) -> None:
    folder = tmp_path / "dg3_a1"
    folder.mkdir()
    done = tmp_path / "dg3.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": "0" * 40, "folder": str(folder),
                                "codes": {"identity_end": {"head": "0" * 40,
                                                           "is_clean": True}}}),
                    encoding="utf-8")
    out = tmp_path / "r.json"
    code = tjr8.main(["t12", "--bundle", "VBN", "--new", str(folder / "dg3_VBN.json"),
                      "--step-done", str(done), "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code != 0 and report["status"] == "setting_defect"


def test_12b_edition_8_names_and_restore() -> None:
    import jp3_12b_judge_ed7 as judge7

    before = (dict(judge7.SETTING_OF_ARM), ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256)
    with judge12b.edition_8():
        assert judge7.SETTING_OF_ARM == {"vbk0": "VBKN0", "vbk": "VBKN"}
        assert judge7.L1_SETTING_OF_ARM == {"vbk0": "VBN0", "vbk": "VBN"}
        assert ed7.RUN_COMMIT == gate.RUN_COMMIT
        assert ed7.SPEC_V7_SHA256 == gate.SPEC_V8_SHA256
    assert (judge7.SETTING_OF_ARM, ed7.RUN_COMMIT, ed7.SPEC_V7_SHA256) == before


FOUR_PLAN = {"faults": {f"cand=current#L2|s{40 + i % 2}|c{i}|x": {} for i in range(1, 5)}}
"""Four plan cases with the r79 key prefix (audit F-1 form)."""


def four_case_inputs(monkeypatch, tmp_path: Path):
    """A 167-case frame (the four cases and 163 others) and VBKN0 b1 / b2 lines with prefixed
    keys; the line category is read from the row (``classify_line`` stub)."""
    import jp3_12b_judge as judge

    monkeypatch.setattr(judge, "classify_line", lambda line: line.row["cat"])
    cells = {"c1": "tau_C", "c2": "tau_R", "o1": "tau_C", "o2": "tau_R"}
    cases = [f"L2|c{i}|x" for i in range(1, 5)] + [f"L2|o{i}|x" for i in range(1, 164)]
    selection = {"cell_table": [{"case": case, "phase": cells.get(case.split("|")[1], "tau_C")}
                                for case in cases]}
    plan = {"b1": {"c1": ("opportunity", 10.0), "c2": ("vbk0_ready_unreached", None),
                   "o1": ("opportunity", 10.0), "o2": ("no_trigger", None)},
            "b2": {"c1": ("opportunity", 50.0), "c2": ("opportunity", 5.0),
                   "o1": ("opportunity", 12.0), "o2": ("opportunity", 3.0)}}
    blocks = {}
    for block, lines in plan.items():
        seed = 50 if block == "b1" else 51
        blocks[block] = {}
        for name, (category, ready) in lines.items():
            key = f"L2|s{seed}|{name}|x"
            row = {"key": f"cand=current#{key}", "cat": category, "base": {"t_ready_s": ready}}
            blocks[block][key] = judge.Line(key, row, tmp_path / f"{block}_{name}.npz")
    return selection, blocks


def decided(inputs: dict, used=("b1", "b2")) -> dict:
    return {"status": "decided", "blocks_used": list(used),
            "p_pred": {**inputs, "k_allow": 7, "p_n23_gt_k": 0.05}}


def test_12b_plan_cases_use_case_of_with_the_prefix() -> None:
    # audit F-1: the prefix and the seed token come off (jp3_12b_judge.case_of)
    assert judge12b.plan_cases(FOUR_PLAN) == ["L2|c1|x", "L2|c2|x", "L2|c3|x", "L2|c4|x"]


def test_12b_four_case_record_p_pred_inputs_by_hand(tmp_path: Path, monkeypatch) -> None:
    selection, blocks = four_case_inputs(monkeypatch, tmp_path)
    stats = __import__("jp3_12b_ppred").input_statistics(selection, blocks)
    decision = decided(judge12b.p_pred_inputs(stats, None))
    record = judge12b.four_case_record(judge12b.plan_cases(FOUR_PLAN), selection, blocks,
                                       decision)
    every, minus = record["p_pred_inputs"]["all"], record["p_pred_inputs"]["without_four"]
    assert (every["K_c"], every["N_c"]) == ({"tau_C": 0, "tau_R": 1}, {"tau_C": 4, "tau_R": 3})
    assert (every["a30"], every["n_both"], every["replay_lines"]) == (1, 2, 6)
    assert every["left_out_lines"] == {"no_trigger": 1, "pre_trigger_fallback": 0}
    assert (minus["K_c"], minus["N_c"]) == ({"tau_C": 0, "tau_R": 0}, {"tau_C": 2, "tau_R": 1})
    assert (minus["a30"], minus["n_both"], minus["replay_lines"]) == (0, 1, 3)
    assert record["p_pred_inputs"]["b4"] == "not used"
    assert record["frame"] == {"n_cases": 167, "cases_in_frame": judge12b.plan_cases(FOUR_PLAN),
                               "cases_not_in_frame": []}
    assert record["n_cases_without_four"] == 163 and record["all_equals_decision"] is True
    assert record["p_pred_inputs"]["four"]["L2|c2|x"] == {"cell": "tau_R", "k": 1, "n": 2}
    assert [line["case"] for line in record["four_case_vbkn0_lines"]] == [
        "L2|c1|x", "L2|c2|x", "L2|c1|x", "L2|c2|x"]
    assert len(record["record_failures"]) == 4  # no T4h: signature failure (3), a record
    assert '"k_allow"' not in json.dumps(record)  # no k_allow key (the rule text names it)


def test_12b_four_case_all_other_than_the_decision_is_a_setting_defect(
        tmp_path: Path, monkeypatch) -> None:
    selection, blocks = four_case_inputs(monkeypatch, tmp_path)
    stats = __import__("jp3_12b_ppred").input_statistics(selection, blocks)
    inputs = judge12b.p_pred_inputs(stats, None)
    inputs["a30"] += 1
    with pytest.raises(gate.SettingDefect, match="other than the decision"):
        judge12b.four_case_record(judge12b.plan_cases(FOUR_PLAN), selection, blocks,
                                  decided(inputs))


def test_12b_four_case_outside_the_frame_is_a_setting_defect(tmp_path: Path,
                                                            monkeypatch) -> None:
    selection, blocks = four_case_inputs(monkeypatch, tmp_path)
    selection["cell_table"][3]["case"] = "L2|other|x"
    with pytest.raises(gate.SettingDefect, match="outside the 12b frame"):
        judge12b.four_case_record(judge12b.plan_cases(FOUR_PLAN), selection, blocks,
                                  decided({}))
    with pytest.raises(gate.SettingDefect, match="distinct P8-14 cases"):
        judge12b.four_case_record(["L2|c1|x"], selection, blocks, decided({}))


def test_12b_four_case_with_b4(tmp_path: Path, monkeypatch) -> None:
    import jp3_12b_judge as judge
    import jp3_12b_ppred as ppred

    selection, blocks = four_case_inputs(monkeypatch, tmp_path)
    blocks["b4"] = {}
    for name, category in (("c3", "opportunity"), ("o3", "vbk0_ready_unreached")):
        key = f"L2|s53|{name}|x"
        blocks["b4"][key] = judge.Line(key, {"key": key, "cat": category,
                                             "base": {"t_ready_s": 1.0}}, tmp_path / "x.npz")
    stats = ppred.input_statistics(selection, blocks)
    decision = decided(judge12b.p_pred_inputs(stats, ppred.b4_input(blocks["b4"])),
                       ("b1", "b2", "b4"))
    record = judge12b.four_case_record(judge12b.plan_cases(FOUR_PLAN), selection, blocks,
                                       decision)
    assert record["p_pred_inputs"]["all"]["b4"]["opportunities"] == 1
    assert record["p_pred_inputs"]["without_four"]["b4"]["opportunities"] == 0
    assert record["p_pred_inputs"]["without_four"]["b4"]["K_TRw"] == 1


def test_12b_four_case_refuses_another_plan_and_outside_files(tmp_path: Path,
                                                             monkeypatch) -> None:
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"faults": {}}), encoding="utf-8")
    common = ["four-case", "--selection", str(plan), "--selection-sha256", "0" * 64,
              "--decision", str(plan), "--vbk0", f"b1={plan}", "--vbk0-t4h", f"b1={tmp_path}",
              "--step-done", str(tmp_path / "x.done")]
    out = tmp_path / "r.json"
    code = judge12b.main([*common, "--p814-plan", str(plan), "--out", str(out)])
    assert code == gate.EXIT_STOP
    assert json.loads(out.read_text(encoding="utf-8"))["status"] == "setting_defect"
    monkeypatch.setattr(judge12b, "P814_PLAN_SHA256",
                        hashlib.sha256(plan.read_bytes()).hexdigest())
    common[common.index("--selection-sha256") + 1] = hashlib.sha256(
        plan.read_bytes()).hexdigest()
    out2 = tmp_path / "r2.json"
    code = judge12b.main([*common, "--p814-plan", str(plan), "--out", str(out2)])
    report = json.loads(out2.read_text(encoding="utf-8"))
    assert code == gate.EXIT_STOP and report["status"] == "setting_defect"
    assert "step" in report["reason"] and "decision" in report["reason"]


# ------------------------------------------------------------------------------ stage assembly
@pytest.fixture()
def readings(monkeypatch):
    """The 436.8 / edition 7 readings replaced: every metric is (row = job case, phase =
    offset), no item fails unless a test marks the row in ``failing``."""
    import jp3_ed6_judge as ed6
    import jp3_j9main_judge as base

    failing: set[tuple[str, str]] = set()

    def metric_of(row, folders, label):
        return {"setting": label, "row": row["job"]["case"],
                "phase": f"o{row['job']['offset_s']:g}", "group": "g"}

    def full_items(rows_by, settings, reference):
        out = {}
        for setting in settings:
            items = [{"row": m["row"], "phase": m["phase"], "item": "J6", "kind": "fail",
                      "detail": "x"} for m in rows_by.get(setting, [])
                     if (m["row"], m["phase"]) in failing]
            out[setting] = {"runs": len(rows_by.get(setting, [])), "no_reference": [],
                            "items": items}
        return out

    monkeypatch.setattr(ed7, "metric_of", metric_of)
    monkeypatch.setattr(base, "_full_items", full_items)
    monkeypatch.setattr(ed7, "replace_j7", lambda table, rows_by, reference: None)
    monkeypatch.setattr(ed6, "apply_reading_1", lambda table, rows_by, reference: [])
    monkeypatch.setattr(ed6, "s8_items", lambda rows_by, settings: {
        "failures": [], "stops": [], "not_judgeable": []})
    monkeypatch.setattr(base, "r15_worsening", lambda rows_by: {
        "state": "no R15 pair", "failures": []})
    monkeypatch.setattr(ed7, "_j9main_items", lambda a, b, c: {
        "L-a": [], "L-b": [], "L-c": [], "L-e": [], "not_judgeable_items": []})
    monkeypatch.setattr(ed8, "jp3_of", lambda rows, folders: {
        "basis": {"failures": [], "setting_defects": [], "not_judgeable": []}})
    monkeypatch.setattr(ed8, "is_base_pass", lambda metric: True)
    return failing


def cj_pair(case: str, setting: str, sha: str) -> tuple[dict, dict]:
    job = {"case": case, "eps": 0.0, "offset_s": 0.05, "setting": setting}
    return ({"stage": "C-J", "job": job}, {"job": job, "commands_sha256": sha})


def test_cj_stage_units_layers_and_failures(readings) -> None:
    import ed8_key_lists as keys

    pairs = [cj_pair("R3", "VBN", "a"), cj_pair("R3", "LSN1", "b"), cj_pair("R4", "VBN", "c")]
    v0 = {keys.plain_job_key(line["job"]): {"job": {**line["job"], "setting": "V0"},
                                            "event_output": {"reapproach_starts": []}}
          for line, _ in pairs}
    readings.add(("R4", "o0.05"))
    stage = ed8.cj_stage(pairs, v0, ())
    assert [unit["id"] for unit in stage["units"]] == ["C-J VBN R3 o0.05", "C-J VBN R4 o0.05"]
    assert [unit["treatment_fail"] for unit in stage["units"]] == [False, True]
    assert {unit["layer"] for unit in stage["units"]} == {"N"}
    assert stage["basis"] == {"failures": [], "setting_defects": [], "not_judgeable": []}


def test_cj_stage_without_v0_line_is_not_judgeable(readings) -> None:
    stage = ed8.cj_stage([cj_pair("R3", "VBN", "a")], {}, ())
    assert stage["basis"]["not_judgeable"]


def test_cg_stage_units_from_the_v0_grid_comparison(readings, monkeypatch) -> None:
    values = iter([{"v0_verdict": "fail", "v0_opportunity": True, "fault_reasons": []},
                   {"v0_verdict": "pass", "v0_opportunity": False, "fault_reasons": None}])
    monkeypatch.setattr(ed8, "grid_line_values", lambda line, row, root: next(values))
    monkeypatch.setattr(ed8.GridStore, "starts", lambda self, pair: [])
    pairs = [({"stage": "C-G", "job": r12(0.05, "VBN"), "v0_pair": {}},
              {"job": r12(0.05, "VBN"), "commands_sha256": "g1"}),
             ({"stage": "C-G", "job": r12(0.075, "VBN"), "v0_pair": {}},
              {"job": r12(0.075, "VBN"), "commands_sha256": "g2"})]
    stage = ed8.cg_stage(pairs, (), ed8.GridStore(Path(".")))
    assert [(u["base_pass"], u["treatment_fail"]) for u in stage["units"]] == [
        (True, True), (False, False)]
    assert stage["basis"]["not_judgeable"] == ["C-G: a line without the FAULT keys"]


def test_cd_stage_jp3a_breach_and_vbn_units(readings, monkeypatch) -> None:
    lines = {"a.npz": {"v0_verdict": "pass", "v0_opportunity": True, "fault_reasons": [],
                       "condition_breach_reads": 0, "line_jp3a_breach_reads": 1},
             "b.npz": {"v0_verdict": "pass", "v0_opportunity": True, "fault_reasons": [],
                       "condition_breach_reads": None, "line_jp3a_breach_reads": 0}}
    monkeypatch.setattr(ed7, "d_lines_of", lambda rows, folders, keys, root: lines)
    monkeypatch.setattr(ed8.GridStore, "starts", lambda self, pair: [])
    pairs = [({"stage": "C-D", "job": r12(0.05, "VBN"), "v0_pair": {}},
              {"job": r12(0.05, "VBN"), "commands_sha256": "d1", "t4h_file": "a.npz"}),
             ({"stage": "C-D", "job": r12(0.05, "VBNslow"), "v0_pair": {}},
              {"job": r12(0.05, "VBNslow"), "commands_sha256": "d2", "t4h_file": "b.npz"})]
    stage = ed8.cd_stage(pairs, (), {}, ed8.GridStore(Path(".")))
    assert stage["basis"]["failures"] == ["C-D J-P3a breach"]
    assert stage["basis"]["not_judgeable"] == ["C-D: a line without J-P3a reads"]
    assert [unit["setting"] for unit in stage["units"]] == ["VBN"]


def test_cs_stage_judged_units_and_record_settings(readings, monkeypatch) -> None:
    import ed8_key_lists as keys

    monkeypatch.setattr(ed7, "unit_table", lambda own, v0, settings: {
        "table": {m["setting"]: {"no_reference": []} for m in own}, "j7_exempt": []})
    monkeypatch.setattr(ed7, "unit_verdicts", lambda own, judged: {
        (m["setting"], m["row"], m["phase"]): {
            "verdict": "fail" if m["setting"] == "VBNslow" else "pass",
            "failed_items": [], "not_judgeable_items": []} for m in own})
    pairs = []
    for setting, role in (("VBNslow", "judged_vs_V0"), ("VBNb16", "record")):
        job = {"case": "R3", "eps": 0.0, "offset_s": 0.05, "setting": setting}
        v0_job = {**job, "setting": "V0"}
        pairs.append(({"stage": "C-S", "job": job, "role": role, "v0_pair": {"job": v0_job}},
                      {"job": job, "commands_sha256": setting}))
    v0 = {keys.plain_job_key(pairs[0][0]["v0_pair"]["job"]): {
        "job": pairs[0][0]["v0_pair"]["job"], "event_output": {"reapproach_starts": []}}}
    stage = ed8.cs_stage(pairs, v0, ())
    assert [(u["setting"], u["treatment_fail"]) for u in stage["units"]] == [("VBNslow", True)]
    assert stage["record_settings"] == [{"setting": "VBNb16", "row": "R3", "phase": "o0.05",
                                         "verdict": "pass"}]
