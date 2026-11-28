# 판 9(436.9) 구현 5차 보고: 12a·12b 판정의 ed9 연결, T9″ 다시 고정, r79 단계 러너 (python-expert, 2026-11-29)

- **성격**: 판정이 아니라 구현이다. 규칙은 봉인 전이다. R3·R4 재현과 r79 단계는 띄우지 않았다(5절은 명령만).
- **근거**: decision_log 4절 끝 줄 사용자 결정(2026-11-29). 12a·12b 판정 도구에도 ed9 연결을 지금 넣어 판정 커밋 하나로 T9″를 다시 고정하고, r79 단계 러너도 함께 만든다. 봉인 상수 교체는 T9‴에서 상수만 한다.
- 나는 경로 1 작성자다. 경로 2 도구는 만들지도 열지도 않았다.

## 0. 요약
| 항목 | 결과 |
|---|---|
| **T9″(다시 고정)** | `340c362278411bb1aaa3dd1bb6f5c2267bfeb42a`. 부모는 C9″ `a756d5cc`(직계 자식)이고 판정 도구와 시험만 바꿨다. 새 worktree는 `ed9-t9d`다(잠금은 메인) |
| 첫 T9″ `1f43a1f2` | 이 커밋이 대체한다. 부모가 같고 그 변경은 모두 들어 있다. `git diff --stat 1f43a1f2 340c3622`에서 달라진 것은 12a·12b 래퍼, `jp3_ed8_judge.py` 보조 함수, 시험뿐이다. `ed9-impl` 브랜치는 `reset --soft a756d5cc`로 되돌린 뒤 한 커밋으로 다시 쌓았다. `1f43a1f2` 커밋은 잠긴 `ed9-t9c`(detached)에 남아 있다 |
| 12a·12b ed9 연결 | `jp3_tjr_judge_ed8.py`(12a)·`jp3_12b_judge_ed8.py`(12b)에 `--rule-set ed8\|ed9`(기본 ed8)와 `--design-reading`을 더했다. ed9 판독의 내용: run_commit = C9″, `_CM` 태그, r79 `d1_settings`, r79 사이드카 `{batch, d1_median}`, spec 봉인 관문. ed8 판독의 이름·문자열·키는 그대로다(시험) |
| r79 단계 러너 | `~/.claude/runners/outrigger-ed9-c9c/`에 `common_r79_ed9.ps1`, `step_r79_ed9.ps1`(l1ref·dg3·12b_vbkn0·12b_vbkn0_b4·12b_vbkn), `step_plan12b_ed9.ps1`(12b_plan)과 runs 템플릿 3개를 두었다. `ps1_lint` 종료 0 |
| `full_config` 영향 | 경로 1 판정은 `full_config`·`full_config_sha256`를 **읽지 않는다**(코드 확인, 3절). 쓰는 곳은 `las_t3_dg3.py` 하나이고, 읽는 곳은 `las_t3_judge.py`(T-3 Dg-3 판정, 판 9 경로 아님)뿐인데 그마저 비교에서 뺀다 |
| 재현 명령표 | C9″ 실행 부분은 4차 9절 그대로 유효하다. R4·x4의 worktree와 출력 이름만 새 T9″(`ed9-t9d`, `r4_340c3622`)로 바꾼다(5절) |
| 시험 | 2187개: 2154 passed, 33 skipped(pychrono 31, `X10_BASE_ROOT` 2), 실패 0. `junit_skips --critical "test_ed9_\|test_ed8_run_path\|test_ed8_gate_p80_key"` 종료 0(critical_skipped 0) |

## 1. 12a·12b 판정 도구 (T9″)
**공통 보조 함수**(`jp3_ed8_judge.py`)
- `R79_RULE_SETS = ("ed8", "ed9")`
- `split_reading_options(argv)`: `--rule-set`과 `--design-reading`을 판 7 파서보다 먼저 떼어 낸다. 잘못된 이름은 인자 오류(종료 2)다.
- `r79_reading_problems(argv, rule_set, is_design_reading, batch_of_option, *, is_judgement=True)`
  - ed9일 때 spec 봉인(`spec_problem`)을 본다. 판정일 때만이다.
  - 옵션이 가리키는 r79 run 파일마다 `las_t3_dg3` 사이드카 `<stem>.d1_switch.json`이 `{batch: <기대 배치>, d1_median: true}`인지 본다.
  - `b<j>=<경로>` 꼴 값은 경로만 읽는다.
  - ed8 판독에서는 빈 목록이다.

**12a — `jp3_tjr_judge_ed8.py`**
- `edition_8(rule_set)`: `ed7.RUN_COMMIT`을 rule_set의 run commit으로 둔다(모든 `--step-done` 검사). `ed8_identity(rule_set)`가 `_CM` 태그와, C-m 판독일 때 r79 보기의 `d1_settings` 검사를 건다(T9″ 1차 변경).
- `BATCH_OF_OPTION`: `--dg3`·`--base`·`--new`는 `ed9_12a`, `--l1-reference`·`--vbj-l1`·`--vbl-l1`·`--vbj0-l1`·`--vbl0-l1`은 `ed9_l1ref`
- ed9에서 spec이나 사이드카 문제가 있으면 판 7 래퍼의 step-record 꼴로 setting_defect 보고를 쓰고 종료 2로 끝낸다. 아무것도 판정하지 않는다.
- import에서 `jp3_ed8_gate_judge`를 뺐다(쓰는 곳이 없어짐).

**12b — `jp3_12b_judge_ed8.py`**
- `edition_8(rule_set)`: run commit, `--spec` 봉인 sha, rule 문자열, 태그를 rule_set에서 가져온다(`_reading_constants`).
  - ed8: C8, spec v8, 기존 `RULE`
  - ed9: C9″, `ED9_SPEC_SHA256`(자리표시), `RULE_ED9 = "jp3_remedy_spec_v9_rules.md 8 (T-JR-12b = edition 7 6.4, P-pred of edition 6 6.4)"`
- `BATCH_OF_OPTION`: `--vbk0`·`--vbk`·`--runs`는 `ed9_12b`, `--l1-reference`는 `ed9_l1ref`
- `four-case`는 기록이라 run commit·태그·사이드카만 보고 spec 봉인은 묻지 않는다.
- **봉인 전 ed9 `decide`는 늘 setting_defect다.** `spec_v7_is_sealed`가 거짓이다. 자리표시 sha를 가진 파일이 없기 때문이다. 12b는 봉인 뒤 단계라 의도된 동작이다. 문서 docstring에 적었다.

**시험**(새 `test_ed9_12ab_judges.py`, 13개)
- 옵션 떼기와 거부
- 사이드카(없음, 다른 배치)와 spec 관문
- 기록 모드
- 12a·12b `edition_8(ed9)` 이름과 복원(C9″ 시험 커밋, `_CM` 태그, `RULE_ED9`, 자리표시 spec)
- ed8 12b rule 문자열 불변
- r79 줄 정체성: ed9 줄은 통과하고 기록 없는 줄과 ed8 줄은 거부한다. ed8 판독에서는 ed8 줄이 통과하고 `_CM` 줄이 거부된다.
- `--design-reading` 없으면 판정 안 함(두 도구)
- ed9인데 단계 기록 commit이 C8이면 거부
- 배치 대응표 ⊂ `run_v5.ED9_R79_BATCHES`

`test_ed9_judge_tool.py` M-6 (a)의 판정 도구 목록에 두 래퍼를 더했다. 전체 실행에서 이 시험 하나가 실패해 원인을 찾은 결과이고, 고친 뒤 통과했다.

**바꾸지 않은 것**: `ED9_SPEC_SHA256`·`ED9_RULE_DOCUMENT`(T9‴ 몫), 판 7 래퍼(`jp3_tjr_judge_ed7.py`·`jp3_12b_judge_ed7.py`)

## 2. r79 단계 러너 (`C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\`)
| 파일 | sha256 | 판 8 원본 |
|---|---|---|
| `common_r79_ed9.ps1` | `869c18bcbf4324d090ccdfbc2443fe97a883e10ef18156618e966577ce6514d6` | `common_ed8.ps1`의 필요한 부분 |
| `step_r79_ed9.ps1` | `8def55bac2f69940b4f5b344e773721a0591acdbb86f47b8f43bfb71711f8d6e` | `step_l1ref_ed8.ps1`, `step9_dg3_ed8.ps1`, `step10b_vbkn0_ed8.ps1`, `step10c_vbkn_ed8.ps1` |
| `step_plan12b_ed9.ps1` | `798f3cb43171b185e0eeb2483ca1f0e1beaabb83def4ce53abe2ed7465c31366` | `step10a_plan_ed8.ps1` |
| `runs_l1ref.template.json` | `0a08b2c4…` | L1_VBN0·L1_VBN(`l1_keys_12b.txt` 167), L1a_VBN0·L1a_VBN(`l1_keys_d3c6c57e.json` 102). 판 8과 같은 P 사분면 마스크, worker 4 |
| `runs_dg3.template.json` | `a17c80c4…` | dg3_VBN 0x00FF·dg3_VBN0 0xFF00, `L2,L3`. H6 키 경로는 자리(FIXED_INPUTS `H6_SHA256`) |
| `runs_12b.template.json` | `4ce04596…` | VBKN0 b1·b2(`12b_plan_a1\x11\b<j>_keys.txt`·`b<j>_plan.json`) |
| `step_ed9.ps1`(4차, 그대로) | `41ab1f9d…` | run_v5 단계 |

**`step_r79_ed9.ps1`**
- 인자: `-Step l1ref|dg3|12b_vbkn0|12b_vbkn0_b4|12b_vbkn -Root <새 폴더> -RunsFile <json> -Commit <C9″> -Worktree <ed9-c9c>`
- 단계가 배치를 정한다: l1ref = `ed9_l1ref`, dg3 = `ed9_12a`, 12b_* = `ed9_12b`.
- run마다 `las_t3_dg3.py <wt> run <folder>\<label>.json --levels … --keys-file … --workers … --affinity …`를 띄운다.
  - 환경 변수: `R79_V5_SETTING`, `R79_T4H_DIR=<label>_t4h`, `R79_ROD_MODEL=plant_truth`, `R72_PATH=per_leg`, `LAS_T3_DG3_{LAS,K1,P3}=on`, `R79_D1_BATCH`, (12b) `R79_ROD_FAULT_PLAN`, `NUMBA_CACHE_DIR`(worktree 밖)
  - run들을 함께 띄우고 모두 끝날 때까지 기다린다.
- 단계마다 `.done`을 하나 쓴다. `step_output_problems` 꼴이고 `codes`에 `batch`·`d1_median`·run별 기록(키 파일 sha, 마스크, 명령, exit)을 남긴다.
- 시작·끝의 commit과 clean을 단언한다.
- 거부하는 입력: 설정이 VBN·VBN0·VBKN·VBKN0 밖, 키 파일 없음, 12b인데 rod fault plan 없음, label 중복
- 종료 코드: 0 완료, 2 출력 있음, 3 정체성·인자·입력, 4 run 실패(`<Step>.failed.json`, `.done` 없음)

**`step_plan12b_ed9.ps1`**
- 판 8 10a와 같은 `jp3_12b_plan.py --edition 8`을 C9″에서 돈다(판 9 팔 이름 VBKN0·VBKN은 판 8과 같다).
- `.done` codes에 `selection_sha256`을 남긴다. 12b 판정이 `selection.json`을 이 값과 대조한다.
- scan 입력은 인자로 받는다. 초안 8절 스캔 범위에 따라 판 9 출력(`ed9_design\r3_runs*`, 판 9 4~8단계 출력)을 `-ScanRequired`에 더한다.

**확인한 것**(실행 없음, 거부 경로만)
- 틀린 commit → 종료 3이고 폴더를 만들지 않음
- 자리표시 키 경로 → 종료 3
- 12b인데 plan 없음 → 종료 3
- `ps1_lint` 4파일 종료 0

**한계**
- 판 8 러너가 하던 일 가운데 일부는 넣지 않았다: `jp3_run_identity.py wrap` 사이드카, 단계 선후 강제(`Initialize-Ed8Step` 선행 `.done`), 마스크 코어 검사, 진행 파일.
- 판정 쪽 대조는 `las_t3_dg3` 사이드카, `.done`, r79 meta `git_head`로 한다.
- 실제 r79 단계 1회 건식 실행은 하지 않았다(위임 필요).

## 3. 확인 필요 2의 영향: `full_config`
코드 검색(ed9-impl, `*.py`·`*.ps1`; `04_scripts\04_hydraulic\coupled`, `04_scripts\03_control`, `03_src`, `05_tests`, `prelaunch_j9`):
- 쓰는 곳: `las_t3_dg3.py`(`controller_settings_with_full_config`, 96~113행)
- 읽는 곳: `las_t3_judge.py`(T-3 Dg-3, 판 4~5 도구)뿐이다. 거기서도 `DG3_IGNORED_SETTING_PREFIXES = ("liftoff_approach_slow", "full_config")`(97행)로 비교에서 뺀다. 그 밖에는 `test_las_t3.py` 합성 줄뿐이다.
- 판 8·9 판정 도구(`jp3_ed8_judge`·`jp3_ed8_gate_judge`·`jp3_tjr_judge_ed8`·`jp3_12b_judge_ed8`·`jp3_ed7_judge` 등)와 `03_src`, `05_tests`, `prelaunch_j9` 아래에는 `full_config`가 없다.
- `controller_settings`를 읽는 경로 1 도구(`h6_judge_4368.py`의 `EXTEND_START_SETTING`, `las_t3*.py`)는 개별 설정 키만 읽는다.
- **결론**: C9 이후 C-m 끔 r79 줄의 `full_config`에 생긴 새 필드는 경로 1 판정에 영향이 없다(코드 확인). 경로 2는 확인하지 않았다(열지 않음).

## 4. 검증
| 명령 | 결과 |
|---|---|
| `ed9-impl`(T9″ `340c3622`), dynamics-dev `python.exe -m pytest -q -p no:cacheprovider -rs --junitxml`. 대상: `test_ed7_*`·`test_ed8_*`·`test_ed9_*`·`test_v5_*`·`test_r79_*`·`test_x10_*`·`test_jp3_rev6`·`test_jp3_prelaunch_audit2`·`test_jp3_ed5_prelaunch_fix`·`test_jp3_addendum_4a8`·`test_jp3_addendum_4a4`·`test_jp3_12b*`·`test_jp3_tjr*`·`test_ed6_*` | 종료 0. 2154 passed, 33 skipped(pychrono 31, `test_x10_rod_fault.py:747` `X10_BASE_ROOT` 2, 모두 기존), xfail 0, 30분 22초 |
| `junit_skips.py junit_t9d.xml --critical "test_ed9_\|test_ed8_run_path\|test_ed8_gate_p80_key"` | 종료 0. tests 2187, critical_skipped 0, error 0, warning 0, info 33 |
| 그 전 판정 관련 32파일 실행(커밋 전) | 1697 passed, 1 failed → M-6 (a) 목록에 두 래퍼가 빠진 것이 원인이라 고쳤다 → 위 전체 실행에서 통과 |
| ruff(프로젝트 설정) 변경 파일 | 통과 |
| `ps1_lint` 러너 4파일 | 종료 0 |

- 커버리지는 재지 않았다.
- 검증 산출물: `d1_prerun\phase5_checks\junit_t9d.xml`(`f7fc6aae…`), `skips_t9d.json`(`34327f41…`)
- 끝난 뒤 `ed9-impl`·`ed9-c9c`·`ed9-t9d` 모두 `status --porcelain --ignored` 0줄이다. 시험이 만든 `__pycache__` 11폴더는 git이 나열한 것만 지웠다.

## 5. 재현 명령표 정정본 (4차 9절 기준, 띄우지 않음)
- **C9″ 실행 부분은 그대로 유효하다.** C9″ `a756d5cc`·`ed9-c9c`는 바뀌지 않았다. 해당 단계: 1 R3a, 2 R3b, 3 R3c, 4 스캔, 5 대조 c1~c9, 6 재현 대조 x1~x3. 건수도 4차 6절 그대로다(678 / 339 / 339 / 7 / 100, R3c 59 × 3).
- **바뀌는 것은 R4(7)와 x4(8)뿐이다.**
  - `$WTJ` = `C:\workspace\outrigger_control\.claude\worktrees\ed9-t9d`(T9″ `340c362278411bb1aaa3dd1bb6f5c2267bfeb42a`)
  - 7 R4: `$WTJ`에서 `& $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading --keys $K --grid-keys $J\ed6_design\keys\confirm_b_grid192.json --grid-root C:\workspace\outrigger_control --v0-rows $R\r3b_on_a756d5cc\ho_v0_a1\ed9_heldout_v0.jsonl --step-done $R\r3b_on_a756d5cc\ho_v0.done --v0-rows …\ho_aa2_a1\ed9_heldout_aa2.jsonl --step-done …\ho_aa2.done --v0-rows …\ho_aa3_a1\ed9_heldout_aa3.jsonl --step-done …\ho_aa3.done --same-shape-rows …\same_shape_a1\ed9_heldout_same_shape.jsonl --same-shape-step-done …\same_shape.done --out $R\r4_340c3622\ho_k_selection.json`
  - 8 x4: `$CS --reference $O\r4_c79b009a\ho_k_selection.json --new $R\r4_340c3622\ho_k_selection.json --expect-status frozen --out $R\cmp\x4.json` → 기대 identical(입력 job 1363)
- stage5 판정 코드는 첫 T9″·T9′와 같다(이번 변경은 cases·l1ref·t8·12a·12b 경로와 보조 함수뿐). 그래서 x4 기대값은 4차와 같다.
- 출력 루트는 `ed9_design\r3_runs_c9c\`, 순차 0xFFFF·worker 8, 약 2.5시간이다. 시작 직전 `status.py`를 본다.
- 봉인 뒤 r79 단계(참고, 띄우지 않음)
  - `& $Pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\step_r79_ed9.ps1 -Step l1ref -Root <판 9 단계 루트> -RunsFile <runs_l1ref.template.json을 확정한 사본> -Commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb -Worktree C:\workspace\outrigger_control\.claude\worktrees\ed9-c9c`
  - dg3: H6 경로를 채운 runs 파일
  - 12b: `step_plan12b_ed9.ps1` → `step_r79_ed9.ps1 -Step 12b_vbkn0` → T9″ `decide`(봉인 뒤) → `-Step 12b_vbkn`
  - 판정: `jp3_tjr_judge_ed8.py … --rule-set ed9`, `jp3_12b_judge_ed8.py … --rule-set ed9`

## 6. 동작·공개 API 변경
- **판정(T9″ 다시 고정)**
  - 12a·12b 래퍼에 `--rule-set`·`--design-reading`이 생겼다(기본 ed8, ed8 출력 불변).
  - `jp3_ed8_judge`에 `split_reading_options`·`r79_reading_problems`·`R79_RULE_SETS`가 생겼다.
  - `edition_8()`가 선택 인자 `rule_set`을 받는다(두 래퍼).
  - 12b `run_four_case`·`four_case_inputs_and_record`·`load_blocks`가 선택 인자 `rule_set`을 받는다.
- **커밋 이력**: 첫 T9″ `1f43a1f2`는 브랜치에서 빠졌다(대체). `ed9-t9c` worktree는 그 커밋을 가리킨다.
- **러너**: 새 파일 6개. 기존 `step_r3.ps1`·`step_ed9.ps1`은 그대로다.

## 7. 확인 필요
1. **초안 11.2 문면**(사용자 결정대로 수정 예정): "T9″ = `340c3622`(판정 도구 변경 포함, Q9-1 (a) 예외로 감사) → T9‴ = `ED9_SPEC_SHA256`·`ED9_RULE_DOCUMENT` 상수만"
   - T9‴ 범위 확인 대상: `jp3_ed8_judge.py`의 두 상수
   - 12b `RULE_ED9` 문자열(`jp3_12b_judge_ed8.py`)도 문서 이름을 담는다. 봉인 파일 이름이 `jp3_remedy_spec_v9_rules.md`가 아니면 이 문자열도 바꿔야 한다. 그러면 T9‴ 대상은 상수 셋이다.
   - 관련 위치: 규칙 문서 `jp3_remedy_spec_v9_rules_draft.md` 337~340행 ↔ 도구 `jp3_ed8_judge.py` `ED9_SPEC_SHA256`·`ED9_RULE_DOCUMENT`, `jp3_12b_judge_ed8.py` `RULE_ED9`
2. **`ed9-t9c`(첫 T9″, 잠김)를 없앨지**: 판정에는 쓰지 않는다. 대체 사실은 이 보고와 커밋 메시지에 있다.
3. **r79 러너가 판 8 러너보다 줄인 범위**(2절 한계): 단계 선후 강제와 `jp3_run_identity` 사이드카가 판 9 규칙에서 필요한지 정해야 한다.

## 위임 필요
- **verif-protocol-auditor**: T9″ `340c3622` 감사(12a·12b ed9 연결, "상수만" 예외, T9‴ 범위, 사이드카·spec 관문), r79 러너, 5절 정정
- **compute-scheduler-expert**: 5절 순차 실행 배치. 봉인 뒤 r79 단계의 마스크·동시성(판 8은 P 사분면 4·2·2개 병렬)
- **python-expert(이 에이전트, 다음 차례)**: r79 단계 1회 건식 실행. 예: l1ref 1키 runs 파일로 `step_r79_ed9.ps1`을 scratch 루트에서 돌리고, `.done`을 T9″ `l1ref --rule-set ed9 --design-reading`이 받아들이는지 끝까지 확인한다. 실행 승인이 필요하다.

## 공개(실제 행위)
- **Read**
  - decision_log 2026-11-29 줄(scratch에 뽑아서)
  - `jp3_tjr_judge_ed8.py`, `jp3_12b_judge_ed8.py`, `jp3_tjr_judge_ed7.py`, `jp3_12b_judge_ed7.py`
  - 판 8 단계 ps1: `step10a_plan_ed8`, `step10c_vbkn_ed8`, 그리고 4차 때 읽은 것들
  - `las_t3_judge.py` 90~109행, 시험 `test_ed8_judge.py` 470~550행
- **Grep**: 코드 경로를 지정했다(3절). 블라인드 경로·`j9_runs`·경로 2 자료는 범위에서 뺐다.
- **Bash**: git 짧은 명령, `worktree add` 1회. 파이프·heredoc은 쓰지 않았다.
- **git**: `ed9-impl`에서 `reset --soft a756d5cc` 뒤 커밋 1개. 새 worktree `ed9-t9d`.
- **쓰기**
  - 러너 폴더 파일 6개
  - `d1_prerun\phase5_checks\` 2개
  - 시험 파일 1개(새), 판정 파일 4개 수정
- **실행**: 러너 거부 경로 3회(아무 run도 띄우지 않음), 시험
- **지운 것**: `ed9-impl` `__pycache__` 11폴더(git 나열분만), 내 scratch 하위 폴더 `python-ed9impl\`·`python-ed9impl-skips\`
- **열지 않은 것**: `j9_runs` 내용, `judge_smoke_*`, `scan_d1_step.json` 값, P8-2 경로 2 자료
- **프로세스**: 종료한 것 없음. 내 pytest PID 49620·33608만 기다렸다.

사용한 스킬: 없음
