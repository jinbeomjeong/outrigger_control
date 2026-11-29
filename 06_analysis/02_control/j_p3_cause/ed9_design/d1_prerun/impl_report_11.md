# 판 9 구현 11차 보고: 재감사 5 M5-1 반영 (2026-11-29)

판정이 아니다. 경로 1 쪽 구현이다. 결과 폴더(`r3_runs_c9c\`·`r3_runs_c9c_r2\`)는 열지 않았다. 10차 보고(`impl_report_10.md`)의 러너·기대 표·시험에 M5-1 (a)(b)와 선택 두 가지를 더했다.

## 0. 요약
| 항목 | 결과 |
|---|---|
| (a) `--require-steps` | 러너가 step_check에 루트마다 `--require-steps`를 준다. r3a는 `ho_v0,ho_aa2,ho_aa3,same_shape_off,census_v0_off`, r3b는 `ho_v0,ho_aa2,ho_aa3,same_shape,census_v0`이다. 이름은 `runner_r3_c9c_r2.ps1` `$Steps`의 `-Step` 인자와 같다. 옵션 이름과 꼴(쉼표 구분 한 인자)은 현재 `step_check.py --help`(sha `2335a8b9…`)로 확인했다 |
| (b) 기대 표 step_check 두 행 | 표 맨 앞에 두 행을 더했다: `step_check_r3a_off_a756d5cc`, `step_check_r3b_on_a756d5cc`. 칸은 `summary.steps` 5, `summary.steps_ok` 5, `summary.error` 0, `summary.warning` 0, `form` `step_ed9`이다. step_check 단계의 `Row`는 둘째 행이다. 그래서 단계 뒤 status_check가 두 보고를 대조하고, `-From`으로 이어 돌릴 때도 두 행을 다시 대조한다 |
| 키 확인 | 현재 step_check 코드 `run_step_check` 435-455행이다. `summary`는 `steps`·`steps_ok`·`form`과 `count_by_severity`의 `error`·`warning`·`info`, `categories`를 담는다. 최상위에도 `form`·`required_steps`가 있다. 빠진 `.done`은 `_required_findings` 346-359행에서 ERROR `step_done_missing`이 된다 |
| (선택) scan sha 단언 | `$PinnedSha`에 `scan_d1_step_rows.py` `eba743597198cac5aa20a5701002430f10a8a4a96cf9bb3e2419ba19cd9cc47e`(16절 Y9-3)를 더했다 |
| (선택) basis 행 번호 | 현재 초안 `521c0514`(Get-FileHash `521c05148f67cb8784a143c99491b5bd9b9809fe0b179746f7a8d8561ccf53ac`)로 모든 인용 행을 다시 대조했다. 기존 18행의 행 번호(113, 324-328, 357-359, 484-486, 679-684)는 이미 `521c0514`의 행과 같았다. 10차 작성 때 이미 정정 2 뒤 판을 읽었다. `about`의 "d3a7320b 기준"만 틀렸으므로 "521c0514 기준"으로 고쳤다. 새 두 행의 근거: 7.5.1 조건 2·3(325·326), 11.1(447), 4절 단계 선후(218) |
| 시험 | 25 passed(10차 24 + 새 1). 행 순서 시험을 20행 순서로 고쳤다. 생산자 꼴 시험에 실제 `tools\verif\step_check.py` 보고를 더했다 |
| 정적 점검 | `ps1_lint` 종료 0(오류·경고·참고 0), `placeholder_scan --pattern-set both` 종료 0, ruff check 통과, codespell 0건 |
| 건식 확인 | scratch 사본 루트에서만 16건 했다. 기대와 모두 같았다(3절). 실제 `$R`에는 돌리지 않았다 |

## 1. 파일
```
6b163135330315187918ddaf46fc86982e44f51c81cc527e648051814928e728  C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\scripts\status_check.py
84018b0bd7acddb651094e62a4e451a2680521d94ddf3b2617b24b905dd9aaac  C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\scripts\expected_status_r2.json
b57f8e30892e4c736713394bde12cbd290eac39c8b0a014f8b91472dc0d3ecba  C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause\ed9_design\d1_prerun\scripts\tests\test_status_check.py
865edfa1754d36bd2766862e699f833aa87b69316d71e3c042b4f81d7d78be6f  C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1
```
(`Get-FileHash` 출력 줄 그대로. `status_check.py`는 바꾸지 않았다. 10차와 같은 sha다)
- 수정 전 백업은 `backup_copy.py copy`로 남겼다(저장소 상대 경로와 `MANIFEST.sha256`).
  - 기대 표와 시험: `C:\workspace\outrigger_control\backups\2026-11-29_ed9_impl11_pre_m5\`, manifest sha `86c998b9968d2225caafcfc973446357353c951e9cb1680a333ab9d9417ed6dd`
  - 러너: `C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\backups\2026-11-29_ed9_impl11_pre_m5\`, manifest sha `42861ceb242224fc71a604404e0f677cfb99f9b53adb346f0fea750594ce9923`
  - 두 manifest sha는 `backup_copy` 출력 줄의 값이다. 보고 직전 `Get-FileHash`로 두 MANIFEST를 다시 재서 같음을 확인했다.
- `d1_prerun\SHA256SUMS`에는 scripts 새 파일 3개가 아직 없다(10차와 같다). 봉인 커밋 전에 메인이 다시 쓴다.

### 1.1 러너 변경(`run_r2_compare.ps1`)
- `$RequiredSteps`(순서 있는 표): 루트 → 쉼표로 이은 `-Step` 이름
  - step_check 단계는 이 표의 키 순서(r3a, r3b)로 돈다.
  - 명령은 `& $PyD -I -B $Tool "$R\$doneRoot\*.done" --form step_ed9 --expect-commit $C9c --require-steps $stepNames --out $stepReport --format json --no-clobber`다.
- step_check 단계 `Row` = `step_check_r3b_on_a756d5cc`
  - 단계 뒤 `status_check --through step_check_r3b_on_a756d5cc`가 두 행을 대조한다.
  - `-From scan` 이상으로 이어 돌리면, `Assert-Resume`이 앞 출력 확인 뒤 이 두 행을 포함한 앞 행 전부를 새 `status_check_pre_<From>_<시각>.json`에 다시 대조한다.
  - 그래서 M5-1 시나리오(둘째 루트에서 step_check가 findings로 종료 1, 두 보고는 남음, 이어서 `-From scan`)는 `summary.error`·`steps_ok` 불일치로 멈춘다(건식 D13).
- `$PinnedSha`에 `scan_d1_step_rows.py`를 더했다. 주석에 근거를 적었다: `compare_selection` 64자는 decision_log 836의 고정값(재감사 5 R5-2), scan은 16절 Y9-3.
- 머리 설명(`.DESCRIPTION`)에 11차 변경 한 단락을 더했다. 그 밖의 단계·종료 코드 처리는 10차와 같다.

### 1.2 기대 표 변경(`expected_status_r2.json`, 18행 → 20행)
| 행 | 칸 | 근거(초안 2 `521c0514` 행) |
|---|---|---|
| step_check_r3a_off_a756d5cc | `summary.steps` 5, `summary.steps_ok` 5, `summary.error` 0, `summary.warning` 0, `form` `step_ed9` | 7.5.1 조건 2(325) "C9″ R3a 다섯 jsonl", 11.1(447) 종료 0 아니면 멈춤, 4절(218) 앞 단계 `.done`을 step_check로 확인, 재감사 5 M5-1 |
| step_check_r3b_on_a756d5cc | 같음 | 7.5.1 조건 3(326) C9″ R3b(조건 2와 같은 꼴), 447, 218, M5-1 |

- 재감사 5는 4절 근거를 "213행"으로 적었다. 현재 `521c0514`에서 4절 단계 선후 문장("각 단계는 앞 단계 `.done`을 `step_check --form step_ed9`(11.1)로 확인한 뒤에 띄운다")은 218행이다. 표에는 218을 적었다.
- `summary.steps` 5는 글롭에 걸린 `.done` 수다. 루트에 계획 밖 `.done`이 더 있어도 불일치로 멈춘다. 빠진 단계는 `--require-steps`가 `summary.error`로 올린다. `required_steps` 목록 자체는 칸으로 넣지 않았다. 러너 인자이고, 규칙 문면의 값이 아니다.
- 기존 18행의 값과 행 번호는 바꾸지 않았다.

### 1.3 시험 변경(`test_status_check.py`)
- `RUNNER_ROW_ORDER` 맨 앞에 step_check 두 행을 더했다(20행).
- 생산자 꼴 fixture에 실제 `tools\verif\step_check.py` 실행을 더했다(읽고 실행만 하고, 도구는 고치지 않음).
  - 합성 `ho_v0.done`(`{}`) 하나에 `--require-steps ho_v0,ho_aa2`를 준다.
  - CWD는 입력과 다른 폴더이고, 기대 종료 코드는 1(findings)이다.
- 새 시험 `test_step_check_report_with_a_missing_step_mismatches`
  - 보고 `summary.categories.step_done_missing` = 1
  - 실제 기대 표 첫 행의 칸을 그 보고에 대 보면 종료 1이고, 미해결 칸 0이다.
  - `summary.steps`·`summary.error`는 불일치, `form`은 일치다.
- `test_real_table_cells_exist_in_the_producer_reports`: step_check 행의 칸 경로도 실제 step_check 보고에서 확인한다.

## 2. 정정 명령표(10차 2절 대비 바뀐 행만)
| # | 단계 | 명령 | 종료 코드 처리 | 판정(status_check) |
|---|---|---|---|---|
| 1 | step_check | 도구 sha → `cmp\step_check_tool.sha256`(있으면 거부). 다음 r3a·r3b 각각 `& $PyD -I -B $Tool "$R\<루트>\*.done" --form step_ed9 --expect-commit $C9c` **`--require-steps <그 루트의 다섯 이름>`** `--out $R\cmp\step_check_<루트>.json --format json --no-clobber` | ≠ 0이면 멈춤 | **두 행: steps 5, steps_ok 5, error 0, warning 0, form step_ed9**(이어 돌리기 때도 다시 대조) |

- 2~16행은 10차 2절과 같다.
- 사전 점검 sha 단언은 이제 셋이다: compare_identity, compare_selection, scan_d1_step_rows.

## 3. 검증
- 시험: python-dev `python.exe -B -m pytest -q -p no:cacheprovider -rs`, `PYTHONDONTWRITEBYTECODE=1`, 셸 affinity 0x0FFF0000·BelowNormal, 직렬
  - 결과: **25 passed**(skip 0, xfail 0)
  - 실행 뒤 scripts 폴더 `__pycache__` 0개(Glob)
- 정적 점검
  - `ps1_lint.py run_r2_compare.ps1`: `{"status": "ok", … "error": 0, "warning": 0, "info": 0, "categories": {}}` 종료 0
  - `placeholder_scan.py run_r2_compare.ps1 --pattern-set both`: `{"status": "ok", … "unfilled": 0, …}` 종료 0
  - ruff check(`test_status_check.py`): All checks passed
  - codespell(바꾼 3개): 0건
  - `sha_cite_check`(이 보고 원문, `--root d1_prerun\scripts`): **종료 1, 경고 2, ok 5.** 경고 둘은 1절의 백업 MANIFEST sha 두 개다. 하나는 `file_not_found`(`--root` 밖), 하나는 `unpaired`다. 그 두 값은 `Get-FileHash`로 직접 다시 재서 같음을 확인했다. 나머지 인용 5건은 ok다.
- 건식 확인(scratch `python-ed9cmp2\dry\` 사본 루트만, `-ResultRoot`). 10차 14건을 새 판으로 다시 돌렸고, M5-1용 D7c 확인과 D13을 더했다.

| # | 상황 | 종료 | 결과 |
|---|---|---|---|
| D1 | `-Through x9` | 1 | 매개변수 오류 |
| D2 | 없는 루트 | 2 | no result root |
| D3·D3b | 첫 Root, 그 아래 | 2 | first root(문자열 비교만) |
| D4 | `-From x1 -Through c1` | 2 | -From after -Through |
| D5 | 빈 루트 | 2 | R3 inputs missing(`*.done`) |
| D6 | `step_check_tool.sha256`이 이미 있음 | 2 | outputs already there |
| D7c | 가짜 `ho_v0.done` 하나씩, `-Through step_check` | 1 | 실제 step_check가 r3a에서 종료 1 → 멈춤. 그 보고의 `required_steps` = `ho_v0,ho_aa2,ho_aa3,same_shape_off,census_v0_off`, `step_done_missing` = 4. `--require-steps`가 도구에 그대로 갔다 |
| D8 | `-From c2`, 앞 출력 없음 | 1 | resume: earlier outputs missing |
| D8b | `-From c2`, c1 칸 하나가 틀림 | 1 | pre status_check 4행 16칸 중 `c1:counts.compared`만 불일치(step_check 두 행 포함) |
| D9 | `-From x4`, 앞 19행 일치, R4 기록 2 | 1 | pre 19행 68칸 일치 → `x4: R4 exit 2` |
| D10 | `-From R4`, R4 출력이 이미 있음 | 2 | outputs already there |
| D11 | `-From scan`, 맞는 step_check 두 보고, 합성 7줄·D1_step 0 | 0 | pre(2행 10칸) 일치 → scan → 3행 13칸 일치 → `[done]` |
| D12 | 같음, D1_step 1줄 | 1 | scan 뒤 `d1_step_lines` 불일치로 멈춤 |
| D13 | `-From scan`, r3b step_check 보고 `summary.error`가 기대와 다름 | 1 | pre status_check `step_check_r3b_on_a756d5cc:summary.error` 불일치로 멈춤. scan은 돌지 않았다(`scan_same_shape_off.json` 없음). M5-1 시나리오를 막는다 |

- 실제 도구를 실행한 것은 status_check·step_check·scan_d1_step_rows뿐이다. 모두 scratch 합성 파일만 읽었다. 저장 입력을 읽는 단계(c1 이후 비교, R4, x4의 compare_selection)에는 닿지 않았다.

## 4. 동작·공개 API 변경
- 판정 코드·T9″·C9″·기존 비교 스크립트·`status_check.py`: 없다.
- 러너: step_check에 `--require-steps`를 준다. step_check 단계가 status_check 관문을 가진다. 이어 돌리기 확인이 step_check 두 행을 포함한다. 사전 점검 sha 단언에 scan이 더해졌다.
  - 결과: `.done`이 하나라도 빠지거나 계획 밖 `.done`이 있으면 멈춘다. 10차 판은 이 경우 통과했다.
- 기대 표: 20행이 됐다(`about` 문구 포함).

## 5. 확인 필요
- 없음.
- 재감사 5 R5-2의 규칙 작성자 몫(14절에 `status_check.py`·`expected_status_r2.json` sha 자리)은 control-expert 위임으로 남는다.

## 위임 필요
- **verif-protocol-auditor**: 11차 변경(러너 step_check 줄, 기대 표 두 행, `$PinnedSha` scan)을 실행 전에 확인한다.
- **control-expert(규칙 작성자)**: 14절에 status_check·기대 표 sha 자리(재감사 5 R5-2). 값은 1절 출력 줄이다. 다만 봉인 전에 다시 바뀌면 그 판의 값을 쓴다.

## 메인 세션 권고
- 재감사 5 메인 세션 권고대로 한다.
  - `pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1 -Through x3`
  - 다음에 `… -From R4 -Through x4`를 한 번 돌린다.
- 실행 직전에 `step_check.py` sha가 바뀌었으면(다른 python-expert가 고치는 중일 수 있음) 다음을 확인한다.
  - `--help`에 `--require-steps`가 있는지
  - 보고에 `summary.steps`·`steps_ok`·`error`·`warning`과 최상위 `form`이 남는지
  - 러너는 실행 때 그 sha를 `cmp\step_check_tool.sha256`과 `_logs_*\tools.sha256`에 남긴다.

## 공개(실제 행위)
- **Read**
  - `audit_c9c\report_5.md`: Grep(M5-1)과 20-124행
  - verif `step_check.py`: `--help` 실행, Grep 줄, 330-464행
  - 러너 `run_r2_compare.ps1` 1-150행
  - `step_ed9.ps1`: Grep(`.done`) 줄
- **Grep**: 규칙 초안 2(`521c0514`) 인용 행 대조. 파일 하나를 직접 지정했다.
- **Glob**: scripts 폴더 `__pycache__` 확인(0개)
- **블라인드**: `r3_runs_c9c\`·`r3_runs_c9c_r2\` 아래, j9_runs 결과, judge_smoke, `scan_d1_step.json`, 경로 2 자료는 열지 않았다(Read·Grep·Glob·Test-Path 0회). 첫 Root 경로 문자열은 D3 건식에서 문자열 비교에만 쓰였다.
- **실행**
  - `step_check --help`
  - `Get-FileHash` 세 번(step_check와 초안, 바꾼 파일, 백업 MANIFEST 두 개)
  - `backup_copy copy` 두 번
  - pytest 1회(25 passed)
  - ruff·codespell·ps1_lint·placeholder_scan·sha_cite_check(2회, 같은 원문)
  - 건식 하네스 1개(16건)
- **쓰기**
  - 기대 표·시험·러너 수정
  - 백업 폴더 둘(1절)
  - scratch `python-ed9cmp2\`(보고 전에 폴더째 지움)
- 프로세스: 내가 띄운 pytest·pwsh·python만 썼고 모두 스스로 끝났다. 종료한 프로세스는 없다.
- 사용한 스킬: 없음
