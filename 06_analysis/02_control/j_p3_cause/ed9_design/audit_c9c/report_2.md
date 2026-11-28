# 판 9(436.9) 새 T9″ `fda4a990`·`compare_selection` B-1·r79 러너·`step_check --form step_ed9` 실행 전 재감사 (verif-protocol-auditor, 2026-11-29)

## 감사 요약
- 본 결과: 판정 대상 결과 값은 열지 않았다. 대신 다음 네 가지를 했다.
  - C9′ R4 참조 `r3_runs\r4_c79b009a\ho_k_selection.json`: sha만 쟀다(`65617f1c…`, `r3_runs\SHA256SUMS` 137행과 같다).
  - `r3_runs\r3a_off_15d3a4a4`·`r3b_on_15d3a4a4`의 `.done` 10개: `step_check`로 정체성 필드만 읽었다. 화면에는 분류별 건수만 나왔다.
  - `d1_prerun\` 전체: `baseline_check sums`로 해시만 대조했다. 건수만 출력됐고 `judge_smoke_*`·`scan_d1_step.json` 내용은 열지 않았다.
  - `r3_runs_c9c\r4_fda4a990`·`r3_runs_c9c\cmp\x4.json`: `Test-Path` 존재 확인만 했다(둘 다 없음). `r3_runs_c9c\` 아래는 그 밖에 Read·Grep·Glob 하지 않았다.
- **대상과 시점**: `[시점] 실행 전` 재감사. R4·x4 전, 봉인 전 측정이다. 본 것은 다음과 같다.
  - T9″ `fda4a990073e0cd9b43f3c8336593e43c314fb7a`(`ed9-t9e`, 잠김, 부모 C9″ `a756d5cc`)
  - `d1_prerun\scripts\compare_selection.py` `3bf7225d…`
  - 러너 `common_r79_ed9.ps1` `6fc57104…`, `step_r79_ed9.ps1` `52ddfe02…`
  - runs 템플릿 4개: `f8646536`·`759d709c`·`35c96753`·`1a2d0a32`
  - `tools\verif\step_check.py` `b724e8dd…`
  - 구현 7차 보고 `impl_report_7.md` `d6fd290c…` 6절 명령표
- **기준 문서**
  - 초안 2 `jp3_remedy_spec_v9_rules_draft2.md` `9d41c70b…`(추적 안 됨, LF, BOM 없음, `-text`)
  - 7.5.1(312~325행) 절 sha `442e6957`: LF로 이어 붙여 다시 계산했고 일치한다.
  - decision_log 836행(`dbf9abdc…`, 커밋 안 됨)
  - 이전 감사 `audit_c9c/report.md`
- **판정: 차단 1 / 실행 전 수정 1 / 기록 10**
  - 이전 감사의 B-1과 M-2~M-6은 코드에서 모두 해소됐다. M-1은 일부만 해소됐다(M2-1).
  - **새 차단 B2-1**: T9‴ "상수만" 계획과 T9″ 시험이 서로 맞지 않는다. 봉인 전에 반드시 풀어야 한다.
  - 처리 방식에 따라 T9″가 한 번 더 바뀔 수 있다. 그러니 **R4·x4는 B2-1 처리 방식을 정한 뒤에 띄우기를 권한다.** (가)를 고르면 새 T9″에서 R4를 돌리고, (나)를 고르면 지금 `fda4a990`에서 돌려도 된다.
  - 돌고 있는 C9″ R3 재현 러너에는 영향이 없다.

## 발견 사항 (심각도순)

### [차단][R·E] B2-1. T9‴ "상수만"(11.2)과 P9-4(T9‴ 단위 시험, 새 실패면 멈춤)를 T9″ 시험으로는 함께 만족할 수 없다
- **근거**
  - T9″ 시험이 ed9 규칙 집합의 "봉인 전(자리표시)" 상태를 단언하거나 그 상태에 기대어 돈다. fixture는 `run_commit`만 바꾸고 `spec_sha256`은 모듈 상수 `ED9_SPEC_SHA256`을 그대로 쓴다.
    - `test_ed9_judge_tool.py:502-507`, `test_ed9_stage4_judges.py:43-46`, `test_ed9_12ab_judges.py:41-44`: `replace(ed8.RULE_SETS["ed9"], run_commit=…)`
  - 자리표시를 직접 단언하는 시험
    - `test_ed9_judge_tool.py:196` `assert ed9.spec_sha256.startswith("<") and ed9.spec_sha256.endswith(">")`
  - "`--design-reading` 없이는 판정하지 않는다"(setting_defect)를 단언하는 시험
    - `test_ed9_judge_tool.py:270-277`
    - `test_ed9_stage4_judges.py:117`·`384-402`
    - `test_ed9_12ab_judges.py:109`
  - `--design-reading`으로 ed9 경로를 끝까지 도는 시험
    - `test_ed9_judge_tool.py:280-284`·`553`
    - `test_ed9_stage4_judges.py:96-110`·`227`·`365`·`378`
    - `test_ed9_12ab_judges.py:122`·`140`·`217`·`272-276`
  - 판정 코드 `jp3_ed8_judge.py:2208-2219` `spec_problem`: 봉인된 sha(64 hex)에 `--design-reading`이 붙으면 거부한다. T9‴는 바로 그 상수를 64 hex로 바꾼다(281행, 11.2).
  - 초안 2의 관련 문면
    - 11.2 418행: "그 밖은 바꾸지 않는다"
    - 11.2 419행(P9-11): 상수 밖 변경은 3단계 관문 실패
    - 12절 P9-4(432행): "대상 T9‴ … 새 실패 … → 멈춤"
  - 봉인된 판독의 끝까지 도는 시험은 `test_ed9_judge_tool.py:288-297` 하나뿐이다. 이 시험도 monkeypatch로 sha를 바꾼 뒤 거부되는지만 본다.
- **실패 시나리오**
  - T9‴(상수만)에서 P9-4가 이 시험들의 새 실패로 멈춘다.
  - 그것을 피하려고 T9‴에서 시험을 고치면 P9-11 범위 밖 변경이 된다. "상수만" 문면을 지키지 못하면서 통과로 기록될 위험도 있다.
  - 봉인 판독 경로(설계 판독 없이 `stage5`·`cases`·`l1ref`·12a·12b)를 끝까지 도는 시험이 없다. 그래서 봉인 뒤 첫 실제 판정이 그 경로의 첫 실행이 된다.
- **권장 조치**(어느 쪽이든 R4 전에 정한다)
  - (가) python-expert, 새 T9″
    - fixture가 `spec_sha256`을 명시한다. 설계 판독 시험은 자리표시로, 봉인 판독 시험은 64 hex로 둔다.
    - 196행은 "자리표시 또는 64 hex"로 바꾼다.
    - "봉인 sha + `--design-reading` 없음"으로 `stage5`·`cases`·`l1ref`·12a·12b를 끝까지 도는 합성 시험을 더한다.
    - T9‴를 흉내 낸 시험 실행(모듈 상수를 64 hex로 바꿔 ed9 시험 3파일 실행)에서 실패 0을 보인다.
    - 그 뒤 R4는 새 T9″에서 돈다. 출력은 `r4_<새 8자>`이다. 7.5.1은 `<S9R_T9PP_COMMIT>` 자리표시라 문면은 바뀌지 않는다.
  - (나) 규칙 작성자(control): 11.2·P9-11·P9-4 문면에 T9‴에서 바꿔도 되는 시험 줄을 열거해 허용한다. 그러면 T9″ `fda4a990`을 유지하고 R4를 지금 띄워도 된다. 다만 "상수만" 원칙의 예외가 늘어나므로 공개 항목이 된다.

### [실행 전 수정][T] M2-1. 7.5.1 고정(M-1)의 범위와 증거가 불완전하다
- **근거**
  - (a) 고정한 7.5.1 절 안에 자리표시가 둘 있다.
    - 314행 `<S9R_T9PP_COMMIT>`, 320행 `<S9R_COMPARE_SELECTION_SHA256>`(즉석 스크립트로 확인)
    - 14절(537·538행)은 이 둘을 7.5.1에도 채우라고 하고, "하나라도 비면 봉인하지 않는다"고 한다.
    - decision_log 836행은 "14절 자리표시 채움 등 다른 절 편집과 무관하게 이 절을 고정한다(sha 442e6957)"고 적었다. 그런데 채움 자체가 이 절의 sha를 바꾼다.
  - (b) 고정 증거가 git에 없다.
    - 초안 2와 decision_log는 둘 다 커밋되지 않았다.
    - mtime: 초안 2 `02:06:50`(이후 sha 불변) < 러너 `_runner.log` 생성 `02:40:51` < decision_log 마지막 쓰기 `02:41:26`. 고정 문장이 실제로 언제 쓰였는지는 mtime으로만 알 수 있다[추정].
  - (c) 7.5.1 314행의 "명령: `impl_report_4` 9절 1~6과 `impl_report_5` 5절(R4·x4 정정)"이 가리키는 5차 5절 x4(121행)에는 `--expect-run-commit-change`가 없고, R4는 `ed9-t9d`다. 구현 7차 6절(새 명령)은 인용되지 않았다. 같은 절 320행의 x4 문면은 새 명령과 같다.
- **실패 시나리오**
  - 봉인 감사에서 봉인본 7.5.1 sha가 `442e6957`과 달라진다. 그러면 "결과 전 고정"을 기계적으로 보일 수 없다.
  - 5차 5절 명령을 그대로 쓰면 x4가 `differs`가 된다. 그 뒤 결과를 본 상태에서 해석하게 된다.
- **권장 조치(메인, R3 재현이 끝나기 전에. 시작 02:40, 예상 약 2.5 h)**
  - decision_log에 다음을 덧붙인다.
    - 7.5.1의 허용 변경은 두 자리표시를 정확한 문자열(T9″ 40자와 worktree 이름, `compare_selection.py` sha 64자)로 바꾸는 것뿐이다.
    - 봉인 감사는 역치환한 뒤 `442e6957`을 재현한다.
    - 7.5.1 5의 x4 문면과 구현 7차 6절이 5차 5절보다 우선한다.
  - 초안 2와 decision_log를 그 자리에서 커밋하거나 `rule_anchor.py`로 고정한다.

### [기록][R] R2-1. B-1 해소 확인
- `compare_selection.py:130-141` `run_commit_change`
  - (참조, 새) `run_commit`이 인자 두 값과 정확히 같을 때만 그 키를 뺀다.
  - 쌍이 다르거나 한쪽이 없으면 `run_commit_problem`이 기록되고 differs다(162행).
  - 인자는 40자 소문자 hex여야 하고, 아니면 argparse 오류로 종료 2다(63-66·189-192행).
- 참조 값이 실제로 그 쌍인지는 코드로 확인했다.
  - T9′ `c79b009a` `jp3_ed8_judge.py:262` `ED9_RUN_COMMIT = "15d3a4a4f0d3244c242e98856d2228160d090b2d"`
  - T9″ `fda4a990` 269행 `"a756d5cc0d3656bc3fde6eabe9a33903310dcecb"`
  - 둘 다 stage5 보고 맨 위 `run_commit`(1664행)과 `main` 2249행에서 나온다.
  - 그 밖의 `run_commit` 값은 `inputs.v0_rows[*]`(`gate.checked_step` 210행) 안에만 있고, `inputs`는 빼는 키다.
- stage5 경로는 T9′→T9″에서 바뀌지 않았다(`git diff c79b009a fda4a990 -- jp3_ed8_judge.py`). 변경 hunk는 docstring, `ED9_RUN_COMMIT`·배치 상수, `ed8_identity`의 r79 분기, `judge_cases`, `judge_l1ref`, 새 함수, 파서뿐이다. 그래서 x4 기대값 identical은 코드상 유지된다.
- x4 명령(구현 7차 6절 8)은 7.5.1 320행 문면과 같다(`--out`만 더해짐). 변수 `$O`·`$R`·`$PyD`는 구현 4차 174-194행 표와 같다.
- 사소한 점: `--help` 등 `SystemExit(0)`이 나면 `identical`(종료 0)로 돌아온다(213행). 실제 대조에는 영향이 없다.

### [기록][E·I] R2-2. M-2 해소 확인(`step_check --form step_ed9`)
- 코드 확인
  - `step_check.py:214-215`·`249-251`·`259-260`: 키가 **없을** 때만 허용한다.
  - `89-92`: 시각 순서 `identity_start ≤ started ≤ identity_end ≤ done`
  - 그 밖의 분류는 그대로다. `--fail-on` 기본값이 warning이라 `time_order`(warning)도 종료 1이 된다(`_findings.py:128`).
- 실측(C9′ R3 `.done` 10개)
  - 기본 꼴: 종료 1, 40건(`src_tree_invalid` 20·`step_record_missing` 10·`previous_attempts_invalid` 10)
  - `--form step_ed9`: 종료 0, steps_ok 10
  - 일부러 다른 커밋(C9″)을 기대하면: 종료 1, `commit_mismatch` 5
- 시험: `tests\test_step_check.py` 31 passed. 실데이터 시험 `test_real_stage5_done_files` 1건은 블라인드라 뺐다.
- 남은 것
  - 구현 7차 6절의 단계별 명령에 `--out`이 없다. 4절 213행이 요구하는 "대상 `.done` sha와 종료 코드를 파일로"를 남기려면 `--out <cmp>\step_check_<루트>.json --format json`을 붙인다. 보고 `steps[].done_sha256`가 sha를 담는다.
  - 공유 도구 sha `b724e8dd`를 14절에 고정하면, 나중에 tools/verif가 바뀔 때 깨진다. 근거 폴더에 사본을 두거나 사용 시점 sha를 기록하기를 권한다.

### [기록][E·R] R2-3. M-3·R-4 해소 확인(러너)
- `common_r79_ed9.ps1:87-109` `Read-DecisionRecord`
  - `12b_vbkn`은 status `decided`, `12b_vbkn0_b4`는 `needs_b4`여야 한다. 다른 단계에 decision을 주면 거부한다.
  - 다음은 모두 종료 3이다: sha 다름, 파일 없음, 다른 status, run label 블록 ≠ decision `blocks`.
  - `.done` `codes.decision`에 경로·sha·status·blocks·파일 시각을 남긴다(`step_r79_ed9.ps1:103`).
  - 상태 이름 `decided`·`needs_b4`와 키 `blocks`는 `jp3_12b_judge.py:575`·`588`과 맞는다.
- R-4: `step_r79_ed9.ps1:70-76`·`88`·`90-94`는 시작 예외를 받은 뒤, 이미 띄운 run을 기다리고 종료 3으로 끝낸다.
- 기록 두 가지
  - b4 템플릿(`VBKN0_b4`·`VBKN_b4`의 키·plan 경로)이 없다. 블록 대조가 종료 3으로 막으므로 거짓 통과는 없다.
  - `Wait-Process`에 시간 제한이 없는 것은 그대로다.

### [기록][E] R2-4. M-4 해소 확인. 다만 사이드카는 "측정값"이 아니다
- `Get-R79OutputProblems`(`common_r79_ed9.ps1:111-128`)와 `Complete-R79Step`(134-147)
  - run마다 `meta.n_errors == 0`과 사이드카 `{batch, d1_median: true}`를 확인한다.
  - 어긋나면 `.failed.json`을 쓰고 종료 4로 끝나며, `.done`은 쓰지 않는다.
- 다만 사이드카는 부모 `las_t3_dg3.py`가 **run 전에** 배치 이름으로 만든다(`d1_switch_record` 140-146, `write_d1_switch` 203-205, `final.main()`보다 앞).
- C-m이 실제로 켜졌다는 증거는 run 뒤 관문(`r79_sensor_screen.py` 975 "C-m run gate" 오류 레코드)과 그 결과인 `n_errors` 0이다.
- `.done` `d1_median_source = 'every run sidecar …'`(`step_r79_ed9.ps1:101`)는 근거를 약간 과장한다. 판정 영향은 없다. 판정서에 "사이드카 = 배치 선언, 측정 = n_errors 0과 줄 `d1_settings`"로 적는다.

### [기록][R] R2-5. M-5 해소 확인
- `reading_markers`(`jp3_ed8_judge.py:2030-2041`): ed8이면 `{}`다. ed9이면 `rule_set`·`run_commit`·`spec_sha256`, 그리고 켰을 때만 `design_reading`이다.
- 12a `marked_reports`(`jp3_tjr_judge_ed8.py:86-117`)와 12b `marked_reports`(`jp3_12b_judge_ed8.py:371-392`)는 표지가 비면 아무것도 바꾸지 않는다. `_stop_before_judging`·`run_four_case`는 `**markers`·`update(markers or {})`다. 그래서 ed8 판독은 구성상 바이트 불변이다.
- `RULE_ED9`는 `f"{ed8.ED9_RULE_DOCUMENT} 8 (…)"`이다(`jp3_12b_judge_ed8.py:80`).
- T9″ 판정 코드의 자리표시 상수는 `ED9_SPEC_SHA256`(281행) 하나뿐이다(`git grep`). 규칙 문서 이름 리터럴은 `ED9_RULE_DOCUMENT`(285행) 하나뿐이다. 그래서 **T9‴ 대상 코드 상수는 둘로 줄었다.** 이름이 같으면 하나다.
- 시험 쪽 제약은 B2-1이다.

### [기록][E·R] R2-6. M-6 해소 확인과 고정 sha 대조
- **고정 sha = 실제 키 파일**(python-dev 즉석 스크립트로 확인)
  - `prelaunch_j9\ed5_inputs\l1_keys_12b.txt`: `9f815533…`, 키 167, 중복 0
  - `prelaunch_j9\l1_keys_d3c6c57e.json`: `eea8ed0d…`, `results` 167이 아니라 102, 중복 0
  - 두 파일 모두 `L1_KEY_FILE_SHA256`(`jp3_ed8_judge.py:1950-1952`)과 같다.
  - 둘 다 git 추적(`i/lf w/lf`, `-text`), CRLF 0, BOM 없음이다.
  - `runs_l1ref.template.json`의 네 run `keys_sha256`·`expected_keys`(167/167/102/102)도 실제 파일과 같다.
- **판정 경로**(`judge_l1ref` 1918-1947, `l1_key_check` 1981-2027)
  - `--rows`가 4개가 아니면 판정 불가다(1923).
  - 네 stem이 모두 있어야 한다. 없거나 남으면 판정 불가다(`jp3_ed7_judge.py:1551-1554`).
  - 키 파일 인자가 없으면 `missing` → 판정 불가다.
  - 키 파일 sha가 다르면 `gate.pinned_input`의 SettingDefect → 보고 전체가 setting_defect다(`main` 2244).
  - run마다 줄 수·키 집합·중복·`meta.keys_file.sha256`이 다르면 setting_defect다.
  - 오류 줄은 ed7의 판정 불가(1563-1565)로 간다.
  - 상태 결합은 `rules.status_of`(실패 > setting_defect > 판정 불가 > 통과)다. ed7 `status_of`(283-291)와 같은 순서라, ed8 판독에서 늘 다시 계산해도 결과는 같다.
  - 빈 집합 통과 경로는 찾지 못했다.
- 초안 2 12절 l1ref 행(439행)과 같다.
- r79 생산자 `meta.keys_file = {path, n_keys, sha256}`(`r79_L3L4_final.py:244-245`·`290`)이고, `results`는 키 파일 순서 그대로다(274). 판정이 읽는 꼴과 맞는다.
- **기록**: 초안 2 15절 Q9-14는 아직 "열림"이다. decision_log 836은 "Q9-14 닫힘"이라고 적었다. 규칙 작성자가 문면을 맞춘다.

### [기록][R] R2-7. 초안 2 행 번호가 T9″ `340c3622` 기준이다
- 3행 "283행"과 7.5.1 313행 "267행"은 T9″ `fda4a990`에서 각각 285행(`ED9_RULE_DOCUMENT`)과 269행(`ED9_RUN_COMMIT`)이다.
- 11.2 418행 "279행"은 281행이다.
- 11.2에 "새 T9″에서 바뀌면 그 행"이라는 단서가 있어 판정 영향은 없다. 7.5.1 안의 것은 고정된 문면이라, M2-1 덧붙임에 함께 적는다.

### [기록][S] R2-8. `d1_prerun\SHA256SUMS`(`20caeb66…`)
- `baseline_check sums` 결과: 82항목, mismatch 0, missing 0, unlisted 0, CRLF 0, `cited_untracked` 19(종료 1).
  - 19개는 구현 6·7차 새 파일(`impl_report_6/7.md`, `phase6_checks\`, `phase7_checks\`, `scripts\history\compare_selection_eae27b4f.py` 등)이다.
  - `compare_selection.py` `3bf7225d…`(70행)는 작업 트리 수정본이다. 커밋된 blob은 아직 `eae27b4f`다.
- 봉인 커밋 전에 추적시킨다.

### [기록][I] R2-9. 시험과 정체성
- T9″ junit `phase7_checks\junit_t9e.xml`(`d9368ee7…`) `junit_skips --critical "test_ed9_|test_ed8_run_path|test_ed8_gate_p80_key|test_ed8_judge|test_jp3_12b|test_jp3_tjr"`
  - 종료 0, 2197/2164/skip 33, critical skip 0
  - skip 사유의 경로는 `worktrees\ed9-impl`이다. junit 시작 `02:05:07`이 커밋 `02:03:55` 뒤이고 `ed9-impl` HEAD = `fda4a990`(지금 clean)이다. 그래서 같은 코드에서 돌았다고 본다[추정].
- `ed9-t9e` `status --porcelain --ignored`는 0줄이다.
- `git diff --stat a756d5cc fda4a990 -- 03_src 04_scripts/03_control`은 0이다. 전체 diff는 판정 4파일 + 시험 3이고, 실행 경로는 C9″와 같다.
- `worktree_locks`(`ed9-t9e`·`ed9-c9c`): 종료 0, info 1(사유에 `340c3622` 병기)

### [기록][R] R2-10. 아직 빈 14절 자리
- 두 자리표시(T9″ `fda4a990…`, `compare_selection` `3bf7225d…`. 값은 구현 7차 보고와 맞음)
- 12a H6 135키 파일 경로·sha: `runs_dg3.template.json:3-6`에 아직 자리표시로 남아 있다.
- r79 러너 sha(위 4·5행 값)
- `step_check` sha
- 모두 봉인 전 필수이고, R4·x4에는 해당하지 않는다.

## 규칙↔도구 대조표
| 항목 | 규칙(초안 2) | 도구 | 판단 |
|---|---|---|---|
| x4 `run_commit` 조건부 제외 | 7.5.1 320 | `compare_selection.py:130-162` | 같음 |
| x4 명령 | 7.5.1 320 | 구현 7차 6절 8(+`--out`) | 같음. 단 7.5.1 314의 명령 출처가 5차 5절이다(M2-1 c) |
| R4 실행 위치·출력 | 7.5.1 314 `<S9R_T9PP_COMMIT>`, `r4_<8자>` | 7차 6절 7: `ed9-t9e`, `r4_fda4a990`(둘 다 아직 없음) | 같음(B2-1 처리에 따라 바뀔 수 있음) |
| stage5 코드 불변 | 11.2 416 | `diff c79b009a fda4a990`: stage5 hunk 없음 | 같음 |
| T9‴ 상수 | 11.2 412·418 | 코드 상수 2(`ED9_SPEC_SHA256`, `ED9_RULE_DOCUMENT`) | 코드는 같음. **시험은 B2-1** |
| P9-4 T9‴ 시험 | 12 432 | 시험이 자리표시 상태를 단언 | **충돌**(B2-1) |
| l1ref 줄 수·키 집합 | 12 439, 10 384 | `l1_key_check` → setting_defect, 키 파일 없음 → 판정 불가 | 같음 |
| l1 키 고정 sha | 14 542, 11.1 406 | `L1_KEY_FILE_SHA256` = 실제 파일 = runs 템플릿 | 같음 |
| 12b 순서 | 4 214, 11.1 402 ② | `Read-DecisionRecord`, `.done codes.decision` | 같음 |
| r79 사후 점검 | 11.1 405 | `Get-R79OutputProblems`, 종료 4 | 같음(사이드카는 선언, R2-4) |
| 단계 선후 `step_check` | 4 213, 11.1 402 ① | `--form step_ed9` | 같음(`--out` 누락, R2-2) |
| 예외 종료 | 11.1 407 | `step_r79_ed9.ps1:70-94` | 같음 |
| 보고 표지 | 8 340 | `reading_markers`·`marked_reports` | 같음 |

## 재집계 표
해당 없음. 실행 전이라 결과 수치를 재집계하지 않았다.

## 확인 필요
1. **B2-1 처리 방식**: (가) 새 T9″(시험 fixture가 spec 상태를 명시하고, 봉인 판독 끝까지 도는 시험을 더함)와 (나) 11.2·P9-11·P9-4에서 T9‴ 시험 변경 허용 중 하나를 정한다. (가)면 R4·x4는 새 T9″에서 한다. 사용자와 규칙 작성자가 정한다.
2. 12b b4 블록의 runs 템플릿(키·plan 경로)을 언제·누가 만드는가(R2-3).
3. 14절에 `step_check`(공유 도구) sha를 고정할지, 근거 폴더 사본으로 할지(R2-2).

## 위임 필요
- **python-expert**: B2-1 (가)를 고르면 다음을 한다.
  - `test_ed9_judge_tool.py`·`test_ed9_stage4_judges.py`·`test_ed9_12ab_judges.py`의 fixture가 `spec_sha256`을 명시하게 한다.
  - 196행 단언을 바꾼다.
  - 봉인 sha·설계 판독 없음으로 `stage5`/`cases`/`l1ref`/12a/12b를 끝까지 도는 합성 시험을 더한다.
  - "모듈 상수를 64 hex로 바꾼 T9‴ 흉내" 시험 실행에서 실패 0을 보인다.
  - 새 T9″ 커밋을 만든다(C9″ 직계 자식, 판정 도구·시험만).
- **control-expert(규칙 작성자)**
  - B2-1 (나)를 고르면 11.2·P9-11·P9-4 문면을 고친다.
  - Q9-14를 닫힘으로 바꾼다(R2-6).
  - 4절 12b 순서 문장을 "vbkn0 → decide(needs_b4면 b4 → decide) → vbkn"으로 풀어 쓴다.
  - 행 번호를 갱신한다(R2-7, 7.5.1 밖).

## 메인 세션 권고
- **R3 재현이 끝나기 전에**(M2-1)
  - decision_log에 7.5.1 자리표시 치환 문자열과 역치환 검증 문장, "7.5.1 5·7차 6절 우선" 문장을 덧붙인다.
  - 초안 2와 decision_log를 커밋하거나 `rule_anchor.py`로 고정한다.
  - C9″ worktree는 다른 checkout이라, master 커밋이 R3에 영향을 주지 않는다.
- **R4·x4**: B2-1 처리 방식이 정해진 뒤 띄운다. x4 출력 `cmp\x4.json`은 다시 쓸 수 없으므로(있으면 종료 2), 시도를 한 번으로 둔다.
- **단계별 `step_check`**: `--form step_ed9 --expect-commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb --out <cmp>\step_check_<루트>.json --format json`으로 돌려 파일을 남긴다.
- **B2-1 확인용 실행(선택)**: 위 ed9 시험 3파일을 `fda4a990`에서 `ED9_SPEC_SHA256`을 64 hex로 바꾼 상태로 돌려 실패 수를 센다(scratch pytest 플러그인으로 monkeypatch). 감사자는 시험 코드를 실행하지 않았다.

## 검사하지 못한 것
- B2-1의 실패 수 실측(T9‴ 흉내 실행): 코드 읽기로만 확정했다.
- `phase7_checks\runner_checks.ps1`(거부 경로 15/15) 재실행
- r79 `.done` 꼴에 대한 `step_check --form step_ed9` 실측: 아직 판 9 r79 `.done`이 없다.
- 12a `tjr7.main`이 `tjr7.edition_7`을 호출 시점에 이름으로 찾는지 끝까지 따라가지 않았다. 구현 시험 "12a `_run` 표지"에 기댄다.
- verif 전체 시험과 T9″ 전체 시험은 다시 돌리지 않았다. CPU를 R3가 쓰고 있어서다. junit만 다시 읽었다.

## 실행한 검증
- 인터프리터: python-dev `python.exe -I -B`(`MKL_THREADING_LAYER=TBB`). pytest만 `-B -m pytest`(`-I` 없음)에 `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`로 돌렸다. 대상 프로젝트 모듈은 import하지 않았다.
- 의존성 점검: STAMP(생략)
- `source_guard snapshot`/`verify`: 입력 19개(초안 1·2, decision_log, `compare_selection.py`, `d1_prerun\SHA256SUMS`, `impl_report_7.md`, 러너 7, 템플릿 4, `step_check.py`, T9″ 판정 3파일)
- git 조회
  - `worktree list --porcelain`
  - `diff --stat`: `340c3622..fda4a990`, `a756d5cc..fda4a990`, `c79b009a..fda4a990`(실행 경로 포함)
  - `diff 340c3622 fda4a990`(판정 3파일), `diff -U0 c79b009a fda4a990 -- jp3_ed8_judge.py`
  - `git grep`: 상수와 시험
  - `log -3 fda4a990`, `ls-files --eol`, `check-attr text`
  - `status --porcelain`: master 일부 경로, `ed9-t9e --ignored`, `ed9-impl`
- 도구(`$tools\verif`)
  - `worktree_locks`: 종료 0
  - `ps1_lint`(러너 4): 종료 0
  - `gate_scan`(T9″ 판정 3파일): 종료 1, warning 8. 모두 바뀌지 않은 기존 코드다(설정 이름 비교 7, R-7 오탐 1). 바뀐 함수에는 0건이다.
  - `junit_skips`: 종료 0
  - `step_check`: 기본 꼴 / `step_ed9` 꼴 / 다른 커밋 꼴 3회
  - `baseline_check sums d1_prerun`: 종료 1, `cited_untracked` 19
  - `tests\test_step_check.py`: 31 passed, 1 deselected
- 즉석 스크립트(scratch `verif-ed9t9e\`, 보고 전에 폴더째 지움)
  - `keys.py`: 키 파일 sha·수, 템플릿 대조
  - `sec.py`: 7.5.1 절 sha, 자리표시 위치
  - `gate.json`(`gate_scan` 출력), `guard.json`
  - `tools\verif`에 `__pycache__`·`.pytest_cache`가 없음을 확인했다.
- 내 규칙 위반 1건: Bash에서 `git show fda4a990:… > /dev/null`로 출력 리디렉션을 1회 썼다. 널 장치라 파일은 쓰이지 않았다.
- 메모리: `audit_pitfalls.md`에 "상수만 봉인 판정 커밋 대 자리표시 상태를 단언하는 시험 / 자리표시를 품은 고정 절 / run 전 사이드카 ≠ 측정" 항목을 더했다. `MEMORY.md` 색인도 갱신했다(Edit).
- 원본 불변: 확인 — 원본 쓰기 0회, 원본 디렉터리 쓰기 0건 (sha jp3_remedy_spec_v9_rules_draft2.md 9d41c70b…, jp3_remedy_spec_v9_rules_draft1.md 3508a2e3…, decision_log.md dbf9abdc…, compare_selection.py 3bf7225d…, SHA256SUMS 20caeb66…, impl_report_7.md d6fd290c…, common_r79_ed9.ps1 6fc57104…, step_r79_ed9.ps1 52ddfe02…, runs_l1ref.template.json f8646536…, runs_dg3.template.json 759d709c…, runs_12b.template.json 35c96753…, runs_12b_vbkn.template.json 1a2d0a32…, step_ed9.ps1 41ab1f9d…, runner_r3_c9c.ps1 c23d2342…, steps_r3_c9c.json 79d7a6c9…, step_check.py b724e8dd…, jp3_ed8_judge.py c17cec5b…, jp3_12b_judge_ed8.py c8e29f45…, jp3_tjr_judge_ed8.py 224170fc…, 디렉터리 목록 동일, ~$ 임시 파일 없음)
- 사용한 스킬: 없음
