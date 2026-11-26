"""436.9 edition 8 T8' (``audit_prerun/verif_c8_t8.md`` B-2, B-3, M-1, M-2; control-expert
decision 2026-11-26 1.4 / 1.5 (A-3, A-5), 3.3 / 3.4, 4.2 (R-2, A-4)): synthetic inputs only,
except the selection-key regeneration (P8-10 style), which reads the three probe raw files and
the sealed census keys of the records checkout (``OUTRIGGER_RECORDS_ROOT``; job keys only)."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (COUPLED_DIR, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_gate_judge as gate  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import jp3_ed8_rules as rules  # noqa: E402

RECORDS_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", str(ROOT)))
SELECTION_FILE = (RECORDS_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "ed8_design"
                  / "keys_selection_ed8" / "selection_keys_ed8.json")


# ------------------------------------------------------------------------------ B-2
def cand(layer: str = "N") -> dict:
    return {"layer": layer, "hash_equal": False, "aa_fail": False}


def slots(n_n: int, n_e: int, aliases: int) -> list[dict]:
    out = []
    for i in range(n_n + n_e + aliases):
        layer = "E" if n_n <= i < n_n + n_e else "N"
        out.append({"slot": f"s{i}", "first_alias": i >= n_n + n_e, "layer": layer,
                    "base_pass": True, "aa_candidates": [cand(layer)], "aa_order_length": 1})
    return out


def units(selection_slots: list[dict], failing_aliases: bool = True) -> list[dict]:
    return [{"id": slot["slot"], "slot": slot["slot"], "commands_sha256": f"h{slot['slot']}",
             "base_pass": True, "treatment_fail": failing_aliases and slot["first_alias"]}
            for slot in selection_slots]


@pytest.mark.parametrize(("n_e", "merged"), [(0, True), (20, False)])
def test_b2_first_aliases_are_left_out_at_stage_8(n_e, merged) -> None:
    stage5_slots = slots(250, n_e, 5)
    selection = rules.stage5_selection(stage5_slots)
    assert selection["status"] == "frozen" and selection["merged"] is merged
    assert len(selection["first_aliases"]) == 5
    report = rules.heldout_judgement(units(stage5_slots), selection, [])
    assert report["status"] == "pass"  # the five failing aliases are not counted
    assert sorted(report["first_aliases_left_out"]) == [f"s{250 + n_e + i}" for i in range(5)]
    assert report["layers"]["N"]["n"] == 250
    assert report["layers"]["N"]["k"] == rules.jeffreys_predictive_k(
        250, 0, selection["layers"]["N"]["n_aa"])


def test_b2_selection_without_first_aliases_is_an_input_error() -> None:
    selection = rules.stage5_selection(slots(250, 0, 0))
    del selection["first_aliases"]
    with pytest.raises(rules.RuleInputError):
        rules.heldout_judgement([], selection, [])


# ------------------------------------------------------------------------------ B-3, A-3, A-5
def v0_line(**changes) -> dict:
    line = {"job": {"case": "R12", "offset_s": 0.0125, "setting": "V0"},
            "commands_sha256": "c" * 64, "controller_tag": ed8.V0_CONTROLLER_TAG,
            "hydraulic_options": None, "hydraulics_record": None, "head_only_declared": False,
            "resume_k1": {}, "review_record": {}}
    line.update(changes)
    return line


def test_b3_producer_form_v0_line_has_no_identity_problem() -> None:
    assert ed8.v0_identity_problems(v0_line()) == []
    assert ed8.identity_defects([v0_line()]) == []
    line = v0_line()
    del line["hydraulic_options"]  # an absent key is allowed
    assert ed8.v0_identity_problems(line) == []


@pytest.mark.parametrize("changes", [
    {"controller_tag": "final_C4G2_LAS_K1_LSB_ED8"}, {"controller_tag": None},
    {"hydraulic_options": {"p1_patch": True}},
    {"hydraulics_record": {"extend_bound_check": {"rule_revision": 7}}},
    {"head_only_declared": True},
    *({name: {"x": 1}} for name in ed8.V0_ABSENT_KEYS)])
def test_b3_each_v0_mismatch_is_an_identity_problem(changes) -> None:
    assert ed8.v0_identity_problems(v0_line(**changes))
    assert len(ed8.identity_defects([v0_line(**changes)])) == 1


def test_b3_v0_tag_missing_and_setting_other_than_v0() -> None:
    line = v0_line()
    del line["controller_tag"]
    assert ed8.v0_identity_problems(line)
    other = v0_line(job={"case": "R12", "setting": "VBN"})
    assert any("not V0" in problem for problem in ed8.v0_identity_problems(other))


def test_b3_constants_are_the_producer_values() -> None:
    import run_v5
    import verdict_runs

    from outrigger_sim.control.c2 import C2Config
    from outrigger_sim.hydraulics.v5_options import controller_tag

    config = C2Config().with_10hz_d1()
    assert controller_tag(None, config) == ed8.V0_CONTROLLER_TAG
    assert run_v5.options_of("V0")[1] is None
    assert verdict_runs.plant_options_record(None, config=config) == {
        "controller_tag": ed8.V0_CONTROLLER_TAG}


def test_a5_identity_that_raises_is_that_line_problem() -> None:
    found = ed8.identity_defects([{"job": {"setting": "NOT_A_SETTING"}}])
    assert len(found) == 1 and found[0]["problems"][0].startswith("identity not computable")


# ------------------------------------------------------------------------------ R-2, A-4
def test_r2_ed8_settings_meta_of_the_vbn_config_is_the_expected() -> None:
    import run_v5
    import verdict_runs

    from outrigger_sim.control.c2 import C2Config

    config = C2Config().with_10hz_d1().with_ed8(dict(run_v5.ED8_CONTROLLER_CHANGES))
    meta = json.loads(json.dumps(verdict_runs.ed8_settings_meta(config)))
    assert ed8._matches(meta, ed8.ED8_SETTINGS_EXPECTED)


def expected_vbn() -> dict:
    return ed7.setting_identity("VBN")


@pytest.mark.parametrize("change", [
    lambda s: s["r8"].__setitem__("stiffness_warning_range", [0.8, 2.3]),
    lambda s: s["r8"]["lifted_reapproach"].__setitem__("short_run_s", None),
    lambda s: s["twist_completion_relax"].__setitem__("locked_drift_waiver", False),
    lambda s: s["probe_k1_scale_settings"].__setitem__("scale_mid_min_piston_travel_m", 5e-4),
    lambda s: s.pop("twist_completion_relax")])
def test_r2_run_v5_line_ed8_settings_mismatch(change) -> None:
    settings = json.loads(json.dumps(ed8.ED8_SETTINGS_EXPECTED))
    change(settings)
    assert ed8.ed8_settings_problems({"ed8_settings": settings}, expected_vbn(),
                                     whole_options=True)
    assert ed8.ed8_settings_problems({"ed8_settings": ed8.ED8_SETTINGS_EXPECTED},
                                     expected_vbn(), whole_options=True) == []
    assert ed8.ed8_settings_problems({}, expected_vbn(), whole_options=True) == [
        "ed8_settings missing (spec 3.6)"]


def test_r2_float_tolerance_and_types() -> None:
    settings = json.loads(json.dumps(ed8.ED8_SETTINGS_EXPECTED))
    settings["twist_completion_relax"]["waiver_max_rise_N"] = 2500.0 * (1 + 1e-14)
    assert ed8._matches(settings, ed8.ED8_SETTINGS_EXPECTED)
    settings["twist_completion_relax"]["locked_drift_waiver"] = 1
    assert not ed8._matches(settings, ed8.ED8_SETTINGS_EXPECTED)


def test_a4_r79_switches_from_the_t4h_meta() -> None:
    expected = expected_vbn()
    switches = expected["hydraulic_options"]["ed8_settings"]
    with ed8.ed8_identity():
        view = ed7.r79_identity_view({"hydraulic_options": {"p1_patch": True}},
                                     {"hydraulic_options": {"ed8_settings": switches}})
    assert view["hydraulic_options"]["ed8_settings"] == switches
    assert ed8.ed8_settings_problems(view, expected, whole_options=False) == []
    wrong = {**view, "hydraulic_options": {"ed8_settings": {**switches, "short_run_s": None}}}
    assert ed8.ed8_settings_problems(wrong, expected, whole_options=False)
    assert ed8.ed8_settings_problems({"hydraulic_options": {}}, expected, whole_options=False)


def test_a4_the_ed7_functions_are_restored() -> None:
    before = (ed7.ed7_identity_problems, ed7.r79_identity_view)
    with ed8.ed8_identity():
        assert ed7.ed7_identity_problems is not before[0]
    assert (ed7.ed7_identity_problems, ed7.r79_identity_view) == before


# ------------------------------------------------------------------------------ M-2
@pytest.mark.parametrize(("error", "status"), [(ed7.SettingDefect, "setting_defect"),
                                               (ed7.NotJudgeable, "not_judgeable")])
def test_m2_edition_7_exceptions_become_statuses(tmp_path: Path, monkeypatch, error,
                                                 status) -> None:
    def raise_it(args):
        raise error("edition 7 reading")

    monkeypatch.setitem(ed8.COMMANDS, "cases", raise_it)
    out = tmp_path / "r.json"
    assert ed8.main(["cases", "--rows", "x", "--step-done", "y", "--out", str(out)]) == 2
    assert json.loads(out.read_text(encoding="utf-8"))["status"] == status


# ------------------------------------------------------------------------------ M-1
def test_m1_pinned_selection_sha_is_the_generated_file() -> None:
    if not SELECTION_FILE.is_file():
        pytest.skip(f"no selection key file under {RECORDS_ROOT} (OUTRIGGER_RECORDS_ROOT)")
    assert gate.file_sha256(SELECTION_FILE) == ed8.PINNED_SHA256["selection_keys"]


def test_m1_selection_keys_regenerate_to_the_pinned_bytes() -> None:
    """Critical (control-expert 3.4): the generator on the pinned sources gives the pinned
    file; a skip here leaves the census record without its basis."""
    import ed8_selection_keys as generator

    if not all((RECORDS_ROOT / path).is_file() for path, _ in
               (*generator.SOURCES.values(), generator.CENSUS_KEYS)):
        pytest.skip(f"selection key sources not under {RECORDS_ROOT} (OUTRIGGER_RECORDS_ROOT)")
    data = generator.document_bytes(generator.selection_document(RECORDS_ROOT))
    assert hashlib.sha256(data).hexdigest() == ed8.PINNED_SHA256["selection_keys"]
    document = json.loads(data)
    assert document["expected"] == generator.EXPECTED
    assert len(document["jobs"]) == 23


def test_m1_generator_refuses_an_unknown_plant_and_skips_r79(tmp_path: Path) -> None:
    import ed8_selection_keys as generator

    with pytest.raises(generator.InputError):
        generator.census_job({"case": "R1", "setting": "P814-B-VBMfast"})
    job, arm = generator.census_job({"case": "R1", "setting": "P814-B-LSM4", "mask": "0xF",
                                     "t4h_dir": "x"})
    assert job == {"case": "R1", "setting": "LSN4"} and arm == "P814-B"
    raw = tmp_path / "raw.jsonl"
    raw.write_text(json.dumps({"key": "cand=current#L2|s40|x"}) + "\n"
                   + json.dumps({"job": {"case": "R1"}}) + "\n", encoding="utf-8")
    assert list(generator.raw_jobs(raw)) == [None, {"case": "R1"}]


def test_m1_generator_refuses_an_existing_file(tmp_path: Path) -> None:
    import ed8_selection_keys as generator

    out = tmp_path / "selection_keys_ed8.json"
    generator.write_new(out, b"{}\n")
    with pytest.raises(generator.InputError):
        generator.write_new(out, b"{}\n")
    assert (tmp_path / "SHA256SUMS").read_text(encoding="utf-8").endswith(
        " *selection_keys_ed8.json\n")


def census_unit(uid: str, stage: str, setting: str, case: str) -> dict:
    return {"id": uid, "stage": stage, "setting": setting,
            "job": {"case": case, "eps": 0.0, "setting": setting}}


def test_m1_selection_units_checked_counts() -> None:
    units_list = [census_unit("a", "C-J", "VBN", "R2"), census_unit("b", "C-S", "VBNslow", "R2"),
                  census_unit("c", "C-S", "VBNfast", "R2")]
    document = {"jobs": [{"case": "R2", "eps": 0.0, "setting": "VBN"},
                         {"case": "R2", "eps": 0.0, "setting": "VBNslow"}],
                "expected": {"unit_matches": 2,
                             "by_stage": {"C-J": 1, "C-S": 1, "C-D": 0, "C-G": 0}}}
    assert ed8.selection_units_checked(units_list, document) == ["a", "b"]
    document["expected"]["unit_matches"] = 3
    with pytest.raises(ed8.SettingDefect, match="expected"):
        ed8.selection_units_checked(units_list, document)
    with pytest.raises(ed8.SettingDefect, match="0 census units"):
        ed8.selection_units_checked(units_list, {"jobs": [], "expected": {}})
