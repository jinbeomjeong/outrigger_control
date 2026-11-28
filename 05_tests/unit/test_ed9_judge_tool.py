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
    assert listed["groups"] == ["closed_list_warning", "other"]


def test_j7_closed_list_is_the_decided_list() -> None:
    assert ed8.J7_CLOSED_LIST == ("WARN_D1_IMU_GYRO_MISSING", "WARN_D1_IMU_INPUT_MISSING")
    assert ed8.RULE_SETS["ed8"].is_j7_closed_list is False
    assert ed8.RULE_SETS["ed9"].is_j7_closed_list is True
    assert ed8.DEFAULT_RULE_SET == "ed8"


def test_item_groups_of_texts() -> None:
    texts = ["J4 fail: final fault", "J7 fail: FAULT_HEAD_PRESSURE:FR", "J2 fail: F 10 N",
             "J1 fail: gate fault0"]
    assert ed8.item_groups(texts, []) == ["continuous", "fault", "other"]
    assert ed8.item_groups([], ["J7 record: WARN_D1_IMU_GYRO_MISSING"]) == [
        "closed_list_warning"]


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


def test_stage5_main_ed9_lists_the_not_run_same_shape_candidates(tmp_path: Path,
                                                                 monkeypatch) -> None:
    """The edition 8 batches ran ``aa_order[0..2]``; an ``ed9`` same-shape first candidate
    beyond them is never read as "no opportunity"."""
    listing = ed8.aa_candidate_list(_sealed_keys(), ed8.RULE_SETS["ed9"])
    code, report = t8pp.run_stage5(tmp_path, monkeypatch,
                                   [*t8pp.stage5_arguments(tmp_path), "--rule-set", "ed9"])
    not_run = sum(counts["not_run"] for counts in listing["by_source"].values())
    assert listing["slot_count"] == KEY_LINES
    assert listing["by_source"]["a_phase"]["not_run"] == 0
    assert listing["by_source"]["c_fs"]["not_run"] == 0
    if not_run:
        assert report["status"] == "not_judgeable" and code == 2
        assert len(report["candidate_not_run"]) <= not_run
    else:
        assert report["status"] in ("frozen", "stop")
    assert report["slot_count"] == KEY_LINES


def test_harness_same_shape_batch_is_the_judge_list() -> None:
    import run_v5

    listing = ed8.aa_candidate_list(_sealed_keys(), ed8.RULE_SETS["ed9"])
    harness = run_v5.heldout_same_shape_jobs(HELDOUT_KEYS)
    assert [run_v5.job_key(job) for job in harness] == [
        run_v5.job_key(job) for job in listing["not_run_jobs"]]
    assert len(harness) == listing["by_source"]["b_shape"]["not_run"] > 0
    assert run_v5.ED9_HELDOUT_SAME_SHAPE_BATCH in run_v5.ED8_BATCHES


def _same_shape_arguments(tmp_path: Path, drop_one: bool = False) -> list[str]:
    """The producer-shaped ``ed9_heldout_same_shape`` output and its step record."""
    import hashlib

    import run_v5

    jobs = run_v5.heldout_same_shape_jobs(HELDOUT_KEYS)
    rows = [t8pp.producer_v0_event_line(job, hashlib.sha256(run_v5.job_key(job).encode())
                                        .hexdigest()) for job in jobs]
    if drop_one:
        rows = rows[1:]
    folder = tmp_path / "runs" / "same_shape_a1"
    folder.mkdir(parents=True)
    path = folder / "ed9_heldout_same_shape.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    done = tmp_path / "runs" / "same_shape.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": t8pp.gate.RUN_COMMIT,
                                "folder": str(folder),
                                "codes": {"identity_end": {"head": t8pp.gate.RUN_COMMIT,
                                                           "is_clean": True}}}),
                    encoding="utf-8")
    return ["--same-shape-rows", str(path), "--same-shape-step-done", str(done)]


def test_stage5_main_ed9_with_the_same_shape_batch_is_judgeable(tmp_path: Path,
                                                               monkeypatch) -> None:
    arguments = [*t8pp.stage5_arguments(tmp_path), *_same_shape_arguments(tmp_path),
                 "--rule-set", "ed9"]
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, arguments)
    assert report["status"] in ("frozen", "stop") and code in (0, 1)
    assert "candidate_not_run" not in report
    assert report["pairing"] == rules.PAIRING_BASE_LAYER
    assert report["slot_count"] == KEY_LINES
    assert len(report["inputs"]["v0_rows"]) == 4
    assert report["status_basis"]["not_judgeable"] == []
    assert report["status_basis"]["setting_defects"] == []
    assert sum(report["aa_summary"][layer]["pairs"] for layer in rules.LAYERS) == sum(
        report["aa_breakdown"][layer]["n"] for layer in rules.LAYERS)


def test_stage5_main_same_shape_batch_missing_a_line_is_not_judgeable(tmp_path: Path,
                                                                      monkeypatch) -> None:
    arguments = [*t8pp.stage5_arguments(tmp_path),
                 *_same_shape_arguments(tmp_path, drop_one=True), "--rule-set", "ed9"]
    code, report = t8pp.run_stage5(tmp_path, monkeypatch, arguments)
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
