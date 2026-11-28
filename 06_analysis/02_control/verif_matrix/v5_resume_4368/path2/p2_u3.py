"""Path-2 recount of H-3 (U-3) and H-4 (U-6 + IND_LAS record column), 436.8 v5 resume.

Rules: ``u3_u6_rerun_rules.md`` (8de31882...) + rev1 (2c5e6921...) + rev2 (be1584a4...), read through the 436.8
rules 7.1 "rev3 share" (tags V0 ``final_C4G2_LAS_K1``, VB C2 ``final_C4G2_P3_LAS_K1``, ABL ``ABL_LAS_K1``,
IND ``IND``, IND_LAS ``IND_LAS``; D-1 reuse input ``resume_k1/h1_d1.jsonl``; folder ``v5_rerun/las_k1/``).
Author: dynamics-expert (path 2). Updated to the 436.8 rev3 (dad8dfa6...) R3-B1~B7:
settle v2 recount (B1 = A, B6, B7 start gap), studies B / C / D by input key files (B2), reuse fields reuse / d1_key
(B3), C2 safe stop = official_verdict (B4), IND_LAS gate = INFO_LIFTOFF_SLOW: start events (B5); rev4 (7ea87a30...) R4-C2: deg -> rad, m -> mm,
tolerances within 1e-9 (S-11), table pads gap_target_mm = settle_v2.inputs.table_gap_target_mm (F-5). The path-1 tools (u3_judge, u3_judge_k1, resume4368_judge) and their
outputs were not opened (436.8 9.2).

U-3 (rule section): G-1 run errors 0 and key counts (2: 1,114 keys x V0 / VB, per-suite counts where the
suite name is known), G-2 meta fields and tags (7, rev2 4: one tag per file), G-4 J-P3 on every VB run
selected by file setting, not by tag (rev1 4, rev2 5: selected count = VB key count), G-6 g8 VB rod
fallback events 0 (rev1 5), 5.1 V0 -> VB grade transition table, VB-unique fail (G-5), differences,
bundle sentence counts, 6 D-1 reuse records (Q-1, tag carried from the D-1 line, hash equal).
G-3 (option-free path identity) needs extra runs and is not recounted here.

U-6 (3, 5.2, rev2 3): per controller (C2 / ABL / IND, and the IND_LAS record column) counts of lite pass,
official verdicts, C2 safe stops, crawler_liftoff_fail; G-1 242 cases per controller, G-2 tags; IND_LAS
command hash = IND hash count (rev2 3, record).

Exit codes: 0 no stop / nothing undecidable, 1 undecidable grade or a G-5 VB-unique fail, 2 a gate stop
(G-1 / G-2 / G-4 / G-6), a rev26 R26-3 tag-pair stop (S-2) or a rules sha mismatch, 3 tool error.

R4 (436.8 R4 common block sha256 e451f067..., rules rev25 c0b778fd...; third path-2 author, new agent run):
rev16 R16-10 2 (a) settle v2 per axis ([roll, pitch] ``residual_deg`` / ``attitude_error_deg``; ``attitude_tol_deg``
per axis, ``gap_ok`` / ``attitude_ok`` compared as the recorded bool of all pads / axes or as the per-element list);
(b) g6 and study C graded by ``grade_r72`` (gates + rev6 R6-C3 + 419.8 + U-S9-G6d / 423.3, not the recorded
verdict / pass); RD-7 G-5 and G-6 lists (bundle, result file, position, key); ``--expect-head`` (RD-1 5, S-12).
G-3 (H-11) is read by ``p2_x16.py g3``.

rev26 (f6591836..., tool commit T26; a new path-2 author that has not read the 436.8 H-3 / H-4 outputs):
R26-1 the U-3 key is the stored string as is (``u3_u6_rerun_rules.md``:19): screen ``results[].key`` (else its
``id``, the study D form, as in 932f1fb), wrapper ``records[].id`` (paired as ``<suite>|<id>`` with the record's own
``suite``, as before); the file name is never mixed into a key or a suite, so the V0 / VB pairs and the studies C / D
G-5 rows follow the definition. Fix 1 (after the first rev26 step-5 run stopped with a sort TypeError, exit 3):
the screen ``id`` fallback is back, and keys that may hold None are sorted with ``sort_key``.
R26-3 every U-6 line is checked by its (``controller``, ``v5.controller_tag``) pair (``p2_4368.u6_pair_check``),
else S-2. ``--tag-mode {4368,imua}`` (default 4368). B-5 ``--data-root``: study key files, settle tables and the RD-7
result-file paths use it; seals, HEAD and 03_src use ``--repo``.

v5 paper A-type, P2A (``v5paper_imua_rules_draft_r11.md`` 3.3.1, path 2): under ``--tag-mode imua`` the tags are
``<436.8 tag>_IMUA`` exactly (``p2_4368.tag_matches``) and every U-3 / U-6 record's ``v5.imu_sensor`` must equal the
expected cell (U-3 and U-6 C2 / ABL ``harness_c2``, IND / IND_LAS ``harness_ind``; else S-2, exit 2).
``--allowed-src-changes`` is recorded only ([정의 A-5]). The 4368 output is unchanged.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import importlib.util
import json
import math
import sys
import traceback
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("p2_4368_core", _HERE / "p2_4368.py")
core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(core)

TOOL_NAME = "p2_u3.py"
TOOL_VERSION = "1"
U3_RULES = {
    "06_analysis/02_control/verif_matrix/u3_u6_rerun_rules.md": "8de318825764114ad14afcec362c87c1e01a2ad47195b8491b1c96056e1960b3",
    "06_analysis/02_control/verif_matrix/u3_u6_rerun_rules_rev1.md": "2c5e69213b29fc930c478306676efc72b515d67af08634adab3eba2d05f5f15d",
    "06_analysis/02_control/verif_matrix/u3_u6_rerun_rules_rev2.md": "be1584a4448d68a30c4fe9ec613d3d7b3cb0b47169c2f5eff72e9a9ca0776880",
}
U3_TOTAL = 1114
U3_SUITES = {"slope": 110, "h6": 26, "h9": 24, "g6": 116, "g8": 516, "p3b": 171}   # 2 (names of the stored suites)
U3_OTHER = 84 + 34 + 33          # study B, C, D: suite names not fixed by the rules text
ROD_SUITES = {"g8"}              # rev1 1
TAG = {"V0": core.TAG_V0, "VB": core.TAG_VB, "C2": core.TAG_VB, "ABL": core.TAG_ABL, "IND": core.TAG_IND,
       "IND_LAS": core.TAG_IND_LAS}
U6_CASES = 242                   # 3: wide 226 + main 16
U6_CONTROLLER_KIND_OF = {"C2": "VB", "ABL": "ABL", "IND": "IND", "IND_LAS": "IND_LAS"}   # r11 [정의 A-2] cell
GRADES = ("pass", "flag", "safe_stop", "fail")
META_FIELDS = ("v5_setting", "controller_tag", "definition_sha256", "code", "head_only_declared", "has_rod_reading")
# rev3 R3-B2: studies B / C / D are counted by their input key files (pad B), not by suite names
_S9 = "06_analysis/02_control/s9/rev85/"
STUDY_FILES = {"B": (_S9 + "finB2_x426b.json", 84), "C": (_S9 + "fin_x426_C.json", 34), "D": (_S9 + "fin_x426_D.json", 33)}
# rev3 R3-B6: settle v2 applies to slope (study 1), H6, H9, study B, study D and the D-1 reuse lines
SETTLE_V2_SUITES = {"slope", "h6", "h9"}
SETTLE_V2_STUDIES = {"B", "D"}
SETTLE_GAP_MM, SETTLE_ATT_FLOOR_DEG, SETTLE_ATT_ADD_DEG = 1.0, 0.005, 0.002   # spec 398.3
# rev16 R16-10 2 (b): r72 family = one-pad soft patch (g6) and study C (u3 original 4)
R72_SUITES = {"g6"}
R72_STUDIES = {"C"}
G6_FILE = "06_analysis/02_control/v5_rerun/las_k1/u3_g8_VB.json"   # RD-7 1 G-6 list target (u3 rev1 #5)
EV_LAS_START = "INFO_LIFTOFF_SLOW:"   # rev3 R3-B5 (the _END event does not count)


def study_keys(data_root, study):
    """Pad-B key set of a study input file (rev3 R3-B2) under the data root (rev26 B-5)."""
    rel, _n = STUDY_FILES[study]
    data = json.loads((Path(data_root) / rel).read_text("utf-8"))
    if study == "B":
        return {r["id"] for r in data["records"] if r["id"].split("|")[2] == "B"}
    if study == "C":
        return {r["key"] for r in data["results"] if r.get("pad") == "B"}
    return {r["id"] for r in data["results"] if core.dig(r, "case.pad", None) == "B"}


def _get(block, name):
    for p in (name, f"inputs.{name}", f"result.{name}"):
        v = core.dig(block, p, core.MISSING)
        if v is not core.MISSING:
            return v
    return core.MISSING


def _axes(v):
    """Per-axis values: a [roll, pitch] list of numbers, or one number (earlier scalar form); None if unreadable."""
    if isinstance(v, list) and v and all(core.num(x) is not None for x in v):
        return [core.num(x) for x in v]
    x = core.num(v) if not isinstance(v, list) else None
    return None if x is None else [x]


def settle_v2_recount(block, data_root=None, table_target=False):
    """rev3 R3-B6 / B7: recompute settle v2 (spec 398.3) from ``inputs`` and compare with ``result``; the settle table
    is read under the data root (rev26 B-5). Returns dict(status=checked|no_table_check|error|missing|undecidable,
    ok, issues, gate)."""
    if not isinstance(block, dict):
        return {"status": "missing"}
    st = block.get("status")
    gate = block.get("gate")
    if st == "no_table_check":
        return {"status": "no_table_check", "gate": gate}
    if st != "checked":
        return {"status": "error" if st == "error" else "undecidable", "why": f"status {st!r}", "gate": gate}
    issues = []
    tol = block.get("tolerances")
    if isinstance(tol, dict):   # rev4 R4-C2: the three values equal 398.3 within 1e-9 (else S-11)
        named = {"gap_mm": SETTLE_GAP_MM, "attitude_min_deg": SETTLE_ATT_FLOOR_DEG,
                 "attitude_residual_margin_deg": SETTLE_ATT_ADD_DEG}
        if set(named) <= set(tol):
            bad = [k for k, w in named.items() if core.num(tol[k]) is None or abs(core.num(tol[k]) - w) > core.EPS_THR]
        else:
            vals = sorted(core.num(v) for v in tol.values() if core.num(v) is not None)
            want = sorted(named.values())
            bad = len(vals) != 3 or any(abs(a - b) > core.EPS_THR for a, b in zip(vals, want))
        if bad:
            return {"status": "tolerance_differs", "tolerances": tol, "gate": gate}
    pen, xy, dat = _get(block, "pen_inst_mm"), _get(block, "pad_xy_m"), _get(block, "d_attitude_deg")
    gap = _get(block, "table_gap_target_mm" if table_target else "gap_target_mm")
    # rev16 R16-10 2 (a): residual_deg and attitude_error_deg are per-axis [roll, pitch] lists; 398.3 per axis
    res_deg, att_err = _axes(_get(block, "residual_deg")), _axes(_get(block, "attitude_error_deg"))
    try:
        dphi, dth = (math.radians(float(dat[0])), math.radians(float(dat[1])))
        pen_mean = [float(p) + (float(c[1]) * dphi - float(c[0]) * dth) * 1000.0 for p, c in zip(pen, xy)]
        plus = [m + float(g) for m, g in zip(pen_mean, gap)]
    except (TypeError, ValueError, IndexError, KeyError):
        return {"status": "undecidable", "why": "settle_v2 inputs unreadable", "gate": gate}
    if res_deg is None or att_err is None or len(res_deg) != len(att_err) or not (len(pen) == len(xy) == len(gap)):
        return {"status": "undecidable", "why": "settle_v2 inputs incomplete", "gate": gate}
    gap_ok = [abs(x) <= SETTLE_GAP_MM + core.EPS_THR for x in plus]
    att_tol = [max(SETTLE_ATT_FLOOR_DEG, r + SETTLE_ATT_ADD_DEG) for r in res_deg]
    att_ok_axes = [abs(e) <= t + core.EPS_THR for e, t in zip(att_err, att_tol)]
    ok = all(gap_ok) and all(att_ok_axes)
    scalar_form = len(res_deg) == 1 and not isinstance(_get(block, "residual_deg"), list)
    if not table_target:
        res = block.get("result") if isinstance(block.get("result"), dict) else {}
        for name, mine, mine_all in (("pen_mean_mm", pen_mean, None), ("pen_plus_gap_mm", plus, None),
                                     ("gap_ok", gap_ok, all(gap_ok)),
                                     ("attitude_tol_deg", att_tol[0] if scalar_form else att_tol, None),
                                     ("attitude_ok", att_ok_axes, all(att_ok_axes)), ("ok", ok, None)):
            rv = res.get(name, core.MISSING)
            if rv is core.MISSING:
                issues.append(f"result.{name} missing")
            elif isinstance(mine, list):
                if isinstance(rv, bool) and mine_all is not None:
                    # the record keeps the all-pads / all-axes truth as one bool
                    if rv is not mine_all:
                        issues.append(f"{name} differs")
                elif not (isinstance(rv, list) and len(rv) == len(mine) and all(core.same_value(a, b) for a, b in zip(mine, rv))):
                    issues.append(f"{name} differs")
            elif not core.same_value(mine, rv):
                issues.append(f"{name} differs")
        # input provenance (table sha, table gap target)
        table, tsha = _get(block, "table"), _get(block, "table_sha256")
        if isinstance(table, str) and data_root is not None:
            p = Path(data_root) / table
            if not p.is_file() or core.sha256_file(p) != tsha:
                issues.append("table_sha256 does not match the settle table file")
        # rev4 R4-C2: pads whose gap_target_source is the table use table_gap_target_mm (F-5)
        src, tg = _get(block, "gap_target_source"), _get(block, "table_gap_target_mm")
        srcs = src if isinstance(src, list) else [src] * len(gap)
        if any(s == "table" for s in srcs):
            if not isinstance(tg, list) or len(tg) != len(gap):
                issues.append("table_gap_target_mm missing (F-5)")
            elif any(s == "table" and not core.same_value(float(g), float(x)) for s, g, x in zip(srcs, gap, tg)):
                issues.append("gap_target_mm != table_gap_target_mm on a table pad")
    return {"status": "checked" if not issues else "undecidable", "ok": ok, "issues": issues, "gate": gate,
            "pen_plus_gap_mm": plus, "attitude_tol_deg": att_tol}


def settle_grade(rec, block, data_root):
    """(grade override or None, note). judged: ok false -> fail; settle_check_fail: recomputed ok must be false;
    record_only / no_table_check: not graded; checks failing -> undecidable."""
    r = settle_v2_recount(block, data_root)
    if r["status"] == "missing":
        return "undecidable", "settle_v2 block missing (R3-B6)", r
    if r["status"] == "no_table_check" or r.get("gate") == "record_only":
        return None, r["status"], r
    if r["status"] == "tolerance_differs":
        return "stop", "settle_v2 tolerances differ from 398.3 (S-11)", r
    if r["status"] != "checked":
        return "undecidable", f"settle_v2 {r['status']}: {r.get('why') or r.get('issues')}", r
    v = rec.get("verdict")
    if v == "settle_check_fail" or r.get("gate") == "settle_check_fail":
        return ("fail", "settle v2 fail confirmed", r) if r["ok"] is False else \
               ("undecidable", "settle_check_fail recorded but recomputed ok (S-13)", r)
    if r["ok"] is False:
        return "undecidable", "recomputed settle v2 fails but the record does not (S-13)", r
    return None, "settle v2 ok", r


def _own_suite(rec):
    """The record's own ``suite`` field; None when it has none (rev26 R26-1: never the file name)."""
    suite = rec.get("suite")
    return suite if isinstance(suite, str) and suite else None


def records_loc(path):
    """(suite, key, rec, data, position) of a U-3 / U-6 output file: wrapper ``records[]`` (id) or screen
    ``results[]`` (``key``, else ``id``: the stored identifier string as is, as in 932f1fb; rev26 R26-1); position =
    RD-7 3 list path (``records[i]`` / ``results[i]``). The suite is the record's own field or None; the key is None
    only when the record has no identifier."""
    data = json.loads(Path(path).read_text("utf-8"))
    if isinstance(data.get("records"), list):
        for i, r in enumerate(data["records"]):
            yield _own_suite(r), r.get("id") or r.get("case") or r.get("key"), r, data, f"records[{i}]"
    elif isinstance(data.get("results"), list):
        for i, r in enumerate(data["results"]):
            yield _own_suite(r), r.get("key") or r.get("id"), r, data, f"results[{i}]"


def u3_pair_key(suite, key, position):
    """rev26 R26-1: the V0 / VB pairing key of a U-3 record. Screen form (``results[i]``): the stored identifier as
    is. Wrapper form (``records[i]``): ``<suite>|<records[].id>`` with the record's own suite (the 932f1fb form), or
    the id alone when the record has no suite."""
    if position.startswith("results[") or suite is None:
        return key
    return f"{suite}|{key}"


def sort_key(value):
    """Deterministic sort key for keys that may hold None (a record without identifier or suite): None sorts before
    every string, tuples element by element; for values without None the order is that of plain ``sorted``."""
    if isinstance(value, tuple):
        return tuple(sort_key(v) for v in value)
    return (value is not None, "" if value is None else value)


def records_of(path):
    """(suite, key, rec, data) of a U-3 / U-6 output file."""
    for suite, key, r, data, _pos in records_loc(path):
        yield suite, key, r, data


def v5_of(rec):
    return rec.get("v5") if isinstance(rec.get("v5"), dict) else {}


def grade_u3(rec):
    """(grade, why): pass / flag / safe_stop / fail, None = undecidable (rules 4, 5.1 four grades)."""
    v = rec.get("verdict")
    if v is None and isinstance(rec.get("pass"), bool):
        v = "pass" if rec["pass"] else "fail"
    if v == "pass":
        flag = bool(rec.get("flags")) or core.dig(rec, "late_loc_reapproach.is_flag", False) is True
        return ("flag" if flag else "pass"), None
    if v == "stroke_limited_stop":
        ss = rec.get("soil_stop")
        if isinstance(ss, dict) and ss.get("pass") is False:
            return "fail", "stroke_limited_stop with soil_stop.pass false"
        return "safe_stop", None
    if v == "fail":
        return "fail", None
    return None, f"verdict {v!r} has no path-2 grade (e.g. settle v2 re-judgement not recorded)"


# ----------------------------------------------------------------- r72 family grade (rev16 R16-10 2 (b))
G6_GATES = ("G6-1_crawler", "G6-2_loc", "G6-3_Fmin", "G6-4_att", "G6-5_rut_stroke", "G6-6_fault_ready",
            "G6-7_preloc")
FAULT_PHASES = ("fault", "fault_reground")          # r72_judge.py 79 (named original judge, opened)
LATE_LOC_CONDITIONS = ("1_restart", "2_delay_by_reapproach", "3_not_false_loc", "4_load_strict",
                       "5_loc_before_first_done")    # spec 419.8 conditions 1~5
TRANSIENT_MAX_S, TRANSIENT_MAX_W = 0.5, 0.15         # U-S9-G6d (spec 393): ended before LOC, <= 0.5 s, <= 0.15 W
CHATTER_AFTER_LOC_S, CHATTER_MAX_S, CHATTER_MAX_OVER = 1.0, 0.1, 1.2   # spec 423.3


def classify_recontact(e, t_ready):
    """U-S9-G6d (spec 393) + 423.3 class of one crawler re-contact event (path-2 recount from the event fields).
    Returns 'transient_flag' / 'threshold_chatter' / 'strict_fail', or None if a needed field is missing."""
    need = ("t_start_s", "duration_s", "max_over_W", "max_over_limit", "start_after_loc_s", "ended_before_loc")
    if not isinstance(e, dict) or any(k not in e for k in need):
        return None
    t0, dur, ow, ol, sal = (core.num(e.get(k)) for k in ("t_start_s", "duration_s", "max_over_W", "max_over_limit",
                                                         "start_after_loc_s"))
    ebl = e.get("ended_before_loc")
    if None in (t0, dur, ow, ol, sal) or not isinstance(ebl, bool):
        return None
    if t_ready is not None and core.t_ge(t0, t_ready):
        return "strict_fail"                         # READY window / after READY: strict (423.3)
    if ebl:
        ok = not core.t_gt(dur, TRANSIENT_MAX_S) and not core.t_gt(ow, TRANSIENT_MAX_W)
        return "transient_flag" if ok else "strict_fail"
    ok = (core.t_gt(sal, 0.0) and not core.t_gt(sal, CHATTER_AFTER_LOC_S) and not core.t_gt(dur, CHATTER_MAX_S)
          and not core.t_gt(ol, CHATTER_MAX_OVER))
    return "threshold_chatter" if ok else "strict_fail"


LOC_REVOKE_EVENT = "FIX_LOC_REVOKE"     # spec 424.8.1 condition 1: the wrapper's LOC revoke event


def late_loc_revoked(rec, llr):
    """Spec 424.8.1 FLAG ``G6-2_late_loc_revoked`` (conditions 1~5) + 424.9 decision 1 (condition 6, rev3 R3-G12),
    the "424.11.2 강등" of u3 original line 53 (R4 supplement 2-3). Returns (True / False / None, detail);
    None = an input is missing (the record has no revoke record and its revoke count is not 0).
    Inputs: t_LOC^fin = ``late_loc_reapproach.t_loc_s`` (the LOC the record judges), t_off = ``t_off_s``,
    T_lim = ``limit_s``; revoke times = ``metrics.fix_events`` / ``fix_events`` entries ``[t, FIX_LOC_REVOKE...]`` in
    [t_off, t_LOC^fin]; a record without them but with ``metrics.l1_revokes`` = 0 has condition 1 false.
    1 revoke >= 1; 2 t_LOC^fin - max(t_off, t_revoke_last, t_re_end if recorded) <= T_lim; 3 LOC-period crawler
    max < 0.01 W (``crawler_normal_loc_period_max_N`` < ``crawler_threshold_N``); 4 / 5 the recorded 419.8 conditions
    4 / 5 (same definitions); 6 t_LOC^fin - t_off <= (1 + n_revoke) T_lim."""
    det = {"why": None}
    t_loc, t_off, tlim = (core.num(llr.get(k)) for k in ("t_loc_s", "t_off_s", "limit_s"))
    fx, _ = core.first_path(rec, ("metrics.fix_events", "fix_events"))
    n_l1 = core.dig(rec, "metrics.l1_revokes", None)
    if isinstance(fx, list):
        times = []
        for e in fx:
            if isinstance(e, (list, tuple)) and len(e) == 2 and isinstance(e[1], str) \
                    and e[1].split(":", 1)[0] == LOC_REVOKE_EVENT and core.num(e[0]) is not None:
                times.append(core.num(e[0]))
    elif isinstance(n_l1, int) and not isinstance(n_l1, bool) and n_l1 == 0:
        times = []
    else:
        det["why"] = "no revoke record (fix_events) and no zero revoke count"
        return None, det
    if None in (t_loc, t_off, tlim):
        if not times:
            det.update(c1=False)
            return False, det
        det["why"] = "t_loc_s / t_off_s / limit_s missing"
        return None, det
    inside = [t for t in times if core.t_ge(t, t_off) and not core.t_gt(t, t_loc)]
    n = len(inside)
    det["n_revoke"] = n
    c1 = n >= 1
    if not c1:
        det.update(c1=False)
        return False, det
    base = max([t_off, max(inside)] + ([core.num(llr.get("t_reapproach_end_s"))]
                                       if core.num(llr.get("t_reapproach_end_s")) is not None else []))
    c2 = not core.t_gt(t_loc - base, tlim)
    mx, thr = core.num(llr.get("crawler_normal_loc_period_max_N")), core.num(llr.get("crawler_threshold_N"))
    conds = llr.get("conditions") if isinstance(llr.get("conditions"), dict) else {}
    c4, c5 = conds.get("4_load_strict"), conds.get("5_loc_before_first_done")
    if mx is None or thr is None or not isinstance(c4, bool) or not isinstance(c5, bool):
        det["why"] = "condition 3 / 4 / 5 inputs missing"
        return None, det
    c3 = core.t_lt(mx, thr)
    c6 = not core.t_gt(t_loc - t_off, (1 + n) * tlim)
    det.update(c1=c1, c2=c2, c3=c3, c4=c4, c5=c5, c6=c6)
    return all((c1, c2, c3, c4, c5, c6)), det


def grade_r72(rec):
    """Grade of a g6 (u3 wrapper, ``v5.r72``) or study C (r72 screen) record without its ``verdict`` / ``pass``
    (rev16 R16-10 2 (b)): gates G6-1~G6-7, then rev6 R6-C3 on G6-7 (preloc_flag_ok true -> FLAG P3-8_demoted;
    false and G6-3 true and no FAULT phase -> FLAG P3-8_preloc_loss; missing -> undecidable), then on G6-2 the 419.8
    FLAG G6-2_late_loc_reapproach (five recorded conditions) and the "424.11.2 강등" = 424.8.1 FLAG
    G6-2_late_loc_revoked (conditions 1~6, R4 supplement 2-3), U-S9-G6d + 423.3 on G6-1 (events recounted:
    transient / chatter -> FLAG, any strict -> fail). Returns (grade or None, why, detail)."""
    gates, _ = core.first_path(rec, ("v5.r72.gates", "gates"))
    if not isinstance(gates, dict) or any(not isinstance(gates.get(g), bool) for g in G6_GATES):
        return None, "r72 gates G6-1~G6-7 missing", {}
    preloc, _ = core.first_path(rec, ("v5.r72.preloc_flag_ok", "preloc_flag_ok"))
    fp = rec.get("final_phase")
    llr = rec.get("late_loc_reapproach") if isinstance(rec.get("late_loc_reapproach"), dict) else None
    rce, _ = core.first_path(rec, ("metrics.crawler_recontact.recontact_events", "crawler_recontact.recontact_events"))
    flags, failed = [], []
    detail = {"gates": dict(gates)}
    for g in ("G6-3_Fmin", "G6-4_att", "G6-5_rut_stroke", "G6-6_fault_ready"):
        if not gates[g]:
            failed.append(g)
    if not gates["G6-7_preloc"]:
        if preloc is core.MISSING or preloc is None:
            return None, "G6-7: preloc_flag_ok missing (rev6 R6-C3 3)", detail
        if not isinstance(fp, str):
            return None, "G6-7: final_phase missing (FAULT state unknown)", detail
        if preloc is True:
            flags.append("P3-8_demoted")
        elif preloc is False and gates["G6-3_Fmin"] and fp not in FAULT_PHASES:
            flags.append("P3-8_preloc_loss")
        else:
            failed.append("G6-7_preloc")
    if not gates["G6-2_loc"]:
        conds = llr.get("conditions") if llr else None
        if not isinstance(conds, dict) or any(not isinstance(conds.get(c), bool) for c in LATE_LOC_CONDITIONS):
            return None, "G6-2: late_loc_reapproach conditions 1~5 missing (419.8)", detail
        detail["419.8_conditions"] = {c: conds[c] for c in LATE_LOC_CONDITIONS}
        reapproach = all(conds[c] for c in LATE_LOC_CONDITIONS)
        # R4 supplement 2-3 ("424.11.2 강등" = spec 424.8.1 FLAG G6-2_late_loc_revoked, conditions 1~6), after R6-C3
        revoked, rdet = late_loc_revoked(rec, llr)
        detail["424.8.1_conditions"] = rdet
        if reapproach:
            flags.append("G6-2_late_loc_reapproach")
        if revoked:
            flags.append("G6-2_late_loc_revoked")
        if not reapproach and revoked is None:
            return None, f"G6-2: 424.8.1 input missing ({rdet.get('why')})", detail
        if not reapproach and not revoked:
            failed.append("G6-2_loc")
    evs = rce.get("events") if isinstance(rce, dict) else None
    if not isinstance(evs, list):
        if not gates["G6-1_crawler"]:
            return None, "G6-1: recontact events missing (U-S9-G6d)", detail
    else:
        t_ready = core.num(rce.get("t_ready_s"))
        classes = [classify_recontact(e, t_ready) for e in evs]
        detail["recontact_classes"] = classes
        if any(c is None for c in classes):
            return None, "G6-1: recontact event fields missing (U-S9-G6d)", detail
        strict = "strict_fail" in classes
        if strict and gates["G6-1_crawler"]:
            return None, "G6-1: gate true but a strict re-contact recounted (record conflict)", detail
        if strict or (not gates["G6-1_crawler"] and not evs):
            failed.append("G6-1_crawler")
        for c, name in (("transient_flag", "P3-1_transient_recontact"), ("threshold_chatter", "P3-1_threshold_chatter")):
            if c in classes and not strict:
                flags.append(name)
    detail.update(flags=flags, failed=failed)
    if failed:
        return "fail", None, detail
    return ("flag" if flags else "pass"), None, detail


def ndiff(a, b):
    return None if a is None or b is None else b - a


def att_max(x):
    if isinstance(x, (list, tuple)) and x and all(isinstance(y, (int, float)) for y in x):
        return max(abs(y) for y in x)
    return core.num(x)


def imua_record_check(rec, cells, cell_name, where, fnd):
    """r11 [정의 A-2] on one U-3 / U-6 record (imua mode): ``v5.imu_sensor`` against the expected cell (S-2 / S-11)."""
    code, why = core.imu_sensor_check(v5_of(rec).get("imu_sensor", core.MISSING), cells, cell_name)
    if code:
        fnd.stop(code, where, why)


def recount_u3(files, h1_path, is_p3, data_root=None, tag_mode=core.TAG_MODE_4368, imua_cells=None):
    """U-3 recount. ``data_root`` (rev26 B-5): study key files, settle tables and RD-7 result-file paths; None = the
    study files and settle tables are not read and the result-file paths stay as given. ``imua_cells`` (r11, imua
    mode): the expected imu_sensor cells; every record's ``v5.imu_sensor`` must equal ``harness_c2``."""
    fnd = core.Findings()
    sets = {"V0": {}, "VB": {}}
    locs = {"V0": {}, "VB": {}}          # R4 RD-7: (result file, position) of each record
    per_file = []
    file_ids, study_of, settle = [], {}, {"checked": 0, "no_table_check": 0, "undecidable": [], "fail_confirmed": 0,
                                            "D_start_gap_lines": 0, "D_table_target_ok_differs": 0}
    r72 = {"graded": 0, "undecidable": 0, "flags": {}}
    for f in files:
        setting = f["setting"]
        n = 0
        tags = set()
        for suite, key, rec, data, pos in records_loc(f["path"]):
            n += 1
            k = u3_pair_key(suite, key, pos)
            locs[setting][k] = (f["path"], pos)
            where = f"U-3:{Path(f['path']).name}:{k}"
            if "error" in rec:
                fnd.stop("G-1", where, "run error")
                continue
            if k in sets[setting]:
                fnd.stop("G-1", where, "duplicate key")
            sets[setting][k] = (suite, rec)
            v5 = v5_of(rec)
            miss = [m for m in META_FIELDS if m not in v5]
            if miss:
                fnd.stop("G-2", where, f"v5 meta missing {miss}")
            tag = v5.get("controller_tag")
            tags.add(tag)
            if not core.tag_matches(tag, TAG[setting], tag_mode):
                fnd.stop("G-2", where, f"tag {tag!r} != {TAG[setting]!r}")
            elif is_p3 is not None and is_p3(tag) != (setting == "VB"):
                fnd.stop("G-2", where, f"is_extend_start_tag({tag}) wrong for {setting}")
            if imua_cells is not None:
                imua_record_check(rec, imua_cells, core.IMUA_CELL_HARNESS_C2, where, fnd)
            if v5.get("v5_setting") not in (None, setting):
                fnd.stop("G-2", where, f"v5_setting {v5.get('v5_setting')!r} in a {setting} file")
        if len(tags) > 1:
            fnd.stop("G-2", Path(f["path"]).name, f"{len(tags)} tags in one file {sorted(map(str, tags))}")
        file_ids.append((setting, f["path"], {k for _s, k, _r, _d in records_of(f["path"])}))
        per_file.append({"path": f["path"], "sha256": core.sha256_file(f["path"]), "setting": setting, "records": n})
    # G-1 counts
    counts = {}
    for s in ("V0", "VB"):
        by = {}
        for k, (suite, _) in sets[s].items():
            by[suite] = by.get(suite, 0) + 1
        counts[s] = by
        if len(sets[s]) != U3_TOTAL:
            fnd.stop("G-1", s, f"{len(sets[s])} keys, rules say {U3_TOTAL}")
        for suite, want in U3_SUITES.items():
            if by.get(suite, 0) != want:
                fnd.stop("G-1", f"{s}:{suite}", f"{by.get(suite, 0)} keys, rules say {want}")
        if data_root is None:
            fnd.note(f"{s}:B+C+D", "repo not given: study key files not read (R3-B2)")
        else:
            for study, (rel, want) in STUDY_FILES.items():
                ks = study_keys(data_root, study)
                hit = [pf for pf in file_ids if pf[0] == s and pf[2] == ks]
                study_of.update({pf[1]: study for pf in hit})
                if len(ks) != want or len(hit) != 1:
                    fnd.stop("G-1", f"{s}:study {study}", f"{len(hit)} output file(s) with the {len(ks)}-key set of {rel} (want 1 file, {want} keys)")
    if set(sets["V0"]) != set(sets["VB"]):
        fnd.stop("G-1", "pairs", f"V0 / VB key sets differ ({len(set(sets['V0']) ^ set(sets['VB']))})")
    def rd7_row(setting, k):
        """RD-7 3 row identity (bundle H-3, result file, position, key) of one U-3 record."""
        path, pos = locs[setting][k]
        rec = sets[setting][k][1]
        key, _st = core.rd7_key_setting(rec, None, "u3_json", Path(path).name)
        rel = core.rel_posix(path, data_root) if data_root is not None else Path(path).as_posix()
        return {"bundle": "H-3", "result_file": rel, "position": pos, "key": key}

    g6_rows = []
    # G-4 / G-6 on every VB run selected by file setting
    sel = 0
    for k, (suite, rec) in sets["VB"].items():
        sel += 1
        v5 = v5_of(rec)
        where = f"VB:{k}"
        if suite in ROD_SUITES:
            if not (v5.get("has_rod_reading") is True and v5.get("j_p3") == "pass"):
                fnd.stop("G-4", where, f"g8: has_rod_reading {v5.get('has_rod_reading')!r}, J-P3 {v5.get('j_p3')!r}")
            fb = v5.get("rod_pressure_fallback_events")
            nfb = len(fb) if isinstance(fb, list) else (fb if isinstance(fb, int) and not isinstance(fb, bool) else None)
            if nfb is None:
                fnd.stop("G-6", where, "rod_pressure_fallback_events missing")
            elif nfb != 0:
                fnd.stop("G-6", where, f"{nfb} WARN_ROD_PRESSURE_FALLBACK")
                row = rd7_row("VB", k)
                if row["result_file"].endswith(G6_FILE.split("/")[-1]):
                    g6_rows.append(row)     # RD-7 1: G-6 list = g8 VB records with the event
        else:
            if not (v5.get("j_p3") == "no_rod_reading" and v5.get("head_only_declared") is True
                    and v5.get("has_rod_reading") is False):
                fnd.stop("G-4", where, f"head-only: J-P3 {v5.get('j_p3')!r}, declared {v5.get('head_only_declared')!r}, "
                                       f"rod {v5.get('has_rod_reading')!r}")
    if sel != len(sets["VB"]) or sel == 0:
        fnd.stop("G-4", "VB", f"selected {sel} VB runs (empty set or count mismatch)")
    # rev3 R3-B6 / B7: settle v2 on the v2 suites and studies B / D, and on the D-1 reuse lines (u3.settle_v2)
    def graded(key, rec, setting):
        suite = sets[setting][key][0]
        study = study_of.get(locs[setting][key][0])     # rev26 R26-1: the record's own file (no key split)
        reuse = rec.get("reuse") == "d1"
        if suite in R72_SUITES or study in R72_STUDIES:
            # rev16 R16-10 2 (b): r72 family graded from gates / preloc / G6-3 / FAULT, not from verdict / pass
            g, why, det = grade_r72(rec)
            r72["graded"] += 1
            if g is None:
                r72["undecidable"] += 1
            for fl in det.get("flags", []):
                r72["flags"][fl] = r72["flags"].get(fl, 0) + 1
            return g, why
        if not (suite in SETTLE_V2_SUITES or study in SETTLE_V2_STUDIES or reuse):
            return grade_u3(rec)
        block = core.dig(rec, "u3.settle_v2", None) if reuse and not isinstance(rec.get("settle_v2"), dict) else rec.get("settle_v2")
        ov, why, r = settle_grade(rec, block, data_root)
        if r.get("status") == "checked":
            settle["checked"] += 1
        elif r.get("status") == "no_table_check":
            settle["no_table_check"] += 1
        if study == "D" and isinstance(block, dict):
            src = _get(block, "gap_target_source")
            if src == "start_gap" or (isinstance(src, list) and "start_gap" in src):
                settle["D_start_gap_lines"] += 1
                rt = settle_v2_recount(block, data_root, table_target=True)
                if rt.get("status") == "checked" and r.get("ok") is not None and rt["ok"] != r["ok"]:
                    settle["D_table_target_ok_differs"] += 1
        if ov == "stop":
            fnd.stop("S-11", f"{setting}:{key}", why)
            return None, why
        if ov == "undecidable":
            settle["undecidable"].append({"key": key, "setting": setting, "why": why})
            return None, why
        if ov == "fail":
            settle["fail_confirmed"] += 1
            return "fail", None
        g, w = grade_u3(rec)
        if g is None and rec.get("verdict") == "settle_check_fail":
            return None, "settle_check_fail without a confirming v2 record"
        return g, w

    # 5.1 transitions
    table = {a: {b: 0 for b in GRADES + ("undecidable",)} for a in GRADES + ("undecidable",)}
    vb_unique, base_fail, improve, safe_moves, undec, diffs = [], [], [], [], [], {}
    g5_rows = []
    sentence = {g: 0 for g in GRADES}
    for k in sorted(set(sets["V0"]) & set(sets["VB"]), key=sort_key):
        r0, r1 = sets["V0"][k][1], sets["VB"][k][1]
        g0, w0 = graded(k, r0, "V0")
        g1, w1 = graded(k, r1, "VB")
        table[g0 or "undecidable"][g1 or "undecidable"] += 1
        if g1 is None:
            undec.append({"key": k, "why": w1})
            fnd.undec(f"VB:{k}", w1)
        else:
            sentence[g1] += 1
        if g1 == "fail" and g0 in ("pass", "flag", "safe_stop"):
            vb_unique.append(k)
            g5_rows.append(rd7_row("VB", k))       # RD-7 1: G-5 list row = the VB-unique-fail u3 record
            fnd.stop("G-5", k, f"VB-unique fail (V0 {g0})")
        elif g1 == "fail" and g0 == "fail":
            base_fail.append(k)
        elif g0 == "fail" and g1 in ("pass", "flag", "safe_stop"):
            improve.append(k)
        if {g0, g1} == {"pass", "safe_stop"}:
            safe_moves.append(k)
        diffs[k] = {"t_ready_s": ndiff(core.num(r0.get("t_ready_s")), core.num(r1.get("t_ready_s"))),
                    "min_force_kN": ndiff(core.num(r0.get("min_force_kN")), core.num(r1.get("min_force_kN"))),
                    "max_stroke_mm": ndiff(core.num(r0.get("max_stroke_mm")), core.num(r1.get("max_stroke_mm"))),
                    "rut_ready_mm": ndiff(core.num(r0.get("rut_ready_mm")), core.num(r1.get("rut_ready_mm"))),
                    "att_end_deg": ndiff(att_max(r0.get("att_end_deg")), att_max(r1.get("att_end_deg")))}
    # 6 D-1 reuse
    reuse = {"n": 0, "checked": 0, "problems": []}
    d1_index = {}
    if h1_path:
        for line in core.read_jsonl(h1_path):
            d1_index.setdefault(core.dig(line, "d1.key", None), []).append(line)   # R3-B3: identifying field d1.key
    reuse["identifying_field"] = "h1 line d1.key == record d1_key"
    meta_reused = {}
    for f in files:
        data = json.loads(Path(f["path"]).read_text("utf-8"))
        rd = core.dig(data, "meta.v5.reuse_d1", None)
        if isinstance(rd, dict):
            for suite, blk in rd.items():
                n = len(blk.get("reused") or []) if isinstance(blk, dict) else None
                meta_reused[(f["setting"], suite)] = meta_reused.get((f["setting"], suite), 0) + (n or 0)
    rec_reused = {}
    for s in ("V0", "VB"):
        for k, (suite, rec) in sets[s].items():
            if rec.get("reuse") != "d1":          # R3-B3: top-level reuse == "d1" only
                continue
            reuse["n"] += 1
            rec_reused[(s, suite)] = rec_reused.get((s, suite), 0) + 1
            dkey = rec.get("d1_key")
            cands = d1_index.get(dkey, [])
            if len(cands) != 1:
                reuse["problems"].append({"key": k, "setting": s, "why": f"{len(cands)} H-1 lines for {dkey!r}"})
                continue
            reuse["checked"] += 1
            if cands[0].get("controller_tag") != v5_of(rec).get("controller_tag"):
                reuse["problems"].append({"key": k, "setting": s, "why": "tag not carried from the D-1 line"})
            if cands[0].get("commands_sha256") != v5_of(rec).get("commands_sha256"):
                reuse["problems"].append({"key": k, "setting": s, "why": "commands_sha256 differs from the D-1 line"})
    for sk in sorted(set(meta_reused) | set(rec_reused), key=sort_key):     # (setting, suite); suite may be None
        if meta_reused.get(sk, 0) != rec_reused.get(sk, 0):
            reuse["problems"].append({"key": list(sk), "why": f"meta.v5.reuse_d1.reused {meta_reused.get(sk, 0)} != "
                                                               f"records with reuse=d1 {rec_reused.get(sk, 0)}"})
    for p in reuse["problems"]:
        if "D-1 eps-0 lines" in p.get("why", "") or "lines for" in p.get("why", ""):
            fnd.undec(f"reuse:{p.get('key')}", p["why"] + " (R3-B3: Q-1~Q-5 again)")
    if reuse["problems"]:
        fnd.fail("D-1 reuse", f"{len(reuse['problems'])} reuse problem(s)")
    out = {"files": per_file, "counts": counts, "transition": table, "vb_unique_fail": vb_unique,
           "baseline_fail": base_fail, "vb_improve": improve, "pass_safe_stop_moves": safe_moves,
           "undecidable": undec, "sentence_VB": sentence, "differences": diffs, "d1_reuse": reuse,
           "settle_v2": {**settle, "no_table_check_note": "표 행이 없는 사례가 v1에서도 정착 점검 대상이 아니었다는 것은 가정(R3-B6)"},
           "study_files": {k: v for k, v in study_of.items()},
           "r72_family_grade": {**r72, "rule": "rev16 R16-10 2 (b): gates + R6-C3 + 419.8 + 424.8.1 revoked "
                                               "(= 424.11.2 강등, supplement 2-3) + U-S9-G6d/423.3"},
           "G-5_list": {"name": "G-5 (u3 원판 5.1 VB 고유 실패)", "columns": ["bundle", "result_file", "position", "key"],
                        "rows": sorted(g5_rows, key=_row_sort)},
           "G-6_list": {"name": "G-6 (u3 rev1 #5, g8 VB WARN_ROD_PRESSURE_FALLBACK)",
                        "columns": ["bundle", "result_file", "position", "key"], "rows": sorted(g6_rows, key=_row_sort)},
           "G-3": "H-11 (p2_x16.py g3), not here"}
    return out, fnd


def _row_sort(r):
    """RD-7 3 sort: bundle, result file, position numbers."""
    return (core.bundle_key(r["bundle"]), r["result_file"], core._pos_key(r["position"]))   # supplement 3-5


def event_names_of(rec):
    """Event name list of a U-6 record (``events`` [[t, name]] / names, ``event_names`` dict, ``las_events``)."""
    for p in ("events", "las_events", "v5.las_events"):
        v = core.dig(rec, p, None)
        if isinstance(v, list):
            out = []
            for e in v:
                if isinstance(e, str):
                    out.append(e)
                elif isinstance(e, (list, tuple)) and len(e) == 2 and isinstance(e[1], str):
                    out.append(e[1])
                elif isinstance(e, dict) and isinstance(e.get("name"), str):
                    out.append(e["name"])
            return out
    en = rec.get("event_names")
    return list(en) if isinstance(en, dict) else None


def recount_u6(files, is_p3, tag_mode=core.TAG_MODE_4368, imua_cells=None):
    """U-6 recount. ``imua_cells`` (r11, imua mode): ``v5.imu_sensor`` of a C2 / ABL record must equal
    ``harness_c2``, of an IND / IND_LAS record ``harness_ind`` ([정의 A-2])."""
    fnd = core.Findings()
    cols = {}
    hashes = {}
    las_names = {}
    for f in files:
        for _suite, key, rec, data in records_of(f["path"]):
            ctrl = rec.get("controller") or f.get("controller")
            if f.get("controller") == "IND_LAS":
                ctrl = "IND_LAS"
            where = f"U-6:{Path(f['path']).name}:{key}|{ctrl}"
            if "error" in rec:
                fnd.stop("G-1", where, "run error")
                continue
            c = cols.setdefault(ctrl, {"cases": set(), "lite_pass": 0, "official": {}, "crawler_liftoff_fail": 0,
                                       "safe_stop": 0, "tags": set()})
            if key in c["cases"]:
                fnd.stop("G-1", where, "duplicate case")
            c["cases"].add(key)
            c["lite_pass"] += rec.get("lite_pass") is True
            ov = rec.get("official_verdict")
            c["official"][str(ov)] = c["official"].get(str(ov), 0) + 1
            c["crawler_liftoff_fail"] += rec.get("crawler_liftoff_fail") is True
            c["safe_stop"] += ov == "stroke_limited_stop"
            tag = core.dig(rec, "v5.controller_tag", None)      # rev26 R26-3: the line's v5.controller_tag only
            c["tags"].add(tag)
            pair_ok, pair_why = core.u6_pair_check(rec, tag_mode)
            want = TAG.get(ctrl)
            if not pair_ok:
                fnd.stop("S-2", where, pair_why)
            elif want is None or not core.tag_matches(tag, want, tag_mode):
                fnd.stop("G-2", where, f"tag {tag!r} != {want!r}")
            elif is_p3 is not None and is_p3(tag) != (ctrl == "C2"):
                fnd.stop("G-2", where, "③ only on C2")
            if imua_cells is not None:
                cell = core.IMUA_CELL_OF_KIND.get(U6_CONTROLLER_KIND_OF.get(ctrl))
                if cell is None:
                    fnd.stop("S-2", where, f"[정의 A-2]: no expected imu_sensor cell for controller {ctrl!r}")
                else:
                    imua_record_check(rec, imua_cells, cell, where, fnd)
            hashes[(key, ctrl)] = rec.get("commands_sha256") or core.dig(rec, "v5.commands_sha256", None)
            las_names[(key, ctrl)] = event_names_of(rec)
    for ctrl in ("C2", "ABL", "IND", "IND_LAS"):
        n = len(cols.get(ctrl, {}).get("cases", ()))
        if n != U6_CASES:
            fnd.stop("G-1", ctrl, f"{n} cases, rules say {U6_CASES}")
    if cols.get("IND_LAS") and cols.get("IND") and cols["IND_LAS"]["cases"] != cols["IND"]["cases"]:
        fnd.stop("G-1", "IND_LAS", "case set differs from IND (rev2 3)")
    same = sum(1 for (k, c), h in hashes.items() if c == "IND_LAS" and h and h == hashes.get((k, "IND")))
    gate = {"gated": 0, "not_gated": 0, "not_gated_hash_same": 0, "not_gated_hash_differs": 0, "unreadable": 0}
    for (k, c), nm in las_names.items():
        if c != "IND_LAS":
            continue
        if nm is None:
            gate["unreadable"] += 1
        elif any(n.startswith(EV_LAS_START) for n in nm):
            gate["gated"] += 1
        else:
            gate["not_gated"] += 1
            if hashes.get((k, "IND_LAS")) and hashes.get((k, "IND_LAS")) == hashes.get((k, "IND")):
                gate["not_gated_hash_same"] += 1
            else:
                gate["not_gated_hash_differs"] += 1
    gate["IND_LAS_column"] = ("adapter defect: column not used, to python-expert" if gate["not_gated_hash_differs"]
                              else "기록 불완전" if gate["unreadable"] else "ok")
    table = {c: {"cases": len(v["cases"]), "lite_pass": v["lite_pass"], "official": v["official"],
                 "crawler_liftoff_fail": v["crawler_liftoff_fail"],
                 "safe_stop": v["safe_stop"] if c == "C2" else None, "tags": sorted(map(str, v["tags"]))}
             for c, v in cols.items()}
    # IND_LAS failures are records, never a stop (rev2 3): only G-1 / G-2 apply to that column
    return {"table": table, "IND_LAS_hash_equal_to_IND": same, "IND_LAS_gate_R3-B5": gate, "judged_runs": sum(
        len(cols.get(c, {}).get("cases", ())) for c in ("C2", "ABL", "IND"))}, fnd


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--u3", action="append", default=[], help="SETTING=path (SETTING V0 or VB), repeatable")
    ap.add_argument("--u6", action="append", default=[], help="CONTROLLER=path (C2|ABL|IND|IND_LAS|ALL), repeatable")
    ap.add_argument("--h1", default=None, help="resume_k1/h1_d1.jsonl for the D-1 reuse check")
    ap.add_argument("--expect-head", required=True,
                    help="full 40-hex M4 commit; the judging checkout HEAD must equal it, else S-12 (R4 RD-1 5)")
    ap.add_argument("--data-root", default=None,
                    help="rev26 B-5: root of the study key files, settle tables and RD-7 result-file paths "
                         "(default: --repo); seals, HEAD and 03_src stay on --repo")
    ap.add_argument("--tag-mode", choices=core.TAG_MODES, default=core.TAG_MODE_4368,
                    help="rev26 1.1 / r11 [정의 A-1]: 'imua' (TA only) expects the tag followed by exactly '_IMUA' "
                         "and checks every record's v5.imu_sensor ([정의 A-2])")
    core.add_imua_arguments(ap, top=True)
    args = ap.parse_args(argv)
    repo = Path(args.repo) if args.repo else _HERE.parents[4]
    data_root = core.data_root_of(args, repo)
    imua = args.tag_mode == core.TAG_MODE_IMUA
    tool_sha = core.sha256_file(Path(__file__))
    summary = {"tool": TOOL_NAME, "version": TOOL_VERSION, "tool_sha256": tool_sha,
               "core_sha256": core.sha256_file(_HERE / "p2_4368.py")}
    try:
        seals = core.check_seals(repo)
        rs = {rel: core.sha256_file(repo / rel) if (repo / rel).is_file() else None for rel in U3_RULES}
        hc = core.head_check(repo, args.expect_head)
        if not seals["ok"] or any(rs[r] != w for r, w in U3_RULES.items()):
            report, code = {"seals": seals, "u3_rules": rs, "stop_codes": ["S-1"]}, 2
        elif not hc["ok"]:
            report, code = {"head_check": hc, "stop_codes": ["S-12"]}, 2
        elif sealed := core.sealed_input_problems(args, ("imua_expected",) if imua else ())[0]:
            # r14 [정의 A-6]: a sealed input missing or with another sha256 = input error (exit 2)
            report, code = {"head_check": hc, "stop_codes": ["S-11"], "sealed_input_problems": sealed}, 2
        else:
            is_p3, mod = core.load_is_extend_start(repo)
            report = {"u3_rules": rs, "v5_options": mod, "head_check": hc,
                      "r4_rev13_25_sha256": {Path(r).stem: w for r, w, _ in core.R4_SEALS_EXTRA}}
            cells = None
            if imua:
                cells, expected = core.load_imua_expected(core.imua_expected_path(args, data_root))
                report["imua"] = {"rules": "v5paper_imua_rules_draft_r11.md 3.3.1 [정의 A-1] / [A-2] (P2A)",
                                  "expected_imu_sensor": expected}
            fnds = []
            if args.u3:
                files = [{"setting": a.split("=", 1)[0], "path": a.split("=", 1)[1]} for a in args.u3]
                body, f3 = recount_u3(files, args.h1, is_p3, data_root, args.tag_mode, cells)
                report["U-3"] = {**body, **f3.as_dict()}
                fnds.append(f3)
            if args.u6:
                files = []
                for a in args.u6:
                    c, p = a.split("=", 1)
                    files.append({"controller": None if c == "ALL" else c, "path": p})
                body, f6 = recount_u6(files, is_p3, args.tag_mode, cells)
                report["U-6"] = {**body, **f6.as_dict()}
                fnds.append(f6)
            codes = sorted({s["code"] for f in fnds for s in f.stops})
            report["stop_codes"] = codes
            gate = [c for c in codes if c in ("G-1", "G-2", "G-4", "G-6", "S-2")]   # S-2: rev26 R26-3
            code = 2 if gate else (1 if (codes or any(f.undecidable or f.fails for f in fnds)) else 0)
        report.update(tool=TOOL_NAME, version=TOOL_VERSION, tool_sha256=tool_sha,
                      created=_dt.datetime.now().astimezone().isoformat(timespec="seconds"))
        text = json.dumps(report, indent=1, ensure_ascii=False, default=str)
        out_sha = None
        if args.out:
            Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
            out_sha = core.sha256_file(args.out)
        summary.update(exit=code, out=args.out, out_sha256=out_sha, stop_codes=report.get("stop_codes", []))
        allowed = core.allowed_src_record(args.allowed_src_changes)
        if allowed is not None:
            summary["allowed_src_changes"] = allowed      # r11 [정의 A-5]: recorded only
    except Exception as exc:  # noqa: BLE001
        traceback.print_exc()
        code = 3
        summary.update(exit=3, error=repr(exc)[:300], out_sha256=None)
    print(json.dumps(summary, ensure_ascii=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
