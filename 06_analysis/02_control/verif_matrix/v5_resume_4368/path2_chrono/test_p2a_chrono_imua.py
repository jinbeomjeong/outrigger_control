"""P2A self-tests of the path 2 Chrono tools (v5 paper A-type rules draft r11 [정의 A-1] / [A-2] / [A-4] / [A-7]).

Synthetic fixtures only; no 436.8 or A-type Chrono result is read and the original T4 / T5 tool is not run.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))      # the path 2 Chrono modules import each other by name

import p2_chrono  # noqa: E402
import p2_core as C  # noqa: E402
import p2_t45  # noqa: E402

CELL = {"model": "inclinometer", "gains_preset": "v5_A", "gains": {"Kp": 0.1}, "raw_imu": "chrono"}
V0_IMUA, VB_IMUA = "final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1_IMUA"


def result(tag, block, engine="scm", extend=True):
    res = {"args": {"extend_start_tracked": extend}, "controller_tag": tag, "controller_meta": {}}
    if engine == "scm":
        res["c2_setup"] = {"expect_controller": {"name": tag, "ok": True}}
    else:
        res["expect_controller"] = {"name": tag, "ok": True}
    if block is not None:
        res["controller_meta"]["imu_sensor"] = block
    return res


def row(res, engine="scm", tag=None):
    argv = ["python.exe", "run_S9.py" if engine == "scm" else "run_S8C.py", "--expect-controller",
            tag if tag is not None else res["controller_tag"]]
    return argparse.Namespace(argv=argv, engine=engine, result=res)


def write_folder(root, name, res):
    d = root / name
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps(res), "utf-8")
    return d


def test_imua_item_pass_and_s2():
    good = result(VB_IMUA, CELL)
    it = p2_chrono.imua_item(row(good), {"v5_setting": "VB"}, good, CELL)
    assert it["verdict"] == "pass" and "stop" not in it and it["expected_tag"] == VB_IMUA
    v0 = result(V0_IMUA, CELL, engine="l2b", extend=False)
    assert p2_chrono.imua_item(row(v0, "l2b"), {"v5_setting": None}, v0, CELL)["verdict"] == "pass"
    cases = {
        "bare tag": result("final_C4G2_P3_LAS_K1", CELL),
        "block missing": result(VB_IMUA, None),
        "block differs": result(VB_IMUA, dict(CELL, raw_imu="harness")),
        "V0 tag on a VB row": result(V0_IMUA, CELL),
    }
    for label, res in cases.items():
        it = p2_chrono.imua_item(row(res), {"v5_setting": "VB"}, res, CELL)
        assert it["verdict"] == "indeterminate" and it["stop"].startswith("S-2"), label
        assert it["reason"], label            # CD-7: an indeterminate item carries its reason
    res = result(VB_IMUA, CELL)
    it = p2_chrono.imua_item(row(res, tag=V0_IMUA), {"v5_setting": "VB"}, res, CELL)   # argv differs from record
    assert "argv --expect-controller" in it["reason"]
    assert p2_chrono.imua_item(row(res), {"v5_setting": "VB"}, res, None)["stop"].startswith("S-2")


def test_imua_scope_and_expected_file(tmp_path):
    args = argparse.Namespace(repo=None, bundle="C-1", tag_mode="imua", imua_expected=str(tmp_path / "e.json"))
    with pytest.raises(C.InputError, match="A-4"):
        p2_chrono.judge(args)
    with pytest.raises(C.InputError, match="--imua-expected"):
        p2_chrono.load_imua_cell(None)
    p = tmp_path / "e.json"
    p.write_text(json.dumps({"harness_c2": {}, "chrono_c2": CELL}), "utf-8")
    cell, rec = p2_chrono.load_imua_cell(str(p))
    assert cell == CELL and rec["cell_found"] is True and rec["sha256"]


def test_t45_imua_folder_check_and_options(tmp_path):
    good = write_folder(tmp_path, "good", result(VB_IMUA, CELL))
    assert p2_t45.imua_folder_check(good, CELL) is None
    for name, res in (("bare", result("final_C4G2_P3_LAS_K1", None)), ("tag_only", result(VB_IMUA, None)),
                      ("block_only", result("final_C4G2_P3_LAS_K1", CELL)),
                      ("gains", result(VB_IMUA, dict(CELL, gains={"Kp": 0.2})))):
        assert p2_t45.imua_folder_check(write_folder(tmp_path, name, res), CELL) is not None, name
    assert p2_t45.imua_folder_check(good, None) == "expected chrono_c2 cell missing"
    assert p2_t45.imua_folder_check(tmp_path / "none", CELL) == "result.json missing"
    pos, exp = p2_t45.split_options(["r", "rr", "o", "--imua-expected", "e.json", "f1"])
    assert pos == ["r", "rr", "o", "f1"] and exp == Path("e.json")
    assert p2_t45.split_options(["r", "rr", "o", "f1"]) == (["r", "rr", "o", "f1"], None)
    e = tmp_path / "exp.json"
    e.write_text(json.dumps({"chrono_c2": CELL}), "utf-8")
    assert p2_t45.imua_cell(e) == CELL and p2_t45.imua_cell(tmp_path / "missing.json") is None


def test_cd2_provenance_allowed_src_changes(tmp_path):
    """[정의 A-5] in CD-2 (1): the 03_src / 02_params change set against R2 must equal the list exactly; other judge
    paths still stop. Checked on this checkout (the expected sets are read from git, nothing hard-coded)."""
    import subprocess

    import p2_cd as CD
    repo = p2_chrono.find_repo(HERE)
    src = sorted(subprocess.run(["git", "-C", str(repo), "diff", "--name-only", CD.JUDGE_REF_COMMIT, "--", "03_src",
                                 "02_params"], capture_output=True, text=True, check=True).stdout.split())
    other = sorted(subprocess.run(["git", "-C", str(repo), "diff", "--name-only", CD.JUDGE_REF_COMMIT, "--",
                                   *[p for p in CD.JUDGE_CODE_PATHS if p != "03_src"]],
                                  capture_output=True, text=True, check=True).stdout.split())
    good = tmp_path / "allowed.txt"
    good.write_bytes("".join(p + "\n" for p in src).encode("utf-8"))
    out = CD.judge_provenance(repo, good)
    assert out["allowed_src_changes"]["equal_to_list"] is True
    assert out["allowed_src_changes"]["other_paths"] == other and out["ok"] is (not other)
    short = tmp_path / "short.txt"
    short.write_bytes("".join(p + "\n" for p in src[1:]).encode("utf-8"))
    bad = CD.judge_provenance(repo, short)
    assert (bad["ok"] is False and "S-11" in bad["stop"]) if src else bad["ok"] is (not other)
    crlf = tmp_path / "crlf.txt"
    crlf.write_bytes("".join(p + "\r\n" for p in src).encode("utf-8") or b"\r\n")
    assert CD.judge_provenance(repo, crlf)["ok"] is False
    plain = CD.judge_provenance(repo)
    assert "allowed_src_changes" not in plain and plain["ok"] is (not (src or other))


def test_parser_defaults_keep_4368(monkeypatch):
    """The parser is built in ``main``: ``judge`` is replaced to read the parsed defaults."""
    parsed = {}

    def capture(args):
        parsed["args"] = args
        return 0
    monkeypatch.setattr(p2_chrono, "judge", capture)
    assert p2_chrono.main(["judge", "--bundle", "C-5", "--batch", "b.json", "--out", "o.json"]) == 0
    assert parsed["args"].tag_mode == "4368" and parsed["args"].imua_expected is None
    assert parsed["args"].allowed_src_changes is None
