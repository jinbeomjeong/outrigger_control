"""P2A self-tests of the path 2 Chrono tools (v5 paper A-type rules draft r14 [정의 A-1] / [A-2] / [A-4] / [A-6] /
[A-7] / [A-9] / [A-10] / [A-11]).

Synthetic fixtures only (git checks run on small throw-away repositories under tmp_path); no 436.8 or A-type Chrono
result is read and the original T4 / T5 tool is not run.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))      # the path 2 Chrono modules import each other by name

import p2_cd as CD  # noqa: E402
import p2_chrono  # noqa: E402
import p2_core as C  # noqa: E402
import p2_t45  # noqa: E402

CELL = {"model": "inclinometer", "gains_preset": "v5_A", "gains": {"Kp": 0.1}, "raw_imu": "chrono", "on": True}
V0_IMUA, VB_IMUA = "final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1_IMUA"
TAIL_VB = ["level", "--threads", "4", "--expect-controller", "final_C4G2_P3_LAS_K1", "--extend-start-tracked"]
ENTRY_VB = {"case": "c", "v5_setting": "VB", "argv_tail": TAIL_VB}
A_ARGS = ["--imu-model", "inclinometer", "--imu-gains", "v5_A"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def result(tag, block, engine="scm"):
    res = {"controller_tag": tag, "controller_meta": {}}
    key = "c2_setup" if engine == "scm" else None
    if key:
        res[key] = {"expect_controller": {"name": tag, "ok": True}}
    else:
        res["expect_controller"] = {"name": tag, "ok": True}
    if block is not None:
        res["controller_meta"]["imu_sensor"] = block
    return res


def a_argv(tag, tail=TAIL_VB):
    t = list(tail)
    t[t.index("--expect-controller") + 1] = tag
    return ["python.exe", "run_S9.py"] + t + A_ARGS


def row(res, argv, engine="scm"):
    return argparse.Namespace(argv=argv, engine=engine, result=res)


def write_folder(root, name, res):
    d = root / name
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps(res), "utf-8")
    return d


# ------------------------------------------------------------------ [정의 A-1] / [A-2] / [A-11] gate item
def test_imua_item_pass_and_s2():
    good = result(VB_IMUA, CELL)
    case = {"case": "c", "v5_setting": "VB", "argv": a_argv(VB_IMUA)}
    it = p2_chrono.imua_item(row(good, case["argv"]), case, good, CELL, ENTRY_VB)
    assert it["verdict"] == "pass" and "stop" not in it and it["expected_tag"] == VB_IMUA
    cases = {
        "bare tag": (result("final_C4G2_P3_LAS_K1", CELL), a_argv("final_C4G2_P3_LAS_K1")),
        "block missing": (result(VB_IMUA, None), a_argv(VB_IMUA)),
        "block differs": (result(VB_IMUA, dict(CELL, raw_imu="harness")), a_argv(VB_IMUA)),
        "bool vs number": (result(VB_IMUA, dict(CELL, on=1)), a_argv(VB_IMUA)),
        "V0 tag on a VB entry": (result(V0_IMUA, CELL), a_argv(V0_IMUA)),
        "A-type options missing": (result(VB_IMUA, CELL), a_argv(VB_IMUA)[:-4]),
    }
    for label, (res, argv) in cases.items():
        c = dict(case, argv=argv)
        it = p2_chrono.imua_item(row(res, argv), c, res, CELL, ENTRY_VB)
        assert it["verdict"] == "indeterminate" and it["stop"].startswith("S-2"), label
        assert it["reason"], label            # CD-7: an indeterminate item carries its reason
    it = p2_chrono.imua_item(row(good, case["argv"]), dict(case, v5_setting="V0"), good, CELL, ENTRY_VB)
    assert "v5_setting" in it["reason"]
    assert p2_chrono.imua_item(row(good, case["argv"]), case, good, CELL, None)["stop"].startswith("S-2")


def test_json_value_equal_is_a2():
    eq = p2_t45.json_value_equal
    assert eq({"a": 1, "b": [1, 2.0]}, {"b": [1.0, 2], "a": 1.0}) and eq(None, None)
    assert not eq(True, 1) and not eq({"x": False}, {"x": 0}) and not eq([1, 2], [2, 1]) and not eq("1", 1)
    assert not eq({"a": 1}, {"a": 1, "b": None})


# ------------------------------------------------------------------ [정의 A-6] sealed inputs / [A-4] scope
def sealed_args(tmp_path, **kw):
    base = {n.replace("-", "_"): None for n in p2_chrono.SEALED}
    base.update({n.replace("-", "_") + "_sha256": None for n in p2_chrono.SEALED})
    base.update(kw)
    return argparse.Namespace(**base)


def test_sealed_inputs_and_scope(tmp_path):
    e = tmp_path / "e.json"
    e.write_text(json.dumps({"chrono_c2": CELL}), "utf-8")
    got = p2_chrono.sealed_inputs(sealed_args(tmp_path, imua_expected=str(e), imua_expected_sha256=sha(e)),
                                  ("imua-expected",))
    assert got == {"imua-expected": e}
    for kw, msg in ((dict(imua_expected=str(e)), "sha256 not given"),
                    (dict(imua_expected=str(e), imua_expected_sha256="0" * 64), "!= sealed"),
                    (dict(), "required"), (dict(imua_expected=str(tmp_path / "x.json"), imua_expected_sha256="0"),
                                           "missing")):
        with pytest.raises(C.InputError, match=msg):
            p2_chrono.sealed_inputs(sealed_args(tmp_path, **kw), ("imua-expected",))
    allowed = tmp_path / "a.txt"
    allowed.write_bytes(b"03_src/a.py\n")
    assert "allowed-src-changes" in p2_chrono.sealed_inputs(sealed_args(tmp_path, allowed_src_changes=str(allowed)), ())
    null = tmp_path / "n.json"
    null.write_text(json.dumps({"chrono_c2": None}), "utf-8")
    with pytest.raises(C.InputError, match="chrono_c2"):
        p2_chrono.load_imua_cell(null)
    args = argparse.Namespace(repo=None, bundle="C-1", tag_mode="imua")
    with pytest.raises(C.InputError, match="A-4"):
        p2_chrono.judge(args)


# ------------------------------------------------------------------ [정의 A-11] folders, rows view
def test_imua_l2b_folder_and_c5_context(tmp_path):
    results = tmp_path / "07_results"
    bd = results / "S9" / "batch_V5-IMUA-C5_20990101_000000"
    run = results / "S8" / "v5s3_VB_E_G4_Fs4_20990101_000001"
    (run / "E_G4_Fs4").mkdir(parents=True)
    (run / "E_G4_Fs4" / "result.json").write_text("{}", "utf-8")
    bd.mkdir(parents=True)
    case = {"case": "E_G4_Fs4", "argv": ["python.exe", "run_S8C.py", "--only", "E_G4_Fs4"],
            "s8c_check": {"batch_dir": str(run)}}
    (bd / "E_G4_Fs4.log").write_text(f"batch wall 1 s -> {results / 'S8' / 'old'}\nbatch wall 2 s -> {run}\n", "utf-8")
    d, why = p2_chrono.imua_l2b_folder(case, bd, results)
    assert d == run / "E_G4_Fs4" and why is None
    (bd / "E_G4_Fs4.log").write_text(f"batch wall 2 s -> {results / 'S8' / 'other'}\n", "utf-8")
    assert p2_chrono.imua_l2b_folder(case, bd, results)[1] == "s8c_check.batch_dir differs from the case-log runner line"
    assert p2_chrono.imua_l2b_folder(dict(case, s8c_check={}), bd, results)[0] is None
    c5 = tmp_path / "c5.json"
    c5.write_text(json.dumps({"batches": {"V5-IMUA-C5": {"n": 1, "rows": [{"case": "E_G4_Fs4"}]}}}), "utf-8")
    man = {"batches": {"V5-RESUME-K1-C5": {"rows": [dict(ENTRY_VB, case="E_G4_Fs4")]}}}
    ctx = p2_chrono.imua_c5_context(c5, man)
    assert set(ctx["entries"]) == {"E_G4_Fs4"} and list(ctx["view"]["batches"]) == ["V5-IMUA-C5"]
    assert p2_chrono.imua_expected_tag(ctx["entries"]["E_G4_Fs4"]) == VB_IMUA
    with pytest.raises(C.InputError, match="exactly one"):
        p2_chrono.imua_c5_context(c5, {"batches": {"V5-RESUME-K1-C5": {"rows": []}}})
    (bd / "imua_rows.json").write_text(json.dumps({"n": 1, "rows": [{"case": "E_G4_Fs4"}]}), "utf-8")
    assert p2_chrono.imua_batch_checks({}, bd / "batch.json", ctx) == []
    (bd / "imua_rows.json").write_text(json.dumps({"n": 1.0, "rows": [{"case": "x"}]}), "utf-8")
    assert p2_chrono.imua_batch_checks({}, bd / "batch.json", ctx)[0].startswith("S-15")


# ------------------------------------------------------------------ [정의 A-7] folder check (p2_t45)
def test_t45_imua_folder_check_and_options(tmp_path):
    good = write_folder(tmp_path, "good", result(VB_IMUA, CELL))
    assert p2_t45.imua_folder_check(good, CELL) is None
    for name, res in (("bare", result("final_C4G2_P3_LAS_K1", None)), ("tag_only", result(VB_IMUA, None)),
                      ("block_only", result("final_C4G2_P3_LAS_K1", CELL)),
                      ("gains", result(VB_IMUA, dict(CELL, gains={"Kp": 0.2}))),
                      ("bool", result(VB_IMUA, dict(CELL, on=1)))):
        assert p2_t45.imua_folder_check(write_folder(tmp_path, name, res), CELL) is not None, name
    assert p2_t45.imua_folder_check(tmp_path / "none", CELL) == "result.json missing"
    pos, opts = p2_t45.split_options(["r", "rr", "o", "--imua-expected", "e.json", "f1", "--t45-provenance", "p"])
    assert pos == ["r", "rr", "o", "f1"] and opts == {"--imua-expected": "e.json", "--t45-provenance": "p"}
    e = tmp_path / "exp.json"
    e.write_text(json.dumps({"chrono_c2": None}), "utf-8")
    assert p2_t45.main(["r", "rr", str(tmp_path / "out"), "--imua-expected", str(e),
                        "--imua-expected-sha256", sha(e)]) == 2           # chrono_c2 null = input error
    assert p2_t45.main(["r", "rr", str(tmp_path / "out"), "--imua-expected", str(e)]) == 2   # no sha


# ------------------------------------------------------------------ synthetic git repositories
def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "-c",
                           "core.autocrlf=false", *args], capture_output=True, text=True, check=True,
                          stdin=subprocess.DEVNULL).stdout.strip()


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def commit(repo, msg):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


S8C_V1 = '''import json
LIMIT = 3


def helper(x):
    return x + LIMIT


def other():
    return 1


def main():
    args = parse()
    if args.action == "judge":
        print(json.dumps(helper(1)))
    elif args.action == "run":
        other()
'''


@pytest.fixture
def code_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    write(repo, "03_src/a.py", "a = 1\n")
    write(repo, "02_params/p.yaml", "x: 1\n")
    write(repo, CD.A10_S8C, S8C_V1)
    write(repo, CD.A10_S6C, "x = 1\n")
    for f in p2_t45.GATED_FILES + p2_t45.RECORDED_FILES:
        write(repo, f, "v = 0\n")
    base = commit(repo, "base")
    write(repo, "03_src/a.py", "a = 2\n")
    write(repo, CD.A10_S8C, S8C_V1.replace("return 1", "return 2"))        # outside the judge branch
    for f in p2_t45.GATED_FILES:
        write(repo, f, "v = 1\n")
    head = commit(repo, "change")
    allowed = tmp_path / "allowed.txt"          # 03_src changes of base..head: a.py and the gated contact_replay.py
    allowed.write_bytes("".join(f"{p}\n" for p in sorted(["03_src/a.py", p2_t45.GATED_FILES[1]])).encode("utf-8"))
    return {"repo": repo, "base": base, "head": head, "allowed": allowed}


def test_runner_judge_code_check_a10(code_repo, tmp_path):
    r = code_repo
    prov = {"run_S8C_commits": [r["head"]]}
    out = CD.runner_judge_code_check(r["repo"], r["allowed"], prov, ref=r["base"])
    assert out["ok"] is True, (out["b"], out["c"], out["d"]["ok"], out["d"]["why"])
    assert out["d"]["ok"] and out["d"]["block_sha256"]["reference"] == out["d"]["block_sha256"]["head"]
    # only the names the branch itself uses (LIMIT is used by helper, not by the branch: [정의 A-10] (d) wording)
    assert sorted(out["d"]["defs_sha256"]["head"]) == ["helper", "json"]
    assert CD.runner_judge_code_check(r["repo"], r["allowed"], {"run_S8C_commits": []}, ref=r["base"])["ok"] is False
    wrong = tmp_path / "wrong.txt"
    wrong.write_bytes(b"03_src/b.py\n")
    bad = CD.runner_judge_code_check(r["repo"], wrong, prov, ref=r["base"])
    assert bad["ok"] is False and "a" in bad["stop"]
    write(r["repo"], CD.A10_S8C, S8C_V1.replace("x + LIMIT", "x - LIMIT"))   # a def the judge branch uses
    write(r["repo"], CD.A10_S6C, "x = 2\n")
    h2 = commit(r["repo"], "judge def + s6c")
    out = CD.runner_judge_code_check(r["repo"], r["allowed"], {"run_S8C_commits": [r["head"], h2]}, ref=r["base"])
    assert out["ok"] is False and not out["d"]["ok"] and not out["b"]["ok"] and out["c"]["ok"]
    assert out["stop"].startswith("S-11")


def test_judge_branch_sources_real_run_s8c():
    """The judge branch is found in this checkout's run_S8C.py at HEAD and at R2 (structure only, sha recorded)."""
    repo = p2_chrono.find_repo(HERE)
    for rev in ("HEAD", CD.JUDGE_REF_COMMIT):
        text = subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{CD.A10_S8C}"], capture_output=True,
                              text=True, encoding="utf-8", check=True, stdin=subprocess.DEVNULL).stdout
        got = CD.judge_branch_sources(text)
        assert got["block"] is not None and got["why"] is None, rev


def test_tool_gate_a9(code_repo, monkeypatch):
    r = code_repo
    monkeypatch.setattr(p2_t45, "BASE_COMMIT", r["base"])
    blobs = {f: git(r["repo"], "rev-parse", f"HEAD:{f}") for f in p2_t45.GATED_FILES}
    gate = p2_t45.tool_gate_a9(r["repo"], {"t45_blobs": blobs, "t45_commits": [r["head"]]})
    assert gate["ok"] is True and gate["limitation"] == p2_t45.A9_LIMITATION
    assert p2_t45.tool_gate(r["repo"])["ok"] is False               # condition 1 as written fails here
    assert p2_t45.tool_gate_a9(r["repo"], {"t45_blobs": blobs, "t45_commits": []})["ok"] is False
    other = dict(blobs, **{p2_t45.GATED_FILES[0]: "0" * 40})
    assert p2_t45.tool_gate_a9(r["repo"], {"t45_blobs": other, "t45_commits": [r["head"]]})["ok"] is False


def test_judge_imua_missing_l2b_folder_end_to_end(tmp_path, monkeypatch, capsys):
    """judge --tag-mode imua through main with the CWD outside the inputs: an L2b C-5 row without its [정의 A-11]
    folder is 판정 불가 (input missing, the row reason is written), the rows-list check runs, no tool error."""
    results = tmp_path / "data" / "07_results"
    bd = results / "S9" / "batch_V5-IMUA-C5_20990101_000000"
    bd.mkdir(parents=True)
    argv = ["python.exe", "run_S8C.py", "run", "--only", "E_G4_Fs4", "--expect-controller", VB_IMUA] + A_ARGS
    (bd / "batch.json").write_text(json.dumps({"batch": "V5-IMUA-C5", "cases": [
        {"case": "E_G4_Fs4", "criteria_id": "C-5", "v5_setting": "VB", "argv": argv, "rc": 0}]}), "utf-8")
    block = {"n": 1, "rows": [{"case": "E_G4_Fs4"}]}
    (bd / "imua_rows.json").write_text(json.dumps(block), "utf-8")
    c5 = tmp_path / "c5.json"
    c5.write_text(json.dumps({"batches": {"V5-IMUA-C5": block}}), "utf-8")
    man = tmp_path / "rows_manifest.json"
    man.write_text(json.dumps({"batches": {"V5-RESUME-K1-C5": {"rows": [dict(ENTRY_VB, case="E_G4_Fs4")]}}}), "utf-8")
    exp = tmp_path / "e.json"
    exp.write_text(json.dumps({"chrono_c2": CELL}), "utf-8")
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    out = tmp_path / "o.json"
    code = p2_chrono.main(["judge", "--bundle", "C-5", "--batch", str(bd / "batch.json"), "--git-at-start", "a" * 40,
                           "--results-root", str(results), "--manifest", str(man), "--out", str(out),
                           "--tag-mode", "imua", "--imua-expected", str(exp), "--imua-expected-sha256", sha(exp),
                           "--imua-c5-manifest", str(c5), "--imua-c5-manifest-sha256", sha(c5)])
    capsys.readouterr()
    doc = json.loads(out.read_text("utf-8"))
    r = doc["rows"][0]
    assert code == 1 and r["status"] == "판정 불가" and r["items"]["IMUA_A11_folder"]["verdict"] == "indeterminate"
    assert r.get(CD.ROW_REASON_KEY) and doc["bundle_result"]["status"] == "판정 불가"
    assert not any("A-11" in s and "S-15" in s for s in doc["bundle_result"]["stops"])     # rows list = manifest


def test_parser_defaults_keep_4368(monkeypatch):
    """The parser is built in ``main``: ``judge`` is replaced to read the parsed defaults."""
    parsed = {}

    def capture(args):
        parsed["args"] = args
        return 0
    monkeypatch.setattr(p2_chrono, "judge", capture)
    assert p2_chrono.main(["judge", "--bundle", "C-5", "--batch", "b.json", "--out", "o.json"]) == 0
    a = parsed["args"]
    assert a.tag_mode == "4368" and a.imua_expected is None and a.allowed_src_changes is None
    assert a.t45_provenance is None and a.imua_c5_manifest is None
