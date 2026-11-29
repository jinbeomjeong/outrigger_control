# 판 9 구현 10차 보고: 봉인 전 2 대조 실행 준비 (재감사 4 M4-1·M4-2, 2026-11-29)

판정이 아니다. 경로 1 쪽 구현이다. 결과 폴더(`r3_runs_c9c\`·`r3_runs_c9c_r2\`)는 열지 않았다.

## 0. 요약
| 항목 | 결과 |
|---|---|
| M4-2 `status_check.py` | 보고 json 여럿과 기대 표 json을 받아 칸별 일치 여부만 쓴다. 값은 쓰지도 출력하지도 않는다(불일치 때도). 종료 코드: 0 일치, 1 불일치, 2 입력 오류(보고 없음·칸 없음·표 오류·`--through` 없는 이름·`--out` 있음), 3 도구 오류 |
| M4-2 `expected_status_r2.json` | 18행이다: 스캔, c1~c5, c6a·b·c, c7~c9, x1, x2, x3 셋, x4. 규칙 초안 2(정정 2 `d3a7320b`)의 7.5.1·12절 P9-D1-1~3·부록 B·F9-14에 적힌 값만 넣었다. 행마다 `basis`에 근거 행 번호를 적었다 |
| M4-1 `run_r2_compare.ps1` | 9차 6절 명령표를 7.5.2 "명령표 판독" 1~4대로 고친 순차 러너다. `-Through`·`-From`으로 나눠 돌린다. 단계마다 종료 코드를 보고, 그 단계까지 누적으로 status_check를 돌린다. 불일치면 멈춘다 |
| 9차 표 결함(새로 찾음) | 1행의 `$o = …`가 `$O`(C9′ 기준선 루트)를 덮어쓴다. PowerShell 변수 이름은 대소문자를 가리지 않는다. 표 그대로면 x1·x2·x3의 stored 경로가 `…\step_check_r3b_on_a756d5cc.json\r3a_off_15d3a4a4\…`가 된다. 그러면 not_judgeable(종료 2)로 멈춘다(조용히 지나가지는 않음). ps1_lint `case_variant_overwrite`로 재현했다(3절). 러너는 `$stepReport`를 쓴다 |
| 정적 점검 | `ps1_lint` 종료 0(오류·경고·참고 0), `placeholder_scan --pattern-set both` 종료 0, ruff check 통과, codespell 0건 |
| 시험 | `test_status_check.py` 24 passed. python-dev, E코어 0x0FFF0000, 직렬 |
| 건식 확인 | scratch 사본 루트에서만 14건 했다. 기대와 모두 같았다(3절). 실제 `$R`에는 돌리지 않았다 |

## 1. 만든 파일
```
6b163135330315187918ddaf46fc86982e44f51c81cc527e648051814928e728  C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\scripts\status_check.py
9464f5a794859074a368f788db15e48a1320abc17e57422eda904bc93dd97c5f  C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\scripts\expected_status_r2.json
4d502bc30e25ee5dfb57d12cb130cf2ea559d1b4b65e29a27b4ac777783b1ea8  C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\scripts\tests\test_status_check.py
fe79dd9a5cb119376547117ffe32aafcb8e96e0715f93c38f78dda95021d2942  C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1
```
(`Get-FileHash` 출력 줄 그대로)
- 기존 파일은 고치지 않았다. 그래서 백업도 없다.
- `d1_prerun\SHA256SUMS`에는 이 세 파일이 아직 없다(unlisted 3). 봉인 커밋 전에 메인이 다시 쓴다.

### 1.1 `status_check.py`
- 명령: `python status_check.py --expected <표> --reports-root <$R\cmp> [--through <행 이름>] --out <새 파일>`
- 표 꼴(`schema` `ed9_status_check/1`)
  - 행: `name`, `report`(`--reports-root` 기준 상대 경로, 절대 경로와 `..`는 거부), `basis`(필수), `cells`
  - `cells`는 점 경로(`status`, `counts.compared`, `groups.same_shape_off.d1_step_lines`)와 기대값의 쌍이다.
  - 행 이름과 보고 경로가 겹치면 표 오류(종료 2)다.
- 비교: JSON 정확 일치다(`1` ≠ `1.0` ≠ `true`). 칸이 없는 것(키 없음)과 값이 `null`인 것을 구별한다.
- 출력(`--out`, `open("x")`)
  - 표와 보고마다 sha256, 도구 자신의 sha, `--through`, 시작·끝 시각
  - 행마다 칸별 `match`(true / false / 없으면 null + `problem`)
  - `mismatched_cells`·`unresolved_cells`(칸 이름만)
- stdout 마지막 줄: `status`, 칸 수, 불일치·미해결 칸 이름, `out`. 보고 값은 들어가지 않는다.
- 보고가 없거나 칸이 없으면 기록을 쓰고 종료 2다. 불일치가 함께 있어도 2가 우선한다.
- 표 오류, 모르는 `--through`, 이미 있는 `--out`이면 아무것도 쓰지 않고 종료 2다.
- 보고 json의 키 이름은 코드로 확인했다.
  - `compare_identity.py` 338·343-349행: `status`, `counts.{compared, differing, differing_outside_allowed, allowed, allowed_unchanged, missing, extra, …}`
  - `compare_selection.py` 170·174-177행: `status`, `counts.{differing_paths, reference_jobs, new_jobs, jobs_only_reference, jobs_only_new}`, `run_commit_problem`
  - `scan_d1_step_rows.py` 62행과 `scan_d1_step._finished` 151-155행: `groups.<group>.{lines, error_lines, d1_step_lines}`
  - 시험 `test_real_table_cells_exist_in_the_producer_reports`가 표의 모든 칸이 실제 생산자 출력에 있는지 확인한다(합성 입력, 3절).

### 1.2 `expected_status_r2.json`(기대 표)
| 행 | `status` | 건수 칸 | 근거(초안 2 행) |
|---|---|---|---|
| scan_same_shape_off | (없음) | `groups.same_shape_off.lines` 7, `.error_lines` 0, `.d1_step_lines` 0 | P9-D1-2(485) "스캔 7줄·오류 0·D1_step 0", 부록 B(683), M4-1 |
| c1 | identical | compared 1356, differing 0 | 7.5.1-1(324), F9-14(113), P9-D1-1(484), 부록 B(682) |
| c2 | as_expected | compared 1356, differing 8, allowed 8, allowed_unchanged 0, differing_outside_allowed 0 | 324, 113, P9-D1-2(485) "(S 밖 0)", P9-D1-3(486), 683 |
| c3 | identical | compared 7, differing 0, **allowed 0** | 324, 7.5.2-1(357), 485 "허용 집합 빈 집합", 683 |
| c4 | identical | compared 100, differing 0 | 324, 484, 682 |
| c5 | identical | compared 100, differing 0, **allowed 0** | 324, 485 "c5 100/0(S 0)", 683 |
| c6a·c6b·c6c | identical | compared 7·34·20, **differing 0** | 324, 484, 682 |
| c7 | as_expected | compared 59, differing 9, allowed 9, allowed_unchanged 0 | 324, 113, 485, 486, 683 |
| c8 | identical | compared 59, **differing 0** | 324, 7.5.2-2(358), 부록 B c8·c9(684) "59/0" |
| c9 | identical | compared 5, **differing 0** | 324, 684 "5/0" |
| x1·x2 | identical | compared 1463, **differing 0** | 7.5.1-2·3(325·326), 부록 B(679) "1463/0" |
| x3_off_plain·on_plain·on_trace | identical | compared 59, **differing 0** | 7.5.1-4(327), 부록 B(680) "59/0 × 3" |
| x4 | identical | `counts.reference_jobs` 1363, `counts.new_jobs` 1363 | 7.5.1-5(328) "identical(입력 job 1363)", 7.5.2-3(359), 부록 B(681) |

- 굵게 적은 칸은 M4-2 표에 없었다. 규칙 문면에 있어서 더했다.
- **넣지 않은 칸**(규칙 문면에 그 칸의 수가 없다. 모두 코드상 `status`가 기대와 같으면 저절로 성립한다)
  - x1·x2 `counts.missing` 0·`counts.extra` 0(M4-2 표에는 있음): 규칙은 "identical(1463)"·"1463/0"만 적는다. 누락·여분이 있으면 compare_identity가 `not_judgeable`을 내므로(`_not_judgeable_reasons` 280-289·`_status` 296-297) `status` identical 칸이 잡는다.
  - x4 `jobs_only_reference`·`jobs_only_new` 0, `run_commit_problem` null(M4-2 표에는 있음): 규칙은 "identical(입력 job 1363)"과 "run_commit이 그 두 값이 아니면 differs"만 적는다. compare_selection은 job 집합이 다르거나 커밋 쌍이 다르면 differs다(160-163행).
  - c7 `differing_outside_allowed` 0: 규칙에는 c2에만 "(S 밖 0)"이 있다. c7은 as_expected면 0이다(`_status` 293-298).
  - step_check 보고(9차 표 기대 칸 "steps 5"): 11.1은 종료 0만 정한다. 그래서 종료 코드로만 거른다.
- 메인이나 규칙 작성자가 이 칸들도 기대 표에 넣기로 하면, 표에 한 줄씩 더하면 된다(코드 변경 없음).

### 1.3 `run_r2_compare.ps1`(러너, PowerShell 7.2+)
- 매개변수
  - `-Through <단계>`(필수)
  - `-From <단계>`(기본 `step_check`)
  - `-ResultRoot`(기본 `…\ed9_design\r3_runs_c9c_r2`; 건식 확인용 사본 루트만 다른 값을 준다)
  - 단계: `step_check, scan, c1, c2, c3, c4, c5, c6, c7, c8, c9, x1, x2, x3, R4, x4`
- 변수표: 9차 6절 값을 그대로 썼다(`$WTJ` = ed9-t9g, T9″ `b59f5b90`). 이름만 둘 바꿨다. `$o`는 `$stepReport`로(위 결함), `$root`는 `$doneRoot`로 바꿨다(`-ResultRoot`와 겹치지 않게).
- 거부(종료 2, 아무 단계도 돌지 않음)
  - 첫 Root `r3_runs_c9c`와 그 아래 폴더: 문자열로만 비교하고 그 폴더에 접근하지 않는다.
  - 결과 루트가 없을 때(`cmp\`를 새로 만들지 않음)
  - `-From`이 `-Through`보다 뒤일 때
  - 고른 단계의 출력(보고, `status_check_<단계>.json`, R4 출력, `r4_exit_code.txt`)이 하나라도 있을 때
  - 고른 단계의 R3 입력(`$R` 아래만, `Test-Path`)이 없을 때
  - `compare_identity.py` sha가 12.1 도구 칸 값이 아닐 때, `compare_selection.py` sha가 고정값이 아닐 때
  - R4를 고르면 `ed9-t9g` HEAD ≠ `b59f5b90…`이거나 `status --porcelain --ignored`가 0줄이 아닐 때(git 실패는 "트리 변경"과 구별해 적는다)
- 멈춤(종료 1)
  - 도구 종료 ≠ 0. c8도 `Invoke-Checked`다(판독 2).
  - 단계 뒤 status_check가 일치가 아닐 때(판독 1). c3·c5가 as_expected면 status 칸에서 잡힌다.
  - R4 종료 2·3(x4를 돌리지 않음). R4 종료 0·1이면 x4로 간다(판독 3).
  - x4 종료 ≠ 0
  - 이어 돌리기(`-From`) 전 확인: 앞 단계 출력이 다 있는지 보고, 앞 행 전부를 status_check로 새 파일(`status_check_pre_<From>_<시각>.json`)에 다시 대조한다. 그래서 R4·x4는 c·x 전부가 일치할 때만 돈다.
- R4 줄(판독 3 그대로): `if (Test-Path $R4Out) { throw }; Push-Location $WTJ; try { <R4 명령> } finally { Pop-Location }`, 다음에 종료 코드를 `cmp\r4_exit_code.txt`에 쓰고 `-notin 0,1`이면 throw한다.
  - x4는 이 기록이 0·1일 때만 돈다(`-From x4`로 따로 돌려도 같다).
  - R4 뒤 ed9-t9g `status --ignored` 줄 수를 콘솔에 기록한다(관문 아님).
- 출력
  - 콘솔: 단계 이름, 도구 종료 코드, status_check 마지막 줄만 나온다. Start-Transcript로 `$R\cmp\_console_<시각>.txt`에도 남는다.
  - 도구 자신의 출력: `$R\cmp\_logs_<시각>\<단계>.txt`(`*>>`, 콘솔에 나오지 않음)
  - 도구 sha 기록: `$R\cmp\_logs_<시각>\tools.sha256`(러너, step_check, compare_identity, compare_selection, scan 둘, status_check, 기대 표)
  - step_check 도구 sha: 9차 1행대로 `cmp\step_check_tool.sha256`
- 환경 변수는 `PYTHONIOENCODING=utf-8`·`PYTHONUNBUFFERED=1`만 더했다. stdout에만 걸린다(r2 러너와 같다).
- 코어 고정은 하지 않았다(9차 표에도 없음).

## 2. 정정 명령표(9차 6절 대체)
- 변수·helper는 9차 6절과 같다. 바뀐 점은 1.3에 있다.
- 실행 명령은 `pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1 -Through <단계> [-From <단계>]`이다.
- "…"는 `& $PyD -I -B $P\scripts\compare_identity.py`다. 모든 줄을 `Invoke-Checked <이름> <--out> { … }`로 감싼다(R4만 예외, 15행).
- "판정" 칸은 7.5.2 판독 1의 status_check 대조다. 기대값은 1.2 표에 있다. 단계마다 누적으로 돈다(`--through`). 결과는 `$R\cmp\status_check_<단계>.json`에 남는다.

| # | 단계 | 명령(9차 대비 바뀐 곳 굵게) | 종료 코드 처리 | 판정(status_check) |
|---|---|---|---|---|
| 1 | step_check | 도구 sha → `cmp\step_check_tool.sha256`(있으면 거부). 다음 `foreach ($doneRoot in 'r3a_off_a756d5cc','r3b_on_a756d5cc') { $stepReport = "$R\cmp\step_check_$doneRoot.json"; Invoke-Checked … { & $PyD -I -B $Tool "$R\$doneRoot\*.done" --form step_ed9 --expect-commit $C9c --out $stepReport --format json --no-clobber } }` (**`$o` → `$stepReport`**) | ≠ 0이면 멈춤 | 없음(11.1은 종료 0만) |
| 2 | scan | `scan_d1_step_rows.py --rows $Ass --group same_shape_off --out $R\cmp\scan_same_shape_off.json` | ≠ 0이면 멈춤(1 = Y9-3) | **lines 7·error_lines 0·d1_step_lines 0** |
| 3 | c1 | `… @(Stored-Args $S3) @(New-Args $A3) --expect-switch off --out c1.json` | ≠ 0이면 멈춤 | identical, 1356/0 |
| 4 | c2 | `… $S3 ↔ $B3 --allowed-from $P\scan_d1_step.json --allowed-group stage5_v0 --require-allowed-change --expect-switch on --require-prior c1.json` | 같음 | as_expected, 1356/8, 허용 8, 불변 0, 밖 0 |
| 5 | c3 | `… --stored $Ass --new $Bss --expect-switch on --allowed-from cmp\scan_same_shape_off.json --allowed-group same_shape_off --require-allowed-change` | 같음 | **identical**(as_expected면 멈춤), 7/0, 허용 0 |
| 6 | c4 | `… --stored …\v5\main.jsonl --new $Acv --only-setting V0 --expect-switch off --stored-tag-absent final_C4G2_LAS_K1` | 같음 | identical, 100/0 |
| 7 | c5 | `… $Acv ↔ $Bcv --expect-switch on --allowed-from $P\scan_d1_step.json --allowed-group census_v0_main --require-allowed-change --require-prior c4.json` | 같음 | **identical**, 100/0, 허용 0 |
| 8 | c6a·b·c | 저장 진단 세 파일 각각 `… --stored <파일> --new $Cdiag\off_plain.jsonl --subset-of-new --expect-switch off --stored-tag-absent final_C4G2_LAS_K1` | 같음 | identical × 3, 7·34·20/0 |
| 9 | c7 | `… off_plain ↔ on_plain --expect-switch on --allowed-from $P\r3c_expected_d1_step.json --allowed-group r3c_expected --require-allowed-change --stored-path-under $WT --new-path-under $WT --require-prior c6a/c6b/c6c.json` | 같음 | as_expected, 59/9, 허용 9, 불변 0 |
| 10 | c8 | `… on_plain ↔ on_trace --with-d1-reasons --stored-path-under $WT --new-path-under $WTD` (**Invoke-Checked, 예외 없음**) | ≠ 0이면 멈춤(판독 2) | identical, 59/0 |
| 11 | c9 | `… --stored on_plain @(New-Args ($B3 + $Bss)) --only-common --expect-compared 5 --with-d1-reasons` | ≠ 0이면 멈춤 | identical, 5/0 |
| 12 | x1 | `… C9′ R3a 다섯 파일 ↔ @(New-Args ($A3 + $Ass + $Acv)) --expect-switch same --with-d1-reasons` | 같음 | identical, 1463/0 |
| 13 | x2 | `… C9′ R3b 다섯 파일 ↔ @(New-Args ($B3 + $Bss + $Bcv))`, 같은 꼴 | 같음 | identical, 1463/0 |
| 14 | x3 ×3 | `off_plain`·`on_plain`·`on_trace` 각각 `… --stored $O\r3c_diag_15d3a4a4\<이름>.jsonl --new $Cdiag\<이름>.jsonl --expect-switch same --with-d1-reasons --out x3_<이름>.json` | 같음 | identical × 3, 59/0 |
| 15 | R4 | **`if (Test-Path $R4Out) { throw }; Push-Location $WTJ; try { & $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading …(9차 15행 인자 그대로)… --out $R\r4_b59f5b90\ho_k_selection.json } finally { Pop-Location }; if ($LASTEXITCODE -notin 0,1) { throw }`** + `cmp\r4_exit_code.txt` | 0·1이면 x4, 2·3이면 x4 없이 멈춤(판독 3) | 없음(판정은 x4) |
| 16 | x4 | `compare_selection.py --reference $O\r4_c79b009a\ho_k_selection.json --new $R4Out --expect-status frozen --expect-run-commit-change 15d3a4a4f0d3244c242e98856d2228160d090b2d $C9c --out x4.json` (`r4_exit_code.txt`가 0·1일 때만) | ≠ 0이면 멈춤 | identical, reference_jobs·new_jobs 1363 |

- 주 (b) 대체: 9차 6절 주 (b)의 c8·R4 두 예외는 **7.5.2 "명령표 판독" 2·3이 대신한다**. c8은 예외가 없고, R4 종료 1은 x4가 판정한다.
- 주 (c)·(d)는 그대로다(key_presence는 r2 러너가 이미 돌렸다. step_check는 `--no-clobber`).
- 폴더 이름 `_a1`: 9차 6절 머리 그대로다. 1행 step_check 출력의 `steps[].folder`로 확인한다. 재감사 4 R4-2는 r2 러너 인자로 이미 확인됐다고 적었다.

## 3. 검증
- 시험: python-dev `python.exe -B -m pytest -q -p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`, 셸 affinity 0x0FFF0000·BelowNormal, 직렬
  - 결과: **24 passed**(skip 0, xfail 0)
  - 생산자 꼴 시험 3건: 실제 `compare_identity.py`(identical, as_expected + 허용), `compare_selection.py`(`--expect-run-commit-change`), `scan_d1_step_rows.py`로 합성 보고를 만든다. 각 생산자는 하위 프로세스이고 CWD는 입력과 다른 폴더다. 그 보고로 status_check가 일치(15칸)·불일치를 내는지 본다. 실제 기대 표의 모든 칸 경로가 생산자 출력에 있는지도 본다.
  - 나머지: 값 비출력(불일치 때 실제 값 sentinel이 stdout·보고에 없음), 정확 일치(7.0·true·"7"·[7]은 불일치), 보고 없음·칸 없음 → 2 + 기록, `--through`, 모르는 `--through`·표 오류 8종·없는 루트·기존 `--out` → 2(쓰지 않음, 바이트 그대로), 실제 표 행 순서 = 러너 순서
  - 커버리지: in-process 측정은 `status_check.py` 40 %다. 시험 대부분이 도구를 하위 프로세스로 부르므로 과소 측정이다. 하위 프로세스 커버리지는 재지 않았다.
- 정적 점검
  - `ps1_lint.py run_r2_compare.ps1`: `{"status": "ok", … "error": 0, "warning": 0, "info": 0}` 종료 0
  - `placeholder_scan.py run_r2_compare.ps1 --pattern-set both`: `{"status": "ok", … "unfilled": 0, …}` 종료 0. 첫 판에는 주석의 `<R>`·`<time>` 같은 꼴 7건이 있어 종료 1이었다. 주석 문구를 고쳐 0이 됐다.
  - 9차 표 결함 재현: 9차 1행 루프와 x1 경로 한 줄을 scratch 발췌 파일에 두고 `ps1_lint`를 돌렸다 → `case_variant_overwrite` 오류 1, 종료 1("`$o =`: 1행의 `$O`와 대소문자만 다른 이름 … 덮어쓴 뒤 `$O`을 읽는 줄: 4")
  - `ruff check --no-cache`(프로젝트 설정): All checks passed. `ruff format --check`는 두 파일 모두 다시 맞추라고 나온다. 같은 폴더의 `compare_identity.py`·`compare_selection.py`도 같으므로, 폴더의 기존 줄바꿈 꼴을 따랐다.
  - codespell(새 파일 4개): 0건
  - `sha_cite_check`(이 보고 원문, `--root d1_prerun\scripts`): 종료 0, 인용 5건 모두 ok
- 건식 확인(scratch `python-ed9cmp\dry\` 사본 루트만, `-ResultRoot`)

| # | 상황 | 종료 | 콘솔 마지막 사유 |
|---|---|---|---|
| D1 | `-Through x9` | 1 | ValidateSet 매개변수 오류 |
| D2 | 없는 루트 | 2 | no result root(`cmp\` 안 만듦) |
| D3·D3b | 첫 Root, 그 아래 `cmp` | 2 | first root (문자열 비교만) |
| D4 | `-From x1 -Through c1` | 2 | -From comes after -Through |
| D5 | 빈 루트, step_check | 2 | R3 inputs missing(`*.done` 둘). 남은 파일은 `_console`과 빈 `_logs` 폴더뿐 |
| D6 | `step_check_tool.sha256`이 이미 있음 | 2 | outputs already there |
| D7 | 가짜 `.done`, `-Through scan` | 2 | R3 inputs missing(`$Ass`): 사전 점검이 단계보다 먼저다 |
| D7c | 가짜 `.done`, `-Through step_check` | 1 | 실제 step_check가 가짜 `.done`에 종료 1 → `[stop] step_check_r3a_off_a756d5cc: exit 1`. 두 번째 루트는 돌지 않았다. 도구 출력은 `_logs`에만 있다 |
| D8 | `-From c2`, 앞 출력(scan·c1) 없음 | 1 | resume: earlier outputs missing. c2는 돌지 않았다(`$S` 미접근) |
| D8b | `-From c2`, c1 보고 칸 하나가 틀림 | 1 | status_check `mismatched_cells ["c1:counts.compared"]`. c2는 돌지 않았다 |
| D9 | `-From x4`, 앞 17행 모두 일치, `r4_exit_code.txt` = 2 | 1 | pre status_check 58/58 일치 → `x4: R4 exit 2 (only 0 or 1 runs x4)`. compare_selection은 돌지 않았다 |
| D10 | `-From R4`, R4 출력이 이미 있음 | 2 | outputs already there(git·R4 미실행) |
| D11 | `-From scan -Through scan`, 합성 7줄·D1_step 0 | 0 | 실제 scan 도구 → status_check 3/3 일치 → `[done]` |
| D12 | 같은 꼴, D1_step 1줄 | 1 | scan 종료 0인데 status_check가 `d1_step_lines` 불일치로 멈춘다(M4-1 "스캔 기대 D1_step 0") |

- 건식 확인은 실제 저장 입력(`$S`·`$O`·`$G`·main.jsonl·`scan_d1_step.json`)을 읽는 단계까지 가지 않게 짰다. 실제 도구를 실행한 것은 status_check·step_check·scan_d1_step_rows뿐이고, 모두 scratch 합성 파일만 읽었다.
- D3의 첫 Root 경로는 문자열 비교에만 쓰였다. 이 경로는 건식 하네스 파일 안에만 두었다.
- 마지막 수정(status_check의 중첩 삼항 풀기) 뒤에 시험과 건식 하네스를 모두 다시 돌렸다. 위 결과가 그 판이다.

## 4. 동작·공개 API 변경
- 판정 코드·T9″·C9″: 없다.
- 기존 스크립트(compare_identity·compare_selection·scan): 바꾸지 않았다.
- 새 파일 4개(1절). 9차 6절 명령표의 대체본이다(2절). 9차 명령표 그대로라면 다음이 달랐다.
  - c3가 as_expected여도 통과했다.
  - c8 differs가 통과했다.
  - R4 throw 때 `Pop-Location`을 건너뛰었다.
  - 1행 `$o`가 `$O`를 덮어써서 x1·x2·x3가 종료 2로 멈췄다.

## 5. 확인 필요
1. **`compare_selection.py` sha 고정값**: 러너는 `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`를 단언한다. 규칙에는 앞 8자 `3bf7225d…`(7.5.2 판독 3)만 있고, 12.1 칸은 자리표시 `<S9R_COMPARE_SELECTION_SHA256>`다. 이 64자는 현재 파일 값이고 앞 8자는 규칙과 같다. 봉인 때 자리에 다른 값을 채우면 러너 `$PinnedSha`도 같이 바꿔야 한다(`compare_identity.py`의 64자는 12.1 도구 칸 값과 같다).
2. **기대 표에 넣지 않은 칸**(1.2 "넣지 않은 칸"): x1·x2 missing·extra, x4 jobs_only·run_commit_problem, c7 밖 0, step_check steps 5. 규칙 문면에 수가 없어서 뺐다. 넣을지는 규칙 작성자·메인이 정한다.
3. **status_check sha**: `status_check.py`·`expected_status_r2.json`은 7.5.2 판독 1의 "대조 결과 파일"을 만드는 도구다. 규칙에 sha 자리가 없다. 러너는 실행마다 `tools.sha256`과 보고 `inputs`에 sha를 남긴다. 봉인 문서에 인용할지는 규칙 작성자가 정한다.

## 위임 필요
- **verif-protocol-auditor**: 정정 명령표와 러너(M4-1), status_check와 기대 표(M4-2)를 실행 전에 감사한다. 특히 1.2의 넣은 칸·뺀 칸, `-From` 이어 돌리기 확인, R4 종료 기록을 본다.
- **python-expert(tools/verif)**: status_check를 verif 공용 도구로 옮길지는 그쪽 판단이다(재감사 4 "tools/verif 후보"). 이번 것은 `d1_prerun\scripts`의 판 전용이다. `step_check --no-clobber` help는 지금 판(`2335a8b9`) 491-492행에서 "the default since 2026-11-29, kept for compatibility; contradicts --overwrite"로 바뀌어 있다(읽기만 했다). 재감사 4 R4-4의 help 문구 건은 해소된 것으로 보인다.

## 메인 세션 권고
- 첫 실행(c·x까지): `pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1 -Through x3`
  - 도구는 모두 짧다. 다만 x1·x2는 1463줄 두 쪽을 읽는다. 예상 시간 측정값은 없다.
  - 종료 0이면 `$R\cmp\status_check_x3.json`의 `status`만 연다(판독 1).
- 다음(R4·x4, 한 번만): `… run_r2_compare.ps1 -From R4 -Through x4`
  - 앞 17행 재대조가 새 파일 `status_check_pre_R4_<시각>.json`로 먼저 돈다.
  - R4 실행 시간은 재지 않았다(9차·재감사에도 수치가 없음).
- 한 번에 돌려도 된다: `-Through x4`
- 콘솔 마지막 줄 `[done]` 또는 `[stop] <사유>`와 러너 종료 코드(0/1/2)만 보면 된다. `_logs_*` 안의 도구 출력에는 건수가 있다. 열면 연 범위를 공개 목록에 적는다.
- `d1_prerun\SHA256SUMS`는 이 파일들(scripts 3개)이 들어가게 봉인 커밋 전에 다시 쓴다.

## 공개(실제 행위)
- **Read**
  - `audit_c9c\report_4.md` 전체
  - `impl_report_9.md` 전체
  - 규칙 초안 2: 286-365(7.5~7.6), 429-504(11·12절), 659-700(부록 B와 부록 C 첫 줄). 머리 목록은 Grep(`^#+ `)으로 봤고, F9-14는 Grep으로 봤다.
  - 코드: `compare_identity.py`·`compare_selection.py`·`scan_d1_step_rows.py` 전체, `scan_d1_step.py` 1-122행과 Grep 줄, T9″ `jp3_ed8_judge.py` 2222-2266행, `runner_r3_c9c_r2.ps1` 전체, verif `ps1_lint.py` 1-80행, `step_check.py` 486-493행과 Grep 줄, `_findings.py`·`placeholder_scan.py` Grep 줄
- **Glob**: `d1_prerun\scripts`, `d1_prerun` 시험 파일, 러너 폴더 목록, 내 scripts 폴더의 `__pycache__` 확인(0개)
- **Grep**: 규칙 초안·9차·5차 보고(`*.md`), `05_tests`(`*.py`), d1_prerun `*.md`. 블라인드 폴더는 path로 쓰지 않았다.
- **블라인드**: `r3_runs_c9c\`·`r3_runs_c9c_r2\` 아래, j9_runs 결과, judge_smoke, `scan_d1_step.json`, 경로 2 자료는 열지 않았다(Read·Grep·Glob·Test-Path 모두 0회). 첫 Root 경로 문자열은 D3 건식에서 문자열 비교에만 쓰였다.
  - 러너 폴더 Glob 목록에 `logs_c9c_r2\*.done`·`*.log` 파일 이름이 나왔다(러너 로그이고 결과 루트가 아니다). 내용은 열지 않았다.
- **실행**
  - depcheck(STAMP)
  - `Get-FileHash` 두 번(도구 6개, 새 파일 4개)
  - `git -C ed9-t9g rev-parse HEAD`·`status --porcelain --ignored`(0줄)
  - pytest 2회(24 passed, 두 번째는 `--cov`)
  - ruff·codespell·ps1_lint·placeholder_scan·sha_cite_check
  - 건식 하네스 3개 두 번(두 번째는 status_check 마지막 수정 뒤 전부 다시)
  - stderr 재지정 탐침 1회(pwsh 7.6.9: `*>>`는 종료 코드를 보존하고, Stop 설정에서도 native stderr로 throw하지 않음)
- **쓰기**
  - 1절의 새 파일 4개
  - scratch `python-ed9cmp\`(보고 전에 폴더째 지움)
- 프로세스: 내가 띄운 pytest·pwsh·python만 썼고 모두 스스로 끝났다. 종료한 프로세스는 없다.
- 사용한 스킬: 없음
