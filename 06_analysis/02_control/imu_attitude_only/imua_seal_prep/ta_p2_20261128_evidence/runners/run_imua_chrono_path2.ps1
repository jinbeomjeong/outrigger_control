# DRAFT - NOT RUN. v5 paper A-type C-5 Chrono judgement, path 2 (rules draft r11 3.5 "Chrono": the J-2c path 2
# runner + the same kind of changes as the harness one): (a) --tag-mode imua + --imua-expected on p2_4368 chrono,
# p2_chrono judge C-5 and p2_t45; (b) inputs = the A-type C-5 batches (2.1: 07_results\S9\batch_V5-IMUA-C5_<stamp>,
# L2b rows by R7-5 from the case logs); (c) only C-5 ([정의 A-4]); (d) output v5paper_imua\judge_<TA7>\chrono_path2.
# Dropped from the J-2c runner (outside [정의 A-4] or 436.8-only reuse): R3c / R3d list checks, C-1..C-4 / C-6C7 /
# C-8 bundles, E-7, G-S load, oc5k, openloop, K-10 vs R3d and the C-1..C-3 grade check.
# Placeholders (filled by fill_runner.py): TA7, TA_FULL, RA_FULL, C5_BATCH (one or more batch folder names) in angle
# brackets below; the script stops if one is left.
# Exit codes: 2 = stopped before judging (placeholders, HEAD not TA, CD-2 (1) code check, L2b folder count);
# 0 = the steps ran (findings are in the outputs; the judgement reads them).
$ErrorActionPreference = 'Continue'
$TA7 = '<TA7>'
$TA_FULL = '<TA_FULL>'
$RA = '<RA_FULL>'
$C5_BATCHES = @('<C5_BATCH>')
foreach ($v in @($TA7, $TA_FULL, $RA) + $C5_BATCHES) { if ($v -like '<*') { Write-Error "placeholder left: $v"; exit 2 } }
$repo = 'C:\workspace\outrigger_control'
$WT = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta'
$AllowedSrc = 'C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5paper_imua\allowed_src_changes.txt'
$Expected = 'C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5paper_imua\imua_expected_imu_sensor.json'
$R2 = 'b9f5707d7f3f7a26230b25f4edbc1fec587ca612'
$OUT = "$repo\06_analysis\02_control\verif_matrix\v5paper_imua\judge_$TA7\chrono_path2"
$LOGS = "$OUT\logs"
$S8C = "$OUT\s8c"
$pc = "$WT\06_analysis\02_control\verif_matrix\v5_resume_4368\path2_chrono"
$t = "$WT\06_analysis\02_control\verif_matrix\v5_resume_4368\path2\p2_4368.py"
$s9 = "$repo\07_results\S9"
$man = "$WT\06_analysis\02_control\verif_matrix\v5_resume_4368\chrono_rows_manifest.json"   # W file (R9-4)
$conda = 'C:\ProgramData\miniforge3\Scripts\conda.exe'
$py = @('run', '-n', 'dynamics-dev', 'python', '-I', '-B')
$chrono_py = 'C:\ProgramData\miniforge3\envs\Chrono-dev\python.exe'
$JUDGE_CODE = @('03_src', '04_scripts/02_chrono/run_S8C.py', '04_scripts/02_chrono/run_S6C.py')   # CD-2 (1)
$C5_L2B_ROWS = 24
$ImuaArgs = @('--tag-mode', 'imua', '--imua-expected', $Expected)
$log = "$OUT\run_imua_chrono_path2.log"
if (Test-Path $OUT) { Write-Error "output folder exists: $OUT"; exit 2 }
if (-not $PSCommandPath) { Write-Error 'run this as a script file (pwsh -File), not pasted'; exit 2 }
New-Item -ItemType Directory -Force $OUT, $LOGS, $S8C | Out-Null
Copy-Item -LiteralPath $PSCommandPath "$OUT\run_imua_chrono_path2.ps1"
"script $PSCommandPath sha256 $((Get-FileHash -Algorithm SHA256 -LiteralPath $PSCommandPath).Hash.ToLower())" |
  Tee-Object -FilePath $log -Append | Out-Host

function Run($name, [string[]]$a) {
  $out = & $conda @py @a 2>&1
  $rc = $LASTEXITCODE
  $safe = $name -replace '[^A-Za-z0-9_.-]', '_'
  $out | Set-Content -Encoding utf8NoBOM "$LOGS\$safe.txt"
  $last = ($out | Select-Object -Last 1)
  "[$((Get-Date).ToString('s'))] $name exit=$rc :: $last" | Tee-Object -FilePath $log -Append | Out-Host
  return $rc
}

function Run-Judge($name, [string[]]$a) {
  Push-Location $WT
  try { $out = & $chrono_py -I -B @a 2>&1; $rc = $LASTEXITCODE } finally { Pop-Location }
  $safe = $name -replace '[^A-Za-z0-9_.-]', '_'
  $out | Set-Content -Encoding utf8NoBOM "$LOGS\$safe.txt"
  $last = ($out | Select-Object -Last 1)
  "[$((Get-Date).ToString('s'))] $name exit=$rc :: $last" | Tee-Object -FilePath $log -Append | Out-Host
  return $rc
}

# HEAD of the tool checkout = TA (RD-1 5 replacement, r11 3.1)
"TA HEAD $(git -C $WT rev-parse HEAD) (expected $TA_FULL)" | Tee-Object -FilePath $log -Append
if ((git -C $WT rev-parse HEAD).Trim() -ne $TA_FULL) { 'S-12: checkout is not TA' | Tee-Object -FilePath $log -Append; exit 2 }
# CD-2 (1): the 03_src part of the judge-code diff against R2 = allowed_src_changes.txt; other judge paths stop
$jall = @(git -C $WT diff --name-only $R2 -- @JUDGE_CODE)
$jsrc = @($jall | Where-Object { $_ -like '03_src/*' } | Sort-Object -CaseSensitive)
$allowedSrcList = @(if (Test-Path -LiteralPath $AllowedSrc -PathType Leaf) { Get-Content -LiteralPath $AllowedSrc -Encoding utf8 | Where-Object { $_ -like '03_src/*' } | Sort-Object -CaseSensitive })
$jdiff = @($jall | Where-Object { $_ -notlike '03_src/*' })
if (($jsrc -join "`n") -ne ($allowedSrcList -join "`n")) { $jdiff += '03_src differs from allowed_src_changes.txt' }
"[$((Get-Date).ToString('s'))] CD-2 (1) judge code vs $R2 beyond the allowed list: $(if ($jdiff.Count) { 'S-11 ' + ($jdiff -join ', ') } else { 'none' })" |
  Tee-Object -FilePath $log -Append | Out-Host
if ($jdiff.Count) { exit 2 }

$p = [Diagnostics.Process]::GetCurrentProcess(); $old = $p.ProcessorAffinity
try {
  $p.ProcessorAffinity = [IntPtr]0xFF00
  # 1. seals (path2_chrono, p2_4368)
  Run '01_p2_chrono_seal' @("$pc\p2_chrono.py", 'seal') | Out-Null
  Run '01b_p2_4368_seal' @($t, '--repo', $WT, '--out', "$OUT\p2h_seal.json", 'seal') | Out-Null
  # 2. 436.8 layer of the A-type C-5 rows (imua: tags _IMUA, imu_sensor = chrono_c2, C-5 only, 35 rows); its rows
  #    give the L2b row folders (R7-5) for the original judge and the T4 / T5 replay
  $ba = @(); foreach ($bn in $C5_BATCHES) { $ba += @('--batch', "$s9\$bn") }
  Run '02_p2_4368_chrono_imua' (@($t, '--repo', $WT, '--data-root', $repo, '--out', "$OUT\p2h_chrono.json") + $ImuaArgs +
      @('chrono') + $ba + @('--git-at-start', $RA, '--rows-manifest', $man)) | Out-Null
  $doc = Get-Content -Raw "$OUT\p2h_chrono.json" | ConvertFrom-Json
  $c5l2b = @($doc.rows | Where-Object { $_.engine -eq 'L2b' -and $_.result_json } | ForEach-Object { Split-Path -Parent $_.result_json })
  "[$((Get-Date).ToString('s'))] C-5 L2b row folders: $($c5l2b.Count) (expected $C5_L2B_ROWS)" | Tee-Object -FilePath $log -Append | Out-Host
  if ($c5l2b.Count -ne $C5_L2B_ROWS) { 'S-15: L2b row folder count differs' | Tee-Object -FilePath $log -Append; exit 2 }
  # 3. CD-2 (2): original judge (TA run_S8C.py judge) per S8 folder into this run's folder only
  foreach ($d in @($c5l2b | ForEach-Object { Split-Path -Parent $_ } | Select-Object -Unique)) {
    $leaf = Split-Path -Leaf $d
    New-Item -ItemType Directory -Force "$S8C\$leaf" | Out-Null
    Run-Judge "03_verify_S8C_$leaf" @("$WT\04_scripts\02_chrono\run_S8C.py", 'judge', '--batch', $d, '--out', "$S8C\$leaf\verify_S8C.json") | Out-Null
  }
  # 4. T4-0 / T4 / T5: original tool run by path 2 ([정의 A-7]: A-type folders only, the others listed with S-2)
  Run '04_p2_t45_imua' (@("$pc\p2_t45.py", $WT, "$repo\07_results", "$OUT\t45") + $c5l2b + @('--imua-expected', $Expected)) | Out-Null
  # 5. C-5 bundle grade (imua gate item IMUA_A1_A2; CD-2 (1) with the allowed list)
  $a = @("$pc\p2_chrono.py", 'judge', '--bundle', 'C-5')
  foreach ($bn in $C5_BATCHES) { $a += @('--batch', "$s9\$bn\batch.json") }
  $a += @('--git-at-start', $RA, '--out', "$OUT\p2_C5.json", '--aux', "t45=$OUT\t45\t45_path2.json", '--s8c-dir', $S8C,
          '--manifest', $man, '--allowed-src-changes', $AllowedSrc) + $ImuaArgs
  Run '05_p2_chrono_judge_C5_imua' $a | Out-Null
} finally { $p.ProcessorAffinity = $old }

# 6. sha256 of every output of the new folder
Get-ChildItem -Recurse -File $OUT | Where-Object { $_.Name -notin @('run_imua_chrono_path2.log', 'outputs.sha256') } |
  ForEach-Object { "$((Get-FileHash -Algorithm SHA256 $_.FullName).Hash.ToLower())  $($_.FullName.Substring($OUT.Length + 1))" } |
  Set-Content -Encoding utf8NoBOM "$OUT\outputs.sha256"
exit 0
