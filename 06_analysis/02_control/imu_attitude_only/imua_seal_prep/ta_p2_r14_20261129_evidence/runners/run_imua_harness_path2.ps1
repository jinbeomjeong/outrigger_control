# 436.8 R4 harness re-judgement, path 2 (re-audit r4_prerun_reaudit.md M-2, A-2 / A-3, R-1 .. R-5).
# Run by the main session in the main checkout after the M4 merge (RD-1 5). It reads only and
# writes only to judge_<M4 short>/harness_path2/. The two hashes are the only placeholders:
# 932f1fb1724f074e4ee93a9c02193c7c840d13c4 (the --no-ff merge of R4 on master) and 1ab93f0204eee35a39e84a85b2878b35310884b1 (the R4 integration merge).
#
# Steps (M-2 numbering), every step logged to <Out>/logs/<name>.out.txt / .err.txt and rc.tsv
# (exit code, output sha256, stdout sha256):
#   0 start gate (nothing runs unless all true): HEAD = M4, clean tracked tree, R4 is in M4,
#     the 15 (라) files have the same raw blob sha256 at M4 and R4 (and the re-audit R4 table
#     value), b9f5707..M4 -- 03_src 02_params is empty, the manifest copy is fa0b72bf..., the 43
#     result files, 5 key sources, 4 stored V0 grids and the other step inputs exist
#   1 seal  2 harness (+ R-2)  3 anchors  4 jp  5 g3 (G-3 false = stop)  6 d1 wrapper (R-5)
#   7 u3 (+ U-3 keys, U-6 242)  8 v5j u9  9 c16  10 items  11 v5c stage1  12 v5c grid (+ R-3)
#   13 v5c noise (+ R-1)  14 v5c merge  15 sha256 list of all outputs  16 end gate
# Not used: --allow-import-sha, --gs, --t4h-root (the convention folders exist; the start gate
# stops when they do not). Interpreter: conda run -n dynamics-dev python -I -B.
# No function here mixes Tee-Object with return (R-5): output goes to files by redirection.
# CPU placement: set by the main session from the compute-scheduler-expert table.

Set-StrictMode -Version 3.0
$ErrorActionPreference = 'Continue'

$Repo = 'C:\workspace\outrigger_control'
$WT = 'C:\workspace\outrigger_control\.claude\worktrees\imua-ta'
Set-Location -LiteralPath $WT
$M4 = '<TA_FULL>'
$R4 = '<TA_FULL>'
$R2 = 'b9f5707d7f3f7a26230b25f4edbc1fec587ca612'
$AllowedSrc = 'C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5paper_imua\allowed_src_changes.txt'
$AllowedSrcSha256 = '<ALLOWED_SHA>'
$RA = '<RA_FULL>'
$RA7 = $RA.Substring(0, [Math]::Min(7, $RA.Length))
$Ir = "$Repo\06_analysis\02_control\verif_matrix\v5paper_imua\run_$RA7"
$Ia = "$Repo\06_analysis\02_control\v5_rerun\imua_$RA7"
$Expected = "$Repo\06_analysis\02_control\verif_matrix\v5paper_imua\imua_expected_imu_sensor.json"
$ExpectedSha256 = '<EXPECTED_SHA>'
$OwnG3 = 'C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5_resume_4368\judge_932f1fb\harness_path2\g3.json'   # [정의 A-13]: this path's 436.8 R4 H-11 G-3 output (R2)
$ImuaArgs = @('--tag-mode', 'imua', '--imua-ra', $RA, '--imua-expected', $Expected, '--imua-expected-sha256', $ExpectedSha256)
$AllowArgs = @('--allowed-src-changes', $AllowedSrc, '--allowed-src-changes-sha256', $AllowedSrcSha256)
$Conda = 'C:\ProgramData\miniforge3\Scripts\conda.exe'
$CondaPython = @('run', '-n', 'dynamics-dev', 'python', '-I', '-B')
$env:PYTHONDONTWRITEBYTECODE = '1'; $env:MKL_THREADING_LAYER = 'TBB'
foreach ($name in 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMBA_NUM_THREADS') {
    Set-Item "env:$name" '1'
}

$ManifestSource = 'C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5_resume_4368\judge_932f1fb\_fixed\manifest\p2_manifest_draft.json'
$ManifestSha256 = 'fa0b72bf90694455da2edc5aa0598614adbae541d8b769560e1eee7b42696786'
$Base = '06_analysis\02_control\verif_matrix\v5_resume_4368'
$P2 = "$WT\$Base\path2"
$V5c = "$WT\$Base\path2_v5c"
$Rk = "$Repo\06_analysis\03_hydraulic\coupled\v5\resume_k1"
$Lk = "$Repo\06_analysis\02_control\v5_rerun\las_k1"
$V5 = "$Repo\06_analysis\03_hydraulic\coupled\v5"
$StoredGrid = "$Repo\06_analysis\02_control\touch_phase\acceptance\c4g2_only\grid"
$X = "$Repo\07_results\S9\R4368X_b9f5707_20261115_013947"
$JpBatches = @("$Repo\07_results\S9\batch_V5-JP-VB_20261108_115631",
    "$Repo\07_results\S9\batch_V5-JP-V0_20261108_131212")

$GridStems = @('grid_r67_main', 'grid_r67_top', 'grid_r69_bottom', 'grid_r69_top')
$U3Names = @('slope', 'h9', 'h6', 'g6', 'g8', 'p3b', 'x426b', 'C', 'D')
$U6Files = @('u6_b5_main_VB.json', 'u6_b5_wide_VB.json', 'u6_b5_main_VB_IND_LAS.json',
    'u6_b5_wide_VB_IND_LAS.json')

# RD-1 4 / rev16:325 (라): the path 2 allow-list files ('/' paths for git), with the re-audit R4
# blob table (raw bytes of git show 1ab93f0:<file>; three path2_v5c files are CRLF blobs, R-7)
$BaseGit = '06_analysis/02_control/verif_matrix/v5_resume_4368'
$AllowListPath2 = [ordered]@{
    "$BaseGit/path2/README.md"           = '<TA_BLOB>'
    "$BaseGit/path2/p2_4368.py"          = '<TA_BLOB>'
    "$BaseGit/path2/p2_u3.py"            = '<TA_BLOB>'
    "$BaseGit/path2/p2_v5j.py"           = '<TA_BLOB>'
    "$BaseGit/path2/p2_x16.py"           = '<TA_BLOB>'
    "$BaseGit/path2/test_p2_4368.py"     = '<TA_BLOB>'
    "$BaseGit/path2/test_p2_u3.py"       = '<TA_BLOB>'
    "$BaseGit/path2/test_p2_v5j.py"      = '<TA_BLOB>'
    "$BaseGit/path2/test_p2_x16.py"      = '<TA_BLOB>'
    "$BaseGit/path2_v5c/README.md"       = '<TA_BLOB>'
    "$BaseGit/path2_v5c/p2v5c_common.py" = '<TA_BLOB>'
    "$BaseGit/path2_v5c/p2v5c_grid.py"   = '<TA_BLOB>'
    "$BaseGit/path2_v5c/p2v5c_noise.py"  = '<TA_BLOB>'
    "$BaseGit/path2_v5c/p2v5c_stage1.py" = '<TA_BLOB>'
    "$BaseGit/path2_v5c/test_p2v5c.py"   = '<TA_BLOB>'
}

# Expected exit codes per step, fixed before any result (tool README contracts: 0 nothing found,
# 1 fail / undecidable, 2 stop S-* / H-* or gate, 3 tool error). A finding is not a failure here;
# the outputs are read by the judgement. Not listed = this run fails.
$ExpectedRc = [ordered]@{
    seal          = @(0)
    imua_manifest = @(0)
    harness       = @(0, 1, 2)   # S-2 / S-15 / A-4 stops are findings; S-1 and HEAD are checked apart
    anchors       = @(0)         # [정의 A-12] (가): "해당 없음(A형)"
    d1            = @(0, 1)      # 2 = G-2 input missing, seal mismatch, S-12 or a sealed sha mismatch
    u3            = @(0, 1, 2)   # 2 includes S-2 of [정의 A-2] and S-11 of [정의 A-6]
}
$HeadCheckedSteps = @('harness', 'anchors', 'u3')
$FatalStopCodes = @('S-1', 'P2-SHA')

$StepRc = [ordered]@{}
$GateProblems = [System.Collections.Generic.List[string]]::new()

# ------------------------------------------------------------------------------ helpers
function Get-Sha256([string]$Path) {
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-BlobSha256([string]$Commit, [string]$File) {
    # Raw blob bytes (the bytes of `git show <commit>:<file>`, no filter, no text decoding).
    $info = [System.Diagnostics.ProcessStartInfo]::new('git')
    foreach ($argument in 'cat-file', 'blob', "${Commit}:$File") { $info.ArgumentList.Add($argument) }
    $info.WorkingDirectory = $Repo
    $info.RedirectStandardOutput = $true
    $info.UseShellExecute = $false
    $process = [System.Diagnostics.Process]::Start($info)
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    $digest = $hasher.ComputeHash($process.StandardOutput.BaseStream)
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) { return $null }
    return ([System.BitConverter]::ToString($digest) -replace '-', '').ToLowerInvariant()
}

function Read-JsonFile([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $null }
    try {
        return Get-Content -LiteralPath $Path -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
    } catch {
        return $null
    }
}

function Get-JsonValue($Node, [string[]]$Keys) {
    # Walks a ConvertFrom-Json -AsHashtable tree; $null when a key is missing. A JSON list comes
    # back enumerated, so callers wrap list values in @(...).
    foreach ($key in $Keys) {
        if ($Node -isnot [System.Collections.IDictionary] -or -not $Node.Contains($key)) {
            return $null
        }
        $Node = $Node[$key]
    }
    return $Node
}

function Add-RcRow([string]$Name, [string]$Rc, [string]$Seconds, [string]$Started,
    [string]$OutSha, [string]$StdoutSha) {
    Add-Content -LiteralPath "$Log\rc.tsv" "$Name`t$Rc`t$Seconds`t$Started`t$OutSha`t$StdoutSha"
}

function Invoke-Step([string]$Name, [string]$OutFile, [string[]]$Arguments) {
    # One tool run; stdout / stderr go to files (R-5), the exit code to $StepRc and rc.tsv.
    $started = Get-Date
    & $Conda @CondaPython @Arguments > "$Log\$Name.out.txt" 2> "$Log\$Name.err.txt"
    $rc = $LASTEXITCODE
    $script:StepRc[$Name] = $rc
    $outSha = if (Test-Path -LiteralPath $OutFile -PathType Leaf) { Get-Sha256 $OutFile } else { '-' }
    $seconds = [math]::Round(((Get-Date) - $started).TotalSeconds, 1)
    Add-RcRow $Name $rc $seconds $started.ToString('MM-dd HH:mm:ss') $outSha (Get-Sha256 "$Log\$Name.out.txt")
}

function Assert-StepOutput([string]$Name, [string]$OutFile) {
    # Stop the run on an exit code outside the table, a missing / unreadable output, a seal or
    # import stop, or a HEAD check that is not ok (the tools judge nothing then).
    $rc = $StepRc[$Name]
    if ($ExpectedRc[$Name] -notcontains $rc) {
        throw "${Name}: exit $rc is not in the expected set ($($ExpectedRc[$Name] -join ', '))"
    }
    $doc = Read-JsonFile $OutFile
    if ($null -eq $doc) { throw "${Name}: output $OutFile missing or not JSON" }
    $codes = @(Get-JsonValue $doc 'stop_codes')
    $fatal = @($codes | Where-Object { $FatalStopCodes -contains $_ })
    if ($fatal.Count -gt 0) { throw "${Name}: stop codes $($fatal -join ', ') (seals / imports)" }
    if ($HeadCheckedSteps -contains $Name -and (Get-JsonValue $doc 'head_check', 'ok') -ne $true) {
        throw "${Name}: head_check.ok is not true (RD-1 5, S-12)"
    }
}

function Add-GateProblem([string]$Text) { $script:GateProblems.Add($Text) }

# --------------------------------------------------------------------- step 0 start gate
function Test-PlaceholderHashes {
    if ($AllowedSrcSha256 -notmatch '^[0-9a-f]{64}$') { Add-GateProblem "AllowedSrcSha256 is not 64-hex: $AllowedSrcSha256" }
    if ($ExpectedSha256 -notmatch '^[0-9a-f]{64}$') { Add-GateProblem "ExpectedSha256 is not 64-hex: $ExpectedSha256" }
    foreach ($pair in @(@('M4', $M4), @('R4', $R4), @('RA', $RA))) {
        if ($pair[1] -notmatch '^[0-9a-f]{40}$') { Add-GateProblem "$($pair[0]) is not a 40-hex commit: $($pair[1])" }
    }
}

function Test-CheckoutState {
    $head = "$(git rev-parse HEAD)".Trim()
    if ($LASTEXITCODE -ne 0 -or $head -ne $M4) { Add-GateProblem "HEAD $head is not M4 $M4 (RD-1 5, S-12)" }
    $dirty = @(git status --porcelain --untracked-files=no)
    if ($LASTEXITCODE -ne 0 -or $dirty.Count -ne 0) { Add-GateProblem "tracked tree not clean: $($dirty -join '; ')" }
    git merge-base --is-ancestor $R4 $M4
    if ($LASTEXITCODE -ne 0) { Add-GateProblem "R4 $R4 is not an ancestor of M4" }
    $changed = @(git diff --name-only "$R2..$M4" -- 03_src 02_params)
    $gitRc = $LASTEXITCODE
    $allowedRaw = if (Test-Path -LiteralPath $AllowedSrc -PathType Leaf) { [IO.File]::ReadAllBytes($AllowedSrc) } else { $null }
    $allowed = if ($null -ne $allowedRaw -and $allowedRaw -notcontains 13 -and $allowedRaw.Length -gt 0 -and $allowedRaw[-1] -eq 10) {
        @([Text.Encoding]::UTF8.GetString($allowedRaw).TrimEnd("`n").Split("`n")) } else { $null }
    if ($null -eq $allowedRaw -or ([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($allowedRaw)) -replace '-', '').ToLowerInvariant() -ne $AllowedSrcSha256) {
        Add-GateProblem "allowed_src_changes.txt sha256 is not the sealed $AllowedSrcSha256 ([정의 A-6])"
    }
    if ($gitRc -ne 0 -or $null -eq $allowed -or
            (@($changed | Sort-Object -CaseSensitive) -join "`n") -ne (@($allowed | Sort-Object -CaseSensitive) -join "`n")) {
        Add-GateProblem "b9f5707..M4 -- 03_src 02_params is not the allowed_src_changes.txt list (git exit $gitRc): $($changed -join '; ')"
    }
}

function Test-AllowListBlobs {
    # RD-1 4: M4 and R4 raw blobs equal for the 15 (라) files (R-7: raw bytes, not LF-normalised)
    $rows = foreach ($file in $AllowListPath2.Keys) {
        $atM4 = Get-BlobSha256 $M4 $file
        $atR4 = Get-BlobSha256 $R4 $file
        $verdict = if ($null -ne $atM4 -and $atM4 -eq $atR4 -and $atR4 -eq $AllowListPath2[$file]) { 'same' } else { 'DIFFERENT' }
        if ($verdict -ne 'same') { Add-GateProblem "(라) $file M4 $atM4 / R4 $atR4 / table $($AllowListPath2[$file])" }
        "$file`t$atM4`t$atR4`t$($AllowListPath2[$file])`t$verdict"
    }
    Set-Content -LiteralPath "$Log\blob_table_path2.tsv" -Encoding utf8NoBOM -Value (@("file`tM4`tR4`taudit_R4`tverdict") + $rows)
    if (@($rows).Count -ne 15) { Add-GateProblem "(라) table has $(@($rows).Count) files, 15 expected" }
}

function Copy-Manifest {
    # imua: the manifest is written by the imua-manifest step from the 2.1 folders of RA
}

function Get-RequiredInputs {
    # r11 2.1: H-1 1 + H-3 18 + H-4 4 A-type result files of RA; sealed expected file; [정의 A-13] own G-3 output
    $u3 = foreach ($name in $U3Names) { "$Ia\u3_${name}_V0.json"; "$Ia\u3_${name}_VB.json" }
    return [ordered]@{ result_files = @(@("$Ir\h1_d1.jsonl") + $u3 + ($U6Files | ForEach-Object { "$Ia\$_" }));
        expected = @($Expected); own_g3 = @($OwnG3) }
}

function Test-RequiredInputs {
    $inputs = Get-RequiredInputs
    $expectedCounts = @{ result_files = 23; expected = 1; own_g3 = 1 }
    foreach ($group in $inputs.Keys) {
        $files = @($inputs[$group])
        if ($files.Count -ne $expectedCounts[$group]) { Add-GateProblem "$group lists $($files.Count) files, $($expectedCounts[$group]) expected" }
        foreach ($file in $files) {
            if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { Add-GateProblem "$group missing: $file" }
        }
    }
    if ((Test-Path -LiteralPath $Expected -PathType Leaf) -and (Get-Sha256 $Expected) -ne $ExpectedSha256) {
        Add-GateProblem "expected imu_sensor file sha256 is not the sealed $ExpectedSha256 ([정의 A-6])"
    }
    if (Test-Path -LiteralPath $OwnG3 -PathType Leaf) {
        Copy-Item -LiteralPath $OwnG3 -Destination "$Out\g3_436.8_R4_own.json"
        Add-Content -LiteralPath "$Log\rc.tsv" "OWN_G3`t-`t0`t-`t$(Get-Sha256 $OwnG3)`t-"
    }
}

function Invoke-StartGate {
    Test-CheckoutState
    Test-AllowListBlobs
    Copy-Manifest
    Test-RequiredInputs
    Set-Content -LiteralPath "$Log\start_gate.txt" -Encoding utf8NoBOM -Value (@("problems: $($GateProblems.Count)") + $GateProblems)
    Add-RcRow 'START_GATE' $GateProblems.Count 0 (Get-Date).ToString('MM-dd HH:mm:ss') '-' '-'
    if ($GateProblems.Count -gt 0) { throw "start gate: $($GateProblems.Count) problem(s), see $Log\start_gate.txt" }
}

# ---------------------------------------------------------------------- step assertions
function Assert-HarnessInputs {
    # [정의 A-4]: the three bundles are there and the A-type input check ran on 23 files without stops
    $doc = Read-JsonFile "$Out\harness.json"
    $bundles = Get-JsonValue $doc 'bundles'
    foreach ($bundle in 'H-1', 'H-3', 'H-4') {
        if ($null -eq (Get-JsonValue $bundles $bundle)) { throw "imua: bundle $bundle missing in harness.json" }
        if ((Get-JsonValue $bundles $bundle, 'missing_from_manifest') -eq $true) { throw "imua: bundle $bundle input missing" }
    }
    if ((Get-JsonValue $doc 'r4_input_check', 'expected_files') -ne 23) { throw 'imua: r4_input_check.expected_files is not 23' }
    if (@(Get-JsonValue $doc 'r4_input_check', 'stops').Where({ $null -ne $_ }).Count -gt 0) { throw 'imua: r4_input_check has stops' }
}

function Assert-G3True {
    # [정의 A-13]: G-3 of A-type H-3 / H-4 = this path's 436.8 R4 H-11 G-3 output (copied at the start gate)
    if ((Get-JsonValue (Read-JsonFile "$Out\g3_436.8_R4_own.json") 'G-3') -ne $true) { throw 'own 436.8 G-3 is not true: H-3 / H-4 not judged' }
}

function Assert-D1HeadCheck {
    # R-5: the wrapper writes its HEAD check on the first stdout line only
    $first = Get-Content -LiteralPath "$Log\d1.out.txt" | Where-Object { $_.Trim() } | Select-Object -First 1
    $record = if ($first) { $first | ConvertFrom-Json -AsHashtable } else { $null }
    if ((Get-JsonValue $record 'head_check', 'ok') -ne $true) { throw 'd1: the wrapper head_check is not ok (S-12)' }
}

function Assert-U3Counts {
    # Step 7: U-3 keys 1,114 per setting, U-6 242 cases per controller column
    $doc = Read-JsonFile "$Out\u3.json"
    foreach ($setting in 'V0', 'VB') {
        $bySuite = Get-JsonValue $doc 'U-3', 'counts', $setting
        $total = if ($bySuite) { ($bySuite.Values | Measure-Object -Sum).Sum } else { 0 }
        if ($total -ne 1114) { throw "u3: U-3 $setting keys $total, 1114 expected" }
    }
    foreach ($controller in 'C2', 'ABL', 'IND', 'IND_LAS') {
        $cases = Get-JsonValue $doc 'U-6', 'table', $controller, 'cases'
        if ($cases -ne 242) { throw "u3: U-6 $controller cases $cases, 242 expected" }
    }
}

function Assert-GridPairSource {
    # R-3: the V0 pair source is the stored grid and the sample had 8 jobs
    $doc = Read-JsonFile "$Out\p2v5c_grid.json"
    if ((Get-JsonValue $doc 'v0_pair', 'source') -ne 'stored') { throw 'R-3: v0_pair.source is not stored' }
    if ((Get-JsonValue $doc 'v0_pair', 'sample', 'jobs') -ne 8) { throw 'R-3: v0_pair.sample.jobs is not 8' }
}

function Assert-NoiseSeedext {
    # R-1: both seedext files were read and the seedext block is there
    $doc = Read-JsonFile "$Out\p2v5c_noise.json"
    foreach ($keys in @(@('inputs', 'seedext_vb'), @('inputs', 'seedext_v0'),
            @('reaggregated', 'seedext', 'VB'), @('reaggregated', 'seedext', 'V0'))) {
        if ($null -eq (Get-JsonValue $doc $keys)) { throw "R-1: $($keys -join '.') missing in p2v5c_noise.json" }
    }
}

# ------------------------------------------------------------------------- step 1 .. 14
function Invoke-Steps {
    Invoke-Step 'seal' "$Out\seal.json" @("$P2\p2_4368.py", '--out', "$Out\seal.json", 'seal')
    Assert-StepOutput 'seal' "$Out\seal.json"

    Invoke-Step 'imua_manifest' "$Out\manifest.json" (@("$P2\p2_4368.py", '--out', "$Out\manifest.json", '--data-root', $Repo) + $ImuaArgs + @('imua-manifest'))
    Assert-StepOutput 'imua_manifest' "$Out\manifest.json"

    Invoke-Step 'harness' "$Out\harness.json" (@("$P2\p2_4368.py", '--out', "$Out\harness.json", '--data-root', $Repo) + $ImuaArgs + @('harness',
        '--manifest', "$Out\manifest.json", '--expect-head', $M4) + $AllowArgs)
    Assert-StepOutput 'harness' "$Out\harness.json"
    Assert-HarnessInputs

    # [정의 A-12] (가): the 436.8 bit anchors do not apply to A-type lines; the tool writes "해당 없음(A형)"
    Invoke-Step 'anchors' "$Out\anchors.json" (@("$P2\p2_4368.py", '--out', "$Out\anchors.json", '--data-root', $Repo) + $ImuaArgs + @('anchors',
        '--expect-head', $M4) + $AllowArgs)
    Assert-StepOutput 'anchors' "$Out\anchors.json"

    Assert-G3True

    Invoke-Step 'd1' "$Out\d1.json" (@("$P2\p2_x16.py", 'd1', '--expect-head', $M4) + $AllowArgs + @('--', '--h1', "$Ir\h1_d1.jsonl", '--out', "$Out\d1.json"))
    Assert-D1HeadCheck
    Assert-StepOutput 'd1' "$Out\d1.json"

    $u3Arguments = foreach ($name in $U3Names) { '--u3'; "V0=$Ia\u3_${name}_V0.json"; '--u3'; "VB=$Ia\u3_${name}_VB.json" }
    Invoke-Step 'u3' "$Out\u3.json" (@("$P2\p2_u3.py", '--out', "$Out\u3.json", '--data-root', $Repo, '--tag-mode', 'imua',
            '--imua-expected', $Expected, '--imua-expected-sha256', $ExpectedSha256) + $u3Arguments + @(
            '--u6', "ALL=$Ia\u6_b5_main_VB.json", '--u6', "ALL=$Ia\u6_b5_wide_VB.json",
            '--u6', "IND_LAS=$Ia\u6_b5_main_VB_IND_LAS.json", '--u6', "IND_LAS=$Ia\u6_b5_wide_VB_IND_LAS.json",
            '--h1', "$Ir\h1_d1.jsonl", '--expect-head', $M4) + $AllowArgs)
    Assert-StepOutput 'u3' "$Out\u3.json"
    Assert-U3Counts
}

# ---------------------------------------------------------------- step 15 and 16
function Write-OutputShaList {
    # Same form as path 1 step 6: every output file but logs\ and this list, before any comparison
    $root = (Resolve-Path -LiteralPath $Out).Path
    Get-ChildItem -LiteralPath $Out -Recurse -File |
        Where-Object { $_.Name -ne 'sha256_manifest.txt' -and $_.FullName -notlike "$root\logs\*" } |
        Sort-Object FullName |
        ForEach-Object { "$(Get-Sha256 $_.FullName)  $($_.FullName.Substring($root.Length + 1))" } |
        Set-Content -LiteralPath "$Out\sha256_manifest.txt" -Encoding utf8NoBOM
}

function Test-EndGate {
    # HEAD and clean tree again, then every step of the table ran with an expected exit code.
    $problems = [System.Collections.Generic.List[string]]::new()
    $head = "$(git rev-parse HEAD)".Trim()
    if ($head -ne $M4) { $problems.Add("end: HEAD $head is not M4") }
    $dirty = @(git status --porcelain --untracked-files=no)
    if ($LASTEXITCODE -ne 0 -or $dirty.Count -ne 0) { $problems.Add("end: tracked tree not clean: $($dirty -join '; ')") }
    $rows = foreach ($name in $ExpectedRc.Keys) {
        $rc = if ($StepRc.Contains($name)) { $StepRc[$name] } else { 'not run' }
        $verdict = if ($ExpectedRc[$name] -contains $rc) { 'expected' } else { 'UNEXPECTED' }
        if ($verdict -ne 'expected') { $problems.Add("end: $name exit $rc ($($ExpectedRc[$name] -join '/') expected)") }
        "$name`t$rc`t$($ExpectedRc[$name] -join '/')`t$verdict"
    }
    Set-Content -LiteralPath "$Log\rc_gate.tsv" -Encoding utf8NoBOM -Value (@("step`trc`texpected`tverdict") + $rows)
    Set-Content -LiteralPath "$Log\end_gate.txt" -Encoding utf8NoBOM -Value (@("problems: $($problems.Count)") + $problems)
    $script:EndProblemCount = $problems.Count
}

# --------------------------------------------------------------------------------- run
Test-PlaceholderHashes  # before any folder is made: a placeholder left in would name the folder
if ($GateProblems.Count -gt 0) { Write-Output ($GateProblems -join "`n"); exit 1 }
$Out = "$Repo\06_analysis\02_control\verif_matrix\v5paper_imua\judge_$($M4.Substring(0, 7))\harness_path2"
$Log = "$Out\logs"
if (Test-Path -LiteralPath $Out) {
    $existing = @(Get-ChildItem -LiteralPath $Out -Recurse -File | Where-Object { $_.FullName -notlike "$Log\*" })
    if ($existing.Count -gt 0) { Write-Output "output folder already has $($existing.Count) file(s): $Out (move it aside first)"; exit 1 }
}
New-Item -ItemType Directory -Force -Path $Log | Out-Null
Add-RcRow 'RUNSTART' 0 0 (Get-Date).ToString('MM-dd HH:mm:ss') '-' '-'

$RunFailure = $null
$EndProblemCount = 0
try {
    Invoke-StartGate
    Invoke-Steps
} catch {
    $RunFailure = $_.Exception.Message
    Set-Content -LiteralPath "$Log\stopped.txt" -Encoding utf8NoBOM -Value $RunFailure
}
Write-OutputShaList
Test-EndGate
Add-RcRow 'ALLDONE' $(if ($RunFailure -or $EndProblemCount) { 1 } else { 0 }) 0 (Get-Date).ToString('MM-dd HH:mm:ss') '-' '-'
if ($RunFailure) { Write-Output "stopped: $RunFailure" }
if ($EndProblemCount -gt 0) { Write-Output "end gate: $EndProblemCount problem(s), see $Log\end_gate.txt" }
if ($RunFailure -or $EndProblemCount -gt 0) { exit 1 }
Write-Output "path 2 imua done: $Out (sha256 list sha256_manifest.txt, exit codes logs\rc_gate.tsv)"
exit 0
