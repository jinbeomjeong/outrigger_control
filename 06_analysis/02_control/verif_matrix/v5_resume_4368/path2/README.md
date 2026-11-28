# 436.8 경로 2 독립 재집계 도구 (`p2_4368.py`)

- 규칙: 원판 `../../v5_resume_4368_rules.md`(sha256 `9019b405…`), rev1 `../../v5_resume_4368_rules_rev1.md`(`d9094fda…`), rev2 `../../v5_resume_4368_rules_rev2.md`(`497e4614…`). 앞 판과 다르면 뒤 판을 따른다. 세 파일의 sha256과 `.sha256` 기록, LF·BOM 없음을 실행할 때마다 확인한다. 봉인 규칙 파일은 raw sha만 쓴다. 하나라도 어긋나면 **종료 2(S-1)**로 멈춘다. 부록 A 33개 파일도 확인한다. raw가 다르고 CRLF→LF로 바꾼 sha만 같으면 통과로 둔다(rev2 R2-9). 그 파일은 출력 `seals.eol_only_detail`에 raw·LF sha와 "CRLF 변환만 다름"을 적는다(판정서 공개용).
- 작성자: dynamics-expert(경로 2, 사용자 결정 2026-11-13). 경로 1 도구와 그 출력은 보지 않았다(규칙 9.2). 읽은 것은 아래 "독립성 공개"에 있다.
- 환경: `conda run -n dynamics-dev python -I -B p2_4368.py ...`. 표준 라이브러리와 numpy만 쓴다(npz 읽기). 프로젝트 모듈 가운데 import하는 것은 `v5_options.is_extend_start_tag` 하나다(규칙 4.1이 ③ 판별을 이 함수로만 하라고 정한다).
- 공통 CLI: `--repo <루트>`(기본은 이 파일에서 다섯 단계 위), `--out <JSON>`. 종료 코드는 0(멈춤·실패·판정 불가 없음), 1(실패, 판정 불가, K-10 차이), 2(멈춤 S-*, 규칙 sha 불일치), 3(도구 오류)이다. stdout 마지막 줄은 JSON 요약이고 `tool_sha256`, `status`, `exit`, `out_sha256`, `stop_codes`를 담는다.

## 하위 명령과 규칙 절

| 하위 명령 | 입력 | 규칙 절 | 내는 것 |
|---|---|---|---|
| `seal` | – | 머리, 3 A-2, 8.2 S-1, 부록 A | 규칙·rev1·부록 A sha |
| `harness --manifest m.json` | 하네스 출력 파일 목록 | 4.1, 4.2, 5.1, 7.2, 9.3, RV1-2·3·6·9·12 | 묶음별 줄 수, 태그 표, 계열 표, K1 분류 표, 저장 해시 대조, 멈춤·판정 불가 목록 |
| `anchors [--h1 h1_d1.jsonl]` | 저장 앵커 5개(부록 B sha 확인) + H-1 | 10 P-1·P-2, RV1-5, S-7 | 앵커 선택 수(8/184/216/165/291), P-1 408줄·P-2 456줄 해시 대조 |
| `chrono --batch D [--batch D2 …] [--gs] [--check-counts] [--c2-expected N] [--c2-psc N]` | Chrono `batch.json` + 행 결과 | 4.1, 4.2, 5.2, 6, 7.2, 7.4, 9.1 C-8, 11.2, RV1-10 a·b·f·g·h | 행별 태그·금지 인자·기록 확인·정체성·K1 분류·$R_c$·1 ms 재계산·O-C5 등급, 시작 조건 밖 행 목록 |
| `oc5k --row C-8a\|C-8b --probe p1.json [--probe …]` | probe `result.json`(시작 조건 키·바닥 인자·`duration`만 읽음) | 5.4-3~8, RV1-10 d·e, S-10 | 축척 $k$ 순서, 바닥 각, probe 수 |
| `jp --shadow shadow_jp_b0.jsonl --batch <V5-JP-VB> --batch <V5-JP-V0>` | 저장 J_P 12행 `controller_events.json` | 7.3 | 조건 1·2와 재사용 여부 |
| `openloop --run LABEL=<run_dir> […]` | 열린 루프 `result.json` + `series.npz` | 5.3, 7.5, 9.1 C-6·C-7 | `openloop_compare.py`의 `analyse` 값, 명세 11047 FLAG, 경로 2 가정 속도비 |
| `compare --a A.json --b B.json [--map map.json]` | 확정된 두 출력 | 9.2 K-10 | 차이 목록 |

### harness 목록 파일 꼴

```json
{"files": [
  {"bundle": "H-1", "path": "06_analysis/03_hydraulic/coupled/v5/resume_k1/h1_d1.jsonl",
   "format": "run_v5_jsonl", "kind": "V0", "expect_lines": 434},
  {"bundle": "H-10", "path": ".../h10_reuse_rerun.jsonl", "format": "run_v5_jsonl", "kind": "VB",
   "stored": "06_analysis/03_hydraulic/coupled/v5/main.jsonl"}
]}
```

- `format`: `run_v5_jsonl`(줄 최상위 `resume_k1`), `u3_json`(`records[].v5.resume_k1`), `r79_json`(`results[].resume_k1`), `grid_json`(`results[i].runs[j].resume_k1`).
- `kind` → 기대 태그(규칙 4.1, RV1-3.2): `V0`·`V0v`·`S6SEED`·`V3`·`H7`·`NOP3` → `final_C4G2_LAS_K1`, `VB`·`LS`·`H6` → `final_C4G2_P3_LAS_K1`, `ABL` → `ABL_LAS_K1`, `IND` → `IND`, `IND_LAS` → `IND_LAS`. 한 파일에 두 판이 섞이면 행마다 S-2가 난다. `H6`·`H7`이면 `two_pressure.extend_start_rule`도 본다(키가 없으면 기록만).
- `stored`(선택): 미작동 줄의 명령 해시를 대조할 저장 파일(규칙 7.2 "저장 행 해시"). 어느 저장 파일이 앵커인지는 판정서가 정한다. H-1은 `stored` 대신 `anchors`를 쓴다.
- 묶음 줄 수는 rev1 값(H-1 868, H-3 2,228, H-4 968, H-5 14, H-6·H-7 각 135, H-8 3,106, H-9 1,676, H-10 440)과 대조한다(S-15). H-4의 IND와 IND_LAS 파일은 각각 242줄이어야 한다.

## 정의 (경로 2가 규칙 문장에서 정한 것)

| 항목 | 경로 2 정의 | 근거 |
|---|---|---|
| 줄 키 | run_v5: `job`에서 `mask`·`t4h_dir`를 뺀 정렬 JSON. 그 밖: `key` → `id` → `case`, `controller`가 있으면 `\|<controller>`. 격자 run: 부모 `key` + `\|runs[j]` | 입력 키 사실, RV1-5 |
| K1 막힘 | `decisions` 항목에서 `would_block` ∧ `r4_due_without_gate` | 7.2 |
| 미작동 | LAS-b `start_s`가 None(키가 없어도 None) ∧ 모든 `would_block` 거짓 | 7.2, 입력 키 사실 |
| `would_block` 참 ∧ `r4_due` 거짓, 또는 `applied` 참 ∧ `r4_due` 거짓 | 기록 모순: 그 줄은 `판정 불가`, 묶음은 **S-5** | rev2 R2-1 |
| `_SKIPPED:order` 수 | 줄 `events`(전체 목록일 때) → `event_names` 개수 → `resume_k1.event_counts.flat_soil_margin_skipped_order` 순. Chrono는 `events[]`, 없으면 `controller_events.json`. 이름 완전 일치 | 7.2, 7.3-3 |
| 지면 계열 | `@`가 든 토큰(패치 `토양@다리`, 처방 침하 `c-mid@다리`) → 패치·처방. `rigid` 토큰 → 강체. 토양 이름(G1·G5·J1·J2·S1·S2)만 → 균일 연약. 그 밖 → 미분류. D-1은 `job.d1`의 `base`·`patch_leg`·`patch_soil`·`sink`를 먼저 본다. Chrono: L2b·L1-R → 강체, `rigid_base`·`soil_patch` → 패치, `soil`만 → 균일 | 7.2, RV1-6(경로 1 계열 표는 쓰지 않음) |
| 미분류 + K1 막힘 | 균일과 같게 S-6 | RV1-6, rev2 R2-7 |
| 격자(r67·r69) run | 파일 `meta.spec` = `rev. 67 (G1 / G2 / G7 reduced screen)` ∧ run `event` ∈ {G4, RE1bF, FS24} → 패치·처방, 그 밖 → 미분류(균일로 다룸). 키 문자열은 쓰지 않는다 | rev2 R2-7 |
| LAS-b `start_s` | 블록이 있고 키가 없거나 None → 시작 안 함. 블록이 없으면 판정 불가. C-4 끔 팔은 'LAS 없음' | rev2 R2-2 |
| `applicable` 거짓 | IND·IND_LAS에서는 "해당 없음"으로 세고 분류·4.2 확인을 하지 않는다. 다른 종류 줄이면 S-3 | RV1-6 덧붙임 |
| LAS-b 설정 9값 | `enable` True, `sum_on_fraction_W` 0.6, `light_leg_fraction_of_F_min` 3.5, `slow_mean_fraction` 0.16, `sum_off_fraction_W` 0.85, `off_periods` 5, `max_s` 1.5, `rho_on` 0.18, `require_soil_response` True(ABL은 False). 키 `min_active_periods`·`end_ramp_periods`가 있으면 0이어야 한다(P0) | 4.2, 명세 436 설정 표 |
| L2b·L1-R 4.2 확인 | 요청 = argv(`--k1-order-gate`가 없으면 `preset`, 있으면 S-3), 적용 = `controller_meta.slope_clearance_margin.order_gate.enabled`. `controller_meta`나 그 키가 없으면 판정 불가 + S-3 | rev2 R2-3 |
| 이탈 시각 $t_d$ | `step_series.npz`의 `scm_crawler_normal_N` < 0.01 `p3b.weight_N`이 0.1 s 이상 이어지는 첫 구간의 첫 표본 | `p3b.departure.rule` 문자열(P3a-2) |
| $F^{a}_{min}$ | $t \ge t_d$의 1 ms `F_cyl_N` 다리별 최소 | 2절 기호 표 |
| $F<F_{min}$ 시간, $F<F_{min}$+2 kN 시간 | $t_D$ = `step_series.npz` `scm_crawler_normal_N` < 0.01 `p3b.weight_N`이 0.1 s 이상 이어지는 첫 구간의 첫 표본. 창 $[t_D, t_D + 8\,\mathrm{s}]$(실행이 먼저 끝나면 `window_truncated_at_run_end`) 안의 표본 수 × $\Delta t$. 다리별 값과 네 다리 최대를 낸다. $t_D$ 뒤 실행 끝까지의 전체 창 값은 기록만 한다. $t_D$가 정의되지 않으면 판정 불가. 저장 P5r4 A1·A3·A5에서 $t_d$·RL 최소·두 시간이 판정서 8.2 표와 같다(0/131, 195/362, 67/161 ms) | rev2 R2-5 |
| O-C5 $m$·멈춤 | $R_c \le 1$일 때 경로 2 $m$(1 ms, $t \ge t_D$ 다리별 최소의 최소)으로 처리 칸을 낸다(멈춤 / 여유 기록 / 기록). `result.json` 최소로 정한 칸도 함께 낸다. 어느 쪽이든 $m < F_{min}$이면 S-9이다. 두 경로 칸이 다른지의 비교는 판정서에서 한다 | 7.4, rev2 R2-6 |
| $R_c$ | 기록된 `crawler_attitude_deg`로 $\lvert\phi_c\rvert/4.4 + \lvert\theta_c\rvert/3.2$ 재계산. 기록값과 K-10 허용 밖이면 기록 | 2절, 9.1 C-8 |
| 열린 루프 | `openloop_compare.py`의 `first_run`·`plane_fit`·`analyse`와 상수만 AST로 꺼내 실행한다(모듈 끝의 저장 행 실행은 하지 않음). 속도비 두 가지: `r_vu` = 다리별로 `flow_series.npz` 1 ms 행 가운데 8.5 s < t ≤ 끝 ∧ u ≥ 0.1 v_max인 행의 v/u 중앙값(P-10 대조, V0는 해당 없음). `r_v` = 10 s ≤ t ≤ 20 s 구간 첫·끝 표본의 `s_motor` 차 / 시간 / v_max(P-11·P-11b 대조). v_max = YAML `actuator.max_speed_m_s`. 저장 J1 VB_prop `r_vu` 0.8947 × 4, J1 VB_FB `r_v` 0.8769로 판정서 값과 같다 | rev2 R2-4 |

## H-1·H-2: `p2_d1.py` (원 규칙 `d1_selection_rules.md` + rev1)

- 실행: `conda run -n dynamics-dev python -I -B p2_d1.py --h1 <resume_k1/h1_d1.jsonl> --out <x.json>`. 실행할 때마다 436.8 원판·rev1·부록 A sha와 D-1 규칙 두 파일 sha를 확인한다. 핵심 함수는 `p2_4368.py`에서 가져오므로 출력에 두 파일 sha가 모두 찍힌다.
- 종료 코드(원 규칙 12절과 같은 뜻): 0 = 선별 완료, 1 = 관문 G-1·G-3·G-4 멈춤 또는 교차 확인 차이, 2 = G-2 입력 누락 또는 규칙 sha 불일치, 3 = 도구 오류.
- 경로 2가 다시 세는 것:
  - 관문 G-1~G-4(10절). G-1은 H-R 105조합·420실행, H-S 106·424, H-S-C-g 6·24로 대조한다.
  - 여유 $m$(4.1). $T_{lim}$은 rev1 1절 문장으로 경로 2가 다시 정하고, 기록된 `t_ready_limit_s`와 다르면 실패로 적는다.
  - 후보 등급·$m$과 순위·동점(4.2·4.3), 기준선 실패 둘째 행.
  - S1(5절), S2(6절, fup-rec 제외 규칙), S3 촉발 T1~T3(7절).
  - 8절 크롤러 ×3 규칙(전체 $m$과 항별).
  - C-2 행 수(RV1-10 g의 S-15 대조값: `C2_selected_rows.n_rows_selected`, `n_psc_rows`).
- 실행 등급: 순위에는 3절 입력 `d1.verdict`를 쓴다(선별 규칙이 이 필드로 정의돼 있다). 경로 2는 11절 H-R 항목 가운데 기록된 하네스 값으로 정의되는 다섯 항목을 다시 판정해 기록 등급과 대조한다. 다섯 항목은 이륙 뒤 1 ms 최소 ≥ $F_{min}$, 끝 자세 ≤ 0.2°, READY ≤ 한계, 이동 ≤ 180 bar, FAULT 0이다. 어긋나면 실패로 적는다(436.8 S-13 후보). H-S의 P3·G6·E 항목과 H-R의 잠김 350 bar·G6 항목은 기록 값에 판정 정의가 닫혀 있지 않아 다시 판정하지 않는다(확인 필요 D-4).
- 동작 확인(판정 아님): 저장 기준선 `v5/d1.jsonl`(LAS-b 전, 868실행)에 돌렸다.
  - 교차 확인 차이 0, READY 한계 차이 0이었다.
  - G-3 멈춤 1건 `D1|H-R-A|rigid+J1@FR|T|diag-op|K1`이 나왔다. 436.8 P-4가 적은 옛 G-3 정지 행과 같다.
- 시험 `test_p2_d1.py`(11개)는 원 규칙 12.1 봉인 시험값 #1~#8과 관문·교차 확인을 다룬다.

## H-3·H-4: `p2_u3.py` (원 규칙 `u3_u6_rerun_rules.md` + rev1 + rev2, 436.8 7.1 rev3 몫)

- 실행: `p2_u3.py --u3 V0=<las_k1/u3_x_V0.json> --u3 VB=<…_VB.json> [… 묶음 파일 전부] --u6 ALL=<u6_b5_wide_VB.json> --u6 ALL=<u6_b5_main_VB.json> --u6 IND_LAS=<…_VB_IND_LAS.json> --h1 <resume_k1/h1_d1.jsonl> --out x.json`. 실행할 때마다 436.8 sha와 u3_u6 규칙 세 판 sha를 확인한다.
- 종료 코드: 0 = 이상 없음, 1 = 등급 판정 불가 또는 G-5(VB 고유 실패, 묻기), 2 = 관문 G-1·G-2·G-4·G-6 또는 규칙 sha 불일치, 3 = 도구 오류.
- U-3에서 다시 세는 것:
  - G-1: 키 1,114 × V0·VB. suite 이름이 원 규칙에 있는 묶음은 suite별로 센다(slope 110, h6 26, h9 24, g6 116, g8 516, p3b 171). 나머지 suite는 합 151(연구 B 84 + C 34 + D 33)로 센다. V0·VB 키 집합이 같아야 한다.
  - G-2: v5 meta 6칸과 태그. 한 파일 안의 태그가 하나여야 한다.
  - G-4: VB 실행을 태그가 아니라 파일 설정으로 고른다. 헤드 전용 묶음은 `no_rod_reading`·선언 있음·로드 판독 없음이어야 하고, g8은 로드 판독 있음·J-P3 `pass`여야 한다. 고른 수가 0이거나 VB 키 수와 다르면 멈춘다.
  - G-6: g8 VB의 로드 대체 사건이 0이어야 한다.
  - 5.1: 4×4 등급 이동표, VB 고유 실패(G-5), 기준선 실패, VB 개선, 통과↔안전 종료, 다섯 가지 차, 묶음 문구 개수.
  - 6절 D-1 재사용: eps 0·같은 설정의 D-1 줄 1개, 태그 승계, 명령 해시가 같은지.
- U-6에서 다시 세는 것: 제어기별(C2·ABL·IND, 기록 열 IND_LAS) 사례 수 242, lite 통과 수, 공식 판정 분포, C2 안전 종료 수, `crawler_liftoff_fail` 수, 태그(③은 C2만), IND_LAS ↔ IND 명령 해시가 같은 수.
- 등급 사상(경로 2 정의):
  - `verdict` `pass`이고 `flags`가 비어 있음 → 통과
  - `pass`이고 `flags`가 있거나 `late_loc_reapproach.is_flag` 참 → FLAG
  - `stroke_limited_stop` → 안전 종료(`soil_stop.pass` 거짓이면 실패)
  - `fail` → 실패
  - 그 밖(`settle_check_fail` 등) → 판정 불가(확인 필요 U-1)
- 다시 세지 않는 것: G-3(옵션 없는 경로 동일성)은 추가 실행이 필요해 이 도구 몫이 아니다.
- 시험 `test_p2_u3.py`(6개).

## v5 J 항목과 H-5: `p2_v5j.py` (v5 기준 원판 + 개정 1~12b, `u9_targeted_rules_rev1`)

- 작성: dynamics-expert(경로 2 둘째 작성자, 2026-11-13). 앞 작성자의 `p2_4368.py` 공통 함수(봉인 확인, 문턱 비교, 태그 상수, `is_extend_start_tag` 적재)를 그대로 쓴다.
- 실행: `p2_v5j.py --out x.json u9 --v0 <resume_k1/h5_u9_v0.jsonl> --vb <resume_k1/h10_reuse_rerun.jsonl> [--h0-ref <같은 파일>] [--stored-main <v5/main.jsonl>] [--stored-p3 <v5/p3_hash.jsonl>] [--t4h-root <h10 T4h 폴더>]`. 실행할 때마다 436.8 sha(원판·rev1·rev2·부록 A, R2-9 LF 정규화)와 `u9_targeted_rules_rev1.md` sha를 확인한다.
- 종료 코드: 0 = 통과(분류 A·B), 1 = 분류 C(사용자 결정) 또는 판정 불가, 2 = 멈춤(H0, S-2 태그, S-15 키, H-7·H-9, J-P3 설정 결함) 또는 규칙 sha 불일치, 3 = 도구 오류.
- `--vb` 파일에서 `job.setting` = VB ∧ `job.u9_metrics` 참인 줄만 U-9 VB로 고른다(η_v 0.85·0.80 각 14). H0 ①의 기준 줄은 `--h0-ref`(기본 `--vb`)에서 `u9_metrics`·`eta_v`가 없는 VB 줄 가운데 같은 (사례, ε)다. 436.8에서는 p3_hash를 따로 돌리지 않으므로(RV1-2) H-10의 main VB 줄이 그 기준이다(확인 필요 U9-a).

### J 항목 읽기 (경로 2 정의, 줄 필드)

| 항목 | 정상 행 | 사건 행(`t_event_s` 있음 또는 `event_output.pass`가 참·거짓) | 실패 |
|---|---|---|---|
| J1 | `harness_class` ∈ {pass, stroke_limited_stop}이면 통과 분류. 두 분류 사이 이동도 실패(봉인 6절 "분류가 `stroke_limited_stop`에서 벗어남") | `event_output.pass` | V0 통과, 설정 실패 |
| J2 | `values.forces.after_liftoff.min_kN` ≥ $F_{min}$(9.414589 kN, 436.8 2절). 강체 R* < 14.415 kN은 `spec_shortfall` 기록 | 강체 사건(R12·R14·R15·R16) `event_output.after_window_force.min_1ms_kN` ≥ $F_{min}$. 그 밖 사건은 토양 빠른 사건으로 보고 `min_trailing_0p5s_kN` ≥ $F_{min}$ ∧ `lift_ms_after_window` = 0 | V0 통과, 설정 미달 |
| J3 | S1~S5·S7 `values.times.t_first_ready_s` ≤ 100 s(판정), S8 READY 없음, 강체 R* 기록(R3 경사 120 s, 그 밖 평지 90 s 초과 FLAG) | 기록(복귀는 J5) | V0 안, 설정 초과·미도달 |
| J4 | `final_phase` | 같음 | V0 `ready`, 설정 다름 |
| J5 | 해당 없음 | `event_output.t_ready_back_s` ≤ 60 s | V0 만족, 설정 불만족 |
| J6 | `values.attitude.max_abs_last_5s_deg` ≤ 0.2° | `max|event_output.att_end_deg|` ≤ 0.2° | V0 안, 설정 밖 |
| J7 | `events`([t, 이름])와 값 목록의 FAULT_*·WARN_* 이름(숫자 접미사는 값으로 보고 뗌), `INFO_ROD_PRESSURE_FAULT_REASON:<다리>:<D>` 사유 | 같음 | 설정에 V0에 없던 이름·사유. 대체 시각 차는 기록 |
| J8 | `command_stats.n_rev` ≥ 2 $n^{off,max}$ ∧ ≥ $n^{off,max}$ + 6, $n^{off,max}$ = 같은 행(작업에서 설정·ε·오프셋을 뺀 키) V0 줄의 최대 | 같음 | 리밋 사이클 의심 |
| J9 | M2 켬(`hydraulic_options.m2_law`)이면 `hydraulics_record.m2_clipped_steps_post_lift` 합 > 0 → H-9 멈춤 | 같음 | – |
| J10 | `values.pressure.max_moving_bar` ≤ 180 bar | `event_output.pressure.moving_outside_max_bar` ≤ 180 bar | V0 안, 설정 밖 |
| J11 | `lock_window_alignment.n_late_fallback` > 0 → H-7. `{n_late: None, reason}`만 있으면 `not_computed`(기록) | 같음 | – |
| J-P3 | ③ 켬(`is_extend_start_tag`)만. 개정 9 3.2 표. 로드 판독 유무는 `--t4h-root`의 T4h `rod_pressure_Pa` 유한값(개정 9 3.1), 없으면 `head_only_declared`의 반대로 가정 | 같음 | breach > 0 → H-7, 표 #2·#4·#5 → 설정 결함 멈춤 |

- 판정 불가: 위 값이 없으면(9.3). J 항목의 "기준선 실패"(V0도 실패)는 실패로 세지 않고 `baseline_fail`로 적는다.

### H-5 U-9 (`u9_targeted_rules_rev1` 4절·4.1절)

| 규칙 | 경로 2 |
|---|---|
| 2절 키 | 14키 × {V0, VB 0.85, VB 0.80}. 키 집합이 다르거나 중복이면 S-15 |
| 7.1 태그 읽기 | V0 `final_C4G2_LAS_K1`, VB `final_C4G2_P3_LAS_K1`. 다르면 S-2 |
| H0 ① | VB 0.85 S2 ε 2e-3, S3·R3·S5 ε 0의 `commands_sha256` = 기준 VB 줄. 다르거나 기준이 없으면 멈춤 `U9-H0` |
| H0 ② | 나머지 ε 키를 `--stored-main` VB 줄과 같은지 기록(`--stored-p3`도 기록) |
| T1 | VB 0.85·VB 0.80 각각 V0 짝과 J1~J11 + J-P3 |
| T2·T5 | 기록(`level_count_s`, `longest_ge3_s`, `longest_eq4_s`, E1 LEVEL `short_s`, E2 LEVEL 최소 r, E4, READY 차) |
| T3a | VB 0.80 `ge3_runs` 모든 구간·축 `max_abs_delta_deg` ≤ 0.10° |
| T3b | 모든 구간·축 \|`filtered_end_deg`\| ≤ \|`filtered_start_deg`\| + 0.05° |
| T3c | `max_abs_after_liftoff_deg`(0.80) ≤ 같은 키 0.85 + 0.10° |
| T4 | E5 `back_in_band_after_saturation_s` ≤ max(20 s, 0.85 값 + 5 s), 값 None은 실패, 키 없음은 판정 불가. `max_abs_integral_rad_s` ≥ `integral_limit_rad_s`면 FLAG 기록 |
| 4.1 분류 | C: 포화 원인 실패(V0 J1 통과 ∧ 0.85 T1 통과 ∧ 0.80 T1 실패) 또는 T3a·T3b·T4 실패. T3c만이면 "C (T3c only)". 아니면 어느 키든 `longest_ge3_s` ≥ 0.5 s면 A, 모두 미만이면 B. D(0.85 T1 실패 또는 V0 J1 실패)는 따로 적고 분류는 나머지 키로 |
| 436.8 등급 | A·B → 통과, C → 미달(사용자 결정), 결측 → 판정 불가, 멈춤 → 멈춤(확인 필요 U9-b) |

- 동작 확인(판정 아님): 저장 `v5/u9_targeted.jsonl`(옛 태그 `final_C4G2`·`final_C4G2_P3`)의 V0 14줄을 scratchpad로 떼어 `--vb` 저장 파일, `--h0-ref v5/p3_hash.jsonl`, `--t4h-root v5/u9_targeted/t4h`로 돌렸다. 기대대로 태그 S-2 멈춤 42건만 나왔고(옛 태그), H0 ① 4키는 같음, 판정 불가 0이었다.
- 시험 `test_p2_v5j.py`(12개, 합성 줄): J 항목 통과·실패, 문턱 허용 1e-9, 기준선 실패, J8 두 조건, H-9·H-7·J-P3 결함 멈춤, J11 사유 기록, 이름 접미사, U-9 분류 A·B·C·C(T3c)·D, H0·태그·키 수 멈춤, 결측 = 판정 불가, 실제 u9 규칙 sha.

## H-0 T-3K: `p2_t3k.py` (`las_targeted_rules` 원판~rev5, 봉인 11개)

- 작성: dynamics-expert(경로 2 둘째 작성자, 2026-11-13). 경로 1(`las_judge`, `las_h7`, `las_t3*` 판정 부분)과 그 출력은 보지 않았다.
- 실행: `p2_t3k.py --out x.json --r0 <t3_k1/las_T3_R0.jsonl> --r0k <t3_k1/las_T3_R0K.jsonl> --t3 <t3_k1/las_T3.jsonl> --dg3-r0 off=<R-0 dg3 출력> --dg3-r0 v4_on=<…> --dg3-t3 off=<T-3b off 출력> --dg3-t3 v4_on=<…> --d1 <v5/d1.jsonl>`. 실행할 때마다 436.8 sha와 rev5 1 #5의 봉인 11개(원판, rev1~rev4c, rev3 키 목록, rev5, R-0K 키 목록 — R-0K 목록 sha는 `las_targeted_rules_rev5.sha256` 둘째 줄)를 확인한다. 어긋나면 종료 2(S-1·H-T3-0). R-0K 목록은 정렬 키 + LF의 sha256 `9399c492…`(rev5 2.3)도 다시 계산한다.
- 종료 코드(rev3·rev5): 0 통과, 1 기준 실패(H-T3-1K, H-T3-5), 2 판정 없는 멈춤(H-T3-0·3·2·1·1Q·4·6) 또는 규칙 sha 불일치, 3 도구 오류. 멈춤은 rev5 4절 순서로 정렬해 `stop_order`에 적고 첫 멈춤으로 종료 코드를 정한다. 436.8 등급 `status_4368`이 `통과`가 아니면 S-14다.
- dg3 출력 형식은 아직 없어서 jsonl 줄 또는 `results[]`·`records[]` JSON을 받는다. 키는 `key`(또는 `cand=` 접두가 없으면 `cand=<cand>#<key>`), 해시는 `commands_sha256`(`r79.commands_sha256` 포함), 사건은 `event_names` 또는 `events`. 폴더(off·v4_on)는 CLI `FOLDER=`로 준다(확인 필요 T3-a).

| 규칙 | 경로 2 |
|---|---|
| "작동"(rev3 3) | 줄 사건에 `INFO_LIFTOFF_SLOW`(이름의 ':' 앞 부분이 정확히 같음, `_END` 제외)가 1개 이상. `event_names` 개수, 없으면 `events` |
| `would_block_any`(rev5 2.1) | `resume_k1`(또는 `controller_meta`) `slope_clearance_margin.order_gate.decisions[*].would_block` 중 참이 있음. 없으면 결측 |
| R-0 K-2(rev3) | D-1 5키 + dg3 2기록: 해시 = 기준(D-1은 `--d1` 줄, 없으면 키 목록), 태그 V0 없음·VB `final_C4G2_P3`, 작동 0. 실패 H-T3-1, 키·태그 H-T3-3 |
| R-0K K-1K·K-2K(rev5 3.2) | 키 = R-0K 45, 태그 `final_C4G2_K1`/`_P3_K1`, LAS-b 끔, 관문 켬, 작동 0(H-T3-3). (ii) `would_block_any` 거짓 → 해시 = 저장, (iii) `r0_no_r4` 거짓·해시 같음(H-T3-1K). (iv) `uniform_r4` 막힘 → H-T3-1Q. `patch_r4`는 기록 |
| T-3K K-1·K-3 | 키 = T-3a 228 + T-3c 76(+ T-3b 4), 태그 `final_C4G2_LAS_K1`/`_P3_LAS_K1`, `_LAS`만 또는 `_FB`면 H-T3-3. 설정: LAS-b 9값 = b0(프리셋), 관문 켬, `slope_clearance_margin.enable` 참, `flat_soil_margin_m` 0.03 |
| $B(k)$(rev5 3.1) | R-0K 키는 R-0K 줄(해시·`d1` 블록), 그 밖은 `--d1` 저장 줄(없으면 rev3 키 목록, G6-2는 rev4a 1에 따라 키 목록 값을 쓰지 않음), dg3는 키 목록 `shadow_commands_sha256_all_folders` |
| rev4a 1 대조 | `--d1`이 있으면 키 목록의 해시·verdict·fail_items·P3-2·READY·행정·FAULT 이름을 저장 줄과 대조, 다르면 H-T3-3 |
| K-4 | T-3a 바탕 G1 72 + T-3b 4: 작동 → H-T3-4, 미작동·해시 다름 → H-T3-5(rev4a 3) |
| K-5 | 미작동 줄 해시 = $B(k)$, R-0K 밖 미작동 줄은 `would_block_any` 거짓(G-c). 위반 H-T3-5 |
| K-6a~e | 작동 줄: 기준 pass·allowed_stop → fail 금지, 기준 fail은 `fail_items` 포함 관계 / `P3-2`·`G6-2_loc` 기준 참 → 새 값 참(없음 = 위반, 기준에 항목 없으면 해당 없음) / FAULT 접두 이름 ⊆ 기준(`event_names` 없으면 위반) / READY 증가 ≤ 5 s(기준 수·새 None 위반, 둘 다 None 통과) / 행정 증가 ≤ 0.001 m(어느 쪽이든 None 위반). 위반 H-T3-6. 비교 허용은 436.8 7.6의 1e-9 |
| K-7(rev3, rev5 3.4) | 작동 줄 기록: `would_block_any`, `applied` 수, 첫 결정 dP = n_P − n_S, 기준선 출처, 기준선 줄과 막힘 결정 집합이 다른지, LAS-b 블록 |
| 하지 않는 것 | K-0 정체성(커밋·도구·c2.py sha·스레드는 줄 밖 `.identity.json`·헤더에 있음), H-T3-0의 작업 트리·래퍼·출력 파일 존재·dg3 T4h 메타 사전 확인(실행 전 관문) |

- 동작 확인(판정 아님): T-3 결과가 아직 없어 봉인 키 목록으로 만든 합성 줄을 저장 `v5/d1.jsonl`과 함께 돌렸다. rev4a 1 대조 304키 차이 0, 멈춤 0.
- 시험 `test_p2_t3k.py`(12개): 키 목록 수, 전부 통과, H-T3-1, H-T3-1K·1Q, 태그 `_LAS`만·LAS-b 값 H-T3-3, G1 작동 H-T3-4·미작동 해시 H-T3-5, K-6 통과·READY·행정·FAULT 위반, K-6a·b 집합·항목, dg3 작동·키 수, 오류 줄 H-T3-2, R-0K 밖 막힘 H-T3-5, 실제 봉인 11개 sha.

## rev3 반영 (436.8 `v5_resume_4368_rules_rev3.md`, sha256 `dad8dfa6…`, 2026-11-13)

다섯 도구 모두 rev3 sha를 원판·rev1·rev2와 함께 확인한다(`p2_4368.check_seals`). 앞 절의 정의와 다른 곳은 아래가 맞다.

| 절 | 도구 | 반영 |
|---|---|---|
| R3-F1·F2·F3 | `p2_4368.py` | 이미 맞음: S-15는 묶음별 줄 수만, G1 단독 바탕 = 균일 계열, t_D 입력 `scm_crawler_normal_N` |
| R3-F4 | `p2_4368.py anchors` | 부록 B 데이터 파일도 CRLF → LF 정규화 sha가 기록과 같으면 통과, 기록에 두 sha와 "CRLF 변환만 다름" |
| R3-A1 | `p2_d1.py` | G-3 예외 = `job.d1.tags`에 `ASSUMED_BOUNDARY`가 있는 실행 전부(VB·V0, 모든 ε·오거). 예외 줄은 "가정 경계 미성립"으로 적고 사용자 질문. 태그와 (H-S-0, fup-rec)가 다른 행은 기록 |
| R3-A2 | `p2_d1.py` | 세 층: ① H-R 다섯 항목 재판정(앞 절 교차 확인) ② `d1.items`·`fail_items`로 `d1.verdict` 재집계: 허용 행(H-R-A·H-S-0·H-S-1·H-S-A)의 `harness_class` = `stroke_limited_stop`이면 `allowed_stop`(실패 항목은 기록), 아니면 `fail_items`가 있으면 `fail`, 없으면 `pass`. 거짓 항목이 `fail_items`에 없으면 강등 기록(이름에 "demot")이 있어야 함 ③ 선별. ①·②가 기록과 다르면 그 줄은 판정 불가(S-13). 저장 `d1.jsonl` 868줄에 ②를 돌리면 차이 0 |
| R3-A3 | `p2_d1.py` | t_READY = `values.times.t_first_ready_s`. 줄의 단계 기록에서 첫 단계 시작 ≤ 0.1 s여야 하고, `d1.t_ready_s`와 1e-9 안에서 같아야 함. 단계 기록이 없으면 판정 불가. 저장 `d1.jsonl`에는 단계 기록 필드가 없음(확인 필요 R3-A3) |
| R3-B1·B6·B7 | `p2_u3.py` | 정착 v2 재계산(398.3: pen_mean = pen_inst + (y Δφ − x Δθ), Δ는 deg → rad, 좌표 m → mm, \|pen_mean + gap\| ≤ 1 mm, 자세 허용 max(0.005°, 잔차 + 0.002°)). 대상 slope·h6·h9·연구 B·D와 D-1 재사용 줄(`u3.settle_v2`). `result`와 K-10 대조, `tolerances`가 다르면 S-11, `table_sha256` 대조. `settle_check_fail`은 재계산 `ok` 거짓일 때만 실패, 아니면 판정 불가. `no_table_check`는 해당 없음으로 셈. 연구 D 시작 틈 패드는 `gap_target_source` = `start_gap` 목표, 표 목표로도 계산해 `ok`가 달라지는 줄 수를 기록 |
| R3-B2 | `p2_u3.py` | 연구 B·C·D는 입력 키 파일(`s9/rev85/finB2_x426b.json` 84, `fin_x426_C.json` 패드 B 34, `fin_x426_D.json` 33)의 키 집합과 같은 출력 파일 하나로 셈 |
| R3-B3 | `p2_u3.py` | 재사용 = 최상위 `reuse` = `"d1"`, `d1_key`가 H-1 줄의 `d1.key` 하나와 맞아야 함, `meta.v5.reuse_d1.<suite>.reused` 수와 같아야 함 |
| R3-B5 | `p2_u3.py` | IND_LAS 관문 = 사건 이름이 `INFO_LIFTOFF_SLOW:`로 시작(`_END` 제외). 관문이 서지 않은 사례의 해시가 IND와 다르면 어댑터 결함, 사건 목록 없으면 "기록 불완전" |
| R3-C1~C8 | `p2_v5j.py` | H-5 등급 = η_v 0.85 T1 + H0, 0.80 T1·T3·T4·분류는 기록(분류 C면 v5 종합 문장 전에 묻기). J1 pass ↔ `stroke_limited_stop`은 기록(S8 예외). 사양 미달 표시 F_min + 5 kN. J3 경사는 줄의 바닥 각(없으면 FLAG 한계 미정 기록). J7 이름 = 수치 구획을 뺀 나머지. J11 대체 다리 줄의 `n_late` None = 판정 불가. J-P3 로드 판독 = T4h, 없으면 구성(사건 경로 = 있음, steady 사례 = 없음, 그 밖 판정 불가), 선언 = 필드, 없으면 steady 사례 구성 |
| R3-D1~D4 | `p2_t3k.py` | dg3 키는 `cand=current#` 유무 같은 키, 폴더는 기록된 `two_pressure.extend_start_rule`(`tracked_bound` = v4_on)로 정함, CLI 폴더와 다르면 H-T3-3. R-0 V0 태그는 키 없음·null만. K-0은 세 출력 옆 `.identity.json`의 커밋·도구·c2·스레드 필드 대조(다르면 H-T3-3, 없으면 판정 불가). H-T3-0 사전 검사는 두 경로 대상 아님. 비교 허용 1e-9 |

## rev4 반영 (`v5_resume_4368_rules_rev4.md`, sha256 `7ea87a30…`, R4-C)

rev3 절과 다른 곳은 아래가 맞다. 다섯 도구 모두 rev4 sha도 확인한다.

| 절 | 도구 | 반영 |
|---|---|---|
| R4-C1 | `p2_d1.py` | 원점은 F-1 `values.times.t_check_start_s` ≤ 0.1 s(+1e-9). 필드가 없으면 "정의에 의함"(폐루프 시작 = 0, 첫 주기 T_s)으로 적고 판정 불가로 두지 않는다. `d1.t_ready_s` 대조는 그대로. 출력 `R3-A3.origin_basis`에 근거별 줄 수. 저장 `d1.jsonl`은 868줄 모두 정의에 의함, READY 판정 불가 0 |
| R4-C3 | `p2_d1.py` | 강등은 F-2 `d1.demoted_items`(`item`·`rule` ∈ {377, 424.11.2, 424.8.1, 419.8}·`flag`)의 `item` 집합 = "거짓 항목 − `fail_items`". 다르거나 필드가 없으면 판정 불가(S-13). 이름 "demot" 추정은 지웠다. 저장 `d1.jsonl`(F-2 없음)은 868줄 모두 판정 불가가 기대값 |
| R4-C2 | `p2_u3.py` | 단위 deg → rad, m → mm(앞 절 그대로). `tolerances` 세 값이 398.3과 1e-9 안에서 같지 않으면 S-11. 표 목표 패드는 `gap_target_mm` = F-5 `settle_v2.inputs.table_gap_target_mm`, 필드가 없으면 판정 불가. 연구 D의 표 목표 재계산도 이 필드 |
| R4-C4 | `p2_t3k.py` | K-0 = `.identity.json`의 `start`·`end`: `head` 같음(+ `--git-at-start`), `is_clean` 또는 `status_porcelain`의 파일이 `--allowed-dirty` 안, `code_diff_sha256`·`tools_sha256`·`c2_sha256` start = end(c2는 `git show <git_at_start>:03_src/outrigger_sim/control/c2.py` sha와도), `start.env` 스레드 네 개 = 1·`MKL_THREADING_LAYER` = TBB, `OUTRIGGER_LOC_SHADOW` 없음. 세 출력 값이 다르면 H-T3-3, 필드가 없으면 판정 불가 |
| R4-C5 | `p2_v5j.py` | J3 바닥 각 = F-3 `values.case_floor_deg`([roll, pitch]), D-1 줄은 `job.d1` 각. 없으면 경사 판별 "판정 불가", FLAG 한계 "미정"(기록, 등급 영향 없음) |

## rev5·rev6 반영 (`rev5` sha256 `452a8436…`, `rev6` `809e5639…`)

| 절 | 도구 | 반영 |
|---|---|---|
| R5-D1, R6-C3 | `p2_d1.py` | `G6-7_preloc` 거짓 줄: F-8 `d1.g6_preloc.preloc_starts`의 참 최소 ≥ F_min ∧ FAULT 0(`values.events.fault_events`)으로 `preloc_flag_ok`를 다시 계산해 기록과 대조(다르면 판정 불가). 참 → `demoted_items`에 (G6-7_preloc, 377, `P3-8_demoted`), 거짓 ∧ G6-3 참 ∧ FAULT 0 → (G6-7_preloc, `U-S9-G6c`, `P3-8_preloc_loss`), 그 밖 → G6-7은 `fail_items`에 있어야 함. `preloc_flag_ok`·시작 기록이 없으면 판정 불가. 시작 기록의 참 최소 키는 `true_min_N`(대체 `F_true_min_N`·`min_true_N`·`true_min_kN`, 확인 필요) |
| R5-B3 | `p2_v5j.py` | LS 행의 J11 대체 다리 n_late > 0 = `L-e` 멈춤(VB는 H-7) |
| R6-C2 | `p2_t3k.py` | K-0: `.identity.json` `start`·`end`의 `git.head`(같음, `--git-at-start`), `git.is_clean` / `git.status_porcelain`(`--allowed-dirty`), `threads` 다섯(넷 = 1, TBB), `rules_seals` 모두 ok. 제어기·도구 sha는 출력 줄·헤더 정체성(`git_head`·`c2_sha256`·도구 `sha256`·스레드·작업자·affinity, 최상위 또는 `identity` 블록)이 모든 줄에서 같고 세 출력이 서로 같아야 함. `OUTRIGGER_LOC_SHADOW`는 `--steps` 단계 파일에 그 이름이 없어야 함(없으면 판정 불가). R4-C4 대응은 이것으로 바뀜 |
| 공통 | `p2_4368.py` | rev5·rev6 sha 확인 추가 |
| 범위 밖 | – | R6-C1 SA-4(F-9), R5-C3 seedext 짝, R5-D3 F-4는 H-6~H-10 몫이라 이 도구들에 없음 |

## rev7 반영 (`v5_resume_4368_rules_rev7.md`, sha256 `e81f7d31…`, 2026-11-13)

앞 절과 다른 곳은 아래가 맞다. 기록 필드 이름·단위·형식은 rev7 R7-3 대응표만 근거로 쓴다(경로 1 코드·출력은 열지 않았다).

| 절 | 도구 | 반영 |
|---|---|---|
| R7-7 봉인 확인 | `p2_4368.py`(`check_seals`, 다섯 도구 공통) | rev7 raw sha·`.sha256` 첫 값·LF·BOM 없음을 원판~rev6과 같이 확인. 출력 `seals.rev7_sha256` |
| R7-3a F-8 | `p2_d1.py` | `d1.g6_preloc`을 표의 이름으로만 읽는다: `preloc_flag_ok`(bool 또는 null), `preloc_starts[]`의 `t_s`(0.01 s)·`leg`(FL·FR·RL·RR)·`true_min_kN`(kN, 0.01 kN, null 가능, 사건 순서), `source` 고정 문자열. 예전 대체 이름(`true_min_N`·`F_true_min_N`·`min_true_N`)은 읽지 않는다. 표와 다르면 **S-11 멈춤(종료 2)**이고, F-8 기록이 있는 모든 줄(G6-7 참인 줄 포함)에서 본다(출력 `R7-3a_g6_preloc_format`). `preloc_flag_ok` 재계산 = 시작 ≥ 1개 ∧ 모든 `true_min_kN` ≠ null ∧ 기록값(0.01 kN) ≥ 9.414589 kN(허용 1e-9 kN) ∧ 실행 `final_phase` ∉ {fault, fault_reground}. 시작이 없으면 거짓. null(r72 키 없음)은 판정 불가(R6-C3 3). 분기 2의 "FAULT 없음"은 앞 판대로 `values.events.fault_events` = 0 |
| R7-3b T-3K 정체성 | `p2_t3k.py` | 첫 줄 `header.identity`, 다음 줄부터 `t3.identity`(`git_head` 40자리, `sha256` = 파일 6개 → 64자리, `c2_sha256` 64자리, `threads` 키 5개 → 문자열 또는 null, `workers` int, `affinity` 문자열 또는 null)와 `t3.commit`·`t3.workers`·`t3.affinity_hex`가 같은 값인지 본다. 형식·이름이 다르거나 첫 줄이 헤더가 아니면 **S-11**. 예전 이름(`tool_sha256`, `affinity_mask`, 최상위 `identity`)은 읽지 않는다. 헤더와 모든 줄, 세 출력의 같음(R6-C2)은 그대로 H-T3-3. 재집계에서는 헤더 줄을 건너뛴다 |
| R7-1c R-0 태그 | `p2_t3k.py` | 키 있음·판 확인용 읽기(`read_tag`): 기록 태그가 있으면 그 값, 없거나 null이고 `t3.las` = `t3.gate` = `"off"`면 `final_C4G2`(출력 `R7-1c_tag_reading`, 줄마다 `tag_read`·`tag_read_source`). 그 밖에 태그가 없으면 **S-11**. K-2(R-0 V0 기대 "없음")와 H-T3-3은 바꾸지 않았다(R3-D2대로 기록 키로 대조, 키에 `final_C4G2`가 있으면 H-T3-3) |
| 멈춤 순서 | `p2_t3k.py` | S-11을 H-T3-0 다음에 둔다(종료 2) |
| R7-4 Chrono 조건부 결측 | `p2_4368.py chrono --gs` | SCM level 행 키 있음 확인에 rev7 표 9개(`GS_CONDITIONAL_R74`)를 쓴다. 결측 허용 조건이 성립할 때만 `conditional_absent`, 아니면 `result_missing`(S-11). `p3b.P3-3_leg_force.F_min_after_N`·`F_min_transient_N`은 `p3b.departure.departed`가 False일 때만, `c2_setup.las_off`는 켬 팔(`r4368.arm` ≠ `"off"`), LAS-b 6개(`start_s`·`end_s`·`end_reason`·`active_periods`·`ramp`·`ramp.periods_applied`)는 끔 팔에서만 허용. 표의 키는 값이 null이어도 있음으로 센다. 표에 없는 `p3b.P3-3_leg_force.t_min_after_s`는 경로 2 키 목록에서 뺐다(경로 2가 읽지 않는 키이고, 언제나 필수로 두면 이탈 없는 행을 멈추고, 조건을 붙이면 규칙에 없는 조건을 만든다). 이 표는 rev7 본문에서 옮겼고 manifest(`chrono_rows_manifest.json`)는 열지 않았다. 그래서 `table_sha256` `eef5129f…`는 다시 계산하지 않는다 |
| R7-6 풀 마스크 | `p2_4368.py chrono` | SCM 행 `identity`에 `placement.affinity_mask_process`·`affinity_mask_ok`와 행 `placement_applied`를 기록한다. `affinity_mask_ok` 거짓은 `records`에 남긴다(판정서 기재, 멈춤 아님) |
| 해당 없음 | – | R7-2 첫 DONE: H-0~H-5 도구는 첫 DONE이나 419.8 조건 5를 다시 계산하지 않는다(`p2_u3.py`는 기록된 `late_loc_reapproach.is_flag`만 읽음). R7-1a·R7-1b(r79·격자 최상위 태그 대조)와 R7-5(경로 1 집계 v2)는 경로 1 도구 몫이다. `p2_4368.py harness`의 태그 읽기는 이미 최상위 `controller_tag`를 먼저 본다 |

### 도구 sha256 (rev7 판, LF 바이트)

- 이 표는 rev7 판 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `e033ca4ba988252ba2181a3ca398c725ebe19ff84fed3dbd1b60cb7301026a0a` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 바뀜 |
| `p2_t3k.py` | `f4a84aba0beb07fe2de09fa6edd803406baefee73fdd90f8957a9dd258a6777a` | 바뀜 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로(rev7 봉인 확인은 `p2_4368.check_seals`로) |
| `p2_v5j.py` | `5772624cb28e414ceeb38af3eb6d386a2e0a78857db8a5ea9a5d3cd2ec5f7d8b` | 그대로(같음) |
| `test_p2_4368.py` | `0b6899df8b25f5a105bf0f0c25b336077c62abb4960dfee972e6eaa05f9bfa3f` | 바뀜(49개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 바뀜(17개) |
| `test_p2_t3k.py` | `c3696fb7cfc1bc240f71b14b5c06e7b5b2a18f3cdf7b3c3a6f47f5ea57b933be` | 바뀜(19개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `d52ca6adb89f77f6bd952bf6ff03f966f9cd7d0a05486af7e044ee700fb0a418` | 그대로(16개) |

- 자체 시험은 다섯 파일 112개(앞 판 103개)다. pytest 개수는 매개변수화한 시험을 하나씩 센다.
- `p2_4368.py`가 바뀌었으므로 이 파일을 sha로 import하는 `../path2_v5c/p2v5c_common.py`(`P2_CORE_SHA` `dc631509…`)는 새 sha로 고칠 때까지 `P2-SHA`(종료 2)로 멈춘다. 그 폴더는 이 도구 작성자 소유가 아니라 고치지 않았다. (이력: 현재 값은 rev10 절의 도구 sha 표와 `path2_v5c`의 `P2_CORE_SHA`가 맞다)

## rev8 반영 (`v5_resume_4368_rules_rev8.md`, sha256 `3ecafaaf…`, 2026-11-13)

앞 절과 다른 곳은 아래가 맞다. 근거는 원판~rev8 문장과 R8-3a 이름표뿐이다(경로 1 코드·출력은 열지 않았다).

| 절 | 도구 | 반영 |
|---|---|---|
| R8-4 봉인 확인 | `p2_4368.py`(`check_seals`, 다섯 도구 공통) | rev8 raw sha가 코드의 봉인 sha와 `.sha256` 첫 값 둘 다와 같고 LF·BOM 없음일 때만 통과(아니면 S-1, 종료 2). 출력 `seals.rev8_sha256` |
| R8-3·R8-3a G-S | `p2_4368.py chrono --gs` | SCM `run_S9.py level` 행(열린 루프 제외)마다 `<행>/step_series.npz` `law_locked`를 본다: 파일·키 있음, int8, [N, 4], 값 ⊂ {−1, 0, 1}, 같은 파일 `t_s`와 행 수 같음, `t_s` 간격 1 ms(경로 2 허용 1e-6 s). 하나라도 어긋나면 **S-11**. 행 `gs_law_locked`, 출력 `R8-3_law_locked_check`(행 수, `missing`, `problems`). 다리별 0→1·1→0 수는 기록만(−1은 잠김으로 셈, 개정 6 6절) |
| R8-3 본 실행 | `p2_4368.py chrono` | 같은 형식 검사를 행 `law_locked`에 기록. C-5 행에서 어긋나면 **판정 불가**(J11 판정 불가 → 대체 다리 $n_{late}$ 멈춤을 확인할 수 없으니 묶음을 멈추고 묻는다, 종료 1). C-5 밖 행은 기록만. J11 값 자체는 이 도구가 계산하지 않는다(C-5 경로 2 `../path2_chrono` 몫) |
| R8-2 태그 | `p2_4368.py chrono` | Chrono 행의 태그 = argv `--expect-controller` 값 + `expect_controller` 확인 참(원판 6절, RV1-10 a). 기록 태그(`controller_tag`·`v5_hydraulics.controller_tag`)는 있으면 같아야 하고(다르면 S-2), `v5_hydraulics` 블록이 없는 SCM 행(V0·S6SEED)에서는 없어도 멈추지 않는다(기록). L2b·L1-R 행은 기록 태그가 없으면 앞 판대로 S-2. G-S 키 목록에서도 `v5_hydraulics.controller_tag`는 그 블록이 있는 SCM 행에서만 요구한다(앞 판에서는 V0·S6SEED 행에 S-11이 났다) |
| R8-2 ③ 대조·J-P3 범위 | `p2_4368.py chrono` | ③ = `is_extend_start_tag(태그)`. argv `--extend-start-tracked` 유무, `v5_hydraulics` 블록이 있으면 `hydraulic_options.extend_start_tracked`(키 없음 = 끔)가 ③과 다르면 **S-2**. ③ 행: `controller_meta.two_pressure.settings.extend_start_rule` = `tracked_bound`가 아니면 S-2, 키가 없으면 기록 "J-P3 판정 불가"(J-P3 등급은 C-5 경로 2 몫). ③ 아닌 행: J-P3 해당 없음, 키 없음을 결측으로 세지 않음. 행 `jp3_scope`, 출력 `R8-2_jp3_scope`(상태별 수) |
| R8-1b 이름 | `p2_4368.py harness` | H-6·H-7 줄의 `controller_settings["two_pressure.extend_start_rule"]`(점이 든 키 하나)를 그대로 읽는다. 앞 판은 이 키를 중첩 경로로 찾아 언제나 "not in line" 기록만 남기고 ③ 대조를 건너뛰었다 |
| 바꾸지 않음 | – | R8-1 재계산 대조(T4h 없는 r79·격자 job)는 R8-1d가 경로 1 도구(`resume4368_judge`) 몫으로 정했다. `p2_4368.py harness`는 앞 판대로 기록 태그를 kind 기대 태그와 대조한다. `p2_v5j.py` J-P3은 이미 ③을 `is_extend_start_tag`로만 정하고 ③ 아닌 줄을 `not_applicable_tag`로 둔다(R8-2와 같음). L2b `pads.npz` `law_locked` 읽기(R8-3a 둘째 줄)는 C-5 J11 계산이라 `../path2_chrono` 몫이다. `p2_d1.py`·`p2_t3k.py`·`p2_u3.py`에 rev8이 요구하는 것은 없다(봉인 확인은 공통 함수로 들어감) |

- 2026-11-13 G-S `…_082117`에 이 판을 돌린 결과(참고, 11.2 충족에 쓰지 않음, R8-4): SCM level 9행 모두 `law_locked key absent`로 S-11(R8-4가 예상한 결과), 그 밖 S-11 없음.

### 도구 sha256 (rev8 판, LF 바이트)

- 이 표는 rev8 판 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `bebed9f1663ce17a0ea24c72de67080b335109dfb83d735971fe68cff4ed9d31` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f4a84aba0beb07fe2de09fa6edd803406baefee73fdd90f8957a9dd258a6777a` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `5772624cb28e414ceeb38af3eb6d386a2e0a78857db8a5ea9a5d3cd2ec5f7d8b` | 그대로 |
| `test_p2_4368.py` | `2b887bc23ab0ac37b3684ae13fc474c5efbd8776d6e2e7570b77b79ecb9e9fa7` | 바뀜(65개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `c3696fb7cfc1bc240f71b14b5c06e7b5b2a18f3cdf7b3c3a6f47f5ea57b933be` | 그대로(19개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `d52ca6adb89f77f6bd952bf6ff03f966f9cd7d0a05486af7e044ee700fb0a418` | 그대로(16개) |

- 자체 시험은 다섯 파일 128개(앞 판 112개)다. 더한 것: rev8 봉인 확인과 불일치 S-1, `law_locked` 형식 6가지·정상·1 ms 간격, G-S 모드 3가지, 본 실행 C-5 판정 불가, R8-2 J-P3 범위·요청 기록 대조, `v5_hydraulics` 없는 SCM 행, R8-1b 점 키.
- `p2_4368.py`가 바뀌었으므로 `../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`를 `bebed9f1…`로 고쳐야 한다(R8-4, 그 폴더 작성자 몫). `p2_v5j.py`는 바뀌지 않았다. (이력: 현재 값은 rev10 절의 도구 sha 표와 `path2_v5c`의 `P2_CORE_SHA`가 맞다)

## rev9 반영 (`v5_resume_4368_rules_rev9.md`, sha256 `4cf7843c…`, 2026-11-13)

앞 절과 다른 곳은 아래가 맞다. 근거는 원판~rev9 문장뿐이다(경로 1 코드·출력은 열지 않았다). rev9 R9-4가 판별 입력으로 정한 `chrono_rows_manifest.json`은 이 판에서 도구 입력으로 읽는다(아래 독립성 공개).

| rev9 | 도구 | 반영 |
|---|---|---|
| R9-8 봉인 확인 | `p2_4368.py`(`check_seals`, 다섯 도구 공통) | rev9 raw sha가 코드의 봉인 sha와 `.sha256` 첫 값 둘 다와 같고 LF·BOM 없음일 때만 통과(아니면 S-1, 종료 2). `.sha256`이 없어도 S-1. 출력 `seals.rev9_sha256` |
| R9-1 태그 확인 | `p2_4368.py chrono` | Chrono 제어기 행(SCM·L2b·L1-R, 열린 루프 제외)의 `expect_controller.ok`(L2b·L1-R) 또는 `c2_setup.expect_controller.ok`(SCM)가 참이 아니거나 키가 없으면 **S-2**. `--gs`에서는 **S-2와 S-11**을 함께 낸다(앞 판 G-S는 키 있음만 봐서 값 거짓을 놓쳤다). 본 실행은 앞 판대로 S-2이고, J-P3만 판정 불가로 두고 계속하지 않는다. 행 `r91_expect_controller_ok`, 출력 `R9-1_expect_controller`(본 행 수, S-2 수) |
| R9-2 형식 검사 | `p2_4368.py chrono`(`law_locked_format`) | 두 엔진 같게: SCM `run_S9.py level` 행 `<행>/step_series.npz`(시간 열 `t_s`), L2b `run_S8C.py` 행 `<행>/pads.npz`(시간 열 `t`). 항목 1 시간 열 있음(1차원), 2 [N, 4]이고 N = 시간 열 길이, 3 int8, 4 값 ⊂ {−1, 0, 1}, 5 인접 간격 \|Δt − 1 ms\| ≤ 10⁻⁶ s(절차 값), 6 −1 꼴(R9-3). 행 `failed_items`(`1_time_column`~`6_minus1`), `max_abs_dt_error_s`. 앞 판은 L2b `pads.npz`를 보지 않았다(C-5 J11 계산 쪽 몫으로 뒀음). rev9 R9-2 "두 엔진에 같게 쓴다"와 R9-5로 이 도구도 본다 |
| R9-3 −1 꼴 | `p2_4368.py`(`minus1_pattern`) | `none`(−1 없음), `pre_arming`(처음부터 이어지는 −1이고 네 다리가 같은 표본에서 함께 벗어남, 그 뒤 −1 없음 → 잠김, 통과), 형식 오류 `whole_run`(모든 표본·다리 −1), `after_arming`(그 다리에 0 또는 1이 나온 뒤의 −1, 네 다리가 함께 −1로 돌아가는 경우 포함), `leg_mismatch`(다리마다 벗어나는 표본이 다름, 끝까지 −1인 다리 포함). 행 `minus1_patterns`, `pre_arming_samples`. 다리별 0→1·1→0 수(−1 = 잠김)는 형식이 맞을 때만 기록 |
| R9-5 결측·형식 오류 | `p2_4368.py chrono` | `--gs`: SCM level·L2b 행 모두 키 없음·형식 오류 = **S-11**(행 종류 무관, R9-6 "G-S 키 확인은 그대로"). 본 실행 C-5 행(두 엔진): **판정 불가**(J11 판정 불가 → 대체 다리 $n_{late}$ > 0 멈춤을 확인할 수 없어 묶음을 멈추고 묻는다, 종료 1). 행 `law_locked.handling` = `c5_not_judgeable_stop` |
| R9-6 J11 범위 | `p2_4368.py chrono` | C-5 밖 행(C-1~C-4, C-8, J_P)의 결측·형식 오류는 멈춤·판정 불가가 아니라 "입력 없음" 기록(`handling` = `input_missing_recorded`)과 수. J11 값 자체는 이 도구가 계산하지 않는다 |
| R9-4 LS 행 | `p2_4368.py chrono --rows-manifest <chrono_rows_manifest.json>` | 행마다 manifest `batches.<묶음>.rows[]`(묶음 = 배치 폴더 `batch_<묶음>_<날짜>_<시각>`, 같은 `case`)의 `v5_setting`과 `batch.json` `cases[].v5_setting`을 맞춰 본다. 같고 LS1~LS4 = `ls`, 같고 다른 값 또는 둘 다 없음·None = `not_ls`, 한쪽만·다름·manifest 행 둘 이상 = `undecidable`. 행 이름은 읽지 않는다. `ls`인데 태그가 ③ 켬이 아니면 **S-2**. C-5 행의 `undecidable`은 기록("LS 판별 불가", 그 행에서 대체 다리 $n_{late}$ > 0이면 멈춤 — J11 계산 쪽에서 판정). 옵션을 주지 않으면 `not_checked`로 기록. 출력 `R9-4_ls_rows`(분류별 수, LS 행, 판별 불가 행, C-5 판별 불가 행). 기대 태그 계산(`expected_chrono_tag`)도 LS를 LS1~LS4 정확 일치로 바꿨고, LS 끔 팔은 ③ 끔 팔 태그(`final_C4G2_P3_K1`)를 기대한다(앞 판은 `startswith("LS")`, 끔 팔에서는 VB만 ③으로 봤다) |
| R9-8 G-S 기록 | `p2_4368.py chrono --gs` | 출력 `R9-2_law_locked_check`: 행 수, 엔진별(행·통과·결측·형식 오류), 결측 수, 항목별 어긋난 수, −1 꼴별 수, C-5 판정 불가 수, C-5 밖 입력 없음 수, 최대 간격 오차. 앞 판 `R8-3_law_locked_check`(행·`missing`·`problems`)도 그대로 낸다(이제 L2b 행 포함) |
| 바꾸지 않음 | – | R9-7(K1 단독 태그·규칙 5)은 R8-1 재계산 대조에 쓰이는데, 그 대조는 R8-1d·R8-4대로 경로 1 도구 몫이라 이 폴더에 해당 코드가 없다. 하네스 태그 상수 `TAG_C4OFF_V0` = `final_C4G2_K1`, `TAG_C4OFF_VB` = `final_C4G2_P3_K1`은 R9-7과 이미 같다. `p2_v5j.py`의 J11(L-e/H-7)은 하네스 줄 `job.setting`으로 가르는 하네스 J 항목이다. R9-4는 Chrono 행의 정의이고 행 이름 토큰도 쓰지 않으므로 바꾸지 않았다. C-5 Chrono 행의 J11 계산(`../path2_chrono/p2_kinds.py`의 `"_LS" in row.case` 판별과 −1 읽기)은 이 폴더 밖이라 고치지 않았다(그 폴더 작성자 몫). `p2_d1.py`·`p2_t3k.py`·`p2_u3.py`에 rev9가 요구하는 것은 없다(봉인 확인은 공통 함수로 들어감) |

- 2026-11-13 G-S `…_082117`에 이 판을 돌린 결과(참고, 11.2 충족에 쓰지 않음, R9-8): 12행. SCM level 9행 모두 `law_locked key absent`로 S-11(rev8 R8-4가 예상한 결과). L2b 1행(`GS_D1C2_middle_fdown3.2_Fs4`)은 `pads.npz` 통과(−1 없음, 최대 간격 오차 3.32×10⁻¹⁴ s — rev9 R9-2에 적힌 값과 같음). R9-1 S-2 0/11, R9-4 `not_ls` 11·해당 없음(열린 루프) 1. `…_094502`는 `batch.json`이 없어(중단 실행) 읽지 못했다.

### 도구 sha256 (rev9 판, LF 바이트)

- 이 표는 rev9 판 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `7d764a80f43db9431f303bb3d0049c2548788c5928a8cf555b1fa86cc9e44322` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f4a84aba0beb07fe2de09fa6edd803406baefee73fdd90f8957a9dd258a6777a` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `5772624cb28e414ceeb38af3eb6d386a2e0a78857db8a5ea9a5d3cd2ec5f7d8b` | 그대로 |
| `test_p2_4368.py` | `8fff08a6af3d7174331f01bdaa65bc51b84b660fb7582316a0d6577d935b2024` | 바뀜(89개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `c3696fb7cfc1bc240f71b14b5c06e7b5b2a18f3cdf7b3c3a6f47f5ea57b933be` | 그대로(19개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `d52ca6adb89f77f6bd952bf6ff03f966f9cd7d0a05486af7e044ee700fb0a418` | 그대로(16개) |

- 자체 시험은 다섯 파일 152개(앞 판 128개)다. 더한 것(24개): rev9 봉인 확인과 불일치·`.sha256` 없음 S-1, −1 꼴 8가지(없음·무장 전·무장 뒤·전 구간·다리별 어긋남·끝까지 −1인 다리·네 다리 함께 다시 −1·두 오류 겹침), L2b `pads.npz` 시간 열 `t`·항목별 오류·10⁻⁶ s 경계, G-S L2b 4가지(통과·키 없음·파일 없음·무장 뒤 −1), G-S `expect_controller.ok` 거짓·없음 × SCM·L2b(S-2 + S-11), 본 실행 ok 거짓 S-2, 본 실행 L2b C-5 판정 불가·C-1 기록, SCM C-5 밖 기록, R9-4 판별 표·이름 토큰 미사용·LS 끔 팔 태그, LS 행 비③ 태그 S-2와 C-5 판별 불가 기록.
- `p2_4368.py`가 바뀌었으므로 `../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`를 위 새 sha로 고쳐야 한다(그 폴더 작성자 몫, 고칠 때까지 `P2-SHA` 종료 2). `p2_v5j.py`는 바뀌지 않았다.

## rev10 반영 (`v5_resume_4368_rules_rev10.md`, sha256 `62a0bd8d…`, 2026-11-13)

rev9 절의 R9-4 행 가운데 아래와 다른 곳은 이 절이 맞다. 근거는 rev10 문장뿐이다(경로 1 코드·출력은 열지 않았다).

| rev10 | 도구 | 반영 |
|---|---|---|
| R10-3 봉인 확인 | `p2_4368.py`(`check_seals`, 다섯 도구 공통) | rev10 raw sha가 코드의 봉인 sha와 `.sha256` 첫 값 둘 다와 같고 LF·BOM 없음일 때만 통과(아니면 S-1, 종료 2). 출력 `seals.rev10_sha256` |
| R10-1a 전체 묶음 이름 | `p2_4368.py`(`full_batch_name`) | 이름 = `batch.json` 최상위 `batch` 값(`V5-RESUME-K1-` 접두어 포함 전체 이름). 폴더 이름의 `batch_` 뒤 `_<YYYYmmdd_HHMMSS>` 앞 부분과 대조한다. 키가 없으면 폴더 이름 부분을 쓴다. 키가 있는데 폴더 부분과 다르거나(폴더가 그 꼴이 아닌 경우 포함), 키도 없고 폴더 꼴도 아니거나, 정한 이름이 manifest `batches` 키가 아니면 **묶음 이름 불명**. 원판 4.3의 짧은 묶음 ID(`C5` 등)는 쓰지 않는다. 앞 판은 폴더 이름만 썼다 |
| R10-1b 경우별 처리 | `p2_4368.py`(`r94_ls_row`) | 두 출처(manifest `batches.<이름>.rows[]`, `batch.json` `cases[]`) 모두 같은 `case`가 정확히 1개여야 한다. 경우 `source_case`: `batch_name_unknown`·`manifest_rows_0`·`manifest_rows_many`·`batch_cases_0`·`batch_cases_many` = LS 판별 **판정 불가**. 1개씩 있으면 `both_values_absent`(두 행 모두 `v5_setting` 없음·None) = LS 아님, `one_value_only`·`values_differ` = 판정 불가, `values_equal` = LS1~LS4면 LS, 아니면 LS 아님. 앞 판은 "manifest 행 없음"을 "값 없음"으로 읽어, `batch.json`에도 값이 없으면 LS 아님으로 뒀다(R10-1b 표 둘째 행). C-5 행의 판정 불가는 앞 판대로 기록("LS 판별 불가"와 경우 이름) |
| R10-1b manifest 파일 | `p2_4368.py chrono` | `--rows-manifest`는 이제 기본값이 `<repo>/06_analysis/02_control/verif_matrix/v5_resume_4368/chrono_rows_manifest.json`이다(앞 판은 생략하면 `not_checked`). 파일이 없거나, JSON으로 읽히지 않거나, `batches` 객체가 없으면 **입력 오류**: 행을 하나도 판정하지 않고 **S-11**(종료 2), 출력 `rows_manifest_error`, `batches_not_judged`. G-S에서도 같다(G-S 실패) |
| R10-2 G-S 확인 | `p2_4368.py chrono --gs` | Chrono 행마다(열린 루프 포함) 전체 묶음 이름이 정해지고 두 출처에 `case`가 1개씩 있는지 본다. 어긋나면 **S-11**(`G-S R10-2: <경우>`). 출력 `R9-4_ls_rows`에 `source_check`(행·통과·실패), `source_cases`(경우별 행 수), `batch_names`(이름별 행 수), `rows_manifest_sha256`을 더했다. 열린 루프 행은 LS 분류만 `not_applicable`이고 출처 확인은 한다 |
| 바꾸지 않음 | – | `p2_v5j.py`(하네스 줄 J 항목, R10 대상 아님), `p2_d1.py`·`p2_t3k.py`·`p2_u3.py`(봉인 확인만 공통 함수로 들어감). C-5 J11 계산의 LS 판별(`../path2_chrono`)은 이 폴더 밖이다 |

- 2026-11-13 저장 G-S 네 건에 이 판을 돌린 결과(참고, 11.2 충족에 쓰지 않음, R10-3): `…_082117` 12행, `…_010654` 2행, `…_012403` 3행, `…_020211` 2행 모두 R10-2 출처 확인 통과(이름 `V5-RESUME-K1-GS`, 두 출처 1행씩). 경우는 `values_equal` 16, `both_values_absent` 3. 그 밖의 S-11은 기록 추가 이전 G-S의 예상된 결측(SCM `law_locked` 없음, `…_012403`의 L2b·L1-R 기록 키 없음)이다.

### 도구 sha256 (rev10 판, LF 바이트)

- 이 표는 rev10 판 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `6e297ea371ad8559d656c7c2d4508d4120c72989424baa4aedcaf2f8f7a7bfa0` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f4a84aba0beb07fe2de09fa6edd803406baefee73fdd90f8957a9dd258a6777a` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `5772624cb28e414ceeb38af3eb6d386a2e0a78857db8a5ea9a5d3cd2ec5f7d8b` | 그대로 |
| `test_p2_4368.py` | `4773b8b86945bd16274c4549a9776b606f3bde19766ce84e06c72d3724860e8e` | 바뀜(105개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `c3696fb7cfc1bc240f71b14b5c06e7b5b2a18f3cdf7b3c3a6f47f5ea57b933be` | 그대로(19개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `d52ca6adb89f77f6bd952bf6ff03f966f9cd7d0a05486af7e044ee700fb0a418` | 그대로(16개) |

- 자체 시험은 다섯 파일 168개(앞 판 152개)다. 더한 것(16개): rev10 봉인 확인과 불일치 S-1, 전체 묶음 이름 6가지(키≠폴더, 키 없음 + 폴더 꼴 아님, 키 있음 + 폴더 꼴 아님, manifest에 없는 이름, 키 없음 = 폴더, 짧은 묶음 ID), 행 수 4가지(manifest 0·여럿, `batch.json` 0·여럿), manifest 입력 오류 3가지(없음, JSON 아님, `batches` 없음), G-S 출처 확인(통과, 이름 불일치 S-11, manifest 행 없음 S-11), 본 실행 C-5 출처 불명 기록. rev9 R9-4 판별 시험은 새 입력(두 출처 행 목록)으로 고쳐 썼다.
- `p2_4368.py`가 바뀌었으므로 `../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`를 `6e297ea3…`로 고쳐야 한다(그 폴더 작성자 몫). `p2_v5j.py`는 바뀌지 않았다.

## rev11 반영 (`v5_resume_4368_rules_rev11.md`, sha256 `9bac4524…`, 2026-11-13)

앞 절과 다른 곳은 아래가 맞다. 근거는 rev11 문장뿐이다(경로 1 코드·출력은 열지 않았다).

| rev11 | 도구 | 반영 |
|---|---|---|
| R11-7 봉인 확인 | `p2_4368.py`(`check_seals`, 다섯 도구 공통) | rev11 raw sha가 코드의 봉인 sha와 `.sha256` 첫 값 둘 다와 같고 LF·BOM 없음일 때만 통과(아니면 S-1, 종료 2). 출력 `seals.rev11_sha256` |
| R11-1 4.2 기대값 | `p2_t3k.py`(`line_kind`, `r111_record_check`, `r111_line`) | H-0 D-1 줄마다 줄 종류를 `t3.bundle`·`t3.las`·`t3.gate`로 정한다: `R-0`+off+off = R-0, `R-0K`+off+on = R-0K, `T-3a`/`T-3b`/`T-3c`+on+on = T-3K. 셋 가운데 하나라도 없거나 짝이 표와 다르거나, 줄 종류가 입력 파일(`--r0`·`--r0k`·`--t3`)과 다르거나, T-3K 줄의 `t3.bundle`이 키 목록 묶음과 다르면 기록 결함 **S-3**(`--gs`이면 **S-11**). 원판 4.2 대조: LAS-b 켬(T-3K)은 프리셋 9값(+ P0 덧붙임 값 0), 끔(R-0·R-0K)은 `settings.enable` = false만. 관문 켬(R-0K·T-3K)/끔(R-0)은 `k1_order_gate_effective`와 `slope_clearance_margin.settings.flat_soil_margin_order_gate`가 둘 다 true/둘 다 false. 관문 요청은 T-3K = `preset`, R-0·R-0K는 기록만(`gate_request_recorded`). 어긋나면 **S-3**. 멈춤 순서는 H-T3-0 → S-11 → S-3 → H-T3-3 …(S-3 종료 2). 출력 `H-0.R11-1_record_check`(묶음별 줄 종류 수, `kind_defect`, `record_mismatch`, 요청 기록). 앞 판은 R-0 줄에 4.2 대조를 하지 않았고, R-0K·T-3K는 입력 파일 기준 rev5 2.2 대조(`config_check`, H-T3-3)만 했다. 그 대조는 그대로 둔다 |
| R11-2 T4h 찾기 | `p2_v5j.py u9`(`t4h_places`, `rod_reading_lookup`) | VB 줄의 T4h는 그 줄이 든 `--vb` 파일의 관례 폴더(`<stem>_t4h/`, 같은 폴더의 `t4h/`)에서만 찾는다. `--t4h-root`는 어느 `--vb` 파일에도 관례 폴더가 없을 때만 1개 줄 수 있다. 관례 폴더가 있는데 주거나 2개 이상 주면 **입력 오류**: 판정하지 않고 **S-11**, 종료 2(출력 `R11-2_t4h_places.input_error`). 기록된 `t4h_file`이 찾는 곳 전체에서 0개 또는 2개 이상이면 **S-2**. `t4h_file`이 없는 줄은 앞 판대로 구성 선언으로 읽는다(R3-C8). 출력 `H-5.R11-2_t4h_lookup`(상태별 수). 라이브러리 함수 `rod_reading_from_t4h(line, t4h_root)`는 `../path2_v5c`가 이름으로 쓰므로 그대로 두었다 |
| R11-4 커밋 정체성 | `p2_4368.py chrono --git-at-start <커밋>` | 모든 Chrono 행(열린 루프 포함, `--gs`에서도)의 `batch.json` `cases[].code_at_launch.git.head`가 판정서 `git_at_start`와 같아야 한다(40자리 또는 7자리 이상 약칭의 앞부분 일치). 기록이 없거나 다르면 **S-12**. `result.json` `code_state.git_at_start.head`가 있는 행은 그것도 같아야 한다(다르면 S-12, 없으면 기록만). `--git-at-start`를 주지 않으면 판정 불가(확인 안 함). 출력 `R11-4_commit_identity`(행 상태별 수, `code_state` 상태별 수) |
| R11-5 G-S 행 등급 | `p2_4368.py chrono --gs` | 이 도구는 G-S 행에 등급을 내지 않는다(키 있음·형식·정체성만). 출력 `R11-5_gs_grades`에 "G-S 행 등급은 판정하지 않음"을 적는다 |
| 바꾸지 않음 | – | R11-3(명령 해시의 뜻)은 정의 확인이고, 이 폴더는 H-6·H-7 해시를 ③ 구분에 쓰지 않는다(태그·`extend_start_rule`로 구분, rev8 R8-1b 그대로). R11-6(G-S 출력 보관)은 실행 절차라 도구 코드가 없다. `p2_4368.py harness`의 4.2 대조는 H-1~H-10 줄(프리셋 켬·켬)만 다루고 H-0 줄은 `p2_t3k.py` 몫이라 기대값을 바꾸지 않았다. `p2_d1.py`·`p2_u3.py`에는 T4h 찾기와 4.2 스위치 대조가 없다 |

- 2026-11-13 G-S `…_130358`(`ba2da55`)에 `chrono --gs --git-at-start ba2da55`를 돌린 결과(참고, R11-7대로 인용하지 않음): 12행 가운데 11행 `code_at_launch` 일치, 열린 루프 1행(`GS_P3a_G1_B_VB_prop_lift10`) 기록 없음 → S-12(러너 기록 추가 전이라 예상된 결과). `code_state` 일치 9행, 없음 2행. `law_locked` SCM 9행·L2b 1행 통과, R10-2 출처 확인 12/12.
- 같은 실행에서 L1-R 행 `GS_D1C1_top_flat_crx3`의 `result.json`을 찾지 못했다(판정 불가 1건). L1-R 결과 폴더의 시각(`…_130359`)이 배치 시각(`…_130358`)보다 1 s 늦었기 때문이다. 이 문제는 이미 봉인된 rev7 R7-5에 규칙이 있었는데 경로 2가 반영하지 않았던 것이다. 아래 "rev7 R7-5 반영" 절에서 고쳤다.

### 도구 sha256 (rev11 판, LF 바이트)

- 이 표는 rev11 판(커밋 `582fa93`) 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `4643dd407a9346db954b1db7e752c94f76fa1ed97e71d6cb78e5242af97d3a9b` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f63cead31f6cde5dd23fe504370ec5c9f4101d7967c6eebc9aab3c08c642acf8` | 바뀜 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `e5d769b925a1d3047a8f1a42443894f761520950d8d1ec75c31499e9ae7dd3fe` | 바뀜 |
| `test_p2_4368.py` | `4315553ec05d4c71c1a68c1ee2ecb5942ba806f9b1df5deaf643a1a6a94790c8` | 바뀜(111개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `585384fa8693ff70703782349de4f0590a63782de5e886f4be32407ef0b962bf` | 바뀜(30개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `24d5141213a5daa01500809d0b5b62f373bc6c3a91c8c096cbb6f21d0c9f0ba7` | 바뀜(20개) |

- 자체 시험은 다섯 파일 189개(앞 판 168개)다. 더한 것(21개): `test_p2_4368.py` 6개(rev11 봉인과 불일치 S-1, 열린 루프 `code_at_launch` 일치·없음·다름, 7자리 약칭·짧은 값·인자 없음, level 행 `code_state` 일치·다름·없음), `test_p2_t3k.py` 11개(줄 종류 수와 R-0 끔·끔 통과, R-0 기록이 끔이면 S-3 아님, 결함 8가지, 요청 기록만·G-S S-11), `test_p2_v5j.py` 4개(찾는 곳 규칙, 한 번·여럿·없음·다른 실행 폴더, 재집계 S-2, CLI 입력 오류 S-11). 합성 H-0 줄에 `t3.bundle`과 `k1_order_gate_request`를 넣었고, 시험의 `run_main`이 `chrono`에 배치 기록 head를 `--git-at-start`로 넘긴다.
- `p2_4368.py`와 `p2_v5j.py`가 바뀌었으므로 `../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`(`4643dd40…`)와 `P2_V5J_SHA`(`e5d769b9…`)를 고쳐야 한다(그 폴더 작성자 몫). `path2_v5c`가 단일 `--t4h-root`로 T4h를 읽는 부분(`p2v5c_stage1.judge_all`)도 R11-2 대상인지 그 폴더에서 판단해야 한다. `P2_CORE_SHA`는 아래 R7-5 반영으로 다시 바뀌었다.

## rev7 R7-5 반영 (L2b·L1-R 행 폴더, `v5_resume_4368_rules_rev7.md` 126·127행, 2026-11-13 rev11 판 뒤)

rev7 R7-5는 경로 1 집계 v2의 행 폴더 찾기를 정한 봉인 문장이다. 경로 2는 그때까지 `07_results/S6|S8/*<--tag>*<배치 시각>`처럼 시각이 정확히 같은 폴더만 찾았다. 그래서 러너 폴더 시각이 1 s 늦으면 행을 찾지 못했다. 이번에 같은 문장대로 바꿨다. 근거는 rev7 문장과 러너 기록 꼴(행 로그의 `batch wall … -> <폴더>` 줄, `progress.log`의 `START`·`END` 줄)뿐이다. 경로 1 코드는 열지 않았다.

| 항목 | 도구 | 반영 |
|---|---|---|
| 행 로그 | `p2_4368.py chrono`(`resolve_runner_row`) | L2b(`run_S8C.py`)·L1-R(`run_S6C.py`) 행 폴더 = `<배치>/<case>.log`의 **마지막** `batch wall … -> <폴더>` 줄의 폴더(`case_log`). `result.json`은 `<폴더>/<--only>/result.json`(없으면 `<폴더>/result.json`)이다 |
| 옮겨 찾기 | 같음 | 그 폴더에 `result.json`이 없으면 `<repo>/07_results/` 아래 같은 상대 경로(`07_results/` 뒤 부분)를 한 번 더 본다(`case_log_relocated`). 그래도 없으면 행을 판정하지 않고 **S-11** |
| 시각 창 | 같음 | 그 줄이 없으면 행 시각 창(`progress.log`의 그 case `START`~`END`, 없으면 배치 시각 + 행 `wall_s`) ±2 s 안에 시각이 든 러너 폴더(`07_results/S6`·`S8` 바로 아래, 이름 끝 `_<YYYYmmdd_HHMMSS>`, `result.json` 있음)를 찾는다. 하나뿐이면 그 폴더(`time_window`)를 쓰고, 없거나 둘 이상이면 판정하지 않고 **S-11** |
| 후보 범위(경로 2 읽기) | 같음 | "그 행의 러너 폴더"를 그 행 argv `--tag` 값이 이름에 든 폴더로 좁힌다. 같은 시각에 시작한 다른 행(예: `…_130359`의 L1-R과 L2b)의 폴더를 후보로 세지 않으려는 것이다. 같은 `--tag`의 다른 G-S 실행 폴더는 시각 창 밖이라 후보에 들지 않는다 |
| 기록 | 같음 | 행 `r75_folder`(`method`, `folder`, `case_log_target`, `window`, `candidates`, `why`), 출력 `R7-5_row_folders`(방법별 행). `batch.json`의 `s8c_check`·`s6c_check.result_json`이 찾은 폴더와 다르면 기록만 한다 |

- 2026-11-13 G-S `…_130358`에 `chrono --gs --git-at-start ba2da55`를 다시 돌린 결과(참고, R11-7대로 인용하지 않음): L1-R `GS_D1C1_top_flat_crx3`와 L2b `GS_D1C2_middle_fdown3.2_Fs4`의 폴더를 모두 `case_log`로 찾았다(`…_130359`). 판정 불가는 0건이다. 남은 멈춤은 열린 루프 행 `code_at_launch` 없음(R11-4, S-12) 1건뿐이다. `code_state`는 일치 9행, 없음 3행(L1-R 결과가 이제 읽혀 1행 늘었다).
- 자체 시험 194개(앞 절 189개). `test_p2_4368.py`에 5개를 더했다: 1 s 늦은 폴더를 행 로그로 찾음, 같은 tag의 다른 G-S 폴더와 혼동하지 않음, 결과 루트 아래로 옮겨 찾기, 로그 없음(시각 창 유일 후보 통과, 둘이면 S-11, 창 밖 제외, `progress.log` 우선), 로그 폴더에 결과 없음 S-11. 합성 L2b 배치는 이제 러너 폴더를 `<tmp>/07_results/S8/<tag>_<배치 시각 + 1 s>/<case>/`에 두고 행 로그로 가리킨다.

### 도구 sha256 (rev7 R7-5 반영 판, LF 바이트)

- 이 표는 R7-5 반영 판(커밋 `3eba3c5`) 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `a8c625bf91184ec970a446a3997510ac2f8ce24df9d90b92b101b99b34a3fd43` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f63cead31f6cde5dd23fe504370ec5c9f4101d7967c6eebc9aab3c08c642acf8` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `e5d769b925a1d3047a8f1a42443894f761520950d8d1ec75c31499e9ae7dd3fe` | 그대로 |
| `test_p2_4368.py` | `daedbfb12f13f7c38a39a566dc154ac9c412e04dea975b3db6984d60b2a63b75` | 바뀜(116개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `585384fa8693ff70703782349de4f0590a63782de5e886f4be32407ef0b962bf` | 그대로(30개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `24d5141213a5daa01500809d0b5b62f373bc6c3a91c8c096cbb6f21d0c9f0ba7` | 그대로(20개) |

- `../path2_v5c/p2v5c_common.py`: `P2_CORE_SHA` = `a8c625bf…`, `P2_V5J_SHA` = `e5d769b9…`로 맞춰야 한다(그 폴더 작성자 몫). `P2_CORE_SHA`는 아래 rev12 반영으로 다시 바뀌었다.

## rev12 반영 (`v5_resume_4368_rules_rev12.md`, sha256 `78f1f99b…`, 2026-11-13)

앞 절과 다른 곳은 아래가 맞다. 근거는 rev12 문장뿐이다(경로 1 코드·출력은 열지 않았다).

| rev12 | 도구 | 반영 |
|---|---|---|
| R12-6 봉인 확인 | `p2_4368.py`(`check_seals`, 다섯 도구 공통) | rev12 raw sha가 코드의 봉인 sha와 `.sha256` 첫 값 둘 다와 같고 LF·BOM 없음일 때만 통과(아니면 S-1, 종료 2). 출력 `seals.rev12_sha256` |
| R12-1 T4h 찾기 범위 | `p2_v5j.py u9` | 확인만 했다. 이 폴더에서 T4h를 읽는 판정은 `u9`의 J-P3 로드 판독뿐이고, 이미 R11-2 정의 1~3과 Q-R12-1 = A를 따른다. `t4h_file` 키가 없는 줄은 R3-C8 구성 규칙으로 읽고, 기록이 있는데 찾는 곳에서 0개 또는 2개 이상이면 S-2다. 라이브러리 함수 `rod_reading_from_t4h(line, t4h_root)`(단일 폴더, 못 찾으면 None)는 이 폴더의 판정에서 쓰지 않는다. `../path2_v5c`가 이름으로 부르므로 남겨 두었다. 그 폴더의 T4h 읽기는 R12-1 대상이다 |
| R12-2 dirty | `p2_4368.py chrono` | Chrono 행 `code_at_launch.git`의 `clean`·`dirty`·`paths`는 기록만 한다. 행 `launch_git_record`와 기록 "R12-2: dirty tree at launch recorded"를 남긴다. 앞 판은 `dirty`가 비어 있지 않으면 S-12였다 |
| R12-3 `--git-at-start` | `p2_4368.py chrono`(`--gs` 포함) | 필수다. 없거나 7자리보다 짧으면 입력 오류: 행을 하나도 판정하지 않고 S-11, 종료 2(출력 `input_error`, `batches_not_judged`). 앞 판은 없으면 판정 불가(종료 1)였다 |
| R12-4 열린 루프 `code_state` | `p2_4368.py chrono` | 열린 루프 행(C-6·C-7)의 `result.json` `code_state.git_at_start`는 기록만 한다(`code_state` = `openloop_record_same` / `openloop_record_differs`). 커밋 대조는 `code_at_launch.git.head`만이다 |
| R12-5 시각 창 대체 | `p2_4368.py`(`resolve_runner_row`, `runner_root`, `folder_name_re`) | 행 로그에 `->` 줄이 없을 때만 쓴다. 창은 `progress.log` START~END이고, 없으면 배치 시각 + `wall_s`다. `est_s`는 쓰지 않고, `wall_s`가 없으면 창을 정할 수 없다. 창 양 끝에 ±2 s를 둔다. 후보는 `run_S8C.py`면 `07_results/S8/` 바로 아래 이름이 정확히 `<tag>_<YYYYmmdd_HHMMSS>`, `run_S6C.py`면 `07_results/S6/` 바로 아래 이름이 `<기본>_<tag>_L1R_<stamp>`로 끝나는 폴더다(정규식 정확 맞춤, `_check_L1R_` 꼴 제외, 부분 문자열 맞춤 없음). 거기에 `<--only>/result.json`이 있어야 한다. 0개·2개 이상·창 불가·`--tag`/`--only` 없음은 입력 오류 S-11(종료 2)이다. 앞 R7-5 반영 판은 이름에 tag가 들어 있기만 하면 후보로 셌다 |

- 2026-11-13 G-S `…_130358`에 `chrono --gs --git-at-start ba2da55`를 돌린 결과(참고, R12-6대로 인용하지 않음): 판정 불가 0. L1-R·L2b 행은 `case_log`. 멈춤은 열린 루프 행 `code_at_launch` 없음(S-12) 1건으로 앞 판과 같다. `--git-at-start`를 빼면 S-11(종료 2, 행 0)이다.

### 사용자 결정 24 (2026-11-13, 최종 Y 감사): `t4h_file` 값 결함 = S-2

- `p2_v5j.rod_reading_lookup`은 줄에 `t4h_file` **키가 없을 때만** `no_t4h_file`(R3-C8 구성 규칙)로 본다. 키가 있는데 값이 None이거나 문자열이 아니거나 빈 문자열이면 `bad_t4h_file`로 보고 **S-2**로 멈춘다. 구성 규칙으로 대신하지 않는다(rev12 R12-1 Q-R12-1 = A의 취지, 경로 1·`path2_v5c`와 같은 읽기). 앞 판은 이 경우를 `no_t4h_file`로 읽었다. 출력 `H-5.R11-2_t4h_lookup`에 `bad_t4h_file` 수가 있다.
- 시험 `test_p2_v5j.py`에 1개를 더했다(키 없음 → 구성, None·숫자·빈 문자열 → S-2, 재집계 끝에서 끝). 다섯 파일 205개다.

### 도구 sha256 (rev12 판, LF 바이트)

- 이 표는 rev12 + 결정 24 판(커밋 `e6971e5`) 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.
- 결정 24 반영으로 `p2_v5j.py`·`test_p2_v5j.py`가 바뀌었다. 아래 표는 그 뒤의 값이다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `a948d9a138557f6a649ffd9a5b37cd018201525cb6d8a51480d3e449a2f9ca81` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f63cead31f6cde5dd23fe504370ec5c9f4101d7967c6eebc9aab3c08c642acf8` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `69d0e747254cea35196101a9a2fc1b0e3c4e6a15ba1cb4511a4c8c41ca3e25db` | 바뀜(결정 24) |
| `test_p2_4368.py` | `aa7bacde28111bfbf9e02bab05997a63e23a64b7f1b388069c639cc7b31d2158` | 바뀜(126개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `585384fa8693ff70703782349de4f0590a63782de5e886f4be32407ef0b962bf` | 그대로(30개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `1380d01eb0c0f28bc13ff62c2b2276f225b679a2fb2ab895647b3415d9a67b2a` | 바뀜(결정 24, 21개) |

- 자체 시험은 다섯 파일 204개다(앞 판 194개). `test_p2_4368.py`에 10개를 더했다. 더한 것은 rev12 봉인과 불일치 S-1, dirty 기록만, 열린 루프 `code_state` 기록만, 폴더 이름 정확 맞춤(L1-R `_check_L1R_` 제외, 부분 문자열·접두 없음, L2b 다른 tag), L1-R 시각 창 6가지(통과, 확인 실행 무시, 후보 둘, 없음, `est_s` 미사용, `wall_s` 없음)다. `--git-at-start` 없음·짧음 시험은 R12-3에 맞게 입력 오류로 고쳤다. C-2 고정 행 시험에도 이 인자를 준다.
- `../path2_v5c/p2v5c_common.py`: `P2_CORE_SHA` = `a948d9a1…`, `P2_V5J_SHA` = `69d0e747…`로 맞춰야 한다(그 폴더 작성자 몫). `P2_CORE_SHA`는 아래 절에서 다시 바뀌었다.

## harness 격자 태그·--gs (최종 Y `bbacfd7` G-S 뒤, 사용자 결정 19: 새 rev 없이 도구만)

| 항목 | 도구 | 반영 |
|---|---|---|
| 격자 run 태그 | `p2_4368.py harness` | `grid_json`의 run(`results[i].runs[j]`)에 `controller_tag`가 없으면 그 job 기록 `results[i]`의 `controller_tag`를 읽는다. rev8 R8-1이 격자 job 기록의 태그를 "top-level controller_tag"로 정했기 때문이다. ~~run에 자기 태그가 있으면 그것을 쓴다.~~ (R4 결정 129로 바뀜: 격자 run 태그는 `results[i]`의 최상위 `controller_tag`만 읽고 run 자신의 필드·`resume_k1` 블록은 읽지 않는다. 아래 "R4 결정 129" 절) 둘 다 없으면 앞 판대로 S-11이다. 앞 판은 run만 읽어서 `bbacfd7` G-S의 격자 6줄에 S-11을 냈다 |
| `harness --gs` | 같음 | G-S(원판 11.2)용이다. 묶음을 `GS-<묶음>`으로 적고, 규칙 5.1 줄 수 대조를 하지 않는다. 묶음 합(`HARNESS_COUNTS`)과 H-4 파일별 242줄이 여기에 든다(S-15 생략). manifest `expect_lines`와 줄 키 중복(S-15)은 그대로 본다. 목록 파일의 `kind`에 `"auto"`를 주면 run_v5 jsonl 한 파일 안의 여러 판을 줄마다 `job.setting`으로 읽는다. `VB`이면 VB, `LS1`~`LS4`이면 LS(둘 다 ③ 태그)이고, 그 밖의 설정(V0·V1~V8·V0v·L1·L2 …)은 V0(③ 아닌 태그)다. 설정이 없는 줄은 S-11이다. 나눈 입력 파일을 따로 만들 필요가 없다. 출력 묶음에 `auto_kinds`(줄 종류별 수)가 들어간다. `auto`를 `--gs` 없이 쓰거나 run_v5가 아닌 형식에 쓰면 도구 오류(종료 3)다 |

- `bbacfd7` G-S 하네스 출력에 `harness --gs --manifest gs_harness_bbacfd7\p2h_manifest_gs_auto.json`을 돌린 결과(참고, 인용하지 않음): 종료 0, 멈춤 0. 격자 6줄은 부모 태그 `final_C4G2_P3_LAS_K1`로 통과했다. GS-H-9는 25줄(V0 14, VB 1, LS 4, 격자 6)이고, 다른 묶음도 모두 통과했다.

### 도구 sha256 (harness 격자 태그·--gs 판, LF 바이트)

- 이 표는 harness 격자 태그·--gs 판(커밋 `c969b57`) 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `424e12f98ba2441b6d51eef55d3ee5c2ae7be49e38413b34532c78ac53a22c67` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `f63cead31f6cde5dd23fe504370ec5c9f4101d7967c6eebc9aab3c08c642acf8` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `69d0e747254cea35196101a9a2fc1b0e3c4e6a15ba1cb4511a4c8c41ca3e25db` | 그대로 |
| `test_p2_4368.py` | `65c55a792ff93200f95db1c3b339b353c93c03438b5cf6e4b68397c6f192e62b` | 바뀜(129개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `585384fa8693ff70703782349de4f0590a63782de5e886f4be32407ef0b962bf` | 그대로(30개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `1380d01eb0c0f28bc13ff62c2b2276f225b679a2fb2ab895647b3415d9a67b2a` | 그대로(21개) |

- 자체 시험은 다섯 파일 208개(앞 판 205개)다. `test_p2_4368.py`에 3개를 더했다. 격자 부모 태그 시험은 부모 태그로 통과, 부모 태그가 틀리면 S-2, 둘 다 없으면 S-11, run 태그 우선을 본다(이 마지막 항목은 R4 결정 129로 "run 태그를 읽지 않음"으로 바뀌었다). `--gs` 시험은 주 실행 S-15와 `--gs` 생략, 중복 키 S-15 유지를 본다. `auto` 시험은 판 섞임 6줄 분류, LS 줄 비③ 태그 S-2, 설정 없음 S-11, `--gs` 없는 `auto`는 종료 3인 것을 본다.
- `../path2_v5c/p2v5c_common.py`: `P2_CORE_SHA` = `424e12f9…`, `P2_V5J_SHA` = `69d0e747…`로 맞춰야 한다(그 폴더 작성자 몫).

## K-0 sidecar 리스트 (`p2_t3k.py`, H-0 본 실행 전, 사용자 결정 19: 새 rev 없이 도구만)

- 러너 공용 기록기 `resume_k1_identity.py <out> --moment start|end`는 `<stem>.identity.json`의 `start`·`end`를 **기록 리스트**로 덧붙여 쓴다. 2026-11-13 scratch 실측 결과 세 출력 모두 `{"start": [{…}], "end": [{…}]}`였다. 앞 판 `identity_check`는 dict만 받았기 때문에 실제 sidecar에서 `identity_file: source missing`(판정 불가 → S-14)을 냈다.
- 이번 판의 읽기(`sidecar_records`, `identity_check`)는 다음과 같다.
  - `start`·`end`는 dict 1개(옛 꼴)나 dict가 하나 이상 든 리스트로 받는다. 키 없음·빈 리스트·dict가 아닌 항목은 앞 판대로 source missing(판정 불가)이다.
  - R6-C2 조건은 **모든 기록**에 적용한다. 모든 `start`·`end` 기록의 `git.head`가 하나의 같은 값이고 `git_at_start`와 같아야 한다(다르면 H-T3-3). 작업 트리·스레드 다섯 변수·`rules_seals`는 모든 `start` 기록에서 성립해야 한다.
  - 행에 `records`(start·end 기록 수)를 남긴다.
- **두 경로 차이(공개)**: 경로 1은 리스트의 마지막 기록을 읽는다고 전달받았다. 기록이 하나면 두 경로 결과가 같다. 기록이 여럿이고 앞 기록이 다르면 경로 2만 멈춘다. 판정서에 이 점을 적고 감사에서 비교한다. 경로 2가 모든 기록을 보는 까닭은, 다시 시작해 기록이 덧붙은 실행에서 앞 기록의 커밋·트리 상태가 "같은 실행"(R6-C2) 확인에서 빠지지 않게 하려는 것이다.
- 자체 시험은 다섯 파일 214개(앞 판 208개)다. `test_p2_t3k.py`에 6개를 더했다(36개). 더한 것은 sidecar 꼴 5가지(dict, 리스트 1개, 리스트 2개 같은 head, 리스트 2개 다른 head = H-T3-3, 빈 리스트 = 판정 불가)와 덧붙은 두 번째 `start` 기록의 dirty·스레드·봉인 실패를 놓치지 않는지다.

### 도구 sha256 (K-0 sidecar 리스트 판, LF 바이트)

- 이 표는 K-0 sidecar 리스트 판(커밋 `2d4b390`) 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `424e12f98ba2441b6d51eef55d3ee5c2ae7be49e38413b34532c78ac53a22c67` | 그대로 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `ede708d8d45797ecb1f27949c020e44474c06f52bf0aafb71eb1eb4ad55055fb` | 바뀜 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `69d0e747254cea35196101a9a2fc1b0e3c4e6a15ba1cb4511a4c8c41ca3e25db` | 그대로 |
| `test_p2_4368.py` | `65c55a792ff93200f95db1c3b339b353c93c03438b5cf6e4b68397c6f192e62b` | 그대로(129개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `c82e098f9a0bb3fdb789b9d6c241a23bdd9286c6ea12ca77310c052ddcc9e7a9` | 바뀜(36개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `1380d01eb0c0f28bc13ff62c2b2276f225b679a2fb2ab895647b3415d9a67b2a` | 그대로(21개) |

- `p2_4368.py`·`p2_v5j.py`는 바뀌지 않았으므로 `../path2_v5c`의 `P2_CORE_SHA`·`P2_V5J_SHA`는 그대로다.

## D-1 파일 안의 dg3 행 (`p2_t3k.py`, H-0 경로 2 첫 판정 뒤, 사용자 결정 19: 새 rev 없이 도구만)

- 러너는 dg3 행을 D-1 출력 파일 안에 함께 쓴다. `las_T3_R0.jsonl`에 2행, `las_T3.jsonl`에 4행이고, 그 행은 `t3.kind` = `"dg3"`이며 d1 키가 없다. 앞 판의 D-1 색인은 이 행들을 키 None의 D-1 줄로 세었다. 그래서 a861981 H-0의 경로 2 판정에서 "R-0 D-1 key set differs (6 vs 5)", "T-3K K-1 key set differs (305 vs 304)", "duplicate key" 4건이 H-T3-3으로 났다.
- 이번 판은 D-1 색인(R-0·R-0K·T-3K)에서 `t3.kind == "dg3"`인 줄을 건너뛴다. 근거는 rev5 2.5와 키 목록 "R-0 = D-1 5 + dg3 2"(T-3b dg3 4)다. dg3 행은 앞 판대로 `--dg3-r0`·`--dg3-t3`의 `r79.json` 기록으로 대조한다. 건너뛴 수는 출력 `H-0.dg3_rows_in_d1_files_skipped`(묶음별)에 남는다. `t3.kind`가 dg3가 아닌데 d1 키가 없는 줄은 앞 판대로 D-1 키 문제(H-T3-3)다.
- rev5 2.2(57행)의 줄마다 `slope_clearance_margin.enable` True·`flat_soil_margin_m` 0.03 대조는 바꾸지 않았다. 사용자 결정(2026-11-13)은 D-1 줄에 이 키가 없는 것을 기록 결함으로 보았고, 러너가 `resume_k1.slope_clearance_margin.settings.enable`을 기록하게 고친 뒤 H-0을 다시 실행한다.
- 자체 시험은 다섯 파일 216개(앞 판 214개)다. `test_p2_t3k.py`에 2개를 더했다(38개). 하나는 D-1 파일에 dg3 행 2·4개를 섞어도 통과하고 건너뛴 수가 R-0 2·T-3K 4이며 d1 키 없는 비dg3 줄은 H-T3-3인지 본다. 다른 하나는 `enable` True + 0.03은 통과이고, 키 없음·False·다른 margin은 설정 결함인지 본다.

### 도구 sha256 (D-1 파일 안의 dg3 행 판, LF 바이트)

- 이 표는 dg3 행 판(커밋 `f7c6d55`) 당시의 이력 값이다. **현재 값은 "chrono 열린 루프 C-7a·C-7b·probe" 절 표**에 있다.

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `424e12f98ba2441b6d51eef55d3ee5c2ae7be49e38413b34532c78ac53a22c67` | 그대로 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `44141c9f74a6e8099218722fd731888e9c765832614e788114ef6089da8b9a79` | 바뀜 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `69d0e747254cea35196101a9a2fc1b0e3c4e6a15ba1cb4511a4c8c41ca3e25db` | 그대로 |
| `test_p2_4368.py` | `65c55a792ff93200f95db1c3b339b353c93c03438b5cf6e4b68397c6f192e62b` | 그대로(129개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `e6b5e11a15b2530e56481897f29360761df8a2dd4c49336c284334e94962899c` | 바뀜(38개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `1380d01eb0c0f28bc13ff62c2b2276f225b679a2fb2ab895647b3415d9a67b2a` | 그대로(21개) |

- `p2_4368.py`·`p2_v5j.py`는 그대로이므로 `../path2_v5c`의 고정값도 그대로다.

## chrono 열린 루프 C-7a·C-7b·probe (b9f5707 Chrono 경로 2 판정 뒤, 사용자 결정 19·2026-11-14: 새 rev 없이 도구만)

- R2 본 묶음 Chrono 판정(`judge_b9f5707\chrono_path2\p2h_chrono.json`)에서 경로 2 도구 결함 2건이 멈춤과 판정 불가를 냈다. 함께 결정 1건을 반영했다.

| 항목 | 반영 | 근거 |
|---|---|---|
| C-7a·C-7b 열린 루프 | `OPENLOOP_CIDS` = C-6·C-7·C-7a·C-7b. `expected_chrono_tag`·`row_is_openloop`이 C-7a·C-7b를 열린 루프 행으로 읽는다. 행 수 대조(`--check-counts`)에서는 C-7로 센다(`C7_ALIASES`). 앞 판은 C-6·C-7만 알아서 C-7a·C-7b를 제어기 행으로 판정했고, 태그·4.2 기록에서 S-2·S-3 멈춤 13건과 판정 불가 2건을 냈다 | rev4 82행 "`criteria_id`가 `C-7`이든 `C-7a`·`C-7b`이든 판정은 같다" |
| V0 열린 루프의 `v5_hydraulics` 블록 없음 | `v5_setting` = V0인 열린 루프 행의 `result.json`에 `v5_hydraulics` 블록이 아예 없으면 "제어기 없음"으로 정상 처리하고 기록만 한다(`openloop_v0_without_v5`). 본 실행 4.1 대조와 G-S 키 확인 모두에서 `controller_options.applied`를 요구하지 않는다. VB 열린 루프 행에 블록이 없으면 앞 판대로 S-2(G-S는 S-11)다 | 사용자 결정 2026-11-14, 원판 5.3 "V0라 유량 항목 해당 없음". 판정서에 공개 |
| probe 행의 O-C5 | `r4368.role` = probe인 C-8a·C-8b 행(OC5PROBE)에는 O-C5 본 행 블록(1 ms 재집계로 m 계산, S-9·S-10, `t_D` 정의 불가 = 판정 불가)을 적용하지 않는다(`is_probe_row`, 행 `oc5.probe` = true). probe는 `oc5k`의 k 절차 입력이다. 앞 판은 7 s probe에 이탈이 없어 판정 불가 4건을 냈다 | 원판 5.4 |

- 건조 확인(판정 아님, scratch): 고친 도구로 R2 본 묶음 배치 8개를 다시 돌렸다. 종료 0, 멈춤·판정 불가·실패 0이다. 행 수는 C-1 10·C-3 2·C-4 4·C-5 35·C-6 1·C-7 2이고, C-7b 기록은 "V0 open-loop row without v5_hydraulics block"이다.
- 자체 시험: `path2` 다섯 파일 219개(앞 판 216개)다. `test_p2_4368.py`에 3개를 더했다(132개). 하나는 C-6·C-7a·C-7b 열린 루프를 본 실행·G-S 두 모드로 본다(S-2·S-3·S-11 없음, C-7 2행으로 셈, V0 블록 없음 기록, VB 블록 없음은 여전히 S-2·S-11). 다른 하나는 probe 행에 O-C5 블록이 없는지, 같은 행이 본 행이면 블록이 남는지를 본다. `../path2_v5c` 33개도 통과한다.

### 도구 sha256 (chrono 열린 루프 C-7a·C-7b·probe 판, LF 바이트; 현재 값은 아래 rev18 절)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `0ccc518695d63bf7a3a4d7ebf164a5047833d570226f44e09578b9175da6bcd9` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `44141c9f74a6e8099218722fd731888e9c765832614e788114ef6089da8b9a79` | 그대로 |
| `p2_u3.py` | `408944c498da8736e343c2dbc2d816f6fdbe8a5ecd73a0a96689f06680bc5f28` | 그대로 |
| `p2_v5j.py` | `69d0e747254cea35196101a9a2fc1b0e3c4e6a15ba1cb4511a4c8c41ca3e25db` | 그대로 |
| `test_p2_4368.py` | `d9eed4709b2c51454e7bb64d852111376298c8ba637be80fccfbacf39ee02d62` | 바뀜(132개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `e6b5e11a15b2530e56481897f29360761df8a2dd4c49336c284334e94962899c` | 그대로(38개) |
| `test_p2_u3.py` | `245c03ff2a731fb33606f992328660f46f669dbee41cac4e20dc58b01133bb99` | 그대로(11개) |
| `test_p2_v5j.py` | `1380d01eb0c0f28bc13ff62c2b2276f225b679a2fb2ab895647b3415d9a67b2a` | 그대로(21개) |

- `../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`를 `0ccc5186…`으로 맞췄다(같은 커밋). `p2v5c_common.py` sha256은 `86e922f1e6721e098204e3eff686e20907ea984b393659d4515f66c46a402247`이고, 그 폴더 README 표도 고쳤다. `P2_V5J_SHA`(`69d0e747…`)는 그대로다.

## rev18 R3b: chrono 봉인 목록 rev16~rev18 (`v5_resume_4368_rules_rev18.md`, sha256 `3693a69c…`, 2026-11-15)

- 작성자 공개: 원 경로 2 작성자를 다시 부를 수 없어 새 작성자(새 에이전트 실행, 경로 1 코드·출력을 열지 않음)가 고쳤다(사용자 결정 62).
- R18-1 (다)·순서 2: "Chrono 판정 도구의 봉인 목록에 rev16~rev18을 넣는다(두 경로 같게)". `p2_4368.py`에서는 `chrono` 하위 명령만 바꿨다. 새 상수 `CHRONO_SEALS`(rev16 `b3899194…`, rev17 `9400660e…`, rev18 `3693a69c…`, 각 `.sha256` 첫 토막)와 함수 `check_chrono_seals`(raw sha = 코드 sha = `.sha256` 첫 값, LF, BOM 없음)를 Chrono 절에 두고, `main`은 `chrono`일 때만 이 결과를 `seals.chrono_rev16_18`로 더해 하나라도 어긋나면 S-1(종료 2)로 멈춘다. 출력 `seals.chrono_rev16_18_sha256`에 세 값을 적는다. 다른 하위 명령(`seal`·`harness`·`anchors`·`oc5k`·`jp`·`openloop`·`compare`)과 공용 `check_seals`는 그대로다(하네스 도구 목록 갱신은 R4 몫, R18-1).
- 시험 `test_p2_4368.py`에 4개를 더했다(136개): 실제 rev16~18 sha와 `.sha256`, rev17 값 어긋남 → `chrono` S-1·`seal`은 그대로 통과, rev18 파일 없음 → 실패, `chrono` 출력의 세 sha 기록. `path2` 다섯 파일 223개 통과.
- **`../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`(`0ccc5186…`)는 이 커밋에서 고치지 않았다.** R18-1 (다)의 허용 목록에 `path2_v5c`가 없기 때문이다. 그래서 `path2_v5c`는 새 sha로 고칠 때까지 `P2-SHA`(종료 2)로 멈추고, 그 폴더 시험 `test_pinned_sha` 1건이 실패한다(32/33). R4 하네스 도구 커밋에서 맞출 것을 메인 세션에 넘긴다.

- **rev19 R19-8(2026-11-15)**: `CHRONO_SEALS`에 rev19(`7f87b8bb…`)를 더했다(rev16~rev19). 출력 키는 `seals.chrono_rev16_19`·`seals.chrono_rev16_19_sha256`으로 바꿨다. 시험 1개를 더했다(rev19 값 어긋남 → `chrono` S-1, 137개). `P2_CORE_SHA`는 R4에서 맞춘다(사용자 결정).

- **rev20 R20-4(2026-11-15)**: `CHRONO_SEALS`에 rev20(`615a8fbd…`)을 더했다(rev16~rev20). 출력 키는 `seals.chrono_rev16_20`·`seals.chrono_rev16_20_sha256`. rev19 값 어긋남 시험을 rev19·rev20 두 경우로 늘렸다(138개).

- **rev21 R21-3(2026-11-15, 브랜치 `z4375-p2chrono`)**: `CHRONO_SEALS`에 rev21(`ecd70949…`)을 더했다(rev16~rev21). 출력 키는 `seals.chrono_rev16_21`·`seals.chrono_rev16_21_sha256`. 봉인 값 어긋남 시험에 rev21을 더했다(139개).

### 도구 sha256 (rev21 판, LF 바이트; 이력 값, 현재 값은 마지막 "R4 B-1" 절 표)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `9e2673d5e50614346cfc86458ddc4f8afadea03250b98cb1fd224309f803c03d` | 바뀜(`chrono` 봉인 목록만; rev20 판 `be490597…`, rev19 판 `fe8f8b29…`, rev18 판 `434734ce…`) |
| `test_p2_4368.py` | `9032e646532e43eea1e27537abb4fb31bf0e69bb8d28e39a9b510d6c42391d3a` | 바뀜(139개) |
| `p2_d1.py`·`p2_t3k.py`·`p2_u3.py`·`p2_v5j.py`와 그 시험 | 위 표와 같음 | 그대로 |

## 하지 않는 것 (범위)

- **원 규칙 등급의 재집계는 하지 않는다.** H-0 T-3K(`las_targeted_rules` 원판~rev5), H-1·H-2(D-1 선별 규칙), H-3·H-4(`u3_u6`), H-5(`u9`), H-6~H-10(v5 기준 + 개정 1~12b), C-1~C-5 판정 블록(D-1 규칙 11, 개정 12 2.2)의 통과·미달 재집계가 여기에 든다. 이 도구가 내는 묶음 상태는 436.8 문서가 새로 정한 층(4.1·4.2·6·7.2·7.4·9.3·S-15)의 상태다(`grade_scope`). 원 규칙 등급의 경로 2는 그 규칙들의 정의 문장을 읽고 따로 만들어야 한다.
- 결과를 만들거나 하네스·Chrono를 실행하지 않는다. 읽기만 한다.

## 실행 예

```powershell
$t = '<repo>\06_analysis\02_control\verif_matrix\v5_resume_4368\path2\p2_4368.py'
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <out>\seal.json seal
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <out>\h.json harness --manifest <out>\manifest.json
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <gs_harness_<커밋>>\p2h_harness_gs.json harness --gs --manifest <kind "auto"를 쓴 G-S 목록 파일>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <out>\a.json anchors --h1 <repo>\06_analysis\03_hydraulic\coupled\v5\resume_k1\h1_d1.jsonl
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <out>\c.json chrono --batch <repo>\07_results\S9\batch_V5-RESUME-K1-C5_<stamp> --check-counts --rows-manifest <repo>\06_analysis\02_control\verif_matrix\v5_resume_4368\chrono_rows_manifest.json --git-at-start <판정서 git_at_start>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <out>\gs.json chrono --batch <repo>\07_results\S9\batch_V5-RESUME-K1-GS_<stamp> --gs --rows-manifest <repo>\06_analysis\02_control\verif_matrix\v5_resume_4368\chrono_rows_manifest.json --git-at-start <최종 Y 커밋>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B $t --out <out>\jp.json jp --shadow <repo>\06_analysis\03_hydraulic\coupled\v5\las\shadow_jp_b0.jsonl --batch <repo>\07_results\S9\batch_V5-JP-VB_20261108_115631 --batch <repo>\07_results\S9\batch_V5-JP-V0_20261108_131212
```

- `conda run`은 stdout을 cp949로 다시 인코딩하므로 요약 줄은 ASCII다. 본문은 `--out` JSON(UTF-8, LF)에 쓴다.
- 판정에 쓰는 출력은 경로 1 출력과 대조하기 전에 sha256(`out_sha256`)을 판정서에 적는다(9.2 순서).

## 자체 시험

```powershell
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B -m pytest -q -p no:cacheprovider --basetemp <scratch>\pt <repo>\06_analysis\02_control\verif_matrix\v5_resume_4368\path2\test_p2_4368.py
```

- `test_p2_4368.py`는 129개(harness 격자 태그·--gs 판, rev12 판 126개, rev7 R7-5 반영 판 116개, rev11 판 111개, rev10 판 105개, rev9 판 89개, rev8 판 65개, 처음 판은 45개), 합성 입력만 쓴다(봉인 확인 시험은 저장소의 실제 규칙 파일을 읽는다). 합성 배치는 폴더 옆에 자기 `rows_manifest.json`을 두고, 시험의 `run_main`이 `chrono`에 `--rows-manifest`로 넘긴다. rev3~rev10에서 더한 시험은 각 판 절에 있다. 다루는 것: 문턱 비교와 K-10, $R_c$ 식, `C2Event` 해석, 줄 키, 지면 계열, 7.2 분류 9가지(S-5·S-6·S-3 포함), 결측 = 판정 불가, C-4 끔 팔 'LAS 없음', LAS-b 설정 검사, 하네스 끝에서 끝(통과, S-2, S-5 + S-6, IND 해당 없음 + S-3 토큰, S-15), 1 ms 재계산(이탈 지속 조건, 창 시간), Chrono 행(O-C5 S-9, S-10, 태그 S-2, 금지 인자 S-3 + 스레드 S-4, C-4 끔 팔), O-C5 $k$ 절차(첫 probe, 할선, 두 배 재실행, 할선 정의 불가), J_P 재사용과 거부, K-10 compare, 실제 규칙 sha.

## 독립성 공개 (규칙 9.2, 이 도구를 쓰려고 읽은 것)

- 규칙: 원판, rev1, rev2, `d1_selection_rules.md`·rev1, `u3_u6_rerun_rules.md`·rev1·rev2, `las_p5r4_k1_judgement.md` 8.2절 표·1.1의 기호 정의(40행), 명세 `s6_control_spec.md` 436 설정 표(19458~19479행).
- 원 데이터(키 구조와 식별 필드): G-S 배치 `batch_V5-RESUME-K1-GS_20261113_010654`·`_012403`·`_020211`의 `batch.json`과 행 `result.json`·npz 키 이름(값은 판정에 쓰지 않음), 저장 P5r4 A1 `result.json`의 정의 문자열(`P3-3_leg_force.criterion`, `p3b.departure.rule`, `start_condition.rule`, `basis`), 저장 J_P 배치 `batch.json`과 `controller_events.json` 형식, `shadow_jp_b0.jsonl` 형식, 저장 `d1.jsonl`·`u3_slope_V0.json`·`noise_vb/r79_VB_L1L2L3.json`·`grid_vb/grid_r67_main.json`·`dg3/dg3_v4_on.json`의 컨테이너 구조와 키 이름.
- 코드: `03_src/outrigger_sim/hydraulics/v5_options.py`(태그 상수와 `is_extend_start_tag`, 4.1이 지정), `06_analysis/03_hydraulic/coupled/v5/paper_runs/scripts/openloop_compare.py`(`analyse`, 9.1이 지정), 선례 `verif_matrix/p5k_path2/p5k_chrono_recount.py`의 머리 주석과 상수 이름(다른 판정의 경로 2, 436.8 경로 1 아님).
- 보지 않은 것: `verif_matrix/scripts/resume4368_judge.py`, `04_scripts/04_hydraulic/coupled/u3_judge_k1.py`, `resume_k1_record.py`, `resume_k1_steps.py`, `verif_matrix/v5_resume_4368/gs_check_*.txt`·`chrono_rows_check.json`(경로 1 또는 행 생성기 출력일 수 있어 열지 않음), 행 정의 모듈 `v5_resume_4368_chrono_rows.py`, 러너 코드.
- rev9 판에서 더 읽은 것: `v5_resume_4368_rules_rev9.md`. `chrono_rows_manifest.json`은 rev8 판까지 열지 않았다. rev9 R9-4가 LS 판별의 입력으로 정했으므로(두 경로 공통 입력) 이 판에서 도구 입력으로 쓴다. 작성 중에 사람이 본 것은 키 구조뿐이다: 최상위 키, `batches`의 묶음 이름, 묶음의 키(`rows` 등), 행 키 이름, `v5_setting` 값 집합(`LS1`·`LS4`·`None`·`S6SEED`·`V0`·`V0v`·`VB`). 행별 값은 보지 않았다. 참고 실행(G-S `…_082117`)의 행 결과는 판정에 쓰지 않는다.

## R4 (436.8 R4 하네스 재판정, 경로 2-dyn 몫, 2026-11-16)

- **작성자 공개**: 앞 경로 2 작성자들의 맥락이 없는 새 작성자(dynamics-expert, 새 에이전트 실행)가 썼다. 받은 것은 지시문 `r4_handoff_path2_dyn.md`(sha256 `54b1305e…`, 1,239줄) 하나다. 그 안의 R4 공통 블록 sha256은 `e451f067db9787c9a8a45b7fc2f3e711970a914b29bc089b37bd94414d259800`(표지 사이 줄, LF, 끝 줄바꿈 포함으로 다시 계산해 일치)이고, rules rev25 sha256은 `c0b778fd…`이다. 경로 1의 코드·출력·출력 폴더·보고는 열지 않았다(RD-6). 이 사실은 판정서에 공개한다.
- 브랜치 `z4373-p2harness`(R3f `8a0c843`에서 가름). 고친 파일은 R4 허용 목록 (라)의 `path2/` 몫뿐이다: `p2_4368.py`, `p2_u3.py`, `p2_v5j.py`, `test_p2_4368.py`, `test_p2_u3.py`, `test_p2_v5j.py`, `README.md`, 새 `p2_x16.py`·`test_p2_x16.py`. `p2_d1.py`·`p2_t3k.py`·`path2_chrono/`·`path2_v5c/`는 고치지 않았다.
- `p2_4368.py`의 `chrono`·`oc5k`·`openloop`·`compare` 코드 경로는 바꾸지 않았다. 공용 `check_seals`는 `chrono`에서 `r4=False`로 불려 앞 판과 같은 목록(원판~rev12)을 확인하고, `CHRONO_SEALS`(rev16~rev21)도 그대로다.

### 반영 표

| R4 정의·규칙 | 도구 | 반영 |
|---|---|---|
| RD-1 5 HEAD 확인 | `p2_4368.py harness`·`anchors`·`jp`, `p2_u3.py`, `p2_v5j.py u9`, `p2_x16.py g3`·`c16` | `--expect-head <M4 40자리>`(필수). `git rev-parse HEAD`와 다르거나 40자리가 아니면 **S-12**, 아무것도 판정하지 않음(종료 2). 출력 `head_check`(expect, head, ok, why) |
| RD-2 봉인 26판 | `p2_4368.check_seals`(모든 도구 공통) | 원판~rev12에 rev13~rev25(`R4_SEALS_EXTRA`) 더함. raw sha = 코드 값 = 같은 폴더 `.sha256` 첫 토큰, LF, BOM 없음. 하나라도 어긋나면 S-1(종료 2). 출력 `seals.r4_rev13_25_sha256`, `seals.r4_common_block_sha256`. `chrono`는 제외(RD-3 2) |
| RD-7 멈춤 S-6 목록 | `p2_4368.py harness` | 출력 `stop_S6_list`(이름 "멈춤 S-6", r79 관문 S-6 아님, RD-4). 줄 = 막힌 결정 항목(`would_block` ∧ `r4_due_without_gate`) 하나, 대상 = 묶음 H-1·H-3~H-10 줄·run 가운데 계열이 균일 연약(또는 미분류). 열: `bundle`, `result_file`(저장소 루트 상대, `/`), `position`(`line N` 물리 줄 번호, `records[i]`·`results[i]`·`results[i].runs[j]`), `k`, `key`, `setting`(RD-7 3 파일 꼴 표), `family`(`균일 연약`), `t_loc_s`, `n_P`, `n_S`, `dP`. 정렬 = 묶음 → 파일 → 위치 수 → k. family run(`h9_family_F*` 또는 목록 `family_run: true`)은 목록·S-6 멈춤·RD-9 수에서 뺌(기록만) |
| RD-7 G-5·G-6 목록 | `p2_u3.py` | `G-5_list`(VB 고유 실패 u3 기록), `G-6_list`(`u3_g8_VB.json`에서 `v5.rod_pressure_fallback_events` ≥ 1인 기록). 열: `bundle`(H-3), `result_file`, `position`, `key`(항목 `key`, 없으면 문자열 `id`) |
| RD-7 G-3 거짓 목록 | `p2_x16.py g3` | `G-3_false_list` 열: `script`, `key`, `field`, `none_hash`, `compare_hash`, `none_lines`, `compare_lines`. 표지 `G-3(H-11) 거짓`(멈춤, 종료 2), `consequence` = H-3·H-4 판정 안 함 |
| RD-8 J-P3 입력 형식 | `p2_4368.breach_reads_format`·`breach_reads_input`(정의 한 곳), `p2_v5j.jp3` | `breach_reads`는 0 이상 JSON 정수 4개 목록(FL, FR, RL, RR, bool 아님). 아니면 그 줄·run의 J-P3 = **판정 불가**(입력 형식 결함), 합 0 통과 없음. 키 없음·null은 앞 판대로 rev9 3.2 표(#2 설정 결함). 최상위 `extend_bound_check.breach_reads`가 입력 필드와 다르면 판정 불가(RD-7 3). `path2_v5c`가 `jp3`를 불러 쓰므로 그 폴더 판정에도 들어감 |
| RD-8 H-1·H-3·H-4 | `p2_4368.py harness` | 묶음별 `r4.rd8`: `breach_reads_bad_format`(기록에 있는 줄 가운데 형식 틀림), `jp3_pass_without_breach_reads`(③ 켬 줄 가운데 기록 J-P3 `d1.j_p3`/`v5.j_p3` = `pass`인데 `breach_reads` 없음), `breach_reads_mismatch`, `lines_present`, 줄 목록. 앞 두 수 중 하나라도 ≥ 1이면 묶음 `gates`에 `J-P3 입력 형식(RD-8)`. 해당 줄은 판정 불가로 적음 |
| RD-9 ③ 켬 줄 수 | `p2_4368.py harness` | 묶음별 `r4.rd9_p3_on` = `is_extend_start_tag(태그)` 참인 줄·run 수(family run 제외, 원판 4.1). H-1·H-3·H-4·H-6·H-8·H-9·H-10에서 0이면 **S-8** |
| RD-10 J11 | `p2_v5j.j11_item`·`apply_j11`(`judge_pair`가 씀) | n_late = `lock_window_alignment.n_late_fallback_by_leg`의 실제 대체 다리(`fallback_legs`의 키; R2 기록은 다리를 키로 한 dict) 값. 멈춤 설정 VB·LS1~LS4(item8·overlap의 VB 줄은 설정 VB): 블록 없음·객체 아님 = 판정 불가, 대체 다리 값 없음·None·정수 아님 = 판정 불가, > 0 = 멈춤(VB `H-7`, LS `L-e`), 줄마다 `list`(다리, 값, 표지). 기록 설정(V0~V8·L1·L2·pressure_only): 블록 없음 = `input_missing`(입력 없음), 값은 `record`. `fallback_legs`가 없고 `WARN_ROD_PRESSURE_FALLBACK:<다리>` 사건이 있으면 판정 불가(R3-C7). J11 목록(RD-7)은 `path2_v5c` 작성자가 이 `list`로 낸다 |
| RD-11 J_P 판독 | `p2_4368.py jp` | 행 = 두 `batch.json`의 `cases`(인자 순서 VB → V0), 12 고정, 아니면 **S-15**(판독 없음). `result.json` = `s8c_check.result_json` → `s6c_check.result_json` → `result_json`(파일이 아니고 `07_results/`가 있으면 `<repo>/07_results/<뒷부분>`) → `<배치>/<case>/result.json`. run id = `<행 폴더 부모>/<행 폴더>`. 사건 = 모든 원소가 문자열이고 `C2Event(t_s=<수>, name=<문자열>)` 꼴, 아니면 **사건 기록 판독 불가**. 기본 이름(첫 `:` 앞) 비교로 R4c30·토양 모드 시작 수. 그림자 = 최상위 `job.chrono_run`(`\`→`/`)이 같은 줄 수 n, n ≠ 1이면 **그림자 판독 불가**(사유 "그림자 줄 수 n"). 멈춤 표지가 있으면 `reuse`를 내지 않음. 행 항목 = RD-11 8 |
| RD-13 항목 목록 | `p2_x16.py items` | 아래 절 |
| rev16 R16-10 2 (a) | `p2_u3.settle_v2_recount` | `residual_deg`·`attitude_error_deg` 축별 [roll, pitch], `attitude_tol_deg` 축별 max(0.005°, 잔차 + 0.002°), 축별 \|오차\| ≤ 허용. 기록 `gap_ok`·`attitude_ok`가 bool이면 모든 패드·축의 참과, 목록이면 원소별로 대조. 앞 판은 bool 기록을 목록과 비교해 모두 판정 불가가 났다 |
| (b) r72 계열 | `p2_u3.grade_r72` | g6(u3 래퍼 `v5.r72.*`)·연구 C(r72 스크린 최상위)를 `verdict`·`pass` 없이 등급: G6-3~G6-6 거짓 = 실패. G6-7 거짓 → R6-C3 세 분기(`preloc_flag_ok` 참 = FLAG `P3-8_demoted`, 거짓 ∧ G6-3 참 ∧ `final_phase` ∉ {fault, fault_reground} = FLAG `P3-8_preloc_loss`, 없음 = 판정 불가, 그 밖 실패). G6-2 거짓 → 419.8 다섯 조건(`late_loc_reapproach.conditions`) 모두 참 = FLAG `G6-2_late_loc_reapproach`. G6-1 → 재접촉 사건 재분류(U-S9-G6d: LOC 전에 끝남 ∧ ≤ 0.5 s ∧ ≤ 0.15 W = transient FLAG; 423.3: LOC 뒤 0 < Δt ≤ 1.0 s ∧ ≤ 0.1 s ∧ ≤ 1.2 × 문턱 = chatter FLAG; READY 뒤·그 밖 = strict 실패). 게이트 참인데 strict가 재계산되면 판정 불가. **424.11.2 강등은 넘겨받은 글에서 G6 규칙을 찾지 못해 적용하지 않음(확인 필요)** |
| (c) u6 계열 | `p2_4368.family_u6` | 안쪽 키(한 글자 묶음 접두 `S|`·`G|`와 제어기 접미 제외)의 지면 토큰: `@` = 패치, `rigid` = 강체, 토양 이름 = 균일, 없음 = 미분류(균일로 다룸). b5 main 꼴 `A1-J1`은 마지막 `-` 뒤를 지면 토큰으로 읽음(경로 2 읽기, 공개) |
| (d) 키 원본 대조 | `p2_4368.py harness` 목록 `key_source`(+ `key_source_override`) | 미작동 줄의 최상위 `commands_sha256`과 키 원본 같은 키 줄의 `base.commands_sha256`을 비교해 `r4.key_source`(compared·same·differ·no_stored_hash·no_key_source_line·several, differ 줄 목록)로 기록. S-5 아님. 키 비교는 앞의 `cand=<x>#`를 뗀 키. H-8 VB 잡음은 `key_source_override` = `v5/dg3/dg3_v4_on.json`(그 파일에 있는 키는 override가 먼저) |
| (e) J11 | 위 RD-10 | |
| (f) 봉인 목록 | 위 RD-2 | rev13~rev25 |
| (g) C-9~C-11 | `p2_x16.py c16` | 아래 절 |
| (h) H-11 G-3 | `p2_x16.py g3` | 아래 절 |
| 그 밖 | `p2_4368.py harness` | u3 스크린 꼴 파일(연구 C·D, `results[]`)도 읽음(앞 판은 `records[]`만 읽었다) |

### `p2_x16.py`

- `g3 --h11-dir <OUT>\H-11 [--las-k1-dir <v5_rerun/las_k1>] --expect-head <M4>`: rev16 R16-8 8쌍(`G3_PAIRS`). 옵션 없음 출력과 비교 대상(H-3 V0 출력, b5는 H-11의 `u6_b5_A1_V0.json` 짝)에서 키마다 정확히 1줄, 같은 필드 해시 같음. H-11 실행 6개(`u3_{p3b,g8,C,D}_none`, `u6_b5_A1_none`, `u6_b5_A1_V0`)의 `<stem>.identity.json` 모든 start·end 기록이 `git.head` = R2(`b9f5707d…`)이고 clean이어야 함, 아니면 S-12.
- `c16 --out-root <OUT> --identity-dir <정체성 파일 폴더> --expect-head <M4>`: rev16 R16-11 행 8개(`C16_ROWS`). 행 폴더 파일(R16-11b 2) sha, result.json 정체성(`code_state.git_at_start.head` = R2, `num_threads_chrono` 4, `placement.omp_wait_policy` PASSIVE, `hull_hook` fast·검증·DLL `cec997d7…`; 어긋나면 S-12·S-4), 시작·끝 정체성 파일. 기록 항목: C-9 두 팔 `decisions`(dP 포함)·토양 모드 시작·LOC 시각·`controller_commands.npz` sha 같음·최대 행정(`step_series` `s_motor_m` 최대 × 1000)·끝 rut 틈·P3-1~P3-9(`p3b.checks`)·첫 READY·rc·마지막 표본 시각, P-18 전제(두 팔 rc 0, 마지막 표본 ≥ `--duration` − 0.1 s, 첫 READY 있음, 스레드 4, `placement.requested` = pcore); C-10 다리별 F^a_min·F^t_min·시각·F<F_min·F<F_min+2 kN 시간(`series_force_recount`, 1 ms 참 F_cyl, 원판 7.4 정의)·P3-3·끝 단계·최대 행정·패치 다리 끝 침하; C-11 첫 LOC·LOC 주기((t_LOC − 0.1 s, t_LOC], 419.8.1 조건 3) 1 ms 크롤러 법선 최대와 /W·0.01 W 위아래·LOC 취소 수. 빠지면 `기록 불완전`(등급 없음).
- `items`: RD-13 항목 목록(아래).

### RD-13 항목 목록 (p2_x16.py `RD13_ITEMS`)

- 열: 항목(경로 2 이름), 근거 조항, 구분(`등급 항목`/`기록`/`관문`). 넘겨받지 않은 앞 판 정의의 근거 조항은 도구 주석·이 README 인용에서 옮겼다(결정 117의 2). 목록 sha256 = `json.dumps(목록, ensure_ascii=False, sort_keys=True, separators=(",", ":"))` UTF-8의 sha256.
- H-6~H-10은 이 작성자 몫(436.8 층, 키 원본 기록)만 적었다. v5 기준 등급 항목은 `path2_v5c` 작성자가 낸다.

| 묶음 | 목록 sha256 |
|---|---|
| H-1 | `da90f03e80e93e1ebadeeb4c8b9fe0a97d0a4e0ce4b1b5b82f106e7b86f93067` |
| H-2 | `7c6c9e74eb0004bfe712888fcb59639e987910601a1aac280981bdfc0a508678` |
| H-3 | `8df43593d61e22641fe40cf683e2e933116537ac300e3407ef4497a3e28d2823` |
| H-4 | `2d04e92b4b3d3383d4d50302f3f9969964e414b6642b773cf6cb15d4cf7b1207` |
| H-5 | `be207770492289685b884132a7c2c8d5d56dc7c1c1ee210d76e4e0e72a9a6e19` |
| H-6·H-7·H-8·H-9 | `462768fe5a138aa31601c4bd8be68c9927fb64538527cb79ecfbdf892aaf3a42` |
| H-10 | `4096bf19901393bcda60eab1fc33c9771e37d4bccd708d353e41c49120494605` |
| H-11 | `92537e366cb26cefe5aa06dcd6b6cf6f960ec03bc9810f65fe211a614c4dd576` |
| C-9 | `883736082ff1f7b33fe4a14e7c2fbf2f38e3efce4abda0384af8dc1c9a3384a6` |
| C-10 | `8fe42d8e8ba0db5329c4006cfb037c409750a688d0c3867b6cadcc069b3ec314` |
| C-11 | `f066fc6f3f77b4e0324e8ae4f389bf801792b29a00aebee614ac184a8777b951` |
| J_P 판독 | `f580f1cb2787065129d27df5419ba549192e09bb87d3b2a6b998ed3eed6140ba` |

### RD-5 키 대응표 초안 (K-10 대조에서 빼는 키, 결과를 보기 전에 정함)

| 범주 | 키(출력 JSON 경로) | 만드는 곳 |
|---|---|---|
| 실행 정체성(체크아웃 커밋) | `head_check.head`, `head_check.expect` | `p2_4368.head_check` |
| 실행 정체성(실행 시각) | `created` | 각 도구 `main` |
| 실행 정체성(출력 위치) | `argv`의 `--out` 값 원소, 요약 줄 `out`·`out_sha256` | 각 도구 `main` |
| 봉인 블록 | `seals`(전체), `u3_rules`, `u9_rules`, `r4_rev13_25_sha256`, `seals_eol_only` | `check_seals`, 각 `main` |
| 도구 판·규칙 설명 문자열 | `tool`, `version`, `cmd`, `grade_scope`, `stop_S6_list.name`·`columns`, `G-5_list.name`, `G-6_list.name`, `r72_family_grade.rule`, `sha_rule`, `note`, `kinds`, `columns` | 각 도구 |
| 도구 sha·공개 블록 | `tool_sha256`, `core_sha256`, `v5_options`(경로·sha) | 각 `main`, `load_is_extend_start` |
| 입력 파일 경로·sha256 블록 | `bundles.*.files[].path`·`sha256`·`stored`·`key_sources`, `H-5.inputs`, `shadow_sha256`, `batches[].batch_json_sha256`, `h1`·`h1_sha256`·`appendix_b`, `identity.*.file`·`sha256`, `rows.*.folder`·`files`, `out_root`, `identity_dir`, `pairs[].none_file`·`compare_file`, `result_json_source` | `cmd_harness`, `cmd_jp`, `cmd_anchors`, `cmd_g3`, `cmd_c16`, `recount_u3` |
| 자유 문장 사유 키 | `why`, `what`, `detail`, `note`, `stops[].why`, `undecidable[].why`, `fails[].why`, `records[].what`, `events_unreadable_reason`, `shadow_unreadable_reason`, `decision`, `consequence`, `G6_why`, `424.11.2`, `incomplete[].why`, `C-9_P-18.why` | `Findings`, 각 판독 함수 |

- 위치(`position`)와 결과 파일(`result_file`)은 RD-7 3의 줄 식별이므로 빼지 않는다. `result_file`은 저장소 루트 상대 경로라 checkout 위치와 무관하다.

### 실행 예 (R4, 판정은 M4 checkout에서 메인 세션이 돌린다)

```powershell
$t = '<M4 checkout>\06_analysis\02_control\verif_matrix\v5_resume_4368\path2'
$o = '<M4 checkout>\06_analysis\02_control\verif_matrix\v5_resume_4368\judge_<M4 짧은 해시>\harness_path2'
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B "$t\p2_4368.py" --out "$o\harness.json" harness --manifest "$o\manifest.json" --expect-head <M4>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B "$t\p2_4368.py" --out "$o\jp.json" jp --shadow <repo>\06_analysis\03_hydraulic\coupled\v5\las\shadow_jp_b0.jsonl --batch <repo>\07_results\S9\batch_V5-JP-VB_20261108_115631 --batch <repo>\07_results\S9\batch_V5-JP-V0_20261108_131212 --expect-head <M4>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B "$t\p2_u3.py" --out "$o\u3.json" --u3 V0=<…_V0.json> --u3 VB=<…_VB.json> … --u6 ALL=<…> --h1 <resume_k1\h1_d1.jsonl> --expect-head <M4>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B "$t\p2_x16.py" --out "$o\g3.json" g3 --h11-dir <OUT>\H-11 --expect-head <M4>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B "$t\p2_x16.py" --out "$o\c16.json" c16 --out-root <OUT> --identity-dir <정체성 파일 폴더> --expect-head <M4>
& C:\ProgramData\miniforge3\Scripts\conda.exe run -n dynamics-dev python -I -B "$t\p2_x16.py" --out "$o\rd13_items.json" items
```

- 목록 파일 항목 더함: `key_source`, `key_source_override`(+ `_format`), `family_run`.

### 확인 필요 (R4, 이 작성자)

1. `p2_4368.py`에는 Chrono 판정 도구로 쓰인 `chrono` 하위 명령이 있다(R3b~R3c 커밋이 이 파일을 Chrono 쪽으로 고쳤다). RD-1 2의 "Chrono 판정 도구(두 경로) R3f..R4 diff 0"에 이 파일이 드는지 넘겨받은 글로는 정할 수 없다. 허용 목록 (라)에 이 파일이 있어 고쳤고, `chrono` 코드 경로는 바꾸지 않았다.
2. 424.11.2 강등(u3 원판 4절, rev16:194 (b))의 G6 규칙을 넘겨받은 글과 명세 424.11.2에서 찾지 못했다. 적용하지 않고 출력에 적었다.
3. C-9~C-11 정체성 파일(`<OUT>\_identity\*_pre.json`·`*_post.json`)은 열어도 되는 목록 밖이라 열지 않았다. 키 이름이 넘겨받은 글에 없어 후보 경로(`git.head`/`head`, `git.status_porcelain`, `env`, `forbidden`, `dll_sha256`, `git.reflog`, `rc`)로 읽고, 못 찾으면 `기록 불완전`이다. rc 위치도 같다. 열람 허락이나 키 이름이 필요하다.
4. C-10 기록 항목 G6-1~G6-7은 result.json에 블록이 없고 Chrono G6 정의도 넘겨받지 않아 `null`로 둔다(기록 불완전으로 세지 않음).
5. C-11 LOC 주기 창은 `p3b` 시각과 `step_series.npz` `t_s`가 같은 시간 기준이라고 가정한다(실데이터로 확인하지 않음).
6. `<OUT>\H-11\g3_pairs_check.json`은 다른 경로나 점검 도구의 G-3 판정일 수 있어 열지 않았다.

### 도구 sha256 (R4 판, LF 바이트, 이력 값; 현재 값은 마지막 "R4 B-1" 절)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `8be1f18425ca32a4477e6842fa3316e98ab3478c3f43381707946e967fef5904` | 바뀜 |
| `p2_u3.py` | `e94770a4cf0cf64c77dc96b69c7bca06c4c940884538119acce661fe2728bfac` | 바뀜 |
| `p2_v5j.py` | `e10706a852bb5ab5d93428ce94e22876bd2844f2381ecc512b7bbc13d6281ade` | 바뀜 |
| `p2_x16.py` | `5ff297d65cea1e1acc1b16ce80ab03e984b12101e8f98d166735189c3a00d795` | 새 파일 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `44141c9f74a6e8099218722fd731888e9c765832614e788114ef6089da8b9a79` | 그대로 |
| `test_p2_4368.py` | `1d2976697116b84373368689da44495cbc1e9711a98cd3c0bd6788b8a81a5cce` | 바뀜(161개) |
| `test_p2_u3.py` | `be42ec6ba8912623e1aa25190b0c817559193c075217cb5ef6db18727ab24ac5` | 바뀜(16개) |
| `test_p2_v5j.py` | `94bc5b7235d2d2e8ff9bfeef777b2a1cc6380f97acdbc940b31f57bdb0840e58` | 바뀜(24개) |
| `test_p2_x16.py` | `1687f57d2ad7ce532527ea1ec1cf533c0600d29046112c09cc6c5170f8045e74` | 새 파일(10개) |
| `test_p2_d1.py` | `d1b61db2979ea1658eda4f515936e407a2d52666efeff9575c583dcecd0778ce` | 그대로(17개) |
| `test_p2_t3k.py` | `e6b5e11a15b2530e56481897f29360761df8a2dd4c49336c284334e94962899c` | 그대로(38개) |

- 자체 시험은 여섯 파일 266개(앞 판 다섯 파일 226개), 합성 입력만 쓴다(봉인 확인 시험은 저장소의 실제 규칙 파일을 읽는다). 더한 것 40개: `test_p2_4368.py` 22개(26판 봉인과 rev13·19·25 어긋남, HEAD 확인, RD-8 형식·H-1 수·표지, RD-9 S-8, 멈춤 S-6 목록 열·물리 줄 번호, family run 제외·r79 키·설정, u6 계열, 키 원본 기록, u3 스크린 `results[]`, RD-11 재사용·접미·12행 S-15·사건 꼴 3가지·dict 원소·파일 없음·그림자 줄 수·옮겨 찾기), `test_p2_u3.py` 5개(축별 정착, r72 분기, 재접촉 분류, G-5·G-6 목록, CLI HEAD), `test_p2_v5j.py` 3개(RD-8 형식, J-P3 판정 불가, RD-10 J11), `test_p2_x16.py` 10개. 기존 시험의 `run_main`은 R4 하위 명령에 `--expect-head`를 붙이고 `git_head`를 시험용 값으로 바꾼다. `test_jp`는 RD-11 9대로 "재사용 거짓 = 묻기"로 고쳤고, `test_p2_v5j.py`의 합성 줄 `lock_window_alignment`는 R2 기록 꼴(`fallback_legs` dict, `n_late_fallback_by_leg`)로 바꿨다.
- (커밋 `361e559` 시점) `path2_v5c`(33개)는 고정 sha 시험 1개만 실패했다(32/33). `../path2_v5c/p2v5c_common.py`의 `P2_CORE_SHA`·`P2_V5J_SHA`를 다시 고정하는 일은 `path2_v5c/` 작성자 몫이었다(지시문 순서). 재고정 완료(`41f99a4`, 이어 `e268b26`).

### 읽은 것 (R4 작성자, 판정서 9.2 목록용)

- 지시문 `r4_handoff_path2_dyn.md` 1~1,239줄 전부(머리, R4 공통 블록, 2-dyn 몫, 뽑은 글머리 C-00~C-24, P2-01~P2-50).
- 원 규칙(부록 A): `u3_u6_rerun_rules.md` 1~125줄, `_rev1.md` 1~33줄, `_rev2.md` 1~78줄. 규칙 원판~rev25는 바이트(sha256·LF·BOM)만.
- 명세 `00_docs/04_control/s6_control_spec.md`: 14278~14290(377), 14444~14449(393 U-S9-G6d), 14529~14553(398.3), 15138~15160(423.3·423.4), 16940~16975(419.8·419.8.1), 17274~17281(426.5), 그리고 `424.11.2`·`G6-7`·`P3-8`·`강등` 검색 줄(15900~16300 범위의 검색 결과 줄).
- 원 판정기 `04_scripts/03_control/s8/r72_judge.py` 1~149줄.
- 코드: 이 폴더 `p2_4368.py`(1~90, 136~1073, 1590~1651, 2290~2359, 2440~2586과 고친 곳), `p2_v5j.py`·`p2_u3.py` 전부, `test_p2_4368.py`(1~45, 190~284, 570~639, 끝 12줄, 함수 이름 목록), `test_p2_u3.py`·`test_p2_v5j.py` 전부, 이 README 전부. `../path2_v5c/*.py`는 `p2_v5j`·`p2_4368` 함수 사용 줄과 `judge_pair`·`jp3`·`J11`·`n_late`·`breach_reads`·`check_seals` 검색 줄만.
- 원 데이터(키 구조·형만, 값은 출력하지 않음; 판정에 쓰지 않음): `v5_rerun/las_k1/` 폴더 목록과 `u3_g6_VB.json`(키 구조), `u3_g6_{VB,V0}.json`·`u3_C_{VB,V0}.json`의 재접촉 사건 원소 키(비어 있지 않은 기록 수 VB 5·V0 8·C 0이 함께 출력됨), `u3_C_VB.json`(첫 2항목 키 구조), `u3_D_VB.json`·`u6_b5_main_VB.json`·`u6_b5_wide_VB.json`·`u3_slope_VB.json`(첫 항목 키와 식별자 `id`·`case`·`controller`·`v5_setting`), `u3_slope_VB.json` `settle_v2` 키·형 합집합; `resume_k1/` 폴더 목록과 `h1_d1.jsonl` 첫 3줄 키 구조(같이 출력된 값: `job.setting` = VB, `d1.j_p3` = `no_rod_reading`), `h10_reuse_rerun.jsonl`·`h6_dg3_v4on.json`·`h9_grid/grid_r67_main.json`의 `lock_window_alignment` 키·형 합집합(같이 출력된 것: `fallback_legs` 다리 조합별 항목 수, `late` 목록 길이별 수), `h10_reuse_rerun.jsonl` `hydraulics_record.extend_bound_check` 키·형 합집합; J_P 배치 `batch_V5-JP-VB_20261108_115631` 폴더 목록과 `batch.json` 키 구조, `shadow_jp_b0.jsonl` 첫 2줄 키 구조; `<OUT>` 폴더 목록, `<OUT>\_identity`·`<OUT>\_tools` 파일 이름 목록(내용은 열지 않음), `<OUT>\H-11` 파일의 키 구조(`u3_C_none.identity.json`, `u3_C_none.env_guard.json`, `h11_key_selection.json`, `u3_{D,p3b,C,g8}_none.json`·`u6_b5_A1_{none,V0}.json` 첫 항목 키와 식별자), `<OUT>\C-9\R4368X_G1_B_top_Fs4_V0_gateon` 파일 목록, `result.json` 키 구조, npz 키·모양, `record/meta.json` 최상위 키.
- 보지 않은 것: 경로 1 도구(`las_judge`, `run_v5.py`, `d1_select.py`, `u3_judge*`, 각 경로 1 판정 도구)와 출력, `v5_resume_4368/` 아래 이 폴더 둘 밖의 폴더(첫 하네스 두 경로 판정 출력 포함), `run_b9f5707/run_harness.ps1`, `<OUT>\H-11\g3_pairs_check.json`, `<OUT>\_identity\*`·`<OUT>\_tools\*` 내용, `s9_slope_fix_candidates.py`·`r72_g6_screen.py`, scratchpad의 `r4-p1`·`r4-handoff`·`r4-source`·`main`과 `r4-p2`의 다른 파일. 하네스 결과 값으로 도구를 맞추지 않았고 실데이터 재판정을 돌리지 않았다.
- 위 "도구 sha256 (R4 판)" 표와 "확인 필요 (R4)"는 첫 R4 커밋(`361e559`) 때의 기록이다. 처리는 아래 "R4 보충 1판"·"R4 보충 2판" 절, 현재 도구 sha는 마지막 "R4 B-1" 절이 맞다.

## R4 보충 1판 (사용자 결정 124, 2026-11-16)

- 받은 것: `r4_supplement_1_path2.md`(sha256 `f3651bf5…`). 보충 1(경로 2 전용) sha256 `8736f68dbe21bde1d9ed7cf061e7def3e0c75218d2e325c1cd00c033c920c430`, 보충 2(공통) sha256 `a9a15a139843e796c73fd9046cd8cd92ed0dcaeaa14bd41c7cd591aaef9c6452`(표지 줄 사이, LF, 끝 줄바꿈 포함으로 다시 계산해 일치). 같은 폴더의 `r4_handoff_path2_terra.md`는 열지 않았다.

| 보충 | 도구 | 반영 |
|---|---|---|
| 1-1 Chrono 판정 도구 범위 | – | `p2_4368.py`는 Chrono 판정 도구가 아니고 (라)에 든다. 바꾼 것 없음(확인 필요 1 닫음) |
| 1-2 정체성 파일 | `p2_x16.py c16` | `<OUT>\_identity\<짧은 이름>_pre.json`·`_post.json`(`dry_` 파일은 읽지 않음)을 실제 키로 읽는다: `case`(= 행 이름, 다르면 기록 불완전), `head`(= R2, 아니면 S-12), `tracked_status`(빈 목록 = `git status --porcelain --untracked-files=no` 빈 출력, 아니면 S-12), `forbidden_env`(다섯 이름 모두 null, 아니면 S-4), 시작 `env.OMP_WAIT_POLICY` = PASSIVE·`dll_sha256` = `cec997d7…`(아니면 S-4), 끝 `reflog_new_since_pre` 빈 목록(아니면 S-12), 시작·끝 head 같음. 키가 없으면 기록 불완전. `--identity-dir` 기본값 `<OUT>\_identity`(확인 필요 3 닫음) |
| 2-1 H-8 J-P3·J11 범위 | `p2_v5j.j11_item`·`jp3` | r79 항목은 자기 `v5_setting`(VB = 멈춤 설정, V0 = 기록)과 `controller_tag`로 판정된다. 목록과 dg3 대체 135키 제외는 `path2_v5c` 작성자 몫 |
| 2-2 H-9 격자 run J11 | 같음 | 격자 run에는 설정·태그가 없으므로 부르는 쪽이 job 기록 값을 넘긴다: `j11_item(run, setting=<results[i].v5_setting>)`, `jp3(run, is_p3, rod, tag=<results[i].controller_tag>)`(`tag` 키워드 인자 추가, 기본값은 앞 판과 같음). 블록 결측 = 판정 불가(RD-10)는 run 단위 |
| 2-3 "424.11.2 강등" | `p2_u3.late_loc_revoked`·`grade_r72` | G6-2 거짓이면 R6-C3 뒤에 419.8 FLAG와 함께 424.8.1 FLAG `G6-2_late_loc_revoked`(조건 1~6)를 본다. 입력: t_LOC^fin = `late_loc_reapproach.t_loc_s`, t_off = `t_off_s`, T_lim = `limit_s`, 취소 사건 = `metrics.fix_events`(또는 `fix_events`)의 `[t, "FIX_LOC_REVOKE…"]` 가운데 [t_off, t_LOC^fin] 안. 1 취소 ≥ 1, 2 t_LOC^fin − max(t_off, 마지막 취소, 기록된 재접근 끝) ≤ T_lim, 3 `crawler_normal_loc_period_max_N` < `crawler_threshold_N`, 4·5 기록된 419.8 조건 4·5(같은 정의), 6 t_LOC^fin − t_off ≤ (1 + n) T_lim. 취소 기록이 없고 `metrics.l1_revokes` = 0이면 조건 1 거짓, 그 밖에 취소 기록이 없으면(연구 C 스크린 꼴 포함) 419.8 FLAG도 아닐 때 판정 불가. 두 FLAG가 함께면 둘 다 적음(확인 필요 2 닫음) |
| 2-4 rc | `p2_x16.done_rc` | `<OUT>\_runners\logs_*\<짧은 이름>_run.done` 첫 줄의 `exit=N`. 파일 0개·2개 이상·`exit=` 없음 = 기록 불완전. `.log`는 읽지 않음. `--runners-dir` 기본값 `<OUT>\_runners` |
| 2-5 C-10 G6 | `p2_x16.g6_from_p3b` | G6-1 = P3-1(`P3-1_crawler_zero_after_ready` ∧ `P3-1_recontact_pass`), G6-2 = `P3-2_within`, G6-3 = `P3-3_within`, G6-4 = `P3-4_within_0p2`, G6-5 = `P3-5_within`, G6-7 = `P3-8_within`, G6-6 = FAULT 없음(`events` `FAULT*` 없음 ∧ `phases`에 fault·fault_reground 없음) ∧ READY 도달, `READY_le_120s` = `p3b.P3-6_ready.t_ready_after_loop_start_s` ≤ 120 s. READY가 없으면 G6-4·G6-5 = `해당 없음(READY 없음)`, G6-6·`READY_le_120s` = `미달`(확인 필요 4 닫음) |
| 2-6 C-11 | `p2_x16.c11_items` | t_LOC = 첫 LOC(`t_loc_first_s`). `t_loc_final_s`가 다르면 같은 세 값을 `final_loc_period`에도 적음. 시간 기준 가정은 지움(확인 필요 5 닫음) |
| 2-7 u6 안쪽 키 | `p2_4368.family_u6`, `family_harness` | 안쪽 키 = 항목의 `src`. `case`(`A1-J1` 등)는 읽지 않는다(앞 R4 판의 마지막 `-` 읽기를 지움) |
| 발견(이 작성자) | `p2_4368.family_from_tokens` | 패치 토큰은 `@`가 다리(FL·FR·RL·RR)를 가리킬 때만이다(`PATCH_TOKEN_RE`). 앞 판은 `@`가 든 토큰을 모두 패치로 읽어, `roll_pos@k0.5`·`nose_down@k0.875`처럼 경사 축척 토큰이 든 균일 연약 경사 키를 패치·처방 계열로 보내고 멈춤 S-6 확인에서 빠뜨렸다. `src`·u3 키 모두에 쓴다(공개) |

- 남은 확인 필요: 6(`<OUT>\H-11\g3_pairs_check.json`은 열지 않음)만 남는다.
- RD-5 키 대응표 초안 덧붙임: 입력 파일 경로 블록에 `rows.*.items.rc_source`, 규칙 설명 문자열에 `rows.*.items.G6_rule`, 자유 문장 사유 키에 `424.8.1_conditions.why`를 더한다.
- 더 읽은 것(보충 1-2·2-4·2-3 허용 범위): `<OUT>\_identity\C9on_pre.json`·`C9on_post.json`의 키 구조와 `case` 값(같이 출력된 것: 끝 파일 `order_gate.decisions` 목록 길이 0), `<OUT>\_runners` 아래 `*_run.done` 파일 이름 목록과 `logs_Y1\C9on_run.done` 첫 줄의 키 이름(`exit`, `wall_s`), 명세 15340~15359(424.8.1)·15425~15432(424.9 결정 1), `u3_g6_VB.json`·`u3_C_VB.json`의 `revok`·`loc`가 든 키 경로와 형(값 없음), u6 b5 네 파일의 `src` 키 경로와 main 파일의 `case` → `src` 식별자 짝, wide 파일의 `src` 꼴별 수.

### 도구 sha256 (R4 보충 1판, LF 바이트, 이력 값)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `92f6e0d49622754dc08baf47cc26e7bc1ac8c3ecad632c49b667a615ba66c9fc` | 바뀜 |
| `p2_u3.py` | `0c065782c01e6903b3b044eb256fb949769551ed3df85c430ce6c1915d4865dc` | 바뀜 |
| `p2_v5j.py` | `4a036b00a8faa7c6ac6034ca238478a8e8bbfc4021b559ac7869649e2953808b` | 바뀜 |
| `p2_x16.py` | `80cf8ee92a8c60543000fe586d7cc91ade41e977ec3ac1e631901669bb2b59bc` | 바뀜 |
| `p2_d1.py`·`p2_t3k.py` | 앞 표와 같음 | 그대로 |
| `test_p2_4368.py` | `800fc0aaa9c94521a96033431d4580cad10e84eb7d2fea897f080cfa4eb385be` | 바뀜(162개) |
| `test_p2_u3.py` | `533501dd889e8f263eee8215910d18f451bc0fca576732c8eb452d527a619c23` | 바뀜(17개) |
| `test_p2_v5j.py` | `40ba20ba439b220608800a804ac76881535ed2e0d70593993a75520bbc735427` | 바뀜(25개) |
| `test_p2_x16.py` | `66f6ff73a935613d9305448324eed1b098c98dc16f0c114e8b40c4b3d1e311a8` | 바뀜(12개) |

- 자체 시험은 여섯 파일 271개다(앞 R4 판 266개). 더하거나 고친 것: `test_p2_4368.py`(u6 `src` 읽기, 경사 축척 토큰), `test_p2_u3.py`(424.8.1 조건 1~6, 연구 C 꼴 판정 불가), `test_p2_v5j.py`(H-8 VB·V0 항목, 격자 run 설정·태그 전달), `test_p2_x16.py`(정체성 실제 키, `.done` rc 세 경우, READY 없음·FAULT G6, 최종 LOC).
- (커밋 `da1e00e` 시점) `path2_v5c`: 고정 sha 시험 1개만 실패(32/33)했고, 다시 고정하는 일은 그 폴더 작성자 몫이었다. 재고정 완료(`41f99a4`).

### RD-13 목록 sha256 (보충 1판에서 바뀐 것)

| 묶음 | 목록 sha256 |
|---|---|
| H-3 | `2c10e5aed57f8556d88d7751c7f0855fdb17c8baaaf30ff74d0f58ebf1ba0caf` |
| H-4 | `c12cc3b0c1c7cd7556ad637d0baf45fa7834874688d8f32ffb2a5133364b2c80` |
| C-10 | `a9d2ca7b7f1800c5bdaa2f285e51ab12198a6cb363f76c631afb6f1373b4ed3b` |
| C-11 | `7e973d44b7e83c79c64f7f93e0f7bada2e8559668a5baa5b15fa79c407450b9f` |

- 그 밖 묶음의 목록 sha는 앞 R4 표와 같다.

## R4 보충 2판 (사용자 결정 125·126, 2026-11-16)

- 받은 것: `r4_supplement_2_common.md`(sha256 `62721996…`), 보충 3 구간 sha256 `5360becf26cb287662e0a086aad92c367893c628dabcf4752fb97ee072c68ba8`(표지 줄 사이, LF).

| 보충 | `path2/` | 반영 |
|---|---|---|
| 3-1 H-8 RD-9 수 | `p2_4368.py harness` | 바꿀 것 없음: H-8 결과 파일의 ③ 켬 줄을 dg3 대체 키 줄까지 모두 센다. 목록에서 뺀 줄 수 기록은 `path2_v5c` 몫 |
| 3-2 dg3 제외 범위 | 목록 파일 | 바꿀 것 없음: 키 원본 `key_source_override`(`dg3_v4_on.json`)는 목록 파일에서 `h8_noise_VB.json` 항목에만 준다(seedext 항목에는 주지 않음) |
| 3-3 최소 간격·첫 위반 시각 | – | `path2/`에 J-P3 위반 목록을 만드는 곳이 없다(`path2_v5c` 몫) |
| 3-4 H-10 범위 | `p2_v5j.j11_item` | 바꿀 것 없음: 설정은 `job.setting`이 먼저다 |
| 3-5 `묶음` 열 | `p2_4368.bundle_key`, 멈춤 S-6 목록 정렬, `p2_u3` G-5·G-6 정렬 | `H-n`의 숫자 부분을 수 순서로 정렬(`H-9` < `H-10`). 앞 판은 문자열 순서라 `H-10`이 `H-3` 앞에 왔다. 값 표기는 이미 `H-n` |
| 3-6 격자 run 설정 | `p2_v5j.j11_item(..., setting_required=True)` | 격자 run은 넘겨받은 `results[i].v5_setting`만 쓰고(run 자신의 필드나 파일 `meta`로 대신하지 않음), 없으면 J11 판정 불가. `path2_v5c`가 격자 run에서 이 인자를 쓰면 된다 |
| 3-7 패치 토큰 | `p2_4368.PATCH_TOKEN_RE` | 보충 1판에서 반영함 |

### 도구 sha256 (R4 보충 2판, LF 바이트, 이력 값)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `dd3f266ee34bb2b75f8ac66b6995170ca067a65b3372df03f42f6c6938d7c9cb` | 바뀜 |
| `p2_u3.py` | `7eb119223dfbb5236ee43213843edb1ae4e2ea1e618b5a33b72ae22660ffaf72` | 바뀜 |
| `p2_v5j.py` | `b815771dcaee69f5b474a7a6328f7699631d4c69309a973314a0ba3eaf06ecb8` | 바뀜 |
| `p2_x16.py` | `80cf8ee92a8c60543000fe586d7cc91ade41e977ec3ac1e631901669bb2b59bc` | 그대로 |
| `test_p2_4368.py` | `513cc9cfe799b70d4df6dbbc728de968c80067f48f3b469b1fda88a0018e6f99` | 바뀜(163개) |
| `test_p2_v5j.py` | `017d432730bc6e52d11fc116cd29692f1af3b38b4d098b53f80edb7a061f9092` | 바뀜(26개) |
| 그 밖 시험 | 보충 1판 표와 같음 | 그대로(u3 17, x16 12, d1 17, t3k 38) |

- 자체 시험 여섯 파일 273개 통과. RD-13 목록은 바뀌지 않았다.
- (커밋 `2aa0a40` 시점) `path2_v5c`(`41f99a4`에서 `da1e00e` 값으로 고정됨)는 이 커밋 뒤 고정 sha 두 시험만 실패했다. 재고정 완료(`e268b26`).

## R4 B-1 (실행 전 감사 차단, 사용자 결정 127 (a), 2026-11-16)

| 지적 | 도구 | 반영 |
|---|---|---|
| B-1 섞인 원 결과 파일 | `p2_4368.py harness` | 목록 파일 `kind` = `"by_setting"`이면 원 파일을 나누지 않고 줄마다 kind를 정한다. run_v5 줄(`h1_d1.jsonl`: VB·V0, `h10_reuse_rerun.jsonl`: VB·LS1~LS4·V0·V3 등)은 `job.setting`(VB → VB, LS1~LS4 → LS, 그 밖 설정 → V0 태그), u6 b5 기록(`u6_b5_main_VB.json`·`u6_b5_wide_VB.json`)은 `controller`(C2 → VB(③ 켬), ABL, IND). kind를 정하는 필드가 없거나 모르는 값이면 그 줄은 S-11. 태그는 정한 kind의 기대 태그와 대조한다(4.1, S-2). 목록의 결과 파일·위치·키·설정은 원 파일 기준 그대로다(RD-7 3) |
| B-1 종류별 줄 수 | 같음 | 묶음 안 모든 파일에서 종류별로 센다: H-1 V0 434·VB 434, H-4 IND 242(main 16 + wide 226)·IND_LAS 242(`_IND_LAS` 파일 둘, kind `IND_LAS`). 다르면 S-15. 앞 판의 파일별 242 검사(`HARNESS_FILE_COUNTS`)는 지웠다. 출력 `bundles.<묶음>.kind_lines`, `files[].kind_lines` |
| 빠진 묶음 | 같음 | G-S가 아닐 때 목록에 원판 5.1 묶음(H-1, H-3~H-10) 가운데 하나라도 있으면 나머지도 모두 있어야 한다. 빠진 묶음은 `missing_from_manifest` = true, **S-15**(그 묶음에 S-8은 따로 내지 않음). 원판 5.1 묶음이 하나도 없는 목록(시험용)은 검사하지 않는다 |
| A-2 `p2_d1.py` HEAD | `p2_x16.py d1` | `p2_d1.py`는 R4 허용 목록 (라)(rev16:325)에 없어 고치지 않았다(고치면 R4 조건 S-11). 대신 `p2_x16.py d1 --expect-head <M4> -- <p2_d1 인자>`가 HEAD를 확인하고(어긋나면 S-12, 종료 2, p2_d1을 돌리지 않음) 같은 프로세스에서 `p2_d1.main`을 그대로 부른다. 첫 줄에 `head_check`, 마지막 줄은 p2_d1의 요약, 종료 코드는 p2_d1의 것이다 |
| 문서 | README | "현재 값" 이력 표 라벨을 "이력 값"으로, 보충 1판 가리킴을 보충 2판·이 절로, 재고정 문장에 시점과 "재고정 완료"를 붙였다 |

### 목록 파일(manifest) 형식 (R4)

```json
{"files": [
  {"bundle": "H-1", "path": "06_analysis/03_hydraulic/coupled/v5/resume_k1/h1_d1.jsonl", "format": "run_v5_jsonl", "kind": "by_setting"},
  {"bundle": "H-4", "path": "06_analysis/02_control/v5_rerun/las_k1/u6_b5_main_VB.json", "format": "u3_json", "kind": "by_setting"},
  {"bundle": "H-4", "path": "06_analysis/02_control/v5_rerun/las_k1/u6_b5_main_VB_IND_LAS.json", "format": "u3_json", "kind": "IND_LAS"},
  {"bundle": "H-8", "path": "06_analysis/03_hydraulic/coupled/v5/resume_k1/h8_noise_VB.json", "format": "r79_json", "kind": "VB",
   "key_source": "06_analysis/03_hydraulic/coupled/v5/noise_vb/r79_VB_L1L2L3.json", "key_source_override": "06_analysis/03_hydraulic/coupled/v5/dg3/dg3_v4_on.json"}
]}
```

- 필드: `bundle`(`H-n`), `path`(저장소 상대 또는 절대), `format`(`run_v5_jsonl` / `u3_json` / `r79_json` / `grid_json`), `kind`(고정 kind `V0`·`V0v`·`S6SEED`·`V3`·`VB`·`LS`·`H6`·`H7`·`ABL`·`IND`·`IND_LAS`, 또는 줄 단위 `by_setting`; `auto`는 G-S 전용), 선택 `expect_lines`, `key_source`·`key_source_override`(+ `_format`), `family_run`, `stored`(H-1 밖에서는 쓰지 않음).
- 섞인 파일 세 가지(`h1_d1.jsonl`, `h10_reuse_rerun.jsonl`, u6 b5 main·wide)는 `by_setting`으로 한 번씩만 넣는다. 나누거나 합친 입력 파일은 쓰지 않는다.

### 그 밖 옵션 (한 줄씩)

- `p2_4368.py anchors --v5-root <폴더>`: 부록 B 앵커 파일을 읽을 v5 폴더(기본 `<repo>/06_analysis/03_hydraulic/coupled/v5`).
- `p2_4368.py openloop --script <파일>`: `analyse` 정의를 꺼낼 `openloop_compare.py` 경로(기본은 저장소의 그 파일; R4 뒤에는 돌리지 않는 Chrono 쪽 하위 명령).

### 도구 sha256 (R4 B-1 판, LF 바이트, 이력 값; 현재 값은 마지막 "R4 보충 3판" 절)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `9162f36adee9267a61f1a3b937ea3e36862c9e780a1e07ef9e8f7e68e5764513` | 바뀜 |
| `p2_u3.py` | `7eb119223dfbb5236ee43213843edb1ae4e2ea1e618b5a33b72ae22660ffaf72` | 그대로 |
| `p2_v5j.py` | `b815771dcaee69f5b474a7a6328f7699631d4c69309a973314a0ba3eaf06ecb8` | 그대로 |
| `p2_x16.py` | `e2d4488986783aad5ac355c7765c366d5c4ec7b13ba186ad27cd20405ada18db` | 바뀜 |
| `p2_d1.py` | `6d18f6dbfa891ea8faf2eec45cb26c023a045aa0170b7cfac4b1c0aa28cde24d` | 그대로 |
| `p2_t3k.py` | `44141c9f74a6e8099218722fd731888e9c765832614e788114ef6089da8b9a79` | 그대로 |
| `test_p2_4368.py` | `ceca2e38bc4a5ede01663b0a26eff80ffda4c7b9d5a19b662addf68b8041da7a` | 바뀜(166개) |
| `test_p2_x16.py` | `c7efdefd7e7c6633823d6283d72086623055c6c73acafc40307b64b695f890d8` | 바뀜(13개) |
| 그 밖 시험 | 보충 2판 표와 같음 | 그대로(u3 17, v5j 26, d1 17, t3k 38) |

- 자체 시험 여섯 파일 277개 통과. 더한 것: `by_setting` run_v5 섞인 파일(종류별 수, S-6 행 원 파일 위치, 줄 태그 S-2, 설정 없음 S-11), u6 `controller` 판별과 H-4 IND·IND_LAS 종류별 수, 빠진 묶음 S-15, `d1` 래퍼 HEAD 확인.
- `path2_v5c`는 `p2_4368.py`가 바뀌어 `P2_CORE_SHA`를 다시 고정해야 한다(`P2_V5J_SHA`는 그대로).

### RD-13 목록 sha256 (R4 B-1 판에서 바뀐 것)

| 묶음 | 목록 sha256 |
|---|---|
| H-1 | `60b4be681c45339d0122c450ba4102a53b377d17db957cf936fc1c0f32121e5f` |
| H-3 | `a58df3e35f896b59cec61f285f1eff26460aa92762a8d6329ce055525d56b4a3` |
| H-4 | `74664a73b975da8375d9a455b0ae1e81ac5a5371a90079e8643e0eca39c78ffc` |
| H-5 | `88ce6fac57bb2a4642631dcbc3a8a99395fbc2f409f949ac8bc6cdfdf90eab56` |
| H-6·H-7·H-8·H-9 | `bb2a5edf4f9dc7829db99fb36e730e5fad9a86b004ea8ad7bd62ecea76c0843f` |
| H-10 | `7765c92281449a1e9d925af3c258afe22287dfd7f51c7f7145b7e18186a6e9ce` |

- 바뀐 이유: 모든 하네스 묶음에 "목록 파일에 묶음이 빠짐 = S-15", H-1·H-4에 종류별 줄 수 항목을 더했다. H-2, H-11, C-9~C-11, J_P는 그대로다.
- (이 절의 H-4 종류별 수·목록 파일 형식은 아래 "R4 보충 3판" 절이 고쳐 쓴다.)

## R4 보충 3판 (보충 4, 사용자 결정 128, 2026-11-16)

- 받은 것: `r4_supplement_3_common.md`(sha256 `92b62dcc…`), 보충 4 구간 sha256 `de45d30170e44a5987e815c41e6cd9580c5f6df89a065803ab0fd2ae7257b497`(표지 줄 사이, LF, 끝 줄바꿈 포함으로 다시 계산해 일치). manifest 초안 `p2_manifest_draft.json`(받은 판 sha256 `a069ce97…`).

| 결정 128 / 보충 4 | 도구 | 반영 |
|---|---|---|
| (a) 4-3 u6 ABL 짝 | `p2_4368.py harness` | `by_setting` u6 기록에서 `controller` = `ABL`과 태그 = `ABL_LAS_K1` 가운데 하나만 참이면 **S-3**(R16-3). 그 줄은 S-2로 다시 세지 않는다. 판은 `controller`로 정하고 태그는 그 판의 기대 태그와 대조한다(그 밖 S-2) |
| (b) 4-2 H-4 종류별 수 | 같음 | C2(kind VB)·ABL·IND·IND_LAS 각 242를 묶음 안 파일 합으로 센다(S-15). H-1은 V0·VB 각 434 그대로 |
| (c) 4-2 H-9 부분 | 같음 | **목록 파일 필드 `part`**로 정했다. 묶음 문자열은 `H-9` 하나이고 `part` ∈ {`main`(없으면 기본), `V0-sample`, `family-F`}. 묶음 H-9 줄 수(원판 5.1·RV1-12 1,676)는 `main` 부분만 센다. 부분별 대조: `main` 1,676, `V0-sample` run 84, `family-F` run 192. 부분이 빠지거나 수가 다르면 S-15. H-9 밖 묶음의 `part`는 `main`만(아니면 S-15). 출력 `bundles.H-9.parts`, `files[].part`. 계열 𝓕 원 실행 두 파일은 `format` `grid_json`으로 run(파일마다 96)을 읽고 태그는 `results[i]`의 것이다. 판정 입력 `h9_family_F.jsonl`(64줄)은 이 목록에 넣지 않는다(`path2_v5c`가 읽음) |
| (d) 4-4 입력 파일 | 같음(`R4_INPUTS`, `r4_input_check`) | G-S가 아니고 목록에 원판 5.1 묶음이 있으면, 4-2 표의 하네스 입력 42개(`resume_k1` 20 + `las_k1` 22)가 목록에 한 번씩 있고 묶음·부분·판(kind)·형식·키 원본(5개)이 표와 같으며 파일이 있어야 한다. 원판 5.1 묶음에 표 밖 파일이 있어도 S-15. 파일마다 읽은 줄·run 수가 표의 값과 같아야 한다(S-15). 출력 `r4_input_check`. 4-4의 V0 저장 격자 4개와 `h9_family_F.jsonl`은 하네스 입력이 아니라 이 확인에 넣지 않았다(`path2_v5c`·메인 몫) |

### 목록 파일(manifest) 형식 (보충 3판, 현재)

- 필드: `bundle`(`H-n`), 선택 `part`(H-9만: `main`·`V0-sample`·`family-F`), `path`(저장소 상대 `/` 또는 절대), `format`(`run_v5_jsonl` / `u3_json` / `r79_json` / `grid_json`), `kind`(고정 kind 또는 `by_setting`), 선택 `expect_lines`, `key_source`·`key_source_override`(+ `_format`), `family_run`. `stored`는 쓰지 않는다(R16-5 1).
- 표 4-2와의 대응은 `p2_4368.R4_INPUTS`가 정본이다. 메인에 넘긴 manifest(`scratchpad\r4-p2\p2_manifest_draft.json`, 커밋 밖)는 이 표에서 만들었다.

### 도구 sha256 (R4 보충 3판, LF 바이트, 이력 값; 현재 값은 마지막 "R4 결정 129" 절)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `76d561cce80c44ea02c4109ed893bb1b577c130b87f8702c972defc242f34ea6` | 바뀜 |
| `p2_u3.py` | `7eb119223dfbb5236ee43213843edb1ae4e2ea1e618b5a33b72ae22660ffaf72` | 그대로 |
| `p2_v5j.py` | `b815771dcaee69f5b474a7a6328f7699631d4c69309a973314a0ba3eaf06ecb8` | 그대로 |
| `p2_x16.py` | `e17a144c38b3fc3a8b8f5b47209be0d3711a3ccba643863be44a820d275223e5` | 바뀜(RD-13 목록) |
| `p2_d1.py`·`p2_t3k.py` | 앞 표와 같음 | 그대로 |
| `test_p2_4368.py` | `bc2e6b665dd59ced419bc6d1a6dcd31085a35d6e10ac5a8a35cf59b4f4fc9cb7` | 바뀜(169개) |
| 그 밖 시험 | B-1 판 표와 같음 | 그대로(u3 17, v5j 26, x16 13, d1 17, t3k 38) |

- 자체 시험 여섯 파일 280개 통과. 더한 것: ABL 짝 S-3(S-2 아님)과 C2·ABL 종류별 수, 입력 표 42개·키 원본 5개·부분 합, `r4_input_check` 통과와 다섯 결함(판 다름, 파일 빠짐, 표 밖 파일, 키 원본 다름, 디스크에 없음), H-9 부분별 수와 모르는 부분.
- `path2_v5c`는 `p2_4368.py`가 바뀌어 `P2_CORE_SHA`를 다시 고정해야 한다(`P2_V5J_SHA`는 그대로).

### RD-13 목록 sha256 (보충 3판에서 바뀐 것)

| 묶음 | 목록 sha256 |
|---|---|
| H-1 | `a2fc1643a231051a54f3f1a0d8acce5c0bfae56414b1f3d30479ece480633fb3` |
| H-3 | `ce2f2f1624043474514a3a396a5de4575f41f24fa5493dafc7e4fe90c3124832` |
| H-4 | `1014f17ab2fb1ec2c487e079cae94b9366eb86e1f31d5437e6b0a5a426cfd415` |
| H-5 | `ce77a1e8b120118201568764496bf37a5da80b508b8b68f94ba5a5c4d878c2e0` |
| H-6·H-8 | `c84d8a2251981ea3e3b937488a9e10f921a10651e3b692f5b138e0d1cd946c39` |
| H-7 | `6feb81694cdedbd4443eab92bc9f5cb65d590d7484582ca381cf773840975672` |
| H-9 | `98ec9a53f6f9ad85cee522decaf7b88e89ea45209d231d3ca6a76c09e9797ab0` |
| H-10 | `98682211583a90953518c64c8b02195789647a9cc8d9db3e9981d260fefb8447` |

- 바뀐 이유: 모든 하네스 묶음에 입력 파일 표 관문을 더했다. H-4는 종류별 수를 넷으로, ABL 짝 S-3 항목을 더했다. H-7·H-9는 키 원본 대조 항목을 뺐다(4-2 "없음"). H-9에 부분별 수, H-10에 판별 수(기록)를 더했다. H-2, H-11, C-9~C-11, J_P는 그대로다.

## R4 결정 129 (보충 4판 보충 5-1·보충 4-3, 2026-11-16)

- 보충 5 구간 sha256 `89cb422d…`(5-1 해당 줄만 읽음). 2-terra 커밋 `f3bd686` 위에 올렸다.
- `p2_4368.py harness`: 격자 run(`grid_json`: H-9 격자, V0 표본, 계열 𝓕 원 실행)의 태그는 그 run이 든 `results[i]`의 최상위 `controller_tag` **하나만** 읽는다. run 자신의 필드, run의 `resume_k1` 블록, `results[i].v5.*` 경로로 대신하지 않는다. 키가 없거나 null이면 S-11이다. 이 태그로 원판 4.1 대조(S-2·S-11), `tags` 집계, RD-9 ③ 켬 수를 낸다. run의 `resume_k1` 블록을 쓰는 다른 확인(원판 4.2 기록 확인, K1 분류)은 그대로다. 앞 판은 run 자신의 태그를 먼저 읽고, 없을 때만 부모의 네 경로(`controller_tag`·`v5.controller_tag`·`v5_hydraulics.controller_tag`·`resume_k1.controller_tag`)를 봤다.
- `p2_v5j.py`는 바꾸지 않았다(`jp3(..., tag=)`로 `results[i]` 태그를 넘기는 쪽은 `path2_v5c`). RD-13 목록도 그대로다.

### 도구 sha256 (R4 결정 129 판, LF 바이트, 현재 값)

| 파일 | sha256 | 이 판에서 |
|---|---|---|
| `p2_4368.py` | `51a0e7ccca2a6cbd3abfdf0c09d27fb03eac6985c31954e0b526c075ceba12e6` | 바뀜 |
| `p2_v5j.py` | `b815771dcaee69f5b474a7a6328f7699631d4c69309a973314a0ba3eaf06ecb8` | 그대로 |
| `test_p2_4368.py` | `cd9c10a3aa8d2f5ed5e3bcd0c8e6bf301b84d153d663e7d76786d8f1e7fd7985` | 바뀜(170개) |
| 그 밖 | 보충 3판 표와 같음 | 그대로 |

- 자체 시험 여섯 파일 281개 통과. `test_harness_grid_run_reads_parent_tag`의 "run 태그 우선" 단언을 "run 태그를 읽지 않음(부모 V0 태그면 S-2, 부모 태그 없으면 run 태그가 있어도 S-11)"으로 바꿨고, 부모에 `v5.controller_tag`만 있거나 run `resume_k1`에만 태그가 있을 때·부모 태그 null일 때 S-11인 시험을 더했다.
- `path2_v5c`는 `P2_CORE_SHA`를 위 값으로 다시 고정해야 한다(`P2_V5J_SHA`는 그대로).

## rev26 (T26, `v5_resume_4368_rules_rev26.md` sha256 `f6591836…`, 2026-11-26)

새 경로 2 작성자(436.8 H-3·H-4 출력과 판정 후 감사의 해당 줄, 경로 1 코드·출력, 부록 B를 읽지 않음)가 rev26 1~5절 정의 문장만으로 고쳤다. 기준 커밋 `932f1fb`.

| 보완 | 근거 | 바뀐 곳 |
|---|---|---|
| R26-1 | `u3_u6_rerun_rules.md`:19 | `p2_u3.py` `records_loc`·`u3_pair_key`: screen 꼴 키 = `results[].key` 그대로, suite = 기록의 `suite` 필드(없으면 None, 파일 이름을 쓰지 않음). wrapper 키는 `<suite>|<records[].id>`(932f1fb 꼴). 연구 판별은 기록이 든 파일로(키 쪼개기 없음) |
| R26-3 | rev26 1.1 R26-3, 원판 4.1·8.2 S-2 | `p2_4368.u6_pair_check`(짝 표 `U6_PAIR_TAGS`), `harness`의 u6 줄과 `p2_u3` U-6: `controller`·`v5.controller_tag` 짝이 넷 가운데 하나와 문자열로 같을 때만 통과, 그 밖(빠짐·표에 없는 이름 포함) S-2. u6 줄의 예전 S-11(제어기 없음·모름)과 R16-3 ABL S-3을 대신한다. `p2_u3` 종료 코드 2에 S-2를 더함 |
| 모드 | rev26 1.1 "모드" | `--tag-mode {4368,imua}`(기본 4368, 출력 키 없음). 기대 태그 비교(`tag_matches`: harness, U-3, U-6, v5c `plate_check`)에서 imua만 `<기대 태그>_IMUA`를 더 받는다 |
| RD-2 | rev26 2절 RD-2 | `check_seals`가 모든 하위 명령에서 rev26을 본다. 성공 출력의 `seals` 칸 `v5_resume_4368_rules_rev26.md` = `{sha256, want, seal_file_sha, ok}`. `r4_rev13_25_sha256` 지도에는 넣지 않음. v5c `rd2_union`은 27판 |
| B-5 | rev26 2절 '입력 기준' 표 | `--data-root`(기본 `--repo`): `p2_4368.py`·`p2_u3.py`·`p2_x16.py` 최상위 파서. D 자리는 `data_root`, W 자리는 `repo`. 인자가 없으면 932f1fb와 같다(`test_rev26_p2.py`가 `git show 932f1fb:`판과 출력 비교) |

- 바꾸지 않은 것: `p2_d1.py`·`p2_v5j.py`·`p2_t3k.py`, RD-13 항목 목록(`p2_x16.RD13_ITEMS`, (d) 비교 대상이라 H-4 "ABL 짝 S-3" 문구가 남음 — 확인 필요로 보고).
- 자체 시험: `test_rev26_p2.py`(새 파일) + 기존 시험 갱신 3곳(`test_p2_4368.py` 봉인 27판·IND_LAS 짝·ABL S-2, `test_p2_u3.py` 인자 이름). 실데이터를 읽는 `test_rev3_study_key_files_real`은 개발 시험에서 뺐다.

### 도구 sha256 (rev26 T26 판, raw 바이트, 현재 값)

| 파일 | sha256 |
|---|---|
| `p2_4368.py` | `4c89a3758983083b768a30ffef13990e5030212d9765df0d086a05d254a687d2` |
| `p2_u3.py` | `d9f9280b55535cb6aedbca499532f1a3752b41503a7a15d9104aa2674460f0ff` (수정 1; 첫 판 `7ec2d245…`) |
| `p2_x16.py` | `4bd6b19ba308d10f9c894de820ebee6f202e67bc36bff176220b88ea08b21d03` |
| `p2_v5j.py`·`p2_d1.py`·`p2_t3k.py` | 932f1fb 그대로 |

### rev26 수정 1 (5단계 1회차 u3 종료 3 뒤, 사용자 결정 2026-11-26)

- 증상: `recount_u3`의 `sorted(set(sets["V0"]) & set(sets["VB"]))`에서 `TypeError` (None과 str 비교), 종료 3.
- 원인(코드로 추정, 실데이터는 보지 않음): 첫 판이 screen 키를 `results[].key`만으로 읽어, `key` 없이 `id`로 식별하는 screen 줄(연구 D 꼴)의 키가 None이 됐다. 932f1fb는 `key` 다음 `id`를 읽었다.
- 고침: screen 키 = `key`, 없으면 `id`(932f1fb와 같은 문자열). None이 남을 수 있는 정렬 두 곳(`recount_u3` 짝 키, D-1 재사용 `(setting, suite)`)은 `sort_key`로 정렬한다(None이 없으면 일반 `sorted`와 같은 순서).
- 시험: `test_fix1_main_mixed_wrapper_and_screen_keys`(suite 있는 wrapper·없는 wrapper·`key` screen·`id` screen·식별자 없는 screen 줄을 섞어 `main` 끝까지: 종료 0/1/2, 두 번 실행 출력 같음, 키 순서 결정적; 첫 판 `p2_u3.py`에서는 종료 3으로 실패함을 확인), `test_r261_sort_key_order`.

## v5 논문 A형 P2A (`v5paper_imua_rules_draft_r11.md` 3.3.1·3.3.3, 경로 2, 2026-11-28)

새 경로 2 작성자(python-expert 새 인스턴스)가 r11 3.3.1 [정의 A-1]~[A-8]·3.3.3·1절 기대 태그 표·1.1·2.2 표의 정의 문장만으로 고쳤다. 경로 1 코드·출력·브랜치·blob은 열지 않았다. 기준 = T26′ `74c27846`의 경로 2 도구 + A형 실행 코드 v5-imua `caa70654`(로컬 TA0 상당 병합 `a8b336ee`, 공식 TA0 아님). 4368 모드(기본)의 출력은 T26′과 같다(`test_p2a_imua.py`가 `git show 74c27846:`판과 harness·chrono·u3 출력을 비교).

| 정의 | 도구 | 반영 |
|---|---|---|
| [A-1] | `p2_4368.tag_matches`, `p2v5c_common.tag_matches` | imua = `<436.8 태그>_IMUA` 정확히 같을 때만. T26의 "imua에서도 맨 태그 허용"은 없앴다(맨 태그 = S-2). U-6는 R26-3 짝 그대로(`U6_PAIR_TAGS` + `_IMUA`). Chrono C-5는 행 설정(VB·LS1~4 → VB 태그, 그 밖 V0 태그) + `_IMUA` |
| [A-2] | `p2_4368 harness`·`chrono`, `p2_u3`, `p2_chrono judge`, `p2_t45` | 위치: D-1 줄 최상위 `imu_sensor`, U-3·U-6 `v5.imu_sensor`, Chrono `controller_meta.imu_sensor`. 칸: V0·VB·ABL(C2) `harness_c2`, IND·IND_LAS `harness_ind`, Chrono `chrono_c2`. JSON 값 비교(키·값 모두), 없거나 다르면 S-2, 기대 칸이 없으면 S-11. 기대 파일 = `--imua-expected`(p2_4368·p2_u3 기본 `<data root>/06_analysis/02_control/verif_matrix/v5paper_imua/imua_expected_imu_sensor.json`, p2_chrono·p2_t45는 필수). 4368 모드는 읽지 않음 |
| [A-3] | `p2_4368 harness`·`chrono` | 판정 행 H-1 868, H-3 2,228, H-4 726(+ IND_LAS 기록 242), C-5 35. 0 = 판정 불가, 다르면 S-15. 묶음 `imua_rows` 기록. U-3·U-6 키 수는 p2_u3 기존 G-1(1,114 × 2, 242 × 4) |
| [A-4] | `p2_4368`, `p2v5c_*`, `p2_chrono` | imua `harness`는 H-1·H-3·H-4만(다른 묶음 목록 항목 = 칸 없이 `A-4` 멈춤, 입력이 통째로 없는 묶음 = 판정 불가). 입력 표 = 2.1 폴더(`--imua-ra <RA 40자리>` → `verif_matrix/v5paper_imua/run_<RA7>/h1_d1.jsonl`, `v5_rerun/imua_<RA7>/` 22파일; 파일별 묶음·종류·꼴·줄 수는 보충 4 표 그대로), 새 하위 명령 `imua-manifest`가 그 목록 파일을 쓴다. imua `chrono`는 C-5만(다른 기준·G-S·probe 행 = `A-4`). `anchors`·`jp`·`oc5k`·`openloop`·v5c 하위 명령은 imua에서 판정 없이 `A-4`. `p2_chrono judge --tag-mode imua`는 C-5만(다른 묶음 = 입력 오류 종료 2) |
| [A-5] | 모든 `--expect-head` 도구, `p2_chrono judge` | `--allowed-src-changes <파일>`: 경로 2 HEAD 확인 도구는 받아서 stdout 요약에만 기록(꼴 확인 결과 포함, 멈추지 않음; `--out` JSON에는 넣지 않고 인자 목록 `argv`에만 남는다 — r6 규칙이 인자 쌍을 뺀다). **예외: `p2_cd.judge_provenance`(CD-2 (1))는 03_src를 R2와 비교하므로 [A-5] 본문대로 03_src·02_params 변경 집합이 목록과 정확히 같을 때만 허용**한다(run_S8C.py·run_S6C.py 차이는 그대로 S-11) |
| [A-6] | – | 입력 기준 T26′ 그대로(`--data-root`) |
| [A-7] | `p2_t45` | 경로 2는 T4/T5를 직접 재생하지 않고 원 도구(`04_scripts/04_hydraulic/coupled/chrono_t45_replay.py`, 코드는 열지 않음)를 부른다(436.8 결정 90 (4) 꼴). imua(`--imua-expected`)에서는 A형 태그와 `chrono_c2`와 같은 블록이 둘 다 있는 폴더만 넘기고, 나머지는 `imua.not_replayed_S2`에 적는다. A-7 동일성(무대체 재생 하한 = 기록 하한)은 원 도구의 `t4_0`·설정 재구성 결과로 보고, 등급은 `p2_kinds.t45_items` 그대로 |
| [A-8] | – | 새 문턱 없음 |

- imua C-5 행의 관문 항목 `IMUA_A1_A2`(등급 항목 아님, 실패하면 S-2로 묶음 판정 불가): argv `--expect-controller`, 기록 `controller_tag`, expect 이름이 모두 기대 태그이고 블록이 `chrono_c2`와 같음.
- 시험: `path2/test_p2a_imua.py` 15개, `path2_chrono/test_p2a_chrono_imua.py` 5개(합성 고정물만, 입력과 다른 CWD에서 `main` 끝까지 포함). `test_rev26_p2.py`의 imua 단언 1곳을 [A-1]·[A-4]로 바꿨다.
- `path2_v5c/p2v5c_common.py`: `P2_CORE_SHA`·`P2_V5J_SHA`를 아래 값으로 다시 고정.

| 파일 | sha256 (raw, P2A) |
|---|---|
| `p2_4368.py` | `1fbc5ecd6d85aab378f36c0cf660b9e6d80b28124a76a5980fcf1d706cc5548a` |
| `p2_u3.py` | `f8b94f40a4a3152d4effcb980fbecfac1b4f5636edf35278208be67a5fa5049f` |
| `p2_x16.py` | `e3686993382e20035f685dda45aaedac72d6cdb01a69197e54fba073d9f84371` |
| `p2_v5j.py` | `36a227a4754b25edd786f88bfb69c9b8824f8b8cc19afba007c7e2eddf82d9e5` |
| `p2_d1.py`·`p2_t3k.py` | T26′ 그대로 |

### P2A 수정 14 반영 (`v5paper_imua_rules_draft_r14.md`, 2026-11-29)

규칙 수정 13·14와 사용자 결정 Q-U10·Q-U11·Q-U12·Q-U13·Q-U14로 P2A를 고쳤다(공식 TA 전이라 보완 횟수는 늘지 않는다, r14 3.1 "TA 조립" 3).

| 정의 | 도구 | 반영 |
|---|---|---|
| [A-1] | `p2_4368 chrono`(imua) | C-5 기대 태그 = 같은 사례 이름의 436.8 행 목록(`chrono_rows_manifest.json :: batches.V5-RESUME-K1-C5`) 항목 `argv_tail`의 `--expect-controller` 값 + `_IMUA`([A-11] 행 속성). 맨 태그 S-2는 그대로 |
| [A-2] | `p2_4368.json_value_equal`(하네스·u3·chrono), `p2_t45.json_value_equal`(p2_chrono·p2_t45) | "JSON 값 같음": 형이 같고(객체·배열·문자열·수·참거짓·null), 참거짓과 수를 구별(`true` ≠ `1`), `1` = `1.0`, 객체 순서 무관, 배열 자리 순. `chrono_c2` null이면 C-5 입력 오류(행 판정 전 S-11 / 종료 2) |
| [A-4] | – | 부르지 않는 하위 명령 목록은 구현 기록(보고) |
| [A-5] | 모든 HEAD 도구 | 기록 = stdout 요약(`allowed_src_changes`)과 `argv`. 출력 JSON 새 키는 `p2_chrono`의 `cd2_judge_provenance`(아래)뿐 |
| [A-6] | `p2_4368`, `p2_u3`, `p2_x16`, `p2_v5j`, `p2v5c_*`, `p2_chrono`, `p2_t45` | 봉인 입력은 경로 인자 + `--<이름>-sha256`. 다르거나 없으면 입력 오류(S-11, 종료 2). A형 입력(기대 파일·`imua_c5_manifest.json`·`t45_provenance.json`)은 sha 필수, `allowed_src_changes.txt`의 sha는 주면 확인(J-2·J-2c 실행본은 PowerShell 관문에서 sha를 본다 — 도구 인자 목록을 2회차와 같게 두려고) |
| [A-11] | `p2_4368 chrono`(imua) | 행 목록 `--imua-c5-manifest`(+sha)의 V5-IMUA-C5 블록, 배치 폴더 `imua_rows.json`이 그 블록과 JSON 값 같음(아니면 S-15), 판정 C-5 사례 집합 = 목록(아니면 S-15). 행 속성 = 436.8 항목(`v5_setting`·argv 꼬리: 꼬리 = 436.8 꼬리에서 태그만 `_IMUA`, 끝에 `--imu-model inclinometer --imu-gains v5_A`, 다르면 S-2). R9-4 LS 판별은 V5-IMUA-C5 이름 아래에 그 항목들을 둔 보기 목록으로 읽는다. L2b 행 폴더 = `cases[].s8c_check.batch_dir/<--only>` = `<case>.log` 마지막 `batch wall … -> <dir>`(다르거나 없으면 판정 불가) |
| [A-12] | `p2_4368 anchors`(imua) | (가) "해당 없음(A형)"(종료 0, `imua_not_applicable`), 판정 불가로 세지 않음 |
| [A-13] | A형 하네스 실행본 | G-3 = 이 경로의 436.8 R4 H-11 출력 `judge_932f1fb/harness_path2/g3.json`(실행본이 복사·sha 기록 뒤 `G-3` 참 확인) |

- 시험: `test_p2a_imua.py` 19개로 늘렸다(JSON 값 같음, 봉인 sha, [A-11] 행 목록·속성·L2b 폴더, anchors 해당 없음, chrono_c2 null).
