# 판 9(436.9) 봉인 전 2 대조 러너 `run_r2_compare.ps1`·`status_check`·기대 표 실행 전 재감사 5 (verif-protocol-auditor, 2026-11-29)

## 감사 요약
- **본 결과**: 결과 값은 열지 않았다. 두 R3 Root 아래에는 이번에 접근하지 않았다. `d1_prerun\SHA256SUMS`는 `baseline_check`로 해시만 대조했다.
- **대상과 sha**(source_guard snapshot 값)
  - 러너 `C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\run_r2_compare.ps1` `fe79dd9a…`
  - `d1_prerun\scripts\status_check.py` `6b163135…`
  - `scripts\expected_status_r2.json` `9464f5a7…`(18행)
  - `scripts\tests\test_status_check.py` `4d502bc3…`
  - 구현 10차 `impl_report_10.md` `04adbc50…`
- **기준 문서**
  - 초안 2 정정 2 `521c0514…`
    - 7.5.1 절(지금 320~333행, 14줄)의 sha `442e6957`은 변하지 않았다.
    - 7.5.2 "명령표 판독"은 356행이다.
  - decision_log `8a811a33…`
- **판정: 차단 0 / 실행 전 수정 1 / 기록 5**
  - 러너는 7.5.1·7.5.2 판독 1~4·11.1과 같다.
    - c8은 `Invoke-Checked`다.
    - c3·c5의 identical은 status_check가 잡는다.
    - R4 종료 0·1이면 x4로 가고, 2·3이면 멈춘다.
    - `-From`으로 이어 돌리면 앞 행을 새 파일로 다시 대조한다.
  - 9차 표의 `$o`/`$O` 결함은 해소됐다.
  - 남은 것은 하나다(M5-1). step_check 단계가 종료 코드로만 걸러진다. 그래서 `-From`으로 그 단계를 건너뛸 수 있고, `.done` 개수는 단언되지 않는다.
  - M5-1을 고치면 **`-Through x3` → `-From R4 -Through x4` 계획대로 띄워도 된다.** M5-1을 두더라도 계획한 두 번 실행(`-Through x3`가 step_check부터 한 번에 돎)에서는 거짓 통과가 없다. 다만 `.done` 수 단언은 빠진다.

## 발견 사항 (심각도순)

### [실행 전 수정][E·I] M5-1. step_check 단계: `.done` 수 단언이 없고, 이어 돌리기 때 다시 확인되지 않는다
- **근거**
  - 러너 131-146행은 `"$R\$doneRoot\*.done"` 글롭으로 step_check를 부른다.
    - 계획된 `.done`은 루트마다 5개다. 7.5.1 조건 2·3의 "다섯 jsonl"에 대응한다.
    - 글롭에 4개만 걸려도 각 `.done`에 문제가 없으면 종료 0이다. `step_check.py`는 `--require-steps`가 있을 때만 `step_done_missing`을 낸다.
  - step_check는 기대 표에 행이 없다(`Row = $null`, 131행).
  - `Assert-Resume`(322-330행)은 앞 단계의 **출력 파일이 있는지**와 **표 행의 status_check**만 다시 본다.
  - step_check는 `--out` 보고를 쓴 뒤 종료 1로 끝날 수 있다(findings 있음). 둘째 루트에서 그렇게 실패하면 두 보고 파일이 모두 남는다. 그러면 `-From scan`이 사전 점검을 통과하고, step_check 실패를 다시 보지 않는다.
  - 구현 10차 1.2 "넣지 않은 칸"은 "11.1은 종료 0만 정한다"를 근거로 이 칸을 뺐다. 하지만 11.1(447행)은 "종료 코드가 0이 아니면 다음 단계를 띄우지 않고 멈춘다"고 하고, 4절은 "앞 단계 `.done`을 확인한 뒤 띄운다"고 한다. 이어 돌리기는 이 문면을 우회한다.
- **실패 시나리오**: step_check가 실패한 뒤 누군가 `-From scan`으로 이어 돌린다. 그러면 정체성 확인(commit·clean·exit)이 실패한 채 c·x·R4가 돈다. 또 `.done`이 하나 빠져도 step_check가 통과한다.
  - 다만 R4는 `ho_v0`·`ho_aa2`·`ho_aa3`·`same_shape`의 `.done` 네 개를 자기 `checked_step`으로 다시 본다. 그래서 빠질 수 있는 것은 주로 `census_v0`·`census_v0_off`·`same_shape_off`의 `.done`이다.
- **권장 조치**(python-expert, 러너와 표만 바꾸고 판정 코드는 건드리지 않음)
  - (a) step_check 호출에 `--require-steps`를 더한다.
    - r3a: `ho_v0,ho_aa2,ho_aa3,same_shape_off,census_v0_off`
    - r3b: `ho_v0,ho_aa2,ho_aa3,same_shape,census_v0`
    - 근거: r2 러너 `$Steps`의 `-Step` 이름
  - (b) 기대 표 맨 앞에 step_check 두 행을 더하고, step_check 단계의 `Row`를 둘째 행으로 둔다. 그러면 `Assert-Resume`이 이 행도 다시 대조한다.
    - 칸: `summary.steps` 5, `summary.steps_ok` 5, `summary.error` 0, `summary.warning` 0, `form` `step_ed9`
    - 근거: 7.5.1 조건 2·3 "다섯 jsonl", 11.1 447행, 4절 213행
  - (b)를 하면 `status_check`의 표 행 순서 시험(10차 3절 "실제 표 행 순서 = 러너 순서")도 같이 고친다.

### [기록][R] R5-1. 러너와 7.5.1·7.5.2 판독 1~4·11.1 대조
| 항목 | 규칙 | 러너 | 판단 |
|---|---|---|---|
| 판정 = `status`와 건수(판독 1) | 7.5.2 판독 1 | 단계마다 `Invoke-StatusCheck`(117-127, 367-369행). 누적 `--through`, 새 파일, 0이 아니면 throw | 같음 |
| c8 예외 없음(판독 2) | 7.5.2 판독 2, 부록 B c8 행(정정 2) | 201-205행 `Invoke-Checked c8`, 기대 표 c8 identical | 같음 |
| c3·c5 identical | 7.5.1 조건 1 | 기대 표 c3·c5 `status` identical, `counts.allowed` 0 | 같음 |
| R4 0·1 → x4, 2·3 → 멈춤(판독 3) | 7.5.2 판독 3 | 245-262행: `Test-Path` 거부, `try/finally Pop-Location`, `r4_exit_code.txt` 기록, `-notin 0,1`이면 throw. x4는 기록이 `0`·`1`일 때만 돈다(266-268행) | 같음 |
| R4 `--design-reading`, `ed9-t9g`, `r4_b59f5b90` | 7.5.2 대응표·판독 3 | 249행 `--design-reading`. `Assert-T9Worktree`(284-292행)로 HEAD = `b59f5b90…`, `status --ignored` 0줄 | 같음 |
| x4 명령·한 번만 | 7.5.1 조건 5, 7.5.2 | 270-273행. 40자 두 값. `Invoke-Checked`와 `compare_selection`의 기존 `--out` 거부 두 겹. 사전 점검이 x4 출력과 `status_check_x4.json`이 있으면 거부 | 같음 |
| `-From` 이어 돌리기 | (판독 1 취지) | 앞 출력이 다 있어야 하고, 앞 표 행 전부를 `status_check_pre_<From>_<시각>.json`으로 다시 대조 | 같음(step_check만 빠짐, M5-1) |
| step_check | 11.1 445-450행 | 도구 sha 파일(있으면 거부), `--form step_ed9 --no-clobber`, r3c 제외 | 같음(`--require-steps` 없음, M5-1) |
| 첫 Root 비사용 | 7.5.2 | 336-338행 문자열 비교로 거부 | 같음 |
| `$o`/`$O` | (9차 표 결함) | `$stepReport`·`$doneRoot`. `ps1_lint` 종료 0, `case_variant_overwrite` 0 | 해소 |
| 도구 sha | 12.1 도구 칸 | `compare_identity` `ad1324b5…`(12.1과 같음), `compare_selection` 64자 단언 | 같음(R5-2) |

- c1~c9·x1~x3의 플래그는 3차 9절 정의와 9차 표와 같다. 다른 것은 `$R` = r2뿐이다.
- 스크립트 블록 안의 변수(`$storedFile`·`$diagName`·`$O` 등)는 `Invoke-Checked`·`Invoke-ToLog`의 매개변수·지역 변수와 대소문자를 무시해도 겹치지 않는다(직접 대조).

### [기록][R] R5-2. 확인 필요 1(`compare_selection` 64자 단언)은 문제가 없다
- 러너의 `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`는 decision_log 836이 7.5.1 자리표시 `<S9R_COMPARE_SELECTION_SHA256>`의 치환 문자열로 고정한 값과 같다(재감사 2 처리 문장). 현재 파일도 이 값이다.
- 봉인 때 이 자리에는 이 값만 들어갈 수 있다. 그래서 러너와 규칙이 갈라질 일이 없다.
- `scan_d1_step_rows.py`(`eba74359…`, 16절 Y9-3 인용)와 `status_check.py`·기대 표는 러너가 단언하지 않는다. 대신 `tools.sha256`과 status_check 보고 `inputs`에 기록한다.
  - scan도 단언 목록에 넣기를 권한다(선택).
  - status_check와 기대 표는 14절에 sha 자리를 두기를 권한다(10차 확인 필요 3, 규칙 작성자).

### [기록][C] R5-3. 기대 표의 넣은 칸과 뺀 칸(10차 확인 필요 2)
- **넣은 칸**
  - 18행 모두의 값이 규칙에 등록된 값과 같다.
    - 7.5.1 조건 1~5
    - P9-D1-1~3: c1 1356/0, c2 1356·8·허용 8·불변 0·밖 0, c3 7/0·허용 0, c4 100/0, c5 100/0·허용 0, c6 7·34·20/0, c7 59·9·허용 9·불변 0
    - 부록 B: c8 59/0, c9 5/0, x1·x2 1463/0, x3 59/0 ×3, x4 1363
  - 굵게 더한 칸(c3·c5 `allowed` 0 등)도 문면 근거가 있다.
- **뺀 칸은 빼도 된다**(코드상 `status` 칸에 들어 있다)
  - x1·x2 `missing`·`extra`: `compare_identity._not_judgeable_reasons` 280-289행과 `_status` 296-297행에 따라, 0이 아니면 `not_judgeable`이 되어 status 칸이 잡는다.
  - x4 `jobs_only_*`·`run_commit_problem`: `compare_selection.compare` 160-163행에서 identical이 되려면 job 집합이 같고 `commit_problem is None`이어야 한다.
  - c7 `differing_outside_allowed`: `_status` 293-298행에서 밖이 있으면 differs다.
- **step_check `steps 5`만은 넣어야 한다**(M5-1). 이 칸은 다른 칸이 대신하지 못한다.
- `basis`의 행 번호는 `about`에 적힌 대로 `d3a7320b` 기준이다. 지금 초안 `521c0514`에서는 7.5.1이 4행 내려갔다(316 → 320).
  - `d3a7320b` 사본이 `history\`에 없다(지금 있는 것은 `9d41c70b`·`bf4fe729`).
  - 사본을 남기거나 basis를 `521c0514` 기준으로 고친다.

### [기록][E] R5-4. `status_check.py`는 값을 출력하지 않는다
- 칸 결과는 `match` true/false/null과 고정 문구 `problem`뿐이다(`check_row` 176-195행).
- stdout 마지막 줄에는 `status`·`counts`·칸 이름·`out`만 있다(257-260행).
- 보고에는 표·보고의 sha와 `basis`만 더해진다.
- 정확 일치는 `json.dumps(sort_keys=True)` 비교다.
- 판정 순서: 키 없음(MISSING)·보고 없음 → `input_error`(종료 2)가 불일치(1)보다 앞선다.
- `cells` 빈 행은 표 오류다. 그래서 빈 집합 통과가 없다(`gate_scan` 종료 0, info 1).
- 러너는 status_check 마지막 줄만 콘솔에 낸다. 도구들 자신의 출력(건수 포함)은 `cmp\_logs_<시각>\`에만 간다(103행 `*>>`).
- 메인이 그 로그를 열면 공개 목록에 넣는다.

### [기록][R] R5-5. 정정 2 사이의 변경(`d3a7320b` → `521c0514`)은 판독에 영향이 없다
- `git diff --no-index`(정정 1 사본 `bf4fe729` ↔ 현재)에서 재감사 4 뒤에 더해진 것
  - 개정표 "초안 2 정정 2" 행
  - 4절·8절 12b 순서를 풀어 씀(b4 템플릿 없음 기록)
  - 8절 보고 표지 문장 정정(`jp3_ed8_judge` 보고에는 `rule_set` 키가 없음)
  - P9-4·부록 B 시험 수(109·2208/2175/33)
  - 부록 B c8 행: "봉인 전 2: c8·c9는 7.5.1 조건 1이라 다르면 봉인하지 않고 멈춤"
  - 부록 C(`impl_report_9` 6절, `phase9_checks`, `ed9-t9g`, `b59f5b90`, `ed9-impl-r9`)
  - O9-37(정정 2 작성 중 Grep `path` 위반 1회)과 13.1 공개, 13.2 25
- 7.5.2 판독 1~4 문면은 재감사 4가 본 판과 같다. 부록 B c8 행은 재감사 4 R4-1의 판단(c8 예외 아님)을 본문에 반영했다.
- 기대 표 basis의 행 번호 어긋남(R5-3) 말고는 러너·기대 표에 영향이 없다.

## 확인 필요
- 없음. 10차 확인 필요 1은 R5-2, 2는 R5-3·M5-1, 3은 R5-2 권고로 답했다.

## 위임 필요
- **python-expert**
  - M5-1 (a)(b): 러너 step_check에 `--require-steps`, 기대 표 step_check 두 행과 `Row` 지정, 시험 갱신
  - (선택) `scan_d1_step_rows.py`를 `$PinnedSha`에 추가
  - (선택) 기대 표 basis를 `521c0514` 기준으로 고침
- **control-expert(규칙 작성자)**: 14절에 `status_check.py`·`expected_status_r2.json` sha 자리(R5-2)

## 메인 세션 권고
- M5-1을 반영한 러너로 `pwsh -NoProfile -File …\run_r2_compare.ps1 -Through x3`을 돌린다. 다음에 `-From R4 -Through x4`를 한 번 돌린다.
- M5-1 없이 띄운다면 `-Through x3`를 반드시 step_check부터 한 번에 돌린다(`-From`을 쓰지 않는다). 그리고 판정서에 "`.done` 수 단언 없음"을 공개한다.
- 단계마다 콘솔 `[done]`/`[stop]`과 `status_check_<단계>.json`의 `status`만 연다.

## 검사하지 못한 것
- 러너·시험 실행(금지). 10차의 건식 14건과 시험 24건은 보고만 읽었다.
- `step_check --format json` 보고의 실제 키(`summary.steps` 등)는 `step_check.py` 소스(406-426행, 재감사 4 판)로만 확인했다. 감사 중 판 `2335a8b9`에서 바뀌었는지는 보지 않았다.

## 실행한 검증
- 인터프리터: python-dev `python.exe -I -B`(`MKL_THREADING_LAYER=TBB`). 프로젝트 모듈 import 없음, 시험·러너 실행 없음.
- `source_guard snapshot`/`verify`: 입력 12개
- 정적 점검
  - `ps1_lint`(러너): 종료 0
  - `placeholder_scan --pattern-set both`(러너·기대 표): 종료 0
  - `gate_scan`(status_check): 종료 0, info 1
  - `baseline_check sums d1_prerun`: 133항목, mismatch·missing·unlisted 0, `cited_untracked` 51
- 7.5.1 절 sha와 판독 행 위치는 `python -c` 한 줄로 쟀다.
- `git diff --no-index`(초안 정정 1 사본 ↔ 현재)
- 코드 읽기: 러너 전문, `status_check.py` 전문, 기대 표 전문, `impl_report_10.md` 전문, `compare_identity.py`·`compare_selection.py`(재감사 4에서 읽은 줄)
- 만든 뒤 지운 파일: scratch `verif-ed9cmp\guard.json`(폴더째 지움)
- 메모리: `audit_pitfalls.md` 2026-11-29 항목에 (f)를 덧붙였다(Edit). 내용은 이어 돌리기가 상태 표 행만 다시 보아 종료 코드로만 걸러지는 단계를 건너뛸 수 있다는 점과, 글롭 step check의 `.done` 수다.
- 원본 불변: 확인 — 원본 쓰기 0회, 원본 디렉터리 쓰기 0건 (sha jp3_remedy_spec_v9_rules_draft2.md 521c0514…, decision_log.md 8a811a33…, impl_report_10.md 04adbc50…, SHA256SUMS 55fd54b7…, status_check.py 6b163135…, expected_status_r2.json 9464f5a7…, test_status_check.py 4d502bc3…, compare_identity.py ad1324b5…, compare_selection.py 3bf7225d…, scan_d1_step_rows.py eba74359…, scan_d1_step.py 7c3a636f…, run_r2_compare.ps1 fe79dd9a…, 디렉터리 목록 동일, ~$ 임시 파일 없음)
- 사용한 스킬: 없음
