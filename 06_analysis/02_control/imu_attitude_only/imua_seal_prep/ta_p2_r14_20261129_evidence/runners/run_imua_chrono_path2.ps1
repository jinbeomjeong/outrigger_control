# DRAFT - NOT RUN. v5 paper A-type C-5 Chrono judgement, path 2 (rules draft r14 3.5 "Chrono": the J-2c path 2
# runner + the same kind of changes as the harness one): (a) --tag-mode imua on p2_4368 chrono and p2_chrono judge C-5;
# (b) inputs = the A-type C-5 batches (2.1: 07_results\S9\batch_V5-IMUA-C5_<stamp>), the rows list imua_c5_manifest.json
# and the L2b row folders by [정의 A-11] (p2_chrono imua-folders), the sealed inputs with their sha ([정의 A-6]);
# (c) only C-5 ([정의 A-4]); (d) output v5paper_imua\judge_<TA7>\chrono_path2. The original runner judge and the t45
# replay are run again at TA on the A-type L2b rows ([정의 A-9] / [A-10], 3.5 "원 러너 판정기" / "t45").
# Dropped from the J-2c runner (outside [정의 A-4] or 436.8-only reuse): R3c / R3d list checks, C-1..C-4 / C-6C7 /
# C-8 bundles, E-7, G-S load, oc5k, openloop, K-10 vs R3d and the C-1..C-3 grade check.
# Placeholders (filled by fill_runner.py) in angle brackets below: TA7, TA_FULL, RA_FULL, C5_BATCH (one or more batch
# folder names), ALLOWED_SHA, EXPECTED_SHA, C5_MANIFEST_SHA, T45_PROV_SHA; the script stops if one is left.
# Exit codes: 2 = stopped before judging (placeholders, HEAD not TA, [정의 A-10] code check, L2b folder count);
# 0 = the steps ran (findings are in the outputs; the judgement reads them).
$ErrorActionPreference = 'Continue'
$TA7 = '<TA7>'
$TA_FULL = '<TA_FULL>'
$RA = '<RA_FULL>'
$C5_BATCHES = @('<C5_BATCH>')
$AllowedSrcSha256 = '<ALLOWED_SHA>'
$ExpectedSha256 = '<EXPECTED_SHA>'
$C5ManifestSha256 = '<C5_MANIFEST_SHA>'
$T45ProvSha256 = '<T45_PROV_SHA>'
foreach ($v in @($TA7, $TA_FULL, $RA, $AllowedSrcSha256, $ExpectedSha256, $C5ManifestSha256, $T45ProvSha256) + $C5_BATCHES) {
  if ($v -like '<*') { Write-Error "placeholder left: $v"; exit 2 }
}
$repo = 'C:\workspace\outrigger_control'
$WT = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta'
$VP = 'C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5paper_imua'
$AllowedSrc = "$VP\allowed_src_changes.txt"
$Expected = "$VP\imua_expected_imu_sensor.json"
$C5Manifest = "$VP\imua_c5_manifest.json"
$T45Prov = "$VP\t45_provenance.json"
$OUT = "$VP\judge_$TA7\chrono_path2"
$LOGS = "$OUT\logs"
$S8C = "$OUT\s8c"
$pc = "$WT\06_analysis\02_control\verif_matrix\v5_resume_4368\path2_chrono"
$t = "$WT\06_analysis\02_control\verif_matrix\v5_resume_4368\path2\p2_4368.py"
$s9 = "$repo\07_results\S9"
$man = "$WT\06_analysis\02_control\verif_matrix\v5_resume_4368\chrono_rows_manifest.json"   # W file (R9-4, [A-11])
$conda = 'C:\ProgramData\miniforge3\Scripts\conda.exe'
$py = @('run', '-n', 'dynamics-dev', 'python', '-I', '-B')
$chrono_py = 'C:\ProgramData\miniforge3\envs\Chrono-dev\python.exe'
$C5_L2B_ROWS = 24
$Sealed2 = @('--allowed-src-changes', $AllowedSrc, '--allowed-src-changes-sha256', $AllowedSrcSha256,
             '--t45-provenance', $T45Prov, '--t45-provenance-sha256', $T45ProvSha256)
$SealedExp = @('--imua-expected', $Expected, '--imua-expected-sha256', $ExpectedSha256)
$SealedC5 = @('--imua-c5-manifest', $C5Manifest, '--imua-c5-manifest-sha256', $C5ManifestSha256)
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

# HEAD of the tool checkout = TA (RD-1 5 replacement, r14 3.1)
"TA HEAD $(git -C $WT rev-parse HEAD) (expected $TA_FULL)" | Tee-Object -FilePath $log -Append
if ((git -C $WT rev-parse HEAD).Trim() -ne $TA_FULL) { 'S-12: checkout is not TA' | Tee-Object -FilePath $log -Append; exit 2 }
# [정의 A-10]: the CD-2 (1) TA replacement before the original runner judge (a)-(d), the path 2 tool's code-check
$ccRc = Run '00_p2_chrono_code_check_A10' (@("$pc\p2_chrono.py", 'code-check', '--repo', $WT) + $Sealed2 + @('--out', "$OUT\code_check_A10.json"))
if ($ccRc -ne 0) { "S-11: [정의 A-10] code-check exit $ccRc" | Tee-Object -FilePath $log -Append | Out-Host; exit 2 }

$p = [Diagnostics.Process]::GetCurrentProcess(); $old = $p.ProcessorAffinity
try {
  $p.ProcessorAffinity = [IntPtr]0xFF00
  # 1. seals (path2_chrono, p2_4368)
  Run '01_p2_chrono_seal' @("$pc\p2_chrono.py", 'seal') | Out-Null
  Run '01b_p2_4368_seal' @($t, '--repo', $WT, '--out', "$OUT\p2h_seal.json", 'seal') | Out-Null
  # 2. [정의 A-11] L2b row folders (s8c_check.batch_dir / --only, equal to the case-log runner line)
  $ba = @(); foreach ($bn in $C5_BATCHES) { $ba += @('--batch', "$s9\$bn\batch.json") }
  Run '02_p2_chrono_imua_folders' (@("$pc\p2_chrono.py", 'imua-folders') + $ba + @('--results-root', "$repo\07_results",
      '--out', "$OUT\imua_l2b_folders.json")) | Out-Null
  $c5l2b = @((Get-Content -Raw "$OUT\imua_l2b_folders.json" | ConvertFrom-Json).folders)
  "[$((Get-Date).ToString('s'))] C-5 L2b row folders: $($c5l2b.Count) (expected $C5_L2B_ROWS)" | Tee-Object -FilePath $log -Append | Out-Host
  if ($c5l2b.Count -ne $C5_L2B_ROWS) { 'S-15: L2b row folder count differs ([정의 A-11])' | Tee-Object -FilePath $log -Append; exit 2 }
  # 3. 436.8 layer of the A-type C-5 rows (imua: tags from the 436.8 entries + _IMUA, imu_sensor = chrono_c2, 35 rows)
  $bd = @(); foreach ($bn in $C5_BATCHES) { $bd += @('--batch', "$s9\$bn") }
  Run '03_p2_4368_chrono_imua' (@($t, '--repo', $WT, '--data-root', $repo, '--out', "$OUT\p2h_chrono.json", '--tag-mode', 'imua') +
      $SealedExp + $SealedC5 + @('chrono') + $bd + @('--git-at-start', $RA, '--rows-manifest', $man)) | Out-Null
  # 4. CD-2 (2): original runner judge (TA run_S8C.py judge) per S8 folder, into this run's folder only
  foreach ($d in @($c5l2b | ForEach-Object { Split-Path -Parent $_ } | Select-Object -Unique)) {
    $leaf = Split-Path -Leaf $d
    New-Item -ItemType Directory -Force "$S8C\$leaf" | Out-Null
    Run-Judge "04_verify_S8C_$leaf" @("$WT\04_scripts\02_chrono\run_S8C.py", 'judge', '--batch', $d, '--out', "$S8C\$leaf\verify_S8C.json") | Out-Null
  }
  # 5. T4-0 / T4 / T5: original tool run by path 2 ([정의 A-9] provenance, [정의 A-7] A-type folders only)
  Run '05_p2_t45_imua' (@("$pc\p2_t45.py", $WT, "$repo\07_results", "$OUT\t45") + $c5l2b + $SealedExp +
      @('--t45-provenance', $T45Prov, '--t45-provenance-sha256', $T45ProvSha256)) | Out-Null
  # 6. C-5 bundle grade (imua gate items IMUA_A1_A2 / IMUA_A11_folder; [정의 A-10] block cd2_judge_provenance)
  $a = @("$pc\p2_chrono.py", 'judge', '--bundle', 'C-5') + $ba + @('--git-at-start', $RA, '--out', "$OUT\p2_C5.json",
      '--aux', "t45=$OUT\t45\t45_path2.json", '--s8c-dir', $S8C, '--manifest', $man, '--results-root', "$repo\07_results",
      '--tag-mode', 'imua') + $SealedExp + $SealedC5 + $Sealed2
  Run '06_p2_chrono_judge_C5_imua' $a | Out-Null
} finally { $p.ProcessorAffinity = $old }

# 7. sha256 of every output of the new folder
Get-ChildItem -Recurse -File $OUT | Where-Object { $_.Name -notin @('run_imua_chrono_path2.log', 'outputs.sha256') } |
  ForEach-Object { "$((Get-FileHash -Algorithm SHA256 $_.FullName).Hash.ToLower())  $($_.FullName.Substring($OUT.Length + 1))" } |
  Set-Content -Encoding utf8NoBOM "$OUT\outputs.sha256"
exit 0
