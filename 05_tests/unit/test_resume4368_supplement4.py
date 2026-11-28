"""436.8 R4 supplement 4 (de45d301) in the path 1 tools: ``r4-inputs`` (4-1 .. 4-4), the named
``r4-lists`` inputs and ``family-f`` R-1 .. R-4 with its application (4-5); ``head-check`` without
``--files`` (pre-run audit A-4). Rev26 path 1: R26-3 u6 pairs, ``--tag-mode``, R26-2 ``ind-las``
words and the RD-2 rev26 seal cell (last section). Synthetic inputs only; no harness, Chrono or
judgement run.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
SCRIPTS = ROOT / "06_analysis" / "02_control" / "verif_matrix" / "scripts"
for _path in (COUPLED, SCRIPTS, ROOT / "03_src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import judge4368_common as common  # noqa: E402
import resume4368_judge as judge  # noqa: E402
import u3_judge_4368 as u3j  # noqa: E402

KIND_TAG = judge.KIND_TAGS
GOOD_GATES = dict.fromkeys(("Fmin_after_W", "U57_outside", "fault0", "end_att"), True)


def _write(path: Path, document) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".jsonl":
        path.write_text("".join(json.dumps(line) + "\n" for line in document), encoding="utf-8")
    else:
        path.write_text(json.dumps(document), encoding="utf-8")
    return path


def _main(argv: list[str], out: Path) -> tuple[int, dict]:
    code = judge.main([*argv, "--out", str(out)])
    return code, json.loads(out.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ synthetic original files
def _setting_lines(field: str, settings: list[str]) -> list[dict]:
    lines = []
    for i, setting in enumerate(settings):
        tag = KIND_TAG[judge.kind_of_setting(setting)]
        line = {"controller_tag": tag, "key": f"k{i}", "event": "FS24"}
        if field == "job.setting":
            line["job"] = {"setting": setting, "case": f"c{i}"}
        else:
            line["setting"] = setting
        lines.append(line)
    return lines


def _grid(kind: str, runs: int, results: int = 2, fs24: int | None = None) -> dict:
    per = runs // results
    rows = []
    for i in range(results):
        events = ["FS24" if fs24 is not None and i * per + j < fs24 else "G4" for j in range(per)]
        rows.append({"key": f"g{i}", "v5_setting": "VB", "controller_tag": KIND_TAG[kind],
                     "runs": [{"event": e, "offset_s": float(j)} for j, e in enumerate(events)]})
    return {"meta": {}, "results": rows}


def _u6(per_kind: int, controllers: tuple[str, ...] = ("C2", "ABL", "IND")) -> dict:
    records = [{"case": f"{c}{i}", "controller": c,
                "v5": {"controller_tag": KIND_TAG[judge.U6_CONTROLLER_KINDS[c]]}}
               for c in controllers for i in range(per_kind)]
    return {"records": records}


def _items(kind: str, n: int, container: str = "records") -> dict:
    return {container: [{"id": f"k{i}", "key": f"k{i}", "controller_tag": KIND_TAG[kind],
                         "v5": {"controller_tag": KIND_TAG[kind]}} for i in range(n)]}


def _document(spec: judge.InputFile) -> object:
    name = Path(spec.name).name
    if name == "h1_d1.jsonl":
        return _setting_lines("job.setting", ["V0"] * 434 + ["VB"] * 434)
    if name == "h10_reuse_rerun.jsonl":
        settings = ["VB"] * 138 + [f"LS{n}" for n in range(1, 5) for _ in range(72)]
        return _setting_lines("job.setting", settings + ["V0"] * 10 + ["V3"] * 4)
    if name == "h9_family_F.jsonl":
        return _setting_lines("setting", ["V0"] * 32 + ["VB"] * 32)
    if name.endswith(".jsonl"):
        return [{"controller_tag": KIND_TAG[spec.kind], "job": {"setting": "V1"}}
                for _ in range(spec.expected)]
    if name == "u6_b5_main_VB.json":
        return _u6(16)
    if name == "u6_b5_wide_VB.json":
        return _u6(226)
    if name.startswith("u6_b5_") and name.endswith("_IND_LAS.json"):  # rev26 R26-3 pair read
        return _u6(spec.expected, ("IND_LAS",))
    if "h9_family_F_V" in name:
        return _grid(spec.kind, 96, fs24=32)
    if name.startswith("grid_"):
        return _grid(spec.kind, spec.expected)
    container = "results" if name.startswith(("u3_C_", "u3_D_", "h")) else "records"
    return _items(spec.kind, spec.expected, container)


def _build_inputs(root: Path) -> None:
    for spec in judge.INPUT_FILES:
        _write(root / spec.name, _document(spec))
    for name in (*judge.KEY_SOURCES, *judge.V0_STORED_GRID):
        _write(root / name, {})


def _inputs(root: Path) -> tuple[int, dict]:
    return _main(["r4-inputs", "--root", str(root)], root / "inputs.json")


# ---------------------------------------------------------------------- 4-1 .. 4-4 r4-inputs
def test_r4_inputs_table_is_43_files_named_one_by_one() -> None:
    names = [spec.name for spec in judge.INPUT_FILES]
    assert len(names) == len(set(names)) == 43
    assert sum(n.startswith(judge.RK) for n in names) == 21
    assert sum(n.startswith(judge.LK) for n in names) == 22
    assert not any("*" in n for files in judge.BUNDLE_FILES.values() for n in files)
    assert len(judge.BUNDLE_FILES["H-3"]) == 18 and len(judge.BUNDLE_FILES["H-4"]) == 4


def test_r4_inputs_complete_synthetic_root_passes(tmp_path: Path) -> None:
    _build_inputs(tmp_path)
    code, report = _inputs(tmp_path)
    assert code == 0, (report["markers"], report["failed_checks"])
    assert report["file_count"] == {"RK": 21, "LK": 22}
    assert report["h10_kinds_record"] == {"③ 켬(VB)": 138, "③ 켬(LS)": 288, "③ 없음": 14}


def test_r4_inputs_missing_file_and_wrong_count_are_s15(tmp_path: Path) -> None:
    _build_inputs(tmp_path)
    (tmp_path / judge.KEY_SOURCES[2]).unlink()
    path = tmp_path / judge.RK / "h5_u9_v0.jsonl"
    path.write_text(path.read_text(encoding="utf-8").split("\n", 1)[1], encoding="utf-8")
    _, report = _inputs(tmp_path)
    assert any(m.startswith("S-15 (supplement 4-4") for m in report["markers"])
    assert any(c["check"].startswith("units ") and "h5_u9_v0" in c["check"]
               for c in report["failed_checks"])


def test_r4_inputs_per_line_kind_and_tag_stops(tmp_path: Path) -> None:
    """Supplement 4-3: kind by the field, tag compared; a u6 ABL name with another tag is S-2
    (rev26 R26-3 replaced the S-3 of supplement 4-3 for u6 lines)."""
    _build_inputs(tmp_path)
    h1 = tmp_path / judge.RK / "h1_d1.jsonl"
    lines = [json.loads(x) for x in h1.read_text(encoding="utf-8").splitlines()]
    lines[0]["controller_tag"] = judge.TAG_P3  # a V0 line with the ③ tag: S-2
    del lines[1]["job"]["setting"]  # no kind input: S-11
    _write(h1, lines)
    main = tmp_path / judge.LK / "u6_b5_main_VB.json"
    document = json.loads(main.read_text(encoding="utf-8"))
    document["records"][16]["v5"]["controller_tag"] = judge.TAG_P3  # ABL name, C2 tag: S-2
    _write(main, document)
    _, report = _inputs(tmp_path)
    stops = {(f["result_file"].rsplit("/", 1)[-1], s["location"], s["stop"])
             for f in report["files"] for s in f.get("stops") or []}
    assert stops == {("h1_d1.jsonl", "line 1", "S-2"), ("h1_d1.jsonl", "line 2", "S-11"),
                     ("u6_b5_main_VB.json", "records[16]", "S-2")}


@pytest.mark.parametrize("controller, tag, expected", [
    ("ABL", judge.TAG_ABL, []), ("C2", judge.TAG_P3, []), ("IND", "IND", []),
    ("IND_LAS", "IND_LAS", []),
    ("C2", judge.TAG_ABL, ["S-2"]), ("ABL", "IND", ["S-2"]), ("XX", judge.TAG_P3, ["S-2"]),
    ("IND", judge.TAG_V0, ["S-2"]),
])
def test_u6_controller_kinds(controller, tag, expected) -> None:
    spec = judge.InputFile("H-4", "", "u6.json", field="controller")
    _, problems = judge.unit_kind_check(spec, {"controller": controller,
                                               "v5": {"controller_tag": tag}}, None)
    assert [stop for stop, _ in problems] == expected


def test_grid_run_tag_is_the_job_tag() -> None:
    spec = judge.InputFile("H-9", "본", "grid_r67_main.json", kind=judge.KIND_P3_VB)
    _, problems = judge.unit_kind_check(spec, {"event": "G4"},
                                        {"controller_tag": judge.TAG_V0})
    assert problems == [("S-2", f"tag {judge.TAG_V0!r} != {judge.TAG_P3!r} of ③ 켬(VB)")]


# ------------------------------------------------------------------------- 4-5 family F
def _family_lines(**changes) -> list[dict]:
    lines = []
    for setting in ("V0", "VB"):
        for key in judge.FAMILY_F_KEYS:
            for i in range(16):
                lines.append({"setting": setting, "key": key, "offset_s": i * 0.00625,
                              "event": "FS24", "gates": dict(GOOD_GATES), "fault_events": [],
                              "final_phase": "ready",
                              "controller_tag": judge.TAG_P3 if setting == "VB"
                              else judge.TAG_V0})
    for index, change in changes.items():
        lines[int(index[1:])].update(change)
    return lines


def _family(tmp_path: Path, lines: list[dict], *extra: str) -> tuple[int, dict]:
    path = _write(tmp_path / "h9_family_F.jsonl", lines)
    return _main(["family-f", "--lines", str(path), *extra], tmp_path / "f.json")


def test_family_f_pass_and_record_values(tmp_path: Path) -> None:
    code, report = _family(tmp_path, _family_lines())
    assert code == 0 and report["result"] == "통과"
    assert report["k"] == {f"{s}|{k}": 0 for s in ("V0", "VB") for k in judge.FAMILY_F_KEYS}
    assert report["R-3"] is True and report["R-4"] is True


def test_family_f_r3_uses_fault_events_and_r4_the_v0_pair(tmp_path: Path) -> None:
    lines = _family_lines(i32={"fault_events": ["FAULT_X"]})  # VB, first FR line
    lines[33]["gates"] = {**GOOD_GATES, "end_att": False}  # VB false, V0 true: R-4
    code, report = _family(tmp_path, lines)
    assert report["result"] == "실패" and report["R-3"] is False and report["R-4"] is False
    assert report["R-4_violations"] == [{"key": lines[33]["key"], "offset_s": 0.00625,
                                         "gates": ["end_att"]}]


def test_family_f_gate_on_one_side_or_missing_is_not_judgeable(tmp_path: Path) -> None:
    lines = _family_lines()
    lines[40]["gates"] = {**GOOD_GATES, "extra": True}  # VB only
    del lines[50]["gates"]["U57_outside"]
    code, report = _family(tmp_path, lines)
    assert code == 1 and report["result"] == "판정 불가" and report["pass"] is False
    assert {u["item"] for u in report["not_judgeable"]} == {"R-4 (gate names differ)",
                                                            "k (two gates)"}


def test_family_f_shape_and_tag_stops(tmp_path: Path) -> None:
    lines = _family_lines()
    lines[0]["event"] = "G4"
    lines[63]["controller_tag"] = judge.TAG_V0
    code, report = _family(tmp_path, lines[:63] + [lines[63]] + [lines[62]])
    problems = " ".join(report["problems"])
    assert code == 1 and "S-15" in problems and "S-2 line 64" in problems


# The family F application (--grid-root, supplement 6-3) is tested with the full synthetic grid
# in test_resume4368_supplement5.py.


# --------------------------------------------------------------------------- audit A-4
def test_head_check_r4_without_files_is_s11(tmp_path: Path) -> None:
    code, report = _main(["head-check", "--expect", "0" * 40, "--r4", "0" * 40],
                         tmp_path / "h.json")
    assert code == 1 and "S-11 (RD-1 4: --r4 without --files)" in report["markers"]


# ================================================================================ rev26 (path 1)
# R26-3 (u6 controller / v5.controller_tag pairs), the --tag-mode argument (rev26 1.1 mode row,
# (f)), R26-2 (ind-las state / status / markers, 1.2) and RD-2 (rev26 seal cell, (h)).
# Synthetic fixtures only (rev26 3: no run on 436.8 stored results).
REV26_NAME = "v5_resume_4368_rules_rev26.md"
REV26_SHA256 = "f6591836a205dd52c698bbb613dbe4d74bfdc4b5a318dcb0d7873e9bb02c3b73"
IMUA = "_IMUA"
R26_PAIRS = [("C2", "final_C4G2_P3_LAS_K1", judge.KIND_P3_VB),
             ("ABL", "ABL_LAS_K1", judge.KIND_ABL),
             ("IND", "IND", judge.KIND_IND),
             ("IND_LAS", "IND_LAS", judge.KIND_IND_LAS)]
"""Rev26 R26-3: the four pairs written out from the rule text (not from the tool's table)."""
U6_MAIN = f"{judge.LK}/u6_b5_main_VB.json"
U6_IND_LAS = f"{judge.LK}/u6_b5_main_VB_IND_LAS.json"


@pytest.fixture(autouse=True)
def _tag_mode_back_to_4368():
    """Every test starts and ends in the 436.8 tag mode (main sets the mode per call)."""
    judge.set_tag_mode(judge.TAG_MODE_4368)
    yield
    judge.set_tag_mode(judge.TAG_MODE_4368)


def _u6_line(controller=..., tag=...) -> dict:
    """One u6 stored line; ``...`` leaves the field out."""
    line: dict = {"case": "A1-J1"}
    if controller is not ...:
        line["controller"] = controller
    if tag is not ...:
        line["v5"] = {"controller_tag": tag}
    return line


def _check_u6(line: dict) -> tuple:
    spec = judge.InputFile("H-4", "", "u6.json", field="controller")
    return judge.unit_kind_check(spec, line, None)


@pytest.mark.parametrize("controller, tag, kind", R26_PAIRS)
def test_r26_3_the_four_pairs_pass(controller, tag, kind) -> None:
    assert judge.U6_CONTROLLER_TAGS[controller] == tag
    assert _check_u6(_u6_line(controller, tag)) == (kind, [])


R26_3_FIVE = {
    "태그만 맞음": _u6_line("IND", "final_C4G2_P3_LAS_K1"),
    "controller만 맞음": _u6_line("C2", "ABL_LAS_K1"),
    "둘 다 다름": _u6_line("ABL", "IND"),
    "하나 이상 없음 (tag)": _u6_line("C2"),
    "하나 이상 없음 (controller)": _u6_line(tag="final_C4G2_P3_LAS_K1"),
    "하나 이상 없음 (both)": _u6_line(),
    "표에 없는 controller 이름": _u6_line("C2_K1", "final_C4G2_P3_LAS_K1"),
}
"""Rev26 (e): the five synthetic cases (the missing case in its three forms)."""


@pytest.mark.parametrize("name", list(R26_3_FIVE))
def test_r26_3_the_five_cases_are_s2(name) -> None:
    _, problems = _check_u6(R26_3_FIVE[name])
    assert [stop for stop, _ in problems] == ["S-2"]
    assert "rev26 R26-3" in problems[0][1]


@pytest.mark.parametrize("line", [
    {"case": "x", "controller": "C2", "controller_tag": "final_C4G2_P3_LAS_K1"},  # top level
    {"case": "x", "controller": "C2", "v5": {}},
    {"case": "x", "controller": "C2", "v5": {"controller_tag": "final_C4G2_P3_LAS_K1_TCL"}},
    {"case": "x", "controller": "C2", "v5": {"controller_tag": "final_C4G2_P3"}},
    {"case": "x", "controller": None, "v5": {"controller_tag": "IND"}},
])
def test_r26_3_reads_only_v5_tag_and_never_strips_a_suffix(line) -> None:
    """Only ``v5.controller_tag`` counts, compared whole (a suffix is never cut off)."""
    assert [stop for stop, _ in _check_u6(line)[1]] == ["S-2"]


def test_r26_3_a_wrong_top_level_tag_is_not_read() -> None:
    line = {**_u6_line("ABL", "ABL_LAS_K1"), "controller_tag": "final_C4G2_P3_LAS_K1"}
    assert _check_u6(line) == (judge.KIND_ABL, [])


def _edit_records(path: Path, edits: dict[int, dict]) -> None:
    document = json.loads(path.read_text(encoding="utf-8"))
    for index, line in edits.items():
        document["records"][index] = line
    _write(path, document)


def test_r26_3_end_to_end_from_another_cwd(tmp_path: Path, monkeypatch) -> None:
    """r4-inputs main with the cwd outside the input root (the producer form: named files under
    ``--root``); the five cases and a missing controller in an IND_LAS file stop as S-2 at their
    places, and the file-head ``<controller>.controller_tag`` meta block is not read."""
    root, elsewhere = tmp_path / "root", tmp_path / "elsewhere"
    _build_inputs(root)
    elsewhere.mkdir()
    lines = list(R26_3_FIVE.values())
    _edit_records(root / U6_MAIN, dict(enumerate(lines)))
    document = json.loads((root / U6_MAIN).read_text(encoding="utf-8"))
    document["C2"] = {"controller_tag": "something else"}  # head meta: never read
    _write(root / U6_MAIN, document)
    _edit_records(root / U6_IND_LAS, {0: _u6_line(tag="IND_LAS")})
    monkeypatch.chdir(elsewhere)
    code, report = _main(["r4-inputs", "--root", str(root)], elsewhere / "inputs.json")
    stops = {(f["result_file"], s["location"], s["stop"])
             for f in report["files"] for s in f.get("stops") or []}
    expected = {(U6_MAIN, f"records[{i}]", "S-2") for i in range(len(lines))}
    expected.add((U6_IND_LAS, "records[0]", "S-2"))
    assert code == 1 and stops == expected
    assert f"S-2 ({len(expected)} lines, supplement 4-3)" in report["markers"]


def test_r26_3_the_four_pairs_pass_end_to_end_with_root_dot(tmp_path: Path, monkeypatch) -> None:
    """The 5 단계 form: cwd = the input root and ``--root .``; every u6 file (IND_LAS ones
    included) passes by its pairs and the 4-2 kind counts still hold."""
    root = tmp_path / "root"
    _build_inputs(root)
    monkeypatch.chdir(root)
    code, report = _main(["r4-inputs", "--root", "."], tmp_path / "inputs.json")
    assert code == 0, (report["markers"], report["failed_checks"])
    h4 = next(c for c in report["checks"] if c["check"] == "kinds H-4")
    assert h4["ok"] and set(h4["actual"].values()) == {242}
    assert {f["result_file"] for f in report["files"] if f["bundle"] == "H-4"} == set(
        judge.BUNDLE_FILES["H-4"])


# ------------------------------------------------------------------------- rev26 tag mode (f)
def _suffix_tags(node):
    """Every ``controller_tag`` string of a document with ``_IMUA`` appended."""
    if isinstance(node, dict):
        return {key: (value + IMUA if key == "controller_tag" and isinstance(value, str)
                      else _suffix_tags(value)) for key, value in node.items()}
    if isinstance(node, list):
        return [_suffix_tags(value) for value in node]
    return node


def _build_imua_inputs(root: Path) -> None:
    _build_inputs(root)
    for spec in judge.INPUT_FILES:
        path = root / spec.name
        if path.suffix == ".jsonl":
            lines = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
            _write(path, _suffix_tags(lines))
        else:
            _write(path, _suffix_tags(json.loads(path.read_text(encoding="utf-8"))))


def _all_stops(report: dict) -> list[str]:
    return [s["stop"] for f in report["files"] for s in f.get("stops") or []]


def test_mode_imua_suffixed_lines_are_s2_in_the_4368_mode(tmp_path: Path) -> None:
    """(f): without ``--tag-mode`` an ``_IMUA`` u6 line and an ``_IMUA`` H-1 line are S-2."""
    root = tmp_path / "root"
    _build_inputs(root)
    _edit_records(root / U6_MAIN, {0: _u6_line("C2", "final_C4G2_P3_LAS_K1" + IMUA)})
    h1 = root / judge.RK / "h1_d1.jsonl"
    lines = [json.loads(x) for x in h1.read_text(encoding="utf-8").splitlines()]
    lines[0]["controller_tag"] += IMUA
    _write(h1, lines)
    code, report = _inputs(root)
    stops = {(f["result_file"].rsplit("/", 1)[-1], s["location"], s["stop"])
             for f in report["files"] for s in f.get("stops") or []}
    assert code == 1 and stops == {("u6_b5_main_VB.json", "records[0]", "S-2"),
                                   ("h1_d1.jsonl", "line 1", "S-2")}


def test_mode_imua_allows_only_suffixed_tags(tmp_path: Path) -> None:
    """(f), with TA P1A (rules draft r11 [정의 A-2] / [A-4]): the all-``_IMUA`` root without the
    argument stops every line as S-2; ``--tag-mode imua`` reads only the H-1 / H-3 / H-4 files
    at the given A-type locations, so the plain root read that way is S-2 on every line, and
    without the locations it is an input error. The passing ``_IMUA`` layout (with its
    ``imu_sensor`` blocks) is in ``test_imua_ta_path1.py``."""
    imua_root, plain_root = tmp_path / "imua", tmp_path / "plain"
    _build_imua_inputs(imua_root)
    _build_inputs(plain_root)
    code, report = _main(["r4-inputs", "--root", str(imua_root)], tmp_path / "a.json")
    stops = _all_stops(report)
    assert code == 1 and stops and set(stops) == {"S-2"}
    expected = _write(tmp_path / "expected.json", {"harness_c2": {"model": "inclinometer"},
                                                   "harness_ind": {"model": "x"},
                                                   "chrono_c2": None})
    layout = ["--imua-h1", f"{judge.RK}/h1_d1.jsonl", "--imua-rerun-dir", judge.LK,
              "--imu-sensor-expected", str(expected),
              "--imu-sensor-expected-sha256", common.file_sha256(expected)]  # r14 [정의 A-6]
    code, report = _main(["r4-inputs", "--root", str(plain_root), "--tag-mode", "imua",
                          *layout], tmp_path / "b.json")
    stops = _all_stops(report)
    assert code == 1 and set(stops) == {"S-2"} and len(report["files"]) == 23
    assert len(stops) == 2 * (868 + 2228 + 968)  # a wrong tag and a missing block per line
    assert judge.main(["r4-inputs", "--root", str(plain_root), "--tag-mode", "imua",
                       "--out", str(tmp_path / "c.json")]) == 2


def test_mode_is_not_written_and_does_not_carry_over(tmp_path: Path) -> None:
    out = tmp_path / "k.json"
    judge.main(["key-map", "--tag-mode", "imua", "--out", str(out)])
    text = out.read_text(encoding="utf-8")
    assert "imua" not in text.lower() and "tag_mode" not in text and "tag-mode" not in text
    judge.main(["key-map", "--out", str(out)])  # no argument: back to 4368
    assert judge.mode_tag(judge.TAG_P3) == judge.TAG_P3


def test_mode_reaches_the_other_41_comparisons() -> None:
    """ABL kind (rev16 R16-3), R8-1 recomputation, R11-3 split: the 4.1 tag of the mode."""
    abl = {"controller": "ABL", "controller_tag": "ABL_LAS_K1" + IMUA}
    assert judge.abl_line(abl)[1] is not None  # 4368: the _IMUA tag is another tag
    judge.set_tag_mode(judge.TAG_MODE_IMUA)
    assert judge.abl_line(abl) == (True, None)
    assert judge.mode_tag(judge.TAG_V0) == "final_C4G2_LAS_K1_IMUA"
    assert judge.mode_tag(None) is None
    with pytest.raises(ValueError):
        judge.set_tag_mode("IMUA")


def test_mode_values_agree_between_the_tools() -> None:
    assert judge.TAG_MODES == common.TAG_MODES == ("4368", "imua")
    assert judge.IMUA_TAG_SUFFIX == common.IMUA_TAG_SUFFIX == IMUA
    assert common.tag_in_mode("final_C4G2_LAS_K1", "4368") == "final_C4G2_LAS_K1"
    assert common.tag_in_mode("final_C4G2_LAS_K1", "imua") == "final_C4G2_LAS_K1_IMUA"
    base = ["--out", "o.json", "--u3-dir", "u", "--v4-dir", "v"]
    assert u3j.parser().parse_args(base).tag_mode == "4368"
    assert u3j.parser().parse_args([*base, "--tag-mode", "imua"]).tag_mode == "imua"
    with pytest.raises(SystemExit):
        u3j.parser().parse_args([*base, "--tag-mode", "IMUA"])


# ------------------------------------------------------------------------ rev26 R26-2 (1.2)
R26_2_CELLS = [
    ({"record_state": "기록", "adapter_defect": False, "gate_unreadable": 0}, []),
    ({"record_state": "기록", "adapter_defect": True, "gate_unreadable": 0},
     ["IND_LAS:adapter_defect"]),
    ({"record_state": "기록 불완전", "adapter_defect": False, "gate_unreadable": 2},
     ["IND_LAS:판독 불가 2", "IND_LAS:기록 상태 미정"]),
    ({"record_state": "기록 불완전", "adapter_defect": True, "gate_unreadable": 1},
     ["IND_LAS:adapter_defect", "IND_LAS:판독 불가 1", "IND_LAS:기록 상태 미정"]),
    ({"record_state": "기록 불완전", "adapter_defect": False, "gate_unreadable": 0},
     ["IND_LAS:기록 상태 미정"]),
    ({"adapter_defect": False, "gate_unreadable": 0}, ["IND_LAS:기록 상태 미정"]),
    ({"record_state": "기록", "gate_unreadable": 0}, ["IND_LAS:기록 상태 미정"]),
    ({"record_state": "기록", "adapter_defect": False}, ["IND_LAS:기록 상태 미정"]),
    ({"record_state": "기록", "adapter_defect": False, "gate_unreadable": None},
     ["IND_LAS:기록 상태 미정"]),
    ({"record_state": "기록", "adapter_defect": "false", "gate_unreadable": 0},
     ["IND_LAS:기록 상태 미정"]),
    ({}, ["IND_LAS:기록 상태 미정"]),
]
"""Rev26 1.2 cells: markers in the table order; a missing (or mistyped) key is never 0."""


@pytest.mark.parametrize("fields, markers", R26_2_CELLS)
def test_r26_2_value_table(fields, markers) -> None:
    word = "기록 불완전" if markers else "기록 완료"
    assert judge.ind_las_record_words(fields) == {"state": word, "status": word,
                                                  "markers": markers}


def _ind_las_records(*, all_started: bool) -> list[dict]:
    events = ["INFO_LIFTOFF_SLOW:RL"]
    records = [{"case": "a", "controller": "IND", "commands_sha256": "x"},
               {"case": "a", "controller": "IND_LAS", "commands_sha256": "x",
                "liftoff_slow_events": events}]
    if not all_started:
        records.append({"case": "c", "controller": "IND_LAS", "commands_sha256": "w"})
    return records


@pytest.mark.parametrize("all_started, word, markers, unreadable", [
    (True, "기록 완료", [], 0),
    (False, "기록 불완전", ["IND_LAS:판독 불가 1", "IND_LAS:기록 상태 미정"], 1),
])
def test_r26_2_ind_las_end_to_end_from_another_cwd(tmp_path: Path, monkeypatch, all_started,
                                                   word, markers, unreadable) -> None:
    """ind-las main (u6 file elsewhere, cwd elsewhere): the three new keys follow 1.2 and every
    old field and the exit code are what the old report gave."""
    data, elsewhere = tmp_path / "data", tmp_path / "elsewhere"
    path = _write(data / "u6_b5_main_VB_IND_LAS.json",
                  {"records": _ind_las_records(all_started=all_started)})
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    code, report = _main(["ind-las", "--harness", str(path)], elsewhere / "ind_las.json")
    assert (report["state"], report["status"], report["markers"]) == (word, word, markers)
    assert code == report["exit_code"] == 0
    assert report["gate_unreadable"] == unreadable and report["adapter_defect"] is False
    assert report["record_state"] == ("기록" if unreadable == 0 else "기록 불완전")
    old_keys = {"rules", "section", "cases", "gate_started", "gate_not_started",
                "not_started_same_hash", "not_started_differ", "gate_unreadable",
                "record_state", "adapter_defect", "rows", "exit_code"}
    command_keys = set(judge.ind_las(argparse.Namespace(harness=[path])))
    assert command_keys == old_keys | {"state", "status", "markers"}


def test_r26_2_adapter_defect_keeps_the_exit_code(tmp_path: Path) -> None:
    records = [{"case": "a", "controller": "IND", "commands_sha256": "x"},
               {"case": "a", "controller": "IND_LAS", "commands_sha256": "y",
                "liftoff_slow_events": []}]
    path = _write(tmp_path / "u6.json", {"records": records})
    code, report = _main(["ind-las", "--harness", str(path)], tmp_path / "i.json")
    assert code == report["exit_code"] == 1  # adapter defect: unchanged R3-B5 exit
    assert report["markers"] == ["IND_LAS:adapter_defect"] and report["state"] == "기록 불완전"


# ----------------------------------------------------------------------------- rev26 RD-2 (h)
def test_rd2_rev26_cell_in_the_revisions_form(tmp_path: Path) -> None:
    code, report = _main(["key-map"], tmp_path / "k.json")
    cell = report["rules_seal"]["revisions"][REV26_NAME]
    assert code == 0 and cell == {"expected_sha256": REV26_SHA256,
                                  "seal_file_sha256": REV26_SHA256,
                                  "rules_file_sha256": REV26_SHA256}
    assert REV26_NAME not in report["rules_rev13_to_rev25_sha256"]  # no rev -> sha map entry
    assert not [key for key in report if "26" in key]  # no new top-level key


def test_rd2_rev26_cell_in_the_file_form_and_in_u3_g3(tmp_path: Path) -> None:
    assert common.seal_report()["revisions"][REV26_NAME] == {
        "pinned_sha256": REV26_SHA256, "file_sha256": REV26_SHA256,
        "seal_file_sha256": REV26_SHA256}
    g3 = tmp_path / "h11.json"
    judge.main(["key-map", "--out", str(g3)])  # a resume4368_judge report as the G-3 record
    out = tmp_path / "u3.json"
    u3j.main(["--out", str(out), "--u3-dir", str(tmp_path), "--v4-dir", str(tmp_path),
              "--g3", str(g3)])
    report = json.loads(out.read_text(encoding="utf-8"))
    assert REV26_NAME in report["rules_seal"]["revisions"]
    assert report["G-3"]["rules_seal"]["revisions"][REV26_NAME]["expected_sha256"] == \
        REV26_SHA256


def test_rd2_a_changed_rev26_file_is_s1(tmp_path: Path) -> None:
    for name, _ in judge.SEALED_REVISIONS:
        source = common.RULES_DIR / name
        for path in (source, source.with_suffix(".sha256")):
            (tmp_path / path.name).write_bytes(path.read_bytes())
    (tmp_path / REV26_NAME).write_bytes((common.RULES_DIR / REV26_NAME).read_bytes() + b"\n")
    assert judge.sealed_rules_check(tmp_path)["stop_S1"] is True
    assert common.seal_report(tmp_path)["stop_S1"] is True
