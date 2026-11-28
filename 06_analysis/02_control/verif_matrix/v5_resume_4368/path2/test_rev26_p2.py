"""rev26 (f6591836...) self-tests of the path-2 tools on synthetic fixtures only.

No 436.8 result is read: every input is written under pytest's tmp_path, and every run that would otherwise fall
back to a result folder of the checkout gets a synthetic ``--data-root`` / ``--las-k1-dir``. The 932f1fb tool
versions used for the "no ``--data-root`` = 932f1fb" checks come from ``git show 932f1fb:<file>``.

Rules: ``v5_resume_4368_rules_rev26.md`` 1.1 (R26-1, R26-3, 모드), 2절 (B-5 ``--data-root``, RD-2), 5 (e) (f) (h).
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
BASE_COMMIT = "932f1fb1724f074e4ee93a9c02193c7c840d13c4"
TOOLS_REL = "06_analysis/02_control/verif_matrix/v5_resume_4368"
IMUA = "_IMUA"
# keys that differ between two runs of the same input by construction (run time, tool bytes, the argv list)
VOLATILE_KEYS = ("created", "tool_sha256", "argv")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P2 = load_module("rev26t_p2_4368", HERE / "p2_4368.py")
U3 = load_module("rev26t_p2_u3", HERE / "p2_u3.py")
X16 = load_module("rev26t_p2_x16", HERE / "p2_x16.py")
HEAD = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True,
                      stdin=subprocess.DEVNULL).stdout.strip()


def stand_in_is_p3(tag):
    return tag is not None and "_P3" in tag


@pytest.fixture(scope="module")
def old_tools(tmp_path_factory):
    """The 932f1fb versions of p2_4368.py / p2_u3.py / p2_x16.py (one folder, so they import each other)."""
    root = tmp_path_factory.mktemp("tools_932f1fb") / "path2"
    root.mkdir()
    for name in ("p2_4368.py", "p2_u3.py", "p2_x16.py"):
        blob = subprocess.run(["git", "-C", str(REPO), "show", f"{BASE_COMMIT}:{TOOLS_REL}/path2/{name}"],
                              capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
        (root / name).write_bytes(blob)
    return {"p2": load_module("old932_p2_4368", root / "p2_4368.py"),
            "u3": load_module("old932_p2_u3", root / "p2_u3.py"),
            "x16": load_module("old932_p2_x16", root / "p2_x16.py")}


def run_tool(module, argv, out, capsys):
    """(exit code, report) of one ``main`` run; ``argv`` carries the real checkout HEAD where a head is expected."""
    code = module.main(["--repo", str(REPO), "--out", str(out)] + argv)
    capsys.readouterr()
    return code, json.loads(Path(out).read_text("utf-8"))


def comparable(report, drop=()):
    return {k: v for k, v in report.items() if k not in VOLATILE_KEYS + tuple(drop)}


def all_keys(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from all_keys(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from all_keys(v)


# ------------------------------------------------------------------ synthetic harness lines
def resume_k1_block(applicable=True, abl=False):
    if not applicable:
        return {"applicable": False, "reason": "no C2"}
    las = dict(P2.LAS_PRESET, require_soil_response=not abl)
    return {"applicable": True, "k1_order_gate_request": "preset", "k1_order_gate_effective": True,
            "liftoff_approach_slow": {"settings": las},
            "slope_clearance_margin": {"settings": {"flat_soil_margin_order_gate": True, "flat_soil_margin_m": 0.03},
                                       "order_gate": {"enabled": True, "decisions": []}},
            "event_counts": {"flat_soil_margin_skipped_order": 0}}


def run_v5_line(i, tag):
    return {"job": {"d1": {"key": f"D1|H-R-0|rigid|T|flat|K1|{i}", "group": "H-R-0", "base": "rigid",
                           "patch_leg": None, "sink": None}, "setting": "V0", "eps": 0.0},
            "controller_tag": tag, "commands_sha256": f"{i:064x}", "resume_k1": resume_k1_block()}


def u6_line(case, controller=None, tag=None):
    """A u6 b5 stored line; ``None`` leaves the field out."""
    block = resume_k1_block(applicable=controller in ("C2", "ABL"), abl=controller == "ABL")
    v5 = {"v5_setting": "VB", "resume_k1": block}
    if tag is not None:
        v5["controller_tag"] = tag
    rec = {"case": case, "src": "H1|J1|B|top|flat", "v5": v5, "lite_pass": True, "official_verdict": "pass",
           "crawler_liftoff_fail": False, "commands_sha256": "h"}
    if controller is not None:
        rec["controller"] = controller
    return rec


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj), "utf-8")
    return path


def write_jsonl(path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(x) + "\n" for x in lines), "utf-8")
    return path


# rev26 5 (e): the four pairs pass; five fixtures fail (tag only / controller only / both differ / a field missing /
# a controller that is not in the table), each S-2
PASSING_PAIRS = (("P-C2", "C2", P2.TAG_VB), ("P-ABL", "ABL", P2.TAG_ABL), ("P-IND", "IND", P2.TAG_IND))
PASSING_IND_LAS = ("P-INDLAS", "IND_LAS", P2.TAG_IND_LAS)
FAILING_FIXTURES = {
    "tag_only": ("E-tag", "IND", P2.TAG_VB),                  # the C2 pair tag on another controller
    "controller_only": ("E-ctrl", "C2", P2.TAG_V0),           # C2 with a tag that is not its pair
    "both_differ": ("E-both", "ABL", "final_C4G2_K1"),        # neither side is the ABL pair
    "controller_missing": ("E-noctrl", None, P2.TAG_VB),      # "하나 이상 없음"
    "tag_missing": ("E-notag", "C2", None),                   # "하나 이상 없음"
    "unknown_controller": ("E-name", "C3", P2.TAG_VB),        # not C2 / ABL / IND / IND_LAS
}


def u6_files(folder, extra=()):
    main = write_json(folder / "u6_b5_main_VB.json",
                      {"records": [u6_line(*p) for p in PASSING_PAIRS] + [u6_line(*p) for p in extra]})
    ind_las = write_json(folder / "u6_b5_main_VB_IND_LAS.json", {"records": [u6_line(*PASSING_IND_LAS)]})
    return main, ind_las


# bundle names outside the rules-5.1 table, so the supplement 4-4 input check (which looks for the 436.8 result
# files under the data root) does not run on these synthetic manifests
B_H1, B_H4 = "T-H1", "T-H4"


def harness(tmp_path, capsys, files, extra_args=(), module=P2, name="o.json"):
    man = write_json(tmp_path / f"manifest_{name}", {"files": files})
    return run_tool(module, list(extra_args) + ["harness", "--manifest", str(man), "--expect-head", HEAD],
                    tmp_path / name, capsys)


def stops_for(report, bundle, case):
    return [s for s in report["bundles"][bundle]["stops"] if f":{case}" in s["where"]]


def u6_manifest(main, ind_las):
    return [{"bundle": B_H4, "path": str(main), "format": "u3_json", "kind": "by_setting"},
            {"bundle": B_H4, "path": str(ind_las), "format": "u3_json", "kind": "IND_LAS"}]


# ------------------------------------------------------------------ R26-3 (e)
def test_r263_pair_table():
    for case, controller, tag in PASSING_PAIRS + (PASSING_IND_LAS,):
        assert P2.u6_pair_check(u6_line(case, controller, tag)) == (True, None)
    for case, controller, tag in FAILING_FIXTURES.values():
        ok, why = P2.u6_pair_check(u6_line(case, controller, tag))
        assert ok is False and why.startswith("R26-3"), case
    # no suffix predicate: a longer or a shorter tag is another string
    assert not P2.u6_pair_check(u6_line("x", "ABL", P2.TAG_ABL + "_TCL"))[0]
    assert not P2.u6_pair_check(u6_line("x", "ABL", "ABL_LAS"))[0]
    # the file-head <controller>.controller_tag block is not read
    rec = u6_line("x", "C2", None)
    rec["C2"] = {"controller_tag": P2.TAG_VB}
    assert not P2.u6_pair_check(rec)[0]


def test_r263_harness_five_fixtures_s2_four_pairs_pass(tmp_path, capsys):
    main, ind_las = u6_files(tmp_path, extra=FAILING_FIXTURES.values())
    _, rep = harness(tmp_path, capsys, u6_manifest(main, ind_las))
    for label, (case, _c, _t) in FAILING_FIXTURES.items():
        codes = [s["code"] for s in stops_for(rep, B_H4, case)]
        assert codes == ["S-2"], (label, codes)                 # S-2 only: no S-11 / S-3 on these lines
    for case, _c, _t in PASSING_PAIRS + (PASSING_IND_LAS,):
        assert stops_for(rep, B_H4, case) == [], case
    assert rep["bundles"][B_H4]["tags"].get(str(None)) == 1      # the tag-missing line is counted as None


def test_r263_u6_five_fixtures_s2_four_pairs_pass(tmp_path):
    main, ind_las = u6_files(tmp_path, extra=FAILING_FIXTURES.values())
    _, fnd = U3.recount_u6([{"controller": None, "path": str(main)},
                            {"controller": "IND_LAS", "path": str(ind_las)}], stand_in_is_p3)
    for label, (case, _c, _t) in FAILING_FIXTURES.items():
        codes = [s["code"] for s in fnd.stops if f":{case}|" in s["where"]]
        assert codes == ["S-2"], (label, codes)
    for case, _c, _t in PASSING_PAIRS + (PASSING_IND_LAS,):
        assert not [s for s in fnd.stops if f":{case}|" in s["where"]], case


def test_r263_pair_ok_in_the_other_column_stays_g2(tmp_path):
    # a passing pair (IND, IND) read in the IND_LAS column: R26-3 passes, the column tag check (G-2) still applies
    ind_las = write_json(tmp_path / "u6_il.json", {"records": [u6_line("c0", "IND", P2.TAG_IND)]})
    _, fnd = U3.recount_u6([{"controller": "IND_LAS", "path": str(ind_las)}], stand_in_is_p3)
    assert [s["code"] for s in fnd.stops if ":c0|" in s["where"]] == ["G-2"]


def test_r263_u3_main_exit_2_on_s2_only(tmp_path, capsys, monkeypatch):
    # one case per controller column, so the only stop is the R26-3 one (U6_CASES patched to 1)
    monkeypatch.setattr(U3, "U6_CASES", 1)
    main = write_json(tmp_path / "u6_main.json", {"records": [u6_line("c0", c, t) for _k, c, t in PASSING_PAIRS]})
    good = write_json(tmp_path / "u6_il_good.json", {"records": [u6_line("c0", "IND_LAS", P2.TAG_IND_LAS)]})
    bad = write_json(tmp_path / "u6_il_bad.json", {"records": [u6_line("c0", "IND_LAS", P2.TAG_VB)]})
    code, rep = run_tool(U3, ["--u6", f"ALL={main}", "--u6", f"IND_LAS={good}", "--expect-head", HEAD],
                         tmp_path / "good.json", capsys)
    assert code == 0 and rep["stop_codes"] == []
    code, rep = run_tool(U3, ["--u6", f"ALL={main}", "--u6", f"IND_LAS={bad}", "--expect-head", HEAD],
                         tmp_path / "bad.json", capsys)
    assert code == 2 and rep["stop_codes"] == ["S-2"]


# ------------------------------------------------------------------ 모드 (f)
def test_tag_mode_harness_imua_suffix(tmp_path, capsys):
    h1 = write_jsonl(tmp_path / "h1.jsonl", [run_v5_line(1, P2.TAG_V0 + IMUA)])
    main = write_json(tmp_path / "u6_b5_main_VB.json", {"records": [u6_line("I-ABL", "ABL", P2.TAG_ABL + IMUA)]})
    files = [{"bundle": B_H1, "path": str(h1), "format": "run_v5_jsonl", "kind": "V0"},
             {"bundle": B_H4, "path": str(main), "format": "u3_json", "kind": "by_setting"}]
    _, rep = harness(tmp_path, capsys, files)
    assert [s["code"] for s in rep["bundles"][B_H1]["stops"]] == ["S-2"]
    assert [s["code"] for s in stops_for(rep, B_H4, "I-ABL")] == ["S-2"]
    # P2A (v5 paper A-type rules draft r11 [정의 A-4]): under imua the synthetic T-* bundles are outside the scope,
    # so no cell is made (the imua harness end to end is in test_p2a_imua.py)
    _, rep_imua = harness(tmp_path, capsys, files, ["--tag-mode", "imua", "--imua-ra", "a" * 40],
                          name="o_imua.json")
    # (r14 [정의 A-6]: without the sealed expected file the imua run stops as an input error before any cell)
    assert rep_imua.get("bundles", {}).keys() <= {"H-1", "H-3", "H-4"} and B_H1 not in rep_imua.get("bundles", {})
    assert set(rep_imua["stop_codes"]) & {"A-4", "S-11"}
    # the mode is not written as a key
    assert "tag_mode" not in set(all_keys(rep_imua))
    # only the exact "_IMUA" ending is accepted, nothing is stripped; r11 [정의 A-1]: the bare tag is S-2 under imua
    assert P2.tag_matches(P2.TAG_V0 + IMUA, P2.TAG_V0, "imua")
    assert not P2.tag_matches(P2.TAG_V0 + "_IMUAX", P2.TAG_V0, "imua")
    assert not P2.tag_matches(P2.TAG_V0 + IMUA, P2.TAG_V0, "4368")
    assert not P2.tag_matches(P2.TAG_V0, P2.TAG_V0, "imua")


def test_tag_mode_u3_and_u6(tmp_path):
    v0 = write_json(tmp_path / "u3_p3b_V0.json", {"records": [
        {"suite": "p3b", "id": "k1", "verdict": "pass", "flags": [],
         "v5": {"v5_setting": "V0", "controller_tag": U3.TAG["V0"] + IMUA, "definition_sha256": "x", "code": {},
                "head_only_declared": True, "has_rod_reading": False, "j_p3": "not_applicable"}}]})
    _, f_default = U3.recount_u3([{"setting": "V0", "path": str(v0)}], None, stand_in_is_p3)
    _, f_imua = U3.recount_u3([{"setting": "V0", "path": str(v0)}], None, stand_in_is_p3, tag_mode="imua")
    assert any(s["code"] == "G-2" and "!=" in s["why"] for s in f_default.stops)
    assert not any(s["code"] == "G-2" and "!=" in s["why"] for s in f_imua.stops)
    main = write_json(tmp_path / "u6.json", {"records": [u6_line("I-IND", "IND", "IND" + IMUA)]})
    _, f6 = U3.recount_u6([{"controller": None, "path": str(main)}], None)
    _, f6_imua = U3.recount_u6([{"controller": None, "path": str(main)}], None, "imua")
    assert [s["code"] for s in f6.stops if "I-IND" in s["where"]] == ["S-2"]
    assert not [s for s in f6_imua.stops if "I-IND" in s["where"]]


def test_tag_mode_argument():
    with pytest.raises(SystemExit):
        P2.build_parser().parse_args(["--tag-mode", "other", "seal"])
    assert P2.build_parser().parse_args(["seal"]).tag_mode == "4368"


# ------------------------------------------------------------------ R26-1
def u3_v5(setting):
    return {"v5_setting": setting, "controller_tag": U3.TAG[setting], "definition_sha256": "x", "code": {},
            "head_only_declared": True, "has_rod_reading": False,
            "j_p3": "no_rod_reading" if setting == "VB" else "not_applicable"}


def u3_screen(key, setting, verdict="pass"):
    return {"key": key, "verdict": verdict, "flags": [], "v5": u3_v5(setting)}


def u3_wrapper(key, setting, verdict="pass", suite="p3b"):
    return {"suite": suite, "id": key, "verdict": verdict, "flags": [], "v5": u3_v5(setting)}


def screen_pair(folder):
    v0 = write_json(folder / "u3_C_V0.json", {"results": [u3_screen("g6|G1+J1@FL|top|Fs8", "V0"),
                                                          u3_screen("g6r|rigid+J1@FL|top|Fs8", "V0")]})
    vb = write_json(folder / "u3_C_VB.json", {"results": [u3_screen("g6|G1+J1@FL|top|Fs8", "VB", "fail"),
                                                          u3_screen("g6r|rigid+J1@FL|top|Fs8", "VB")]})
    return [{"setting": "V0", "path": str(v0)}, {"setting": "VB", "path": str(vb)}]


def wrapper_pair(folder):
    v0 = write_json(folder / "u3_p3b_V0.json", {"records": [u3_wrapper("H1|J1|B|top|k1", "V0")]})
    vb = write_json(folder / "u3_p3b_VB.json", {"records": [u3_wrapper("H1|J1|B|top|k1", "VB", "fail")]})
    return [{"setting": "V0", "path": str(v0)}, {"setting": "VB", "path": str(vb)}]


def test_r261_screen_keys_pair_and_g5(tmp_path, old_tools):
    files = screen_pair(tmp_path)
    body, fnd = U3.recount_u3(files, None, stand_in_is_p3)
    assert not [s for s in fnd.stops if s["where"] == "pairs"]           # V0 / VB pair on the stored key
    assert body["vb_unique_fail"] == ["g6|G1+J1@FL|top|Fs8"]             # the results[].key string as is
    assert [r["key"] for r in body["G-5_list"]["rows"]] == ["g6|G1+J1@FL|top|Fs8"]
    assert set(body["counts"]["V0"]) == {None}                          # no file name used as a suite
    # 932f1fb mixed the file name into the key: the same fixture has no pairs and no G-5 row there
    old_body, old_fnd = old_tools["u3"].recount_u3(files, None, stand_in_is_p3)
    assert [s for s in old_fnd.stops if s["where"] == "pairs"] and old_body["vb_unique_fail"] == []


def test_r261_wrapper_keys_unchanged(tmp_path, old_tools):
    files = wrapper_pair(tmp_path)
    new_body, new_fnd = U3.recount_u3(files, None, stand_in_is_p3)
    old_body, old_fnd = old_tools["u3"].recount_u3(files, None, stand_in_is_p3)
    assert new_body["vb_unique_fail"] == old_body["vb_unique_fail"] == ["p3b|H1|J1|B|top|k1"]
    assert new_body == old_body and new_fnd.as_dict() == old_fnd.as_dict()


def test_r261_sort_key_order():
    keys = ["b|x", "a", "g8|k1", "A"]
    assert sorted(keys, key=U3.sort_key) == sorted(keys)                 # no None: plain sorted order
    assert sorted(keys + [None], key=U3.sort_key)[0] is None
    pairs = [("VB", "slope"), ("V0", None), ("V0", "g8")]
    assert sorted(pairs, key=U3.sort_key) == [("V0", None), ("V0", "g8"), ("VB", "slope")]


def mixed_u3_files(folder):
    """U-3 inputs mixing wrapper lines with and without ``suite`` and screen lines identified by ``key``, by ``id``
    (study D form) and by nothing at all (fix 1: the pairing key is then None)."""
    def wrapper(key, setting, verdict="pass", suite="p3b"):
        rec = u3_wrapper(key, setting, verdict, suite)
        if suite is None:
            rec.pop("suite")
        return rec

    def screen_id(key, setting, verdict="pass"):
        rec = u3_screen(key, setting, verdict)
        rec["id"] = rec.pop("key")
        return rec

    def screen_none(setting, verdict="pass"):
        rec = u3_screen("x", setting, verdict)
        rec.pop("key")
        return rec
    files = []
    for setting, bad in (("V0", "pass"), ("VB", "fail")):
        files.append(("p3b", setting, {"records": [wrapper("H1|J1|B|top|k1", setting, bad),
                                                   wrapper("H1|J1|B|top|k2", setting, suite=None)]}))
        files.append(("C", setting, {"results": [u3_screen("g6|G1+J1@FL|top|Fs8", setting, bad)]}))
        files.append(("D", setting, {"results": [screen_id("H8|rigid|B|top|flat", setting, bad),
                                                 screen_none(setting)]}))
    args = []
    for name, setting, body in files:
        args += ["--u3", f"{setting}={write_json(folder / f'u3_{name}_{setting}.json', body)}"]
    return args


def test_fix1_main_mixed_wrapper_and_screen_keys(tmp_path, capsys):
    """Fix 1: a U-3 run whose keys mix suite-prefixed, bare and missing identifiers ends with exit 0 / 1 / 2 (not the
    sort TypeError, exit 3), with a deterministic key order."""
    data = tmp_path / "data"
    study_files(data, ["g6|G1+J1@FL|top|Fs8"])
    argv = ["--data-root", str(data), "--expect-head", HEAD] + mixed_u3_files(data / "las_k1")
    code, first = run_tool(U3, argv, tmp_path / "u3_a.json", capsys)
    code_again, second = run_tool(U3, argv, tmp_path / "u3_b.json", capsys)
    assert code in (0, 1, 2) and code_again == code
    assert comparable(first) == comparable(second)
    u3 = first["U-3"]
    keys = [None if k == "null" else k for k in u3["differences"]]      # json writes the None key as "null"
    assert keys == sorted(keys, key=U3.sort_key) and keys[0] is None     # the line without identifier is kept
    # D-form screen lines pair on their stored id, wrapper lines keep <suite>|<id>, a suite-less wrapper line the id
    expected = {"H8|rigid|B|top|flat", "p3b|H1|J1|B|top|k1", "H1|J1|B|top|k2", "g6|G1+J1@FL|top|Fs8"}
    assert expected <= set(keys)
    assert u3["vb_unique_fail"] == sorted(u3["vb_unique_fail"])


def study_files(data_root, c_keys):
    """Synthetic study key files (rev3 R3-B2) under ``data_root``."""
    s9 = data_root / "06_analysis/02_control/s9/rev85"
    write_json(s9 / "finB2_x426b.json", {"records": [{"id": "x426b|G1|B|top"}]})
    write_json(s9 / "fin_x426_C.json", {"results": [{"key": k, "pad": "B"} for k in c_keys]})
    write_json(s9 / "fin_x426_D.json", {"results": [{"id": "H8|rigid|B|top|flat", "case": {"pad": "B"}}]})


def test_r261_study_c_found_by_its_keys(tmp_path):
    data = tmp_path / "data"
    files = screen_pair(data / "las_k1")
    study_files(data, ["g6|G1+J1@FL|top|Fs8", "g6r|rigid+J1@FL|top|Fs8"])
    body, _ = U3.recount_u3(files, None, stand_in_is_p3, data_root=data)
    assert sorted(body["study_files"].values()) == ["C", "C"]
    assert body["r72_family_grade"]["graded"] == 4                     # study C is graded as the r72 family


# ------------------------------------------------------------------ RD-2 (h)
REV26_CELL = {"sha256": P2.REV26_SHA, "want": P2.REV26_SHA, "seal_file_sha": P2.REV26_SHA, "ok": True}


def test_rd2_rev26_cell_in_seals(tmp_path, capsys):
    code, rep = run_tool(P2, ["seal"], tmp_path / "seal.json", capsys)
    assert code == 0 and rep["seals"][P2.REV26_SEAL_CELL] == REV26_CELL
    h1 = write_jsonl(tmp_path / "h1.jsonl", [run_v5_line(1, P2.TAG_V0)])
    _, rep = harness(tmp_path, capsys, [{"bundle": B_H1, "path": str(h1), "format": "run_v5_jsonl", "kind": "V0"}])
    assert rep["seals"][P2.REV26_SEAL_CELL] == REV26_CELL
    assert not any("rev26" in k for k in rep["seals"]["r4_rev13_25_sha256"])      # not in the sheet -> sha map
    code, rep = run_tool(X16, ["items"], tmp_path / "items.json", capsys)
    assert code == 0 and rep["seals"][P2.REV26_SEAL_CELL] == REV26_CELL


def test_rd2_rev26_mismatch_stops(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(P2, "REV26_SHA", "0" * 64)
    code, rep = run_tool(P2, ["seal"], tmp_path / "seal.json", capsys)
    assert code == 2 and rep["stop_codes"] == ["S-1"]
    monkeypatch.setattr(U3.core, "REV26_SHA", "0" * 64)
    code, rep = run_tool(U3, ["--expect-head", HEAD], tmp_path / "u3.json", capsys)
    assert code == 2 and rep["stop_codes"] == ["S-1"]


def test_rd2_no_new_top_level_keys(tmp_path, capsys, old_tools):
    h1 = write_jsonl(tmp_path / "h1.jsonl", [run_v5_line(1, P2.TAG_V0)])
    files = [{"bundle": B_H1, "path": str(h1), "format": "run_v5_jsonl", "kind": "V0"}]
    _, new = harness(tmp_path, capsys, files)
    _, old = harness(tmp_path, capsys, files, module=old_tools["p2"], name="old.json")
    assert set(new) == set(old) and set(new["seals"]) - set(old["seals"]) == {P2.REV26_SEAL_CELL}


# ------------------------------------------------------------------ B-5 --data-root: absent = 932f1fb
def test_data_root_absent_harness_equals_932f1fb(tmp_path, capsys, old_tools):
    h1 = write_jsonl(tmp_path / "h1_d1.jsonl", [run_v5_line(i, P2.TAG_V0) for i in range(3)])
    main, ind_las = u6_files(tmp_path)
    files = [{"bundle": B_H1, "path": str(h1), "format": "run_v5_jsonl", "kind": "V0", "stored": str(h1),
              "key_source": str(h1)}] + u6_manifest(main, ind_las)
    _, old = harness(tmp_path, capsys, files, module=old_tools["p2"], name="old.json")
    _, new = harness(tmp_path, capsys, files, name="new.json")
    _, given = harness(tmp_path, capsys, files, ["--data-root", str(REPO)], name="given.json")
    assert comparable(new, ["seals"]) == comparable(old, ["seals"])
    assert comparable(given) == comparable(new)


def test_data_root_absent_u6_and_g3_equal_932f1fb(tmp_path, capsys, old_tools):
    # U-6 only (a --u3 run without a data root would read the study key files of the checkout)
    main, ind_las = u6_files(tmp_path)
    argv = ["--u6", f"ALL={main}", "--u6", f"IND_LAS={ind_las}", "--expect-head", HEAD]
    _, old = run_tool(old_tools["u3"], argv, tmp_path / "u3_old.json", capsys)
    _, new = run_tool(U3, argv, tmp_path / "u3_new.json", capsys)
    assert comparable(new) == comparable(old)
    lk, h11 = tmp_path / "lk", tmp_path / "H-11"
    for folder, name in ((lk, "u3_p3b_V0.json"), (h11, "u3_p3b_none.json")):
        write_json(folder / name, {"records": [{"id": "base|G1|B|top|Fs0", "hash": "a"}]})
    argv = ["g3", "--h11-dir", str(h11), "--las-k1-dir", str(lk), "--expect-head", HEAD]
    _, old = run_tool(old_tools["x16"], argv, tmp_path / "g3_old.json", capsys)
    _, new = run_tool(X16, argv, tmp_path / "g3_new.json", capsys)
    assert comparable(new, ["seals"]) == comparable(old, ["seals"])


# ------------------------------------------------------------------ B-5 --data-root: the D sites follow it
def test_data_root_harness_d_sites(tmp_path, capsys):
    data = tmp_path / "data"
    rel = "06_analysis/03_hydraulic/coupled/v5/resume_k1/h1_d1.jsonl"
    write_jsonl(data / rel, [run_v5_line(1, P2.TAG_V0)])
    files = [{"bundle": B_H1, "path": rel, "format": "run_v5_jsonl", "kind": "V0", "stored": rel, "key_source": rel}]
    _, rep = harness(tmp_path, capsys, files, ["--data-root", str(data)])
    f = rep["bundles"][B_H1]["files"][0]
    assert f["result_file"] == rel and Path(f["path"]) == data / rel        # input and output path from D
    assert f["stored_hash"]["equal"] == 1                                   # the stored file read from D
    assert Path(f["key_sources"][0]["path"]) == data / rel                  # the key source read from D
    assert Path(rep["v5_options"]["path"]).is_relative_to(REPO / "03_src")  # 03_src stays on the tool checkout
    stops, _ = P2.r4_input_check([{"bundle": "H-1", "path": rel}], data)    # supplement 4-4 under D
    assert not any(rel in why for _b, why in stops if "manifest entries" in why)


def test_data_root_anchors_jp_chrono(tmp_path, capsys, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    code, rep = run_tool(P2, ["--data-root", str(data), "anchors", "--expect-head", HEAD],
                         tmp_path / "anchors.json", capsys)
    assert code == 2 and rep["appendix_b"]["d1.jsonl"] is None              # looked up under D, not the checkout
    # jp: a result.json path that is not a file is relocated under <D>/07_results
    run = data / "07_results" / "S8" / "jp_run" / "case0"
    write_json(run / "result.json", {})
    write_json(run / "controller_events.json", ["C2Event(t_s=1.0, name='x')"])
    bd = tmp_path / "batch_V5-JP-VB_20990101_000000"
    write_json(bd / "batch.json", {"batch": "V5-JP-VB", "cases": [
        {"case": "case0", "result_json": "Z:/gone/07_results/S8/jp_run/case0/result.json"}]})
    shadow = write_jsonl(tmp_path / "shadow.jsonl", [{"job": {"chrono_run": "jp_run/case0"}, "status": "silent",
                                                     "first_fire_t_s": None}])
    monkeypatch.setattr(P2, "JP_ROWS", 1)
    _, rep = run_tool(P2, ["--data-root", str(data), "jp", "--shadow", str(shadow), "--batch", str(bd),
                           "--expect-head", HEAD], tmp_path / "jp.json", capsys)
    assert rep["rows"][0]["result_json_source"] == "result_json (relocated)" and rep["rows"][0]["n_events"] == 1

    # chrono: the row look-ups get D (chrono_row is replaced to catch its root argument)
    class CaughtRoot(Exception):
        pass

    def catch_root(batch_dir, batch, row, root, *rest, **kw):
        raise CaughtRoot(root)
    monkeypatch.setattr(P2, "chrono_row", catch_root)
    cbd = tmp_path / "batch_X_20990101_000000"
    write_json(cbd / "batch.json", {"batch": "X", "cases": [{"case": "c"}]})
    man = write_json(tmp_path / "rows_manifest.json", {"batches": {}})
    args = argparse.Namespace(batch=[str(cbd)], gs=False, git_at_start="a" * 40, rows_manifest=str(man),
                              data_root=str(data))
    with pytest.raises(CaughtRoot) as caught:
        P2.cmd_chrono(args, REPO)
    assert caught.value.args[0] == data


def test_data_root_settle_table(tmp_path):
    # the settle v2 table named in a record is read under the data root (p2_u3.settle_v2_recount)
    tests_u3 = load_module("rev26t_test_p2_u3", HERE / "test_p2_u3.py")
    data = tmp_path / "data"
    table = write_json(data / "tables" / "settle.json", {"rows": []})
    block = tests_u3.settle_block()
    block["inputs"].update(table="tables/settle.json", table_sha256=P2.sha256_file(table))
    assert U3.settle_v2_recount(block, data)["status"] == "checked"
    assert "table_sha256 does not match the settle table file" in U3.settle_v2_recount(block, tmp_path)["issues"]


def test_data_root_x16_and_u3_d_sites(tmp_path, capsys):
    data = tmp_path / "data"
    lk = data / "06_analysis/02_control/v5_rerun/las_k1"
    h11 = tmp_path / "H-11"
    for folder, name in ((lk, "u3_p3b_V0.json"), (h11, "u3_p3b_none.json")):
        write_json(folder / name, {"records": [{"id": "base|G1|B|top|Fs0", "hash": "a"}]})
    _, rep = run_tool(X16, ["--data-root", str(data), "g3", "--h11-dir", str(h11), "--expect-head", HEAD],
                      tmp_path / "g3.json", capsys)
    first = rep["pairs"][0]
    assert first["compare_lines"] == 1 and first["equal"] is True            # las_k1 default under D
    assert first["compare_file"] == "06_analysis/02_control/v5_rerun/las_k1/u3_p3b_V0.json"
    out_root = data / "X"
    write_json(out_root / "C-9" / "R4368X_G1_B_top_Fs4_V0_gateon" / "result.json", {})
    _, rep = run_tool(X16, ["--data-root", str(data), "c16", "--out-root", str(out_root), "--expect-head", HEAD],
                      tmp_path / "c16.json", capsys)
    assert rep["rows"]["R4368X_G1_B_top_Fs4_V0_gateon"]["folder"] == "X/C-9/R4368X_G1_B_top_Fs4_V0_gateon"
    # p2_u3: study key files and the RD-7 result-file column from D
    files = screen_pair(data / "las_k1") + wrapper_pair(data / "las_k1")
    study_files(data, ["g6|G1+J1@FL|top|Fs8", "g6r|rigid+J1@FL|top|Fs8"])
    argv = ["--data-root", str(data), "--expect-head", HEAD]
    for f in files:
        argv += ["--u3", f"{f['setting']}={f['path']}"]
    _, rep = run_tool(U3, argv, tmp_path / "u3.json", capsys)
    assert sorted(rep["U-3"]["study_files"].values()) == ["C", "C"]
    assert [r["result_file"] for r in rep["U-3"]["G-5_list"]["rows"]] == ["las_k1/u3_p3b_VB.json"]


# ------------------------------------------------------------------ identifier-only check of the D sites (3절)
TOOL_FILES = (HERE / "p2_4368.py", HERE / "p2_u3.py", HERE / "p2_x16.py", HERE.parent / "path2_v5c" / "p2v5c_common.py",
              HERE.parent / "path2_v5c" / "p2v5c_grid.py", HERE.parent / "path2_v5c" / "p2v5c_noise.py",
              HERE.parent / "path2_v5c" / "p2v5c_stage1.py")
# function -> position of its root argument (rev26 2절 '입력 기준' table, 932f1fb functions)
D_SITE_CALLS = {"rel_posix": -1, "rel_file": -1, "_rel_entry_path": -1, "key_source_index": -1, "r4_input_check": -1,
                "jp_result_json": -1, "resolve_result": -1, "resolve_runner_row": 2, "chrono_row": 3,
                "runner_root": 0, "study_keys": 0, "settle_grade": -1, "settle_v2_recount": 1, "dg3_keys": 0}
W_SITE_CALLS = {"check_seals": 0, "check_chrono_seals": 0, "check_rev3": 0, "head_check": 0,
                "load_is_extend_start": 0, "yaml_vmax": 0, "run_judge": 0, "git_commits_since": 0, "git_diff_stat": 0}
DATA_ROOT_NAMES = {"data_root", "data_root_of(args, repo)", "core.data_root_of(args, repo)"}


def root_arguments(calls):
    """(file, function, line, source of the root argument) of every call named in ``calls`` (AST, nothing run)."""
    out = []
    for path in TOOL_FILES:
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", None)
            if name in calls and len(node.args) > max(calls[name], -1 - calls[name]):
                out.append((path.name, name, node.lineno, ast.unparse(node.args[calls[name]])))
    return out


def test_d_and_w_sites_by_identifiers():
    """rev26 3절 동치 대안 확인 by identifiers only: every D-site call gets the data root, every W-site call the
    tool checkout ``repo``."""
    d_sites, w_sites = root_arguments(D_SITE_CALLS), root_arguments(W_SITE_CALLS)
    assert not [s for s in d_sites if s[3] not in DATA_ROOT_NAMES], d_sites
    assert not [s for s in w_sites if s[3] != "repo"], w_sites
    assert {s[1] for s in d_sites} == set(D_SITE_CALLS)       # every listed function is called somewhere
    assert {s[1] for s in w_sites} == set(W_SITE_CALLS)
