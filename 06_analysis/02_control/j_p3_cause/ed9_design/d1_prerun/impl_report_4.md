# 판 9(436.9) 구현 4차 보고 — Q9-1 (a): C9″·T9″, Y9 도구, C9″ 재현 명령표 (python-expert, 2026-11-28)

- **성격**: 판정이 아니라 구현이다. 규칙은 봉인 전이고 규칙 문서는 쓰지 않았다. R3·R4 재현 실행은 띄우지 않았다(9절은 명령만).
- **근거**
  - `jp3_remedy_spec_v9_rules_draft.md`: 머리말 요청 밖 추가 1~3, 8·11·12절, 15절 Q9-1, 16절 Y9-1~Y9-6
  - decision_log 4절 끝 "판 9 규칙 초안 0" 줄: Q9-1 (a), Q9-2 승계, Q9-4 경로 2 재실행
- **경로 구분**: 나는 경로 1 작성자다. 경로 2(P9-2 두 번째 경로) 도구는 만들지 않았고 열지도 않았다.

## 0. 요약
| 항목 | 결과 |
|---|---|
| C9″ (실행 경로) | `a756d5cc0d3656bc3fde6eabe9a33903310dcecb`, worktree `ed9-c9c`(잠금은 메인). r79 경로(`las_t3_dg3.py` → `r79_L3L4_final.py` → `r79_sensor_screen.run_job`)에 C-m 배치 스위치를 넣었다. 방식은 C9′와 같다: worker 설치, 설정에서 붙는 `_CM` 태그, run 뒤 관문, soil 관문. 새 r79 배치 `ed9_12a`·`ed9_12b`·`ed9_l1ref`를 `D1_MEDIAN_BATCHES`에 넣었다 |
| 12a 입력 확인 | **`ed9_t8` 줄이 아니다.** 판 8 12a(`step9_dg3_ed8.ps1`)는 `las_t3_dg3.py run --levels L2,L3 --keys-file <H6 135키>`(VBN·VBN0, `R79_ROD_MODEL=plant_truth`)로 도는 r79 경로다. 그래서 12a도 r79 배치 `ed9_12a`로 묶었다. 초안 머리말 2의 docstring 단서(`run_v5.py` "VBN0 … (T8, 12a)")는 12a의 설정 이름을 말할 뿐이고, 입력 배치를 가리키지 않는다 |
| 실행 경로 불변 시험 | C8 → C9″ 실행 경로 변경은 **7파일**(C9′의 5파일 + `las_t3_dg3.py` + `r79_sensor_screen.py`). C9′ → C9″는 **3파일**(`run_v5.py` + 그 둘). 시험 두 개로 고정했다 |
| T9″ (C9″의 자식, 판정 도구만) | `1f43a1f226a4e19533a0be1aef75a37b58f955d5`, worktree `ed9-t9c`(잠금은 메인). `cases`·`l1ref`·게이트 `t8`에 ed9 규칙 집합을 연결했다(run_commit = C9″, `_CM` 정체성, `d1_settings`, 배치 사이드카, spec 봉인 관문). `ED9_SPEC_SHA256`·`ED9_RULE_DOCUMENT` 자리는 그대로 두었다 |
| Y9-1 | T9″ 밖 별도 산출물로 두었다(초안 머리말 3·16절 문장대로): `d1_prerun\scripts\compare_identity.py --expect-switch same`, 새 `compare_selection.py`(`ho_k_selection` 두 개 대조) |
| Y9-3 | `scan_d1_step_rows.py`: 0줄이거나 오류 줄이 있으면 종료 1 |
| Y9-5 | 새 단계 러너 `~/.claude/runners/outrigger-ed9-c9c/step_ed9.ps1`. `-P3HashSource`를 받고, 종료 코드 뜻을 나눴다(2 출력 있음, 3 정체성·인자, 4 run_v5 실패). 옛 `step_r3.ps1`은 고치지 않았다 |
| Y9-4·Y9-6 | 하지 않았다(선택 항목, 10절) |
| 시험 | 1922개: 1889 passed, 33 skipped(pychrono 없음 31, `X10_BASE_ROOT` 미설정 2), 실패 0. `junit_skips --critical "test_ed9_\|test_ed8_run_path\|test_ed8_gate_p80_key"` 종료 0(critical_skipped 0) |
| `--list` @C9″ | 678 / 339 / 339 / 7 / 100(끔·켬 같음), ed9_keys 1043·339, ed9_t8 44, ed9_cases 10. aa2를 `--jobs-file` 없이 돌리면 종료 2. 전후 HEAD는 C9″이고 `status --ignored`는 0줄이다. l1ref 키는 167·102이고 키 문제 0이다(r79 건식) |

## 1. 커밋과 worktree
| 이름 | ref | 내용 | 잠금 |
|---|---|---|---|
| `ed9-impl` | 브랜치 ed9-impl, HEAD `1f43a1f2` | … C9′ `15d3a4a4` → T9′ `c79b009a` → **C9″ `a756d5cc`** → **T9″ `1f43a1f2`** | 작업 브랜치 |
| `ed9-c9c`(새로 만듦) | detached `a756d5cc0d3656bc3fde6eabe9a33903310dcecb` | C9″ | **메인이 잠근다** |
| `ed9-t9c`(새로 만듦) | detached `1f43a1f226a4e19533a0be1aef75a37b58f955d5` | T9″ | **메인이 잠근다** |
| `ed9-c9b`·`ed9-t9b`·`ed9-c9`·`ed9-t9`·`ed9-diag` | 그대로 | 손대지 않음 | — |

- C9″는 T9′의 자식이다(한 줄 브랜치). 그래서 C9″ 트리에는 T9′ 판정 도구가 들어 있다. 실행 경로 밖이다(시험으로 확인).
- `git diff --stat 15d3a4a4 a756d5cc`의 실행 경로 파일: `run_v5.py`·`las_t3_dg3.py`·`r79_sensor_screen.py`. 그 밖에 T9′ 판정 파일·시험이 함께 다르다.
- `git diff --stat a756d5cc 1f43a1f2`: `jp3_ed8_judge.py`, `jp3_ed8_gate_judge.py`, `test_ed9_judge_tool.py`, 새 `test_ed9_stage4_judges.py`
- 끝난 뒤 `ed9-impl`·`ed9-c9c`·`ed9-t9c` 모두 `status --porcelain --ignored`가 0줄이다.

## 2. C9″ (실행 경로, Q9-1 (a))
- **`run_v5.py`**
  - `ED9_R79_BATCHES = ("ed9_12a", "ed9_12b", "ed9_l1ref")`를 `D1_MEDIAN_BATCHES`에 넣었다.
  - 이들은 run_v5 배치가 아니다. `batch_jobs`가 "r79-path batch"로 거부한다.
- **`r79_sensor_screen.py`**: 새 환경 변수 `R79_D1_BATCH`(`R79_V5_SETTING`이 함께 있어야 함)
  - worker 설치: `run_job` 첫머리에서 `verdict_runs.install_d1_median(run_v5.is_d1_median_batch(batch))`를 부른다. 프로세스마다 한 번만 설치되고, 다른 상태를 다시 설치하려 하면 거부한다. 거부되면 오류 레코드가 된다.
  - 태그: run 자신의 설정에서 `v5_options.controller_tag`가 `_CM`을 붙인다.
  - run 뒤 관문: v5 레코드 뒤에 `verdict_runs.d1_median_record(run.ctrl.config)`를 부른다. 배치 상태와 다르거나, soil 끔이거나, 설정이 없으면 오류 레코드다. 통과하면 줄에 `d1_settings`를 더한다.
  - 변수가 없으면 아무것도 설치하지 않고 새 키도 없다(예전 run 그대로).
- **`las_t3_dg3.py`**(부모 프로세스)
  - 작업을 띄우기 전에 `R79_D1_BATCH`를 검사한다.
  - `<out stem>.d1_switch.json` = `{batch, d1_median}`를 쓴다. run_v5 identity 사이드카의 r79판이다.
  - 이어 돌리기에서 `partial.jsonl` 줄의 C-m 상태(`run_v5.stored_d1_median_state`)가 이번 run과 다르면 거부한다. 다른 run의 사이드카가 있어도 거부한다.
- **시험**(`test_ed9_cm_switch.py`)
  - 배치 집합 11개, r79 배치 거부
  - spawn worker 시험: 세 r79 배치에서 프리셋 켬, 태그 `final_C4G2_LAS_K1_CM`, 기록 `d1_settings`, soil 끔·설정 없음 거부. 변수 없음이면 예전 그대로. 잘못된 배치 이름과 V5 설정 없음은 거부.
  - `las_t3_dg3` 사이드카와 이어 돌리기 거부(spawn worker에서, 이 모듈 import가 r79 러너를 패치하므로)
  - 실행 경로 변경 목록: C8 → 여기 7파일, C9′ → 여기 3파일
- **r79 1키 스모크**(C9″ 커밋 전 ed9-impl 작업 트리, dynamics-dev `-I -B`, `l1_keys_12b.txt` 첫 키, VBN, 1 worker, mask 0x0C00)
  - `R79_D1_BATCH=ed9_l1ref`: 오류 없음, 태그 `final_C4G2_P3X_LAS_K1_LSB_CM_ED8`, `d1_settings` 켬, 사이드카 `{ed9_l1ref, true}`, T4h 파일 있음
  - 변수 없음: 태그 `…_LSB_ED8`, `d1_settings` 없음, 사이드카 없음
  - 두 줄의 `commands_sha256`은 같았다. 이 한 키에서 C-m이 명령을 바꾸지 않았다는 기록일 뿐 판정이 아니다.
  - 출력은 scratch에 있었고 지웠다.
- **공개(r79 기록 차이)**: C9부터 `TwoPressureSettings`에 `imu_residual_median_check` 필드가 생겼다. 그래서 r79 줄의 `controller_settings.full_config`(`las_t3_dg3`가 dataclass 전체를 기록)에 C-m 끔 run에도 `"imu_residual_median_check": false`가 들어가고, `full_config_sha256`이 C8과 다르다.
  - 명령과는 무관한 기록 칸이다.
  - 판정은 `full_config`를 읽지 않는다(`las_t3_judge.DG3_IGNORED_SETTING_PREFIXES`). 확인 필요 2.

## 3. T9″ (판정 도구만)
1. `ED9_RUN_COMMIT` = C9″ `a756d5cc…`. 상수 `ED9_CASES_BATCH`·`ED9_T8_BATCH`·`ED9_L1REF_BATCH`·`D1_SWITCH_SUFFIX`를 더했다.
2. **`cases --rule-set ed9`**(P9-2)
   - C9″ 단계 기록, `identity_defects(rows, rule_set)`(`_CM` 태그·`d1_settings`)
   - run_v5 identity 사이드카의 batch `ed9_cases`·d1_median true
   - rule `jp3_remedy_spec_v9_rules.md 12 P9-2 (cases E / F), T9`
3. **`l1ref --rule-set ed9`**
   - C9″ 단계 기록, `ed8_identity(rule_set)`
   - r79 정체성 보기에 C-m 판독일 때만 `d1_settings`를 실어 검사한다.
   - 각 run의 `<stem>.d1_switch.json` = `{batch: ed9_l1ref, d1_median: true}`(`r79_batch_problems`)
4. **게이트 `t8 --rule-set ed9`**(`jp3_ed8_gate_judge.py`, P9-1)
   - run_commit은 `jp3_ed8_judge.RULE_SETS["ed9"]`의 것이다(지연 import, 순환 없음).
   - 판정 전에 spec 봉인 관문을 둔다(`--design-reading`).
   - 판정 뒤 `identity_defects`(44줄)와 `ed9_t8` 사이드카 검사를 더한다.
   - ed8 기본 판독의 보고 키는 그대로다(`rule_set`·`run_commit`·`spec_sha256`·`design_reading` 키가 없다, 시험).
5. `cases`·`l1ref`에 `--rule-set`·`--design-reading`을 더했다. spec 봉인 관문(`JUDGING_COMMANDS`)이 이 둘에도 걸린다. ed8 기본 판독은 봉인 sha라 통과한다.
6. **바꾸지 않은 것**: `ED9_SPEC_SHA256`(자리표시), `ED9_RULE_DOCUMENT`. 봉인 때 바꾼다(초안 11.2). ITEM_GROUPS·stage5·census·heldout 로직도 T9′ 그대로다.
7. **시험**
   - 새 `test_ed9_stage4_judges.py` 14개(생산자 꼴 합성 줄)
     - ed9 cases·l1ref·t8 통과
     - ed8 줄·사이드카 없음·다른 배치·기록 없음 → setting_defect
     - `--design-reading` 없음 → 판정 안 함
     - ed8 판독의 문자열·키 불변
   - `test_ed9_judge_tool.py` M-6 (b) 목록을 7파일로 바꿨다.
- **판정 도구 변경 공개**: "T9″ = 상수만"(초안 11.2)의 예외다. Q9-1 (a) 결정대로이며 따로 감사한다. 11.2의 범위 확인(`baseline_check blobs --rev c79b009a --rev <T9″>`이 상수만)은 이 T9″에는 맞지 않는다. 초안 문면 개정이 필요하다(확인 필요 1).

## 4. Y9 도구 (T9″ 밖, `...\ed9_design\d1_prerun\scripts\`)
| 파일 | sha256 | 내용 |
|---|---|---|
| `compare_identity.py` | `ad1324b566008fdce6c66177c756052a9fceba2bf0177303bb7ec1ca7a397edd` | Y9-1: `--expect-switch same` = 새 줄의 태그와 `d1_settings`가 저장 줄과 같아야 한다(P9-S5 재생). 3차판은 `scripts\history\compare_identity_25cf5d7e.py`(바이트 복원, sha 일치) |
| `compare_selection.py`(새) | `eae27b4f6c4d619b44ec8507c9b11882cce64f3211f764809cafa14fd02ac76f` | Y9-1 (4): `ho_k_selection` 두 개를 대조한다. `spec_sha256`·`design_reading`·`rule`·`judge_code`·`command`와 `inputs`를 뺀 전부를 JSON으로 비교하고, `inputs`는 `v0_rows` 출력 파일들의 job 집합만 비교한다(중복이 있으면 판정 불가). `--expect-status frozen`. 다른 키 경로 이름만 적고 값은 쓰지 않는다. 종료 0 identical / 1 differs / 2 판정 불가 / 3 오류 |
| `scan_d1_step_rows.py` | `eba743597198cac5aa20a5701002430f10a8a4a96cf9bb3e2419ba19cd9cc47e` | Y9-3: 0줄이거나 오류 줄이 있으면 출력은 쓰되 종료 1(`not_usable`). 3차판은 `scripts\history\scan_d1_step_rows_b4c8adac.py`(바이트 복원) |

- **공개**: `compare_identity.py`·`scan_d1_step_rows.py`를 고치기 전에 사본을 먼저 남기지 않았다. 고친 뒤 이번 편집을 거꾸로 되돌려 3차판을 재구성했고, sha가 보고된 `25cf5d7e…`·`b4c8adac…`와 일치할 때만 `history\`에 썼다(`phase4_checks\restore_phase3.py`).
- **합성 확인**(`phase4_checks\check_phase4_tools.py`, python-dev): 13/13 통과
  - same 3건
  - selection 7건(같음, k 다름, job 집합 다름, 상태 다름, 중복, 파일 없음, 키 경로만 보고)
  - scan 3건
- **실제 파일 확인**: `compare_selection.py`로 R4 출력(`r3_runs\r4_c79b009a\ho_k_selection.json`, sha `65617f1c…`) 자기 대조 → identical, 입력 job 1363(= 678 + 339 + 339 + 7, 중복 0). 콘솔에는 건수만 나왔다.

## 5. 검증
| 명령 | 결과 |
|---|---|
| `ed9-impl`(T9″), dynamics-dev `python.exe -m pytest -q -p no:cacheprovider -rs --junitxml`. 대상: `test_ed7_*`·`test_ed8_*`·`test_ed9_*`·`test_v5_*`·`test_r79_*`·`test_x10_*`·`test_jp3_rev6`·`test_jp3_prelaunch_audit2`·`test_jp3_ed5_prelaunch_fix`·`test_jp3_addendum_4a8`·`test_jp3_addendum_4a4`·`test_jp3_12b_erratum8`·`test_ed6_harness`. `OUTRIGGER_RECORDS_ROOT`는 메인 checkout | 종료 0. 1889 passed, 33 skipped. 31건은 pychrono 없음(dynamics-dev, 기존), 2건은 `test_x10_rod_fault.py:747` `X10_BASE_ROOT` 미설정(기존). xfail 0, 25분 10초 |
| `junit_skips.py junit_t9c.xml --critical "test_ed9_\|test_ed8_run_path\|test_ed8_gate_p80_key"` | 종료 0, tests 1922, critical_skipped 0, error 0, warning 0, info 33 |
| C9″ 커밋 전: r79 관련 12파일(`test_ed9_cm_switch`·`test_ed8_run_path`·`test_x10_rod_fault`·`test_r79_*`·`test_jp3_*`·`test_ed6_harness`) | 1104 passed, 2 skipped(X10) |
| ruff(프로젝트 설정) 변경 파일 | 통과. `run_v5.py` 기존 E501 3건(help 문자열)만 남음 |
| ruff `--isolated` d1_prerun 스크립트 | 통과(RUF100 제외) |
| `ps1_lint.py step_ed9.ps1` | 종료 0 |

- 커버리지는 재지 않았다.
- 검증 산출물은 `d1_prerun\phase4_checks\`에 있다.

| 파일 | sha256 |
|---|---|
| `junit_t9c.xml` | `6eb63485…` |
| `skips_t9c.json` | `14eea643…` |
| `list_counts_c9c.json` | `c967c6b4…` |
| `check_phase4_tools.py` | `e18d89cc…` |
| `r79_dry.py` | `37424158…` |
| `r79_smoke.ps1` | `2fba19c0…` |
| `smoke_keys.py` | `516b58dc…` |
| `restore_phase3.py` | `f8f64364…` |

## 6. `--list` 건조 실행 (C9″ `ed9-c9c`, 실행 없음)
| 배치 | 인자 | exit | runs |
|---|---|---|---|
| ed8_heldout_v0 / aa2 / aa3 (R3a 끔) | `--jobs-file heldout_g_ed8.json` | 0 | 678 / 339 / 339 |
| ed9_heldout_same_shape_off / ed9_census_v0_off | 키 / 없음 | 0 | 7 / 100 |
| ed9_heldout_v0 / aa2 / aa3 (R3b 켬) | 키 | 0 | 678 / 339 / 339 |
| ed9_heldout_same_shape / ed9_census_v0 | 키 / 없음 | 0 | 7 / 100 |
| ed9_keys | census 키 / held-out 키 | 0 | 1043 / 339 |
| ed9_t8 | `--p3-hash-source main.jsonl` | 0 | 44 |
| ed9_cases | 없음 | 0 | 10 |
| ed9_heldout_aa2 | `--jobs-file` 없음 | 2 | — |
| r79 건식(`phase4_checks\r79_dry.py`, `R79_D1_BATCH=ed9_l1ref`) | `l1_keys_12b.txt` / `l1_keys_d3c6c57e.json` | — | 키 167 / 102, 문제 0. screen이 `ed9-c9c`에서 import됐다 |

- 전후 HEAD `a756d5cc…`, `status --ignored` 0줄.
- 12a(Dg-3 H6 135키)·12b(12b_plan 산출 키) 건식은 하지 않았다. 입력이 판정 단계(12b_plan) 뒤에 생기기 때문이다.

## 7. 동작·공개 API 변경
- **실행 경로(C9″)**
  - r79 run에 `R79_D1_BATCH`가 생겼다(없으면 예전 그대로).
  - `las_t3_dg3`가 사이드카를 쓰고, 이어 돌리기에서 C-m 상태가 다르면 거부한다.
  - `run_v5.batch_jobs`가 r79 배치 이름을 거부한다.
- **판정(T9″)**
  - ed9 run_commit이 C9″가 됐다. C9′·C9 `.done`은 ed9로 읽으면 setting_defect다. 그래서 R3·R4를 C9″에서 다시 해야 한다(9절).
  - `cases`·`l1ref`·게이트 `t8`에 `--rule-set`·`--design-reading`이 생겼다.
- **CLI(d1_prerun)**
  - `compare_identity --expect-switch same`
  - `scan_d1_step_rows` 종료 1
  - 새 `compare_selection.py`
- **러너**: 새 `step_ed9.ps1`(sha `41ab1f9d1d7c0e742a4b87514f4b5b8cd25491c19e70cdae484c753172e85c99`). `step_r3.ps1`은 그대로다.

## 8. 확인 필요
1. **초안 11.2 "T9″ = 상수만" 문면**: 이번 T9″는 Q9-1 (a)로 판정 도구가 바뀌었다(cases·l1ref·t8 연결).
   - 봉인 때 상수를 바꾸는 커밋을 T9‴로 따로 두고 11.2의 "상수만" 범위 확인을 T9″ → T9‴에 적용할지 정해야 한다.
   - 아니면 "T9″ = 이번 커밋 + 상수"로 문면을 고친다.
   - 규칙 문서 `jp3_remedy_spec_v9_rules_draft.md` 337~340행 ↔ 도구 `jp3_ed8_judge.py` `ED9_RUN_COMMIT`·`ED9_SPEC_SHA256`
2. **r79 `full_config` 기록 차이**(2절 공개): C8 → C9부터 C-m 끔 r79 줄의 `full_config`에 새 필드 `false`가 들어간다. 판정은 읽지 않는다. 경로 1·2가 r79 줄을 비교할 때 `full_config_sha256`을 같음 조건으로 쓰는지는 규칙 작성자가 확인한다.
3. **12a·12b 판정 도구 ed9 연결은 하지 않았다.** `jp3_tjr_judge_ed8.py`(12a)와 `jp3_12b_judge_ed8.py`(12b)는 `ed8.ed8_identity()` 기본 판독과 `gate.RUN_COMMIT` C8을 쓴다. 그래서 ed9 r79 줄은 setting_defect가 된다.
   - 결정 줄의 Q9-1 (a)는 "cases·l1ref·게이트(t8)"만 적었다. 9·10단계(12a·12b) 판정 도구를 판 9에서 연결할지 결정이 필요하다.
   - 연결하면 T9″가 또 바뀐다.
4. **R3c ③(`ed9-diag`, C9 기반)**: C9 → C9″ 실행 경로 차이가 r79·배치 목록·soil 관문뿐이라, r3c_run 경로에는 영향이 없다고 본다(추정). 9절 x3·c8 대조가 실측으로 가린다. 진단 커밋을 C9″ 위에 다시 만들지는 control·메인이 정한다.
5. **12a·12b·l1ref r79 단계 러너**: 판 8 `step9_dg3_ed8.ps1`·`step10*_ed8.ps1`·`step_l1ref_ed8.ps1`의 ed9판(`R79_D1_BATCH` 환경 변수 추가, C9″ 커밋, `.done` 형식)이 아직 없다. Y9-5의 r79 확장이다. 4~10단계 러너를 누가 만들지 정해야 한다(compute-scheduler 또는 python-expert).

## 9. 메인 세션 권고 — C9″ R3·R4 재현 명령표 (띄우지 않음)
- 배치는 순차로 돈다. 조건은 0xFFFF·worker 8로 5단계·R3와 같다. C9′ R3 실측은 17:35~20:05, 약 2.5시간이었다.
- 시작 직전 `status.py`로 다른 tenant의 고정 코어를 본다. 이번 점검 때 `hydraulics-dev:analyze_flow_sensor_length`가 0x3C를 쓰고 있었다.
- 출력 루트는 새 폴더 `ed9_design\r3_runs_c9c\`다.

공통 변수

| 이름 | 값 |
|---|---|
| `$Pwsh` | `C:\Users\jinbeom\AppData\Local\Microsoft\WindowsApps\Microsoft.PowerShell_8wekyb3d8bbwe\pwsh.exe` |
| `$Py` | `C:\ProgramData\miniforge3\envs\dynamics-dev\python.exe` |
| `$PyD` | `C:\ProgramData\miniforge3\envs\python-dev\python.exe` |
| `$C9c` | `a756d5cc0d3656bc3fde6eabe9a33903310dcecb` |
| `$WT` | `C:\workspace\outrigger_control\.claude\worktrees\ed9-c9c` |
| `$WTJ` | `C:\workspace\outrigger_control\.claude\worktrees\ed9-t9c` |
| `$DG` | `8e0bce462fd3531bf75df3d093199b38d5b259e6` |
| `$WTD` | `…\worktrees\ed9-diag` |
| `$J` | `C:\workspace\outrigger_control\06_analysis\02_control\j_p3_cause` |
| `$K` | `$J\ed8_design\keys_seal_41e107e9\heldout_g_ed8.json` |
| `$R` | `$J\ed9_design\r3_runs_c9c` |
| `$O` | `$J\ed9_design\r3_runs`(C9′ R3·R4, SUMS `a9ee60e0…`, 기준선) |
| `$P` | `$J\ed9_design\d1_prerun` |
| `$S` | `$J\j9_runs\56849248` |
| `$G` | `$J\ed8_design\stage5_aa_diag` |
| `$CI` | `& $PyD -I -B $P\scripts\compare_identity.py` |
| `$CS` | `& $PyD -I -B $P\scripts\compare_selection.py` |

단계 러너: `& $Pwsh -NoProfile -File C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\step_ed9.ps1 -Commit $C9c -Worktree $WT -MaskHex 0xFFFF -Workers 8 …`

| # | 명령 | 건수(@C9″ `--list`) | 예상 시간 |
|---|---|---|---|
| 1 R3a(끔) | `-Root $R\r3a_off_a756d5cc`로 다섯 단계. ① `-Batch ed8_heldout_v0 -Step ho_v0 -JobsFile $K` ② `-Batch ed8_heldout_aa2 -Step ho_aa2 -JobsFile $K` ③ `-Batch ed8_heldout_aa3 -Step ho_aa3 -JobsFile $K` ④ `-Batch ed9_heldout_same_shape_off -Step same_shape_off -JobsFile $K` ⑤ `-Batch ed9_census_v0_off -Step census_v0_off` | 678 / 339 / 339 / 7 / 100 | 약 63분 |
| 2 R3b(켬) | `-Root $R\r3b_on_a756d5cc`로 ① `ed9_heldout_v0 -Step ho_v0 -JobsFile $K` ② `ed9_heldout_aa2 -Step ho_aa2 -JobsFile $K` ③ `ed9_heldout_aa3 -Step ho_aa3 -JobsFile $K` ④ `ed9_heldout_same_shape -Step same_shape -JobsFile $K` ⑤ `ed9_census_v0 -Step census_v0` | 678 / 339 / 339 / 7 / 100 | 약 63분 |
| 3 R3c | `$env:NUMBA_CACHE_DIR`를 새 폴더로 둔 뒤 `& $Py -I -B $P\scripts\r3c_run.py --jobs $P\r3c_jobs.json --mask 0xFFFF --workers 8`로 세 번. ① `--worktree $WT --expect-head $C9c --d1-median off --out-jsonl $R\r3c_diag_a756d5cc\off_plain.jsonl` ② `--worktree $WT --expect-head $C9c --d1-median on --out-jsonl …\on_plain.jsonl` ③ `--worktree $WTD --expect-head $DG --d1-median on --trace-dir …\trace_on --out-jsonl …\on_trace.jsonl` | 59 × 3 | 약 10~20분 |
| 4 스캔 | `& $PyD -I -B $P\scripts\scan_d1_step_rows.py --rows $R\r3a_off_a756d5cc\same_shape_off_a1\ed9_heldout_same_shape_off.jsonl --group same_shape_off --out $R\cmp\scan_same_shape_off.json`(종료 1이면 멈춤, Y9-3) | 7 | 수 초 |
| 5 대조 c1~c9 | 3차 보고 9절과 같다. 경로만 `$R\…_a756d5cc`로 바꾸고 출력은 `$R\cmp\c<n>.json`. c1 `--expect-switch off`; c2 `--allowed-from $P\scan_d1_step.json --allowed-group stage5_v0 --require-allowed-change --expect-switch on --require-prior c1`; c3 `--expect-switch on --allowed-from $R\cmp\scan_same_shape_off.json --allowed-group same_shape_off --require-allowed-change`; c4 `--only-setting V0 --expect-switch off --stored-tag-absent final_C4G2_LAS_K1`; c5 `--expect-switch on --allowed-from $P\scan_d1_step.json --allowed-group census_v0_main --require-allowed-change --require-prior c4`; c6a·b·c(`$G` 저장 진단 3파일, `--subset-of-new --expect-switch off --stored-tag-absent final_C4G2_LAS_K1`); c7 `--allowed-from $P\r3c_expected_d1_step.json --allowed-group r3c_expected --require-allowed-change --expect-switch on --stored-path-under $WT --new-path-under $WT --require-prior c6a/c6b/c6c`; c8(③≡②) `--with-d1-reasons --stored-path-under $WT --new-path-under $WTD`; c9(②≡R3b) `--only-common --expect-compared 5 --with-d1-reasons` | — | 수 초씩 |
| 6 재현 대조 x1~x3(C9′ ↔ C9″) | x1 `$CI --stored <$O\r3a_off_15d3a4a4 다섯 jsonl> --new <$R\r3a_off_a756d5cc 다섯 jsonl> --expect-switch same --with-d1-reasons --out $R\cmp\x1.json` → 기대 identical(1463)<br>x2 같은 꼴로 `r3b_on_15d3a4a4` ↔ `r3b_on_a756d5cc` → identical(1463)<br>x3 `r3c_diag_15d3a4a4\{off_plain,on_plain,on_trace}` ↔ `r3c_diag_a756d5cc\…` 각각 `--expect-switch same --with-d1-reasons` → identical(59씩) | — | 수 초씩 |
| 7 R4(T9″) | `$WTJ`에서 `& $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading --keys $K --grid-keys $J\ed6_design\keys\confirm_b_grid192.json --grid-root C:\workspace\outrigger_control --v0-rows $R\r3b_on_a756d5cc\ho_v0_a1\ed9_heldout_v0.jsonl --step-done $R\r3b_on_a756d5cc\ho_v0.done --v0-rows …\ho_aa2_a1\ed9_heldout_aa2.jsonl --step-done …\ho_aa2.done --v0-rows …\ho_aa3_a1\ed9_heldout_aa3.jsonl --step-done …\ho_aa3.done --same-shape-rows …\same_shape_a1\ed9_heldout_same_shape.jsonl --same-shape-step-done …\same_shape.done --out $R\r4_1f43a1f2\ho_k_selection.json` | — | 수 초 |
| 8 R4 재현 x4 | `$CS --reference $O\r4_c79b009a\ho_k_selection.json --new $R\r4_1f43a1f2\ho_k_selection.json --expect-status frozen --out $R\cmp\x4.json` → 기대 identical(입력 job 1363) | — | 수 초 |

- 단계마다 `key_presence.py <출력> --absent-key error --key controller_tag --key commands_sha256 [--key d1_settings]` 종료 0을 확인한다(규칙 11.1).
- 합계는 약 2.5시간이다. §3 감시와 §4 예약을 따른다.
- 판정 단계 명령(4단계 cases·l1ref·t8, 12a·12b)은 이 표에 넣지 않았다. 봉인 뒤 단계이고, r79 러너는 확인 필요 5다.
- 참고(봉인 뒤 4단계, 띄우지 않음)
  - `step_ed9.ps1 -Batch ed9_t8 -P3HashSource <main.jsonl>`(44), `-Batch ed9_cases`(10)
  - 판정: `jp3_ed8_gate_judge.py t8 --rule-set ed9 …`, `jp3_ed8_judge.py cases --rule-set ed9 …`
  - l1ref는 `las_t3_dg3.py … run <out> --levels L1 --keys-file <키>`에 `R79_D1_BATCH=ed9_l1ref`·`R79_V5_SETTING=VBN|VBN0`·`R79_T4H_DIR`·`R79_ROD_MODEL=plant_truth`·`R72_PATH=per_leg`·`LAS_T3_DG3_{LAS,K1,P3}=on`(키 167·102)을 준다.

## 10. 하지 않은 것
- **Y9-4**(`ho_k_selection` `k_N_by_n` 칸, 선택): 하지 않았다. k_N 예측 식(Jeffreys)은 stats 몫이다. 넣으면 R4 보고 키가 바뀐다.
- **Y9-6**(옛 `ml_inject_cm_bands.py` `364a7672…` 복원, 선택): 하지 않았다.
- **12a·12b 판정 도구 ed9 연결**: 확인 필요 3

## 위임 필요
- **verif-protocol-auditor**: C9″·T9″ 감사. 보는 것: "상수만" 예외(Q9-1 (a)), 실행 경로 7/3파일 시험, r79 스위치(worker 설치, 사이드카, 이어 돌리기 거부), stage4 판정 연결, `compare_selection`·`--expect-switch same`, 9절 재현 명령
- **compute-scheduler-expert**: 9절 순차 러너(`step_ed9.ps1` 사용, 0xFFFF·8, 출력 루트 `r3_runs_c9c\`), 확인 필요 5의 r79 단계 러너
- **control-expert**: 확인 필요 4(③ 진단 커밋 기반)
- **규칙 작성자(control-expert, 초안 담당)**: 확인 필요 1·2·3의 문면
- **tools/verif 후보(python-expert 소유, 만들지 않음)**: 3차 보고의 steps json `--list` 건조 점검. 이번 `phase4_checks\list_counts_c9c.json`이 그 원형이다.

## 공개(실제 행위)
- **Read**
  - 초안 `jp3_remedy_spec_v9_rules_draft.md` 140~179·285~378행과 머리말·15·16절(Grep)
  - decision_log의 "판 9 규칙 초안 0" 줄(scratch에 뽑아서)
  - 감사 `audit_r3_prerun\report.md` 일부(이전 단계)
  - ed9-impl 코드: `las_t3_dg3.py`, `r79_L3L4_final.py` 1~300행, `r79_sensor_screen.py` 30~70·900~1040행, `run_v5.py`, `jp3_ed8_judge.py`, `jp3_ed8_gate_judge.py`, `jp3_ed7_judge.py` 1500~1600행, `jp3_t8_rules.py` 59~66행
  - 판 8 실행 단계 ps1: `step_l1ref_ed8`, `step10b_vbkn0_ed8`, `step9_dg3_ed8`, `step4_impl_ed8`, `common_ed8`(Grep)
  - 시험 파일들, `test_ed7_judge.py` 930~1009행
- **스크립트가 읽은 것**
  - 실행 경로 목록 json
  - 봉인 키 파일, `l1_keys_12b.txt` 첫 줄(job 키), `l1_keys_d3c6c57e.json`(키 수만)
  - main.jsonl(시험·`--list`)
  - R4 출력과 그 입력 R3b jsonl(`compare_selection` 자기 대조, 콘솔에는 건수만)
  - 1키 스모크 출력(정체성 키만)
- **Glob**(이름만): `r3_runs\` 아래, `ed9_design\**\ho_k_selection*.json`, `05_tests\unit` 패턴
- **Grep**: 코드 `*.py`·`*.ps1` 경로 지정
- **Bash**: git 짧은 명령, `worktree add` 2회. 파이프·heredoc은 쓰지 않았다.
- **쓰기**
  - 커밋 2개(`ed9-impl`), worktree 2개(`ed9-c9c`·`ed9-t9c`)
  - d1_prerun: 스크립트 2개 수정, 1개 새로 만듦, `scripts\history\` 2개(복원판), `phase4_checks\` 8개
  - 새 러너 폴더 `~/.claude/runners/outrigger-ed9-c9c\step_ed9.ps1`
- **지운 것**
  - `ed9-impl`의 ignored `__pycache__` 11폴더(이번 시험 실행이 만든 것, git이 나열한 것만 지움)
  - 내 scratch 하위 폴더 `python-ed9impl\`·`python-ed9impl-skips\`
- **열지 않은 것**: `j9_runs\` 내용(5단계 출력 경로 이름은 명령표에 3차 보고 그대로 씀), `judge_smoke_*`, `scan_d1_step.json` 값, P8-2 경로 2 자료, 경로 2 도구
- **프로세스**: 종료한 것 없음. 기다린 것은 내 pytest PID 111452·94832뿐(Wait-Process). 병렬 실행·설치 없음.
- **실행**: 1키 r79 스모크 2회(내 scratch 출력, dynamics-dev, 1 worker, mask 0x0C00), 약 1분씩

사용한 스킬: 없음
