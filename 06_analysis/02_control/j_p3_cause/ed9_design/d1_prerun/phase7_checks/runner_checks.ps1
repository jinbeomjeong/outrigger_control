#Requires -Version 7.2
# Refusal and after-run checks of step_r79_ed9.ps1 / common_r79_ed9.ps1 without any r79 run
# (every case stops before a run starts, or calls the after-run helper on synthetic files).
param([Parameter(Mandatory)][string]$Scratch)
$ErrorActionPreference = 'Stop'
$Runner = 'C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c'
$Pwsh = 'C:\Users\jinbeom\AppData\Local\Microsoft\WindowsApps\Microsoft.PowerShell_8wekyb3d8bbwe\pwsh.exe'
$Wt = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-c9c'
$C9c = 'a756d5cc0d3656bc3fde6eabe9a33903310dcecb'
$Results = [System.Collections.Generic.List[object]]::new()
New-Item -ItemType Directory -Force -Path $Scratch | Out-Null

function Invoke-Case([string]$Name, [int]$Expected, [string]$Match, [string[]]$Arguments) {
    $Output = (& $Pwsh -NoProfile -File "$Runner\step_r79_ed9.ps1" @Arguments 2>&1 | Out-String)
    $Code = $LASTEXITCODE
    $Ok = ($Code -eq $Expected) -and ($Output -match [regex]::Escape($Match))
    $Results.Add([ordered]@{ case = $Name; exit = $Code; ok = $Ok; stop = ($Output.Trim() -split "`n")[-1] })
}

function Write-Json([string]$Path, $Value) {
    $Value | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $Path -Encoding utf8
}

# synthetic 12b inputs
$Keys = "$Scratch\b1_keys.txt"; Set-Content -LiteralPath $Keys -Value @('k1', 'k2') -Encoding utf8
$KeysSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $Keys).Hash.ToLower()
$Plan = "$Scratch\b1_plan.json"; Set-Content -LiteralPath $Plan -Value '{}' -Encoding utf8
$Run12b = @{ label = 'VBKN_b1'; setting = 'VBKN'; levels = 'L2'; mask = '0x0100'; workers = 1
    keys_file = $Keys; keys_sha256 = $KeysSha; expected_keys = 2; rod_fault_plan = $Plan }
Write-Json "$Scratch\runs_vbkn.json" @($Run12b)
Write-Json "$Scratch\decided.json" @{ status = 'decided'; blocks = @('b1') }
Write-Json "$Scratch\decided_b2.json" @{ status = 'decided'; blocks = @('b2') }
Write-Json "$Scratch\needs_b4.json" @{ status = 'needs_b4'; blocks = @('b1', 'b2') }
$Sha = @{}
foreach ($Name in 'decided', 'decided_b2', 'needs_b4') { $Sha[$Name] = (Get-FileHash -Algorithm SHA256 -LiteralPath "$Scratch\$Name.json").Hash.ToLower() }
$Template = Get-Content -Raw -LiteralPath "$Runner\runs_l1ref.template.json" | ConvertFrom-Json
$BadSha = @($Template | ForEach-Object { $_ }); $BadSha[0].keys_sha256 = '0' * 64; Write-Json "$Scratch\runs_bad_sha.json" $BadSha
$Template = Get-Content -Raw -LiteralPath "$Runner\runs_l1ref.template.json" | ConvertFrom-Json
$BadCount = @($Template | ForEach-Object { $_ }); $BadCount[2].expected_keys = 101; Write-Json "$Scratch\runs_bad_count.json" $BadCount
$Common = @('-Commit', ('0' * 40), '-Worktree', $Wt)

Invoke-Case 'l1ref template: key files ok, then the identity stop' 3 'expected 0000' (@('-Step', 'l1ref', '-Root', "$Scratch\r1", '-RunsFile', "$Runner\runs_l1ref.template.json") + $Common)
Invoke-Case 'l1ref: another keys sha256' 3 'keys file sha256' (@('-Step', 'l1ref', '-Root', "$Scratch\r2", '-RunsFile', "$Scratch\runs_bad_sha.json") + $Common)
Invoke-Case 'l1ref: another key count' 3 '102 keys, 101 expected' (@('-Step', 'l1ref', '-Root', "$Scratch\r3", '-RunsFile', "$Scratch\runs_bad_count.json") + $Common)
Invoke-Case 'l1ref: a decision is refused' 3 'belongs to the 12b_vbkn' (@('-Step', 'l1ref', '-Root', "$Scratch\r4", '-RunsFile', "$Runner\runs_l1ref.template.json", '-DecisionFile', "$Scratch\decided.json", '-DecisionSha256', $Sha.decided) + $Common)
Invoke-Case '12b_vbkn: no decision' 3 'needs -DecisionFile' (@('-Step', '12b_vbkn', '-Root', "$Scratch\r5", '-RunsFile', "$Scratch\runs_vbkn.json") + $Common)
Invoke-Case '12b_vbkn: another sha256' 3 'is not the given' (@('-Step', '12b_vbkn', '-Root', "$Scratch\r6", '-RunsFile', "$Scratch\runs_vbkn.json", '-DecisionFile', "$Scratch\decided.json", '-DecisionSha256', ('1' * 64)) + $Common)
Invoke-Case '12b_vbkn: status needs_b4' 3 'is not decided' (@('-Step', '12b_vbkn', '-Root', "$Scratch\r7", '-RunsFile', "$Scratch\runs_vbkn.json", '-DecisionFile', "$Scratch\needs_b4.json", '-DecisionSha256', $Sha.needs_b4) + $Common)
Invoke-Case '12b_vbkn: runs not the decided blocks' 3 'are not the decision blocks' (@('-Step', '12b_vbkn', '-Root', "$Scratch\r8", '-RunsFile', "$Scratch\runs_vbkn.json", '-DecisionFile', "$Scratch\decided_b2.json", '-DecisionSha256', $Sha.decided_b2) + $Common)
Invoke-Case '12b_vbkn: decision accepted, then the identity stop' 3 'expected 0000' (@('-Step', '12b_vbkn', '-Root', "$Scratch\r9", '-RunsFile', "$Scratch\runs_vbkn.json", '-DecisionFile', "$Scratch\decided.json", '-DecisionSha256', $Sha.decided) + $Common)
New-Item -ItemType Directory -Force -Path "$Scratch\r10\l1ref_a1" | Out-Null
Invoke-Case 'l1ref at C9'' with an existing step folder' 2 'exists' @('-Step', 'l1ref', '-Root', "$Scratch\r10", '-RunsFile', "$Runner\runs_l1ref.template.json", '-Commit', $C9c, '-Worktree', $Wt)

# the after-run helper on synthetic outputs
$Folder = "$Scratch\after"; New-Item -ItemType Directory -Force -Path $Folder | Out-Null
Write-Json "$Folder\good.json" @{ meta = @{ n_errors = 0 }; results = @() }
Write-Json "$Folder\good.d1_switch.json" @{ batch = 'ed9_l1ref'; d1_median = $true }
Write-Json "$Folder\errors.json" @{ meta = @{ n_errors = 1 }; results = @() }
Write-Json "$Folder\errors.d1_switch.json" @{ batch = 'ed9_l1ref'; d1_median = $true }
Write-Json "$Folder\nosidecar.json" @{ meta = @{ n_errors = 0 }; results = @() }
Write-Json "$Folder\otherbatch.json" @{ meta = @{ n_errors = 0 }; results = @() }
Write-Json "$Folder\otherbatch.d1_switch.json" @{ batch = 'ed9_12b'; d1_median = $true }
Write-Json "$Folder\nometa.json" @{ results = @() }
Write-Json "$Folder\nometa.d1_switch.json" @{ batch = 'ed9_l1ref'; d1_median = $true }
. "$Runner\common_r79_ed9.ps1"
foreach ($Case in @(@('good', 0), @('errors', 1), @('nosidecar', 1), @('otherbatch', 1), @('nometa', 1))) {
    $Problems = Get-R79OutputProblems $Folder @(@{ label = $Case[0] }) 'ed9_l1ref'
    $Results.Add([ordered]@{ case = "after-run: $($Case[0])"; problems = $Problems.Count; ok = ($Problems.Count -eq $Case[1]) })
}
$Results | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath "$Scratch\runner_checks.json" -Encoding utf8
foreach ($Result in $Results) { "{0}  {1}" -f ($(if ($Result.ok) { 'ok  ' } else { 'FAIL' })), $Result.case }
"checks $($Results.Count) failed $(@($Results | Where-Object { -not $_.ok }).Count)"
