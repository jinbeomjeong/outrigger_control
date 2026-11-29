#Requires -Version 7.2
# 436.9 edition 9 (spec v9 draft Y9-5): one run_v5 batch at the run commit C9'' with a .done in
# the form jp3_ed8_gate_judge.step_output_problems reads (exit_code, commit, folder,
# codes.identity_start / identity_end {head, is_clean}). The successor of
# ..\outrigger-ed9-r3\step_r3.ps1 (kept unchanged: the R3 evidence at C9' names it).
#   -Batch         a run_v5 batch (ed8_* = C-m off, ed9_* = C-m on: run_v5.D1_MEDIAN_BATCHES;
#                  the off twins ed9_*_off are off)
#   -Step          the step name (the .done is <Root>\<Step>.done, the folder <Root>\<Step>_a1)
#   -Root          a NEW folder outside every worktree and every stored evidence folder (e.g.
#                  ed9_design\r3_runs_c9c\r3a_off); outputs are never overwritten
#   -JobsFile      the sealed key file (the held-out and ed9_keys batches; else omit)
#   -P3HashSource  the stored v5\main.jsonl (ed9_t8 / ed8_t8 only; else omit)
# Interpreter: dynamics-dev python.exe -I -B directly (the edition 8 stage 5 and R3 call),
# NUMBA_CACHE_DIR outside the worktree (one folder per commit and runner).
# Exit (audit report_2 R2-9: one meaning per code):
#   0 done, .done written
#   2 an output path exists (nothing run)
#   3 an identity or argument problem of this runner (nothing run, or no .done after the run)
#   4 run_v5 exited non-zero (its code is in the STOP line and in <Step>.failed.json; no .done)
param([Parameter(Mandatory)][string]$Batch, [Parameter(Mandatory)][string]$Step,
    [Parameter(Mandatory)][string]$Root, [Parameter(Mandatory)][string]$Commit,
    [Parameter(Mandatory)][string]$Worktree, [string]$JobsFile = '', [string]$P3HashSource = '',
    [Parameter(Mandatory)][string]$MaskHex, [Parameter(Mandatory)][int]$Workers)
$ErrorActionPreference = 'Stop'
$Python = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$NumbaCache = "C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\numba_cache\$($Commit.Substring(0, [Math]::Min(8, $Commit.Length)))"

function Get-Identity {
    $Head = (& git -C $Worktree rev-parse HEAD)
    $HeadOk = $LASTEXITCODE -eq 0
    $Status = (& git -C $Worktree status --porcelain --untracked-files=no)
    $StatusOk = $LASTEXITCODE -eq 0
    return [ordered]@{ head = if ($HeadOk) { [string]$Head.Trim() } else { $null }
        is_clean = if ($StatusOk) { -not $Status } else { $null }
        time = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') }
}

function Stop-Step([int]$Code, [string]$Reason) {
    Write-Host "STOP ($Code): $Reason"
    exit $Code
}

$Folder = Join-Path $Root "${Step}_a1"
$Done = Join-Path $Root "$Step.done"
$Failed = Join-Path $Root "$Step.failed.json"
foreach ($Path in @($Folder, $Done, $Failed)) {
    if (Test-Path -LiteralPath $Path) { Stop-Step 2 "$Path exists (every output path is new)" }
}
if ($Commit -notmatch '^[0-9a-f]{40}$') { Stop-Step 3 "commit $Commit is not a full sha" }
if ($P3HashSource -and $Batch -notin @('ed9_t8', 'ed8_t8')) { Stop-Step 3 "-P3HashSource belongs to ed9_t8 / ed8_t8" }
if ($Batch -in @('ed9_t8', 'ed8_t8') -and -not $P3HashSource) { Stop-Step 3 "$Batch needs -P3HashSource" }
$Start = Get-Identity
if ($Start.head -ne $Commit -or $Start.is_clean -ne $true) {
    Stop-Step 3 "worktree $Worktree HEAD $($Start.head) clean $($Start.is_clean), expected $Commit clean"
}
New-Item -ItemType Directory -Force -Path $Folder | Out-Null
New-Item -ItemType Directory -Force -Path $NumbaCache | Out-Null
$Rows = Join-Path $Folder "$Batch.jsonl"
$Arguments = @('-I', '-B', '04_scripts/04_hydraulic/coupled/run_v5.py', $Batch)
if ($JobsFile) { $Arguments += @('--jobs-file', $JobsFile) }
if ($P3HashSource) { $Arguments += @('--p3-hash-source', $P3HashSource) }
$Arguments += @('--out', $Rows, '--workers', "$Workers", '--mask', $MaskHex)
$env:NUMBA_CACHE_DIR = $NumbaCache
$Started = Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
Push-Location -LiteralPath $Worktree
try {
    & $Python @Arguments *> (Join-Path $Folder 'run_v5.log')
    $Code = $LASTEXITCODE
} finally {
    Pop-Location
    Remove-Item Env:NUMBA_CACHE_DIR -ErrorAction SilentlyContinue
}
$End = Get-Identity
if ($Code -ne 0) {
    [ordered]@{ step = $Step; batch = $Batch; run_v5_exit = $Code; started = $Started
        identity_start = $Start; identity_end = $End } | ConvertTo-Json -Depth 4 |
        Set-Content -LiteralPath $Failed -Encoding utf8
    Stop-Step 4 "run_v5 exit $Code (see $Folder\run_v5.log); no .done"
}
if ($End.head -ne $Commit -or $End.is_clean -ne $true) { Stop-Step 3 "identity at the end: $($End.head) clean $($End.is_clean); no .done" }
$Record = [ordered]@{ step = $Step; folder = $Folder; exit_code = 0; commit = $Commit
    started = $Started; done = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz')
    codes = [ordered]@{ identity_start = $Start; identity_end = $End; batch = $Batch
        invocation = 'python.exe -I -B'; python = $Python; numba_cache_dir = $NumbaCache
        mask = $MaskHex; workers = $Workers; jobs_file = $JobsFile; p3_hash_source = $P3HashSource }
    commands = @("$Python $($Arguments -join ' ')") }
$Record | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $Done -Encoding utf8
Write-Host "DONE $Step -> $Folder"
exit 0
