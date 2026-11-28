"""P2A self-tests (v5 paper A-type rules draft r11 3.3.1 [정의 A-1]..[A-5], path 2) on synthetic fixtures only.

No 436.8 result and no A-type result is read: every input is written under pytest's tmp_path. The T26' tool versions
used for the "4368 mode unchanged" checks come from ``git show 74c27846:<file>``. The runs that read folders put
the process working directory in another tmp folder than the inputs (rules: CWD outside the inputs).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
T26B = "74c27846cbfab498bd59340d1eaec344f1596b0b"
TOOLS_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368"
FAKE_HEAD = "7" * 40
RA = "abcdef0" + "1" * 33
IMUA = "_IMUA"
VOLATILE_KEYS = ("created", "tool_sha256", "argv")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P2 = load_module("p2a_p2_4368", HERE / "p2_4368.py")
U3 = load_module("p2a_p2_u3", HERE / "p2_u3.py")
X16 = load_module("p2a_p2_x16", HERE / "p2_x16.py")
for _m in (P2, U3.core, X16.core):
    _m.git_head = lambda repo: FAKE_HEAD          # stands in for the TA checkout HEAD

CELLS = {"harness_c2": {"model": "inclinometer", "gains_preset": "v5_A", "gains": {"Kp": 0.1}, "raw_imu": "harness"},
         "harness_ind": {"model": "inclinometer", "gains_preset": "v5_A", "industry": True},
         "chrono_c2": {"model": "inclinometer", "gains_preset": "v5_A", "gains": {"Kp": 0.1}, "raw_imu": "chrono"}}


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj), "utf-8")
    return path


def write_jsonl(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(x) + "\n" for x in lines), "utf-8")
    return path


# ------------------------------------------------------------------ synthetic lines
def resume_k1(applicable=True, abl=False):
    if not applicable:
        return {"applicable": False, "reason": "no C2"}
    return {"applicable": True, "k1_order_gate_request": "preset", "k1_order_gate_effective": True,
            "liftoff_approach_slow": {"settings": dict(P2.LAS_PRESET, require_soil_response=not abl)},
            "slope_clearance_margin": {"settings": {"flat_soil_margin_order_gate": True, "flat_soil_margin_m": 0.03},
                                       "order_gate": {"enabled": True, "decisions": []}},
            "event_counts": {"flat_soil_margin_skipped_order": 0}}


def d1_line(i, setting, tag, block=CELLS["harness_c2"]):
    line = {"job": {"d1": {"key": f"D1|H-R-0|rigid|T|flat|K1|{i}", "group": "H-R-0", "base": "rigid",
                           "patch_leg": None, "sink": None}, "setting": setting, "eps": 0.0},
            "controller_tag": tag, "commands_sha256": f"{i:064x}", "resume_k1": resume_k1()}
    if block is not None:
        line["imu_sensor"] = block
    return line


def u3_record(key, setting, tag, block=CELLS["harness_c2"]):
    v5 = {"v5_setting": setting, "controller_tag": tag, "resume_k1": resume_k1()}
    if block is not None:
        v5["imu_sensor"] = block
    return {"suite": "p3b", "id": key, "verdict": "pass", "flags": [], "v5": v5}


def u6_record(case, controller, tag, block):
    v5 = {"v5_setting": "VB", "controller_tag": tag,
          "resume_k1": resume_k1(applicable=controller in ("C2", "ABL"), abl=controller == "ABL")}
    if block is not None:
        v5["imu_sensor"] = block
    return {"case": case, "controller": controller, "src": "H1|J1|B|top|flat", "v5": v5, "lite_pass": True,
            "official_verdict": "pass", "crawler_liftoff_fail": False, "commands_sha256": "h"}


def a_type_inputs(data_root, mutate=None):
    """The A-type harness inputs of RA under ``data_root`` (2.1 folders), one per file of the reduced table."""
    ra7 = RA[:7]
    run = data_root / P2.IMUA_RUN_DIR.format(ra7=ra7)
    rerun = data_root / P2.IMUA_RERUN_DIR.format(ra7=ra7)
    lines = {"h1": [d1_line(1, "V0", P2.TAG_V0 + IMUA), d1_line(2, "VB", P2.TAG_VB + IMUA)],
             "u3_V0": [u3_record("k1", "V0", P2.TAG_V0 + IMUA)],
             "u3_VB": [u3_record("k1", "VB", P2.TAG_VB + IMUA)],
             "u6": [u6_record("c1", "C2", P2.TAG_VB + IMUA, CELLS["harness_c2"]),
                    u6_record("c1", "ABL", P2.TAG_ABL + IMUA, CELLS["harness_c2"]),
                    u6_record("c1", "IND", P2.TAG_IND + IMUA, CELLS["harness_ind"])],
             "u6_il": [u6_record("c1", "IND_LAS", P2.TAG_IND_LAS + IMUA, CELLS["harness_ind"])]}
    if mutate:
        mutate(lines)
    write_jsonl(run / "h1_d1.jsonl", lines["h1"])
    write_json(rerun / "u3_p3b_V0.json", {"records": lines["u3_V0"]})
    write_json(rerun / "u3_p3b_VB.json", {"records": lines["u3_VB"]})
    write_json(rerun / "u6_b5_main_VB.json", {"records": lines["u6"]})
    write_json(rerun / "u6_b5_main_VB_IND_LAS.json", {"records": lines["u6_il"]})


@pytest.fixture
def reduced_tables(monkeypatch):
    """A 5-file input table with the 436.8 per-file fields; the [A-3] counts follow it."""
    rk, lk = P2._RK, P2._LK
    table = {rk + "h1_d1.jsonl": ("H-1", "by_setting", "run_v5_jsonl", 2),
             lk + "u3_p3b_V0.json": ("H-3", "V0", "u3_json", 1), lk + "u3_p3b_VB.json": ("H-3", "VB", "u3_json", 1),
             lk + "u6_b5_main_VB.json": ("H-4", "by_setting", "u3_json", 3),
             lk + "u6_b5_main_VB_IND_LAS.json": ("H-4", "IND_LAS", "u3_json", 1)}
    keys = ("path", "bundle", "part", "kind", "format", "count", "key_source", "key_source_override")
    monkeypatch.setattr(P2, "R4_INPUTS", {p: dict(zip(keys, (p, b, "main", k, f, n, None, None), strict=True))
                                          for p, (b, k, f, n) in table.items()})
    monkeypatch.setattr(P2, "HARNESS_COUNTS", dict(P2.HARNESS_COUNTS, **{"H-1": 2, "H-3": 2, "H-4": 4}))
    monkeypatch.setattr(P2, "BUNDLE_KIND_COUNTS", {"H-1": {"V0": 1, "VB": 1},
                                                   "H-4": {"VB": 1, "ABL": 1, "IND": 1, "IND_LAS": 1}})
    monkeypatch.setattr(P2, "IMUA_JUDGED_ROWS", {"H-1": 2, "H-3": 2, "H-4": 3, "C-5": 1})
    monkeypatch.setattr(P2, "IMUA_RECORD_ROWS", {"H-4": 1})


def run_p2(argv, out, capsys):
    code = P2.main(["--repo", str(REPO), "--out", str(out)] + argv)
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    return code, json.loads(Path(out).read_text("utf-8")), summary


def sha_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def expected_args(tmp_path, cells=CELLS):
    """--imua-expected and its sealed sha256 ([정의 A-6])."""
    expected = write_json(tmp_path / "expected.json", cells)
    return ["--imua-expected", str(expected), "--imua-expected-sha256", sha_of(expected)]


def imua_harness(tmp_path, capsys, monkeypatch, mutate=None, manifest_edit=None, extra=()):
    data = tmp_path / "data"
    a_type_inputs(data, mutate)
    elsewhere = tmp_path / "cwd"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)                    # the working directory is not the input folder
    common = ["--data-root", str(data), "--tag-mode", "imua", "--imua-ra", RA] + expected_args(tmp_path)
    code, man, _ = run_p2(common + ["imua-manifest"], tmp_path / "manifest.json", capsys)
    assert code == 0 and man["n_files"] == 5
    if manifest_edit:
        man["files"] = manifest_edit(man["files"])
        write_json(tmp_path / "manifest.json", man)
    return run_p2(common + list(extra) + ["harness", "--manifest", str(tmp_path / "manifest.json"),
                                          "--expect-head", FAKE_HEAD], tmp_path / "h.json", capsys)


def stop_codes_of(rep, bundle):
    return sorted({s["code"] for s in rep["bundles"][bundle]["stops"]})


# ------------------------------------------------------------------ [정의 A-1] tag mode
def test_tag_matches_imua_is_exact_suffix_only():
    assert P2.tag_matches(P2.TAG_V0 + IMUA, P2.TAG_V0, "imua")
    assert not P2.tag_matches(P2.TAG_V0, P2.TAG_V0, "imua")              # bare 436.8 tag = S-2 under imua
    assert not P2.tag_matches(P2.TAG_V0 + "_IMUAX", P2.TAG_V0, "imua")
    assert not P2.tag_matches(P2.TAG_V0 + "_IMUAR", P2.TAG_V0, "imua")
    assert P2.tag_matches(P2.TAG_V0, P2.TAG_V0, "4368") and not P2.tag_matches(P2.TAG_V0 + IMUA, P2.TAG_V0, "4368")
    for ctrl, tag in P2.U6_PAIR_TAGS.items():                             # U-6 pairs (R26-3 reading)
        assert P2.u6_pair_check({"controller": ctrl, "v5": {"controller_tag": tag + IMUA}}, "imua")[0]
        assert not P2.u6_pair_check({"controller": ctrl, "v5": {"controller_tag": tag}}, "imua")[0]


# ------------------------------------------------------------------ harness end to end, imua
def test_imua_harness_good_inputs_pass(tmp_path, capsys, monkeypatch, reduced_tables):
    code, rep, summary = imua_harness(tmp_path, capsys, monkeypatch)
    assert code == 0, rep["stop_codes"]
    assert set(rep["bundles"]) == {"H-1", "H-3", "H-4"}
    for b in ("H-1", "H-3", "H-4"):
        assert rep["bundles"][b]["stops"] == [] and rep["bundles"][b]["undecidable"] == [], b
    assert rep["bundles"]["H-4"]["imua_rows"] == {"judged": 3, "judged_expected": 3, "record": 1, "record_expected": 1}
    assert rep["imua"]["expected_imu_sensor"]["cells"] == {k: "object" for k in CELLS}
    assert rep["r4_input_check"]["expected_files"] == 5 and "stops" not in rep["r4_input_check"]
    assert "allowed_src_changes" not in summary


def test_imua_harness_bare_tag_and_block_s2(tmp_path, capsys, monkeypatch, reduced_tables):
    def mutate(lines):
        lines["h1"][0]["controller_tag"] = P2.TAG_V0                         # bare 436.8 tag
        lines["u6"][2]["v5"]["imu_sensor"] = CELLS["harness_c2"]             # IND line with the C2 cell
        del lines["u3_VB"][0]["v5"]["imu_sensor"]                            # block missing
        lines["u6_il"][0]["v5"]["imu_sensor"] = dict(CELLS["harness_ind"], rate_noise_std=0.01)
    code, rep, _ = imua_harness(tmp_path, capsys, monkeypatch, mutate)
    assert code == 2
    assert stop_codes_of(rep, "H-1") == ["S-2"] and stop_codes_of(rep, "H-3") == ["S-2"]
    h4 = [s for s in rep["bundles"]["H-4"]["stops"] if s["code"] == "S-2"]
    assert {s["where"].split(":")[1] for s in h4} == {"u6_b5_main_VB.json", "u6_b5_main_VB_IND_LAS.json"}
    assert all("[정의 A-2]" in s["why"] for s in h4)


def test_imua_harness_scope_missing_bundle_and_counts(tmp_path, capsys, monkeypatch, reduced_tables):
    extra_entry = {"bundle": "H-5", "path": "x/h5_u9_v0.jsonl", "format": "run_v5_jsonl", "kind": "V0"}

    def edit(files):
        return [f for f in files if f["bundle"] != "H-4"] + [extra_entry]
    code, rep, _ = imua_harness(tmp_path, capsys, monkeypatch, manifest_edit=edit)
    assert "H-5" not in rep["bundles"]                                       # [A-4]: no cell outside the scope
    assert rep["imua"]["scope"]["stop_codes"] == ["A-4"] and "A-4" in rep["stop_codes"]
    assert rep["bundles"]["H-4"]["stops"] == [] and len(rep["bundles"]["H-4"]["undecidable"]) == 1
    assert rep["bundles"]["H-4"]["missing_from_manifest"] is True            # input missing = 판정 불가
    assert code == 2

    def drop_line(lines):
        lines["h1"].pop()
    code, rep, _ = imua_harness(tmp_path / "b", capsys, monkeypatch, drop_line)
    assert "S-15" in stop_codes_of(rep, "H-1")
    assert any("[정의 A-3]" in s["why"] for s in rep["bundles"]["H-1"]["stops"])


def test_imua_harness_zero_rows_and_no_ra(tmp_path, capsys, monkeypatch, reduced_tables):
    def empty(lines):
        lines["u3_V0"].clear()
        lines["u3_VB"].clear()
    _, rep, _ = imua_harness(tmp_path, capsys, monkeypatch, empty)
    assert any("0 judged rows" in u["why"] for u in rep["bundles"]["H-3"]["undecidable"])
    data = tmp_path / "data"
    harness_argv = ["harness", "--manifest", str(tmp_path / "manifest.json"), "--expect-head", FAKE_HEAD]
    code, rep, _ = run_p2(["--data-root", str(data), "--tag-mode", "imua"] + expected_args(tmp_path / "e1")
                          + harness_argv, tmp_path / "n.json", capsys)             # no --imua-ra
    assert code == 2 and rep["bundles"] == {} and rep["stop_codes"] == ["S-11"]
    # [정의 A-6]: no expected file / a wrong sha = input error before any bundle
    code, rep, _ = run_p2(["--data-root", str(data), "--tag-mode", "imua", "--imua-ra", RA] + harness_argv,
                          tmp_path / "n2.json", capsys)
    assert code == 2 and rep["stop_codes"] == ["S-11"] and "bundles" not in rep
    bad = expected_args(tmp_path / "e2")
    bad[-1] = "0" * 64
    code, rep, _ = run_p2(["--data-root", str(data), "--tag-mode", "imua", "--imua-ra", RA] + bad + harness_argv,
                          tmp_path / "n3.json", capsys)
    assert code == 2 and "sha256" in rep["stops"][0]["why"]


def test_imua_other_subcommands(tmp_path, capsys):
    # [정의 A-12] (가): anchors = "해당 없음(A형)", not 판정 불가; [A-4]: oc5k / openloop / jp out of scope
    code, rep, _ = run_p2(["--tag-mode", "imua", "anchors", "--expect-head", FAKE_HEAD], tmp_path / "a.json", capsys)
    assert code == 0 and rep["imua_not_applicable"]["word"] == "해당 없음(A형)" and rep["stop_codes"] == []
    for argv in (["oc5k", "--row", "C-8a", "--probe", "x.json"], ["openloop", "--run", "C-6=x"],
                 ["jp", "--shadow", "s", "--batch", "b", "--expect-head", FAKE_HEAD]):
        code, rep, _ = run_p2(["--tag-mode", "imua"] + argv, tmp_path / f"{argv[0]}.json", capsys)
        assert code == 2 and rep["stop_codes"] == ["A-4"], argv


def test_json_value_equal_definition():
    """[정의 A-2] "JSON 값 같음": booleans and numbers are told apart, 1 = 1.0, order-free objects, ordered arrays."""
    eq = P2.json_value_equal
    assert eq({"a": 1, "b": [1, 2]}, {"b": [1.0, 2], "a": 1.0})
    assert not eq({"a": True}, {"a": 1}) and not eq(True, 1) and not eq(False, 0) and not eq(0, None)
    assert not eq([1, 2], [2, 1]) and not eq({"a": 1}, {"a": 1, "b": None}) and not eq("1", 1)
    assert eq(None, None) and eq("x", "x") and not eq([], {})
    code, why = P2.imu_sensor_check({"m": True}, {"harness_c2": {"m": 1}}, "harness_c2")
    assert code == "S-2" and "'m'" in why


# ------------------------------------------------------------------ U-3 / U-6 records, imua
def test_u3_u6_imua_blocks(tmp_path):
    v0 = write_json(tmp_path / "u3_p3b_V0.json", {"records": [u3_record("k1", "V0", P2.TAG_V0 + IMUA)]})
    bad = write_json(tmp_path / "u3_p3b_VB.json",
                     {"records": [u3_record("k1", "VB", P2.TAG_VB + IMUA, CELLS["harness_ind"])]})
    _, f = U3.recount_u3([{"setting": "V0", "path": str(v0)}, {"setting": "VB", "path": str(bad)}], None, None,
                         tag_mode="imua", imua_cells=CELLS)
    s2 = [s for s in f.stops if s["code"] == "S-2"]
    assert len(s2) == 1 and "u3_p3b_VB.json" in s2[0]["where"]
    _, f4368 = U3.recount_u3([{"setting": "V0", "path": str(v0)}], None, None)    # 4368: block not read
    assert not [s for s in f4368.stops if s["code"] == "S-2"]
    recs = [u6_record("c1", "C2", P2.TAG_VB + IMUA, CELLS["harness_c2"]),
            u6_record("c1", "ABL", P2.TAG_ABL + IMUA, CELLS["harness_c2"]),
            u6_record("c1", "IND", P2.TAG_IND + IMUA, CELLS["harness_c2"])]          # IND with the C2 cell
    main = write_json(tmp_path / "u6.json", {"records": recs})
    il = write_json(tmp_path / "u6_il.json",
                    {"records": [u6_record("c1", "IND_LAS", P2.TAG_IND_LAS + IMUA, CELLS["harness_ind"])]})
    _, f6 = U3.recount_u6([{"controller": None, "path": str(main)}, {"controller": "IND_LAS", "path": str(il)}],
                          None, "imua", CELLS)
    s2 = [s for s in f6.stops if s["code"] == "S-2"]
    assert len(s2) == 1 and s2[0]["where"].endswith("|IND")


def test_u3_main_imua_records_expected_file(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(U3, "U6_CASES", 1)
    monkeypatch.chdir(write_json(tmp_path / "cwd" / "x.json", {}).parent)
    main = write_json(tmp_path / "in" / "u6.json", {"records": [
        u6_record("c1", "C2", P2.TAG_VB + IMUA, CELLS["harness_c2"]),
        u6_record("c1", "ABL", P2.TAG_ABL + IMUA, CELLS["harness_c2"]),
        u6_record("c1", "IND", P2.TAG_IND + IMUA, CELLS["harness_ind"])]})
    il = write_json(tmp_path / "in" / "u6_il.json",
                    {"records": [u6_record("c1", "IND_LAS", P2.TAG_IND_LAS + IMUA, CELLS["harness_ind"])]})
    exp = write_json(tmp_path / "in" / "expected.json", CELLS)
    allowed = tmp_path / "in" / "allowed.txt"
    allowed.write_bytes(b"03_src/a.py\n03_src/b.py\n")
    code = U3.main(["--repo", str(REPO), "--out", str(tmp_path / "o.json"), "--tag-mode", "imua",
                    "--imua-expected", str(exp), "--imua-expected-sha256", sha_of(exp),
                    "--allowed-src-changes", str(allowed), "--allowed-src-changes-sha256", sha_of(allowed),
                    "--u6", f"ALL={main}", "--u6", f"IND_LAS={il}", "--expect-head", FAKE_HEAD])
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    rep = json.loads((tmp_path / "o.json").read_text("utf-8"))
    assert code == 0 and rep["stop_codes"] == []
    assert rep["imua"]["expected_imu_sensor"]["sha256"] is not None
    assert summary["allowed_src_changes"]["n_paths"] == 2 and summary["allowed_src_changes"]["form_ok"] is True
    assert "allowed_src_changes" not in rep


# ------------------------------------------------------------------ [정의 A-5]
def test_allowed_src_changes_record_and_parsers(tmp_path):
    good = tmp_path / "good.txt"
    good.write_bytes(b"03_src/a.py\n03_src/b.py\n")
    rec = P2.allowed_src_record(good)
    assert rec["form_ok"] is True and rec["n_paths"] == 2 and rec["exists"] is True
    for name, raw in (("crlf", b"03_src/a.py\r\n"), ("unsorted", b"b\na\n"), ("blank", b"a\n\nb\n"),
                      ("noeol", b"a"), ("backslash", b"03_src\\a.py\n")):
        p = tmp_path / name
        p.write_bytes(raw)
        assert P2.allowed_src_record(p)["form_ok"] is False, name
    assert P2.allowed_src_record(tmp_path / "none.txt")["exists"] is False      # never a stop
    assert P2.allowed_src_record(None) is None
    a = P2.build_parser().parse_args(["harness", "--manifest", "m", "--expect-head", FAKE_HEAD,
                                      "--allowed-src-changes", "f"])
    assert a.allowed_src_changes == "f"
    a = P2.build_parser().parse_args(["--allowed-src-changes", "g", "jp", "--shadow", "s", "--batch", "b",
                                      "--expect-head", FAKE_HEAD])
    assert a.allowed_src_changes == "g"                                          # SUPPRESS keeps the top value
    d = X16.build_parser().parse_args(["d1", "--expect-head", FAKE_HEAD, "--allowed-src-changes", "f", "--",
                                       "--h1", "x"])
    assert d.allowed_src_changes == "f" and [x for x in d.d1_args if x != "--"] == ["--h1", "x"]
    assert X16.build_parser().parse_args(["--allowed-src-changes", "f", "items"]).allowed_src_changes == "f"


def test_d1_wrapper_does_not_pass_allowed_list(tmp_path, capsys, monkeypatch):
    seen = {}

    class FakeD1:
        @staticmethod
        def main(rest):
            seen["rest"] = rest
            return 0

    class FakeSpec:
        class loader:          # noqa: N801  (stands in for the spec loader)
            @staticmethod
            def exec_module(module):
                return None
    fake_util = argparse.Namespace(spec_from_file_location=lambda name, path: FakeSpec,
                                   module_from_spec=lambda spec: FakeD1)
    monkeypatch.setattr(X16, "importlib", argparse.Namespace(util=fake_util))
    allowed = tmp_path / "allowed.txt"
    allowed.write_bytes(b"03_src/a.py\n")
    code = X16.main(["--repo", str(REPO), "d1", "--expect-head", FAKE_HEAD, "--allowed-src-changes", str(allowed),
                     "--", "--h1", "x.jsonl"])
    first = json.loads(capsys.readouterr().out.strip().splitlines()[0])
    assert code == 0 and "--allowed-src-changes" not in seen["rest"] and str(allowed) not in seen["rest"]
    assert first["head_check"]["ok"] is True and first["allowed_src_changes"]["sha256"] is not None


# ------------------------------------------------------------------ Chrono rows, imua
def scm_c5_result(tag, block):
    res = {"args": {"soil": "J1", "extend_start_tracked": True, "duration": 160.0}, "num_threads_chrono": 4,
           "placement": {"omp_wait_policy": "PASSIVE"},
           "hull_hook": {"requested": "fast", "mode": "fast", "fallback_reason": None, "env": {}},
           "controller_tag": tag,
           "v5_hydraulics": {"controller_tag": tag, "hydraulic_options": {"extend_start_tracked": True}},
           "c2_setup": {"k1_order_gate": "preset", "k1_order_gate_effective": True,
                        "expect_controller": {"name": tag, "ok": True}},
           "controller_meta": {"liftoff_approach_slow": {"settings": dict(P2.LAS_PRESET), "start_s": None},
                               "two_pressure": {"settings": {"extend_start_rule": "tracked_bound"}},
                               "slope_clearance_margin": {"settings": {"flat_soil_margin_order_gate": True},
                                                          "order_gate": {"enabled": True, "decisions": []}}},
           "events": []}
    if block is not None:
        res["controller_meta"]["imu_sensor"] = block
    return res


TAIL_436 = ["level", "--threads", "4", "--expect-controller", P2.TAG_VB, "--extend-start-tracked"]


def a_type_tail(tag):
    tail = list(TAIL_436)
    tail[tail.index("--expect-controller") + 1] = tag
    return tail + list(P2.IMUA_A_TYPE_ARGS)


def chrono_batch(root, rows, c5_cases=None):
    """rows: [(case, criteria id, result)] -> a synthetic A-type batch, the rows manifest (the 436.8 C-5 entries of the
    same case names + the batch itself), imua_c5_manifest.json and the batch's imua_rows.json ([정의 A-11])."""
    bd = root / "batch_V5-IMUA-C5_20990101_000000"
    cases = []
    for case, cid, res in rows:
        write_json(bd / case / "result.json", res)
        tag = res["c2_setup"]["expect_controller"]["name"]
        cases.append({"case": case, "rc": 0, "pool": "pcore", "planned_pool": "pcore", "criteria_id": cid,
                      "v5_setting": "VB", "start_env": {"OMP_WAIT_POLICY": "PASSIVE"}, "hull_hook_env": None,
                      "hull_hook_requested": "fast", "hull_hook_effective": {"mode": "fast", "fallback_reason": None},
                      "code_at_launch": {"git": {"head": "a" * 40, "dirty": []}},
                      "argv": ["python.exe", "run_S9.py"] + a_type_tail(tag)})
    write_json(bd / "batch.json", {"batch": "V5-IMUA-C5", "mixed_hull_mode": False, "cases": cases})
    c5_cases = [c["case"] for c in cases if c["criteria_id"] == "C-5"] if c5_cases is None else c5_cases
    write_json(root / "rows_manifest.json", {"batches": {
        "V5-IMUA-C5": {"rows": [{"case": c["case"], "v5_setting": "VB"} for c in cases]},
        "V5-RESUME-K1-C5": {"rows": [{"case": c, "v5_setting": "VB", "argv_tail": TAIL_436} for c in c5_cases]}}})
    block = {"n": len(c5_cases), "rows": [{"case": c} for c in c5_cases]}
    write_json(root / "imua_c5_manifest.json", {"batches": {"V5-IMUA-C5": block}})
    write_json(bd / "imua_rows.json", block)
    return bd


def run_chrono(tmp_path, capsys, monkeypatch, rows, mode=("--tag-mode", "imua"), edit=None):
    monkeypatch.setattr(P2, "IMUA_JUDGED_ROWS", dict(P2.IMUA_JUDGED_ROWS, **{"C-5": 1}))
    bd = chrono_batch(tmp_path / "data", rows)
    if edit:
        edit(tmp_path / "data", bd)
    c5 = tmp_path / "data" / "imua_c5_manifest.json"
    cwd = tmp_path / "cwd"
    cwd.mkdir(exist_ok=True)
    monkeypatch.chdir(cwd)
    return run_p2(list(mode) + expected_args(tmp_path) + ["--imua-c5-manifest", str(c5), "--imua-c5-manifest-sha256",
                                                          sha_of(c5), "chrono", "--batch", str(bd), "--rows-manifest",
                                                          str(tmp_path / "data" / "rows_manifest.json"),
                                                          "--git-at-start", "a" * 40],
                  tmp_path / "c.json", capsys)


def test_imua_chrono_rows(tmp_path, capsys, monkeypatch):
    good = scm_c5_result(P2.TAG_VB + IMUA, CELLS["chrono_c2"])
    code, rep, _ = run_chrono(tmp_path, capsys, monkeypatch, [("G5", "C-5", good)])
    assert "S-2" not in rep["stop_codes"] and "A-4" not in rep["stop_codes"] and "S-15" not in rep["stop_codes"]
    assert rep["rows"][0]["imua_sensor_block"] == "equal"
    bare = scm_c5_result(P2.TAG_VB, CELLS["chrono_c2"])
    _, rep, _ = run_chrono(tmp_path / "b", capsys, monkeypatch, [("G5", "C-5", bare)])
    assert "S-2" in rep["stop_codes"]
    diff = scm_c5_result(P2.TAG_VB + IMUA, CELLS["harness_c2"])          # the harness raw_imu text
    _, rep, _ = run_chrono(tmp_path / "c", capsys, monkeypatch, [("G5", "C-5", diff)])
    assert any("raw_imu" in s["why"] for s in rep["stops"] if s["code"] == "S-2")
    _, rep, _ = run_chrono(tmp_path / "d", capsys, monkeypatch, [("G5", "C-5", good), ("X2", "C-2", good)])
    assert rep["imua"]["scope"]["stop_codes"] == ["A-4"] and [r["case"] for r in rep["rows"]] == ["G5"]


def test_imua_chrono_a11_rows_and_inputs(tmp_path, capsys, monkeypatch):
    good = scm_c5_result(P2.TAG_VB + IMUA, CELLS["chrono_c2"])

    def other_rows(_data, bd):          # imua_rows.json differs from the sealed rows list
        write_json(bd / "imua_rows.json", {"n": 2, "rows": [{"case": "G5"}, {"case": "G6"}]})
    _, rep, _ = run_chrono(tmp_path / "a", capsys, monkeypatch, [("G5", "C-5", good)], edit=other_rows)
    assert any("[정의 A-11]" in s["why"] and s["code"] == "S-15" for s in rep["stops"])

    def setting_differs(_data, bd):     # batch v5_setting differs from the 436.8 entry
        b = json.loads((bd / "batch.json").read_text("utf-8"))
        b["cases"][0]["v5_setting"] = "V0"
        write_json(bd / "batch.json", b)
    _, rep, _ = run_chrono(tmp_path / "b", capsys, monkeypatch, [("G5", "C-5", good)], edit=setting_differs)
    assert any("v5_setting" in s["why"] and s["code"] == "S-2" for s in rep["stops"])
    cells = dict(CELLS, chrono_c2=None)       # [정의 A-2]: chrono_c2 null = C-5 input error
    bd = chrono_batch(tmp_path / "c" / "data", [("G5", "C-5", good)])
    c5 = tmp_path / "c" / "data" / "imua_c5_manifest.json"
    code, rep, _ = run_p2(["--tag-mode", "imua"] + expected_args(tmp_path / "c", cells)
                          + ["--imua-c5-manifest", str(c5), "--imua-c5-manifest-sha256", sha_of(c5), "chrono", "--batch",
                             str(bd), "--rows-manifest", str(tmp_path / "c" / "data" / "rows_manifest.json"),
                             "--git-at-start", "a" * 40], tmp_path / "c.json", capsys)
    assert code == 2 and rep["rows"] == [] and rep["stop_codes"] == ["S-11"]


def test_imua_l2b_folder_and_attributes(tmp_path):
    """[정의 A-11]: L2b folder = s8c_check.batch_dir/<--only> equal to the last case-log runner line; the tag and
    the argv tail come from the 436.8 entry."""
    bd = tmp_path / "S9" / "batch_V5-IMUA-C5_20990101_000000"
    run = tmp_path / "S8" / "v5s3_VB_E_G4_Fs4_20990101_000001"
    write_json(run / "E_G4_Fs4" / "result.json", {})
    bd.mkdir(parents=True)
    row = {"case": "E_G4_Fs4", "argv": ["python.exe", "run_S8C.py", "run", "--only", "E_G4_Fs4"],
           "s8c_check": {"batch_dir": str(run)}}
    (bd / "E_G4_Fs4.log").write_text(f"x\nbatch wall 1.0 s -> {tmp_path / 'S8' / 'old'}\nbatch wall 2.0 s -> {run}\n",
                                     "utf-8")
    res, rec = P2.imua_l2b_result(bd, row, tmp_path)
    assert res == run / "E_G4_Fs4" / "result.json" and rec["folder"]
    (bd / "E_G4_Fs4.log").write_text(f"batch wall 2.0 s -> {tmp_path / 'S8' / 'other'}\n", "utf-8")
    res, rec = P2.imua_l2b_result(bd, row, tmp_path)
    assert res is None and "differs" in rec["why"]
    (bd / "E_G4_Fs4.log").unlink()
    assert P2.imua_l2b_result(bd, row, tmp_path)[0] is None
    entry = {"case": "x", "v5_setting": "LS1", "argv_tail": TAIL_436}
    want, problems = P2.imua_row_attributes({"v5_setting": "LS1",
                                             "argv": ["p", "run_S9.py"] + a_type_tail(P2.TAG_VB + IMUA)}, entry)
    assert want == P2.TAG_VB + IMUA and problems == []
    _, problems = P2.imua_row_attributes({"v5_setting": "LS1", "argv": ["p", "run_S9.py"] + TAIL_436}, entry)
    assert problems and "argv tail" in problems[0]


# ------------------------------------------------------------------ 4368 mode = T26'
@pytest.fixture(scope="module")
def t26b_tools(tmp_path_factory):
    """The T26' versions of p2_4368.py / p2_u3.py / p2_x16.py (one folder, so they import each other)."""
    root = tmp_path_factory.mktemp("tools_t26b") / "path2"
    root.mkdir()
    for name in ("p2_4368.py", "p2_u3.py", "p2_x16.py"):
        blob = subprocess.run(["git", "-C", str(REPO), "show", f"{T26B}:{TOOLS_REL}/path2/{name}"],
                              capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
        (root / name).write_bytes(blob)
    mods = {"p2": load_module("t26b_p2_4368", root / "p2_4368.py"), "u3": load_module("t26b_p2_u3", root / "p2_u3.py")}
    for m in (mods["p2"], mods["u3"].core):
        m.git_head = lambda repo: FAKE_HEAD
    return mods


def comparable(report):
    return {k: v for k, v in report.items() if k not in VOLATILE_KEYS}


def run_main_report(module, argv, out, capsys):
    code = module.main(["--repo", str(REPO), "--out", str(out)] + argv)
    capsys.readouterr()
    return code, comparable(json.loads(Path(out).read_text("utf-8")))


def test_4368_harness_and_chrono_equal_t26b(tmp_path, capsys, monkeypatch, t26b_tools):
    # harness bundles outside the 5.1 table (no supplement-4 input check), one run_v5 file and one u6 file
    h1 = write_jsonl(tmp_path / "h1.jsonl", [d1_line(1, "V0", P2.TAG_V0, None), d1_line(2, "V0", P2.TAG_VB, None)])
    u6 = write_json(tmp_path / "u6_b5_main_VB.json", {"records": [
        u6_record("c1", "C2", P2.TAG_VB, None), u6_record("c1", "ABL", P2.TAG_ABL + IMUA, None)]})
    man = write_json(tmp_path / "m.json", {"files": [
        {"bundle": "T-H1", "path": str(h1), "format": "run_v5_jsonl", "kind": "V0"},
        {"bundle": "T-H4", "path": str(u6), "format": "u3_json", "kind": "by_setting"}]})
    argv = ["harness", "--manifest", str(man), "--expect-head", FAKE_HEAD]
    old = run_main_report(t26b_tools["p2"], argv, tmp_path / "old.json", capsys)
    new = run_main_report(P2, argv, tmp_path / "new.json", capsys)
    assert old == new and old[0] == 2
    good = scm_c5_result(P2.TAG_VB, None)
    bd = chrono_batch(tmp_path / "data", [("G5", "C-5", good), ("X2", "C-2", good)])
    argv = ["chrono", "--batch", str(bd), "--rows-manifest", str(tmp_path / "data" / "rows_manifest.json"),
            "--git-at-start", "a" * 40, "--check-counts"]
    old = run_main_report(t26b_tools["p2"], argv, tmp_path / "old_c.json", capsys)
    new = run_main_report(P2, argv, tmp_path / "new_c.json", capsys)
    assert old == new


def test_4368_u3_main_equal_t26b(tmp_path, capsys, t26b_tools):
    recs = [u6_record("c1", "C2", P2.TAG_VB, None), u6_record("c1", "ABL", P2.TAG_ABL, None),
            u6_record("c1", "IND", P2.TAG_IND, None)]
    main = write_json(tmp_path / "u6.json", {"records": recs})
    v0 = write_json(tmp_path / "u3_p3b_V0.json", {"records": [u3_record("k1", "V0", P2.TAG_V0, None)]})
    argv = ["--u6", f"ALL={main}", "--u3", f"V0={v0}", "--expect-head", FAKE_HEAD]
    old = run_main_report(t26b_tools["u3"], argv, tmp_path / "old.json", capsys)
    new = run_main_report(U3, argv, tmp_path / "new.json", capsys)
    assert old == new


def test_v5c_imua_stops_a4_and_records_allowed(tmp_path, capsys):
    """[정의 A-4]: the v5c bundles are not made under imua (stop before any judgement, inputs not read)."""
    s1 = load_module("p2a_p2v5c_stage1", HERE.parent / "path2_v5c" / "p2v5c_stage1.py")
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True,
                          stdin=subprocess.DEVNULL).stdout.strip()
    allowed = tmp_path / "allowed.txt"
    allowed.write_bytes(b"03_src/a.py\n")
    out = tmp_path / "s1.json"
    code = s1.main(["--repo", str(REPO), "--out", str(out), "--expect-head", head, "--tag-mode", "imua",
                    "--allowed-src-changes", str(allowed), "stage1", "--h9", str(tmp_path / "missing_h9.jsonl"),
                    "--h10", str(tmp_path / "missing_h10.jsonl")])
    summary = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    rep = json.loads(out.read_text("utf-8"))
    assert code == 2 and rep["stop_codes"] == ["A-4"] and rep["imports"]["ok"] is True
    assert summary["allowed_src_changes"]["exists"] is True
    common = load_module("p2a_p2v5c_common", HERE.parent / "path2_v5c" / "p2v5c_common.py")
    for t in (P2.TAG_VB, P2.TAG_VB + IMUA, P2.TAG_VB + "_IMUAX", None):
        for mode in ("4368", "imua"):
            assert common.tag_matches(t, P2.TAG_VB, mode) == P2.tag_matches(t, P2.TAG_VB, mode), (t, mode)


def test_parser_tag_mode_default():
    assert P2.build_parser().parse_args(["seal"]).tag_mode == "4368"
    assert isinstance(P2.build_parser(), argparse.ArgumentParser)
