# 판 9 구현 8차 보고 (사용자 결정 B2-1 (가), 2026-11-29)

## 0. 요약
| 항목 | 결과 |
|---|---|
| 새 T9″ | `f99d65a64630fbbacf23c84cd31486dac618a676`. 부모는 C9″ `a756d5cc0d3656bc3fde6eabe9a33903310dcecb`(직계 자식)이고, 커밋은 하나다. `fda4a990` 위에서 고친 뒤 `reset --soft a756d5cc`로 하나로 합쳤다. 브랜치는 `ed9-impl`이다. |
| worktree | `C:\workspace\outrigger_control\.claude\worktrees\ed9-t9f`(detached, HEAD는 f99d65a6). **잠금은 메인이 한다.** |
| 판정 코드 | `fda4a990`과 같다. `git diff --stat fda4a990 f99d65a6`에는 시험 파일 3개만 나온다(+220/−22). `git diff --name-only a756d5cc f99d65a6`에는 판정 도구 4개와 시험 3개가 나온다. 7차와 같은 목록이다. |
| fixture가 spec을 명시(1) | 3파일 모두 바꿨다. `ed9_commit`은 설계 판독용으로 `spec_sha256="<ED9_SPEC_SHA256>"`을 직접 넣는다. 새 `ed9_sealed`는 봉인 판독용으로 `"5"*64`를 넣는다. 기대값을 모듈 상수에서 읽는 시험은 없다. `test_ed9_judge_tool.py:196` 단언은 "자리표시 또는 64 hex"로 바꿨다. |
| 봉인 판독 합성 시험(2) | 6건을 더했다: stage5, cases, l1ref, t8, 12a, 12b. 모두 `--design-reading` 없이 돈다. 한계는 3절에 적었다. |
| T9‴ 흉내(3) | scratch가 아니라 근거 폴더의 pytest 플러그인으로 했다. 코드 파일은 고치지 않았다. ed9 시험 3파일 104 passed, 실패 0. 대조군(옛 T9″ `fda4a990`)은 같은 플러그인으로 28 failed / 70 passed다. 그러니 B2-1은 실제로 있었다. |
| 전체 시험(T9″ f99d65a6) | 7차와 같은 파일 집합이다. 2203개 중 2170 passed, 33 skipped, 실패 0. `junit_skips --critical "test_ed9_\|test_ed8_run_path\|test_ed8_gate_p80_key"`는 종료 0(critical_skipped 0)이다. |
| 명령표 정정(5) | 6절. R4는 `ed9-t9f`, 출력 `r4_f99d65a6`. x4의 `--new`는 `r4_f99d65a6`. 단계별 step_check에 `--out $R\cmp\step_check_<루트>.json --format json`을 붙였다. |
| 판정 코드 변경(4) | 없다. |

## 1. 시험 변경 (fda4a990 → f99d65a6, 시험만)
- **`05_tests/unit/test_ed9_judge_tool.py`**
  - 상수 `DESIGN_SPEC`·`SEALED_SPEC`, fixture `ed9_commit`(자리표시를 명시), 새 fixture `ed9_sealed`
  - `test_ed9_reading_names_c9_and_a_placeholder_or_sealed_spec`(옛 `…_and_a_spec_placeholder`)는 두 가지를 본다. 하나는 `RULE_SETS["ed9"].spec_sha256 == ED9_SPEC_SHA256`이고, 다른 하나는 그 값이 자리표시이거나 `spec_problem(값, False) is None`(64 소문자 hex)이라는 것이다.
  - `report["spec_sha256"] == ed8.ED9_SPEC_SHA256` 두 곳을 `DESIGN_SPEC`으로 바꿨다.
  - `…design_reading_on_a_sealed_spec_is_refused`는 이제 `ed9_sealed` fixture를 쓴다. 전에는 그 안에서 monkeypatch를 했다.
  - 새 시험 `test_stage5_main_ed9_sealed_reading_runs_to_the_end`: 상태는 frozen/stop, slot_count는 키 줄 수, setting_defect·판정 불가·identity 결함은 0이다. `run_commit`과 `spec_sha256`이 봉인값이고 `design_reading` 키는 없다.
- **`05_tests/unit/test_ed9_stage4_judges.py`**
  - 같은 fixture 둘을 넣었다.
  - 새 시험
    - `test_cases_ed9_sealed_reading_runs_to_the_end`: pass, 판정 행 10개. 같은 입력에 `--design-reading`을 붙이면 setting_defect다.
    - `test_l1ref_ed9_sealed_reading_runs_to_the_end`: pass, 키 검사 4 run, problems 0
    - `test_gate_t8_ed9_sealed_reading_runs_to_the_end`: pass, judged_pairs 22. 저장된 main jsonl이 없으면 skip된다.
  - 표지 확인 helper `_assert_sealed_marks`: cases·l1ref 보고에는 `rule_set` 키가 없다. 그래서 `rule`이 ", T9"로 끝나는지로 판독을 확인한다. t8은 `rule_set`으로 확인한다. 판정 코드는 바꾸지 않았다(2절).
- **`05_tests/unit/test_ed9_12ab_judges.py`**
  - 같은 fixture 둘을 넣었다.
  - fixture 없이 모듈의 ed9 판독을 쓰던 시험 4건에 `ed9_commit`을 붙였다. 이 시험들은 "자리표시라서 `--design-reading`이 없으면 setting_defect"를 본다. 대상은 `test_reading_problems_check_the_spec_and_every_sidecar`, `test_ed9_without_design_reading_judges_nothing`(두 매개변수), `test_tjr_ed9_refuses_runs_without_their_sidecar`, `test_12b_ed9_refuses_blocks_without_their_sidecar`다.
  - `ed7.SPEC_V7_SHA256 == ed8.ED9_SPEC_SHA256`을 `== RULE_SETS["ed9"].spec_sha256 == DESIGN_SPEC`으로 바꿨다. 표지 시험의 `spec_sha256`도 `DESIGN_SPEC`으로 바꿨다.
  - 새 시험 `test_12a_sealed_reading_runs_to_the_end_without_design_reading`
    - `l1-hash-record`가 r79 L1a 두 run(사이드카 `ed9_l1ref`)과 C9 `.done`으로 끝까지 돈다.
    - 결과는 pass, pairs 2, 표지 있음, `design_reading` 없음이다.
    - 같은 명령에 `--design-reading`을 붙이면 종료 2(setting_defect)다.
  - 새 시험 `test_12b_sealed_reading_reaches_the_edition_5_judge`
    - `decide`가 래퍼(spec·사이드카)와 판 7 단계 기록(plan `.done`의 selection sha, 블록 `.done`의 commit)을 통과한다. 그 뒤 판 5 `decide` 본체가 기록을 쓴다.
    - 합성 selection에 블록이 b1 하나뿐이다. 그래서 본체는 "decide needs the VBK0 blocks b1 and b2"(종료 2)에서 멈춘다. 이것은 spec 관문이 아니라 판정 입력에서 멈춘 것이다.
    - 표지는 있고 `design_reading`은 없다. setting_defect에 spec 문구도 없다.
- 시험 파일은 git이 관리한다(옛 판은 `fda4a990`에 있다). 그래서 따로 사본을 만들지 않았다.

## 2. 판정 코드를 바꾸지 않은 근거
- `jp3_ed8_judge.ED9_SPEC_SHA256`을 쓰는 곳은 `RULE_SETS["ed9"]`를 만드는 줄(295행) 하나다. `04_scripts`를 Grep해 확인했고, 나머지는 docstring뿐이다. 12b·12a 래퍼는 `rule_set.spec_sha256`을 읽는다. 그러니 T9‴에서 상수만 바꾸면 모든 경로의 spec이 바뀐다.
- B2-1은 시험 쪽 문제였다. 시험이 모듈 상수에 기대어 "봉인 전" 상태를 단언했기 때문이다. fixture가 spec을 직접 정하게 고치자 판정 코드 변경 없이 풀렸다.
- 기록 하나: cases·l1ref·census·heldout 보고(`jp3_ed8_judge.main`)에는 `rule_set` 키가 없다. 판독은 `rule` 문구("…v9_rules.md …, T9"), `run_commit`, `spec_sha256`으로 드러난다. 같은 키가 필요하면 판정 코드를 바꿔야 하므로 이번에는 넣지 않았다.

## 3. 봉인 판독 시험의 범위와 한계
| 명령 | 끝까지 도는가 | 비고 |
|---|---|---|
| stage5 | 예. 3배치와 same-shape, 키 줄 전체 | 설계 판독 시험과 같은 입력이다 |
| cases | 예(pass, 판정 10행) | `--design-reading`을 붙이면 거부되는 것도 본다 |
| l1ref | 예(pass, 키 검사 4 run) | 고정 sha는 합성 키 파일로 monkeypatch했다(7차 fixture `l1_key_files`) |
| t8 | 예(pass, 22쌍) | 저장된 main jsonl이 필요하다. 없으면 skip |
| 12a | `l1-hash-record`는 끝까지 돈다 | **t12·dg3-judge의 전체 판정 합성 시험은 판 8에도 없다**(판 8 시험도 단계 기록 거부까지만 본다). 래퍼의 spec 관문·사이드카·표지는 명령과 상관없이 같은 경로다 |
| 12b | 래퍼와 판 7 단계 기록을 통과해 판 5 `decide` 본체까지 간다 | **완결된 decide(VBKN0 b1·b2 전체 셀표)는 만들지 않았다.** 판 5 전체 world는 `test_jp3_12b_tools.py`에 있지만 판 9 이름(VBKN0·`_CM` 태그·d1_settings·사이드카)으로 다시 만들어야 해서 범위가 크다. 필요하면 9차로 맡겨 달라 |

## 4. T9‴ 흉내 (근거 `…\d1_prerun\phase8_checks\`)
- 플러그인은 `t9ppp_plugin\t9ppp_sealed_spec.py`다.
  - `pytest_collection_finish`에서 두 값을 같은 64 hex로 바꾼다: `jp3_ed8_judge.ED9_SPEC_SHA256`과 `RULE_SETS["ed9"]`(`replace(…, spec_sha256=…)`).
  - 대역 값은 `sha256("T9''' imitation, audit B2-1, 2026-11-29")`이다. 실제 봉인값이 아니다.
  - 바꾸기 전 값이 자리표시가 아니면(T9″가 아니면) 멈춘다.
  - 기록은 `record_*.json`에 남긴다: 바꾸기 전과 뒤 값, 수집 수, 결과 건수. 이미 있으면 덮어쓰지 않는다.
  - 코드 파일은 고치지 않았다.
- 실행: `t9ppp_runs.ps1 -Scratch <scratch>`. dynamics-dev, `-p no:cacheprovider`, E코어 마스크 0x0FFF0000으로 돌렸다.

  | run | worktree·HEAD | 플러그인 | 종료 | 결과 |
  |---|---|---|---|---|
  | t9f_plain | ed9-t9f f99d65a6 | 없음 | 0 | 104 passed |
  | t9f_t9ppp | ed9-t9f f99d65a6 | 있음 | 0 | 104 passed |
  | t9e_t9ppp(대조군) | ed9-t9e fda4a990 | 있음 | 1 | 28 failed / 70 passed(judge_tool 9, stage4 13, 12ab 6) |

- 대조군은 감사 B2-1의 실패 시나리오를 재현한다. 옛 시험은 T9‴ 상태에서 새 실패로 P9-4에 멈췄을 것이다. 잠긴 ed9-t9e에는 읽기 실행만 했고, 실행 뒤 `status --ignored`는 0줄이었다.
- 산출물
  - `junit_t9f_plain.xml`, `junit_t9f_t9ppp.xml`, `junit_t9e_t9ppp.xml`
  - `console_*.txt`(와 `.err`)
  - `record_t9f_t9ppp.json`, `record_t9e_t9ppp.json`
  - `t9ppp_runs.json`

## 5. 전체 시험 (T9″ f99d65a6)
- 명령: `full_suite_t9f.ps1`(사본은 근거 폴더). 7차 `junit_t9e.xml`과 같은 정규식 파일 집합이다(목록 `suite_files_t9f.txt`). dynamics-dev 단일 프로세스, E코어 0x0FFF0000, BelowNormal로 돌렸다. C9″ R3 재현 러너가 P코어 0-15를 예약하고 있어서 겹치지 않게 했다. 걸린 시간은 43분 56초다.
- 결과: 2203개 중 2170 passed, 33 skipped, 0 failed(`junit_t9f.xml`, `console_t9f_suite.txt`).
  - 7차보다 6건 많다. 새 봉인 판독 시험 수와 같다.
  - skip 33건(`skips_t9f.json`)의 사유는 7차와 같다(pychrono 31, `X10_BASE_ROOT` 2).
- `junit_skips` 출력 줄: `{"status": "ok", "ok": true, "exit_code": 0, "tool": "junit_skips", "command": "check", "reports": 1, "tests": 2203, "passed": 2170, "failed": 0, "errors": 0, "skipped": 33, "xfailed": 0, "xpassed": 0, "critical_skipped": 0, "error": 0, "warning": 0, "info": 33, "categories": {"skipped": 33}}`
- 실행 뒤 ed9-t9f에 `__pycache__` 폴더 11개가 생겼다. `PYTHONDONTWRITEBYTECODE`를 물려받지 않는 자식 프로세스가 쓴 것으로 보인다(추정). 이번 실행의 것이라 지웠고, 그 뒤 `status --ignored`는 0줄이다. ed9-impl도 0줄이다. **메인이 ed9-t9f를 잠그기 전에 `git -C …\ed9-t9f status --ignored`가 0줄인지 다시 확인하기를 권한다.**
- 잘못된 첫 실행 하나를 공개한다. 처음에 `05_tests` 전체를 dynamics-dev로 돌렸다. hypothesis·pychrono가 없어 수집 오류 4건으로 34초 만에 멈췄다. 그때 생긴 `junit_t9f.xml`(오류 4건)은 바로 지웠고, 7차 파일 집합으로 다시 돌렸다. 지운 파일은 어디에도 인용하지 않았다.
- 정적 점검
  - `ruff check --no-cache`(시험 3파일과 플러그인): All checks passed
  - codespell: 0건
- SUMS: `baseline_check write-sums phase8_checks --recursive` 출력 줄은 `"entries": 19, … "sha256": "113aef8a5c2d0036a76836ca0ad59662716fc805721feb5aec2720982b9b3fd1"`이다.
  - `sums` 검증은 mismatch 0, missing 0이다.
  - `cited_untracked` 20건은 아직 커밋하지 않아서 생긴 것이다.

## 6. 재현 명령표 정정 (7차 6절 대체분)
- **바꾸지 않는 것**: C9″ 실행 부분 전부다(R3a·R3b·R3c, 스캔, c1~c9, x1~x3, 러너 `runner_r3_c9c.ps1`·`steps_r3_c9c.json`). x4 기대값(identical, 입력 job 1363)도 그대로다. stage5 판정 코드가 `fda4a990`·`340c3622`·T9′와 같기 때문이다.
- **단계별 step_check (R2-2)**: 루트마다 sha·종료 코드를 파일로 남긴다.
  - `step_check`는 `--out`이 이미 있으면 **말없이 덮어쓴다**(2026-11-29 확인). 그래서 앞에 거부 조건을 둔다.
  - 공유 도구 sha는 사용 시점에 기록한다.
  ```powershell
  New-Item -ItemType Directory -Force "$R\cmp" | Out-Null
  $tool = 'C:\Users\jinbeom\.claude\tools\verif\step_check.py'
  (Get-FileHash $tool -Algorithm SHA256).Hash.ToLower() | Set-Content -Encoding ascii "$R\cmp\step_check_tool.sha256"
  foreach ($root in 'r3a_off_a756d5cc', 'r3b_on_a756d5cc', 'r3c_diag_a756d5cc') {
      $o = "$R\cmp\step_check_$root.json"
      if (Test-Path $o) { throw "$o exists" }
      & $PyD -I -B $tool "$R\$root\*.done" --form step_ed9 --expect-commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb --out $o --format json
      "$root exit=$LASTEXITCODE"   # 0 이어야 한다; 보고 steps[].done_sha256 = 대상 .done sha
  }
  ```
  - 이 꼴(`--form step_ed9 --out … --format json`)은 C9′ R3 `r3a_off_15d3a4a4`(.done 5개)에서 scratch 출력으로 확인했다. 종료 0, steps_ok 5, 보고에 `steps[].done_sha256` 키가 있다. 확인용 출력은 지웠다.
- **7 R4**
  - 실행 위치: `$WTJ` = `C:\workspace\outrigger_control\.claude\worktrees\ed9-t9f`(T9″ `f99d65a64630fbbacf23c84cd31486dac618a676`)
  - 명령(출력 이름만 바뀜): `& $Py -I -B 04_scripts/04_hydraulic/coupled/jp3_ed8_judge.py stage5 --rule-set ed9 --design-reading --keys $K --grid-keys $J\ed6_design\keys\confirm_b_grid192.json --grid-root C:\workspace\outrigger_control --v0-rows $R\r3b_on_a756d5cc\ho_v0_a1\ed9_heldout_v0.jsonl --step-done $R\r3b_on_a756d5cc\ho_v0.done --v0-rows …\ho_aa2_a1\ed9_heldout_aa2.jsonl --step-done …\ho_aa2.done --v0-rows …\ho_aa3_a1\ed9_heldout_aa3.jsonl --step-done …\ho_aa3.done --same-shape-rows …\same_shape_a1\ed9_heldout_same_shape.jsonl --same-shape-step-done …\same_shape.done --out $R\r4_f99d65a6\ho_k_selection.json`
  - R4는 T9″의 설계 판독이므로 `--design-reading`은 그대로 둔다. T9‴(봉인 뒤) 판정은 이 플래그 없이 돈다. 이 경로는 4절과 새 시험으로 확인했다.
- **8 x4**
  - 명령: `& $PyD -I -B $P\scripts\compare_selection.py --reference $O\r4_c79b009a\ho_k_selection.json --new $R\r4_f99d65a6\ho_k_selection.json --expect-status frozen --expect-run-commit-change 15d3a4a4f0d3244c242e98856d2228160d090b2d a756d5cc0d3656bc3fde6eabe9a33903310dcecb --out $R\cmp\x4.json`
  - 기대: identical(입력 job 1363)
  - `compare_selection.py`는 7차와 같다(바꾸지 않음).
- 7차 `r4_fda4a990`은 띄우지 않았으니 쓸 일이 없다.

## 7. 동작·공개 API 변경
- 판정 코드, 도구, 러너: 바뀐 것 없다.
- 시험
  - fixture `ed9_commit`이 `spec_sha256`도 자리표시로 고정한다. 새 fixture `ed9_sealed`가 생겼다.
  - 시험 이름 하나를 바꿨다: `test_ed9_reading_names_c9_and_a_spec_placeholder` → `…_and_a_placeholder_or_sealed_spec`. junit 이름으로 대조하는 곳이 있으면 영향을 받는다.

## 8. 확인 필요
1. **초안 문면**(규칙 작성자·메인)
   - 11.2 T9″ = `f99d65a6`
   - 7.5.1 314 `<S9R_T9PP_COMMIT>`와 `r4_<8자>` = `f99d65a6`
   - 11.1에 단계별 step_check `--out`·`--format json`과 도구 sha 기록
   - P9-4의 "대상 T9‴ 시험"이 ed9 3파일이면, 4절 흉내 결과가 사전 근거가 된다. 실제 T9‴에서도 같은 명령(플러그인 없이)으로 다시 확인한다.
2. **12a t12/dg3-judge, 12b 완결 decide의 봉인 판독 합성 시험**: 3절 한계다. 판 8에도 없는 범위다. 더할지 정해 달라.
3. **fda4a990의 도달성**: 브랜치 `ed9-impl`은 이제 f99d65a6을 가리킨다. `fda4a990`은 잠긴 worktree `ed9-t9e`의 HEAD로만 남아 있다(`340c3622`·`1f43a1f2`도 같다). 근거로 남기려면 태그나 브랜치를 걸기를 권한다. 메인 몫이다.
4. **step_check `--out` 덮어쓰기**: verif 공통 동작이고 python-expert 소유다. 근거 출력을 덮어쓰지 않게 거부하도록 바꿀지 정해 달라. 지금은 6절 명령의 `Test-Path` 거부로 막았다.

## 위임 필요
- **verif-protocol-auditor**: 새 T9″ `f99d65a6`(시험만 변경, B2-1 해소), T9‴ 흉내 근거(4절), 6절 명령표 재감사
- **control-expert(규칙 작성자)**: 확인 필요 1
- 메인: ed9-t9f 잠금(잠그기 전 `status --ignored` 0줄 확인), 확인 필요 3

## 공개(실제 행위)
- **Read**
  - 감사 `audit_c9c\report_2.md`(Grep으로 B2-1·R2-2 앞뒤 줄)
  - 시험 3파일, `test_ed8_judge.py` 480-530행, `test_ed8_jp3_settings.py` 185-294행
  - 판정 코드: `jp3_12b_judge.py` 1455-1511행·Grep 줄, `jp3_tjr_judge.py` 1204-1243행·Grep 줄, `jp3_ed8_judge.py` 2225-2268행
  - `impl_report_7.md` 6~공개 절, 내 transcript jsonl(7차 시험 파일 집합 명령 줄을 Grep)
- **Grep**: 코드와 시험 경로만 지정했다. j9_runs·judge_smoke·P8-2·판 8 판정서 6·7절 금지 경로는 열지 않았다(Read·Grep·Glob 모두).
- **실행**
  - 시험은 위 4·5절과 같다.
  - `step_check`로 C9′ `r3a_off_15d3a4a4\*.done` 5개를 두 번 읽었다. 정체성 기록이고, 건수·키 이름만 봤다.
  - `cpu-scheduler status` 2회
- **쓰기**
  - 커밋 1개(`ed9-impl`, `reset --soft` 뒤), worktree `ed9-t9f`
  - `phase8_checks\` 19개 파일과 SHA256SUMS
  - ed9-t9f `__pycache__` 11개를 지웠다(이번 실행이 만든 것).
  - scratch: 하위 폴더 `python-ed9impl\`(전부 지움), `python-ed9impl-skips\`(지움)
- 프로세스: 내가 띄운 pytest(PID 36928, 96620 등)만 썼다. 모두 스스로 끝났고 내가 종료한 것은 없다.
