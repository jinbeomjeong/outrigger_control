# 436.8 경로 1 새 판 판정기 (`*_4368.py`)

규칙: `v5_resume_4368_rules.md` 원판~rev25(`06_analysis/02_control/verif_matrix/`). R4 재판정의 읽기는 R4 공통 블록(sha256 `e451f067db9787c9a8a45b7fc2f3e711970a914b29bc089b37bd94414d259800`)이고, 아래 "R4 경로 1 하네스 도구" 절에 정리했다. rev5 R5-A1이 이 파일들을 하네스 묶음의 경로 1로 지정한다. 기존 판정기(`u3_judge_k1.py`, `judge_stage1_r5.py`, `u9_judge.py`, `las_t3_judge.py`·`las_h7.py`, `d1_runs.judgement`·`d1_select.py`)는 고치지 않았다. `u3_judge_k1.py`는 기록 전용 판이다(R5-A2).

## 공통 계약 (`judge4368_common.py`)

- 판정 전에 원판·rev1~rev25(26판, R4 RD-2)와 rev26(rev26 2절 RD-2, 모두 27판)과 각 `.sha256`을 원시 바이트로 대조한다. 하나라도 다르면 S-1(종료 1)이다. 규칙 폴더는 `--rules-dir`(기본 `verif_matrix`). `resume4368_judge.py`도 같은 27판을 대조한다.
- rev9·rev10의 Chrono 항목(R9-1~R9-6 태그 확인·`law_locked` 형식·LS 행·J11 범위, R10-1·R10-2 LS 판별 입력 경계)은 Chrono 도구(`04_scripts/02_chrono/chrono_rows_judge_4368.py`, `v5_resume_4368_chrono_rows.py gs-check`)에만 적용되고, 이 하네스 판정기들에는 적용되지 않는다(여기서는 봉인 대조만 한다). rev11의 R11-1(줄 종류별 기대 스위치)·R11-2(T4h 찾기)·R11-3(H-6·H-7 명령 해시 기록)은 `resume4368_judge`(`record-check`·`gs`·`dg3-hash --h7`)에만 적용되고, 이 판정기들은 rev11 봉인 대조만 한다. rev12 R12-1(Q-R12-1 = A)부터는 이 판정기들의 J-P3 로드 판독(`h6_judge_4368`·`judge_stage1_4368`·`u9_judge_4368`)도 R11-2대로 찾는다(`judge4368_common.t4h_folders`·`locate_t4h`): 결과 파일의 러너 관례 폴더(`<stem>_t4h/`, 결과 옆 `t4h/`)에서만, 관례 폴더가 없을 때만 `--t4h-dir` 1개, 2개 이상이거나 관례 폴더가 있는데 주면 입력 오류(종료 2, S-11). `job.t4h_dir`는 찾지 않는다. 줄이 `t4h_file`을 기록했는데 0개·2개 이상 잡히면 S-2(③ 줄의 J-P3 멈춤, 구성 규칙으로 대신하지 않음)이고, `t4h_file` 키가 없는 줄만 R3-C8 구성 규칙이다. 출력 `inputs.t4h_folders_R12_1`, U-9는 `t4h_S2_R12_1`.
- 입력·출력 경로는 모두 인자다. 저장 결과 경로를 코드에 두지 않는다.
- 보고서(`--out`)에 다음을 넣는다: 스크립트 sha256, 봉인 대조, R5-A3 정의 차이 항목(`definition_changes`), `git diff --no-index --numstat <기존> <새 판>` 요약(`diff_vs_existing`).
- 종료 코드: 0 판정(발견 없음), 1 발견(멈춤·불일치·`판정 불가`), 2 입력 오류, 3 내부 오류. stdout 마지막 줄은 JSON 요약이다.
- 읽기만 한다. 시뮬레이션을 돌리지 않는다(`d1_judge_4368 --select-out`만 `d1_select.py`를 같은 인터프리터로 부른다).

## 판정기와 정의 차이 (R5-A3 번호)

| 새 판 | 묶음 | 기존 도구 | 정의 차이 | `git diff --no-index --numstat` (+/−, 2026-11-13) |
|---|---|---|---|---|
| `u3_judge_4368.py` | H-3·H-4 | `u3_judge_k1.py` | D-01~D-06 | +514 / −593 |
| `judge_stage1_4368.py` | H-9·H-10 | `v5/paper_runs/scripts/judge_stage1_r5.py` | D-07~D-17 | +692 / −430 |
| `u9_judge_4368.py` | H-5 | `v5/paper_runs/scripts/u9_judge.py` | D-18 | +275 / −180 |
| `las_t3_judge_4368.py` | H-0 | `las_t3_judge.py`, `las_h7.py` | D-20~D-22 | +301 / −848, +288 / −722 |
| `d1_judge_4368.py` | H-1·H-2 | `d1_runs.py`(`judgement`), `d1_select.py` | D-23~D-25(+ rev6 R6-C3) | (커밋 뒤 보고서 `diff_vs_existing`) |
| `h6_judge_4368.py` | H-6 | 없음 | D-19 | 기존 도구 없음(diff 대상 없음) |
| `h8_noise_judge_4368.py` | H-8 | `r79_L3L4_final.py`(`judge`), `r79_sensor_judge.py` | R5-A3 번호 없음(R3-E3·R4-B3·R5-C1~C3) | +569 / −398, +566 / −792(작업 중 값, 최종은 보고서) |

새 판은 기존 모듈을 import해 같은 값 계산(읽기·지표·관문)을 그대로 쓰고, 위 항목만 바꾼다. 그래서 numstat는 파일 전체 차이이고, 판정 정의의 차이는 `definition_changes` 목록이 원본이다.

## 실행 (python-dev, 프로젝트 루트)

```
python -I -B 04_scripts/04_hydraulic/coupled/d1_judge_4368.py --out <r.json> --h1 resume_k1/h1_d1.jsonl --regraded <h1_regraded.jsonl> --select-out <h2_select.json>
python -I -B 04_scripts/04_hydraulic/coupled/u3_judge_4368.py --out <r.json> --u3-dir <U-3 출력 폴더> --v4-dir 06_analysis/02_control/s9 --h1-d1 resume_k1/h1_d1.jsonl --g3 <g3.json> [--k1-report <u3_judge_k1 보고서>]
python -I -B 04_scripts/04_hydraulic/coupled/judge_stage1_4368.py --out <r.json> --h9 resume_k1/h9_stage1.jsonl --h10 resume_k1/h10_reuse_rerun.jsonl [--overlap-ref resume_k1/h10_overlap_t_a.json]
python -I -B 04_scripts/04_hydraulic/coupled/u9_judge_4368.py --out <r.json> --v0 resume_k1/h5_u9_v0.jsonl --h10 resume_k1/h10_reuse_rerun.jsonl [--stored-p3-hash v5/p3_hash.jsonl]
python -I -B 04_scripts/04_hydraulic/coupled/las_t3_judge_4368.py --out <r.json> --r0 <R-0> --r0k <R-0K> --t3 <T-3K> --baseline v5/d1.jsonl --identity <R-0.identity.json> --identity <R-0K...> --identity <T-3K...> --git-at-start <커밋> --import-check <resume4368_judge import-check 보고서>
python -I -B 04_scripts/04_hydraulic/coupled/h8_noise_judge_4368.py --out <r.json> --noise-vb resume_k1/h8_noise_VB.json --noise-v0 resume_k1/h8_noise_V0.json --h6 resume_k1/h6_dg3_v4on.json --seedext-vb resume_k1/h8_seedext_VB.json --seedext-v0 resume_k1/h8_seedext_V0.json --judge-dir <판정기 출력 폴더> --run-judge
python -I -B 04_scripts/04_hydraulic/coupled/h6_judge_4368.py --out <r.json> --h6 resume_k1/h6_dg3_v4on.json --l1-ref resume_k1/h8_noise_VB.json --judge <판정기 출력>/judge_h8_noise_VB.json
```

## H-8 경로 1 집계 (`h8_noise_judge_4368.py`, R5-A1 표 H-8 행)

- 관문 값은 지정 판정기 `r79_sensor_judge.py`가 낸다. `--run-judge`이면 이 도구가 같은 인터프리터로 다음을 돌린다(명령은 보고서 `judge_runs`).
  - VB: `judge-merged <out> <h6> <h8_noise_VB> --s4-late-loc`. dg3 135키를 H-6 줄로 바꿔 판정한다(원판 5.1 H-8, rev1 RV1-3).
  - V0: `judge <out> <h8_noise_V0> --s4-late-loc`.
  - seedext: `judge <out> <h8_seedext_X> <h8_noise_X의 L1 줄만 뽑은 파일> --s4-late-loc`. L1 짝은 같은 설정 잡음 L1 줄이다(R5-C3).
- 줄 등급 재집계: S-4 실패의 원인이 LOC 관문뿐이고 419.8 기록(`base.late_loc_reapproach.is_flag`)이 FLAG면 `S4_late_loc` FLAG(13.2)다. 재접촉은 `strict_fail`만 센다(423.1·407.2). 원인 항목이 없는 S-4 실패는 실패로 두고 목록에 적는다(R5-C2).
- L2: S1 전방·패드 A 제외 n(기대 835), CP 두 근(`beta.ppf`, `binom.cdf` 근). 3 %를 넘으면 H-10이다.
- L1 게이트 네 개수: R4-B3 정의로 실행 기록에서 직접 센다. 판정기 출력의 같은 개수와 다르면 `판정 불가`(S-13)다. 판정기 출력에는 `settings_mismatch`가 없으므로 그 대조는 "대조 대상 없음"(R5-C1)이다.
  - errors 대조 기준: 판정기는 L2·L3의 오류 결과만 적는다. 그래서 대조는 "L2·L3 오류 결과 수"로 하고, 게이트 값은 R4-B3대로 meta `n_errors` + 오류 결과 수다(확인 필요 1).
- seedext: 키·설정별 k/25, CP 두 근, 실패 관문 분포, Fisher 단측 p, 개정 6 9절 문구. 시드 0~4 최상위 `commands_sha256`(F-6)이 잡음 줄과 다르면 H-15다. 기록이 없으면 "기록 불완전"이다.
- "VB 체계적 악화 의심(하네스)" 문구가 나오면 종료 1로 알린다(판정 보고 맨 앞 사용자 확인 항목, 멈춤 아님).

## H-6 등급 (`h6_judge_4368.py`, R4-B6, D-19)

1. 멈춤: J-P3(개정 9 3.2 표, ext_moving `breach_reads` ≥ 1 = H-7, 결함 행 = 설정 결함), J9(`m2_clipped_steps_post_lift` > 0 = H-9), 대체 다리 `n_late` > 0(H-7).
2. 같은 harness·`case_index`·`inner`의 L1 줄(H-8 VB 잡음)에 없던 FAULT 이름(`r79.warn_fault`, S-6 기준)은 `미달`이다.
3. 줄에 `판정 불가`가 있으면 묶음은 `판정 불가`다(원판 8.1 우선순위 판정 불가 > 미달 > 통과).
4. L3 134 실패 수는 기록이다. L2 1줄은 H-8 L2 집계에 들어간다(`h8_noise_judge_4368`이 대체해 센다).
- J-P3 로드 판독은 T4h `rod_pressure_Pa`로 보고, T4h가 없으면 구성 규칙(r79는 두 압력 판독 = 있음)으로 본다(R3-C8). 선언은 줄의 `head_only_declared`(r79는 거짓)다.
- rev8 R8-2: ③ 판별은 줄의 `controller_tag`(`v5_options.is_extend_start_tag`)로만 한다. 태그가 ③이 아닌 줄은 J-P3가 없고(`not_applicable`) 묶음 S-2다(H-6 줄은 ③ 줄). ③ 줄에 `controller_settings["two_pressure.extend_start_rule"]`이 없으면 J-P3 `판정 불가`, `tracked_bound`가 아니면 기존대로 S-2다.

## rev6 반영 (R6-C1~C3)

- F-9 `values.sa4.F_min_after_stop_N`(`verdict_runs.sa4_record`, 기록 전용): 정지 주기(`FAULT_LIFT_STROKE_LIMIT:soil`)부터 실행 끝까지 다리별 1 ms 참 F_cyl(`TRUE_FORCE`) 최소 [N]. 실행이 끝난 행만 읽으므로 명령 해시와 무관하다(시험). `judge_stage1_4368` SA-4 "정지 뒤 네 다리 ≥ F_min"은 F-9로 판정하고, F-9가 없을 때만 이륙 뒤 최소 ≥ F_min이면 참, 아니면 `판정 불가`다.
- `values.pressure.saturation_leg_chunks`의 정의(검증 항목 4 ② "레벨링 실행에서 포화 차단 0회"와 같은지): 신장 중(행 속도 U > `MOVING_SPEED_EPS_M_S`)이면서 참 압력 `TRUE_FORCE / A_p` ≥ 210 bar(릴리프)인 (행, 다리) 표본 수다. 포화 차단은 신장 중인 다리가 릴리프 압력에 닿아야 생기므로, 0이면 포화 차단 0회다. 같은 문장을 줄의 `values.pressure.saturation_rule`(`verdict_metrics.SATURATION_RULE`)에 기록하고, G-S(`resume4368_judge gs`)가 그 값을 대조한다(확인 필요 2).
- `d1_judge_4368`: G6-7 거짓일 때 `preloc_flag_ok` 참 → `P3-8_demoted`(377), 거짓 ∧ `G6-3_Fmin` 참 ∧ FAULT 없음(`final_phase`가 fault·fault_reground 아님) → `P3-8_preloc_loss`(U-S9-G6c). 둘 다 `demoted_items`에 들어간다. `preloc_flag_ok`가 없으면 `판정 불가`이고 `P3-8_unchecked`는 쓰지 않는다.
- `las_t3_judge_4368` K-0(안 b): `.identity.json` `start`·`end`의 `git.head`·`git.is_clean`(`status_porcelain`)·`threads` 다섯·`affinity_mask`·`rules_seals`(모두 `ok`). 제어기·도구 sha는 T-3K 출력의 줄·헤더 정체성(`las_t3_judge._header_problems`), `OUTRIGGER_LOC_SHADOW`는 `resume4368_judge import-check` 보고서(`--import-check`, RV1-9)로 본다. 원본이 없는 항목은 `판정 불가`다.

## 알려진 한계 (판정서에 적을 것)

- `judge_stage1_4368` SA-4 "정지 뒤 네 다리 ≥ F_min"은 F-9로 판정한다(rev6 R6-C1). F-9가 없는 줄만 이륙 뒤 최소(`values.forces.after_liftoff.min_kN`)가 F_min 이상이면 충분 조건으로 참, 미만이면 `판정 불가`다. "포화 차단 0"은 `values.pressure.saturation_leg_chunks` = 0이다(정의는 위 rev6 절, G-S 확인).
- J-P3 로드 판독은 줄의 T4h 파일(`t4h_file`, 결과 파일의 러너 관례 폴더, rev12 R12-1)의 `rod_pressure_Pa`로 본다. `t4h_file` 키가 없는 ③ 줄은 `판정 불가`다(하네스 main 줄에는 구성 근거 규칙이 없다). 기록한 파일이 0개·2개 이상 잡히면 S-2 멈춤이다(rev12 R12-1).
- `las_t3_judge_4368` K-0: 실제 sidecar(`d8x_record.run_identity`)에는 `git.head`·`git.is_clean`·`git.status_porcelain`·`threads`만 있다. `code_diff_sha256`·`c2_sha256`·`tools_sha256`·`OUTRIGGER_LOC_SHADOW`는 없으므로 G-S에서 대응을 정하기 전에는 그 행이 `판정 불가`다. 출력 헤더의 `identity`는 후보로만 보고한다.
- `u3_judge_4368` 이전 판 비교(V0 − v4)는 `u3_judge_k1`의 기록 방식 그대로이고 판정이 아니다.

## R4 경로 1 하네스 도구 (2026-11-16, 브랜치 `z4373-p1harness`, R3f `8a0c843`에서 가름)

- 지시문: `r4_handoff_path1.md`(sha256 `369fb3cd8ccf961ad4587d2710fb0bb9738b384bfd163418a5ad11cb0d1d167d`, 1,408줄). R4 공통 블록 sha256 `e451f067db9787c9a8a45b7fc2f3e711970a914b29bc089b37bd94414d259800`(표지 사이 LF 바이트, 경로 1이 다시 계산해 같음), 규칙 rev25 `c0b778fd3f53996a2caed37e373975afea591b3c798784843cb9e7eeaac6f233`.
- 고친 파일은 R4 허용 목록 (다)뿐이다(rev16:324). `h8_noise_judge_4368.py`는 고치지 않았다(H-8의 J-P3·J11 목록은 `resume4368_judge r4-lists`가 낸다).
- 공개(지시문 1.2 몫): 경로 1 구현자는 뽑은 글머리 P1-17(rev17 R17-2a [사실])의 H-12 첫 파일 관측값(강제 대체 FR 잠긴 표본 초과 1건)을 본 상태에서 `h12`를 만들었다.

### 바꾼 것

| 근거 | 파일 | 내용 |
|---|---|---|
| RD-2, R16-13, rev17~rev25 R4 글머리 | `judge4368_common.py`(`SEALED_RULES`), `resume4368_judge.py`(`SEALED_REVISIONS`) | 봉인 목록 = 원판 + rev1~rev25(26판). 두 목록이 같다(시험) |
| RD-8, RD-7 3 | `judge4368_common.assess_j_p3`·`j_p3_bound`·`breach_reads_problem` | J-P3 입력 = `hydraulics_record.extend_bound_check`(u3·u6 항목은 `v5.` 아래). `breach_reads`가 정수 ≥ 0 4개가 아니면 `판정 불가`(합 0 통과 없음). 같은 항목 최상위 `extend_bound_check`의 `breach_reads`가 다르면 `판정 불가` |
| R16-6, RD-10 | `judge4368_common.assess_j11`, `judge_stage1_4368.j11_items`, `h6_judge_4368.j11` | 실제 대체 다리(`fallback_legs`)의 `n_late_fallback_by_leg`. 멈춤 적용 설정 VB·LS1~LS4(item8·overlap VB 줄은 설정 VB). 멈춤 적용 줄의 블록 결측·값 결측은 `판정 불가`, 기록 설정 줄의 블록 결측은 "입력 없음" |
| R16-7 | `judge_stage1_4368.grid_grade`(`--grid`) | 격자 768 run마다 J-P3. 위반 = `멈춤 H-7` 표지 + RD-7 위반 목록(`미달` 아님), `판정 불가` run 수 |
| R16-3 | `resume4368_judge record-check` | ABL 줄(`controller` ABL ∧ 태그 `ABL_LAS_K1`)은 `require_soil_response` = False. 하나만 맞으면 판별 입력 결함(S-3, G-S S-11) |
| R16-4 | `resume4368_judge` R8-1 재계산 | `v5_setting` V0이고 `hydraulic_options`가 없으면(없음·null) ③ 끔 |
| RD-11 | `resume4368_judge jp-reuse` | 두 저장 J_P 배치 `batch.json` `cases`, 행 수 12 고정(인자 없음), 문자열 `C2Event(...)` 원소만, 기본 이름 비교, 그림자 줄 수 = 1. 입력 문제는 멈춤 표지(S-15, 사건 기록 판독 불가, 그림자 판독 불가)이고 재사용 값을 내지 않는다 |
| RD-7, RD-8, RD-9, RD-10 | `resume4368_judge r4-lists` | 모든 묶음의 R2 결과 파일에서 J-P3 위반(H-6·H-8·H-9 줄+격자·H-10), J11 멈춤(H-6·H-8·H-9·H-10 줄), 멈춤 S-6(H-1·H-3~H-10) 목록, RD-8 형식 수와 표지 `J-P3 입력 형식(RD-8)`(H-1·H-3·H-4), RD-9 ③ 켬 줄·run 수(0이면 S-8 표지), RD-10 수 |
| R16-8 | `resume4368_judge h11` | 8쌍 해시 같음, 키마다 양쪽 1줄, 실행 6건 정체성(R2·clean, 아니면 S-12). 거짓 짝 목록(RD-7 G-3 열) |
| R16-9 6, R17-2a | `resume4368_judge h12` | 공식 `t4h\` 파일만. 강제 대체 네 다리 범위와 실제 대체 다리 범위의 H-7 결론, 다르면 `R17-2a 범위 공백` 표지. 빈 창 막기, 파일 수 3(S-15) |
| R16-11, R16-11b | `resume4368_judge x16-records` | C-9~C-11 8행의 정체성(S-12·S-4)과 기록 항목, P-18 읽기 전제 |
| RD-13 | `resume4368_judge item-list` | 묶음별 항목 목록 파일(고정 바이트) |
| RD-5 | `resume4368_judge key-map` | 제외 키 대응표 초안 |
| RD-1 5, RD-1 4 | `resume4368_judge head-check` | HEAD = M4(아니면 S-12), `--r4`로 허용 목록 파일의 M4·R4 blob sha와 `b9f5707..M4 -- 03_src 02_params` 빈 diff(아니면 S-11) |
| RD-7 1 (G-5·G-6), R16-8 | `u3_judge_4368.py` | G-5·G-6 목록(RD-7 3 표기, `R4` 블록). `--g3`(`h11` 보고서)의 `pass`가 참이 아니면 등급을 내지 않고 멈춘다 |
| 보충 2-1, 3-1, 3-2 | `r4-lists` | dg3 대체 키(`v5/dg3/dg3_v4_on.json` `results[].key`, `cand=current#` 뗌)의 `h8_noise_VB.json` 줄만 J-P3·J11 목록과 그 판정 불가 수에서 뺀다(`h8_seedext_VB.json` 줄은 키가 같아도 그대로 판정·기록). 뺀 줄 수는 `dg3_replaced_excluded`로 따로 내고, RD-9 ③ 켬 줄 수(`p3_units_RD9`)에는 넣는다. H-8 V0 줄의 J11은 기록(목록 밖), J-P3는 해당 없음 |
| 보충 3-3 | `judge4368_common._per_leg`·`min_gap_bar` | J-P3 위반 목록의 최소 간격 [bar]·첫 위반 시각 [s]은 기록 `min_gap_bar`·`first_breach_t_s`의 그 다리 원소를 계산·반올림 없이 옮긴다(Pa 키 환산은 없앴다). 없거나 수가 아니거나 유한이 아니면 `null` |
| 보충 3-4 | (이미 그렇게 구현) | H-10은 `h10_reuse_rerun.jsonl`의 모든 줄(U-9 VB 포함). J-P3는 ③ 켬 태그 줄 전부, J11은 `job.setting` VB·LS1~LS4 줄 전부 |
| 보충 3-5 | (이미 그렇게 구현) | `묶음` 열은 `H-<숫자>`(격자 run `H-9`, G-5·G-6 `H-3`), 정렬은 숫자 순(`H-9` < `H-10`). G-3 거짓 짝 목록에는 `묶음` 열이 없다 |
| 보충 3-6 | `judge4368_common.assess_j11` | 격자 run 설정은 `results[i].v5_setting`만(파일 `meta.v5_setting` 안 씀). 설정이 없으면 J11은 판정 불가(줄에도 같게 적용) |
| 보충 4-1~4-4 | `resume4368_judge r4-inputs` | 4-2 표의 원 결과 파일 43개(RK 21, LK 22, 이름으로 하나씩), 키 원본 5개, V0 저장 격자 4개가 있는지(없으면 S-15). 줄 단위 판: run_v5 줄 `job.setting`, 𝓕 판정 입력 `setting`, u6 `controller`(C2·ABL·IND), 그 밖 파일은 파일마다 하나. 판의 기대 태그와 대조(다르면 S-2, 판별 입력·태그 없음 S-11, u6 ABL 이름·태그 한쪽만 S-3). 파일별 줄 수, H-1(V0 434·VB 434)·H-4(C2·ABL·IND·IND_LAS 각 242)·𝓕(V0 32·VB 32) 판 수, H-9 네 부분(본 1,676, V0 표본 run 84·결과 8, 𝓕 원 실행 192·FS24 각 32, 𝓕 판정 입력 64), 묶음 집합과 0줄 묶음(S-15). H-10 판 수는 기록. `h9_grid_v0/`(V0 768) 있음 여부도 기록 |
| 보충 4-1·4-2 | `r4-lists` | 4-2 표의 파일 이름을 하나씩 읽는다(u3·u6 글롭 없앰). H-9에 V0 표본 4파일을 더해 멈춤 S-6 범위에 넣는다(격자 키·설정 읽기를 `h9_grid_v0_sample/`에도) |
| 보충 4-5(감사 B-2) | `resume4368_judge family-f` | 입력 `h9_family_F.jsonl` 64줄. 꼴(2키 × 16위상 × V0·VB 한 줄씩, `event` FS24, 아니면 S-15), 태그(4-3), k(두 관문 거짓 위상 수), R-1·R-2(m 4, m_Σ 6), R-3(`fault_events` 빈 목록 ∧ `final_phase` ready), R-4(같은 (`key`, `offset_s`) V0에서 참이던 두 관문 밖 관문이 VB에서 거짓, 한쪽에만 있는 관문 이름은 판정 불가). 필드 없음·형 다름은 판정 불가이고 통과로 읽지 않는다. `--grid-root`가 있으면 적용(보충 6-3: 5-1·6-2의 같은 V0 짝으로 조건 계산, 𝓕 VB 행 12개 확인, 조건 참 ∧ 통과 = 12행 두 관문 실패를 v5 기준 H-10 계산에서 뺌, 조건 참 ∧ 실패·판정 불가 = 멈춤 H-10, 조건 거짓 = 기록, 조건 판정 불가 = H-9 격자 판정 불가·멈추고 묻는다). `--vb-dir`·`--v0-dir`(V0 폴더 고정)은 없앴다 |
| 보충 5-1·6-1·6-2 | `resume4368_judge grid-h10`, `grid-v0-sample` | 행 = VB 격자 `h9_grid/grid_*.json`의 run 768개. 짝 열쇠 (파일 stem, `results[i].key`, `event`, `offset_s` ±1e-9 s). V0 짝 출처는 R3-E1·R4-B4 표본 대조(`grid-v0-sample`, `grid-h10` 안에서도 다시 계산): 표본 작업마다 같음·다름·판정 불가(어느 쪽 run이든 짝이 0개·2개 이상, `commands_sha256`이 없거나 문자열이 아님, 같은 키 표본 작업이 하나가 아님; 짝 허용 오차도 1e-9 s). 8개 모두 같음 → 저장 V0 격자, 판정 불가 하나라도 → 출처 판정 불가(`pair_source` "판정 불가", `v0_768_required` null, 다름보다 앞섬), 그 밖(다름 있음) → `h9_grid_v0/`. VB 짝 0개·2개 이상, V0 쪽에만 있는 run은 판정 불가. 태그는 `results[i].controller_tag`만: VB ③ 태그, 짝 출처가 V0 768이면 V0 run은 `final_C4G2_LAS_K1`(S-2·S-11), 저장 V0 격자 run은 대조하지 않음 |
| 보충 5-2 | `grid-h10` | 행 통과 = run `pass`. `pass`가 bool이 아니거나 `gates`가 이름 → bool 사전이 아니거나 `pass` ≠ `gates` 논리곱이면 판정 불가(VB·V0 양쪽). FAULT = VB `fault_events`가 비어 있지 않음(목록이 아니면 판정 불가) |
| 보충 5-3 | `grid-h10` | (가) 원 통과→실패 목록·N_raw, (나) 𝓕 12행 표(양쪽 `pass`·거짓 관문·두 관문 뺀 통과, 관문 이름 집합이 다르거나 두 관문 결측이면 판정 불가), (다) 𝓕 제외 목록·N_F(𝓕 행만 V0·VB 모두 두 관문 뺀 논리곱으로 다시 판정, B안), 기록(실패→통과·실패→실패·통과→통과 수, FAULT 행, 판정 불가 행). 목록 줄(보충 6-1)은 `bundle` H-9, `result_file`(VB 격자 파일의 저장소 상대 경로 = "파일 이름" 열), `location`, `key`, `setting`, `event`, `offset_s`, `vb_false_gates`·`v0_false_gates`(그 run `gates`의 거짓 관문 전부, 𝓕 행도 두 관문을 빼지 않음, 코드 포인트 순), `v0_result_file`·`v0_location`. 정렬은 결과 파일 경로·키·사건 문자열(코드 포인트), 그다음 `offset_s` 수(같으면 위치) |
| 보충 5-4·6-3·6-4 | `grid-h10`, `family-f --grid-root`, `family-f-trigger --grid-root` | 적용 조건은 𝓕 행마다 참·거짓·판정 불가(그 행이 5-1·5-2·5-3 (나)에서 판정 불가), 전체는 참 하나라도 → 참, 아니고 판정 불가 하나라도 → 판정 불가, 아니면 거짓, 짝 출처 판정 불가 → 판정 불가. 세 도구가 같은 짝(`grid_pairing`)으로 같은 값을 낸다. JSON 표현은 `true`·`false`·문자열 `"판정 불가"`. 5-4 표 네 줄(거짓 → N_raw, 참·통과 → N_F, 참·실패/판정 불가 → 쓰지 않음, 판정 불가 → 쓰지 않음·H-9 격자 판정 불가)과 고른 줄. R-1~R-4 결과는 `family-f`를 `h9_family_F.jsonl`에 안에서 다시 돌려 얻는다. 표지는 `h10_marker` = `"멈춤 H-10"`(6-4 세 경우) 또는 `null` 하나뿐이다. FAULT, 판정 불가 행, 짝 출처 판정 불가는 수·목록으로만 내고, 원판 입력 멈춤(S-15·S-2·S-11)은 `input_stops`에 따로 적는다. 종료 코드: `h10_marker`, `input_stops`, FAULT ≥ 1, 판정 불가(행·짝 출처·적용 조건) 가운데 하나라도 있으면 1, 없으면 0 |
| 감사 A-4 | `resume4368_judge head-check` | `--r4`인데 `--files`가 비면 S-11(`all([])` 빈 통과 막기). `git diff`가 실패해도 S-11 |
| 보충 3-7 | (확인, 변경 없음) | `r4-lists`의 u6 `src` 토큰은 `^(rigid|[A-Z][0-9])(\+[A-Z][0-9]@(FL|FR|RL|RR))?$`만 지면 토큰으로 본다(`roll_pos@k0.75` 같은 경사·축척 토큰은 무시). RV1-6 계열 표(`resume_k1_family.py`)는 키 글자가 아니라 러너의 지면 정의(사례 dict `soil`, `r72_g6_screen.parse_soil`, D-1 행, 사건)를 읽으므로 `@k0.75` 토큰을 패치로 읽지 않는다. 경사 키 `H3|J1|B|top|roll_pos@k0.75` 꼴은 사례 `soil`(`J1`)로 균일 연약이다 |
| 보충 2-2 | `r4-lists`, `judge_stage1_4368.grid_grade` | 격자 768 run에도 run 단위 J11과 RD-10(블록 결측 = 판정 불가) |
| 보충 2-4 | `x16-records` | rc = `<OUT>/_runners/logs_*/<짧은 행 이름>_run.done` 첫 줄의 `exit=N`(파일 하나만, `.log`는 읽지 않음). 짧은 행 이름은 `_identity/<짧은 행 이름>_pre.json`의 `case`로 짝짓는다. 파일 0개·2개 이상·`exit=` 없음은 `기록 불완전` |
| 보충 2-5 | `x16-records` | C-10 G6-1~G6-5·G6-7 = 그 행의 P3-1~P3-5·P3-8 값(경로 1 CD-4 정의 `chrono_bundle_grade_4368.p3_items`), G6-6 = FAULT 없음 ∧ READY 도달, `READY_le_120s` 따로. READY 없으면 G6-6·`READY_le_120s` = fail |
| 보충 2-6 | `x16-records` | C-11 LOC 주기 값을 첫 LOC 기준으로, LOC 취소가 있으면(`t_loc_final_s` ≠ 첫 LOC) 최종 LOC 기준 같은 세 값도 |
| 보충 2-7 | `r4-lists` | H-4 u6 b5 기록의 계열을 `src`의 지면 토큰으로 정한다(`case` 이름은 읽지 않음) |
| 보충 2-3 | (코드 변경 없음) | r72 기록의 `gates`가 이미 `G6-2_late_loc_revoked` 강등(`late_loc_rule.late_loc_revoked` 여섯 조건, `r72_g6_screen.py`)을 담고, `u3_judge_4368`은 그 위에 R6-C3 G6-7 분기(`b5_official.demote_preloc_gate`)를 적용한다. 두 강등은 다른 관문(G6-2·G6-7)이라 순서가 결과를 바꾸지 않는다 |

### 경로 1이 고른 읽기 (공개, 판정서 한계 절)

1. (보충 2-2로 바뀜) J11은 줄과 H-9 격자 run 모두에 적용한다. 격자 run은 그 run의 `lock_window_alignment`, 설정은 `results[i].v5_setting`(VB)이다. 처음 커밋(`301c932`)의 "격자 run에는 J11 없음" 읽기는 `815a78a`에서 고쳤다.
2. RD-7 3 "같은 항목에 최상위 `extend_bound_check`"는 항목 바로 아래 키로 읽는다(r79 결과의 사본). u3·u6 항목의 `v5.extend_bound_check`는 대조하지 않는다.
3. H-8 줄의 J-P3: 태그로 ③ 판별, 로드 판독은 줄의 T4h(`t4h_file`) 또는 r79 구성 규칙(두 압력 판독 = 있음), 선언은 줄의 `head_only_declared`(없으면 거짓). H-6의 R8-2 `extend_start_rule` 확인은 H-6 판정기에만 둔다(H-8 r79 기록에는 그 키가 없다).
4. 격자 run: 태그 = `results[i].controller_tag`, 로드 판독 = 구성 규칙(r67·r69 축소 스크린 두 압력 판독, R3-C8 1), 선언 = run의 `head_only_declared`(없으면 거짓).
5. 멈춤 S-6 목록의 계열은 RV1-6 표(`--family-table`), 격자 run은 R2-7, H-4 u6 b5 기록은 `src` 지면 토큰(보충 2-7: `+<토양>@<다리>` 패치, `rigid` 강체, 토양 토큰만 균일, 토큰 없음 미분류; `src` 필드의 `|` 구분 칸 가운데 `^(rigid|[A-Z][0-9])(\+[A-Z][0-9]@(FL|FR|RL|RR))?$`에 맞는 첫 칸). 표가 나누지 못한 키는 `균일 연약`으로 적는다(RV1-6). `해당 없음`·`패치·처방 침하`·`강체`는 목록에 넣지 않는다.
6. RD-7 정렬의 묶음 순서는 번호 순(H-9 < H-10)이다.
7. H-12 실제 대체 다리 범위는 `t4h_replay`(강제 대체 재생)의 다리별 `over_0p6kN_by_leg` 가운데 `meta_json.fallback_start_s`가 있는 다리만 더한다(시각 제한 없음, R17-2a가 말한 두 범위의 글자 그대로). 빈 창 수는 실제 대체 다리마다 `t_s` ≥ `fallback_start_s`(7.6 허용)이고 `locked` = 1이며 작용 명령(앞 주기 `command_m_s`, `t4h_replay`와 같음)이 0인 표본 수다. 실제 대체 다리 하나라도 0이면 그 키는 판정하지 않고 묶음은 `기록 불완전`이다. `recorded_lower_max_abs_N`은 기록만 한다(관문 허용 1e-6 N, R17-1).
8. C-9~C-11 기록 항목의 원본 키: decisions = `controller_meta.slope_clearance_margin.order_gate.decisions`, 토양 모드 시작 = `c2_soil.soil_mode_t_s`, LOC = `c2_soil.t_loc_s`, 최대 행정 = `p3b.P3-5_clearance_stroke.s_motor_max_m`×10³, 끝 rut 틈 = `rut_clearance_end_m`×10³, P3-1~P3-9 = `p3b.checks`, 첫 READY = `phases`의 첫 `ready`, rc = 보충 2-4(위 표), 마지막 표본 = `step_series.npz` `t_s` 끝. C-10 F < F_min 시간 = `fmin-time` 정의(RV1-7·R2-5), G6 = 보충 2-5(경로 1 CD-4 P3 값: `chrono_rows_judge_4368.judge_scm`(행 id 없음)의 D 항목 위에 `chrono_bundle_grade_4368.p3_items`, `--rigid-base` 행의 P3-5는 CD-9대로 `해당 없음(rigid_base)`이고 G6-5도 그 글자 그대로, 두 모듈은 읽기만), 패치 다리 = `args.rigid_base`, 침하 = `p3b_ext.pad_sinkage`. C-11 LOC 주기 = (t_LOC − 0.1 s, t_LOC]의 1 ms 표본(명세 419.8.1), t_LOC = 첫 LOC(`p3b.P3-2_loc.t_loc_first_s`)와 취소가 있을 때 최종 LOC(`t_loc_final_s`, 보충 2-6), W = `p3b.weight_N`, 크롤러 법선 = `step_series.npz` `scm_crawler_normal_N`, LOC 취소 = `p3b.checks.loc_revokes`.
9. `u3_judge_4368`에 `--g3`를 주지 않으면 이전처럼 판정하고 "G-3 not passed" 발견을 남긴다(개발용). R4 판정에서는 `h11` 보고서를 준다.
10. (보충 3-2로 바뀜) dg3 대체 키 제외는 `h8_noise_VB.json` 줄에만 쓴다. `815a78a`에서는 VB 파일 둘 모두에 썼고, `60fc72e`에서 고쳤다. 키 비교는 `cand=current#` 접두를 뗀 키(rev3 R3-D1)다.
11. (보충 6으로 정해짐) `5125134`에서 경로 1이 골랐던 보충 5 읽기 넷(저장 V0 태그 대조 없음, (다) 거짓 관문 전부, 표본 결측 = 출처 미정, 적용 조건은 5-1 짝)은 보충 6-1~6-3에 그대로 들어갔다. 바뀐 것은 목록의 파일 열(이름 → 저장소 상대 경로)과 정렬 첫 열, 짝 열쇠의 파일 stem, 적용 조건 세 값, 표지(FAULT·판정 불가 표지 없앰, `멈춤 H-10` 하나)다(`7ece9a1`).

### RD-5 키 대응표 초안 (`resume4368_judge key-map`)

| 키 | 만드는 곳 | 범주 |
|---|---|---|
| `script`, `script_sha256` | `judge4368_common.run_judge` | 도구 sha·공개 블록 |
| `rules_seal`, `rules_sha256`, `rules_rev*_sha256`, `rules_rev13_to_rev25_sha256` | `run_judge`, `resume4368_judge.main` | 봉인 블록 |
| `definition_changes`, `diff_vs_existing` | `run_judge` | 도구 판·규칙 설명 문자열 |
| `inputs.*`(경로·sha256·`t4h_folders_*`) | 각 판정기 `judge()` | 입력 파일 경로·sha256 블록 |
| `files[].sha256`, `family_table`, `replay`, `root`, `out_root`, `t4h_dir` | `resume4368_judge r4-lists`·`h12`·`x16-records` | 입력 파일 경로·sha256 블록 |
| `out`(요약 줄), `--out` 경로 원소 | `run_judge._finish`, `resume4368_judge.main` | 출력 위치 |
| `rules`, `section`, `rule`, `note`, `method`, `*_note`, `reason`, `problems`·`findings` 문장 | 모든 하위 명령 | 자유 문장 사유 키·규칙 설명 문자열 |
| `head`, `expected_head` | `resume4368_judge head-check` | 판정 도구 checkout 커밋 |
| `r4_block_sha256` | `resume4368_judge` R4 하위 명령 | 도구 판·규칙 설명 문자열 |
| `judge_run`(명령·종료 코드) | `h6_judge_4368`, `h8_noise_judge_4368` | 도구 판·실행 기록 |

### RD-13 항목 목록 (`resume4368_judge item-list`, 파일 `items_<묶음>.json`의 sha256)

| 묶음 | 항목 수 | sha256 |
|---|---|---|
| H-1 | 9 | `ded5c3f00fb0ada368825b857c3d2ee2491acff010aeb925feda69d0b10f6498` |
| H-2 | 2 | `f8943efa4091a0faa761dad6617792f6ec293f00d470c07351cdbb458b1f2e8d` |
| H-3 | 15 | `0128087ad3ce752de80533aa3ca18fc0e771338d818d634ac98e4c514bed2e4c` |
| H-4 | 8 | `a4ea2f5454680990b3e0507c5006bb1605d6c8b652d136ec3335b54068ec1f45` |
| H-5 | 3 | `fd3a629f4966383e87c910a3ba088169e3ed2138561e573a6021e180496b32eb` |
| H-6 | 8 | `13883157e913bbfa661467663c3f933540cdf9a036f379b27c8353ea0a395b16` |
| H-7 | 4 | `15d59085520959510f4a7e47009cb3f9e6229a720d594aa539b4f26523ab239e` |
| H-8 | 12 | `5986162223eacbf4f2bcf811c1d6082c4b35cdab366ee5cb30aa975cf0e52e52` |
| H-9 | 16 | `7af7f2b43342d4baf9a5d0621e000224caea0447b6a3e45a8acd82617a2458a2` |
| H-10 | 12 | `f1ac00fd4b8765fe5da5908a03859283356a43cafe8e39d878926ab3995e0ef8` |
| H-11 | 3 | `13f6732a777e00f0f38fc3724951424e1ea4ab566b9359c25ff0df09162d11a8` |
| H-12 | 7 | `f8a9a72bf1c045e62486e33d090d20a845521faa5541febdcc268747aa1bcc30` |
| C-9 | 6 | `e06fe2dc2551ab6576c9f74d28b25fcd2038b208a87f4c5881bcc76509c6418b` |
| C-10 | 6 | `a58d467f0321c32ecb01357652b25823d4420b60208824741776d93c496f7e56` |
| C-11 | 5 | `d4b88ae520526a1be368ed6569495b40fb3f28bc4fc5042bb3913609147e4d5c` |
| J_P | 6 | `aff3b5c0665a2465aa3749063fd37d7d5f1d398ad89a15055275336f542e3f58` |

### 판정 실행 명령 초안 (RD-1 5, 메인 checkout = M4, PowerShell)

완성본은 메인 세션에 넘긴 `run_judgement_path1_draft.ps1`(경로 1 scratchpad `r4-p1\`)이다. 첫 경로 1 판정 스크립트(`first_judge_harness_b9f5707.ps1`)와 같은 단계 꼴(`Invoke-Logged`, `<Out>/logs/rc.tsv`)이고, 출력은 모두 새 폴더 `judge_<M4 짧은 해시>/harness_path1/`이다. 자리 표시는 `M4_FULL_HASH`, `R4_FULL_HASH` 둘뿐이다.

0. 시작 전에 u3 글롭 18개·u6 글롭 4개를 단언하고, `git status --porcelain --untracked-files=no`가 비었는지 본다(끝에서도 다시). rc.tsv에 `RUNSTART` 줄을 남긴다(감사 A-4).
1. `head-check --expect M4 --r4 R4 --files <경로 1 허용 목록 (다) 14개>`. `-Only`를 줘도 건너뛰지 않는다(감사 A-3). 종료 0이 아니면 아무것도 판정하지 않는다. 경로 2 파일의 RD-1 4 blob 대조는 메인 세션이 git으로 따로 한다.
1b. `r4-inputs`(보충 4-1~4-4). `-Only`와 무관하게 돌고, 종료 0이 아니면 아무것도 판정하지 않는다.
2. `key-map`, `item-list`(판정 출력보다 먼저).
3. 첫 판정의 rev1~rev12 하위 명령을 같은 인자로 새 폴더에: `log_errors.py`, `import-check`, `appendix-a`, `overlap`, 첫 판정 `sidecars.py`의 보존 사본(사본이 없거나 `resume_k1/` 아래 `*.identity.json`이 0개면 멈춘다, 감사 A-4), `resume_k1_family.py <Out>/family_table.json`(계열 표를 이번에 새로 만든다), `anchor-map`, `record-check`, `k1-class`.
4. R4: `h11`, `x16-records`(python-dev), dynamics-dev `t4h_replay.py <Out>/h12_t4h_replay.json <OUT>/H-12/t4h --check-recorded`, `h12`, `jp-reuse --root .`, `r4-lists --family-table <Out>/family_table.json`.
5. 묶음 판정기: `d1_judge_4368 --regraded <Out>/h1_d1_regraded.jsonl`(이번에 새로 만든다), `u3_judge_k1 judge`, `u3_judge_4368 --g3 <Out>/h11.json --k1-report …`, `ind-las`, `u9_judge_4368`, `h8_noise_judge_4368 --run-judge`, `h6_judge_4368 --run-judge`, `dg3-hash`, `keyset` 10개, `judge_stage1_4368 … --grid <격자 4개>`, `grid-v0-sample`, `family-f-trigger --grid-root .`, `family-f --lines h9_family_F.jsonl --grid-root .`(보충 4-5·6-3, 감사 B-2; 두 곳 모두 V0 폴더를 고정하지 않고 5-1·6-2 짝을 쓴다), `grid-h10 --root .`(보충 5·6: 격자 768 run 통과→실패, N_raw·𝓕 표·N_F, 적용 조건, v5 기준 H-10 격자 항), `reagg-items`, `stroke-exposure` 9개.
6. 모든 출력의 sha256을 `sha256_manifest.txt`에(대조 전, RD-6).
7. 끝에서 작업 트리가 깨끗한지 다시 보고, rc.tsv의 마지막 `RUNSTART` 뒤 단계 가운데 종료 코드가 0이 아닌 것이 있으면 그 단계들을 적고 종료 1로 끝낸다(감사 A-3, rc.tsv 관문). 판정 도구의 종료 1은 "발견"일 수도 있으므로 각 보고서를 읽어 가린다.

### sha256 (커밋 `7ece9a1`의 blob, LF 바이트)

| 파일 | sha256 |
|---|---|
| `04_scripts/04_hydraulic/coupled/judge4368_common.py` | `339a51277c064ae98105dc01fadd492f67fb2c1866e3eac675cc2856b34d2a52` |
| `04_scripts/04_hydraulic/coupled/judge_stage1_4368.py` | `5d69e01335b2bd73397e4679423661046a53761cb646b91679834e6b0ae2d4ee` |
| `04_scripts/04_hydraulic/coupled/h6_judge_4368.py` | `e9ae3ed9866dd8cc91ba8db275985544c1ab489bb297f9d672d3f8b7a224c31e` |
| `04_scripts/04_hydraulic/coupled/u3_judge_4368.py` | `b46cfa7cc80211905c1c83c9bce5e8b16c2d567e2cc267b08c68d3854766096e` |
| `04_scripts/04_hydraulic/coupled/h8_noise_judge_4368.py`(변경 없음) | `c037fe9ea8a10c1ba208a441ad2be1218d62841246db001e9d5ba9a54a3acf69` |
| `06_analysis/02_control/verif_matrix/scripts/resume4368_judge.py` | `ac1e84f85b4f4534d11c5248169720ac4f7026a3ab65e96360e8bd650563ffbb` |
| `05_tests/unit/test_judges_4368.py` | `d46ed1568225fc822588ee73c410b82068e9daed2ba7c793efef2168ea912703` |
| `05_tests/unit/test_judges_4368_h6_h8.py` | `ea81a4c6bc526ac8fec9b9b38516e58df89e37916a7f41dbea32cefd7e98b259` |
| `05_tests/unit/test_resume4368.py` | `b8851f7d80a8a185a577dd66f1a3a991511ce0fe60129bc64ee175fd37ac0498` |
| `05_tests/unit/test_resume4368_rev1.py` | `407699a71b2ef6ce06aebe1be0cfd3c53cfe7a67ee513ed02901ae692975cc13` |
| `05_tests/unit/test_resume4368_rev16.py`(새 파일) | `761f3d110da9958453faf35f71e147511e363465ce7509047d4798d3c4f1acc2` |
| `05_tests/unit/test_resume4368_supplement4.py`(새 파일) | `1945148f8c2e05896ee07dbcc0b32fc5ba3399b0099dd4d13d3cacd4f0c1397e` |
| `05_tests/unit/test_resume4368_supplement5.py`(새 파일) | `e443b5539052b73c86ec25a34884430a97ab1db788719d0bd9323204d2c45ae7` |

이 README 자신의 sha256은 이 표에 넣을 수 없다. R4 blob 표(RD-1 2)는 R4를 만든 뒤 메인 세션이 낸다.

### 읽은 것 (RD-6, 경로 1 R4 구현자)

1. 지시문 `r4_handoff_path1.md` 전부(머리, R4 공통 블록, 경로 1 몫, 뽑은 글머리 C-00~C-24, P1-01~P1-27). R4 공통 블록 sha256을 다시 계산했다.
2. 규칙 파일은 봉인 바이트 대조(sha256)만 했고, 지시문에 뽑힌 글머리 밖의 절은 열지 않았다.
3. 코드: 이 표의 경로 1 도구 전부와 그것이 import하는 모듈(`judge_stage1_r5.py`, `u3_judge_k1.py`, `v5_rerun.py` 일부, `lock_window_alignment.py`, `03_src/outrigger_sim/control/extend_start_bound.py`, `03_src/outrigger_sim/control/c2.py`의 결정 기록 형식, `t4h_replay.py`, `resume_k1_identity.py`·`run_v5._write_identity`, `resume_k1_family.py`의 키 형식, `r69_g5_screen.py` import 줄, `chrono_rows_judge_4368.py`의 G6 관문·행 읽기 함수).
4. `<OUT>` 준비물: `_tools/x16_identity.py`, `_tools/harness/h12_t4h_capture.py`, `_tools/rows.json`(키 구조), `_runners/steps_X1.json`, `_runners/logs_X1` 파일 이름과 `.done` 한 줄 형식.
5. R2 결과(`resume_k1/`, `v5_rerun/las_k1/`), `<OUT>/H-11`, `<OUT>/C-9`·`C-10` 한 행의 `result.json`: 키 경로·자료형·건수만 보는 스크립트로 구조를 확인했다(값은 출력하지 않음). 구조 확인 출력에는 일부 키의 자료형(null 여부)과 H-11 8키의 양쪽 건수(각 1)가 있었다. 판정 값은 보지 않았다.
6. 보충 1판(`r4_supplement_1_path1.md`, sha256 `c09aa88991363bff93bd62c3f26995c0ab665e5ac9e2248a82470d2c71a2e510`) 전부. 보충 2 구간 sha256 `a9a15a139843e796c73fd9046cd8cd92ed0dcaeaa14bd41c7cd591aaef9c6452`을 다시 계산해 같았다. 메인 세션이 준 첫 경로 1 판정 스크립트 사본 `first_judge_harness_b9f5707.ps1`·`first_judge_helps_b9f5707.ps1`(명령만). 보충을 반영하며 더 읽은 코드: `chrono_bundle_grade_4368.py`의 `p3_items`·`p36_item`·`_p31_item`·`_p32_item`, `chrono_rows_judge_4368.ready_items`, `r72_g6_screen.py`의 G6 관문·강등 부분, `b5_official.demote_preloc_gate`, `late_loc_rule.py` 머리, `resume_k1_family.py` 머리·u6 줄.
7. 보충 2판(`r4_supplement_2_common.md`, sha256 `62721996ee5b16edb83cb944ce6a12440315ddabb4b83a50f217038fa5fe55e6`) 전부. 보충 3 구간 sha256 `5360becf26cb287662e0a086aad92c367893c628dabcf4752fb97ee072c68ba8`을 다시 계산해 같았다. 3-7 확인을 위해 `resume_k1_family.py`의 지면 판별 함수 전부를 더 읽었다. 보충 3판(`r4_supplement_3_common.md`, sha256 `92b62dcc708fa714850476f1cf03879c3d7e38037ebffe8b4c5a2c0c0f593677`) 전부, 보충 4 구간 sha256 `de45d30170e44a5987e815c41e6cd9580c5f6df89a065803ab0fd2ae7257b497`을 다시 계산해 같았다. 실행 전 감사 A-3·A-4·B-2 지적은 메인 세션의 전달문으로만 받았다(감사 리포트 원문은 열지 않음). 보충 4판(`r4_supplement_4_common.md`, sha256 `7bd7cb1742132623f51e475b78df5687d88857c334ea68ecbece0450292be888`) 전부, 보충 5 구간 sha256 `89cb422d93374bf9cbc99f9a1db90d1d4ee47b153058ce2313a7dffdec7f40e7`을 다시 계산해 같았다. 보충 5를 위해 코드는 이 도구 안의 `grid-v0-sample`·`family-f-trigger`만 더 읽었다. 보충 5판(`r4_supplement_5_common.md`, sha256 `369d162587a5b01177bc3aae7d6b75f24be20a054ec2f7e420c85a149b6b96d8`) 전부, 보충 6 구간 sha256 `0ad43866b82e7f342bfe7e1fb30295b5c47c113c2d02fad5739f8cc40a245fc0`을 다시 계산해 같았다. 첫 판정의 표본 대조 기록(8/8 같음)은 메인 세션 전달문으로만 들었고 도구에 넣지 않았다.
8. 열지 않은 것: 첫 판정 세션 scratchpad의 `judge_b9f5707\sidecars.py`(있는지만 확인), 경로 2 폴더 전부, `judge_b9f5707/`, `h0_judge*`, `gs_harness_*`, scratchpad의 `r4-p2`·`r4-handoff`·`r4-source`·`main`, `<OUT>/H-11/g3_pairs_check.json`.

## rev26 경로 1 보완 (`v5_resume_4368_rules_rev26.md`, 봉인 `f6591836`)

- **봉인 목록(RD-2)**: `judge4368_common.SEALED_RULES`와 `resume4368_judge.SEALED_REVISIONS`에 rev26을 27번째로 더했다. `rules_seal`이 있는 출력마다 기존 꼴의 칸이 하나 생긴다(파일 꼴 `{pinned_sha256, file_sha256, seal_file_sha256}`, revisions 꼴 `{expected_sha256, seal_file_sha256, rules_file_sha256}`; `u3_judge.json`의 `G-3.rules_seal`은 `h11.json`을 옮긴 것이라 함께 생긴다). 판→sha 지도 `rules_rev13_to_rev25_sha256`에는 넣지 않았다.
- **R26-2**: `ind-las` 출력에 `state` = `status`(`기록 완료`/`기록 불완전`)와 `markers`를 더한다. 값은 `record_state`·`adapter_defect`·`gate_unreadable`에서 1.2 표대로 정한다(`ind_las_record_words`). 다른 필드와 종료 코드는 그대로다. `IND_LAS:` 표지는 `r4_lists`로 옮기지 않는다.
- **R26-3**: `r4-inputs`는 u6 저장 줄(IND_LAS 두 파일 포함)마다 `controller`와 `v5.controller_tag`를 읽는다. C2·ABL·IND·IND_LAS와 각각 `final_C4G2_P3_LAS_K1`·`ABL_LAS_K1`·`IND`·`IND_LAS`가 그대로 같을 때만 통과하고, 그 밖(필드 결측, 표에 없는 이름 포함)은 S-2다(`u6_line_check`). 보충 4-3의 u6 ABL 한쪽 S-3·결측 S-11은 u6 줄에서 S-2로 바뀌었다. 파일 머리 메타 블록과 최상위 `controller_tag`는 읽지 않고, 접미사를 떼지 않는다.
- **`--tag-mode {4368,imua}`**: `resume4368_judge.py`의 모든 하위 명령과 `u3_judge_4368.py`가 받는다(기본 4368, 436.8 재판정은 주지 않음). `imua`에서는 4.1 태그(보충 4-3 종류 표, R26-3, R8-1 재계산, rev16 ABL 판별, R11-3 ③ 갈림)에 `_IMUA`를 붙여 비교한다. 모드는 출력에 적지 않는다. `u3_judge_k1.judge_u6`의 U-6 G-2 태그 표는 허용 목록 밖이라 모드를 받지 않는다(A형 TA 몫).
- 시험: `05_tests/unit/test_resume4368_supplement4.py` 끝 절(합성 고정물만), `test_resume4368_rev16.py`의 봉인 목록 시험.

## TA 경로 1 보완 P1A (v5 논문 A형, 규칙 초안 `v5paper_imua_rules_draft_r11.md`·수정 12의 3.3.1·3.3.2)

- 공용 읽기는 새 파일 `imua_judge_mode.py` 하나에 둔다(기대 `imu_sensor` 칸 읽기, JSON 값 비교, 줄의 칸 고르기, `--allowed-src-changes` 목록 읽기, [정의 A-3] 행 수). `judge4368_common.py`는 고치지 않았다(H_I도 바꾸는 파일이라 재적용 겹침을 피함, 수정 12 Q-U9).
- **[정의 A-5]** `resume4368_judge head-check --allowed-src-changes <파일>`: `--r4`가 있으면 `b9f5707..<expect> -- 03_src 02_params` 변경 집합이 목록과 정확히 같아야 하고, 아니면 기존 표지 `S-11 (RD-1 4)`다. 목록·sha·차이는 `allowed_src_changes`에 적는다. 인자가 없으면 T26′ 동작 그대로다. 파일 꼴이 틀리면 종료 2.
- **`--tag-mode imua`** (`resume4368_judge`): [정의 A-4] 밖 묶음의 하위 명령(`jp-reuse`, `oc5`, `fmin-time`, `keyset`, `dg3-hash`, `grid-v0-sample`, `family-f-trigger`, `family-f`, `grid-h10`, `h11`, `h12`, `x16-records`)은 종료 2. `r4-inputs`·`r4-lists`는 `--imua-h1`·`--imua-rerun-dir`(2.1 A형 위치, 파일 이름은 436.8과 같음)의 H-1·H-3·H-4 파일만 읽는다. `r4-inputs`는 `--imu-sensor-expected`로 모든 줄의 `imu_sensor` 블록 전체를 비교하고(다르면 S-2), H-1 868·H-3 2,228·H-4 726·IND_LAS 242를 확인한다(다르면 S-15). `item-list`는 H-1·H-3·H-4 목록만 쓴다. A형 인자는 4368 모드에서 종료 2.
- **`u3_judge_4368 --tag-mode imua --imu-sensor-expected <파일>`**: U-3 G-2 태그에 더해 U-6 G-2 태그(C2·ABL·IND + `_IMUA`)를 바꾸고(`judge_u6`), 모든 레코드의 `v5.imu_sensor`를 G-2 필드로 본다(`g2_problems`; IND·IND_LAS는 `harness_ind`). 4368 모드의 U-6은 `u3_judge_k1.judge_u6` 그대로다. `u3_judge_k1.py`는 고치지 않는다(원판 7.1·`test_u3_judge_k1_differs_only_in_tags_and_paths`: `u3_judge.py`와 태그·경로만 다른 사본). 그래서 `u3_judge_k1`에는 A형 모드가 없다.
- Chrono C-5는 `04_scripts/02_chrono/chrono_bundle_grade_4368.py --tag-mode imua`(같은 폴더 README 9절 끝).
- 시험: `05_tests/unit/test_imua_ta_path1.py`(합성 고정물, 작업 폴더를 입력 밖에 두고 `main`까지).
- **수정 14 보완(P1A 두 번째 판, 2026-11-29)**
  - `resume4368_judge source-check`(새 하위 명령): Chrono 실행본(J-2c·A형)에는 head-check가 없으므로 원 러너 판정기·t45 재생 전에 돌린다. HEAD = `--expect`(S-12), [정의 A-5], [정의 A-10] (b) `run_S6C.py` R2 대비 변경 없음, (c) `run_S8C.py`의 R2 뒤 커밋 = `t45_provenance.json` `run_S8C_commits`, (d) `main` 안 `if args.action == "judge":` 문과 그 문이 이름으로 부르는 최상위 정의의 소스(LF)가 R2와 같음. 하나라도 어기면 S-11. 기록 블록 `allowed_src_changes`, `runner_code_A10`.
  - [정의 A-6] 봉인 입력 sha: `--imu-sensor-expected-sha256`(imua에서 파일과 함께 필수), `--allowed-src-changes-sha256`(주면 확인, J-2는 주지 않음), `source-check`의 두 sha(필수). 다르면 종료 2.
  - [정의 A-12] (가): imua에서 `anchor-map`과 `k1-class --anchor-map`은 종료 2. `k1-class`는 앵커 없이 (다)로 돈다.
- **수정 15 보완(P1A″, Q-U20)**: `source-check` (d)의 판정 분기 구간은 `If`의 조건식과 본문(`orelse` 제외)이다. 정의 구간은 그 구간에 직접 나오는 이름 가운데 `run_S8C.py` 최상위에서 묶인 이름의 최상위 문(함수·클래스·대입·`import`·`from … import`, 그 이름을 묶는 문 전부)이다. 이름 집합도 R2와 같아야 한다. 결과 키에 `names`(R2·HEAD 목록)·`name_sets_equal`·`has_orelse`를 더했다.
