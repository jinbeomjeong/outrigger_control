#Requires -Version 7.2
# 436.9 edition 9 step 12b_plan (user decision 2026-11-29): the ed9 version of
# run_steps_ed8\step10a_plan_ed8.ps1 - jp3_12b_plan.py --edition 8 (arms VBKN0 / VBKN, seeds
# 50 .. 53 with the +10 rule; the edition 9 arms have the same names) at the run commit C9'',
# into <Root>\12b_plan_a1\x11, with a .done that records selection_sha256 (the 12b judge
# checks selection.json against it). A planning tool, not a judge.
#   -NoiseFile      the fixed noise file of the edition 8 step (FIXED_INPUTS NOISE_VB_SHA256)
#   -AnalysisRoot   the scan root (the main checkout's 06_analysis)
#   -ScanExtra      extra scan folders (the edition 8 step: <worktree>\05_tests, <main>\05_tests)
#   -ScanKeysFile   c92_keys.txt / c93_keys.txt of the edition 8 step
#   -ScanRequired   the required scan roots (the edition 8 list + the edition 9 outputs,
#                   spec v9 draft 8: ed9_design\r3_runs*, the edition 9 step 4 .. 8 outputs)
# Exit: common_r79_ed9.ps1 (0 done, 2 an output exists, 3 identity / argument, 4 the tool failed;
# the tool's own 2 = not usable is reported as 4 with its code in 12b_plan.failed.json).
param([Parameter(Mandatory)][string]$Root, [Parameter(Mandatory)][string]$Commit,
    [Parameter(Mandatory)][string]$Worktree, [Parameter(Mandatory)][string]$NoiseFile,
    [Parameter(Mandatory)][string]$AnalysisRoot, [string[]]$ScanExtra = @(),
    [Parameter(Mandatory)][string[]]$ScanKeysFile, [Parameter(Mandatory)][string[]]$ScanRequired)
. "$PSScriptRoot\common_r79_ed9.ps1"

$Step = '12b_plan'
$Folder = Assert-NewStep $Root $Step
foreach ($Path in @($NoiseFile, $AnalysisRoot) + $ScanKeysFile + $ScanRequired + $ScanExtra) {
    if (-not (Test-Path -LiteralPath $Path)) { Stop-Step 3 "input $Path missing" }
}
$Start = Assert-StartIdentity $Commit $Worktree
New-Item -ItemType Directory -Force -Path $Folder | Out-Null
$PlanDir = Join-Path $Folder 'x11'
$Arguments = @('-I', '-B', "$Coupled/jp3_12b_plan.py", '--noise', $NoiseFile, '--scan-root', $AnalysisRoot,
    '--out-dir', $PlanDir, '--edition', '8')
foreach ($Path in $ScanExtra) { $Arguments += @('--scan-extra', $Path) }
foreach ($Path in $ScanKeysFile) { $Arguments += @('--scan-keys-file', $Path) }
foreach ($Path in $ScanRequired) { $Arguments += @('--scan-required', $Path) }
$Started = Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
$env:NUMBA_CACHE_DIR = Get-NumbaCache $Commit
Push-Location -LiteralPath $Worktree
try {
    & $Python @Arguments *> (Join-Path $Folder 'plan.log')
    $Code = $LASTEXITCODE
} finally {
    Pop-Location
    Remove-Item Env:NUMBA_CACHE_DIR -ErrorAction SilentlyContinue
}
if ($Code -ne 0) {
    Write-Failed $Root $Step @{ step = $Step; tool_exit = $Code; started = $Started; identity_start = $Start }
    Stop-Step 4 "jp3_12b_plan.py exit $Code (see $Folder\plan.log); no .done"
}
$Selection = Join-Path $PlanDir 'selection.json'
if (-not (Test-Path -LiteralPath $Selection)) { Stop-Step 3 "$Selection was not written; no .done" }
Complete-R79Step $Root $Step $Folder $Commit $Worktree $Start $Started ([ordered]@{
        selection_file = $Selection
        selection_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $Selection).Hash.ToLower()
        command = "$Python $($Arguments -join ' ')" })
exit 0
