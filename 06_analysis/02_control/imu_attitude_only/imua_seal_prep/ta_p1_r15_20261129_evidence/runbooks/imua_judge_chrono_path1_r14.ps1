#Requires -Version 7.2
# v5 paper A-type Chrono C-5 judgement, path 1 (rules draft r14 3.5, P1A r14). Base: the J-2c path 1
# script (j2c_path1_run_path1_ta_r14.ps1) with the same kind of changes, C-5 only:
#   range C-5 35 rows, row list imua_c5_manifest.json ([정의 A-11]); input = the A-type batch folder(s)
#   07_results/S9/batch_V5-IMUA-C5_<stamp>/ (filled in by the main session after the run); L2b row
#   folders by [정의 A-11] (the grader checks them); source check ([정의 A-5] / [A-10]) before the
#   runner judge and t45; runner judge and t45 made anew in TA on the A-type rows; t45 pairing basis =
#   this run's judge_C5.json and this script; output v5paper_imua/judge_<TA7>/chrono_path1.
# Not called (outside C-5 or record-only): C-1 .. C-4, C-6C7, C-8 (OC5 / fmin-time), compare_r3d,
# R3c / R3d sums checks, view_check, the R3 chrono_view folder.
# Run:  pwsh -NoProfile -File <this file> -Stage <name>|all
param([string]$Stage = 'all')
$ErrorActionPreference = 'Continue'
$PSNativeCommandUseErrorActionPreference = $false
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
Remove-Item Env:R4368_OC5_STATE -ErrorAction SilentlyContinue

$Root = 'C:\workspace\outrigger_control'
$Py = 'C:\ProgramData\miniforge3\envs\Chrono-dev\python.exe'
$TaShort = '<TA7>'
$TaFull = '<TA full>'
$RA = '<RA full>'   # --git-at-start of the A-type rows (the run commit)
$ToolRoot = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta'
$Seal = Join-Path $Root '06_analysis\02_control\verif_matrix\v5paper_imua'
$AllowedSrc = Join-Path $Seal 'allowed_src_changes.txt'; $AllowedSha = '<sealed sha256>'
$T45Prov = Join-Path $Seal 't45_provenance.json'; $T45ProvSha = '<sealed sha256>'
$Expected = Join-Path $Seal 'imua_expected_imu_sensor.json'; $ExpectedSha = '<sealed sha256>'
$Manifest = Join-Path $Seal 'imua_c5_manifest.json'; $ManifestSha = '<sealed sha256>'
$C5Batches = @('<batch_V5-IMUA-C5_stamp>')
foreach ($v in @($TaShort, $TaFull, $RA, $AllowedSha, $T45ProvSha, $ExpectedSha, $ManifestSha) + $C5Batches) {
    if ($v -like '<*') { Write-Output "placeholder left: $v"; exit 2 }
}
$Head = (& git -C $ToolRoot rev-parse HEAD).Trim()
if ($Head -ne $TaFull -or -not $TaFull.StartsWith($TaShort)) { Write-Output "S-12: TA worktree HEAD $Head is not $TaFull"; exit 2 }
$J = Join-Path $Seal "judge_$TaShort\chrono_path1"
$Pre = Join-Path $J 'pre'
$RJ = Join-Path $J 'runner_judge'
$T45Out = Join-Path $J 't45_C5.json'
$S9 = Join-Path $Root '07_results\S9'
$Judge = Join-Path $ToolRoot '04_scripts\02_chrono\chrono_rows_judge_4368.py'
$Grade = Join-Path $ToolRoot '04_scripts\02_chrono\chrono_bundle_grade_4368.py'
$P1 = Join-Path $ToolRoot '06_analysis\02_control\verif_matrix\scripts\resume4368_judge.py'
$T45 = Join-Path $ToolRoot '04_scripts\04_hydraulic\coupled\chrono_t45_replay.py'
# CPU placement: set by the main session from the compute-scheduler-expert table
Set-Location $Root
New-Item -ItemType Directory -Force -Path $J, $Pre, $RJ | Out-Null
$CodesFile = Join-Path $J 'exit_codes.json'
$Codes = if (Test-Path $CodesFile) { Get-Content $CodesFile -Raw | ConvertFrom-Json -AsHashtable } else { [ordered]@{} }

function Invoke-Step([string]$Id, [string[]]$Arguments, [string]$Exe = $Py) {
    $log = Join-Path $J "$Id.stdout.txt"
    & $Exe @Arguments 2>&1 | ForEach-Object { "$_" } | Set-Content -Path $log -Encoding utf8
    $Codes[$Id] = $LASTEXITCODE
    $Codes | ConvertTo-Json | Set-Content -Path $CodesFile -Encoding utf8
    Write-Output "[$Id] exit $LASTEXITCODE"
}
function Batch-Args() { $a = @(); foreach ($b in $C5Batches) { $a += @('--batch', (Join-Path $S9 $b)) }; return $a }
# CD-6 targets: the same case names as 436.8 (rules 3.5)
$T45Cases = @('K0V_top_fup3.5_Fs0', 'K0_top_fup3.2_Fs0', 'K0V_top_roll5.5_Fs0', 'K0_top_fdown3.2_Fs0',
    'K0V_top_fdown3.5_Fs0', 'E_G4_Fs8', 'K0_top_rpBop_Fs0', 'E_RE1bF_Fs0', 'E_RE1bF_Fs8', 'K8_top_rpB_Fs8',
    'S_top_fdown3.5_wika_Fs8', 'K8_top_fdown3.5_Fs8', 'K0V_top_fup3.5_Fs0_LS1', 'E_G4_Fs8_LS1',
    'E_RE1bF_Fs8_LS1', 'K0V_top_fup3.5_Fs0_LS4', 'E_G4_Fs8_LS4', 'E_RE1bF_Fs8_LS4')

if ($Stage -in 'all', 'seals') {
    Invoke-Step 'seals_rows_judge' @('-I', '-B', '-X', 'utf8', $Judge, 'seals')
    Invoke-Step 'seals_bundle_grade' @('-I', '-B', '-X', 'utf8', $Grade, 'seals')
}
if ($Stage -in 'all', 'source_check') {   # [정의 A-5] / [정의 A-10] before the runner judge and t45
    Invoke-Step 'source_check' @('-I', '-B', '-X', 'utf8', $P1, 'source-check', '--root', $ToolRoot,
        '--expect', $TaFull, '--allowed-src-changes', $AllowedSrc, '--allowed-src-changes-sha256', $AllowedSha,
        '--t45-provenance', $T45Prov, '--t45-provenance-sha256', $T45ProvSha, '--out', (Join-Path $J 'source_check.json'))
    if ($Codes['source_check'] -ne 0) { Write-Output "source-check exit $($Codes['source_check']): stop"; exit 2 }
}
if ($Stage -in 'all', 'rows_judge') {   # pass 1: row folders for the runner judges (A-type manifest)
    Invoke-Step 'pre_judge_C5' (@('-I', '-B', '-X', 'utf8', $Judge, 'judge', '--git-at-start', $RA,
        '--manifest', $Manifest, '--out', (Join-Path $Pre 'judge_C5.json')) + (Batch-Args))
}
if ($Stage -in 'all', 'runner_C5') {   # TA runner judges on the A-type L2b rows
    Invoke-Step 'runner_C5' @('-I', '-B', (Join-Path $J 'runner_judges_ta.py'), $Py, $ToolRoot, $Root,
        (Join-Path $Pre 'judge_C5.json'), 'C5', $RJ)
}
if ($Stage -in 'all', 'rows_judge') {   # pass 2: the row judge with the TA runner judge outputs
    Invoke-Step 'judge_C5' (@('-I', '-B', '-X', 'utf8', $Judge, 'judge', '--git-at-start', $RA,
        '--manifest', $Manifest, '--out', (Join-Path $J 'judge_C5.json'), '--runner-judge-dir', $RJ) + (Batch-Args))
}
if ($Stage -in 'all', 't45') {   # t45 made anew in TA on the A-type L2b rows (P-8 rebuilds the A-type settings)
    $judgeC5 = Get-Content (Join-Path $J 'judge_C5.json') -Raw | ConvertFrom-Json
    $folders = @($judgeC5.rows | Where-Object { $_.case -in $T45Cases } | ForEach-Object { $_.dir })
    Invoke-Step 't45_C5' (@('run', '-n', 'dynamics-dev', 'python', '-I', '-B', $T45, $T45Out) + $folders + @('--t5')) 'conda'
}
if ($Stage -in 'all', 'grade_C5') {   # --tag-mode imua with the [정의 A-6] sealed inputs
    $refSha = (Get-FileHash -Algorithm SHA256 (Join-Path $J 'judge_C5.json')).Hash.ToLower()
    Set-Content -Path (Join-Path $J 't45_pairing_basis.txt') -Encoding utf8 -Value @(
        "judge_C5.json $refSha", "cases_script $((Get-FileHash -Algorithm SHA256 $PSCommandPath).Hash.ToLower())")
    Invoke-Step 'bundle_C5' (@('-I', '-B', '-X', 'utf8', $Grade, 'grade', '--bundle', 'C-5', '--git-at-start', $RA,
        '--out', (Join-Path $J 'bundle_C5.json')) + (Batch-Args) + @('--rows-judge', (Join-Path $J 'judge_C5.json'),
        '--runner-judge-dir', $RJ, '--t45', $T45Out, '--t45-reference-judge', (Join-Path $J 'judge_C5.json'),
        '--t45-reference-sha256', $refSha, '--t45-cases-script', $PSCommandPath,
        '--tag-mode', 'imua', '--imu-sensor-expected', $Expected, '--imu-sensor-expected-sha256', $ExpectedSha,
        '--manifest', $Manifest, '--manifest-sha256', $ManifestSha))
}
if ($Stage -in 'all', 'k1view') {   # 4.2 record check and 7.2 K1 classes of the A-type C-5 rows ([정의 A-12] (다))
    $chrono = @($C5Batches | ForEach-Object { Join-Path $S9 $_ })
    Invoke-Step 'k1_class_view' (@('-I', '-B', '-X', 'utf8', $P1, 'k1-class', '--chrono') + $chrono +
        @('--out', (Join-Path $J 'k1_classification_7_2_view.json'), '--tag-mode', 'imua'))
    Invoke-Step 'record_check_view' (@('-I', '-B', '-X', 'utf8', $P1, 'record-check', '--chrono') + $chrono +
        @('--out', (Join-Path $J 'record_check_chrono_view.json'), '--tag-mode', 'imua'))
}
Write-Output "stage $Stage done"
