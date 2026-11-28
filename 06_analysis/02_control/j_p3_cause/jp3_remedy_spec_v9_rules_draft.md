# 436.9 J-P3 보완 설계 명세 판 9 — 규칙 S9-R (봉인 전 초안)

작성: control-expert, 2026-11-28. **상태: 봉인 전 초안 0(판정 아님).** 봉인할 때 파일 이름은 `jp3_remedy_spec_v9_rules.md`로 한다. T9′ 상수 `ED9_RULE_DOCUMENT`(`jp3_ed8_judge.py` 271행)와 같은 이름이다. 2단계 기록 커밋(S9-C) 때 채우는 값은 11.3의 목록이다.

| 개정 | 날짜 | 근거 | 요지 |
|---|---|---|---|
| 초안 0 | 2026-11-28 | 판 8 종료 판정서 4절, decision_log 4절 "436.9 판 9" 줄, ed9 설계 입력 8개, 구현 보고 3개, R3 전 감사 둘, R3 대조 상태, R4 등록부 | 첫 초안 |

## 머리말

### 요청 밖 추가(이 초안이 스스로 더한 것, 사용자 결정 필요)
1. **판정 도구 공백**: T9′의 ed9 규칙 집합은 `census`·`stage5`·`heldout`·`aa-candidates`에만 연결돼 있다(`jp3_ed8_judge.py` 2001~2003행, `--rule-set`은 이 넷에만). `cases`·`l1ref`(1993~1998행)와 게이트 판정 도구(`jp3_ed8_gate_judge.py` 91행 `RUN_COMMIT` = C8 `56849248`)는 판 8 전용이다. 그래서 "T9″ = 상수만 교체"로는 C-m 켬 처리 줄의 4단계 관문(P9-1 t8, P9-2 cases, l1ref)을 판정할 수 없다(Q9-1).
2. **12a·12b·l1ref 실행 경로 공백**: C-m 스위치 설치는 `run_v5.py`·`verdict_runs.py`에만 있다(C9′ `04_scripts` Grep `install_d1_median|d1_median|imu_residual_median_check` → 이 둘과 판정 도구만). r79 경로(`r79_sensor_screen.py`, 12b VBKN·VBKN0와 l1ref)에는 스위치가 없다. 12a 입력이 `ed9_t8`의 VBN·VBN0 줄인지도 확인하지 않았다(`run_v5.py` 304행 docstring "VBN0 … (T8, 12a)"만 확인)(Q9-1).
3. **5단계 동일성 판정 도구**: "5단계 = 해시 재생 동일성"을 판정할 비교 도구가 아직 없다. T9″를 상수만 바꾸려면 이 도구를 T9″ 밖 별도 산출물로 둬야 한다(Y9-1).
4. **census V0 기준 줄의 출처**: C-J·C-S V0 기준을 5단계 재생의 `ed9_census_v0` 줄로 정했다(5단계 재생 범위에 넣음). R3b 줄을 그대로 쓰지 않는다.
5. **판 8 4단계 결과의 승계**: P8-0·P8-4·P8-5·P8-6·P8-8·P8-10·P8-11·P8-15·P8-16은 다시 돌리지 않고 C8 결과를 이어받는 안으로 썼다. P8-5 판정 불가 제한도 그대로 승계한다(Q9-2).
6. **경로 2 [정의] 문장 셋**(9.2): (원천, 슬롯), 판 9 처리 줄 태그와 ③ 판별, 판정 집합 줄 수.

### 기준 문서
| 문서 | sha256·커밋 | 관계 |
|---|---|---|
| `jp3_remedy_spec_v8_rules.md`(판 8 S8-R 개정 3) | `35f9eba8f98f93ddb0fa850ff60844ebd7a443f819febcdf0906a5502c121520`(봉인 `2715230e`), `.sha256` `e19aaa488015445b7a65c0ef5ce44c8e88e99bf1811c285c519f6703f8b0f7e8` | 이어받는 기준. 구조·절 번호를 이어받는다 |
| 판 8 종료 판정서 `ed8_design/ed8_closing/ed8_closing_judgement.md` | `62b12d7413b650596fc479468ea1ceaf6637c7aabf79f69e85b8decb45f469c8` | 판 8 종료, 4절 판 9 과제 |
| 판 8 4단계 판정서 `ed8_design/stage4_judgement/stage4_judgement_ed8.md`(개정 5) | `fb0f41321dedc65edc2d81f35d8c0938b93ddeb393809b5f27c07fc1a5bee98a`(`acba3304`) | P8 관문 결과(승계), 6절 경로 2 금지 목록 |
| 판 8 5단계 판정서 `ed8_design/stage5_judgement/stage5_judgement_ed8.md`(개정 2) | `c6d4aed0865a7e2c54a60337e631ea84d6dbcfef7146e170b3ae4cc5d2f0f5b4` | 5단계 멈춤, 6.2 O8-39~O8-52, 7절 경로 2 금지 목록 |
| 판 8 결정 5단계 `ed8_design/stage5_decisions/decision_stage5_20261128.md` | `7d236aa2495d1a72008e23d06d6a65879fa031f0c3a8d025f5d6d33cacebda7f` | 판 8 종료 결정 |
| 판 7 정오 1 `jp3_remedy_spec_v7_erratum1.md` | `74c49bdaddf3fa63feeb70dd24b04823d517df2dbdc7b72c7592e70b1ef81a5b` | [정의 P8-2-1] 원천(108행) |
| 판 7 이하 명세·정오·판정서 | 판 8 머리말 그대로 | 판 8을 거쳐 이어받음 |
| decision_log 4절 "436.9 판 9 설계 방향" 줄 | `00_docs/decision_log.md` 835행(이 초안 작성 때 파일 sha256 `ccb7eb22…`) | 판 9 사용자 결정 |

### 설계 근거(`06_analysis/02_control/j_p3_cause/ed9_design/` 아래. 폴더 `SHA256SUMS` sha는 봉인 직전에 메인이 이 표에 기입한다)
| 폴더·파일 | 문서 sha256 | 내용 |
|---|---|---|
| `control_d1_rule/report.md` | `a5bdeffc5d675530c1449589d2e13f26044a416b38f9da2b5387855b70808292` | D1″ C안 비교, C-m 추천, P9-D1 예측 초안 |
| `stats_aa_j7/report.md` | `0920125326d92c32ea248cd3395f36a88594e448dc107bc063966cf75a79f911` | A/A 바닥·J7 A/B·짝 규칙·등록부 절차 |
| `hydraulics_pressure_sampling/report.md` | `f0b112d747b5cac300a52812a0b426feb8f45baa86347ca04162a24aa5830c47` | 실기 시각 몫(조건부 하네스보다 큼), C-b 조건, M-8a~j |
| `stats_impl_check/report.md` | `3ccbf233488b0ddd05d99a0379b0dfbf1007013af894f1f1d0cc1ed4202f1246` | J7 A 범위, ITEM_GROUPS, 5단계 구성 조건, 같은 해시 |
| `control_cm_switch/report.md` | `ce692fc9666ad26402e5145aba547d9adc552462c126def77a57153a6253e3f0` | 스위치 경로 (가′), `_CM` 태그, R3c 기대값, 정오(둘째 비 0.078, 고유 job 59) |
| `control_r3_check/report.md` | `0824f72cc4e0f8dcc44fa4cb4912a0c9a06d7660227d86652c5b9d10c636691c` | 판 9 실행 줄 모두 LOC 분기, 항등 칸, ITEM_GROUPS FAULT 판별 결함, 처리 팔 배치 공백 |
| `stats_r3_check/report.md` | `8dd3c895edf425dc167953a5453dde660babd73cb7a56ecd74c82418dfe59221` | P9-D1-5 행 정의, 사건 기준 칸, 끔 쌍둥이 관문 |
| `stats_register/report.md`(+ `ed9_register.json` `7c1a8fb0…`) | `411e7b1446320623298dd5bed03a5bd731366aafd8f72e8d6898e91b1a5b43c9` | R4 봉인값, P9-D1-5·6 행, 4절 봉인 문안 |
| `d1_prerun/impl_report.md`·`_2.md`·`_3.md` | `0ee87231…`, `87e0479e…`, `c14e33aa737220f7f68e9863f8940201308aca2cbdf2246f5438f8a631e3cfd5` | 구현 1~3차(C9′ `15d3a4a4`, T9′ `c79b009a`) |
| `audit_r3_prerun/report.md`·`report_2.md` | `9a68834281da10017045eec054c2eb67775aa45ef842c7459ac7f3db1aca5155`, `d59e384eb739893542f13316751b301345d73df2285c02812b0b759b22444aab` | R3 실행 전 감사(차단 2·수정 8 → 재감사 차단 0) |
| `r3_runs/`(폴더 SUMS `a9ee60e06d7596cfb4d8b94032a94796217a4cee0c53a34311a65ffca9482ccb`, 185항목) | R4 `r4_c79b009a/ho_k_selection.json` `65617f1ca0e2dfceab8d990f6782f1c55f8beebbd164ab3883a89653021de895` | R3a·R3b·R3c 출력, 대조 c1~c9, R4 |
| `control_rules_draft/`(이 초안의 근거, 부록 D) | `k2_loss_trace.txt` `8b0c559d…`, `seal_shift_check.txt` `e7448add…`, `r3_status_only.txt` `598c058a…`, `provenance.json` | 사건 기준 +100 bar k2 손실 기전, R3 상태만 읽기 |

- 판 8 설계 근거(판 8 머리말 표)는 그대로 이어받는다.

### 규약
- 판 8과 같다. 음되먹임, $T_s$ 0.1 s(이산, 10 Hz 순간 표본), 출력 지연 $d$ = 1, 다리 순서 FL·FR·RL·RR, 단위 bar(g)·kN·mm·mm/s·s.
- 판 8 규약(규칙 46~50행)의 $u_{hold}$, $n$, $D=n^TF$, $F_{min}$, 재접근 수준, 위상 $\varphi$를 그대로 쓴다.
- 결정적 하네스다(seed 없음, F8-10). 이 판은 새 난수 추출이 없다(7.2).

### 우선
- 이 판과 판 8이 다르면 이 판이 우선한다. 적지 않은 정의는 판 8 규칙과 그 부록 A를 이어받는다(부록 A).

### 공개(결과 본 뒤 설계)
- **이 판은 판 8 5단계 결과를 모두 본 뒤 설계했다.** 본 것: 판 8 5단계 V0 1356줄과 슬롯별 A/A(원인 분석), 진단 1·2 trace, R1 스캔 건수, R2(Chrono ML 192 에피소드 + 24 베이스), 판 8 출력 재판정 스모크 건수, R3 대조 상태·건수, R4(V0 A/A 봉인 전 측정) 전부.
- **G′ 처리 팔(VBN)은 판 8·판 9 어디서도 돌지 않았다.** census 1043키의 판 9 구성(C-m 켬) 처리 줄도 돌지 않았다. 판 8 4단계 관문 줄(t8 22쌍, cases 10줄, P8-5·8·15·16 키, l1ref)은 판 8 구성(C-m 끔)에서 본 행이다.
- 그래서 census(5절)는 판 8과 같이 "표본 내 결정적 회귀 시험"이다. 통계적 확인은 held-out G′(7절)만이다. G′의 V0·A/A 쪽은 본 자료다(판 8 종료 2.1).
- 오염 보고(O 목록): 13절 앞 표(O9-1~O9-27). O8-1~O8-52, O7-1~O7-27은 그대로 이어받는다.

## 0. 요약
| 항목 | 내용 |
|---|---|
| 판 8 결과 | 5단계 멈춤으로 종료. 원인: 판정 도구 슬롯 키 결함, 가짜 D1 FAULT 3, 1회성 경고 J7 플립 8(판 8 종료 판정서) |
| 판 9 제어기(사용자 결정) | 판 8 구성(판 8 3.1~3.8) + **C-m**(3.1). 모든 팔 공통(V0 포함). 태그 `_CM`, 배치 스위치 C9′ `15d3a4a4` |
| 판정 도구 | T9′ `c79b009a`. 봉인 뒤 T9″ = `ED9_SPEC_SHA256` 교체(파일 이름이 같으면 한 상수). R4 재현이 T9″ 관문 |
| 슬롯 키 | (원천, 슬롯) |
| J7 | 닫힌 목록 {`WARN_D1_IMU_GYRO_MISSING`, `WARN_D1_IMU_INPUT_MISSING`}은 J7을 세는 모든 비교에서 기록 |
| A/A | 기준 층 고정 짝, 같은 형상 첫 후보, 같은 해시 제외, 재시도 없음 |
| k | 숫자로 봉인(7.5): N은 $x_{AA}$ 0·$n_{AA}$ 312 고정 Jeffreys 예측 식($n_{N,8}$ 214~331 → 3, ≤ 213 → 2), $k_E$ = 1 고정. 예측 거짓 실패 공개 |
| 5단계 | 해시 재생 동일성 시험(층별 n·$n_{AA}$·x·same_hash·첫 별칭·`commands_sha256`) |
| census | 판 8 5절 그대로(1043줄, 허용 수 6칸 0). V0 기준: C-J·C-S = 재생 켬 줄(개수·키 검사), C-D·C-G = 저장 격자 V0(분석 근거로 해시·지표 재사용, 비대칭 공개) |
| 봉인 전 확인값 | P9-D1-1~6, 끔 쌍둥이 관문, R4 값 |
| 유지 | 12b P-pred, J-P3 두 경로, 상태 순서, U832 셈, 층 정의 |

## 1. 설계 입력(결과 본 뒤)
| # | 사실 | 출처 |
|---|---|---|
| F9-1 | 판 8 5단계 stop의 실제 내용: N 11/310 = J7 `WARN_D1_IMU_GYRO_MISSING` 플립 8 + 가짜 D1 FAULT 3, E 0/24(고유 이름 재계산) | 판 8 종료 4.3, `stage5_aa_cause/aa_cause_analysis.md` |
| F9-2 | 판정 도구가 G′ 슬롯을 `slot` 이름만으로 식별했다(`a_phase`∩`b_shape` 48 공유) | 판 8 종료 4.1 |
| F9-3 | 가짜 D1 FAULT 기전: 10 Hz 순간 압력 대 IMU 10 ms 평균의 시각 몫. 들림 순간 표본 $r_{j-1}$만 −55~−84 kN이고 $r_{j-2}$·$r_j$는 ±8.5 kN 안 | `control_d1_rule` 2.2 |
| F9-4 | C-d(두 주기 전 비교)는 $k+2$ 검출을 잃는다(−150 bar 100 → 77 %, −100 bar 75 → 44 %). C-m은 가짜 FAULT 21/21을 지우고 $k+2$ 손실 0, 과도 주기 모든 도약 행에서 D1′ 이상. 둘째 비 최대는 0.078(J4 RR, 정정), 자이로 공급 0.173 | `control_d1_rule` 0·2.3, `control_cm_switch` 4 |
| F9-5 | C-m은 C0(현행 D1″)의 부분집합이다. 둘째 비교는 첫 비교가 설명하지 못한 다리에만 적용된다(C9′ `two_pressure.py` 2131~2136). 그래서 새 FAULT를 만들지 못하고, D1_step 사유가 없는 줄은 명령·끝 위상·WARN/FAULT가 같다 | 코드, `control_cm_switch` 1.5 |
| F9-6 | 실기 시각 몫은 하네스보다 클 가능성이 크다(조건부). C-b(압력 창 평균)는 정합 필터 + 정렬 ≤ 1~2 ms가 하드웨어로 보장될 때만 성립 | `hydraulics_pressure_sampling` 0·3·4 |
| F9-7 | A/A 조합별 바닥(슬롯 키만 11, + J7 A 3, + C-m 8, + J7 A + C-m 0 + y). J7 A 손익분기 φ 0.33(C-m과 함께 0.65). 판 8 짝 규칙은 후보 자신의 결과로 층을 정해 FAULT 줄이 구조상 N이 됐다 | `stats_aa_j7` 요약·1·2.2 |
| F9-8 | J7 A를 C-J (i)·A/A·G′에만 두면 허용 0인 C-S·C-J (ii)에 플립 바닥이 남는다(C-S 184단위 p 0.5 %에서 멈춤 60 %) | `stats_impl_check` 1 |
| F9-9 | 판 9 run_v5 실행 줄은 모두 LOC 분기다(경우 A). 프리셋 `with_10hz_d1`이 `soil.enable=True`를 넣고(C9′ `c2.py` 2991~2997), `_is_crawler_lifted_for_d1`은 soil 켬에서 LOC 확정 ∧ 재접촉 의심 없음이다(`c2.py` 5622~5630). 실측 16설정 모두 `loc_rule`(`control_r3_check/cfg_paths_check.json` `d4674ad0…`) | `control_r3_check` 1 |
| F9-10 | soil 끔(위상 규칙)에서는 C-m이 이탈 과도 k0·k1에서 D1′보다 낮다(bases_phase k0 −100 bar 10/23). 판 9 실행 조건 밖이다. bases_liftoff k0~k2는 폴백 때문에 C-m = C0인 항등 칸이다 | `stats_r3_check` 1, `control_r3_check` 1.5·2 |
| F9-11 | 판 8 T9 ITEM_GROUPS의 FAULT 판별이 실제 생산자 문장(`final ready -> fault`)을 잡지 못했다. T9′에서 후보 `final` 값으로 고쳤다(기록칸만 바뀜) | `control_r3_check` 6, `impl_report_3` 3 |
| F9-12 | R1: 저장 V0의 D1_step 줄 수 S = 5단계 V0 1356줄 중 8, census V0 main 100줄 중 0, 저장 격자 V0 768 run 중 0 | `impl_report` 6 |
| F9-13 | R2: 에피소드 192의 판정 행 8개가 모두 C-m ≥ D1′, 조용한 주기 100 %, 실제 도약 거짓 FAULT C-m 0·C0 0·D1′ 3. +100 bar 과도 행 여유 +14건(+2.41 %p), 베이스 군집 95 % [−0.74, 5.04] | `stats_register` 5.1 |
| F9-14 | R3(C9′, 순차 0xFFFF·worker 8): 대조 c1 identical, c2 as_expected(8/8), c3 identical, c4 identical, c5 identical, c6a·b·c identical, c7 as_expected(9/59), c8 identical, c9 identical. R4(T9′ `--design-reading`) frozen | `r3_runs/cmp/*.json` 상태, `stats_register` 3 |
| F9-15 | R4 봉인 전 측정: N 0/312(CP95 0.00956, k 3, MDE80 1.76 %p), E 0/27(CP95 0.105), same_hash 0, 첫 별칭 0, 식별 결함 0, 모든 슬롯 기준 통과. J7 닫힌 목록 플립 N 10/312(기록) | `stats_register` 1 |
| F9-16 | R2 사건 기준 +100 bar k2 손실 4/53은 C-m 중앙값이 사건 직후 첫 변위 표본 다음 한 주기 동안 사건 전 수준에 머무는 구조다(부록 D) | 이 초안 `control_rules_draft/` |
| F9-17 | T9′의 ed9 규칙 집합은 census·stage5·heldout·aa-candidates에만 연결돼 있다. cases·l1ref·게이트 판정은 판 8 전용이다. r79 경로에 C-m 스위치가 없다 | 머리말 요청 밖 추가 1·2 |

## 2. 선택
| 안 | 판단 |
|---|---|
| D1″ 규칙 | **C-m** 채택(사용자 결정). C-d·C-mo·C-b·C-e·C-f 채택 안 함 |
| C-m 적용 범위 | D1″만, 모든 팔 공통(V0·VBN·VBN0·LSN·VBN 감도·VBKN). 프리셋 인자 기본 끔 + 판 9 배치 스위치(사용자 결정 (가′)) |
| C-m 유효 기준 | LOC 확정·soil 켬(F9-9). soil 끔 + C-m 켬은 실행 뒤 관문이 거부 |
| 슬롯 키 | (원천, 슬롯) |
| J7 | A(닫힌 목록, 모든 J7 비교). B(하네스 자이로 공급)는 판 9 밖 별건 |
| A/A 짝 | 기준 층 고정(처리 전 공변량), `b_shape` 같은 형상 한정, 같은 해시 제외·재시도 없음. 위상 회피는 하지 않음 |
| k | 봉인 전 같은 경로 측정으로 숫자 봉인(사용자 결정 (가)). $k_E$ 1 고정(사용자 결정, 값 본 뒤) |
| G′ 키 | 판 8 키 339슬롯 재사용(사용자 결정). V0 쪽은 본 자료 |
| census V0 | C-J·C-S 재생 켬 줄, C-D·C-G 저장 격자 해시·지표 재사용(사용자 결정) |
| 5단계 | 해시 재생 동일성 시험 |
| 판 9 결과의 논문 v5 반영 | 하지 않음. 판 9 V0 = "v5 제어기 + C-m"이다. 논문 v5는 현 v5 제어기(C-m 없음)로 닫는다(사용자 결정 2026-11-28) |

## 3. 제어기 규칙

### 3.1 D1″ 헤드 계단 판정 C-m(사용자 결정 2026-11-28)
**기호**
| 기호 | 뜻 | 단위 |
|---|---|---|
| $j$ | 10 Hz 판정 주기(이산, $T$ = 0.1 s) | – |
| $\Delta p_{h,i}$ | 다리 $i$ 헤드 판독의 한 주기 변화 | Pa |
| $A_{p,i}$ | 다리 $i$ 헤드 면적(전방 1.3273×10⁻², 후방 9.5033×10⁻³) | m² |
| $r_j$ | D1″ 잔차 $\sum_i(p_{h,i}A_{p,i}-p_{r,i}A_{ann,i})(t_j)-M_{eff}\hat f_z(t_j)$ | N |
| $\rho$ | `imu_residual_step_ratio` 0.5 | – |
| $\mathrm{med}_j$ | $\mathrm{median}(r_{j-1},r_{j-2},r_{j-3})$, 세 기준이 모두 유효할 때만 정의 | N |

**규칙**
- 대상: D1″가 판정하는 주기 $j$의 헤드 계단 후보 다리 $i$. 후보 조건은 $\lvert\Delta p_{h,i}\rvert$ > `max_step_Pa`(100 bar, 엄격 부등호, C9′ `two_pressure.py` 2080행)다.
- 다리 $i$는 다음 두 조건을 **모두** 만족할 때만 설명되지 않는다(`D1_step`, FAULT).
$$\lvert r_j-r_{j-1}\rvert\ge\rho\lvert\Delta p_{h,i}\rvert A_{p,i}\quad\text{그리고}\quad\lvert r_j-\mathrm{med}_j\rvert\ge\rho\lvert\Delta p_{h,i}\rvert A_{p,i}$$
- 첫 조건만 만족하지 않으면 `INFO_PRESSURE_STEP:<leg>:head:imu_residual`, 첫 조건은 만족하고 둘째를 만족하지 않으면 `INFO_PRESSURE_STEP:<leg>:head:imu_residual_median`이다(`two_pressure.py` 2131~2134).
- 기준 $r_{j-n}$은 저장한 $(\sum F,\hat f_z)$ 쌍을 주기 $j$의 $M_{eff}$로 다시 계산한다(2148행).
- **유효 기준**: D1″를 쓸 수 있는 주기다. 곧 규칙 `explained_imu` ∧ 크롤러 이탈(`is_crawler_lifted`) ∧ $\hat f_z$ 있음 ∧ 유한값이다. 그 밖의 주기는 기준을 모두 비운다(2151~2167행). 리셋·복원도 비운다(1527행). 유효 기준이 3개 미만이면 첫 조건만 쓴다(2146~2147행).
- **유효 기준 = LOC 확정·soil 켬**: `is_crawler_lifted`는 soil 켬에서 LOC 확정 ∧ 재접촉 의심 없음이다(`c2.py` 5622~5630). 판 9 실행 줄은 모두 soil 켬이다(F9-9). C-m 켬 ∧ `soil.enable` 거짓인 run은 실행 뒤 관문 `verdict_runs.d1_median_record`(C9′ 388~419행)가 RuntimeError로 거부해 오류 줄이 된다.
- 바꾸지 않는 것: D1′(크롤러 접지), 로드측 규칙, 범위·전류·유한값·고착, 첫 헤드 FAULT 뒤 계단 규칙 정지.
- 설정: `TwoPressureSettings.imu_residual_median_check`(클래스 기본 거짓, 567행; meta 키는 켰을 때만, 931~932행). 프리셋 인자 `C2Config.with_10hz_d1(imu_residual_median_check=False)`(기본 끔). 켜는 수단은 3.4의 배치 스위치뿐이다.
- **남는 위험(기록)**: LOC 뒤 감지되지 않는 크롤러 부분 재접촉(재접촉 감시는 READY에서만 30 kN·1 s). 진짜 고장을 놓치려면 0.3 s 안에 0.5 $\Delta F$(후방 ≥ 47.5 kN, 전방 ≥ 66.4 kN) 넘는 반대 부호 잔차 이동이 겹쳐야 한다(`control_r3_check` 1.5). 사건 직후 한 주기의 손실 구조는 부록 D.
- 실기 적용성: 판독·IMU·주기 표지만 쓴다. 3주기 창은 하네스 로킹 반주기(0.3~0.5 s)에 맞춘 가정이다. 실기 IMU 필터·정렬이 정해지면 다시 본다(hydraulics M-8a~j).

### 3.2 판 8 구성(이어받음)
- 판 8 규칙 3.1~3.8을 그대로 쓴다: (i-b) 제거, D6 증인 R2, PSW δ 0.05 mm, 경고 (0.8, 3.6), 기록 키, 설정·태그, H3′, L-2. A_ib·A(i)·A(ii)·B3·P1 보완·③ rev 7도 그대로다(부록 A).
- 판 9 변경은 3.1의 C-m과 그 스위치·태그·관문뿐이다. 판 8 구성 코드는 바꾸지 않았다. C8 → C9′ 실행 경로 변경은 `c2.py`·`two_pressure.py`·`v5_options.py`·`run_v5.py`·`verdict_runs.py` 다섯 파일이다(T9′ 시험 M-6 (b), `audit_r3_prerun/report_2.md` M-6).

### 3.3 설정·태그
| 설정 | 판 8(끔) | 판 9 배치(켬) |
|---|---|---|
| V0 | `final_C4G2_LAS_K1` | `final_C4G2_LAS_K1_CM` |
| VB(v5 ③) | `final_C4G2_P3_LAS_K1` | `final_C4G2_P3_LAS_K1_CM` |
| VBN, LSN1~4, VBN<key>, VBKN | `final_C4G2_P3X_LAS_K1_LSB_ED8` | `final_C4G2_P3X_LAS_K1_LSB_CM_ED8` |
| VBN0, VBKN0 | `final_C4G2_LAS_K1_LSB_ED8` | `final_C4G2_LAS_K1_LSB_CM_ED8` |
- 설정 이름은 판 8과 같다(VBN 등). 판 9 줄은 태그 `_CM`과 줄 기록 `d1_settings: {"imu_residual_median_check": true}`(켬일 때만)로 가른다.
- `_CM`은 `_TCL` 뒤, `_ED8` 앞이다. `with_switch_tags` 순서는 LAS → K1 → LSB → TCL → CM → ED8이다. 태그는 run 자신의 설정에서 붙는다.
- ③ 판별은 기준 태그 `extend_start_revision_of_tag`로 한다. `_split_tail`이 `_ED8` → `_CM` → `_TCL` → `_LSB` 순서로 뗀다(`v5_options.py` 912~920). VBN 계열 태그 → rev 7, VBN0 계열 → None이면서 `is_lock_start_b_tag` 참.
- 정체성: ed9 규칙 집합은 V0 줄·처리 줄 태그가 위 표의 켬 태그이고 `d1_settings`가 켬이어야 한다. 아니면 `setting_defect`다. ed8 규칙 집합은 `_CM` 줄을 거부한다(`impl_report_2` 3절 시험).

### 3.4 배치 스위치와 관문(C9′ `15d3a4a4`)
- 켬 배치 `D1_MEDIAN_BATCHES`(`run_v5.py` 481~488): `ed9_heldout_v0`, `ed9_heldout_aa2`, `ed9_heldout_aa3`, `ed9_heldout_same_shape`, `ed9_census_v0`, `ed9_keys`, `ed9_t8`, `ed9_cases`. `ed9_*` 처리 팔 배치는 판 8 배치 job을 그대로 쓴다(519행).
- 끔 쌍둥이 `ED9_OFF_TWIN_BATCHES`(492행): `ed9_heldout_same_shape_off`, `ed9_census_v0_off`. `ed8_*` 배치는 끔이다.
- 관문: worker마다 설치, 명시 거짓 위에 참을 씌우거나 다른 값으로 다시 설치하면 거부, 이어 돌리기에서 저장 줄의 C-m 상태가 배치와 다르면 거부, run 뒤 `d1_median_record`(설정 상태와 배치 기대 불일치·soil 끔 거부). `.done`·사이드카에 `batch`·`d1_median`을 남긴다.
- 키 파일 sha 대조(`run_v5.py` 508~509행): `census_keys_ed8.json` `278b332f694405d5f9be432467e294b64492d5ffd638a76986e819460c88c535`, `heldout_g_ed8.json` `a18b5818734f1b10840c903fb9e4b5c140f619705048344f9ea48d16d3142ee5`, 격자 키 `confirm_b_grid192.json` `4e80e69bd2233b994853ae3f60ed0749f2c39c7dbb6390bc012b016efa5cf85b`(661행).
- C9′는 T9의 자식이라 T9판 판정 도구 파일을 트리에 품는다. 실행 경로 밖이다(M-6 (b)). 판정은 판정 worktree에서만 한다(감사 report_2 R2-2).

### 3.5 기록만 하는 것(명령 불변)
- C-m 사유(`imu_residual_median`) 줄 수, 기준 유효 수(`ed9-diag` trace 칸), 판 8 3.5 기록 키 전부.

## 4. 판정 단계와 순서
| 순서 | 단계 | 커밋 | 판정/기록 | 멈춤 |
|---|---|---|---|---|
| 0 | **S9-R 봉인**(verif 봉인 전 감사 차단 0) | master | – | 차단 > 0 |
| 1 | (봉인 전, 끝남) 구현과 봉인 전 측정: R3a·R3b·R3c, 대조 c1~c9, R4 | C9′·T9′ | 봉인 전 확인값(12절 P9-D1-*, 7.5) | 끝남(F9-14·F9-15) |
| 2 | 실행 커밋 = C9′ `15d3a4a4f0d3244c242e98856d2228160d090b2d`(고정) | – | – | 교체는 사용자 승인 뒤에만. 교체하면 1단계(봉인 전 측정)와 7.5 봉인값부터 다시 정한다 |
| 3 | 판정 커밋 T9″(11.2) + **R4 재현**(P9-11) + verif 감사 | T9″ | 판정(관문) | 감사 차단 > 0, R4 재현 불일치 |
| 4 | 구현 확인: P9-0(봉인 전 확인값 재인용), P9-1, P9-2(두 경로), P9-4, P9-10, l1ref | C9′ 실행, T9″ 판정 | 판정(관문) | 실패·`setting_defect`·판정 불가면 멈추고 묻는다. Q9-1 결정 전에는 판정 불가 |
| 5 | **해시 재생 동일성**(P9-S5, 12.1) | C9′ V0 1463 run, T9″ | 판정(관문, 구현 정체성) | 불일치 = 구현 결함, 멈춤 |
| 6 | **census**(5절) + census 경로 2 | C9′ `ed9_keys` 1043, T9″ | 판정(관문) | 실패·`setting_defect`·판정 불가 → S9-C 안 함, 판 9 멈춤 |
| 7 | **S9-C 기록 커밋**(11.3) | master | – | – |
| 8 | **held-out G′**(7절) | C9′ `ed9_keys` 339, T9″ | 판정 | 실패면 멈춤 |
| 9 | T-JR-12a | Q9-1 | 판정 | 같음 |
| 10 | T-JR-12b | Q9-1 | 판정 | 같음 |
- 판정 실패는 멈추고 묻는다. 재실행하지 않는다.
- 단계마다 새 출력 경로, 있으면 거부한다. 출력은 `j9_runs/15d3a4a4/` 아래 단계 이름 `_a1` 폴더다. 실패한 단계를 사용자 승인으로 다시 돌리면 `_a2` 꼴 새 경로를 쓰고 실패 폴더는 지우지 않고 공개한다(R3 재시도 규칙 꼴, decision_log 835).
- G′ 처리 팔(VBN 339)은 8단계 전에 돌지 않는다. census 처리 줄은 6단계 전에 돌지 않는다.
- census 실패면 S9-C를 하지 않고 판 9는 멈춘다. G′ 처리 팔은 돌지 않았으므로 G′ 키는 다음 판에도 VBN 미관측이다.

## 5. census(본 행 전수, 결정적 관문)

### 5.1 판정 집합(개수와 키)
- 판 8 5.1 표 그대로다: C-J 388(VBN 100 + LSN1~4 각 72), C-S 460(10설정 × 46, 판정 4설정 184), C-D 24(D 12키 × {VBN, VBNslow}), C-G 171, 합계 1043.
- 키 파일: `ed8_design/keys_seal_41e107e9/census_keys_ed8.json`(sha256 `278b332f694405d5f9be432467e294b64492d5ffd638a76986e819460c88c535`, C9′ 상수와 같음). 처리 줄은 `ed9_keys --jobs-file <이 파일>`(C-m 켬, 태그 `_CM_ED8`)이다.
- **V0 기준(비대칭)**
  - C-J·C-S: **5단계 재생의 `ed9_census_v0` 줄**(C-m 켬, 100 job). T9″ `census --rule-set ed9 --v0 <그 출력> --v0-step-done <.done>`. `check_census_v0_rerun`(T9′ 779~808행)이 run_v5 `main` V0 job 100개와 키 집합이 정확히 같고 설정이 V0뿐인지 본다. 개수가 다르거나 바깥·빠진 job·다른 설정이 있으면 `setting_defect`, 오류 줄·중복은 판정 불가다. 실행 근거: c4(끔 ↔ 저장 main.jsonl `9ad74990…`) identical, c5(켬 ↔ 끔) identical.
  - C-D·C-G: **저장 격자 V0**(`ed6_design/keys/confirm_b_grid192.json`의 v0_pair 파일, C8·C-m 끔). 해시와 지표를 C-m 켬 값으로 그대로 쓴다. 근거는 아래 분석 근거 문장이고, **실행 근거는 없다.**
  - 이 비대칭은 공개 항목이다(13절 4).
- 격자 V0 재사용 분석 근거 문장(`impl_report_2.md` 7절 154행, 글자 그대로)
  > 저장 격자 V0(`ed6_design/keys/confirm_b_grid192.json`의 v0_pair 파일 4개, 768 run)의 `commands_sha256`은 C8(C-m 끔) 실행값이다. 판 9는 첫 별칭 판정(7.3)에서 이 해시를 C-m 켬 해시로 그대로 쓴다. 근거는 셋이다. (1) C-m은 D1″가 "설명 안 됨"으로 본 헤드 계단 후보에서만 판정을 바꾼다. 둘째 비교는 첫 비교가 설명하지 못한 다리에만 적용된다(`two_pressure.py` `_judge_head_steps`). C-m이 FAULT로 보는 경우는 모두 D1″ FAULT다(단위 시험 `test_two_pressure_d1_median.py` `test_switch_on_changes_only_a_run_with_a_d1_step_fault`). (2) 그 768 run에는 `FAULT_HEAD_PRESSURE`가 0건이고 `D1_step` 사유도 0건이다(R1 `ed9_design/d1_prerun/scan_d1_step.json` sha256 `b990c14a8c5215052e9643a7d6715846c43ec0d07350c11dbcd719e1952bdd9e`, `stored_grid_v0`: lines 768, d1_step_lines 0, fault_head_lines 0). (3) C-m의 상태(`_d1_reference_pairs`)는 명령 계산에 쓰이지 않는다. 그래서 켬 실행의 명령 해시는 끔과 같다고 연역한다. 이것은 실행 근거가 아닌 분석 근거이며, 공개 항목이다.
- 이 판은 위 문장을 7.3 첫 별칭과 **census C-D·C-G의 V0 기준 지표**에 함께 적용한다. 켬 실행과 끔 실행의 차이는 INFO 기록과 태그뿐이므로 J1~J11 지표(J7은 WARN/FAULT만 셈)는 같다고 연역한다(같은 근거 (1)~(3)).
- 층 입력: 판 8 5.1·6.3 그대로(main 꼴 줄 `event_output.reapproach_starts`, 저장 격자 run `runs[int(run_id)].reapproach_starts`). C-J·C-S 층은 재생 켬 V0 줄로 정한다.
- 처리 팔: VBN 계열 1팔. 판정 행 0 = 판정 불가(통과 아님).

### 5.2 단계별 판정 문면
- 판 8 5.2(232~238행) 그대로다. 바뀐 점은 J7 닫힌 목록(6.5)을 C-J (i), C-J (ii) L-a의 J7, C-S 판정·기록 설정에 적용하는 것뿐이다.
- census 보고에 비교마다 기록 칸 `j7_closed_list_flips`(목록 경고 플립 수, 처리 쪽에만 있음)를 더한다.

### 5.3 공개 문구
> census는 판 5~8에서 본 키 집합에서 판 9 구성(판 8 구성 + C-m)의 결정적 결과를 전수 계산한 표본 내 회귀 시험이다. 거짓 채택률·검출력의 뜻이 없다. 통계적 확인은 held-out G′만이다.
>
> 허용 수는 6칸 모두 0이다. 정지 예보는 판 8 5.3과 같다(약 450단위에서 잔여 실패율 0.001이면 36 %, 0.002면 59 %). J7 닫힌 목록을 모든 J7 비교에 적용하지 않았다면, V0 A/A에서 잰 목록 경고 플립율 3.2 %(10/312)로 C-S 184단위 멈춤 확률이 약 99.8 %였다(`stats_register` 1.2, 해석식, 모집단이 달라 [추정]).
>
> C-J·C-S의 V0 기준은 C-m 켬 재실행 줄이고, C-D·C-G의 V0 기준은 C-m 끔 저장 격자를 분석 근거로 재사용한다. 뒤쪽은 실행 근거가 없다.

## 6. 단위, 중복 병합, 층, J7

### 6.1~6.4
- 판 8 6.1(단위), 6.2(중복 병합), 6.3(층), 6.4(U832 셈) 그대로다.

### 6.5 J7 닫힌 목록(사용자 결정 2026-11-28)
- 목록: {`WARN_D1_IMU_GYRO_MISSING`, `WARN_D1_IMU_INPUT_MISSING`}(T9′ `jp3_ed8_judge.py` 199행 `J7_CLOSED_LIST`).
- 근거(코드 성질): 둘 다 `_event_once`로 줄당 최대 1회 나는 기록 경고이고, 명령·상태 기계에 닿지 않는다(C9′ `two_pressure.py` 2181·2184행, 모듈 설명 48~51행).
- 적용(문안, `stats_impl_check` 1절 초안 기반)
  > J7 닫힌 목록은 J7을 세는 모든 비교(C-J (i), C-J (ii) L-a의 J7, C-S 판정·기록 설정, 5단계 A/A, G′ 8단계, 그 밖에 J7을 쓰는 관문)에서 실패가 아니라 기록이다. 목록은 코드 성질(기록 전용, 명령·상태 기계 무영향, 줄당 최대 1회)로 정하고, 봉인 뒤 넓히지 않는다. 목록 밖 경고·FAULT는 그대로 J7 실패다. 비교마다 기록 칸 "목록 경고 플립 수(처리 쪽에만 있음)"를 낸다.
- 판 8 결과를 본 뒤 정한 것이다(O9-3).

## 7. held-out G′(통계적 확인)

### 7.1 원천 슬롯(339, 판 8 키 재사용)
- 키 파일 `ed8_design/keys_seal_41e107e9/heldout_g_ed8.json`(sha256 `a18b5818…`, 339슬롯). 원천 (가) 새 위상 171, (나) 깊이·램프 48, (다) $F_s$ 120은 판 8 7.1 그대로다.
- **슬롯 단위의 식별은 (원천, 슬롯)이다.** 판정 도구 식별자는 `<원천>|<슬롯>`이고, 반복되면 입력 결함으로 거부한다. 5단계는 기록 항목 수 = 키 줄 수(339), 8단계는 단위 수 + 건너뛴 줄 = 키 줄 수를 단언한다(`impl_report` 1절).
- 설정 VBN(C-m 켬), 기준 V0(C-m 켬). 감도 설정은 넣지 않는다.

### 7.2 추출과 seed
- 새 추출이 없다. 조건 $o$와 A/A 후보 순서는 판 8 키 파일 그대로다(판 8 seed 20261127). 판 9는 새 seed를 쓰지 않는다.
- A/A 후보 목록은 판 8 후보 순서에서 조건과 `effective_shape`가 같은 후보만 순서대로 남긴 것이다(`aa_order_of`). `a_phase`·`c_fs`에서는 걸러지는 것이 없다. 같은 형상 첫 후보가 판 8에서 돌지 않은 7 job은 `ed9_heldout_same_shape`로 돈다.

### 7.3 별칭 확인, 층 배정, 판정 가능성
- 1차 별칭(5단계): V0 단위 해시가 저장 격자 V0의 같은 군집 본 위상 run 해시와 같으면 별칭, 빼고 기록. 저장 격자 해시는 5.1 분석 근거 문장으로 C-m 켬 해시로 쓴다.
- 층 E/N과 기준 통과는 **C-m 켬 기준 줄 V0($o$)**로 정한다(판 8 6.3, 처리 전 공변량).
- 5단계 순서(판 8 7.3 1~5 그대로): 층별 기회 → $n_E$ < 16이면 합침 → 합친 뒤 $n_N$ < 200이면 판정 불가 → A/A 점검(E 먼저, 그 뒤 N) → $k$. 판 9에서는 이 순서의 결과가 7.5에 숫자로 봉인돼 있고, 5단계는 같은 결과가 나오는지 보는 동일성 시험이다(12.1).
- 2차 별칭(8단계 뒤, 판정 계산 전): 판 8 7.3 그대로. VBN 단위 해시가 census 처리 줄 해시와 같으면 본 단위 별칭, 수에서 빼고 기록. 그 뒤 G′ 안 병합(6.2 (가)(라)(마)).
- "해당 없음"·판정 불가는 판 8 7.3 300행 그대로다.

### 7.4 V0 A/A 바닥(짝 규칙)
- 문안(`stats_impl_check` 4절 초안 기반)
  > 5단계 A/A 짝은 기준 통과 슬롯마다 기준 V0($o$)와 같은 형상 첫 후보 V0($o''$) 하나다. 짝의 층은 기준 V0($o$)의 층이다(후보 자신의 층은 `candidate_layer`로 기록만 한다). 두 줄의 `commands_sha256`이 같으면 그 짝은 A/A 기회가 아니다. 제외하고 `same_hash`로 기록하며, 다음 후보로 넘어가지 않는다. $n_{AA}$ = 기준 통과 슬롯 − `same_hash` 슬롯. 제외해도 그 슬롯의 처리 판정 단위는 그대로 판정한다. 후보 줄이 없으면(`candidate_not_run`) 판정 불가이며 기회 없음으로 읽지 않는다.
- 항목: C-J (i) 항목 전부(6.5 J7 닫힌 목록 적용).
- 멈춤 규칙은 판 8 7.4 그대로다(N CP95 > 0.025면 멈춤, $n_{AA,N}$ = 0이면 멈춤, E 실패 ≥ 2면 멈춤, $n_{AA,E}$ = 0이면 E를 N에 합침). 판 9에서는 7.5 측정값에서 어느 것도 걸리지 않는다. 결정적 하네스에서 키·경로가 같으므로 5단계 재생에서 이 관문들은 0 아니면 1이다(12.1 동일성 항목).
- `same_hash` 비율이 5 %를 넘으면 바닥이 갈라지는 짝에만 대표된다는 점을 공개한다(측정 0).
- 공개: A/A는 처리 팔 귀무 바닥의 하한이다. 참 처리 귀무 바닥이 A/A의 r배일 때의 거짓 실패는 7.5 표다.

### 7.5 봉인값(예상 수 등록부 ①, 같은 경로 건식 실행)
`stats_register/report.md` 4절 문안(글자 그대로; sha `411e7b14…`)

> **7.5 봉인값(예상 수 등록부 ①, 같은 경로 건식 실행).** 판 9 5단계 V0 A/A는 봉인 전에 판정 커밋 T9′ `c79b009a`(`stage5 --rule-set ed9 --design-reading`)로 실행 커밋 C9′ `15d3a4a4`의 R3b 켬 줄을 세어 정한다. R4 출력 `r3_runs\r4_c79b009a\ho_k_selection.json`(sha256 `65617f1c…`), 입력 sha는 그 파일 `inputs`에 있다. 슬롯 339(첫 별칭 0, 식별 결함 0, 짝 규칙 `base_layer_first`, 모든 슬롯 기준 통과).
> - 층 N: n_N 312, n_AA,N 312, x_AA,N 0, same_hash 0, CP95 0.00956(≤ 0.025, 통과).
>   - k_N은 x_AA 0과 n_AA 312를 고정한 Jeffreys 예측 식(α 0.025)으로 8단계의 N 단위 수 n_N,8에서 정한다.
>   - n_N,8이 214~331이면 k_N = 3, 213 이하면 2다(5단계 n 312에서 3).
>   - MDE80 1.76 %p(n 312, 독립 단위, 이항). 귀무 기대 실패 수 0.50(Jeffreys 평균 × n).
> - 층 E: n_E 27, n_AA,E 27, x_AA,E 0, same_hash 0, 합치지 않음.
>   - k_E = 1(고정, 실패 ≥ 2이면 E 실패). MDE80 10.69 %p. 귀무 기대 실패 수 0.48.
>   - E의 A/A 바닥 CP95 상한은 0.105다. Jeffreys 예측 거짓 실패는 E 11.2 %, G′ 결합 13.2 %다(공개, Q-1).
> - CP 관문의 뜻: x_N ≤ 3 ⇔ MDE80(바닥 기준) ≤ 3.4 %p. 측정값 x_N 0에서 관문은 멈추지 않는다.
> - 기록(판정 아님): J7 닫힌 목록 플립 N 10/312, E 0/27. 판 8 정의였다면 x_N 10, CP95 0.054로 멈췄다. 층 엇갈림 시도 E 12, N 13. J11 입력 없음 339.
> - **5단계는 동일성 시험이다.** 같은 커밋·같은 인터프리터 호출로 같은 줄을 재생해 `commands_sha256`이 모두 같고, 다시 센 층별 n·n_AA·x_AA·same_hash·첫 별칭이 위 값과 같아야 한다. 하나라도 다르면 구현 결함으로 멈추며, 다시 센 값으로 k를 바꾸지 않는다.
> - 이 값은 V0 A/A를 본 뒤에 적었다(처리 팔 미실행). 판 9 공개 항목이다.

- 문안 안의 "Q-1"은 `stats_register` 확인 필요 Q-1(사용자 결정 2026-11-28: $k_E$ 1 고정 유지, 공개)이다.
- k 식의 기준: 판정 도구가 8단계에서 동결 $x_{AA}$·$n_{AA}$로 새 $n_N$에서 $k_N$을 다시 계산한다(T9′ `jp3_ed8_rules.py` 682행 docstring, 721~722행). 문면 구간(214~331 → 3, ≤ 213 → 2)은 이 계산과 같다(`stats_register` 민감도: 150~213 → 2, 214~331 → 3, 332~339 → 4; $n_{N,8}$ ≤ 312라 4는 나오지 않는다).
- 참 처리 귀무 바닥에 따른 거짓 실패(`stats_register` 2절, 해석식, 층 사이 독립)

| 참 처리 귀무 바닥 | r 1: N / E / 결합 | r 2 결합 | r 3 결합 |
|---|---|---|---|
| 0.1 % | 0.03 % / 0.03 % / 0.06 % | 0.52 % | 1.8 % |
| 0.2 % | 0.38 % / 0.14 % / 0.52 % | 4.3 % | 13.0 % |
| 0.5 % | 7.3 % / 0.8 % / 8.0 % | 39.8 % | 70.8 % |
| 1.0 % | 38.0 % / 3.0 % / 39.8 % | 88.5 % | 98.8 % |
| Jeffreys 예측(r = 1) | 2.19 % / 11.24 % / 13.19 % | – | – |

- 예측 문장(기록, P9-13): 층별 귀무 기대 실패 수 N 0.50, E 0.48(Jeffreys 평균 × n). 판 8의 `<S8C_HO_PREDICTION>` 꼴 빈 자리는 판 9에 없다.

### 7.6 판정(8단계)
- 층별 실패 병합 단위 수 ≤ k(N: 7.5 식, E: 1). 항목 C-J (i)(6.5 적용), U832 셈. 전 줄 FAULT 0, J-P3 침범 0(두 경로).
- 입력: 처리 줄 `ed9_keys --jobs-file heldout_g_ed8.json`(339), V0 줄 = 5단계 재생 줄, census 처리 줄(2차 별칭), `--selection` = 5단계 T9″ 출력 `ho_k_selection.json`(sha `<S9C_HO_K_SELECTION_SHA256>`).
- G′는 이 판에서 한 번만 쓴다.
- 비용(추정): 8단계 VBN 339회 약 0.8 h(판 8 7.6).

## 8. T-JR-12a, T-JR-12b
- 정의는 판 8 8절 그대로다(12a VBN 대 VBN0, 12b VBKN·VBKN0, P-pred seed 20261125, $n_{par}$ 20000 × $n_{rep}$ 10, b4 B안, 입력 바닥 VBKN0 b1·b2, 12b 센서 잡음 seed 50~53). 두 팔 모두 C-m 켬이다.
- **실행·판정 경로 공백(Q9-1)**: C9′ r79 경로에는 C-m 스위치가 없고, T9′ 12a·12b 판정 경로의 ed9 연결도 확인하지 않았다. Q9-1 결정 전에는 9·10단계를 시작하지 않는다.
- 충돌 스캔 범위: 판 8 8절 목록 + 판 8 4·5단계 출력(`j9_runs/56849248/` 전부, **4단계 p815 r79 줄 포함**, 판 8 종료 4.6) + 판 9 R3 출력(`ed9_design/r3_runs/`) + 판 9 4~8단계 출력. **이 단계가 만들 12b 출력 폴더는 스캔에서 뺀다.** 블라인드 경로는 스캔 전에 접두로 뺀다.
- 12b와 P8-14 사례의 겹침: 판 8 8절 그대로(4사례 기록).

## 9. J-P3와 두 경로

### 9.1 범위
- 정의는 판 7 3.5·6.1 그대로다(③ rev 7, 조건 행 0 = 판정 불가, head-only = `head_only` 기록 상태). 판정 행 수는 판정 때 T4h로 센다.
- 경로 2 범위: census J-P3 판정 집합(C-J 388, C-S 판정 4설정 184, C-D 24, C-G 171), 사례 재생(P9-2), G′(339), 12a·12b. census·P9-2 경로 2는 S9-C 전에 끝낸다.
- 경로 2 작성자는 경로 1 코드·출력·브랜치·blob과 감사가 인용한 경로 1 줄을 열지 않는다(Read·Grep·Glob·import 모두). 금지 목록은 부록 C다.
- 경로 2에는 이 문서를 통째로 넘기지 않는다(경로 1 코드 줄을 인용한다). 9.2의 [정의] 문장과 판 8 9절 333행의 넘김 문장만 메인이 원천에서 글자 그대로 옮긴다.

### 9.2 넘길 [정의] 문장(이 판에서 새로 정함)
| # | [정의] 문장 | 출처 |
|---|---|---|
| [정의 E9-P2-1] | "G′ 단위는 (원천, 슬롯)으로 식별한다. 슬롯 이름만으로 식별하지 않는다." | 이 문서 7.1(판 8 종료 4.2) |
| [정의 E9-P2-2] | "판 9 처리 줄의 태그는 VBN 계열 `final_C4G2_P3X_LAS_K1_LSB_CM_ED8`, VBN0 계열 `final_C4G2_LAS_K1_LSB_CM_ED8`이다. ③ 판별은 태그에서 `_ED8`·`_CM`·`_TCL`·`_LSB`를 뗀 기준 태그로 하며, VBN 계열은 rev 7, VBN0 계열은 ③ 없음이다." | 이 문서 3.3 |
| [정의 E9-P2-3] | "판 9 J-P3 판정 집합은 census C-J 388, C-S 판정 4설정 184, C-D 24, C-G 171, 사례 재생 E·F × {VBN, LSN1~4} 10줄, G′ 339다. 모두 C-m 켬 줄이다." | 이 문서 5.1·7.1·12 P9-2 |
| [정의 P8-2-1]·[정의 P8-2-2] | 판 8 4단계 판정서 6.1 표 그대로(원천 문서 두 개에서 메인이 직접 옮김) | 판 7 정오 1 108행, 판 8 규칙 363행 |

### 9.3 대조(정의 변경과 경로 2)
| 판 9 변경 | J-P3 정의에 닿나 | 처리 |
|---|---|---|
| C-m(제어기) | 정의는 아니고 처리 줄 내용이 바뀐다 | [정의] 없음. 판정 집합은 켬 줄([정의 E9-P2-3]) |
| 태그 `_CM` | ③ 판별 입력이 바뀐다 | [정의 E9-P2-2] 더함 |
| 슬롯 키 | G′ 단위 식별 | [정의 E9-P2-1] 더함 |
| J7 닫힌 목록, A/A 짝 규칙, k 봉인, census V0 기준 | J-P3와 무관 | 더하지 않음 |
- "경로 2 넘김은 바뀌지 않는다"는 쓰지 않는다. 위 세 문장이 더해진다.

## 10. 상태 순서·판정 불가·판정과 기록
- 상태 순서: 판정 실패 > `setting_defect` > `not_judgeable` > 통과. 판정 행 0 = 판정 불가(통과 아님).
- 도구 상태 이름: 판정 도구 `status` ∈ {`pass`, `failed`, `setting_defect`, `not_judgeable`}, 5단계 선택 `frozen`/`stop`, 대조 도구 `compare_identity` ∈ {`identical`, `as_expected`, `differs`, `not_judgeable`}(결합 순서 `differs` ≻ `not_judgeable` ≻ `as_expected` ≻ `identical`, `compare_identity.py` 287~293행, 감사 report_2). 층 단위 "해당 없음"은 단계 상태 순서에 들지 않는 기록이다.

| 항목 | 구분 |
|---|---|
| 4단계 P9-1·P9-2·P9-4·P9-10·P9-11·l1ref, 5단계 동일성(P9-S5), census C-J (i)~(iii)·C-S 판정 4설정·C-D J-P3a·FAULT·C-G, G′, 12a, 12b, J-P3, 정체성(태그·`d1_settings`·배치), 층 입력, census V0 재실행 개수·키 | 판정 |
| P9-D1-1~3, 끔 쌍둥이 대조(c3·c4·c5), P9-D1-5 | 봉인 전 확인값(봉인 전에 결과가 정해짐, 재현만 확인) |
| P9-D1-4, P9-D1-6, C-S 기록 6설정, C-D VBNslow, 교착 서명, 병합·별칭 구성원, A/A 세부(`aa_breakdown`·ITEM_GROUPS 겹침·배타 칸), J7 닫힌 목록 플립 칸, `same_hash`, 층 엇갈림 시도, 3.5 기록 키, L-2 면제 기록, 선택 사용 키 칸, 12b 4사례 기록, R3c ③ trace 분기·비 | 기록 |
- ITEM_GROUPS(기록): FAULT = J7 새 `FAULT_*` 또는 후보 `final`이 `fault`로 시작하는 J4, 끝 상태(비 FAULT) = 나머지 J4, J7 목록 밖 WARN, 연속 = J2·J3·J5·J6·J10(+ J8 계수형), 목록 경고, 기타 = J1·J9·J11. 배타 귀속은 FAULT ≻ 목록 밖 WARN ≻ 끝 상태 ≻ 연속 ≻ 목록 경고만 ≻ 기타다(`stats_impl_check` 2, T9′ 3절).
- 기록 실패(닫힌 목록): (1) 3.3·3.5 기록 키와 판 8 3.3·3.5·3.7·3.8 기록 키 결측, (2) 별칭·병합 구성원 기록 결측, (3) 교착 서명 계산 실패, (4) R3c ③ trace 칸 결측. 판정 상태를 바꾸지 않고 판정서에 적는다. 목록 밖 문제는 입력 결함(`setting_defect`)이다.
- 계산되지 않은 판정 항목(조기 반환, 판정 행 0, 키·필드 결측)은 판정 불가다(0으로 읽지 않음).
- 끔 쌍둥이 줄(`ed9_*_off`)은 어떤 셈(A/A, C-S, C-J, G′)에도 쓰지 않는다. ed9 규칙 집합은 `d1_settings`가 없는 줄과 다른 배치의 사이드카를 거부한다(`impl_report_2` 3절 시험).
- 종합 표기(초안, Q9-3): 결과 판정이 모두 통과해도 조건 없는 "판 9 합격"은 쓰지 않는다. "판 9 결과 판정 통과. 판 8 4단계 P8-5 판정 불가 제한 승계, census C-D·C-G V0 기준은 분석 근거"로 적는다.

## 11. 실행·판정 커밋
### 11.1 C9′(실행 커밋, 봉인 전 고정)
- `15d3a4a4f0d3244c242e98856d2228160d090b2d`, worktree `.claude/worktrees/ed9-c9b`(잠김). 모든 판 9 실행(4·5·6·8단계와 Q9-1이 정하는 12a·12b)은 이 커밋에서 한다.
- 실행 조건: dynamics-dev `python.exe -I -B` 직접 호출, 0xFFFF·worker 8(판 8 5단계와 R3과 같음), 러너 `.done` 형식은 `step_r3.ps1` 꼴(commit·HEAD·clean·exit). 단계 끝마다 `key_presence --absent-key error --key controller_tag --key commands_sha256 --key d1_settings` 종료 0.

### 11.2 T9″(판정 커밋)
- T9′ `c79b009a`의 자식이다. **바꾸는 것은 `ED9_SPEC_SHA256`(`jp3_ed8_judge.py` 267행) 하나**다. 봉인 파일 이름이 `jp3_remedy_spec_v9_rules.md`가 아니면 `ED9_RULE_DOCUMENT`(271행)도 바꾼다(두 상수).
- 범위 확인: `git diff`·`baseline_check.py blobs --rev c79b009a --rev <T9″>`로 바뀐 것이 이 상수뿐인지 본다. 실행 경로 모듈은 C9′와 바이트가 같다(T9′ M-6 (a)·(b) 시험).
- **R4 재현 조건(P9-11)**: T9″에서 R3b 입력(R4와 같은 5파일·`.done`)으로 `stage5 --rule-set ed9`를 `--design-reading` 없이 돌린다. 출력은 R4(`65617f1c…`)와 다음 키를 빼고 모두 같아야 한다: `spec_sha256`, `design_reading`, `rule`, `judge_code`, `command`. `status`는 `frozen`이어야 한다. 다르면 3단계 관문 실패다.
- Q9-1에서 4단계 관문·12a·12b 판정에 도구 변경이 필요하다고 정하면, 그 변경은 "상수만" 원칙의 예외이고 따로 감사한다.

### 11.3 S9-C에 넣을 것
`<S9C_JUDGE_COMMIT>`, `<S9C_STAGE4_REPORT_SHA256>`, `<S9C_STAGE5_IDENTITY_SHA256>`, `<S9C_HO_K_SELECTION_SHA256>`(5단계 T9″ 출력), `<S9C_V0_RUN_SUMS_SHA256>`(5단계 실행 출력 목록), `<S9C_CENSUS_REPORT_SHA256>`, `<S9C_CENSUS_OUTPUT_SUMS_SHA256>`, `<S9C_CENSUS_P2_SHA256>`, `<S9C_CASES_P2_SHA256>`.
- k·예측 문장은 S9-R에 숫자로 봉인돼 있어 S9-C 자리가 없다.

## 12. 사전 예측과 멈춤 조건
| # | 예측 | 구분 | 멈춤 |
|---|---|---|---|
| P9-0 | C-m 끔 C9′ = C8 비트 동일. 봉인 전 확인값: c1(5단계 V0 1356줄) identical, c4(census V0 100줄 ↔ 저장 main.jsonl) identical, c6a·b·c(진단 7·34·20줄) identical, T9′ M-6 (b)(실행 경로 변경 5파일). 4단계에서는 재인용만 한다(재실행 여부 Q9-2) | 봉인 전 확인값 | 4단계 재인용 때 sha 불일치 |
| P9-1 | `ed9_t8`(44 run): 대체 없는 VBN 줄 = VBN0 해시. 예상 판정 쌍 22, differing 0(③ 판 8 4단계 C8 관측; C-m이 궤적을 바꾸면 대체 없는 쌍이 줄 수 있음). 판정 쌍 0 = 판정 불가 | 판정(관문) | 다르면 멈춤. 도구 Q9-1 |
| P9-2 | `ed9_cases`: 사례 재생 E·F × {VBN, LSN1~4} 10줄 J-P3 판정 키 0, 두 경로. 예상 판정 행 10, 조건 판정 줄 10(③ 판 8 4단계 C8). 판정 행 0 = 판정 불가 | 판정(관문) | > 0. 도구 Q9-1 |
| P9-4 | 단위 시험 전부. 기준선은 판 8 P8-4 규칙 기준선 목록(`7fce20f4…`)과 같은 방식(worktree_tests, main 자료), 대상 T9″. `test_ed9_*`·`test_two_pressure_d1_median`은 핵심 패턴(skip 0) | 판정(관문) | 새 실패·핵심 미통과·새 건너뜀 |
| P9-10 | 키 파일 sha가 C9′ 상수와 같다(3.4) | 판정(관문) | 다르면 멈춤 |
| P9-11 | T9″ 범위(11.2)와 R4 재현 | 판정(관문) | 범위 밖 변경, 재현 불일치 |
| P9-12 | census 관문(5절) | 판정(관문) | 실패면 S9-C 안 함 |
| P9-13 | G′ 예측 문장(7.5: N 0.50, E 0.48) | 기록 | – |
| P9-S5 | 5단계 해시 재생 동일성(12.1) | 판정(관문) | 12.1 |
| l1ref | L1 기준 정체성(판 7 정오 1 1-9). 예상 L1_VBN0 167, L1_VBN 167, L1a_VBN0 102, L1a_VBN 102(③ 판 8 C8). r79 경로 | 판정(관문) | Q9-1 |
| P9-D1-1 | 스위치 끔 V0 = 저장 C8 줄 비트 동일(`commands_sha256`, `final_phase`, WARN/FAULT 집합, 태그 끔). c1 1356/0, c4 100/0, c6a 7/0, c6b 34/0, c6c 20/0 | 봉인 전 확인값 | 5단계 재생에서 끔 배치는 돌지 않는다(재현은 P9-S5의 켬 줄) |
| P9-D1-2 | 스위치 켬: 끔 줄에 D1_step 사유가 없는 줄은 비트 동일, 바뀐 줄은 허용 집합(S) 안. c2 1356줄 differing 8 = 허용 8(S 밖 0), c5 100/0(S 0), c3 7/0(끔 쌍둥이 스캔 7줄·오류 0·D1_step 0 → 허용 집합 빈 집합), c7 59줄 differing 9 = 허용 9 | 봉인 전 확인값 | – |
| P9-D1-3 | 허용 줄은 모두 바뀐다(`allowed_unchanged` 0): c2 0, c7 0. R3c 9 job은 같은 결정 주기에 `imu_residual_median` 사유로 바뀐다 | 봉인 전 확인값 | – |
| P9-D1-4 | 바뀐 8줄(5단계 V0)의 결정 뒤 궤적: 기록. R4에서 339슬롯 모두 기준 통과(저장 기준 실패 3슬롯이 켬에서 통과, 모두 E) | 기록 | 새 FAULT·비 ready는 보고, 멈추지 않음 |
| P9-D1-5 | 지속 도약 ±100·±150 bar 기록 재생(R2 에피소드 192, 개루프)에서 **행 = 도약 × 주기 종류(과도·조용), 구간 합침**마다 C-m ≥ D1′, 조용한 주기 C-m 100 %. 같으면 통과, 후보 0이면 해당 없음. 측정 8행 모두 통과(`stats_register` 5.1). bases_liftoff late·tail은 증거 행, k0~k2는 항등 칸(증거 아님), bases_phase는 판 9 실행 조건 밖 공개 행(빼지 않음) | 봉인 전 확인값(등록부 ②) | 판정 단계에서는 CSV sha 재현만 본다(`ml_inject_cm_bands_ev.csv` `4d73ab49…`, `ml_inject_cm_runs_ev.csv` `6dcb58ce…`, provenance `70f4832d…`) |
| P9-D1-6 | C0 대비 손실(= C0 − C-m, ≥ 0)을 **구간별**(k0·k1·k2·late·tail)로 기록. 등록값 기준 시각 = 크롤러 이탈(에피소드 판정 주기는 모두 tail: −150 0.10, −100 0.56, +100 0.69, +150 0 %p). 기록 칸 사건 기준 구간: +100 bar k2 7.55 %p(4/53)가 표지 3 %p를 넘는다(부록 D) | 기록(표지 3 %p) | 넘어도 멈추지 않음, 공개 |
- 판 8 P8 관문의 승계(Q9-2 권고안): P8-0·P8-4·P8-5·P8-6·P8-8·P8-10·P8-11·P8-15·P8-16의 판 8 4단계 결과(C8, C-m 끔)는 C-m 끔 C9′에 그대로 이어받는다(P9-0). PSW·H3′·L-2 코드는 C9′에서 바뀌지 않았다. **P8-5 판정 불가 제한**(판 8 4단계 판정서 2.2)은 판 9에도 그대로 남는다. 판 8 P8-2는 P9-2(C-m 켬, 두 경로)로 대체한다.

### 12.1 5단계 해시 재생 동일성(P9-S5) 구현 명세
| 칸 | 내용 |
|---|---|
| 범위 | C9′ `ed9-c9b`에서 `ed9_heldout_v0`(678), `ed9_heldout_aa2`(339), `ed9_heldout_aa3`(339), `ed9_heldout_same_shape`(7), `ed9_census_v0`(100) = **1463 run**. 앞 넷은 `--jobs-file heldout_g_ed8.json`, 마지막은 없음. 끔 쌍둥이는 돌지 않는다 |
| 실행 조건 | 11.1과 같음(R3b와 같은 커밋·인터프리터 호출·0xFFFF·worker 8). 출력 `j9_runs/15d3a4a4/s5_<배치>_a1/` |
| 기준선 | R3b 출력 `ed9_design/r3_runs/r3b_on_15d3a4a4/` 다섯 jsonl과 `.done`(폴더 SUMS `a9ee60e0…` 안의 sha), R4 `ho_k_selection.json` `65617f1c…` |
| 판정 명령 순서 | (1) 다섯 `.done` `step_check`(commit C9′, exit 0, clean)와 `key_presence --absent-key error`(위 키) → (2) `compare_identity --stored <R3b 5파일> --new <5단계 5파일> --with-d1-reasons`: 기대 `identical`, 비교 1463, 누락·여분 0. 태그·`d1_settings`도 같아야 한다(Y9-1) → (3) T9″ `stage5 --rule-set ed9`(`--design-reading` 없음)를 5단계 앞 넷 줄로 → (4) Y9-1 대조 도구: (3) 출력과 R4 출력이 11.2의 제외 키와 `inputs`를 빼고 모두 같다(`status` frozen, `layers.*.{n, n_aa, x_aa, cp95, k, mde80}`, `aa_summary.*.same_hash_slots`, `first_aliases`, `identity_defects`, `slot_layers`, `aa_pairs`, `aa_breakdown` 포함). `inputs`는 v0 줄 job 집합만 같아야 한다 |
| 기대 산출물 | (2) 보고 json, (3) `ho_k_selection.json`(S9-C sha), (4) 대조 보고 json, 단계 `.done` |
| 선행 조건 | S9-R 봉인 커밋, T9″ 커밋과 3단계 감사 차단 0, P9-11 통과, 4단계 통과(Q9-1·Q9-2 결정 포함) |
| 멈춤·종료 코드 | (2) `differs`(종료 1) = 구현 결함 멈춤, `not_judgeable`(종료 2) = 판정 불가 멈춤. (3) `status` ≠ `frozen` 또는 (4) 불일치 = 구현 결함 멈춤. 다시 센 값으로 k를 바꾸지 않는다 |
| 위치 | 4단계 뒤, 6단계(census) 앞. 6단계 C-J·C-S V0 기준과 8단계 V0 줄은 이 출력이다 |

## 13. 공개 항목(판정서에 옮김)

### 13.0 오염 보고(O 목록)
| # | 누가·때 | 내용 | 처리 |
|---|---|---|---|
| O9-1 | 이 판 설계 전체 | 머리말 "본 것" 목록 전부 | 판정서에 공개. G′는 VBN 처리 결과만 미관측 |
| O9-2 | D1″ C-m 선택 | 판 8 5단계 결과·진단 1·2 trace 재생(가짜 FAULT 21 다리-주기)과 주입 재생을 보고 C-d를 버리고 C-m을 골랐다 | [오염 후] |
| O9-3 | J7 닫힌 목록 | 판 8 5단계에서 뒤집힌 `GYRO_MISSING` 8건을 보고 목록을 정했다. 범위를 모든 J7 비교로 넓힌 것은 stats 해석식과 판 8 출력 재판정 스모크 건수를 본 뒤다 | [오염 후] |
| O9-4 | A/A 짝 규칙 | 판 8 5단계의 층 검열(FAULT 줄 구조상 N)과 형상 짝 실패 분포(같은 형상 309/10, 거친 쪽 10/1)를 보고 기준 층 고정·같은 형상 한정·같은 해시 제외를 정했다 | [오염 후] |
| O9-5 | k 봉인 | R4 V0 A/A 값을 본 뒤 k를 숫자로 적었고, 사용자는 값을 본 뒤 $k_E$ 1 고정과 $k_N$ 식 문면을 정했다. 처리 팔은 미실행 | [오염 후] |
| O9-6 | P9-D1-5 행 정의 | 하네스 구간별 행에서 C-m − D1′이 음수인 칸(+100 k1 −79.5 %p 등)을 본 뒤 "구간 합침" 행 정의를 골랐다(명세 219.2 (d) 정의와 같음). bases_phase 결손을 본 뒤에도 그 행을 남겼다 | [오염 후] |
| O9-7 | P9-D1-6 | 3 %p 표지는 하네스 late −100 bar 2.41 %p를 본 뒤 정했다. 사건 기준 칸은 ML 결과(모든 판정 주기가 tail)를 본 뒤 더했다 | [오염 후] |
| O9-8 | C-m 유효 기준 | bases_phase 발견(R2) 뒤 LOC 확정·soil 켬 기준과 soil 관문을 정했다 | [오염 후] |
| O9-9 | census V0 기준·격자 재사용 | R1 스캔 S(5단계 8, census 0, 격자 0)를 본 뒤 정했다 | [오염 후] |
| O9-10 | 끔 쌍둥이 관문 | 설계는 R3 전, 값(c1~c9)은 R3 뒤 봉인 전 확인값으로 적었다 | 공개 |
| O9-11 | G′ 키 재사용 | V0·A/A 쪽은 판 8에서 본 자료다(사용자 결정) | 공개 |
| O9-12 | control D1″ 검토(control-expert) | Glob `path` = `j_p3_cause`(패턴 `ed9_design/**`). 결과 루트 `j9_runs`를 품은 상위 폴더를 범위로 쓴 규칙 위반이다(블라인드 목록은 비어 있었음). 자기 폴더 출력을 지우고 다시 만들었다(`control_d1_rule/report.md` 9절) | 공개 |
| O9-13 | python 구현 1차 | 판 8 4·5단계 판정서 6·7절(경로 2 금지 자료)을 읽어 판 9 경로 1 작성자가 됐다. Glob으로 `j9_runs/56849248/ho_*_a1/*.jsonl`·`judge_7ea78232_s5/*`·`ho_*.done` 이름을 보았다. 값 없는 probe로 ho_* jsonl의 키 경로·가린 이름 꼴·건수를 냈다. 스모크 판정 출력 `judge_smoke_320a1f64`(슬롯별 A/A 담김)를 만들었다(화면에는 건수만). R1·R2 자기 출력을 지우고 다시 만들었다(`impl_report.md` 공개) | 공개 |
| O9-14 | stats 구현 1차 확인 | Glob 1회를 `ed8_design`에 재귀로 썼다(`*rules*.md`). `spec_drafts`·`audit_preseal` 파일 이름 6개가 보였다(`stats_impl_check/report.md` 14행) | 공개 |
| O9-15 | control C-m 스위치 검토 | 진단 job 파일 `diag_jobs.json`의 `stored` 칸(저장 줄 해시·위상)을 읽으며 보았다(`control_cm_switch/report.md` 8절) | 공개 |
| O9-16 | python 구현 2차 | **Bash 파이프 1회**(`git worktree list --porcelain \| grep -A2 ed9-`, 규칙 위반, 출력은 worktree 정보뿐). 스모크 `judge_smoke_2deb5fd7`. `compare_identity.py` 1차판을 메인 SUMS 뒤 같은 경로에서 고쳐 SUMS가 낡았다(`impl_report_2.md` 공개) | 공개 |
| O9-17 | verif R3 실행 전 감사 | main.jsonl V0 100줄 `key_presence`(값 없음), 저장 진단 jsonl 4개의 키·줄 수·태그 서로 다른 값 수, `r3c_jobs.json` 설정 분포 | 공개 |
| O9-18 | stats R3 전 확인 | 지시 입력 `impl_report_2.md` 154행이 인용한 `scan_d1_step.json` `stored_grid_v0` 값과 sha를 읽다가 보았다. 계산에는 쓰지 않았다(`stats_r3_check/report.md` 오염 보고) | [오염 후] |
| O9-19 | control R3 전 확인 | Bash git 조회 3회(파이프 없음). 잠긴 `ed9-t9` 판정 코드를 읽었다. 진단 trace를 스크립트로 셌다(`control_r3_check/report.md` 공개) | 공개 |
| O9-20 | python 구현 3차 | **Bash 파이프 1회**(`git status --porcelain --ignored \| wc -l`, 규칙 위반). Grep `metrics(`가 `04_scripts` 전체 `*.py`를 훑었다(코드만). Glob으로 `j9_runs\56849248\` 바로 아래 `ho_*`와 `ho_v0_a1\*.jsonl` 이름을 보았다. `ml_inject_cm_bands.py` 수정 전 사본을 남기지 못했다(옛 sha `364a7672…`, transcript 재생으로 정확 복원 가능, 감사 report_2) | 공개 |
| O9-21 | verif R3 재감사 | 세션 subagent transcript의 `ml_inject_cm_bands.py` Write·Edit 입력 26회를 재생했다(sha 앞 8자만 출력). 저장 진단 jsonl의 `controller_tag` 줄 수를 셌다 | 공개 |
| O9-22 | 메인 R3 실행·감시 | 상태·사유·`.done` 정체성 필드와 `step_check` 표만 열었다(decision_log 835). 그 밖의 메인 행위(Bash 파이프·heredoc 수)는 메인이 `transcript_scope`로 세어 덧붙인다(메인 기입) | 공개 |
| O9-23 | stats 등록부 | R4 `ho_k_selection.json` 1~1616행(slot_layers, aa_pairs 앞부분)·3870~4177행을 Read했다(슬롯별 V0 A/A 값). c7의 바뀐 job 정체를 보았다. `ed9_design` 최상위 목록, `d1_prerun` 최상위 이름 필터, `r3_runs\cmp` Glob, `ed9-t9b\04_scripts` `*.py` Grep(`stats_register/report.md` 오염 보고) | 공개 |
| O9-24 | hydraulics 설계 입력 | 진단 2 `sweep_summary.csv`(V0 진단 결과)로 대리 모형을 맞췄다(교정, 독립 검증 아님) | 공개 |
| O9-25 | stats A/A·J7 설계 | 판 8 5단계 결과가 나온 뒤 호출됐고 공개 문서의 A/A 수치를 입력으로 썼다 | 공개 |
| O9-26 | 이 초안 작성(control-expert) | 13.1 "이 초안 작성의 공개" | 공개 |
| O9-27 | 사용자 결정(값 본 뒤) | R4 값과 등록부를 본 뒤 $k_E$·$k_N$ 문면을 정했다(decision_log 835) | 공개 |

### 13.1 이 초안 작성의 공개(실제 행위)
- **Read**: 판 8 규칙 전체, 판 8 종료 판정서 전체, decision_log 825~842행, ed9 설계 입력 8개 report 전체, 구현 보고 3개 전체, 감사 2개 전체, 판 8 4단계 판정서 42~121·336~374행, 5단계 판정서 309~364행, ML 에피소드 `ML10_ep0`의 `result.json`·`case.json`, `d1_prerun/scripts/ml_inject_cm.py`·`ml_inject_cm_bands.py` 전체, C9′ `two_pressure.py` 2020~2169행, T9′ `jp3_ed8_judge.py` 1960~2019행, `.claude/blind_paths.json`(빈 목록).
- **Grep**(경로·파일 지정): decision_log("판 9"), 4·5단계 판정서 머리글, C9′ `run_v5.py`·`c2.py`·`two_pressure.py`·`verdict_runs.py`(파일 지정), T9′ `coupled` 폴더 `jp3_ed8_*.py`, **C9′ `ed9-c9b\04_scripts` 폴더 자체(glob `*.py`, 파일 목록 모드, 패턴 `install_d1_median|d1_median|imu_residual_median_check`, 출력 .py 3개)** — 블라인드를 품지 않은 코드 폴더 전체 검색이다(O8-11 꼴), `ml_inject_cm_runs_ev.csv`·`ml_inject_cm_bands_ev.csv`(파일 지정, +100 k1·k2 행).
- **Glob**: `ed9_design\r3_runs\cmp`(`*.json`, 이름 13개).
- **스크립트가 읽은 것**(dynamics-dev `conda run … python -I -B`): `r3_runs/cmp/c1~c9.json`의 `status`만, R4의 등록부 인용 요약 키만(`control_rules_draft/r3_status_only.txt`). ML 배치 에피소드 3개의 npz·json(부록 D).
- **보고 인용으로 본 금지 자료 값**: `impl_report.md` 6절과 `impl_report_2.md` 154행이 인용한 `scan_d1_step.json` 건수(지시가 그 문장을 넣으라고 함). 파일 자체는 열지 않았다.
- **열지 않은 것**: `j9_runs\` 아래 전부, `r3_runs`의 출력 jsonl·`run_v5.log`, `judge_smoke_*`, `scan_d1_step.json`, P8-2 경로 2 자료, `stage5_aa_cause/`.
- **쓰기**: `ed9_design/control_rules_draft/`(스크립트 3, 출력 txt 3, `provenance.json`). scratchpad `control-ed9rules\`는 쓴 뒤 지웠다. 잠긴 worktree는 읽기만 했다(뒤 `status --porcelain --ignored` 0줄).
- Bash 파이프·heredoc을 쓰지 않았다. 프로세스를 종료하지 않았다. 병렬 실행은 없다.

### 13.2 공개 항목 목록
1. 머리말 공개 문단, O9-1~O9-27, O8·O7 이어받음.
2. C-m 선택과 근거(F9-3~F9-5), 둘째 비 정정(0.065 → 0.078), 고유 job 정정(61 → 59).
3. C-m은 판 9 V0에도 켜진다. 판 9 V0 = "v5 제어기 + C-m"이다. 판 9 결과를 C-m 없는 v5 제어기(논문 v5)에 그대로 옮기지 않는다.
4. census V0 기준의 비대칭(5.1): C-J·C-S 재생 켬 줄(실행 근거 c4·c5), C-D·C-G 저장 격자 끔(분석 근거만). 7.3 첫 별칭도 같은 분석 근거다.
5. J7 닫힌 목록(6.5)과 그 범위. 판 8 정의였다면 V0 A/A x_N 10으로 멈췄다(7.5 기록).
6. A/A 짝 규칙(7.4). 같은 해시 제외의 영향(측정 0).
7. k 숫자 봉인(7.5)과 예측 거짓 실패(E 11.2 %, 결합 13.2 %).
8. 5단계가 동일성 시험이라는 점: CP 관문은 결정적 하네스에서 0/1이다.
9. P9-D1-5 행 정의(구간 합침)와 여유: +100 bar는 하네스(+1.31 %p, [−0.87, +3.52], P(<0) 12 %)·ML(+2.41 %p, [−0.74, 5.04], P(<0) 5.8 %) 모두 구간이 0을 포함한다. 확인값은 통과다.
10. bases_phase(soil 끔) 결손: 판 9 실행 조건 밖이다. C-m을 프리셋 기본 켬으로 채택하기 전에는 soil 관문이 필요하다(3.1).
11. **사건 기준 +100 bar k2 손실 4/53의 기전**(부록 D 요약 문구)
    > 기록 칸(사건 기준 구간)에서 +100 bar k2의 C0 대비 손실 4/53(7.55 %p)은 C-m의 중앙값 기준이 사건 직후 한 주기 동안 사건 전 수준에 머물기 때문에 생겼다. 네 건 모두 패드 침하 사건(settle)에서, 사건 뒤 첫 10 Hz 표본(+0.1 s)부터 D1″ 잔차가 −18.6~−20.4 kN 옮겨 가 두 주기 이상 머문다. 이 이동의 대부분은 같은 순간의 압력 순 힘과 로드 축력 참값의 차이 변화(−18.5~−20.9 kN)다. 실 마찰 몫으로 읽힌다[추정]. +0.2 s 주기의 세 기준 가운데 둘(+0.0 s, −0.1 s)이 이동 전이라 중앙값은 사건 전 수준이다. 그래서 C-m의 둘째 통계량 = C0 통계량 + $(r_{j-1}-\mathrm{med}_j)$에서 음의 이동이 +100 bar 주입을 깎는다. 같은 주기 같은 다리의 큰 실제 헤드 계단(+54~+78 bar)이 문턱 $0.5\lvert\Delta p_h\rvert A_p$를 키운다. 네 건 모두 C0와 D1′는 검출했다. 그 칸에서 C-m 49/53은 D1′ 48/53 이상이다. 하네스 k1 손실(62.2 %p)과 대수는 같고(직전 표본 잔차가 중앙값보다 주입과 반대쪽에 있음) 원인이 다르다. 하네스는 들림 순간 한 표본의 시각 몫 이상값, ML은 두 주기 이상 머무는 압력-로드 축력 차이 이동이다. 구간 이름이 한 칸 어긋나는 것은 첫 변위 표본이 하네스에서는 k0, ML에서는 k1에 들기 때문이다. 이동이 이어지면 다음 주기부터 중앙값이 새 수준을 따라가므로 영향은 이동마다 한 주기다. 그 주기에 겹친 진짜 지속 도약은 D1″ 계단 규칙으로는 다시 후보가 되지 않는다. 받침은 다음 주기의 D1 범위·고착·전류와 F1이다(명세 219.2 (d)). 사건 기준 k1 칸의 C-m 43 < D1′ 49는 C-m이 아니라 C0(D1″) 자신의 결손이다. 그 칸에서는 C-m = C0다.
12. hydraulics 판단: 실기 시각 몫은 하네스보다 클 가능성이 크다(조건부). C-m은 한 표본 이상값은 견디지만 여러 표본에 걸친 정렬 오차는 덮지 못한다. M-8a~j는 제조사 질문 목록에 더했다(웹 조사 보류).
13. 판 8 4단계 결과 승계와 P8-5 판정 불가 제한 승계(12절 끝). 판 8 P8-2는 P9-2로 대체.
14. 판 8 13절 공개 항목 1~20 가운데 판 9에서도 참인 것(3~7, 11, 12, 14~17)은 그대로 이어받는다.
15. R3 측정 배치(순차 0xFFFF·worker 8)는 판 8 5단계와 같다. P·E 코어 비트 동일성은 실증하지 않았다.
16. T9″가 상수만 바뀐다는 원칙과, 4단계·12a·12b 도구 공백 때문에 생길 수 있는 예외(Q9-1).

## 14. 채울 자리
- 11.3 S9-C 목록과 머리말 설계 근거 표의 폴더 SUMS sha(메인 기입), O9-22의 메인 행위 수(메인 기입)뿐이다.
- k·예측 문장·seed는 채웠다(7.5, 7.2).

## 15. 확인 필요·결정
| # | 내용 | 상태 |
|---|---|---|
| Q9-1 | **4단계·12a·12b·l1ref 도구·경로 공백**(요청 밖 추가 1·2). 선택지: (a) T9″에 `cases`·`l1ref`·게이트 판정(t8)의 ed9 규칙 집합 연결을 더하고, C9″에 r79 경로 C-m 스위치를 더한다. "상수만"·실행 커밋 고정의 예외이고, C9″면 R3·R4 재현(5단계 동일성)부터 다시 한다. (b) P9-1·P9-2·l1ref는 판 8 결과(C-m 끔)를 이어받아 기록으로 두고, 12a·12b는 판 9에서 빼 다음 판으로 넘긴다. (c) 12a·12b를 두 팔 C-m 끔(판 8 구성)으로 돌린다(C-m은 두 팔 공통이라 상쇄된다는 가정, 공개). 권고: P9-2(경로 2 대기였던 P8-2)는 판 9에서 꼭 닫아야 하므로 (a)의 판정 도구 부분은 필요하다. r79 스위치는 12b를 판 9에 둘지와 함께 정한다 | **열림** |
| Q9-2 | 판 8 4단계 P8 관문 결과 승계(12절 끝 권고안)와 P8-5 판정 불가 제한 승계. 대안: P9-0을 판 8 P8-0 114줄 C9′ 재실행으로 판정(비용 미측정). 권고: 승계(PSW·H3′·L-2 코드 불변, C9′ 끔 = C8 근거 c1·c4·c6·M-6 (b)) | **열림** |
| Q9-3 | 종합 표기(10절 끝 초안) | **열림** |
| Q9-4 | 경로 2가 판정 대상 처리 줄(jsonl·T4h)을 입력으로 읽을지, 스스로 다시 돌릴지. 판 8 4단계 6절은 `impl_cases_a1/`(사례 실행 출력)을 금지 목록에 넣었다 | **열림** |
| Q9-5 | S9-C(7단계 기록 커밋)를 둘지. 판 9는 k가 S9-R에 봉인돼 있어 S9-C는 census 결과·5단계 출력 sha 고정용이다. 권고: 둔다 | **열림** |
| Q9-6 | C-m 둘째 비교 / 판 9 V0 재정의 / 논문 v5 비반영 | 닫힘(사용자 결정 2026-11-28) |
| Q9-7 | $k_E$ 1 고정, $k_N$ 식 문면 | 닫힘(사용자 결정, 값 본 뒤) |
| Q9-8 | J7 A 범위 = 모든 J7 비교, P9-D1-5 봉인 전 확인값·구간 합침, P9-D1-6 구간별 기록·사건 기준 칸, 끔 쌍둥이 관문 | 닫힘(사용자 결정 2026-11-28) |

## 16. 구현 과제(위임 필요: python-expert, 봉인 뒤 판정 전)
| # | 내용 |
|---|---|
| Y9-1 | 5단계 동일성 판정(12.1): `compare_identity`가 스위치 기대 없이 태그·`d1_settings`를 비교하는지 확인하고, 아니면 "같은 스위치" 모드를 더한다. `ho_k_selection` 두 개의 대조 도구(제외 키 11.2 + `inputs`, `inputs`는 job 집합만). T9″ 밖 커밋 고정 산출물로 둔다(T9″ 상수만 원칙) |
| Y9-2 | Q9-1 결정에 따른 `cases`·`l1ref`·게이트(t8)의 ed9 연결, r79 경로 스위치(정할 경우) |
| Y9-3 | `scan_d1_step_rows.py`: 줄 0 또는 오류 줄 > 0이면 종료 1(감사 report_2 R2-5) |
| Y9-4 | `ho_k_selection`에 `k_N_by_n` 기록 칸(선택, 감사 대조용) |
| Y9-5 | 판 9 단계 러너(4·5·6·8단계): `step_r3.ps1` 꼴, 머리 주석 정정, exit 2 의미 분리(감사 R2-9), `ed9_t8`의 `--p3-hash-source` 인자 |
| Y9-6 | (선택) `ml_inject_cm_bands.py` 옛 판 `364a7672…`를 transcript 재생으로 `scripts/history/`에 복원(감사 report_2 권고 5) |

## 부록 A. 이어받는 정의
| 항목 | 출처 | 비고 |
|---|---|---|
| 판 8 제어기 구성 3.1~3.8 | 판 8 규칙 3절 | 그대로(3.2) |
| census 판정 집합·문면 | 판 8 5.1·5.2 | J7 닫힌 목록만 더함 |
| 단위·병합·층·U832 | 판 8 6.1~6.4 | 그대로 |
| G′ 원천·2차 별칭·해당 없음 | 판 8 7.1·7.3 | 키 재사용, 슬롯 키 (원천, 슬롯) |
| A/A 멈춤 규칙 | 판 8 7.4 | 짝 규칙만 바뀜 |
| 12a·12b·P-pred | 판 8 8절, 판 7 6.4, 정오 1-1·1-3·1-13·1-20 | 두 팔 C-m 켬 |
| J-P3 정의·두 경로 | 판 8 9절, 판 7 3.5·6.1·11절, 정오 1 [정의 E7-P2-1·2] | [정의 E9-P2-1~3] 더함 |
| 판 8 부록 A 전부 | 판 8 규칙 446~458행 | 그대로 |
| 판 8 13절 공개 항목 | 판 8 규칙 379~399행 | 13.2 14 |

## 부록 B. 예상 수 등록부(모든 수 문턱 행)
출처 종류: ① 같은 경로 건식 실행, ② 같은 경로 저장 자료 재계산, ③ 다른 경로 근사, ④ 모형. 결정적 동일성 관문은 같은 경로면 도달 확률 1이다.

| 문턱·관문 | 세는 양 | 생성 경로 | 출처 | 예상(95 %) | 도달 확률 | 미달 때 |
|---|---|---|---|---|---|---|
| census 허용 수 6칸 0 | 칸별 실패 병합 단위 | C9′ `ed9_keys` 1043 vs V0 기준 | ④(판 8 5.3 이항) | 처리 팔 미실행이라 수 없음. 정지 예보 판 8 5.3 | 해당 없음(통과 문턱) | 실패면 S9-C 안 함 |
| census 판정 집합 388/460(184)/24/171 = 1043 | 키 줄 수 | `census_keys_ed8.json` `278b332f…` | ② | 1043 | 1 | 다르면 P9-10 실패 |
| census V0 재실행 100 | job 수·키 집합 | 5단계 `ed9_census_v0` | ①(R3 c4·c5 100) | 100 | 1 | `setting_defect` |
| G′ 슬롯 339 | 키 줄 수 = 기록 항목 수 | `heldout_g_ed8.json` | ②·①(R4 339) | 339 | 1 | 종료 3(기록 수 오류) |
| $n_{min}$ N 200 | 기준 통과 N 슬롯 | 5단계 | ①(R4 312) | 312 | 1 | 판정 불가 |
| $n_{min}$ E 16(합침) | 기준 통과 E 슬롯 | 5단계 | ①(R4 27) | 27 | 1(합치지 않음) | N에 합침 |
| N CP95 ≤ 0.025 | $x_{AA,N}$/$n_{AA,N}$ | 5단계 | ①(0/312, 0.00956) | 0.00956 | 1 | 멈춤(구현 결함) |
| $n_{AA,N}$ = 0 멈춤 | A/A 기회 N | 5단계 | ①(312) | 312 | 1 | 멈춤 |
| E A/A 실패 ≥ 2 멈춤 | $x_{AA,E}$ | 5단계 | ①(0) | 0 | 1 | 멈춤 |
| $n_{AA,E}$ = 0 합침 | A/A 기회 E | 5단계 | ①(27) | 27 | 1 | 합침 |
| same_hash | 같은 해시 짝 | 5단계 | ①(0) | 0 | 1 | 다르면 구현 결함 |
| 첫 별칭·식별 결함 | 건수 | 5단계 | ①(0, 0) | 0 | 1 | 같음 |
| $k_N$(식) | 8단계 N 단위 수 $n_{N,8}$ | 8단계(2차 별칭 뒤) | ①(x·n_AA) + ④(식) | $n_{N,8}$ ≤ 312, 2차 별칭 수는 모름[추정 작음] | – | 214~331 → 3, ≤ 213 → 2 |
| $k_E$ = 1 | E 실패 병합 단위 | 8단계 | 고정 | 예측 거짓 실패 11.2 %(④) | – | – |
| 귀무 기대 실패 수 | N 0.50, E 0.48 | 7.5 | ④(Jeffreys 평균 × n) | – | – | 기록 |
| P9-D1-1 | 비교 줄 수/다름 | R3a·R3c ↔ 저장 | ① | c1 1356/0, c4 100/0, c6 7·34·20/0 | 1 | 재인용 sha 불일치면 멈춤 |
| P9-D1-2·3 | 다름 = 허용, 허용 불변 0 | R3b·R3c | ① | c2 8/8·0, c5 0, c3 0(스캔 7줄·오류 0), c7 9/9·0 | 1 | – |
| c8·c9 | ③ ≡ ②, ② ≡ R3b 겹침 | R3c | ① | 59/0, 5/0 | 1 | c8 다르면 ③만 버림 |
| P9-S5(5단계 동일성) | 1463 run 해시·R4 값 | C9′ 재생 | ①(R3b) | 모두 같음 | 1 | 구현 결함 멈춤 |
| P9-D1-5 | 행별 C-m − D1′(≥ 0) | R2 기록 재생 | ② | 8행 통과, +100 과도 +14(+2.41 %p, [−0.74, 5.04]) | 확인값(재현 sha) | – |
| P9-D1-6 표지 3 %p | 구간별 손실 | R2 | ② | 등록값 ≤ 0.69 %p, 사건 기준 +100 k2 7.55 %p | – | 기록, 멈추지 않음 |
| P9-1 판정 쌍 | 대체 없는 VBN·VBN0 쌍 | C9′ `ed9_t8` | ③(판 8 C8 22) | 22 이하[추정] | 모름 | 0이면 판정 불가 |
| P9-2 판정 행 | J-P3 판정 행 | C9′ `ed9_cases` | ③(판 8 C8 10, 조건 줄 117) | 10 | 높음[추정] | 0이면 판정 불가 |
| P9-4 | 시험 수 | T9″ | ①(T9′ 33파일 1546 통과·31 skip, pychrono 없음) + ③(판 8 P8-4 9119) | 같음 | 1 | 새 실패면 멈춤 |
| l1ref | L1 줄 수 | r79 경로 | ③(판 8 167/167/102/102) | 같음 | Q9-1 | Q9-1 |
| 12b P-pred | 허용 수(P-pred) | r79 경로 | 판 7 6.4 그대로(④) | – | Q9-1 | Q9-1 |
| 판 8 P8-5 15 / P8-8 5 / P8-15 20 | 같은 쌍 수 | C8 | 판 8 결과(14/23, 6/23, 21/23) | 승계 기록 | – | P8-5 제한 승계 |
- 설계 상수(수 문턱 아님, 등록부 대상 아님): `max_step_Pa` 100 bar, $\rho$ 0.5, 중앙값 기준 3, `CRAWLER_CONTACT_N` 1000 N(R2 기준 시각, 가정), 판 8 PSW·H3′·L-2 상수.

## 부록 C. 경로 2 금지 목록
경로 2 작성자는 아래를 열지 않는다(Read·Grep 건수 모드·Glob·스캔·import 모두). 아래를 품은 상위 폴더(`j_p3_cause`, `ed9_design`, `ed8_design`, `j9_runs`, worktree 루트)는 검색 범위로 쓰지 않는다. 메인은 경로 2 시작 직전에 이 목록으로 `.claude/blind_paths.json`을 다시 채운다.
1. **판 8 4단계 판정서 6절 목록**(`stage4_judgement_ed8.md` 350~357행, 원문 그대로 이어받음)
2. **판 8 5단계 판정서 7절 목록**(`stage5_judgement_ed8.md` 343~358행, 원문 그대로 이어받음)
3. 판 8 종료 판정서 폴더 `ed8_design/ed8_closing/`, `ed8_design/audit_ed8_closing/`
4. 판 9 추가
   - `ed9_design/` 전체: 설계 입력·구현 보고(`d1_prerun/impl_report*.md`)·`d1_prerun/judge_smoke_320a1f64/`·`judge_smoke_2deb5fd7/`·`d1_prerun/scan_d1_step.json`·`d1_prerun/scripts/`(경로 1 정체성 도구 포함)·`d1_prerun/phase3_checks/`·감사 `audit_r3_prerun/`·R 실행 `r3_runs/`(R4 `r4_c79b009a/` 포함)·`stats_register/`·`control_cm_switch/`·`control_r3_check/`·`control_rules_draft/`(판정 도구 줄 인용·R4 값)
   - 판 9 경로 1 판정 코드: worktree `.claude/worktrees/ed9-impl`·`ed9-c9`·`ed9-c9b`·`ed9-t9`·`ed9-t9b`·`ed9-diag`와 T9″ worktree, 브랜치 `ed9-impl`·`ed9-diag`, 커밋 `320a1f64`·`2d843a33`·`b3dd2e9a`·`9ec94e7a`·`86121e8f`·`2deb5fd7`·`8e0bce46`·`15d3a4a4`·`c79b009a`·T9″의 판정 파일 blob(`jp3_ed8_judge.py`·`jp3_ed8_rules.py`·`jp3_ed8_gate_judge.py`·`test_ed9_judge_tool.py`)
   - 판 9 러너: `~/.claude/runners/outrigger-ed9-r3/`와 판 9 단계 러너, 그 사본
   - 판 9 단계 출력 가운데 경로 1 판정 출력과 A/A 결과: `j9_runs/15d3a4a4/` 아래 `judge_*`, 5단계 재생 폴더(`s5_*_a1/`)·`.done`·정체성 점검, 실행 출력 sha 목록·LOCAL_ONLY 목록·백업
   - 판 9 판정서·감사 폴더(생기는 대로)
5. 규칙 9:335 범주 전부(경로 1 코드·출력·브랜치·blob, 감사가 인용한 경로 1 줄, 판정 전 점검·구현 보고 폴더, 실행 출력 sha 목록·백업, 러너 사본). 위 목록에 없더라도 이 범주에 들면 열지 않는다.
- 판정 대상 처리 줄(census·cases·G′의 jsonl·T4h)을 경로 2 입력으로 허용할지는 Q9-4로 정한다.

## 부록 D. 사건 기준 +100 bar k2 손실 기전(F9-16)
- 입력: R2 `ml_inject_cm_runs_ev.csv`(`6dcb58ce…`)에서 `episodes, +100, transient, tail, k2` 행 26개(후보 53)를 보았다. 손실은 `ML10_ep0` 2, `ML18_ep3` 1, `ML21_ep1` 1이다. 같은 칸 합계는 C0 53, C-m 49, D1′ 48이다. 사건 기준 k1 칸은 C0 43, C-m 43, D1′ 49다(`ml_inject_cm_bands_ev.csv` 47·48행).
- 사건: 세 에피소드 모두 `settle`(패드 침하)이다. `ML10_ep0` FR 25.4 mm/0.212 s, `ML18_ep3` RR 18.8 mm/0.307 s, `ML21_ep1` FR 22.3 mm/0.396 s. 사건 시각은 10 Hz 표본 시각과 같다(64.000 s 등).
- 재생(`ml_inject_cm.py` 규칙 함수 import, `control_rules_draft/k2_loss_trace.txt`)

| 에피소드·다리 | $r-r_{pre}$ +0.1 s / +0.2 s [kN] | 실제 $\Delta p_h$(+0.2 s) [bar] | 문턱 θ [kN] | C0 통계 [kN] | C-m 둘째 통계 [kN] | D1′ |
|---|---|---|---|---|---|---|
| ML10_ep0 FL | −20.4 / −32.0 | +71.2 | 113.7 | 121.1 | 100.7 | 검출 |
| ML10_ep0 RR | −20.4 / −32.0 | +54.2 | 73.3 | 83.4 | 63.0 | 검출 |
| ML18_ep3 RL | −20.4 / −17.3 | +64.6 | 78.2 | 98.1 | 77.7 | 검출 |
| ML21_ep1 FL | −18.6 / −16.9 | +77.7 | 117.9 | 134.4 | 115.8 | 검출 |

- 분해(`control_rules_draft/seal_shift_check.txt`): +0.1 s의 잔차 이동 가운데 같은 순간의 압력 순 힘 − 로드 축력 참값(`record.npz` `F_cyl`, 실 마찰 포함) 성분 A가 −18.5~−20.9 kN이다. +0.2 s에서는 A −8.9~−18.4 kN, 나머지 −14.7~+1.5 kN이다. 기록이 10 Hz라 시각 몫(창 평균 대 순간)은 나머지와 분리하지 못했다. `ML10_ep0`·`ML18_ep3`은 자이로 기록이 없어 지레 항도 나머지에 섞인다.
- 판단
  - 대수: C-m 둘째 통계 = C0 통계 + $(r_{j-1}-\mathrm{med}_j)$다. +100 bar에서 손실은 $(r_{j-1}-\mathrm{med}_j)$ < 0이고 $\lvert\mathrm{C0}\rvert\ge\theta>\lvert\mathrm{C0}+(r_{j-1}-\mathrm{med}_j)\rvert$일 때다.
  - +0.2 s 주기의 기준 셋(+0.1, +0.0, −0.1 s) 가운데 둘이 이동 전이라 $\mathrm{med}_j$ = 사건 전 수준이다(**C-m 중앙값 기준이 사건 앞 주기를 쓴다: 그렇다**). +0.1 s 주기에서는 기준 셋이 모두 이동 전이라 C-m = C0다.
  - 이동이 +0.3 s에도 이어지면 기준 둘이 새 수준이라 중앙값이 따라간다. 그래서 영향은 이동마다 한 주기다.
  - 이동 성분 A는 실 마찰 몫으로 읽힌다[추정: 압력 센서 영점 오차는 정적이라 차분에서 지워지고, 스팬 오차 변화는 수백 N 수준으로 봄].
  - 하네스 k1(62.2 %p)과 같은 대수, 다른 원인이다(13.2 11).
- 한계: 세 에피소드, 네 후보다. 다른 사건·다리·$F_s$로 일반화하지 않는다. 판정에 쓰지 않는 기록이다.

사용한 스킬: 없음
