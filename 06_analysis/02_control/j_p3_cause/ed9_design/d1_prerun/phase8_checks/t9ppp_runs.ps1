# Phase 8 (audit B2-1): the three ed9 judge test files at T9'' and in the T9''' imitation.
#   t9f_plain   : worktree ed9-t9f (new T9''), no plugin
#   t9f_t9ppp   : worktree ed9-t9f with the plugin t9ppp_sealed_spec (ED9_SPEC_SHA256 = 64 hex)
#   t9e_t9ppp   : worktree ed9-t9e (old T9'' fda4a990) with the plugin: the negative control
#                 (the B2-1 failures the old tests have in the T9''' state)
# Each run: junit xml + console log (+ plugin record) in this folder. E cores only.
param([Parameter(Mandatory)][string]$Scratch)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$worktrees = 'C:\workspace\outrigger_control\.claude\worktrees'
$files = @('05_tests\unit\test_ed9_judge_tool.py', '05_tests\unit\test_ed9_stage4_judges.py',
           '05_tests\unit\test_ed9_12ab_judges.py')
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:NUMBA_CACHE_DIR = "$Scratch\numba"
$env:OUTRIGGER_RECORDS_ROOT = 'C:\workspace\outrigger_control'
$runs = @(
    @{name = 't9f_plain'; tree = 'ed9-t9f'; plugin = $false},
    @{name = 't9f_t9ppp'; tree = 'ed9-t9f'; plugin = $true},
    @{name = 't9e_t9ppp'; tree = 'ed9-t9e'; plugin = $true})
$summary = @()
foreach ($run in $runs) {
    $junit = Join-Path $here "junit_$($run.name).xml"
    $log = Join-Path $here "console_$($run.name).txt"
    $record = Join-Path $here "record_$($run.name).json"
    foreach ($path in @($junit, $log, $record)) {
        if (Test-Path $path) { throw "$path exists" }
    }
    $arguments = @('-m', 'pytest', '-q', '-p', 'no:cacheprovider') + $files + @("--junitxml=$junit")
    if ($run.plugin) {
        $env:PYTHONPATH = Join-Path $here 't9ppp_plugin'
        $env:T9PPP_RECORD = $record
        $arguments = @('-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-p', 't9ppp_sealed_spec') +
            $files + @("--junitxml=$junit")
    } else {
        Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
        Remove-Item Env:T9PPP_RECORD -ErrorAction SilentlyContinue
    }
    $tree = Join-Path $worktrees $run.tree
    $head = (git -C $tree rev-parse HEAD).Trim()
    $proc = Start-Process -FilePath $python -ArgumentList $arguments -WorkingDirectory $tree `
        -RedirectStandardOutput $log -RedirectStandardError "$log.err" -NoNewWindow -PassThru
    $proc.ProcessorAffinity = [IntPtr]0x0FFF0000
    $proc.WaitForExit()
    $summary += [ordered]@{name = $run.name; worktree = $run.tree; head = $head;
                           plugin = $run.plugin; exit = $proc.ExitCode;
                           last_line = (Get-Content $log -Tail 1)}
}
$summary | ConvertTo-Json -Depth 3 | Set-Content -Encoding utf8 (Join-Path $here 't9ppp_runs.json')
$summary | ForEach-Object { "$($_.name) exit=$($_.exit) $($_.last_line)" }
