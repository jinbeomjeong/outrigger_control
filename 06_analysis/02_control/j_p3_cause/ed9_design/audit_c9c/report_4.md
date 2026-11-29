# 판 9(436.9) 새 T9″ `b59f5b90`·9차 6절 명령표·`step_check --no-clobber`·초안 2 정정 1·2 실행 전 재감사 4 (verif-protocol-auditor, 2026-11-29)

## 감사 요약
- **본 결과**: 판정 대상 결과 값은 열지 않았다.
  - `r3_runs_c9c_r2\` 아래: 명령표가 읽는 입력 17개(A3·Ass·Acv·B3·Bss·Bcv·B `.done` 4·R3c jsonl 3)는 `Test-Path`로 모두 있음을 확인했다. `cmp\`·`r4_b59f5b90\`은 없다.
  - 명령표의 저장 입력 `j9_runs\56849248` 3파일, `ed8_design\stage5_aa_diag` 3파일, `r3_runs`의 C9′ 대조 파일: `Test-Path`만 했다.
  - 허용 집합 `scan_d1_step.json`과 `v5\main.jsonl`: sha만 쟀다(`b990c14a`·`9ad74990`, 규칙 인용값과 같음).
  - 첫 Root는 열지 않았다.
- **대상**
  - T9″ `b59f5b90002568907e0c563fa96eb8918a83c821`(`ed9-t9g`, 잠김)
  - 구현 9차 `impl_report_9.md` `49cddd39…` 6절 명령표·7절
  - `tools\verif\step_check.py`
  - 초안 2: 감사 시작 때 `bf4fe729…`(정정 1)였고, 감사 중 09:24에 `d3a7320b…`(정정 2: 7.5.2 "명령표 판독")로 바뀌었다
  - decision_log `dd6acc1b…`
- **7.5.1 절 sha**: 현재 파일 316~329행(14줄, LF 결합)에서 다시 계산했다. `442e6957`로 정정 1·2 모두 바뀌지 않았다.
- **판정: 차단 0 / 실행 전 수정 2 / 기록 6**
  - 이번 질문의 핵심 두 예외는 감사 중에 나온 정정 2(7.5.2 "명령표 판독" 1~4)가 규칙으로 정했다. c8은 예외가 아니고, R4 종료 1은 x4가 판정한다. 이 판단은 아래 R4-1처럼 7.5.1과 맞는다.
  - 9차 명령표 자체는 아직 정정 2에 맞춰지지 않았다(M4-1).
  - 대조 출력이 생기기 전에 명령표를 정정 2에 맞추고(M4-1), 상태·건수 대조 기록 꼴을 정하면(M4-2) **c1~c9·x1~x3·step_check, 그리고 R4·x4를 띄워도 된다.**

## 발견 사항 (심각도순)

### [실행 전 수정][R·E] M4-1. 9차 6절 명령표가 7.5.2 "명령표 판독"(정정 2)과 아직 다르다
- 근거와 고칠 것
  - **c8 행(10행)**
    - 지금: "differs이면 ③만 버리고 ② 판정은 유지한다. 이 줄은 종료 1이어도 throw하지 않는다"
    - 7.5.2 판독 2: "c8: 예외로 두지 않는다 … 명령표의 c8 행은 다른 행과 같이 `Invoke-Checked`로 감싸야 한다"
    - 7.5.1 조건 1(c8 identical)과 넷째 글머리("하나라도 어긋나면 봉인하지 않고 멈춰")가 근거다. 부록 B c8 행의 "③만 버림"은 봉인 전 1의 설계 처리다(3차 9절 253행에서 이어받음).
    - → c8도 `Invoke-Checked`로 감싼다.
  - **c3 행(5행)의 기대 칸**
    - 지금: "허용 집합이 비었으면 identical, 아니면 as_expected"(3차 9절 237행에서 이어받음)
    - 7.5.1 조건 1은 c3 identical이다. 7.5.2 판독 1도 "c3 … identical"로 되풀이한다.
    - 허용 집합은 r2 자신의 스캔 출력이다(`--allowed-from $R\cmp\scan_same_shape_off.json`). 스캔이 D1_step 줄을 찾으면 c3는 `as_expected`, 곧 **종료 0**이 되어 `Invoke-Checked`를 통과한다(`compare_identity.py:298`, `355-356`).
    - → 기대 칸을 "identical(as_expected는 7.5.1 조건 1 위반, 멈춤)"으로 고친다. 2행 스캔에도 "D1_step 0(P9-D1-2 c3 '스캔 7줄·오류 0·D1_step 0')"을 기대로 적는다.
  - **c5 행(7행)의 기대 칸**
    - 지금: "as_expected"
    - 7.5.1 조건 1은 c5 identical이다. F9-14 C9′ 값과 P9-D1-2 "c5 100/0(S 0)"도 그렇다.
    - 허용 집합 `census_v0_main`이 비어 있으면(R1 S 0) as_expected는 나올 수 없다. 다른 줄이 있으면 모두 허용 밖이라 differs다(`_status` 293-298).
    - → "identical"로 고친다.
  - **R4 행(15행)**
    - 코드 칸은 `Invoke-Checked R4 …`라서 종료 1에서 throw한다. 같은 칸의 글은 "이 줄만 Invoke-Checked 대신 직접 부르고 `$LASTEXITCODE -notin 0,1`이면 throw"라고 한다. 행 안에서 서로 다르다.
    - 7.5.2 판독 3: "R4 종료 0·1이면 x4를 돌리고 x4 종료 ≠ 0이면 멈춘다. R4 종료 2·3이면 x4를 돌리지 않고 멈춘다"
    - → 다음 명령 하나로 고친다: `if (Test-Path $out) { throw }; Push-Location $WTJ; try { & $Py … }; finally { Pop-Location }; if ($LASTEXITCODE -notin 0,1) { throw }`
    - 지금 꼴은 throw가 나면 `Pop-Location`을 건너뛴다.
  - 9차 6절 주 (b)("이 두 예외가 규칙 문면과 맞는지는 규칙 작성자가 정한다")에는 "7.5.2 명령표 판독이 대신함"을 적는다.
- 실패 시나리오
  - 표 그대로 돌리면 c3가 as_expected여도 throw 없이 지나간다.
  - c8 differs 뒤에도 표의 "② 판정은 유지" 문구 때문에 봉인 쪽으로 읽힐 수 있다.
  - 7.5.2가 이를 막지만, 표와 규칙이 다르면 결과를 본 뒤 해석하는 일이 생긴다.
- 담당: python-expert(명령표) 또는 메인. 대조 출력이 생기기 전에 한다.

### [실행 전 수정][I·C] M4-2. "상태·건수로 판정"(7.5.2 판독 1)의 기록 꼴이 없다
- **근거**
  - 7.5.2 판독 1: "메인은 단계마다 보고의 `status`와 그 조건이 정한 건수 칸만 열어 기대와 대조하고, 대조 결과를 파일로 남긴다"
  - 9차 명령표는 종료 코드만 본다(`Invoke-Checked`). 어느 칸을 무슨 값과 대조하는지 표가 없다.
  - x1~x3 명령에는 `--expect-compared`가 없다. 1463·59는 누락·여분 0(`_not_judgeable_reasons` 280-289)으로 간접적으로만 보장된다. 저장 쪽 C9′ 파일 줄 수가 고정돼 있어서다.
- **권장**: 행마다 대조할 칸과 기대를 표로 고정하고, 그 대조를 한 파일(`$R\cmp\status_check.json`, 있으면 거부)로 남긴다. 기대값은 규칙에 이미 등록된 값만 쓴다(부록 B·12절 P9-D1, F9-14).

| 보고 | `status` | 건수 칸(`counts.*`) |
|---|---|---|
| c1 | identical | compared 1356, differing 0 |
| c2 | as_expected | compared 1356, differing 8, allowed 8, allowed_unchanged 0, differing_outside_allowed 0 |
| c3 | identical | compared 7, differing 0 |
| c4 | identical | compared 100, differing 0 |
| c5 | identical | compared 100, differing 0 |
| c6a·b·c | identical | compared 7·34·20 |
| c7 | as_expected | compared 59, differing 9, allowed 9, allowed_unchanged 0 |
| c8 | identical | compared 59 |
| c9 | identical | compared 5 |
| x1·x2 | identical | compared 1463, missing 0, extra 0 |
| x3 ×3 | identical | compared 59 |
| x4 | identical | `counts.reference_jobs` = `new_jobs` = 1363, jobs_only_* 0, `run_commit_problem` null |

- 즉석 스크립트로 해도 되지만, 반복될 검사이므로 `위임 필요(python-expert): tools/verif 후보`로 올린다.
  - 꼴: 보고 json들 + 기대 표 json → 칸별 일치 표, 값 비출력, 불일치면 종료 1

### [기록][R] R4-1. 정정 2의 두 판독은 7.5.1과 맞는다(이번 질문의 답)
- **c8**: 7.5.1 조건 1이 c8 identical을 요구하고, 다섯째 글머리가 c8을 실측 관문으로 쓴다. 그래서 "예외 아님"이 맞다. 부록 B c8 행의 "③만 버림"은 봉인 전 1 처리로 읽는 것이 맞다. 7.5.2가 이를 명시했다.
- **R4 종료 1(stop)**: 7.5.1 조건 5는 x4(`--expect-status frozen`)로만 판정한다.
  - stop이면 x4가 반드시 differs다(`compare_selection.py:161-163`). x4를 돌려 차이를 남긴 뒤 멈추는 판독은 조건 5와 같다.
  - R4 종료 2·3에서 x4를 돌리지 않는 것도 맞다. x4는 R4 출력이 없으면 판정 불가다.
  - 종료 코드 근거: `jp3_ed8_judge.py:149` `EXIT_OF_STATUS`(frozen 0, stop 1), `2230-2263`(2·3)
- **11.1**: 11.1의 "종료 ≠ 0이면 멈춤"은 step_check 행(443-446행)에만 걸린다. c·x·R4 행과는 충돌하지 않는다.

### [기록][R] R4-2. 질문한 나머지 항목 확인
- **명령표 ↔ 7.5.1·7.5.2·11.1**
  - c1~c9의 플래그는 3차 9절(229-256행) 정의와 같다. `$R` 치환만 다르다.
  - `--require-prior` 짝
    - c2 ← c1: c2의 stored `$S3` = c1의 stored
    - c5 ← c4: c5의 stored `$Acv` = c4의 new
    - c7 ← c6a·b·c: c7의 stored `off_plain` = c6의 new
  - 이 짝은 `checked_priors`(219-244)의 sha 포함 조건을 만족하는 꼴이다.
  - step_check 행은 11.1(443-446행)과 같다(`--no-clobber`, 도구 sha 파일 거부, r3c 제외).
  - R4·x4 출력 경로는 7.5.2 대응표(339-340행) `r3_runs_c9c_r2/r4_b59f5b90/`와 같다.
- **x1~x3 기대 수**
  - x1 = A3(678+339+339) + Ass 7 + Acv 100 = 1463
  - x2 = B3 + Bss + Bcv = 1463
  - x3 = 59 ×3(r3c_jobs 59)
  - 7.5.1 조건 2~4와 같다(M4-2처럼 보고 `counts.compared`로 확인).
- **허용 집합 입력**
  - c2: `$P\scan_d1_step.json` 그룹 `stage5_v0`, sha `b990c14a`(초안 228행 인용값과 같음)
  - c5: 같은 파일, 그룹 `census_v0_main`
  - c7: `$P\r3c_expected_d1_step.json` 그룹 `r3c_expected`, sha `046bd02b`(구현 3차 106행과 같음)
  - c3: r2 스캔 출력
  - 그룹 키가 없으면 InputError → 종료 2다(`allowed_keys` 204-212, fail-closed).
- **`_a1` 폴더 이름**
  - r2 러너의 `key_presence` 23단계 인자(재감사 3 diff)가 명령표의 `_a1` 파일 경로와 글자 그대로 같다. 그 파일 17개가 실제로 있다(`Test-Path`).
  - 그래서 이름은 이미 확인됐다. 1행 step_check의 `steps[].folder` 확인은 기록용으로 남기면 된다.
- **R4 `--design-reading` 유지**
  - T9″ `b59f5b90`의 `ED9_SPEC_SHA256`은 자리표시다(`jp3_ed8_judge.py` blob `c17cec5b`, `f99d65a6`과 같음).
  - 설계 판독 없이 돌리면 `spec_problem`(2208-2219)이 setting_defect를 낸다. 그래서 유지가 맞다.
  - worktree `ed9-t9g`, 출력 `r4_b59f5b90`
- **x4 한 번만**
  - `Invoke-Checked`의 `Test-Path` 거부와 `compare_selection`의 기존 `--out` 거부(종료 2)로 두 겹이다.
  - `--expect-run-commit-change`는 40자 두 값 그대로다.

### [기록][R·I] R4-3. T9″ `b59f5b90`
- 커밋: 부모 C9″, 08:31:22
- diff
  - `git diff --stat f99d65a6 b59f5b90`: `test_ed9_12ab_judges.py` 1파일(+372/−1)
  - `--name-only a756d5cc b59f5b90`: 판정 4 + 시험 3
  - `baseline_check blobs --rev f99d65a6 --rev b59f5b90`: 판정 7파일(ed7 래퍼 둘 포함) same 7
- worktree: `ed9-t9g` `status --porcelain --ignored` 0줄. `worktree_locks` 종료 0, info 1. 태그 `ed9-t9-superseded-f99d65a6`이 더해졌다.
- 시험(`junit_skips` 다시 읽음)
  - `junit_t9g_plain` 109/109
  - `junit_t9g_t9ppp` 109/109(플러그인 `137e1d53`, phase8과 같음)
  - 전체 `junit_t9g` 2208/2175/skip 33, critical skip 0
- 9차 3절의 대체(채점 `grade_lines`·`run_r79_judge` monkeypatch)는 공개됐다. 실제 r79 채점과 `--s4-late-loc`은 시험되지 않는다. M3-1이 요구한 범위(래퍼·판정 본체 경로)는 덮였다고 본다.

### [기록][E] R4-4. 감사 중 `tools\verif`가 다시 바뀌었다
- `step_check.py`: `4ae6b3f7` → `2335a8b9`(09:23:39). `_cli.py`·`_findings.py`도 09:23:12에 바뀌었다.
- 새 docstring(34-38행): "since 2026-11-29 … an `--out` that already exists is refused … unless `--overwrite`". `--no-clobber`는 같은 뜻으로 남아 있다.
- 그런데 `--no-clobber` help(491행)는 아직 "default: overwrite"라고 한다. → `위임 필요(python-expert)`
- 명령표 1행은 `--no-clobber`를 주므로 동작은 같다. 11.1이 "9차 판 `4ae6b3f7`은 참고값, 판정 근거는 사용 시점 기록"으로 적었으므로 문면 영향은 없다.
- 공용 기본값이 바뀌었으므로 다른 verif·integrity 도구를 `--out` 기존 경로로 돌리던 명령은 이제 종료 2가 된다[추정](코드를 끝까지 따라가지 않음).

### [기록][S] R4-5. SUMS
- `d1_prerun\SHA256SUMS`(`c644757d…`): 129항목, mismatch 0, missing 0, unlisted 0, `cited_untracked` 47
- `phase9_checks\SHA256SUMS` `b1624e4d`는 9차 101행과 같다.
- 봉인 커밋 전에 추적시킨다.

### [기록][T] R4-6. 감사 중 초안 2가 정정 2로 바뀌었다
- `bf4fe729`(08:30:27, history 사본 있음) → `d3a7320b`(09:24:07)
- `git diff --no-index`로 본 변경
  - 머리말·표·11.2·14절의 T9″ 표기 `b59f5b90`
  - 7.5.2 대응표 R4 경로 확정
  - 7.5.2 "명령표 판독" 1~4
  - 11.1 step_check 문면(`--no-clobber`, 도구 sha 참고값)
  - 12.1 도구 칸
  - 15절 Q9-14 행 번호
- 7.5.1 절은 그대로다(`442e6957`).
- 정정 2는 대조 출력이 생기기 전이다(`cmp\` 없음).
- 이 보고의 판단은 정정 2 기준이다. source_guard "위반"은 이 정정과 verif 도구 변경 때문이다. 감사자는 쓰지 않았다.

## 확인 필요
- 없음. 이번에 물은 c8·R4 두 예외는 정정 2가 정했다. 그 판단이 7.5.1과 맞는다는 것이 R4-1이다.

## 위임 필요
- **python-expert**
  - M4-1: 9차 6절 명령표 정정. c8을 `Invoke-Checked`로 감싸기, c3·c5 기대 칸, R4 행 단일 명령과 `finally`, 주 (b) 갱신
  - M4-2: 상태·건수 대조 표와 기록 파일 꼴
- **python-expert(tools/verif)**
  - `step_check --no-clobber` help 문구("default: overwrite")
  - **tools/verif 후보**
    - 검사 이름: 비교 보고 상태·건수 대조
    - 입력: 보고 json 여럿 + 기대 표 json
    - 출력: 칸별 일치 표, 값 비출력
    - 종료 코드: 0 일치 / 1 불일치 / 2 입력 오류

## 메인 세션 권고
- M4-1·M4-2를 반영한 명령표를 받은 뒤 1행(step_check)부터 순서대로 띄운다.
- 단계마다 보고의 `status`와 M4-2 표의 건수 칸만 열고, 대조 결과를 파일로 남긴다.
- c·x 가운데 하나라도 기대와 다르면 R4·x4 전에 멈춘다(7.5.1 넷째 글머리).
- R4는 한 번, x4도 한 번만 돈다.

## 검사하지 못한 것
- 시험 재실행(금지). junit과 record만 다시 읽었다.
- r2 러너 로그 내용(메타데이터만 허용). 23단계 exit 0은 decision_log와 7.5.2 인용문에 기댄다.
- 새 verif 공용 기본값(`--out` 거부)이 다른 도구 명령에 주는 영향(R4-4 [추정])

## 실행한 검증
- 인터프리터: python-dev `python.exe -I -B`(`MKL_THREADING_LAYER=TBB`). 프로젝트 모듈은 import하지 않았고, 시험은 돌리지 않았다.
- `source_guard snapshot`/`verify`: 입력 16개
- git 조회
  - `log -1 b59f5b90`, `diff --stat f99d65a6 b59f5b90`, `--name-only a756d5cc b59f5b90`
  - `-C ed9-t9g rev-parse`·`status --porcelain --ignored`
  - `tag --list`
  - `diff --no-index`: 초안 2 `9d41c70b` ↔ 정정 1(큰 출력은 파일로 남기고 열지 않음), 정정 1 `bf4fe729` ↔ 현재
- 도구
  - `worktree_locks`
  - `baseline_check blobs`(7파일)·`sums`(d1_prerun)
  - `junit_skips`: phase9 junit 3개
- 코드 읽기
  - `compare_identity.py` 1-62·204-356행(Grep 포함)
  - `step_check.py` Grep(`no_clobber`)
  - `impl_report_3.md` 222-261행
- 즉석 스크립트(scratch `verif-ed9t9g\`, 보고 전에 폴더째 지움)
  - `sec.py`: 7.5.1 절 sha, 자리표시 위치
  - `paths.ps1`: `Test-Path` 33개, sha 2개
  - `guard.json`
  - 정정 2 뒤 절 sha는 `python -c` 한 줄로 다시 쟀다.
- 메모리: `audit_pitfalls.md` 2026-11-29 항목에 (e)를 덧붙였다(Edit). 내용은 두 상태가 종료 0인 대조 도구 위의 "종료 ≠ 0이면 throw" 명령표와, 이어받은 기대 칸·예외가 고정 조건과 충돌하는 경우다.
- 원본 불변: 위반 — 원본 내용 변경 2건(step_check.py, jp3_remedy_spec_v9_rules_draft2.md); 형제 항목 내용 변경 2건(_cli.py, _findings.py) · 경고: 형제 항목 수정 시각만 변경 1건(tests)
  - 설명: 감사 중에 규칙 작성자의 정정 2(09:24:07)와 python-expert의 verif 공용 `--out` 기본값 변경(09:23)이 있었다. 감사자는 쓰지 않았다(R4-4·R4-6). 판단은 바뀐 뒤 파일 기준이다.
- 사용한 스킬: 없음
