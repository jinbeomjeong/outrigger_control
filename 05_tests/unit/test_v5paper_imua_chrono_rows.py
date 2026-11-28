"""C-1r: the v5 paper A-type Chrono C-5 rows and I-C rows (``04_scripts/02_chrono/v5paper_imua_chrono_rows.py``).

Rules draft ``v5paper_imua_rules_draft_r12.md`` 2 / 2.1 / 3 C-1r: 35 rows = the 436.8 ``V5-RESUME-K1-C5`` rows (same
case keys and order), argv diff = the 2.1 change only (``--expect-controller`` -> ``_IMUA`` tag, ``--imu-model
inclinometer --imu-gains v5_A`` appended), I-C rows = the 436.8 argv as it is; the hull DLL copy step; ``run`` adds
the two batches to the ``s9_batch`` table for the call only. No Chrono step runs here (the row table needs pychrono
importable and the stored results of the main checkout, as the 436.8 row tests). cad 2026-11-28.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHRONO_DIR = PROJECT_ROOT / "04_scripts" / "02_chrono"
V0, VB = "final_C4G2_LAS_K1", "final_C4G2_P3_LAS_K1"
V0A, VBA = V0 + "_IMUA", VB + "_IMUA"
A_TYPE = ["--imu-model", "inclinometer", "--imu-gains", "v5_A"]


def _import(name: str):
    sys.path.insert(0, str(CHRONO_DIR))
    try:
        return __import__(name)
    finally:
        sys.path.remove(str(CHRONO_DIR))


@pytest.fixture(scope="module")
def mod():
    return _import("v5paper_imua_chrono_rows")


@pytest.fixture(scope="module")
def table(mod):
    pytest.importorskip("pychrono")
    sb = _import("s9_batch")
    src = mod.source_rows(sb)
    return sb, src, {mod.B_C5: mod.c5_rows(src), mod.B_IC: mod.ic_rows(src)}


# ------------------------------------------------------------------------------------------ argv rule (no Chrono)
def _argv(*tail):
    return ["py", "-I", "-X", "utf8", "-u", "x/04_scripts/02_chrono/run_S9.py", *tail]


def test_a_type_tag(mod):
    assert mod.a_type_tag(V0) == V0A and mod.a_type_tag(VB) == VBA
    for bad in (None, "final_C4G2", VBA, "final_C4G2_P3_K1"):
        with pytest.raises(ValueError):
            mod.a_type_tag(bad)


def test_a_type_argv_replaces_value_and_appends(mod):
    src = _argv("level", "--soil", "J1", "--expect-controller", VB, "--approved", "--valve-tau-s", "0.1")
    got = mod.a_type_argv(src, VBA)
    assert got == _argv("level", "--soil", "J1", "--expect-controller", VBA, "--approved", "--valve-tau-s", "0.1",
                        *A_TYPE)
    assert src[-1] == "0.1"  # input not changed
    assert mod.argv_transform_check(src, got) == []
    assert mod.option_diff(got, src) == ["--expect-controller", "--imu-gains", "--imu-model"]


@pytest.mark.parametrize("tail", [("level", "--approved"),  # no expect option
                                  ("level", "--expect-controller", VB, "--expect-controller", VB),
                                  ("level", "--expect-controller", VB, "--imu-model", "full")])
def test_a_type_argv_refusals(mod, tail):
    with pytest.raises(ValueError):
        mod.a_type_argv(_argv(*tail), VBA)


def test_transform_check_catches_other_changes(mod):
    src = _argv("level", "--duration", "120", "--expect-controller", V0, "--approved")
    good = mod.a_type_argv(src, V0A)
    assert mod.argv_transform_check(src, good) == []
    bad_dur = [("130" if t == "120" else t) for t in good]
    assert {d["key"] for d in mod.argv_transform_check(src, bad_dur)} == {"argv", "option_diff"}
    wrong_tag = mod.a_type_argv(src, VBA)  # VB tag on a V0 row
    assert mod.argv_transform_check(src, wrong_tag)
    reordered = good[:-4] + ["--imu-gains", "v5_A", "--imu-model", "inclinometer"]
    assert [d["key"] for d in mod.argv_transform_check(src, reordered)] == ["argv"]  # same options, other tokens


def test_env_forbidden(mod):
    assert mod.env_forbidden({}) == []
    assert mod.env_forbidden({"OUTRIGGER_HULL_HOOK": "off", "OUTRIGGER_HULL_HOOK_DLL": " ",
                              "OMP_WAIT_POLICY": "PASSIVE"}) == ["OUTRIGGER_HULL_HOOK"]
    assert mod.env_forbidden({"OUTRIGGER_HULL_HOOK_DLL": "x.dll"}) == ["OUTRIGGER_HULL_HOOK_DLL"]


def test_ic_pick_rule(mod):
    def row(case, s8c, est, dur=None):
        tail = ["run"] if s8c else ["level", *(["--duration", str(dur)] if dur else [])]
        return {"case": case, "s8c": s8c, "est_s": est, "argv": _argv(*tail)}

    src = [row("b", True, 900), row("a", True, 862), row("c", True, 862),
           row("s2", False, 100, 160), row("s1b", False, 8898, 120), row("s1a", False, 8898, 120)]
    assert mod.ic_pick(src) == {"L2b_NSC": "a", "SCM": "s1a"}


# ------------------------------------------------------------------------------------------ the 35 rows
def test_rows_equal_4368_c5_keys_and_order(mod, table):
    sb, src, rows = table
    c5 = rows[mod.B_C5]
    assert len(c5) == 35 == len(src)
    assert [r["case"] for r in c5] == [r["case"] for r in sb.batches()["V5-RESUME-K1-C5"]]
    assert sum(1 for r in c5 if r.get("s8c")) == 24 and sum(1 for r in c5 if not r.get("s8c")) == 11


def test_rows_argv_diff_only_the_2_1_change(mod, table):
    _, src, rows = table
    by = {r["case"]: r for r in src}
    for r in rows[mod.B_C5]:
        s = by[r["case"]]
        tail = mod.script_tail(r["argv"])
        assert tail[-4:] == A_TYPE
        assert mod.option_diff(r["argv"], s["argv"]) == ["--expect-controller", "--imu-gains", "--imu-model"]
        assert mod.argv_transform_check(s["argv"], r["argv"]) == []
        want = {V0: V0A, VB: VBA}[s["controller"]]
        assert r["controller"] == want == tail[tail.index("--expect-controller") + 1]
        assert r["r4368"]["imua"]["source_argv_sha256"] == mod.argv_sha256(s["argv"])
        assert r["group"] == r["rep_bundle"] == mod.B_C5


def test_argv_sha_form_is_the_4368_form(mod, table):
    _, src, _ = table
    v4368 = _import("v5_resume_4368_chrono_rows")
    assert all(mod.argv_sha256(r["argv"]) == v4368.argv_sha256(r["argv"]) for r in src)


def test_run_identity_of_the_rows(mod, table):
    _, _, rows = table
    r9 = _import("run_S9")
    for r in rows[mod.B_C5] + rows[mod.B_IC]:
        tail = mod.script_tail(r["argv"])
        assert r["planned_pool"] == "pcore"
        if r.get("s8c"):
            assert tail[0] == "run" and tail[tail.index("--workers") + 1] == "p7" and r.get("start_env") is None
        else:
            assert tail[0] == "level" and tail[tail.index("--threads") + 1] == str(r9.SCM_THREADS_FIXED) == "4"
            assert r["start_env"] == {"OMP_WAIT_POLICY": "PASSIVE"}
        assert not set(mod.FORBIDDEN_ENV) & set(r.get("start_env") or {})


def test_ic_rows_are_the_4368_argv(mod, table):
    _, src, rows = table
    by = {r["case"]: r for r in src}
    ic = rows[mod.B_IC]
    assert [r["case"] for r in ic] == ["E_G4_Fs4_ph0.05_V0", "P3b_J1_B_top_Fs4"]
    for r in ic:
        assert r["argv"] == by[r["case"]]["argv"] and r["controller"] == by[r["case"]]["controller"]
        assert not set(A_TYPE[::2]) & set(mod.script_tail(r["argv"]))
        assert r["group"] == mod.B_IC


def test_row_checks_clean_and_catch_a_change(mod, table):
    _, src, rows = table
    assert mod.row_checks(rows, src, 4)["errors"] == []
    bad = json.loads(json.dumps(rows))
    t = bad[mod.B_C5][0]["argv"]
    t.insert(t.index("--approved"), "--las-off")
    errs = mod.row_checks(bad, src, 4)["errors"]
    assert [e.get("case") for e in errs] == [bad[mod.B_C5][0]["case"]]
    bad2 = json.loads(json.dumps(rows))
    bad2[mod.B_C5][-1]["start_env"] = {"OMP_WAIT_POLICY": "PASSIVE", "OUTRIGGER_HULL_HOOK": "off"}
    assert mod.row_checks(bad2, src, 4)["errors"]
    bad3 = json.loads(json.dumps(rows))
    bad3[mod.B_C5] = bad3[mod.B_C5][:-1]
    assert {e["check"] for e in mod.row_checks(bad3, src, 4)["errors"]} >= {"count", "case_keys_and_order"}


def test_output_rule(mod, table):
    _, _, rows = table
    scm = next(r for r in rows[mod.B_C5] if not r.get("s8c"))
    l2b = next(r for r in rows[mod.B_C5] if r.get("s8c"))
    o = mod.output_rule(scm)
    assert o["case_folder"] == f"07_results/S9/batch_V5-IMUA-C5_<stamp>/{scm['case']}"
    assert o["imua_record"].endswith(f"{scm['case']}/imua_attitude.npz")
    o = mod.output_rule(l2b)
    tail = mod.script_tail(l2b["argv"])
    assert o["case_folder"].startswith(f"07_results/S8/{tail[tail.index('--tag') + 1]}_<stamp>/")
    assert o["case_log"] == f"07_results/S9/batch_V5-IMUA-C5_<stamp>/{l2b['case']}.log"
    assert mod.output_rule(rows[mod.B_IC][1])["imua_record"] == "none (current IMU)"


def test_build_check_one_row_each_and_a_wrong_tag(mod, table):
    _, src, rows = table
    c5 = rows[mod.B_C5]
    pick = {mod.B_C5: [next(r for r in c5 if r.get("s8c") and r["controller"] == V0A),
                       next(r for r in c5 if not r.get("s8c") and r["controller"] == VBA)],
            mod.B_IC: []}
    res = mod.build_checks(pick, src, with_source=False)
    assert res["errors"] == []
    assert [x["built_tag"] for x in res[mod.B_C5]] == [V0A, VBA]
    wrong = json.loads(json.dumps(pick))
    for r in wrong[mod.B_C5]:  # swap the A-type tags: the built controller must refuse both
        t = r["argv"]
        k = t.index("--expect-controller") + 1
        t[k] = {V0A: VBA, VBA: V0A}[t[k]]
    res = mod.build_checks(wrong, src, with_source=False)
    assert len(res["errors"]) == 2


# ------------------------------------------------------------------------------------------ hull DLL step
def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, stdin=subprocess.DEVNULL)


@pytest.fixture()
def dll_roots(mod, tmp_path, monkeypatch):
    payload = b"fake hull hook dll"
    sha = hashlib.sha256(payload).hexdigest()
    main, wt = tmp_path / "main", tmp_path / "wt"
    for root in (main, wt):
        root.mkdir()
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "t@t")
        _git(root, "config", "user.name", "t")
        gi = root / "03_src" / "outrigger_sim" / "native" / "chrono_hull" / ".gitignore"
        gi.parent.mkdir(parents=True)
        gi.write_text("bin/\n", "utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "init")
    (main / mod.HULL_DLL_REL).parent.mkdir(parents=True)
    (main / mod.HULL_DLL_REL).write_bytes(payload)
    pytest.importorskip("outrigger_sim.chrono.hull_hook")
    from outrigger_sim.chrono import hull_hook

    monkeypatch.setattr(mod, "HULL_DLL_SHA256", sha)
    monkeypatch.setattr(hull_hook, "VALIDATED_DLL_SHA256", sha)
    monkeypatch.setattr(hull_hook, "DLL_PATH", wt / mod.HULL_DLL_REL)
    return main, wt, payload


def test_hull_dll_dry_apply_present_refused(mod, dll_roots):
    main, wt, payload = dll_roots
    target = wt / mod.HULL_DLL_REL
    dry = mod.hull_dll_step(wt, main, apply=False)
    assert dry["ok"] and dry["action"] == "would_copy" and not target.exists()
    rec = mod.hull_dll_step(wt, main, apply=True)
    assert rec["ok"] and rec["action"] == "copy" and rec["copied"] and target.read_bytes() == payload
    assert rec["target_git_ignored"] and rec["status_before"] == [] and rec["status_after"] == []
    again = mod.hull_dll_step(wt, main, apply=True)
    assert again["ok"] and again["action"] == "present" and "copied" not in again
    target.write_bytes(b"other build")
    refused = mod.hull_dll_step(wt, main, apply=True)
    assert not refused["ok"] and refused["action"] == "refused" and target.read_bytes() == b"other build"


def test_hull_dll_wrong_source_sha_and_dirty_tree(mod, dll_roots):
    main, wt, _ = dll_roots
    (main / mod.HULL_DLL_REL).write_bytes(b"not the validated build")
    rec = mod.hull_dll_step(wt, main, apply=True)
    assert not rec["ok"] and not (wt / mod.HULL_DLL_REL).exists()
    (main / mod.HULL_DLL_REL).write_bytes(b"fake hull hook dll")
    (wt / "untracked.txt").write_text("x", "utf-8")
    rec = mod.hull_dll_step(wt, main, apply=True)
    assert not rec["ok"] and rec["status_before"] and not (wt / mod.HULL_DLL_REL).exists()


# ------------------------------------------------------------------------------------------ run wiring (no Chrono)
def test_run_adds_the_batches_for_the_call_only(mod, tmp_path, monkeypatch):
    rows = {mod.B_C5: [{"case": "c1", "argv": _argv("level"), "s8c": False, "est_s": 1.0, "group": mod.B_C5,
                        "controller": V0A}],
            mod.B_IC: [{"case": "c2", "argv": _argv("level"), "s8c": False, "est_s": 1.0, "group": mod.B_IC,
                        "controller": V0}]}
    seen = {}

    def run_batch(name, **kw):
        seen["table"] = sb.batches()
        seen["name"], seen["kw"] = name, kw
        (tmp_path / "batch.json").write_text(json.dumps({"failed": False}), "utf-8")
        return tmp_path

    original = lambda *a, **k: {"OTHER": []}  # noqa: E731
    sb = SimpleNamespace(batches=original, run_batch=run_batch, raise_if_failed=lambda n, f: None)
    monkeypatch.setattr(mod, "preflight", lambda *a, **k: {"ok": True, "errors": []})
    monkeypatch.setattr(mod, "manifest_doc", lambda r, s: {"batches": {b: {"n": len(v)} for b, v in r.items()}})
    folder = mod.run(mod.B_C5, rows, [], sb, parallel=3)
    assert folder == tmp_path and seen["name"] == mod.B_C5 and seen["kw"] == {"parallel": 3}
    assert set(seen["table"]) == {"OTHER", mod.B_C5, mod.B_IC} and seen["table"][mod.B_C5] is rows[mod.B_C5]
    assert sb.batches is original
    assert json.loads((tmp_path / "imua_rows.json").read_text("utf-8")) == {"n": 1}
    assert (tmp_path / "imua_preflight.json").is_file()


def test_run_stops_on_a_failed_preflight(mod, monkeypatch):
    called = []
    sb = SimpleNamespace(batches=lambda: {}, run_batch=lambda *a, **k: called.append(1),
                         raise_if_failed=lambda n, f: None)
    monkeypatch.setattr(mod, "preflight", lambda *a, **k: {"ok": False, "errors": ["hull DLL missing"]})
    with pytest.raises(SystemExit):
        mod.run(mod.B_C5, {mod.B_C5: [], mod.B_IC: []}, [], sb)
    assert called == []
