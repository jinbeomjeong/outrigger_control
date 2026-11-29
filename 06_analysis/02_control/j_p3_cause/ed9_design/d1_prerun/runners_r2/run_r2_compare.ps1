#Requires -Version 7.2
<#
.SYNOPSIS
Edition 9 pre-seal 2: the C9'' R3 retry comparisons in order (step_check, scan, c1-c9, x1-x3,
R4, x4), each stage gated by its exit code and by status_check.

.DESCRIPTION
Implementation 10 (re-audit 4 M4-1 and M4-2): the command table of implementation 9 section 6,
read as rule draft 2 section 7.5.2 "명령표 판독" 1-4 says.
  - Every compare_identity row, c8 included, is Invoke-Checked (an exit != 0 stops the run).
  - c3 and c5 expect identical: as_expected (exit 0) is caught by status_check, not by the
    exit code. The scan expects D1_step 0.
  - R4 exit 0 or 1 (frozen / stop) runs x4; R4 exit 2 or 3 stops without x4. x4 exit != 0 stops.
  - After every stage status_check compares the status and count cells of all reports up to that
    stage with scripts\expected_status_r2.json (values are never shown); a mismatch stops the run,
    so R4 and x4 start only after every c and x row matched.
  - Implementation 11 (re-audit 5 M5-1): step_check gets --require-steps (the five -Step names
    of each root) and both its reports are expected rows (5 steps, 5 ok, 0 errors, 0 warnings,
    form step_ed9), so the stage is gated by status_check too and a -From run checks it again.
The first root ed9_design\r3_runs_c9c is never used.

Exit codes (this runner):
  0  every stage from -From through -Through ran and passed its gate
  1  a stage stopped the run: a tool exit != 0, a status_check mismatch or input error,
     R4 exit 2 or 3, x4 exit != 0, or the resume check (-From) did not match
  2  refused before any stage ran: no result root or the first root, -From after -Through,
     an output already there, an R3 input missing, a tool sha or the T9'' worktree not as expected
  (an invalid -Through / -From value is a PowerShell parameter error)

Console and files: the console shows stage names, exit codes and status_check last lines only.
Every tool's own output goes to cmp\_logs_TIME\STAGE.txt under the result root; the console is
also kept in cmp\_console_TIME.txt there (TIME = yyyyMMdd_HHmmss). No report body is printed.

.EXAMPLE
pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1 -Through x3
pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1 -From R4 -Through x4
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [ValidateSet('step_check', 'scan', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9',
        'x1', 'x2', 'x3', 'R4', 'x4')]
    [string]$Through,
    [ValidateSet('step_check', 'scan', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9',
        'x1', 'x2', 'x3', 'R4', 'x4')]
    [string]$From = 'step_check',
    # The result root; only a dry check gives another folder (a copy root).
    [string]$ResultRoot = 'C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\r3_runs_c9c_r2'
)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONUNBUFFERED = '1'

# --- variables of implementation 9 section 6 (unchanged values) ---------------------------
$Pwsh = 'C:\Users\jinbeom\AppData\Local\Microsoft\WindowsApps\Microsoft.PowerShell_8wekyb3d8bbwe\pwsh.exe'  # the shell this runner is meant for
$Py   = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$PyD  = 'C:\ProgramData\miniforge3\envs\python-dev\python.exe'
$C9c  = 'a756d5cc0d3656bc3fde6eabe9a33903310dcecb'
$WT   = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-c9c'
$WTD  = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-diag'      # DG 8e0bce462fd3531bf75df3d093199b38d5b259e6
$WTJ  = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-t9g'       # T9'' b59f5b90002568907e0c563fa96eb8918a83c821
$J    = 'C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause'
$R    = $ResultRoot                                                      # r3_runs_c9c_r2 (B3-1)
$O    = "$J\ed9_design\r3_runs"                                          # C9' R3 / R4 baseline
$P    = "$J\ed9_design\d1_prerun"
$S    = "$J\j9_runs\56849248"
$G    = "$J\ed8_design\stage5_aa_diag"
$K    = "$J\ed8_design\keys_seal_41e107e9\heldout_g_ed8.json"
$Tool = 'C:\Users\jinbeom\.claude\tools\verif\step_check.py'
$A_off = "$R\r3a_off_a756d5cc"; $B_on = "$R\r3b_on_a756d5cc"; $Cdiag = "$R\r3c_diag_a756d5cc"
$A3 = "$A_off\ho_v0_a1\ed8_heldout_v0.jsonl", "$A_off\ho_aa2_a1\ed8_heldout_aa2.jsonl", "$A_off\ho_aa3_a1\ed8_heldout_aa3.jsonl"
$B3 = "$B_on\ho_v0_a1\ed9_heldout_v0.jsonl", "$B_on\ho_aa2_a1\ed9_heldout_aa2.jsonl", "$B_on\ho_aa3_a1\ed9_heldout_aa3.jsonl"
$S3 = "$S\ho_v0_a1\ed8_heldout_v0.jsonl", "$S\ho_aa2_a1\ed8_heldout_aa2.jsonl", "$S\ho_aa3_a1\ed8_heldout_aa3.jsonl"
$Ass = "$A_off\same_shape_off_a1\ed9_heldout_same_shape_off.jsonl"; $Bss = "$B_on\same_shape_a1\ed9_heldout_same_shape.jsonl"
$Acv = "$A_off\census_v0_off_a1\ed9_census_v0_off.jsonl";           $Bcv = "$B_on\census_v0_a1\ed9_census_v0.jsonl"

# --- added in implementation 10 -------------------------------------------------------------
$FirstRoot = "$J\ed9_design\r3_runs_c9c"         # never used (7.5.2)
$T9pp = 'b59f5b90002568907e0c563fa96eb8918a83c821'
$Cmp = "$R\cmp"
$R4Out = "$R\r4_b59f5b90\ho_k_selection.json"   # 7.5.2 table, implementation 9 section 6 row 15
$R4ExitRecord = "$Cmp\r4_exit_code.txt"          # read by x4 (7.5.2 reading 3)
$CompareIdentity = "$P\scripts\compare_identity.py"
$CompareSelection = "$P\scripts\compare_selection.py"
$ScanRows = "$P\scripts\scan_d1_step_rows.py"
$StatusCheck = "$P\scripts\status_check.py"
$Expected = "$P\scripts\expected_status_r2.json"
# 12.1 tool cell (full sha), 7.5.2 reading 3 (`3bf7225d…`; the full value is the one decision_log
# 836 fixes for the 7.5.1 slot, re-audit 5 R5-2) and 16 Y9-3 (`eba74359…`, implementation 11).
$PinnedSha = [ordered]@{
    $CompareIdentity  = 'ad1324b566008fdce6c66177c756052a9fceba2bf0177303bb7ec1ca7a397edd'
    $CompareSelection = '3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab'
    $ScanRows         = 'eba743597198cac5aa20a5701002430f10a8a4a96cf9bb3e2419ba19cd9cc47e'
}
# The -Step names of runner_r3_c9c_r2.ps1 $Steps per root (re-audit 5 M5-1 (a)): each one needs
# its .done (step_check --require-steps; a missing one is the error step_done_missing).
$RequiredSteps = [ordered]@{
    'r3a_off_a756d5cc' = 'ho_v0,ho_aa2,ho_aa3,same_shape_off,census_v0_off'
    'r3b_on_a756d5cc'  = 'ho_v0,ho_aa2,ho_aa3,same_shape,census_v0'
}
$StampText = Get-Date -Format 'yyyyMMdd_HHmmss'

function Stored-Args([string[]]$Files) { $Files | ForEach-Object { '--stored', $_ } }
function New-Args([string[]]$Files) { $Files | ForEach-Object { '--new', $_ } }

# Runs a command with all its output appended to the stage log (LogDir, file Name.txt) and
# returns its exit code.
function Invoke-ToLog([string]$Name, [scriptblock]$Command) {
    $logFile = Join-Path $script:LogDir "$Name.txt"
    $global:LASTEXITCODE = $null
    & $Command *>> $logFile
    $code = $global:LASTEXITCODE
    if ($null -eq $code) { throw "${Name}: no exit code (the command did not start)" }
    Write-Host "[end] $Name exit=$code"
    return [int]$code
}

function Invoke-Checked([string]$Name, [string]$Out, [scriptblock]$Command) {
    if ($Out -and (Test-Path -LiteralPath $Out)) { throw "${Name}: $Out exists (never rewritten)" }
    $code = Invoke-ToLog $Name $Command
    if ($code -ne 0) { throw "${Name}: exit $code" }
}

# status_check of every expected row up to RowName; only its last stdout line reaches the console.
function Invoke-StatusCheck([string]$RowName, [string]$Out) {
    if (Test-Path -LiteralPath $Out) { throw "status_check: $Out exists (never rewritten)" }
    $global:LASTEXITCODE = $null
    $lines = @(& $PyD -I -B $StatusCheck --expected $Expected --reports-root $Cmp `
            --through $RowName --out $Out 2>&1 | ForEach-Object { "$_" })
    $code = $global:LASTEXITCODE
    $lines | Out-File -LiteralPath (Join-Path $script:LogDir "status_check_$RowName.txt") -Encoding utf8 -Append
    $lastLine = if ($lines.Count -gt 0) { $lines[-1] } else { '' }
    Write-Host "[status_check] through=$RowName exit=$code $lastLine"
    if ($code -ne 0) { throw "status_check through ${RowName}: exit $code" }
}

# --- stages (table order; Row = the last expected_status_r2.json row the stage writes) ---------
$StageTable = @(
    # Row: both step_check reports are expected rows (re-audit 5 M5-1 (b)), so a resumed run
    # (-From) checks them again.
    @{ Name = 'step_check'; Row = 'step_check_r3b_on_a756d5cc'
        Outputs = @("$Cmp\step_check_tool.sha256", "$Cmp\step_check_r3a_off_a756d5cc.json",
            "$Cmp\step_check_r3b_on_a756d5cc.json")
        Inputs = @("$A_off\*.done", "$B_on\*.done")
        Run = {
            $toolShaFile = "$Cmp\step_check_tool.sha256"
            if (Test-Path -LiteralPath $toolShaFile) { throw "$toolShaFile exists" }
            (Get-FileHash -LiteralPath $Tool -Algorithm SHA256).Hash.ToLower() |
                Set-Content -Encoding ascii -LiteralPath $toolShaFile
            foreach ($doneRoot in $RequiredSteps.Keys) {
                $stepReport = "$Cmp\step_check_$doneRoot.json"
                $stepNames = $RequiredSteps[$doneRoot]
                Invoke-Checked "step_check_$doneRoot" $stepReport {
                    & $PyD -I -B $Tool "$R\$doneRoot\*.done" --form step_ed9 --expect-commit $C9c `
                        --require-steps $stepNames --out $stepReport --format json --no-clobber }
            }
        } },
    @{ Name = 'scan'; Row = 'scan_same_shape_off'; Outputs = @("$Cmp\scan_same_shape_off.json")
        Inputs = @($Ass)
        Run = { Invoke-Checked scan "$Cmp\scan_same_shape_off.json" {
                & $PyD -I -B $ScanRows --rows $Ass --group same_shape_off `
                    --out "$Cmp\scan_same_shape_off.json" } } },
    @{ Name = 'c1'; Row = 'c1'; Outputs = @("$Cmp\c1.json"); Inputs = $A3
        Run = { Invoke-Checked c1 "$Cmp\c1.json" {
                & $PyD -I -B $CompareIdentity @(Stored-Args $S3) @(New-Args $A3) --expect-switch off `
                    --out "$Cmp\c1.json" } } },
    @{ Name = 'c2'; Row = 'c2'; Outputs = @("$Cmp\c2.json"); Inputs = $B3
        Run = { Invoke-Checked c2 "$Cmp\c2.json" {
                & $PyD -I -B $CompareIdentity @(Stored-Args $S3) @(New-Args $B3) `
                    --allowed-from "$P\scan_d1_step.json" --allowed-group stage5_v0 --require-allowed-change `
                    --expect-switch on --require-prior "$Cmp\c1.json" --out "$Cmp\c2.json" } } },
    @{ Name = 'c3'; Row = 'c3'; Outputs = @("$Cmp\c3.json"); Inputs = @($Ass, $Bss)
        Run = { Invoke-Checked c3 "$Cmp\c3.json" {
                & $PyD -I -B $CompareIdentity --stored $Ass --new $Bss --expect-switch on `
                    --allowed-from "$Cmp\scan_same_shape_off.json" --allowed-group same_shape_off `
                    --require-allowed-change --out "$Cmp\c3.json" } } },
    @{ Name = 'c4'; Row = 'c4'; Outputs = @("$Cmp\c4.json"); Inputs = @($Acv)
        Run = { Invoke-Checked c4 "$Cmp\c4.json" {
                & $PyD -I -B $CompareIdentity `
                    --stored 'C:\workspace\outrigger_control\06_analysis\03_hydraulic\coupled\v5\main.jsonl' `
                    --new $Acv --only-setting V0 --expect-switch off --stored-tag-absent final_C4G2_LAS_K1 `
                    --out "$Cmp\c4.json" } } },
    @{ Name = 'c5'; Row = 'c5'; Outputs = @("$Cmp\c5.json"); Inputs = @($Acv, $Bcv)
        Run = { Invoke-Checked c5 "$Cmp\c5.json" {
                & $PyD -I -B $CompareIdentity --stored $Acv --new $Bcv --expect-switch on `
                    --allowed-from "$P\scan_d1_step.json" --allowed-group census_v0_main --require-allowed-change `
                    --require-prior "$Cmp\c4.json" --out "$Cmp\c5.json" } } },
    @{ Name = 'c6'; Row = 'c6c'; Outputs = @("$Cmp\c6a.json", "$Cmp\c6b.json", "$Cmp\c6c.json")
        Inputs = @("$Cdiag\off_plain.jsonl")
        Run = {
            $diagnosisFiles = [ordered]@{
                c6a = "$G\runs_trace_on.jsonl"
                c6b = "$G\diag2\D_sweep_gyro_off_trace_on.jsonl"
                c6c = "$G\diag2\E_sweep_ext_gyro_off_trace_on.jsonl"
            }
            foreach ($reportName in $diagnosisFiles.Keys) {
                $storedFile = $diagnosisFiles[$reportName]
                Invoke-Checked $reportName "$Cmp\$reportName.json" {
                    & $PyD -I -B $CompareIdentity --stored $storedFile --new "$Cdiag\off_plain.jsonl" `
                        --subset-of-new --expect-switch off --stored-tag-absent final_C4G2_LAS_K1 `
                        --out "$Cmp\$reportName.json" }
            }
        } },
    @{ Name = 'c7'; Row = 'c7'; Outputs = @("$Cmp\c7.json")
        Inputs = @("$Cdiag\off_plain.jsonl", "$Cdiag\on_plain.jsonl")
        Run = { Invoke-Checked c7 "$Cmp\c7.json" {
                & $PyD -I -B $CompareIdentity --stored "$Cdiag\off_plain.jsonl" --new "$Cdiag\on_plain.jsonl" `
                    --expect-switch on --allowed-from "$P\r3c_expected_d1_step.json" --allowed-group r3c_expected `
                    --require-allowed-change --stored-path-under $WT --new-path-under $WT `
                    --require-prior "$Cmp\c6a.json" --require-prior "$Cmp\c6b.json" `
                    --require-prior "$Cmp\c6c.json" --out "$Cmp\c7.json" } } },
    @{ Name = 'c8'; Row = 'c8'; Outputs = @("$Cmp\c8.json")
        Inputs = @("$Cdiag\on_plain.jsonl", "$Cdiag\on_trace.jsonl")
        Run = { Invoke-Checked c8 "$Cmp\c8.json" {
                & $PyD -I -B $CompareIdentity --stored "$Cdiag\on_plain.jsonl" --new "$Cdiag\on_trace.jsonl" `
                    --with-d1-reasons --stored-path-under $WT --new-path-under $WTD --out "$Cmp\c8.json" } } },
    @{ Name = 'c9'; Row = 'c9'; Outputs = @("$Cmp\c9.json")
        Inputs = @("$Cdiag\on_plain.jsonl") + $B3 + @($Bss)
        Run = { Invoke-Checked c9 "$Cmp\c9.json" {
                & $PyD -I -B $CompareIdentity --stored "$Cdiag\on_plain.jsonl" @(New-Args ($B3 + $Bss)) `
                    --only-common --expect-compared 5 --with-d1-reasons --out "$Cmp\c9.json" } } },
    @{ Name = 'x1'; Row = 'x1'; Outputs = @("$Cmp\x1.json"); Inputs = $A3 + @($Ass, $Acv)
        Run = {
            $storedOff = "$O\r3a_off_15d3a4a4"
            $storedFiles = "$storedOff\ho_v0_a1\ed8_heldout_v0.jsonl", "$storedOff\ho_aa2_a1\ed8_heldout_aa2.jsonl",
                "$storedOff\ho_aa3_a1\ed8_heldout_aa3.jsonl", "$storedOff\same_shape_off_a1\ed9_heldout_same_shape_off.jsonl",
                "$storedOff\census_v0_off_a1\ed9_census_v0_off.jsonl"
            Invoke-Checked x1 "$Cmp\x1.json" {
                & $PyD -I -B $CompareIdentity @(Stored-Args $storedFiles) @(New-Args ($A3 + $Ass + $Acv)) `
                    --expect-switch same --with-d1-reasons --out "$Cmp\x1.json" }
        } },
    @{ Name = 'x2'; Row = 'x2'; Outputs = @("$Cmp\x2.json"); Inputs = $B3 + @($Bss, $Bcv)
        Run = {
            $storedOn = "$O\r3b_on_15d3a4a4"
            $storedFiles = "$storedOn\ho_v0_a1\ed9_heldout_v0.jsonl", "$storedOn\ho_aa2_a1\ed9_heldout_aa2.jsonl",
                "$storedOn\ho_aa3_a1\ed9_heldout_aa3.jsonl", "$storedOn\same_shape_a1\ed9_heldout_same_shape.jsonl",
                "$storedOn\census_v0_a1\ed9_census_v0.jsonl"
            Invoke-Checked x2 "$Cmp\x2.json" {
                & $PyD -I -B $CompareIdentity @(Stored-Args $storedFiles) @(New-Args ($B3 + $Bss + $Bcv)) `
                    --expect-switch same --with-d1-reasons --out "$Cmp\x2.json" }
        } },
    @{ Name = 'x3'; Row = 'x3_on_trace'
        Outputs = @("$Cmp\x3_off_plain.json", "$Cmp\x3_on_plain.json", "$Cmp\x3_on_trace.json")
        Inputs = @("$Cdiag\off_plain.jsonl", "$Cdiag\on_plain.jsonl", "$Cdiag\on_trace.jsonl")
        Run = {
            foreach ($diagName in 'off_plain', 'on_plain', 'on_trace') {
                Invoke-Checked "x3_$diagName" "$Cmp\x3_$diagName.json" {
                    & $PyD -I -B $CompareIdentity --stored "$O\r3c_diag_15d3a4a4\$diagName.jsonl" `
                        --new "$Cdiag\$diagName.jsonl" --expect-switch same --with-d1-reasons `
                        --out "$Cmp\x3_$diagName.json" }
            }
        } },
    @{ Name = 'R4'; Row = $null; Outputs = @($R4Out, $R4ExitRecord)
        Inputs = $B3 + @($Bss, "$B_on\ho_v0.done", "$B_on\ho_aa2.done", "$B_on\ho_aa3.done", "$B_on\same_shape.done")
        Run = {
            if (Test-Path -LiteralPath $R4Out) { throw "R4: $R4Out exists (never rewritten)" }
            Push-Location -LiteralPath $WTJ
            try {
                $r4Code = Invoke-ToLog R4 {
                    & $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading `
                        --keys $K --grid-keys "$J\ed6_design\keys\confirm_b_grid192.json" `
                        --grid-root C:\workspace\outrigger_control `
                        --v0-rows $B3[0] --step-done "$B_on\ho_v0.done" `
                        --v0-rows $B3[1] --step-done "$B_on\ho_aa2.done" `
                        --v0-rows $B3[2] --step-done "$B_on\ho_aa3.done" `
                        --same-shape-rows $Bss --same-shape-step-done "$B_on\same_shape.done" `
                        --out $R4Out }
            } finally {
                Pop-Location
            }
            Set-Content -LiteralPath $R4ExitRecord -Encoding ascii -Value "$r4Code"
            Write-WorktreeIgnoredCount 'after R4'
            if ($r4Code -notin 0, 1) { throw "R4: exit $r4Code (2/3: x4 is not run; condition 5 not judgeable)" }
        } },
    @{ Name = 'x4'; Row = 'x4'; Outputs = @("$Cmp\x4.json"); Inputs = @()
        Run = {
            if (-not (Test-Path -LiteralPath $R4ExitRecord)) { throw "x4: $R4ExitRecord missing (R4 not run)" }
            $recordedR4 = (Get-Content -LiteralPath $R4ExitRecord -TotalCount 1).Trim()
            if ($recordedR4 -notin '0', '1') { throw "x4: R4 exit $recordedR4 (only 0 or 1 runs x4)" }
            Invoke-Checked x4 "$Cmp\x4.json" {
                & $PyD -I -B $CompareSelection --reference "$O\r4_c79b009a\ho_k_selection.json" `
                    --new $R4Out --expect-status frozen `
                    --expect-run-commit-change 15d3a4a4f0d3244c242e98856d2228160d090b2d $C9c `
                    --out "$Cmp\x4.json" }
        } }
)
$StageNames = @($StageTable | ForEach-Object { $_.Name })

function Write-WorktreeIgnoredCount([string]$When) {
    $global:LASTEXITCODE = $null
    $statusLines = @(git -C $WTJ status --porcelain --ignored 2>$null)
    Write-Host "[worktree] ed9-t9g $When status --ignored lines=$($statusLines.Count) git_exit=$LASTEXITCODE"
}

function Assert-T9Worktree {
    $global:LASTEXITCODE = $null
    $head = (git -C $WTJ rev-parse HEAD 2>$null | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) { throw "git rev-parse failed in $WTJ (exit $LASTEXITCODE): not a tree change" }
    if ($head -ne $T9pp) { throw "ed9-t9g HEAD is $head, not T9'' $T9pp" }
    $statusLines = @(git -C $WTJ status --porcelain --ignored 2>$null)
    if ($LASTEXITCODE -ne 0) { throw "git status failed in $WTJ (exit $LASTEXITCODE): not a tree change" }
    if ($statusLines.Count -ne 0) { throw "ed9-t9g status --ignored has $($statusLines.Count) lines" }
}

function Assert-Preflight([object[]]$Selected) {
    foreach ($toolFile in @($Tool, $CompareIdentity, $CompareSelection, $ScanRows, $StatusCheck, $Expected)) {
        if (-not (Test-Path -LiteralPath $toolFile)) { throw "tool missing: $toolFile" }
    }
    foreach ($pinned in $PinnedSha.GetEnumerator()) {
        $actual = (Get-FileHash -LiteralPath $pinned.Key -Algorithm SHA256).Hash.ToLower()
        if ($actual -ne $pinned.Value) { throw "sha256 of $($pinned.Key) is not the pinned one" }
    }
    $outputsThere = @($Selected | ForEach-Object { $_.Outputs } | Where-Object { Test-Path -LiteralPath $_ })
    $outputsThere += @($Selected | Where-Object { $_.Row } |
            ForEach-Object { "$Cmp\status_check_$($_.Name).json" } | Where-Object { Test-Path -LiteralPath $_ })
    if ($outputsThere.Count -gt 0) { throw "outputs already there (never rewritten): $($outputsThere -join ', ')" }
    $inputsMissing = @($Selected | ForEach-Object { $_.Inputs } | Where-Object { -not (Test-Path -Path $_) })
    if ($inputsMissing.Count -gt 0) { throw "R3 inputs missing: $($inputsMissing -join ', ')" }
    if ($Selected.Name -contains 'R4') { Assert-T9Worktree }
}

function Write-ToolRecord {
    $recordFile = Join-Path $script:LogDir 'tools.sha256'
    foreach ($toolFile in @($PSCommandPath, $Tool, $CompareIdentity, $CompareSelection, $ScanRows,
            "$P\scripts\scan_d1_step.py", $StatusCheck, $Expected)) {
        $hash = (Get-FileHash -LiteralPath $toolFile -Algorithm SHA256).Hash.ToLower()
        Add-Content -LiteralPath $recordFile -Encoding utf8 -Value "$hash  $toolFile"
    }
}

# Before a resumed run: the stages before -From must have written their outputs and every
# expected row before -From must still match (a new status_check file, never the old one).
function Assert-Resume([int]$FromIndex) {
    if ($FromIndex -eq 0) { return }
    $earlier = @($StageTable[0..($FromIndex - 1)])
    $outputsMissing = @($earlier | ForEach-Object { $_.Outputs } | Where-Object { -not (Test-Path -LiteralPath $_) })
    if ($outputsMissing.Count -gt 0) { throw "resume: earlier outputs missing: $($outputsMissing -join ', ')" }
    $lastRowStage = @($earlier | Where-Object { $_.Row }) | Select-Object -Last 1
    if ($null -eq $lastRowStage) { return }
    Invoke-StatusCheck $lastRowStage.Row "$Cmp\status_check_pre_$($From)_$StampText.json"
}

# --- run ----------------------------------------------------------------------------------
$fromIndex = [array]::IndexOf($StageNames, $From)
$throughIndex = [array]::IndexOf($StageNames, $Through)
$fullRoot = [System.IO.Path]::GetFullPath($R).TrimEnd('\')
if ($fullRoot -ieq $FirstRoot -or $fullRoot.StartsWith("$FirstRoot\", [StringComparison]::OrdinalIgnoreCase)) {
    Write-Host "[refused] $R is the first root (7.5.2: never used)"; exit 2
}
if ($fromIndex -gt $throughIndex) { Write-Host "[refused] -From $From comes after -Through $Through"; exit 2 }
if (-not (Test-Path -LiteralPath $R -PathType Container)) { Write-Host "[refused] no result root $R"; exit 2 }

New-Item -ItemType Directory -Force -Path $Cmp | Out-Null
$LogDir = "$Cmp\_logs_$StampText"
if (Test-Path -LiteralPath $LogDir) { Write-Host "[refused] $LogDir exists"; exit 2 }
New-Item -ItemType Directory -Path $LogDir | Out-Null
Start-Transcript -LiteralPath "$Cmp\_console_$StampText.txt" -NoClobber | Out-Null
$runnerExit = 0
try {
    Write-Host "[run] root=$R from=$From through=$Through logs=$LogDir"
    if ($PSBoundParameters.ContainsKey('ResultRoot')) {
        Write-Host '[run] -ResultRoot given: not necessarily the r2 root (dry check only)'
    }
    $selectedStages = @($StageTable[$fromIndex..$throughIndex])
    try {
        Assert-Preflight $selectedStages
        Write-ToolRecord
    } catch {
        Write-Host "[refused] $($_.Exception.Message)"
        $runnerExit = 2
    }
    if ($runnerExit -eq 0) {
        try {
            Assert-Resume $fromIndex
            foreach ($stageEntry in $selectedStages) {
                Write-Host "[stage] $($stageEntry.Name) $((Get-Date).ToString('s'))"
                & $stageEntry.Run
                if ($stageEntry.Row) {
                    Invoke-StatusCheck $stageEntry.Row "$Cmp\status_check_$($stageEntry.Name).json"
                }
            }
            Write-Host "[done] $From..$Through passed"
        } catch {
            Write-Host "[stop] $($_.Exception.Message)"
            $runnerExit = 1
        }
    }
} finally {
    Stop-Transcript | Out-Null
}
exit $runnerExit
