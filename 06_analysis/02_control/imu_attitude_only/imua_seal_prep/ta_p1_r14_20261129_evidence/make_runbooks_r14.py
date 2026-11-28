"""Write the r14 J-2c path 1 run script from the R3f path 1 script by exact line changes.

Every old text must occur exactly once (else exit 1). Outputs are new files only.
Usage: python make_runbooks_r14.py <out folder>
"""

import difflib
import hashlib
import json
import sys
from pathlib import Path

MAIN = Path(r"C:\workspace\outrigger_control")
V = MAIN / "06_analysis/02_control/verif_matrix/v5_resume_4368"
TA_WT = r"C:\workspace\outrigger_control\.claude\worktrees\imua-ta"
SEAL = r"06_analysis\02_control\verif_matrix\v5paper_imua"
BASE = V / "judge_8a0c843/chrono_path1/run_path1_r3f.ps1"

ROWS_JUDGE_OLD = """if ($Stage -in 'all', 'rows_judge') {   # the row-judge re-run with the R3f tool; change (4): CD-3 window record
    foreach ($name in $Batches.Keys) {
        $arguments = @('-I', '-B', '-X', 'utf8', $Judge, 'judge', '--git-at-start', $R2,
                       '--out', (Join-Path $J "judge_$name.json"), '--runner-judge-dir', $RJ)
        foreach ($b in $Batches[$name]) { $arguments += @('--batch', (Batch $b)) }
        Invoke-Step "judge_$name" $arguments
    }
}
foreach ($key in 'C1', 'C2', 'C5') {
    if ($Stage -eq "runner_$key") {   # change (2): reused, never re-run (it would write into the R3c folder)
        throw "runner_$key is reused from $RJ (rev22 R22-3), not re-run"
    }
}"""

ROWS_JUDGE_NEW = """# J-2c (r14 3.3.2 / 3.4): source check before the original runner judge and the t45 replay; any
# finding stops (S-12 / S-11 of [정의 A-5] / [정의 A-10], record blocks allowed_src_changes and
# runner_code_A10 in source_check.json)
if ($Stage -in 'all', 'source_check') {
    Invoke-Step 'source_check' @('-I', '-B', '-X', 'utf8', $P1, 'source-check', '--root', $ToolRoot,
        '--expect', $R3fFull, '--allowed-src-changes', $AllowedSrc, '--allowed-src-changes-sha256', $AllowedSha,
        '--t45-provenance', $T45Prov, '--t45-provenance-sha256', $T45ProvSha, '--out', (Join-Path $J 'source_check.json'))
    if ($Codes['source_check'] -ne 0) { Write-Output "source-check exit $($Codes['source_check']): stop"; exit 2 }
}
# J-2c (r14 3.4): the runner judges are made anew in TA. Pass 1 of the row judge (no runner
# folder) gives the row folders for them; pass 2 is the R3f row judge with --runner-judge-dir.
if ($Stage -in 'all', 'rows_judge') {
    foreach ($name in $Batches.Keys) {
        $arguments = @('-I', '-B', '-X', 'utf8', $Judge, 'judge', '--git-at-start', $R2,
                       '--out', (Join-Path $Pre "judge_$name.json"))
        foreach ($b in $Batches[$name]) { $arguments += @('--batch', (Batch $b)) }
        Invoke-Step "pre_judge_$name" $arguments
    }
}
foreach ($key in 'C1', 'C2', 'C5') {
    if ($Stage -in 'all', "runner_$key") {   # TA runner judges (run_S8C / run_S6C judge from $ToolRoot, cwd $Root)
        Invoke-Step "runner_$key" @('-I', '-B', (Join-Path $J 'runner_judges_ta.py'), $Py, $ToolRoot, $Root,
            (Join-Path $Pre "judge_$key.json"), $key, $RJ)
    }
}
if ($Stage -in 'all', 'rows_judge') {   # pass 2: the R3f row judge with the TA runner judge outputs
    foreach ($name in $Batches.Keys) {
        $arguments = @('-I', '-B', '-X', 'utf8', $Judge, 'judge', '--git-at-start', $R2,
                       '--out', (Join-Path $J "judge_$name.json"), '--runner-judge-dir', $RJ)
        foreach ($b in $Batches[$name]) { $arguments += @('--batch', (Batch $b)) }
        Invoke-Step "judge_$name" $arguments
    }
}"""

T45_OLD = """if ($Stage -eq 't45') {   # change (2): reused, never re-run
    throw "t45 is reused from $T45Out (rev22 R22-3), not re-run"
}"""
T45_NEW = """if ($Stage -in 'all', 't45') {   # J-2c (r14 3.4): the t45 replay made anew in TA (R3c run_path1_r3c.ps1 95-100)
    $judgeC5 = Get-Content (Join-Path $J 'judge_C5.json') -Raw | ConvertFrom-Json
    $folders = @($judgeC5.rows | Where-Object { $_.case -in $T45Cases } | ForEach-Object { $_.dir })
    Invoke-Step 't45_C5' (@('run', '-n', 'dynamics-dev', 'python', '-I', '-B', $T45, $T45Out) + $folders + @('--t5')) 'conda'
}"""

GRADE_C5_OLD = """    Grade-Bundle 'C-5' 'C5' @('--rows-judge', (Join-Path $J 'judge_C5.json'), '--runner-judge-dir', $RJ,
        '--t45', $T45Out, '--t45-reference-judge', (Join-Path $R3cJ 'judge_C5.json'),
        '--t45-cases-script', (Join-Path $R3cJ 'run_path1_r3c.ps1'))"""
GRADE_C5_NEW = """    # J-2c (r14 3.3.2): the t45 pairing basis is this run's judge_C5.json and this script ($T45Cases)
    $refSha = (Get-FileHash -Algorithm SHA256 (Join-Path $J 'judge_C5.json')).Hash.ToLower()
    Set-Content -Path (Join-Path $J 't45_pairing_basis.txt') -Encoding utf8 -Value @(
        "judge_C5.json $refSha", "cases_script $((Get-FileHash -Algorithm SHA256 $PSCommandPath).Hash.ToLower())")
    Grade-Bundle 'C-5' 'C5' @('--rows-judge', (Join-Path $J 'judge_C5.json'), '--runner-judge-dir', $RJ,
        '--t45', $T45Out, '--t45-reference-judge', (Join-Path $J 'judge_C5.json'),
        '--t45-reference-sha256', $refSha, '--t45-cases-script', $PSCommandPath)"""

CHANGES = [
    ("$R3fShort = '8a0c843'   # change (1): the R3f merge commit short hash, filled in by the main session",
     "$R3fShort = '<TA7>'   # J-2c (r14 3.4): TA short hash (output folder token judge_j2c_<TA7>)"),
    ("$R3fFull = '8a0c8432d23c9db0916bf6f9cb9139466bd32551'     # change (6): the R3f merge commit full hash",
     "$R3fFull = '<TA full>'     # J-2c (r14 3.4): expected HEAD = TA\n"
     f"$ToolRoot = '{TA_WT}'   # J-2c: tools in the TA worktree, data in the main checkout ($Root)\n"
     f"$AllowedSrc = '{SEAL}\\allowed_src_changes.txt'; $AllowedSha = '<sealed sha256>'   # [정의 A-5] / [A-6]\n"
     f"$T45Prov = '{SEAL}\\t45_provenance.json'; $T45ProvSha = '<sealed sha256>'   # [정의 A-10] (c) / [A-6]"),
    ("$Head = (& git -C $Root rev-parse HEAD).Trim()",
     "$Head = (& git -C $ToolRoot rev-parse HEAD).Trim()"),
    ('$J = Join-Path $V "judge_$R3fShort\\chrono_path1"',
     '$J = Join-Path $V "judge_j2c_$R3fShort\\chrono_path1"   # J-2c: output judge_j2c_<TA7>\n'
     "$Pre = Join-Path $J 'pre'   # J-2c: row judge pass 1 (row folders for the TA runner judges)"),
    ("$RJ = Join-Path $R3cJ 'runner_judge'               # change (2): reused runner judge outputs",
     "$RJ = Join-Path $J 'runner_judge'               # J-2c (r14 3.4): TA runner judges, compared with R3c runner_judge"),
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
    ("New-Item -ItemType Directory -Force -Path $J | Out-Null",
     "New-Item -ItemType Directory -Force -Path $J, $Pre, $RJ | Out-Null"),
    (ROWS_JUDGE_OLD, ROWS_JUDGE_NEW),
    (T45_OLD, T45_NEW),
    (GRADE_C5_OLD, GRADE_C5_NEW),
]


def main() -> int:
    out_dir = Path(sys.argv[1])
    text = BASE.read_text(encoding="utf-8")
    problems = [old[:70] for old, _ in CHANGES if text.count(old) != 1]
    if problems:
        print(json.dumps({"status": "mismatch", "problems": problems}))
        return 1
    for old, new in CHANGES:
        text = text.replace(old, new)
    target = out_dir / "j2c_path1_run_path1_ta_r14.ps1"
    if target.exists():
        raise SystemExit(f"exists: {target}")
    data = text.encode("utf-8")
    target.write_bytes(data)
    diff = "".join(difflib.unified_diff(BASE.read_text(encoding="utf-8").splitlines(keepends=True),
                                        text.splitlines(keepends=True), fromfile=str(BASE),
                                        tofile=target.name))
    (out_dir / f"{target.name}.diff").write_bytes(diff.encode("utf-8"))
    print(json.dumps({"status": "ok", "sha256": hashlib.sha256(data).hexdigest(),
                      "base_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
                      "changes": len(CHANGES)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
