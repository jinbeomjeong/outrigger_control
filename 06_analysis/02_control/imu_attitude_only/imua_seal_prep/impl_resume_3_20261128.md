# 논문 v5 A형 IMU 구현 재개 3 보고 (python-expert, 2026-11-28)

- 근거 규칙: `verif_matrix/v5paper_imua_rules_draft_r12.md`(수정 12) 8절 Q-P1, Q-U7, Q-U8.
- 하지 않은 것: TA 경로 1·2(ta-p1·ta-p2)는 열지도, 고치지도 않았다. 경로 1 판정 도구도 고치지 않았다.
- cad-expert의 C-1r 새 파일(`04_scripts/02_chrono/v5paper_imua_chrono_rows.py`, `05_tests/unit/test_v5paper_imua_chrono_rows.py`)은 건드리지 않았다. worktree에 미커밋 상태로 남아 있다.
- 사용한 스킬: 없음

## 1. 커밋

- `27af79c0`(브랜치 `v5-imua`, 부모 `caa70654` = cad-expert의 C-1 커밋, master 미병합)
  - 내 파일 4개만 커밋했다: `imua_classify.py`, `run_v5.py`, 시험 `test_imua_classify.py`, 새 시험 `test_run_v5_d1_lines.py`.
  - CRLF는 커밋 전에 맞췄다.
- 아래 파일:행은 HEAD `27af79c0` 기준이다. 하네스 화면 파일은 `caa70654` 이후 바뀌지 않았다.

## 2. Q-P1-1: 하네스 기록 끝 규칙 (4.2.1 표 빈칸용)

**공통 루프 `s9_soil_closed_loop.run_case`**

- 첫 READY 기준이다. `t_ready`는 첫 READY 주기에서만 설정된다(581~582행).
- 끝나는 조건
  - `t_ready + HOLD_AFTER_READY_S`(600~601행)
  - FAULT 주기(598~599행)
  - 시간 상한 `RUN_LIMIT_S`(551행 `while`)
- 값
  - `HOLD_AFTER_READY_S` = 환경 변수 `S9_HOLD_S`, 기본 10 s(83행)
  - `RUN_LIMIT_S` = `S9_RUN_LIMIT_S`, 기본 240 s(82행)
- 436.8 실행 명령(`resume_k1_steps.py` 228~305행)은 두 환경 변수를 주지 않는다. `u3_reuse`는 `S9_RUN_LIMIT_S`가 있으면 재사용을 거부한다(150~151행).

| 출력(묶음) | 화면 → 루프 | 기록 끝 $t_{end}$ | 근거(파일:행) |
|---|---|---|---|
| H-1 D-1 steady(H-R-0 66행·H-S-0 54행·H-S-1 3행, 줄은 ×2 ε×2 설정) | `d1_runs._run_steady` → `s9_soil_slope.run_one` → `run_case` | 첫 READY + 10 s, FAULT, 240 s | `d1_runs.py` 119~135, `s9_soil_slope.py` 1643, 위 공통 |
| H-1 D-1 g6(H-R-A 36, H-R-A-J2·S1·stop 각 1, H-S-A 18, H-S-A-J2 1 행) | `d1_runs._run_g6` → `r72_g6_screen.job` → `run_case` | 같음 | `d1_runs.py` 138~151, `r72_g6_screen.py` 389·413 |
| H-1 D-1 event(H-S-C 30, H-S-C-g 6 행) | `d1_runs._run_event`: 기반 실행(`run_base_soil`, 사건 − 0.5 s에서 멈춤) → 사건 가지(`branch_soil`) | **가지 규칙**: t ≥ 사건 + max(12 s, 램프 + 3 s)이면서 READY를 **가장 최근 진입부터** 3 s 유지하면 끝. 상한 사건 + 60 s. 가지에는 FAULT 끝이 없다 | `d1_runs.py` 165~199, `s9_soil_event_screen.py` 97~103(상수)·239~241·412~448 |
| ↳ 사건 시각 | | `ready` 타이밍 = 첫 READY + 5 s, `level` 타이밍 = LOC와 첫 DONE의 중간 | `d1_runs.py` 154~162 |
| ↳ 사건 시각을 못 정한 줄 | 기반 실행만 | 첫 READY + 10 s, FAULT, 240 s(`run_base_soil` 기본 hold = `sl.HOLD_AFTER_READY_S`) | `d1_runs.py` 177~182, `s9_soil_event_screen.py` 358~393 |
| H-3 U-3 slope·h6·h9·x426b(V0·VB 8 출력) | `s9_slope_fix_candidates._slope_record` → `s9_soil_slope.run_one` → `run_case` | 첫 READY + 10 s, FAULT, 240 s. D-1 재사용 줄은 H-1 steady와 같다 | `s9_slope_fix_candidates.py` 2648~2654, 2765~2767 |
| H-3 U-3 p3b(2 출력) | `_p3b_record` → `run_case` | 같음 | `s9_slope_fix_candidates.py` 2748~2752 |
| H-3 U-3 g6(2 출력), C(r72, 2 출력) | `_g6_record` / `r72 rerun_job` → `r72_g6_screen.job` → `run_case` | 같음 | `s9_slope_fix_candidates.py` 2681~2684, `r72_g6_screen.py` 389·413·621~625 |
| H-3 U-3 D(2 출력) | `s9_soil_slope.rerun_one` → `run_one` → `run_case` | 같음 | `s9_soil_slope.py` 1746~1750·1643 |
| **H-3 U-3 g8(2 출력)** | `_g8_record` → `r70_p28_screen.job` → `r69_g8_screen.job` → `r67_g1_screen.run_base` | **첫 READY + 5 s**. 상한 `r51.BASE_LIMIT_S` 170 s. **FAULT에서 끝나지 않는다**(상한까지 돈다) | `s9_slope_fix_candidates.py` 2705~2708, `r70_p28_screen.py` 255, `r69_g8_screen.py` 177, `r67_g1_screen.py` 214·232~235, `r51_reapp_closed_loop.py` 62 |
| H-4 U-6 wide(C2·ABL·IND, IND_LAS: 2 출력) | `b5_baseline_compare.run_job` → `run_case`. slope 124건·g6 118건(`_run_g6` 953행) | 첫 READY + 10 s, FAULT, 240 s(wide에는 `hold_s` 없음) | `b5_baseline_compare.py` 1013~1022 |
| H-4 U-6 main(2 출력) | 같음 | 같음. **A4-G4RR-Fs0·A4-G4RR-Fs8 두 사례만 `hold_s` 30 s**(READY 뒤 RR 바닥 하강 사건) | `b5_baseline_compare.py` 176~179(spec), 1013~1014(덮음) |

- 행 수는 `impl_resume_3_evidence/end_rule_paths.out.txt`에서 왔다. D-1 217행, U-6 242건(slope 124 / g6 118), `hold_s` 있는 사례는 위 2건뿐이다.
- 실측 확인(`end_rule_records.out.txt`): 이번 A형 스모크 기록 15개 모두 $t_{end}$ − 첫 READY = 10.0 s였다.
  - 대상: D-1 steady V0·VB, U-3 slope·D·C(g6), U-6 C2·ABL·IND·IND_LAS
  - 모두 READY 진입이 1회라서 실측만으로는 첫 READY와 마지막 READY를 가를 수 없다. 기준(첫 READY)은 코드에서 확인했다.
  - g8·D-1 event 경로는 스모크하지 않았다(코드 근거만).
- (vi) 기록 끝 조건이 걸리는 범위
  - **첫 READY + hold 경로**: 4.2.1의 Chrono L2b 무사건과 같다. (i)이 성립하고 $k_R$가 첫 READY 진입인 줄은 $t_{end} − t_L$ ≥ 7 s(hold 10 s)여서 걸리지 않는다. 걸리는 것은 READY를 다시 얻어 마지막 진입이 첫 진입보다 뒤인 줄뿐이다. 첫 READY + hold 뒤의 READY 상실은 보이지 않는다.
  - **g8**: hold가 5 s라 첫 진입 기준 (i)이 성립한 줄은 $t_{end} − t_L$ ≥ 2 s여서 역시 걸리지 않는다. 다만 첫 READY + 5 s 뒤의 상실은 보이지 않는다. FAULT가 나도 상한 170 s까지 돈다.
  - **D-1 event 가지**: READY를 다시 3 s 유지해야 끝나므로, 규칙으로 끝난 줄은 READY 상태로 끝난다(E-2 대상 아님). E-2 대상은 사건 + 60 s 상한에서 READY 없이 끝난 줄뿐이다. 이때 상한 전 0.5 s 안의 $t_L$이면 (vi) 평가 불가다.

## 3. Q-P1-2: `run_v5 d1` 키 부분집합 인자 — 없어서 추가

- 새 인자 `run_v5.py d1 --d1-lines <json> --out <새 파일>`
  - 받는 꼴: JSON의 `lines` 또는 `sample` 목록. 원소는 `{key, setting, eps}`. `imua_identity_sample` 출력을 그대로 줄 수 있다(`bundle`이 D-1이 아닌 원소는 건너뛴다).
  - 줄마다 d1 job이 정확히 하나여야 한다. 아니면 종료(규칙 13).
  - job dict는 전체 배치의 것을 그대로 쓴다. 그래서 줄 정체성과 명령 해시를 그대로 비교할 수 있다.
  - d1 배치에서만 쓸 수 있고(`--group` 없이), `--out`이 필수다.
  - identity sidecar에 `d1_lines {path, lines, sha256}`를 남긴다.
- 기존 `--jobs-file`(j9 전용, 봉인 판 5)은 손대지 않았다.
- 시험: `test_run_v5_d1_lines.py` 8건(파일 꼴, 거부 4종, 순서·dict 동일, CLI 제한, `--list`를 다른 폴더에서 끝까지).
- 실측(`d1_lines_smoke/compare.out.txt`): A형 V0 두 줄(`D1|H-S-0|G1|T|flat|K1`, `…J1…`)을 돌렸다. 재개 2에서 별도 구동기로 돈 같은 줄과 job dict·`commands_sha256`(`8f9cba86…`, `319f168a…`)·기록 파일 이름이 같다. sidecar의 `d1_lines` 기록도 확인했다.

## 4. Q-P1-3: `e2_signature` 판정 순서

- `32ed04fc`의 순서: 대상 아님 → 배열 없음 → DONE 없음 → 창 끝 → n·NaN → 성립·불성립.
  - 불성립보다 평가 불가가 먼저라는 점은 이미 맞았다.
  - 다만 첫 평가 불가 사유에서 바로 끝나서, 4.2.1 "기록: 평가 불가 사유(여럿이면 모두)"를 만족하지 못했다.
- 고친 것
  - ① 대상 아님 → ② 평가 불가 사유를 **모두** 모아 `values["not_evaluable_reasons"]`에 남기고, 하나라도 있으면 (i)~(vi) 결과와 무관하게 평가 불가 → ③ 성립·불성립.
  - 평가 불가 줄에도 계산할 수 있는 값($t_R$, $t_L$, $t_D$, 간격, $t_{end}$, $n$, NaN이 없는 (ii)~(v))을 남긴다.
- 시험: (i)이 불성립하면서 (v) 창에 NaN이 있는 줄은 평가 불가다. 사유 여러 개(DONE 없음 + 창 끝)는 모두 기록된다. 대상 아님은 배열 없음보다 먼저다.
- **P-7 대조 13/13 기대대로**(`impl_resume_3_evidence/p7_controls_r12.json`).
  - 양성 5줄: n = 21.
  - $t_{end} − t_L$은 9.4 s 4줄, 7.9 s 1줄(S4)이다.
  - **정정**: 재개 2 보고의 "9.4~9.9 s"는 오기다. 수정 12 4.2절 지적대로 파일 값이 맞다.

## 5. Q-U8: 관문 ID 입력 파일 (형식·자리만)

- 함수
  - `imua_classify.load_gate_ids(path, expected_sha256)`가 확인하는 것: 원시 바이트 SHA-256 일치, UTF-8, CR 없음(LF), `form` = `imua_gate_ids/1`, `bundles`가 정확히 H-1·H-3·H-4·C-5 × E-1~E-7(빈 목록은 "이 묶음에 해당 관문 없음"을 명시하는 값), 항목 이름은 비어 있지 않은 고유 문자열.
  - `gate_in_family(gate_ids, bundle, e_item, failed_item)`: 격자 밖 묶음·E는 `KeyError`다. "관문 밖"으로 읽지 않는다.
- CLI
  - `gate-ids-template --out`: 빈 꼴, LF, 이미 있는 파일은 거부.
  - `check-gate-ids <file> --sha256 <고정 sha>`: 불일치면 종료 2.
- 빈 꼴 예시: `impl_resume_3_evidence/imua_gate_ids.template.json`.
- 실제 파일 `v5paper_imua/imua_gate_ids.json`은 TA 경로 1 항목 이름 표가 나온 뒤 만든다.

## 6. Q-U7: E-1 공개 칸

- `e1_signature`가 값에 `a_has_ready`와 `a_end_reason`(READY 없을 때만, FAULT 이름 또는 `time_limit`)을 남긴다.
- `e1_disclosure(result, size_ok)`가 칸을 나눈다: `within_cap` / `size_exceeded_a_ready` / `size_exceeded_a_no_ready`. (i)이 불성립이거나 평가 불가면 None.
- 분류 규칙(`classify`)과 `delay_s` = +∞ 처리는 바꾸지 않았다.
- `a_end_reason`은 판정 경로가 넘겨야 한다. 분류 구동부(아래 남은 항목)에서 줄의 끝 단계·사건으로 채운다.

## 7. 검증

| 시험 | 결과 |
|---|---|
| 커밋 전 대상 시험(dynamics-dev, `-m "not slow"`): `test_imua_*` 5개, `test_run_v5_d1_lines`, `test_imu_a_harness`, `test_v5_setting_records`, `test_d1_harness_paths` | 91 통과, 0 실패, skip 1, slow 10 제외(`junit_precommit.xml`) |
| 위 skip 1건 | `test_v5_setting_records::test_p3_hash_batch_is_the_22_cases_of_revision_8`("stored main.jsonl not present"). worktree에 저장 자료가 없어서다. 재개 1의 `worktree_tests` 실행에서 통과했고, 이번 변경(`run_v5.main`의 d1 선택)은 이 경로를 바꾸지 않는다. 이번에는 다시 돌리지 않았다 |
| ruff / codespell | 바꾼 줄 위반 0. 남은 E501 3건은 원래 있던 `run_v5.py` 739~748행이다. codespell은 `abl`을 거른다 |
| P-7 대조 | 13/13 |
| `--d1-lines` 실측 | 위 3절 |

- 근거 폴더 `impl_resume_3_evidence\`: SHA256SUMS(`write-sums --recursive`, 15항목, sha `21c790fc…`), `end_rule_paths.py`·`.out.txt`, `end_rule_records.py`·`.out.txt`, `d1_lines_smoke/`(입력, 출력, `_imua` 기록, identity, `compare.py`·`.out.txt`), `p7_controls_r12.json`, `imua_gate_ids.template.json`, `junit_precommit.xml`.

## 8. 동작 변경·공개 API

- `e2_signature`
  - 평가 불가 줄의 `note`가 사유들을 `; `로 이은 문자열이 됐다.
  - `values`에 `not_evaluable_reasons`가 더해졌다.
  - 평가 불가 줄에도 계산 가능한 값이 남는다.
  - 성립·불성립·대상 아님 판정은 바뀌지 않았다(대조 13/13 같음).
- `e1_signature`: 새 키워드 인자 `a_end_reason`, 값 `a_has_ready`·`a_end_reason`. 새로 `e1_disclosure`, `E1Disclosure`, `E1_END_TIME_LIMIT`.
- 새 공개 항목: `GateIds`, `load_gate_ids`, `gate_in_family`, `gate_ids_template`, `GateIdsError`, CLI 하위 명령 2개.
- `run_v5`
  - 새 인자 `--d1-lines`, 함수 `requested_d1_lines`·`select_d1_lines`.
  - `_write_identity(extra=)`. 인자를 주지 않으면 sidecar 내용은 전과 같다.
- 기본(full IMU) 실행 경로는 바뀌지 않았다. `--d1-lines`를 주지 않으면 job 목록이 같다.

## 9. P-7 남은 항목 정리 (Q-P1 6)

| 항목 | 상태 | 다음 |
|---|---|---|
| I-H 50줄 재실행 수단 | D-1: `--d1-lines`로 해결. U-3: 화면별 `--ids-from` 부분 키 파일. U-6: b5 `--ids-from`(case 목록) + `--controllers <해당 제어기>` | `imua_identity_sample` 출력에서 화면별 키 파일과 명령을 만드는 짧은 변환(줄 수 50 = 출력 줄 수 단언). 아직 만들지 않았다. RA 확정 뒤 원하면 만든다 |
| I-H 비교 | 없음 | 436.8 저장 줄의 `commands_sha256`과 50/50 대조. 결합 키는 (묶음, 칸, 키, ε, 제어기)다. 대조 도구가 필요하다 |
| 4.2 분류 구동부 | 없음 | A형 판정 출력 + 436.8 짝 + 기록(`locate_record`) + `imua_gate_ids.json`을 읽어 줄마다 E 항목 분류를 하고, 사유별 셈과 E-1 공개 칸(Q-U7)·E-2 공개 비교를 낸다. **TA 판정 출력 꼴이 정해진 뒤** 만든다 |
| E-1·E-2 기대 건수 | stats 결정 | 수정 12 4.2절에 값이 고정됐다. 스크립트 소유·위치는 Q-S1(stats-design-expert) |
| `u3_neff.py` | stats 결정 | 같음 |
| `imua_expected_imu_sensor.json` | 스크립트 있음(재개 2) | RA checkout에서 dynamics-dev로 생성한다. `chrono_c2`는 C-1 기록으로 `--chrono-result` |
| P-7 대조 RA 재실행 | 후보만 | RA 확정 뒤 같은 `controls` 명령으로 sha를 고정한다 |

## 10. 확인 필요

1. g8 경로는 첫 READY + **5 s**에서 끝나고 FAULT에서 끝나지 않는다. D-1 event 가지는 READY 재유지 3 s 규칙이다. 둘 다 4.2.1 표에 행을 따로 두어야 한다(2절 표). 특히 g8은 "첫 READY + 5 s 뒤의 READY 상실은 보이지 않는다"는 점을 E-2 해석 공개에 넣을지 control-expert가 판단해야 한다.
2. U-6 main의 A4 두 사례는 hold 30 s다. 그 두 사례의 E-2 창은 10 s 사례보다 길다. 공개 표에 사례 이름으로 적을지 정한다.

## 11. 공개 (연 파일·검색 범위·규칙)

- **연 파일(Read)**
  - `v5paper_imua_rules_draft_r12.md`: 600~714, 782~811행
  - v5-imua 하네스 파일 구간
    - `s9_soil_closed_loop.py` 548~603
    - `s9_soil_slope.py` 1628~1655
    - `d1_runs.py` 100~204·489~538
    - `s9_soil_event_screen.py` 380~454
    - `r67_g1_screen.py` 201~245
    - `r69_g8_screen.py` 164~183
    - `r70_p28_screen.py` 247~276
    - `b5_baseline_compare.py` 160~187
    - `d1_rows.py` 160~174
  - 내 코드·시험 파일
- **Grep**: 위 파일들(파일 지정), `04_scripts`의 `*.py`(HOLD·RUN_LIMIT 상수 이름 검색), `04_scripts/03_control/s9`의 `*.py`(`hold_s`).
- **git**: worktree의 `log`·`status`, `show --stat caa70654`.
- 열지 않은 것: `j9_runs`, 경로 2 도구, TA 경로 1·2, cad-expert의 C-1r 파일.
- 규칙 위반 없음. Bash 파이프, heredoc, `python -`는 쓰지 않았다. 프로세스는 내 실행 PID만 기다렸다.
