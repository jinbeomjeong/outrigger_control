"""Synthetic tests of the edition 8 judge rules (``jp3_ed8_rules.py``; spec v8 5.2, 6.2 .. 6.4,
7.3 .. 7.6, 10). No stored result line is read: every input is made here."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED_DIR) not in sys.path:
    sys.path.insert(0, str(COUPLED_DIR))

import jp3_ed8_rules as rules  # noqa: E402


def unit(uid: str, stage: str = "C-J", *, setting: str = "VBN", row: str = "R1",
         phase: str = "o0.05", sha: str | None = None, base_pass: bool = True,
         fail: bool = False, layer: str = "N") -> dict:
    return {"id": uid, "stage": stage, "setting": setting, "row": row, "phase": phase,
            "commands_sha256": sha if sha is not None else f"h-{uid}", "base_pass": base_pass,
            "treatment_fail": fail, "layer": layer}


# ------------------------------------------------------------------------------ status
@pytest.mark.parametrize(("basis", "expected"), [
    ({"failures": ["x"], "setting_defects": ["y"], "not_judgeable": ["z"]}, "failed"),
    ({"failures": [], "setting_defects": ["y"], "not_judgeable": ["z"]}, "setting_defect"),
    ({"failures": [], "setting_defects": [], "not_judgeable": ["z"]}, "not_judgeable"),
    ({"failures": [], "setting_defects": [], "not_judgeable": []}, "pass"),
])
def test_status_order(basis, expected) -> None:
    assert rules.status_of(basis) == expected


def test_status_needs_every_list() -> None:
    with pytest.raises(rules.RuleInputError):
        rules.status_of({"failures": [], "setting_defects": []})


# ------------------------------------------------------------------------------ merging
def test_hash_merge_across_stages_and_owner_is_the_first_stage() -> None:
    merge = rules.merge_units([unit("g", "C-G", sha="same"), unit("j", "C-J", sha="same"),
                               unit("s", "C-S", setting="VBNslow", sha="other")])
    by_members = {tuple(sorted(m["members"])): m for m in merge["merged"]}
    joined = by_members[("g", "j")]
    assert joined["owner_stage"] == "C-J" and joined["merged_by"] == ["hash"]
    assert by_members[("s",)]["merged_by"] == []
    assert merge["error_units"] == [] and merge["not_judgeable_stages"] == []


def test_eps_merge_whatever_the_hash_and_only_eps_0_and_0_001() -> None:
    merge = rules.merge_units([unit("a", phase="e0"), unit("b", phase="e0.001"),
                               unit("c", phase="e0.002"), unit("d", row="R2", phase="e0")])
    groups = sorted(tuple(sorted(m["members"])) for m in merge["merged"])
    assert groups == [("a", "b"), ("c",), ("d",)]


def test_opportunity_failure_and_layer_of_a_merged_unit() -> None:
    members = [unit("a", sha="s", base_pass=False, fail=True, layer="E"),
               unit("b", "C-S", sha="s", base_pass=True, fail=False)]
    merged = rules.merge_units(members)["merged"]
    assert len(merged) == 1
    entry = merged[0]
    # a failing member with a failing base is not a failure; the layer is E (one member E)
    assert entry["opportunity"] is True and entry["failure"] is False and entry["layer"] == "E"
    merged = rules.merge_units([unit("a", sha="s", fail=True),
                                unit("b", "C-S", sha="s", fail=False)])["merged"]
    assert merged[0]["failure"] is True  # members disagree: the failing side


def test_error_line_is_not_merged_and_makes_its_stage_not_judgeable() -> None:
    error = unit("x", "C-S")
    error["commands_sha256"] = None
    merge = rules.merge_units([error, unit("a", "C-S")])
    assert [m["members"] for m in merge["merged"]] == [["a"]]
    assert merge["not_judgeable_stages"] == ["C-S"]
    cells = rules.census_cells(merge)
    assert cells["stage_status"]["C-S"] == "not_judgeable"


@pytest.mark.parametrize("field", rules.UNIT_FIELDS)
def test_missing_unit_field_is_an_input_error(field) -> None:
    bad = unit("a")
    del bad[field]
    with pytest.raises(rules.RuleInputError):
        rules.merge_units([bad])


def test_non_bool_verdict_is_an_input_error() -> None:
    with pytest.raises(rules.RuleInputError):
        rules.merge_units([{**unit("a"), "treatment_fail": None}])


# ------------------------------------------------------------------------------ cells
def test_c_d_owned_units_count_in_the_c_g_cell() -> None:
    merge = rules.merge_units([unit("d", "C-D", fail=True, layer="E"), unit("g", "C-G")])
    cells = rules.census_cells(merge)
    assert set(cells["cells"]) == {"C-J", "C-S", "C-G"}
    assert cells["cells"]["C-G"]["E"] == {"opportunities": 1, "failures": 1, "state": "fail"}
    assert cells["stage_status"]["C-G"] == "failed"


def test_empty_layer_is_not_applicable_and_not_a_status() -> None:
    merge = rules.merge_units([unit("a", layer="N")])
    cells = rules.census_cells(merge)
    assert cells["cells"]["C-J"]["E"]["state"] == rules.NOT_APPLICABLE
    assert cells["stage_status"]["C-J"] == "pass"


def test_stage_without_any_opportunity_is_not_judgeable_never_pass() -> None:
    merge = rules.merge_units([unit("a", "C-S", base_pass=False, fail=True)])
    cells = rules.census_cells(merge)
    assert cells["stage_status"]["C-S"] == "not_judgeable"
    assert cells["stage_status"]["C-J"] == "not_judgeable"  # no unit at all: 0 opportunities


def test_one_failure_fails_a_cell_allowance_zero() -> None:
    units = [unit(f"n{i}") for i in range(50)] + [unit("bad", fail=True)]
    cells = rules.census_cells(rules.merge_units(units))
    assert cells["cells"]["C-J"]["N"]["failures"] == 1
    assert cells["stage_status"]["C-J"] == "failed"


def test_u832_units_are_counted_like_any_other() -> None:
    # spec 6.4: no name exclusion - the rules have no U832 input at all
    assert "u832" not in " ".join(rules.UNIT_FIELDS).lower()


def test_selection_used_cells() -> None:
    merge = rules.merge_units([unit("a", sha="s"), unit("b", "C-S", sha="s", fail=True),
                               unit("c")])
    cells = rules.selection_used_cells(merge, ["b"])
    assert cells == {"selection_used": {"opportunities": 1, "failures": 1},
                     "other": {"opportunities": 1, "failures": 0}}


# ------------------------------------------------------------------------------ statistics
def test_beta_binomial_pmf_sums_to_one() -> None:
    total = sum(rules.beta_binomial_pmf(k, 30, 0.5, 40.5) for k in range(31))
    assert math.isclose(total, 1.0, rel_tol=1e-12)


def test_jeffreys_k_is_the_least_k_with_tail_at_most_alpha() -> None:
    n, x_aa, n_aa = 250, 1, 220
    k = rules.jeffreys_predictive_k(n, x_aa, n_aa)

    def tail(value: int) -> float:
        return 1.0 - sum(rules.beta_binomial_pmf(i, n, x_aa + 0.5, n_aa - x_aa + 0.5)
                         for i in range(value + 1))

    assert tail(k) <= rules.ALPHA < tail(k - 1)


def test_jeffreys_k_grows_with_n_and_with_x_aa() -> None:
    assert rules.jeffreys_predictive_k(200, 0, 200) <= rules.jeffreys_predictive_k(400, 0, 200)
    assert rules.jeffreys_predictive_k(200, 0, 200) <= rules.jeffreys_predictive_k(200, 2, 200)


def test_jeffreys_k_refuses_n_aa_zero() -> None:
    with pytest.raises(rules.RuleInputError):
        rules.jeffreys_predictive_k(200, 0, 0)


def test_clopper_pearson_upper_known_values() -> None:
    # x = 0: 1 - 0.05 ** (1 / n)
    assert math.isclose(rules.clopper_pearson_upper(0, 200), 1 - 0.05 ** (1 / 200),
                        rel_tol=1e-9)
    upper = rules.clopper_pearson_upper(1, 200)
    assert math.isclose(rules._binomial_cdf(1, 200, upper), 0.05, rel_tol=1e-6)
    with pytest.raises(rules.RuleInputError):
        rules.clopper_pearson_upper(0, 0)


def test_minimum_detectable_rate() -> None:
    rate = rules.minimum_detectable_rate(200, 2)
    assert math.isclose(1 - rules._binomial_cdf(2, 200, rate), 0.8, rel_tol=1e-6)
    assert rules.minimum_detectable_rate(2, 2) is None


# ------------------------------------------------------------------------------ G' stage 5
def cand(layer: str = "N", *, same: bool = False, fail: bool | None = False) -> dict:
    return {"layer": layer, "hash_equal": same, "aa_fail": fail}


def slot(sid: str, layer: str = "N", *, alias: bool = False, base: bool = True,
         candidates: list | None = None, order_length: int | None = None) -> dict:
    candidates = candidates if candidates is not None else [cand(layer)]
    return {"slot": sid, "first_alias": alias, "layer": layer, "base_pass": base,
            "aa_candidates": candidates,
            "aa_order_length": len(candidates) if order_length is None else order_length}


def slots_of(n_n: int, n_e: int, *, e_candidates=None, n_fail: int = 0) -> list[dict]:
    out = [slot(f"N{i}", candidates=[cand("N", fail=i < n_fail)]) for i in range(n_n)]
    for i in range(n_e):
        out.append(slot(f"E{i}", "E", candidates=(e_candidates or [cand("E")])))
    return out


def test_aa_pair_same_layer_within_three_tries() -> None:
    pair = rules.aa_pair_of(slot("s", "E", candidates=[cand("N"), cand("N"), cand("E")]))
    assert pair == {"state": "pair", "tries": 3, "crossed": [1, 2], "aa_fail": False,
                    "ignored_after": 0}
    none = rules.aa_pair_of(slot("s", "E", candidates=[cand("N")] * 3 + [cand("E")]))
    assert none["state"] == "none_in_layer" and none["crossed"] == [1, 2, 3]
    same = rules.aa_pair_of(slot("s", candidates=[cand("N", same=True), cand("N")]))
    assert same["state"] == "same_hash"


def test_aa_pair_without_verdict_is_an_input_error() -> None:
    with pytest.raises(rules.RuleInputError):
        rules.aa_pair_of(slot("s", candidates=[cand("N", fail=None)]))


def test_stage5_frozen_with_layers() -> None:
    record = rules.stage5_selection(slots_of(230, 20))
    assert record["status"] == "frozen" and record["merged"] is False
    assert record["layers"]["E"]["k"] == rules.K_E
    assert record["layers"]["N"]["k"] == rules.jeffreys_predictive_k(230, 0, 230)
    assert record["slot_layers"]["E0"] == "E"


def test_stage5_first_alias_is_dropped_before_the_counts() -> None:
    slots = slots_of(205, 20)
    for item in slots[:10]:
        item["first_alias"] = True
    record = rules.stage5_selection(slots)
    assert record["status"] == "not_judgeable" and len(record["first_aliases"]) == 10


def test_stage5_n_e_below_16_merges_e_into_n() -> None:
    record = rules.stage5_selection(slots_of(195, 15))
    assert record["merged"] is True and record["merged_why"] == "n_E < 16"
    assert record["layers"]["N"]["n"] == 210 and set(record["layers"]) == {"N"}
    assert record["status"] == "frozen"


def test_stage5_n_n_below_200_after_merge_is_not_judgeable() -> None:
    record = rules.stage5_selection(slots_of(180, 15))
    assert record["status"] == "not_judgeable" and record["layers"]["N"]["k"] is None


def test_stage5_e_aa_two_failures_stop() -> None:
    slots = slots_of(230, 20)
    for item in slots[-2:]:
        item["aa_candidates"] = [cand("E", fail=True)]
    assert rules.stage5_selection(slots)["status"] == "stop"


def test_stage5_n_aa_e_zero_merges_e_into_n() -> None:
    record = rules.stage5_selection(slots_of(230, 20, e_candidates=[cand("N")] * 3))
    assert record["merged"] is True and record["merged_why"] == "n_AA,E = 0"
    assert record["status"] == "frozen"


def test_stage5_n_aa_n_zero_stops() -> None:
    slots = slots_of(230, 20)
    for item in slots[:230]:
        item["aa_candidates"] = [cand("N", same=True)]
    assert rules.stage5_selection(slots)["reasons"] == ["n_AA,N = 0"]


def test_stage5_cp95_above_0_025_stops() -> None:
    record = rules.stage5_selection(slots_of(230, 20, n_fail=3))
    assert record["status"] == "stop" and "CP95" in record["reasons"][0]


def test_stage5_aa_of_a_failing_base_is_not_counted() -> None:
    slots = slots_of(230, 20)
    slots.append(slot("bad", base=False, candidates=[cand("N", fail=True)]))
    record = rules.stage5_selection(slots)
    assert record["layers"]["N"]["x_aa"] == 0 and record["layers"]["N"]["n_aa"] == 230


# ------------------------------------------------------------------------------ G' stage 8
def ho_unit(uid: str, sid: str, *, sha: str | None = None, base: bool = True,
            fail: bool = False) -> dict:
    return {"id": uid, "slot": sid, "commands_sha256": sha or f"v-{uid}", "base_pass": base,
            "treatment_fail": fail}


def test_heldout_second_alias_before_counts_and_k_recomputed() -> None:
    selection = rules.stage5_selection(slots_of(230, 20))
    units = [ho_unit(f"u{i}", f"N{i}") for i in range(230)]
    units += [ho_unit(f"e{i}", f"E{i}") for i in range(20)]
    units[0]["commands_sha256"] = "census-hash"
    units[1]["treatment_fail"] = True
    report = rules.heldout_judgement(units, selection, ["census-hash"])
    assert report["second_aliases"] == ["u0"]
    assert report["layers"]["N"]["n"] == 229
    assert report["layers"]["N"]["k"] == rules.jeffreys_predictive_k(229, 0, 230)
    assert report["layers"]["N"]["k_frozen"] == selection["layers"]["N"]["k"]
    assert report["layers"]["N"]["failures"] == 1


def test_heldout_layer_emptied_by_alias_is_not_applicable() -> None:
    selection = rules.stage5_selection(slots_of(230, 20))
    units = [ho_unit(f"u{i}", f"N{i}") for i in range(230)]
    units += [ho_unit(f"e{i}", f"E{i}", sha="census") for i in range(20)]
    report = rules.heldout_judgement(units, selection, ["census"])
    assert report["layers"]["E"]["state"] == rules.NOT_APPLICABLE
    assert report["status"] == "pass"


def test_heldout_without_any_opportunity_is_not_judgeable() -> None:
    selection = rules.stage5_selection(slots_of(230, 20))
    units = [ho_unit("u0", "N0", sha="census")]
    assert rules.heldout_judgement(units, selection, ["census"])["status"] == "not_judgeable"


def test_heldout_e_failures_over_k_e_fail() -> None:
    selection = rules.stage5_selection(slots_of(230, 20))
    units = [ho_unit(f"e{i}", f"E{i}", fail=i < 2) for i in range(20)]
    report = rules.heldout_judgement(units, selection, [])
    assert report["layers"]["E"]["failures"] == 2 and report["status"] == "failed"


def test_heldout_refuses_a_selection_that_is_not_frozen() -> None:
    selection = rules.stage5_selection(slots_of(180, 15))
    with pytest.raises(rules.RuleInputError):
        rules.heldout_judgement([], selection, [])


# ------------------------------------------------------------------------------ stats T8 check
def test_q2c_two_candidates_provided_all_crossed_is_an_input_error() -> None:
    # three tries are needed (aa_order holds 3), the runner gave two, both of the other layer
    short = slot("s", "E", candidates=[cand("N"), cand("N")], order_length=3)
    with pytest.raises(rules.RuleInputError, match="2 A/A candidates provided, 3 needed"):
        rules.aa_pair_of(short)
    with pytest.raises(rules.RuleInputError):
        rules.stage5_selection(slots_of(230, 20) + [short])


def test_q2c_fewer_needed_tries_when_aa_order_is_short() -> None:
    # aa_order of length 2: two crossed tries are all a slot can look at (no error)
    done = rules.aa_pair_of(slot("s", "E", candidates=[cand("N"), cand("N")], order_length=2))
    assert done["state"] == "none_in_layer"


def test_q2c_candidates_after_a_same_hash_are_ignored_and_recorded() -> None:
    pair = rules.aa_pair_of(slot("s", candidates=[cand("N", same=True), cand("N", fail=True),
                                                  cand("E")], order_length=3))
    assert pair["state"] == "same_hash" and pair["tries"] == 1
    assert pair["ignored_after"] == 2 and pair["same_layer_after"] is True
    assert "aa_fail" not in pair


def test_q2c_candidates_after_the_pair_are_ignored() -> None:
    pair = rules.aa_pair_of(slot("s", candidates=[cand("N", fail=False), cand("N", fail=True)]))
    assert pair["aa_fail"] is False and pair["ignored_after"] == 1


def test_q2d_aa_summary_counts_per_layer() -> None:
    slots = slots_of(230, 20)
    slots[0]["aa_candidates"] = [cand("N", same=True), cand("N")]
    slots[0]["aa_order_length"] = 2
    slots[1]["aa_candidates"] = [cand("N", same=True), cand("E")]
    slots[1]["aa_order_length"] = 2
    slots[-1]["aa_candidates"] = [cand("N"), cand("E")]
    slots[-1]["aa_order_length"] = 2
    record = rules.stage5_selection(slots)
    summary = record["aa_summary"]
    assert summary["N"]["same_hash_slots"] == 2
    assert summary["N"]["same_hash_with_same_layer_after"] == 1
    assert summary["E"]["crossed_tries"] == 1 and summary["E"]["pairs"] == 20
    assert summary["N"]["pairs"] == 228


def test_q1a_mde80_definition_is_recorded() -> None:
    record = rules.stage5_selection(slots_of(230, 20))
    assert record["mde80_definition"] == rules.MDE80_DEFINITION
    assert "least p with P(Bin(n, p) > k) >= 0.8" in rules.MDE80_DEFINITION
    assert "f4_checks.py:43-44" in rules.MDE80_DEFINITION
    n_layer = record["layers"]["N"]
    assert n_layer["mde80"] == rules.minimum_detectable_rate(n_layer["n"], n_layer["k"])


def test_q1a_mde80_reproduces_a_published_figure() -> None:
    # spec 7.5 (n_AA = n_N): N n 200, x_AA 0 -> 2.7 %
    k = rules.jeffreys_predictive_k(200, 0, 200)
    assert round(100 * rules.minimum_detectable_rate(200, k), 1) == 2.7


def test_q1b_heldout_records_the_final_mde80_with_the_frozen_one() -> None:
    selection = rules.stage5_selection(slots_of(230, 20))
    units = [ho_unit(f"u{i}", f"N{i}") for i in range(225)]
    report = rules.heldout_judgement(units, selection, [])
    layer = report["layers"]["N"]
    assert layer["mde80"] == rules.minimum_detectable_rate(225, layer["k"])
    assert layer["mde80_frozen"] == selection["layers"]["N"]["mde80"]
    assert report["layers"]["E"]["mde80"] is None  # n 0 <= k


def test_interpretation_constants_are_the_decided_ones() -> None:
    assert rules.AA_MATCH_LAYERS == "original"
    assert rules.AA_SAME_HASH_TRIES_NEXT is False
    assert rules.D_OWNER_COUNT_CELL == "C-G"
    assert rules.MDE_POWER == 0.80


def test_merged_layer_matching_alternative_pairs_every_candidate(monkeypatch) -> None:
    # one constant flips the reading (확인 필요 1 kept in one place)
    monkeypatch.setattr(rules, "AA_MATCH_LAYERS", "merged")
    slots = slots_of(200, 10, e_candidates=[cand("N", fail=False)] * 3)
    record = rules.stage5_selection(slots)
    assert record["merged"] is True and record["layers"]["N"]["n_aa"] == 210


def test_same_hash_alternative_tries_the_next_candidate(monkeypatch) -> None:
    monkeypatch.setattr(rules, "AA_SAME_HASH_TRIES_NEXT", True)
    pair = rules.aa_pair_of(slot("s", candidates=[cand("N", same=True), cand("N", fail=True)]))
    assert pair["state"] == "pair" and pair["aa_fail"] is True and pair["same_hash"] == [1]
