"""436.9 edition 8 T8'' record cells (user decisions 2026-11-27, records only, the judgement
never reads them): stats ``stats_nb1.md`` Q-2 (``jx_only_units``, ``jx_any_units``,
``j9_judged_lines``, ``j11_opportunity_lines``, ``j11_not_judgeable_lines``, the record sentence
"F - jx_only_units <= k"), Q-3 (A/A pairs of another event shape by severity) and control
``control_nb1_followup.md`` 2.3 (J11 opportunity by fallback reason, R2 witness sums) and 3.3
(``SHAPE_SEVERITY``). Synthetic inputs; the J9 case runs the real J items on a producer-shaped
line."""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
for _path in (COUPLED_DIR, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import jp3_ed7_judge as ed7  # noqa: E402
import jp3_ed8_judge as ed8  # noqa: E402
import jp3_ed8_rules as rules  # noqa: E402
from test_ed8_t8pp import producer_v0_event_line, r12  # noqa: E402


def vbn_record_line(*, post_clip, fallback=None, reason=None, witness=None,
                    with_block: bool = True) -> dict:
    line = producer_v0_event_line(r12(0.0375, setting="VBN"), "d" * 64)
    line["hydraulics_record"] = {"m2_clipped_steps_post_lift": post_clip}
    block = {"fallback_legs": {}, "n_late": 0, "n_late_fallback": 0,
             "n_late_fallback_by_leg": {}}
    if fallback:
        block = {"fallback_legs": {fallback: {}}, "n_late": 0, "n_late_fallback": 0,
                 "n_late_fallback_by_leg": {fallback: 0}}
        if reason:
            line["events"] = [[55.0, f"INFO_ROD_PRESSURE_FAULT_REASON:{fallback}:{reason}"],
                              [55.0, f"WARN_ROD_PRESSURE_FALLBACK:{fallback}"]]
    if with_block:
        line["lock_window_alignment"] = block
    if witness is not None:
        line["probe_d6_record"] = witness
    return line


# ------------------------------------------------------------------------------ Q-2
def test_j9_only_failure_on_the_real_items_is_jx_only() -> None:
    base = producer_v0_event_line(r12(0.0375), "a" * 64)
    line = vbn_record_line(post_clip=[2, 0, 0, 0])
    treatment = ed7.metric_of(line, (), ed8.TREATMENT_LABEL)
    reference = ed7.metric_of(base, (), ed8.V0_LABEL)
    unit = ed8.unit_item_verdicts([treatment], [reference])["units"][
        (reference["row"], str(reference["phase"]))]
    assert ed8._item_names(unit["failed_items"]) == {"J9"}
    info = {"u": {"failed_items": unit["failed_items"], "base_pass": True,
                  "treatment_fail": True, "line": line}}
    cells = ed8.jx_record([{"members": ["u"], "failure": True, "layer": "N"}], info,
                          lambda m: m["layer"])
    assert cells["N"]["jx_only_units"] == 1 and cells["N"]["jx_any_units"] == 1
    assert cells["N"]["j9_judged_lines"] == 1 and cells["N"]["j11_not_judgeable_lines"] == 0


def test_jx_any_but_not_only_with_another_item() -> None:
    info = {"a": {"failed_items": ["J9 fail: post-lift clips", "J1 fail: gate fault0"],
                  "base_pass": True, "treatment_fail": True, "line": None},
            "b": {"failed_items": ["J11 stop: n_late"], "base_pass": True,
                  "treatment_fail": True, "line": None},
            "c": {"failed_items": ["J9 fail: x"], "base_pass": False, "treatment_fail": True,
                  "line": None},
            "d": {"failed_items": ["J2 fail: F"], "base_pass": True, "treatment_fail": True,
                  "line": None}}
    merged = [{"members": ["a"], "failure": True, "layer": "N"},
              {"members": ["b", "c"], "failure": True, "layer": "N"},
              {"members": ["d"], "failure": True, "layer": "E"}]
    cells = ed8.jx_record(merged, info, lambda m: m["layer"])
    assert (cells["N"]["jx_only_units"], cells["N"]["jx_any_units"]) == (1, 2)
    assert (cells["E"]["jx_only_units"], cells["E"]["jx_any_units"]) == (0, 0)


def test_j11_opportunity_by_reason_and_witness_sums() -> None:
    lines = [vbn_record_line(post_clip=None, fallback="FL", reason="D6 probe misses"),
             vbn_record_line(post_clip=[0, 0, 0, 0], fallback="RR", reason="D1_stuck"),
             vbn_record_line(post_clip=[0, 0, 0, 0], fallback="FR"),
             vbn_record_line(post_clip=None, with_block=False,
                             witness={"not_opened_rounds": [1, 0, 2, 0],
                                      "would_warn": [False, False, True, False]})]
    counts = ed8.jx_line_counts(lines)
    assert counts["j11_opportunity_lines"] == 3 and counts["j9_judged_lines"] == 2
    assert counts["j11_opportunity_by_reason"]["D6"] == 1
    assert counts["j11_opportunity_by_reason"]["D1_stuck"] == 1
    assert counts["j11_opportunity_by_reason"]["unknown"] == 1
    assert counts["j11_not_judgeable_lines"] == 1  # the line without the block
    witness = counts["probe_d6_witness"]
    assert witness["not_opened_rounds"] == {"FL": 1, "FR": 0, "RL": 2, "RR": 0}
    assert witness["would_warn"] == {"FL": 0, "FR": 0, "RL": 1, "RR": 0}
    assert (witness["lines_with_record"], witness["lines_without_record"]) == (1, 3)


def test_witness_record_of_another_form_is_counted_apart() -> None:
    line = vbn_record_line(post_clip=None, witness={"not_opened_rounds": [1, 0]})
    assert ed8.witness_sums([line])["lines_other_form"] == 1


def test_heldout_jx_never_changes_the_judgement() -> None:
    slots = [{"slot": f"s{i}", "first_alias": False, "layer": "N", "base_pass": True,
              "aa_candidates": [{"layer": "N", "hash_equal": False, "aa_fail": False}],
              "aa_order_length": 1} for i in range(250)]
    selection = rules.stage5_selection(slots)
    units = [{"id": f"s{i}", "slot": f"s{i}", "commands_sha256": f"h{i}", "base_pass": True,
              "treatment_fail": i < 3, "line": None,
              "failed_items": ["J9 fail: clip"] if i < 3 else []} for i in range(250)]
    judged = rules.heldout_judgement(copy.deepcopy(units), selection, [])
    frozen = copy.deepcopy(judged)
    record = ed8.heldout_jx(judged, units)
    assert judged == frozen  # the judgement is not touched
    statement = record["cells"]["N"]["statement"]
    assert statement["F"] == judged["layers"]["N"]["failures"] == 3
    assert statement["jx_only_units"] == 3 and statement["F_minus_jx_only_within_k"] is True
    assert judged["status"] == rules.heldout_judgement(copy.deepcopy(units), selection,
                                                       [])["status"]


def test_census_jx_keeps_the_census_status() -> None:
    def unit(uid, stage, items):
        return {"id": uid, "stage": stage, "setting": "VBN", "row": uid, "phase": "o0.05",
                "commands_sha256": f"h{uid}", "base_pass": True,
                "treatment_fail": bool(items), "layer": "N",
                "job": {"case": uid, "setting": "VBN"}, "failed_items": items, "line": None}

    stages = {"C-J": {"units": [unit("j", "C-J", ["J9 fail: clip"])]},
              "C-S": {"units": [unit("s", "C-S", [])]},
              "C-D": {"units": [unit("d", "C-D", [])]},
              "C-G": {"units": [unit("g", "C-G", [])]}}
    for stage in stages.values():
        stage["basis"] = {"failures": [], "setting_defects": [], "not_judgeable": []}
    outcome = ed8.census_outcome(stages, [])
    before = copy.deepcopy(outcome)
    record = ed8.census_jx(outcome, [u for s in stages.values() for u in s["units"]])
    assert outcome == before and rules.status_of(outcome["basis"]) == "failed"
    assert record["cells"]["C-J N"]["jx_only_units"] == 1
    assert record["cells"]["C-J N"]["statement"]["F_minus_jx_only_within_k"] is True


# ------------------------------------------------------------------------------ Q-3, 3.3
@pytest.mark.parametrize(("candidate", "condition", "expected"), [
    ((0.030, 0.04), (0.025, 0.05), "harsher"), ((0.025, 0.05), (0.030, 0.04), "milder"),
    ((0.030, 0.05), (0.025, 0.05), "harsher"), ((0.030, 0.05), (0.030, 0.04), "milder"),
    ((0.030, 0.04), (0.030, 0.04), "same"), ((0.030, 0.06), (0.025, 0.05), "not_comparable")])
def test_shape_severity_dominance(candidate, condition, expected) -> None:
    assert ed8.shape_severity(candidate, condition) == expected


def test_effective_shape_defaults_to_re1bf() -> None:
    import ast

    # r67_g1_screen reads files at import; its EVENTS table is read from the source instead
    source = (ROOT / "04_scripts" / "03_control" / "s8" / "r67_g1_screen.py").read_text(
        encoding="utf-8")
    events = next(ast.literal_eval(node.value) for node in ast.parse(source).body
                  if isinstance(node, ast.Assign)
                  and any(getattr(t, "id", None) == "EVENTS" for t in node.targets))
    assert ed8.effective_shape(r12(0.0)) == ed8.DEFAULT_RE1BF_SHAPE
    assert ed8.DEFAULT_RE1BF_SHAPE == (events["RE1bF"]["depth"], events["RE1bF"]["ramp"])
    job = r12(0.0)
    job["twin"].update(depth_m=0.025, ramp_s=0.05)
    assert ed8.effective_shape(job) == (0.025, 0.05)


def test_aa_shape_record_counts_decided_pairs_only() -> None:
    def shaped(depth, ramp):
        job = r12(0.0)
        job["twin"].update(depth_m=depth, ramp_s=ramp)
        return job

    # key-file lines carry their source (edition 9: slots are (source, slot), closing 4.1)
    lines = [{"source": "b_shape", "slot": "a", "v0_pair": {"job": shaped(0.025, 0.05)},
              "aa_order": [shaped(0.030, 0.04)]},
             {"source": "b_shape", "slot": "b", "v0_pair": {"job": shaped(0.030, 0.04)},
              "aa_order": [shaped(0.030, 0.04), shaped(0.025, 0.05)]},
             {"source": "b_shape", "slot": "c", "v0_pair": {"job": shaped(0.030, 0.04)},
              "aa_order": [shaped(0.025, 0.05)]},
             {"source": "b_shape", "slot": "d", "v0_pair": {"job": shaped(0.030, 0.04)},
              "aa_order": [shaped(0.025, 0.05)]}]
    slots = [{"slot": f"b_shape|{name}", "base_pass": name != "d"} for name in "abcd"]
    selection = {"aa_pairs": {"b_shape|a": {"state": "pair", "tries": 1, "aa_fail": True},
                              "b_shape|b": {"state": "pair", "tries": 2, "aa_fail": False},
                              "b_shape|c": {"state": "same_hash", "tries": 1},
                              "b_shape|d": {"state": "pair", "tries": 1, "aa_fail": True}}}
    record = ed8.aa_shape_record(lines, slots, selection)
    assert record["harsher"] == {"pairs": 1, "failures": 1}
    assert record["milder"] == {"pairs": 1, "failures": 0}
    assert record["not_comparable"] == {"pairs": 0, "failures": 0}
