"""rev4 R4-A2 option c (user decision Q-R4-1 = C): path 2 runs the sealed-rule tool
`chrono_t45_replay` itself for C-5 T4-0 / T4 / T5, under the four conditions of R4-A2:

1. tool files have 0 commits in `git log f46b5ab..HEAD -- <file>` (checked at run time);
2. the rev7 4 (line 95) tool regression on the 18 stored stage-3 rows reproduces the rev7 5 counts
   in the same commit;
3. output goes to the path 2 folder; path 1 output is never read;
4. grades are applied by path 2 (p2_kinds.items_c5), not taken from the tool's summary.

v5 paper A-type rules draft r14 (P2A, path 2): with ``--t45-provenance <file> --t45-provenance-sha256 <sha>``
condition 1 is replaced by [정의 A-9] (a) HEAD blob ids of the two tool files = ``t45_blobs`` of the file, (b) the
``f46b5ab..HEAD`` commit list of the two files = ``t45_commits``, (c) condition 2 (the 18-row regression) at the same
HEAD as before; the A-9 limitation sentence is written in ``tool_gate.limitation``. Without the file: condition 1 as
written. ``--imua-expected <file> --imua-expected-sha256 <sha>``: [정의 A-7] folder check (A-type tag and a block
equal to ``chrono_c2`` by the [정의 A-2] JSON value equality); ``chrono_c2`` null = input error (exit 2).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

BASE_COMMIT = "f46b5ab"   # rev4 R4-A2 condition 1 (436.8 rules sealing commit)
TOOL = "04_scripts/04_hydraulic/coupled/chrono_t45_replay.py"
GATED_FILES = (TOOL, "03_src/outrigger_sim/control/contact_replay.py")   # rev4 R4-0 list
RECORDED_FILES = ("04_scripts/04_hydraulic/coupled/j_p3_inputs.py",)    # imported, recorded only
# rev7 4 (line 95 "3단계 저장 기록 18행") / 5 ("18행(VB 12 + LS 6)"), v5 rev6 3 rows 1-18: the stored
# stage-3 L2b rows, pinned by exact runner folder name (stamp included). Source of the names: the row logs
# of the stored stage-3 batch `07_results/S9/batch_V5-STAGE3_20261107_184341/<case>.log` (runner line
# `-> <folder>`, checked 2026-11-14). The 436.8 C-5 rows reuse the same tag prefixes
# (`v5s3_VB_..._<new stamp>`), so a prefix search is not a row identity (path 2 defect fixed 2026-11-14,
# user decision 19).
REG_BATCH = "07_results/S9/batch_V5-STAGE3_20261107_184341"
REG_ROWS = (
    "v5s3_VB_K0V_top_fup3.5_Fs0_20261107_205714", "v5s3_VB_K0_top_fup3.2_Fs0_20261107_212720",
    "v5s3_VB_K0V_top_roll5.5_Fs0_20261107_212243", "v5s3_VB_K0_top_fdown3.2_Fs0_20261107_202521",
    "v5s3_VB_K0V_top_fdown3.5_Fs0_20261107_200743", "v5s3_VB_E_G4_Fs8_20261107_214226",
    "v5s3_VB_K0_top_rpBop_Fs0_20261107_213744", "v5s3_VB_E_RE1bF_Fs0_20261107_202305",
    "v5s3_VB_E_RE1bF_Fs8_20261107_184342", "v5s3_VB_K8_top_rpB_Fs8_20261107_205024",
    "v5s3_VB_S_top_fdown3.5_wika_Fs8_20261107_222708", "v5s3_VB_K8_top_fdown3.5_Fs8_20261107_221440",
    "v5s3_LS1_K0V_top_fup3.5_Fs0_20261107_210733", "v5s3_LS4_K0V_top_fup3.5_Fs0_20261107_211219",
    "v5s3_LS1_E_G4_Fs8_20261107_215219", "v5s3_LS4_E_G4_Fs8_20261107_220449",
    "v5s3_LS1_E_RE1bF_Fs8_20261107_184342", "v5s3_LS4_E_RE1bF_Fs8_20261107_191407",
)
# rev7 4 line 95 / 5 table (rule text values)
REG_EXPECT = {
    "T4_judged_samples_rev6": 26380, "T4_judged_samples": 26210, "T4_e_excluded": 170,
    "T4_over_0p6kN_rev6": 75, "T4_raw_over_0p6kN": 5, "T5_over_0p6kN_rev6": 104,
    "T5_raw_over_0p6kN": 31, "T4_guard_violations": 0, "T5_guard_violations": 0,
    "sensor_model_rows": 1,
}
REG_EXPECT_TOP = {"T4_over_0p6kN": 0, "T5_over_0p6kN": 0}   # B1 applied own excess
REG_OWN_MAX_KN = 0.189                                       # rounded to 3 decimals in the rule


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(repo: Path, *args) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def tool_gate(repo: Path) -> dict:
    head = git(repo, "rev-parse", "HEAD").strip()
    files = {}
    ok = True
    for f in GATED_FILES + RECORDED_FILES:
        n = len([x for x in git(repo, "log", "--oneline", f"{BASE_COMMIT}..HEAD", "--", f).splitlines() if x])
        files[f] = {"commits_since_base": n, "sha256": sha(repo / f), "gated": f in GATED_FILES}
        if f in GATED_FILES and n != 0:
            ok = False
    return {"clause": "rev4 R4-A2 condition 1", "head": head, "base": BASE_COMMIT, "files": files, "ok": ok}


def run_tool(repo: Path, out_json: Path, cases: list) -> dict:
    cmd = [sys.executable, "-I", "-B", str(repo / TOOL), str(out_json), *map(str, cases), "--t5",
           "--criteria", "rev7"]
    p = subprocess.run(cmd, cwd=str(repo), capture_output=True, text=True, encoding="utf-8")
    rep = json.loads(out_json.read_text(encoding="utf-8")) if out_json.exists() else None
    return {"cmd": cmd, "rc": p.returncode, "stdout_tail": p.stdout[-1500:], "stderr_tail": p.stderr[-1500:],
            "report": rep, "out_sha256": sha(out_json) if out_json.exists() else None}


def regression_folders(results_root: Path):
    """The 18 stored rows by exact folder name under `<results_root>/S8`. Returns (folders, missing):
    a name with 0 folders (or a non-folder) is missing; exact names cannot match twice."""
    s8 = results_root / "S8"
    folders, missing = [], []
    for name in REG_ROWS:
        d = s8 / name
        if d.is_dir():
            folders.append(d)
        else:
            missing.append(name)
    return folders, missing


def regression(repo: Path, results_root: Path, out_dir: Path) -> dict:
    folders, missing = regression_folders(results_root)
    out = {"clause": "rev4 R4-A2 condition 2 / rev7 4 line 95", "source_batch": REG_BATCH,
           "rows_expected": len(REG_ROWS), "rows_found": len(folders), "missing": missing}
    if missing or len(folders) != len(REG_ROWS):
        out["ok"] = False   # t45_items: regression not ok -> S-11
        return out
    r = run_tool(repo, out_dir / "t45_regression_stage3_18.json", folders)
    out.update(rc=r["rc"], out_sha256=r["out_sha256"], stderr_tail=r["stderr_tail"])
    rep = r["report"] or {}
    summ = rep.get("summary") or {}
    rev7 = summ.get("rev7") or {}
    got = {k: rev7.get(k) for k in REG_EXPECT}
    got.update({k: summ.get(k) for k in REG_EXPECT_TOP})
    own = [rev7.get("T4_max_own_excess_N"), rev7.get("T5_max_own_excess_N")]
    got["max_own_kN_rounded"] = [None if v is None else round(v / 1000.0, 3) for v in own]
    diff = {k: (got.get(k), v) for k, v in {**REG_EXPECT, **REG_EXPECT_TOP}.items() if got.get(k) != v}
    if any(x != REG_OWN_MAX_KN for x in got["max_own_kN_rounded"]):
        diff["max_own_kN_rounded"] = (got["max_own_kN_rounded"], REG_OWN_MAX_KN)
    n_rows = len(rep.get("rows") or [])
    if n_rows != len(REG_ROWS):
        diff["report_rows"] = (n_rows, len(REG_ROWS))
    out.update(got=got, differences=diff, ok=(r["rc"] == 0 and not diff and rep.get("criteria") == "rev7"))
    return out


def row_key(folder) -> str:
    """Replay row key = the row folder path (one per row). The `--only` folder name is not unique: VB /
    LS1 / LS4 and V0 pairs share it (path 2 defect fixed 2026-11-14, user decision 19)."""
    return str(Path(folder).resolve()).lower()


def map_replay(folders: list, rep_rows: list):
    """Key the tool's report rows by input folder path, position by position (the tool reports rows in
    input order and carries the folder name in `case`, not the path). Any count or name mismatch, or a
    repeated input folder, leaves the mapping empty (t45_items: row not in the replay -> 판정 불가)."""
    rows, problems = {}, []
    keys = [row_key(f) for f in folders]
    if len(set(keys)) != len(keys):
        problems.append("repeated input folder")
    if len(rep_rows) != len(folders):
        problems.append(f"replay rows {len(rep_rows)} != input folders {len(folders)}")
    else:
        for f, k, row in zip(folders, keys, rep_rows):
            if row.get("case") != Path(f).name:
                problems.append(f"position mismatch: report {row.get('case')!r} vs folder {Path(f).name!r}")
            rows[k] = dict(row, folder=str(f))
    if problems:
        rows = {}
    return rows, problems


def replay_rows(repo: Path, folders: list, out_dir: Path) -> dict:
    r = run_tool(repo, out_dir / "t45_replay_C5.json", folders)
    rows, problems = map_replay(folders, list((r["report"] or {}).get("rows") or []))
    return {"rc": r["rc"], "out_sha256": r["out_sha256"], "stderr_tail": r["stderr_tail"], "rows": rows,
            "row_key": "row folder path (resolved, lower case)", "mapping_problems": problems,
            "criteria": (r["report"] or {}).get("criteria")}


# v5 paper A-type rules draft r11 [정의 A-7] (P2A, path 2): path 2 does not replay T4 / T5 itself; it runs the
# original tool (above). In imua mode (``--imua-expected <file>``) a C-5 folder goes to the tool only when its
# ``result.json`` carries an A-type tag (``<436.8 C-5 tag>_IMUA``, exact) AND a ``controller_meta.imu_sensor`` block
# equal to the ``chrono_c2`` cell; any other folder is not replayed and is listed with S-2 ("재생하지 않고 S-2").
# The A-7 identity (no-substitution replay = recorded lower bound, rel 1e-12) is the tool's ``t4_0`` / settings
# result, graded by p2_kinds.t45_items as for 436.8 rows.
IMUA_TAGS = ("final_C4G2_LAS_K1_IMUA", "final_C4G2_P3_LAS_K1_IMUA")
IMUA_CELL = "chrono_c2"


def imua_cell(expected_path: Path) -> dict | None:
    """The ``chrono_c2`` cell of the expected imu_sensor file (None if the file or the cell is missing)."""
    if not expected_path.is_file():
        return None
    doc = json.loads(expected_path.read_text(encoding="utf-8"))
    cell = doc.get(IMUA_CELL) if isinstance(doc, dict) else None
    return cell if isinstance(cell, dict) else None


def imua_folder_check(folder: Path, cell: dict | None) -> str | None:
    """None when the folder may be replayed in imua mode, else the S-2 reason ([정의 A-7] 3rd sentence)."""
    p = folder / "result.json"
    if not p.is_file():
        return "result.json missing"
    res = json.loads(p.read_text(encoding="utf-8"))
    tag = res.get("controller_tag")
    block = (res.get("controller_meta") or {}).get("imu_sensor")
    if tag not in IMUA_TAGS and block is None:
        return f"no A-type tag and no imu_sensor block (tag {tag!r})"
    if tag not in IMUA_TAGS:
        return f"imu_sensor block without an A-type tag (tag {tag!r})"
    if block is None:
        return f"A-type tag {tag!r} without an imu_sensor block"
    if cell is None:
        return "expected chrono_c2 cell missing"
    if not json_value_equal(block, cell):
        return "imu_sensor block differs from chrono_c2 (preset / gains / sensor)"
    return None


def json_kind(v) -> str:
    """r14 [정의 A-2] JSON type: object, array, string, number, boolean, null (a bool is never a number)."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, (list, tuple)):
        return "array"
    if isinstance(v, dict):
        return "object"
    return "other"


def json_value_equal(a, b) -> bool:
    """r14 [정의 A-2] "JSON 값 같음": same JSON type; objects same key set and equal values (order free); arrays same
    length and equal values per place; strings identical; numbers equal as numbers (1 = 1.0); booleans only equal
    booleans (true != 1); null only equals null."""
    ka, kb = json_kind(a), json_kind(b)
    if ka != kb or ka == "other":
        return False
    if ka == "object":
        return set(a) == set(b) and all(json_value_equal(a[k], b[k]) for k in a)
    if ka == "array":
        return len(a) == len(b) and all(json_value_equal(x, y) for x, y in zip(a, b, strict=True))
    return a == b


# ----------------------------------------------------------------- r14 [정의 A-9] (R4-A2 condition 1 at TA)
A9_LIMITATION = ("TA의 T4/T5 재생 도구는 436.8 봉인 기준점 f46b5ab 뒤 v5-imua 쪽 5커밋으로 바뀌었다. 436.8 행에서 판정이 "
                 "같다는 근거는 R4-A2 조건 2와 J-2c 비교이고, A형 행의 재생 동일성은 [정의 A-7]의 행별 하한 같음이다.")
PROVENANCE_BLOBS_KEY = "t45_blobs"       # path 2 reading of "t45_provenance.json의 H_I blob id" (file -> blob id)
PROVENANCE_COMMITS_KEY = "t45_commits"


def git_lines(repo: Path, *args) -> list:
    return [x for x in git(repo, *args).splitlines() if x]


def tool_gate_a9(repo: Path, prov: dict) -> dict:
    """[정의 A-9] (a) HEAD blob ids of the two tool files = ``t45_blobs`` of t45_provenance.json; (b) the commits of
    ``git log --format=%H f46b5ab..HEAD -- <two files>`` = ``t45_commits`` (as a set, same count); (c), the regression
    of condition 2 at HEAD, is run by ``main`` after this gate. Any miss = not ok (S-11 in t45_items)."""
    head = git(repo, "rev-parse", "HEAD").strip()
    blobs_want = prov.get(PROVENANCE_BLOBS_KEY) if isinstance(prov.get(PROVENANCE_BLOBS_KEY), dict) else {}
    a = {}
    for f in GATED_FILES:
        got = git(repo, "rev-parse", f"HEAD:{f}").strip()
        a[f] = {"head_blob": got, "provenance_blob": blobs_want.get(f), "equal": got == blobs_want.get(f)}
    commits = git_lines(repo, "log", "--format=%H", f"{BASE_COMMIT}..HEAD", "--", *GATED_FILES)
    want = prov.get(PROVENANCE_COMMITS_KEY)
    b_ok = (isinstance(want, list) and len(commits) == len(want) == len(set(want))
            and set(commits) == {str(x).lower() for x in want})
    files = {f: {"commits_since_base": len(git_lines(repo, "log", "--oneline", f"{BASE_COMMIT}..HEAD", "--", f)),
                 "sha256": sha(repo / f), "gated": f in GATED_FILES} for f in GATED_FILES + RECORDED_FILES}
    ok = all(x["equal"] for x in a.values()) and b_ok
    return {"clause": "r14 [정의 A-9] (rev4 R4-A2 condition 1, TA replacement)", "head": head, "base": BASE_COMMIT,
            "files": files, "a9": {"a_blobs": a, "b_commits": {"head": commits, "provenance": want, "equal": b_ok},
                                    "c": "R4-A2 condition 2 regression at HEAD (block 'regression')"},
            "limitation": A9_LIMITATION, "ok": ok}


OPTIONS = ("--imua-expected", "--imua-expected-sha256", "--t45-provenance", "--t45-provenance-sha256")


def split_options(a: list) -> tuple[list, dict]:
    """(positional arguments, {option: value}) for :data:`OPTIONS`; an option may stand anywhere."""
    rest, opts, i = [], {}, 0
    while i < len(a):
        if a[i] in OPTIONS:
            if i + 1 >= len(a):
                raise SystemExit(f"{a[i]} needs a value")
            opts[a[i]] = a[i + 1]
            i += 2
            continue
        rest.append(a[i])
        i += 1
    return rest, opts


def sealed_file(opts: dict, name: str) -> tuple[Path | None, str | None]:
    """r14 [정의 A-6]: (path, problem) of a sealed input given as ``--<name> <path> --<name>-sha256 <sha>``; the sha
    is required and must be the raw sha256 of the file."""
    if f"--{name}" not in opts:
        return None, (f"--{name}-sha256 without --{name}" if f"--{name}-sha256" in opts else None)
    p = Path(opts[f"--{name}"])
    want = opts.get(f"--{name}-sha256")
    if not p.is_file():
        return p, f"{name}: file missing {p}"
    if want is None:
        return p, f"{name}: sealed sha256 not given ([정의 A-6])"
    if sha(p) != want.lower():
        return p, f"{name}: sha256 {sha(p)} != sealed {want}"
    return p, None


def main(argv=None):
    """p2_t45.py <repo> <results_root> <out_dir> <case folder> [...] [--imua-expected <file> --imua-expected-sha256
    <sha>] [--t45-provenance <file> --t45-provenance-sha256 <sha>]: gate (R4-A2 condition 1, or [정의 A-9] with the
    provenance file) + regression + replay (imua: the A-7 folder check first). Exit 0 ok, 1 gate / regression /
    mapping not ok, 2 input error (a sealed input missing or with another sha, chrono_c2 null)."""
    a, opts = split_options(list(sys.argv[1:] if argv is None else argv))
    imua_expected, p1 = sealed_file(opts, "imua-expected")
    prov_path, p2 = sealed_file(opts, "t45-provenance")
    cell = imua_cell(imua_expected) if imua_expected is not None and p1 is None else None
    problems = [x for x in (p1, p2) if x]
    if imua_expected is not None and p1 is None and cell is None:
        problems.append("[정의 A-2]: expected cell chrono_c2 is null / missing (C-5 input error)")
    if problems:
        print(json.dumps({"tool": "p2_t45.py", "status": "input_error", "problems": problems, "out_sha256": None},
                         ensure_ascii=False))
        return 2
    repo, results_root, out_dir = Path(a[0]), Path(a[1]), Path(a[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    gate = (tool_gate_a9(repo, json.loads(prov_path.read_text(encoding="utf-8"))) if prov_path is not None
            else tool_gate(repo))
    doc = {"tool_gate": gate}
    if prov_path is not None:
        doc["t45_provenance"] = {"path": str(prov_path), "sha256": sha(prov_path)}
    folders = [Path(x) for x in a[3:]]
    if imua_expected is not None:
        excluded = {str(f): why for f in folders if (why := imua_folder_check(f, cell)) is not None}
        doc["imua"] = {"rule": "v5paper_imua_rules_draft_r14.md [정의 A-7] (P2A)", "expected": str(imua_expected),
                       "expected_sha256": sha(imua_expected), "cell_found": True, "folders_given": len(folders),
                       "not_replayed_S2": excluded}
        folders = [f for f in folders if str(f) not in excluded]
    if gate["ok"]:
        doc["regression"] = regression(repo, results_root, out_dir)
        if doc["regression"]["ok"] and folders:
            doc["replay"] = replay_rows(repo, folders, out_dir)
    p = out_dir / "t45_path2.json"
    data = json.dumps(doc, ensure_ascii=False, indent=1, default=str).encode("utf-8")
    p.write_bytes(data)
    rep = doc.get("replay") or {}
    ok = gate["ok"] and doc.get("regression", {}).get("ok", False) and not rep.get("mapping_problems")
    print(json.dumps({"tool": "p2_t45.py", "gate_ok": gate["ok"], "regression_ok": doc.get("regression", {}).get("ok"),
                      "replay_rows_mapped": len(rep.get("rows") or {}), "mapping_problems": rep.get("mapping_problems"),
                      "out": str(p), "out_sha256": hashlib.sha256(data).hexdigest()}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
