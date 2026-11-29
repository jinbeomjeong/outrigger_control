#Requires -Version 7.2
# 436.9 edition 9 r79 step runners (user decision 2026-11-29): the helpers dot-sourced by
# step_r79_ed9.ps1 and step_plan12b_ed9.ps1. A step writes <Root>\<Step>.done in the form
# jp3_ed8_gate_judge.step_output_problems reads (exit_code, commit, folder,
# codes.identity_start / identity_end {head, is_clean}), like step_ed9.ps1.
# Exit codes of a step (one meaning per code, audit report_2 R2-9):
#   0 done, .done written
#   2 an output path exists (nothing run)
#   3 an identity, argument or input problem of the runner (nothing run, or no .done), or a
#     run that could not be started (the started ones are waited for first)
#   4 a run / tool exited non-zero, or an output failed the after-run check of
#     Complete-R79Step (codes in <Step>.failed.json; no .done)
# The .done has no step_record.json, src_tree or previous_attempts, and its identity_start is
# taken before "started": read it with tools/verif/step_check.py --form step_ed9 (audit
# audit_c9c M-2).
$ErrorActionPreference = 'Stop'
$Python = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$Coupled = '04_scripts/04_hydraulic/coupled'

function Stop-Step([int]$Code, [string]$Reason) {
    Write-Host "STOP ($Code): $Reason"
    exit $Code
}

function Get-Identity([string]$Worktree) {
    $Head = (& git -C $Worktree rev-parse HEAD)
    $HeadOk = $LASTEXITCODE -eq 0
    $Status = (& git -C $Worktree status --porcelain --untracked-files=no)
    $StatusOk = $LASTEXITCODE -eq 0
    return [ordered]@{ head = if ($HeadOk) { [string]$Head.Trim() } else { $null }
        is_clean = if ($StatusOk) { -not $Status } else { $null }
        time = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz') }
}

function Assert-StartIdentity([string]$Commit, [string]$Worktree) {
    if ($Commit -notmatch '^[0-9a-f]{40}$') { Stop-Step 3 "commit $Commit is not a full sha" }
    $Start = Get-Identity $Worktree
    if ($Start.head -ne $Commit -or $Start.is_clean -ne $true) {
        Stop-Step 3 "worktree $Worktree HEAD $($Start.head) clean $($Start.is_clean), expected $Commit clean"
    }
    return $Start
}

function Assert-NewStep([string]$Root, [string]$Step) {
    $Folder = Join-Path $Root "${Step}_a1"
    foreach ($Path in @($Folder, (Join-Path $Root "$Step.done"), (Join-Path $Root "$Step.failed.json"))) {
        if (Test-Path -LiteralPath $Path) { Stop-Step 2 "$Path exists (every output path is new)" }
    }
    return $Folder
}

function Get-NumbaCache([string]$Commit) {
    return "C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\numba_cache\$($Commit.Substring(0, 8))"
}

function Get-KeyCount([string]$Path) {
    # the keys of an r79 key file as r79_L3L4_final.read_keys_file reads them
    if ([IO.Path]::GetExtension($Path) -eq '.json') {
        return @((Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json).results).Count
    }
    return @(Get-Content -LiteralPath $Path | Where-Object { $_.Trim() }).Count
}

function Assert-RunsFile($Runs, [string]$Step) {
    # every run complete, and its key file the stated one (audit audit_c9c M-6)
    $Labels = @{}
    foreach ($Run in $Runs) {
        foreach ($Name in @('label', 'setting', 'keys_file', 'keys_sha256', 'expected_keys', 'levels', 'mask', 'workers')) {
            if (-not $Run.$Name) { Stop-Step 3 "a run of the runs file has no $Name" }
        }
        if ($Labels.ContainsKey($Run.label)) { Stop-Step 3 "label $($Run.label) twice" }
        $Labels[$Run.label] = $true
        if ($Run.setting -notin @('VBN', 'VBN0', 'VBKN', 'VBKN0')) { Stop-Step 3 "setting $($Run.setting) is no edition 9 r79 setting" }
        if ($Run.mask -notmatch '^0x[0-9A-Fa-f]+$') { Stop-Step 3 "mask $($Run.mask) is not hex" }
        if (-not (Test-Path -LiteralPath $Run.keys_file)) { Stop-Step 3 "keys file $($Run.keys_file) missing" }
        $Sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $Run.keys_file).Hash.ToLower()
        if ($Sha -ne ([string]$Run.keys_sha256).ToLower()) {
            Stop-Step 3 "run $($Run.label): keys file sha256 $Sha is not the stated $($Run.keys_sha256)"
        }
        $Count = Get-KeyCount $Run.keys_file
        if ($Count -ne [int]$Run.expected_keys) { Stop-Step 3 "run $($Run.label): $Count keys, $($Run.expected_keys) expected" }
        if ($Run.rod_fault_plan -and -not (Test-Path -LiteralPath $Run.rod_fault_plan)) { Stop-Step 3 "plan $($Run.rod_fault_plan) missing" }
        if ($Step -like '12b_*' -and -not $Run.rod_fault_plan) { Stop-Step 3 "$Step run $($Run.label) needs rod_fault_plan (X-10)" }
    }
}

function Read-DecisionRecord([string]$Step, [hashtable]$StatusOfStep, [string]$Path, [string]$Sha256, $Runs) {
    # audit audit_c9c M-3: the 12b decide record before the VBKN runs (or the b4 VBKN0 run)
    $Wanted = $StatusOfStep[$Step]
    if (-not $Wanted) {
        if ($Path -or $Sha256) { Stop-Step 3 "-DecisionFile belongs to the 12b_vbkn / 12b_vbkn0_b4 steps" }
        return $null
    }
    if (-not $Path -or -not $Sha256) { Stop-Step 3 "$Step needs -DecisionFile and -DecisionSha256 (the decide record)" }
    if (-not (Test-Path -LiteralPath $Path)) { Stop-Step 3 "decision $Path missing" }
    $Sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $Path).Hash.ToLower()
    if ($Sha -ne $Sha256.ToLower()) { Stop-Step 3 "decision sha256 $Sha is not the given $Sha256" }
    $Document = Get-Content -Raw -LiteralPath $Path | ConvertFrom-Json
    if ($Document.status -ne $Wanted) { Stop-Step 3 "decision status '$($Document.status)' is not $Wanted ($Step)" }
    $Blocks = @($Document.blocks | ForEach-Object { [string]$_ })
    if ($Step -eq '12b_vbkn0_b4') { $Blocks = @('b4') }
    $Prefix = if ($Step -eq '12b_vbkn') { 'VBKN_' } else { 'VBKN0_' }
    $RunBlocks = @($Runs | ForEach-Object {
            if ($_.label -like "$Prefix*") { $_.label.Substring($Prefix.Length) } else { "<$($_.label)>" } })
    $Diff = Compare-Object -ReferenceObject @($Blocks | Sort-Object) -DifferenceObject @($RunBlocks | Sort-Object)
    if (-not $Blocks.Count -or $Diff) { Stop-Step 3 "runs $($RunBlocks -join ',') are not the decision blocks $($Blocks -join ',')" }
    return [ordered]@{ path = $Path; sha256 = $Sha; status = [string]$Document.status; blocks = $Blocks
        file_time = (Get-Item -LiteralPath $Path).LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss zzz') }
}

function Get-R79OutputProblems([string]$Folder, $Records, [string]$Batch) {
    # audit audit_c9c M-4: every run output has meta.n_errors 0 and its las_t3_dg3 sidecar
    # {batch, d1_median: true}
    $Problems = @()
    foreach ($Record in $Records) {
        $Out = Join-Path $Folder "$($Record.label).json"
        $Sidecar = Join-Path $Folder "$($Record.label).d1_switch.json"
        if (-not (Test-Path -LiteralPath $Out)) { $Problems += "$($Record.label): no output"; continue }
        $Errors = (Get-Content -Raw -LiteralPath $Out | ConvertFrom-Json).meta.n_errors
        if ($null -eq $Errors -or [int]$Errors -ne 0) { $Problems += "$($Record.label): meta.n_errors '$Errors'" }
        if (-not (Test-Path -LiteralPath $Sidecar)) { $Problems += "$($Record.label): no sidecar"; continue }
        $Switch = Get-Content -Raw -LiteralPath $Sidecar | ConvertFrom-Json
        if ($Switch.batch -ne $Batch -or $Switch.d1_median -ne $true) {
            $Problems += "$($Record.label): sidecar batch '$($Switch.batch)' d1_median '$($Switch.d1_median)'"
        }
    }
    return , $Problems
}

function Write-Failed([string]$Root, [string]$Step, [hashtable]$Record) {
    $Record | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $Root "$Step.failed.json") -Encoding utf8
}

function Complete-R79Step([string]$Root, [string]$Step, [string]$Folder, [string]$Commit,
    [string]$Worktree, $Start, [string]$Started, [System.Collections.IDictionary]$Codes) {
    # r79 run steps (codes.runs): the after-run check first (exit 4, no .done); then the end
    # identity (exit 3) and the .done
    if ($Codes.Contains('runs')) {
        $Problems = Get-R79OutputProblems $Folder $Codes['runs'] $Codes['batch']
        if ($Problems.Count) {
            Write-Failed $Root $Step @{ step = $Step; batch = $Codes['batch']; started = $Started
                runs = $Codes['runs']; output_problems = $Problems; identity_start = $Start
                identity_end = (Get-Identity $Worktree) }
            Stop-Step 4 "after-run check: $($Problems -join '; '); no .done"
        }
        $Codes['d1_median'] = $true  # read from every run's sidecar just above
    }
    $End = Get-Identity $Worktree
    if ($End.head -ne $Commit -or $End.is_clean -ne $true) {
        Stop-Step 3 "identity at the end: $($End.head) clean $($End.is_clean); no .done"
    }
    $AllCodes = [ordered]@{ identity_start = $Start; identity_end = $End
        invocation = 'python.exe -I -B'; python = $Python }
    foreach ($Key in $Codes.Keys) { $AllCodes[$Key] = $Codes[$Key] }
    $Record = [ordered]@{ step = $Step; folder = $Folder; exit_code = 0; commit = $Commit
        started = $Started; done = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'); codes = $AllCodes }
    $Record | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $Root "$Step.done") -Encoding utf8
    Write-Host "DONE $Step -> $Folder"
}
