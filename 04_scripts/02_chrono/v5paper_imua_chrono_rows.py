"""v5 paper A-type IMU: the Chrono C-5 rows and the I-C identity rows (C-1r; cad 2026-11-28).

Rules draft ``06_analysis/02_control/verif_matrix/v5paper_imua_rules_draft_r12.md`` (revision 12): 2 (run list),
2.1 (output names, G-c; hull hook), 3 (C-1r, H-D), 3.1 (category ``exec``: this file is outside the 436.8 judge
import closure; ``v5_resume_4368_chrono_rows.py`` is inside it and is not changed), 6 (stops), 10 (blanks); C-1
report ``imu_attitude_only/imua_seal_prep/c1_impl_20261128.md`` 6.1.

Batches (``s9_batch`` row dicts, built from the 436.8 ``V5-RESUME-K1-C5`` rows of this checkout, read only):

* ``V5-IMUA-C5`` (35 = L2b 24 + SCM 11): every 436.8 C-5 row, same case name and order; argv = the 436.8 argv with
  the ``--expect-controller`` value replaced by its A-type tag (:data:`A_TAG_OF`: ``final_C4G2_LAS_K1`` ->
  ``final_C4G2_LAS_K1_IMUA``, ``final_C4G2_P3_LAS_K1`` -> ``final_C4G2_P3_LAS_K1_IMUA``) and :data:`A_TYPE_ARGS`
  (``--imu-model inclinometer --imu-gains v5_A``) appended. No other token differs (:func:`argv_transform_check`).
* ``V5-IMUA-IC`` (2): the I-C identity rows, current IMU, argv = the 436.8 row argv as it is. "Shortest" (rules 2,
  ASSUMPTION of this tool, written in the manifest): L2b = smallest ``est_s`` (the stored stage 3 P wall of rules
  12.2), SCM = smallest ``--duration`` then smallest ``est_s``; ties by case name.

Outputs (rules 2.1): ``s9_batch.run_batch`` writes ``07_results/S9/batch_<batch>_<stamp>/`` (``progress.log``,
``batch.json``, one ``<case>.log`` per row). SCM rows: ``<that folder>/<case>/`` (``result.json``, ``series.npz``,
A-type ``imua_attitude.npz``). L2b rows (run_S8C keeps the 436.8 ``--tag``, so the argv differs only as above): the
run_S8C folder ``07_results/S8/<--tag>_<stamp>/<--only>/`` named by the last ``batch wall ... -> <dir>`` line of
``<batch folder>/<case>.log`` (``batch.json`` ``cases[].s8c_check.batch_dir``); the A-type record
``imua_attitude.npz`` is in that case folder.

Run identity (rules 2, 6; 436.8 rules 6): SCM rows ``--threads 4`` (``run_S9.SCM_THREADS_FIXED``), row key
``start_env`` ``{"OMP_WAIT_POLICY": "PASSIVE"}``, hull hook fast (``OUTRIGGER_HULL_HOOK`` unset); L2b rows
``--workers p7``; ``planned_pool`` ``pcore``. All copied from the 436.8 rows and checked here.

Hull hook DLL (rules 2.1, H-D): git-ignored (``03_src/outrigger_sim/native/chrono_hull/.gitignore`` ``bin/``); the
``hull-dll`` action copies the main checkout's ``chrono_hull_hook.dll`` (SHA-256 :data:`HULL_DLL_SHA256`) to the same
path in this checkout (plain file copy, never a link; an existing different file is refused, never overwritten), dry
run without ``--apply``. ``preflight`` / ``run`` refuse to start without it.

CLI (Chrono-dev, from the checkout root; nothing below runs a simulation except ``run``)::

    python -I -B -X utf8 04_scripts/02_chrono/v5paper_imua_chrono_rows.py manifest --out m.json
    python -I -B -X utf8 04_scripts/02_chrono/v5paper_imua_chrono_rows.py check [--out c.json] [--no-build]
    python -I -B -X utf8 04_scripts/02_chrono/v5paper_imua_chrono_rows.py hull-dll [--source <main root>] [--apply]
    python -I -B -X utf8 04_scripts/02_chrono/v5paper_imua_chrono_rows.py check-inputs V5-IMUA-C5
    python -I -B -X utf8 04_scripts/02_chrono/v5paper_imua_chrono_rows.py preflight V5-IMUA-C5 [--out p.json]
    python -I -B -X utf8 -u 04_scripts/02_chrono/v5paper_imua_chrono_rows.py run V5-IMUA-C5 --parallel 4 ...

``check-inputs`` is ``s9_batch check-inputs`` on these rows (``s9_batch`` itself does not list the two batches: it is
inside the judge import closure and is not changed). ``run`` = ``s9_batch run`` on these rows (``s9_batch.run_batch``
with the two batches added to its batch table for the call only) after a passing ``preflight``; it writes
``imua_preflight.json`` and ``imua_rows.json`` into the batch folder. Every command ends with ``errors N``; exit 0
ok, 1 a check failed, 2 an input is missing.
"""

from __future__ import annotations

import argparse
import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

RULES_DRAFT = "06_analysis/02_control/verif_matrix/v5paper_imua_rules_draft_r12.md"
SOURCE = f"{RULES_DRAFT} (revision 12) 2 / 2.1 / 3 C-1r / 3.1 exec / 6; cad C-1r 2026-11-28"
SOURCE_BATCH = "V5-RESUME-K1-C5"
B_C5, B_IC = "V5-IMUA-C5", "V5-IMUA-IC"
BATCHES = (B_C5, B_IC)
EXPECT_OPTION = "--expect-controller"
A_TYPE_ARGS = ("--imu-model", "inclinometer", "--imu-gains", "v5_A")
"""Rules 2.1 C-5: appended to every 436.8 C-5 argv (C-1 report 6.1)."""
A_TYPE_OPTIONS = ("--imu-model", "--imu-gains")
A_TAG_OF = {"final_C4G2_LAS_K1": "final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1": "final_C4G2_P3_LAS_K1_IMUA"}
"""Rules 1 table (A-type expected tags): the 436.8 rules 4.1 tag + ``_IMUA``, compared as strings."""
C5_EXPECTED, L2B_EXPECTED, SCM_EXPECTED = 35, 24, 11
IC_EXPECTED = 2
SCM_THREADS = 4
"""``run_S9.SCM_THREADS_FIXED`` (436.8 rules 6; checked against the module in :func:`row_checks`)."""
START_ENV_SCM = {"OMP_WAIT_POLICY": "PASSIVE"}
L2B_WORKERS = "p7"
FORBIDDEN_ENV = ("OUTRIGGER_HULL_HOOK", "OUTRIGGER_HULL_HOOK_DLL", "OUTRIGGER_HULL_HOOK_ALLOW_UNVALIDATED",
                 "OUTRIGGER_LOC_SHADOW")
"""Not set in the launch env nor in a row env (rules 2.1: hook default fast, the DLL of this checkout; 436.8
``FORBIDDEN_ENV`` + the DLL path override)."""
FORBIDDEN_TOKENS = ("--k1-order-gate", "--las-off", "--las-candidate", "--k1-forced-block", "--k2",
                    "--no-controller-check", "--allow-other-threads", "--allow-mixed-hull")
"""436.8 ``FORBIDDEN_TOKENS`` (rules 4.2; no C-4 off arm in C-5)."""
HULL_DLL_REL = "03_src/outrigger_sim/native/chrono_hull/bin/chrono_hull_hook.dll"
HULL_DLL_SHA256 = "cec997d7a549788dab269b5e77cbad081796f58fd17d62c853d1164572c67e15"
"""Rules 2.1 (2026-11-28 check) = ``hull_hook.VALIDATED_DLL_SHA256``."""
RUNNERS = ("run_S9.py", "run_S8C.py", "run_S6C.py")


# =============================================================================================== helpers
def _import(name: str) -> ModuleType:
    sys.path.insert(0, str(HERE))
    try:
        return __import__(name)
    finally:
        sys.path.remove(str(HERE))


def _src_path() -> None:
    src = str(ROOT / "03_src")
    if src not in sys.path:
        sys.path.insert(0, src)


def script_tail(argv: list[str]) -> list[str]:
    """Tokens after the runner script (436.8 ``script_tail``)."""
    for k, t in enumerate(argv):
        if str(t).endswith(".py") and Path(str(t)).name in RUNNERS:
            return [str(x) for x in argv[k + 1:]]
    return [str(x) for x in argv]


def runner_name(argv: list[str]) -> str:
    return next((Path(str(t)).name for t in argv if Path(str(t)).name in RUNNERS), "?")


def argv_sha256(argv: list[str]) -> str:
    """SHA-256 of the runner name + the tokens after it, NUL-joined (checkout-independent; the 436.8 form)."""
    return hashlib.sha256("\x00".join([runner_name(argv), *script_tail(argv)]).encode("utf-8")).hexdigest()


def list_sha256(rows: list[dict[str, Any]]) -> str:
    """The 436.8 manifest ``list_sha256`` form: ``<case> <argv_sha256>`` lines."""
    return hashlib.sha256("\n".join(f"{r['case']} {argv_sha256(r['argv'])}" for r in rows).encode()).hexdigest()


def engine_of(row: dict[str, Any]) -> str:
    if row.get("s8c"):
        return "L2b_NSC"
    if row.get("s6c"):
        return "L1R"
    return "SCM"


def _value(tokens: list[str], opt: str) -> str | None:
    return tokens[tokens.index(opt) + 1] if opt in tokens and tokens.index(opt) + 1 < len(tokens) else None


def option_diff(a: list[str], b: list[str]) -> list[str]:
    """Options whose values differ or that one argv lacks (tokens after the runner; 436.8 ``option_diff``)."""
    def opts(v: list[str]) -> dict[str, tuple[str, ...]]:
        out: dict[str, tuple[str, ...]] = {}
        i = 0
        while i < len(v):
            if v[i].startswith("--"):
                j = i + 1
                while j < len(v) and not v[j].startswith("--"):
                    j += 1
                out[v[i]] = tuple(v[i + 1:j])
                i = j
            else:
                i += 1
        return out

    oa, ob = opts(script_tail(a)), opts(script_tail(b))
    return sorted(k for k in set(oa) | set(ob) if oa.get(k) != ob.get(k))


def a_type_tag(tag: str | None) -> str:
    """Rules 1: the A-type tag of a 436.8 C-5 tag.

    Raises:
        ValueError: ``tag`` is not one of the two 436.8 C-5 tags.
    """
    if tag not in A_TAG_OF:
        raise ValueError(f"tag {tag!r}: not a 436.8 C-5 tag {sorted(A_TAG_OF)}")
    return A_TAG_OF[tag]


def a_type_argv(argv: list[str], tag_a: str) -> list[str]:
    """Rules 2.1 C-5: ``argv`` with the ``--expect-controller`` value set to ``tag_a`` and :data:`A_TYPE_ARGS` at the
    end; nothing else changes.

    Raises:
        ValueError: ``argv`` has no single ``--expect-controller <value>``, or already an A-type option.
    """
    out = [str(t) for t in argv]
    if out.count(EXPECT_OPTION) != 1 or out.index(EXPECT_OPTION) + 1 >= len(out):
        raise ValueError(f"argv needs exactly one {EXPECT_OPTION} <tag>: {script_tail(out)}")
    for opt in A_TYPE_OPTIONS:
        if opt in out:
            raise ValueError(f"argv already has {opt}")
    out[out.index(EXPECT_OPTION) + 1] = tag_a
    return out + list(A_TYPE_ARGS)


def argv_transform_check(source: list[str], row: list[str]) -> list[dict[str, Any]]:
    """Token check of rules 3 C-1r ("argv diff = the 2.1 change only"): ``row`` = ``source`` with the expect value
    replaced by the A-type tag of the source value and :data:`A_TYPE_ARGS` appended; [] when it holds."""
    diffs: list[dict[str, Any]] = []
    src, got = [str(t) for t in source], [str(t) for t in row]
    try:
        want = a_type_argv(src, a_type_tag(_value(src, EXPECT_OPTION)))
    except ValueError as e:
        return [{"key": "source_argv", "want": "436.8 C-5 form", "got": str(e)}]
    if got != want:
        n = min(len(got), len(want))
        k = next((i for i in range(n) if got[i] != want[i]), n)
        diffs.append({"key": "argv", "want": want[k:k + 4], "got": got[k:k + 4], "first_diff_index": k})
    od = option_diff(got, src)
    if od != sorted([EXPECT_OPTION, *A_TYPE_OPTIONS]):
        diffs.append({"key": "option_diff", "want": sorted([EXPECT_OPTION, *A_TYPE_OPTIONS]), "got": od})
    return diffs


# =============================================================================================== rows
def source_rows(sb: ModuleType | None = None) -> list[dict[str, Any]]:
    """Deep copies of the 436.8 ``V5-RESUME-K1-C5`` rows of this checkout (``s9_batch.batches``)."""
    sb = sb or _import("s9_batch")
    return copy.deepcopy(sb.batches()[SOURCE_BATCH])


def _imua_record(src: dict[str, Any], batch: str, kind: str, tag: str) -> dict[str, Any]:
    return {"rules": SOURCE, "batch": batch, "row_kind": kind, "source_batch": SOURCE_BATCH, "source_case": src["case"],
            "source_tag": src.get("controller"), "tag": tag, "source_argv_sha256": argv_sha256(src["argv"]),
            "a_type_args": list(A_TYPE_ARGS) if kind == "c5" else [],
            "imu_sensor_block": "chrono_c2" if kind == "c5" else None}


def _with_batch(src: dict[str, Any], batch: str, kind: str, argv: list[str], tag: str, note: str) -> dict[str, Any]:
    row = copy.deepcopy(src)
    row["argv"] = list(argv)
    row["controller"] = tag
    row["group"] = row["rep_bundle"] = batch
    row["note"] = note
    rec = dict(row.get("r4368") or {})
    rec["tag"] = tag
    rec["imua"] = _imua_record(src, batch, kind, tag)
    row["r4368"] = rec  # s9_batch copies this key into batch.json (ENTRY_META_KEYS); 436.8 fields kept, tag A-type
    return row


def c5_rows(src: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """``V5-IMUA-C5``: every 436.8 C-5 row in its order, argv by :func:`a_type_argv` (rules 2.1)."""
    rows = []
    for r in src:
        tag_a = a_type_tag(r.get("controller"))
        argv = a_type_argv(r["argv"], tag_a)
        rows.append(_with_batch(r, B_C5, "c5", argv, tag_a,
                                f"{B_C5}: 436.8 {SOURCE_BATCH} {r['case']} ({engine_of(r)}, {r.get('v5_setting')}) "
                                f"+ {' '.join(A_TYPE_ARGS)}, tag {tag_a} (rules draft r12 2.1)"))
    n_l2b = sum(1 for r in rows if engine_of(r) == "L2b_NSC")
    if len(rows) != C5_EXPECTED or n_l2b != L2B_EXPECTED:
        raise RuntimeError(f"{B_C5}: {len(rows)} rows ({C5_EXPECTED} expected), L2b {n_l2b} ({L2B_EXPECTED} expected)")
    return rows


def _duration(row: dict[str, Any]) -> float:
    v = _value(script_tail(row["argv"]), "--duration")
    return float(v) if v is not None else float("inf")


IC_RULE = {"L2b_NSC": "smallest est_s (436.8 rules 12.2: the stored stage 3 wall on P), then case name",
           "SCM": "smallest --duration, then smallest est_s, then case name"}
"""ASSUMPTION of this tool (rules 2 'shortest' has no further definition): the order keys of the I-C pick."""


def ic_pick(src: list[dict[str, Any]]) -> dict[str, str]:
    """Rules 2 I-C: the shortest L2b row and the shortest SCM row of the 436.8 C-5 rows (:data:`IC_RULE`)."""
    l2b = [r for r in src if engine_of(r) == "L2b_NSC"]
    scm = [r for r in src if engine_of(r) == "SCM"]
    if not l2b or not scm:
        raise RuntimeError(f"{B_IC}: no L2b or no SCM row among the 436.8 C-5 rows")
    a = min(l2b, key=lambda r: (float(r["est_s"]), r["case"]))
    b = min(scm, key=lambda r: (_duration(r), float(r["est_s"]), r["case"]))
    return {"L2b_NSC": a["case"], "SCM": b["case"]}


def ic_rows(src: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """``V5-IMUA-IC``: the two rows of :func:`ic_pick`, argv of the 436.8 row as it is (current IMU)."""
    pick = ic_pick(src)
    by = {r["case"]: r for r in src}
    rows = []
    for eng in ("L2b_NSC", "SCM"):
        r = by[pick[eng]]
        rows.append(_with_batch(r, B_IC, "identity", r["argv"], r["controller"],
                                f"{B_IC}: I-C identity row = 436.8 {SOURCE_BATCH} {r['case']} ({eng}), argv as it is, "
                                f"current IMU (pick: {IC_RULE[eng]})"))
    return rows


def batches(sb: ModuleType | None = None) -> dict[str, list[dict[str, Any]]]:
    src = source_rows(sb)
    return {B_C5: c5_rows(src), B_IC: ic_rows(src)}


# =============================================================================================== checks
def row_checks(rows: dict[str, list[dict[str, Any]]], src: list[dict[str, Any]],
               threads_fixed: int | None = None) -> dict[str, Any]:
    """Rules 3 C-1r completion check without Chrono: 35 rows = the 436.8 C-5 rows (case keys, order, engines),
    per-row argv = the 2.1 change only, tags, run identity (threads, start env, pool, workers), I-C argv unchanged."""
    errors: list[dict[str, Any]] = []
    by_src = {r["case"]: r for r in src}
    c5, ic = rows[B_C5], rows[B_IC]
    names, src_names = [r["case"] for r in c5], [r["case"] for r in src]
    counts = {"rows": len(c5), "source_rows": len(src),
              "engines": {e: sum(1 for r in c5 if engine_of(r) == e) for e in ("L2b_NSC", "SCM", "L1R")},
              "ic_rows": len(ic)}
    if len(c5) != C5_EXPECTED or len(src) != C5_EXPECTED:
        errors.append({"check": "count", "want": C5_EXPECTED, "got": [len(c5), len(src)]})
    if counts["engines"] != {"L2b_NSC": L2B_EXPECTED, "SCM": SCM_EXPECTED, "L1R": 0}:
        errors.append({"check": "engines", "want": {"L2b_NSC": L2B_EXPECTED, "SCM": SCM_EXPECTED},
                       "got": counts["engines"]})
    if names != src_names:
        errors.append({"check": "case_keys_and_order", "only_a": sorted(set(names) - set(src_names)),
                       "only_436_8": sorted(set(src_names) - set(names)), "same_set": set(names) == set(src_names)})
    if len(set(names)) != len(names):
        errors.append({"check": "duplicate_cases", "got": sorted({n for n in names if names.count(n) > 1})})
    threads_fixed = SCM_THREADS if threads_fixed is None else threads_fixed
    per_row = []
    for r in c5 + ic:
        kind = r["r4368"]["imua"]["row_kind"]
        s = by_src.get(r["case"])
        d: list[dict[str, Any]] = []
        if s is None:
            per_row.append({"case": r["case"], "batch": r["group"], "status": "differs",
                            "diffs": [{"key": "source_row", "got": None}]})
            errors.append({"check": "source_row", "case": r["case"]})
            continue
        tail = script_tail(r["argv"])
        if kind == "c5":
            d += argv_transform_check(s["argv"], r["argv"])
            want_tag = A_TAG_OF.get(s.get("controller"))
            if r["controller"] != want_tag or _value(tail, EXPECT_OPTION) != want_tag:
                d.append({"key": "tag", "want": want_tag, "got": [r["controller"], _value(tail, EXPECT_OPTION)]})
        else:
            if [str(t) for t in r["argv"]] != [str(t) for t in s["argv"]]:
                d.append({"key": "argv", "want": "436.8 argv as it is", "got": option_diff(r["argv"], s["argv"])})
            if r["controller"] != s.get("controller") or any(o in tail for o in A_TYPE_OPTIONS):
                d.append({"key": "tag", "want": s.get("controller"), "got": r["controller"]})
        if [Path(str(t)).name for t in r["argv"][:len(r["argv"]) - len(tail)]] != \
                [Path(str(t)).name for t in s["argv"][:len(s["argv"]) - len(script_tail(s["argv"]))]]:
            d.append({"key": "runner_head", "want": "436.8 head", "got": runner_name(r["argv"])})
        for tok in FORBIDDEN_TOKENS:
            if tok in tail:
                d.append({"key": tok, "want": "absent", "got": "present"})
        env = {**(r.get("start_env") or {}), **(r.get("run_env") or {})}
        for key in FORBIDDEN_ENV:
            if key in env:
                d.append({"key": f"env:{key}", "want": "absent", "got": env[key]})
        if r.get("planned_pool") != "pcore":
            d.append({"key": "planned_pool", "want": "pcore", "got": r.get("planned_pool")})
        eng = engine_of(r)
        if eng == "SCM":
            if _value(tail, "--threads") != str(threads_fixed):
                d.append({"key": "--threads", "want": str(threads_fixed), "got": _value(tail, "--threads")})
            if r.get("start_env") != START_ENV_SCM:
                d.append({"key": "start_env", "want": START_ENV_SCM, "got": r.get("start_env")})
            if runner_name(r["argv"]) != "run_S9.py" or not tail or tail[0] != "level":
                d.append({"key": "runner", "want": "run_S9.py level", "got": [runner_name(r["argv"]), tail[:1]]})
        elif eng == "L2b_NSC":
            if _value(tail, "--workers") != L2B_WORKERS:
                d.append({"key": "--workers", "want": L2B_WORKERS, "got": _value(tail, "--workers")})
            if runner_name(r["argv"]) != "run_S8C.py" or not tail or tail[0] != "run":
                d.append({"key": "runner", "want": "run_S8C.py run", "got": [runner_name(r["argv"]), tail[:1]]})
            if r.get("s8c_case_id") != _value(tail, "--only"):
                d.append({"key": "s8c_case_id", "want": _value(tail, "--only"), "got": r.get("s8c_case_id")})
        else:
            d.append({"key": "engine", "want": "L2b_NSC | SCM", "got": eng})
        if r.get("est_s") != s.get("est_s"):
            d.append({"key": "est_s", "want": s.get("est_s"), "got": r.get("est_s")})
        per_row.append({"case": r["case"], "batch": r["group"], "engine": eng, "kind": kind,
                        "status": "differs" if d else "ok", "diffs": d,
                        "argv_sha256": argv_sha256(r["argv"]), "source_argv_sha256": argv_sha256(s["argv"]),
                        "option_diff_vs_436_8": option_diff(r["argv"], s["argv"])})
        if d:
            errors.append({"check": "row", "case": r["case"], "batch": r["group"]})
    pick = ic_pick(src)
    if [r["case"] for r in ic] != [pick["L2b_NSC"], pick["SCM"]] or len(ic) != IC_EXPECTED:
        errors.append({"check": "ic_rows", "want": pick, "got": [r["case"] for r in ic]})
    return {"counts": counts, "rows": per_row, "ic_pick": pick, "ic_rule": IC_RULE, "errors": errors}


def _run_s9_level_build(r: dict[str, Any], r9: ModuleType, k1c: ModuleType, imua: ModuleType) -> dict[str, Any]:
    """SCM row: the run_S9 ``level`` config without Chrono (``las_k1_chrono_rows.run_level_config`` = run_level steps
    up to the v5 controller options), then for an A-type row the C-1 steps of ``run_level``
    (``imua_chrono.controller_config`` last, ``controller_tag``, ``check_tag``) and ``controller_expectation``."""
    from outrigger_sim.hydraulics.v5_options import controller_tag  # noqa: PLC0415

    tail = script_tail(r["argv"])
    out: dict[str, Any] = {"case": r["case"], "engine": "SCM"}
    try:
        a = r9.build_parser().parse_args(tail)
    except SystemExit as e:
        return {**out, "ok": False, "error": f"argparse SystemExit({e.code})"}
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            setting = r9.level_imu_setting(a)
        config = k1c.run_level_config(r9, a)
        params, _, _ = r9.load_inputs(a)
        v5 = r9.v5_hydraulic_options(a, params)
        if setting is not None:
            config = imua.controller_config(setting, config)
        tag = controller_tag(v5, config)
        if setting is not None:
            imua.check_tag(r["case"], tag, a.expect_controller)
        chk = r9.controller_expectation(config, a.expect_controller)
    except SystemExit as e:
        return {**out, "ok": False, "error": f"SystemExit({e.code}) {err.getvalue().strip()[-300:]}"}
    out.update(ok=bool(chk["ok"]) and tag == a.expect_controller, built_tag=tag, expect_controller=a.expect_controller,
               controller_expectation_ok=bool(chk["ok"]), imu_setting=None if setting is None else
               {"model": setting.model, "gains": setting.gains}, threads=a.threads, imu_grade=a.imu_grade,
               failed_expectations=[c for c in chk["checks"] if not c["ok"]])
    return out


_HYD_PARSER: argparse.ArgumentParser | None = None


def _l2b_option_parser(imua: ModuleType) -> argparse.ArgumentParser:
    """The run_S8C option groups the L2b row build reads (``main``: flow limit, v5 hydraulic options without the valve
    lag, ``--expect-controller``, ``--set`` / ``--only``, C-1 ``--imu-model`` / ``--imu-gains``); the rest is left to
    the full run_S8C parser (:func:`_run_s8c_dry`)."""
    global _HYD_PARSER
    if _HYD_PARSER is None:
        from outrigger_sim.hydraulics.flow_limit_run import add_flow_limit_arguments
        from outrigger_sim.hydraulics.v5_options import add_hydraulic_arguments

        ap = argparse.ArgumentParser(add_help=False)
        ap.add_argument("action")
        ap.add_argument("--set", dest="case_set", default="p1")
        ap.add_argument("--only", nargs="*")
        ap.add_argument("--expect-controller", dest="expect_controller", default=None)
        add_flow_limit_arguments(ap)
        add_hydraulic_arguments(ap, with_valve_tau=False)
        imua.add_arguments(ap)
        _HYD_PARSER = ap
    return _HYD_PARSER


def _run_s8c_dry(s8: ModuleType, tail: list[str]) -> dict[str, Any]:
    """The full run_S8C parser and its pre-run refusals on the row (``main(tail + ['--dry-run'])``: prints the set
    plan, starts nothing; the crawler env key it sets is restored)."""
    key = getattr(s8, "CRAWLER_ENV", None)
    before = os.environ.get(key) if key else None
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            s8.main(list(tail) + ["--dry-run"])
        res = {"ok": True}
    except SystemExit as e:
        res = {"ok": False, "error": f"SystemExit({e.code}) {buf.getvalue().strip()[-300:]}"}
    finally:
        if key:
            if before is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = before
    return res


def _run_s8c_build(r: dict[str, Any], s8: ModuleType, s6: ModuleType, imua: ModuleType) -> dict[str, Any]:
    """L2b row: the controller of ``job_l2b_s8`` without Chrono (``l2b_params`` = YAML params only,
    ``_controller(case, params_ctrl, params, hydraulics=<v5 options>, imu_a=<setting>)``), the lock window check of
    the v5 options, ``run_controller_record`` / ``check_run_controller`` and, for an A-type row,
    ``check_imu_grade`` and ``check_tag`` (the C-1 refusals before the closed loop)."""
    from outrigger_sim.hydraulics.v5_options import (  # noqa: PLC0415
        HydraulicOptions,
        check_lock_window_meta,
        hydraulic_options_from_args,
    )

    tail = script_tail(r["argv"])
    out: dict[str, Any] = {"case": r["case"], "engine": "L2b_NSC", "run_s8c_dry_run": _run_s8c_dry(s8, tail)}
    try:
        ns, _unknown = _l2b_option_parser(imua).parse_known_args(tail)
    except SystemExit as e:
        return {**out, "ok": False, "error": f"argparse SystemExit({e.code})"}
    try:
        setting = imua.setting_of_args(_Usage, ns, ns.expect_controller)
        cid = (ns.only or [None])[0]
        case = s8.case_table().get(cid) or next((c for c in s8.case_set(ns.case_set) if c.case_id == cid), None)
        if case is None:
            return {**out, "ok": False, "error": f"case {cid} not in run_S8C cases"}
        if setting is not None:
            imua.check_imu_grade(case.case_id, case.base.scenario.grade)
        v5 = hydraulic_options_from_args(ns).without_flow()
        hyd = HydraulicOptions.from_dict(v5.to_dict()) if v5.is_any_on else None
        params, params_ctrl, _ = s8.l2b_params(case)
        _c2, config, _, _ = s8._controller(case, params_ctrl, params, hydraulics=hyd, imu_a=setting)
        if hyd is not None:
            check_lock_window_meta(config.two_pressure.to_meta(), hyd, params.actuator.max_speed_m_s,
                                   case.base.tau_v_s)
        rec = s6.run_controller_record(config, hyd, ns.expect_controller)
        s6.check_run_controller(case.case_id, rec)
        if setting is not None:
            imua.check_tag(case.case_id, rec["controller_tag"], ns.expect_controller)
    except SystemExit as e:
        return {**out, "ok": False, "error": f"SystemExit({e.code})"}
    out.update(ok=bool(out["run_s8c_dry_run"]["ok"]) and rec["controller_tag"] == ns.expect_controller,
               built_tag=rec["controller_tag"], expect_controller=ns.expect_controller,
               imu_setting=None if setting is None else {"model": setting.model, "gains": setting.gains},
               imu_grade=case.base.scenario.grade, level=case.scenario.level, engine_case=case.engine,
               params_note="l2b_params(case): YAML plant / controller params, no Chrono model")
    return out


class _Usage:
    @staticmethod
    def error(msg: str) -> None:
        raise SystemExit(f"usage: {msg}")


def build_checks(rows: dict[str, list[dict[str, Any]]], src: list[dict[str, Any]],
                 with_source: bool = True) -> dict[str, Any]:
    """Controller build of every row without Chrono (:func:`_run_s9_level_build` / :func:`_run_s8c_build`); with
    ``with_source`` also every 436.8 source row (control: the same build gives the 436.8 tag)."""
    _src_path()
    r9, k1c, imua = _import("run_S9"), _import("las_k1_chrono_rows"), _import("imua_chrono")
    s8, s6 = _import("run_S8C"), _import("run_S6C")

    def one(r: dict[str, Any]) -> dict[str, Any]:
        return _run_s9_level_build(r, r9, k1c, imua) if engine_of(r) == "SCM" else _run_s8c_build(r, s8, s6, imua)

    res = {b: [one(r) for r in rows[b]] for b in BATCHES}
    if with_source:
        res[SOURCE_BATCH] = [one(r) for r in src]
    res["threads_fixed"] = int(r9.SCM_THREADS_FIXED)
    res["errors"] = [{"batch": b, "case": x["case"], "error": x.get("error") or x.get("failed_expectations")
                      or x.get("run_s8c_dry_run")} for b in (*BATCHES, SOURCE_BATCH) if b in res
                     for x in res[b] if not x["ok"]]
    return res


# =============================================================================================== records
def output_rule(row: dict[str, Any]) -> dict[str, str]:
    """Rules 2.1 output names of one row (G-c)."""
    b = row["group"]
    folder = f"07_results/S9/batch_{b}_<stamp>"
    if engine_of(row) == "SCM":
        return {"batch_folder": folder, "case_folder": f"{folder}/{row['case']}",
                "launch_tail": f"--case {row['case']} --out-root <batch folder>",
                "imua_record": f"{folder}/{row['case']}/imua_attitude.npz" if b == B_C5 else "none (current IMU)"}
    tag, only = _value(script_tail(row["argv"]), "--tag"), _value(script_tail(row["argv"]), "--only")
    return {"batch_folder": folder, "case_log": f"{folder}/{row['case']}.log",
            "case_folder": f"07_results/S8/{tag}_<stamp>/{only} (stamp: last 'batch wall ... -> <dir>' line of the "
                           "case log = batch.json cases[].s8c_check.batch_dir)",
            "launch_tail": "(argv as it is; run_S8C writes its own folder)",
            "imua_record": f"07_results/S8/{tag}_<stamp>/{only}/imua_attitude.npz" if b == B_C5 else
            "none (current IMU)"}


def manifest_doc(rows: dict[str, list[dict[str, Any]]], src: list[dict[str, Any]]) -> dict[str, Any]:
    by_src = {r["case"]: r for r in src}
    doc: dict[str, Any] = {"rules": SOURCE, "source_batch": SOURCE_BATCH, "source_list_sha256": list_sha256(src),
                           "source_n": len(src), "a_type_args": list(A_TYPE_ARGS), "a_tag_of": A_TAG_OF,
                           "ic_rule": IC_RULE, "batches": {}}
    for b in BATCHES:
        out = []
        for r in rows[b]:
            s = by_src[r["case"]]
            tail = script_tail(r["argv"])
            out.append({"case": r["case"], "engine": engine_of(r), "v5_setting": r.get("v5_setting"),
                        "controller": r["controller"], "source_controller": s.get("controller"),
                        "criteria_id": r.get("criteria_id"), "planned_pool": r.get("planned_pool"),
                        "start_env": r.get("start_env"), "threads": _value(tail, "--threads"),
                        "workers": _value(tail, "--workers"), "est_s": r.get("est_s"),
                        "argv_sha256": argv_sha256(r["argv"]), "source_argv_sha256": argv_sha256(s["argv"]),
                        "option_diff_vs_436_8": option_diff(r["argv"], s["argv"]),
                        "argv_tail": tail, "runner": runner_name(r["argv"]), "output": output_rule(r)})
        doc["batches"][b] = {"n": len(out), "rows": out, "list_sha256": list_sha256(rows[b]),
                             "est_sum_s": sum(float(x["est_s"]) for x in out),
                             "engines": {e: sum(1 for x in out if x["engine"] == e) for e in ("L2b_NSC", "SCM")}}
    doc["run_identity"] = {"SCM": {"--threads": SCM_THREADS, "start_env": START_ENV_SCM,
                                   "hull_hook": "fast (OUTRIGGER_HULL_HOOK unset)", "planned_pool": "pcore"},
                           "L2b_NSC": {"--workers": L2B_WORKERS, "planned_pool": "pcore"},
                           "forbidden_env": list(FORBIDDEN_ENV)}
    doc["hull_dll"] = {"path": HULL_DLL_REL, "sha256": HULL_DLL_SHA256,
                       "step": "hull-dll --apply (copy from the main checkout; rules 2.1, 3 H-D)"}
    doc["commands"] = commands()
    return doc


def commands() -> dict[str, str]:
    """The main-session commands (PowerShell, from the RA worktree root; nothing here runs them)."""
    py = r"C:\ProgramData\miniforge3\envs\Chrono-dev\python.exe"
    me = "04_scripts/02_chrono/v5paper_imua_chrono_rows.py"
    return {"hull_dll_dry": f"& {py} -I -B -X utf8 {me} hull-dll --out <record.json>",
            "hull_dll_apply": f"& {py} -I -B -X utf8 {me} hull-dll --apply --out <record.json>",
            "check_inputs_c5": f"& {py} -I -B -X utf8 {me} check-inputs {B_C5}",
            "check_inputs_ic": f"& {py} -I -B -X utf8 {me} check-inputs {B_IC}",
            "preflight_c5": f"& {py} -I -B -X utf8 {me} preflight {B_C5} --out <p.json>",
            "run_c5": f"& {py} -I -B -X utf8 -u {me} run {B_C5} --parallel <P slots> [--schedule <plan.json>]",
            "run_ic": f"& {py} -I -B -X utf8 -u {me} run {B_IC} --parallel 2"}


# =============================================================================================== hull DLL
def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", stdin=subprocess.DEVNULL, check=False)


def main_checkout(root: Path = ROOT) -> Path | None:
    """The main checkout of ``root`` (parent of ``git rev-parse --git-common-dir``); None when git cannot tell."""
    p = _git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if p.returncode != 0 or not p.stdout.strip():
        return None
    return Path(p.stdout.strip()).parent


def _is_link(path: Path) -> bool:
    try:
        return path.is_symlink() or bool(getattr(os.stat(path, follow_symlinks=False), "st_file_attributes", 0)
                                         & 0x400)  # FILE_ATTRIBUTE_REPARSE_POINT
    except OSError:
        return False


def git_status_lines(root: Path) -> list[str] | None:
    p = _git(root, "status", "--porcelain")
    return None if p.returncode != 0 else [ln for ln in p.stdout.splitlines() if ln.strip()]


def hull_dll_step(root: Path = ROOT, source_root: Path | None = None, apply: bool = False) -> dict[str, Any]:
    """Rules 2.1 / 3 H-D: copy ``<main checkout>/<HULL_DLL_REL>`` to ``<root>/<HULL_DLL_REL>`` (dry run unless
    ``apply``). Checks: source SHA-256 = :data:`HULL_DLL_SHA256` (= ``hull_hook.VALIDATED_DLL_SHA256``), no link or
    junction on either side, the target path git-ignored, an existing target equal (else refused, never
    overwritten), the copy's SHA-256, ``git status --porcelain`` empty before and after."""
    src_root = Path(source_root) if source_root is not None else main_checkout(root)
    target = Path(root) / HULL_DLL_REL
    rec: dict[str, Any] = {"rules": SOURCE, "apply": bool(apply), "target": target.as_posix(),
                           "want_sha256": HULL_DLL_SHA256, "errors": []}
    errs: list[str] = rec["errors"]
    _src_path()
    try:
        from outrigger_sim.chrono import hull_hook  # noqa: PLC0415

        rec["validated_sha256"] = hull_hook.VALIDATED_DLL_SHA256
        if hull_hook.VALIDATED_DLL_SHA256 != HULL_DLL_SHA256:
            errs.append("hull_hook.VALIDATED_DLL_SHA256 != the rules value")
        if Path(hull_hook.DLL_PATH).resolve() != target.resolve():
            errs.append(f"hull_hook.DLL_PATH {hull_hook.DLL_PATH} is not {target}")
    except ImportError as e:  # pragma: no cover - the module is stdlib-only
        errs.append(f"hull_hook import: {e}")
    if src_root is None:
        errs.append("main checkout unknown (git rev-parse --git-common-dir)")
        return rec
    source = src_root / HULL_DLL_REL
    rec["source"] = source.as_posix()
    same = source.resolve() == target.resolve()
    rec["same_checkout"] = same
    if not source.is_file():
        errs.append(f"source missing: {source}")
        return rec
    if _is_link(source) or _is_link(target):
        errs.append("a link / junction on the source or target path")
        return rec
    rec["source_sha256"] = _sha256(source)
    if rec["source_sha256"] != HULL_DLL_SHA256:
        errs.append(f"source SHA-256 {rec['source_sha256'][:12]} != {HULL_DLL_SHA256[:12]}")
    ign = _git(root, "check-ignore", "-q", "--", HULL_DLL_REL)
    rec["target_git_ignored"] = ign.returncode == 0
    if ign.returncode != 0:
        errs.append(f"target not git-ignored (git check-ignore rc {ign.returncode})")
    rec["status_before"] = git_status_lines(root)
    if rec["status_before"]:
        errs.append(f"git status --porcelain not empty before ({len(rec['status_before'])} lines)")
    if target.exists():
        rec["target_sha256_before"] = _sha256(target)
        rec["action"] = "present" if rec["target_sha256_before"] == HULL_DLL_SHA256 else "refused"
        if rec["action"] == "refused":
            errs.append(f"target exists with SHA-256 {rec['target_sha256_before'][:12]}: not overwritten")
    else:
        rec["target_sha256_before"] = None
        rec["action"] = "copy" if apply else "would_copy"
    if apply and rec["action"] == "copy" and not errs:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)  # plain bytes, no link
        rec["copied"] = True
    if target.is_file():
        rec["target_sha256"] = _sha256(target)
        if rec["target_sha256"] != HULL_DLL_SHA256:
            errs.append(f"target SHA-256 {rec['target_sha256'][:12]} != {HULL_DLL_SHA256[:12]}")
    rec["status_after"] = git_status_lines(root)
    if rec["status_after"]:
        errs.append(f"git status --porcelain not empty after ({len(rec['status_after'])} lines)")
    rec["ok"] = not errs
    return rec


# =============================================================================================== preflight / run
def env_forbidden(environ: dict[str, str] | None = None) -> list[str]:
    environ = os.environ if environ is None else environ
    return [k for k in FORBIDDEN_ENV if (environ.get(k) or "").strip()]


def preflight(batch: str, rows: dict[str, list[dict[str, Any]]], src: list[dict[str, Any]], sb: ModuleType,
              root: Path = ROOT, with_build: bool = True) -> dict[str, Any]:
    """Rules 2.1 / 6 before a launch: row checks, controller build of the batch rows, no forbidden env, the DLL of
    this checkout (SCM rows), ``s9_batch.untracked_input_check`` (L1-R snapshots, hull DLL), clean worktree."""
    errs: list[str] = []
    rc = row_checks(rows, src, getattr(_import("run_S9"), "SCM_THREADS_FIXED", SCM_THREADS))
    mine = [x for x in rc["errors"] if x.get("batch") in (None, batch) or x["check"] != "row"]
    if mine:
        errs.append(f"row checks: {len(mine)} error(s)")
    build = None
    if with_build:
        b = build_checks({k: (v if k == batch else []) for k, v in rows.items()}, src, with_source=False)
        build = {"rows": b[batch], "errors": b["errors"]}
        if b["errors"]:
            errs.append(f"controller build: {len(b['errors'])} error(s)")
    bad_env = env_forbidden()
    if bad_env:
        errs.append(f"forbidden env set: {bad_env}")
    has_scm = any(engine_of(r) == "SCM" for r in rows[batch])
    dll = Path(root) / HULL_DLL_REL
    dll_rec = {"path": dll.as_posix(), "present": dll.is_file(), "sha256": _sha256(dll) if dll.is_file() else None,
               "needed": has_scm}
    if has_scm and dll_rec["sha256"] != HULL_DLL_SHA256:
        errs.append(f"hull DLL {dll_rec['sha256'] and dll_rec['sha256'][:12]} != {HULL_DLL_SHA256[:12]} at {dll}")
    inputs = sb.untracked_input_check(rows[batch])
    if not inputs["ok"]:
        errs.append(f"untracked inputs missing: {len(inputs['missing'])}")
    status = git_status_lines(root)
    if status is None or status:
        errs.append(f"git status --porcelain: {'unknown' if status is None else f'{len(status)} line(s)'}")
    head = _git(root, "rev-parse", "HEAD").stdout.strip()
    return {"rules": SOURCE, "batch": batch, "root": Path(root).as_posix(), "head": head, "status_porcelain": status,
            "row_check_errors": mine, "build": build, "env_forbidden_set": bad_env, "hull_dll": dll_rec,
            "untracked_inputs": inputs, "n_rows": len(rows[batch]), "list_sha256": list_sha256(rows[batch]),
            "errors": errs, "ok": not errs}


def run(batch: str, rows: dict[str, list[dict[str, Any]]], src: list[dict[str, Any]], sb: ModuleType,
        **run_kw: Any) -> Path:
    """``s9_batch run`` on the rows of ``batch`` after a passing :func:`preflight`; the batch table of ``s9_batch`` gets
    the two A-type batches for this call only."""
    pre = preflight(batch, rows, src, sb)
    if not pre["ok"]:
        print(json.dumps(pre["errors"], indent=1), file=sys.stderr)
        raise SystemExit(1)
    original = sb.batches

    def with_imua(*a: Any, **k: Any) -> dict[str, list[dict]]:
        return {**original(*a, **k), **{b: rows[b] for b in BATCHES}}

    sb.batches = with_imua
    try:
        folder = Path(sb.run_batch(batch, **run_kw))
    finally:
        sb.batches = original
    (folder / "imua_preflight.json").write_text(json.dumps(pre, indent=1, default=str) + "\n", "utf-8")
    (folder / "imua_rows.json").write_text(json.dumps(manifest_doc(rows, src)["batches"][batch], indent=1,
                                                      default=str) + "\n", "utf-8")
    sb.raise_if_failed(batch, folder)
    return folder


# =============================================================================================== CLI
def _write(path: str | None, doc: Any) -> None:
    if path:
        Path(path).write_text(json.dumps(doc, indent=1, default=str) + "\n", "utf-8")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="action", required=True)
    m = sub.add_parser("manifest", help="rows, argv sha, output names, commands (no simulation)")
    m.add_argument("--out", required=True)
    c = sub.add_parser("check", help="C-1r completion checks + controller build without Chrono")
    c.add_argument("--out")
    c.add_argument("--no-build", action="store_true", help="row checks only")
    h = sub.add_parser("hull-dll", help="copy the hull hook DLL from the main checkout (dry run without --apply)")
    h.add_argument("--source", default=None, help="main checkout root (default: git --git-common-dir parent)")
    h.add_argument("--apply", action="store_true")
    h.add_argument("--out")
    ci = sub.add_parser("check-inputs", help="s9_batch check-inputs on these rows")
    ci.add_argument("batch", choices=BATCHES)
    p = sub.add_parser("preflight", help="the checks run does before any launch")
    p.add_argument("batch", choices=BATCHES)
    p.add_argument("--out")
    r = sub.add_parser("run", help="s9_batch run on these rows (after preflight)")
    r.add_argument("batch", choices=BATCHES)
    r.add_argument("--parallel", "--parallel-p", dest="parallel", type=int, default=2)
    r.add_argument("--parallel-e", type=int, default=0)
    r.add_argument("--e-cases", nargs="*", default=None)
    r.add_argument("--order", choices=("given", "lpt"), default="given")
    r.add_argument("--order-cases", nargs="*", default=None)
    r.add_argument("--schedule", default=None)
    r.add_argument("--only", nargs="*")
    r.add_argument("--resume", default=None)
    r.add_argument("--p-mask", default=None)
    r.add_argument("--e-mask", default=None)
    return ap


def main(argv: list[str]) -> int:
    a = build_parser().parse_args(argv)
    if a.action == "hull-dll":
        rec = hull_dll_step(ROOT, Path(a.source) if a.source else None, apply=a.apply)
        _write(a.out, rec)
        print(json.dumps({k: rec.get(k) for k in ("action", "source", "target", "source_sha256", "target_sha256",
                                                   "target_git_ignored", "ok", "errors")}, indent=1))
        print(f"errors {len(rec['errors'])}")
        return 0 if rec["ok"] else 1
    sb = _import("s9_batch")
    src = source_rows(sb)
    rows = {B_C5: c5_rows(src), B_IC: ic_rows(src)}
    if a.action == "manifest":
        doc = manifest_doc(rows, src)
        _write(a.out, doc)
        for b, v in doc["batches"].items():
            print(f"{b} rows {v['n']} engines {v['engines']} list_sha256 {v['list_sha256']}")
        print(f"source {SOURCE_BATCH} rows {doc['source_n']} list_sha256 {doc['source_list_sha256']}")
        print("errors 0")
        return 0
    if a.action == "check":
        rc = row_checks(rows, src, getattr(_import("run_S9"), "SCM_THREADS_FIXED", SCM_THREADS))
        doc: dict[str, Any] = {"rules": SOURCE, "row_checks": rc}
        n = len(rc["errors"])
        if not a.no_build:
            doc["build_checks"] = build_checks(rows, src)
            n += len(doc["build_checks"]["errors"])
        doc["env_forbidden_set"] = env_forbidden()
        n += len(doc["env_forbidden_set"])
        doc["n_errors"] = n
        _write(a.out, doc)
        print(json.dumps({"counts": rc["counts"], "ic_pick": rc["ic_pick"],
                          "rows_differ": [x["case"] for x in rc["rows"] if x["status"] != "ok"],
                          "build_errors": (doc.get("build_checks") or {}).get("errors"),
                          "env_forbidden_set": doc["env_forbidden_set"]}, indent=1, default=str))
        print(f"errors {n}")
        return 0 if n == 0 else 1
    if a.action == "check-inputs":
        chk = sb.untracked_input_check(rows[a.batch])
        for line in sb.input_check_lines(a.batch, chk):
            print(line)
        print(f"ok ({chk['checked']} git-ignored input(s) present over {len(rows[a.batch])} rows)" if chk["ok"]
              else "MISSING")
        print(f"errors {len(chk['missing'])}")
        return 0 if chk["ok"] else 1
    if a.action == "preflight":
        pre = preflight(a.batch, rows, src, sb)
        _write(a.out, pre)
        print(json.dumps({k: pre[k] for k in ("batch", "head", "n_rows", "list_sha256", "ok", "errors")}, indent=1))
        print(f"errors {len(pre['errors'])}")
        return 0 if pre["ok"] else 1
    kw = dict(only=a.only or None, resume=a.resume, p_mask=a.p_mask, e_mask=a.e_mask,
              **sb.schedule_args(a, argv))
    folder = run(a.batch, rows, src, sb, **kw)
    print(folder)
    print("errors 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
