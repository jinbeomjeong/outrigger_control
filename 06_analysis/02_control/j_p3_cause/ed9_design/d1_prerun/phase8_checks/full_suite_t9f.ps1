$ErrorActionPreference = 'Stop'
$sp = 'C:\Users\jinbeom\AppData\Local\Temp\claude\63917d480778c1ba\c52f3f13-1809-41e7-8ed4-76fbbd933dd2\scratchpad\python-ed9impl'
$out = 'C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\phase8_checks'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:NUMBA_CACHE_DIR = "$sp\numba"
$env:OUTRIGGER_RECORDS_ROOT = 'C:\workspace\outrigger_control'
$env:HYPOTHESIS_STORAGE_DIRECTORY = "$sp\hypothesis"
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
# the same file set as phase 7 (junit_t9e.xml): the judge / run-path test files
$tree = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-t9f'
$pattern = '^test_(ed8_|ed9_|v5_|ed7_|r79_|x10_|jp3_rev6|jp3_prelaunch_audit2|jp3_ed5_prelaunch_fix|jp3_addendum_4a8|jp3_addendum_4a4|jp3_12b|jp3_tjr|ed6_).*\.py$'
$files = Get-ChildItem "$tree\05_tests\unit" -File | Where-Object { $_.Name -match $pattern } |
    ForEach-Object { "05_tests/unit/$($_.Name)" }
$files | Set-Content -Encoding utf8 "$out\suite_files_t9f.txt"
if (Test-Path "$out\junit_t9f.xml") { throw "junit_t9f.xml exists" }
$arguments = @('-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-rs') + $files +
             @("--junitxml=$out\junit_t9f.xml")
$proc = Start-Process -FilePath 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe' `
    -ArgumentList $arguments -WorkingDirectory 'C:\workspace\outrigger_control\.claude\worktrees\ed9-t9f' `
    -RedirectStandardOutput "$sp\full_t9f.out" -RedirectStandardError "$sp\full_t9f.err" `
    -NoNewWindow -PassThru
# E cores only (16-27): the P cores are reserved by the C9'' R3 reproduction runner
$proc.ProcessorAffinity = [IntPtr]0x0FFF0000
$proc.PriorityClass = 'BelowNormal'
"pid=$($proc.Id)" | Set-Content -Encoding utf8 "$sp\full_t9f.pid"
$proc.WaitForExit()
"exit=$($proc.ExitCode)" | Add-Content -Encoding utf8 "$sp\full_t9f.pid"
