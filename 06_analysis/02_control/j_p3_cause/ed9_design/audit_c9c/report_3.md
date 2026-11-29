# 판 9(436.9) 새 T9″ `f99d65a6`·T9‴ 흉내·명령표 8차·R3 재시도 판 실행 전 재감사 3 (verif-protocol-auditor, 2026-11-29)

## 감사 요약
- **본 결과**: 판정 대상 결과 값은 열지 않았다. 다음만 했다.
  - 두 R3 Root(`r3_runs_c9c\`, `r3_runs_c9c_r2\`) 아래는 `Test-Path`만 했다.
    - 첫 Root: `r3a_off_a756d5cc` 있음, `r3b_on_a756d5cc`·`r3c_diag_a756d5cc`·`r4_f99d65a6` 없음
    - r2 Root: `r4_f99d65a6`·`cmp\x4.json` 없음
  - 러너 로그 폴더 `logs_c9c_r2\`는 파일 이름·크기·시각만 봤다.
  - `phase8_checks\record_*.json`·`t9ppp_runs.json`은 시험 건수 기록이라 전문을 읽었다(판정 결과 값이 아니다).
- **대상**
  - 새 T9″ `f99d65a64630fbbacf23c84cd31486dac618a676`(`ed9-t9f`, 잠김)
  - 구현 8차 `impl_report_8.md` `f8bd36cf…`
  - T9‴ 흉내 근거 `d1_prerun\phase8_checks\`(SUMS `113aef8a…`)
  - 8차 6절 명령표
  - R3 재시도 러너 `runner_r3_c9c_r2.ps1` `b74b3ce4…`, 그리고 그것이 7.5.1 봉인 문면에 주는 영향
- **기준 문서**
  - 초안 2 `9d41c70b…`(바뀌지 않음, 7.5.1 절 sha `442e6957`)
  - decision_log `63b575f9…`(836행에 재감사 2 처리와 R3 재시도 문장)
- **판정: 차단 1 / 실행 전 수정 2 / 기록 6**
  - B2-1(재감사 2의 차단)은 **해소됐다.**
  - 새 차단 B3-1이 있다. R3 재시도로 출력 루트가 바뀌었는데, 8차 명령표와 7.5.1 문면은 아직 **중단된 첫 Root**를 가리킨다.
  - **R4·x4와 r2 뒤 대조(c1~c9·x1~x3·step_check)는 B3-1을 고친 뒤에 띄운다.** 고치는 일은 문서·명령 변수 수준이라 금방 끝난다.
  - 8차 확인 필요 2(12a·12b 봉인 판독 끝까지 시험 없음)는 차단이 아니라 **실행 전 수정**이다. 다만 시험을 더하면 T9″가 다시 바뀌므로, **R4 전에 처리 방식을 정해야 한다.**
  - 8차 확인 필요 4(`step_check --out` 덮어쓰기)는 **기록**이다. 6절 거부 조건으로 막혀 있다.
  - 돌고 있는 r2 러너(PID 61752, 0/23, `r3a_ho_v0` 실행 중)에는 영향이 없다.

## 발견 사항 (심각도순)

### [차단][T·R] B3-1. 7.5.1(고정 절)과 8차 6절 명령표가 중단된 첫 Root `r3_runs_c9c\`를 가리킨다
- **근거**
  - 7.5.1이 첫 시도를 가리키는 곳
    - 314행: "출력 루트 `ed9_design/r3_runs_c9c/` … 러너 `runner_r3_c9c.ps1`(`c23d2342…`, 23단계, `steps_r3_c9c.json` `79d7a6c9…`)"
    - 324행: "기준선은 C9″ R3b(`r3_runs_c9c/r3b_on_a756d5cc/`)와 C9″ R4(위 폴더)"
  - 초안 2의 7.5.1 밖에도 첫 Root가 남아 있다.
    - 머리말 표 54행
    - 8절 344행(충돌 스캔 범위)
    - 12.1 453행(5단계 기준선)
    - 14절 540행(`r3_runs_c9c/` SUMS)
    - 부록 C 637행
  - 실제 재시도 판
    - `runner_r3_c9c_r2.ps1` `b74b3ce4…`
    - `git diff --no-index`로 대조했다. 다른 점은 `-Root`·`key_presence`·`r3c --out-jsonl/--trace-dir`의 `r3_runs_c9c\` → `r3_runs_c9c_r2\`(23단계 모두), `$LogDir`(`logs_c9c` → `logs_c9c_r2`), `$ReserveOwner`(`…-r3` → `…-r3r2`)뿐이다(25줄).
    - `steps_r3_c9c.json` `79d7a6c9`는 첫 Root 경로를 담은 그대로다. 재시도 판에 맞는 steps json은 없다.
  - decision_log 836행의 두 문장이 서로 맞지 않는다.
    - 앞: "7.5.1의 허용 변경은 두 자리표시 … 바꾸는 것뿐이고, 봉인 감사는 이 둘을 역치환해 절 sha 442e6957…을 재현한다"
    - 뒤: "7.5.1의 출력 루트·러너 sha 인용은 이 재시도 판으로 읽는다(봉인 문면에 반영)"
    - 7.5.1 본문의 루트·러너를 고쳐 "반영"하면, 앞 문장의 역치환 검증이 깨진다.
  - 8차 6절 명령표는 r2를 언급하지 않는다.
    - R4 `--v0-rows $R\r3b_on_a756d5cc\…`, x4 `--new $R\r4_f99d65a6\…`, step_check `"$R\$root\*.done"`이 모두 구현 4차 변수표의 `$R` = `$J\ed9_design\r3_runs_c9c`(4차 188행)를 그대로 쓴다.
    - "바꾸지 않는 것: … 러너 `runner_r3_c9c.ps1`·`steps_r3_c9c.json`"(97행)도 낡았다. 보고 mtime은 04:01:50이고, r2 시작은 03:40이다.
  - 첫 Root에는 `r3a_off_a756d5cc`가 남아 있다. 첫 단계 `ho_v0`가 03:10에 끝났기 때문이다(decision_log 836).
  - `.claude\blind_paths.json`에 두 Root가 모두 없다(Grep 0건). 훅이 기계적으로 막지 않는다.
- **실패 시나리오**
  - 명령표 그대로 r2가 끝난 뒤 대조를 돌리면 다음이 생긴다. 모두 결과를 본 뒤의 시도 기록이 된다.
    - x1·c1~c9가 첫 Root의 `r3a_off`(완료 1단계와 aa2 일부)를 읽는다.
    - R4는 첫 Root에 없는 `r3b_on`을 읽어 판정 불가 보고를 첫 Root에 쓴다.
    - x4 `--out`이 다른 루트에 생긴다.
  - 봉인본 7.5.1·12.1 문면대로면 5단계 기준선이 중단된 Root가 된다. 그러면 5단계가 판정 불가가 되거나 두 시도를 섞어 읽는다.
  - decision_log 두 문장 가운데 어느 쪽을 따를지 정해지지 않았다. 그래서 봉인 감사가 7.5.1 고정을 기계적으로 확인할 수 없다.
- **권장 조치**(r2 결과를 보기 전에. 03:40 시작, 약 2.5 h)
  1. 메인: decision_log에 "읽기" 문장을 더한다.
     - 내용: 7.5.1 본문은 자리표시 두 개만 채우고 다른 바이트는 그대로 둔다(역치환 검증 유지). 대신 7.5.1 **밖**에 다음 대응을 정확한 문자열로 적는다.
       - `ed9_design/r3_runs_c9c/` → `ed9_design/r3_runs_c9c_r2/`
       - `runner_r3_c9c.ps1`(`c23d2342…`) → `runner_r3_c9c_r2.ps1`(`b74b3ce4…` 64자)
       - `steps_r3_c9c.json`은 첫 시도의 생성 기록으로만 인용한다. r2 단계 목록은 러너 파일 안의 `$Steps`다.
     - "첫 Root는 어떤 대조·판정에도 쓰지 않고 보존한다"를 더한다.
     - "봉인 문면에 반영"은 이 꼴, 곧 7.5.2 같은 별도 절이나 13.2 공개로 한다고 고친다.
  2. 규칙 작성자: 7.5.1 밖의 54·344·453·540·637행과 14절을 r2로 고친다. 344행 스캔 범위와 부록 C에는 **두 Root 모두**를 넣는다. 13.0 O 목록에 첫 시도 중단과 재시도를 넣는다.
  3. python-expert 또는 메인: 6절 명령표 맨 앞에 `$R = "$J\ed9_design\r3_runs_c9c_r2"`를 명시한다. c1~c9·x1~x3(4차 9절)도 같은 `$R`로 돈다고 적는다.
  4. 메인: `.claude\blind_paths.json`에 두 Root를 더한다.

### [실행 전 수정][E·R] M3-1. 12a `t12`·`dg3-judge`, 12b 완결 `decide`→판정을 봉인 판독으로 끝까지 도는 합성 시험이 없다(8차 확인 필요 2)
- **근거**
  - 8차 3절 표: 12a는 `l1-hash-record`만 끝까지 돈다. 12b는 판 5 `decide` 본체 첫 입력 검사("decide needs the VBK0 blocks b1 and b2")에서 멈춘다(`test_ed9_12ab_judges.py` +291~372).
  - 12b에서 시험되지 않은 부분은 본체가 `decided`/`needs_b4`를 낸 **뒤** 부분이다.
    - `_cmd_decide`의 spec 대조: `jp3_12b_judge_ed7.py:119`·`124`·`160`, `SPEC_PATH` 파일 sha == `ed7.SPEC_V7_SHA256`(= `rule_set.spec_sha256`, `jp3_12b_judge_ed8.py:112`)
    - P-pred 기록(145-148)과 판정 명령
    - 합성 시험의 spec 파일("sealed")은 sha가 `SEALED_SPEC`와 다르다. 그래도 그 앞에서 멈춰서 통과한다.
  - 설계 판독에서는 자리표시 spec이라 이 경로가 늘 setting_defect다. 그래서 ed9 이름(VBKN0·`_CM`·`d1_settings`·사이드카)으로 이 경로가 끝까지 돈 적은 어느 판독에서도 없다.
  - 이 정의의 R축 규칙("생산자 실제 출력 꼴로 `main`을 끝까지 돌리는 시험이 도구마다 있는지, 없으면 실행 전 수정")에 해당한다.
- **차단이 아닌 이유**
  - ed9에서 이 경로에 생긴 차이는 상수 바꿔치기(`RUN_COMMIT`·`SPEC_V7_SHA256`·태그·`RULE`)와 래퍼의 spec·사이드카·표지 관문이다. 이것들은 시험됐다(줄 정체성 `test_12b_line_identity_of_the_edition_9_reading`, 래퍼 거부 시험).
  - 아는 실패 방식은 setting_defect·예외(종료 2·3)로 멈추는 쪽이다.
  - 다만 12a `t12`의 판정 행이 0일 때 처리를 ed9 이름으로 끝까지 따라가지는 못했다[추정].
- **권장 조치(하나를 R4 전에 고른다)**
  - (가) python-expert 9차: 새 T9″에 시험 둘을 더한다. 시험 파일만 바뀌고, R4는 그 커밋에서 돈다.
    - 12a `t12` 1묶음(VBN 대 VBN0, `_CM` 줄·사이드카, 판정 행 > 0 단언)
    - 12b 완결 `decide`→`decided`→판정(VBKN0 b1·b2, `--spec` = sha를 monkeypatch한 합성 문서)
  - (나) 지금 T9″ `f99d65a6`을 유지한다. 초안 13.2에 "12a t12·dg3-judge, 12b 완결 decide·판정의 ed9 봉인 판독은 9·10단계 실제 실행이 첫 실행"을 공개 항목으로 둔다. 9·10단계 멈춤 조건(setting_defect·판정 불가 = 멈추고 묻기)이 받친다.
  - 권장은 (가)다. 판 8 4·5단계에서 판정 도구가 첫 실제 실행에서 결함을 드러낸 선례가 있다(F9-2 슬롯 키).

### [실행 전 수정][E] M3-2. 6절 step_check 반복에 `.done`이 없는 루트 `r3c_diag_a756d5cc`가 들어 있다
- **근거**
  - `r3c_run.py`에는 `.done`을 쓰는 코드가 없다(Grep `\.done` 0건).
  - `step_check`는 글롭이 0개면 `InputError` → 종료 2다(`step_check.py:139-142`).
  - 6절 반복은 종료 코드로 멈추지 않고 "0 이어야 한다"고만 적었다(8차 105-110행).
- **실패 시나리오**: r3c 줄이 늘 종료 2로 남는다. "단계마다 종료 0" 확인이 사람의 해석이 된다.
- **권장 조치**
  - 반복에서 r3c를 뺀다. r3c 정체성은 `--expect-head`와 출력 jsonl이 담는다.
  - `$LASTEXITCODE -ne 0`이면 `throw`한다.
  - 도구 sha 파일(`step_check_tool.sha256`)에도 `Test-Path` 거부를 둔다. 지금은 `Set-Content`가 덮어쓴다.

### [기록][R·E] R3-1. B2-1 해소 확인
- **diff 범위**
  - `git diff --stat fda4a990 f99d65a6`: 시험 3파일만(+220/−22)
  - `baseline_check blobs --rev fda4a990 --rev f99d65a6`: 판정 5파일 same 5, 종료 0
  - `git diff --name-only a756d5cc f99d65a6`: 판정 4 + 시험 3
  - 커밋 시각 03:11:02, 부모 = C9″
- **fixture**: 세 파일의 `ed9_commit`이 `spec_sha256=DESIGN_SPEC`를, 새 `ed9_sealed`가 `"5"*64`를 명시한다. 196행 단언은 "자리표시 또는 `spec_problem(…, False) is None`"으로 바뀌었다.
- **남은 의존**: `git grep ED9_SPEC_SHA256 f99d65a6 -- 05_tests`는 `test_ed9_judge_tool.py:197-198`(위 단언)뿐이다. 다른 시험 파일에는 ed9 봉인 상태 의존이 없다(`-l` 검색 결과 3파일).
- **T9‴ 흉내 근거**(`junit_skips`로 다시 읽음)
  - `junit_t9f_plain` 104/104
  - `junit_t9f_t9ppp` 104/104, skip 0(t8 봉인 시험도 돌았다)
  - 대조군 `junit_t9e_t9ppp` 98개 중 28 failed
  - `record_t9f_t9ppp.json`: `judge_file` = `ed9-t9f\…\jp3_ed8_judge.py`, before는 자리표시 둘, after는 같은 64 hex, collected 104
- **플러그인 충실도**
  - 플러그인은 `ED9_SPEC_SHA256`과 `RULE_SETS["ed9"]`를 수집 뒤에 바꾼다.
  - 래퍼 셋(`jp3_ed8_gate_judge.py:564`, `jp3_12b_judge_ed8.py:418`, `jp3_tjr_judge_ed8.py:145`)은 모두 호출 시점에 `ed8.RULE_SETS[name]`을 읽는다. 그래서 실제 T9‴(import 시 상수)와 같은 상태를 흉내 낸다고 본다.
- **전체 시험** `junit_t9f.xml`
  - 2203/2170, skip 33, critical skip 0
  - 시작 03:15:16은 커밋 뒤다.
  - skip 사유 경로는 `worktrees\ed9-t9f`다.
- **worktree 상태**
  - `ed9-t9f`: `status --porcelain --ignored` 0줄, HEAD = `f99d65a6`
  - `worktree_locks`: 종료 0, info 1(사유에 `fda4a990` 병기)
  - 태그: `ed9-t9-superseded-{1f43a1f2,340c3622,fda4a990}`. 8차 확인 필요 3은 처리됐다.

### [기록][E] R3-2. 8차 확인 필요 4(`step_check --out` 덮어쓰기)는 차단이 아니다
- 6절 명령의 `Test-Path` 거부로 막혀 있다.
- 다만 4절 213행("메인은 단계마다 … 파일로 남긴다")은 봉인 뒤 모든 단계에 걸린다. 그래서 다음 둘 중 하나가 필요하다.
  - 11.1 문면에 "step_check 출력은 새 경로, 있으면 거부"를 적는다.
  - 도구가 기존 `--out`을 거부하게 고친다(위임 필요).

### [기록][I] R3-3. R3 재시도와 첫 시도
- r2 러너의 r3c `NUMBA_CACHE_DIR`(`numba_cache\r3c_1..3`)는 첫 시도와 이름이 같다.
  - 지금 `numba_cache\`에는 `a756d5cc`만 있다. 첫 시도는 r3c에 닿지 않았으므로 "새 폴더" 조건은 그대로 성립한다.
  - run_v5 단계의 공유 캐시 `a756d5cc`는 첫 시도가 `taskkill /T`로 끝날 때 쓰던 중이었을 수 있다. 비트 영향은 x1·x2가 실측으로 가린다[추정].
- 고착 PID 49156은 지금 실행 중이 아니다(`Get-Process`).
- r2 러너 상태(`cpu-scheduler status`): PID 61752, 0/23, `r3a_ho_v0` 03:40:21부터
  - 로그 파일 두 개는 03:40에 마지막으로 쓰였다. 첫 시도의 `ho_v0`가 30분 걸렸으므로 아직 정상 범위다[추정].
- decision_log 836의 재시도 문장은 mtime이 04:02:01이다. r2 시작 뒤지만 결과 전이다(mtime만 근거, [추정]).

### [기록][S] R3-4. SUMS
- `d1_prerun\SHA256SUMS`(`6bd67c6e…`): 103항목, mismatch 0, missing 0, unlisted 0, `cited_untracked` 21
- `phase8_checks\SHA256SUMS`(`113aef8a…`, 8차 92행과 같음): 19항목, mismatch 0, `cited_untracked` 20
- 봉인 커밋 전에 추적시킨다.

### [기록][R] R3-5. 12b ed9 decide의 setting_defect 사유 문구
- `jp3_12b_judge_ed7.py:161-163` "the sealed jp3_remedy_spec_v7.md is not the one of this checkout"이 ed9 판독에서도 그대로 나온다.
- 판정 영향은 없다(문구만 다르다). 판정서에 적는다.

### [기록][I] R3-6. 정적 점검
- `ps1_lint`(`runner_r3_c9c_r2.ps1`, `t9ppp_runs.ps1`, `full_suite_t9f.ps1`): 종료 0, info 1(`tee_captured_with_return`, 이전과 같은 꼴)

## 7.5.1 봉인 문면 영향 정리
| 항목 | 고정 문면(442e6957) | 실제 | 처리 |
|---|---|---|---|
| T9″ 자리표시 314 | `<S9R_T9PP_COMMIT>` | `f99d65a6…`(`ed9-t9f`) | decision_log 허용 치환(그대로 유효) |
| compare_selection 자리표시 320 | `<S9R_COMPARE_SELECTION_SHA256>` | `3bf7225d…` | 같음 |
| 출력 루트 314·324 | `r3_runs_c9c/` | `r3_runs_c9c_r2/` | **B3-1**: 7.5.1 밖 읽기 문장, 첫 Root 비사용 명시 |
| 러너 314 | `runner_r3_c9c.ps1` `c23d2342…`, steps `79d7a6c9…` | `runner_r3_c9c_r2.ps1` `b74b3ce4…`(25줄 경로·로그·예약 이름), steps json 없음 | **B3-1** |
| 단계 러너 314 | `step_ed9.ps1` `41ab1f9d…` | 같음 | 없음 |
| 명령 출처 314 | 4차 9절·5차 5절 | 8차 6절(+ `$R` 재정의 필요) | decision_log 836 우선 문장에 8차 6절과 `$R`을 더한다 |
| x4 명령 320 | `--new <C9″ R4 출력>`, `--expect-run-commit-change 15d3a4a4… a756d5cc…` | 8차 6절 118행과 같다(`r4_f99d65a6`, `--out` 더함) | 같음(루트만 B3-1) |

## 확인 필요
1. **B3-1 읽기 방식**: 7.5.1 본문은 자리표시만 채우고 밖에 대응 문장을 둘지(권장), 아니면 7.5.1 본문을 고치고 decision_log의 역치환 검증 문장을 바꿀지. 사용자와 규칙 작성자가 정한다.
2. **M3-1**: (가) 9차에서 12a t12·12b 완결 decide 시험을 더한 새 T9″ / (나) 공개로 둠. R4 전에 정한다.

## 위임 필요
- **python-expert**
  - M3-1 (가)
  - 6절 명령표 정정: `$R` 재정의, r3c 빼기, 종료 코드 `throw`, 도구 sha 파일 거부
- **python-expert(tools/verif)**: `step_check`(와 `add_report_arguments` 공용 `--out`)가 기존 `--out`을 거부하거나 `--no-clobber`를 갖게 한다. 공용 동작 변경이므로 README·CHANGELOG에도 적는다.
- **control-expert(규칙 작성자)**: B3-1 2(54·344·453·540·637행, 14절, 13.0·13.2)

## 메인 세션 권고
- r2 결과를 보기 전에 B3-1 1·4를 한다(decision_log 읽기 문장, `blind_paths.json`에 두 Root 추가). 끝나면 초안 2와 decision_log를 커밋한다.
- r2가 끝나도, 위 정정 명령표가 나오기 전에는 c1~c9·x1~x4·R4·step_check를 띄우지 않는다.
- M3-1 결정 뒤 R4를 한 번만 띄운다. `x4.json`은 다시 쓸 수 없다.

## 검사하지 못한 것
- 시험 재실행(지시로 금지): 8차 junit·record 파일만 다시 읽었다.
- 12a `t12`의 ed9 판정 행 0 처리 경로(M3-1 [추정])
- r2 출력 내용(블라인드)

## 실행한 검증
- 인터프리터: python-dev `python.exe -I -B`(`MKL_THREADING_LAYER=TBB`). 프로젝트 모듈은 import하지 않았다. 시험은 돌리지 않았다.
- `source_guard snapshot`/`verify`: 입력 21개
- git 조회
  - `log -1 f99d65a6`
  - `diff --stat fda4a990 f99d65a6`, `diff --name-only a756d5cc f99d65a6`
  - `diff fda4a990 f99d65a6 -- 05_tests/unit/…`(3파일)
  - `-C ed9-t9f rev-parse`·`status --porcelain --ignored`
  - `git grep`(05_tests의 ed9 봉인 상태 의존)
  - `tag --list`
  - `diff --no-index runner_r3_c9c.ps1 runner_r3_c9c_r2.ps1`
- 도구
  - `worktree_locks`: 종료 0
  - `baseline_check blobs`(판정 5파일): 종료 0
  - `baseline_check sums`(d1_prerun, phase8_checks): 종료 1, `cited_untracked`만
  - `junit_skips`: phase8 junit 4개
  - `ps1_lint`: 3파일
  - `cpu-scheduler status.py`
- 그 밖: `Get-Process -Id 49156`(조회만), 파일 시각(`Get-Item`), `Test-Path`(위 본 결과 줄)
- 만든 뒤 지운 파일: scratch `verif-ed9t9f\guard.json`(폴더째 지움)
- 메모리: `audit_pitfalls.md` 2026-11-29 항목에 (d)(새 Root 재시도 뒤 고정 절·명령표·반복 목록이 옛 Root를 가리킴)를 덧붙였다(Edit).
- 원본 불변: 확인 — 원본 쓰기 0회, 원본 디렉터리 쓰기 0건 (sha jp3_remedy_spec_v9_rules_draft2.md 9d41c70b…, decision_log.md 63b575f9…, impl_report_8.md f8bd36cf…, SHA256SUMS 6bd67c6e…, compare_selection.py 3bf7225d…, SHA256SUMS 113aef8a…, t9ppp_sealed_spec.py 137e1d53…, t9ppp_runs.ps1 a226396a…, record_t9f_t9ppp.json ff73a178…, record_t9e_t9ppp.json d9eb39a5…, junit_t9f.xml 49a43b1b…, junit_t9f_t9ppp.xml 50609113…, junit_t9e_t9ppp.xml 31b5c5bd…, runner_r3_c9c.ps1 c23d2342…, runner_r3_c9c_r2.ps1 b74b3ce4…, steps_r3_c9c.json 79d7a6c9…, step_ed9.ps1 41ab1f9d…, test_ed9_judge_tool.py c163dfa1…, test_ed9_stage4_judges.py 9283b2f3…, test_ed9_12ab_judges.py c4ba2aab…, jp3_ed8_judge.py c17cec5b…, 디렉터리 목록 동일, ~$ 임시 파일 없음)
- 사용한 스킬: 없음
