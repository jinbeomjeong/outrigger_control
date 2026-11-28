"""TA path 1 (P1A): the v5 paper A-type mode of the path 1 judge tools.

Rules draft ``v5paper_imua_rules_draft_r11.md`` (revision 12 keeps 3.3.1) [정의 A-1] .. [A-5]:
``imua_judge_mode`` readers, ``resume4368_judge`` ``head-check --allowed-src-changes`` and the
``imua`` mode of ``r4-inputs`` / ``r4-lists`` / ``item-list``, the ``u3_judge_4368`` G-2 tags and
blocks, and the ``chrono_bundle_grade_4368`` C-5 row checks. Synthetic inputs only (producer
form of rules 2.2: D-1 line top level, U-3 / U-6 ``v5``, Chrono ``controller_meta``); every
``main`` call runs with the working directory outside the inputs. No harness, Chrono or judgement
run of stored results.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
CHRONO = ROOT / "04_scripts" / "02_chrono"
SCRIPTS = ROOT / "06_analysis" / "02_control" / "verif_matrix" / "scripts"
for _path in (COUPLED, CHRONO, SCRIPTS, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import chrono_bundle_grade_4368 as grade  # noqa: E402
import imua_judge_mode as imua  # noqa: E402
import judge4368_common as common  # noqa: E402
import resume4368_judge as judge  # noqa: E402
import u3_judge_4368 as u3j  # noqa: E402
import u3_judge_k1 as k1  # noqa: E402

HARNESS_C2 = {"model": "inclinometer", "gains_preset": "v5_A", "Kp_1_s": 0.1,
              "sensor": {"delay_s": 0.02, "bessel_hz": 1.0}, "raw_imu": "harness"}
HARNESS_IND = {**HARNESS_C2, "controller": "IND (C8 constants)"}
CHRONO_C2 = {**HARNESS_C2, "raw_imu": "chrono truth"}
V0_TAG, VB_TAG = "final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1_IMUA"
U6_TAGS = {"C2": VB_TAG, "ABL": "ABL_LAS_K1_IMUA", "IND": "IND_IMUA", "IND_LAS": "IND_LAS_IMUA"}
SRC_FILES = ["03_src/outrigger_sim/control/c2.py", "03_src/outrigger_sim/signals.py"]


def _write(path: Path, document) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".jsonl":
        path.write_text("".join(json.dumps(line) + "\n" for line in document), encoding="utf-8")
    else:
        path.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    return path


def _expected_file(folder: Path, chrono: dict | None = CHRONO_C2) -> Path:
    return _write(folder / "imua_expected_imu_sensor.json",
                  {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": chrono,
                   "rule": "test", "checkout": {"head": None}})


def _allowed_file(folder: Path, text: str) -> Path:
    path = folder / "allowed_src_changes.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return path


# ------------------------------------------------------------------ imua_judge_mode readers
def test_json_values_equal_keeps_booleans_apart_from_numbers() -> None:
    assert imua.json_values_equal({"a": 1, "b": [1.0, None]}, {"b": [1, None], "a": 1.0})
    assert not imua.json_values_equal({"a": True}, {"a": 1})
    assert not imua.json_values_equal({"a": 0}, {"a": False})
    assert not imua.json_values_equal({"a": None}, {"a": 0})
    assert not imua.json_values_equal({"a": 1}, {"a": 1, "b": 2})
    assert not imua.json_values_equal([1, 2], [2, 1])
    assert not imua.json_values_equal({"a": "1"}, {"a": 1})


def test_imu_sensor_problem_missing_extra_key_and_rate_noise() -> None:
    assert imua.imu_sensor_problem({"imu_sensor": dict(HARNESS_C2)}, HARNESS_C2, "harness_c2",
                                   "v5") is None
    assert "missing" in imua.imu_sensor_problem({}, HARNESS_C2, "harness_c2", "v5")
    assert "missing" in imua.imu_sensor_problem(None, HARNESS_C2, "harness_c2", "v5")
    noisy = {**HARNESS_C2, "rate_noise_std": 0.0}
    assert "differs" in imua.imu_sensor_problem({"imu_sensor": noisy}, HARNESS_C2,
                                                "harness_c2", "line")


def test_imu_sensor_cell_by_controller() -> None:
    assert imua.imu_sensor_cell("IND") == imua.imu_sensor_cell("IND_LAS") == "harness_ind"
    assert imua.imu_sensor_cell("C2") == imua.imu_sensor_cell(None) == "harness_c2"


def test_read_expected_imu_sensor_cells(tmp_path: Path) -> None:
    cells = imua.read_expected_imu_sensor(_expected_file(tmp_path, chrono=None))
    assert cells["chrono_c2"] is None and cells["harness_ind"] == HARNESS_IND
    _write(tmp_path / "bad.json", {"harness_c2": HARNESS_C2, "chrono_c2": None})
    with pytest.raises(common.InputError, match="harness_ind"):
        imua.read_expected_imu_sensor(tmp_path / "bad.json")


@pytest.mark.parametrize("text, reason", [
    ("", "empty"),
    ("03_src/b.py\n03_src/a.py\n", "sorted"),
    ("03_src/a.py\n03_src/a.py\n", "repeated"),
    ("03_src/a.py\r\n", "CR"),
    ("03_src/a.py", "final LF"),
    ("03_src/a.py\n\n", "blank"),
    ("04_scripts/a.py\n", "outside"),
    ("03_src\\a.py\n", "backslash"),
])
def test_read_allowed_src_changes_refuses_bad_forms(tmp_path: Path, text: str,
                                                     reason: str) -> None:
    with pytest.raises(common.InputError, match=reason):
        imua.read_allowed_src_changes(_allowed_file(tmp_path, text))


def test_read_allowed_src_changes_reads_the_sorted_list(tmp_path: Path) -> None:
    path = _allowed_file(tmp_path, "".join(f"{name}\n" for name in SRC_FILES))
    assert imua.read_allowed_src_changes(path) == SRC_FILES


# --------------------------------------------------------- head-check --allowed-src-changes
TA, OTHER = "a" * 40, "b" * 40


def _fake_git(changed: list[str], head: str = TA):
    def run(root, *arguments):
        if arguments[0] == "rev-parse":
            return 0, f"{head}\n".encode()
        if arguments[0] == "show":
            return 0, b"same bytes\n"
        if arguments[0] == "diff":
            assert arguments[1:3] == ("--name-only", f"{judge.R2_COMMIT}..{TA}")
            return 0, "".join(f"{name}\n" for name in changed).encode()
        raise AssertionError(arguments)
    return run


def _head_check(tmp_path: Path, monkeypatch, changed: list[str],
                allowed: Path | None) -> tuple[int, dict]:
    monkeypatch.setattr(judge, "_git", _fake_git(changed))
    monkeypatch.chdir(tmp_path.parent)  # (가): the working directory is not the input folder
    argv = ["head-check", "--expect", TA, "--r4", TA, "--files", "x.py"]
    if allowed is not None:
        argv += ["--allowed-src-changes", str(allowed)]
    out = tmp_path / "out" / "head_check.json"
    code = judge.main([*argv, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_head_check_exact_allowed_list_passes(tmp_path: Path, monkeypatch) -> None:
    allowed = _allowed_file(tmp_path, "".join(f"{name}\n" for name in SRC_FILES))
    code, report = _head_check(tmp_path, monkeypatch, SRC_FILES, allowed)
    assert code == 0 and report["markers"] == [] and report["exit_code"] == 0
    assert report["src_params_changed"] == SRC_FILES and report["head"] == TA
    assert report["allowed_src_changes"]["equal_to_changed"] is True


@pytest.mark.parametrize("changed", [
    [*SRC_FILES, "02_params/rexome33.yaml"],  # a change outside the list
    SRC_FILES[:1],  # a listed file that did not change
])
def test_head_check_other_change_set_is_s11(tmp_path: Path, monkeypatch, changed) -> None:
    allowed = _allowed_file(tmp_path, "".join(f"{name}\n" for name in SRC_FILES))
    code, report = _head_check(tmp_path, monkeypatch, changed, allowed)
    assert code == 1 and report["markers"] == ["S-11 (RD-1 4)"]
    assert report["allowed_src_changes"]["equal_to_changed"] is False


def test_head_check_without_the_option_keeps_the_436_8_stop(tmp_path: Path, monkeypatch) -> None:
    code, report = _head_check(tmp_path, monkeypatch, SRC_FILES, None)
    assert code == 1 and report["markers"] == ["S-11 (RD-1 4)"]
    assert "allowed_src_changes" not in report


def test_head_check_bad_list_is_an_input_error(tmp_path: Path, monkeypatch, capsys) -> None:
    allowed = _allowed_file(tmp_path, "03_src/z.py\n03_src/a.py\n")
    monkeypatch.setattr(judge, "_git", _fake_git(SRC_FILES))
    code = judge.main(["head-check", "--expect", TA, "--r4", TA, "--files", "x.py",
                       "--allowed-src-changes", str(allowed), "--out", str(tmp_path / "o.json")])
    assert code == 2
    assert json.loads(capsys.readouterr().out.splitlines()[-1])["exit_code"] == 2


# ------------------------------------------------------------------- r4-inputs, imua mode
def _h1_lines() -> list[dict]:
    lines = []
    for i, setting in enumerate(["V0"] * 434 + ["VB"] * 434):
        lines.append({"controller_tag": V0_TAG if setting == "V0" else VB_TAG,
                      "job": {"setting": setting, "case": f"c{i}"}, "key": f"k{i}",
                      "imu_sensor": HARNESS_C2})
    return lines


def _u3_items(setting: str, n: int) -> dict:
    tag = V0_TAG if setting == "V0" else VB_TAG
    return {"records": [{"id": f"k{i}", "key": f"k{i}", "controller_tag": tag,
                         "v5": {"controller_tag": tag, "imu_sensor": HARNESS_C2}}
                        for i in range(n)]}


def _u6(per_kind: int, controllers=("C2", "ABL", "IND")) -> dict:
    records = []
    for controller in controllers:
        block = HARNESS_IND if controller in ("IND", "IND_LAS") else HARNESS_C2
        records += [{"case": f"{controller}{i}", "controller": controller,
                     "v5": {"controller_tag": U6_TAGS[controller], "imu_sensor": block}}
                    for i in range(per_kind)]
    return {"records": records}


def _imua_layout(root: Path) -> tuple[str, str]:
    """A-type files (2.1 names) under ``root``; returns (--imua-h1, --imua-rerun-dir)."""
    h1 = "06_analysis/02_control/verif_matrix/v5paper_imua/run_abcdef1/h1_d1.jsonl"
    rerun = "06_analysis/02_control/v5_rerun/imua_abcdef1"
    _write(root / h1, _h1_lines())
    for name in judge.U3_NAMES:
        for setting in ("V0", "VB"):
            _write(root / rerun / f"u3_{name}_{setting}.json",
                   _u3_items(setting, judge.U3_STRUCTURE[name]))
    _write(root / rerun / "u6_b5_main_VB.json", _u6(16))
    _write(root / rerun / "u6_b5_wide_VB.json", _u6(226))
    _write(root / rerun / "u6_b5_main_VB_IND_LAS.json", _u6(16, ("IND_LAS",)))
    _write(root / rerun / "u6_b5_wide_VB_IND_LAS.json", _u6(226, ("IND_LAS",)))
    return h1, rerun


def _r4_inputs(root: Path, monkeypatch, *, h1: str, rerun: str) -> tuple[int, dict]:
    monkeypatch.chdir(root.parent)
    out = root.parent / "out" / "inputs.json"
    code = judge.main(["r4-inputs", "--tag-mode", "imua", "--root", str(root),
                       "--imua-h1", h1, "--imua-rerun-dir", rerun,
                       "--imu-sensor-expected", str(_expected_file(root.parent / "seal")),
                       "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_r4_inputs_imua_complete_layout_passes(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    code, report = _r4_inputs(root, monkeypatch, h1=h1, rerun=rerun)
    assert code == 0, report["markers"]
    assert report["markers"] == [] and report["missing"] == [] and report["failed_checks"] == []
    assert sorted({f["bundle"] for f in report["files"]}) == ["H-1", "H-3", "H-4"]
    assert len(report["files"]) == 1 + 18 + 4
    rows = {c["check"]: c["actual"] for c in report["checks"] if "[정의 A-3]" in c["check"]}
    assert rows == {"[정의 A-3] judged rows H-1": 868, "[정의 A-3] judged rows H-3": 2228,
                    "[정의 A-3] judged rows H-4": 726, "[정의 A-3] IND_LAS record rows H-4": 242}
    assert "imu_sensor_expected" in report and "key_sources" not in report


def test_r4_inputs_imua_block_and_tag_problems_are_s2(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    lines = _h1_lines()
    lines[3]["imu_sensor"] = {**HARNESS_C2, "Kp_1_s": 0.2}  # same preset name, other gain
    lines[500]["controller_tag"] = "final_C4G2_P3_LAS_K1"  # the 436.8 tag
    _write(root / h1, lines)
    wide = _u6(226)
    ind = next(r for r in wide["records"] if r["controller"] == "IND")
    ind["v5"]["imu_sensor"] = HARNESS_C2  # an IND line with the C2 cell
    _write(root / rerun / "u6_b5_wide_VB.json", wide)
    code, report = _r4_inputs(root, monkeypatch, h1=h1, rerun=rerun)
    assert code == 1
    stops = [s for f in report["files"] for s in f.get("stops") or []]
    assert [s["stop"] for s in stops] == ["S-2", "S-2", "S-2"]
    assert any("line.imu_sensor differs" in s["reason"] for s in stops)
    assert any("harness_ind" in s["reason"] for s in stops)
    assert report["markers"] == ["S-2 (3 lines, supplement 4-3 / [정의 A-2])"]


def test_r4_inputs_imua_short_bundle_is_s15(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    _write(root / h1, _h1_lines()[:-1])
    (root / rerun / "u6_b5_main_VB_IND_LAS.json").unlink()
    code, report = _r4_inputs(root, monkeypatch, h1=h1, rerun=rerun)
    assert code == 1
    failed = {c["check"] for c in report["failed_checks"]}
    assert "[정의 A-3] judged rows H-1" in failed
    assert "[정의 A-3] IND_LAS record rows H-4" in failed
    assert report["missing"] == [f"{rerun}/u6_b5_main_VB_IND_LAS.json"]
    assert any(m.startswith("S-15 (supplement 4-4") for m in report["markers"])


def test_r4_lists_imua_reads_only_the_a_type_files(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "repo"
    h1, rerun = _imua_layout(root)
    table = _write(tmp_path / "family_table.json", {"rows": []})
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "out" / "lists.json"
    code = judge.main(["r4-lists", "--tag-mode", "imua", "--root", str(root),
                       "--family-table", str(table), "--imua-h1", h1,
                       "--imua-rerun-dir", rerun, "--out", str(out)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert sorted(report["bundles"]) == ["H-1", "H-3", "H-4"]
    files = [f["result_file"] for part in report["bundles"].values() for f in part["files"]]
    assert len(files) == 23 and all(f == h1 or f.startswith(rerun + "/") for f in files)
    assert report["missing_files"] == []
    assert code in (0, 1)  # markers (S-8 ③ count etc.) depend on the synthetic records


@pytest.mark.parametrize("argv", [
    ["h11", "--h11-dir", "x"],
    ["grid-h10"],
    ["stroke-exposure", "--bundle", "H-8"],
    ["r4-lists", "--family-table", "t.json", "--imua-h1", "a", "--imua-rerun-dir", "b",
     "--bundles", "H-9"],
    ["r4-inputs", "--imua-h1", "a", "--imua-rerun-dir", "b"],  # no --imu-sensor-expected
    ["r4-inputs", "--imu-sensor-expected", "e.json"],  # no A-type locations
])
def test_imua_scope_refusals_exit_2(tmp_path: Path, monkeypatch, argv) -> None:
    monkeypatch.chdir(tmp_path)
    assert judge.main([*argv, "--tag-mode", "imua", "--out", str(tmp_path / "o.json")]) == 2


def test_a_type_options_are_refused_in_4368_mode(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    argv = ["r4-inputs", "--imu-sensor-expected", "e.json", "--out", str(tmp_path / "o.json")]
    assert judge.main(argv) == 2


def test_item_list_imua_writes_the_three_harness_lists(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "out" / "items.json"
    assert judge.main(["item-list", "--tag-mode", "imua", "--out-dir", str(tmp_path / "items"),
                       "--out", str(out)]) == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert sorted(report["lists"]) == ["H-1", "H-3", "H-4"]
    four = judge.main(["item-list", "--out-dir", str(tmp_path / "all"),
                       "--out", str(tmp_path / "all.json")])
    assert four == 0
    assert len(json.loads((tmp_path / "all.json").read_text(encoding="utf-8"))["lists"]) > 3


# ---------------------------------------------------------------- u3_judge_4368 G-2 fields
def _u3_record(tag: str, block: dict | None, controller: str | None = None,
               setting: str = "VB") -> dict:
    v5 = {"v5_setting": setting, "controller_tag": tag, "definition_sha256": "d",
          "head_only_declared": True, "has_rod_reading": False,
          "extend_start": {"rule": "tracked_bound", "revision": 4} if setting == "VB" else {}}
    if block is not None:
        v5["imu_sensor"] = block
    record = {"v5": v5}
    if controller is not None:
        record["controller"] = controller
    return record


def test_u3_g2_tag_and_block_in_imua_mode() -> None:
    cells = {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": CHRONO_C2}
    tag = common.tag_in_mode(k1.EXPECTED_TAGS["VB"], common.TAG_MODE_IMUA)
    assert tag == VB_TAG
    good = _u3_record(VB_TAG, HARNESS_C2)
    assert u3j.g2_problems(good, "VB", tag, needs_bound=True, imu_sensor_cells=cells) == []
    assert u3j.g2_problems(_u3_record(VB_TAG, None), "VB", tag, needs_bound=True,
                              imu_sensor_cells=cells)
    old_tag = _u3_record("final_C4G2_P3_LAS_K1", HARNESS_C2)
    assert any("!=" in p for p in u3j.g2_problems(old_tag, "VB", tag, needs_bound=True,
                                                    imu_sensor_cells=cells))
    # 4368 mode reads no block: the 436.8 record (no imu_sensor) is complete as before
    plain = _u3_record("final_C4G2_P3_LAS_K1", None)
    assert u3j.g2_problems(plain, "VB", "final_C4G2_P3_LAS_K1", needs_bound=True) == []


def test_u6_expected_tags_per_mode() -> None:
    for controller, tag in (("C2", VB_TAG), ("ABL", "ABL_LAS_K1_IMUA"), ("IND", "IND_IMUA")):
        assert u3j.u6_expected_tag(controller, common.TAG_MODE_IMUA) == tag
    assert u3j.u6_expected_tag("IND") == "IND" and u3j.u6_expected_tag("X", "imua") == "?"
    cells = {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": CHRONO_C2}
    ind = _u3_record("IND_IMUA", HARNESS_IND, controller="IND")
    ind["v5"]["extend_start"] = {}
    assert u3j.g2_problems(ind, "VB", "IND_IMUA", needs_bound=False,
                              imu_sensor_cells=cells) == []


def test_u3_imua_cells_of_refusals(tmp_path: Path) -> None:
    class Args:
        tag_mode = "imua"
        imu_sensor_expected = None
    with pytest.raises(common.InputError):
        u3j.imua_cells_of(Args())
    Args.tag_mode, Args.imu_sensor_expected = "4368", str(_expected_file(tmp_path))
    with pytest.raises(common.InputError):
        u3j.imua_cells_of(Args())


# ----------------------------------------------------------------- Chrono C-5 grade, imua
def _row(tag: str, setting: str | None, block: dict | None, engine: str = "L2b") -> grade.RowInput:
    entry = {"case": "E_G4_Fs8", "criteria_id": "C-5",
             "argv": ["run_S8C.py", "--expect-controller", tag]}
    if setting is not None:
        entry["v5_setting"] = setting
    meta = {} if block is None else {"imu_sensor": block}
    result = {"controller_meta": meta, "expect_controller": {"ok": True, "name": tag}}
    return grade.RowInput(case="E_G4_Fs8", criteria_id="C-5", engine=engine, role="judged",
                          row_id=None, entry=entry, batch=Path("b"), result=result)


CELLS = {"harness_c2": HARNESS_C2, "harness_ind": HARNESS_IND, "chrono_c2": CHRONO_C2}


@pytest.mark.parametrize("tag, setting", [(V0_TAG, "V0"), (VB_TAG, "VB"), (VB_TAG, "LS1")])
def test_chrono_imua_row_tags_and_block_pass(tag: str, setting: str) -> None:
    assert grade.imua_row_problems(_row(tag, setting, CHRONO_C2), CELLS) == []


def test_chrono_imua_row_problems() -> None:
    assert grade.imua_row_problems(_row("final_C4G2_LAS_K1", "V0", CHRONO_C2), CELLS)
    assert grade.imua_row_problems(_row(V0_TAG, "VB", CHRONO_C2), CELLS)
    harness_block = grade.imua_row_problems(_row(V0_TAG, "V0", HARNESS_C2), CELLS)
    assert harness_block == ["controller_meta.imu_sensor differs from the chrono_c2 cell "
                             "([정의 A-2])"]
    assert grade.imua_row_problems(_row(V0_TAG, "V0", None), CELLS)
    assert grade.imua_row_problems(_row(V0_TAG, "V3", CHRONO_C2), CELLS)
    stops = grade.imua_stops([_row(V0_TAG, "V0", None)], CELLS)
    assert stops and stops[0]["reason"].startswith("S-2: ")


def test_chrono_imua_row_setting_falls_back_to_the_argv_request() -> None:
    row = _row(VB_TAG, None, CHRONO_C2)
    row.entry["argv"].append(grade.rows_judge.EXTEND_START_OPTION)
    assert grade.imua_row_setting(row)[0] == "VB"
    assert grade.imua_row_problems(row, CELLS) == []
    assert grade.imua_row_setting(_row(V0_TAG, None, CHRONO_C2))[0] == "V0"


def test_chrono_imua_cells_refusals(tmp_path: Path) -> None:
    class Args:
        tag_mode, bundle = "imua", "C-1"
        imu_sensor_expected = str(_expected_file(tmp_path))
    with pytest.raises(grade.InputError, match="C-5"):
        grade.imua_cells(Args())
    Args.bundle = "C-5"
    assert grade.imua_cells(Args())["chrono_c2"] == CHRONO_C2
    Args.imu_sensor_expected = str(_expected_file(tmp_path / "null", chrono=None))
    with pytest.raises(grade.InputError, match="pending C-1"):
        grade.imua_cells(Args())
    Args.tag_mode = "4368"
    with pytest.raises(grade.InputError, match="only for --tag-mode imua"):
        grade.imua_cells(Args())


def test_chrono_grade_imua_main_refuses_another_bundle(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    code = grade.main(["grade", "--bundle", "C-1", "--git-at-start", "b9f5707",
                       "--batch", str(tmp_path), "--tag-mode", "imua",
                       "--imu-sensor-expected", str(_expected_file(tmp_path)),
                       "--out", str(tmp_path / "o.json")])
    assert code == 2
