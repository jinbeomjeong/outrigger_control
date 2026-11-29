#Requires -Version 7.2
# 436.9 edition 9 r79 steps (user decision 2026-11-29): the ed9 versions of the edition 8
# run_steps_ed8\step_l1ref_ed8.ps1, step9_dg3_ed8.ps1 and step10b / step10c (12b VBKN0 / VBKN).
# Every run of the step is one las_t3_dg3.py run at the run commit C9'' with the r79 C-m batch
# switch R79_D1_BATCH (r79_sensor_screen), started together and waited for; one .done per step
# (common_r79_ed9.ps1, the step_ed9.ps1 family). No judge (T9'' judges the outputs).
#   -Step       l1ref | dg3 | 12b_vbkn0 | 12b_vbkn0_b4 | 12b_vbkn (the batch follows the step:
#               l1ref = ed9_l1ref, dg3 = ed9_12a, 12b_* = ed9_12b)
#   -Root       a NEW folder outside every worktree (the step folder <Root>\<Step>_a1)
#   -RunsFile   JSON list of runs: {label, setting, keys_file, keys_sha256, expected_keys,
#               levels, mask, workers [, rod_fault_plan]} (the templates beside this file;
#               setting VBN / VBN0 / VBKN / VBKN0; absolute paths). keys_sha256 and
#               expected_keys are checked before anything starts (audit audit_c9c M-6).
#   -DecisionFile / -DecisionSha256   the T-JR-12b decide record (audit M-3): required for
#               12b_vbkn (status decided) and 12b_vbkn0_b4 (status needs_b4), refused for the
#               other steps; its sha256, status, blocks and file time go into the .done, and
#               the runs must be exactly the decided blocks (labels VBKN_<block> /
#               VBKN0_<block>).
#   -Commit / -Worktree   the run commit and its clean worktree (asserted at the start and end)
# Run environment (the edition 8 Get-R79Environment): R79_V5_SETTING, R79_T4H_DIR = the run's
# own <label>_t4h, R79_ROD_MODEL = plant_truth, R72_PATH = per_leg, LAS_T3_DG3_LAS / K1 / P3 =
# on, R79_ROD_FAULT_PLAN when given, plus R79_D1_BATCH; NUMBA_CACHE_DIR outside the worktree.
# Each run's table goes into the .done (codes.runs[].environment).
# After the runs (audit M-4, Complete-R79Step): every output's meta.n_errors is 0 and its
# las_t3_dg3 sidecar is {batch, d1_median: true}; the .done d1_median is set only after that
# check (exit 4 otherwise).
# Exit: common_r79_ed9.ps1 (0 done, 2 an output exists, 3 identity / argument / input or a
# run that could not be started - the started ones are waited for first (audit R-4) -, 4 a run
# exited non-zero or an output failed the after-run check).
param([Parameter(Mandatory)][ValidateSet('l1ref', 'dg3', '12b_vbkn0', '12b_vbkn0_b4', '12b_vbkn')][string]$Step,
    [Parameter(Mandatory)][string]$Root, [Parameter(Mandatory)][string]$RunsFile,
    [Parameter(Mandatory)][string]$Commit, [Parameter(Mandatory)][string]$Worktree,
    [string]$DecisionFile = '', [string]$DecisionSha256 = '')
. "$PSScriptRoot\common_r79_ed9.ps1"

$BatchOfStep = @{ l1ref = 'ed9_l1ref'; dg3 = 'ed9_12a'; '12b_vbkn0' = 'ed9_12b'
    '12b_vbkn0_b4' = 'ed9_12b'; '12b_vbkn' = 'ed9_12b' }
$DecisionStatusOfStep = @{ '12b_vbkn' = 'decided'; '12b_vbkn0_b4' = 'needs_b4' }
$Batch = $BatchOfStep[$Step]
$Folder = Assert-NewStep $Root $Step
if (-not (Test-Path -LiteralPath $RunsFile)) { Stop-Step 3 "runs file $RunsFile missing" }
$Runs = @(Get-Content -Raw -LiteralPath $RunsFile | ConvertFrom-Json)
if (-not $Runs.Count) { Stop-Step 3 "no run in $RunsFile" }
Assert-RunsFile $Runs $Step
$Decision = Read-DecisionRecord $Step $DecisionStatusOfStep $DecisionFile $DecisionSha256 $Runs
$Start = Assert-StartIdentity $Commit $Worktree
New-Item -ItemType Directory -Force -Path $Folder | Out-Null
$NumbaCache = Get-NumbaCache $Commit
New-Item -ItemType Directory -Force -Path $NumbaCache | Out-Null
$Started = Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
$Variables = @('R79_V5_SETTING', 'R79_T4H_DIR', 'R79_ROD_MODEL', 'R72_PATH', 'LAS_T3_DG3_LAS',
    'LAS_T3_DG3_K1', 'LAS_T3_DG3_P3', 'R79_D1_BATCH', 'R79_ROD_FAULT_PLAN', 'NUMBA_CACHE_DIR')
$Processes = @()
$Records = @()
$StartError = $null
Push-Location -LiteralPath $Worktree
try {
    foreach ($Run in $Runs) {
        $Out = Join-Path $Folder "$($Run.label).json"
        $Environment = [ordered]@{ R79_V5_SETTING = $Run.setting; R79_T4H_DIR = (Join-Path $Folder "$($Run.label)_t4h")
            R79_ROD_MODEL = 'plant_truth'; R72_PATH = 'per_leg'; LAS_T3_DG3_LAS = 'on'
            LAS_T3_DG3_K1 = 'on'; LAS_T3_DG3_P3 = 'on'; R79_D1_BATCH = $Batch; NUMBA_CACHE_DIR = $NumbaCache }
        if ($Run.rod_fault_plan) { $Environment['R79_ROD_FAULT_PLAN'] = $Run.rod_fault_plan }
        foreach ($Name in $Variables) { Remove-Item "Env:$Name" -ErrorAction SilentlyContinue }
        foreach ($Name in $Environment.Keys) { Set-Item "Env:$Name" $Environment[$Name] }
        $Arguments = @('-I', '-B', "$Coupled/las_t3_dg3.py", $Worktree, 'run', $Out, '--levels', [string]$Run.levels,
            '--keys-file', $Run.keys_file, '--workers', [string]$Run.workers, '--affinity', $Run.mask)
        $Log = Join-Path $Folder "$($Run.label).log"
        $Quoted = @($Arguments | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } })
        try {
            $Process = Start-Process -FilePath $Python -ArgumentList $Quoted -NoNewWindow -PassThru `
                -RedirectStandardOutput $Log -RedirectStandardError "$Log.err"
        } catch {
            $StartError = "run $($Run.label) could not be started: $($_.Exception.Message)"
            break
        }
        $null = $Process.Handle  # keep the handle, so ExitCode is readable after the wait
        $Processes += $Process
        $Records += [ordered]@{ label = $Run.label; setting = $Run.setting; levels = [string]$Run.levels
            keys_file = $Run.keys_file; keys_sha256 = $Run.keys_sha256; expected_keys = [int]$Run.expected_keys
            rod_fault_plan = $Run.rod_fault_plan; mask = $Run.mask; workers = [int]$Run.workers
            environment = $Environment; command = "$Python $($Arguments -join ' ')" }
    }
} finally {
    foreach ($Name in $Variables) { Remove-Item "Env:$Name" -ErrorAction SilentlyContinue }
    Pop-Location
}
if ($Processes.Count) { $Processes | Wait-Process }
for ($Index = 0; $Index -lt $Processes.Count; $Index++) { $Records[$Index]['exit'] = $Processes[$Index].ExitCode }
if ($StartError) {
    Write-Failed $Root $Step @{ step = $Step; batch = $Batch; started = $Started; runs = $Records
        start_error = $StartError; identity_start = $Start; identity_end = (Get-Identity $Worktree) }
    Stop-Step 3 "$StartError (the $($Processes.Count) started run(s) were waited for); no .done"
}
$Failed = @($Records | Where-Object { $_.exit -ne 0 })
if ($Failed.Count) {
    Write-Failed $Root $Step @{ step = $Step; batch = $Batch; started = $Started; runs = $Records
        identity_start = $Start; identity_end = (Get-Identity $Worktree) }
    Stop-Step 4 "$($Failed.Count) run(s) exited non-zero (see $Folder\*.log); no .done"
}
$Codes = [ordered]@{ batch = $Batch; d1_median = $null; d1_median_source = 'every run sidecar (Complete-R79Step after-run check)'
    numba_cache_dir = $NumbaCache; runs = $Records }
if ($Decision) { $Codes['decision'] = $Decision }
Complete-R79Step $Root $Step $Folder $Commit $Worktree $Start $Started $Codes
exit 0
