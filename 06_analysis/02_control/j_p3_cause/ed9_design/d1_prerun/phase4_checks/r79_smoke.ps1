# One-key r79 smoke of the edition 9 switch (R79_D1_BATCH) at the ed9-impl working tree.
param([Parameter(Mandatory)][string]$Batch, [Parameter(Mandatory)][string]$Setting,
    [Parameter(Mandatory)][string]$Out)
$ErrorActionPreference = 'Stop'
$Sp = 'C:\Users\jinbeom\AppData\Local\Temp\claude\63917d480778c1ba\c52f3f13-1809-41e7-8ed4-76fbbd933dd2\scratchpad\python-ed9impl'
$Wt = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-impl'
$KeysSource = 'C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\prelaunch_j9\ed5_inputs\l1_keys_12b.txt'
$Keys = "$Sp\one_key.txt"
if (-not (Test-Path -LiteralPath $Keys)) {
    (Get-Content -LiteralPath $KeysSource -TotalCount 1) | Set-Content -LiteralPath $Keys -Encoding utf8
}
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:NUMBA_CACHE_DIR = "$Sp\numba"
$env:R72_PATH = 'per_leg'; $env:LAS_T3_DG3_LAS = 'on'; $env:LAS_T3_DG3_K1 = 'on'; $env:LAS_T3_DG3_P3 = 'on'
$env:R79_V5_SETTING = $Setting; $env:R79_ROD_MODEL = 'plant_truth'
$env:R79_T4H_DIR = "$Out.t4h"
if ($Batch -ne 'none') { $env:R79_D1_BATCH = $Batch } else { Remove-Item Env:R79_D1_BATCH -ErrorAction SilentlyContinue }
Push-Location -LiteralPath $Wt
try {
    & C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe -I -B 04_scripts/04_hydraulic/coupled/las_t3_dg3.py $Wt run $Out --levels L1 --keys-file $Keys --workers 1 --affinity 0x0C00 *> "$Out.log"
    "exit $LASTEXITCODE"
} finally { Pop-Location }
