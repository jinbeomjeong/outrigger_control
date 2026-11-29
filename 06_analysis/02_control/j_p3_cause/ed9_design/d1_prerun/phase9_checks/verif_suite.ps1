$sp = 'C:\Users\jinbeom\AppData\Local\Temp\claude\63917d480778c1ba\c52f3f13-1809-41e7-8ed4-76fbbd933dd2\scratchpad\python-ed9impl'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:MKL_THREADING_LAYER = 'TBB'
$arguments = @('-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'tests',
    '--deselect', 'tests/test_step_check.py::test_real_stage5_done_files',
    '--deselect', 'tests/test_output_count.py::test_real_stage5_output_291_items_for_339_slots')
$proc = Start-Process -FilePath 'C:\ProgramData\miniforge3\envs\python-dev\python.exe' `
    -ArgumentList $arguments -WorkingDirectory 'C:\Users\jinbeom\.claude\tools\verif' `
    -RedirectStandardOutput "$sp\verif.txt" -RedirectStandardError "$sp\verif.err" `
    -NoNewWindow -PassThru
$proc.ProcessorAffinity = [IntPtr]0x0FFF0000
$proc.PriorityClass = 'BelowNormal'
"pid=$($proc.Id)" | Set-Content -Encoding utf8 "$sp\verif.pid"
$proc.WaitForExit()
"exit=$($proc.ExitCode)" | Add-Content -Encoding utf8 "$sp\verif.pid"
