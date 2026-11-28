"""Write the TA path 1 J-2 / J-2c run scripts from their base scripts by exact line changes.

Each change is (old line, new line); every old line must occur exactly once (else exit 1).
Outputs are new files only (refused when they exist). Prints a JSON summary.
Usage: python make_runbooks.py <evidence folder>
"""

import difflib
import hashlib
import json
import sys
from pathlib import Path

MAIN = Path(r"C:\workspace\outrigger_control")
V = MAIN / "06_analysis/02_control/verif_matrix/v5_resume_4368"
TA_WT = r"C:\workspace\outrigger_control\.claude\worktrees\imua-ta"
ALLOWED = "06_analysis/02_control/verif_matrix/v5paper_imua/allowed_src_changes.txt"

J2_BASE = V / "rev26_run2/run_judgement_path1_rev26b.ps1"
J2_CHANGES = [
    ("$M4 = '74c27846cbfab498bd59340d1eaec344f1596b0b'", "$M4 = '__TA_FULL__'   # r12 3.2 change 1: TA"),
    ("$R4 = '74c27846cbfab498bd59340d1eaec344f1596b0b'", "$R4 = '__TA_FULL__'   # r12 3.2 change 1: TA"),
    ('$Out = "$Base/judge_rev26_$($M4.Substring(0, 7))/harness_path1"',
     '$Out = "$Base/judge_j2_$($M4.Substring(0, 7))/harness_path1"   # r12 3.2 change 6'),
    ("$Judge = 'C:\\workspace\\outrigger_control\\.claude\\worktrees\\rev26-t26b\\06_analysis\\02_control\\verif_matrix\\scripts\\resume4368_judge.py'",
     f"$Judge = '{TA_WT}\\06_analysis\\02_control\\verif_matrix\\scripts\\resume4368_judge.py'   # r12 3.2 change 2"),
    ("$Co = 'C:\\workspace\\outrigger_control\\.claude\\worktrees\\rev26-t26b\\04_scripts\\04_hydraulic\\coupled'",
     f"$Co = '{TA_WT}\\04_scripts\\04_hydraulic\\coupled'   # r12 3.2 change 2"),
    ("    $Path1Files + @('--out', \"$Out/head_check.json\")) -Always",
     f"    $Path1Files + @('--allowed-src-changes', '{ALLOWED}', '--out', \"$Out/head_check.json\")) -Always   # r12 3.2 change 5"),
]

J2C_BASE = V / "judge_8a0c843/chrono_path1/run_path1_r3f.ps1"
J2C_CHANGES = [
    ("$R3fShort = '8a0c843'   # change (1): the R3f merge commit short hash, filled in by the main session",
     "$R3fShort = '__TA7__'   # J-2c (r12 3.4): TA short hash (output folder token judge_j2c_<TA7>)"),
    ("$R3fFull = '8a0c8432d23c9db0916bf6f9cb9139466bd32551'     # change (6): the R3f merge commit full hash",
     "$R3fFull = '__TA_FULL__'     # J-2c (r12 3.4): expected HEAD = TA"),
    ("$Head = (& git -C $Root rev-parse HEAD).Trim()",
     f"$ToolRoot = '{TA_WT}'   # J-2c: tools in the TA worktree, data in the main checkout\n"
     "$Head = (& git -C $ToolRoot rev-parse HEAD).Trim()"),
    ('$J = Join-Path $V "judge_$R3fShort\\chrono_path1"',
     '$J = Join-Path $V "judge_j2c_$R3fShort\\chrono_path1"   # J-2c: output judge_j2c_<TA7>'),
    ("$T45Out = Join-Path $R3cJ 't45_C5.json'           # change (2): reused t45 output",
     "$T45Out = Join-Path $J 't45_C5.json'           # J-2c: t45 replay made anew in TA (not reused)"),
    ("$Rows = Join-Path $Root '04_scripts\\02_chrono\\v5_resume_4368_chrono_rows.py'",
     "$Rows = Join-Path $ToolRoot '04_scripts\\02_chrono\\v5_resume_4368_chrono_rows.py'"),
    ("$Judge = Join-Path $Root '04_scripts\\02_chrono\\chrono_rows_judge_4368.py'",
     "$Judge = Join-Path $ToolRoot '04_scripts\\02_chrono\\chrono_rows_judge_4368.py'"),
    ("$Grade = Join-Path $Root '04_scripts\\02_chrono\\chrono_bundle_grade_4368.py'",
     "$Grade = Join-Path $ToolRoot '04_scripts\\02_chrono\\chrono_bundle_grade_4368.py'"),
    ("$P1 = Join-Path $Root '06_analysis\\02_control\\verif_matrix\\scripts\\resume4368_judge.py'",
     "$P1 = Join-Path $ToolRoot '06_analysis\\02_control\\verif_matrix\\scripts\\resume4368_judge.py'"),
    ("$T45 = Join-Path $Root '04_scripts\\04_hydraulic\\coupled\\chrono_t45_replay.py'",
     "$T45 = Join-Path $ToolRoot '04_scripts\\04_hydraulic\\coupled\\chrono_t45_replay.py'"),
    ("if ($Stage -eq 't45') {   # change (2): reused, never re-run",
     "if ($Stage -in 'all', 't45') {   # J-2c (r12 3.4): the t45 replay made anew in TA (R3c run_path1_r3c.ps1 95-100)\n"
     "    $judgeC5 = Get-Content (Join-Path $J 'judge_C5.json') -Raw | ConvertFrom-Json\n"
     "    $folders = @($judgeC5.rows | Where-Object { $_.case -in $T45Cases } | ForEach-Object { $_.dir })\n"
     "    Invoke-Step 't45_C5' (@('run', '-n', 'dynamics-dev', 'python', '-I', '-B', $T45, $T45Out) + $folders + @('--t5')) 'conda'\n"
     "}\n"
     "if ($false) {   # R3f reuse guard kept for the diff (never taken)"),
]


def apply(base: Path, changes: list[tuple[str, str]]) -> tuple[str, list[str]]:
    text = base.read_text(encoding="utf-8")
    problems = []
    for old, new in changes:
        count = text.count(old)
        if count != 1:
            problems.append(f"{base.name}: {count} hits of {old[:60]!r}")
            continue
        text = text.replace(old, new)
    return text, problems


def write_new(path: Path, text: str) -> str:
    if path.exists():
        raise SystemExit(f"exists: {path}")
    data = text.encode("utf-8")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    out_dir = Path(sys.argv[1])
    summary = {}
    for name, base, changes in (("j2_path1_run_judgement_path1_ta.ps1", J2_BASE, J2_CHANGES),
                                ("j2c_path1_run_path1_ta.ps1", J2C_BASE, J2C_CHANGES)):
        text, problems = apply(base, changes)
        if problems:
            print(json.dumps({"status": "mismatch", "problems": problems}))
            return 1
        target = out_dir / name
        sha = write_new(target, text)
        old = base.read_text(encoding="utf-8").splitlines(keepends=True)
        diff = "".join(difflib.unified_diff(old, text.splitlines(keepends=True),
                                            fromfile=str(base), tofile=name))
        write_new(out_dir / f"{name}.diff", diff)
        summary[name] = {"sha256": sha, "base": str(base),
                         "base_sha256": hashlib.sha256(base.read_bytes()).hexdigest(),
                         "changes": len(changes)}
    print(json.dumps({"status": "ok", **summary}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
