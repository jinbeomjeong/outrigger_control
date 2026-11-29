# Phase 9: the phase 7 / 8 test file set at the new T9'' (worktree ed9-t9g), one process on
# the E cores (0x0FFF0000; the P cores are reserved by the C9'' R3 r2 runner), BelowNormal.
param([Parameter(Mandatory)][string]$Scratch)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$tree = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-t9g'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:NUMBA_CACHE_DIR = "$Scratch\numba"
$env:OUTRIGGER_RECORDS_ROOT = 'C:\workspace\outrigger_control'
$env:HYPOTHESIS_STORAGE_DIRECTORY = "$Scratch\hypothesis"
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
$pattern = '^test_(ed8_|ed9_|v5_|ed7_|r79_|x10_|jp3_rev6|jp3_prelaunch_audit2|jp3_ed5_prelaunch_fix|jp3_addendum_4a8|jp3_addendum_4a4|jp3_12b|jp3_tjr|ed6_).*\.py$'
$files = Get-ChildItem "$tree\05_tests\unit" -File | Where-Object { $_.Name -match $pattern } |
    ForEach-Object { "05_tests/unit/$($_.Name)" }
foreach ($path in @("$here\junit_t9g.xml", "$here\console_t9g_suite.txt", "$here\suite_files_t9g.txt")) {
    if (Test-Path $path) { throw "$path exists" }
}
$files | Set-Content -Encoding utf8 "$here\suite_files_t9g.txt"
$arguments = @('-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rs') + $files +
             @("--junitxml=$here\junit_t9g.xml")
$proc = Start-Process -FilePath 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe' `
    -ArgumentList $arguments -WorkingDirectory $tree `
    -RedirectStandardOutput "$here\console_t9g_suite.txt" `
    -RedirectStandardError "$Scratch\full_t9g.err" -NoNewWindow -PassThru
$proc.ProcessorAffinity = [IntPtr]0x0FFF0000
$proc.PriorityClass = 'BelowNormal'
"pid=$($proc.Id)" | Set-Content -Encoding utf8 "$Scratch\full_t9g.pid"
$proc.WaitForExit()
"exit=$($proc.ExitCode)" | Add-Content -Encoding utf8 "$Scratch\full_t9g.pid"
