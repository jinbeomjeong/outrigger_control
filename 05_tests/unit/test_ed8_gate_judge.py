"""Synthetic tests of the edition 8 step 4 gate judges (``jp3_ed8_gate_judge.py``; spec v8 12
P8-0, P8-1, P8-5, P8-8, P8-15, P8-16). The lines have the producers' shapes (``ed8_probe``
block, ``job``, ``commands_sha256``, the line records) but every value is made here."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED_DIR = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED_DIR) not in sys.path:
    sys.path.insert(0, str(COUPLED_DIR))

import jp3_ed8_gate_judge as gate  # noqa: E402


def sha(text: str) -> str:
    return (text * 64)[:64] if len(text) == 1 else f"{text:0>64}"[-64:]


def probe_line(arm: str, index: int, *, plant: str = "M", commands: str | None = None,
               scales: list | None = None, extended: bool = False, waivers: int = 0,
               with_records: bool = True) -> dict:
    line = {"job": {"case": f"R{index}", "offset_s": 0.05, "setting": f"P8-{plant}-{arm}",
                    "mask": "0xFF", "t4h_dir": "x"},
            gate.PROBE_BLOCK: {"arm": arm, "plant": plant},
            "commands_sha256": commands or sha(f"c{index}"),
            "t4h_file": f"R{index}_{arm}.npz"}
    if with_records:
        line[gate.PROBE_STIFFNESS_RECORD_KEY] = [{"twist_stiffness_scale": value}
                                                 for value in (scales or [1.0, None])]
        line[gate.ED8_RECORD_KEY] = {
            "reapproach_runs": [{"short_run_extended": extended}],
            "twist_waiver": {"n_waiver_done": waivers, "n_waiver_periods": waivers}}
    return line


def pair_rows(part: str, count: int, **on_options) -> list[dict]:
    on_arm, off_arm = gate.ARM_PAIRS[part]
    rows = []
    for index in range(count):
        rows.append(probe_line(on_arm, index, **on_options))
        rows.append(probe_line(off_arm, index))
    return rows


def no_meta(line, key):
    return line.get(key)


# ------------------------------------------------------------------------------ P8-0
def p80_rows(count: int = gate.P80_LINES, *, prefix: str = "c") -> list[dict]:
    return [{"job": {"case": f"R{i}", "setting": "P7-M-a2", "mask": "0xF"},
             "commands_sha256": sha(f"{prefix}{i}")} for i in range(count)]


def test_p80_equal_passes_and_a_difference_fails() -> None:
    assert gate.judge_p80(p80_rows(), p80_rows())["status"] == "pass"
    rows = p80_rows()
    rows[3]["commands_sha256"] = sha("other")
    report = gate.judge_p80(rows, p80_rows())
    assert report["status"] == "failed" and len(report["differing"]) == 1


def test_p80_missing_error_or_extra_line_fails() -> None:
    assert gate.judge_p80(p80_rows()[:-1], p80_rows())["status"] == "failed"
    rows = p80_rows()
    rows[0] = {"job": rows[0]["job"], "error": "boom"}
    assert gate.judge_p80(rows, p80_rows())["status"] == "failed"
    extra = p80_rows() + [{"job": {"case": "X"}, "commands_sha256": sha("x")}]
    assert gate.judge_p80(extra, p80_rows())["status"] == "failed"


def test_p80_reference_of_another_size_is_a_setting_defect() -> None:
    report = gate.judge_p80(p80_rows(10), p80_rows(10))
    assert report["status"] == "setting_defect"
    assert report["status_basis"]["failures"] == []


# ------------------------------------------------------------------------------ arm pairs
@pytest.mark.parametrize("part", sorted(gate.ARM_PAIRS))
def test_arm_pairs_pass_at_the_minimum(part) -> None:
    report = gate.judge_arm_pairs(part, pair_rows(part, gate.MIN_SAME_PAIRS[part]), no_meta)
    assert report["status"] == "pass"
    assert report["judged_pairs"] == gate.MIN_SAME_PAIRS[part]
    assert report["status_basis"] == {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}


@pytest.mark.parametrize("part", sorted(gate.ARM_PAIRS))
def test_arm_pairs_below_the_minimum_are_not_judgeable(part) -> None:
    report = gate.judge_arm_pairs(part, pair_rows(part, gate.MIN_SAME_PAIRS[part] - 1),
                                  no_meta)
    assert report["status"] == "not_judgeable"
    assert report["status_basis"]["failures"] == []


@pytest.mark.parametrize("part", sorted(gate.ARM_PAIRS))
def test_arm_pairs_judged_pair_with_other_commands_fails(part) -> None:
    rows = pair_rows(part, gate.MIN_SAME_PAIRS[part])
    rows[0]["commands_sha256"] = sha("different")
    report = gate.judge_arm_pairs(part, rows, no_meta)
    assert report["status"] == "failed" and len(report["differing"]) == 1


@pytest.mark.parametrize("part", sorted(set(gate.ARM_PAIRS) - gate.UNREAD_PAIRS_LEFT_OUT))
def test_arm_pairs_without_the_record_are_not_judgeable_never_zero(part) -> None:
    rows = pair_rows(part, gate.MIN_SAME_PAIRS[part] + 3)
    on_arm = gate.ARM_PAIRS[part][0]
    bare = probe_line(on_arm, 999, with_records=False)
    rows += [bare, probe_line(gate.ARM_PAIRS[part][1], 999, with_records=False)]
    report = gate.judge_arm_pairs(part, rows, no_meta)
    assert report["status"] == "not_judgeable" and len(report["unread"]) == 1


def r79_probe_line(arm: str, index: int, folder: Path | None = None) -> dict:
    """The ed8_probe r79 line form (audit B-1): a job of ``r79_key`` and ``setting`` only, no
    edition 8 record on the line, the T4h in an ``r79_<setting>`` sub-folder."""
    return {"job": {"r79_key": f"cand=current#L2|s40|g6|{50 + index}|ref|J1|top|Fs0",
                    "setting": f"P8-KM0-{arm}"},
            gate.PROBE_BLOCK: {"arm": arm, "plant": "KM0"},
            "commands_sha256": sha(f"r{index}"), "t4h_file": f"r79_{index}_{arm}.npz"}


def p815_rows_with_r79(vbm_pairs: int) -> list[dict]:
    rows = pair_rows("p815", vbm_pairs)
    for index in range(4):
        rows += [r79_probe_line("a8", index), r79_probe_line("a8_l2_off", index)]
    return rows


def test_b1_p815_r79_pairs_are_left_out_and_recorded(tmp_path: Path) -> None:
    rows_path = tmp_path / "p815.jsonl"
    folder = tmp_path / "p815_t4h" / "r79_VBKM0"  # the r79 sub-folder: never read as a record
    folder.mkdir(parents=True)
    report = gate.judge_arm_pairs("p815", p815_rows_with_r79(23), gate.line_lookup(rows_path))
    assert report["status"] == "pass" and report["judged_pairs"] == 23
    assert len(report["unread"]) == 4
    assert report["record_failures"] == ["(1) 3.8 record key missing: 4 pairs left out of the "
                                         "judged pairs"]
    assert report["status_basis"] == {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}


def test_b1_p815_needs_20_pairs_after_the_r79_pairs_are_left_out() -> None:
    report = gate.judge_arm_pairs("p815", p815_rows_with_r79(19), no_meta)
    assert report["status"] == "not_judgeable"
    assert report["status_basis"]["not_judgeable"] == ["p815: 19 judged pairs < 20"]


def test_p85_other_scales_are_not_judged_pairs() -> None:
    rows = pair_rows("p85", 20)
    rows[0][gate.PROBE_STIFFNESS_RECORD_KEY][0]["twist_stiffness_scale"] = 1.0 + 2 ** -52
    rows[0]["commands_sha256"] = sha("different")  # not judged: the scales differ by one bit
    report = gate.judge_arm_pairs("p85", rows, no_meta)
    assert report["judged_pairs"] == 19 and report["status"] == "pass"


def test_p85_round_count_difference_is_not_the_same() -> None:
    rows = pair_rows("p85", 16)
    rows[0][gate.PROBE_STIFFNESS_RECORD_KEY].append({"twist_stiffness_scale": None})
    assert gate.judge_arm_pairs("p85", rows, no_meta)["judged_pairs"] == 15


def test_p88_extended_on_arm_lines_are_not_judged() -> None:
    rows = pair_rows("p88", 6)
    rows[0][gate.ED8_RECORD_KEY]["reapproach_runs"][0]["short_run_extended"] = True
    rows[0]["commands_sha256"] = sha("different")
    report = gate.judge_arm_pairs("p88", rows, no_meta)
    assert report["judged_pairs"] == 5 and report["status"] == "pass"


def test_p815_waiver_used_lines_are_not_judged() -> None:
    rows = pair_rows("p815", 21)
    rows[0][gate.ED8_RECORD_KEY]["twist_waiver"] = {"n_waiver_done": 0, "n_waiver_periods": 1}
    rows[0]["commands_sha256"] = sha("different")
    report = gate.judge_arm_pairs("p815", rows, no_meta)
    assert report["judged_pairs"] == 20 and report["status"] == "pass"


@pytest.mark.parametrize("value", [1.0, "0", True])
def test_p815_waiver_count_that_is_not_an_integer_is_a_setting_defect(value) -> None:
    # user decision 2026-11-27 (audit M'-2): present but not an integer = setting defect
    rows = pair_rows("p815", 21)
    rows[0][gate.ED8_RECORD_KEY]["twist_waiver"] = {"n_waiver_done": value,
                                                    "n_waiver_periods": 0}
    report = gate.judge_arm_pairs("p815", rows, no_meta)
    assert report["status"] == "setting_defect" and len(report["malformed"]) == 1
    assert report["unread"] == [] and report["record_failures"] == []


@pytest.mark.parametrize("waiver", [{"n_waiver_done": None, "n_waiver_periods": 0},
                                    {"n_waiver_periods": 0}])
def test_p815_waiver_count_missing_is_left_out(waiver) -> None:
    # B-1 (가) / M'-2: a missing count is never read as "no waiver"; the pair is left out
    rows = pair_rows("p815", 21)
    rows[0][gate.ED8_RECORD_KEY]["twist_waiver"] = dict(waiver)
    report = gate.judge_arm_pairs("p815", rows, no_meta)
    assert report["judged_pairs"] == 20 and len(report["unread"]) == 1
    assert report["record_failures"] and report["status"] == "pass"
    rows = pair_rows("p815", 20)
    rows[0][gate.ED8_RECORD_KEY]["twist_waiver"] = dict(waiver)
    assert gate.judge_arm_pairs("p815", rows, no_meta)["status"] == "not_judgeable"


def test_arm_pair_with_a_missing_arm_is_a_setting_defect() -> None:
    rows = pair_rows("p88", 6)[:-1]
    report = gate.judge_arm_pairs("p88", rows, no_meta)
    assert report["status"] == "setting_defect" and report["pairing_problems"]


def test_line_lookup_reads_the_t4h_meta(tmp_path: Path) -> None:
    rows_path = tmp_path / "p815.jsonl"
    folder = tmp_path / "p815_t4h"
    folder.mkdir()
    line = probe_line("a8", 1, with_records=False)
    meta = {gate.ED8_RECORD_KEY: {"twist_waiver": {"n_waiver_done": 0,
                                                   "n_waiver_periods": 0}}}
    np.savez(folder / line["t4h_file"], meta_json=np.array(json.dumps(meta)))
    lookup = gate.line_lookup(rows_path)
    assert gate.has_no_waiver(line, lookup) is True
    assert lookup({"t4h_file": "absent.npz"}, gate.ED8_RECORD_KEY) is None


# ------------------------------------------------------------------------------ P8-1
def t8_rows(jobs: list[dict], *, fallback_case: str | None = None) -> list[dict]:
    rows = []
    for job in jobs:
        for setting in gate.T8_SETTINGS:
            names = ["WARN_ROD_PRESSURE_FALLBACK"] if job["case"] == fallback_case else []
            rows.append({"job": {**job, "setting": setting, "mask": "0xF"},
                         "commands_sha256": sha(job["case"]), "event_names": names,
                         "events": []})
    return rows


def test_t8_pass_fail_and_fallback_record() -> None:
    jobs = [{"case": f"R{i}", "eps": 0.0} for i in range(22)]
    assert gate.judge_t8(t8_rows(jobs), jobs)["status"] == "pass"
    rows = t8_rows(jobs, fallback_case="R0")
    rows[0]["commands_sha256"] = sha("other")  # the fallback pair is a record only
    report = gate.judge_t8(rows, jobs)
    assert report["status"] == "pass" and report["fallback_pairs_record"] == ["R0"]
    rows = t8_rows(jobs)
    rows[2]["commands_sha256"] = sha("other")
    assert gate.judge_t8(rows, jobs)["status"] == "failed"


def test_t8_missing_line_or_event_key_is_not_judgeable() -> None:
    jobs = [{"case": f"R{i}", "eps": 0.0} for i in range(3)]
    assert gate.judge_t8(t8_rows(jobs)[:-1], jobs)["status"] == "not_judgeable"
    rows = t8_rows(jobs)
    del rows[0]["events"]
    assert gate.judge_t8(rows, jobs)["status"] == "not_judgeable"
    assert gate.judge_t8([], [])["status"] == "not_judgeable"


# ------------------------------------------------------------------------------ main
def write_step(tmp_path: Path, rows: list[dict], *, commit: str = gate.RUN_COMMIT,
               clean: bool = True) -> tuple[Path, Path]:
    folder = tmp_path / "runs" / "impl_p88_a1"
    folder.mkdir(parents=True)
    rows_path = folder / "p88.jsonl"
    rows_path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    done = tmp_path / "runs" / "impl_p88.done"
    done.write_text(json.dumps({"exit_code": 0, "commit": commit, "folder": str(folder),
                                "codes": {"identity_end": {"head": commit,
                                                           "is_clean": clean}}}),
                    encoding="utf-8")
    return rows_path, done


def run_main(tmp_path: Path, monkeypatch, rows: list[dict], **step) -> tuple[int, dict]:
    rows_path, done = write_step(tmp_path, rows, **step)
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)  # the inputs are not relative to the current folder
    out = tmp_path / "report.json"
    code = gate.main(["p88", "--rows", str(rows_path), "--step-done", str(done),
                      "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_main_end_to_end_pass(tmp_path: Path, monkeypatch) -> None:
    code, report = run_main(tmp_path, monkeypatch, pair_rows("p88", 6))
    assert code == gate.EXIT_PASS and report["status"] == "pass"
    assert report["status_basis"] == {"failures": [], "setting_defects": [],
                                      "not_judgeable": []}
    assert report["inputs"]["rows"]["run_commit"] == gate.RUN_COMMIT


def test_main_end_to_end_failure(tmp_path: Path, monkeypatch) -> None:
    rows = pair_rows("p88", 6)
    rows[0]["commands_sha256"] = sha("different")
    code, report = run_main(tmp_path, monkeypatch, rows)
    assert code == gate.EXIT_FAILED and report["status"] == "failed"


def test_main_other_commit_is_a_setting_defect(tmp_path: Path, monkeypatch) -> None:
    code, report = run_main(tmp_path, monkeypatch, pair_rows("p88", 6), commit="0" * 40)
    assert code == gate.EXIT_STOP and report["status"] == "setting_defect"
    assert report["status_basis"]["failures"] == []


def test_main_unclean_end_identity_is_a_setting_defect(tmp_path: Path, monkeypatch) -> None:
    code, report = run_main(tmp_path, monkeypatch, pair_rows("p88", 6), clean=False)
    assert code == gate.EXIT_STOP and report["status"] == "setting_defect"


def test_main_without_step_done_is_not_judgeable(tmp_path: Path, monkeypatch) -> None:
    rows_path, _ = write_step(tmp_path, pair_rows("p88", 6))
    out = tmp_path / "report.json"
    code = gate.main(["p88", "--rows", str(rows_path), "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert code == gate.EXIT_STOP and report["status"] == "not_judgeable"


def test_main_refuses_an_existing_out(tmp_path: Path) -> None:
    out = tmp_path / "report.json"
    out.write_text("{}", encoding="utf-8")
    code = gate.main(["p88", "--rows", "x", "--out", str(out)])
    assert code == gate.EXIT_STOP and out.read_text(encoding="utf-8") == "{}"


def test_main_unexpected_exception_is_a_tool_error(tmp_path: Path, monkeypatch) -> None:
    def boom(args):
        raise RuntimeError("unexpected")

    monkeypatch.setattr(gate, "run_command", boom)
    out = tmp_path / "report.json"
    assert gate.main(["p88", "--rows", "x", "--out", str(out)]) == gate.EXIT_ERROR
    assert not out.exists()


def test_main_help_is_not_a_failure(capsys) -> None:
    assert gate.main(["--help"]) == gate.EXIT_PASS
    assert gate.main(["nope"]) == gate.EXIT_STOP
