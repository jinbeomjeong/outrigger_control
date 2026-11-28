# 판 9(436.9) 구현 7차 보고: 감사 audit_c9c 처리 (python-expert, 2026-11-29)

- **성격**: 판정이 아니라 구현이다. 봉인 전이다. R3·R4 재현과 r79 단계는 띄우지 않았다.
- **근거**
  - `ed9_design\audit_c9c\report.md` 전체
  - decision_log "감사 `audit_c9c` 처리 결정" 줄
  - 초안 1 `jp3_remedy_spec_v9_rules_draft1.md` 10·12절(l1ref 행)
- 나는 경로 1 작성자다. 경로 2 도구는 만들지 않았다.

## 0. 요약
| 항목 | 결과 |
|---|---|
| B-1 | `compare_selection.py --expect-run-commit-change <참조 40자> <새 40자>`를 더했다. 두 보고의 `run_commit`이 정확히 그 둘일 때만 그 키를 뺀다. 아니면 differs이고, 짧은 커밋은 인자 오류(종료 2)다. 합성 8/8. 수정 전 사본은 `scripts\history\compare_selection_eae27b4f.py`에 있다 |
| M-5·M-6 → **T9″(세 번째)** | `fda4a990073e0cd9b43f3c8336593e43c314fb7a`. C9″ `a756d5cc`의 직계 자식이고 판정 도구·시험만 바꿨다. worktree `ed9-t9e`(잠금은 메인). `340c3622`(`ed9-t9d`)는 그대로 둔다 |
| M-5 | 12a·12b ed9 보고에 `rule_set`·`run_commit`·`spec_sha256`·`design_reading`(켰을 때만) 표지를 단다. ed8 판독은 아무것도 더하지 않는다(바이트 불변 시험). `RULE_ED9`는 `ED9_RULE_DOCUMENT`에서 만든다. 그래서 T9‴ 대상 상수는 `ED9_SPEC_SHA256`·`ED9_RULE_DOCUMENT` 둘이다 |
| M-6(판정) | l1ref ed9에서 run마다 줄 수·키 집합(중복 없음)·`meta.keys_file` sha가 고정 키 파일과 같아야 한다. **다르면 `setting_defect`**, 키 파일을 주지 않으면 판정 불가다(근거 3절) |
| 러너 | M-3 `-DecisionFile`/`-DecisionSha256`, M-4 사후 점검, M-6 키 sha·기대 수, `.done`의 run 환경 표, R-4 시작 예외 → 종료 3(시작된 자식은 기다린 뒤). 수정 전 사본은 `runners\outrigger-ed9-c9c\history\`. `ps1_lint` 종료 0. 거부 경로 15/15 |
| M-2 | `tools/verif/step_check.py --form step_ed9`. 시험 11건을 더했고 README·docs·CHANGELOG를 갱신했다. verif 638 passed / 1 skipped / 2 deselected. 실제 C9′ R3 `.done` 10개로 확인: 기본 꼴 40 findings, `step_ed9` 꼴 0 |
| 시험(T9″) | 2197개: 2164 passed, 33 skipped(pychrono 31, `X10_BASE_ROOT` 2), 실패 0. `junit_skips --critical "test_ed9_\|test_ed8_run_path\|test_ed8_gate_p80_key"` 종료 0 |
| 재현 명령표 | 6절. R4는 `ed9-t9e`·출력 `r4_fda4a990`로, x4에는 `--expect-run-commit-change`를 더한다 |

## 1. B-1: `compare_selection.py`
- 수정 전 sha `eae27b4f…`, 수정 후 `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`
- 새 함수 `run_commit_change`
  - 인자가 없으면 `run_commit`도 다른 키처럼 비교한다.
  - 인자가 있으면 (참조, 새)가 정확히 그 쌍일 때만 `run_commit`을 뺀다(보고 `excluded_keys`에 기록).
  - 다른 쌍(바뀌지 않음, 거꾸로, 한쪽 없음)은 `run_commit_problem`을 기록하고 differs다.
- 보고 키 추가: `expect_run_commit_change`, `run_commit_problem`
- 합성 확인 8/8(`phase7_checks\check_b1.py`)
  - 인자 없으면 differs(경로 `run_commit`)
  - 기대 변경이면 identical
  - 변경 없음·거꾸로·참조 없음 → differs
  - 다른 키가 다르면 인자가 있어도 differs
  - 8자 커밋 → 종료 2
  - 같은 커밋·인자 없음 → identical
- R4(`r4_c79b009a`) 자기 대조 → identical, 입력 job 1363

## 2. T9″ `fda4a990` (M-5·M-6)
- `git diff --stat 340c3622 fda4a990`: `jp3_12b_judge_ed8.py`, `jp3_ed8_judge.py`, `jp3_tjr_judge_ed8.py`, 시험 2개
- `ed9-impl` 브랜치는 `reset --soft a756d5cc` 뒤 커밋 하나로 다시 쌓았다. 직계 자식이다.

**M-5 표지**
- `jp3_ed8_judge.reading_markers(rule_set, is_design)`: ed8이면 `{}`, ed9이면 `rule_set`·`run_commit`·`spec_sha256`, 켰을 때만 `design_reading: true`
- 12a `jp3_tjr_judge_ed8.marked_reports`
  - 판 7 래퍼의 `edition_7`을 그 실행 동안만 감싸 `tjr._run`이 돌려주는 보고에 표지를 넣는다.
  - 판정 전 중단 보고에도 넣는다.
- 12b `jp3_12b_judge_ed8.marked_reports`
  - `jp3_12b_judge._write_new`가 쓰는 모든 문서(명령 기록·`Stop` 기록)에 표지를 넣는다.
  - `four-case` 기록과 판정 전 중단 보고에도 넣는다.
- 표지가 없는 곳(공개): 판 7 래퍼 자신의 step-record 중단 보고, 도구 오류 보고
- `RULE_ED9 = f"{ed8.ED9_RULE_DOCUMENT} 8 (T-JR-12b = edition 7 6.4, P-pred of edition 6 6.4)"`

**M-6 l1ref 키 점검**(`l1_key_check`)
- 새 인자 `l1ref --l1-keys-12b <l1_keys_12b.txt> --l1-keys-12a <l1_keys_d3c6c57e.json>`
- 고정 sha `L1_KEY_FILE_SHA256`: `9f815533c0deb44925134465fe90e0f508c1819ae2c4c34bf4f3b651b6a63ca5` / `eea8ed0d5f3aa79ecb5cf1cb892fa82f7d4bac780f8b3b17dbd069200765c6af`. `common_ed8.ps1` 입력 sha이고 실제 파일과 같음을 시험한다.
- 키 수: 167 / 102
- 대응: L1_VBN0·L1_VBN → 12b 파일, L1a_* → 12a 파일
- run마다 보는 것: 줄 수 = 키 수, 키 집합 같음(`cand=…#` 접두를 뗌), 중복 0, `meta.keys_file.sha256` = 고정 sha
- 보고 `l1_key_check`에 남는 것: 파일별 키 수, run별 결과(수·참거짓만), `problems`, `missing`

**시험**
- `test_ed9_12ab_judges.py` +6
  - 두 판독의 표지
  - `RULE_ED9` 파생
  - 12a `_run`·12b `_write_new` 표지와 ed8 무표지·복원
  - 중단 보고 표지
- `test_ed9_stage4_judges.py`
  - 기존 l1ref 시험을 키 파일 고정으로 바꿨다(합성 키 파일을 고정 sha로 monkeypatch).
  - +5: 한 줄 모자람, `meta` sha 다름, 키 파일 없음, 키 파일 sha 다름, 실제 파일 고정·키 수

## 3. M-6 l1ref 불일치를 무엇으로 내나 (문면 대조)
- **`setting_defect`로 구현했다.** failed도 stop도 아니다.
- 근거
  - 초안 1 12절 l1ref 행은 "판정(관문) | 다르면 멈춤"이다.
  - 4절 4단계의 멈춤은 "실패·`setting_defect`·판정 불가면 멈추고 묻는다"이다.
  - 10절은 "목록 밖 문제는 입력 결함(`setting_defect`)"이고, 같은 꼴의 census V0 재실행 개수·키 검사도 `setting_defect`다(5절).
  - 줄 수·키 집합이 다르다는 것은 run이 계획한 키를 돌지 않았다는 입력 결함이다. 그래서 판정 실패(failed)로 세지 않는다.
  - `stop`은 5단계 선택 상태라 l1ref에는 맞지 않는다.
- 키 파일을 주지 않으면 not_judgeable이다(10절 "계산되지 않은 판정 항목 = 판정 불가").
- 둘 다 4단계 멈춤이므로 "다르면 멈춤"과 맞는다.

## 4. 러너 (`C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\`)
| 파일 | 전 → 후 sha256 | 바뀐 것 |
|---|---|---|
| `common_r79_ed9.ps1` | `869c18bc…` → `6fc5710492aae77aa177f5d4ef735a082433e55640ef86d3129e220b6d01f04f` | `Assert-RunsFile`, `Read-DecisionRecord`, `Get-R79OutputProblems`, `Complete-R79Step` 사후 점검(아래). 머리 주석에 종료 3·4 뜻과 M-2 안내 |
| `step_r79_ed9.ps1` | `8def55ba…` → `52ddfe0290e67ea4af51a577345ce7df7fd84c96914df848d867786cb5a4e218` | 아래 |
| `runs_l1ref.template.json` | → `f8646536…` | `keys_sha256`·`expected_keys`(실제 값 167·102) |
| `runs_dg3.template.json` | → `759d709c…` | `expected_keys 135`, sha는 자리(14절 기입 대기) |
| `runs_12b.template.json` | → `35c96753…` | sha·수 자리 |
| `runs_12b_vbkn.template.json`(새) | `1a2d0a32…` | VBKN_b1·b2 |
| `step_ed9.ps1`·`step_plan12b_ed9.ps1` | 그대로(`41ab1f9d…`·`798f3cb4…`) | R3 재현 러너가 쓰는 `step_ed9.ps1`은 바꾸지 않았다 |

`step_r79_ed9.ps1`에서 바뀐 것
- **M-3**: `-DecisionFile`·`-DecisionSha256`
  - `12b_vbkn`에는 필수이고 status `decided`여야 한다. `12b_vbkn0_b4`도 필수이고 status `needs_b4`여야 한다. 다른 단계에 주면 거부한다.
  - sha 다름, 없음, 다른 status, run label 블록 ≠ decision blocks는 모두 종료 3이다.
  - `.done` codes `decision`에 경로·sha·status·blocks·파일 시각을 남긴다.
- **M-4**: `Complete-R79Step`이 run마다 `meta.n_errors == 0`과 사이드카 `{batch, d1_median: true}`를 읽는다. 어긋나면 `<Step>.failed.json`을 쓰고 종료 4로 끝나며 `.done`은 쓰지 않는다. `.done`의 `d1_median`은 이 점검 뒤에만 true가 된다.
- **M-6**: runs 파일의 `keys_sha256`·`expected_keys`가 필수다. 시작 전에 키 파일 sha·키 수(json `results` 또는 비지 않은 줄)를 대조하고, 다르면 종료 3이다.
- **환경 기록**: `.done` `codes.runs[].environment`(run별 변수 표)
- **R-4**: `Start-Process` 예외는 `$StartError`로 받는다. 이미 시작된 run을 모두 기다린 뒤 `.failed.json`을 쓰고 종료 3으로 끝낸다.
  - `Wait-Process` 시간 제한은 넣지 않았다(감사 기록 그대로, 확인 필요 2).

거부 경로 확인(`phase7_checks\runner_checks.ps1`, run은 하나도 띄우지 않음): 15/15
- l1ref 템플릿은 키 sha·수를 통과한 뒤 정체성에서 멈춤(3)
- 키 sha 다름(3), 키 수 다름(3)
- l1ref에 decision을 주면 거부(3)
- 12b_vbkn: decision 없음, sha 다름, needs_b4, 블록 불일치(각 3)
- 12b_vbkn: decision을 받아들인 뒤 정체성에서 멈춤(3)
- 기존 단계 폴더(2)
- 사후 점검 5꼴: 정상 0, n_errors 1, 사이드카 없음, 다른 배치, meta 없음(각 1)
- `ed9-c9c`의 `status --ignored`는 실행 뒤에도 0줄이다.

## 5. M-2: `tools/verif/step_check.py --form step_ed9`(소유 도구)
- 수정 전 사본: `d1_prerun\phase7_checks\history_tools\`(`step_check_6fa2a6c1.py`, 시험·문서 사본)
- **수정 후 sha**

  | 파일 | sha256 |
  |---|---|
  | `step_check.py` | `b724e8dd…` |
  | `tests\test_step_check.py` | `08daf481…` |
  | `docs\step_check.md` | `7ea81cae…` |
  | `README.md` | `4e4e3b1e…` |
  | `CHANGELOG.md` | `4afb5180…` |

- **`step_ed9` 꼴에서 바뀌는 것**
  - 다음 셋은 발견으로 내지 않는다: `step_record_missing`, 키가 없는 `src_tree_invalid`, 키가 없는 `previous_attempts_invalid`. 값이 있는데 틀리면 그대로 발견이다.
  - 시각 순서는 `identity_start` ≤ `started` ≤ `identity_end` ≤ `done`이다.
  - 나머지 분류와 기본 꼴 `runsteps`는 그대로다. 끝줄과 보고에 `form` 키를 더했다.
- **시험**
  - 11건 추가: 기본 꼴이면 4분류이고 이 꼴이면 0, 이 꼴에서도 남는 9분류, 잘못된 `--form` → 2
  - verif 전체: 641개 중 638 passed, 1 skipped(J4a, 예전부터), 2 deselected(`j9_runs` 실데이터를 읽는 `test_step_check::test_real_stage5_done_files`·`test_output_count::test_real_stage5_output_291_items_for_339_slots`, 열람 금지 지시 때문에 뺐다), 181 s
  - `smoke.py`는 돌리지 않았다.
- **실제 확인**(C9′ R3 `.done` 10개, `r3_runs\r3a_off_15d3a4a4`·`r3b_on_15d3a4a4`, 기록만 읽음)
  - 기본 꼴: 종료 1, 40 findings(`src_tree_invalid` 20, `step_record_missing` 10, `previous_attempts_invalid` 10). decision_log의 "40 findings"와 같다.
  - `--form step_ed9`: 종료 0, steps_ok 10

## 6. 재현 명령표 정정 (구현 4차 9절·5차 5절 기준)
- **바꾸지 않는 것**: C9″ 실행 부분 전부. R3a·R3b·R3c·스캔·c1~c9·x1~x3, 러너 `runner_r3_c9c.ps1`(`c23d2342…`)과 `steps_r3_c9c.json`(`79d7a6c9…`). `step_ed9.ps1`이 바뀌지 않았기 때문이다.
- **추가(M-2 해소)**: 단계마다 `& $PyD -I -B C:\Users\jinbeom\.claude\tools\verif\step_check.py "$R\<루트>\*.done" --form step_ed9 --expect-commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb`. 종료 0을 확인하고 결과 파일을 남긴다.
- **7 R4**
  - 실행 위치: `$WTJ` = `C:\workspace\outrigger_control\.claude\worktrees\ed9-t9e`(T9″ `fda4a990073e0cd9b43f3c8336593e43c314fb7a`)
  - 명령: `& $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading --keys $K --grid-keys $J\ed6_design\keys\confirm_b_grid192.json --grid-root C:\workspace\outrigger_control --v0-rows $R\r3b_on_a756d5cc\ho_v0_a1\ed9_heldout_v0.jsonl --step-done $R\r3b_on_a756d5cc\ho_v0.done --v0-rows …\ho_aa2_a1\ed9_heldout_aa2.jsonl --step-done …\ho_aa2.done --v0-rows …\ho_aa3_a1\ed9_heldout_aa3.jsonl --step-done …\ho_aa3.done --same-shape-rows …\same_shape_a1\ed9_heldout_same_shape.jsonl --same-shape-step-done …\same_shape.done --out $R\r4_fda4a990\ho_k_selection.json`
- **8 x4**
  - 명령: `& $PyD -I -B $P\scripts\compare_selection.py --reference $O\r4_c79b009a\ho_k_selection.json --new $R\r4_fda4a990\ho_k_selection.json --expect-status frozen --expect-run-commit-change 15d3a4a4f0d3244c242e98856d2228160d090b2d a756d5cc0d3656bc3fde6eabe9a33903310dcecb --out $R\cmp\x4.json`
  - 기대: identical(입력 job 1363)
  - `compare_selection.py` sha가 `3bf7225d…`로 바뀌었다. 초안 1 12.1 도구 칸(`eae27b4f…`)도 고쳐야 한다(확인 필요 1).
- stage5 판정 코드는 T9′·`340c3622`와 같다. 이번 변경은 12a·12b 표지와 l1ref뿐이다. 그래서 x4 기대값은 그대로다.

## 7. 동작·공개 API 변경
- **판정(T9″ `fda4a990`)**
  - 12a·12b ed9 보고에 표지 키가 생겼다.
  - l1ref ed9는 새 인자 둘이 필요하다. 없으면 판정 불가다.
  - 함수 `reading_markers`, `l1_key_check`, `L1_KEY_FILE_SHA256` 등이 생겼다.
  - `_stop_before_judging`이 `markers` 인자를 받고, `run_four_case`가 `markers`를 받는다.
- **도구**
  - `compare_selection --expect-run-commit-change`
  - `step_check --form`(요약 `form` 키 추가)
- **러너**
  - runs 파일에 `keys_sha256`·`expected_keys`가 필수가 됐다(옛 runs 파일은 종료 3).
  - 12b_vbkn·12b_vbkn0_b4에는 decision이 필수다.
  - 사후 점검에 걸리면 종료 4다.

## 8. 확인 필요
1. **초안 1 문면 반영**(규칙 작성자·메인)
   - 7.5.1 5: x4의 `--expect-run-commit-change C9′ C9″`
   - 12.1 도구 칸: `compare_selection.py` sha `3bf7225d…`
   - 11.2: T9″ = `fda4a990`, T9‴ 대상 상수 둘(`ED9_SPEC_SHA256`, `ED9_RULE_DOCUMENT`)
   - 12절 l1ref 행: 불일치 = `setting_defect`, 키 파일 없음 = 판정 불가, 인자 `--l1-keys-12b/12a`
   - 11.1: 단계마다 `step_check --form step_ed9`
2. **R-4 `Wait-Process` 시간 제한**: 넣지 않았다. 판 8 러너도 넣지 않았다. 필요하면 단계별 상한을 정해 달라.
3. **R-2(사이드카 검사의 옵션 토큰 한계)**: 손대지 않았다(기록 항목). 판정 명령을 띄어쓰기 꼴로 고정하는 문면을 권한다.
4. **`340c3622`(`ed9-t9d`)와 `1f43a1f2`(`ed9-t9c`)**: 둘 다 대체됐고 남겨 둔다(지시대로).

## 위임 필요
- **verif-protocol-auditor**: T9″ `fda4a990`(M-5·M-6, "상수만" 예외), `compare_selection` B-1, 러너 M-3·M-4·M-6·R-4, `step_check --form step_ed9`, 6절 정정 재감사
- **control-expert(규칙 작성자)**: 확인 필요 1~3

## 공개(실제 행위)
- **Read**
  - 감사 보고 전체
  - decision_log 해당 줄(scratch에 뽑아서)
  - 초안 1 멈춤 관련 줄(scratch에 뽑아서)과 Grep 줄
  - 판정 코드 `jp3_tjr_judge.py` 1852-1877행, `jp3_12b_judge.py` 1512-1533행
  - `step_check.py`·시험·문서, verif README·CHANGELOG 일부
  - 러너 파일
- **Grep**: 코드·문서 경로 지정. `tools/verif/tests`에서 `j9_runs`를 문자열로 검색해 실데이터 시험을 찾았다(내용은 열지 않음).
- **실행**
  - verif 시험 1회를 31개 시험 뒤에 내 PID 138788로 중단했다. `j9_runs` 실데이터 시험 2건을 빼고 다시 돌리기 위해서다. 그 31개는 알파벳 앞쪽 파일이라 두 실데이터 시험 전이다.
  - 처음 띄운 `Start-Job`은 도구 호출이 끝나며 함께 사라졌다(실행 안 됨). 그 뒤 백그라운드 PowerShell로 다시 돌렸다.
  - `step_check`로 C9′ R3 `.done` 10개를 읽었다(정체성 기록).
  - `compare_selection`으로 R4 자기 대조를 했다(건수만).
- **쓰기**
  - 커밋 1개(`ed9-impl`, `reset --soft` 뒤), worktree `ed9-t9e`
  - `d1_prerun\scripts\compare_selection.py`와 `history\` 1개
  - `phase7_checks\` 7개와 `history_tools\` 3개
  - 러너 폴더: 4개 수정, 템플릿 1개 새로, `history\` 2개
  - verif: 5개 수정
- **지운 것**: `ed9-impl` `__pycache__` 11폴더(git 나열분), 내 scratch 하위 폴더 2개
- **열지 않은 것**: `j9_runs` 내용, `judge_smoke_*`, `scan_d1_step.json` 값, P8-2 경로 2 자료
- **Bash**: 쓰지 않았다.

사용한 스킬: 없음
