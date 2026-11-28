# v5 논문 A형(경사계) 재실행 묶음 규칙 — 초안 (control-expert, 2026-11-22 작성, 봉인 전, 수정 15 2026-11-29)

- 상태: **초안**이다. 판정 문서가 아니다. 봉인 순서는 다음과 같다.
  1. (끝남) stats 검토 1~3(`v5paper_imua_stats/stats_review_draft1_20261122.md`, `stats_review_rev2_rev26_20261122.md`, `stats_review_rev3_20261122.md`)
  2. (끝남) 수정 4~10(`v5paper_imua_rules_draft.md` 수정 10, 커밋 `c77b1dcf`)
  3. (끝남) 수정 11(`v5paper_imua_rules_draft_r11.md`, sha256 `2bc67fd8…`)
  4. (끝남) stats 검토 4(`v5paper_imua_stats/stats_review_4_20261128.md`, sha256 `d3cd79a3…`)와 그 사용자 결정
  5. (끝남) 수정 12(`…_r12.md`, sha256 `1dcccde0…`)와 그 8절 사용자 결정(2026-11-28)
  6. (끝남) 수정 13(`…_r13.md`, sha256 `1a7736f2…`)과 그 8절 사용자 결정(2026-11-29)
  7. (끝남) 수정 14(`…_r14.md`, sha256 `54d4b852…`)와 TA 조립(2026-11-29, 3.1절)
  8. 수정 15(이 판). 앞 판 파일들은 고치지 않았고 이 파일이 수정 15의 전문이다. J-2c 비교 제외 목록 `v5paper_imua/j2c_excluded_fields.json`을 함께 만들었다(3.4절).
  9. 8절 Q-U20 사용자 결정, 봉인 전 채울 칸(10절)
  10. 봉인: `v5paper_imua_rules.md`와 `.sha256`. 함께 고정할 파일은 10절에 적었다.
  11. verif-protocol-auditor `[시점] 실행 전`
- 앞 판들의 요청 밖 추가는 모두 사용자 결정으로 채택됐다(8절). 수정 15에는 요청 밖 추가가 없다.
- 수정 이력
  - 수정 1: Q-J1, E-8 삭제, Q-U6 코드 확인, U-6 건수
  - 수정 2: stats 검토 1, 사용자 결정 1~5, Q-U6 (가), H-4 행 수, A형 기대 태그, 상태 순서
  - 수정 3: stats 검토 2(B-3 재표집 단위, R-6, R-7, R-10, R-11, R-12), 4.4 관문 ID
  - 수정 4: stats 검토 3(S-3 유효 표본 수 실측, S-5 포괄률, S-6 g8 가중 공개, S-7 E-1 재표집 문장 정정, S-8 음성 대조)
  - 수정 5: verif rev26 봉인 전 감사 B-1(사용자 결정 (가)). A형 판정 도구 커밋 TA를 T26과 분리, P-4 고침, J-2 추가, A형 판정의 RD-1 4·5 대체 조건(3.1절)
  - 수정 6: verif rev26 재감사 A-1(J-2가 돌 수 있게 436.8 모드 허용 인자, J-2 비교 제외 열거, TA 커밋당 1회), R-d(J-2 출력은 rev26 낱말 아님)
  - 수정 7: verif rev26 재재감사 A-2(J-2 실행본 = T26 5단계 실행본 + 변경, 경로 2 실행본 관문, ta_identity.json 고정)
  - 수정 8: verif rev26 네 번째 재감사 W-i(TA worktree 깨끗함 기록), W-k(`--allowed-src-changes`를 두 경로 도구 모두에)
  - 수정 9: verif rev26 다섯 번째 재감사 B-5, 기록 3
  - 수정 10: verif rev26 여섯 번째 재감사 W-n(J-2 제외 1a 삭제), rev26 부록 r5(B-6)
  - 수정 11: python 구현 보고 6절 확인 필요 1~5·7·8, 준비 보고 3.2절 G-a~G-f, 사용자 결정 11-26·11-28
  - 수정 12: stats 검토 4 전체와 그 결정, Chrono C-5 기록 끝 규칙, 구현 재개 2 확인 필요 1·2, C-1 보고
  - 수정 13: 구현 재개 3, TA 경로 1·2 보고, C-1r 보고의 확인 필요. [A-1]·[A-2]·[A-4]·[A-5]·[A-6] 고침, [A-9]~[A-13] 신설
  - 수정 14: 수정 13 8절 사용자 결정 확정 반영
  - **수정 15**: 다음을 반영했다(사용자 승인 2026-11-29).
    - TA 조립 결과(decision_log 836행 "논문 v5 A형 TA 조립" 줄): H_I·TA0·P1A′·TA 해시와 구조, `t45_provenance.json`(기호, 1.1·3·3.1·3.3.3절)
    - 경로 1 노출 정정 "436.8 C-5·R3f 결과 문장 6줄"(3.3 작성자 조건)
    - 두 TA 수정 14 보완 보고(`imu_attitude_only/imua_seal_prep/ta_p1_r14_20261129.md` 확인 필요 2~5, `ta_p2_r14_20261129.md` 확인 필요 2~5. 경로 2 확인 필요 1(t45 키)은 메인의 `t45_provenance.json`으로 풀림): [A-6]·[A-9]·[A-10]·[A-11]·[A-13], 2절 러너 요건, 3.4절
    - J-2c 비교 제외 목록 `j2c_excluded_fields.json`(3.4절)
    - 봉인 전 `.gitattributes` `-text` 대상 목록(10절)
- 사용자 결정
  - 2026-11-22
    - A형을 유지한다(v5 논문 본문은 A형 결과로 쓴다).
    - 판정 문턱은 436.8 봉인값 그대로 쓴다.
    - 시간 항목과 READY 유지 미달은 A형 한계로 보고한다.
    - 축소안: 하네스 D-1·U-3·U-6, Chrono 3단계(C-5)
    - IND·IND_LAS도 같은 경사계로 돌린다.
  - 2026-11-26(decision_log 837행)
    - 기준 제어기는 v5 제어기다(`final_C4G2_LAS_K1`, VB `final_C4G2_P3_LAS_K1`, 판 8과 무관).
    - 이득은 `v5_A`다.
    - C-5 T4/T5 재생기 A형 보완(P-8, 무대체 재생 동일성 관문)을 한다.
    - 기준 커밋은 v5-imua로 유지한다. 판 5 코드 파일은 허용 집합에 넣고 비트 동일 근거를 붙인다.
    - rev26 T26과 A형 구현은 판 8과 병행한다. 본 실행은 따로 승인받는다.
  - 2026-11-28(decision_log 836행)
    - v5는 현 v5 제어기 + A형으로 닫는다.
    - 436.8은 현행 IMU 짝 비교 자료로만 쓴다. 한계 절에 "사전 등록 판정 불가, rev26 사후 재판정 종합 미달(참고)"을 적는다.
    - 합격 주장은 A형 봉인 결과로만 한다.
    - 수정 11 8절: Q-U1 G-d 한다, Q-U2 J-2c 채택, Q-U3 H-12 해당 없음, Q-U4 C-5 경로 2 CD-7에 결정 107 (2) 처리를 결과 전에 적용, Q-U5 `imu_sensor` 블록 전체 비교, Q-U6 E-2 정의 수정 2건 채택
    - stats 검토 4 확인 질문 5건 권고대로(E-1 U-3 6개 연구, (i) 성립 수 공개, E-2 셈 단위 줄, 평가 불가 우선, `review4_20261128/`)
    - Chrono 경사계 격자 맞물림 확인 → (iv) 유지, C-5 기록 끝은 행 종류별
    - 수정 12 8절: Q-U7, Q-U8, Q-U9, Q-C1, Q-P1, Q-M2
    - A형 수정 12와 A형 TA 경로별 착수 승인
  - 2026-11-29(decision_log 836행)
    - 수정 13 8절: Q-U10 (나) [정의 A-9], Q-U11 (나) [정의 A-10], Q-U12 (가) 두 작성자 자격 유지 + 공개, Q-U13~Q-U19 권고대로
    - **TA 조립**(수정 14 3.1절): H_I = `e23a37d9`(Q-U18 포함), TA0 = `d91c10e4`, P1A′ = `003edaeb`(= `40b779b8` 재적용), TA = `29bdc4b1`(+ P2A `bb0734b6` 재적용), 재적용 파일 21개 blob 같음·H_I 차이와 겹침 0, worktree `.claude/worktrees/imua-ta` 잠금, `v5paper_imua/t45_provenance.json`(`f922e5cb…`). 경로 1 노출 정정 = 436.8 C-5·R3f 결과 문장 6줄
    - 수정 15 작성과 J-2c 비교 제외 목록 승인
- 덧붙임 대상: 여기 적지 않은 정의·문턱·두 경로 절차는 아래 문서의 판 그대로다.
  - 436.8 규칙 원판·개정판(`v5_resume_4368_rules.md` … `rev25.md`, `rev26.md`)과 rev26 정오 1~3(`v5_resume_4368_rules_rev26_erratum{1,2,3}.md`), 각 `.sha256`
  - 436.8 판정서 두 개(`v5_resume_4368_judgement.md`: Chrono, R3f `8a0c843`; `v5_resume_4368_harness_judgement.md`: 하네스, 13절 rev26 덧붙임 포함)
  - 등급 대조 표 `judge_932f1fb/_fixed/grade/r4_grade_compare_table.md`
- 규약
  - 10 Hz($T_s$ = 0.1 s), 출력 지연 d = 1
  - C2는 음되먹임이다(다리 행정 속도 명령 [m/s], + = 신장).
  - 힘은 실린더 순 힘 [N]이다. $F_{min}$ = 9,414.589 N.
  - 각도 [°], 각주파수 [rad/s], 시각 [s]

### 기호

| 기호 | 뜻 |
|---|---|
| M4 | `932f1fb1724f074e4ee93a9c02193c7c840d13c4`(436.8 R4 하네스 판정 기준) |
| T26′ | `74c27846cbfab498bd59340d1eaec344f1596b0b`(rev26 정오 3, 5단계 2회차 도구 커밋, 바탕 M4, 브랜치 `rev26-t26b`) |
| R2 | `b9f5707d7f3f7a26230b25f4edbc1fec587ca612`(436.8 실행 커밋) |
| R3f | `8a0c8432d23c9db0916bf6f9cb9139466bd32551`(436.8 Chrono 판정 도구 커밋) |
| f46b5ab | `f46b5ab77e56f4fdaa2260759275052eebef4911`(436.8 규칙 봉인 기준점, rev4 R4-A2 조건 1) |
| H_I | **`e23a37d9d4afb2d61a39a69dfe02822070aa0484`**(v5-imua, 확정 2026-11-29). `7931f2d8`(C-1r) 위에 Q-U18(기대 블록 생성기 "JSON 값 같음") 커밋. A형 실행 코드(P-1·P-2·P-5·P-6·P-7 실행 쪽·P-8·C-1·C-1r)가 모두 들어 있다 |
| RA | A형 실행 커밋. RA = H_I = `e23a37d9` |
| TA0 | **`d91c10e46565ce3ac3f6c46964ac71585dbc046c`**(부모 T26′ `74c27846`, H_I `e23a37d9`, `--no-ff`) |
| P1A′ | **`003edaebc52a90d19efc7c1347cb12b13dc80b11`**(TA0 위, 경로 1 `40b779b8` 재적용. `40b779b8`의 트리 = 경로 1 브랜치 `e153bde3`의 트리) |
| P2A′ / TA | **`29bdc4b167b0d9d05b2ae4bd1636af2372d3ccd9`**(P1A′ 위, 경로 2 `bb0734b6` 재적용) = TA. TA worktree `.claude\worktrees\imua-ta`, 잠금 |
| $t_R$, $t_L$, $t_D$ | 4.2.1절. 마지막 READY 진입, 그 뒤 첫 READY → LEVEL, 그 앞 마지막 DONE 진입의 제어 주기 시각 [s] |
| $t_{end}$ | A형 자세 기록의 마지막 제어 주기 시각 `t_s[-1]` [s] |

## 1. A형 설정과 이득 선택 (결과를 본 뒤의 선택, 공개)

| 항목 | 값 |
|---|---|
| 센서 | 경사계: 내부 2차 Bessel 1 Hz, 출력 지연 20 ms(2표본), 분해능 0.01°, 100 Hz 출력, 각속도·$f_z$ 없음(지연·분해능은 가정). 하네스는 오차 없는 원시 IMU를 거친다. Chrono도 경사계는 이상 등급(필터·지연·분해능만, G-e, 가정)이다. Chrono 원시 IMU는 `ImuErrorConfig(sample_period_s=0.01)`로 오차가 없다. 436.8 C-5 행의 `--imu-grade ideal`에는 가속도 백색 잡음 15 µg/√Hz가 있으므로, A형 C-5 행은 경사계 외에 이 잡음이 없어진 점도 436.8 짝과 다르다(C-1 보고 5절, 공개) |
| C2·ABL 제어기 | 436.8과 같은 제어기에 `C2Config.with_imu_outputs("attitude", probe_cue="off", …)`를 더한다. D1′ `explained`(`two_pressure.crawler_recontact_watch` = False 포함), B1′ 없음, GE1′ 자세 차분 |
| C2 이득 | **`v5_A` = Kp 0.10 s⁻¹, Ki 0.004 s⁻², K_g 0.08 s⁻¹**(사용자 결정 2026-11-26) |
| IND·IND_LAS | `c8` 기준선 제어 상수는 그대로 둔다. 센서 입력만 경사계로 바꾼다(1.2절, P-6) |

**A형 기대 태그**(`controller_tag`, Chrono `--expect-controller`). 436.8 원판 4.1 표의 태그에 `_IMUA`를 붙인 것이다.

| 행 종류 | 기대 태그 | `imu_sensor` 기대 블록(1.1절) |
|---|---|---|
| V0·V0v(하네스) | `final_C4G2_LAS_K1_IMUA` | `harness_c2` |
| VB(하네스) | `final_C4G2_P3_LAS_K1_IMUA` | `harness_c2` |
| ABL(U-6) | `ABL_LAS_K1_IMUA` | `harness_c2` |
| IND(U-6) | `IND_IMUA` | `harness_ind` |
| IND_LAS(U-6 기록) | `IND_LAS_IMUA` | `harness_ind` |
| C-5(Chrono) | 같은 사례 이름의 436.8 C-5 행 기대 태그 + `_IMUA`([정의 A-1]·[A-11]). V0·V0v 행 11개는 `final_C4G2_LAS_K1_IMUA`, VB·LS1~LS4 행 24개는 `final_C4G2_P3_LAS_K1_IMUA`(C-1r 건식 확인) | `chrono_c2` |

- 태그는 위 문자열과 **그대로 같은지**로 비교한다.
  - `v5_options`의 접미사 떼는 술어는 ③ 판별에만 쓴다.
  - 다르면 S-2다(원판 80·281행).
  - `controller` 필드만 다르면 281행 둘째 구("한 묶음 안에 두 판이 섞였다")로 읽어 S-2다.
- 정체성 표본(3절)은 접미사 없는 436.8 태그(원판 4.1 표)를 쓴다. 그 줄·행에는 `imu_sensor`와 `imua_*` 키가 없어야 한다. 있으면 S-2다.

### 1.1 `imu_sensor` 블록 비교 범위 (수정 11, 수정 12~15 보완)

- **블록 전체를 비교한다**(키 집합과 값 모두, 사용자 결정 Q-U5). 비교는 [정의 A-2]의 "JSON 값 같음"이다. 기대값은 봉인 때 고정하는 `v5paper_imua/imua_expected_imu_sensor.json`이다. 칸은 셋이다.
  - `harness_c2` = RA의 `imu_a_harness.ImuSetting("inclinometer", "v5_A").to_meta()`
  - `harness_ind` = 같은 설정의 `industry_meta()`
  - `chrono_c2` = C-1 구현이 `controller_meta.imu_sensor`에 쓰는 블록
- `chrono_c2`가 `harness_c2`와 다를 수 있는 키는 `raw_imu`(원시 IMU 설명 문자열) 하나뿐이다. 다른 키가 다르면 봉인하지 않는다.
  - C-1 구현(`imua_chrono.imu_sensor_block`, `caa70654`)의 `raw_imu` 값은 `"error-free (the Chrono IMU truth samples: 10 ms means at the IMU mount point), ImuErrorConfig(sample_period_s=0.01); G-e ASSUMPTION"`이다. 하네스 문구("the harness IMU samples")가 Chrono 행에 맞지 않아 바꾼 것이고, 이 규칙이 허용하는 차이다. C-1 명세 7절의 "`to_meta()` 그대로"와는 이 한 키에서 다르다(공개).
- 이 파일은 봉인 전에 RA checkout(`e23a37d9`)에서 생성 스크립트 `04_scripts/04_hydraulic/coupled/imua_expected_sensor.py`(P-7)로 만든다. 사람이 손으로 쓰지 않는다.
  - 인터프리터: dynamics-dev(`conda run -n dynamics-dev python -I -B …`). 명령·인터프리터 경로·출력 sha를 10절 칸과 `ta_identity.json`에 적는다. 후보 파일(`impl_resume_2_evidence/imua_expected_imu_sensor.candidate_32ed04fc.json`)은 봉인에 쓰지 않는다.
  - `chrono_c2`의 출처: `--chrono-result <C-1 A형 사례>/result.json`. 쓸 수 있는 기록은 다음 둘 가운데 하나다.
    - (가) G-d 기록(`c1_impl_20261128_evidence/runs/gd_v0_full/result.json`, `caa70654`). 단 `git diff --name-only caa70654 RA -- 04_scripts/02_chrono/imua_chrono.py 04_scripts/04_hydraulic/coupled/imu_a_harness.py 03_src/outrigger_sim/sensors`가 비어 있을 때만이다. (수정 15) RA `e23a37d9`까지 비어 있다(`caa70654..7931f2d8` 세 경로 변경 없음, `7931f2d8..e23a37d9`는 `imua_expected_sensor.py`와 그 시험뿐).
    - (나) 위 diff가 비어 있지 않으면 RA에서 G-d 행을 한 번 다시 돌린 기록(배치 ID 토큰 `V5-IMUA-GD`). 값은 판정·예측에 쓰지 않는다.
  - 스크립트는 받는 조건(`raw_imu`만 다름, `rate_noise_std` 키 없음)을 확인하고, 어기면 종료 1로 아무것도 쓰지 않는다.
  - 생성 스크립트의 블록 비교도 [정의 A-2]의 "JSON 값 같음"이다(사용자 결정 Q-U18, **H_I `e23a37d9`에 반영됨**).
- 비교 방법: 블록이 없거나 다르면 S-2다. 4368 모드에서는 이 블록을 읽지 않는다.
- 이 실행은 GE1′ 잡음 0으로 돈다. 그러므로 블록에 `rate_noise_std` 키가 있으면 다름이다.
- 근거: 실제 블록(구현 `imu_a_harness.py` 122~149행 @`b0416724`)은 수정 10 표의 `{"model", "gains_preset"}`보다 큰 상위집합이다. 게인 수치, `sensor`(필터·지연·분해능), `raw_imu`, `controller`가 더 들어 있다. 키 일부만 보면 "프리셋 이름은 같고 게인·센서 파라미터는 다른" 줄을 놓친다.

### 1.2 IND·IND_LAS의 경사계 입력 (수정 11, 확인 필요 4: 제어 쪽 판단)

- **해석**: `AttitudeEstimator`는 "비력 → 기울기" 단계와 그 뒤의 자세 저역통과(τ 0.8 s × 2, 10 ms 표본)로 되어 있다(`03_src/outrigger_sim/sensors/attitude.py` 107~138행).
  - A형은 앞의 "비력 → 기울기" 단계만 경사계 각도로 바꾼다.
  - 저역통과, C8 완료 필터, C8 상수는 그대로 둔다(`b5_baseline_compare.py` 404~425행 @`b0416724`, `IND_ATTITUDE_TIME_CONSTANT_S` 0.8, `IND_ATTITUDE_STAGES` 2).
  - C2 A형도 같다. 경사계 표본이 `update_angles`로 같은 저역통과에 들어간다(`c2.py` 5547~5565행 @`b0416724`).
- **이 해석이 맞다**(control-expert 판단). 이유는 세 가지다.
  1. 저역통과는 센서가 아니라 C8 루프 설계의 일부다. 그 시정수는 Q-U6 (가)의 "C8 상수"에 들어간다.
  2. 저역통과를 건너뛰면 IND의 제어 법칙이 바뀐다. 아래 표처럼 위상 여유가 크게 오르므로, 센서 효과가 아니라 더 빠르고 강건한 다른 비교 제어기가 된다.
  3. C2 A형과 처리가 같아야 U-6에서 C2와 IND를 비교할 수 있다.
- **소신호 여유**(가정 모델, 판정 아님)
  - 모델: 연속 근사, 음되먹임, $L(s) = K\,F(s)\,e^{-sT}/s$
  - $K$ = C8 `fine_gain_1_s` 0.5 s⁻¹(다리 기하가 상쇄된다고 가정)
  - $T$ = 출력 지연 0.1 s + ZOH 0.05 s(+ 경사계 0.02 s)
  - $F$ = 저역통과 $1/(0.8s+1)^2$ × (경사계) 2차 Bessel 1 Hz(직류 군지연 0.217 s)

| 경우 | ω_gc [rad/s] (Hz) | PM [°] | ω_pc [rad/s] | GM [절대 / dB] | $M_s$ | 지연 여유 [s] |
|---|---|---|---|---|---|---|
| 현행 IMU(기울기 → 저역통과) | 0.444 (0.0707) | 47.1 | 1.065 | 3.67 / 11.3 | 1.79 | 1.85 |
| **A형, 저역통과 유지(채택)** | 0.443 (0.0706) | 41.1 | 0.883 | 2.66 / 8.5 | 2.07 | 1.62 |
| A형, 저역통과 건너뜀(채택 안 함) | 0.499 (0.0794) | 78.9 | 4.088 | 9.43 / 19.5 | 1.18 | 2.76 |

- 계산: 두 방법으로 했다. 정확한 지연을 넣은 조밀 주파수 스윕(4×10⁵점)과 6차 Padé 근사에 `ct.margin`을 쓴 것이다. 두 값의 상대차는 ≤ 2×10⁻⁵이다(Padé 근사 차).
  - Julia 교차 검증은 하지 않았다.
  - 명령 램프·끝 단계 논리·비선형은 모델에 없다.
- **공개(기록)**
  - C2는 A형에서 이득을 다시 골랐다(`v5_A`). IND는 C8 상수를 그대로 둔다(Q-U6 (가)).
  - 그래서 IND A형은 여유가 줄어든 채 비교된다(위 모델로 PM −6.0°, $M_s$ +0.28).
  - U-6 C2↔IND 비교를 해석할 때 이 차를 함께 적는다.

**공개**: 이득은 같은 50키 하네스 확인 실행 두 번(`v5/imua_check/` A-v5, `v5/imua_check_a2/` v5_A2) 결과를 본 뒤 골랐다.
- 두 실행 모두 결과 전에 고정한 관문에서 fail이었다(검토 `imua_check_review.md`, `imua_check_a2_review.md`).
- 이 묶음의 결과는 아직 보지 않았다.

| 기준(우선순위 순) | A-v5 | v5_A2 | 선택 |
|---|---|---|---|
| ① READY를 선언한 뒤 잃음(개정 2 G5b, VB 34줄) | 2줄(1 집락: S5 η 0.80) | 5줄(3 집락) | A-v5 |
| ② 선형 여유(전체 J, C0·C2·C4, 최악 M_s) | 1.452(여유 0.048) | 1.473(여유 0.027) | A-v5 |
| ③ U-9 표적 실패(G4·G4d) | G4 7키(S2 T4 21.5 s ×4, S5 T1 ×3), A형만의 D 행 2행 | G4 4키(S5 T4 25~30 s ×4), A형만의 D 행 2행 | 비슷함 |
| ④ 첫 READY 지연(A − R0 중앙값) | 약 +16 s | +14.6 s(A2 − A-v5 중앙값 −3.5 s) | v5_A2 |
| ⑤ 경계 경사 S7 | 행정 여유 안전 정지 | 같음 | 같음 |

- READY 유지(①)와 강건성(②)을 시간(④)보다 앞에 둔다.
  - READY를 선언한 뒤 다시 LEVEL로 가는 동작은 운용상 지연보다 나쁘다.
  - 이득을 더 올릴 여유는 M_s 기준에서 막혀 있다.
- 기준 ①의 차(사건 집락 1/13 대 3/13)는 Fisher 양측 p ≈ 0.59로, 우연과 구별되지 않는다. 같은 50키에서 골랐으므로 v5_A의 확인 실행 비율은 낮은 쪽으로 치우칠 수 있다.
- 두 확인 실행 결과는 판정에 쓰지 않는다. 4.2절 해석 보조(상한·기대 건수·양성 대조의 입력)에만 쓴다.

## 2. 실행 목록 (축소안)

| 묶음(436.8 이름) | 내용 | 줄·행 | 엔진 | 짝 |
|---|---|---|---|---|
| H-1 D-1 | D-1 하네스 전부(`d1` 키 목록 그대로) | 868(V0 434 + VB 434) | 하네스 run_v5 | 436.8 H-1 |
| H-2 D-1 선별 | H-1 결과로 선별 규칙만 계산한다(기록). 선별된 Chrono 행(436.8 C-1~C-3·PS-c)은 이 축소안에서 돌리지 않는다 | 계산 | — | 436.8 H-2 |
| H-3 U-3 | v4 묶음 재실행 전부. slope V0의 D-1 재사용 12줄은 436.8처럼 H-1 출력에서 가져온다(원판 115행) | 2,228(1,114키 × V0·VB) | 하네스 | 436.8 H-3(rev26 재판정 뒤 등급) |
| H-4 U-6 | VB: C2·ABL·IND 각 242 = **판정 726**, IND_LAS **기록 242** | 968 | 하네스 | 436.8 H-4(rev26 재판정 뒤 등급) |
| C-5 3단계 Chrono | 436.8 C-5 35행(L2b 24 + SCM 11) 그대로 | 35 | Chrono L2b·SCM. `--threads`·`OMP_WAIT_POLICY=PASSIVE`·P/E 풀을 기록하고, 436.8 행과 같은 스레드 수를 쓴다. SCM 행은 볼록 껍질 훅 fast(2.1절) | 436.8 C-5 |
| I-H 정체성 표본(하네스) | 현행 IMU·436.8 태그로 같은 커밋에서 다시 돌린다(3절 선정 규칙) | 50 | 하네스 | 436.8 같은 키 줄 |
| I-C 정체성 표본(Chrono) | 현행 IMU로 C-5 L2b 가장 짧은 1행 + SCM 가장 짧은 1행(2.1절 고르기 규칙) | 2 | Chrono(SCM 행은 훅 fast) | 436.8 같은 행 |

- 돌리지 않는 묶음(R-13 주장 목록에 공개)
  - U-9(H-5), dg3, 잡음(r79 3,006 + 100), main·격자(1,676)
  - D-1 Chrono(C-1~C-3), LAS Chrono(C-4), J_P(12행), 열린 루프(C-6·C-7, 제어기 없음)
  - **H-6~H-12 하네스 기록·판정 묶음 전부**(축소안 밖, 2.2절 H-12 참조)
- U-9는 `imua_check` A-v5 42 job을 인용한다. **A형 근거 낱말은 fail(G1·G4·G5b)이다**(기록, 판정 아님).
- 비용(추정, compute-scheduler가 436.8 저장 `wall_s`로 다시 잡는다)
  - 하네스: (868 + 2,228 + 968 + 50) × 약 58 s × A형 연장 1.25 ≈ **83 코어·h**(±10 %). 근거 등급은 plan이다.
  - Chrono: 436.8 `est_s` 직렬 합 C-5 128,154 s(약 35.6 h), I-C 9,760 s(C-1r `manifest`, A형 연장 실측 없음). 참고(근거 등급 아님): G-d L2b V0 85.9 s 모의는 wall 312 s였다.
  - 러너는 `~/.claude/runners/outrigger_control-v5paper-imua/`에 두고 예약·감시한다(전역 §3·§4).
- **A형 하네스 러너 요건**([정의 A-12], 사용자 결정 Q-U14): A형 하네스 러너는 436.8 R2 러너(`run_b9f5707/`의 `run_harness.ps1`)와 같은 꼴의 실행 정체성 기록을 남긴다.
  - 단계마다 `resume_k1_identity.py <out> --moment start` / `--moment end`(커밋 = RA, clean), 단계 로그, 단계별 argv·env 기록이다.
  - (수정 15, 경로 1 보고 확인 필요 5) steps 파일의 꼴(이름 규칙·키)과 사이드카 위치(`*.identity.json`을 출력 옆에 두는지)도 R2 러너와 같게 한다. 다르게 해야 하면 러너 작성자가 러너를 만들 때 `확인 필요`로 올리고, 두 경로 실행본의 자리값은 러너가 생긴 뒤 그 꼴과 대조해 채운다(verif `placeholder_scan` 대상).
  - 다른 점은 A형 인자 두 개와 출력 위치(2.1절)뿐이고, 그 차이를 사이드카 `<러너 폴더>/imua_argv_env_vs_R2.json`에 남긴다. 판정 실행본은 이 러너 폴더를 R2 러너 폴더 자리에 준다.

### 2.1 출력 이름 표 (수정 11, 수정 12~14 보완)

`<RA7>`·`<TA7>`은 RA·TA 전체 해시의 앞 7자다(지금 `e23a37d`·`29bdc4b`). 같은 RA·TA로 두 번 돌리는 일은 없다(6절).

| 묶음 | 결과 파일 | A형 기록 폴더 | 명령 꼴 |
|---|---|---|---|
| H-1 | `06_analysis/02_control/verif_matrix/v5paper_imua/run_<RA7>/h1_d1.jsonl` | `…/run_<RA7>/h1_d1_imua/` | 436.8 `resume_k1_steps.run_v5_step`과 같고 끝에 `--imu-model inclinometer --imu-gains v5_A`를 붙인다. `--out`은 필수다 |
| H-3 U-3 | `06_analysis/02_control/v5_rerun/imua_<RA7>/<436.8 u3_steps 출력 파일 이름>`(18개) | `<그 파일 stem>_imua/` | 436.8 `u3_steps` + 같은 두 인자. slope·h9의 `--reuse-d1`은 위 H-1 결과 파일을 가리킨다 |
| H-4 U-6 | `06_analysis/02_control/v5_rerun/imua_<RA7>/<436.8 u6_steps 출력 파일 이름>`(4개) | `<그 파일 stem>_imua/` | 436.8 `u6_steps` + 같은 두 인자 |
| I-H | `06_analysis/02_control/verif_matrix/v5paper_imua/run_<RA7>/ih/ih_d1.jsonl`, `…/ih/<436.8 U-3·U-6 출력 이름>` | 없음 | 현행 IMU(두 인자 없음). D-1 줄은 `run_v5.py d1 --d1-lines <선정 목록> --out <새 파일>`, U-3은 화면별 `--ids-from <부분 키 파일>`, U-6은 b5 `--ids-from <case 목록>` + `--controllers <해당 제어기>` |
| C-5 | 배치 폴더 `07_results/S9/batch_V5-IMUA-C5_<stamp>/`(`progress.log`, `batch.json`, `<case>.log`, `imua_preflight.json`, `imua_rows.json`). SCM 행 `<배치 폴더>/<case>/`. L2b 행 `07_results/S8/<436.8 --tag>_<stamp>/<--only>/`(폴더 찾기는 [정의 A-11]) | 사례 폴더 안 `imua_attitude.npz` | C-1r 도구 `04_scripts/02_chrono/v5paper_imua_chrono_rows.py run V5-IMUA-C5 --parallel <P 슬롯> [--schedule <plan.json>]`(Chrono-dev `-I -B -X utf8`). 행 argv = 436.8 `V5-RESUME-K1-C5` 행 argv에서 `--expect-controller` 값만 `_IMUA` 태그로 바꾸고 끝에 `--imu-model inclinometer --imu-gains v5_A`를 붙인 것(35/35 건식 확인). L2b `--tag`는 436.8 값 그대로 둔다 |
| I-C | `07_results/S9/batch_V5-IMUA-IC_<stamp>/` | 없음 | `… run V5-IMUA-IC --parallel 2`. 행: `E_G4_Fs4_ph0.05_V0`(L2b), `P3b_J1_B_top_Fs4`(SCM, VB). argv는 436.8 행 그대로(바이트 같음) |
| G-d | 실행함: `caa70654`, `K0_top_roll4.4_Fs0` V0 A형 전 행(C-5 35행 밖), 기록 `imua_seal_prep/c1_impl_20261128_evidence/runs/gd_v0_full/`. RA에서 다시 돌릴 때(1.1절 (나))의 배치 ID 토큰은 `V5-IMUA-GD` | 사례 폴더 | 판정·예측에 쓰지 않는다 |
| G-dJ | `imu_attitude_only/imua_seal_prep/gdj_<TA7>/{path1,path2}/`(3절) | — | 판정·예측에 쓰지 않는다 |
| A형 판정 | `06_analysis/02_control/verif_matrix/v5paper_imua/judge_<TA7>/{harness_path1,harness_path2,chrono_path1,chrono_path2}/` | — | 3.5절 |
| J-2 | `06_analysis/02_control/verif_matrix/v5_resume_4368/judge_j2_<TA7>/{harness_path1,harness_path2}/` | — | 3.2절 |
| J-2c | `06_analysis/02_control/verif_matrix/v5_resume_4368/judge_j2c_<TA7>/{chrono_path1,chrono_path2}/` | — | 3.4절 |
| 4.2 분류 | `06_analysis/02_control/verif_matrix/v5paper_imua/classify_<TA7>/` | — | P-7 분류 구동부 |
| 정체성·허용 목록 | `06_analysis/02_control/verif_matrix/v5paper_imua/`의 `ta_identity.json`, `ta_allowed_changes.tsv`, `allowed_src_changes.txt`, `ta_closure.json`, `imua_expected_imu_sensor.json`, `imua_gate_ids.json`, `imua_c5_manifest.json`([A-11]), `t45_provenance.json`([A-9]·[A-10], 있음), `j2c_excluded_fields.json`(3.4절, 있음) | — | 3.1절, 1.1절, 4.4절, 3.3절, 3.4절 |

- **I-C 고르기 규칙**(사용자 결정 Q-U16): L2b는 436.8 `est_s` 최소, SCM은 `--duration` 최소 → `est_s` 최소. 그래도 같으면 **VB(③ 켬) 행**을 고른다. 이유: 바뀐 03_src 가운데 판 5 파일(`extend_start_bound.py`, `rod_release.py`, `check_open_delay.py` 등)이 ③ 경로에 닿으므로 같은 비용이면 덮는 코드가 더 넓다. SCM 120 s 동률(`P3b_J1_B_top_Fs4` VB, `…_v0v` V0v)에서 C-1r 도구의 결과(VB)와 같다. L2b 1행은 V0이므로 I-C는 V0 1행·VB 1행이다.
- **볼록 껍질 훅(SCM 행: C-5 11행과 I-C SCM 1행)**
  - 436.8 C-5 SCM 행은 훅 fast로 돌았다. A형과 I-C SCM 행도 fast로 돌린다.
  - DLL은 git 제외 파일이다(`03_src/outrigger_sim/native/chrono_hull/.gitignore` 2행 `bin/`). 메인 checkout의 `03_src\outrigger_sim\native\chrono_hull\bin\chrono_hull_hook.dll`(SHA-256 `cec997d7a549788dab269b5e77cbad081796f58fd17d62c853d1164572c67e15`)을 C-5 본 실행 전에 RA 실행 worktree의 같은 상대 경로로 **복사**한다(링크·정션 금지).
  - 복사와 확인은 C-1r 도구로 한다(RA worktree를 잠근 뒤, 메인이 실행).
    - `v5paper_imua_chrono_rows.py hull-dll --out <기록>`(건식) → 같은 명령에 `--apply`. 기대: `action copy`, 대상 SHA `cec997d7…`, `status_after []`
    - `v5paper_imua_chrono_rows.py check-inputs V5-IMUA-C5`와 `check-inputs V5-IMUA-IC` 종료 0(`s9_batch.untracked_input_check`와 같은 함수다. 이 두 배치는 `s9_batch`의 배치 표에 없어서 `s9_batch check-inputs`로는 부를 수 없다)
    - `v5paper_imua_chrono_rows.py preflight V5-IMUA-C5 --out …`와 `preflight V5-IMUA-IC --out …` 종료 0(행 점검, 조립 점검, 금지 env 부재(`OUTRIGGER_HULL_HOOK`·`OUTRIGGER_HULL_HOOK_DLL`·`OUTRIGGER_HULL_HOOK_ALLOW_UNVALIDATED`·`OUTRIGGER_LOC_SHADOW`), DLL SHA, 비추적 입력, `git status --porcelain` 빈 출력, HEAD)
    - 기록은 실행 러너 쪽에 둔다. `run`은 `preflight`가 통과해야 시작한다.
- **스캔 범위**: A형 판정·분류·짝 기록은 이 표의 현재 `<RA7>`·`<TA7>` 폴더와 [정의 A-11]로 찾은 C-5 행 폴더만 읽는다. 다음은 스캔 범위 밖이다.
  - `imua_check*`
  - `judge_j2_*`·`judge_j2c_*`
  - 다른 `<RA7>`의 `run_*`·`imua_*`
  - `V5-IMUA-GD` 배치와 G-d 기록 폴더(`imua_seal_prep/c1_impl_20261128_evidence/`), G-dJ 출력
  - `v5_rerun/` 바로 아래의 436.8 출력
- 이 출력들은 git 밖이다(`07_results`, `v5_rerun` 결과). 메인 checkout에서 읽는다(rev26 2절 '입력 기준').

### 2.2 A형 기록의 위치와 키 (수정 11, 수정 12·13 보완)

- T4h 폴더(`<stem>_t4h/`)와 기존 T4h 파일은 바꾸지 않는다. A형 자세 기록은 **형제 폴더 `<결과 파일 stem>_imua/`**에 따로 둔다. 436.8 판정 도구가 `<stem>_t4h/`를 훑기 때문이다(`imua_records.py` 28~31행 @`b0416724`).
- 기록 파일
  - 꼴은 `imua_attitude/1`(npz)이다.
  - 이름은 `<줄 표지>_<줄 정체성 SHA-256 앞 12자>.npz`다.
  - 배타적으로 쓴다. 비어 있지 않은 기록 폴더는 거부하고(run_v5 resume만 예외), 기존 파일은 덮지 않는다.
- 배열
  - `t_s`, `phase`, `command_m_s`
  - `attitude_filtered_deg`, `attitude_true_rad`
  - `inclinometer_t_s`, `inclinometer_rad`, `attitude_true_at_inclinometer_rad`
  - `true_force_N`, `true_force_min_N`
  - `meta_json`: 필수 키 `form`, `identity`, `controller_tag`, `imu_sensor`, `F_min_N`, `events`
  - 정의는 `imua_records.py` 12~26행 @`b0416724` 표 그대로다.
- **`meta_json` 키 집합**: 필수 키 6개가 모두 있으면 된다. **상위집합을 허용한다.**
  - 알려진 추가 키: 하네스 `attitude_record_rule`, `true_force_rule`, `has_plant_rows`(`32ed04fc`). Chrono 기록도 규칙 문구 키를 더 적는다(C-1 보고 2절).
  - 판정·분류는 `meta_json`을 키 집합 전체로 비교하지 않는다. 추가 키는 읽지 않고, 값은 판정·분류에 쓰지 않는다.
  - 기록 실패 닫힌 목록(4.1절)은 바뀌지 않는다. 추가 키는 기록 실패가 아니다.

| 묶음 | 줄 위치 | 태그 | `imu_sensor` | G5 입력 | 기록 파일 이름 | 기록 폴더 |
|---|---|---|---|---|---|---|
| H-1 D-1(`run_v5`, jsonl 한 줄) | 줄 최상위 | `controller_tag` | `imu_sensor` | `imua_check_g5` | `imua_record_file` | 결과 파일과 같은 폴더의 `<stem>_imua/` |
| H-3 U-3·H-4 U-6(`v5_rerun` 화면) | 각 레코드의 `v5` 블록 | `v5.controller_tag` | `v5.imu_sensor` | `v5.imua_check_g5` | `v5.imua_record_file` | 그 화면 결과 파일의 `<stem>_imua/` |
| H-3 slope의 D-1 재사용 12줄(`reuse` = `"d1"`) | `v5` 블록(D-1 줄에서 옮김) | 같음 | D-1 줄 값 | D-1 줄 값 | D-1 줄 값 | `v5.imua_record_source` = **H-1 기록 폴더의 이름**(`h1_d1_imua`). 읽는 쪽은 `<H-1 결과 파일 폴더>/<imua_record_source>/<imua_record_file>`로 푼다. H-1 결과 파일 위치는 2.1절 표가 정한다 |
| C-5 Chrono | `result.json` | `controller_tag`(= `c2_setup.expect_controller.name`) | `controller_meta.imu_sensor` | 없음 | 사례 폴더의 `imua_attitude.npz`(이름 고정) | 사례 폴더 |

- **키 존재 규칙**: 판정 줄·행마다 이 표의 키가 모두 있어야 한다. 없으면 그 줄의 4.2 분류는 "서명 평가 불가(배열 없음)"다. 판정 낱말은 바뀌지 않는다.
  - 기록 파일이 가리키는 위치에 없거나 `meta_json.controller_tag`가 줄 태그와 다르면 **기록 불완전**이다. 이것은 기록 실패이고 판정 실패가 아니다(4.1 상태 순서 밖, 판정서에 수를 적는다).
  - 구현: `imua_records.locate_record`(재사용 줄 풀이 포함)와 `record_status`(`complete` / `missing` / `tag_mismatch` / `keys_absent`)(`32ed04fc`).
  - **기록 실패 수는 4.2 분류 구동부(P-7, 한 경로)가 `record_status`로 센다.** 기록이고 판정이 아니므로 두 경로 판정 도구에 넣지 않는다. 판정서에는 한 경로 셈이라는 것을 적는다.
- **H-12(T4h 재생 기록)**: A형 묶음에서는 부르지 않는다(**해당 없음(축소안 밖)**, 사용자 결정 Q-U3).
  - 하네스 T4h 재생기의 `_IMUA` 거부(구현 보고 2절 P-8 끝)는 바꾸지 않는다.
  - H-12는 436.8에서도 경로 1만의 기록이었다(등급 대조 표 115행).

## 3. 구현 전제 (**모두 충족 전에는 실행하지 않음**)

| # | 담당 | 내용 | 현재 상태(2026-11-29 확인) | 완료 확인 |
|---|---|---|---|---|
| J-1 | rev26 | rev26: H-3·H-4 두 경로 판정 도구 보완과 436.8 재판정 | **충족**. T26′ `74c27846`로 5단계 2회차. 경로 1 = 1, 경로 2 = 0, 비교기 = 1. 판정 후 감사 차단 0. 판정 도구 실행 횟수 2를 공개(decision_log 839~841행) | — |
| P-1 | python | 경사계 센서 모델·`with_imu_outputs`가 실행 커밋에 들어감 | H_I `e23a37d9`에 있다 | 실행 커밋 포함, 기본값 비트 동일(3.1절 허용 목록 근거 칸) |
| P-2 | python | 하네스 센서 갈고리, 태그 `_IMUA`, U-3·U-6 러너 | `dc67af47`. A형 `--reuse-d1` 건식 확인 끝남(`32ed04fc`) | 건식 목록에서 1절 기대 태그와 1.1절 블록 확인 |
| P-4 | python(경로별 새 인스턴스 2) | A형 판정 도구 커밋 TA(3.1·3.3절) | (수정 15) **TA `29bdc4b1` 조립됨**(P1A′ `003edaeb` ← 경로 1 `40b779b8`, P2A′ = TA ← 경로 2 `bb0734b6`). 두 작성자 자격 유지(Q-U12). **8절 Q-U20 결정에 따라 경로 1을 한 번 더 고치고 TA를 다시 조립할 수 있다** | 3.1절 대체 조건 1~7, 판정 행 수([정의 A-3]), J-2·J-2c 통과 |
| J-2 | 메인 + verif | TA의 436.8 모드 하네스 동일성(3.2절) | 없음(Q-U20 결정 뒤) | 비교 결과 파일, 실행 기록 |
| J-2c | 메인 + verif | TA의 436.8 모드 Chrono C-5 동일성(3.4절) | 없음. 비교 제외 목록 `j2c_excluded_fields.json` 작성됨(수정 15) | 비교 결과 파일, 실행 기록 |
| P-5 | python | 모든 A형 줄에 `imua_check_g5`와 2.2절 자세 기록 | `dc67af47`, `locate_record`·`record_status` `32ed04fc` | 건식 1키에서 `key_presence.py`·`--npz-dir` 확인 |
| P-6 | python | IND·IND_LAS 경사계 입력(1.2절 해석) | `dc67af47` | 인자가 없으면 IND 1키 비트 동일, 있으면 메타 `harness_ind` 블록 |
| P-7 | python(분류·선정·기대 블록·도구) / stats(기대 건수·`u3_neff`) | 4.2 분류, 정체성 표본 선정·재실행·대조, 기대 블록 생성, 관문 ID 대응 파일 | `27af79c0`: `run_v5 d1 --d1-lines`, `e2_signature` 판정 순서, `load_gate_ids`·`check-gate-ids`, `e1_disclosure`. **(d) Q-U18 생성기 수정은 H_I `e23a37d9`에 들어감**. 대조 13/13(`impl_resume_3_evidence/p7_controls_r12.json`). **남음**: (a) I-H 선정 목록 → 화면별 키 파일·명령 변환(줄 수 50 단언), (b) I-H 대조 도구(436.8 저장 줄 `commands_sha256`와 50/50, 결합 키 = (묶음, 칸, 키, ε, 제어기), 키 유일성 확인), (c) 4.2 분류 구동부(TA 판정 출력 꼴이 정해진 뒤, `a_end_reason` 채움, 2.2절 기록 실패 셈 포함). (a)~(c)는 분석 도구라 H_I(실행 코드) 밖에 둔다(3.1절 `tool_other`) | 단위 시험, 양성·음성 대조를 RA에서 다시 실행(sha 고정, $n$·$t_{end} − t_L$ 열), 건식 |
| P-8 | python | C-5 T4/T5 재생기 A형 기록 재구성 | `d5df6201`. 실제 A형 Chrono 기록 수용 끝남(C-1 보고: `settings_equal` 참, `t4_0` 참, 음성 대조 차이 21건) | [정의 A-7] |
| C-1 | cad | Chrono `run_S8C`·`run_S9` A형 배선과 자세 기록 | `caa70654`. 수용 시험 4/4 통과. 회귀 skip 47건을 `worktree_tests.py --remove-new-pycache`로 다시 돌려 305개 중 299 통과, 0 실패, skip 6(`c1r_impl_20261128_evidence/tests/wt_skip47.json`) | **skip 허용 목록**(사용자 결정 Q-U17): 아래 6건만 허용한다. 구조상 2건(`test_d8x_chrono_rows::test_refuses_without_verification_ext`, `test_las_chrono_rows::test_run_refuses_blocked_rows`), 설계상 1건(`test_s8_soil_restore::…reads_the_plan_of_this_tree`), 모듈 전역 `ROOT` 때문인 데이터 3건(`test_s9_final`의 `source_args_check_on_the_former_runs`·`final_r_s6_rows_match_their_former_batch`·`final_rep_x_check_sources`)은 보완 실행 3/3 통과(`tests/s9_final_sources.json`)로 대신한다. RA에서 같은 실행을 다시 하고 같은 6건이어야 한다 |
| C-1r | cad | C-5 A형 35행 정의 도구 | 끝남: `7931f2d8`(H_I에 포함), `04_scripts/02_chrono/v5paper_imua_chrono_rows.py`(판정 import 닫힘 밖, 범주 `exec`). 건식 35/35, I-C 2행 argv 바이트 같음, 조립 72/72 | RA에서 `manifest`·`check`를 다시 돌려 `imua_c5_manifest.json`으로 고정([A-11]) |
| G-d | 메인(cad 실행) | C-5 35행 밖 L2b 1행 A형 가동 확인(Q-U1) | 실행함(`caa70654`, 아래 값 공개) | 값은 판정·예측에 쓰지 않고 공개 |
| G-dJ | 메인 | (사용자 결정 Q-U19) TA 조립 뒤, G-d 기록에 두 경로 Chrono 판정 도구의 행 검사([A-1]·[A-2]·[A-11])와 원 러너 판정기를 건식으로 한 번 돌린다. 출력은 `imua_seal_prep/gdj_<TA7>/`(스캔 범위 밖) | 없음(Q-U20 결정 뒤 최종 TA로) | 두 경로가 이 행을 S-2 없이 받는지, 러너 판정기가 A형 `result.json`을 오류 없이 읽는지만 본다. 등급·값은 판정·예측에 쓰지 않는다. 출력은 경로 작성자에게 주지 않는다. 러너 항목 이름 목록만 4.4 관문 ID 파일에 쓴다 |
| H-D | 메인 | 볼록 껍질 DLL을 RA worktree로 복사(2.1절) | 없음(C-5 본 실행 전) | `hull-dll --apply` 기록, `check-inputs`·`preflight` 종료 0 |
| G-1 | 메인 | RA를 고정한 worktree(`git worktree lock`)와 `is_clean` | v5-imua worktree HEAD `e23a37d9`, **잠기지 않음**. TA worktree `imua-ta`(HEAD `29bdc4b1`)는 잠김 | 러너 기록 |

- **G-d 기록(공개, 판정·예측에 쓰지 않음, C-1 보고 3절)**
  - 상 순서: CHECK 0.1 s → TOUCH 4.7 → LEVEL 23.9 → DONE 63.9 → PROBE 64.0 → READY 75.9 s. 종료 규칙(첫 READY + 10 s)대로 85.9 s에 멈췄다.
  - 끝 자세(참값): roll −0.0009°, pitch 0.0034°
  - **경사계 − 참값 오차: roll 최대 0.458°**(LEVEL 시작 24.77 s, 판독 4.76° / 참 4.30°), rms 0.049°. pitch 최대 0.150°.
  - 해석(확인하지 않음): 들어 올림 과도 구간에서 가속도계 기반 경사계가 비중력 가속도와 1 Hz 필터·20 ms 지연을 함께 받은 값으로 보인다. 이 기록에는 READY → LEVEL이 없어, 4.2.1 (iv)의 $t_L$ 주변 창 오차에 대한 정보는 없다.
- J-2 비교에서 rev26 부록 A 규범 규칙(r6) 밖으로 더 빼는 TA 정체성 필드는 아래 셋뿐이다.
  1. 모든 출력의 `v5_options` 하위 나무(TA는 T26′ 대비 `v5_options.py`를 바꿈)
     - 비교 잎 가운데 checkout의 03_src·02_params 파일 sha를 담은 것은 1뿐이다.
     - 경로 1 `h6_L1_reference.json :: meta.c2_py_sha256`은 저장 입력 `h8_noise_VB.json`의 `meta`를 옮긴 값이라 TA와 무관하므로 빼지 않는다(rev26 여섯 번째 재감사 W-n).
  2. 경로 1 `head_check.json`(두 폴더)과 경로 2 `harness.json :: head_check`. 대신 기대값으로 본다.
     - `head` = `expected_head` = TA
     - `src_params_changed` = `allowed_src_changes.txt`(3.1절 대체 조건 2)의 목록
     - 경로 1 `markers` = `[]`, `exit_code` = 0, 경로 2 `ok` = 참
     - `allowed_src_changes` 기록 키(있으면): 경로·sha가 `allowed_src_changes.txt`와 같고 차이 목록이 비어 있음
  3. 인자 목록 원소 `--allowed-src-changes`와 바로 다음 원소
- 도구 판 블록(`diff_vs_existing`, `definition_changes`, `imports.*_sha256`, `common_sha256`, 도구 sha)은 rev26 부록 A의 S 범주로 이미 빠진다.

### 3.1 TA 정의, 허용 집합, RD-1 4·5 대체 조건 (수정 11, 수정 12~15 보완)

**사실**(git 확인. 내용은 열지 않고 이름만 봤다. 경로 2 폴더는 개수만 셌다)
- T26′는 M4 위 단일 커밋이다.
  - M4 대비 37파일: `.gitattributes` 1, `04_scripts` 3, `05_tests` 3, `06_analysis` 30
  - 03_src·02_params 변경은 0이다.
- H_I `e23a37d9`는 M4의 후손이다(M4 → `976aa771` → v5-imua … `b0416724` → `32ed04fc` → `caa70654` → `27af79c0` → `7931f2d8` → `e23a37d9`). `7931f2d8..e23a37d9`의 변경은 `04_scripts/04_hydraulic/coupled/imua_expected_sensor.py`와 `05_tests/unit/test_imua_expected_sensor.py`뿐이다(Q-U18). 수정 11 때 후보 `b0416724`는 M4 대비 2,787파일이었다. 경로 2 폴더 변경은 0이다. 파일 수 전체는 `ta_allowed_changes.tsv`에서 다시 센다(10절).
- 두 쪽이 모두 바꾼 파일은 둘이다: `.gitattributes`와 `04_scripts/04_hydraulic/coupled/judge4368_common.py`.
- `git diff --name-only R2..TA -- 03_src 02_params`는 14파일이다(`29bdc4b1`에서 확인, 2026-11-29). `R2..M4`의 03_src·02_params 변경은 0이므로 이것은 `M4..H_I`의 변경과 같다.
  - 판 5 코드(M4 → `976aa771`): `control/c2.py`, `control/extend_start_bound.py`, `control/two_pressure.py`, `hydraulics/check_open_delay.py`, `hydraulics/rod_release.py`, `hydraulics/v5_options.py`
  - A형(`976aa771` → `b0416724`): `control/c2.py`, `control/ground_contact.py`, `control/imu_outputs.py`, `control/standstill.py`, `hydraulics/v5_options.py`, `sensors/__init__.py`, `sensors/attitude.py`, `sensors/attitude_only.py`, `sensors/suite.py`, `signals.py`(모두 `03_src/outrigger_sim/` 아래)
- H_I 쪽이 바꾼 436.8 경로 1 판정·재생 파일(M4 → `b0416724`, 이름만): `chrono_rows_judge_4368.py`, `v5_resume_4368_chrono_rows.py`, `chrono_t45_replay.py`, `h6_judge_4368.py`, `h8_noise_judge_4368.py`, `judge4368_common.py`, `t4h_replay.py`. 실행 쪽 `verdict_runs.py`·`s9_batch.py`도 있다.
  - Chrono C-5 등급기 `chrono_bundle_grade_4368.py`는 R3f → M4 사이에 바뀌었다.
  - 경로 2 폴더는 R3f → M4 사이에 15파일, M4 → T26′ 사이에 13파일 바뀌었다.
- **원 판정 도구의 변경 이력**(git `log`, 이름만)
  - T4/T5 재생 도구(`04_scripts/04_hydraulic/coupled/chrono_t45_replay.py`, `03_src/outrigger_sim/control/contact_replay.py`): `f46b5ab..T26′`, `f46b5ab..R3f`, `f46b5ab..R3c(f9bc3c7)` 모두 0커밋. `f46b5ab..H_I`는 5커밋이고 모두 `chrono_t45_replay.py`이며 v5-imua 쪽이다: `d5df6201`(A형 P-8), `2e734223`(A형 P-2~P-4), `25287d7a`(자세만 출력 연구), `ad5024b6`(436.9 판 4a), `221456d8`(436.9 판 3). `contact_replay.py`는 0커밋이다. 그래서 TA에서는 rev4 R4-A2 조건 1이 성립하지 않는다 → [정의 A-9](사용자 결정 Q-U10).
  - `run_S8C.py`: `R2..T26′` 0커밋, `R2..H_I`는 `caa70654`(C-1) 1커밋. 그래서 TA에서는 rev24 CD-2 (1)이 성립하지 않는다 → [정의 A-10](사용자 결정 Q-U11).
  - 이 값은 `v5paper_imua/t45_provenance.json`(메인이 git으로 만듦, sha256 `f922e5cbeb5ce30285fab7be99e125aed489ee2b9b32da55c86bec006695c7bb`; 키 `h_i`, `base`, `r2`, `t45_blobs`(두 파일 → H_I blob id), `t45_commits`(5), `run_S8C_commits`(1))에 고정했다.
- **TA 구조(2026-11-29 조립, decision_log 836행)**
  - TA0 `d91c10e4`: 부모 T26′ `74c27846`과 H_I `e23a37d9`. `.gitattributes`는 2번 합집합 규칙으로 풀었고 결과는 경로 1 작성자의 후보 `8df78548`의 파일과 같다.
  - P1A′ `003edaeb`: TA0 위, 경로 1 `40b779b8` 재적용
  - TA `29bdc4b1`: P1A′ 위, 경로 2 `bb0734b6` 재적용
  - 재적용 파일 21개(경로 1 8, 경로 2 13) blob 같음, H_I 차이와 겹침 0
- 수정 10 3.1 1항("`T26..TA` ⊆ 허용 집합 = 갈고리·판정 모드·시험")은 위 판 5 코드와 master 쪽 판정 도구 변경 때문에 **문언 그대로는 충족할 수 없다**. 아래로 바꾼다.

**TA 조립**(메인이 한다. 각 단계의 명령·시각·결과를 `ta_identity.json`에 적는다)
1. **H_I 고정**: A형 실행 코드가 모두 들어간 v5-imua 커밋을 H_I로 정한다(`e23a37d9`). 그 뒤 실행 코드를 바꾸면 새 H_I가 되고, 아래 2~5를 처음부터 다시 한다(J-2·J-2c 포함, 앞 결과는 공개).
2. **TA0** = `git -C <저장소> worktree add .claude\worktrees\imua-ta -b imua-ta 74c27846` 다음 `git merge --no-ff <H_I>`. 첫 부모는 T26′, 둘째 부모는 H_I다.
   - 충돌은 `.gitattributes`에만 허용한다. 해결 = T26′ 판의 줄을 그 순서대로 두고, H_I 판에만 있는 줄을 H_I 순서대로 끝에 덧붙인다. 같은 줄은 한 번만 두고, 다른 줄은 넣지 않는다.
   - 그 밖의 파일에서 충돌이 나면 TA0을 만들지 않고 멈춘다(확인 필요로 올림).
   - 자동 병합 파일은 git 결과 그대로 두고 손대지 않는다.
3. **P1A·P2A**: 경로 1·경로 2 작성자(3.3절)가 각각 TA0에서 브랜치 `imua-ta-p1`·`imua-ta-p2`를 따서 커밋 하나씩 만든다.
   - **H_I가 바뀐 경우의 재적용**(사용자 결정 Q-U9): P1A·P2A를 만든 뒤 H_I가 바뀌면 메인이 새 TA0을 2대로 만든다. 그다음 각 P1A·P2A의 변경을 새 TA0 위에 그대로 다시 적용한다(`git cherry-pick`, 새 브랜치 `imua-ta-p1-r<n>`·`imua-ta-p2-r<n>`). 아래를 모두 만족하면 그 커밋을 같은 보완으로 인정한다.
     - 충돌 0
     - P1A·P2A 변경 파일 집합이 `git diff --name-only <옛 H_I> <새 H_I>`와 겹치지 않음
     - 새 커밋의 변경 파일 blob id = 옛 P1A·P2A의 blob id(파일마다)
     - 하나라도 어기면 그 경로 작성자가 새 TA0에서 다시 보완한다. 이것은 보완 횟수에 더해 공개한다.
     - 재적용 기록(옛·새 해시, blob 대조)을 `ta_identity.json`에 적는다. 재적용은 J-2·J-2c를 면제하지 않는다(새 TA로 다시 한다, 앞 결과 공개).
   - 작성자가 공식 TA0 전에 스스로 만든 병합 커밋 위의 커밋도 위 재적용 조건으로 받는다. 이때 "옛 H_I"는 그 병합에 쓴 v5-imua 커밋(`caa70654`)이다.
   - 공식 TA 전에 규칙이 바뀌어 P1A·P2A를 고치면(수정 13·14의 경우), 고친 커밋이 그 경로의 P1A·P2A다. TA를 만들기 전이므로 보완 횟수(TA 커밋 수)는 늘지 않는다. 고친 횟수와 고친 이유(규칙 판)는 구현 기록에 적는다.
   - (수정 15) TA를 만든 뒤 J-2·J-2c를 돌리기 전에 규칙 정의 차이 때문에 한 경로를 고치면(8절 Q-U20), 고친 커밋을 같은 TA0 위에 다시 재적용해 TA를 새로 만든다. 앞 TA(`29bdc4b1`)로는 J-2·J-2c·A형 판정을 돌리지 않았으므로 공개할 앞 결과는 없다. 새 TA를 만든 사실, 고친 경로·이유·횟수, 앞 TA 해시는 `ta_identity.json`과 판정서에 적는다.
4. **TA** = (수정 15, 실제 구조) TA0 위에 P1A′(경로 1 재적용 커밋), 그 위에 P2A′(경로 2 재적용 커밋)를 차례로 얹은 두 커밋의 끝이다. P2A′가 TA다. 트리 = TA0 트리 + P1A 변경 + P2A 변경이다(두 변경 파일 집합은 겹치지 않는다, 대체 조건 3). 수정 14의 "TA0 위 단일 커밋"은 이 구조로 바꾼다. 트리 조건과 재적용 조건이 같으므로 판정에 영향은 없다(공개).
5. TA worktree(`.claude\worktrees\imua-ta`, HEAD = TA)에 `git worktree lock`을 걸고 `core.autocrlf=true`로 둔다.

**A형 허용 집합** `ta_allowed_changes.tsv`(메인이 TA 조립 뒤 기계적으로 만든다)
- 꼴: UTF-8, LF, 탭 구분. 열은 `path`, `side`, `category`, `evidence`다.
- 줄 = `git diff --name-only T26′..TA`의 각 파일이다. 정렬하고, 줄 수를 머리에 적는다.
- `side`(닫힌 목록)

| side | 뜻 | blob 규칙 |
|---|---|---|
| `I` | H_I 쪽에서만 바뀜 | `git show TA:<f>` blob id = `git show H_I:<f>` blob id |
| `M` | 두 쪽 모두 바뀜(`.gitattributes`, 자동 병합 파일) | `.gitattributes`는 위 줄 합집합 규칙. 자동 병합 파일은 TA blob = `git merge-tree --write-tree T26′ H_I` 결과 트리의 blob |
| `P1` / `P2` | P1A / P2A가 바꿈 | TA blob = P1A′ / P2A′ blob. `M`·`I` 파일을 P1A가 고쳤으면 `P1`로 적고 원래 side를 비고에 남긴다 |

- `category`(닫힌 목록)와 요구 근거

| category | 대상 | `evidence`에 적을 것(파일마다) |
|---|---|---|
| `src` | 03_src·02_params | (i) 기본 경로 비트 동일 시험의 pytest node id(TA에서 통과, skip 0. 옵션 뒤에만 닿는 변경(판 5 4파일 등)은 옵션을 끈 명령이 같은지 확인하는 시험). (ii) 정체성 관문 I-H·I-C(3절, 전체 근거). (iii) 판정 import 닫힘에 들면 J-2·J-2c 가운데 해당하는 것 |
| `judge` | 판정 import 닫힘(`ta_closure.json`) 안의 `04_scripts`·`verif_matrix/scripts`·경로 2 폴더 파일 | 하네스 판정 닫힘이면 J-2, Chrono C-5 판정 닫힘이면 J-2c(둘 다면 둘 다). 원 판정 도구(`chrono_t45_replay.py`·`run_S8C.py`의 판정 분기)는 [정의 A-9]·[A-10]의 조건 기록도 근거다 |
| `exec` | A형 실행 닫힘 안이고 판정 닫힘 밖인 `04_scripts` | 기본값 스모크 `commands_sha256` 같음(구현 보고 3절 9런 꼴, RA에서 다시) + I-H. Chrono 실행 파일(`run_S8C.py`·`run_S9.py`·`imua_chrono.py`·`v5paper_imua_chrono_rows.py`)은 C-1 비트 동일 시험(인자 없음, 짧은 행)을 RA에서 다시 + I-C + C-1 회귀(skip 허용 목록 6건, 3절) |
| `tool_other` | 두 닫힘 모두 밖인 `04_scripts`(판 5·J-P3 도구, `imua_check*`, 분류·기대 블록 생성 스크립트 등) | 닫힘 밖임(`ta_closure.json` 항목) |
| `test` | `05_tests` | 닫힘 밖임 |
| `data_doc` | `06_analysis`·`00_docs`·`.claude`·`CLAUDE.md` 등 코드가 아닌 것 | rev26 2절 W의 추적 자료 목록 밖임. W 안이면 `data_doc_w`로 적고 J-2(+J-2c)를 근거로 한다. 지금 후보에서 W 패턴에 걸리는 것은 `verif_matrix/v5_resume_4368_harness_judgement.md`·`v5_resume_4368_judgement.md` 2개다(판정서, 봉인 확인 대상 규칙 파일 아님) |
| `attr` | `.gitattributes` | 3.2절 줄바꿈 점검 |

- **판정 import 닫힘**: 경로 1 판정 실행본(J-2·J-2c·A형)이 부르는 진입 스크립트와, 경로 2 도구 폴더 진입 스크립트에서 출발한 정적 import 닫힘이다. 실행 시 읽는 도구 스크립트도 포함한다(rev26 W 표: `r79_sensor_judge.py`, `cmd_openloop` 등). 두 경로가 직접 실행하는 원 판정 도구(`chrono_t45_replay.py`, `run_S8C.py judge`와 그 import)도 포함한다.
- **A형 실행 닫힘**: 2.1절 명령의 진입 스크립트(`run_v5.py`, 화면 4개, Chrono `run_S8C`·`run_S9`·`s9_batch.py`, `v5paper_imua_chrono_rows.py`)에서 출발한 정적 import 닫힘이다.
- 두 닫힘은 메인이 경로를 가리지 않는 기계 도구로 TA에서 만든다(도구와 sha는 10절 칸). 결과 `ta_closure.json`을 고정한다. 경로 작성자는 이 일을 하지 않는다. 한 파일이 두 닫힘에 모두 들면(`run_S8C.py`) `judge`로 적고 `exec` 근거도 함께 적는다.

**RD-1 4 대체 조건**: 메인이 A형 판정 전에 git으로 확인하고 `ta_identity.json`에 기록한다.
1. `ta_allowed_changes.tsv`의 `path` 집합 = `git diff --name-only T26′..TA`(**같음**, 줄 수 포함). 각 줄의 `side` blob 규칙이 성립한다. 모든 줄에 `category`와 그 category가 요구하는 `evidence`가 있다.
2. `git diff --name-only R2..TA -- 03_src 02_params` = `category = src` 줄 집합(같음). 이 목록을 `allowed_src_changes.txt`로 고정해 `--allowed-src-changes`에 준다.
   - 꼴: UTF-8, LF, 한 줄에 저장소 상대 POSIX 경로 하나, 사전순 정렬, 빈 줄 없음, 끝 LF
   - TA `29bdc4b1`에서 14줄이다.
3. P1A·P2A의 변경 파일 집합이 서로 겹치지 않는다. 03_src·02_params와 A형 실행 닫힘 파일을 포함하지 않는다. `git diff --name-only RA..TA -- 03_src 02_params`가 비어 있다.
   - 수정 10 3.2 끝의 "RA ⊆ TA의 03_src 변경 집합"을 이 조건으로 바꾼다. 실행 코드와 판정 코드가 같은 03_src(태그 술어 포함)를 쓴다.
4. J-2 통과(3.2절)
5. J-2c 통과(3.4절). J-2c가 불일치면 C-5만 판정하지 않는다(6절).
6. rev26 2절 W의 규칙 파일과 추적 자료 가운데 TA에서 blob이 T26′과 다른 것이 `category = data_doc_w` 줄과 같다. 봉인 확인 대상 규칙 파일(rev26 부록 A의 34개, rev26 원판·정오 1~3과 `.sha256`) 가운데 바뀐 것은 0이다.
7. [정의 A-9] (a)·(b)와 [정의 A-10] (a)~(d)를 메인이 git으로 따로 확인한다. 두 경로 도구가 같은 조건을 각자 확인하는 것과 별개다.

**RD-1 5 대체**
- A형 판정, J-2, J-2c는 HEAD = TA인 TA worktree에서 돈다. 원 판정 도구를 직접 실행하는 단계도 TA worktree의 코드로 한다([정의 A-9]·[A-10]).
- head-check는 `--allowed-src-changes allowed_src_changes.txt`로 준 목록만 허용 변경으로 받는다. A형 판정(`--tag-mode imua`), J-2·J-2c(436.8 모드)에 같은 목록 파일을 준다.
- T26′ 재판정(rev26 5단계)은 끝났고 다시 하지 않는다.
- 경로 2 실행본 자체의 PowerShell 관문(`Test-CheckoutState`)에는 도구 인자가 닿지 않는다. 그래서 A형 판정·J-2·J-2c 실행본 모두 3.2절 3번처럼 고쳐, 대체 조건 2의 목록과 같은지 본다.

### 3.2 J-2 실행본 (rev26 5단계 2회차 실행본 + 아래 변경, 이것뿐)

- 기준
  - rev26 정오 3의 두 2회차 실행본 `v5_resume_4368/rev26_run2/run_judgement_path1_rev26b.ps1`·`run_judgement_path2_rev26b.ps1`(정체성 `rev26_run2/t26b_identity.json`)
  - 비교 기준 출력은 `v5_resume_4368/judge_rev26_74c2784/{harness_path1,harness_path2}/`와 비교기 출력 `rev26_stage5_run2/compare_r4_rev26b.json`이다(정체성 정본 `rev26_stage5_run2/stage5_record.json`).
- **실행 전제**(사용자 결정 Q-U15): 실행본의 `Assert-CleanTree`는 cwd(메인 checkout)의 추적 파일 상태를 본다. 그 줄은 바꾸지 않는다. 대신 메인이 J-2·J-2c·A형 판정 직전에 메인 checkout의 추적 파일 변경을 0으로 만든다(커밋. 사용자 파일의 미커밋 변경은 사용자 승인 뒤 커밋하거나 보관한다). 명령·시각·`git status --porcelain --untracked-files=no` 출력을 `ta_identity.json`에 적는다.
- **봉인 입력 sha의 위치(수정 15, 두 경로 보고 확인 필요 각 2·4)**: J-2·J-2c 실행본은 도구 인자 목록을 2회차·R3f 실행본과 같게 둔다(아래 바꾸는 줄 밖의 인자를 더하지 않는다, r6 인자 비교 때문). 그래서 `allowed_src_changes.txt`·`t45_provenance.json`의 봉인 sha는 **도구 인자로 주지 않고** 다음 둘로 본다.
  - 메인: J-2·J-2c 시작 직전에 두 파일의 sha256을 재서 봉인값(10절)과 같은지 보고 `ta_identity.json`에 적는다. 다르면 시작하지 않는다.
  - 실행본: 실행본 안의 관문(경로 2 `Test-CheckoutState`·자리 확인 등)이 sha를 보는 것은 허용한다(도구 인자가 아니므로 인자 비교에 닿지 않는다). 어느 경로가 실행본에서 보는지는 실행본 diff로 공개한다.
  - [정의 A-9]·[A-10] 확인 단계처럼 J-2c에서 새로 도는 단계(3.4절)는 그 단계의 도구 인자로 sha를 준다. 그 단계 출력은 비교 대상이 아니다(`j2c_excluded_fields.json`).
  - A형 판정 실행본(3.5절)은 [정의 A-6]대로 도구 인자로 sha를 준다.
- 바꾸는 줄(줄 번호는 J-2 실행본을 쓸 때 2회차 실행본 기준으로 고정한다)
  1. 기대 HEAD·비교 커밋(경로 1 `$M4`·`$R4`, 경로 2 `$M4`·`$R4`): T26′ → TA
  2. worktree → `C:\workspace\outrigger_control\.claude\worktrees\imua-ta`(3.1절 5)
     - 경로 1 `$Judge`·`$Co`가 이 경로를 가리킨다.
     - 경로 2는 `$WT`(→ `Set-Location`·`$P2`·`$V5c`)가 이 경로를 가리킨다.
  3. 경로 2 관문 `Test-CheckoutState`의 03_src 확인: "`git diff --name-only $R2..$M4 -- 03_src 02_params`가 비어 있음" → "그 목록이 `allowed_src_changes.txt`와 같음"
  4. 경로 2 `$AllowListPath2` → TA blob 값(`git show TA:<파일>` raw 바이트 sha256)
  5. 두 경로에서 head-check를 하는 호출(경로 1 `head-check`, 경로 2에서 `--expect-head`를 받는 단계)에 `--allowed-src-changes <allowed_src_changes.txt>`를 더한다.
  6. 출력 폴더 줄 → `v5_resume_4368/judge_j2_<TA7>/{harness_path1,harness_path2}`
- 그대로 두는 것
  - cwd·입력 루트(메인 checkout)
  - 입력 기준 인자: 경로 2 `--data-root $Repo` 9개 호출, 경로 1 h11 `--las-k1-dir 06_analysis/02_control/v5_rerun/las_k1`·family_table `--data-root .`(rev26 2절)
  - 인터프리터, 그 밖의 줄
- **통과 조건**(모두)
  - (가) rev26 부록 A 규범 규칙 **r6**(`rev26_e2_fixed/excl_fields_r6.py`, sha `ce5208a8…`, 각 쪽 자기 인자)에 3절 J-2 제외 셋을 더해 비교했을 때 diff 0
  - (나) 종료 코드가 2회차와 같다(경로 1 = 1, 경로 2 = 0)
  - (다) 비교기 `compare_r4.py`(sha `8ff3d32b…`)를 2회차와 같은 인자로, 폴더만 바꿔 돌린 결과가 `compare_r4_rev26b.json`과 같다(같은 2항목). 시각·폴더 토큰은 r6 I·NT 규칙으로 뺀다.
  - 다르면 TA의 변경이 436.8 판정에 효과가 있다는 뜻이다. 설정 결함으로 보고 A형 묶음을 시작하지 않는다.
  - 두 경로 모두 T26′에 있던 `--tag-mode imua` 동작을 [정의 A-1]·[A-4]로 바꿨다. J-2는 2회차 실행본의 인자 그대로(모드 인자 포함) 같은 출력이 나는지 보므로, 이 변경이 rev26 기록에 영향이 없는지를 함께 확인한다.
- **J-2는 TA 커밋당 1회**다. 다시 하려면 TA를 새로 고정하고, 그 사실과 앞 결과를 공개한다. **J-2 출력은 rev26 낱말로 쓰지 않는다.**
- `ta_identity.json`에 고정할 것
  - TA·TA0·P1A′·P2A′·H_I 전체 해시, 재적용 원본(경로 1 `40b779b8`, 경로 2 `bb0734b6`), TA0 병합 해결 기록, 재적용 기록(blob 대조 21파일), Q-U20에 따른 TA 재조립 기록(있으면)
  - `ta_allowed_changes.tsv`·`allowed_src_changes.txt`·`ta_closure.json`·`t45_provenance.json`·`j2c_excluded_fields.json`과 각 sha
  - [정의 A-9] (a)·(b), [정의 A-10] (a)~(d)의 확인 기록(커밋 목록, blob id, 판정 분기 소스 sha)
  - J-2·J-2c 실행본 sha와 기준 실행본 대비 diff, `$AllowListPath2` 표, 봉인 입력 sha 확인 기록(위)
  - worktree 경로와 `core.autocrlf`, 메인 checkout 깨끗함 기록
  - 외부 도구·환경(rev26 `t26b_identity.json`과 같은 항목)
  - 입력 기준 표와 TA 구현 기록의 대조(TA가 더한 site 포함)
  - `imua_expected_imu_sensor.json` 생성 명령·인터프리터·sha(1.1절)
- **TA worktree 깨끗함(W-i)**
  - 메인이 J-2, J-2c, A형 판정 실행 각각의 시작 직전과 끝난 직후에 `git -C <TA worktree> status --porcelain`(추적·비추적 모두)이 비어 있는지 본다.
  - 명령·시각·출력을 `ta_identity.json`의 `wt_status_before`·`wt_status_after`(실행별)에 적는다.
  - 시작 전에 비어 있지 않으면 시작하지 않는다. 끝난 뒤라면 설정 결함으로 보고한다.
- J-2 전에 verif가 할 점검
  - 실행본: `ps1_lint.py` 종료 0, diff가 위 변경뿐
  - `.gitattributes`·줄바꿈
    - TA worktree에서 rev26 4′ W-l 대상 4개 파일(rev26 `.md`·`.sha256`·`excl_fields_r5.py`·`rev26_excluded_fields_r5.json`)과 정오 2의 r6 파일이 `unset`·`w/lf`인지 본다. 폐기본은 `unset`만 본다.
    - `git diff T26′..TA -- .gitattributes`의 더한 줄 = (`git diff M4..H_I -- .gitattributes`의 + 줄) ∪ (A형 규칙 파일 `-text` 줄)이고, 지운 줄은 0이어야 한다.
  - 입력 기준 점검(TA 코드 기준)
  - 줄바꿈 잎 점검: TA worktree `v5_options.py` raw sha = TA blob의 CRLF 꼴 sha. 이 잎은 J-2 제외 1로 빠지므로 기록만 한다.
- J-2 비교의 새 출력 쪽 인자
  - 커밋 TA, 출력 토큰 `judge_j2_<TA7>`, J-2 실행 창
  - `--main-root C:\workspace\outrigger_control --checkout-root <TA worktree>`
  - `--allowed-src-changes`·`--data-root` 쌍은 r6 규칙이 인자 목록에서 이미 뺀다.

### 3.3 TA 작성 명세 (경로별 새 인스턴스 2개, 수정 11, 수정 13~15 보완)

- **작성자 조건**
  - 경로 1·경로 2를 각각 새 python-expert 인스턴스가 쓴다. 두 인스턴스는 436.8 H-3·H-4·C-5 출력과 판정 후 감사의 해당 줄, A형 실행 출력을 읽지 않은 인스턴스여야 한다.
  - P-2·P-5~P-8 구현 인스턴스(구현 보고 `impl_resume_20261128.md` 작성자)는 두 경로 어느 쪽도 맡지 않는다.
  - 두 작성자는 서로의 코드·출력·브랜치를 열지 않는다. 같은 정의는 3.3.1 문장만으로 각자 맞춘다.
  - **지금 두 작성자의 자격은 유지한다**(사용자 결정 Q-U12 (가), 2026-11-29). 판정서 한계 절에 다음을 그대로 적는다(수정 15 정정: "4줄" → "6줄"): "경로 1 TA 작성자는 R3f 실행본 위치를 찾던 Grep 출력 40줄 가운데 436.8 Chrono 판정서(`v5_resume_4368_judgement.md`)의 C-5·R3f 결과 문장 6줄을 보았다: 51행 J-P3 위반 0행(두 경로), 88행 S9SL 2행의 427.9 `allowed_stop` 읽기, 361행 PS-c 행정 항목 값과 pass, 372행 등급 항목 두 경로 일치·판정 다름 0·READY 없는 C-3 행 없음, 413행 T4·T5 대상 18행 pass와 T4-0, 596행 V0 L2b 3행 t_lift 기준과 값. 경로 1 작성자의 첫 보고(`ta_p1_20261128.md` 9절)는 이것을 4줄로 적었고 보완 보고(`ta_p1_r14_20261129.md` 확인 필요 1)에서 바로잡았다. 두 경로 TA 작성자는 규칙 초안 수정 11 전문을 받아 상대 경로 몫 절(3.3.2 / 3.3.3)을 읽었고, 경로 2 작성자는 수정 14를 읽을 때 3.3.4(넘김과 넘김 금지)도 읽었다. 본 것은 436.8(현행 IMU) 결과와 규칙 문장이고, A형 결과와 상대 경로 코드·출력은 아니다. TA 도구는 합성 고정물로만 개발했고, 436.8 행에서는 J-2·J-2c가 기존 출력과 기계적으로 비교한다."
- **보완 한 번 = P1A 하나 + P2A 하나.** 개발 시험은 합성 고정물로만 한다. 판정 도구를 436.8 저장 결과와 A형 출력에 돌리지 않는다(J-2·J-2c·A형 판정·G-dJ는 메인이 1회씩 한다).
- 구현 기록(각자 자기 경로 행만): 근거 정의 문장(이 문서 절·[정의] 번호), 바뀐 하위 명령 표, 입력 경로 기준 표(rev26 3절 꼴), 모드별 동작 표, [정의 A-4] 부르지 않는 하위 명령 목록, [정의 A-12] 대응 표, 출처 확인 기록 키 이름(3.3.2·3.3.3 끝 글머리)

#### 3.3.1 공통 [정의] 블록 (두 작성자에게 글자 그대로 넘긴다)

- **[정의 A-1] 태그 모드**
  - 실행 인자 `--tag-mode {4368,imua}`(T26′에 있는 인자)에 값 `imua`의 동작을 더한다. 기본값은 `4368`이고 그 동작은 바꾸지 않는다.
  - `imua`일 때 기대 태그는 다음과 같다.
    - D-1·U-3: V0 → `final_C4G2_LAS_K1_IMUA`, VB → `final_C4G2_P3_LAS_K1_IMUA`
    - U-6: C2 → `final_C4G2_P3_LAS_K1_IMUA`, ABL → `ABL_LAS_K1_IMUA`, IND → `IND_IMUA`, IND_LAS → `IND_LAS_IMUA`
    - C-5: 같은 사례 이름의 436.8 C-5 행 기대 태그(그 행 argv의 `--expect-controller` 값)에 `_IMUA`를 붙인 것([정의 A-11]). V0·V0v 행은 `final_C4G2_LAS_K1_IMUA`, VB·LS1~LS4 행은 `final_C4G2_P3_LAS_K1_IMUA`가 된다.
  - U-6은 rev26 R26-3의 두 필드 읽기 규칙 그대로다(`records[].controller`와 `records[].v5.controller_tag`, 대응 문자열과 그대로 같을 때만 통과).
  - 그 밖은 S-2다. 접미사가 없는 맨 태그도 S-2다. 접미사를 떼는 술어는 쓰지 않는다(③ 판별 제외). 모드는 출력에 새 키로 적지 않는다.
  - T26′의 `imua` 모드 동작(있던 것)은 이 정의와 [A-4]로 대체한다. `4368` 모드 동작은 그대로다.
- **[정의 A-2] `imu_sensor` 블록**
  - `imua` 모드에서 판정 줄·행마다 `imu_sensor` 블록을 읽는다. 위치는 D-1 줄 최상위 `imu_sensor`, U-3·U-6 레코드 `v5.imu_sensor`, Chrono `result.json :: controller_meta.imu_sensor`다.
  - 봉인 파일 `v5paper_imua/imua_expected_imu_sensor.json`의 칸과 비교한다. C2·ABL 하네스는 `harness_c2`, IND·IND_LAS는 `harness_ind`, Chrono는 `chrono_c2`다. `chrono_c2`가 null이면 C-5는 입력 오류다.
  - **JSON 값 같음**: 두 값의 JSON 형(객체·배열·문자열·수·참거짓·null)이 같고 다음을 만족한다. 객체는 키 집합이 같고 키마다 값이 같다(순서 무관). 배열은 길이가 같고 자리마다 값이 같다. 문자열은 문자열이 그대로 같다. 수는 수끼리 수치가 같다(`1`과 `1.0`은 같다). 참거짓은 참거짓끼리만 같다(`true`와 `1`은 다르다). null은 null과만 같다.
  - 없거나 다르면 S-2다.
  - `4368` 모드에서는 읽지 않는다.
- **[정의 A-3] 판정 행 수**
  - `imua` 모드의 판정 행 수는 H-1 868, H-3 2,228, H-4 726(IND_LAS 기록 242는 따로), C-5 35다. 다르면 설정 결함이다.
  - 판정 행이 0이면 판정 불가다(통과 아님).
- **[정의 A-4] 묶음 범위**
  - `imua` 모드가 내는 묶음은 H-1(줄 결과만, 묶음 낱말 없음), H-3, H-4(+ IND_LAS 기록), C-5뿐이다.
  - 다른 묶음의 칸은 만들지 않는다. 묶음을 모으는 하위 명령(목록·종합)은 이 네 묶음만 모은다. 종합 최악값은 H-3·H-4·C-5로만 낸다.
  - 네 묶음 가운데 입력이 없는 것은 판정 불가다.
  - 436.8에서 기록 전용이던 하위 명령·도구(묶음 낱말·행 등급에 들어가지 않던 것)는 `imua` 실행본에서 부르지 않는다. 각 경로는 부르지 않는 하위 명령 목록을 구현 기록에 적는다.
- **[정의 A-5] `--allowed-src-changes <파일>`**
  - 파일 꼴: UTF-8, LF, 한 줄에 저장소 상대 POSIX 경로 하나, 사전순 정렬, 빈 줄 없음, 끝 LF
  - HEAD·03_src를 확인하는 하위 명령은 03_src·02_params 변경 집합이 이 목록과 **정확히 같을** 때만 그 변경을 허용한다. 목록 밖 변경이 있거나, 목록에 있는데 바뀌지 않았으면 기존 멈춤과 같은 표지를 낸다.
  - 이 규칙은 03_src·02_params를 R2와 비교하는 모든 확인에 쓴다. 원 판정 도구를 직접 실행하기 전의 코드 확인(rev24 CD-2 (1)의 `03_src` 부분 등)도 포함한다.
  - 인자가 없으면 기존 동작(허용 없음)이다.
  - 03_src 변경을 보지 않는 도구는 이 인자를 받아 기록만 하고, 파서에서 거부하지 않는다.
  - "기록"은 콘솔 출력이나 출력 JSON 가운데 하나 이상에 경로·sha를 남기는 것이다. 출력 JSON에 새 키로 남기면 그 키 이름을 구현 기록에 적는다(J-2·J-2c 비교에서 기대값 확인으로 바꿔 뺀다).
- **[정의 A-6] 입력 기준**: T26′ 그대로다(경로 2 `--data-root`, 경로 1 실행본 인자). A형 입력도 같은 기준을 따른다. 도구 저장소에서는 rev26 2절 W만 읽는다.
  - A형 봉인 입력(`v5paper_imua/`의 `imua_expected_imu_sensor.json`, `allowed_src_changes.txt`, `imua_c5_manifest.json`, `t45_provenance.json`)은 **메인 checkout**(데이터 쪽)에서 읽는다. TA 트리에는 봉인 커밋이 없기 때문이다. 경로는 인자로 받는다.
  - (수정 15) 봉인 sha의 전달: **A형 판정 실행본과, J-2c에서 새로 도는 출처 확인 단계([A-9]·[A-10])는 도구 인자로 봉인 sha를 준다.** sha가 다르면 입력 오류(종료 2)다. **J-2·J-2c에서 436.8 실행본 그대로 도는 도구 호출에는 sha 인자를 더하지 않는다**(인자 목록이 기준 실행본과 같아야 한다). 그 호출의 `allowed_src_changes.txt` sha는 메인과 실행본 관문이 본다(3.2절). 도구는 sha 인자를 받으면 확인하고, 받지 않으면 기록만 한다.
- **[정의 A-7] C-5 T4/T5의 A형 행**
  - A형 행(기대 태그와 `imu_sensor` 블록이 둘 다 있는 행)도 436.8 정의 그대로 판정한다. 행에 기록된 실행 설정으로 감시기 설정을 다시 만들고, 대체 없이 재생한 하한이 실행 기록 하한과 같을 때(상대 1e-12)만 T4/T5를 판정한다. 같지 않으면 판정 불가다.
  - A형 행의 실행 설정 = 기록된 436.8 설정에 1절 A형 설정(자세만 출력, 탐침 자세 단서 끔, D1′ `explained`, `v5_A` 게인)을 **마지막에** 적용한 것이다.
  - 태그와 블록 가운데 하나만 있거나, 블록이 [정의 A-2]와 다르거나, 프리셋과 게인이 다르면 재생하지 않고 S-2다.
- **[정의 A-8] 문턱**: 새 문턱은 없다. 436.8·rev26 정의와 문턱 비교 규칙을 그대로 쓴다.
- **[정의 A-10] 원 러너 판정기 코드 확인(rev24 CD-2 (1)의 TA 대체, 사용자 결정 Q-U11)**
  - 적용: 경로가 L2b 행의 원 러너 판정기(`run_S8C.py judge`, 판정 본체 `outrigger_sim.verify.s8_control`)를 직접 실행할 때(J-2c와 A형 C-5). 원 판정기는 TA worktree의 코드로 돌린다.
  - CD-2 (1)의 "원 판정기 코드(`03_src`, `run_S8C.py`·`run_S6C.py`)가 R2와 diff 0" 대신 아래를 **모두** 확인한다. 하나라도 어기면 S-11이다.
    - (a) `03_src`·`02_params`: [정의 A-5]
    - (b) `run_S6C.py`: `git diff --name-only R2 <HEAD> -- 04_scripts/02_chrono/run_S6C.py`가 비어 있다.
    - (c) `run_S8C.py`: `git log --format=%H R2..<HEAD> -- 04_scripts/02_chrono/run_S8C.py`의 커밋 목록(집합과 개수)이 봉인 파일 `t45_provenance.json`의 `run_S8C_commits`(지금 `caa706542ded002f03c4e84a23a8211858d93a93` 하나)와 같다.
    - (d) 판정 분기 불변: R2 blob과 HEAD blob의 `run_S8C.py`에서 아래 **구간**의 소스가 같다(줄바꿈을 LF로 맞춘 바이트 비교).
      - 판정 분기 구간 = `main` 함수 안의 `if args.action == "judge":` 문(파이썬 AST `If` 노드)의 **조건식과 본문(`body`)**이다. 그 `If`의 `orelse`(뒤따르는 `elif`·`else`)는 넣지 않는다. R2와 H_I에서 이 `if`는 `orelse`가 없는 단독 문이다(`run_S8C.py` 4501~4529행 @`e23a37d9`; 다음 문은 4530행의 별개 `if`).
      - 정의 구간 = 판정 분기 구간 안에 **직접** 나오는 이름(`Name` 노드) 가운데 `run_S8C.py` 최상위에서 묶인 이름 각각에 대해, 그 이름을 묶는 최상위 문(함수 정의, 클래스 정의, 대입, `import`·`from … import` 문)의 소스다. 전이적으로 따라가지 않는다. 판정 분기 구간 안의 지역 import(본문 안의 `from … import …`)는 판정 분기 구간 비교에 이미 들어 있다.
      - 이름 집합 자체도 같아야 한다(R2와 HEAD에서 같은 이름 목록).
  - 판정서에 실행 커밋, `run_S8C.py`·`run_S6C.py` sha256, (c) 목록, (d) 판정 분기 구간·정의 구간 sha256(R2·HEAD)과 이름 목록을 적는다.
  - 436.8 행에서 결과가 같다는 근거는 J-2c의 러너 판정 재계산 비교(3.4절)다. 이 정의는 rev24 CD-2 (2)·(3)과 한계 공개 문장을 바꾸지 않는다.
- **[정의 A-11] C-5 A형 행 목록과 행 속성**
  - 행 목록 = `v5paper_imua/imua_c5_manifest.json`(RA checkout에서 `v5paper_imua_chrono_rows.py manifest --out`으로 만들고 sha 고정)의 `batches.V5-IMUA-C5` 블록(35행).
  - (수정 15) 실제 배치 폴더의 `imua_rows.json`(C-1r `run`이 쓴 파일. 같은 생성 함수의 `batches.V5-IMUA-C5` 블록)과 위 블록을 **블록 전체**로 [정의 A-2]의 "JSON 값 같음"으로 비교한다(`n`, `rows`, `list_sha256`, `est_sum_s`, `engines` 등 블록의 모든 키). 다르거나 없으면 설정 결함(S-15)이다. 판정에 든 C-5 사례 집합도 블록의 `rows[].case` 집합과 같아야 한다.
  - 행 속성(LS 분류, 설정 V0·VB·V0v, 사건 행 판별에 쓰는 행 목록 값 등 436.8 행 목록이 주던 값) = 같은 사례 이름의 436.8 행 목록(`chrono_rows_manifest.json`, rev9 R9-4·rev10 R10-1) 항목 값 그대로다. A형 행의 `batch.json` 행 설정(`v5_setting`)·argv와 대조해 다르면 S-2다. argv 대조는 "436.8 argv 꼬리에서 `--expect-controller` 값만 `_IMUA`로 바꾸고 끝에 `--imu-model inclinometer --imu-gains v5_A`를 붙인 것과 토큰이 그대로 같음"이다.
  - 기대 태그는 [정의 A-1] C-5 문장이다.
  - L2b 행 폴더 = 그 배치 `batch.json`의 `cases[].s8c_check.batch_dir` 아래 `<--only 사례>` 폴더다. `<case>.log` 마지막 `batch wall … -> <dir>` 줄과 같아야 한다. 둘이 다르거나 없으면 그 행은 입력 결측(판정 불가)이다. 태그·시각 창으로 찾지 않는다(A형 L2b `--tag`가 436.8과 같아 섞일 수 있다).
  - SCM 행 폴더 = `<배치 폴더>/<case>/`다.
- **[정의 A-12] 436.8 하네스 정체성·예측 관문의 A형 처리(사용자 결정 Q-U14)**
  - (가) 436.8 사전 예측 앵커(P-1·P-2 비트 앵커, rev1 RV1-5·rev13 R13-3)와 앵커에만 기대는 확인: **해당 없음**이다. A형 줄의 명령 해시는 정의상 436.8과 다르다. 같은 커밋의 현행 IMU 재현은 I-H 정체성 관문(3.5절)이 맡는다. 판정서에 "해당 없음(A형)"으로 적고 판정 불가로 세지 않는다.
  - (나) 실행 정체성 관문(러너 사이드카·실행 커밋·import 점검·옵션 × 단계 겹침 표·러너 로그 오류): 같은 정의를 A형 러너 폴더에 적용한다. 기준 커밋은 R2 대신 RA, 러너 폴더는 `run_b9f5707/` 대신 A형 러너 폴더(2절 러너 요건)다. 겹침 표는 A형 인자(`--imu-model`·`--imu-gains`·`--expect-controller …_IMUA`)를 더한 판을 실행 전에 만든다.
  - (다) 분류 항목 가운데 앵커에 기대지 않는 것: A형 줄에 같은 정의로 적용한다. 앵커에 기대는 부분만 (가)다.
  - 각 경로는 자기 도구의 해당 하위 명령을 (가)·(나)·(다)로 나눈 표를 구현 기록에 낸다.
- **[정의 A-13] A형 H-3·H-4의 G-3 입력(사용자 결정 Q-U13)**
  - u3 원판 7절 G-3(V0 설정 = 옵션 없음)은 A형에서 새로 돌리지 않는다. 각 경로는 436.8 R4에서 **자기 경로가 낸** H-11 G-3 결과(R2, 참)를 그대로 G-3 입력으로 쓴다. 다른 경로의 H-11 출력은 읽지 않는다.
  - (수정 15, 경로 1 보고 확인 필요 3) "436.8 R4 출력"은 **R4 원 판정 폴더 `v5_resume_4368/judge_932f1fb/harness_path<자기 경로 번호>/`**의 자기 H-11 출력이다. rev26 2회차 폴더(`judge_rev26_74c2784/`)의 같은 출력은 쓰지 않는다. 실행본은 쓴 파일의 sha256을 남긴다.
  - 근거: G-3은 v5 옵션 배선의 검사이고 A형 인자와 따로 놓인 배선이다. RA에서 그 배선이 R2와 같다는 것은 I-H 정체성 관문(현행 IMU 50줄 명령 해시 = 436.8)이 본다. I-H가 통과하지 않으면 A형 판정 자체를 하지 않는다(3.5절).
  - 판정서 한계 절에 "A형 V0 = A형 옵션 없음은 A형에서 직접 돌려 확인하지 않았다(436.8 H-11 + I-H로 대신)"를 적는다.

#### 3.3.2 경로 1 작성자(P1A)만

- 대상
  - `resume4368_judge.py` head-check와, `--expect-head`를 받는 경로 1 판정 스크립트 전부: [정의 A-5]
  - 태그를 판정하는 경로 1 하위 명령 전부(하네스 H-1·H-3·H-4, Chrono C-5 등급기): [정의 A-1]~[A-4]
- C-5 재생
  - H_I에 이미 있는 경로 1 재생기(P-8)는 다시 쓰지 않는다.
  - C-5 등급기가 A형 행을 그 재생 경로로 넘기는지 확인하고 구현 기록에 파일:행으로 적는다.
  - 고칠 곳이 재생기 안이면 P1A가 아니라 H_I 쪽 수정으로 한다(새 H_I → 3.1절 TA 조립을 처음부터).
- H-12 하네스 T4h 재생은 `imua` 모드에서 부르지 않는다. `_IMUA` 거부 동작은 바꾸지 않는다.
- `u3_judge_k1.py`(436.8 원판 7.1의 사본, R5-A2 기록 전용)와 `u3_judge_4368 --k1-report`는 `imua` 실행본에서 부르지 않는다([정의 A-4] 끝 문장). 그래서 `u3_judge_k1.py`에는 A형 모드를 넣지 않는다.
- Chrono 실행본(J-2c·A형)에는 head-check가 없으므로, 원 러너 판정기와 t45 재생을 돌리기 전에 [정의 A-5]와 [정의 A-10] 확인 단계를 둔다(`head-check --expect <TA> --r4 <TA> --allowed-src-changes …`와 [A-10] (b)~(d)). 구현 위치(하위 명령 또는 실행본 단계)는 작성자가 정하고 구현 기록에 적는다.
- Chrono 실행본(J-2c·A형)의 원 러너 판정기는 TA에서 다시 돌린다(R3c 러너 판정 출력 재사용 안 함, 3.4절). A형 실행본의 `--runner-judge-dir`는 그 출력 폴더다. t45 짝짓기 기준(`--t45-reference-judge`·`--t45-cases-script`)은 같은 실행본 안에서 TA로 새로 만든 러너 판정 출력과 t45 단계이고, 그 sha를 실행본 출력에 남긴다.
- (수정 15, 경로 1 보고 확인 필요 4) 러너 판정기에 필요한 행 폴더 목록을 얻으려고 행 판정을 한 번 먼저 도는 단계(1회, 출력 `pre\`)는 **기록 전용**이다. J-2c 비교 대상은 R3f와 같은 인자로 도는 2회 행 판정 출력이다. 두 단계는 3.4절 J-2c 실행본 변경 목록에 들어 있다.
- (수정 15) 2회 행 판정·등급 출력 가운데 러너 판정 폴더 경로나 t45 짝짓기 기준 sha를 담은 키(R3f와 정의상 달라지는 키)가 있으면 그 키 이름을 J-2c 전에 구현 기록에 적는다(`j2c_excluded_fields.json` 경로 1 `excluded_fields_in_compared_outputs`에 메인이 이름을 채운다). 적지 않은 키의 차이는 J-2c 불일치로 센다.
- [A-5]·[A-10] 확인 결과를 출력 JSON에 남기면 그 블록 이름과 키 이름을 구현 기록에 적는다. J-2c 비교는 그 블록을 빼고 기대값(조건이 모두 참, 목록·커밋이 봉인 파일과 같음)으로 본다(3.4절).
- 경로 1 판정 도구의 블록 비교가 [정의 A-2] "JSON 값 같음"과 같은지 구현 기록에 적는다(참거짓·수 구별 시험 포함).
- (수정 15) [정의 A-13]의 G-3 입력 파일은 `v5_resume_4368/judge_932f1fb/harness_path1/h11.json`이다.
- 4.4 분류 대응 입력: `imua` 모드 출력의 판정 항목 이름 목록(묶음별)을 구현 기록에 표로 낸다. P-7이 이 표로 관문 ID 대응 파일 `v5paper_imua/imua_gate_ids.json`을 만든다. 분류 스크립트의 코드 상수가 아니라 sha로 고정하는 입력이다.
- 바꾸지 않는 것: 03_src·02_params, A형 실행 닫힘 파일, 경로 2 폴더(열지도 않는다)

#### 3.3.3 경로 2 작성자(P2A)만

- 대상: 경로 2 폴더(`path2/`·`path2_v5c/`·`path2_chrono/`) 도구 가운데 태그를 판정하거나 HEAD·코드를 확인하는 것 전부. 앞쪽은 [정의 A-1]~[A-4], 뒤쪽은 [정의 A-5]·[A-10]을 적용한다.
- [정의 A-5]: HEAD만 보는 도구는 인자를 받아 기록만 한다. 03_src·02_params를 R2와 비교하는 곳(원 판정기 직접 실행 전 확인 포함)에는 [A-5] 본문(목록과 정확히 같을 때만 허용)을 적용한다. 실행본 관문(3.2절 3번)도 따로 03_src를 확인한다.
- C-5 T4/T5([정의 A-7])
  - 경로 2가 T4/T5 재생을 자기 코드로 하는지, 저장소의 원 판정기를 부르는지 **자기 코드에서** 확인하고 구현 기록에 적는다.
  - 자기 코드라면: A형 행을 거부하거나 A형 설정을 다시 만들지 못할 때 [정의 A-7]대로 고친다.
  - 원 판정기를 부른다면: 그 호출(명령·인자)만 적고 그 판정기 코드는 열지 않는다. 436.8 결정 90 (4)의 "경로 2의 원 판정기 직접 실행 허용과 독립성 공개" 꼴로 공개한다. 이때 [정의 A-7]의 동일성은 원 판정기 결과로 본다고 적는다.
- **[정의 A-9] T4/T5 원 판정 도구의 출처 조건(rev4 R4-A2 조건 1의 TA 대체, 사용자 결정 Q-U10)**
  - 적용: 경로 2가 TA에서 T4-0·T4·T5를 원 판정 도구(`chrono_t45_replay.py`)로 얻을 때(J-2c와 A형 C-5). 잡음 S-1~S-6·E-7(축소안 밖)에는 쓰지 않는다.
  - R4-A2 조건 1("도구 파일이 `git log f46b5ab..GIT_AT_START`에서 0커밋") 대신 아래를 **모두** 확인한다. 하나라도 어기면 S-11이다.
    - (a) (수정 15) 두 도구 파일 `04_scripts/04_hydraulic/coupled/chrono_t45_replay.py`와 `03_src/outrigger_sim/control/contact_replay.py`의 HEAD blob id = 봉인 파일 `t45_provenance.json`의 `t45_blobs`(파일 경로 → H_I blob id)
    - (b) `git log --format=%H f46b5ab..<HEAD> -- <두 파일>`의 커밋 목록(집합과 개수) = `t45_provenance.json`의 `t45_commits`(= `git log --format=%H f46b5ab..H_I -- <두 파일>`. 5커밋 `d5df620145e187348a0588934d3934485bab16f8`, `2e734223add12bafa87f9635ca3f1faa77f6f8f8`, `25287d7aaa093d4e6ebe1472755b04e1b3f6776e`, `ad5024b643dbcf4b1b34a2875175b28c488aa7e1`, `221456d81fb85285c02972388fb4a63ce7d83a78`, 모두 `chrono_t45_replay.py`)
    - (c) R4-A2 조건 2(개정 7 95행 도구 회귀: 3단계 저장 기록 18행에서 5절 수 재현)를 같은 커밋(HEAD)에서 원래 방식대로 통과한다.
  - 조건 3·4와 한계 공개 문장은 그대로다. 한계 절에 이 문장을 더한다: "TA의 T4/T5 재생 도구는 436.8 봉인 기준점 f46b5ab 뒤 v5-imua 쪽 5커밋으로 바뀌었다. 436.8 행에서 판정이 같다는 근거는 R4-A2 조건 2와 J-2c 비교이고, A형 행의 재생 동일성은 [정의 A-7]의 행별 하한 같음이다."
  - `t45_provenance.json`(sha256 `f922e5cbeb5ce30285fab7be99e125aed489ee2b9b32da55c86bec006695c7bb`)은 인자로 받는다([정의 A-6]). 인자가 없으면 R4-A2 조건 1 원문 그대로다.
- [A-5]·[A-9]·[A-10] 확인 결과를 출력 JSON에 남기면(원 판정기 실행 전 코드 확인 블록 등) 그 블록 이름과 키 이름을 구현 기록에 적는다. J-2c 비교는 그 블록을 빼고 기대값(조건이 모두 참, 목록·커밋이 봉인 파일과 같음)으로 본다(3.4절).
- 경로 2 도구의 블록 비교가 [정의 A-2] "JSON 값 같음"과 같은지 구현 기록에 적는다(참거짓·수 구별 시험 포함).
- (수정 15) [정의 A-13]의 G-3 입력 파일은 `v5_resume_4368/judge_932f1fb/harness_path2/g3.json`이다.
- 바꾸지 않는 것: 03_src·02_params·04_scripts

#### 3.3.4 넘김과 넘김 금지

- 경로 1 작성자에게 넘기는 것: 3.3.1 + 3.3.2 + 1절 기대 태그 표 + 1.1절 + 2.2절 표 + 3.1절 "TA 조립" 3 + 3.3 머리(작성자 조건·구현 기록). 봉인본(봉인 전에는 이 판)에서 글자 그대로 뽑고, 출처(파일·sha·행)를 붙인다.
- 경로 2 작성자에게 넘기는 것: 3.3.1 + 3.3.3 + 같은 표들과 절. 넘기는 방식은 경로 1과 같다.
- **규칙 문서 전문을 작성자에게 넘기지 않는다.** 수정 11 전문이 넘어가 두 작성자가 상대 경로 몫(3.3.2·3.3.3)을 읽었다(공개, Q-U12). 넘기는 문서에는 3.3.4를 넣지 않는다(경로 2 작성자가 수정 14를 읽을 때 3.3.4를 읽었다, 공개).
- **경로 2 넘김 금지**
  - 경로 1 코드·출력·브랜치(`imua-ta-p1`, 재적용 브랜치 포함)·blob, 감사 보고가 인용한 경로 1 줄
  - 이 문서의 3.3.2와, 8절의 경로 1 보고 서술
  - 판정 전 점검·구현 보고 폴더(`imu_attitude_only/imua_seal_prep/`의 `impl_*`·`c1_impl_*`·`c1r_impl_*`·`ta_p1_*`·`report.md`)
  - 실행 출력 sha 목록·백업, 러너 사본, G-dJ 출력, `j2c_excluded_fields.json`의 `path1` 블록
- **경로 1 넘김 금지**: 대칭이다. 경로 2 코드·출력·브랜치(`imua-ta-p2`, 재적용 브랜치 포함)·blob, 3.3.3([정의 A-9] 포함), 8절의 경로 2 보고 서술, `ta_p2_*`, G-dJ 출력, `j2c_excluded_fields.json`의 `path2` 블록
- 넘김 전에 `handoff_leak.py`로 상대 경로 이름 누설과 공통 블록 sha를 본다.

### 3.4 J-2c: TA의 436.8 모드 Chrono C-5 동일성 (수정 11, 수정 13~15 보완)

- **이유**: J-2는 하네스 판정 도구만 다시 돌린다(rev26 5단계 범위). C-5 Chrono 판정 도구는 436.8에서 R3f `8a0c843`으로 판정됐다. 그 뒤 다음이 바뀌었다(3.1절 사실).
  - 경로 1: `chrono_bundle_grade_4368.py`(R3f → M4), `chrono_rows_judge_4368.py`·`v5_resume_4368_chrono_rows.py`·`chrono_t45_replay.py`(M4 → H_I)
  - 경로 2 폴더: R3f → T26′ 사이 변경 있음
  - 원 판정 도구: `chrono_t45_replay.py`(f46b5ab → H_I 5커밋), `run_S8C.py`(R2 → H_I 1커밋)
  - J-2만으로는 A형 C-5 판정 도구의 436.8 모드 동일성 근거가 없다.
- **정의**: TA worktree에서 두 경로 Chrono 판정을 436.8 모드(`--tag-mode` 없음)로, 436.8 저장 Chrono 행(R2 실행분)에 1회 돌린다. 범위는 R3f 판정과 같은 64행이다. R3f 출력 `v5_resume_4368/judge_8a0c843/{chrono_path1,chrono_path2}/`와 비교한다.
- **J-2c 실행본** = R3f 두 경로 Chrono 실행본 + 아래 변경(이것뿐)
  - 기대 HEAD·비교 커밋 → TA
  - 도구 위치 → TA worktree
  - 경로 2 03_src 관문 → `allowed_src_changes.txt`와 같음
  - head-check 호출이 있으면 `--allowed-src-changes`. 경로 1 실행본에는 head-check 호출이 없으므로 출처 확인 단계([A-5]·[A-10], 3.3.2)를 더한다. 경로 2는 원 판정기 실행 전 코드 확인 단계([A-10])를 더한다. 두 단계에는 봉인 sha를 도구 인자로 준다([A-6]).
  - 출력 → `judge_j2c_<TA7>/`
  - **t45 재생 출력은 재사용하지 않고 TA에서 다시 만든다**(재생기가 바뀌었으므로). 경로 2 t45 단계에는 `t45_provenance.json`과 그 sha를 준다([정의 A-9]).
  - **원 러너 판정기 출력도 재사용하지 않고 TA에서 다시 만든다**([정의 A-10]의 436.8 행 근거). 수정 11의 "R3c 러너 판정 출력 sha 대조 뒤 재사용"은 지운다. 경로 1 재계산 출력은 R3c 러너 판정 출력(`judge_f9bc3c7/chrono_path1/runner_judge/`)과 비교하고, 경로 2는 자기 R3f 출력과 비교한다.
  - (수정 15, 경로 1 보고 확인 필요 4) 경로 1은 러너 판정기에 행 폴더 목록을 주려고 행 판정을 두 번 돈다: **1회 행 판정**(출력 `pre\`, 기록 전용) → **TA 러너 판정**(출력 `runner_judge\`) → **2회 행 판정**(R3f와 같은 인자, `--runner-judge-dir` = 이 실행의 `runner_judge\`). 짝짓기 기준은 이 실행의 `judge_C5.json`이고 그 sha를 `t45_pairing_basis.txt`에 남긴다. 1회 행 판정과 이 기준 파일은 비교 대상이 아니다.
  - 실행본 앞에 R3f 폴더의 보조 스크립트와 경로 1 러너 판정 구동 스크립트를 출력 폴더로 복사하는 단계(R3f 실행본 머리 주석의 절차)는 그대로 둔다. 복사한 파일 sha를 실행 기록에 남긴다.
  - R3f 실행본 경로·sha와 diff는 10절 칸이다.
- **통과 조건**
  - rev26 부록 A r6의 범주 정의(I·S·F 제외, NT·NM 정규화)를 Chrono 출력에 적용하고, J-2 제외 셋과 **`v5paper_imua/j2c_excluded_fields.json`**(수정 15, sha256 `1374a00440c520a1c248dabac0abf0e0e565ee24276d5f06e1e5fdc703331b38`)의 제외 블록·새 출력을 뺀 뒤 diff 0
    - 제외 목록의 블록·새 출력은 빼는 대신 그 파일의 `expect`(조건이 모두 참, 목록·커밋·sha가 봉인 파일과 같음)로 본다. 기대값이 하나라도 거짓이면 J-2c 불일치다.
    - 제외 목록의 키 이름은 두 TA 보고(`ta_p1_r14_20261129.md`, `ta_p2_r14_20261129.md`)에 적힌 것만이다. R3f 출력 값과 키 목록은 열지 않았다. 목록에 없는 차이가 하나라도 나면 J-2c 불일치다(설정 결함). 경로 1의 `excluded_fields_in_compared_outputs` 칸의 키 이름은 3.3.2 끝 글머리대로 J-2c 전에 채운다. 채우지 않으면 그런 키의 차이도 불일치다.
  - 경로 1 러너 판정 재계산 출력 = R3c 러너 판정 출력(같은 r6 규칙)
  - 종료 코드·멈춤 표지(경로 2 C-5 CD-7 멈춤 포함)가 R3f와 같다
- J-2c는 TA 커밋당 1회다. 출력은 436.8 판정 낱말로 쓰지 않는다. 판정 도구가 436.8 저장 결과에 돈 횟수로 세어 공개한다.
- 불일치면 C-5 A형 판정을 하지 않는다(설정 결함). 하네스 묶음은 J-2 기준으로 진행할 수 있다(6절). C-5 본 실행(Chrono 약 35.6 h 직렬) 전에 J-2c를 끝낸다.

### 3.5 A형 판정 실행본 (수정 11, 수정 13·15 보완)

- 하네스: J-2 실행본 + 다음 변경
  - (a) 판정 하위 명령에 `--tag-mode imua`
  - (b) 입력 변수 → 2.1절 A형 결과 위치, A형 봉인 입력([A-6])과 sha(도구 인자)
  - (c) [정의 A-4] 밖 묶음의 하위 명령과 기록 전용 하위 명령을 부르지 않음(부르는 하위 명령 목록을 고정)
  - (d) 출력 → `v5paper_imua/judge_<TA7>/{harness_path1,harness_path2}`
  - (e) G-3 입력 → [정의 A-13](R4 원 판정 폴더), 436.8 앵커·실행 정체성 관문 → [정의 A-12](러너 폴더 = A형 러너 폴더)
- Chrono: J-2c 실행본 + 같은 꼴의 변경. 빈칸은 다음으로 정한다.
  - 범위: C-5 35행, 행 목록 `imua_c5_manifest.json`([A-11])
  - 입력: A형 배치 폴더 `07_results/S9/batch_V5-IMUA-C5_<stamp>/`(본 실행 뒤 메인이 채움), 행 폴더는 [A-11]로 찾음
  - 원 러너 판정기: TA에서 A형 L2b 24행에 새로 돌림, 출력 `…/judge_<TA7>/chrono_pathN/runner_judge/`(각 경로 자기 출력). 경로 1은 J-2c와 같은 두 번 행 판정 구조를 쓴다
  - t45: TA에서 A형 L2b 행에 새로 돌림(CD-6 대상 18행은 같은 사례 이름), 경로 2는 `t45_provenance.json`을 줌
  - 짝짓기 기준: 같은 실행본 안에서 만든 러너 판정·t45 출력과 그 sha
  - 출력: `…/judge_<TA7>/{chrono_path1,chrono_path2}`
- 네 실행본의 줄 diff와 sha, 부르는 하위 명령 목록은 10절 칸이다. verif가 실행 전에 `ps1_lint.py`와 diff, `placeholder_scan`을 점검한다. 실행본 초안은 두 경로 보완 보고의 근거 폴더(`ta_p1_r14_20261129_evidence\runbooks\`, `ta_p2_r14_20261129_evidence\runners\`)에 있다.
- 판정은 J-2·J-2c 통과 뒤, A형 본 실행이 끝난 뒤에 메인이 1회 한다.

**정체성 관문**(어긋나면 설정 결함, 판정하지 않음)
1. I-H 50줄 선정
   - 경로 칸(묶음 × 설정 × D-1 계열 11 / U-3 연구 9 / U-6 제어기 4)마다 먼저 1줄씩 뽑는다. 44칸이다: D-1 22, U-3 18, U-6 4(IND_LAS 포함).
   - 남은 6줄은 시드 20261114 단순 무작위로 뽑는다.
   - 키당 ε 하나만 뽑는다.
   - 목록은 실행 전에 sha로 고정한다. 구현은 `imua_identity_sample.py`이고 모집단은 4,064줄이다. RA에서 다시 만든다.
   - D-1 줄은 `run_v5.py d1 --d1-lines`(P-7, `27af79c0`)로, U-3·U-6 줄은 2.1절 I-H 행의 부분 키 인자로 돌린다.
2. I-H 50줄과 I-C 2행의 `commands_sha256`이 436.8 저장 줄·행과 모두 같아야 한다. 대조 결합 키는 (묶음, 칸, 키, ε, 제어기)이고, 대조 도구는 키가 양쪽에서 유일한지 먼저 확인한다(P-7 (b)).
3. R2와 RA 사이 03_src·02_params diff 목록 = `allowed_src_changes.txt`(3.1절 대체 조건 2)
   - 파일마다 `ta_allowed_changes.tsv`의 `src` 근거(기본 경로 비트 동일 시험)가 있어야 한다.
   - 제어기·플랜트·하네스 경로의 04_scripts 차이는 `exec` 근거가 있어야 한다.
4. 검출력 공개
   - 무작위 50줄은 바뀐 줄이 전체의 5.8 % 이상일 때 95 %로 잡는다.
   - 칸 층화는 칸 단위 경로 변경을 잡는다.
   - 드문 분기(③·대체 다리)만 건드리는 변경은 표본으로 잡지 못한다. 3항의 파일별 근거가 이를 맡는다.

## 4. 판정과 예상 한계 목록

### 4.1 판정

- 묶음마다 TA 두 경로 판정 도구(`imua` 모드), 436.8과 같은 문턱, 같은 묶음 등급 대조 표로 판정한다.
- **상태 순서: 실행 오류(6절) > 설정 결함(3절) > 판정 불가 > 미달 > 통과.**
  - 기록 묶음(IND_LAS 열 등)은 `기록 완료` / `기록 불완전`이다.
  - 2.2절 A형 기록 실패는 기록 실패다. 닫힌 목록은 다음 셋뿐이다: 기록 파일 없음, 기록 태그 불일치, 2.2절 키 없음. 판정 상태를 바꾸지 않고 수만 적는다(분류 구동부가 센다, 2.2절). `meta_json`의 추가 키는 기록 실패가 아니다.
- 각 묶음은 적용 행 수, 판정 행 수, 판정 불가 행 수를 기록한다. **판정 행이 0이면 판정 불가다(통과 아님).**
- H-1(D-1)은 436.8에서도 묶음 낱말을 내지 않았다(등급 대조 표 102행 "한정"). A형 D-1의 정보는 R-10 줄 전이와 4.2 분류뿐이다.
- IND_LAS 표지로 생긴 경로 1 H-4 `판정 불가`는 rev26 1.2대로 S-13으로 세지 않는다(rev26 0절: 결과 뒤에 넣은 예외).
- **축소안 밖 묶음**([정의 A-4])은 종합에 넣지 않는다. 판정서에는 "축소안 밖(돌리지 않음)"으로 적는다. 판정 불가로 세지 않는다. [정의 A-12] (가)의 "해당 없음(A형)" 항목도 같다.
- **C-5 경로 2 CD-7**(사용자 결정 Q-U4)
  - 436.8 결정 107 (2)는 "H-9: M2 끔이라 해당 없음, CD-1 목록 밖 기록 항목"을 적고 도구는 고치지 않은 채 행 등급으로 낸다는 처리였다. 경로 2 C-5가 같은 CD-7 빈 사유로 멈추면 이 처리를 그 문장 그대로 적용한다. 결과 전에 고정하는 처리다. 경로 2 도구와 실행본은 이 때문에 바꾸지 않는다(판정서가 적용한다).
  - 다른 사유의 멈춤은 436.8 원판 13절 2항대로 사용자가 결정한다.
- 4.2 목록은 **판정 낱말을 바꾸지 않는다.** 판정서에는 해석 열만 더한다.
- 4.2 분류는 경로 1 판정 출력의 항목 이름으로 한다(3.3.2 "4.4 분류 대응 입력"). 두 경로 등급이 갈린 줄(S-13)은 분류하지 않고 "짝 판정 불가"와 따로 센다.
- 판정서 한계 절에 넣을 공개 문장: [정의 A-9] 한계 문장, [정의 A-10]의 원 판정기 코드 확인 기록, [정의 A-13] 문장, 3.3 작성자 조건의 Q-U12 문장(6줄), 1절 Chrono 원시 IMU 잡음 문장, 3.1절 TA 구조(두 커밋)와 TA 재조립(있으면).

### 4.2 결과 전 공개: A형 한계로 예상되는 등급 악화 (해석 보조)

- 대상 줄: 436.8 짝 대비 등급이 나빠진 줄(통과 → FLAG·안전 종료·미달, FLAG → 미달). E-1은 READY 시각이 줄 한계(4.3)를 넘은 줄도 포함한다.
- "설명됨"은 다섯 조건을 모두 만족할 때만이다.
  1. 같은 키의 436.8 짝(H-3·H-4는 rev26 재판정 뒤)이 그 항목을 통과했다.
  2. 실패 항목이 E 항목의 관문 종류에 속한다(관문 ID는 4.4).
  3. 기록에 E 항목의 기전 서명이 있다(아래 수치 문턱, E-2 계산 정의는 4.2.1).
  4. 크기 상한 안이다.
     - E-1: A − 436.8 짝 첫 READY 지연 ≤ 30 s(V0)·45 s(VB)
     - E-4: A − 짝 복귀 시간 차 ≤ U_E4 = 16.9 s(`imua_check_judgement_rev2.json` G4 행의 A-v5 − R0 E5 최대, R3 ε 0·1e-3)
  5. 기회 집합 안이다(E-2만).
- 하나라도 빠지면 "A형 미달, 설명 안 됨"이다. 사유별로 센다: 짝 미통과, 관문 밖, 서명 없음, 서명 평가 불가(배열 없음 / 정의 조건, 4.2.1), 예상 크기 초과, 기회 밖.
- 436.8 짝이 판정 불가·멈춤·READY 없음이면 "짝 판정 불가"로 따로 센다.
- 분류는 봉인 때 sha로 고정한 분류 스크립트(P-7)가 기록 필드만으로 한다. 사람 판단은 넣지 않는다.
- 특이도 공개: E 항목마다 등급이 나빠지지 않은 줄에서 서명이 성립하는 비율을 함께 적는다.

| # | 예상 한계 | 관문 종류 | 기전 서명(수치 문턱, 모두 성립) | 근거 |
|---|---|---|---|---|
| E-1 | READY 지연 | READY 시각 한계(4.3) | (i) A 첫 READY > 줄 한계 ≥ 436.8 짝 첫 READY(A가 READY 없음이면 A 첫 READY = +∞), (ii) 지연 ≤ 조건 4 상한 | A − R0 중앙값 +14~16 s, VB 연약 +27~45 s. 확인 실행 지연 최대 V0 26.1 s(상한 30 s), VB 44.7 s(상한 45 s, 여유 0.3 s) |
| E-2 | READY를 선언한 뒤 잃음 | 끝 단계 READY·끝 자세·READY 도달 항목 | 4.2.1절 (i)~(vi) | A2 관측: 0.6~2.1 s, 필터 0.0744~0.0776°, 탐침 변화 0.07~0.09°, 경사계 오차 ≤ 0.022°, 최소 힘 66~80 kN. P-7 대조(`27af79c0`, 양성 5줄): 간격 0.6~2.1 s, 필터 0.0744~0.0776°, 탐침 변화 0.069~0.090°, 경사계 오차 ≤ 0.0153°, 최소 힘 66.3~74.1 kN, $n$ = 21, $t_{end} − t_L$ 9.4 s 4줄·7.9 s 1줄(S4)(stats 검토 4 독립 재구현과 같음). 재레벨 문턱 0.07°(`c2.py` 642행). 기록된 제어 필터는 완료 필터보다 빨라 문턱을 먼저 넘는다(9절). **관측 창**: 기록 끝 규칙(4.2.1절 표) 뒤의 READY 상실은 정의상 보이지 않는다 |
| E-3 | 경계 경사 안전 정지 | FAULT·READY 없음, 안전 종료 허용 항목 | A 줄에 `FAULT_LIFT_STROKE_LIMIT:soil:*`, A READY 없음, 436.8 짝 READY 도달 | S7(J1 왼쪽 낮음 2.86°) |
| E-4 | 포화 뒤 느린 복귀 | U-9형 E5·T4 항목 | E5 A − 짝 > 0, ≤ U_E4 | A-v5 R3 +16.9 s. 축소 묶음에는 U-9 E5 지표 줄이 없어 "해당 관문 없음"이 예상된다 |
| E-5 | READY 중 지지 변화 감시 사실상 꺼짐 | `WARN_SUPPORT_CHANGED`·I4 기대 분류 | 436.8 짝 줄에 `WARN_SUPPORT_CHANGED`(또는 I4 기대 분류 사건)가 있고 A 줄에는 없다 | 연구: READY 중 관문 열림 3~10 % |
| E-6 | 압력 계단 진단이 하중 합 규칙만 씀 | 압력 FAULT | A 줄에 `FAULT_HEAD_PRESSURE:<다리>`와 `INFO_HEAD_PRESSURE_FAULT_REASON:<다리>:D1_step`가 크롤러 이탈 확인 뒤(LEVEL 이후)에 있고, 436.8 짝 줄에는 `FAULT_HEAD_PRESSURE`가 없다. D1′ 합 규칙 비 0.5(`two_pressure.py` 165~168행) | 연구 기록 재생 3/17 |
| E-7 | 탐침 자세 단서 끔 | 접지 판정(J_P형) | — | 축소안에 J_P 없음(해당 없음 공개) |

- 기록만 하는 보조 값(서명 아님): 경사계 원 계열(`inclinometer_rad`)에 완료 필터를 오프라인으로 다시 적용한 값과 원 문턱 0.07°의 비교 결과
- **기대 건수(결과 전 고정, E-1·E-2만)**. 수치는 stats 검토 4(`v5paper_imua_stats/review4_20261128/e1e2_expected.py`, 출력 `e1e2_expected.json`, sha는 10절)의 실행값이다. 입력은 436.8 저장값과 공개 확인 실행뿐이라 RA·H_I와 무관하다.
  - E-1
    - 묶음·설정마다 436.8 짝 READY 여유(줄 한계 − 짝 첫 READY)와 확인 실행(A-v5) 지연 분포로, 기대 등급 악화 수와 97.5 % 예측 상한을 계산한다.
    - 재표집은 **확인 실행 사례 × η 집락 재표집**(B = 4,000, 시드 20261114)이다. 대상 줄의 지연은 D-1 키(ε 짝)·U-3 `cluster` 단위로 공유하고, U-3 `resample_unit` 공유를 민감도로 함께 적는다.
    - D-1(stats 검토 1, 검토 4에서 같은 난수열로 다시 돌려 같음): V0 29.7줄(95 % 20~41, **상한 41**), VB 41.3줄(18~72, **상한 72**). VB 상한은 지연을 자르지 않는다. A 미도달을 +∞로 두면 VB 67이다.
    - **U-3(6개 연구)**: slope·h6·h9·x426b·D·p3b. 줄 한계는 4.3이고, 짝 READY ≤ 한계인 줄은 V0 320·VB 324다.
      - 기대 V0 4.2줄(95 % 2~7, **상한 7**, MC 범위 7~7), VB 10.9줄(2~27, **상한 27**, MC 범위 26~28)
      - 집락 상한 V0 5, VB 13(12~13). V0 기여는 h6뿐이다.
      - 민감도: `resample_unit` 공유 7·26, A 미도달 +∞ 7·25, g6·C 포함 32·52(기록)
      - 결론은 공유 단위에 둔감하다(`cluster` 7/27 대 `resample_unit` 7/26, 지적 E).
      - slope V0의 D-1 재사용 12줄은 slope V0 기대 기여가 0이다. 묶음을 합칠 때 이중 계산 영향은 없다(지적 F).
    - **U-3 g6·C는 기록만 한다**. E-1 기대 건수와 E-1 분류에 넣지 않는다. 판정서에는 A 첫 READY가 120 s를 넘은 줄 수와 집락 수만 적는다(4.3 표 `ready>120` 표시).
    - U-6: READY 시각 한계 관문이 없어 해당 없음
    - C-5: 행 단위 기록만
    - **공개 비교(판정 낱말 불변)**: 묶음·설정마다 둘을 같은 상한과 비교해 함께 공개한다.
      - (a) "설명됨" E-1 수
      - (b) **(i) 성립 수**: E-1 서명 (i)이 성립한 줄 수 = 설명됨 + 예상 크기 초과(조건 1~3을 만족하고 (ii)·조건 4만 빠진 줄). 조건 1~3 가운데 하나라도 빠진 줄은 넣지 않는다.
      - 어느 쪽이든 상한을 넘으면 "예상보다 큼"으로 공개한다.
      - E-1 "예상 크기 초과" 줄이 하나라도 있으면 "확인 실행 지연 범위 밖"으로 공개한다. 이 수는 "A READY 있음(지연 실측)"과 "A READY 없음(지연 +∞)"으로 나눠 적고(Q-U7, `e1_disclosure` 칸 `size_exceeded_a_ready`·`size_exceeded_a_no_ready`), READY 없음 줄은 끝 사유(FAULT 이름 / 시간 상한, `a_end_reason`)를 함께 적는다. "확인 실행 지연 범위 밖" 문장은 READY 있음 줄 수로만 쓴다.
    - **작동 특성 공개(지적 A)**: (a)는 효과 크기에 대해 단조가 아니다. 조건 4 상한이 "설명됨" 안에 있어, 실제 지연이 커지면 줄이 "예상 크기 초과"로 빠지고 설명됨 수는 오히려 준다.
      - 확인 실행 지연을 ×s로 키운 세계에서 P((a) > 상한): D-1 V0 ×1.25 0.56·×1.5 0·×2 0, D-1 VB 모두 0, U-3 ≤ 0.5 %
      - 같은 세계에서 P((b) > 상한): D-1 V0 ×1.25 0.999, D-1 VB ×1.5 0.985, U-3 V0 ×1.25 0.26·×1.5 1.0, U-3 VB ×1.25 0.20·×1.5 0.98
      - "예상 크기 초과"의 기대 수는 0이다(확인 실행 지연 최대가 두 설정 모두 상한 아래). VB 상한 여유는 0.3 s뿐이다.
  - E-2
    - 기회 집합은 436.8 짝의 `probe_attitude_change_deg` > 0.07°인 줄이다(D-1: V0 29줄 15키, VB 34줄 17키. 0.10° 초과는 V0 9·VB 8). **문언 그대로 쓰고 좁히지 않는다**.
    - 짝 기록에 이 필드가 없는 묶음은 기회 집합이 "정의 안 됨"이다. 그 묶음의 E-2는 서명으로만 분류하고 "기회 미정"으로 따로 센다(기대 건수 없음).
    - **셈 단위 = 줄**. 키 상한은 기록이다.
    - D-1 기대: V0 4.8줄(95 % 0~15, **상한 15**, MC 범위 14~15), VB 5.7줄(0~17, **상한 17**, MC 범위 17~18). 키 상한 V0 11, VB 13. V0에서 사건 0일 예측 확률 0.30.
      - 근거: A-v5 기회 집락(R0 READY 도달, R0 탐침 자세 변화 > 0.07°) 3개 가운데 사건 집락 1개(S5 VB η 0.80), 집락 안 2/4줄. 기회 집락 재표집, B = 4,000. P(서명 성립 | 사건) = 1로 두었다(위쪽 값, A2 양성 5/5).
      - 민감도: Jeffreys 17·20, 집락 안 비율을 A2와 합친 6/10로 둠 19·22, 짝이 READY로 끝난 줄만(조건 1 대리값: V0 21줄 11키, VB 20줄 10키) 11·11
    - **공개 비교**: "설명됨" E-2 수와 함께 "설명됨 + 서명 평가 불가(E-2 대상, 기회 안)" 수도 같은 상한과 비교해 공개한다.
    - **정보량 공개(지적 B)**: 이 상한은 정보가 적다.
      - 근거가 기회 집락 3개(사건 1개)다. 하한은 0이고 상한은 기회 줄의 절반 정도다. 사건 집락 비율 1/3의 CP 95 % 구간은 0.008~0.906이다.
      - "예상보다 큼"은 집락 사건률 π ≥ 2/3이고 집락 안 줄 비율 q ≈ 1(검출 확률 V0 0.85, VB 0.92)이거나, π = 1이고 q ≥ 0.75(0.99)일 때만 대부분 걸린다. π = 1/3, q = 1이면 0.06~0.07이다. 이것을 최소 검출 효과로 공개한다.
      - V0 기회 집락은 확인 실행에 없었다. V0 비율은 VB 집락에서 빌려 왔다.
    - **기회 밖 사건 예상(지적 D)**: A2 사건 5줄 가운데 S3 η 0.85 두 줄은 R0 탐침 변화가 0.041°라 기회 밖이었다(A-v5 사건 2줄은 모두 기회 안). A형 E-2 가운데 일부가 "기회 밖"(설명 안 됨)으로 분류될 수 있다.
    - 4.2.1 수정 2건은 기대 건수에 영향이 없다. 기대 건수는 A-v5의 phase 기준 사건으로 계산했고, 두 수정은 "설명됨"을 줄이기만 한다(stats 검토 4 Q-S1 3).
    - **D-1 사건 가지 줄의 관측 한계**: D-1 event 줄(H-S-C 30행·H-S-C-g 6행, 줄은 설정·ε별)은 가지가 READY를 3 s 다시 유지해야 끝난다(4.2.1절 표). 그래서 사건 뒤 READY를 잃었다 되찾은 줄은 READY로 끝나 E-2 대상이 아니다. 기대 건수 모형(확인 실행 기록, 첫 READY + 10 s 끝)은 이 구조를 넣지 않았으므로, 이 줄들에서 관측 E-2 수는 기대보다 작게 나올 수 있다. 상한 비교("예상보다 큼")를 덜 걸리게 하는 쪽이다(공개).
  - E-3·E-5·E-6은 관측 수와 집락 수만 적는다.
- **분류 스크립트 양성·음성 대조(봉인 조건)**: P-7 분류 스크립트는 봉인 전에 RA에서 다음을 만족해야 한다. 결과(sha)는 판정서 부록에 둔다. 기록 열에 $n$과 $t_{end} − t_L$을 남긴다.
  - 양성: a2 확인 실행 A2의 G5b 실패 5줄(S3 VB η 0.85 ε 0·2e-3, S5 VB η 0.80 ε 1e-3·2e-3, S4 VB. T4h 자세 배열 있음) → 모두 E-2 서명 성립. 기대 기록값: 모두 $n$ = 21, $t_{end} − t_L$ 9.4 s 4줄·7.9 s 1줄(S4)
  - 음성 1: 같은 실행 R0의 같은 5줄 → E-2 대상 아님(READY → LEVEL 없음)
  - 음성 2(합성 고정물 1건): 위 양성 줄 하나에 [마지막 DONE, $t_L$]의 `leg_reapproach_start` 사건을 더한 것 → E-2 서명 불성립
  - 평가 불가: A-v5 확인 실행 G5b 실패 2줄(S5 VB η 0.80 ε 2e-3·3e-3. T4h 자세 배열 없음) → "서명 평가 불가(배열 없음)"
  - 후보 결과(`27af79c0`): 13/13 기대대로(`imua_seal_prep/impl_resume_3_evidence/p7_controls_r12.json`). 구현 재개 2 보고의 "9.4~9.9 s"는 오기였다(재개 3 보고에서 정정). RA에서 다시 돌려 고정한다.
- **파생 필드 결함 공개(stats 검토 4 Q-S1 4)**: `v5paper_imua_stats/inputs.json`의 `check.*.rows[].ready_lost_A`·`ready_lost_rows`·`ready_lost_clusters`·`ready_lost_icc_vb`는 틀렸다(소문자 phase `ready`를 `"READY"`와 비교). 공개된 수치(검토 1의 E-2 2줄·5줄)는 `q2_sim.py`의 손 정정 목록을 썼으므로 영향이 없다. 이 필드는 쓰지 않는다.

#### 4.2.1 E-2 계산 정의 (수정 11, 수정 12·13 보완)

구현(`imua_classify.py` @`27af79c0`)이 정한 부분을 아래처럼 채택하거나 고친다. 시각은 제어 주기 표본($T_s$ = 0.1 s)의 `t_s`다. phase 값은 C2 phase 문자열(`ready`·`level`·`done`)이다. IND 기록은 `IND_PHASE_AS_C2` 대응값을 쓴다.

| 항목 | 정의 | 처리 |
|---|---|---|
| 대상 | 마지막 READY 진입 주기 $k_R$(phase가 `ready`가 된 마지막 주기) 뒤에 phase[k−1] = `ready`이고 phase[k] = `level`인 첫 주기 $k_L$. 바로 이어지는 전이만 센다. 없으면 **E-2 대상 아님** | 채택 |
| $t_R$, $t_L$ | `t_s[k_R]`, `t_s[k_L]`. "$t_L$ 표본" = READY → LEVEL 뒤 첫 LEVEL 주기 | 채택 |
| $t_D$ | $k_R$ 이전(같은 주기 포함) 마지막 DONE 진입 주기의 시각. 없으면 평가 불가 | 채택 |
| (i) | 0.3 s ≤ $t_L − t_R$ ≤ 3.0 s(양끝 1e-9 s 허용) | 채택 |
| (ii) | $k_L$ 주기 `attitude_filtered_deg`의 max(\|roll\|, \|pitch\|) ≥ 0.065°(허용 없음) | 채택 |
| (iii) | max_축 \|`attitude_true_rad`[$k_R$] − [$k_D$]\|를 도로 바꾼 값 ≥ 0.05°(허용 없음). 참 자세는 각 시각에서 가장 가까운 1 ms 플랜트 행(0.5 ms 안, 밖이면 NaN) | 채택 |
| (iv) | \|`inclinometer_t_s` − $t_L$\| ≤ 0.1 s(+1e-9 s)인 경사계 판독 전부에서 \|`inclinometer_rad` − `attitude_true_at_inclinometer_rad`\| ≤ 0.03°(축별, 허용 없음). **판독 수 $n$ = 21이어야 한다(10 ms 판독, 양끝 포함). $n$ ≠ 21이면 평가 불가** | 수정(Q-U6). Chrono에서도 정의를 유지한다(아래 격자 확인) |
| (v) | `true_force_min_N`[$k_R$ … $k_L$](양끝 포함, 네 다리)의 최소 ≥ $F_{min}$ + 7.5 kN(16.915 kN, 허용 없음). 주기 $k$의 값은 ($t_{k−1}$, $t_k$] 최소이므로 실제 덮는 구간은 ($t_R$ − 0.1 s, $t_L$]이다 | 채택(덮는 구간 공개) |
| (vi) | [$t_R$ − 0.5 s, $t_L$ + 0.5 s]에 이름이 `relevel_predicted`·`probe_aborted_low_load`·`WARN_SUPPORT_CHANGED`·`target_changed`로 **시작하는** 사건이 없고, [$t_D$, $t_L$ + 0.5 s]에 `leg_reapproach_start`로 시작하는 사건이 없다(창 양끝 1e-9 s 포함). **$t_L$ + 0.5 s가 기록 마지막 주기 $t_{end}$ = `t_s[-1]`보다 뒤면(1e-9 s 허용) 평가 불가** | 수정(Q-U6). 기록 끝 조건이 걸리는 범위는 아래 표 |
| 평가 불가 | E-2 배열(`attitude_filtered_deg`, `attitude_true_rad`, `inclinometer_t_s`, `inclinometer_rad`, `attitude_true_at_inclinometer_rad`, `true_force_min_N`) 가운데 하나라도 없음, (ii)~(v)에 쓰는 값에 NaN, DONE 없음, 위 두 수정 조건. 성립·불성립 어느 쪽으로도 읽지 않는다 | 채택 |
| **판정 순서** | ① 대상 아님(대상 행 정의) → ② **평가 불가 조건이 하나라도 있으면 (i)~(vi)의 다른 조건과 무관하게 평가 불가** → ③ 그 밖에 (i)~(vi)가 모두 성립하면 성립, 하나라도 불성립이면 불성립 | 채택. 구현이 이 순서이고 사유를 모두 모음(`27af79c0`, `values.not_evaluable_reasons`) |
| 기록 | $t_R$, $t_L$, $t_D$, 간격, (ii)~(v) 값, $n$(`n_inclinometer_readings`), $t_{end}$(`t_end_s`), 걸린 사건 목록, 평가 불가 사유(여럿이면 모두). 평가 불가 줄에도 계산할 수 있는 값을 남긴다 | 채택 |

- 마지막 READY 진입 앞에서 READY를 잃었다가 다시 READY로 끝난 줄은 E-2 대상이 아니다. 그 줄의 악화가 시간 항목이면 E-1 쪽에서 분류된다(공개).
- **경사계 시각 격자**: (iv)의 $n$ = 21은 경사계 판독 시각이 0.1 s 제어 주기 격자와 10 ms 간격으로 맞물릴 때만 닿는다.
  - 하네스: 공개 A2 T4h 36개에서 기록 양끝에서 0.1 s 넘게 떨어진 주기 33,597/33,597이 $n$ = 21이었다(stats 검토 4 `e2_def_check.json`).
  - Chrono(C-1 `caa70654`): G-d V0 전 행 855, L2b VB 20 s 행 196, SCM VB 2 s 행 16, 합계 **1,067/1,067 주기에서 $n$ = 21**(창 허용 1e-9 s·1e-6 s 둘 다, `imua_seal_prep/c1_impl_20261128_evidence/checks/stats4_grid_window.json`). 그래서 (iv) 정의를 바꾸지 않는다.
- **기록 끝 규칙과 (iv)·(vi) 기록 끝 조건이 걸리는 범위(행 종류별)**. 하네스 행은 구현 재개 3 보고 2절 표(`27af79c0` 기준 파일:행)다.

| 행 종류 | 기록 끝 $t_{end}$ | 근거(파일:행) | 기록 끝 조건이 걸릴 수 있는 경우 |
|---|---|---|---|
| 하네스 공통 루프 `s9_soil_closed_loop.run_case` | **첫 READY + `HOLD_AFTER_READY_S`**(환경 변수 `S9_HOLD_S`, 기본 10 s), FAULT 주기, 시간 상한 `RUN_LIMIT_S`(`S9_RUN_LIMIT_S`, 기본 240 s). 436.8 실행 명령은 두 환경 변수를 주지 않는다 | `s9_soil_closed_loop.py` 82·83·551·581~582·598~601행, `resume_k1_steps.py` 228~305행, `u3_reuse.py` 150~151행 | $k_R$가 첫 READY 진입이면, (i)이 성립한 줄은 $t_{end} − t_L$ ≥ 7 s라 걸리지 않는다. READY를 잃었다 다시 얻어 마지막 진입이 첫 진입보다 뒤인 줄만 걸릴 수 있다. 첫 READY + 10 s 뒤의 READY 상실은 보이지 않는다 |
| H-1 D-1 steady(H-R-0 66행·H-S-0 54행·H-S-1 3행) | 공통 루프 | `d1_runs.py` 119~135, `s9_soil_slope.py` 1643 | 공통 루프와 같다 |
| H-1 D-1 g6(H-R-A 36, H-R-A-J2·S1·stop 각 1, H-S-A 18, H-S-A-J2 1행) | 공통 루프 | `d1_runs.py` 138~151, `r72_g6_screen.py` 389·413 | 같다 |
| H-1 D-1 event(H-S-C 30, H-S-C-g 6행) | **사건 가지 규칙**: t ≥ 사건 + max(12 s, 램프 + 3 s)이면서 READY를 **가장 최근 진입부터** 3 s 유지하면 끝, 상한 사건 + 60 s. 가지에는 FAULT 끝이 없다. 사건 시각은 `ready` 타이밍 = 첫 READY + 5 s, `level` 타이밍 = LOC와 첫 DONE의 중간. 사건 시각을 못 정한 줄은 기반 실행만(공통 루프) | `d1_runs.py` 154~199, `s9_soil_event_screen.py` 97~103·239~241·358~393·412~448 | 규칙으로 끝난 줄은 READY로 끝나므로 E-2 대상이 아니다. E-2 대상은 사건 + 60 s 상한에서 READY 없이 끝난 줄뿐이고, 상한 전 0.5 s 안의 $t_L$이면 (vi) 평가 불가다(4.2절 공개) |
| H-3 U-3 slope·h6·h9·x426b(8 출력), p3b(2), g6(2), C(r72, 2), D(2) | 공통 루프. D-1 재사용 줄은 H-1 steady와 같다 | `s9_slope_fix_candidates.py` 2648~2654·2681~2684·2748~2752·2765~2767, `r72_g6_screen.py` 389·413·621~625, `s9_soil_slope.py` 1643·1746~1750 | 공통 루프와 같다 |
| **H-3 U-3 g8(2 출력)** | **첫 READY + 5 s**, 상한 170 s(`r51.BASE_LIMIT_S`). **FAULT에서 끝나지 않는다**(상한까지 돈다) | `s9_slope_fix_candidates.py` 2705~2708, `r70_p28_screen.py` 255, `r69_g8_screen.py` 177, `r67_g1_screen.py` 214·232~235, `r51_reapp_closed_loop.py` 62 | 첫 진입 기준 (i)이 성립한 줄은 $t_{end} − t_L$ ≥ 2 s라 걸리지 않는다. **첫 READY + 5 s 뒤의 READY 상실은 보이지 않는다**(관측 창이 다른 화면의 절반, 공개) |
| H-4 U-6 wide(C2·ABL·IND, IND_LAS: 2 출력) | 공통 루프(`hold_s` 없음). slope 124건·g6 118건 | `b5_baseline_compare.py` 953·1013~1022 | 공통 루프와 같다 |
| H-4 U-6 main(2 출력) | 공통 루프. **`A4-G4RR-Fs0`·`A4-G4RR-Fs8` 두 사례만 `hold_s` 30 s**(READY 뒤 RR 바닥 하강 사건) | `b5_baseline_compare.py` 176~179·1013~1014 | 두 사례는 관측 창이 첫 READY + 30 s다. 판정서 공개 표에 사례 이름으로 적는다 |
| Chrono L2b 무사건(C-5 11행: `K0V_top_fup3.5_Fs0`, `K0_top_fup3.2_Fs0`, `K0V_top_roll5.5_Fs0`, `K0_top_fdown3.2_Fs0`, `K0V_top_fdown3.5_Fs0`, `K0_top_rpBop_Fs0`, `K8_top_rpB_Fs8`, `S_top_fdown3.5_wika_Fs8`, `K8_top_fdown3.5_Fs8`, `K0V_top_fup3.5_Fs0_LS1`, `K0V_top_fup3.5_Fs0_LS4`) | **첫 READY + 10 s**. READY가 없으면 상한 duration + 60 s(134~156 s) | `run_S8C.py` 264~285·1906~1907·1984·1995~2001행 @`caa70654`, 행별 값은 `stats4_grid_window.json` | 하네스 공통 루프와 같다 |
| Chrono L2b 사건(C-5 13행: `E_G4_Fs8`, `E_RE1bF_Fs0`, `E_RE1bF_Fs8`, `E_G4_Fs8_LS1`, `E_RE1bF_Fs8_LS1`, `E_G4_Fs8_LS4`, `E_RE1bF_Fs8_LS4`, `E_G4_Fs4`, `E_G4_Fs4_ph0.05`, `E_G4_Fs4_ph0.05_V0`, `G1R_FS24_FL_top_o050_Fs0`, `G1R_FS24_FL_top_o050_Fs0_V0`, `E_G4_Fs4_V0`) | **사건 + 45 s**. 사건 시각은 첫 READY + 5 s + 위상 오프셋. 사건이 없으면(READY 없음) 상한 duration + 60 s(174·199 s) | `run_S8C.py` 279~285·1928~1938·1995~1996행 @`caa70654` | $t_L$ > 사건 + 44.5 s일 때만. 사건 + 45 s 뒤의 READY 상실은 보이지 않는다 |
| Chrono SCM(C-5 11행: 120 s 2행, 160 s 2행, 180 s 7행) | **고정 `--duration`**(run_S9 `level`, 끝 규칙 없음) | `stats4_grid_window.json` `c5_end_rules.scm` | 마지막 0.5 s 안의 $t_L$일 때만 |

- 이 표는 (vi) 정의를 바꾸지 않는다. 걸리는 줄은 (vi)의 "평가 불가" 그대로이고, 판정서에 묶음·행 종류별 수를 적는다.
- 같은 행의 436.8 짝도 같은 끝 규칙으로 돌았다. 다만 기준이 첫 READY·사건 시각이라 A형의 늦은 READY에 맞춰 창이 같이 늦어진다.
- 실측: A형 스모크 기록 15개(D-1 steady V0·VB, U-3 slope·D·C(g6), U-6 C2·ABL·IND·IND_LAS)는 모두 $t_{end}$ − 첫 READY = 10.0 s였다(구현 재개 3 `end_rule_records.out.txt`). g8과 D-1 event 경로는 코드 근거만 있다.

### 4.3 줄별 READY 시각 한계 규칙 (E-1 기회·기대 건수용)

| 묶음·연구 | 줄 한계 | 436.8에서의 성격 | 근거 |
|---|---|---|---|
| D-1 | `d1.t_ready_limit_s`(줄 기록값): H-R 평지 90 / 경사 120 s, H-S 평지 100 / 경사 120 s | D-1 판정 항목(선별 여유 m_T 포함) | `d1_selection_rules.md` 58·166~167행, `d1_rows.py` 91·243~249행 |
| U-3 slope·h6·h9·x426b·D·p3b | `s9_soil_slope.ready_limit_s(case)`: 경사 120 s, 평지·패드 B·J1/J2/S1 100 s, 그 밖 평지 90 s | **기록(FLAG)**, P3-6 | `s9_soil_slope.py` 204~206·600~607·736행, `u3_u6_rerun_rules.md` 52행. 키에서 유도한 한계가 D 연구 저장 `P3-6.limit_s`와 66/66 같다(stats 검토 4) |
| U-3 g6·C | 120 s | 판정 항목 아님(r72 승격 표시 `ready>120`). **E-1은 기록만** | `r72_judge.py` 42행 |
| U-3 g8 | 없음(확인한 범위에서 g8 판정에 시각 한계 없음) | — | `s9_slope_fix_candidates.py`(337행 +5 s는 수정 후보 채택 규칙) |
| U-6 C2·ABL·IND | 없음(lite 관문 = READY 도달 ∧ FAULT 없음) | — | `b5_baseline_compare.py` 1064행 |
| C-5 | `READY_le_120s`(G6 대응) + P3-6 | 판정 항목 | `README_judges_4368.md` 117행 |

- 따라서 E-1은 U-3에서는 FLAG로만 나타나고 U-6에서는 나타나지 않는다. 판정 미달로는 D-1과 C-5에서만 나타난다. 판정서는 등급 악화를 FLAG·안전 종료·미달로 나눠 적는다.
- U-3 6개 연구의 설정당 줄 수(줄 한계 90/100/120 s)는 53/66/329, g6·C는 150, g8(한계 없음)은 516이다(stats 검토 4 시뮬레이션 절).

### 4.4 E 항목별 436.8 관문 ID

| E | D-1(H-1) | U-3(H-3) | U-6(H-4) | C-5 |
|---|---|---|---|---|
| E-1 | H-R READY 90/120 s, H-S P3-6 100/120 s(`d1_selection_rules.md` 166·167행) | P3-6(FLAG, 6개 연구). g6·C는 기록만 | 해당 없음 | `READY_le_120s`, P3-6 |
| E-2 | H-R 끝 자세 ≤ 0.2°·READY 항목, H-S P3-1~P3-9 가운데 READY에 기대는 항목(166·167행) | P3 행(`s9_soil_slope.p3_rows`)의 READY·끝 자세 항목, G6-6(READY 도달 ∧ FAULT 없음, g6·C), g8 판정의 READY 도달 | lite `ready_no_fault`, 공식 `fault_ready` | G6-6, `READY_le_120s`, P3-1·P3-4·P3-5 |
| E-3 | H-R FAULT 0(166행), H-S `stroke_limited_stop` 허용(167행) → 안전 종료 | 427.12 `stroke_limited_stop` 허용 → 안전 종료 | 429.11 IND 안전 종료 따로 셈 | 427.9 `allowed_stop`(통과 쪽, 결정 65·107) |
| E-4 | 해당 없음 | 해당 없음 | 해당 없음 | 해당 없음 |
| E-5 | I4 기대 분류 관문 없음 → 해당 없음 예상(기록 R-8) | 같음 | 같음 | 같음 |
| E-6 | H-R FAULT 0 | P3 FAULT 항목, G6 FAULT 항목 | `fault_ready` | G6-6 |

- P3-1~P3-9의 항목별 뜻은 `s9_soil_slope.p3_rows`의 정의다. 분류 스크립트는 항목 이름을 이 표의 칸에 그대로 대응시킨다.
- 대응에 쓰는 항목 이름 목록은 TA 경로 1 `imua` 모드 출력의 항목 이름(3.3.2절)으로 만든 **입력 파일 `v5paper_imua/imua_gate_ids.json`**으로 고정한다(사용자 결정 Q-U8).
  - 꼴: UTF-8, LF, `form` = `imua_gate_ids/1`, `bundles`가 정확히 H-1·H-3·H-4·C-5 × E-1~E-7(빈 목록은 "이 묶음에 해당 관문 없음"을 명시하는 값), 항목 이름은 비어 있지 않은 고유 문자열. 이 표의 칸과 1:1이다. 확인 함수는 `imua_classify.load_gate_ids`, 확인 명령은 `check-gate-ids <파일> --sha256 <고정 sha>`다(`27af79c0`). 격자 밖 묶음·E는 오류이고 "관문 밖"으로 읽지 않는다.
  - 파일은 TA 조립 뒤, A형 판정 전에 만든다. 경로 1 구현 기록의 표(`ta_p1_20261128.md` 5절과 `ta_p1_r14_20261129.md`)와 같은지 메인이 대조하고 sha를 10절 칸과 판정서 부록에 적는다. 4.2 분류는 A형 판정 뒤에 하므로 결과 전에 고정된다.
  - C-5 L2b 행의 러너 항목 이름(원 판정기 출력 이름 그대로)은 실제 A형 출력에서만 다 나온다. G-dJ(3절, 사용자 결정 Q-U19)의 러너 판정 출력에서 항목 이름 **목록만** 뽑아 이 파일에 쓴다. 값은 보지 않는다. A형 본 실행 뒤 이름 집합이 같은지 확인한다(다르면 4.2 분류만 멈춘다, 6절).

## 5. 현행 IMU 짝 비교 기록 (판정 아님)

- **집락(셈 단위) = `cluster`, 재표집·유효 표본 수 단위 = `resample_unit`.**
  - 대응표: D-1 = `job.d1.key`(ε 짝은 한 단위), U-3 = 봉인 때 고정한 `u3_cluster_map_r1.csv`(cluster 376, resample_unit 284, sha 앞 8자 `baf8aaa6`), U-6 = `case`(242), Chrono = 행
  - 대응표는 결과 전에 sha로 고정한다.
- 정체성 관문(3절)을 통과한 경우에만 "A형 효과"로 쓴다.
  - Chrono C-5 행의 "A형 효과"에는 경사계 외에 원시 IMU 가속도 백색 잡음(436.8 `ideal` 등급 15 µg/√Hz)이 없어진 것도 들어 있다(1절 센서 줄). 행 단위 기술에서 이 점을 함께 적는다.
- 436.8 짝은 사용자 결정 2026-11-28대로 현행 IMU 짝 비교 자료로만 쓴다. 판정서 한계 절에 "436.8: 사전 등록 판정 불가, rev26 사후 재판정 종합 미달(참고)"을 적는다. 합격 주장은 A형 봉인 결과로만 한다.
- 유효 표본 수(설정당)
  - D-1 217(재표집 단위 = 키)
  - U-3 **약 50**: 재표집 단위 284, Kish 단위 46.6, 줄 가중 평균 크기 23.90, 436.8 READY ICC 0.930(V0)·0.923(VB) 실측(일원 ANOVA ICC(1)), 설계 효과 22, 유효 표본 수 50.0·50.3. 셈 단위 376 기준으로는 205.9·207.4. 계산 스크립트는 `v5paper_imua_stats/review4_20261128/u3_neff_r2.py`다
  - U-6 C2 242
  - Chrono는 행 단위

| # | 기록 항목 | 정의 |
|---|---|---|
| R-1 | 첫 READY 시각 차 | 묶음 × 설정 층(U-3은 연구 층도)마다 재표집 단위 안 줄 평균을 먼저 낸다. 이어서 다음 규칙을 따른다. ① **구간은 재표집 단위 평균의 단위 가중 중앙값·90 백분위에만 붙인다.** 줄 가중 값은 점추정만 적는다. ② 구간은 층 안에서만 재표집 단위를 재표집한 백분위 95 %(B = 10,000, 시드 20261114)다. ③ 구간을 내는 층은 재표집 단위 ≥ 50인 층이다: D-1 설정당 217, U-3 묶음 층 284·slope 110·g6+C 75·p3b 51, U-6 242. g8 12·x426b 24·h6 8·h9 4·D 3과 Chrono는 최소·중앙·최대만 적는다. ④ A가 READY 없음이면 지연을 +∞(오른쪽 중도 절단)로 두고 순위 통계에 넣는다. 두 팔 모두 READY 없음이면 뺀다. 절단 비율이 10 %를 넘는 층은 90 백분위를 "정의 안 됨"으로 적는다. ⑤ **모의 포괄률은 명목 95 %에 대해 0.91~0.95다**(묶음 층 284 단위: 중앙값 0.930, P90 0.941. 51 단위 층: 0.928·0.915). ⑥ **U-3 묶음 층의 단위 가중 값은 g8(줄의 46 %)을 284 단위 가운데 12(4 %)로만 센다. 그래서 줄 가중 점추정과 연구 층 값을 같이 읽는다** |
| R-2 | READY 뒤 재레벨 | `n_ready_relevels`, 꼬리 뒤 명령 최대(개정 2 G5b 정의), READY를 잃고 끝난 줄 수 |
| R-3 | 탐침 회수·PROBE 안 재레벨 | DONE → PROBE 횟수, PROBE → LEVEL 횟수 |
| R-4 | LEVEL 시간·첫 DONE 시각 | 차의 분포 |
| R-5 | 끝 자세 | READY로 끝난 줄의 max(\|roll\|, \|pitch\|) 차 |
| R-6 | 이탈 뒤 최소 다리 힘 | 차, $F_{min}$ + 5 kN 미만 행 |
| R-7 | 정지 종류 | SGS, S-4, 427.9 `allowed_stop`, 새 FAULT 수 |
| R-8 | READY 중 GE1′ 관문 열림 비율, `WARN_SUPPORT_CHANGED` 수 | 두 팔 |
| R-9 | 압력 진단 사건 | D1′·D1″ 계열 WARN·FAULT 수 |
| R-10 | 등급 전이 | 통과 → 미달, 미달 → 통과 줄 수와 함께, 전이가 하나라도 있는 집락(`cluster`) 수를 방향별로 적는다. 두 방향이 섞인 집락은 "혼합"으로 센다. FLAG·안전 종료 전이는 따로 센다. 짝 검정(McNemar 등)은 하지 않는다. 비율을 쓰면 집락 단위 k/n과 Clopper–Pearson 95 % 구간을 쓴다 |
| R-11 | 4.2 분류 | E-1~E-7 "설명됨" 수, 사유별 "설명 안 됨" 수, 짝 판정 불가 수, 특이도 지표, 양성·음성 대조 결과, 2.2절 기록 실패 수, E-1 (i) 성립 수, E-1 예상 크기 초과의 READY 있음·없음 나눔, E-2 "설명됨 + 서명 평가 불가(대상, 기회 안)" 수, (iv)·(vi) 기록 끝 평가 불가 수(행 종류별, g8·D-1 event·U-6 A4 두 사례 따로) |
| R-12 | U-9 인용 | `imua_check` A-v5 G1~G5b·G4d. A형 근거는 fail(G1·G4·G5b) |
| R-13 | 논문 4절 주장별 A형 근거 | 봉인 때 sha로 고정하는 `v5paper_imua_claims.md`(주장 → 묶음 대응, A형 근거 있음 / 확인 실행만 / 없음, 근거 낱말, 제외 사유). 결과 뒤 묶음을 더하거나 빼지 않는다. 더하면 "결과 뒤 추가"로 표시한다. 논문 요약 문장은 "A형 결과가 있는 묶음 기준"으로 범위를 적는다. H-6~H-12는 "축소안 밖"으로 적는다 |

- **C-5**는 행 단위 기록(행마다 436.8 → A 전이와 기전)만 낸다. 비율 진술은 하지 않는다.
  - 불가피하면 k/n과 CP 95 % 구간을 함께 적는다(0/24 → 상한 14.2 %, 0/11 → 28.5 %, 0/6 → 45.9 %, 1/6 → 0.4~64 %).
  - VB↔V0 여섯 쌍은 쌍마다 기술한다.
- U-3 slope의 D-1 재사용 12줄(436.8 원판 115행)은 D-1과 같은 실행이다. 묶음을 합친 요약을 내면 한 번만 센다.
- U-6 C2↔IND 비교에는 1.2절의 IND A형 여유 저하(가정 모델 PM −6.0°, $M_s$ +0.28)를 함께 적는다.
- G-d 행(3절 공개 값)은 C-5 35행 밖이고 짝 비교에 쓰지 않는다.

## 6. 멈춤 조건

- 3절 전제 미충족, 정체성 관문 불일치, 판정 행 수 불일치([정의 A-3])는 설정 결함이다. 멈추고 보고한다.
- TA0 병합에서 `.gitattributes` 밖의 충돌이 나면 TA를 만들지 않는다. 멈추고 확인 필요로 올린다.
- 3.1절 대체 조건 1~3·6·7 불충족, J-2 불일치는 설정 결함이다. A형 묶음을 시작하지 않는다.
- J-2c 불일치(`j2c_excluded_fields.json`의 기대값 거짓 포함)는 C-5만 설정 결함이다. C-5 A형 실행·판정을 하지 않는다. 하네스 묶음은 진행할 수 있다.
- `imua_expected_imu_sensor.json`·`imua_c5_manifest.json`·`t45_provenance.json`을 RA·H_I에서 다시 만든 결과가 봉인본과 다르면 실행하지 않는다(설정 결함). 실행 배치의 `imua_rows.json`이 `imua_c5_manifest.json`의 블록과 다르면 C-5를 판정하지 않는다(설정 결함).
- J-2·J-2c 시작 직전 봉인 입력 sha(3.2절)가 봉인값과 다르면 시작하지 않는다.
- `imua_gate_ids.json`이 경로 1 구현 기록의 항목 이름 표와 다르거나, A형 본 실행 뒤 C-5 러너 항목 이름 집합이 파일과 다르면 4.2 분류를 하지 않는다(판정은 영향 없음, 분류만 멈춤).
- P-7 양성·음성 대조 불일치가 나면 봉인하지 않는다.
- H_I를 바꾸면(실행 코드 변경) 3.1절 TA 조립과 J-2·J-2c를 다시 하고 앞 결과를 공개한다. P1A·P2A는 3.1절 "TA 조립" 3의 재적용 규칙을 따른다. 같은 RA로 본 실행을 두 번 하지 않는다.
- J-2·J-2c·A형 판정 직전 메인 checkout 추적 파일 변경이 0이 아니면 시작하지 않는다(3.2절 실행 전제).
- C-5·I-C SCM 행: C-1r `preflight`가 종료 0이 아니면(DLL SHA 다름, 비추적 입력 없음, 금지 env, 더러운 트리 등) 시작하지 않는다(실행 오류로 셈). C-1r `run`은 `preflight`가 통과해야 시작하고, 내부의 `s9_batch.run_batch`도 DLL이 없거나 SHA가 다르면 스스로 멈춘다.
- C-1 회귀가 3절 skip 허용 목록 밖의 skip이나 실패를 내면 `exec` 근거가 없는 것으로 보고 실행하지 않는다.
- 실행 오류 줄, `MIXED_HULL_MODE`, 스레드 수 기록 불일치(SCM)는 436.8 원판의 멈춤 규칙대로 처리한다(실행 오류).
- 판정 도구의 멈춤 표지는 436.8 원판 13절 2항대로 사용자가 결정한다. C-5 경로 2 CD-7 빈 사유는 4.1절대로 처리한다.

## 7. stats-design-expert 검토 반영 기록

- 검토 1~3(SHA256SUMS 포함). 세 검토의 rev26 부분은 [오염 후]다(436.8 H-3·H-4 원 판정 세부를 읽은 뒤 작성). rev26 권고는 rev26 문안에만 쓰고 이 문서의 A형 판정 정의에는 쓰지 않는다.
- 검토 1 반영: 1(집락·R-10), 2(조건 4·5, E-5·E-2 서명, 분류 스크립트, 특이도, 짝 판정 불가, 기대 건수), 3(R-1), 4(정체성 표본·diff·검출력·I-C SCM), 5(R-13), 6(C-5), 그 밖(H-4 행 수, 기대 태그, 상태 순서, 6절 rev26, H-1 낱말 없음)
- 검토 2 반영: B-3(재표집 단위·유효 표본 수), R-6(재접근 배제), R-7(양성 대조), R-10(구간 규칙), R-11(D-1 재사용 줄), R-12(아래)
- 검토 3 반영: S-3, S-5, S-6, S-7, S-8
- **R-12**: stats는 검토 1 7번의 "후보-7을 S-3으로" 권고를 검토 2에서 철회했다. S-2 정렬을 받아들였다.
- stats는 검토 3에서 재표집 단위 284와 표지 꼴 `IND_LAS:<사유>`를 타당하다고 판단했다.
- 검토 4 반영(수정 12): Q-S1 1~4, 확인 질문 1~5, 지적 A~F, 위임 2건. 위임 "U-3·U-6 화면의 기록 끝 규칙"은 수정 13에서 구현 재개 3 보고로 모두 채웠다(4.2.1절 표).
- stats 쪽 확인 권고(필수 아님, 8절 Q-S2): D-1 event 가지 줄의 끝 규칙(READY 재유지 3 s)이 E-2 기대 건수 모형과 다른 점. 방향은 관측이 작아지는 쪽이라 상한 비교 공개 문장만 더했다(4.2절).

## 8. 확인 필요

**Q-U20(사용자, 수정 15) — [정의 A-10] (d)와 [정의 A-11] 대조 꼴에서 두 경로 구현이 갈림**
- 사실(두 보완 보고)
  - [A-10] (d) "정의 구간": 경로 2는 판정 분기가 직접 쓰는 최상위 이름으로 `Path`·`json`(둘 다 `import` 문으로 묶인 이름)을 찾아 그 import 문을 비교했다. 경로 1은 "judge 블록이 부르는 최상위 정의 0개"로 보고했다. 경로 1은 import 문을 정의로 세지 않은 것으로 읽힌다(코드는 열지 않았다).
  - 이번 TA의 `run_S8C.py`(R2 대 H_I)에서는 두 경로 모두 (d) 같음이다. 판정 분기 `if`(4501~4529행)는 `orelse`가 없는 단독 문이라 `elif`·`else` 해석 차이는 이번에는 결과를 바꾸지 않는다.
  - [A-11] `imua_rows.json` 대조: 경로 2는 `batches.V5-IMUA-C5` 블록 전체, 경로 1은 "manifest 행과 JSON 값으로"(행만인지 블록 전체인지 보고에서 가릴 수 없음)다. 블록의 다른 키(`n`, `list_sha256`, `est_sum_s`, `engines`)는 같은 함수가 행에서 만들므로(`v5paper_imua_chrono_rows.py` 571~573·761행 @`e23a37d9`) 행이 같으면 같다.
- 수정 15는 두 정의를 하나로 정했다: [A-10] (d)는 import 문을 포함하고 `orelse`를 빼며 전이하지 않는다. [A-11]은 블록 전체다(경로 2 꼴). 그러면 경로 1 구현이 문언과 다를 수 있다.
- 선택지

| 안 | 내용 | 장점 | 단점 |
|---|---|---|---|
| **(가) 권고** | 경로 1 작성자가 [A-10] (d)·[A-11] 구현을 수정 15 문언과 대조한다. 다르면 고친 P1A″를 만들고, 메인이 TA0 `d91c10e4` 위에 P1A″·P2A′(경로 2 `bb0734b6`)를 다시 얹어 새 TA를 만든다(3.1절 "TA 조립" 3 끝 글머리). 같으면 TA `29bdc4b1`을 그대로 쓴다 | 봉인 규칙과 두 경로 구현이 한 정의로 맞는다. J-2·J-2c를 아직 돌리지 않아 공개할 앞 결과가 없다 | 경로 1 수정과 TA 재조립 한 번(작성 수 시간, 조립 수십 분 수준) |
| (나) | 규칙을 경로 1 꼴(import 문 제외, 행만 비교)로 바꾸고 경로 2를 고친다 | — | import로 묶인 이름이 바뀌는 경우(예: 같은 이름을 다른 모듈에서 가져옴)를 놓친다. 고칠 경로와 재조립 비용은 (가)와 같다 |
| (다) | 지금 TA를 그대로 쓰고, 정의 차이와 "이번 TA에서 두 경로 결과 같음"을 판정서에 공개 | 추가 작업 없음 | 봉인 규칙 문언과 한 경로 구현이 다르다. 실행 전 감사가 차단할 가능성이 크다 |

- 이 밖의 두 보완 보고 확인 필요는 규칙 문면으로 정했다(아래 표). 사용자 결정이 필요한 것은 Q-U20 하나다.

**작성자가 규칙 문면으로 정한 것(수정 15, 감사에서 볼 것)**

| 출처 | 항목 | 정한 것(절) |
|---|---|---|
| 경로 1 확인 필요 1 | 노출 줄 수 | "C-5·R3f 결과 문장 6줄"로 정정(3.3 작성자 조건, 사용자 승인) |
| 경로 1 확인 필요 2 / 경로 2 확인 필요 4 | J-2·J-2c의 `allowed_src_changes.txt` sha 위치 | 도구 인자에 넣지 않음(인자 비교 유지). 메인이 시작 직전에 재고, 실행본 관문이 보는 것은 허용. 새로 도는 출처 확인 단계와 A형 판정 실행본은 도구 인자로 줌(3.2절, [A-6]) |
| 경로 1 확인 필요 3 | G-3 파일 | R4 원 판정 폴더 `judge_932f1fb/harness_path<번호>/`(rev26 2회차 폴더 아님, [A-13], 3.3.2·3.3.3) |
| 경로 1 확인 필요 4 | J-2c 두 번 행 판정 | 3.4절 실행본 변경 목록에 명시. 1회 행 판정·`t45_pairing_basis.txt`는 기록 전용(`j2c_excluded_fields.json`) |
| 경로 1 확인 필요 5 | A형 하네스 러너 자리값 | 러너는 R2 러너와 같은 steps 꼴·사이드카 위치로 만든다. 다르면 러너 작성 때 확인 필요. 자리값은 러너가 생긴 뒤 채움(2절) |
| 경로 2 확인 필요 1 | `t45_provenance.json` 키 | 메인 파일의 `t45_blobs`·`t45_commits`·`run_S8C_commits`로 풀림. [A-9] (a)의 파일 경로를 바로잡음(`contact_replay.py`는 `03_src/outrigger_sim/control/`) |
| 경로 2 확인 필요 2 | [A-10] (d) 해석 | 조건식 + 본문, `orelse` 제외, 직접 이름만, import 포함으로 문언 확정([A-10]) → 경로 1 쪽은 Q-U20 |
| 경로 2 확인 필요 3 | [A-5] 해석 | 바꾸지 않음(경로 2 해석이 맞음) |
| 경로 2 확인 필요 5 | [A-11] 대조 꼴 | 블록 전체, argv 토큰 엄격 비교로 문언 확정([A-11]) → 경로 1 쪽은 Q-U20 |
| TA 조립 | TA가 두 커밋(P1A′ → P2A′) | 3.1절 "TA 조립" 4를 실제 구조로 고쳐 적고 공개(트리·재적용 조건은 같음) |

**닫힌 것**(사용자 결정, 머리말)

| 질문 | 결정 | 일자 | 반영 절 |
|---|---|---|---|
| Q-U1 G-d | 한다 → 실행함 | 2026-11-28 | 3절 |
| Q-U2 J-2c | 채택 | 2026-11-28 | 3.4절 |
| Q-U3 H-12 | 해당 없음(축소안 밖) | 2026-11-28 | 2.2절 |
| Q-U4 C-5 경로 2 CD-7 | 결정 107 (2) 처리를 결과 전에 적용 | 2026-11-28 | 4.1절 |
| Q-U5 `imu_sensor` 비교 | 블록 전체 | 2026-11-28 | 1.1절, [A-2] |
| Q-U6 E-2 정의 수정 2건 | 채택 | 2026-11-28 | 4.2.1절 |
| Q-U6(IND, 2026-11-22) | (가) 같은 경사계, C8 상수 그대로 | 2026-11-22 | 1.2절 |
| Q-S1 | stats 검토 4와 그 확인 질문 5건 권고대로 | 2026-11-28 | 4.2·4.3·4.4·5·10절 |
| Q-U7 E-1 예상 크기 초과 나눔 | 채택 | 2026-11-28 | 4.2절 |
| Q-U8 관문 ID 입력 파일 | 채택 | 2026-11-28 | 3.3.2·4.4절 |
| Q-U9 P1A·P2A 재적용 | 채택 | 2026-11-28 | 3.1절 |
| Q-C1 C-1r 새 파일 | 채택 → `7931f2d8` | 2026-11-28 | 3절 |
| Q-P1 하네스 끝 규칙·`--d1-lines`·판정 순서 | 착수 → `27af79c0` | 2026-11-28 | 4.2.1·3절 |
| Q-M2 `--remove-new-pycache` | 사용 | 2026-11-28 | 3절 C-1 |
| Q-U10 R4-A2 조건 1 | (나) [정의 A-9] | 2026-11-29 | 3.3.3, 3.4절 |
| Q-U11 CD-2 (1) | (나) [정의 A-10] | 2026-11-29 | 3.3.1, 3.4절 |
| Q-U12 TA 작성자 자격 | (가) 유지 + 공개(수정 15: 6줄 정정) | 2026-11-29 | 3.3 작성자 조건, 4.1절 |
| Q-U13 G-3 입력 | 436.8 H-11 결과 + I-H([정의 A-13]) | 2026-11-29 | 3.3.1, 3.5절 |
| Q-U14 436.8 관문 처리 | 앵커 해당 없음, 러너 정체성은 A형 러너에([정의 A-12]) | 2026-11-29 | 2절 러너 요건, 3.3.1 |
| Q-U15 J-2 `Assert-CleanTree` | 판정 전 메인 checkout 추적 변경 0 | 2026-11-29 | 3.2절, 6절 |
| Q-U16 I-C SCM 동률 | VB | 2026-11-29 | 2.1절 |
| Q-U17 C-1 skip | 6건 허용 목록 | 2026-11-29 | 3절 C-1 |
| Q-U18 기대 블록 생성기 | "JSON 값 같음"으로 수정 → H_I `e23a37d9` | 2026-11-29 | 1.1절, 3절 P-7 |
| Q-U19 G-dJ | 한다 | 2026-11-29 | 3절, 4.4절 |
| TA 조립 | H_I `e23a37d9`, TA0 `d91c10e4`, P1A′ `003edaeb`, TA `29bdc4b1` | 2026-11-29 | 기호, 3.1절 |
| Q-H2 D-1 Chrono 행 제외의 논문 서술 | 논문 작성 단계에서 정함(R-13 "제외 사유: 비용") | — | 5절 R-13 |

- **Q-S2(stats, 필수 아님, 열림)**: 7절 끝 항목. 정하지 않아도 봉인을 막지 않는다.

## 9. stats 권고 가운데 바꿔 반영한 것 (이유)

| 권고 | 반영 | 이유 |
|---|---|---|
| E-2 서명 "재레벨 직전 완료 필터 자세 편차 > 0.07°" | 기록된 제어 필터 `attitude_filtered_deg` ≥ 0.065°(stats 검토 2 수용) | 완료 필터 값은 T4h에 기록되지 않는다. 제어 필터가 더 빨라 먼저 문턱을 넘는다(A2 관측 최소 0.0744°). 완료 필터 오프라인 재적용 값은 기록만 한다 |
| U-3 집락 휴리스틱(340) | 셈 단위 `cluster` 376 | g8의 다리·올림/내림 방향은 서로 다른 물리 사례로 둔다. 크기 변형만 묶는다 |
| U-3 재표집 단위 296(stats 검토 2) | `resample_unit` 284(stats 검토 3 수용) | g8 `ref|none|0` 대조 행은 같은 기본 경사의 짝이라 같은 단위다 |
| 후보-7을 S-3으로(rev26) | S-2로 맞춤(stats 검토 2 수용·철회) | 원판 80·281행 |
| 검토 4 지적 C "하네스 기록은 마지막 READY 진입 + 10 s에서 끝남" | 4.2.1절 표에 행 종류별로 적고, 코드의 기준은 **첫 READY**로 적음(g8은 + 5 s, D-1 event 가지는 재유지 3 s, U-6 A4 두 사례는 + 30 s) | 공통 루프 `s9_soil_closed_loop.py` 581~582행과 Chrono `run_S8C.py` 1906~1907행은 첫 READY만 기준으로 잡는다. READY 진입이 한 번인 줄에서는 둘이 같다 |

## 10. 봉인 전 채울 칸

**채운 것**
- 4.4 E 항목별 436.8 관문 ID, U-3 유효 표본 수(5절), 2.1·2.2·3.3·4.2.1절
- 8절 사용자 결정(Q-U1~Q-U19, Q-S1, Q-C1, Q-P1, Q-M2), TA 조립
- E-1 U-3·E-2 D-1 기대 건수·상한(stats 검토 4 실행값)
  - "E-1 U-3(6개 연구 slope·h6·h9·x426b·D·p3b, 줄 한계 4.3, 짝 READY ≤ 한계인 줄 V0 320·VB 324): 기대 V0 4.2줄(95 % 2~7, **상한 7**), VB 10.9줄(2~27, **상한 27**). 재표집: 확인 실행 A-v5 사례 × η 집락, B = 4,000, 시드 20261114. 지연은 U-3 `cluster` 단위로 공유한다. 민감도: `resample_unit` 공유 7·26, A 미도달 줄을 +∞로 둠 7·25, g6·C 포함 32·52(기록)."
  - "E-2 D-1(기회 집합 V0 29줄 15키, VB 34줄 17키): 기대 V0 4.8줄(95 % 0~15, **상한 15**), VB 5.7줄(0~17, **상한 17**). 단위는 줄이고 키 상한은 11·13이다. 근거: A-v5 기회 집락 3개 가운데 사건 집락 1개(S5 VB η 0.80), 집락 안 2/4줄. 기회 집락 재표집, B = 4,000. 민감도: Jeffreys 17·20, 집락 안 비율을 A2와 합친 6/10로 둠 19·22, 짝이 READY로 끝난 줄만 11·11."
  - E-1 D-1 41·72는 그대로 둔다.
  - 스크립트 `v5paper_imua_stats/review4_20261128/e1e2_expected.py` sha256 `1ae8fb12cbda329df9f1b3627f289aea65899e710c44d7e5d624792479b1083b`, 출력 `e1e2_expected.json` sha256 `940a604effb59a26a309ea01f511c9115ce85984493a082b5c5b17a9e9a13b60`. 입력 sha 앞 8자: `inputs.json` 8ac93ff6, `h1_d1.jsonl` 412e5b36, `u3_cluster_map_r1.csv` baf8aaa6, `q2_result.json` dd2bcd8d
  - 봉인 때 메인이 같은 명령(stats 검토 4 "메인 세션 권고", python-dev `-I -B -X utf8`, `MKL_THREADING_LAYER=TBB`, 약 4분, 출력은 scratchpad)으로 한 번 다시 돌려 출력 sha가 `940a604e…`와 같은지 확인한다.
- 수정된 `u3_neff`: `review4_20261128/u3_neff_r2.py` sha256 `d3212f4e9483c8924468c49288efbcca4156b8d58ceace85e08a6d56853c70c3`, 출력 `u3_neff_r2.json` sha256 `93a2316bd608b0553c46c6fd76e8529eca233ae5a29c79320e163242cfe111dc`
- 검토 4 보조 산출물: `e2_def_check.py` `fae81605…`·`.json` `502be63a…`, `e2_targets_check.py` `a1f09f3a…`·`.json` `cb2979a3…`. 하위 폴더 SUMS는 있다(`f23c95fa…`). 상위 `v5paper_imua_stats/SHA256SUMS`는 봉인 직전에 `--recursive --force`로 다시 쓴다.
- Chrono 경사계 격자 1,067/1,067(`stats4_grid_window.json` sha256 `abff788b…`), G-d 기록(`gd_summary.json` sha256 `9a39d48d…`)
- 하네스 기록 끝 규칙(4.2.1절 표, 근거 `impl_resume_3_evidence/`, 폴더 SUMS `21c790fc…`)
- C-1r: 건식 `c1r_impl_20261128_evidence/dry/manifest.json`(`79cf4773…`)·`check.json`(`3b0223be…`), C-5 목록 `list_sha256 928a8908…`, I-C `ccaefe23…`, 원천 `8abfc4f9…`(= 436.8 C-5 `list_sha256`)
- C-1 skip 허용 목록 6건(3절)과 근거
- I-C 2행 ID: `E_G4_Fs4_ph0.05_V0`, `P3b_J1_B_top_Fs4`
- (수정 15) **H_I** `e23a37d9d4afb2d61a39a69dfe02822070aa0484`, **TA0** `d91c10e46565ce3ac3f6c46964ac71585dbc046c`, **P1A′** `003edaebc52a90d19efc7c1347cb12b13dc80b11`(원본 `40b779b89fcac54a628aa1956ab0d346245be224`), **TA** `29bdc4b167b0d9d05b2ae4bd1636af2372d3ccd9`(경로 2 원본 `bb0734b681c2440e3bec7e45505bafc6319e7d48`), TA worktree 잠금
- (수정 15) **`v5paper_imua/t45_provenance.json`** sha256 `f922e5cbeb5ce30285fab7be99e125aed489ee2b9b32da55c86bec006695c7bb`
- (수정 15) **`v5paper_imua/j2c_excluded_fields.json`** sha256 `1374a00440c520a1c248dabac0abf0e0e565ee24276d5f06e1e5fdc703331b38`(LF, JSON 확인). 경로 1 `excluded_fields_in_compared_outputs` 키 이름과 `allowed_src_changes.sha256` 자리는 남음(아래)

**남은 것(순서대로)**
1. Q-U20 결정 → (가)면 경로 1 대조·수정 → TA 재조립(필요 시), 재조립 기록
2. TA에서 메인이 만들 것: `ta_allowed_changes.tsv`(경로 1 초안 `ta_allowed_changes.candidate_p1only.tsv`와 `ta_sides_draft.py --p2a`), `allowed_src_changes.txt`(14줄), `ta_closure.json`과 닫힘 도구 이름·sha, 3.1절 대체 조건 1~3·6·7 확인 기록
3. RA(`e23a37d9`)에서 만들 봉인 입력과 sha: `imua_expected_imu_sensor.json`(dynamics-dev, `chrono_c2` 출처 (가)), `imua_c5_manifest.json`(C-1r `manifest`)
4. `j2c_excluded_fields.json` 갱신: `allowed_src_changes.sha256`, 경로 1 `excluded_fields_in_compared_outputs` 키 이름(3.3.2). 갱신 뒤 sha를 다시 적는다
5. P-7 (a)(b): I-H 선정 목록(RA, sha), 변환·대조 도구와 sha
6. P-7 양성·음성 대조 결과(RA, $n$·$t_{end} − t_L$ 열) sha, P-7 (c) 분류 구동부와 sha
7. 봉인과 함께 고정할 파일의 sha: `u3_cluster_map_r1.csv`, `v5paper_imua_claims.md`, P-7 스크립트(분류·구동부·선정·기대 블록 생성), stats 검토 4 스크립트·출력
8. J-2 실행본 두 개(2회차 대비 diff)·sha, J-2c 실행본 두 개(R3f 대비 diff)·sha와 R3f 실행본 경로·sha, A형 판정 실행본 네 개와 부르는 하위 명령 목록·sha, 두 경로 [A-12] 대응 표
9. G-dJ 출력 경로와 sha, `imua_gate_ids.json`(경로 1 항목 이름 표 + G-dJ 러너 항목 이름 목록)과 sha
10. A형 하네스 러너 폴더·사이드카 규격(2절), 옵션 × 단계 겹침 표 A형 판
11. RA worktree 잠금(G-1), `ta_identity.json`, 메인 checkout 깨끗함 기록
12. (본 실행 전) DLL 복사 기록(2.1절), J-2·J-2c 비교 결과
13. **`.gitattributes` `-text` 대상**(봉인 커밋 전, 메인). 봉인 파일과 sha로 인용하는 파일이 checkout 때 CRLF로 바뀌어 sha가 달라지지 않게 한다.
    - 넣을 줄(저장소 상대, 요청 목록)
      - `06_analysis/02_control/verif_matrix/v5paper_imua_rules* -text`(초안 r11~r15, 봉인본 `v5paper_imua_rules.md`와 `.sha256`)
      - `06_analysis/02_control/verif_matrix/v5paper_imua/** -text`(`t45_provenance.json`, `j2c_excluded_fields.json`, 앞으로의 `ta_identity.json`·`ta_allowed_changes.tsv`·`allowed_src_changes.txt`·`ta_closure.json`·`imua_expected_imu_sensor.json`·`imua_c5_manifest.json`·`imua_gate_ids.json`, 판정·분류 출력 폴더)
      - `06_analysis/02_control/verif_matrix/v5paper_imua_r14_handoff/** -text`
    - 더 넣기를 권하는 줄(sha로 인용하므로, 메인이 판단): `06_analysis/02_control/verif_matrix/v5paper_imua_stats/** -text`(stats 검토 4 스크립트·출력 sha 고정), `06_analysis/02_control/verif_matrix/v5paper_imua_claims* -text`(R-13 sha 고정). `imu_attitude_only/imua_seal_prep/` 근거 폴더는 SUMS로 고정하므로, 추적 대상이면 같은 처리를 권한다.
    - 확인: 커밋 뒤 `git check-attr text -- <각 파일>`이 `unset`, `git ls-files --eol -- <각 파일>`이 `i/lf w/lf`, 작업 파일 sha256 = 인용 sha. TA 트리(T26′ 바탕)에는 이 줄이 없어도 된다(봉인 입력은 메인 checkout에서 읽는다, [A-6]).

### 부록 R11~R14. 앞 판 근거

- R11~R14는 수정 14 부록 그대로다(`v5paper_imua_rules_draft_r14.md`, sha256 `54d4b852…`).

### 부록 R15. 수정 15 근거 (2026-11-29, control-expert)

| 근거 | 명령·위치 | 결과 |
|---|---|---|
| TA 조립 결정 | `00_docs/decision_log.md` 836행 "논문 v5 A형 TA 조립" 부분(PowerShell `Get-Content` 한 줄) | 기호, 3.1절 |
| 해시·구조 | `git rev-parse e23a37d9 d91c10e4 003edaeb 29bdc4b1 bb0734b6 40b779b8`, `git log --format='%h %p %s' -3 29bdc4b1`, `git worktree list --porcelain`(imua-ta 잠금) | 3.1절 TA 구조 |
| 03_src 목록 | `git diff --name-only R2 29bdc4b1 -- 03_src 02_params`(14) | 3.1절 대체 조건 2 |
| H_I 변경 | `git diff --name-only 7931f2d8 e23a37d9`(2파일) | 기호, 1.1절 (가) |
| t45 이력 | `git log --format=%h f46b5ab..e23a37d9 -- 04_scripts/04_hydraulic/coupled/chrono_t45_replay.py 03_src/outrigger_sim/control/contact_replay.py`(5), `contact_replay.py`만(0) | 3.1절, [A-9] |
| `t45_provenance.json` | Read 전체, `Get-FileHash` | [A-9]·[A-10] |
| 판정 분기 구조 | `run_S8C.py` 4522~4530행 읽기, `^    (if|elif) args\.action` Grep @v5-imua worktree(`e23a37d9`) | [A-10] (d) |
| `imua_rows.json` 꼴 | `v5paper_imua_chrono_rows.py` Grep(`imua_rows`·`manifest_doc`·`batches`·`list_sha256`, 46·131·553~573·761행) @`e23a37d9` | [A-11] |
| 두 TA 보완 보고 | `ta_p1_r14_20261129.md`, `ta_p2_r14_20261129.md` 전문 | 3.3·3.4·8절, `j2c_excluded_fields.json` |
| 제외 목록 파일 | Write → CR 0 확인, `json.load` 확인(python-dev `-I -B -c`), `Get-FileHash` | 3.4·10절 |
