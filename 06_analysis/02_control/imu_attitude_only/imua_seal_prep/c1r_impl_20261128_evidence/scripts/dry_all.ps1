# C-1r dry outputs at the committed HEAD (no simulation). Writes <evidence>\dry\*.json / *.log and rc lines.
param([string]$Wt, [string]$Ev)
$ErrorActionPreference = "Continue"
$py = "C:\ProgramData\miniforge3\envs\Chrono-dev\python.exe"
$me = "04_scripts/02_chrono/v5paper_imua_chrono_rows.py"
Set-Location $Wt
$d = Join-Path $Ev "dry"
$rcs = @()
function Invoke-Step([string]$name, [string[]]$a, [hashtable]$envs) {
    $saved = @{}
    if ($envs) { foreach ($k in $envs.Keys) { $saved[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $envs[$k]) } }
    $log = Join-Path $d "$name.log"
    & $py -I -B -X utf8 $me @a *> $log
    $rc = $LASTEXITCODE
    if ($envs) { foreach ($k in $envs.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k]) } }
    $script:rcs += "$name rc=$rc"
}
"head $(git rev-parse HEAD)" | Out-File -Encoding utf8 (Join-Path $d "head.txt")
git status --porcelain | Out-File -Encoding utf8 -Append (Join-Path $d "head.txt")
Invoke-Step "manifest" @("manifest", "--out", (Join-Path $d "manifest.json")) $null
Invoke-Step "check" @("check", "--out", (Join-Path $d "check.json")) $null
Invoke-Step "hull_dll_dry" @("hull-dll", "--out", (Join-Path $d "hull_dll_dry.json")) $null
Invoke-Step "check_inputs_c5" @("check-inputs", "V5-IMUA-C5") $null
Invoke-Step "check_inputs_ic" @("check-inputs", "V5-IMUA-IC") $null
Invoke-Step "preflight_c5" @("preflight", "V5-IMUA-C5", "--out", (Join-Path $d "preflight_c5.json")) $null
Invoke-Step "preflight_ic" @("preflight", "V5-IMUA-IC", "--out", (Join-Path $d "preflight_ic.json")) $null
$dll = "C:\workspace\outrigger_control\03_src\outrigger_sim\native\chrono_hull\bin\chrono_hull_hook.dll"
Invoke-Step "check_inputs_c5_maindll_demo" @("check-inputs", "V5-IMUA-C5") @{ "OUTRIGGER_HULL_HOOK_DLL" = $dll }
Invoke-Step "check_inputs_ic_maindll_demo" @("check-inputs", "V5-IMUA-IC") @{ "OUTRIGGER_HULL_HOOK_DLL" = $dll }
& $py -I -B -X utf8 -m pytest 05_tests/unit/test_v5paper_imua_chrono_rows.py -q -p no:cacheprovider --junitxml (Join-Path $Ev "tests\junit_c1r.xml") *> (Join-Path $Ev "tests\pytest_c1r.log")
$rcs += "pytest_c1r rc=$LASTEXITCODE"
"git status after:" | Out-File -Encoding utf8 -Append (Join-Path $d "head.txt")
git status --porcelain --ignored | Out-File -Encoding utf8 -Append (Join-Path $d "head.txt")
$rcs | Out-File -Encoding utf8 (Join-Path $d "rc.txt")
$rcs
