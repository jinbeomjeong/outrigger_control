param([string]$Only = '')
# v5 paper A-type harness judgement, path 1 (rules draft r12 3.5) - DRAFT with blanks, NOT RUNNABLE.
# Base: the J-2 path 1 script (j2_path1_run_judgement_path1_ta.ps1) with the 3.5 changes only:
#   (a) every judging subcommand gets --tag-mode imua (+ --imu-sensor-expected where it reads
#       lines), (b) inputs = the 2.1 A-type locations, (c) only the [정의 A-4] subcommands are
#       called (fixed list below), (d) output = v5paper_imua/judge_<TA7>/harness_path1.
# Every <BLANK ...> must be decided (rules author / main session) before this file is fixed;
# the guard below refuses to run while one is left.
$ErrorActionPreference = 'Continue'
Set-Location C:\workspace\outrigger_control
$M4 = '__TA_FULL__'   # TA (head-check --expect / --r4)
$R4 = '__TA_FULL__'
$RA7 = '__RA7__'      # 2.1: A-type run commit short hash
$Py = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$env:MKL_THREADING_LAYER = 'TBB'; $env:PYTHONDONTWRITEBYTECODE = '1'; $env:PYTHONIOENCODING = 'utf-8'
foreach ($n in 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS') { Set-Item "env:$n" '1' }
foreach ($v in $M4, $RA7) { if ($v -like '__*') { throw "placeholder left: $v" } }
$Blanks = @(Select-String -Path $PSCommandPath -Pattern '<BLANK' -SimpleMatch | Where-Object { $_.Line -notmatch 'Select-String' })
if ($Blanks.Count -gt 0) { throw "draft blanks left: $($Blanks.Count)" }
$Out = "06_analysis/02_control/verif_matrix/v5paper_imua/judge_$($M4.Substring(0, 7))/harness_path1"   # (d)
$Log = "$Out/logs"; New-Item -ItemType Directory -Force $Log | Out-Null
$H1 = "06_analysis/02_control/verif_matrix/v5paper_imua/run_$RA7/h1_d1.jsonl"   # (b) 2.1 H-1
$Imua = "06_analysis/02_control/v5_rerun/imua_$RA7"                              # (b) 2.1 H-3 / H-4
$Expected = '06_analysis/02_control/verif_matrix/v5paper_imua/imua_expected_imu_sensor.json'
$Allowed = '06_analysis/02_control/verif_matrix/v5paper_imua/allowed_src_changes.txt'
$Judge = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta\06_analysis\02_control\verif_matrix\scripts\resume4368_judge.py'
$Co = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta\04_scripts\04_hydraulic\coupled'
$Mode = @('--tag-mode', 'imua')
$Layout = @('--imua-h1', $H1, '--imua-rerun-dir', $Imua)
$Path1Files = @('<BLANK: the TA path 1 allow-list of J-2, plus 04_scripts/04_hydraulic/coupled/imua_judge_mode.py>')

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
function Assert-CleanTree([string]$When) {   # kept from the J-2 base (pre-run audit A-4)
    $dirty = @(git status --porcelain --untracked-files=no)
    if ($LASTEXITCODE -ne 0 -or $dirty.Count -ne 0) { throw "tracked work tree not clean at the ${When}" }
}
Assert-CleanTree 'start'
Add-Content "$Log/rc.tsv" "RUNSTART`t0`t0`t$((Get-Date).ToString('MM-dd HH:mm:ss'))"

# --- gates (any finding stops before judging)
$rc = Invoke-Logged 'head_check' $Py (@($Judge, 'head-check', '--expect', $M4, '--r4', $R4, '--files') + $Path1Files +
    @('--allowed-src-changes', $Allowed, '--out', "$Out/head_check.json") + $Mode) -Always
if ($rc -ne 0) { throw "head-check exit ${rc}: S-12 / S-11 stop, nothing judged" }
$rc = Invoke-Logged 'r4_inputs' $Py (@($Judge, 'r4-inputs', '--root', '.') + $Layout + @('--imu-sensor-expected', $Expected,
    '--out', "$Out/r4_inputs.json") + $Mode) -Always
if ($rc -ne 0) { throw "r4-inputs exit ${rc}: S-15 / S-2 stop ([정의 A-2] / [A-3]), nothing judged" }

# --- fixed lists of the A-type scope
Invoke-Logged 'key_map' $Py (@($Judge, 'key-map', '--out', "$Out/key_map.json") + $Mode) | Out-Null
Invoke-Logged 'item_list' $Py (@($Judge, 'item-list', '--out-dir', "$Out/items", '--out', "$Out/item_list.json") + $Mode) | Out-Null
Invoke-Logged 'appendix_a' $Py (@($Judge, 'appendix-a', '--out', "$Out/appendix_a.json") + $Mode) | Out-Null
Invoke-Logged 'family_table' $Py @("$Co/resume_k1_family.py", "$Out/family_table.json", '--data-root', '.') | Out-Null
Invoke-Logged 'record_check' $Py (@($Judge, 'record-check', '--harness') + $All + @('--out', "$Out/record_check.json") + $Mode) | Out-Null
# <BLANK: anchor-map / k1-class --anchor-map: the RV1-5 P-1 / P-2 bit anchors are 436.8 command hashes; keep, drop or replace for A-type lines?>
Invoke-Logged 'k1_class' $Py (@($Judge, 'k1-class', '--harness') + $All + @('--family-table', "$Out/family_table.json",
    '--out', "$Out/k1_class.json") + $Mode) | Out-Null
Invoke-Logged 'r4_lists' $Py (@($Judge, 'r4-lists', '--root', '.', '--family-table', "$Out/family_table.json") + $Layout +
    @('--out', "$Out/r4_lists.json") + $Mode) | Out-Null

# --- bundles H-1 / H-3 / H-4 (+ IND_LAS record)
Invoke-Logged 'd1_judge' $Py @("$Co/d1_judge_4368.py", '--out', "$Out/d1_judge.json", '--h1', $H1,
    '--regraded', "$Out/h1_d1_regraded.jsonl", '--select-out', "$Out/h2_select.json") | Out-Null
Invoke-Logged 'u3_judge' $Py @("$Co/u3_judge_4368.py", '--out', "$Out/u3_judge.json", '--u3-dir', $Imua,
    '--v4-dir', '06_analysis/02_control/s9', '--h1-d1', $H1, '--g3', '<BLANK: G-3 record for A-type (H-11 is outside the A-type scope)>',
    '--tag-mode', 'imua', '--imu-sensor-expected', $Expected) | Out-Null
Invoke-Logged 'ind_las' $Py (@($Judge, 'ind-las', '--harness') + $U6Files + @('--out', "$Out/ind_las.json") + $Mode) | Out-Null
foreach ($b in @(@('H-1', @($H1)), @('H-3', $U3Files), @('H-4', $U6Files))) {
    Invoke-Logged "stroke_$($b[0])" $Py (@($Judge, 'stroke-exposure', '--bundle', $b[0], '--harness') + $b[1] +
        @('--out', "$Out/stroke_$($b[0]).json") + $Mode) | Out-Null
}
# Not called ([정의 A-4] / 3.5 (c)): u3_judge_k1 (record-only, no imua mode, rules 7.1), h11, x16-records,
# h12 + t4h_replay (Q-U3), jp-reuse, u9 / h8 / h6 / dg3 / keyset / stage1 / grid-* / family-* / reagg,
# stroke H-5 .. H-10. <BLANK: log_errors / import-check / overlap / sidecars on the A-type runner folder?>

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
