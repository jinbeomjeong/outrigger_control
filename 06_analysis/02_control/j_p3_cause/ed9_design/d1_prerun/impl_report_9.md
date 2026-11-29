# 판 9 구현 9차 보고 (사용자 결정 M3-1 (가), 2026-11-29)

## 0. 요약
| 항목 | 결과 |
|---|---|
| 새 T9″ | `b59f5b90002568907e0c563fa96eb8918a83c821`. 부모는 C9″ `a756d5cc0d3656bc3fde6eabe9a33903310dcecb`(직계)이고 커밋은 하나다. `f99d65a6` 위에서 고친 뒤 `reset --soft a756d5cc`로 합쳤다. 브랜치는 `ed9-impl`이다. |
| worktree | `C:\workspace\outrigger_control\.claude\worktrees\ed9-t9g`(detached). **잠금은 메인이 한다.** 시험 뒤 `status --ignored`는 0줄이다(5절). |
| 판정 코드 | 바꾸지 않았다. `git diff --stat f99d65a6 b59f5b90`에는 `05_tests/unit/test_ed9_12ab_judges.py` 한 파일만 나온다(+372/−1). `git diff --name-only a756d5cc b59f5b90`은 판정 도구 4개와 시험 3개로, 8차와 같은 목록이다. |
| 12a `t12` | 봉인 판독으로 끝까지 돈다. `--design-reading`은 없다. 135쌍, J-P3 판정 행 1(> 0), pass |
| 12a `dg3-judge` | 봉인 판독으로 끝까지 돈다. 135줄 모두의 judge 파일을 쓴다. r79 채점 하위 프로세스는 대체했다(3절). |
| 12b | 봉인 판독에서 decide(VBKN0 b1·b2) → `decided` → judge(VBKN 대 VBKN0) → pass. sha가 다른 `--spec`이면 `_cmd_decide`의 spec 대조(`jp3_12b_judge_ed7.py:119·124·160`)에서 setting_defect가 된다. |
| T9‴ 흉내 | phase8 플러그인을 바꾸지 않고 다시 썼다. ed9 시험 3파일 109 passed, 실패 0 |
| 전체 시험 | 7·8차와 같은 파일 집합에서 2208개 중 2175 passed, 33 skipped, 실패 0. `junit_skips --critical` 종료 0 |
| 명령표 | 6절에 한 표로 정리했다. `$R`은 `r3_runs_c9c_r2`이고, r3c는 step_check에서 뺐다. 종료 코드가 0이 아니면 throw하고, 출력이 이미 있으면 거부한다. R4는 `ed9-t9g`에서 돌려 `r4_b59f5b90`에 쓴다. |
| (선택) step_check | `--no-clobber`을 더했다. 기본 동작은 그대로다. README·CHANGELOG·docs를 고쳤고, verif 639 passed / 1 skipped / 2 deselected다. |

## 1. 시험 변경 (`test_ed9_12ab_judges.py`만)
- 공통 helper
  - `_sealed_spec`
    - 합성 spec 문서(`<spec>\jp3_remedy_spec_v9_rules.md`)를 만든다.
    - `RULE_SETS["ed9"]`를 `run_commit=TEST_COMMIT`, `spec_sha256=<그 문서의 sha256>`로 monkeypatch한다.
    - 그래서 `edition_8(ed9)` 안에서는 `ed7.SPEC_V7_SHA256`이 이 sha가 된다.
  - `_sidecar`: `<stem>.d1_switch.json`을 만든다.
- **12a `t12`**
  - `test_12a_t12_sealed_reading_judges_the_bundle_to_the_end`
    - 입력은 생산자 꼴 VBN·VBN0 두 쪽이다.
      - 135키(L2 1, L3 134, g6 계열이라 k = 1)
      - `_CM_ED8` 태그, `d1_settings`, 설정의 `hydraulic_options`
      - LSB·probe 정체성은 T4h meta에 둔다.
      - meta `keys_file` = 저장 H-6 sha·135. 값은 `fixed.H6_SHA256` 상수만 쓰고 H-6 파일은 읽지 않는다.
      - 사이드카 `ed9_12a`, C9 `.done`
      - VBN 쪽에만 ③ rev 7 기록(L2 normal, L3 conservative)과 조건 배열(0)을 둔다.
      - judge 파일은 모든 줄을 이름으로 든다.
    - CWD는 입력과 다른 폴더다.
    - 확인한 것
      - 종료 0, pass, 세 분류 모두 비어 있음
      - pairs 135, `J-P3.runs_judged` 1, `jp3_outcome` pass
      - `rev7_condition` judged_lines 1, "해당 없음" 기록
      - 표지 세 키가 있고 `design_reading`은 없다.
  - `test_12a_t12_sealed_reading_refuses_edition_8_lines`: 같은 꼴의 판 8 줄(`_CM` 없음, `d1_settings` 없음)은 종료 2 setting_defect다. 두 쪽 모든 줄이 결함으로 잡힌다(≥ 270).
- **12a `dg3-judge`**: `test_12a_dg3_judge_sealed_reading_writes_the_judge_file`
  - `--setting VBN`
  - L1 reference run: L1 키 `rejudge.L1_KEY_COUNT`(102)개, plant_truth, meta `keys_file`, 사이드카 `ed9_l1ref`
  - `.done` 두 개
  - 결과: 종료 0, `judge_rows` {135, 0, 0, 135}, `judge_sha256` 일치, 표지 있음
- **12b**
  - `test_12b_sealed_reading_decides_and_judges_to_the_end`
    - world는 판 7 시험 world7의 꼴이다. 바꾼 것은 C9 단계 기록과 ed9 행(`_CM` 태그, `d1_settings`, VBKN0·VBKN 정체성, VBKN ③ rev 7)이다. 각 run 파일에 `ed9_12b` 사이드카를 붙였다.
    - (1) 다른 sha의 `--spec`: 종료 2, `spec_v7_is_sealed` false, "the sealed jp3_remedy_spec_v7.md is not the one …"(160행 경로)
    - (2) 맞는 `--spec`
      - 종료 0, `decided`, `spec_v7_is_sealed` true, `inputs_sha256.spec_v7` = sha
      - `decision_shape_problems` [], blocks [b1, b2], `k_allow` = `allow_k` = `p_pred.k_allow`
      - `rule_allow_k` = `RULE_ED9`
    - (3) 조건 배열을 더한 뒤 judge
      - 종료 0, pass, problems 비어 있음
      - `n_opp` > 0, `ready_rule` pass, `no_event_lines` = `judged_lines` > 0
    - decision·judge 문서 모두 표지가 있고 `design_reading`은 없다.
  - `test_12b_sealed_reading_refuses_edition_8_rows`: 판 8 행 world는 봉인 ed9 판독에서 decide 종료 2, "VBKM0 identity problems"다.
- 8차 시험 `test_12b_sealed_reading_reaches_the_edition_5_judge`는 그대로 남겼다. docstring 한 줄만 바꿨다.

## 2. 판정 코드를 바꾸지 않은 근거
- 다섯 시험 모두 판정 코드 수정 없이 처음 실행에서 기대대로 돌았다. 12b 첫 판의 실패는 합성 selection의 키가 빠졌던 8차 때 일이고, 이번 차와는 상관없다.
- 판정 경로에서 ed9 이름으로 처음 끝까지 돈 부분은 다음과 같다. 모두 통과했다.
  - t12: `judge_t12`, `bundle_problems`(ed7), `add_condition`, `_check_lines`(VBN P4 증거), `_dg3_j_p3`(VBN = ED6_BUNDLE)
  - 12b: `_cmd_decide`(spec 대조), `_decide`(P-pred), `judge_pairs` + 조건, `revision_problems`
- 재감사 3 M3-1의 "[추정] 12a t12 판정 행 0 처리"는 기존 판 6 시험 `test_ed6_tjr_12a.py::test_vbl_jp3_judged_rows_other_than_1`이 같은 `_dg3_j_p3`로 덮는다. 0행이면 not_judgeable이다. ed9에서 판정 행이 1인 경로는 이번에 끝까지 확인했다.

## 3. 대체한 것 (공개)
- t12 시험과 12b 판 5 시험은 `h8_noise_judge_4368.grade_lines`를 "모든 줄 pass"로 monkeypatch한다. 판 5 저장자료 시험과 같은 patch이고, r79 채점은 이 시험의 대상이 아니다.
- dg3-judge 시험은 `h8.run_r79_judge`(r79_sensor_judge 하위 프로세스)를 "입력 줄 모두를 이름으로 든 judge 파일"로 바꿨다. 실제 채점과 `--s4-late-loc` 동작은 시험되지 않는다.
- 12b world는 판 5·7의 합성 world(`test_jp3_12b_tools`의 plan.select edition 6, Arm)를 다시 쓴다. 판 9 실행 출력 꼴과 다를 수 있는 곳은 r79 T4h meta 필드뿐이다. 이 world는 LSB 정체성을 행에 둔다. 판 7 시험과 같은 방식이다.

## 4. T9‴ 흉내 (근거 `…\d1_prerun\phase9_checks\`)
- `t9ppp_runs.ps1 -Scratch <scratch>`로 돌렸다. E코어 0x0FFF0000이고 worktree는 ed9-t9g다.
- 플러그인은 `phase8_checks\t9ppp_plugin\t9ppp_sealed_spec.py`를 바꾸지 않고 썼다. sha는 `t9ppp_runs.json`의 `plugin_sha256`에 있다.

  | run | 플러그인 | 종료 | 결과 |
  |---|---|---|---|
  | t9g_plain | 없음 | 0 | 109 passed |
  | t9g_t9ppp | 있음 | 0 | 109 passed |

- `record_t9g_t9ppp.json`
  - before는 자리표시 둘이다.
  - after는 같은 64 hex다(대역 값, 실제 봉인값 아님).
  - collected 109, `judge_file`은 ed9-t9g의 `jp3_ed8_judge.py`다.
- `junit_skips`로 두 junit을 함께 읽었다: 218 passed, skip 0, 종료 0(`skips_t9ppp.json`).

## 5. 전체 시험 (T9″ b59f5b90)
- `full_suite_t9g.ps1 -Scratch <scratch>`(근거 폴더에 사본이 있다)
  - 파일 집합은 7·8차와 같은 정규식이다(`suite_files_t9g.txt`).
  - dynamics-dev 단일 프로세스, E코어, BelowNormal로 돌렸다. 시작 전 `cpu-scheduler status`에는 예약이 없었다(08:32). 그래도 지시대로 E코어로 돌렸다.
  - 걸린 시간은 44분 25초다.
- 결과
  - 2208개 중 2175 passed, 33 skipped(pychrono 31, `X10_BASE_ROOT` 2, 7·8차와 같음), 0 failed
  - 8차보다 5건 많다. 이번에 더한 시험 수와 같다(`junit_t9g.xml`, `console_t9g_suite.txt`).
- `junit_skips` 출력 줄: `{"status": "ok", "ok": true, "exit_code": 0, "tool": "junit_skips", "command": "check", "reports": 1, "tests": 2208, "passed": 2175, "failed": 0, "errors": 0, "skipped": 33, "xfailed": 0, "xpassed": 0, "critical_skipped": 0, "error": 0, "warning": 0, "info": 33, "categories": {"skipped": 33}}`
- 실행 뒤 ed9-t9g에 `__pycache__` 11개가 생겼다.
  - 원인 추정: `-I`로 띄운 자식은 `PYTHONDONTWRITEBYTECODE`를 무시한다.
  - 이번 실행의 것이라 지웠다. 그 뒤 ed9-t9g와 ed9-impl의 `status --ignored`는 둘 다 0줄이다.
- ruff·codespell(`test_ed9_12ab_judges.py`): All checks passed, 0건
- SUMS: `baseline_check write-sums phase9_checks --recursive` 출력 줄은 `"entries": 24, … "sha256": "b1624e4de238278cfe47e73984b7dd5c7defa49c52a830c1b7283bb26cc04f73"`이다.
  - `sums` 검증은 mismatch 0, missing 0이다.
  - `cited_untracked`만 남는다(아직 커밋 전).

## 6. 재현 명령표 (8차 6절 대체, 한 표)
- **첫 Root `ed9_design\r3_runs_c9c\`는 어떤 대조에도 쓰지 않는다.** R3a·R3b·R3c 실행은 r2 러너(`runner_r3_c9c_r2.ps1`)가 이미 했다. 아래는 실행 뒤 대조·판독이다.
- **열기 전에 확인할 것**: c·x 명령의 폴더 이름(`<단계>_a1`)은 러너가 정한다. 나는 r2 아래를 열지 않았다.
  - 먼저 1단계 step_check 출력 `steps[].folder`로 실제 이름이 `_a1`인지 확인한다.
  - 다르면 아래 경로의 `_a1`을 그 이름으로 바꾼다.
- 공통 변수와 helper(PowerShell 7)
```powershell
$Pwsh = 'C:\Users\jinbeom\AppData\Local\Microsoft\WindowsApps\Microsoft.PowerShell_8wekyb3d8bbwe\pwsh.exe'
$Py   = 'C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe'
$PyD  = 'C:\ProgramData\miniforge3\envs\python-dev\python.exe'
$C9c  = 'a756d5cc0d3656bc3fde6eabe9a33903310dcecb'
$WT   = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-c9c'
$WTD  = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-diag'      # DG 8e0bce462fd3531bf75df3d093199b38d5b259e6
$WTJ  = 'C:\workspace\outrigger_control\.claude\worktrees\ed9-t9g'       # T9'' b59f5b90002568907e0c563fa96eb8918a83c821
$J    = 'C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause'
$R    = "$J\ed9_design\r3_runs_c9c_r2"                                   # B3-1: every row below
$O    = "$J\ed9_design\r3_runs"                                          # C9' R3 / R4 baseline
$P    = "$J\ed9_design\d1_prerun"
$S    = "$J\j9_runs\56849248"
$G    = "$J\ed8_design\stage5_aa_diag"
$K    = "$J\ed8_design\keys_seal_41e107e9\heldout_g_ed8.json"
$Tool = 'C:\Users\jinbeom\.claude\tools\verif\step_check.py'
function Invoke-Checked([string]$Name, [string]$Out, [scriptblock]$Command) {
    if ($Out -and (Test-Path $Out)) { throw "${Name}: $Out exists (never rewritten)" }
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "${Name}: exit $LASTEXITCODE" }
}
New-Item -ItemType Directory -Force "$R\cmp" | Out-Null
$A_off = "$R\r3a_off_a756d5cc"; $B_on = "$R\r3b_on_a756d5cc"; $Cdiag = "$R\r3c_diag_a756d5cc"
$A3 = "$A_off\ho_v0_a1\ed8_heldout_v0.jsonl", "$A_off\ho_aa2_a1\ed8_heldout_aa2.jsonl", "$A_off\ho_aa3_a1\ed8_heldout_aa3.jsonl"
$B3 = "$B_on\ho_v0_a1\ed9_heldout_v0.jsonl", "$B_on\ho_aa2_a1\ed9_heldout_aa2.jsonl", "$B_on\ho_aa3_a1\ed9_heldout_aa3.jsonl"
$S3 = "$S\ho_v0_a1\ed8_heldout_v0.jsonl", "$S\ho_aa2_a1\ed8_heldout_aa2.jsonl", "$S\ho_aa3_a1\ed8_heldout_aa3.jsonl"
$Ass = "$A_off\same_shape_off_a1\ed9_heldout_same_shape_off.jsonl"; $Bss = "$B_on\same_shape_a1\ed9_heldout_same_shape.jsonl"
$Acv = "$A_off\census_v0_off_a1\ed9_census_v0_off.jsonl";           $Bcv = "$B_on\census_v0_a1\ed9_census_v0.jsonl"
function Stored-Args([string[]]$Files) { $Files | ForEach-Object { '--stored', $_ } }
function New-Args([string[]]$Files) { $Files | ForEach-Object { '--new', $_ } }
```

| # | 명령 (모두 `$R` = r2) | 기대 |
|---|---|---|
| 1 step_check(R2-2, M3-2) | `$ts = "$R\cmp\step_check_tool.sha256"; if (Test-Path $ts) { throw "$ts exists" }; (Get-FileHash $Tool -Algorithm SHA256).Hash.ToLower() \| Set-Content -Encoding ascii $ts` 다음 `foreach ($root in 'r3a_off_a756d5cc','r3b_on_a756d5cc') { $o = "$R\cmp\step_check_$root.json"; Invoke-Checked "step_check $root" $o { & $PyD -I -B $Tool "$R\$root\*.done" --form step_ed9 --expect-commit $C9c --out $o --format json --no-clobber } }`. r3c는 넣지 않는다(`.done` 없음, R3c 정체성은 `--expect-head`와 출력 jsonl이 담는다). | 각 종료 0, steps 5. 보고 `steps[].done_sha256`·`folder` |
| 2 스캔 | `Invoke-Checked scan "$R\cmp\scan_same_shape_off.json" { & $PyD -I -B $P\scripts\scan_d1_step_rows.py --rows $Ass --group same_shape_off --out "$R\cmp\scan_same_shape_off.json" }` | 종료 0(1이면 멈춤, Y9-3) |
| 3 c1 | `Invoke-Checked c1 "$R\cmp\c1.json" { & $PyD -I -B $P\scripts\compare_identity.py @(Stored-Args $S3) @(New-Args $A3) --expect-switch off --out "$R\cmp\c1.json" }` | identical |
| 4 c2 | `… compare_identity.py @(Stored-Args $S3) @(New-Args $B3) --allowed-from $P\scan_d1_step.json --allowed-group stage5_v0 --require-allowed-change --expect-switch on --require-prior "$R\cmp\c1.json" --out "$R\cmp\c2.json"` | as_expected |
| 5 c3 | `… --stored $Ass --new $Bss --expect-switch on --allowed-from "$R\cmp\scan_same_shape_off.json" --allowed-group same_shape_off --require-allowed-change --out "$R\cmp\c3.json"` | 허용 집합이 비었으면 identical, 아니면 as_expected |
| 6 c4 | `… --stored C:\workspace\outrigger_control\06_analysis\03_hydraulic\coupled\v5\main.jsonl --new $Acv --only-setting V0 --expect-switch off --stored-tag-absent final_C4G2_LAS_K1 --out "$R\cmp\c4.json"` | identical |
| 7 c5 | `… --stored $Acv --new $Bcv --expect-switch on --allowed-from $P\scan_d1_step.json --allowed-group census_v0_main --require-allowed-change --require-prior "$R\cmp\c4.json" --out "$R\cmp\c5.json"` | as_expected(c4가 identical이 아니면 도구가 종료 2) |
| 8 c6a·c6b·c6c | 저장 진단 파일 하나씩 돌린다(`$G\runs_trace_on.jsonl`, `$G\diag2\D_sweep_gyro_off_trace_on.jsonl`, `$G\diag2\E_sweep_ext_gyro_off_trace_on.jsonl`): `… --stored <파일> --new "$Cdiag\off_plain.jsonl" --subset-of-new --expect-switch off --stored-tag-absent final_C4G2_LAS_K1 --out "$R\cmp\c6a.json"`(b·c 같은 꼴) | identical × 3 |
| 9 c7 | `… --stored "$Cdiag\off_plain.jsonl" --new "$Cdiag\on_plain.jsonl" --expect-switch on --allowed-from $P\r3c_expected_d1_step.json --allowed-group r3c_expected --require-allowed-change --stored-path-under $WT --new-path-under $WT --require-prior "$R\cmp\c6a.json" --require-prior "$R\cmp\c6b.json" --require-prior "$R\cmp\c6c.json" --out "$R\cmp\c7.json"` | as_expected(9 job 바뀜, 50 같음) |
| 10 c8 | `… --stored "$Cdiag\on_plain.jsonl" --new "$Cdiag\on_trace.jsonl" --with-d1-reasons --stored-path-under $WT --new-path-under $WTD --out "$R\cmp\c8.json"` | identical. differs이면 ③만 버리고 ② 판정은 유지한다. **이 줄은 종료 1이어도 throw하지 않는다**(아래 주). |
| 11 c9 | `… --stored "$Cdiag\on_plain.jsonl" @(New-Args ($B3 + $Bss)) --only-common --expect-compared 5 --with-d1-reasons --out "$R\cmp\c9.json"` | identical |
| 12 x1 | `… @(Stored-Args "$O\r3a_off_15d3a4a4\ho_v0_a1\ed8_heldout_v0.jsonl", "$O\r3a_off_15d3a4a4\ho_aa2_a1\ed8_heldout_aa2.jsonl", "$O\r3a_off_15d3a4a4\ho_aa3_a1\ed8_heldout_aa3.jsonl", "$O\r3a_off_15d3a4a4\same_shape_off_a1\ed9_heldout_same_shape_off.jsonl", "$O\r3a_off_15d3a4a4\census_v0_off_a1\ed9_census_v0_off.jsonl") @(New-Args ($A3 + $Ass + $Acv)) --expect-switch same --with-d1-reasons --out "$R\cmp\x1.json"` | identical(1463) |
| 13 x2 | 같은 꼴로 `$O\r3b_on_15d3a4a4\…`의 다섯 파일(`ho_v0_a1\ed9_heldout_v0.jsonl`, `ho_aa2_a1\ed9_heldout_aa2.jsonl`, `ho_aa3_a1\ed9_heldout_aa3.jsonl`, `same_shape_a1\ed9_heldout_same_shape.jsonl`, `census_v0_a1\ed9_census_v0.jsonl`)과 `@(New-Args ($B3 + $Bss + $Bcv))`, `--out "$R\cmp\x2.json"` | identical(1463) |
| 14 x3a·x3b·x3c | `off_plain`·`on_plain`·`on_trace` 각각: `… --stored "$O\r3c_diag_15d3a4a4\<이름>.jsonl" --new "$Cdiag\<이름>.jsonl" --expect-switch same --with-d1-reasons --out "$R\cmp\x3_<이름>.json"` | identical(59씩) |
| 15 R4 | `Push-Location $WTJ; Invoke-Checked R4 "$R\r4_b59f5b90\ho_k_selection.json" { & $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading --keys $K --grid-keys $J\ed6_design\keys\confirm_b_grid192.json --grid-root C:\workspace\outrigger_control --v0-rows $B3[0] --step-done "$B_on\ho_v0.done" --v0-rows $B3[1] --step-done "$B_on\ho_aa2.done" --v0-rows $B3[2] --step-done "$B_on\ho_aa3.done" --same-shape-rows $Bss --same-shape-step-done "$B_on\same_shape.done" --out "$R\r4_b59f5b90\ho_k_selection.json" }; Pop-Location` | 종료 0 또는 1(frozen/stop, 판정 상태). **종료 1에서 throw하지 않으려면 이 줄만 `Invoke-Checked` 대신 직접 부르고 `$LASTEXITCODE -notin 0,1`이면 throw한다**(아래 주) |
| 16 x4 | `Invoke-Checked x4 "$R\cmp\x4.json" { & $PyD -I -B $P\scripts\compare_selection.py --reference $O\r4_c79b009a\ho_k_selection.json --new "$R\r4_b59f5b90\ho_k_selection.json" --expect-status frozen --expect-run-commit-change 15d3a4a4f0d3244c242e98856d2228160d090b2d $C9c --out "$R\cmp\x4.json" }` | identical(입력 job 1363). `x4.json`은 다시 쓸 수 없다. |

- 주
  - (a) 3~14행의 `…`은 `& $PyD -I -B $P\scripts\compare_identity.py`이고, 각 행을 `Invoke-Checked <이름> <그 행의 --out> { … }`로 감싼다.
  - (b) **종료 코드 처리를 확인해야 한다.**
    - 내가 아는 범위에서 `compare_identity`는 identical·as_expected이면 0, differs이면 1, 입력 오류이면 2다. 그래서 0이 아니면 throw하는 것이 "기대와 다르면 멈춤"과 같다.
    - 다만 c8은 differs여도 "③만 버림"이 규칙이다. 그래서 c8은 throw 대상에서 뺐다.
    - R4는 판정 상태 stop을 종료 1로 낸다. 그래서 R4도 throw 대상에서 뺐다.
    - 이 두 예외가 규칙 문면(7.5.1·11.1)과 맞는지는 규칙 작성자가 정한다(확인 필요 2).
  - (c) R3 실행 줄(1·2·3단계 러너)은 다시 띄우지 않는다. 단계마다 `key_presence --absent-key error …`(11.1)는 r2 러너가 이미 돌렸다(재감사 3의 러너 diff에 `key_presence` 경로가 있다). 다시 확인하려면 출력 jsonl마다 `& $PyD -I -B C:\Users\jinbeom\.claude\tools\verif\key_presence.py <jsonl> --absent-key error --key controller_tag --key commands_sha256 [--key d1_settings]`를 돌린다.
  - (d) step_check는 `--no-clobber`(3번 작업, 7절)를 쓴다. 이 옵션이 없는 옛 판으로 돌리면 종료 2(unrecognized)가 난다. 도구 sha는 1행이 파일로 남긴다. 2026-11-29 수정 뒤 판은 `4ae6b3f7…`이고, 목록은 `phase9_checks\verif_after_sha256.txt`에 있다.

## 7. (선택) `tools/verif/step_check.py --no-clobber`
- 변경
  - `--out`이 이미 있으면 작업 전에 InputError → 종료 2이고, 아무것도 쓰지 않는다.
  - `--out` 없이 주면 종료 2다.
  - 옵션을 주지 않으면 예전처럼 덮어쓴다. **기본 동작은 바뀌지 않는다.**
  - 공용 `_findings.add_report_arguments`는 바꾸지 않았다. 다른 도구 폴더의 사본 모듈과 어긋나지 않게 이 도구에만 더했다(사용자 결정 2026-11-28, copy_sync_check 대상).
- 문서: module docstring, `docs\step_check.md`(옵션 설명·예·종료 코드), README 도구 표 한 줄, "마지막 실행" 줄, CHANGELOG 2026-11-29 줄
- 시험: `test_no_clobber_refuses_an_existing_report` 1건
  - 새 파일을 쓰고 `done_sha256`이 맞는지 본다.
  - 같은 명령을 다시 주면 종료 2이고 바이트가 그대로다.
  - `--out` 없이 주면 종료 2다.
  - 옵션 없이 주면 덮어쓴다.
  - 결과는 `test_step_check.py` 32 passed, 1 deselected(`j9_runs` 실데이터 시험)다.
- verif 전체(`verif_suite.ps1`, E코어 직렬): 642개 중 639 passed, 1 skipped(J4a `junit_wt.xml`, 예전부터), 2 deselected(`j9_runs` 실데이터 2건), 472 s
  - verif 전체가 도는 동안 줄바꿈만 다른 형식 수정을 두 파일에 했다. 그 뒤 `test_step_check.py`를 다시 돌려 32 passed였다(`console_test_step_check.txt`).
- 정적 점검
  - ruff check: 남은 2건(DTZ007 287행, RUF007 313행)은 둘 다 이번에 고치지 않은 줄이다.
  - `ruff format --check`: 남은 diff는 296행(이번에 고치지 않은 줄) 하나다.
  - codespell 0건
- 수정 전 사본: `phase9_checks\history_tools\`(step_check `b724e8dd`, test `08daf481`, README `4e4e3b1e`, CHANGELOG `4afb5180`, docs `7ea81cae`)

## 8. 동작·공개 API 변경
- 판정 코드·러너: 없다.
- verif `step_check`: 선택 옵션 `--no-clobber`를 더했다. 기본은 그대로다.
- 시험: `test_ed9_12ab_judges.py`에 helper와 시험 5건을 더했다.

## 9. 확인 필요
1. **명령표 폴더 이름**: r2의 `<단계>_a1`을 1행 step_check 출력으로 먼저 확인한다(6절 머리). x3 출력 이름(`x3_<이름>.json`)은 이번에 내가 정했다. 4차에는 이름이 없었다.
2. **종료 코드 예외 두 곳**(6절 주 b): c8 differs(③ 버림)와 R4 종료 1(stop)을 멈춤에서 빼는 것이 7.5.1·11.1 문면과 맞는지 정해야 한다. 규칙 작성자 몫이다.
3. **초안 문면**(규칙 작성자·메인)
   - 11.2 T9″ = `b59f5b90`
   - 7.5.1 `<S9R_T9PP_COMMIT>`·`r4_<8자>` = `b59f5b90`
   - 12.1 도구 칸 step_check sha(`4ae6b3f7…`, `--no-clobber`)
4. **f99d65a6·fda4a990 도달성**: 브랜치는 b59f5b90을 가리킨다. 옛 T9″들은 잠긴 worktree(`ed9-t9f`, `ed9-t9e` 등)의 HEAD로만 남아 있다. 태그·브랜치를 거는 일은 메인 몫이다.

## 위임 필요
- **verif-protocol-auditor**: 새 T9″ `b59f5b90`(시험만, M3-1 해소), 6절 명령표(B3-1·M3-2 해소), `step_check --no-clobber`를 다시 감사한다.
- **control-expert(규칙 작성자)**: 확인 필요 2·3
- 메인: ed9-t9g 잠금(잠그기 전 `status --ignored` 0줄 확인), 확인 필요 4

## 공개(실제 행위)
- **Read**
  - `audit_c9c\report_3.md`(Grep으로 M3-1·M3-2·B3-1 앞뒤 줄)
  - 판정 코드: `jp3_12b_judge_ed7.py` 전체, `jp3_12b_judge_ed8.py` 전체, `jp3_tjr_judge_ed7.py`·`jp3_tjr_judge_ed8.py` 전체, `jp3_tjr_judge.py` 1-175·560-1203·1690-1877행, `jp3_ed7_judge.py` 300-589행, `jp3_ed8_judge.py` 335-445행, `jp3_baseline_compare.py` 300-450행, `jp3_12b_judge.py` 일부 Grep 줄
  - 시험: `test_ed7_judge.py` 1076-1292행 등, `test_jp3_12b_tools.py` 229-468행, `test_ed6_tjr_12a.py` 전체, `test_jp3_ed5_s1_stored.py` 150-289행(모두 코드만)
  - `impl_report_3.md` 9절, `impl_report_4.md` 9절
  - verif `_cli.py`·`_findings.py` 일부, `step_check.py` 일부, `test_step_check.py` 일부, `docs\step_check.md` 30-41행, CHANGELOG 앞부분, README 150행
- **Grep**: 코드·시험·문서 경로만 지정했다. `r3_runs_c9c\`·`r3_runs_c9c_r2\`·j9_runs·P8-2·판 8 판정서 6·7절 금지 경로는 열지 않았다(Read·Grep·Glob 모두).
  - `test_jp3_ed5_s1_stored.py`·`test_ed6_tjr_12a.py`는 그 안에 j9_runs 경로 상수가 있다. 시험 코드만 읽었고, 그 시험들이 읽는 자료는 열지 않았다.
  - 전체 시험 집합에는 저장자료를 읽는 시험이 들어 있다. 7·8차와 같은 집합이고, 결과는 건수만 봤다.
- **실행**
  - 시험은 4·5·7절과 같다. 모두 E코어 0x0FFF0000으로 돌렸다.
  - t12 첫 시도 2건은 고정 없이 한 번 돌렸다(5.8 s).
  - `cpu-scheduler status` 1회
- **쓰기**
  - 커밋 1개(`ed9-impl`, `reset --soft` 뒤), worktree `ed9-t9g`
  - `phase9_checks\` 24개 파일과 SHA256SUMS(`history_tools\` 5개 포함)
  - `tools\verif` 5개 파일: step_check.py, tests\test_step_check.py, README.md, CHANGELOG.md, docs\step_check.md
  - ed9-t9g `__pycache__` 11개를 지웠다(이번 실행이 만든 것).
  - scratch `python-ed9impl\`와 `python-ed9impl-skips\`는 모두 지웠다.
- 프로세스: 내가 띄운 pytest만 썼고 모두 스스로 끝났다. 내가 종료한 프로세스는 없다.
- 사용한 스킬: 없음
