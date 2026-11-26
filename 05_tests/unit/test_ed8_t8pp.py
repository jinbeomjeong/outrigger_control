"""436.9 edition 8 T8'' (re-audit ``audit_prerun/verif_t8p.md`` NB-1, M'-1, M'-2, R'-4;
control-expert NB-1 decision 2026-11-27 6 / 6.1): the stage 5 A/A pairs on producer-shaped V0
lines with the real readings - ``ed7.metric_of``, ``ed8.is_base_pass``, ``ed8.aa_item_fail``,
``unit_item_verdicts`` and ``identity_defects`` are never replaced. Only the file places (tmp)
and the stored V0 grid files the ``GridStore`` reads (small tmp files) are made here; the
sealed held-out and grid key files and, for T-8, the stored ``main.jsonl`` V0 lines are read
from the records checkout (``OUTRIGGER_RECORDS_ROOT``; a missing file fails, never skips; no
value is printed)."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
from collections import defaultdict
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

RECORDS_ROOT = Path(os.environ.get("OUTRIGGER_RECORDS_ROOT", str(ROOT)))
DESIGN = RECORDS_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "ed8_design"
HELDOUT_KEYS = DESIGN / "keys_seal_41e107e9" / "heldout_g_ed8.json"
GRID_KEYS = (RECORDS_ROOT / "06_analysis" / "02_control" / "j_p3_cause" / "ed6_design" / "keys"
             / "confirm_b_grid192.json")
MAIN_JSONL = RECORDS_ROOT / "06_analysis" / "03_hydraulic" / "coupled" / "v5" / "main.jsonl"
LEGS = ("FL", "FR", "RL", "RR")
NO_INPUT = "입력 없음"


def r12(offset: float, *, fs: float = 2.0, setting: str = "V0") -> dict:
    return {"case": "R12", "eps": 0.0, "offset_s": offset, "setting": setting,
            "twin": {"level": "bottom", "leg": "FL", "fs_kN": fs, "event": "RE1bF",
                     "timing": "ref"}}


def producer_v0_event_line(job: dict, sha: str) -> dict:
    """A V0 event line of ``run_v5.run_one`` (run_v5.py 948-963 keys) with every key the
    436.8 / r5 metric readings take (judge_stage1_r5.py 48-82, judge_stage1_4368.py 163-186):
    no ``lock_window_alignment``, no ``t4h_file``, no options, no ③ record, the v5 default
    tag; values that pass every own J item."""
    by_leg = dict.fromkeys(LEGS, 60.0)
    return {
        "job": dict(job), "wall_s": 1.0, "commands_sha256": sha, "final_phase": "ready",
        "values": {"times": {"t_first_ready_s": 40.0},
                   "forces": {"t_lift_s": 12.0, "after_liftoff": {"min_kN": 60.0}},
                   "attitude": {"max_abs_last_5s_deg": 0.05},
                   "pressure": {"max_moving_bar": 120.0}, "guard_active_s": 0.0,
                   "case_floor_deg": [0.0, 0.0], "sa4": None},
        "t_event_s": 50.0,
        "event_output": {"pass": True, "gates": {"fault0": True, "ready_back": True},
                         "min_F_after_W_kN": by_leg, "min_F_after_event_kN": by_leg,
                         "t_ready_back_s": 20.0, "att_end_deg": [0.01, -0.02],
                         "pressure": {"moving_outside_max_bar": 120.0,
                                      "saturation_outside_ms": 0.0},
                         "final_phase": "ready", "fault_periods": 0, "fault_events": [],
                         "reapproach_starts": []},
        "event_names": ["INFO_TOUCH"], "events": [],
        "command_stats": {"n_rev": 3}, "harness_class": "pass",
        "hydraulic_options": None, "hydraulics_record": None, "review_record": {},
        "resume_k1": {}, "controller_tag": ed8.V0_CONTROLLER_TAG,
        "head_only_declared": False}


# ------------------------------------------------------------------------------ T-1, T-4, T-5
def test_t1_aa_pair_on_producer_v0_lines_is_judged_and_j11_is_no_input() -> None:
    base = producer_v0_event_line(r12(0.0125), "a" * 64)
    candidate = producer_v0_event_line(r12(0.0375), "b" * 64)
    verdict = ed8.aa_pair_verdict(base, candidate, ())
    assert isinstance(verdict["fail"], bool)
    assert verdict["j11_state"] == NO_INPUT
    assert ed8.aa_item_fail(base, candidate, ()) is verdict["fail"]
    assert ed8.v0_identity_problems(base) == [] and ed8.v0_identity_problems(candidate) == []


def test_t4_aa_pair_groups_that_differ_are_a_setting_defect() -> None:
    base = producer_v0_event_line(r12(0.0125), "a" * 64)
    candidate = producer_v0_event_line(r12(0.0375, fs=4.0), "b" * 64)
    with pytest.raises(ed8.SettingDefect, match="groups differ"):
        ed8.aa_pair_verdict(base, candidate, ())


def test_t4_candidate_that_is_no_v0_line_is_a_setting_defect() -> None:
    base = producer_v0_event_line(r12(0.0125), "a" * 64)
    candidate = producer_v0_event_line(r12(0.0375, setting="VBN"), "b" * 64)
    with pytest.raises(ed8.SettingDefect, match="not a V0 line"):
        ed8.aa_pair_verdict(base, candidate, ())
    candidate = producer_v0_event_line(r12(0.0375), "b" * 64)
    candidate["hydraulic_options"] = {"p1_patch": True}
    with pytest.raises(ed8.SettingDefect):
        ed8.aa_pair_verdict(base, candidate, ())


def test_t5_event_list_cut_stays_not_judgeable() -> None:
    base = producer_v0_event_line(r12(0.0125), "a" * 64)
    candidate = producer_v0_event_line(r12(0.0375), "b" * 64)
    candidate["events"] = [[60.0 + 0.1 * i, "WARN_PROBE_RETRY"] for i in range(200)]
    with pytest.raises(ed8.NotJudgeable):
        ed8.aa_pair_verdict(base, candidate, ())


# ------------------------------------------------------------------------------ T-6, T-7
def vbn_line(block) -> dict:
    line = producer_v0_event_line(r12(0.0375, setting="VBN"), "c" * 64)
    if block is not None:
        line["lock_window_alignment"] = block
    return line


def test_t6_vbn_j11_stop_still_fails_on_the_census_reading() -> None:
    base = producer_v0_event_line(r12(0.0375), "a" * 64)
    block = {"fallback_legs": {"FL": {}}, "n_late": 2, "n_late_fallback": 2,
             "n_late_fallback_by_leg": {"FL": 2}}
    treatment = ed7.metric_of(vbn_line(block), (), ed8.TREATMENT_LABEL)
    reference = ed7.metric_of(base, (), ed8.V0_LABEL)
    verdicts = ed8.unit_item_verdicts([treatment], [reference])
    unit = verdicts["units"][(reference["row"], str(reference["phase"]))]
    assert any(text.startswith("J11 stop") for text in unit["failed_items"])
    assert unit["own_setting_records"] == []


def test_t7_vbn_without_the_block_stays_not_judgeable() -> None:
    base = producer_v0_event_line(r12(0.0375), "a" * 64)
    treatment = ed7.metric_of(vbn_line(None), (), ed8.TREATMENT_LABEL)
    reference = ed7.metric_of(base, (), ed8.V0_LABEL)
    unit = ed8.unit_item_verdicts([treatment], [reference])["units"][
        (reference["row"], str(reference["phase"]))]
    assert any(text.startswith("J11 not_judgeable") for text in unit["not_judgeable_items"])


def test_own_setting_items_only_j11() -> None:
    with pytest.raises(ValueError):
        ed8.unit_item_verdicts([], [], own_setting_items={"J9": "V0"})
    assert ed8.AA_OWN_SETTING_ITEMS == {"J11": "V0"}
    assert "lock_window_alignment" in ed8.V0_ABSENT_KEYS


# ------------------------------------------------------------------------------ T-2, T-3
def required(path: Path) -> Path:
    assert path.is_file(), f"{path} missing (OUTRIGGER_RECORDS_ROOT = the main checkout)"
    return path


def stage5_arguments(tmp_path: Path, edit=None) -> list[str]:
    """The three stage 5 outputs over the jobs of the sealed held-out keys (producer V0 lines),
    their step records, and small stored grid files under a tmp grid root."""
    import run_v5

    keys = required(HELDOUT_KEYS)
    grid_keys = required(GRID_KEYS)
    grid_root = tmp_path / "grid"
    for line in json.loads(grid_keys.read_text(encoding="utf-8"))["lines"]:
        path = grid_root / line["v0_pair"]["file"]
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(json.dumps({"results": []}), encoding="utf-8")
    arguments = ["stage5", "--keys", str(keys), "--grid-keys", str(grid_keys), "--grid-root",
                 str(grid_root)]
    for batch in ed8.STAGE5_BATCHES:
        rows = [producer_v0_event_line(job, hashlib.sha256(run_v5.job_key(job).encode())
                                       .hexdigest())
                for job in run_v5.heldout_v0_jobs(keys, batch)]
        if edit is not None:
            edit(batch, rows)
        folder = tmp_path / "runs" / f"{batch}_a1"
        folder.mkdir(parents=True)
        path = folder / f"{batch}.jsonl"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        done = tmp_path / "runs" / f"{batch}.done"
        done.write_text(json.dumps({"exit_code": 0, "commit": gate.RUN_COMMIT,
                                    "folder": str(folder),
                                    "codes": {"identity_end": {"head": gate.RUN_COMMIT,
                                                               "is_clean": True}}}),
                        encoding="utf-8")
        arguments += ["--v0-rows", str(path), "--step-done", str(done)]
    return arguments


def run_stage5(tmp_path: Path, monkeypatch, arguments: list[str]) -> tuple[int, dict]:
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    out = tmp_path / "ho_k_selection.json"
    code = ed8.main([*arguments, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_t2_stage5_end_to_end_on_the_sealed_jobs_is_judgeable(tmp_path: Path,
                                                             monkeypatch) -> None:
    code, report = run_stage5(tmp_path, monkeypatch, stage5_arguments(tmp_path))
    assert report["status"] in ("frozen", "stop") and report["status"] != "not_judgeable"
    assert code in (0, 1)
    assert report["aa_item_scope"] == ed8.AA_ITEM_SCOPE
    assert set(report["aa_j11_states"]) == {NO_INPUT}
    assert report["identity_defects"] == []


def test_t3_lock_window_alignment_on_a_v0_line_is_a_setting_defect(tmp_path: Path,
                                                                   monkeypatch) -> None:
    def add_block(batch, rows):
        if batch == "ed8_heldout_aa2":
            rows[0]["lock_window_alignment"] = {}

    line = producer_v0_event_line(r12(0.0125), "a" * 64)
    line["lock_window_alignment"] = {}
    assert ed8.v0_identity_problems(line)
    code, report = run_stage5(tmp_path, monkeypatch, stage5_arguments(tmp_path, add_block))
    assert code == 2 and report["status"] == "setting_defect"
    assert "layers" not in report and len(report["identity_defects"]) == 1


# ------------------------------------------------------------------------------ T-8
def stored_v0_event_pairs() -> list[tuple[dict, dict]]:
    """The stored V0 event lines of the main batch paired within (row, group), neighbouring
    phases (the decision's 22 pairs)."""
    import jp3_j9main_judge as base
    import judge_stage1_4368 as path1

    rows = base.stored_v0_rows(required(MAIN_JSONL), ed8.PINNED_SHA256["v0"])
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        if row.get("event_output"):
            job = row["job"]
            groups[(path1.old.row_name(job), path1.old.group(job))].append(row)
    pairs = []
    for members in groups.values():
        members.sort(key=lambda row: path1.old.phase(row["job"]))
        pairs += list(zip(members, members[1:], strict=False))
    return pairs


def test_t8_stored_v0_event_pairs_are_all_judged() -> None:
    pairs = stored_v0_event_pairs()
    assert len(pairs) == 22
    states = [ed8.aa_pair_verdict(base, copy.deepcopy(candidate), ())["j11_state"]
              for base, candidate in pairs]
    assert states == [NO_INPUT] * 22


# ------------------------------------------------------------------------------ M'-1, M'-2, R'-4
def test_m2p_waiver_count_missing_is_left_out_and_non_integer_is_a_setting_defect() -> None:
    def line(arm: str, index: int, done) -> dict:
        return {"job": {"case": f"R{index}"}, gate.PROBE_BLOCK: {"arm": arm, "plant": "M"},
                "commands_sha256": f"{index:064d}",
                gate.ED8_RECORD_KEY: {"twist_waiver": {"n_waiver_done": done,
                                                       "n_waiver_periods": 0}}}

    rows = []
    for index in range(21):
        rows += [line("a8", index, 0), line("a8_l2_off", index, 0)]
    rows[0] = line("a8", 0, None)
    report = gate.judge_arm_pairs("p815", rows, lambda row, key: row.get(key))
    assert report["status"] == "pass" and report["record_failures"]
    rows[0] = line("a8", 0, 1.0)
    report = gate.judge_arm_pairs("p815", rows, lambda row, key: row.get(key))
    assert report["status"] == "setting_defect" and report["malformed"]


def test_r4p_decision_without_blocks_used_is_a_problem() -> None:
    problems = judge12b._decision_problems({"status": "decided"}, "s", {})
    assert "decision without the blocks_used list" in problems


def test_m1p_census_failure_with_a_selection_mismatch_is_failed() -> None:
    import jp3_ed8_rules as rules

    def unit(uid: str, stage: str, fail: bool) -> dict:
        return {"id": uid, "stage": stage, "setting": "VBN", "row": uid, "phase": "o0.05",
                "commands_sha256": f"h{uid}", "base_pass": True, "treatment_fail": fail,
                "layer": "N", "job": {"case": uid, "setting": "VBN"}}

    stages = {stage: {"units": [unit(f"{stage}0", stage, stage == "C-J")],
                      "basis": {"failures": [], "setting_defects": [], "not_judgeable": []}}
              for stage in rules.STAGES}
    units = [u for stage in stages.values() for u in stage["units"]]
    document = {"jobs": [{"case": "C-S0", "setting": "VBN"}],
                "expected": {"unit_matches": 2, "by_stage": {}}}
    ids, defect = ed8.census_selection(units, document)
    assert ids == ["C-S0"] and defect.startswith("selection keys:")
    outcome = ed8.census_outcome(stages, ids)
    outcome["basis"]["setting_defects"].append(defect)
    assert rules.status_of(outcome["basis"]) == "failed"
    assert outcome["basis"]["setting_defects"] == [defect]
