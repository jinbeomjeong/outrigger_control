# 판 9(436.9) C9″·T9″·r79 러너·C9″ R3 재현 러너 실행 전 감사 (verif-protocol-auditor, 2026-11-29)

## 감사 요약
- 대상과 시점: `[시점] 실행 전`. 아래를 봤다.
  - C9″ `a756d5cc`(`ed9-c9c`, 잠김)와 T9″ `340c3622`(`ed9-t9d`, 잠김)
  - r79 단계 러너: `common_r79_ed9.ps1` `869c18bc`, `step_r79_ed9.ps1` `8def55ba`, `step_plan12b_ed9.ps1` `798f3cb4`, runs 템플릿 3개
  - run_v5 단계 러너 `step_ed9.ps1` `41ab1f9d`
  - C9″ R3 재현 순차 러너(추가 대상): `runner_r3_c9c.ps1` `c23d2342`, `steps_r3_c9c.json` `79d7a6c9`(23단계), `gen_steps_r3_c9c.py` `4de40dc4`
  - 재현 명령표(구현 4차 9절, 5차 5절)
  - 규칙 초안 1의 Q9-11, 7.5.1, 11.2(추가 대상)
- 기준 문서(모두 봉인 전)
  - 초안 0 `jp3_remedy_spec_v9_rules_draft.md` `75f39427`
  - 초안 1 `jp3_remedy_spec_v9_rules_draft1.md` `3508a2e3`(감사 중에 생김, 추적 안 됨)
  - decision_log 835·836행(2026-11-29 결정 줄)
  - 구현 보고 `impl_report_4.md` `4dd25440`, `_5.md` `bbd99e3c`, `_6.md`(감사 중에 생김: r79 1키 건식 결과)
- 판정: **차단 1 / 실행 전 수정 6 / 기록 9**
  - C9″ R3 재현 러너(`runner_r3_c9c.ps1`, 23단계)는 **띄워도 된다.** 차단 B-1은 러너 뒤의 x4 대조와 7.5.1 봉인 조건 문면에만 걸린다. 다만 M-1(초안 1 고정)을 러너 시작 전에 하기를 권한다.
  - R4(T9″)·x4 해석과 봉인은 B-1을 고친 뒤에 한다.
  - r79 단계(4·9·10단계)를 띄우기 전에 M-2~M-6을 처리한다.

## 발견 사항 (심각도순)

### [차단][C·R] B-1. x4(7.5.1 조건 5)는 지금 문면대로면 반드시 `differs`가 나온다. 제외 키에 `run_commit`이 없다
- 근거
  - stage5 보고 맨 위에 `run_commit` 키가 있다. T9″ `jp3_ed8_judge.py:1661-1662` `{"rule": …, "rule_set": rule_set.name, "run_commit": rule_set.run_commit, …}`. `main()`도 모든 명령 보고에 같은 키를 다시 넣는다(2149-2150 `report.update(…, run_commit=rule_set.run_commit, …)`).
  - 두 보고의 값이 다르다.
    - T9″에서는 `ED9_RUN_COMMIT = "a756d5cc…"`(267)
    - T9′(`c79b009a`)에서는 같은 키가 C9′ `15d3a4a4…`였다. `git grep c79b009a`로 281행 `run_commit=ED9_RUN_COMMIT`와 1647행 보고 키를 확인했다.
  - `compare_selection.py:44` `EXCLUDED_KEYS = ("spec_sha256", "design_reading", "rule", "judge_code", "command")`와 `inputs`만 뺀다. `run_commit`은 뺀 키가 아니다.
  - 초안 1 7.5.1 5(310행)도 같은 다섯 키와 `inputs`만 적었다. 구현 5차 5절 8행의 기대값은 "identical"이다.
  - 그 밖의 맨 위 키(`spec_v8_sha256`, `rule_set`, `status_basis`, 선택 결과)는 두 보고가 같다고 본다. 슬롯 기록(`slot_inputs` 1550-1608)에 파일 경로가 없음은 코드로 확인했다. 값 비교는 하지 않았다.
- 실패 시나리오: x4가 종료 1 `differs`(경로 `run_commit`)로 끝난다. 7.5.1의 "하나라도 어긋나면 봉인하지 않고 멈추고 묻는다"에 걸린다. 그 뒤 결과를 본 상태에서 제외 키를 넓히면 사후 정의 변경이 된다.
- 해당 없는 곳: 11.2 P9-11(T9‴ ↔ C9″ R4)과 12.1 (4)(T9‴ ↔ C9″ R4)는 실행 커밋이 같은 C9″라서 지금 목록으로 맞다.
- 권장 조치(결과 전에)
  - (가) python-expert: `compare_selection.py`에 미리 정한 선택 인자를 더한다. 예: `--expect-run-commit-change <참조 커밋> <새 커밋>`. 두 값이 정확히 그 둘일 때만 `run_commit`을 빼고, 아니면 `differs`로 한다. 새 sha는 SUMS에 반영한다.
  - (나) 규칙 작성자: 초안 1 7.5.1 5의 제외 키에 "`run_commit`(값이 C9′ → C9″ 그대로일 때만)"을 더하고, x4 명령에 그 인자를 넣는다.
  - 두 경우 모두 이 문면을 R3 재현 시작 전에 고정한다(M-1).

### [실행 전 수정][T] M-1. 7.5.1의 봉인 조건은 결과 전에 적었지만 고정되지 않았다
- 근거: `git status`에서 초안 1이 `?? …_draft1.md`(추적 안 됨, sha `3508a2e3…`)다. 출력 루트 `ed9_design\r3_runs_c9c\`는 아직 없다(`Test-Path` 거짓).
- 실패 시나리오: 재현 결과를 본 뒤 7.5.1 조건이 고쳐져도 "결과 전 고정"을 증명할 수 없다(T축).
- 권장 조치(메인): B-1 문면을 고친 뒤, 러너 시작 전에 초안 1을 커밋하거나 sha와 시각을 decision_log에 적는다. `rule_anchor.py` 꼴로 고정해도 된다.

### [실행 전 수정][E·I] M-2. Q9-11의 대체 수단 "메인이 선행 `.done`을 `step_check`로 확인"은 이 러너들의 `.done` 꼴에서 기계적으로 통과하지 않는다
- 근거
  - `step_check.py`(docs `step_check.md` 15-31행)는 다음을 오류로 본다.
    - `step_record.json` 없음 또는 바이트 다름(`step_record_missing`)
    - `src_tree`(`src_tree_*`)
    - `previous_attempts`
    - 시각 순서 `started ≤ identity_start.time`(`time_order`)
  - `step_ed9.ps1:81-87`과 `common_r79_ed9.ps1:61-66`의 `.done`에는 `src_tree`·`previous_attempts`·`step_record.json`이 없다.
  - `Get-Identity`가 `$Started`보다 먼저 불린다(`step_ed9.ps1:52`와 `64`, `step_r79_ed9.ps1:43`과 `47`). 그래서 `time_order` 경고도 난다.
  - C9′ R3에서 이미 같은 꼴로 "step_check 40 findings — 형식 차이, 필드 수동 대조"가 있었다(decision_log 835).
- 실패 시나리오: 단계마다 step_check가 종료 1로 끝난다. 그러면 "확인"이 매번 사람의 해석이 되고, 진짜 결함(예: commit 불일치)이 형식 차이에 섞여 지나간다.
- 권장 조치(하나를 고른다)
  - python-expert(tools/verif): `step_check`에 이 `.done` 꼴 선택 인자를 더한다. 예: `--form step_ed9`. `step_record.json`·`src_tree`·`previous_attempts`가 없는 것을 허용하고, 나머지 분류는 그대로 오류로 둔다.
  - 또는 러너가 그 필드들을 쓴다. 이 경우 러너 sha가 바뀌므로 R3 재현 전이면 지금, 아니면 봉인 뒤 단계 러너에만 반영한다.
  - 규칙 11.1에는 "어느 분류가 형식 차이로 허용되는지와 수동 대조 필드 목록"을 적는다.

### [실행 전 수정][E·R] M-3. 12b `decide` → `12b_vbkn`(처리 팔) 순서를 판정 도구도 러너도 강제하지 않는다
- 근거
  - 12b 판정은 `decide` 기록을 sha와 VBKN0 입력 sha로만 잇는다(`jp3_12b_judge.py:946-958` `load_decision`, `jp3_12b_judge_ed8.py:260-277`). VBKN 실행이 `decide` 뒤에 시작했는지는 보지 않는다(`started`·mtime 대조 없음, Grep 0건).
  - `step_r79_ed9.ps1`에는 decide 기록 입력이 없다.
  - 초안 1 11.1 표 둘째 행의 근거("12b `decide`는 판정 도구가 `selection.json`을 `.done`의 `selection_sha256`과 대조")는 plan → 판정의 연결이다. decide → VBKN 순서와는 관계가 없다.
- 실패 시나리오: VBKN(처리 팔)이 `decide`(허용 k 고정)보다 먼저 돌아도 판정이 통과한다. 사전 등록 순서 위반이 기록에 드러나지 않는다.
- 권장 조치(10단계 전, python-expert)
  - `-Step 12b_vbkn`에 `-DecisionFile`·`-DecisionSha256`를 필수로 둔다. 파일이 없거나, sha가 다르거나, `status` ≠ `decided`면 종료 3으로 거부한다.
  - `.done` codes에 decision sha와 파일 시각을 남긴다.
  - 규칙 4절 끝 문장에 "12b_vbkn `.done`이 그 decision sha를 담는다"를 더한다.

### [실행 전 수정][E] M-4. r79 단계 `.done`은 오류 줄이 있어도 쓰이고, `d1_median: true`는 하드코딩이다
- 근거
  - `step_r79_ed9.ps1:80-86`은 프로세스 종료 코드만 본다.
  - `r79_L3L4_final.py`는 오류 줄이 있어도 종료 0이고, `meta.n_errors`만 남긴다(283, 293-296).
  - C9″ r79 관문 거부(C-m 설치 거부, run 뒤 관문)는 오류 레코드다(`r79_sensor_screen.py` diff 928-931·972-976).
  - `Complete-R79Step … d1_median = $true`(88)는 사이드카를 읽지 않는다.
- 판정 영향: 거짓 통과는 없다. l1ref 판정은 오류 줄을 판정 불가로 본다(`jp3_ed7_judge.py:1563-1565`). 다만 `.done`이 "끝남·C-m 켬"을 주장하는 것은 측정값이 아니다.
- 권장 조치(4단계 전)
  - `Complete-R79Step`에서 run마다 `meta.n_errors == 0`과 사이드카 `{batch, d1_median: true}`를 읽고, 아니면 종료 4로 끝낸다.
  - 아니면 11.1의 "단계 끝마다 `key_presence --absent-key error …`"를 r79 `.json`(컨테이너 `results`)에도 적용한다고 명시한다.

### [실행 전 수정][R] M-5. 12a·12b ed9 보고에 판·판독 표지가 없다. 12b `RULE_ED9`는 별도 리터럴이라 T9‴ 대상 상수가 셋이 될 수 있다
- 근거
  - 12a `jp3_tjr_judge_ed8.py`의 `main`(diff +104-118)과 `edition_8`(+63-78)은 rule 문자열·`rule_set`·`design_reading`을 보고에 넣지 않는다.
  - 12b는 rule만 `RULE_ED9`로 바꾸고(80행), `design_reading` 표지는 넣지 않는다.
  - 반면 게이트 t8(`jp3_ed8_gate_judge.py` diff +612-620)과 `jp3_ed8_judge.main`(2149-2153)은 `rule_set`·`run_commit`·`spec_sha256`·`design_reading`을 남긴다.
  - `RULE_ED9 = "jp3_remedy_spec_v9_rules.md 8 (…)"`는 `ED9_RULE_DOCUMENT`(283)에서 만들지 않은 리터럴이다.
- 실패 시나리오: 봉인 전 `--design-reading` 보고(T9″)와 봉인 뒤 판정 보고(T9‴)를 보고 안에서는 `code_identity`로만 가를 수 있다. 봉인 파일 이름이 바뀌면 T9‴가 상수 셋을 고쳐야 한다.
- 권장 조치(python-expert, T9″를 확정하기 전: R3 재현 7단계 R4 전)
  - 12a·12b ed9 보고에 `rule_set`·`run_commit`·`spec_sha256`·`design_reading`(켰을 때만)을 더한다(ed8 판독 바이트 불변 시험 유지).
  - `RULE_ED9`는 `f"{ed8.ED9_RULE_DOCUMENT} 8 (…)"`로 만든다.
  - 그러면 T9″ 커밋이 바뀐다. R3 러너(C9″만 씀)에는 영향이 없고, R4·x4(수 초)만 새 T9″에서 다시 한다.
  - 하지 않기로 하면 판정서 공개 항목으로 둔다.

### [실행 전 수정][E·R] M-6. l1ref "예상 167/167/102/102, 다르면 멈춤"과 r79 키 파일 고정에 코드 경로가 없다
- 근거
  - 초안 1 12절 l1ref 행(417)은 "다르면 멈춤"이다. 그런데 l1ref 판정은 줄 수·키 집합을 세지 않는다. `jp3_ed7_judge.py:1549-1582`는 `if not lines`만 판정 불가로 보고 정체성만 본다.
  - 실제로 1키씩 넣은 건식 실행이 `pass`였다(`impl_report_6.md` 2절 첫 행).
  - 러너는 키 파일 sha를 기록만 하고(`step_r79_ed9.ps1:71`) 대조하지 않는다.
  - `runs_dg3.template.json:3,5`의 H6 키 경로는 자리표시로 남아 있다. 12b `b4`·`vbkn`용 runs 템플릿은 아직 없다.
- 실패 시나리오: 잘못된 키 파일이나 부분 키 파일로 돈 l1ref가 판정 `pass`가 된다. 12a·12b의 L1 기준 sha 전달은 운영자가 준 값에 의존한다.
- 권장 조치(4단계 전)
  - runs 파일에 `keys_sha256`·`expected_keys`를 두고 러너가 시작 전에 대조한다(python-expert).
  - 규칙 14절에 H6 경로·sha, l1 키 두 파일 sha를 기입한다(메인·control).
  - l1ref 판정에서 "줄 수 = 키 파일 줄 수"를 판정 항목으로 할지 기록으로 할지를 문면에 적는다. 판정으로 하려면 T9″를 고쳐야 하므로 M-5와 같은 시점에 정한다.

### [기록][I] R-1. 공유 numba 캐시
- 1키 건식이 01:39에 `…\outrigger-ed9-c9c\numba_cache\a756d5cc\`를 채웠다(`01_dynamics_*`, `s8_*`, `s9_*`). `step_ed9.ps1:26`과 `common_r79_ed9.ps1:48`이 같은 폴더를 쓰므로 R3 재현도 이 캐시를 다시 쓴다.
- C9′ R3는 `outrigger-ed9-r3\numba_cache\15d3a4a4\`였다.
- 같은 소스·같은 인터프리터라 결과 비트에는 영향이 없다고 본다[추정]. x1·x2가 실측으로 가린다. 판정서에 적는다.

### [기록][E] R-2. r79 사이드카 사전 점검은 옵션 토큰을 글자 그대로 맞춘다
- `r79_reading_problems`는 `zip(argv, argv[1:])`로 짝을 짓는다(T9″ `jp3_ed8_judge.py` 1980-1995 부근).
- 그래서 다음은 사이드카 검사를 건너뛴다.
  - `--dg3=<경로>` 꼴
  - argparse 약어
  - `records --dg3`(nargs="*", `jp3_tjr_judge.py:1780`)의 둘째 값부터
- 다른 층(태그 `_CM`, `d1_settings`, `.done` commit C9″)은 그대로 남는다. 판정 명령을 규칙에 띄어쓰기 꼴로 고정하면 된다. 고치려면 "검사한 r79 파일 수 ≥ 1"을 단언한다(M-5와 함께).

### [기록][I] Q9-11 관련. run_identity 사이드카를 빼도 판정에는 지장이 없다
- 12a 판정은 `jp3_run_identity` 사이드카를 읽지 않는다(`jp3_tjr_judge.py` 152-155행 docstring 말고는 사용처 없음).
- 다만 `step_r79_ed9.ps1:56-61`의 run 환경 변수 표(`R79_ROD_MODEL`·`R72_PATH`·`LAS_T3_DG3_*`·`R79_ROD_FAULT_PLAN`)는 `.done` records에 들어가지 않는다. 줄 meta의 `rod_model`·`r72_path`와 부모 `condition_problems`가 대신한다.
- `.done` records에 `environment`를 더하기를 권한다.

### [기록][I] R-3. Q9-11 마스크 근거의 인용
- 근거로 든 "job마다 단일 스레드·새 spawn 프로세스(R3 감사 M-1)"는 run_v5 경로의 근거다.
- r79 경로는 `multiprocessing.Pool(workers)` + `imap_unordered(chunksize=1)`로 worker를 다시 쓴다(`r79_L3L4_final.py:264-266`).
- 비트가 배치·worker와 무관하다는 결론은 맞을 가능성이 높다[추정]. 다만 근거는 r79 경로로 다시 적는다(예: 판 8 l1ref 4 worker 실행과 같은 결과였다는 인용).

### [기록][I] R-4. `step_r79_ed9.ps1`의 예외 종료와 대기 시간 제한
- `Start-Process`가 중간에 예외를 내면 `$ErrorActionPreference='Stop'`으로 종료 1이 된다. 이 코드는 종료 코드 표에 없다. 이미 띄운 run은 남는다.
- `Wait-Process`에는 시간 제한이 없다.

### [기록][S] R-5. r79 T4h(`*.npz`)는 git에서 제외된다
- `.gitignore:41 *.npz`로 r79 T4h가 무시된다. 4·9·10단계 출력은 SUMS나 강제 추가로 보호해야 한다.
- R3·5단계 V0 줄은 T4h를 쓰지 않는다(`run_v5.py:861` `T4H_SETTINGS`에 V0 없음). 그래서 R3 재현과 R4는 해당 없다.

### [기록][I] R-6. 감사 중 다른 에이전트가 입력을 바꿨다
- python-expert의 1키 건식(PID 80044, 01:39:36~)이 감사 중에 끝났다.
- 그 결과로 `d1_prerun\SHA256SUMS`가 다시 쓰였다(`838d9798` → `5d4e3243`, `impl_report_6.md`·`phase6_checks\` 6줄 추가). 새로 생긴 파일: `impl_report_6.md`, `phase6_checks\`, 초안 1, 러너 폴더의 `gen_steps_r3_c9c.py`·`numba_cache`.
- source_guard "위반"은 이 변경 때문이다. 나는 그 파일들을 쓰지 않았다.

### [기록] R-7. 도구 오탐
- `placeholder_scan`(10파일)은 오류 42건이었다. 모두 머리 주석의 `<Root>`·`<Step>`, 생성 스크립트의 f-string, 의도된 템플릿 자리(`runs_*.template.json`)다.
- 실행 자료(`runner_r3_c9c.ps1`, `steps_r3_c9c.json`)만 대상으로 하면 종료 0이다(`<LogDir>` 허용 1).
- `gate_scan` 경고 2건도 오탐이다.
  - `jp3_12b_judge_ed8.py:274`: 265행 `isinstance` 가드가 있다.
  - `row_value_path_no_base`(folder): `.done`의 `folder`는 러너가 절대 경로로 쓴다.

### [기록] R-8. 내 규칙 위반 1건
- Bash에서 `git show 340c3622:…jp3_ed8_judge.py > <내 scratch>\j8_t9d.py.txt` 출력 리디렉션을 1회 썼다. 정의상 금지다.
- 곧바로 지웠고 읽지 않았다. 같은 내용은 `ed9-t9d` worktree 파일로 읽었다.

### [기록] R-9. 경로 2 사례 재실행용 러너
- 9.1(Q9-4)은 경로 2가 C9″에서 사례를 스스로 돌리게 한다. 그런데 `step_ed9.ps1`은 부록 C 금지 목록의 러너 폴더 안에 있다. 경로 2는 자기 러너를 써야 한다(확인 필요 2).

## Q9-11 판단(초안 1 11.1 표)

| 항목 | control 판단 | verif 판단 |
|---|---|---|
| `jp3_run_identity` 사이드카 | 필수 아님 | **받아들인다.** ed9 판정이 읽는 정체성은 `.d1_switch.json`·줄 태그·`d1_settings`·`.done` commit/clean·meta `git_head`이다. 판 8과 다른 점으로 공개한다. 권고: `.done`에 run 환경 변수 표를 기록(위 Q9-11 관련 기록 행) |
| 단계 선후 강제 | 러너 강제는 선택, 메인이 `step_check`로 대신 | **조건부로 받아들인다.** ① M-2: `step_check`가 이 `.done` 꼴을 받게 하거나, 허용 분류와 수동 필드 목록을 문면에 둔다. ② M-3: `12b_vbkn`은 decision sha·status를 러너가 받아 `.done`에 남긴다(판정 도구가 순서를 보지 않으므로 필수). ③ 메인의 선행 확인은 단계마다 파일(대상 `.done` sha와 `step_check` 종료 코드)로 남긴다 |
| 마스크 코어 검사 | 필수 아님 | **받아들인다**(비트 무관 판단은 수긍). 근거 인용은 r79 경로로 바꾼다(R-3). 예약 등록은 compute-scheduler 러너(`make_runner --reserve-owner`)로 감싸는 운영 사항이다 |
| 진행 파일 | 판정과 무관 | **받아들인다**(`progress_peek.py`) |
| (표에 없음) 오류 줄·키 파일 고정 | — | **더해야 한다**: M-4(`meta.n_errors`·사이드카 확인 또는 r79 `.json` key_presence), M-6(키 파일 sha·기대 줄 수 대조) |

## 7.5.1·11.2 감사

- **7.5.1**
  - 조건 1~4(c1~c9 상태, x1~x3)는 도구와 맞는다.
    - `compare_identity`가 비교하는 칸은 `commands_sha256`·`final_phase`·WARN/FAULT 이름, `--with-d1-reasons`, `--expect-switch same`의 태그·`d1_settings`다(`compare_identity.py:66`, 9-12행). 커밋별로 달라지는 칸은 비교하지 않는다.
    - x3 `on_trace`는 같은 `ed9-diag` `8e0bce46`에서 다시 돈 재현이다.
  - 조건 5(x4)는 B-1 때문에 고쳐야 한다.
  - "R3c ③을 다시 만들지 않음": c8·x3가 실측으로 가린다. 받아들인다.
- **11.2**
  - "T9″ → T9‴ 상수만" 문면과 범위 확인(`git diff 340c3622 <T9‴>`, `baseline_check blobs`)은 맞다.
  - P9-11 R4 재현(T9‴, `--design-reading` 없음 ↔ C9″ R4)은 실행 커밋이 같아 지금 제외 목록으로 identical이 가능하다. `design_reading` 키는 참조에만 있지만 제외 키에 든다.
  - `RULE_ED9`를 파생으로 바꾸면(M-5) 셋째 상수 단서를 지울 수 있다.
  - 범위 확인에 쓸 기준(T9″ 판정 파일 4개 + 시험 3개)은 `git diff --stat a756d5cc 340c3622`과 일치한다(7파일).

## 규칙↔도구 대조표

| 항목 | 규칙(초안 1) | 도구 | 판단 |
|---|---|---|---|
| C9′ → C9″ 실행 경로 | 3파일(3.4, 11.1) | `git diff --stat c79b009a a756d5cc`: `run_v5.py`·`las_t3_dg3.py`·`r79_sensor_screen.py`와 시험 1. 시험 `test_ed9_cm_switch.py:407-419`(7파일·3파일 고정 목록, 목록 파일에 r79 모듈 포함 확인) | 같음 |
| T9″ = C9″ + 판정 도구만 | 11.2 | `git diff --stat a756d5cc 340c3622`: 판정 4파일 + 시험 3 | 같음 |
| ED9 run commit | C9″ | `jp3_ed8_judge.py:267` `a756d5cc…` | 같음 |
| spec 봉인 관문 | 11.2, M-7 | `spec_problem` 2109-2120. `JUDGING_COMMANDS`(2105)에 cases·l1ref 포함. 12a·12b는 `r79_reading_problems`가 판정이면 spec을 본다. 12b `four-case`는 기록이라 사이드카만 본다 | 같음 |
| ed9 정체성 | 3.3 | `d1_switch_problems` 369-375. r79 보기는 `is_d1_median`일 때만 `d1_settings`를 싣는다(415-432) | 같음 |
| r79 사이드카 배치 | 8절 대응표 | 12a `BATCH_OF_OPTION`(+79-82), 12b(+82-84), l1ref `r79_batch_problems` | 같음(토큰 한계 R-2) |
| 12b decide 봉인 전 | "늘 setting_defect" | `jp3_12b_judge_ed7.py:124,160` `spec_sha == ed7.SPEC_V7_SHA256`(자리표시) | 같음 |
| x4 제외 키 | 7.5.1 5 | `compare_selection.py:44` | **다름**(B-1: `run_commit`) |
| l1ref 예상 줄 수 "다르면 멈춤" | 12절 417 | `jp3_ed7_judge.py:1549-1582`는 줄 수를 보지 않음 | **코드 경로 없음**(M-6) |
| 12b 순서 decide → vbkn | 4절 204 | 판정·러너 모두 없음 | **코드 경로 없음**(M-3) |
| 단계 선후 = `step_check` | 4절 204, 11.1 | `step_check` 꼴 불일치 | **수단 불일치**(M-2) |
| R3 재현 23단계 | 7.5.1, 구현 4차 9절 1~3 | `steps_r3_c9c.json` 23 = 러너 `$Steps` 23(id·순서·토큰 일치). commit C9″·wt `ed9-c9c`·0xFFFF·8·루트 `r3_runs_c9c`. 옛 경로(`r3_runs\`, `15d3a4a4`) 토큰 0. aa2·aa3·same_shape_off에 `-JobsFile`. R3c 3회의 `--expect-head`와 새 NUMBA 폴더. key_presence 10단계(켬은 `d1_settings` 포함). C9′ 생성 스크립트와 상수만 다름 | 같음 |

## 재집계 표
해당 없음. 실행 전이라 결과 수치를 재집계하지 않았다.

## 확인 필요
1. B-1 수정 방식: (가) `compare_selection` 인자 추가와 (나) 문면만 고침 가운데 어느 쪽으로 하는가. 어느 쪽이든 R3 재현 전에 고정한다. 규칙 작성자(control)와 사용자가 정한다.
2. 경로 2(Q9-4)가 C9″에서 사례를 다시 돌릴 때 쓸 러너. 금지 목록 안의 `outrigger-ed9-c9c\step_ed9.ps1`은 쓸 수 없다(R-9).
3. l1ref의 "줄 수 = 키 줄 수"를 판정 항목으로 둘지 기록으로 둘지(M-6). 판정 항목이면 T9″를 고쳐야 한다.
4. M-5(12a·12b 보고 표지와 `RULE_ED9` 파생)를 지금 T9″에 넣을지, 공개로 둘지.

## 위임 필요
- **python-expert**
  - B-1 (가): `compare_selection.py`에 커밋 변경 기대 인자를 더하고 합성 시험을 만든다(참조 C9′/새 C9″만 허용, 그 밖은 differs).
  - M-3: `step_r79_ed9.ps1 -Step 12b_vbkn`에 `-DecisionFile`·`-DecisionSha256` 필수, status `decided` 확인, `.done` 기록.
  - M-4: `Complete-R79Step`에서 `meta.n_errors`와 사이드카를 읽고 대조.
  - M-6: runs 파일 `keys_sha256`·`expected_keys` 대조.
  - Q9-11 관련 기록 행: `.done` records에 run 환경 변수를 기록.
  - R-4: `Start-Process` 예외를 종료 3으로 처리하고 시작된 자식을 기다리게 한다.
  - M-5(정하면): 12a·12b ed9 보고 표지와 `RULE_ED9` 파생, 새 T9″ 커밋.
- **python-expert(tools/verif)**: M-2. `step_check.py`에 `step_ed9`·`common_r79_ed9` `.done` 꼴 인자를 더한다. `step_record_missing`·`src_tree_*`·`previous_attempts_*` 허용과 `time_order` 기준(`identity_start`가 `started`보다 앞)을 반영한다. 입력은 `.done` 글롭, 출력은 기존과 같다.
- **control-expert(규칙 작성자)**
  - 7.5.1 5에 `run_commit` 문면(B-1)
  - 11.1 Q9-11 표의 보완(M-2·M-3·M-4·M-6, R-3 근거 인용)
  - 14절에 H6·l1 키 sha 기입 자리
  - 4절 12b 순서 문장

## 메인 세션 권고
- C9″ R3 재현 러너 `C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\runner_r3_c9c.ps1`
  - 띄워도 된다. 1키 건식 프로세스는 끝났고, `status.py` 01:51에 고정 tenant·유효 예약이 없다.
  - 그 전에 B-1 문면을 고치고 초안 1을 고정한다(M-1).
  - 30분이 넘으므로 §3 감시, §4 예약(러너 자체 등록 TTL 180분)을 따른다.
- 러너가 끝난 뒤 순서
  - 단계 `.done` 필드 수동 대조(M-2 미해결이면)
  - 스캔(4번)
  - c1~c9
  - x1~x3
  - R4(T9″)
  - x4는 B-1 수정판 명령으로 띄운다.

## 검사하지 못한 것
- `run_steps_ed8` 원본 러너(`Initialize-Ed8Step` 등). `j9_runs` 아래에 있어 열지 않았다. 판 8 러너 대비 누락 항목은 구현 5차 보고 2절의 목록과 판정 코드 쪽 요구로만 판단했다.
- `jp3_tjr_judge` 12a 보고의 rule·spec 표지가 내부 `IDENTITY_OF_REVISION`에서 어떻게 채워지는지 끝까지 따라가지 않았다(M-5는 래퍼 수준 근거).
- r79 Pool worker 재사용과 결과 비트의 무관성은 실측하지 않았다(R-3, [추정]).
- 시험은 다시 돌리지 않았다. 구현 보고의 junit만 `junit_skips`로 다시 읽었다.

## 실행한 검증
- 인터프리터: python-dev `python.exe -I -B`(`MKL_THREADING_LAYER=TBB`). 대상 프로젝트 모듈은 import하지 않았다.
- 의존성 점검: `depcheck.ps1` → STAMP(생략).
- `worktree_locks.py --worktree ed9-c9c ed9-t9d`: 종료 0, 둘 다 confirmed, info 1(사유에 `1f43a1f2` 병기).
- git 조회
  - `log`, `worktree list`, `tag --list`
  - `diff --stat`: `a756d5cc..340c3622`, `15d3a4a4..a756d5cc`, `1f43a1f2..340c3622`, `c79b009a..340c3622`, `c79b009a..a756d5cc`
  - `diff`(실행·판정 코드 4+3파일)
  - `grep run_commit c79b009a`
  - `ls-files --error-unmatch`(키·r3c 입력·SUMS 7개, 종료 0)
  - `ls-files --eol`과 `check-attr text`(초안·SUMS·출력 루트 `text: unset`)
  - `check-ignore -v`(r3_runs_c9c jsonl 무시 안 됨, npz 무시)
  - `status --porcelain`(초안 1 미추적)
- `ps1_lint.py` 러너 5파일: 종료 0, info 1(`tee_captured_with_return`).
- `placeholder_scan.py --pattern-set both --allow '<LogDir>'`
  - 10파일: 종료 1(R-7 오탐·템플릿)
  - R3 러너와 steps: 종료 0
- `gate_scan.py`(12a·12b·gate 래퍼, `las_t3_dg3`): 종료 1, warning 2 오탐(R-7).
- `junit_skips.py phase5_checks\junit_t9d.xml`(`f7fc6aae`) `--critical "test_ed9_|test_ed8_run_path|test_ed8_gate_p80_key|test_ed8_judge|test_jp3_12b|test_jp3_tjr"`: 종료 0, 2187/2154/skip 33, critical 0.
- 즉석 스크립트 `check_steps.py`(scratch, 지움)
  - steps json ↔ 러너 대조(23, 문제 0)
  - 입력 sha ↔ `d1_prerun\SHA256SUMS`: `r3c_jobs.json` `d542db7c`, `r3c_run.py` `c3a25818`, 키 `a18b5818` = 3.4 상수
  - 출력 루트 3개 없음
- `cpu-scheduler\status.py`. 1키 건식 프로세스 명령줄을 조회했다(PID만, 종료하지 않음).
- 본 것(공개)
  - 러너 폴더 `numba_cache` 파일 이름
  - `d1_prerun\SHA256SUMS` 전문(이름과 sha)
  - `r3_runs\SHA256SUMS`에서 `.npz` 이름 건수(Grep count 0)
  - `impl_report_6.md`
  - 초안 0·1 본문
  - decision_log 834~840행
  - 판정 결과 값은 열지 않았다. `j9_runs`, `r3_runs` 출력 jsonl·`run_v5.log`, `judge_smoke_*`, `scan_d1_step.json` 내용, P8-2 경로 2 자료는 Read·Grep·Glob 대상에서 뺐다.
- 만든 뒤 지운 파일: scratch `verif-ed9c9c\`(`guard.json`, `check_steps.py`, `gate.json`, 리디렉션 사본 `j8_t9d.py.txt`(R-8)) 폴더째. 대상 worktree에 `__pycache__`가 없음을 확인했다.
- 메모리: `audit_pitfalls.md`에 "커밋 교체 뒤 재측정" 항목 1개를 더했다(Edit).
- 원본 불변: 위반 — 원본 내용 변경 1건(SHA256SUMS) · 경고: 입력 폴더에 항목 추가 5건(gen_steps_r3_c9c.py, numba_cache, impl_report_6.md 외 2건)
  - 설명: 감사 중 python-expert 1키 건식 보고가 `d1_prerun\SHA256SUMS`를 다시 썼다(R-6). 이 감사는 그 파일을 쓰지 않았다.
- 사용한 스킬: 없음
