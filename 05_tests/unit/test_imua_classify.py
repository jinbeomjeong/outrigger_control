"""4.2 classification of A-type grade worsening (``imua_classify``, P-7 part 1).

* the E-2 signature on a synthetic record: holds, each criterion (i) .. (vi) failing on its own,
  NaN and missing arrays not evaluable, no READY loss not a target;
* E-1 / E-3 / E-4 / E-5 / E-6 signatures and the five-condition combination in the rules' order;
* the CLI (``signature`` on a written record; ``controls`` refusing an existing ``--out``) and,
  with the stored confirmation records (main checkout ``06_analysis``), the 4.2 end controls run
  end to end from another working folder (13 controls, all as expected).
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED) not in sys.path:
    sys.path.insert(0, str(COUPLED))

import imua_classify as ic  # noqa: E402

DATA_ROOT = Path(os.environ.get("IMUA_DATA_ROOT", str(ROOT)))
"""Folder holding ``06_analysis/03_hydraulic/coupled/v5/imua_check*`` (the main checkout; a
worktree has none: give it with ``IMUA_DATA_ROOT``)."""
HAS_STORED = (DATA_ROOT / ic.A2_DIR / "imua_check_A2_t4h").is_dir()
PERIOD_S = 0.1


def synthetic_record(**changes) -> ic.Record:
    """A record whose E-2 signature holds: DONE at 10 s, READY at 20 s, LEVEL at 21 s."""
    t_s = np.round(np.arange(0.0, 25.0, PERIOD_S), 3)
    phase = np.full(t_s.size, "level", dtype="<U8")
    phase[(t_s >= 10.0) & (t_s < 12.0)] = "done"
    phase[(t_s >= 12.0) & (t_s < 20.0)] = "probe"
    phase[(t_s >= 20.0) & (t_s < 21.0)] = "ready"
    true_rad = np.zeros((t_s.size, 2))
    true_rad[t_s >= 15.0, 1] = math.radians(0.08)  # the probe moves the body 0.08 deg
    filtered = np.zeros((t_s.size, 2))
    filtered[t_s >= 21.0 - 1e-9, 1] = 0.07
    reading_t = np.round(np.arange(0.0, 25.0, 0.01), 3)
    reading_true = np.zeros((reading_t.size, 2))
    reading_true[reading_t >= 15.0, 1] = math.radians(0.08)
    arrays = {"attitude_filtered_deg": filtered, "attitude_true_rad": true_rad,
              "inclinometer_t_s": reading_t, "inclinometer_rad": reading_true + 1e-5,
              "attitude_true_at_inclinometer_rad": reading_true,
              "true_force_min_N": np.full((t_s.size, 4), 60e3)}
    record = ic.Record("synthetic", t_s, phase, arrays, [(20.5, "INFO_x")], ic.F_MIN_N)
    return replace(record, **changes)


def with_array(record: ic.Record, name: str, values) -> ic.Record:
    return replace(record, arrays={**record.arrays, name: values})


# --- E-2 ------------------------------------------------------------------------------------
def test_e2_holds_on_the_synthetic_record() -> None:
    result = ic.e2_signature(synthetic_record())
    assert result.status is ic.Signature.HOLDS, result
    assert result.values["gap_s"] == pytest.approx(1.0)
    assert result.values["t_D_s"] == pytest.approx(10.0)
    assert result.values["probe_change_deg"] == pytest.approx(0.08)


def _failed(record: ic.Record) -> list[str]:
    result = ic.e2_signature(record)
    assert result.status is ic.Signature.FAILS, result
    return result.failed


def test_each_e2_criterion_fails_on_its_own() -> None:
    record = synthetic_record()
    late = record.phase.copy()
    late[(record.t_s >= 21.0) & (record.t_s < 24.0)] = "ready"  # READY -> LEVEL at 24 s
    assert _failed(replace(record, phase=late)) == ["i_gap"]
    low_filter = record.arrays["attitude_filtered_deg"] * 0.5
    assert _failed(with_array(record, "attitude_filtered_deg", low_filter)) == ["ii_filtered"]
    assert _failed(with_array(record, "attitude_true_rad",
                              np.zeros_like(record.arrays["attitude_true_rad"]))) == [
        "iii_probe_change"]
    off = record.arrays["inclinometer_rad"] + math.radians(0.05)
    assert _failed(with_array(record, "inclinometer_rad", off)) == ["iv_inclinometer_error"]
    weak = np.full_like(record.arrays["true_force_min_N"], ic.F_MIN_N + 7000.0)
    assert _failed(with_array(record, "true_force_min_N", weak)) == ["v_force"]
    for event in ("relevel_predicted:FL", "probe_aborted_low_load:RR", "WARN_SUPPORT_CHANGED:x",
                  "target_changed"):
        assert _failed(ic.with_event(record, 19.6, event)) == ["vi_events"]
    assert _failed(ic.with_event(record, 11.0, "leg_reapproach_start:FL")) == ["vi_events"]
    # outside the windows the events do not count
    assert ic.e2_signature(ic.with_event(record, 19.4, "relevel_predicted:FL")).status is (
        ic.Signature.HOLDS)
    assert ic.e2_signature(ic.with_event(record, 9.9, "leg_reapproach_start:FL")).status is (
        ic.Signature.HOLDS)


def test_e2_is_not_evaluable_without_arrays_or_with_nan() -> None:
    record = synthetic_record()
    no_arrays = replace(record, arrays={})
    assert ic.e2_signature(no_arrays).status is ic.Signature.NOT_EVALUABLE
    force = record.arrays["true_force_min_N"].copy()
    force[205, 2] = np.nan
    assert ic.e2_signature(with_array(record, "true_force_min_N", force)).status is (
        ic.Signature.NOT_EVALUABLE)
    readings = record.arrays["inclinometer_t_s"] + 100.0  # no reading near t_L
    assert ic.e2_signature(with_array(record, "inclinometer_t_s", readings)).status is (
        ic.Signature.NOT_EVALUABLE)


def test_e2_window_conditions_of_revision_11() -> None:
    """4.2.1 (iv): exactly 21 readings in t_L +- 0.1 s; (vi): the event window must end inside
    the record. Either missing is 'not evaluable', never a pass."""
    record = synthetic_record()
    result = ic.e2_signature(record)
    assert result.values["n_inclinometer_readings"] == ic.E2_INCLINOMETER_READINGS
    reading_t = record.arrays["inclinometer_t_s"]
    keep = np.abs(reading_t - 21.05) > 1e-6  # drop one 10 ms reading inside the window
    thinned = replace(record, arrays={
        **record.arrays,
        **{name: record.arrays[name][keep] for name in
           ("inclinometer_t_s", "inclinometer_rad", "attitude_true_at_inclinometer_rad")}})
    short = ic.e2_signature(thinned)
    assert short.status is ic.Signature.NOT_EVALUABLE
    assert short.values["n_inclinometer_readings"] == 20
    cut = record.t_s <= 21.4 + 1e-9  # the record ends 0.4 s after t_L
    ended = replace(record, t_s=record.t_s[cut], phase=record.phase[cut], arrays={
        name: (values if name.startswith(("inclinometer", "attitude_true_at"))
               else values[cut]) for name, values in record.arrays.items()})
    late = ic.e2_signature(ended)
    assert late.status is ic.Signature.NOT_EVALUABLE and "after the record" in late.note
    exact = record.t_s <= 21.5 + 1e-9  # t_L + 0.5 s is the last period: evaluable
    at_end = replace(record, t_s=record.t_s[exact], phase=record.phase[exact], arrays={
        name: (values if name.startswith(("inclinometer", "attitude_true_at"))
               else values[exact]) for name, values in record.arrays.items()})
    assert ic.e2_signature(at_end).status is ic.Signature.HOLDS


def test_e2_not_evaluable_wins_over_failures_and_lists_every_reason() -> None:
    """Revision 12 order: no target -> not evaluable (whatever (i) .. (vi) give) -> holds /
    fails; every not-evaluable reason is recorded."""
    record = synthetic_record()
    late = record.phase.copy()
    late[(record.t_s >= 21.0) & (record.t_s < 24.0)] = "ready"  # (i) fails: gap 4 s
    force = record.arrays["true_force_min_N"].copy()
    force[205, 0] = np.nan  # a NaN in the (v) window
    both = replace(with_array(record, "true_force_min_N", force), phase=late)
    result = ic.e2_signature(both)
    assert result.status is ic.Signature.NOT_EVALUABLE and result.failed == []
    assert result.values["not_evaluable_reasons"] == ["NaN in min_true_force_N"]
    no_done = record.phase.copy()
    no_done[no_done == "done"] = "level"
    cut = record.t_s <= 21.3 + 1e-9  # and the event window ends after the record
    several = replace(record, t_s=record.t_s[cut], phase=no_done[cut], arrays={
        name: (values if name.startswith(("inclinometer", "attitude_true_at"))
               else values[cut]) for name, values in record.arrays.items()})
    reasons = ic.e2_signature(several).values["not_evaluable_reasons"]
    assert reasons[:2] == ["no DONE before the last READY",
                           "event window t_L + 0.5 s ends after the record"]
    no_arrays = ic.e2_signature(replace(record, arrays={}))
    assert no_arrays.values["not_evaluable_reasons"][0].startswith("no arrays")
    no_target = record.phase.copy()
    no_target[record.t_s >= 20.0] = "ready"
    assert ic.e2_signature(replace(record, phase=no_target, arrays={})).status is (
        ic.Signature.NOT_TARGET)  # no target comes before missing arrays


def test_a_line_that_keeps_ready_is_no_e2_target() -> None:
    record = synthetic_record()
    kept = record.phase.copy()
    kept[record.t_s >= 20.0] = "ready"
    assert ic.e2_signature(replace(record, phase=kept)).status is ic.Signature.NOT_TARGET
    # a READY loss followed by a new READY that lasts: the last entry has no loss
    again = record.phase.copy()
    again[record.t_s >= 23.0] = "ready"
    assert ic.e2_signature(replace(record, phase=again)).status is ic.Signature.NOT_TARGET


# --- other signatures and the combination -------------------------------------------------
def test_e1_signature_and_its_cap() -> None:
    result, size_ok = ic.e1_signature(a_first_ready_s=125.0, pair_first_ready_s=100.0,
                                      line_limit_s=120.0, setting="V0")
    assert result.status is ic.Signature.HOLDS and size_ok
    _, size_ok = ic.e1_signature(a_first_ready_s=135.0, pair_first_ready_s=100.0,
                                 line_limit_s=120.0, setting="V0")
    assert not size_ok
    _, size_ok = ic.e1_signature(a_first_ready_s=135.0, pair_first_ready_s=100.0,
                                 line_limit_s=120.0, setting="VB")
    assert size_ok
    no_ready, size_ok = ic.e1_signature(a_first_ready_s=None, pair_first_ready_s=100.0,
                                        line_limit_s=120.0, setting="VB")
    assert no_ready.status is ic.Signature.HOLDS and not size_ok  # +inf delay
    late_pair, _ = ic.e1_signature(a_first_ready_s=130.0, pair_first_ready_s=121.0,
                                   line_limit_s=120.0, setting="VB")
    assert late_pair.status is ic.Signature.FAILS


def test_e1_disclosure_splits_size_exceeded_by_a_ready() -> None:
    """Revision 12 Q-U7: 'size exceeded' with a measured delay and without A READY (+inf, the
    end reason recorded) are separate cells; the classification inputs are unchanged."""
    cases = (
        ({"a_first_ready_s": 125.0}, ic.E1Disclosure.WITHIN_CAP, True),
        ({"a_first_ready_s": 135.0}, ic.E1Disclosure.EXCEEDED_MEASURED, True),
        ({"a_first_ready_s": None, "a_end_reason": ic.E1_END_TIME_LIMIT},
         ic.E1Disclosure.EXCEEDED_NO_READY, False),
    )
    for extra, cell, has_ready in cases:
        result, size_ok = ic.e1_signature(pair_first_ready_s=100.0, line_limit_s=120.0,
                                          setting="V0", **extra)
        assert ic.e1_disclosure(result, size_ok) is cell
        assert result.values["a_has_ready"] is has_ready
    no_ready, _ = ic.e1_signature(a_first_ready_s=None, pair_first_ready_s=100.0,
                                  line_limit_s=120.0, setting="V0",
                                  a_end_reason="FAULT_HEAD_PRESSURE:RL")
    assert no_ready.values["a_end_reason"] == "FAULT_HEAD_PRESSURE:RL"
    assert math.isinf(no_ready.values["delay_s"])
    late_pair, size_ok = ic.e1_signature(a_first_ready_s=130.0, pair_first_ready_s=121.0,
                                         line_limit_s=120.0, setting="VB")
    assert ic.e1_disclosure(late_pair, size_ok) is None


def test_e3_e4_e5_e6_signatures() -> None:
    record = synthetic_record(events=[(30.0, "FAULT_LIFT_STROKE_LIMIT:soil:FL")])
    assert ic.e3_signature(record, a_has_ready=False, pair_has_ready=True).status is (
        ic.Signature.HOLDS)
    assert ic.e3_signature(record, a_has_ready=True, pair_has_ready=True).failed == [
        "a_no_ready"]
    result, size_ok = ic.e4_signature(a_e5_s=20.0, pair_e5_s=10.0)
    assert result.status is ic.Signature.HOLDS and size_ok
    assert not ic.e4_signature(a_e5_s=30.0, pair_e5_s=10.0)[1]
    assert ic.e4_signature(a_e5_s=None, pair_e5_s=10.0)[0].status is ic.Signature.NOT_EVALUABLE
    pair = [(5.0, "WARN_SUPPORT_CHANGED:rise")]
    assert ic.e5_signature([], pair).status is ic.Signature.HOLDS
    assert ic.e5_signature(pair, pair).status is ic.Signature.FAILS
    fault = synthetic_record(events=[(22.0, "FAULT_HEAD_PRESSURE:RL"),
                                     (22.0, "INFO_HEAD_PRESSURE_FAULT_REASON:RL:D1_step")])
    assert ic.e6_signature(fault, []).status is ic.Signature.HOLDS
    assert ic.e6_signature(fault, [(3.0, "FAULT_HEAD_PRESSURE:RL")]).status is (
        ic.Signature.FAILS)
    early = synthetic_record(events=[(0.0, "FAULT_HEAD_PRESSURE:RL"),
                                     (0.0, "INFO_HEAD_PRESSURE_FAULT_REASON:RL:D1_step")])
    early_phase = early.phase.copy()
    early_phase[:5] = "touch"
    assert ic.e6_signature(replace(early, phase=early_phase), []).status is ic.Signature.FAILS


def _write_gate_ids(path: Path, document: dict, *, crlf: bool = False) -> str:
    text = json.dumps(document, indent=1) + "\n"
    raw = (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def test_gate_ids_file_is_read_with_its_sha_and_checked(tmp_path) -> None:
    document = ic.gate_ids_template()
    document["bundles"]["H-1"]["E-2"] = ["H-R_end_attitude", "H-S_P3-1"]
    path = tmp_path / "imua_gate_ids.json"
    digest = _write_gate_ids(path, document)
    gate_ids = ic.load_gate_ids(path, digest)
    assert ic.gate_in_family(gate_ids, "H-1", "E-2", "H-S_P3-1")
    assert not ic.gate_in_family(gate_ids, "H-1", "E-1", "H-S_P3-1")  # explicit empty cell
    with pytest.raises(KeyError):
        ic.gate_in_family(gate_ids, "H-2", "E-2", "x")  # outside the grid: an error
    with pytest.raises(ic.GateIdsError, match="sha256"):
        ic.load_gate_ids(path, "0" * 64)
    bad_cases = [
        ({**document, "form": "x"}, "form"),
        ({**document, "bundles": {k: v for k, v in document["bundles"].items() if k != "C-5"}},
         "bundles"),
        ({**document, "bundles": {**document["bundles"], "H-3": {"E-1": []}}}, "H-3"),
        ({**document, "bundles": {**document["bundles"],
                                  "H-4": {**document["bundles"]["H-4"], "E-1": ["a", "a"]}}},
         "unique"),
    ]
    for index, (bad, message) in enumerate(bad_cases):
        bad_path = tmp_path / f"bad{index}.json"
        with pytest.raises(ic.GateIdsError, match=message):
            ic.load_gate_ids(bad_path, _write_gate_ids(bad_path, bad))
    crlf_path = tmp_path / "crlf.json"
    with pytest.raises(ic.GateIdsError, match="CR"):
        ic.load_gate_ids(crlf_path, _write_gate_ids(crlf_path, document, crlf=True))


def test_gate_ids_cli(tmp_path, capsys) -> None:
    out = tmp_path / "imua_gate_ids.json"
    assert ic.main(["gate-ids-template", "--out", str(out)]) == 0
    assert b"\r" not in out.read_bytes()
    assert ic.main(["gate-ids-template", "--out", str(out)]) == 2  # never overwritten
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    assert ic.main(["check-gate-ids", str(out), "--sha256", digest]) == 0
    assert ic.main(["check-gate-ids", str(out), "--sha256", "1" * 64]) == 2
    capsys.readouterr()


def test_classify_follows_the_rules_order() -> None:
    base = ic.WorsenedLine("E-2", "passed", True, ic.Signature.HOLDS, None, True)
    assert ic.classify(base) is ic.Reason.EXPLAINED
    cases = [
        (replace(base, pair_status="not_judgeable"), ic.Reason.PAIR_NOT_JUDGEABLE),
        (replace(base, pair_status="not_passed", gate_in_family=False),
         ic.Reason.PAIR_NOT_PASSED),
        (replace(base, gate_in_family=False, signature=ic.Signature.FAILS),
         ic.Reason.OUTSIDE_GATE),
        (replace(base, signature=ic.Signature.NOT_EVALUABLE), ic.Reason.SIGNATURE_NOT_EVALUABLE),
        (replace(base, signature=ic.Signature.FAILS, size_ok=False), ic.Reason.NO_SIGNATURE),
        (replace(base, signature=ic.Signature.NOT_TARGET), ic.Reason.NO_SIGNATURE),
        (replace(base, size_ok=False, in_opportunity=False), ic.Reason.SIZE_EXCEEDED),
        (replace(base, in_opportunity=False), ic.Reason.OUTSIDE_OPPORTUNITY),
        (replace(base, in_opportunity=None), ic.Reason.OPPORTUNITY_UNDEFINED),
        (replace(base, e_item="E-1", in_opportunity=None), ic.Reason.EXPLAINED),
    ]
    for line, reason in cases:
        assert ic.classify(line) is reason, line


# --- CLI ----------------------------------------------------------------------------------
def _write_record(path: Path, record: ic.Record) -> None:
    np.savez_compressed(path, t_s=record.t_s, phase=record.phase,
                        meta_json=np.array(json.dumps({"events": record.events,
                                                       "F_min_N": record.F_min_N})),
                        **record.arrays)


def test_signature_command_reads_a_written_record(tmp_path, capsys) -> None:
    path = tmp_path / "r.npz"
    _write_record(path, synthetic_record())
    assert ic.main(["signature", str(path)]) == 0
    line = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert line["status"] == "holds"


def test_controls_refuse_an_existing_out_and_missing_records(tmp_path, capsys) -> None:
    out = tmp_path / "controls.json"
    out.write_text("{}", encoding="utf-8")
    assert ic.main(["controls", "--data-root", str(tmp_path), "--out", str(out)]) == 2
    assert ic.main(["controls", "--data-root", str(tmp_path),
                    "--out", str(tmp_path / "new.json")]) == 2
    assert not (tmp_path / "new.json").exists()
    assert ic.main(["controls"]) == 2


@pytest.mark.skipif(not HAS_STORED, reason="stored confirmation records not present "
                    "(give the main checkout with IMUA_DATA_ROOT)")
def test_controls_end_to_end_on_the_stored_records(tmp_path) -> None:
    out = tmp_path / "out" / "controls.json"
    done = subprocess.run(
        [sys.executable, "-I", "-B", str(COUPLED / "imua_classify.py"), "controls",
         "--data-root", str(DATA_ROOT), "--out", str(out)],
        cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    summary = json.loads(done.stdout.strip().splitlines()[-1])
    assert summary == {"status": "ok", "controls": 13, "mismatches": 0, "out": str(out)}
    report = json.loads(out.read_text(encoding="utf-8"))
    groups = [control["group"] for control in report["controls"]]
    assert groups.count("positive") == 5 and groups.count("negative_1") == 5
    assert groups.count("negative_2") == 1 and groups.count("not_evaluable") == 2
    assert all(control["as_expected"] for control in report["controls"])
