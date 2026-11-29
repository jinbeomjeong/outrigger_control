# Phase 9 (audit M3-1): the three ed9 judge test files at the new T9'' (ed9-t9g) without and
# with the phase 8 T9''' plugin (phase8_checks\t9ppp_plugin\t9ppp_sealed_spec.py, reused
# unchanged: ED9_SPEC_SHA256 and RULE_SETS["ed9"] = one 64 hex stand-in after collection).
# Each run: junit xml + console log (+ plugin record) in this folder. E cores only.
param([Parameter(Mandatory)][string]$Scratch)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$plugin = Join-Path (Split-Path -Parent $here) 'phase8_checks\t9ppp_plugin'
$python = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$tree = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-t9g'
$files = @('05_tests\unit\test_ed9_judge_tool.py', '05_tests\unit\test_ed9_stage4_judges.py',
           '05_tests\unit\test_ed9_12ab_judges.py')
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:NUMBA_CACHE_DIR = "$Scratch\numba"
$env:OUTRIGGER_RECORDS_ROOT = 'C:\workspace\outrigger_control'
$head = (git -C $tree rev-parse HEAD).Trim()
$summary = @()
foreach ($run in @(@{name = 't9g_plain'; plugin = $false}, @{name = 't9g_t9ppp'; plugin = $true})) {
    $junit = Join-Path $here "junit_$($run.name).xml"
    $log = Join-Path $here "console_$($run.name).txt"
    $record = Join-Path $here "record_$($run.name).json"
    foreach ($path in @($junit, $log, $record)) {
        if (Test-Path $path) { throw "$path exists" }
    }
    $arguments = @('-m', 'pytest', '-q', '-p', 'no:cacheprovider')
    if ($run.plugin) {
        $env:PYTHONPATH = $plugin
        $env:T9PPP_RECORD = $record
        $arguments += @('-p', 't9ppp_sealed_spec')
    } else {
        Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
        Remove-Item Env:T9PPP_RECORD -ErrorAction SilentlyContinue
    }
    $arguments += $files + @("--junitxml=$junit")
    $proc = Start-Process -FilePath $python -ArgumentList $arguments -WorkingDirectory $tree `
        -RedirectStandardOutput $log -RedirectStandardError "$log.err" -NoNewWindow -PassThru
    $proc.ProcessorAffinity = [IntPtr]0x0FFF0000
    $proc.WaitForExit()
    $summary += [ordered]@{name = $run.name; worktree = 'ed9-t9g'; head = $head;
                           plugin = $run.plugin; exit = $proc.ExitCode;
                           last_line = (Get-Content $log -Tail 1)}
}
$pluginSha = (Get-FileHash (Join-Path $plugin 't9ppp_sealed_spec.py') -Algorithm SHA256).Hash.ToLower()
$document = [ordered]@{plugin = (Join-Path $plugin 't9ppp_sealed_spec.py');
                       plugin_sha256 = $pluginSha; runs = $summary}
$document | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $here 't9ppp_runs.json')
$summary | ForEach-Object { "$($_.name) exit=$($_.exit) $($_.last_line)" }
