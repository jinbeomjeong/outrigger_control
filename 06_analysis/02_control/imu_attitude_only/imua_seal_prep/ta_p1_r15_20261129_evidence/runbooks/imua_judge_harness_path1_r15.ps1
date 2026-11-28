param([string]$Only = '')
# v5 paper A-type harness judgement, path 1 (rules draft r15 3.5, P1A r15). Placeholders (__*__) are
# filled by the main session when TA / RA / the A-type runner exist; the guard refuses to run before.
# Base: the J-2 path 1 script (rev26b run 2 + 3.2 changes 1/2/5/6) with the 3.5 changes only:
#   (a) the judging subcommands get --tag-mode imua; (b) inputs = the 2.1 A-type locations and the
#   [정의 A-6] sealed inputs with their sha256; (c) only the [정의 A-4] subcommands, record-only ones
#   not called (list at the end); (d) output = v5paper_imua/judge_<TA7>/harness_path1; (e) G-3 =
#   [정의 A-13] (this path's 436.8 R4 H-11 output), [정의 A-12] (가) anchors not called, (나) run
#   identity gates on the A-type runner folder with RA, (다) the other gates on the A-type lines.
$ErrorActionPreference = 'Continue'
Set-Location C:\workspace\outrigger_control
$M4 = '__TA_FULL__'   # TA (head-check --expect / --r4)
$R4 = '__TA_FULL__'
$RA = '__RA_FULL__'   # A-type run commit (2.1, [정의 A-12] (나) base commit)
$RaWt = '__RA_WORKTREE__'   # the locked RA worktree the A-type runner used (import-check --root)
$Runner = '__IMUA_RUNNER_DIR__'   # A-type harness runner folder (2 runner requirement, [정의 A-12] (나))
$Steps = '__IMUA_STEPS_JSON__'    # the runner's steps file (436.8 form: csched/steps_s1/steps_h2.json)
$ExpectedSha = '__SEALED_SHA_imua_expected_imu_sensor__'
$AllowedSha = '__SEALED_SHA_allowed_src_changes__'
$Py = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$PyDev = 'C:\ProgramData\miniforge3\envs\python-dev\python.exe'
$env:MKL_THREADING_LAYER = 'TBB'; $env:PYTHONDONTWRITEBYTECODE = '1'; $env:PYTHONIOENCODING = 'utf-8'
foreach ($n in 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS') { Set-Item "env:$n" '1' }
foreach ($v in $M4, $RA, $RaWt, $Runner, $Steps, $ExpectedSha, $AllowedSha) {
    if ($v -like '__*__') { throw "placeholder left: $v" }
}
$RA7 = $RA.Substring(0, 7)
$Out = "06_analysis/02_control/verif_matrix/v5paper_imua/judge_$($M4.Substring(0, 7))/harness_path1"   # (d)
$Log = "$Out/logs"; New-Item -ItemType Directory -Force $Log | Out-Null
$H1 = "06_analysis/02_control/verif_matrix/v5paper_imua/run_$RA7/h1_d1.jsonl"   # (b) 2.1 H-1
$Imua = "06_analysis/02_control/v5_rerun/imua_$RA7"                              # (b) 2.1 H-3 / H-4
$Seal = '06_analysis/02_control/verif_matrix/v5paper_imua'
$Expected = "$Seal/imua_expected_imu_sensor.json"                               # (b) [정의 A-6]
$Allowed = "$Seal/allowed_src_changes.txt"
$G3 = '06_analysis/02_control/verif_matrix/v5_resume_4368/judge_932f1fb/harness_path1/h11.json'   # (e) [정의 A-13]
$Judge = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta\06_analysis\02_control\verif_matrix\scripts\resume4368_judge.py'
$Co = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta\04_scripts\04_hydraulic\coupled'
$Mode = @('--tag-mode', 'imua')
$Layout = @('--imua-h1', $H1, '--imua-rerun-dir', $Imua)
$Path1Files = @(
    '04_scripts/04_hydraulic/coupled/judge_stage1_4368.py',
    '04_scripts/04_hydraulic/coupled/judge4368_common.py',
    '04_scripts/04_hydraulic/coupled/u3_judge_4368.py',
    '04_scripts/04_hydraulic/coupled/h8_noise_judge_4368.py',
    '04_scripts/04_hydraulic/coupled/h6_judge_4368.py',
    '04_scripts/04_hydraulic/coupled/README_judges_4368.md',
    '04_scripts/04_hydraulic/coupled/imua_judge_mode.py',
    '06_analysis/02_control/verif_matrix/scripts/resume4368_judge.py',
    '05_tests/unit/test_judges_4368.py',
    '05_tests/unit/test_judges_4368_h6_h8.py',
    '05_tests/unit/test_resume4368.py',
    '05_tests/unit/test_resume4368_rev1.py',
    '05_tests/unit/test_resume4368_rev16.py', '05_tests/unit/test_resume4368_supplement4.py',
    '05_tests/unit/test_resume4368_supplement5.py', '05_tests/unit/test_imua_ta_path1.py'
)
# [정의 A-12] (나): the 436.8 sidecar checker (preserved copy, outside the R4 blobs) on the A-type
# output folders with RA as the commit
$FirstSidecars = '06_analysis/02_control/verif_matrix/v5_resume_4368/judge_932f1fb/_fixed/tools/sidecars_b9f5707.py'

function Invoke-Logged([string]$Name, [string]$Interpreter, [string[]]$Arguments, [switch]$Always) {
    if (-not $Always -and $Only -and ($Only -split ',') -notcontains $Name) { return $null }
    $t0 = Get-Date
    & $Interpreter -I -B @Arguments > "$Log/$Name.out.txt" 2> "$Log/$Name.err.txt"
    $rc = $LASTEXITCODE
    Add-Content "$Log/rc.tsv" "$Name`t$rc`t$([math]::Round(((Get-Date) - $t0).TotalSeconds, 1))`t$($t0.ToString('MM-dd HH:mm:ss'))"
    return $rc
}
$U3Files = @(Get-ChildItem $Imua -Filter 'u3_*.json' | Sort-Object Name | ForEach-Object { "$Imua/$($_.Name)" })
$U6Files = @(Get-ChildItem $Imua -Filter 'u6_*.json' | Sort-Object Name | ForEach-Object { "$Imua/$($_.Name)" })
if ($U3Files.Count -ne 18 -or $U6Files.Count -ne 4) { throw "S-15: u3 $($U3Files.Count) (18), u6 $($U6Files.Count) (4)" }
$All = @($H1) + $U3Files + $U6Files
function Assert-CleanTree([string]$When) {   # kept from the J-2 base (3.2 Q-U15: the main session cleans first)
    $dirty = @(git status --porcelain --untracked-files=no)
    if ($LASTEXITCODE -ne 0 -or $dirty.Count -ne 0) { throw "tracked work tree not clean at the ${When}" }
}
Assert-CleanTree 'start'
# [정의 A-13] (r15): the sha256 of the G-3 input file used
"$((Get-FileHash -Algorithm SHA256 $G3).Hash.ToLower())  $G3" | Set-Content -Encoding utf8NoBOM "$Out/g3_input_sha256.txt"
Add-Content "$Log/rc.tsv" "RUNSTART`t0`t0`t$((Get-Date).ToString('MM-dd HH:mm:ss'))"

# --- gates (any finding stops before judging)
$rc = Invoke-Logged 'head_check' $Py (@($Judge, 'head-check', '--expect', $M4, '--r4', $R4, '--files') + $Path1Files +
    @('--allowed-src-changes', $Allowed, '--allowed-src-changes-sha256', $AllowedSha, '--out', "$Out/head_check.json") + $Mode) -Always
if ($rc -ne 0) { throw "head-check exit ${rc}: S-12 / S-11 stop, nothing judged" }
$rc = Invoke-Logged 'r4_inputs' $Py (@($Judge, 'r4-inputs', '--root', '.') + $Layout + @('--imu-sensor-expected', $Expected,
    '--imu-sensor-expected-sha256', $ExpectedSha, '--out', "$Out/r4_inputs.json") + $Mode) -Always
if ($rc -ne 0) { throw "r4-inputs exit ${rc}: S-15 / S-2 stop ([정의 A-2] / [A-3]), nothing judged" }

# --- [정의 A-12] (나): run identity gates of the A-type runner folder (base commit RA)
Invoke-Logged 'log_errors' $PyDev @('C:\Users\jinbeom\.claude\tools\verif\log_errors.py',
    "$Runner/logs", '--out', "$Out/log_errors_runner.json", '--format', 'json') | Out-Null
Invoke-Logged 'import_check' $Py (@($Judge, 'import-check', '--steps', $Steps, '--root', $RaWt, '--out', "$Out/import_check.json") + $Mode) | Out-Null
Invoke-Logged 'overlap_steps' $Py (@($Judge, 'overlap', '--steps', $Steps, '--out', "$Out/overlap_steps.json") + $Mode) | Out-Null
if (-not (Test-Path $FirstSidecars)) { throw "sidecars copy missing: $FirstSidecars" }
foreach ($pair in @(@('sidecars_h1', (Split-Path $H1)), @('sidecars_rerun', $Imua))) {
    $ids = @(Get-ChildItem $pair[1] -Recurse -Filter '*.identity.json')
    if ($ids.Count -eq 0) { throw "no *.identity.json under $($pair[1]): sidecar check would be empty" }
    Invoke-Logged $pair[0] $PyDev @($FirstSidecars, $pair[1], $RA, "$Out/$($pair[0]).json") | Out-Null
}
Invoke-Logged 'appendix_a' $Py (@($Judge, 'appendix-a', '--out', "$Out/appendix_a.json") + $Mode) | Out-Null

# --- [정의 A-12] (다): the gates that do not lean on the anchors, on the A-type lines
Invoke-Logged 'family_table' $Py @("$Co/resume_k1_family.py", "$Out/family_table.json", '--data-root', '.') | Out-Null
Invoke-Logged 'record_check' $Py (@($Judge, 'record-check', '--harness') + $All + @('--out', "$Out/record_check.json") + $Mode) | Out-Null
Invoke-Logged 'k1_class' $Py (@($Judge, 'k1-class', '--harness') + $All + @('--family-table', "$Out/family_table.json",
    '--out', "$Out/k1_class.json") + $Mode) | Out-Null   # no --anchor-map: [정의 A-12] (가)
Invoke-Logged 'r4_lists' $Py (@($Judge, 'r4-lists', '--root', '.', '--family-table', "$Out/family_table.json") + $Layout +
    @('--out', "$Out/r4_lists.json") + $Mode) | Out-Null

# --- bundles H-1 / H-3 / H-4 (+ IND_LAS record)
Invoke-Logged 'd1_judge' $Py @("$Co/d1_judge_4368.py", '--out', "$Out/d1_judge.json", '--h1', $H1,
    '--regraded', "$Out/h1_d1_regraded.jsonl") | Out-Null   # no --select-out: H-2 selection is a record ([정의 A-4])
Invoke-Logged 'u3_judge' $Py @("$Co/u3_judge_4368.py", '--out', "$Out/u3_judge.json", '--u3-dir', $Imua,
    '--v4-dir', '06_analysis/02_control/s9', '--h1-d1', $H1, '--g3', $G3,
    '--tag-mode', 'imua', '--imu-sensor-expected', $Expected, '--imu-sensor-expected-sha256', $ExpectedSha) | Out-Null
Invoke-Logged 'ind_las' $Py (@($Judge, 'ind-las', '--harness') + $U6Files + @('--out', "$Out/ind_las.json") + $Mode) | Out-Null
# Not called ([정의 A-4] / 3.5 (c) / 3.3.2):
#   outside the scope: h11, x16-records, h12 + t4h_replay (Q-U3), jp-reuse, u9 / h8 / h6 / dg3 / keyset /
#     stage1 / grid-* / family-* / reagg-items (the tool refuses most of them in imua mode: exit 2)
#   record-only in 436.8: key-map (RD-5 draft), item-list (RD-13 fixed lists), stroke-exposure (RV1-10 j),
#     d1_select (--select-out, H-2), u3_judge_k1 and --k1-report (R5-A2 record-only copy)
#   [정의 A-12] (가): anchor-map, k1-class --anchor-map (the tool refuses both in imua mode)

Get-ChildItem $Out -Recurse -File | Where-Object { $_.Name -ne 'sha256_manifest.txt' -and $_.DirectoryName -notlike '*\logs' } |
    Get-FileHash -Algorithm SHA256 |
    ForEach-Object { "$($_.Hash.ToLower())  $($_.Path.Substring((Resolve-Path $Out).Path.Length + 1))" } |
    Set-Content -Encoding utf8NoBOM "$Out/sha256_manifest.txt"
Add-Content "$Log/rc.tsv" "ALLDONE`t0`t0`t$((Get-Date).ToString('MM-dd HH:mm:ss'))"
Assert-CleanTree 'end'
$rows = @(Get-Content "$Log/rc.tsv")
$start = ($rows | Select-String -Pattern '^RUNSTART' | Select-Object -Last 1).LineNumber
$failed = @($rows[$start..($rows.Count - 1)] | Where-Object { ($_ -split "`t")[1] -ne '0' })
if ($failed.Count -gt 0) { $failed | ForEach-Object { Write-Output "  $_" }; exit 1 }
exit 0
