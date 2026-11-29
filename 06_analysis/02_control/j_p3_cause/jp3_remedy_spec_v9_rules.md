# 436.9 J-P3 보완 설계 명세 판 9 — 규칙 S9-R (봉인본)

작성: control-expert, 2026-11-29. **상태: 봉인본(S9-R).** 초안 2(정정 1·2 반영, `jp3_remedy_spec_v9_rules_draft2.md` sha256 `521c05148f67cb8784a143c99491b5bd9b9809fe0b179746f7a8d8561ccf53ac`)의 14절 자리표시를 채우고 봉인 전 2 결과를 적은 판이다. 이 문서의 봉인 sha는 이 문서 안에 적지 않고 같은 폴더의 `jp3_remedy_spec_v9_rules.md.sha256`(메인이 봉인 커밋에서 만든다)을 따른다. 본문의 "이 초안"은 이 봉인본을 뜻한다. 파일 이름 `jp3_remedy_spec_v9_rules.md`는 T9″ 상수 `ED9_RULE_DOCUMENT`(`jp3_ed8_judge.py` 285행, T9″ `b59f5b90` 기준(`f99d65a6`와 같은 행); `340c3622`에서는 283행)에 적힌 이름과 같다. 12b `RULE_ED9`는 이 상수에서 파생된다(감사 M-5 반영, 11.2). 7단계 기록 커밋(S9-C) 때 채우는 값은 11.3 목록이고, 봉인 때 채운 값은 14절 목록이다.
- **고정 시점(감사 `audit_c9c` M-1)**: 이 초안의 7.5.1(C9″ 재현의 봉인 조건)은 C9″ R3 재현 러너를 띄우기 전에 고정한다. 메인이 커밋하거나 sha·시각을 decision_log에 적는다. 재현 결과를 본 뒤 7.5.1을 고치지 않는다. **봉인본의 7.5.1은 두 자리표시(T9″ 커밋, `compare_selection.py` sha)만 채웠고, 역치환 절 sha는 `442e6957…`와 같다**(`rule_anchor section verify` verdict `match`, 14절).

| 개정 | 날짜 | 근거 | 요지 |
|---|---|---|---|
| 초안 0 | 2026-11-28 | 판 8 종료 판정서 4절, decision_log 835행 판 9 줄, ed9 설계 입력 8개, 구현 보고 1~3, R3 전 감사 둘, R3 대조 상태, R4 등록부 | 첫 초안(`jp3_remedy_spec_v9_rules_draft.md` sha256 `75f3942745a48c4c9482827763787f3d83b702dd3697c67fbf6e106cbf267649`) |
| 초안 1 | 2026-11-29 | decision_log 835행 Q9-1~Q9-5 결정, 836행 2026-11-29 결정, 구현 4·5차 | C9″·T9″ → T9‴, r79 배치, 12a 입력 = r79, 봉인 전 2(x1~x4), `full_config`(`jp3_remedy_spec_v9_rules_draft1.md` sha256 `3508a2e3e3add2d951ece68014f8aa6d945a4aa7cd6d3a00867842eb961588d1`) |
| 초안 2 | 2026-11-29 | C9″ 실행 전 감사 `ed9_design/audit_c9c/report.md`(sha256 `fa4364eecb6e66e3ef140f8e947962a8ea882fa0261af058971f4f5c5e8c0b0a`, 차단 1·수정 6·기록 9), decision_log 836행 "감사 `audit_c9c` 처리 결정"과 Q9-10 (가) | x4 제외 키에 조건부 `run_commit`(B-1), 11.1 Q9-11 표를 verif 판단으로 보완(M-2·M-3·M-4·M-6, R-3), 4절 12b 순서 문장(M-3), l1ref 줄 수·키 집합을 판정 항목으로(M-6), 12a·12b 보고 표지·`RULE_ED9` 파생(M-5)과 T9″ 다시 고정(새 sha 자리표시), 경로 2 자기 러너(R-9), 14절 키 파일 sha 자리, Q9-10·Q9-11 닫음 |
| 초안 2 정정 1 | 2026-11-29 | 재감사 3 `ed9_design/audit_c9c/report_3.md`(sha256 `f761a2f5f56d46e98bd02349f05abbab94d278a002ffdbde3a39ddb1246ac1cb`, B3-1·R3-2·M3-2), 재감사 2 `report_2.md`(`c0f20e990a4f8a798b0aa49751d269f916539f98ff3b975acc1e4970f0b09926`, R2-6·R2-7), 구현 7차 `d1_prerun/impl_report_7.md`(`d6fd290ceb09bc338711a514c8a7adfc6494e0f40751dfa01f1b07f0166f9671`)·8차 `impl_report_8.md`(`f8bd36cf4b57ed7b58a8501a2d5ebad1f0b8742fc296c51a218e1965a836ff18`), decision_log 836행 사용자 결정 B3-1·M3-1(파일 sha `1cf2fccac0024ed47760f127e1967aabc875feba0b26eb3fd22de5c7d7ba37a9`, 정정 작성 시점) | **7.5.1 바이트 불변.** 새 7.5.2(R3 재시도 판 대응), 7.5.1 밖 첫 Root 인용을 r2로(스캔 범위·부록 C는 두 Root), O9-35·O9-36·13.2 24, 11.1 `step_check` 출력 규칙, 11.2 T9″ 이력, Q9-14 닫음, T9″ 판정 코드 행 번호 갱신. 정정 전 사본 `history/jp3_remedy_spec_v9_rules_draft2_9d41c70b.md`(sha256 `9d41c70bb6e44b4ff2f694c2e53c6bddbcf6048fa886896e7b65673603aa9522`) |
| 초안 2 정정 2 | 2026-11-29 | 구현 9차 `d1_prerun/impl_report_9.md`(sha256 `49cddd392b2a1455dc7c260159b43bfe69eb719160c7555d208e62d4d1032665`, 6절 주 (b), 9절 확인 필요 2·3), 재감사 2 R2-2·R2-3·R2-5 | **7.5.1 바이트 불변.** 7.5.2에 명령표 판독(판정은 보고 `status`로, c8 예외 불인정, R4 종료 1은 x4가 판정)과 R4 출력 `r4_b59f5b90`, 11.2·14절 T9″ 현행 `b59f5b90`(`f99d65a6` 대체), 11.1·12.1 `step_check` 사용 시점 sha·`--no-clobber`, 4절·8절 12b 순서 풀어 씀, 8절 보고 표지 문장 정정, P9-4·부록 B 시험 수, 부록 B c8 행, 부록 C 추가, O9-37. 정정 전 사본 `history/jp3_remedy_spec_v9_rules_draft2_bf4fe729.md`(sha256 `bf4fe72951e71cfeaba5b9fa665579bdd49517cee62739a22e7d4749a79781ff`) |
| **봉인본** | 2026-11-29 | 사용자 승인 "봉인 준비 시작"(2026-11-29), 봉인 전 2 대조 결과(decision_log 836, 7.5.2 끝), 재감사 4 `audit_c9c/report_4.md`(`670eb297e3bc783fd8bb9dcd1ef76b994051cd02b4d50a4ae7f0841b03f0a982`)·재감사 5 `report_5.md`(`244d4601a9613a3d5c3d97ac1ecc3c769c9958363e27b5501acbb11aae8778cf`), 구현 10차 `d1_prerun/impl_report_10.md`(`04adbc507a73b3d7ee690e4849765c491f8e3a867cb2bf7eb59a1e8f1d6470d8`)·11차 `impl_report_11.md`(`f44696097c5201f70ff0a90b759ed027d538cde683c443c065f60be21a269bf9`)·12차 `impl_report_12.md`(`a4cf5210b118913194571558933936ef8acfe381cdb9d08f54b7e533c45332c2`) | 초안 2(`521c0514…`)에서 새 파일로. 14절 자리표시 셋(T9″ 커밋 12곳, `compare_selection.py` sha 5곳, R3 재시도 러너 sha 2곳)을 채움, 봉인 전 2 결과·대조 러너 sha(7.5.2·14절), r79 입력(H6·l1 키 파일)·러너·runs 템플릿 sha(14절), O9-22·O9-30 메인 기입, O9-38~O9-41, 상태 줄. 마지막 정정: 봉인 전 감사 `ed9_design/audit_preseal/report.md`(`28b0714aff19058232e159eb354683363366274cbee2ac22cd44f11755f65d43`) M6-1 ①②③ → O9-42~O9-45, R6-5 → 14절 T9″ 태그, stats 확인 `audit_preseal/stats_register_check.md`(`3f8e16ae8a76b02241f1bfb2fd23e7d7370005ac892a0f84f1fd0b2241c036d3`) Q-1·Q-2 → 13.2 26·27(공개 문구만), 첫 Root 커밋 보존(사용자 결정 2026-11-29). **7.5.1은 두 자리표시만 채움.** 초안 2는 고치지 않는다 |

## 머리말

### 요청 밖 추가(초안 0에서 밝힌 것의 처리)
1. 판정 도구 공백(cases·l1ref·게이트 t8·12a·12b): **해소**. T9″가 다섯 판정 모두에 ed9 규칙 집합을 연결했다(Q9-1 (a), 구현 4·5차). "상수만" 원칙의 예외이고 따로 감사한다(11.2). 감사 M-5·M-6·재감사 2 B2-1·재감사 3 M3-1 반영으로 T9″는 `b59f5b90`으로 고정됐다(11.2).
2. r79 실행 경로 공백: **해소**. C9″ `a756d5cc`가 r79 경로에 C-m 배치 스위치를 넣었다. 12a 입력은 r79 경로다(F9-18).
3. 5단계 동일성 판정 도구: **해소**. T9″ 밖 산출물 `compare_identity.py --expect-switch same`, `compare_selection.py`(16절 Y9-1). 감사 B-1 반영으로 `compare_selection.py`에 `--expect-run-commit-change` 인자를 더했다(7.5.1 5, sha `3bf7225d…` 판).
4. census V0 기준 줄의 출처(5단계 재생 `ed9_census_v0`): 초안 0 그대로.
5. 판 8 4단계 결과의 승계: **닫힘**(Q9-2).
6. 경로 2 [정의] 문장: 초안 1의 넷 그대로([정의 E9-P2-1~4]).
- 초안 1이 새로 더한 r79 러너 한계 처리(11.1)는 verif 판단(감사 `audit_c9c` Q9-11 표)으로 보완했다.

### 기준 문서
| 문서 | sha256·커밋 | 관계 |
|---|---|---|
| `jp3_remedy_spec_v8_rules.md`(판 8 S8-R 개정 3) | `35f9eba8f98f93ddb0fa850ff60844ebd7a443f819febcdf0906a5502c121520`(봉인 `2715230e`), `.sha256` `e19aaa488015445b7a65c0ef5ce44c8e88e99bf1811c285c519f6703f8b0f7e8` | 이어받는 기준. 구조·절 번호를 이어받는다 |
| 판 9 규칙 초안 0·1·2 | `75f39427…`, `3508a2e3…`, `521c05148f67cb8784a143c99491b5bd9b9809fe0b179746f7a8d8561ccf53ac`(초안 2 정정 2 판) | 이 봉인본의 앞판(고치지 않음) |
| C9″ 실행 전 감사 `ed9_design/audit_c9c/report.md` | `fa4364eecb6e66e3ef140f8e947962a8ea882fa0261af058971f4f5c5e8c0b0a` | 초안 2 반영 근거 |
| 판 8 종료 판정서 `ed8_design/ed8_closing/ed8_closing_judgement.md` | `62b12d7413b650596fc479468ea1ceaf6637c7aabf79f69e85b8decb45f469c8` | 판 8 종료, 4절 판 9 과제 |
| 판 8 4단계 판정서 `ed8_design/stage4_judgement/stage4_judgement_ed8.md`(개정 5) | `fb0f41321dedc65edc2d81f35d8c0938b93ddeb393809b5f27c07fc1a5bee98a`(`acba3304`) | P8 관문 결과(승계), 6절 경로 2 금지 목록 |
| 판 8 5단계 판정서 `ed8_design/stage5_judgement/stage5_judgement_ed8.md`(개정 2) | `c6d4aed0865a7e2c54a60337e631ea84d6dbcfef7146e170b3ae4cc5d2f0f5b4` | 5단계 멈춤, 6.2 O8-39~O8-52, 7절 경로 2 금지 목록 |
| 판 8 결정 5단계 `ed8_design/stage5_decisions/decision_stage5_20261128.md` | `7d236aa2495d1a72008e23d06d6a65879fa031f0c3a8d025f5d6d33cacebda7f` | 판 8 종료 결정 |
| 판 7 정오 1 `jp3_remedy_spec_v7_erratum1.md` | `74c49bdaddf3fa63feeb70dd24b04823d517df2dbdc7b72c7592e70b1ef81a5b` | [정의 P8-2-1] 원천(108행) |
| 판 7 이하 명세·정오·판정서 | 판 8 머리말 그대로 | 판 8을 거쳐 이어받음 |
| decision_log 4절 판 9 줄 | `00_docs/decision_log.md` 835·836행, **봉인 커밋의 판**(봉인 커밋의 blob이 기준. 그 뒤 덧붙인 줄은 이 봉인 근거가 아니다) | 판 9 사용자 결정 |

### 설계 근거(`06_analysis/02_control/j_p3_cause/ed9_design/` 아래. `d1_prerun/SHA256SUMS`는 **봉인 커밋의 판**이다 — 메인이 봉인 커밋 직전에 다시 쓰므로 sha를 이 문서에 적지 않고 봉인 커밋의 blob을 기준으로 한다)
| 폴더·파일 | 문서 sha256 | 내용 |
|---|---|---|
| `control_d1_rule/report.md` | `a5bdeffc5d675530c1449589d2e13f26044a416b38f9da2b5387855b70808292` | D1″ C안 비교, C-m 추천, P9-D1 예측 초안 |
| `stats_aa_j7/report.md` | `0920125326d92c32ea248cd3395f36a88594e448dc107bc063966cf75a79f911` | A/A 바닥·J7 A/B·짝 규칙·등록부 절차 |
| `hydraulics_pressure_sampling/report.md` | `f0b112d747b5cac300a52812a0b426feb8f45baa86347ca04162a24aa5830c47` | 실기 시각 몫(조건부 하네스보다 큼), C-b 조건, M-8a~j |
| `stats_impl_check/report.md` | `3ccbf233488b0ddd05d99a0379b0dfbf1007013af894f1f1d0cc1ed4202f1246` | J7 A 범위, ITEM_GROUPS, 5단계 구성 조건, 같은 해시 |
| `control_cm_switch/report.md` | `ce692fc9666ad26402e5145aba547d9adc552462c126def77a57153a6253e3f0` | 스위치 경로 (가′), `_CM` 태그, R3c 기대값, 정오 |
| `control_r3_check/report.md` | `0824f72cc4e0f8dcc44fa4cb4912a0c9a06d7660227d86652c5b9d10c636691c` | 판 9 실행 줄 모두 LOC 분기, 항등 칸, ITEM_GROUPS FAULT 판별 결함, 처리 팔 배치 공백 |
| `stats_r3_check/report.md` | `8dd3c895edf425dc167953a5453dde660babd73cb7a56ecd74c82418dfe59221` | P9-D1-5 행 정의, 사건 기준 칸, 끔 쌍둥이 관문 |
| `stats_register/report.md`(+ `ed9_register.json` `7c1a8fb0…`) | `411e7b1446320623298dd5bed03a5bd731366aafd8f72e8d6898e91b1a5b43c9` | R4 봉인값, P9-D1-5·6 행, 4절 봉인 문안 |
| `d1_prerun/impl_report.md`·`_2.md`·`_3.md` | `0ee87231…`, `87e0479e…`, `c14e33aa737220f7f68e9863f8940201308aca2cbdf2246f5438f8a631e3cfd5` | 구현 1~3차(C9′ `15d3a4a4`, T9′ `c79b009a`) |
| `d1_prerun/impl_report_4.md`·`_5.md`·`_6.md` | `4dd254404dc7ca00dce10d5684a2a77c2a98cb30268b964b2913ae6a392e126a`, `bbd99e3ca3f4c7e37d2c92430b3c92c5c8b9ff66035319f0a4dd35acead4e077`, `ade14f26b7f9b525b61a7ce1e1a22ec7a036c3d13f5d822902af1921bf65f465` | 구현 4차(C9″ `a756d5cc`, Y9 도구), 5차(T9″ `340c3622`, 12a·12b 연결, r79 러너, `full_config`), 6차(r79 1키 건식) |
| `d1_prerun/impl_report_7.md`·`_8.md` | `d6fd290ceb09bc338711a514c8a7adfc6494e0f40751dfa01f1b07f0166f9671`, `f8bd36cf4b57ed7b58a8501a2d5ebad1f0b8742fc296c51a218e1965a836ff18` | 구현 7차(감사 `audit_c9c` 처리 B-1·M-2~M-6, T9″ `fda4a990`, 대체됨), 8차(재감사 2 B2-1 처리, T9″ `f99d65a6`, 구현 9차가 대체) |
| `d1_prerun/impl_report_9.md` | `49cddd392b2a1455dc7c260159b43bfe69eb719160c7555d208e62d4d1032665` | 구현 9차(재감사 3 M3-1 (가) 시험, 6절 정정 명령표 — 7.5.2, `step_check --no-clobber`), T9″ `b59f5b90`(`ed9-t9g`) |
| `d1_prerun/impl_report_10.md`·`_11.md` | `04adbc507a73b3d7ee690e4849765c491f8e3a867cb2bf7eb59a1e8f1d6470d8`, `f44696097c5201f70ff0a90b759ed027d538cde683c443c065f60be21a269bf9` | 구현 10차(재감사 4 M4-1·M4-2: `scripts/status_check.py`, `scripts/expected_status_r2.json`, 대조 러너 `run_r2_compare.ps1`), 11차(재감사 5 M5-1: `step_check --require-steps`, 기대 표 20행) |
| `d1_prerun/impl_report_12.md` | `a4cf5210b118913194571558933936ef8acfe381cdb9d08f54b7e533c45332c2` | 구현 12차(12a H6 135키 파일 확인·`runs_dg3` 템플릿 채움·r79 러너 사본 `runners_r79/`) |
| `d1_prerun/runners_r79/` | (파일 sha는 14절) | r79 단계 러너·runs 템플릿 사본 |
| `d1_prerun/runners_r2/` | (파일 sha는 14절) | R3 재시도·대조 러너 사본(`runner_r3_c9c_r2.ps1`, `run_r2_compare.ps1`, `step_ed9.ps1`, 대조 콘솔 기록 둘) |
| `audit_c9c/report_4.md`·`report_5.md` | `670eb297e3bc783fd8bb9dcd1ef76b994051cd02b4d50a4ae7f0841b03f0a982`, `244d4601a9613a3d5c3d97ac1ecc3c769c9958363e27b5501acbb11aae8778cf` | 재감사 4(차단 0, M4-1·M4-2), 재감사 5(차단 0, M5-1, R5-2) |
| `audit_r3_prerun/report.md`·`report_2.md` | `9a68834281da10017045eec054c2eb67775aa45ef842c7459ac7f3db1aca5155`, `d59e384eb739893542f13316751b301345d73df2285c02812b0b759b22444aab` | R3 실행 전 감사(차단 2·수정 8 → 재감사 차단 0) |
| `audit_c9c/report.md` | `fa4364ee…` | C9″·T9″·r79 러너·R3 재현 러너 실행 전 감사 |
| `audit_c9c/report_2.md`·`report_3.md` | `c0f20e990a4f8a798b0aa49751d269f916539f98ff3b975acc1e4970f0b09926`, `f761a2f5f56d46e98bd02349f05abbab94d278a002ffdbde3a39ddb1246ac1cb` | 재감사 2(B2-1, M2-1, R2-6·R2-7), 재감사 3(B3-1 R3 재시도 Root, M3-1·M3-2, R3-2) |
| `r3_runs/`(폴더 SUMS `a9ee60e06d7596cfb4d8b94032a94796217a4cee0c53a34311a65ffca9482ccb`, 185항목) | R4 `r4_c79b009a/ho_k_selection.json` `65617f1ca0e2dfceab8d990f6782f1c55f8beebbd164ab3883a89653021de895` | C9′ R3a·R3b·R3c 출력, 대조 c1~c9, R4(봉인값 원측정) |
| `r3_runs_c9c_r2/`(폴더 SUMS `ceb936de47d42acece12b66dfc06e2859a3aeaa4af0c7f029375f6f98d2d4c7a`, 185항목) | R4 `r4_b59f5b90/ho_k_selection.json` `0b427a9a03657331b4727faea78d8735573f2000b23dcf8732ef4747b38aff26` | C9″ R3 재현(재시도 판, 7.5.2), 대조 c1~c9·x1~x4, R4(T9″ `b59f5b90`) |
| `r3_runs_c9c/` | (기입 안 함) | C9″ R3 재현 첫 시도(중단). 어떤 대조·판정에도 쓰지 않고, 봉인 커밋에 SUMS와 함께 커밋해 보존한다(7.5.2, O9-35) |
| `control_rules_draft/` | `k2_loss_trace.txt` `8b0c559d…`, `seal_shift_check.txt` `e7448add…`, `r3_status_only.txt` `598c058a…`, `provenance.json` | 사건 기준 +100 bar k2 손실 기전(부록 D), R3 상태만 읽기 |

- 판 8 설계 근거(판 8 머리말 표)는 그대로 이어받는다.

### 규약
- 판 8과 같다. 음되먹임, $T_s$ 0.1 s(이산, 10 Hz 순간 표본), 출력 지연 $d$ = 1, 다리 순서 FL·FR·RL·RR, 단위 bar(g)·kN·mm·mm/s·s.
- 판 8 규약(규칙 46~50행)의 $u_{hold}$, $n$, $D=n^TF$, $F_{min}$, 재접근 수준, 위상 $\varphi$를 그대로 쓴다.
- 결정적 하네스다(seed 없음, F8-10). 이 판은 새 난수 추출이 없다(7.2).

### 우선
- 이 판과 판 8이 다르면 이 판이 우선한다. 적지 않은 정의는 판 8 규칙과 그 부록 A를 이어받는다(부록 A).

### 공개(결과 본 뒤 설계)
- **이 판은 판 8 5단계 결과를 모두 본 뒤 설계했다.** 본 것: 판 8 5단계 V0 1356줄과 슬롯별 A/A(원인 분석), 진단 1·2 trace, R1 스캔 건수, R2(Chrono ML 192 에피소드 + 24 베이스), 판 8 출력 재판정 스모크 건수, C9′ R3 대조 상태·건수, R4(V0 A/A 봉인 전 측정) 전부, 구현 4차 r79 1키 스모크 기록(VBN 한 줄의 켬·끔 해시 같음), 구현 6차 r79 1키 건식(l1ref `pass`, 감사 M-6 인용).
- **G′ 처리 팔(VBN)은 판 8·판 9 어디서도 돌지 않았다.** census 1043키의 판 9 구성(C-m 켬) 처리 줄도 돌지 않았다. 판 8 4단계 관문 줄(t8 22쌍, cases 10줄, P8-5·8·15·16 키, l1ref)은 판 8 구성(C-m 끔)에서 본 행이다.
- 그래서 census(5절)는 판 8과 같이 "표본 내 결정적 회귀 시험"이다. 통계적 확인은 held-out G′(7절)만이다. G′의 V0·A/A 쪽은 본 자료다(판 8 종료 2.1).
- 오염 보고(O 목록): 13.0(O9-1~O9-45). O8-1~O8-52, O7-1~O7-27은 그대로 이어받는다.

## 0. 요약
| 항목 | 내용 |
|---|---|
| 판 8 결과 | 5단계 멈춤으로 종료. 원인: 판정 도구 슬롯 키 결함, 가짜 D1 FAULT 3, 1회성 경고 J7 플립 8(판 8 종료 판정서) |
| 판 9 제어기(사용자 결정) | 판 8 구성(판 8 3.1~3.8) + **C-m**(3.1). 모든 팔 공통(V0 포함, r79 경로 포함). 태그 `_CM` |
| 실행 커밋 | **C9″ `a756d5cc0d3656bc3fde6eabe9a33903310dcecb`**(`ed9-c9c`, 잠김). run_v5 배치와 r79 배치에 C-m 스위치 |
| 판정 커밋 | **T9″ `b59f5b90002568907e0c563fa96eb8918a83c821`**(감사 M-5·M-6 반영판, C9″ 직계 자식; 판정 도구 변경 포함, Q9-1 (a) 예외로 따로 감사; 앞 판 `340c3622`·`fda4a990`·`f99d65a6`을 대체, 11.2) → 봉인 뒤 **T9‴** = 상수만(11.2) |
| 봉인 전 재현 | C9′에서 잰 R3·R4를 C9″·T9″에서 다시 돌려 x1~x4로 대조한다(봉인 전 2). 같아야 7.5 봉인값을 그대로 쓴다. 다르면 봉인하지 않고 멈춰 원인을 가린다(Q9-10 (가)). **결과: 조건 1~5 모두 기대와 같음**(재시도 Root `r3_runs_c9c_r2/`, R4 T9″ `b59f5b90`, 7.5.2 끝) |
| 슬롯 키 | (원천, 슬롯) |
| J7 | 닫힌 목록 {`WARN_D1_IMU_GYRO_MISSING`, `WARN_D1_IMU_INPUT_MISSING`}은 J7을 세는 모든 비교에서 기록 |
| A/A | 기준 층 고정 짝, 같은 형상 첫 후보, 같은 해시 제외, 재시도 없음 |
| k | 숫자로 봉인(7.5): N은 $x_{AA}$ 0·$n_{AA}$ 312 고정 Jeffreys 예측 식($n_{N,8}$ 214~331 → 3, ≤ 213 → 2), $k_E$ = 1 고정. 예측 거짓 실패 공개 |
| 5단계 | 해시 재생 동일성 시험(층별 n·$n_{AA}$·x·same_hash·첫 별칭·`commands_sha256`) |
| census | 판 8 5절 그대로(1043줄, 허용 수 6칸 0). V0 기준: C-J·C-S = 재생 켬 줄(개수·키 검사), C-D·C-G = 저장 격자 V0(분석 근거로 해시·지표 재사용, 비대칭 공개) |
| 12a·12b·l1ref | r79 경로 배치 `ed9_12a`·`ed9_12b`·`ed9_l1ref`(C-m 켬), 판정 `jp3_tjr_judge_ed8.py`·`jp3_12b_judge_ed8.py`·`l1ref --rule-set ed9`. l1ref는 줄 수·키 집합 = 키 파일을 판정한다 |
| 경로 2 | 사례(P9-2)는 경로 2가 자기 러너로 스스로 다시 돌린다(Q9-4, 9.1) |
| 종합 표기 | "판 9 결과 판정 통과. 판 8 4단계 P8-5 판정 불가 제한 승계, census C-D·C-G V0 기준은 분석 근거"(Q9-3) |
| 유지 | 12b P-pred, J-P3 두 경로, 상태 순서, U832 셈, 층 정의 |

## 1. 설계 입력(결과 본 뒤)
| # | 사실 | 출처 |
|---|---|---|
| F9-1 | 판 8 5단계 stop의 실제 내용: N 11/310 = J7 `WARN_D1_IMU_GYRO_MISSING` 플립 8 + 가짜 D1 FAULT 3, E 0/24(고유 이름 재계산) | 판 8 종료 4.3, `stage5_aa_cause/aa_cause_analysis.md` |
| F9-2 | 판정 도구가 G′ 슬롯을 `slot` 이름만으로 식별했다(`a_phase`∩`b_shape` 48 공유) | 판 8 종료 4.1 |
| F9-3 | 가짜 D1 FAULT 기전: 10 Hz 순간 압력 대 IMU 10 ms 평균의 시각 몫. 들림 순간 표본 $r_{j-1}$만 −55~−84 kN이고 $r_{j-2}$·$r_j$는 ±8.5 kN 안 | `control_d1_rule` 2.2 |
| F9-4 | C-d(두 주기 전 비교)는 $k+2$ 검출을 잃는다(−150 bar 100 → 77 %, −100 bar 75 → 44 %). C-m은 가짜 FAULT 21/21을 지우고 $k+2$ 손실 0, 과도 주기 모든 도약 행에서 D1′ 이상. 둘째 비 최대 0.078(J4 RR, 정정), 자이로 공급 0.173 | `control_d1_rule` 0·2.3, `control_cm_switch` 4 |
| F9-5 | C-m은 C0(현행 D1″)의 부분집합이다. 둘째 비교는 첫 비교가 설명하지 못한 다리에만 적용된다(`two_pressure.py` 2131~2136, C9″에서도 같은 파일). 그래서 새 FAULT를 만들지 못하고, D1_step 사유가 없는 줄은 명령·끝 위상·WARN/FAULT가 같다 | 코드, `control_cm_switch` 1.5 |
| F9-6 | 실기 시각 몫은 하네스보다 클 가능성이 크다(조건부). C-b(압력 창 평균)는 정합 필터 + 정렬 ≤ 1~2 ms가 하드웨어로 보장될 때만 성립 | `hydraulics_pressure_sampling` 0·3·4 |
| F9-7 | A/A 조합별 바닥(슬롯 키만 11, + J7 A 3, + C-m 8, + J7 A + C-m 0 + y). J7 A 손익분기 φ 0.33(C-m과 함께 0.65). 판 8 짝 규칙은 후보 자신의 결과로 층을 정해 FAULT 줄이 구조상 N이 됐다 | `stats_aa_j7` 요약·1·2.2 |
| F9-8 | J7 A를 C-J (i)·A/A·G′에만 두면 허용 0인 C-S·C-J (ii)에 플립 바닥이 남는다(C-S 184단위 p 0.5 %에서 멈춤 60 %) | `stats_impl_check` 1 |
| F9-9 | 판 9 run_v5 실행 줄은 모두 LOC 분기다(경우 A). 프리셋 `with_10hz_d1`이 `soil.enable=True`를 넣고(`c2.py` 2991~2997), `_is_crawler_lifted_for_d1`은 soil 켬에서 LOC 확정 ∧ 재접촉 의심 없음이다(`c2.py` 5622~5630). 실측 16설정 모두 `loc_rule`(`control_r3_check/cfg_paths_check.json` `d4674ad0…`). r79 경로도 같은 프리셋을 거친다(`control_r3_check` 1.2) | `control_r3_check` 1 |
| F9-10 | soil 끔(위상 규칙)에서는 C-m이 이탈 과도 k0·k1에서 D1′보다 낮다(bases_phase k0 −100 bar 10/23). 판 9 실행 조건 밖이다. bases_liftoff k0~k2는 폴백 때문에 C-m = C0인 항등 칸이다 | `stats_r3_check` 1, `control_r3_check` 1.5·2 |
| F9-11 | 판 8 T9 ITEM_GROUPS의 FAULT 판별이 실제 생산자 문장(`final ready -> fault`)을 잡지 못했다. T9′에서 후보 `final` 값으로 고쳤다(기록칸만 바뀜) | `control_r3_check` 6, `impl_report_3` 3 |
| F9-12 | R1: 저장 V0의 D1_step 줄 수 S = 5단계 V0 1356줄 중 8, census V0 main 100줄 중 0, 저장 격자 V0 768 run 중 0 | `impl_report` 6 |
| F9-13 | R2: 에피소드 192의 판정 행 8개가 모두 C-m ≥ D1′, 조용한 주기 100 %, 실제 도약 거짓 FAULT C-m 0·C0 0·D1′ 3. +100 bar 과도 행 여유 +14건(+2.41 %p), 베이스 군집 95 % [−0.74, 5.04] | `stats_register` 5.1 |
| F9-14 | C9′ R3(순차 0xFFFF·worker 8): 대조 c1 identical, c2 as_expected(8/8), c3 identical, c4 identical, c5 identical, c6a·b·c identical, c7 as_expected(9/59), c8 identical, c9 identical. R4(T9′ `--design-reading`) frozen | `r3_runs/cmp/*.json` 상태, `stats_register` 3 |
| F9-15 | R4 봉인 전 측정(C9′·T9′): N 0/312(CP95 0.00956, k 3, MDE80 1.76 %p), E 0/27(CP95 0.105), same_hash 0, 첫 별칭 0, 식별 결함 0, 모든 슬롯 기준 통과. J7 닫힌 목록 플립 N 10/312(기록) | `stats_register` 1 |
| F9-16 | R2 사건 기준 +100 bar k2 손실 4/53은 C-m 중앙값이 사건 직후 첫 변위 표본 다음 한 주기 동안 사건 전 수준에 머무는 구조다(부록 D) | `control_rules_draft/` |
| F9-17 | (초안 0의 도구·경로 공백) → **Q9-1 (a)로 해소**(F9-19) | 초안 0 머리말 |
| F9-18 | **12a 입력은 r79 경로다.** 판 8 12a(`step9_dg3_ed8.ps1`)는 `las_t3_dg3.py run --levels L2,L3 --keys-file <H6 135키>`(VBN·VBN0, `R79_ROD_MODEL=plant_truth`)로 돈다 | `impl_report_4` 0절 |
| F9-19 | C9″ `a756d5cc`: r79 경로에 C-m 배치 스위치(`R79_D1_BATCH`, worker 설치 `r79_sensor_screen.py` 928·1022~1031, run 뒤 관문 1035~1046, 사이드카 `<stem>.d1_switch.json`, 이어 돌리기 거부). 배치 `ED9_R79_BATCHES = ("ed9_12a", "ed9_12b", "ed9_l1ref")`(`run_v5.py` 490)를 `D1_MEDIAN_BATCHES`(496)에 넣었다. C8 → C9″ 실행 경로 변경 7파일, C9′ → C9″ 3파일, 시험 둘로 고정. 판정 커밋: 첫 T9″ `1f43a1f2`(대체, 태그 보존) → T9″ `340c3622`(12a·12b 연결) → 감사 M-5·M-6 반영 T9″ `b59f5b90002568907e0c563fa96eb8918a83c821`(11.2) | `impl_report_4` 1~3, `impl_report_5` 0~1, decision_log 836, `audit_c9c` M-5·M-6 |
| F9-20 | **r79 `full_config` 새 필드**: C9부터 C-m 끔 r79 줄의 `controller_settings.full_config`에도 `"imu_residual_median_check": false`가 들어가고 `full_config_sha256`이 C8과 다르다. 쓰는 곳은 `las_t3_dg3.py` 96~113행 하나이고, 경로 1 판정 도구는 읽지 않는다. 읽는 곳은 `las_t3_judge.py`(판 4~5 도구)뿐이고 `DG3_IGNORED_SETTING_PREFIXES`(97행)로 비교에서 뺀다 | `impl_report_4` 2절 공개, `impl_report_5` 3절 |
| F9-21 | **C9″ 실행 전 감사**(`audit_c9c`): x4 제외 키에 `run_commit`이 없어 반드시 differs(B-1), 봉인 조건 미고정(M-1), `step_check`가 판 9 `.done` 꼴을 받지 못함(M-2), 12b `decide` → `12b_vbkn` 순서 강제 없음(M-3), r79 `.done`이 오류 줄을 보지 않음(M-4), 12a·12b 보고 표지 없음·`RULE_ED9` 별도 리터럴(M-5), l1ref 줄 수·키 파일 고정에 코드 경로 없음(M-6) | `audit_c9c/report.md` |

## 2. 선택
| 안 | 판단 |
|---|---|
| D1″ 규칙 | **C-m** 채택(사용자 결정). C-d·C-mo·C-b·C-e·C-f 채택 안 함 |
| C-m 적용 범위 | D1″만, 모든 팔 공통(V0·VBN·VBN0·LSN·VBN 감도·VBKN·VBKN0, run_v5 경로와 r79 경로). 프리셋 인자 기본 끔 + 판 9 배치 스위치(사용자 결정 (가′)) |
| C-m 유효 기준 | LOC 확정·soil 켬(F9-9). soil 끔 + C-m 켬은 실행 뒤 관문이 거부 |
| 슬롯 키 | (원천, 슬롯) |
| J7 | A(닫힌 목록, 모든 J7 비교). B(하네스 자이로 공급)는 판 9 밖 별건 |
| A/A 짝 | 기준 층 고정(처리 전 공변량), `b_shape` 같은 형상 한정, 같은 해시 제외·재시도 없음. 위상 회피는 하지 않음 |
| k | 봉인 전 같은 경로 측정으로 숫자 봉인(사용자 결정 (가)). $k_E$ 1 고정(사용자 결정, 값 본 뒤) |
| G′ 키 | 판 8 키 339슬롯 재사용(사용자 결정). V0 쪽은 본 자료 |
| census V0 | C-J·C-S 재생 켬 줄, C-D·C-G 저장 격자 해시·지표 재사용(사용자 결정) |
| 5단계 | 해시 재생 동일성 시험 |
| 도구·경로 공백 | Q9-1 (a)(사용자 결정) |
| 판 8 P8 관문 | Q9-2 승계(사용자 결정) |
| 종합 표기 | Q9-3(10절) |
| 경로 2 사례 | Q9-4: 경로 2가 자기 러너로 스스로 다시 돌림 |
| S9-C | Q9-5: 둔다 |
| C9″ 재현 불일치 | Q9-10 (가): 봉인하지 않고 멈춰 원인 규명(사용자 결정 2026-11-29) |
| x4 `run_commit` | 감사 B-1 (가): `compare_selection.py --expect-run-commit-change`로 C9′ → C9″일 때만 제외(사용자 결정) |
| 12a·12b 보고 표지·`RULE_ED9` 파생, l1ref 줄 수·키 집합 판정 | 감사 M-5·M-6: 지금 T9″에 넣어 다시 고정(사용자 결정) |
| 판 9 결과의 논문 v5 반영 | 하지 않음. 판 9 V0 = "v5 제어기 + C-m"이다(사용자 결정 2026-11-28) |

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
- 대상: D1″가 판정하는 주기 $j$의 헤드 계단 후보 다리 $i$. 후보 조건은 $\lvert\Delta p_{h,i}\rvert$ > `max_step_Pa`(100 bar, 엄격 부등호, `two_pressure.py` 2080행)다.
- 다리 $i$는 다음 두 조건을 **모두** 만족할 때만 설명되지 않는다(`D1_step`, FAULT).
$$\lvert r_j-r_{j-1}\rvert\ge\rho\lvert\Delta p_{h,i}\rvert A_{p,i}\quad\text{그리고}\quad\lvert r_j-\mathrm{med}_j\rvert\ge\rho\lvert\Delta p_{h,i}\rvert A_{p,i}$$
- 첫 조건을 만족하지 않으면 `INFO_PRESSURE_STEP:<leg>:head:imu_residual`, 첫 조건은 만족하고 둘째를 만족하지 않으면 `INFO_PRESSURE_STEP:<leg>:head:imu_residual_median`이다(`two_pressure.py` 2131~2134).
- 기준 $r_{j-n}$은 저장한 $(\sum F,\hat f_z)$ 쌍을 주기 $j$의 $M_{eff}$로 다시 계산한다(2148행).
- **유효 기준**: D1″를 쓸 수 있는 주기다. 곧 규칙 `explained_imu` ∧ 크롤러 이탈(`is_crawler_lifted`) ∧ $\hat f_z$ 있음 ∧ 유한값이다. 그 밖의 주기는 기준을 모두 비운다(2151~2167행). 리셋·복원도 비운다(1527행). 유효 기준이 3개 미만이면 첫 조건만 쓴다(2146~2147행).
- **유효 기준 = LOC 확정·soil 켬**: `is_crawler_lifted`는 soil 켬에서 LOC 확정 ∧ 재접촉 의심 없음이다(`c2.py` 5622~5630). 판 9 실행 줄은 모두 soil 켬이다(F9-9). C-m 켬 ∧ `soil.enable` 거짓인 run은 실행 뒤 관문 `verdict_runs.d1_median_record`(388~419행)가 RuntimeError로 거부해 오류 줄(r79 경로에서는 오류 레코드)이 된다.
- 바꾸지 않는 것: D1′(크롤러 접지), 로드측 규칙, 범위·전류·유한값·고착, 첫 헤드 FAULT 뒤 계단 규칙 정지.
- 설정: `TwoPressureSettings.imu_residual_median_check`(클래스 기본 거짓, 567행; meta 키는 켰을 때만, 931~932행). 프리셋 인자 `C2Config.with_10hz_d1(imu_residual_median_check=False)`(기본 끔). 켜는 수단은 3.4의 배치 스위치뿐이다.
- 위 `two_pressure.py`·`c2.py`·`verdict_runs.py` 행 번호는 C9′ 기준이다. C9′ → C9″에서 이 세 파일은 바뀌지 않았다(F9-19).
- **남는 위험(기록)**: LOC 뒤 감지되지 않는 크롤러 부분 재접촉(재접촉 감시는 READY에서만 30 kN·1 s). 진짜 고장을 놓치려면 0.3 s 안에 0.5 $\Delta F$(후방 ≥ 47.5 kN, 전방 ≥ 66.4 kN) 넘는 반대 부호 잔차 이동이 겹쳐야 한다(`control_r3_check` 1.5). 사건 직후 한 주기의 손실 구조는 부록 D.
- 실기 적용성: 판독·IMU·주기 표지만 쓴다. 3주기 창은 하네스 로킹 반주기(0.3~0.5 s)에 맞춘 가정이다. 실기 IMU 필터·정렬이 정해지면 다시 본다(hydraulics M-8a~j).

### 3.2 판 8 구성(이어받음)
- 판 8 규칙 3.1~3.8을 그대로 쓴다: (i-b) 제거, D6 증인 R2, PSW δ 0.05 mm, 경고 (0.8, 3.6), 기록 키, 설정·태그, H3′, L-2. A_ib·A(i)·A(ii)·B3·P1 보완·③ rev 7도 그대로다(부록 A).
- 판 9 변경은 3.1의 C-m과 그 스위치·태그·관문뿐이다. 판 8 구성 코드는 바꾸지 않았다.
- C8 → C9″ 실행 경로 변경은 **7파일**이다: `c2.py`·`two_pressure.py`·`v5_options.py`·`run_v5.py`·`verdict_runs.py`(C9′까지) + `las_t3_dg3.py`·`r79_sensor_screen.py`(C9″). C9′ → C9″는 3파일(`run_v5.py`·`las_t3_dg3.py`·`r79_sensor_screen.py`)이다. 시험(`test_ed9_cm_switch.py` 407~419, M-6 (b))이 이 목록을 고정한다(`impl_report_4` 0·2절, `audit_c9c` 대조표).

### 3.3 설정·태그
| 설정 | 판 8(끔) | 판 9 배치(켬) |
|---|---|---|
| V0 | `final_C4G2_LAS_K1` | `final_C4G2_LAS_K1_CM` |
| VB(v5 ③) | `final_C4G2_P3_LAS_K1` | `final_C4G2_P3_LAS_K1_CM` |
| VBN, LSN1~4, VBN<key>, VBKN | `final_C4G2_P3X_LAS_K1_LSB_ED8` | `final_C4G2_P3X_LAS_K1_LSB_CM_ED8` |
| VBN0, VBKN0 | `final_C4G2_LAS_K1_LSB_ED8` | `final_C4G2_LAS_K1_LSB_CM_ED8` |
- 설정 이름은 판 8과 같다(VBN 등). 판 9 줄은 태그 `_CM`과 줄 기록 `d1_settings: {"imu_residual_median_check": true}`(켬일 때만)로 가른다. r79 줄도 같다(run 뒤 관문이 `d1_settings`를 더함).
- `_CM`은 `_TCL` 뒤, `_ED8` 앞이다. `with_switch_tags` 순서는 LAS → K1 → LSB → TCL → CM → ED8이다. 태그는 run 자신의 설정에서 붙는다.
- ③ 판별은 기준 태그 `extend_start_revision_of_tag`로 한다. `_split_tail`이 `_ED8` → `_CM` → `_TCL` → `_LSB` 순서로 뗀다(`v5_options.py` 912~920). VBN 계열 태그 → rev 7, VBN0 계열 → None이면서 `is_lock_start_b_tag` 참.
- 정체성: ed9 규칙 집합은 V0 줄·처리 줄 태그가 위 표의 켬 태그이고 `d1_settings`가 켬이어야 한다. 아니면 `setting_defect`다. ed8 규칙 집합은 `_CM` 줄을 거부한다(`impl_report_2` 3절, `impl_report_5` 1절 시험).

### 3.4 배치 스위치와 관문(C9″ `a756d5cc`)
- 켬 배치 `D1_MEDIAN_BATCHES`(`run_v5.py` 496): run_v5 배치 `ed9_heldout_v0`, `ed9_heldout_aa2`, `ed9_heldout_aa3`, `ed9_heldout_same_shape`, `ed9_census_v0`, `ed9_keys`, `ed9_t8`, `ed9_cases`, 그리고 r79 배치 `ed9_12a`, `ed9_12b`, `ed9_l1ref`(`ED9_R79_BATCHES`, 490). `ed9_*` 처리 팔 run_v5 배치는 판 8 배치 job을 그대로 쓴다(`ED9_ARM_BATCHES`, 484). r79 배치 이름은 `run_v5.batch_jobs`가 거부한다(r79 경로 전용).
- 끔 쌍둥이 `ED9_OFF_TWIN_BATCHES`(502): `ed9_heldout_same_shape_off`, `ed9_census_v0_off`. `ed8_*` 배치는 끔이다.
- run_v5 경로 관문: worker마다 설치, 명시 거짓 위에 참을 씌우거나 다른 값으로 다시 설치하면 거부, 이어 돌리기에서 저장 줄의 C-m 상태가 배치와 다르면 거부, run 뒤 `d1_median_record`(설정 상태와 배치 기대 불일치·soil 끔 거부). `.done`·사이드카에 `batch`·`d1_median`을 남긴다.
- r79 경로 관문(`impl_report_4` 2절): `R79_D1_BATCH`(`R79_V5_SETTING`과 함께)가 있으면 `run_job` 첫머리에서 worker 설치(`r79_sensor_screen.py` 928·1022~1031, 다른 상태 재설치 거부 → 오류 레코드), 태그는 run 설정에서 `_CM`, run 뒤 `d1_median_record`(1035~1046, 불일치·soil 끔·설정 없음 → 오류 레코드, 통과하면 `d1_settings` 기록). 부모 `las_t3_dg3.py`는 `<out stem>.d1_switch.json` = `{batch, d1_median}`를 쓰고, 이어 돌리기에서 `partial.jsonl`의 C-m 상태가 다르거나 다른 run의 사이드카가 있으면 거부한다. 변수가 없으면 예전 run 그대로다.
- 키 파일 sha 대조(`run_v5.py` 518~519, 671): `census_keys_ed8.json` `278b332f694405d5f9be432467e294b64492d5ffd638a76986e819460c88c535`, `heldout_g_ed8.json` `a18b5818734f1b10840c903fb9e4b5c140f619705048344f9ea48d16d3142ee5`, 격자 키 `confirm_b_grid192.json` `4e80e69bd2233b994853ae3f60ed0749f2c39c7dbb6390bc012b016efa5cf85b`. r79 키 파일(H6 135키, `l1_keys_12b.txt`, `l1_keys_d3c6c57e.json`)은 runs 파일의 `keys_sha256`·`expected_keys`로 러너가 시작 전에 대조한다(11.1, 감사 M-6).
- C9″는 T9′의 자식이라 T9′판 판정 도구 파일을 트리에 품는다. 실행 경로 밖이다(M-6 (b)). 판정은 판정 worktree(T9″ worktree, 봉인 뒤 T9‴ worktree)에서만 한다.

### 3.5 기록만 하는 것(명령 불변)
- C-m 사유(`imu_residual_median`) 줄 수, 기준 유효 수(`ed9-diag` trace 칸), 판 8 3.5 기록 키 전부.
- r79 줄의 `controller_settings.full_config`·`full_config_sha256`(F9-20): 기록 칸이다. 판정 정의는 이 칸을 쓰지 않는다([정의 E9-P2-4]).

## 4. 판정 단계와 순서
| 순서 | 단계 | 커밋 | 판정/기록 | 멈춤 |
|---|---|---|---|---|
| 봉인 전 1 | (끝남) C9′ 측정: R3a·R3b·R3c, 대조 c1~c9, R4 | C9′ `15d3a4a4`·T9′ `c79b009a` | 봉인 전 확인값의 원측정(F9-14·F9-15) | 끝남 |
| 봉인 전 2 | (끝남: 7.5.1 조건 1~5 모두 기대와 같음, 7.5.2 끝) **C9″ 재현**(7.5.1, 출력 루트·러너는 재시도 판 대응 7.5.2): C9″에서 R3a·R3b·R3c, 스캔, 대조 c1~c9, T9″에서 R4, 그리고 C9′ 결과와 x1~x4 대조. 시작 전에 이 초안의 7.5.1을 고정한다(M-1) | C9″ `a756d5cc`·T9″ `b59f5b90002568907e0c563fa96eb8918a83c821` | 봉인 전 확인값(봉인 조건) | x1~x4 중 하나라도 identical 아님, c1~c9 상태가 C9′와 다름 → 봉인하지 않고 멈춰 원인 규명(Q9-10 (가)) |
| 0 | **S9-R 봉인**(verif 봉인 전 감사 차단 0, T9″ 예외 감사 차단 0) | master | – | 차단 > 0, 봉인 전 2 미완 |
| 2 | 실행 커밋 = C9″ `a756d5cc0d3656bc3fde6eabe9a33903310dcecb`(고정) | – | – | 교체는 사용자 승인 뒤에만. 교체하면 봉인 전 2(재현)와 7.5부터 다시 |
| 3 | 판정 커밋 T9‴(11.2, 상수만) + **R4 재현**(P9-11) + verif 감사 | T9‴ | 판정(관문) | 감사 차단 > 0, 범위 밖 변경, R4 재현 불일치 |
| 4 | 구현 확인: P9-0(봉인 전 확인값 재인용), P9-1, P9-2(두 경로), P9-4, P9-10, l1ref | C9″ 실행, T9‴ 판정 | 판정(관문) | 실패·`setting_defect`·판정 불가면 멈추고 묻는다 |
| 5 | **해시 재생 동일성**(P9-S5, 12.1) | C9″ V0 1463 run, T9‴ | 판정(관문, 구현 정체성) | 불일치 = 구현 결함, 멈춤 |
| 6 | **census**(5절) + census 경로 2 | C9″ `ed9_keys` 1043, T9‴ | 판정(관문) | 실패·`setting_defect`·판정 불가 → S9-C 안 함, 판 9 멈춤 |
| 7 | **S9-C 기록 커밋**(11.3) | master | – | – |
| 8 | **held-out G′**(7절) | C9″ `ed9_keys` 339, T9‴ | 판정 | 실패면 멈춤 |
| 9 | T-JR-12a(8절) | C9″ r79 `ed9_12a`, T9‴ | 판정 | 같음 |
| 10 | T-JR-12b(8절) | C9″ r79 `ed9_12b`, T9‴ | 판정 | 같음 |
- 판정 실패는 멈추고 묻는다. 재실행하지 않는다.
- 단계마다 새 출력 경로, 있으면 거부한다. 출력은 `j9_runs/a756d5cc/` 아래 단계 이름 `_a1` 폴더다. 실패한 단계를 사용자 승인으로 다시 돌리면 `_a2` 꼴 새 경로를 쓰고 실패 폴더는 지우지 않고 공개한다(R3 재시도 규칙 꼴, decision_log 835).
- 단계 선후: 각 단계는 앞 단계 `.done`을 `step_check --form step_ed9`(11.1)로 확인한 뒤에 띄운다. 메인은 단계마다 대상 `.done` sha와 `step_check` 종료 코드를 파일로 남긴다(새 경로·있으면 거부·도구 sha는 사용 시점 기록, 11.1).
- **12b 순서**: `12b_plan` → `12b_vbkn0`(b1·b2) → 판정 `decide` → (`decide`가 `needs_b4`이면 `12b_vbkn0_b4` → 판정 `decide`를 새 출력 경로로 다시) → `12b_vbkn`.
  - `12b_vbkn0_b4`는 status `needs_b4`인 decision 파일과 그 sha를, `12b_vbkn`은 status `decided`인 decision 파일과 그 sha를 러너 인자(`-DecisionFile`·`-DecisionSha256`)로 받는다. sha 다름·파일 없음·다른 status·run 블록 ≠ decision `blocks`면 종료 3으로 시작을 거부한다(`common_r79_ed9.ps1` `Read-DecisionRecord`, 재감사 2 R2-3).
  - **두 단계의 `.done`이 받은 decision의 경로·sha·status·blocks·파일 시각을 담는다**(감사 M-3). 판정 도구는 decide → vbkn 순서를 보지 않으므로 이 `.done` 기록이 순서의 증거다.
  - 기록(재감사 2 R2-3): b4 블록의 runs 템플릿(`VBKN0_b4`·`VBKN_b4`의 키·plan 경로)은 아직 없다. 없으면 블록 대조가 종료 3으로 막으므로 거짓 통과는 없다. `needs_b4`가 나오면 그때 템플릿을 만들고 그 sha를 단계 기록에 남긴다. 판정 도구는 decide → vbkn 순서를 보지 않으므로 이 `.done` 기록이 순서의 증거다.
- G′ 처리 팔(VBN 339)은 8단계 전에 돌지 않는다. census 처리 줄은 6단계 전에 돌지 않는다.
- census 실패면 S9-C를 하지 않고 판 9는 멈춘다. G′ 처리 팔은 돌지 않았으므로 G′ 키는 다음 판에도 VBN 미관측이다.

## 5. census(본 행 전수, 결정적 관문)

### 5.1 판정 집합(개수와 키)
- 판 8 5.1 표 그대로다: C-J 388(VBN 100 + LSN1~4 각 72), C-S 460(10설정 × 46, 판정 4설정 184), C-D 24(D 12키 × {VBN, VBNslow}), C-G 171, 합계 1043.
- 키 파일: `ed8_design/keys_seal_41e107e9/census_keys_ed8.json`(sha256 `278b332f…`, C9″ 상수와 같음). 처리 줄은 `ed9_keys --jobs-file <이 파일>`(C-m 켬, 태그 `_CM_ED8`)이다.
- **V0 기준(비대칭)**
  - C-J·C-S: **5단계 재생의 `ed9_census_v0` 줄**(C-m 켬, 100 job). T9‴ `census --rule-set ed9 --v0 <그 출력> --v0-step-done <.done>`. `check_census_v0_rerun`(T9′ 779~808행, T9″ `b59f5b90` 796~825행)이 run_v5 `main` V0 job 100개와 키 집합이 정확히 같고 설정이 V0뿐인지 본다. 개수가 다르거나 바깥·빠진 job·다른 설정이 있으면 `setting_defect`, 오류 줄·중복은 판정 불가다. 실행 근거: c4(끔 ↔ 저장 main.jsonl `9ad74990…`) identical, c5(켬 ↔ 끔) identical(C9′; C9″ 재현에서도 같아야 함).
  - C-D·C-G: **저장 격자 V0**(`ed6_design/keys/confirm_b_grid192.json`의 v0_pair 파일, C8·C-m 끔). 해시와 지표를 C-m 켬 값으로 그대로 쓴다. 근거는 아래 분석 근거 문장이고, **실행 근거는 없다.**
  - 이 비대칭은 공개 항목이다(13.2 4).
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
- 목록: {`WARN_D1_IMU_GYRO_MISSING`, `WARN_D1_IMU_INPUT_MISSING`}(`jp3_ed8_judge.py` `J7_CLOSED_LIST`, T9′ 199행, T9″ `b59f5b90` 206행, 내용은 T9″에서 바뀌지 않음).
- 근거(코드 성질): 둘 다 `_event_once`로 줄당 최대 1회 나는 기록 경고이고, 명령·상태 기계에 닿지 않는다(`two_pressure.py` 2181·2184행, 모듈 설명 48~51행).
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
- k 식의 기준: 판정 도구가 8단계에서 동결 $x_{AA}$·$n_{AA}$로 새 $n_N$에서 $k_N$을 다시 계산한다(`jp3_ed8_rules.py` 682행 docstring, 721~722행). 문면 구간(214~331 → 3, ≤ 213 → 2)은 이 계산과 같다(`stats_register` 민감도: 150~213 → 2, 214~331 → 3, 332~339 → 4; $n_{N,8}$ ≤ 312라 4는 나오지 않는다).
- 참 처리 귀무 바닥에 따른 거짓 실패(`stats_register` 2절, 해석식, 층 사이 독립)

| 참 처리 귀무 바닥 | r 1: N / E / 결합 | r 2 결합 | r 3 결합 |
|---|---|---|---|
| 0.1 % | 0.03 % / 0.03 % / 0.06 % | 0.52 % | 1.8 % |
| 0.2 % | 0.38 % / 0.14 % / 0.52 % | 4.3 % | 13.0 % |
| 0.5 % | 7.3 % / 0.8 % / 8.0 % | 39.8 % | 70.8 % |
| 1.0 % | 38.0 % / 3.0 % / 39.8 % | 88.5 % | 98.8 % |
| Jeffreys 예측(r = 1) | 2.19 % / 11.24 % / 13.19 % | – | – |

- 예측 문장(기록, P9-13): 층별 귀무 기대 실패 수 N 0.50, E 0.48(Jeffreys 평균 × n). 판 8의 S8-C 예측 빈 자리 꼴은 판 9에 없다.

### 7.5.1 C9″ 재현(봉인 전 2, 봉인 조건)
- 실행 커밋이 C9′ → C9″로, 판정 커밋이 T9′ → T9″로 바뀌었다(Q9-1 (a)). T9″의 ed9 규칙 집합은 `ED9_RUN_COMMIT` = C9″(`jp3_ed8_judge.py` 267행)라 C9′ `.done`을 `setting_defect`로 거부한다. 그래서 7.5 값은 C9″·T9″에서 다시 재야 쓸 수 있다.
- 명령: `impl_report_4` 9절 1~6과 `impl_report_5` 5절(R4·x4 정정). 출력 루트 `ed9_design/r3_runs_c9c/`, 순차 0xFFFF·worker 8, 러너 `~/.claude/runners/outrigger-ed9-c9c/runner_r3_c9c.ps1`(`c23d2342…`, 23단계, `steps_r3_c9c.json` `79d7a6c9…`; 감사 `audit_c9c` 대조표 "같음"), 단계 러너 `step_ed9.ps1`(`41ab1f9d…`). R4는 감사 M-5·M-6 반영 T9″ `b59f5b90002568907e0c563fa96eb8918a83c821`에서 돌고, 출력은 `r3_runs_c9c/r4_` + 그 커밋 앞 8자 폴더다.
- **조건**(모두 만족해야 7.5 값을 봉인값으로 쓴다)
  1. C9″ 대조 c1~c9의 상태가 C9′ 값(F9-14)과 같다: c1·c3·c4·c5·c6a·c6b·c6c·c8·c9 identical, c2·c7 as_expected(허용 8·9, 허용 불변 0).
  2. **x1**: C9′ R3a 다섯 jsonl ↔ C9″ R3a 다섯 jsonl, `compare_identity --expect-switch same --with-d1-reasons` → identical(1463).
  3. **x2**: C9′ R3b ↔ C9″ R3b, 같은 꼴 → identical(1463).
  4. **x3**: C9′ R3c `off_plain`·`on_plain`·`on_trace` ↔ C9″ 같은 이름, 각각 같은 꼴 → identical(59씩).
  5. **x4**: `compare_selection.py --reference r3_runs\r4_c79b009a\ho_k_selection.json --new <C9″ R4 출력> --expect-status frozen --expect-run-commit-change 15d3a4a4f0d3244c242e98856d2228160d090b2d a756d5cc0d3656bc3fde6eabe9a33903310dcecb` → identical(입력 job 1363). 비교에서 빼는 키는 `spec_sha256`·`design_reading`·`rule`·`judge_code`·`command`, `inputs`(job 집합만 비교), 그리고 **`run_commit`(값이 참조 C9′ `15d3a4a4` → 새 C9″ `a756d5cc` 그대로일 때만)**이다. `run_commit`이 그 두 값이 아니면 `differs`다(감사 B-1 (가), `compare_selection.py`는 sha `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`판).
- 하나라도 어긋나면 봉인하지 않고 멈춰 원인을 가린다(Q9-10 (가), 사용자 결정). 원인이 C9″ 구현 결함이면 고쳐 다시 재현하고, 하네스·환경 차이면 C9″에서 7.5를 새로 잴지 그때 사용자가 정한다. 다시 잰 값으로 7.5를 그 자리에서 바꾸지 않는다.
- R3c ③(`ed9-diag`, C9 기반 진단 커밋 `8e0bce46`)은 다시 만들지 않는다(control 판단, 감사 `audit_c9c` "받아들인다"). c8(③ ≡ ②)과 x3가 실측으로 가린다.
- 공유 numba 캐시(`outrigger-ed9-c9c\numba_cache\a756d5cc\`)를 1키 건식과 R3 재현이 함께 쓴다. 같은 소스·같은 인터프리터라 결과 비트에는 영향이 없다고 본다[추정]. x1·x2가 실측으로 가린다(감사 R-1).
- 봉인 뒤 5단계(12.1)의 기준선은 C9″ R3b(`r3_runs_c9c/r3b_on_a756d5cc/`)와 C9″ R4(위 폴더)다.

### 7.5.2 R3 재시도 판 대응(2026-11-29)
- **읽기 규칙**(재감사 3 B3-1, 사용자 결정 2026-11-29, decision_log 836): 7.5.1 본문은 자리표시 두 개(T9″ 커밋 자리 `S9R_T9PP_COMMIT` = `b59f5b90002568907e0c563fa96eb8918a83c821`, `compare_selection.py` sha 자리 `S9R_COMPARE_SELECTION_SHA256` = `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`)만 채우고 다른 바이트는 그대로 둔다. 봉인 감사는 두 값을 자리표시로 역치환해 절 sha `442e6957…`(7.5.1 제목 줄부터 7.5.2 제목 앞 빈 줄까지 14줄, 정정 전 초안 2의 312~325행, UTF-8, LF 결합)을 재현한다. 7.5.1이 인용하는 첫 시도의 출력 루트·러너는 이 절의 대응으로 읽는다. 이 절은 7.5.1 밖이다. 아래 "명령 항목"은 7.5.1의 둘째 글머리(`- 명령:`), "기준선 항목"은 마지막 글머리다.
- **대응**(7.5.1과 이 문서의 다른 절 모두에 적용)

| 7.5.1의 문자열 | 읽는 값 |
|---|---|
| 출력 루트 `ed9_design/r3_runs_c9c/`(명령 항목) | `ed9_design/r3_runs_c9c_r2/` |
| 러너 `runner_r3_c9c.ps1`(`c23d2342…`, 23단계)(명령 항목) | `~/.claude/runners/outrigger-ed9-c9c/runner_r3_c9c_r2.ps1`(sha256 `b74b3ce447167adcd58b0aaadfa6997a0ff274258e0ea513c686ef4078767dbe`, 23단계; 사본 `ed9_design/d1_prerun/runners_r2/runner_r3_c9c_r2.ps1`) |
| `steps_r3_c9c.json` `79d7a6c9…`(명령 항목) | 첫 시도의 생성 기록으로만 인용한다. r2의 단계 목록은 러너 파일 안의 `$Steps`다(재시도 판에 맞는 steps json은 없다, 재감사 3 B3-1) |
| R4 출력 `r3_runs_c9c/r4_` + T9″ 앞 8자(명령 항목) | `r3_runs_c9c_r2/r4_b59f5b90/`(T9″ `b59f5b90`, 구현 9차 6절 15행) |
| 5단계 기준선 `r3_runs_c9c/r3b_on_a756d5cc/`와 "위 폴더"의 R4(기준선 항목) | `r3_runs_c9c_r2/r3b_on_a756d5cc/`와 `r3_runs_c9c_r2/r4_b59f5b90/` |
| 명령 출처 "`impl_report_4` 9절 1~6과 `impl_report_5` 5절"(명령 항목) | **구현 9차 6절 명령표**(`impl_report_9.md`)가 구현 4·5·7·8차보다 우선한다(decision_log 836). 그 표는 맨 앞에 `$R` = `…\ed9_design\r3_runs_c9c_r2`를 두고, step_check·스캔·c1~c9·x1~x3·R4·x4가 모두 그 `$R`로 돈다. 아래 "명령표 판독"이 그 표 주 (b)의 두 예외를 대신한다 |

- 바뀌지 않는 것: 단계 러너 `step_ed9.ps1`(`41ab1f9d…`), 순차 0xFFFF·worker 8, 7.5.1 조건 1~5의 기대 상태·수, x4의 `--expect-run-commit-change` 두 값(재감사 3 "7.5.1 봉인 문면 영향 정리" 표). r2 러너가 첫 판과 다른 점은 `-Root`·`key_presence`·`r3c --out-jsonl/--trace-dir`의 Root(23단계 모두), 로그 폴더 `logs_c9c` → `logs_c9c_r2`, 예약 이름뿐이다(25줄, 재감사 3 B3-1 `git diff --no-index`).
- **첫 Root `ed9_design/r3_runs_c9c/`는 어떤 대조·판정에도 쓰지 않고, 지우지 않고 보존한다. 봉인 커밋에 SUMS와 함께 커밋해 보존한다(대조·판정에는 쓰지 않음; 사용자 결정 2026-11-29).** 그 안에는 끝난 첫 단계 출력(`r3a_off_a756d5cc`)이 남아 있다(재감사 3 B3-1, `Test-Path`만). 충돌 스캔 범위(8절)와 경로 2 금지 목록(부록 C)에는 두 Root를 모두 넣는다.
- 7.5.1 첫 글머리의 "267행"은 T9″ `340c3622` 기준 행 번호다. T9″ `f99d65a6`·`b59f5b90`에서 `ED9_RUN_COMMIT`은 269행이다(재감사 2 R2-7). 7.5.1 안의 행 번호 인용은 그대로 둔다(decision_log 836).
- 사실(decision_log 836행 문장 그대로)
  > C9″ R3 재현 첫 시도(`r3_runs_c9c/`) 중단(공개 항목): r3a_ho_v0 exit 0(03:10) 뒤 r3a_ho_aa2가 run 42개에서 03:12부터 멈춤 — run_v5 풀(maxtasksperchild=1)이 03:12:02에 띄운 spawn 자식 PID 49156이 생성 직후 Suspended(사용자 승인으로 03:29 재개, 그 뒤에도 스레드 Wait/Executive·RSS 2 MB·CPU 0.05 s로 파이썬 로드 전 고착, 부모 `_handle_workers`가 popen_spawn_win32 준비 자료 쓰기에서 막힘); 사용자 결정으로 러너 트리 종료(03:3x, taskkill /T 139848; 49156은 접근 거부로 남음), 예약 해제, 결과 값은 보지 않음. 재시도 = 새 Root `ed9_design/r3_runs_c9c_r2/`(러너 `runner_r3_c9c_r2.ps1` b74b3ce4… = c23d2342…에서 출력 루트·로그 폴더 `logs_c9c_r2`·예약 이름만 바꾼 25줄), 03:40 시작, 예약 r-20261129034020-1fbca8.

  > C9″ R3 재시도(`r3_runs_c9c_r2/`) 완료: 23단계 모두 exit 0(03:40~05:53), 예약 해제, 멈춘 작업자 0; 결과 값은 아직 열지 않음 — 대조(step_check·스캔·c1~c9·x1~x3)는 구현 9차 정정 명령표, R4·x4는 9차 T9″ 재감사 뒤.
- 공유 numba 캐시(7.5.1 numba 캐시 글머리)는 첫 시도가 `taskkill /T`로 끝날 때 쓰던 중이었을 수 있다. 비트 영향은 x1·x2가 실측으로 가린다[추정](재감사 3 R3-3). r3c의 `numba_cache\r3c_1..3`은 첫 시도가 r3c에 닿지 않아 r2에서도 새 폴더다(같은 곳).
- R4는 M3-1 (가)의 구현 9차 T9″ `b59f5b90`(worktree `ed9-t9g`)에서 한 번만 돈다. `cmp/x4.json`은 다시 쓰지 않는다(재감사 3 메인 세션 권고).
- **명령표 판독**(구현 9차 6절 주 (b)·9절 확인 필요 2에 대한 규칙 작성자 판단, 2026-11-29). 7.5.1은 바꾸지 않고, 그 조건을 명령표에 이렇게 적용한다.
  1. **판정은 종료 코드가 아니라 각 보고 json의 `status`로 한다.** `compare_identity`는 `identical`과 `as_expected`를 모두 종료 0으로 낸다(`d1_prerun/scripts/compare_identity.py` 355~356행, sha `ad1324b5…` 판 = 12.1 도구 칸). 그래서 종료 0만으로는 조건 1(c1·c3·c4·c5·c6a·c6b·c6c·c8·c9 identical, c2·c7 as_expected, 허용 8·9, 허용 불변 0)과 조건 2~4(identical, 1463·1463·59×3)를 가리지 못한다. 메인은 단계마다 보고의 `status`와 그 조건이 정한 건수 칸만 열어 기대와 대조하고, 대조 결과를 파일로 남긴다. 종료 ≠ 0이면 명령표대로 곧바로 멈춘다. 종료 0이어도 `status`나 건수가 기대와 다르면 같은 멈춤이다.
  2. **c8: 예외로 두지 않는다**(명령표 주 (b)의 c8 예외는 7.5.1과 맞지 않는다). 7.5.1 조건 1은 c8 identical을 요구하고, 넷째 글머리가 "하나라도 어긋나면 봉인하지 않고 멈춰 원인을 가린다"이다. 다섯째 글머리도 "c8(③ ≡ ②)과 x3가 실측으로 가린다"로 c8을 봉인 조건으로 쓴다. "c8 다르면 ③만 버림"(부록 B c8 행)은 봉인 전 1(C9′ R3) 설계에서 ③ trace를 진단 근거로 쓸지 정한 처리이고, 봉인 전 2의 봉인 조건을 풀지 않는다. 그래서 c8이 `differs`(종료 1)면 다른 줄처럼 멈춘다. 그 뒤 ③만 버리고 다시 잴지는 Q9-10 (가)의 원인 규명 뒤 사용자가 정한다. 명령표의 c8 행은 다른 행과 같이 `Invoke-Checked`로 감싸야 한다(위임: python-expert 또는 메인).
  3. **R4 종료 1(stop): 예외로 두어도 7.5.1과 맞는다. 다만 판정은 x4가 한다.** `jp3_ed8_judge` stage5는 `frozen` 0, `stop` 1, `setting_defect`·`not_judgeable`·`--out` 있음 2, 도구 오류 3이다(T9″ `b59f5b90` `jp3_ed8_judge.py` 149·2230~2263행). 7.5.1 조건 5는 R4 상태를 직접 보지 않고 x4(`compare_selection --expect-status frozen`)의 identical을 요구한다. x4는 새 보고의 `status`가 `frozen`이 아니면 differs(종료 1)다(`compare_selection.py` 161~163행, sha `3bf7225d…` 판). 그래서 R4가 stop이면 조건 5는 반드시 실패하고, x4가 그 차이(키 경로·건수)를 원인 규명 자료로 남긴다. 판독: R4 종료 0·1이면 x4를 돌리고 **x4 종료 ≠ 0이면 멈춘다.** R4 종료 2·3이면 x4를 돌리지 않고 멈춘다(조건 5 판정 불가 = 봉인하지 않음). R4가 stop일 때 그 값으로 7.5를 고치지 않는다(7.5.1 넷째 글머리).
  4. 봉인 뒤 단계(3단계 P9-11, 5단계 12.1)의 stage5 판독은 이 항목이 아니라 11.2·12.1 문면을 따른다(12.1: (3) `status` ≠ `frozen`이면 구현 결함 멈춤).
- **봉인 전 2 결과**(봉인 조건 충족). 위 판독은 구현 10·11차의 대조 러너 `run_r2_compare.ps1`(sha256 `865edfa1754d36bd2766862e699f833aa87b69316d71e3c042b4f81d7d78be6f`)와 상태 대조 도구 `scripts/status_check.py`(`6b163135330315187918ddaf46fc86982e44f51c81cc527e648051814928e728`), 기대 상태 표 `scripts/expected_status_r2.json`(`84018b0bd7acddb651094e62a4e451a2680521d94ddf3b2617b24b905dd9aaac`, 20행)로 구현됐다(재감사 4 M4-1·M4-2, 재감사 5 M5-1·R5-2). decision_log 836행 문장 그대로:
  > 구현 11차(`impl_report_11.md`, SUMS 134; 러너 865edfa1…, 기대 표 20행 84018b0b…) 뒤 봉인 전 2 대조 실행(2026-11-29): `run_r2_compare.ps1 -Through x3` 종료 0 `[done] step_check..x3 passed`, `status_check_x3.json` status match; `-From R4 -Through x4` 종료 0 `[done] R4..x4 passed`, `cmp/r4_exit_code.txt` 0, `status_check_x4.json` status match — 7.5.1 조건 1~5 모두 기대와 같음(메인은 러너 끝줄·두 status_check의 `status`·R4 종료 코드만 열었다).
  - 그래서 7.5 봉인값을 그대로 봉인값으로 쓴다(7.5.1 조건 문장). R4는 종료 0(frozen)이었으므로 판독 3의 예외 경로는 쓰이지 않았다.
  - 봉인 뒤 5단계(12.1)의 기준선은 `r3_runs_c9c_r2/r3b_on_a756d5cc/`(r2 폴더 SUMS `ceb936de47d42acece12b66dfc06e2859a3aeaa4af0c7f029375f6f98d2d4c7a`)와 `r3_runs_c9c_r2/r4_b59f5b90/ho_k_selection.json`(`0b427a9a03657331b4727faea78d8735573f2000b23dcf8732ef4747b38aff26`)이다.

### 7.6 판정(8단계)
- 층별 실패 병합 단위 수 ≤ k(N: 7.5 식, E: 1). 항목 C-J (i)(6.5 적용), U832 셈. 전 줄 FAULT 0, J-P3 침범 0(두 경로).
- 입력: 처리 줄 `ed9_keys --jobs-file heldout_g_ed8.json`(339), V0 줄 = 5단계 재생 줄, census 처리 줄(2차 별칭), `--selection` = 5단계 T9‴ 출력 `ho_k_selection.json`(sha `<S9C_HO_K_SELECTION_SHA256>`).
- G′는 이 판에서 한 번만 쓴다.
- 비용(추정): 8단계 VBN 339회 약 0.8 h(판 8 7.6).

## 8. T-JR-12a, T-JR-12b
- 정의는 판 8 8절 그대로다(12a VBN 대 VBN0, 12b VBKN·VBKN0, P-pred seed 20261125, $n_{par}$ 20000 × $n_{rep}$ 10, b4 B안, 입력 바닥 VBKN0 b1·b2, 12b 센서 잡음 seed 50~53). 두 팔 모두 C-m 켬이다.
- **실행 경로(r79, C9″)**
  - 12a: 배치 `ed9_12a`. `las_t3_dg3.py run --levels L2,L3 --keys-file <H6 135키>`, VBN·VBN0, `R79_ROD_MODEL=plant_truth`, `R72_PATH=per_leg`, `LAS_T3_DG3_{LAS,K1,P3}=on`, `R79_D1_BATCH=ed9_12a`(F9-18). H6 135키 파일은 판 8 12a와 같은 파일이다(`06_analysis/03_hydraulic/coupled/v5/resume_k1/h6_dg3_v4on.json`, sha256 `ea0ab94c81e58eeb83ab2b6a63494a56c16bcd4165a62de47eba5efd03f23c89`, 로컬 입력; 14절).
  - 12b: 배치 `ed9_12b`. `step_plan12b_ed9.ps1`(판 8 10a와 같은 `jp3_12b_plan.py --edition 8`; 팔 이름 VBKN0·VBKN은 판 8과 같음, `.done` `selection_sha256`) → `step_r79_ed9.ps1 -Step 12b_vbkn0`(b1·b2) → 판정 `decide` → (`needs_b4`이면 `-Step 12b_vbkn0_b4` → `decide` 다시) → `-Step 12b_vbkn`(decision 파일·sha 필수, 4절).
  - l1ref(12b 기준): 배치 `ed9_l1ref`, `--levels L1`, 키 `l1_keys_12b.txt`(167)·`l1_keys_d3c6c57e.json`(102).
  - 러너 `~/.claude/runners/outrigger-ed9-c9c/`: `common_r79_ed9.ps1`, `step_r79_ed9.ps1`, `step_plan12b_ed9.ps1`, runs 템플릿(구현 5차 2절; 감사 M-3·M-4·M-6 반영판은 구현 7차 4절 표, sha와 사본 `ed9_design/d1_prerun/runners_r79/`는 14절).
- **판정(T9‴)**: 12a `jp3_tjr_judge_ed8.py --rule-set ed9`, 12b `jp3_12b_judge_ed8.py --rule-set ed9`(run_commit C9″, `_CM` 태그, r79 `d1_settings`, r79 사이드카 `{batch, d1_median}`, spec 봉인 관문). 사이드카 배치 대응: 12a `--dg3`·`--base`·`--new` = `ed9_12a`, `--l1-reference`·`--vbj-l1`·`--vbl-l1`·`--vbj0-l1`·`--vbl0-l1` = `ed9_l1ref`; 12b `--vbk0`·`--vbk`·`--runs` = `ed9_12b`, `--l1-reference` = `ed9_l1ref`(`impl_report_5` 1절). ed8 판독은 바뀌지 않았다(시험).
- **판정 보고 표지**(감사 M-5, 새 T9″): 12a·12b ed9 보고에 `rule_set`·`run_commit`·`spec_sha256`·`design_reading`(켰을 때만)을 넣는다(`reading_markers`, 재감사 2 R2-5). `jp3_ed8_judge` 보고(cases·l1ref·census·heldout·stage5)에는 `rule_set` 키가 없다. 그 판독은 `rule` 문구("…v9_rules.md …, T9"), `run_commit`, `spec_sha256`(그리고 켰을 때만 `design_reading`)으로 드러난다(구현 8차 2절; T9″ `b59f5b90` `jp3_ed8_judge.py` 2248~2252행). 판정서는 보고 종류마다 이 키로 판독을 확인한다. ed8 판독 보고는 바이트가 같다(시험).
- **판정 명령 꼴**: 사이드카 사전 점검이 옵션 토큰을 글자 그대로 짝짓는다(감사 R-2). 그래서 12a·12b 판정 명령은 `--옵션 값` 띄어쓰기 꼴로 쓰고, `--옵션=값`·약어·`records --dg3`의 여러 값 꼴을 쓰지 않는다.
- 12b `decide`는 봉인 전에는 늘 `setting_defect`다(자리표시 spec, 의도된 동작). 봉인 뒤 T9‴에서만 판정한다.
- r79 T4h(`*.npz`)는 git에서 제외된다(`.gitignore` 41행). 4·9·10단계 r79 출력은 판 8처럼 SUMS와 로컬 전용 목록·백업으로 고정한다(감사 R-5).
- 충돌 스캔 범위: 판 8 8절 목록 + 판 8 4·5단계 출력(`j9_runs/56849248/` 전부, **4단계 p815 r79 줄 포함**, 판 8 종료 4.6) + 판 9 봉인 전 출력(`ed9_design/r3_runs/`, `ed9_design/r3_runs_c9c/`(중단된 첫 시도, 7.5.2), `ed9_design/r3_runs_c9c_r2/`(재시도 판)) + 판 9 4~9단계 출력(`j9_runs/a756d5cc/`). **이 단계가 만들 12b 출력 폴더는 스캔에서 뺀다.** 블라인드 경로는 스캔 전에 접두로 뺀다. `step_plan12b_ed9.ps1 -ScanRequired`에 판 9 출력을 더한다.
- 12b와 P8-14 사례의 겹침: 판 8 8절 그대로(4사례 기록).

## 9. J-P3와 두 경로

### 9.1 범위
- 정의는 판 7 3.5·6.1 그대로다(③ rev 7, 조건 행 0 = 판정 불가, head-only = `head_only` 기록 상태). 판정 행 수는 판정 때 T4h로 센다.
- 경로 2 범위: census J-P3 판정 집합(C-J 388, C-S 판정 4설정 184, C-D 24, C-G 171), 사례 재생(P9-2), G′(339), 12a·12b. census·P9-2 경로 2는 S9-C 전에 끝낸다.
- **사례 재생(P9-2)은 경로 2가 자기 러너로 스스로 다시 돌린다**(Q9-4, 판 8 꼴; 사용자 결정 2026-11-29 "경로 2(P9-2)는 자기 러너를 쓴다"). 경로 2는 C9″ 실행 코드로 사례 E·F × {VBN, LSN1~4}를 자기 출력 폴더에 돌린다. 경로 2용 worktree는 규칙 위치(`.claude/worktrees/<이름>`)에 C9″에서 새로 만들고, 그 안의 판정 도구 파일(부록 C 4의 blob 목록)은 열지 않는다. **경로 1 러너 폴더 `~/.claude/runners/outrigger-ed9-c9c/`(`step_ed9.ps1` 포함)와 `outrigger-ed9-r3/`은 쓰지도 열지도 않는다**(부록 C). 경로 1의 `ed9_cases` 실행 출력은 열지 않는다.
- census·G′·12a·12b의 경로 2 입력은 판 8 9절 읽기대로 그 단계의 처리 줄(jsonl·T4h)이다. 경로 1 판정 출력은 열지 않는다.
- 경로 2 작성자는 경로 1 코드·출력·브랜치·blob과 감사가 인용한 경로 1 줄을 열지 않는다(Read·Grep·Glob·import 모두). 금지 목록은 부록 C다.
- 경로 2에는 이 문서를 통째로 넘기지 않는다(경로 1 코드 줄을 인용한다). 9.2의 [정의] 문장과 판 8 9절 333행의 넘김 문장만 메인이 원천에서 글자 그대로 옮긴다.

### 9.2 넘길 [정의] 문장(이 판에서 새로 정함)
| # | [정의] 문장 | 출처 |
|---|---|---|
| [정의 E9-P2-1] | "G′ 단위는 (원천, 슬롯)으로 식별한다. 슬롯 이름만으로 식별하지 않는다." | 이 문서 7.1(판 8 종료 4.2) |
| [정의 E9-P2-2] | "판 9 처리 줄의 태그는 VBN 계열 `final_C4G2_P3X_LAS_K1_LSB_CM_ED8`, VBN0 계열 `final_C4G2_LAS_K1_LSB_CM_ED8`이다. ③ 판별은 태그에서 `_ED8`·`_CM`·`_TCL`·`_LSB`를 뗀 기준 태그로 하며, VBN 계열은 rev 7, VBN0 계열은 ③ 없음이다." | 이 문서 3.3 |
| [정의 E9-P2-3] | "판 9 J-P3 판정 집합은 census C-J 388, C-S 판정 4설정 184, C-D 24, C-G 171, 사례 재생 E·F × {VBN, LSN1~4} 10줄, G′ 339다. 모두 C-m 켬 줄이다." | 이 문서 5.1·7.1·12 P9-2 |
| [정의 E9-P2-4] | "판 9 J-P3 판정 정의는 r79 줄의 `controller_settings.full_config`와 `full_config_sha256`을 같음 조건으로 쓰지 않는다. C9 이후 C-m 끔 r79 줄에도 `full_config`에 `imu_residual_median_check` 필드가 있다." | 이 문서 3.5·F9-20 |
| [정의 P8-2-1]·[정의 P8-2-2] | 판 8 4단계 판정서 6.1 표 그대로(원천 문서 두 개에서 메인이 직접 옮김) | 판 7 정오 1 108행, 판 8 규칙 363행 |
- [정의 E9-P2-4]에 대해 경로 2 도구가 그 칸을 쓰는지 확인하는 것은 경로 2 작성자 몫이다. 경로 1 판정이 읽지 않는다는 것은 코드로 확인했다(F9-20).

### 9.3 대조(정의 변경과 경로 2)
| 판 9 변경 | J-P3 정의에 닿나 | 처리 |
|---|---|---|
| C-m(제어기) | 정의는 아니고 처리 줄 내용이 바뀐다 | [정의] 없음. 판정 집합은 켬 줄([정의 E9-P2-3]) |
| 태그 `_CM` | ③ 판별 입력이 바뀐다 | [정의 E9-P2-2] 더함 |
| 슬롯 키 | G′ 단위 식별 | [정의 E9-P2-1] 더함 |
| r79 `full_config` 새 필드(C9 이후) | r79 줄 비교 조건에 닿을 수 있다 | [정의 E9-P2-4] 더함 |
| 사례 재생을 경로 2가 자기 러너로 다시 돌림(Q9-4) | 입력 출처 | 9.1 문장. [정의] 문장은 [정의 P8-2-1·2]와 [정의 E9-P2-3] |
| J7 닫힌 목록, A/A 짝 규칙, k 봉인, census V0 기준, x4 `run_commit` 제외, l1ref 줄 수·키 집합, 12a·12b 보고 표지 | J-P3와 무관 | 더하지 않음 |
- "경로 2 넘김은 바뀌지 않는다"는 쓰지 않는다. 위 네 문장이 더해진다.

## 10. 상태 순서·판정 불가·판정과 기록
- 상태 순서: 판정 실패 > `setting_defect` > `not_judgeable` > 통과. 판정 행 0 = 판정 불가(통과 아님).
- 도구 상태 이름: 판정 도구 `status` ∈ {`pass`, `failed`, `setting_defect`, `not_judgeable`}, 5단계 선택 `frozen`/`stop`, 대조 도구 `compare_identity` ∈ {`identical`, `as_expected`, `differs`, `not_judgeable`}(결합 순서 `differs` ≻ `not_judgeable` ≻ `as_expected` ≻ `identical`), `compare_selection` 종료 0 identical / 1 differs / 2 판정 불가 / 3 오류(`impl_report_4` 4절). 층 단위 "해당 없음"은 단계 상태 순서에 들지 않는 기록이다.

| 항목 | 구분 |
|---|---|
| 4단계 P9-1·P9-2·P9-4·P9-10·P9-11·l1ref(정체성과 줄 수·키 집합), 5단계 동일성(P9-S5), census C-J (i)~(iii)·C-S 판정 4설정·C-D J-P3a·FAULT·C-G, G′, 12a, 12b, J-P3, 정체성(태그·`d1_settings`·배치·r79 사이드카), 층 입력, census V0 재실행 개수·키 | 판정 |
| P9-D1-1~3, 끔 쌍둥이 대조(c3·c4·c5), P9-D1-5, C9″ 재현 x1~x4 | 봉인 전 확인값(봉인 전에 결과가 정해짐, 재현만 확인) |
| P9-D1-4, P9-D1-6, C-S 기록 6설정, C-D VBNslow, 교착 서명, 병합·별칭 구성원, A/A 세부(`aa_breakdown`·ITEM_GROUPS 겹침·배타 칸), J7 닫힌 목록 플립 칸, `same_hash`, 층 엇갈림 시도, 3.5 기록 키(r79 `full_config` 포함), L-2 면제 기록, 선택 사용 키 칸, 12b 4사례 기록, R3c ③ trace 분기·비, r79 `.done`의 run 환경 변수 표 | 기록 |
- ITEM_GROUPS(기록): FAULT = J7 새 `FAULT_*` 또는 후보 `final`이 `fault`로 시작하는 J4, 끝 상태(비 FAULT) = 나머지 J4, J7 목록 밖 WARN, 연속 = J2·J3·J5·J6·J10(+ J8 계수형), 목록 경고, 기타 = J1·J9·J11. 배타 귀속은 FAULT ≻ 목록 밖 WARN ≻ 끝 상태 ≻ 연속 ≻ 목록 경고만 ≻ 기타다(`stats_impl_check` 2, T9′ 3절).
- 기록 실패(닫힌 목록): (1) 3.3·3.5 기록 키와 판 8 3.3·3.5·3.7·3.8 기록 키 결측, (2) 별칭·병합 구성원 기록 결측, (3) 교착 서명 계산 실패, (4) R3c ③ trace 칸 결측, (5) r79 `.done`의 run 환경 변수 표 결측. 판정 상태를 바꾸지 않고 판정서에 적는다. 목록 밖 문제는 입력 결함(`setting_defect`)이다.
- 계산되지 않은 판정 항목(조기 반환, 판정 행 0, 키·필드 결측)은 판정 불가다(0으로 읽지 않음).
- 끔 쌍둥이 줄(`ed9_*_off`)은 어떤 셈(A/A, C-S, C-J, G′)에도 쓰지 않는다. ed9 규칙 집합은 `d1_settings`가 없는 줄과 다른 배치의 사이드카를 거부한다(`impl_report_2` 3절 시험).
- **종합 표기**(Q9-3, 사용자 결정): 결과 판정이 모두 통과하면 "판 9 결과 판정 통과. 판 8 4단계 P8-5 판정 불가 제한 승계, census C-D·C-G V0 기준은 분석 근거"로 적는다. 조건 없는 "판 9 합격"은 쓰지 않는다.

## 11. 실행·판정 커밋
### 11.1 C9″(실행 커밋, 봉인 전 고정)
- `a756d5cc0d3656bc3fde6eabe9a33903310dcecb`, worktree `.claude/worktrees/ed9-c9c`(잠김). 모든 판 9 봉인 뒤 실행(4·5·6·8·9·10단계)은 이 커밋에서 한다.
- 실행 조건: dynamics-dev `python.exe -I -B` 직접 호출, run_v5 단계는 0xFFFF·worker 8(판 8 5단계·R3과 같음), r79 단계는 runs 파일의 마스크·worker(판 8과 같은 P 사분면 배치, `impl_report_5` 2절; 판 9 r79 단계는 이 템플릿 값으로 고정한다). 단계 끝마다 run_v5 출력에는 `key_presence --absent-key error --key controller_tag --key commands_sha256 --key d1_settings` 종료 0.
- **r79 단계 러너의 한계 처리**(Q9-11; control 판단과 verif 판단, 감사 `audit_c9c` Q9-11 표 그대로)

| 항목 | control 판단 | verif 판단(채택) | 구현 요구 |
|---|---|---|---|
| `jp3_run_identity` 사이드카 | 필수 아님 | **받아들인다.** ed9 판정이 읽는 정체성은 `.d1_switch.json`·줄 태그·`d1_settings`·`.done` commit/clean·meta `git_head`이다. 판 8과 다른 점으로 공개한다 | `.done` records에 run 환경 변수 표(`R79_V5_SETTING`·`R79_ROD_MODEL`·`R72_PATH`·`LAS_T3_DG3_*`·`R79_ROD_FAULT_PLAN`·`R79_D1_BATCH`)를 기록(기록 항목) |
| 단계 선후 강제 | 러너 강제는 선택, 메인이 `step_check`로 대신 | **조건부로 받아들인다.** ① M-2: `step_check`가 판 9 `.done` 꼴을 받는다. ② M-3: `12b_vbkn`은 decision sha·status를 러너가 받아 `.done`에 남긴다(판정 도구가 순서를 보지 않으므로 필수). ③ 메인의 선행 확인은 단계마다 파일(대상 `.done` sha와 `step_check` 종료 코드)로 남긴다 | ① `step_check.py --form step_ed9`(tools/verif): `step_ed9.ps1`·`common_r79_ed9.ps1` `.done` 꼴에서 `step_record_missing`·`src_tree_*`·`previous_attempts_*`를 허용하고 `time_order`는 `identity_start`가 `started`보다 앞서는 꼴을 기준으로 본다. **그 밖의 분류(commit 불일치, exit ≠ 0, clean 아님, 폴더 밖 출력 등)는 그대로 오류다.** ② `step_r79_ed9.ps1 -Step 12b_vbkn`에 `-DecisionFile`·`-DecisionSha256` 필수: 파일 없음·sha 다름·status ≠ `decided`면 종료 3으로 거부, `.done` codes에 decision sha와 파일 시각 |
| 마스크 코어 검사 | 필수 아님 | **받아들인다**(비트 무관 판단은 수긍). 근거 인용은 r79 경로로 바꾼다. 예약 등록은 compute-scheduler 러너로 감싸는 운영 사항이다 | 근거(r79 경로): r79 경로는 `multiprocessing.Pool(workers)` + `imap_unordered(chunksize=1)`로 worker를 다시 쓴다(`r79_L3L4_final.py` 264~266, 감사 R-3). 그래서 run_v5 경로의 "job마다 새 spawn" 근거는 r79에 쓰지 않는다. 배치·worker와 비트가 무관하다는 것은 [추정]이고, 이 판은 r79 마스크·worker를 판 8과 같은 runs 템플릿 값으로 고정해 이 추정에 기대지 않는다. 마스크·worker는 `.done`에 기록한다 |
| 진행 파일 | 판정과 무관 | **받아들인다**(`progress_peek.py`) | – |
| 오류 줄·사이드카(감사 M-4) | (표에 없음) | **더해야 한다** | `Complete-R79Step`이 run마다 `meta.n_errors == 0`과 사이드카 `{batch: <단계 배치>, d1_median: true}`를 읽고, 아니면 종료 4로 끝낸다(`.done`을 쓰지 않음). `.done`의 `d1_median`은 하드코딩이 아니라 읽은 값이다 |
| 키 파일 고정(감사 M-6) | (표에 없음) | **더해야 한다** | runs 파일에 `keys_sha256`·`expected_keys`를 두고 러너가 시작 전에 키 파일 sha와 줄 수를 대조한다. 다르면 종료 3. 값은 14절 |
- 예외 종료(감사 R-4): `step_r79_ed9.ps1`이 `Start-Process` 예외로 끝나면 이미 띄운 run을 기다린 뒤 종료 3으로 끝낸다(python 몫, 기록).
- r79 T4h는 git 제외라 SUMS·로컬 전용 목록·백업으로 고정한다(8절).
- r79 1키 건식(`step_r79_ed9.ps1 -Step l1ref` → T9″ `l1ref --rule-set ed9 --design-reading`)은 끝났다(구현 6차, `pass`). 감사 M-3·M-4·M-6을 반영한 러너로 4단계 전에 한 번 더 건식한다(Y9-7).
- **단계별 `step_check` 기록**(4절 선후 확인, 재감사 3 R3-2·M3-2; 봉인 전 2와 봉인 뒤 모든 단계)
  - 명령 꼴: `step_check.py "<단계 루트>\*.done" --form step_ed9 --expect-commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb --out <출력> --format json --no-clobber`(구현 9차 6절 1행). 종료 코드가 0이 아니면 다음 단계를 띄우지 않고 멈춘다(명령표는 `throw`).
  - 출력(`--out` 보고와 대상 `.done` sha·종료 코드 기록 파일)은 **단계마다 새 경로**에 쓰고, 그 경로에 파일이 있으면 쓰기 전에 거부한다. 거부는 두 겹이다: 명령표의 `Test-Path` 거부, 그리고 `--no-clobber`(기존 `--out`이면 아무것도 쓰지 않고 종료 2; 구현 9차 7절, 옵션이 없는 옛 판은 종료 2 unrecognized).
  - 도구 sha(`tools/verif/step_check.py`)는 **사용 시점에** 재서 같은 단계의 기록 파일에 남긴다(구현 9차 6절 1행은 `cmp/step_check_tool.sha256`). 도구 sha 파일도 있으면 거부한다(덮어쓰지 않음). 9차 수정 뒤 판은 `4ae6b3f7…`이다(`phase9_checks/verif_after_sha256.txt`). 이 값은 고정값이 아니라 참고값이고, 판정 근거는 사용 시점 기록이다.
  - **`.done`을 쓰지 않는 R3c 루트(`r3c_diag_a756d5cc`)는 `step_check` 대상에서 뺀다**(`r3c_run.py`에 `.done`을 쓰는 코드 없음, 글롭 0개면 `step_check` 종료 2; 재감사 3 M3-2). R3c 정체성은 `--expect-head`와 출력 jsonl이 담는다.

### 11.2 판정 커밋
- **T9″ `b59f5b90002568907e0c563fa96eb8918a83c821`(판정 도구 변경 포함, Q9-1 (a) 예외로 따로 감사) → T9‴ = `ED9_SPEC_SHA256`·`ED9_RULE_DOCUMENT` 상수만.** (초안 1 문면의 "+ 문서 이름이 다르면 `jp3_12b_judge_ed8` `RULE_ED9`"는 감사 M-5 반영으로 `RULE_ED9`가 `ED9_RULE_DOCUMENT`에서 파생되므로 더 바꿀 상수가 아니다.)
- T9″의 이력
  - 첫 T9″ `1f43a1f2`: `340c3622`이 대체. 태그 `ed9-t9-superseded-1f43a1f2`로 보존, worktree `ed9-t9c` 제거(사용자 결정 2026-11-29). 판정에 쓰지 않는다.
  - T9″ `340c362278411bb1aaa3dd1bb6f5c2267bfeb42a`(`ed9-t9d`): `cases`·`l1ref`·게이트 t8·12a·12b의 ed9 연결. **감사 M-5·M-6 반영판으로 다시 바뀐다**(사용자 결정 2026-11-29). 판정에 쓰지 않는다. 태그 `ed9-t9-superseded-340c3622`.
  - T9″ `fda4a990`(`ed9-t9e`, 구현 7차): 감사 M-5·M-6 반영. 재감사 2 B2-1(시험이 spec 자리표시 상태를 단언)로 대체됐다. 태그 `ed9-t9-superseded-fda4a990`. 판정에 쓰지 않는다.
  - T9″ `f99d65a6`(`ed9-t9f`, 구현 8차): `fda4a990` 대비 시험 3파일만(판정 코드 diff 0, 재감사 3 R3-1). 재감사 3 M3-1 (가)(사용자 결정)로 `b59f5b90`이 대체했다. 태그 `ed9-t9-superseded-f99d65a6`. 판정에 쓰지 않는다.
  - **T9″ 현행 `b59f5b90002568907e0c563fa96eb8918a83c821`**(`ed9-t9g`, 구현 9차, C9″ 직계 자식, 한 커밋): `f99d65a6` 대비 `05_tests/unit/test_ed9_12ab_judges.py` 한 파일만(+372/−1, 판정 코드 diff 0; `a756d5cc` 대비 판정 도구 4 + 시험 3, 8차와 같은 목록). 12a `t12`·`dg3-judge`, 12b 완결 `decide`→판정 봉인 판독 합성 시험(M3-1 (가))을 더했다(`impl_report_9.md` 0·1절). 이 문서의 T9″ 판정 코드 행 번호는 이 커밋 기준이다. **봉인본의 T9″는 이 커밋이다**(14절). 봉인 전 2의 R4는 이 커밋에서 돌았다(7.5.2).
  - **T9″ `b59f5b90002568907e0c563fa96eb8918a83c821`**(worktree `ed9-t9g`, 잠금은 메인): C9″의 직계 자식. `340c3622` 대비 바꾸는 것은 (1) 12a·12b ed9 보고 표지 `rule_set`·`run_commit`·`spec_sha256`·`design_reading`(켰을 때만), (2) `RULE_ED9`를 `ED9_RULE_DOCUMENT`에서 파생, (3) `l1ref --rule-set ed9`에 "줄 수·키 집합 = 키 파일" 판정(12절), (4) 그 시험, (5) 시험 fixture의 spec 명시와 봉인 판독 합성 시험(재감사 2 B2-1 (가), 구현 8차), (6) 12a `t12` 1묶음·12b 완결 `decide`→판정 봉인 판독 합성 시험(재감사 3 M3-1 (가), 구현 9차)이다(14절에서 채움). stage5·census·heldout 판정 코드는 T9′·`340c3622`와 같아야 한다(구현 보고에서 diff로 확인).
- T9″ 대비 T9′의 판정 도구 변경 전체는 봉인 전에 verif가 따로 감사한다.
- T9‴: T9″의 자식. 바꾸는 것은 `ED9_SPEC_SHA256`(`jp3_ed8_judge.py` 281행, T9″ `b59f5b90` 기준; 봉인 때 T9″에서 행 번호가 바뀌면 그 행)이고, 봉인 파일 이름이 `jp3_remedy_spec_v9_rules.md`가 아니면 `ED9_RULE_DOCUMENT`(285행, 같은 기준)도 바꾼다. 상수를 쓰는 곳은 `RULE_SETS["ed9"]`를 만드는 줄(295행) 하나이고, 12a·12b 래퍼는 `rule_set.spec_sha256`을 읽는다(구현 8차 2절). 그래서 상수만 바꾸면 모든 ed9 판정 경로의 spec이 바뀐다. 그 밖은 바꾸지 않는다.
- 범위 확인(P9-11): `git diff b59f5b90002568907e0c563fa96eb8918a83c821 <T9‴>`와 `baseline_check.py blobs --rev b59f5b90002568907e0c563fa96eb8918a83c821 --rev <T9‴>`로 바뀐 것이 위 상수뿐인지 본다. 실행 경로 모듈은 C9″와 바이트가 같다(M-6 (a)·(b) 시험).
- **R4 재현 조건(P9-11)**: T9‴에서 C9″ R3b 입력(`r3_runs_c9c_r2/r3b_on_a756d5cc/` 다섯 파일 중 R4와 같은 넷·`.done`)으로 `stage5 --rule-set ed9`를 `--design-reading` 없이 돌린다. `compare_selection.py --reference <C9″ R4 출력> --new <T9‴ 출력> --expect-status frozen` → identical. 두 보고의 실행 커밋이 같은 C9″라서 `--expect-run-commit-change`는 주지 않는다(제외 키는 `spec_sha256`·`design_reading`·`rule`·`judge_code`·`command`·`inputs`). 다르면 3단계 관문 실패다.

### 11.3 S9-C에 넣을 것
`<S9C_JUDGE_COMMIT>`(T9‴), `<S9C_STAGE4_REPORT_SHA256>`, `<S9C_STAGE5_IDENTITY_SHA256>`, `<S9C_HO_K_SELECTION_SHA256>`(5단계 T9‴ 출력), `<S9C_V0_RUN_SUMS_SHA256>`(5단계 실행 출력 목록), `<S9C_CENSUS_REPORT_SHA256>`, `<S9C_CENSUS_OUTPUT_SUMS_SHA256>`, `<S9C_CENSUS_P2_SHA256>`, `<S9C_CASES_P2_SHA256>`.
- k·예측 문장은 S9-R에 숫자로 봉인돼 있어 S9-C 자리가 없다.

## 12. 사전 예측과 멈춤 조건
| # | 예측 | 구분 | 멈춤 |
|---|---|---|---|
| P9-0 | C-m 끔 C9″ = C8 비트 동일. 봉인 전 확인값: c1(5단계 V0 1356줄) identical, c4(census V0 100줄 ↔ 저장 main.jsonl) identical, c6a·b·c(진단 7·34·20줄) identical — C9′와 C9″ 둘 다(7.5.1 1), x1(C9′ 끔 ↔ C9″ 끔) identical, 시험 M-6 (b)(실행 경로 변경 7파일). 4단계에서는 재인용만 한다 | 봉인 전 확인값 | 4단계 재인용 때 sha 불일치 |
| P9-1 | `ed9_t8`(44 run): 대체 없는 VBN 줄 = VBN0 해시. 판정 `jp3_ed8_gate_judge.py t8 --rule-set ed9`. 예상 판정 쌍 22, differing 0(③ 판 8 4단계 C8 관측; C-m이 궤적을 바꾸면 대체 없는 쌍이 줄 수 있음). 판정 쌍 0 = 판정 불가 | 판정(관문) | 다르면 멈춤 |
| P9-2 | `ed9_cases`: 사례 재생 E·F × {VBN, LSN1~4} 10줄 J-P3 판정 키 0, 두 경로(경로 2는 자기 러너로 스스로 다시 돌림, 9.1). 판정 `jp3_ed8_judge.py cases --rule-set ed9`. 예상 판정 행 10, 조건 판정 줄 10(③ 판 8 4단계 C8). 판정 행 0 = 판정 불가 | 판정(관문) | > 0 |
| P9-4 | 단위 시험 전부. 기준선은 판 8 P8-4 규칙 기준선 목록(`7fce20f4…`)과 같은 방식(worktree_tests, main 자료), 대상 T9‴. `test_ed9_*`·`test_two_pressure_d1_median`은 핵심 패턴(skip 0). 예상(T9″ `b59f5b90`, 구현 9차 0·4·5절): ed9 시험 3파일 109 통과(T9‴ 흉내 플러그인으로도 109, 실패 0), 7·8차와 같은 파일 집합 전체 2208 중 2175 통과·33 skip(pychrono 31, `X10_BASE_ROOT` 2)·실패 0, `junit_skips --critical` 종료 0 | 판정(관문) | 새 실패·핵심 미통과·새 건너뜀 |
| P9-10 | 키 파일 sha가 C9″ 상수와 같다(3.4). r79 키 파일은 runs 파일 `keys_sha256`과 같다(14절) | 판정(관문) | 다르면 멈춤 |
| P9-11 | T9‴ 범위(11.2 상수만)와 R4 재현 | 판정(관문) | 범위 밖 변경, 재현 불일치 |
| P9-12 | census 관문(5절) | 판정(관문) | 실패면 S9-C 안 함 |
| P9-13 | G′ 예측 문장(7.5: N 0.50, E 0.48) | 기록 | – |
| P9-S5 | 5단계 해시 재생 동일성(12.1) | 판정(관문) | 12.1 |
| P9-X | C9″ 재현 x1~x4와 c1~c9 상태 같음(7.5.1) | 봉인 전 확인값(봉인 조건) | 봉인 전 멈춤(Q9-10 (가)) |
| l1ref | **판정 항목 둘**(감사 M-6, 새 T9″ `l1ref --rule-set ed9`): (1) 정체성(태그·`d1_settings`·사이드카 `{ed9_l1ref, true}`·`.done` commit C9″), (2) **run마다 줄 수와 키 집합 = 그 run의 키 파일**: L1_VBN0·L1_VBN = `l1_keys_12b.txt`(167), L1a_VBN0·L1a_VBN = `l1_keys_d3c6c57e.json`(102). 키 파일 sha는 14절 값이어야 한다. 줄이 빠지거나 남거나 키 집합이 다르면(중복·`meta.keys_file.sha256` 다름 포함) 판정 실패가 아니라 입력 결함(`setting_defect`)이고, 키 파일 인자 `--l1-keys-12b`·`--l1-keys-12a`가 없으면 판정 불가, 오류 줄은 판정 불가다(구현 7차 3절과 코드가 같음, T9″ `b59f5b90` `l1_key_check` 1981~2022행; Q9-14 닫힘). 예상 167/167/102/102(③ 판 8 C8, ① 구현 4차 r79 건식 키 167·102) | 판정(관문) | 다르면 멈춤 |
| P9-D1-1 | 스위치 끔 V0 = 저장 C8 줄 비트 동일(`commands_sha256`, `final_phase`, WARN/FAULT 집합, 태그 끔). c1 1356/0, c4 100/0, c6a 7/0, c6b 34/0, c6c 20/0(C9′, C9″ 재현에서 같아야 함) | 봉인 전 확인값 | – |
| P9-D1-2 | 스위치 켬: 끔 줄에 D1_step 사유가 없는 줄은 비트 동일, 바뀐 줄은 허용 집합(S) 안. c2 1356줄 differing 8 = 허용 8(S 밖 0), c5 100/0(S 0), c3 7/0(끔 쌍둥이 스캔 7줄·오류 0·D1_step 0 → 허용 집합 빈 집합), c7 59줄 differing 9 = 허용 9 | 봉인 전 확인값 | – |
| P9-D1-3 | 허용 줄은 모두 바뀐다(`allowed_unchanged` 0): c2 0, c7 0. R3c 9 job은 같은 결정 주기에 `imu_residual_median` 사유로 바뀐다 | 봉인 전 확인값 | – |
| P9-D1-4 | 바뀐 8줄(5단계 V0)의 결정 뒤 궤적: 기록. R4에서 339슬롯 모두 기준 통과(저장 기준 실패 3슬롯이 켬에서 통과, 모두 E) | 기록 | 새 FAULT·비 ready는 보고, 멈추지 않음 |
| P9-D1-5 | 지속 도약 ±100·±150 bar 기록 재생(R2 에피소드 192, 개루프)에서 **행 = 도약 × 주기 종류(과도·조용), 구간 합침**마다 C-m ≥ D1′, 조용한 주기 C-m 100 %. 같으면 통과, 후보 0이면 해당 없음. 측정 8행 모두 통과(`stats_register` 5.1). bases_liftoff late·tail은 증거 행, k0~k2는 항등 칸(증거 아님), bases_phase는 판 9 실행 조건 밖 공개 행(빼지 않음) | 봉인 전 확인값(등록부 ②) | 판정 단계에서는 CSV sha 재현만 본다(`ml_inject_cm_bands_ev.csv` `4d73ab49…`, `ml_inject_cm_runs_ev.csv` `6dcb58ce…`, provenance `70f4832d…`) |
| P9-D1-6 | C0 대비 손실(= C0 − C-m, ≥ 0)을 **구간별**(k0·k1·k2·late·tail)로 기록. 등록값 기준 시각 = 크롤러 이탈(에피소드 판정 주기는 모두 tail: −150 0.10, −100 0.56, +100 0.69, +150 0 %p). 기록 칸 사건 기준 구간: +100 bar k2 7.55 %p(4/53)가 표지 3 %p를 넘는다(부록 D) | 기록(표지 3 %p) | 넘어도 멈추지 않음, 공개 |
- 판 8 P8 관문의 승계(Q9-2, 사용자 결정): P8-0·P8-4·P8-5·P8-6·P8-8·P8-10·P8-11·P8-15·P8-16의 판 8 4단계 결과(C8, C-m 끔)는 C-m 끔 C9″에 그대로 이어받는다(P9-0). PSW·H3′·L-2 코드는 C9′·C9″에서 바뀌지 않았다. **P8-5 판정 불가 제한**(판 8 4단계 판정서 2.2)은 판 9에도 그대로 남는다. 판 8 P8-2는 P9-2(C-m 켬, 두 경로)로 대체한다.

### 12.1 5단계 해시 재생 동일성(P9-S5) 구현 명세
| 칸 | 내용 |
|---|---|
| 범위 | C9″ `ed9-c9c`에서 `ed9_heldout_v0`(678), `ed9_heldout_aa2`(339), `ed9_heldout_aa3`(339), `ed9_heldout_same_shape`(7), `ed9_census_v0`(100) = **1463 run**. 앞 넷은 `--jobs-file heldout_g_ed8.json`, 마지막은 없음. 끔 쌍둥이는 돌지 않는다 |
| 실행 조건 | 11.1과 같음(C9″ R3b와 같은 커밋·인터프리터 호출·0xFFFF·worker 8, 러너 `step_ed9.ps1`). 출력 `j9_runs/a756d5cc/s5_<배치>_a1/` |
| 기준선 | C9″ R3b 출력 `ed9_design/r3_runs_c9c_r2/r3b_on_a756d5cc/` 다섯 jsonl과 `.done`(재시도 판, 7.5.2; r2 폴더 SUMS `ceb936de47d42acece12b66dfc06e2859a3aeaa4af0c7f029375f6f98d2d4c7a`, 185항목), C9″ R4 `r3_runs_c9c_r2/r4_b59f5b90/ho_k_selection.json`(sha256 `0b427a9a03657331b4727faea78d8735573f2000b23dcf8732ef4747b38aff26`; 7.5.1 x4로 C9′ R4 `65617f1c…`와 같음이 확인된 것, 7.5.2 끝) |
| 판정 명령 순서 | (1) 도구 sha 기록 뒤 다섯 `.done` `step_check --form step_ed9 --no-clobber`(commit C9″, exit 0, clean)와 `key_presence --absent-key error`(위 키) → (2) `compare_identity.py --stored <기준선 5파일> --new <5단계 5파일> --expect-switch same --with-d1-reasons`: 기대 `identical`, 비교 1463, 누락·여분 0(태그·`d1_settings`도 같아야 함) → (3) T9‴ `stage5 --rule-set ed9`(`--design-reading` 없음)를 5단계 앞 넷 줄로 → (4) `compare_selection.py --reference <기준선 R4> --new <(3) 출력> --expect-status frozen`(실행 커밋이 같아 `--expect-run-commit-change` 없음): 기대 identical |
| 도구 | `ed9_design/d1_prerun/scripts/compare_identity.py`(sha `ad1324b566008fdce6c66177c756052a9fceba2bf0177303bb7ec1ca7a397edd`), `compare_selection.py`(sha `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`, 감사 B-1 인자 추가판). T9‴ 밖 산출물이다. 봉인 뒤 sha가 바뀌면 이 단계는 판정 불가다. `tools/verif/step_check.py`(공유 도구)는 sha를 고정하지 않고 **사용 시점 sha를 기록한다**: (1)의 첫 줄이 도구 sha를 새 파일(`step_check_tool.sha256` 꼴, 있으면 거부)로 남기고, `--no-clobber`로 쓴다(11.1, 구현 9차 6절 1행·7절) |
| 기대 산출물 | (2) 보고 json, (3) `ho_k_selection.json`(S9-C sha), (4) 대조 보고 json, 단계 `.done` |
| 선행 조건 | S9-R 봉인 커밋, T9‴ 커밋과 3단계 감사 차단 0, P9-11 통과, 4단계 통과 |
| 멈춤·종료 코드 | (2) `differs`(종료 1) = 구현 결함 멈춤, `not_judgeable`(종료 2) = 판정 불가 멈춤. (3) `status` ≠ `frozen` 또는 (4) 종료 1 = 구현 결함 멈춤, (4) 종료 2·3 = 판정 불가 멈춤. 다시 센 값으로 k를 바꾸지 않는다 |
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
| O9-22 | 메인 R3 실행·감시 | 상태·사유·`.done` 정체성 필드와 `step_check` 표만 열었다(decision_log 835). 그 밖의 메인 행위(메인 기입): `transcript_scope`(메인 transcript, `--since 2026-11-28T17:00`, 도구 호출 321)로 메인 Bash 파이프 0건(`bash_pipes_main` 0), heredoc 0건(셈 명령 자기 인용 1건 제외), 블라인드 훅 차단 0 | 공개 |
| O9-23 | stats 등록부 | R4 `ho_k_selection.json` 1~1616행(slot_layers, aa_pairs 앞부분)·3870~4177행을 Read했다(슬롯별 V0 A/A 값). c7의 바뀐 job 정체를 보았다. `ed9_design` 최상위 목록, `d1_prerun` 최상위 이름 필터, `r3_runs\cmp` Glob, `ed9-t9b\04_scripts` `*.py` Grep(`stats_register/report.md` 오염 보고) | 공개 |
| O9-24 | hydraulics 설계 입력 | 진단 2 `sweep_summary.csv`(V0 진단 결과)로 대리 모형을 맞췄다(교정, 독립 검증 아님) | 공개 |
| O9-25 | stats A/A·J7 설계 | 판 8 5단계 결과가 나온 뒤 호출됐고 공개 문서의 A/A 수치를 입력으로 썼다 | 공개 |
| O9-26 | 초안 0 작성(control-expert, 2026-11-28) | 초안 0 13.1 그대로: 코드 폴더 `ed9-c9b\04_scripts` 자체를 Grep `path`로 1회(glob `*.py`, 파일 목록, 출력 3개), 보고 인용으로 `scan_d1_step.json` 건수를 봄, `r3_runs\cmp` 상태와 R4 요약 키를 스크립트로 읽음, ML 에피소드 3개 재생 | 공개 |
| O9-27 | 사용자 결정(값 본 뒤) | R4 값과 등록부를 본 뒤 $k_E$·$k_N$ 문면을 정했다(decision_log 835) | 공개 |
| O9-28 | python 구현 4차 | Glob(이름만): `r3_runs\` 아래, `ed9_design\**\ho_k_selection*.json`(재귀, `r3_runs`를 품은 `ed9_design`을 범위로 씀), `05_tests\unit` 패턴. `compare_selection.py`로 R4 출력과 그 입력 R3b jsonl을 자기 대조했다(콘솔에는 건수만). r79 1키 스모크 2회(ed9-impl 작업 트리, `l1_keys_12b.txt` 첫 키, VBN): 처리 팔 VBN 한 줄의 C-m 켬·끔 `commands_sha256`이 같다는 기록을 보았다(l1ref 정체성 관문의 한 줄, 출력은 지움). `compare_identity.py`·`scan_d1_step_rows.py`를 사본 없이 고친 뒤 거꾸로 되돌려 3차판을 복원했다(sha 일치, `impl_report_4.md` 4절·공개) | 공개 |
| O9-29 | python 구현 5차 | `ed9-impl`에서 `reset --soft a756d5cc` 뒤 한 커밋으로 다시 쌓아 첫 T9″ `1f43a1f2`를 브랜치에서 뺐다(커밋은 태그로 보존). 러너 거부 경로 3회(run 없음). 파이프·heredoc 없음(`impl_report_5.md` 공개) | 공개 |
| O9-30 | 메인·사용자 결정(2026-11-29) | 첫 T9″ 태그 보존·`ed9-t9c` 제거, 구현 브랜치 7개와 태그를 origin에 푸시(master 병합 없음). 판정 자료 노출 없음(메인 기입). `imua-ta` 강제 푸시는 권한 거부로 하지 않고 새 브랜치 `imua-ta-r2`로 푸시했다(판 9 밖, A형) | 공개 |
| O9-31 | 초안 1 작성(control-expert, 2026-11-29) | 초안 1 13.1 그대로: decision_log 835·836행(Bash `sed -n`·`grep -n -o`, 파이프 없음), 구현 4·5차 보고 Read, T9″ `ed9-t9d`·C9″ `ed9-c9c` 코드 파일 지정 Grep, `ed9-c9c\04_scripts` Glob(`**/r79_sensor_screen.py`, 이름 1개) | 공개 |
| O9-32 | python 구현 6차(r79 1키 건식) | 공개는 `impl_report_6.md`(`ade14f26…`)에 있다. 이 초안 작성자는 그 문서를 읽지 않았다(감사 `audit_c9c` M-6 인용만, l1ref `pass`) | 공개(메인 대조) |
| O9-33 | verif C9″ 실행 전 감사(`audit_c9c`) | **Bash 출력 리디렉션 1회**(`git show 340c3622:…jp3_ed8_judge.py > <scratch>`, 규칙 위반, 곧 지움, 읽지 않음). 러너 폴더 `numba_cache` 파일 이름, `d1_prerun\SHA256SUMS` 전문, `r3_runs\SHA256SUMS`의 `.npz` 이름 건수, `impl_report_6.md`, 초안 0·1 본문, decision_log 834~840행을 보았다. 판정 결과 값은 열지 않았다(감사 R-8·실행한 검증) | 공개 |
| O9-34 | 초안 2 작성(control-expert, 2026-11-29) | 13.1 | 공개 |
| O9-35 | C9″ R3 재현 첫 시도 중단과 재시도(메인·사용자, 2026-11-29) | 첫 시도(`ed9_design/r3_runs_c9c/`)는 `r3a_ho_v0` exit 0(03:10) 뒤 `r3a_ho_aa2`가 03:12부터 멈췄다. run_v5 풀이 03:12:02에 띄운 spawn 자식 PID 49156이 생성 직후 Suspended였고, **작업자 재개는 03:29에 사용자 승인으로** 했으나 고착이 풀리지 않았다. **사용자 결정으로 러너 트리를 종료**했다(`taskkill /T` 139848; 49156은 접근 거부로 남음). 예약을 해제했고 결과 값은 보지 않았다. 재시도는 새 Root `ed9_design/r3_runs_c9c_r2/`(러너 `runner_r3_c9c_r2.ps1`), 03:40 시작, 23단계 모두 exit 0(03:40~05:53), 결과 값은 아직 열지 않았다. 첫 Root는 대조·판정에 쓰지 않고 보존한다. 7.5.1 고정 문면은 바꾸지 않고 7.5.2로 읽는다(재감사 3 B3-1, 사용자 결정). 원문은 decision_log 836(7.5.2 인용) | 공개 |
| O9-36 | 초안 2 정정 1 작성(control-expert, 2026-11-29) | 13.1 "정정 1 작성의 공개" | 공개 |
| O9-37 | 초안 2 정정 2 작성(control-expert, 2026-11-29) | 13.1 "정정 2 작성의 공개". **Grep 1회의 `path`를 `j_p3_cause`(결과 루트 `j9_runs`를 품은 상위 폴더)로 썼다**(glob은 이 초안과 `report_2.md` 두 파일로 좁힘, 결과 0건, 파일 이름 출력 없음). 규칙 위반이다 | 공개 |
| O9-38 | 봉인 전 2 대조 실행(메인, 2026-11-29) | `run_r2_compare.ps1 -Through x3`, `-From R4 -Through x4`. 메인은 러너 끝줄, `status_check_x3.json`·`status_check_x4.json`의 `status`, `cmp/r4_exit_code.txt`(R4 종료 코드)만 열었다(decision_log 836). 대조 보고의 값·건수 칸은 `status_check.py`가 값 없이 대조했다 | 공개 |
| O9-39 | python-expert 전역 verif 도구 보완(2026-11-29) | 러너 폴더 Grep 출력에서 r2 러너 `key_presence` 인자의 결과 파일 경로 이름(`r3a_off_a756d5cc\ho_v0_a1\ed8_heldout_v0.jsonl` 등)을 보았다. 러너 문자열이고 결과 폴더·값은 열지 않았다(decision_log 836 "공개 후보") | 공개 |
| O9-40 | 봉인본 작성(control-expert, 2026-11-29) | 13.1 "봉인본 작성의 공개" | 공개 |
| O9-41 | python-expert 구현 12차(H6 키 파일 확인·`runs_dg3` 템플릿 채움·r79 러너 사본) | **Grep 1회의 `path`를 `j_p3_cause`(결과 루트 `j9_runs`를 품은 상위 폴더)로 썼다**(glob `ed8_design/**`, 결과 0건). 규칙 위반이다(`d1_prerun/impl_report_12.md` 공개) | 공개 |
| O9-42 | verif `audit_c9c`(`a584b023`, 11-28 16:43Z; 봉인 전 감사 `audit_preseal` M6-1 1(가)) | Bash 파이프 2회. 내용은 `git show 340c3622:…/jp3_ed8_judge.py \| sed -n '1640,…p'`, `… \| sed -n '1660,1720p'`다. 경로 1 코드이고 결과 자료가 아니다. O9-33은 리디렉션 1회만 적었다 | 공개 |
| O9-43 | verif 재감사 2~5(`ae2c1604`, SendMessage로 이어진 구간; M6-1 1(나)) | Glob `path` = `j_p3_cause` 2회. 11-29 00:21Z 패턴은 `jp3_remedy_spec_v9_rules_draft2*`, 00:46Z 패턴은 `history/jp3_remedy_spec_v9_rules_draft2_*`다. 결과는 초안·history 파일 이름뿐이었다. 이에 더해 11-28 17:43Z Glob `path` = 저장소 루트, 패턴 `06_analysis/02_control/j_p3_cause/prelaunch_j9/**/l1_keys*`가 있다. 재감사 2~5에는 O 행이 없었다. 이로써 판 9의 블라인드 상위 폴더(`j_p3_cause`) `path` 위반은 O9-12·O9-37·O9-41과 이 행의 둘을 합쳐 **다섯 번**이다(저장소 루트 Glob 1회는 따로) | 공개 |
| O9-44 | hydraulics 설계 입력(`a8c6b6ab`, O9-24 작성자, 11-28 05:30Z; M6-1 2) | Bash 파이프 `ls "…/j_p3_cause/" \| head -50`. 블라인드 상위 폴더 첫 단의 이름 목록이 보였다(`j9_runs` 이름 포함). O9-24에는 없다 | 공개 |
| O9-45 | integrity-checker 커밋 전 점검 넷(판 9 문서 커밋들; M6-1 3) | 모두 Bash 파이프다. `a0c2310d`(11-28 05:52Z): `git ls-files --others --ignored --exclude-standard -- …/ed8_design \| head -5`(판 8 판정 폴더의 무시 파일 이름 최대 5개가 보임), `… -- …/ed9_design \| wc -l`. `ad63bb06`: `git diff -U0 HEAD -- 00_docs/decision_log.md … \| head -150`. `a349149c`: decision_log grep 파이프, `git ls-files --others … \| head -3`, `git status --short -- …/ed9_design/d1_prerun …`(`d1_prerun` 파일 이름이 보임). `a9025db6`: `git diff -U0 00_docs/decision_log.md \| grep …`. O 목록에 integrity-checker 행이 없었다 | 공개 |

### 13.1 이 초안(초안 2) 작성의 공개(실제 행위)
- **Read**: 감사 `ed9_design/audit_c9c/report.md` 전체.
- **Bash**: decision_log에서 `audit_c9c`가 든 줄의 앞뒤 문맥을 `grep -n -o`로 1회 뽑았다(파이프 없음).
- **PowerShell**: 초안 1·감사·구현 4~6차 보고의 sha, 초안 2 경로 존재 확인(`Get-FileHash`, `Test-Path`).
- 초안 1 본문은 이번에 다시 Read하지 않았다(앞 작업에서 내가 쓴 것). 구현 6차 보고는 sha만 쟀고 열지 않았다.
- **열지 않은 것**: `j9_runs\` 아래 전부, `r3_runs`·`r3_runs_c9c` 출력 jsonl·`run_v5.log`, `judge_smoke_*`, `scan_d1_step.json`, P8-2 경로 2 자료, 경로 2 도구 코드, 러너 폴더.
- **쓰기**: 없음(이 초안은 메인이 저장한다). 스크립트 실행 없음. 프로세스 종료 없음. Bash 파이프·heredoc·리디렉션 없음.

**정정 1 작성의 공개**(control-expert, 2026-11-29, 실제 행위)
- **Read**: 이 초안(정정 전 전문), 재감사 3 `audit_c9c/report_3.md` 전문, 재감사 2 `report_2.md` 120~159행, 구현 7차 `impl_report_7.md` 60~179행, decision_log 836~843행(836행 전문), T9″ `f99d65a6` worktree `ed9-t9f`의 `jp3_ed8_judge.py` 794~829행·1981~2028행.
- **Grep**(파일 지정 또는 코드 glob만): decision_log(`B3-1|M3-1|r3_runs_c9c_r2`, 836행 1건), `report_2.md`(R2-6·R2-7 문맥), `impl_report_7.md`·`impl_report_8.md`(상태 이름·상수 행), 이 초안(첫 Root·행 번호 인용), `ed9-t9f\04_scripts\04_hydraulic\coupled\jp3_ed8_judge.py`(상수 행·`--l1-keys`·`check_census_v0_rerun`), 같은 폴더 `jp3_ed8_*.py`(`k_N`·jeffreys).
- **Glob**: `ed9-t9f\04_scripts` 아래 `**/jp3_ed8_judge.py`(이름 1개).
- **Bash**: `sha256sum`·`wc -l`(이 초안), decision_log 줄 수와 834~845행 줄 길이(`awk`, 값 없음), `git -C ed9-t9f rev-parse HEAD`. 파이프·heredoc·리디렉션 없음.
- **PowerShell**: `history\` 폴더 만들기와 정정 전 사본 복사(`Get-FileHash`), 근거 문서 5개 sha(`Get-FileHash`), python-dev `-I -B`로 scratchpad `control-ed9d2\sec_sha.py`(7.5.1 절 sha) 실행.
- **Edit**: 이 파일만. 7.5.1 절 바이트는 바꾸지 않았다(절 sha 재계산으로 확인).
- **열지 않은 것**: `ed9_design\r3_runs_c9c\`·`r3_runs_c9c_r2\` 아래 전부(`Test-Path`도 하지 않음), `j9_runs\` 결과, `judge_smoke_*`, `scan_d1_step.json` 값, 경로 2 자료·도구, 러너 폴더 파일 본문, `impl_report_8.md` 본문(Grep 일치 줄과 앞뒤 2줄만 봄).
- 프로세스 종료 없음.

**정정 2 작성의 공개**(control-expert, 2026-11-29, 실제 행위)
- **Read**: 구현 9차 `impl_report_9.md` 전문, 재감사 2 `report_2.md` 108~120행, T9″ `b59f5b90` worktree `ed9-t9g`의 `jp3_ed8_judge.py` 2227~2266행, `d1_prerun/scripts/compare_selection.py` 155~179행, 이 초안의 부분.
- **Grep**: `report_2.md`(R2-2·R2-3), `ed9-t9g\04_scripts\04_hydraulic\coupled\jp3_ed8_judge.py`(종료 코드·상수 행·`--l1-keys`), 같은 폴더 `jp3_ed7_judge.py`(EXIT 표)와 `*.py`(EXIT 상수 정의 줄, 앞 20줄), `compare_identity.py`·`compare_selection.py`(EXIT 표), 이 초안(행 찾기). **위반 1회**: `path` = `j_p3_cause`, glob = 이 초안과 `ed9_design/audit_c9c/report_2.md`, 결과 0건(O9-37).
- **PowerShell**: 정정 전 사본 복사와 sha, `impl_report_9.md`·`compare_identity.py`·`compare_selection.py`·`tools/verif/step_check.py` sha(`Get-FileHash`), `git -C ed9-t9g rev-parse HEAD`, python-dev `-I -B`로 scratchpad `control-ed9d2\sec_sha.py`.
- **Edit**: 이 파일만. 7.5.1 절 바이트는 바꾸지 않았다(절 sha 재계산).
- **열지 않은 것**: 두 R3 Root 아래 전부(`Test-Path`도 하지 않음), `j9_runs\` 결과, `judge_smoke_*`, `scan_d1_step.json` 값, 경로 2 자료·도구, `phase9_checks\` 파일, 러너 파일 본문.
- 프로세스 종료 없음. Bash 사용 없음.

**봉인본 작성의 공개**(control-expert, 2026-11-29, 실제 행위)
- **Read**: decision_log 836행 가운데 "구현 9차(" 뒤 부분(scratchpad `control-ed9d2\dl_tail.py`로 출력), 이 봉인본의 부분.
- **Grep**: decision_log(`status_check_x4|재감사 5|R5-2`, 일치 문자열만), 초안 2와 봉인본(자리표시·채운 값·"기입" 문구 찾기).
- **PowerShell**: `Get-FileHash` — `runner_r3_c9c_r2.ps1`·`run_r2_compare.ps1`(러너 폴더, 본문은 열지 않음), `scripts/status_check.py`·`expected_status_r2.json`·`compare_selection.py`(본문 열지 않음), 구현 9~11차·재감사 4·5 보고(본문 열지 않음, sha만). `d1_prerun\runners_r2` 파일 이름 목록 1회(`Get-ChildItem -Name`: 러너 사본 셋과 대조 콘솔 기록 이름 둘, 내용은 열지 않음). python-dev `-I -B`로 scratchpad `control-ed9d2\make_sealed.py`(초안 2 sha 대조 → 세 자리표시 치환 → 새 파일, 있으면 거부), `rule_anchor.py section verify`.
- **Edit**: 봉인본만. 초안 2는 고치지 않았다. 7.5.1은 두 자리표시 채움만(`rule_anchor` verdict `match`).
- **남은 자리 채움(같은 날)**: `Get-FileHash` — H6 키 파일(`06_analysis/03_hydraulic/coupled/v5/resume_k1/h6_dg3_v4on.json`), l1 키 파일 둘, `impl_report_12.md`, r79 러너·runs 템플릿 7개의 원본(러너 폴더)과 사본(`d1_prerun/runners_r79/`). Grep — 사본 폴더 `runners_r79`의 `*.template.json`에서 `keys_sha256|expected_keys` 줄(키 파일 sha·수·`12b_plan` 출력 경로 꼴이 화면에 나옴, 결과 값 아님). `impl_report_12.md` 본문은 열지 않았다(내용은 메인 지시문에서).
- **마지막 정정(같은 날)**: Read — 봉인 전 감사 `audit_preseal/report.md` 21~45행·93~104행(Grep `M6-1|R6-5` 일치 줄 뒤). Grep — `audit_preseal/stats_register_check.md`(`^### |Q-1|Q-2` 일치 줄), 봉인본(O 행·"세 번" 문구 찾기, 봉인본에는 그 문구가 없었다). `Get-FileHash` — 두 감사 보고. O9-42~O9-45는 감사 보고 M6-1 "빠진 것" 문장을 옮겼다.
- **열지 않은 것**: 두 R3 Root 아래 전부(r2 SUMS·R4 출력 sha는 메인 값), `j9_runs\` 결과, `judge_smoke_*`, `scan_d1_step.json` 값, 경로 2 자료·도구, 구현 10·11차·재감사 4·5 본문, 대조 러너·상태 대조 도구 본문.
- 프로세스 종료 없음. Bash 사용 없음.

### 13.2 공개 항목 목록
1. 머리말 공개 문단, O9-1~O9-45, O8·O7 이어받음.
2. C-m 선택과 근거(F9-3~F9-5), 둘째 비 정정(0.065 → 0.078), 고유 job 정정(61 → 59).
3. C-m은 판 9 V0에도, r79 경로(12a·12b·l1ref)에도 켜진다. 판 9 V0 = "v5 제어기 + C-m"이다. 판 9 결과를 C-m 없는 v5 제어기(논문 v5)에 그대로 옮기지 않는다.
4. census V0 기준의 비대칭(5.1): C-J·C-S 재생 켬 줄(실행 근거 c4·c5), C-D·C-G 저장 격자 끔(분석 근거만). 7.3 첫 별칭도 같은 분석 근거다.
5. J7 닫힌 목록(6.5)과 그 범위. 판 8 정의였다면 V0 A/A x_N 10으로 멈췄다(7.5 기록).
6. A/A 짝 규칙(7.4). 같은 해시 제외의 영향(측정 0).
7. k 숫자 봉인(7.5)과 예측 거짓 실패(E 11.2 %, 결합 13.2 %). 7.5 값은 C9′·T9′에서 쟀고 C9″·T9″ 재현(7.5.1)을 봉인 조건으로 둔다. 7.5.1은 재현 결과 전에 고정한다(감사 M-1).
8. 5단계가 동일성 시험이라는 점: CP 관문은 결정적 하네스에서 0/1이다.
9. P9-D1-5 행 정의(구간 합침)와 여유: +100 bar는 하네스(+1.31 %p, [−0.87, +3.52], P(<0) 12 %)·ML(+2.41 %p, [−0.74, 5.04], P(<0) 5.8 %) 모두 구간이 0을 포함한다. 확인값은 통과다.
10. bases_phase(soil 끔) 결손: 판 9 실행 조건 밖이다. C-m을 프리셋 기본 켬으로 채택하기 전에는 soil 관문이 필요하다(3.1).
11. **사건 기준 +100 bar k2 손실 4/53의 기전**(부록 D 요약 문구)
    > 기록 칸(사건 기준 구간)에서 +100 bar k2의 C0 대비 손실 4/53(7.55 %p)은 C-m의 중앙값 기준이 사건 직후 한 주기 동안 사건 전 수준에 머물기 때문에 생겼다. 네 건 모두 패드 침하 사건(settle)에서, 사건 뒤 첫 10 Hz 표본(+0.1 s)부터 D1″ 잔차가 −18.6~−20.4 kN 옮겨 가 두 주기 이상 머문다. 이 이동의 대부분은 같은 순간의 압력 순 힘과 로드 축력 참값의 차이 변화(−18.5~−20.9 kN)다. 실 마찰 몫으로 읽힌다[추정]. +0.2 s 주기의 세 기준 가운데 둘(+0.0 s, −0.1 s)이 이동 전이라 중앙값은 사건 전 수준이다. 그래서 C-m의 둘째 통계량 = C0 통계량 + $(r_{j-1}-\mathrm{med}_j)$에서 음의 이동이 +100 bar 주입을 깎는다. 같은 주기 같은 다리의 큰 실제 헤드 계단(+54~+78 bar)이 문턱 $0.5\lvert\Delta p_h\rvert A_p$를 키운다. 네 건 모두 C0와 D1′는 검출했다. 그 칸에서 C-m 49/53은 D1′ 48/53 이상이다. 하네스 k1 손실(62.2 %p)과 대수는 같고(직전 표본 잔차가 중앙값보다 주입과 반대쪽에 있음) 원인이 다르다. 하네스는 들림 순간 한 표본의 시각 몫 이상값, ML은 두 주기 이상 머무는 압력-로드 축력 차이 이동이다. 구간 이름이 한 칸 어긋나는 것은 첫 변위 표본이 하네스에서는 k0, ML에서는 k1에 들기 때문이다. 이동이 이어지면 다음 주기부터 중앙값이 새 수준을 따라가므로 영향은 이동마다 한 주기다. 그 주기에 겹친 진짜 지속 도약은 D1″ 계단 규칙으로는 다시 후보가 되지 않는다. 받침은 다음 주기의 D1 범위·고착·전류와 F1이다(명세 219.2 (d)). 사건 기준 k1 칸의 C-m 43 < D1′ 49는 C-m이 아니라 C0(D1″) 자신의 결손이다. 그 칸에서는 C-m = C0다.
12. hydraulics 판단: 실기 시각 몫은 하네스보다 클 가능성이 크다(조건부). C-m은 한 표본 이상값은 견디지만 여러 표본에 걸친 정렬 오차는 덮지 못한다. M-8a~j는 제조사 질문 목록에 더했다(웹 조사 보류).
13. 판 8 4단계 결과 승계와 P8-5 판정 불가 제한 승계(12절 끝, Q9-2). 판 8 P8-2는 P9-2로 대체.
14. 판 8 13절 공개 항목 1~20 가운데 판 9에서도 참인 것(3~7, 11, 12, 14~17)은 그대로 이어받는다.
15. R3 측정 배치(순차 0xFFFF·worker 8)는 판 8 5단계와 같다. P·E 코어 비트 동일성은 실증하지 않았다. r79 경로는 worker를 다시 쓰므로 배치·worker 무관은 [추정]이고, 판 8과 같은 템플릿 값으로 고정했다(11.1).
16. **판정 커밋의 "상수만" 예외**: T9″는 Q9-1 (a)와 감사 M-5·M-6으로 판정 도구를 바꿨고 따로 감사한다. 판정 커밋 후보는 `1f43a1f2` → `340c3622` → `fda4a990` → `f99d65a6` → `b59f5b90`(구현 9차, 재감사 3 M3-1 (가); 봉인본의 T9″)로 바뀌어 왔고, 앞 넷은 판정에 쓰지 않는다(11.2). 봉인 뒤 T9‴만 상수만이다.
17. **12a 입력 정정**: 초안 0은 12a 입력을 `ed9_t8` 줄로 추정했으나 r79 경로였다(F9-18).
18. **r79 `full_config` 새 필드**(F9-20, [정의 E9-P2-4]).
19. **실행 커밋 교체 C9′ → C9″**: 봉인값 원측정은 C9′에서 했고, C9″ 재현(x1~x4)으로 같음을 봉인 조건으로 둔다(7.5.1). x4는 `run_commit`이 C9′ → C9″로 바뀌는 것만 허용한다(감사 B-1, 결과 전에 정함).
20. r79 러너가 판 8 러너보다 줄인 범위와 그 처리(11.1, verif 판단 채택). 판 8과 달리 `jp3_run_identity` 사이드카가 없다.
21. 12b decide → vbkn 순서는 판정 도구가 보지 않고 `12b_vbkn` `.done`의 decision sha로만 증명된다(4절, 감사 M-3).
22. 12a·12b 판정 명령은 띄어쓰기 꼴로 쓴다(사이드카 토큰 점검 한계, 감사 R-2).
23. R3 재현과 1키 건식이 같은 numba 캐시를 썼다(감사 R-1). 첫 시도가 트리 종료로 끝날 때 그 캐시에 쓰던 중이었을 수 있다(재감사 3 R3-3, [추정], x1·x2가 가림).
24. **C9″ R3 재현 첫 시도 중단과 재시도**(O9-35, 7.5.2): 첫 시도는 spawn 자식 고착으로 중단했고(작업자 재개 03:29 사용자 승인, 러너 트리 종료 사용자 결정, 결과 값 미열람), 새 Root `r3_runs_c9c_r2/`로 다시 돌렸다. 봉인 전 2의 모든 대조·R4·5단계 기준선은 r2 Root만 쓰고, 첫 Root는 쓰지 않고 보존한다. 7.5.1 고정 문면은 자리표시 둘만 채우고, 재시도 판은 7.5.2의 대응으로 읽는다.
25. **봉인 전 2 명령표 판독**(7.5.2): 종료 0이 `identical`·`as_expected`를 가리지 못하므로 판정은 보고 `status`로 한다. 구현 9차 명령표의 c8 예외("③만 버림")는 7.5.1 조건 1과 맞지 않아 쓰지 않는다. R4 종료 1(stop)은 멈춤에서 빼되, 그 경우 x4가 반드시 differs라서 봉인하지 않는다.
26. **k_N 구간 값의 확인 범위**(봉인 전 감사 stats 확인 Q-1): k_N 구간 값(≤ 213 → 2)은 등록부 격자 n 150~339에서 확인했다. 8단계 판정 불가·합침 재적용과 n < 150의 k 계산은 판정 도구 코드 행으로 판정서에 공개한다.
27. **G′ 결합 거짓 실패의 범위**(같은 확인 Q-2): G′ 결합 13.2 %는 k 조건 둘(N ≤ k_N ∧ E ≤ 1)만의 예측 거짓 실패이고 "전 줄 FAULT 0·J-P3 침범 0" 조건의 몫은 들어 있지 않다.

## 14. 채운 자리(봉인 때)
봉인 때 채운 값이다. 값은 메인이 준 출력 줄 그대로이고, 규칙 작성자가 파일에서 잴 수 있는 것은 `Get-FileHash`·`git rev-parse`로 다시 재서 같음을 확인했다(아래 "확인" 칸). 결과 폴더 안의 두 값(r2 SUMS, R4 출력)은 결과 폴더를 열지 않으므로 메인이 준 값만 적었다.

| 자리(초안 2 이름) | 채운 값 | 쓰는 곳 | 확인 |
|---|---|---|---|
| `S9R_T9PP_COMMIT` | `b59f5b90002568907e0c563fa96eb8918a83c821`(worktree `ed9-t9g`, 구현 9차) | 0·1(F9-19)·4·7.5.1·11.2·13.2·14(초안 2에서 12곳) | `git -C ed9-t9g rev-parse HEAD` 같음 |
| `S9R_COMPARE_SELECTION_SHA256` | `3bf7225dc10ca5860998191bf97967348daa4598c82278445c326204ea1805ab`(`--expect-run-commit-change` 인자 추가판, 구현 7차) | 7.5.1 5·7.5.2·12.1·14(초안 2에서 5곳) | `Get-FileHash` 같음 |
| `S9R_RUNNER_R2_SHA256` | `b74b3ce447167adcd58b0aaadfa6997a0ff274258e0ea513c686ef4078767dbe`(`~/.claude/runners/outrigger-ed9-c9c/runner_r3_c9c_r2.ps1`, 사본 `ed9_design/d1_prerun/runners_r2/`) | 7.5.2(2곳) | `Get-FileHash`(원본) 같음 |
| r2 결과 폴더 SUMS | `ed9_design/r3_runs_c9c_r2/SHA256SUMS` sha256 `ceb936de47d42acece12b66dfc06e2859a3aeaa4af0c7f029375f6f98d2d4c7a`(185항목) | 머리말 근거 표, 12.1 기준선 | 메인 값(결과 폴더 미열람) |
| C9″ R4 출력 | `r3_runs_c9c_r2/r4_b59f5b90/ho_k_selection.json` sha256 `0b427a9a03657331b4727faea78d8735573f2000b23dcf8732ef4747b38aff26` | 머리말 근거 표, 12.1 기준선(5단계 (4)의 `--reference`), 11.2 P9-11 | 메인 값(결과 폴더 미열람) |
| 대조 러너(재감사 5 R5-2) | `run_r2_compare.ps1` sha256 `865edfa1754d36bd2766862e699f833aa87b69316d71e3c042b4f81d7d78be6f`(`~/.claude/runners/outrigger-ed9-c9c/`, 사본 `d1_prerun/runners_r2/`) | 7.5.2 봉인 전 2 결과 | `Get-FileHash`(원본) 같음 |
| 상태 대조 도구 | `d1_prerun/scripts/status_check.py` sha256 `6b163135330315187918ddaf46fc86982e44f51c81cc527e648051814928e728` | 7.5.2 | `Get-FileHash` 같음 |
| 기대 상태 표 | `d1_prerun/scripts/expected_status_r2.json` sha256 `84018b0bd7acddb651094e62a4e451a2680521d94ddf3b2617b24b905dd9aaac`(20행) | 7.5.2 | `Get-FileHash` 같음 |
| x1~x4·c1~c9 상태 | 7.5.1 조건 1~5 모두 기대와 같음(대조 러너 `[done] … passed` 두 번, `status_check_x3`·`status_check_x4` `match`, R4 종료 0; decision_log 836) | 7.5.2 끝 | 메인 값(메인은 러너 끝줄·`status`·R4 종료 코드만 열었다) |
| `d1_prerun/SHA256SUMS` | **봉인 커밋의 판**(메인이 봉인 커밋 직전에 다시 쓴다. sha는 이 문서에 적지 않는다) | 머리말 근거 표 | – |
| decision_log | **봉인 커밋의 판** | 머리말 기준 문서 표 | – |
| 근거 문서 sha(구현 9~11차, 재감사 4·5) | 머리말 표·개정 표 | 머리말 | `Get-FileHash` |

- 첫 Root `r3_runs_c9c/`는 이 표에 sha를 기입하지 않는다(비사용, 7.5.2). 봉인 커밋에 그 폴더 SUMS와 함께 커밋해 보존한다(대조·판정에는 쓰지 않음).
- **T9″ 태그**: `ed9-t9pp-b59f5b90`. 봉인 커밋 때 메인이 `b59f5b90002568907e0c563fa96eb8918a83c821`에 건다(봉인 전 감사 `audit_preseal` R6-5: 지금은 브랜치 `ed9-impl`·원격 `ed9-impl-r9`만 이 커밋을 가리킨다). C9″ `a756d5cc`는 그 부모로 닿는다.
- `step_check` 도구 sha는 이 절에 고정하지 않는다. 단계마다 사용 시점에 재서 기록한다(11.1·12.1; 공유 도구가 바뀌어도 깨지지 않게, 재감사 2 R2-2).
- **r79 입력·러너**(봉인 때 채움, 구현 12차 `d1_prerun/impl_report_12.md`; 값은 메인 출력 줄 그대로, 규칙 작성자가 `Get-FileHash`로 원본·사본 모두 같음을 확인)

| 대상 | 경로 | sha256 | 비고 |
|---|---|---|---|
| 12a H6 135키 파일 | `06_analysis/03_hydraulic/coupled/v5/resume_k1/h6_dg3_v4on.json` | `ea0ab94c81e58eeb83ab2b6a63494a56c16bcd4165a62de47eba5efd03f23c89` | results 135·고유 135, `jp3_fixed_inputs.H6_SHA256`과 같고 판 8 `step9_dg3_ed8.ps1`이 쓴 파일과 같다(구현 12차). runs 템플릿 `runs_dg3.template.json`의 `keys_sha256`·`expected_keys` 135와 같다. **로컬 입력**(git 미추적, 무시 규칙 밖)이다. sha로 고정하고, 봉인 커밋에서 `ed9_design/d1_prerun/local_inputs.SHA256SUMS`(로컬 전용 목록)와 저장소 밖 백업으로 보존한다 |
| l1 키 파일(12b 기준) | `06_analysis/02_control/j_p3_cause/prelaunch_j9/ed5_inputs/l1_keys_12b.txt` | `9f815533c0deb44925134465fe90e0f508c1819ae2c4c34bf4f3b651b6a63ca5` | git 추적. `expected_keys` 167. 판정 코드 고정값 `L1_KEY_FILE_SHA256`(T9″ `jp3_ed8_judge.py` 1950행)과 같다(재감사 2 R2-6) |
| l1 키 파일(12a L1a) | `06_analysis/02_control/j_p3_cause/prelaunch_j9/l1_keys_d3c6c57e.json` | `eea8ed0d5f3aa79ecb5cf1cb892fa82f7d4bac780f8b3b17dbd069200765c6af` | git 추적. `expected_keys` 102(`results` 102). 같은 고정값 |
| r79 러너 | `~/.claude/runners/outrigger-ed9-c9c/common_r79_ed9.ps1`(사본 `ed9_design/d1_prerun/runners_r79/`) | `6fc5710492aae77aa177f5d4ef735a082433e55640ef86d3129e220b6d01f04f` | 감사 M-3·M-4·M-6·R-4 반영(구현 7차) |
| 〃 | `step_r79_ed9.ps1` | `52ddfe0290e67ea4af51a577345ce7df7fd84c96914df848d867786cb5a4e218` | 〃 |
| 〃 | `step_plan12b_ed9.ps1` | `798f3cb43171b185e0eeb2483ca1f0e1beaabb83def4ce53abe2ed7465c31366` | 구현 5차 그대로 |
| runs 템플릿 | `runs_l1ref.template.json` | `f8646536dfac354b48981b7bdfc2cc1ed77af5f25e0b2252653a07de72d8e992` | 키 sha·수 167/167/102/102 |
| 〃 | `runs_dg3.template.json` | `70f8e83dedfdc8aefa2a409fd8c0cbdaf69fee28989db010c1776e8cd6f5d2ec` | 구현 12차가 H6 sha·135를 채움(이전판 `759d709c…`는 러너 폴더 history) |
| 〃 | `runs_12b.template.json` | `35c96753ec9bdb2f9c6b7fbe3b2baa2ec86ae7a0af9943462759a25bc2e14e82` | VBKN0 b1·b2 |
| 〃 | `runs_12b_vbkn.template.json` | `1a2d0a32b8fc4e46fbe95cbc94b380e2cffdfa15cf802205a6bc8a95c3c4df1e` | VBKN b1·b2 |

  - **12b 템플릿 둘의 키 파일 칸은 봉인 자리가 아니다.** `keys_file`·`keys_sha256`·`expected_keys`는 실행 때 `12b_plan` 출력(`<Root>\12b_plan_a1\x11\b{1,2}_keys.txt`)에서 채우는 실행 자리다(템플릿 문자열 `<sha256 of b1_keys.txt>` 꼴). 채운 runs 파일과 그 sha는 10단계 단계 기록에 남기고, 러너가 시작 전에 키 파일 sha·수를 대조한다(11.1, 감사 M-6). b4 블록 템플릿은 `needs_b4`가 나올 때 만든다(4절).
- **메인 기입 칸**: O9-22·O9-30을 채웠다(13.0).
- 7단계 S9-C 목록(11.3)은 봉인 뒤 7단계에서 채운다. k·예측 문장·seed는 채웠다(7.5, 7.2).

## 15. 확인 필요·결정
| # | 내용 | 상태 |
|---|---|---|
| Q9-1 | 4단계·12a·12b·l1ref 도구·경로 공백 | **닫힘**(사용자 결정): (a) 판정 도구 연결 + r79 스위치 → C9″·T9″("상수만" 예외, 따로 감사, R3·R4를 C9″에서 재현). 2026-11-29: 12a·12b 연결, T9‴ 상수만. 감사 M-5·M-6 반영으로 T9″ 다시 고정 |
| Q9-2 | 판 8 P8 관문 결과 승계 | **닫힘**(사용자 결정): 승계, P8-5 제한 승계, P8-2는 P9-2로 대체 |
| Q9-3 | 종합 표기 | **닫힘**(사용자 결정, 10절) |
| Q9-4 | 경로 2의 사례 입력 | **닫힘**(사용자 결정): 경로 2가 자기 러너로 스스로 다시 돌림(9.1) |
| Q9-5 | S9-C | **닫힘**(사용자 결정): 둔다 |
| Q9-6 | C-m 둘째 비교 / 판 9 V0 재정의 / 논문 v5 비반영 | 닫힘(사용자 결정 2026-11-28) |
| Q9-7 | $k_E$ 1 고정, $k_N$ 식 문면 | 닫힘(사용자 결정, 값 본 뒤) |
| Q9-8 | J7 A 범위 = 모든 J7 비교, P9-D1-5 봉인 전 확인값·구간 합침, P9-D1-6 구간별 기록·사건 기준 칸, 끔 쌍둥이 관문 | 닫힘(사용자 결정 2026-11-28) |
| Q9-9 | 첫 T9″ `1f43a1f2` 처리 | 닫힘(사용자 결정 2026-11-29): 태그 보존, worktree 제거, 판정에 쓰지 않음 |
| Q9-10 | C9″ 재현 불일치 처리 | **닫힘**(사용자 결정 2026-11-29, (가)): 봉인하지 않고 멈춰 원인 규명(7.5.1) |
| Q9-11 | r79 러너 한계 처리 | **닫힘**(verif 판단 채택, 감사 `audit_c9c`): 11.1 표 |
| Q9-12 | 감사 B-1 수정 방식 | 닫힘(사용자 결정 (가)): `compare_selection.py --expect-run-commit-change` + 7.5.1 문면 |
| Q9-13 | l1ref 줄 수·키 집합의 성격, M-5 시점 | 닫힘(사용자 결정): 판정 항목(12절), 지금 T9″에 넣음 |
| Q9-14 | l1ref 키 집합 불일치의 상태 이름 | **닫힘**(구현 7차 3절, 재감사 2 R2-6, decision_log 836): 문면과 코드가 같다. run마다 줄 수·키 집합·중복·`meta.keys_file.sha256`이 고정 키 파일과 다르면 `setting_defect`, 키 파일 sha가 고정값과 다르면 `gate.pinned_input`의 `setting_defect`, 키 파일 인자(`--l1-keys-12b`·`--l1-keys-12a`)를 주지 않으면 판정 불가, 오류 줄은 판정 불가다(T9″ `b59f5b90` `jp3_ed8_judge.py` `l1_key_check` 1981~2022행, 인자 2185·2187행; 12절 l1ref 행) |

- 봉인본 시점에 **열린 질문은 없다**(Q9-1~Q9-14 모두 닫힘). 14절의 봉인 자리는 모두 채웠다.

## 16. 구현 과제(위임 필요: python-expert)
| # | 내용 | 상태 |
|---|---|---|
| Y9-1 | 5단계 동일성 판정 도구: `compare_identity.py --expect-switch same`(`ad1324b5…`), `compare_selection.py`, T9 밖 | 끝남(구현 4차). **추가**: `compare_selection.py --expect-run-commit-change <참조 커밋> <새 커밋>` — 두 값이 정확히 그 둘일 때만 `run_commit`을 빼고 아니면 differs, 합성 시험, SUMS 반영(감사 B-1 (가)) — 끝남(구현 7차, `3bf7225d…`) |
| Y9-2 | `cases`·`l1ref`·게이트(t8)·12a·12b의 ed9 연결, r79 경로 스위치 | 끝남(C9″ `a756d5cc`, T9″ `340c3622`). **추가**(새 T9″): 12a·12b ed9 보고 표지, `RULE_ED9` 파생(감사 M-5), l1ref 줄 수·키 집합 판정(감사 M-6), ed8 판독 바이트 불변 시험 — 끝남(구현 7~9차, T9″ `b59f5b90`) |
| Y9-3 | `scan_d1_step_rows.py`: 줄 0 또는 오류 줄 > 0이면 종료 1 | 끝남(`eba74359…`) |
| Y9-4 | `ho_k_selection`에 `k_N_by_n` 기록 칸(선택) | 안 함(판 9에서는 넣지 않음) |
| Y9-5 | 판 9 단계 러너 | 끝남(구현 4·5차). **추가**: 감사 M-3(`12b_vbkn` decision 필수), M-4(`Complete-R79Step` `n_errors`·사이드카 대조), M-6(runs 파일 `keys_sha256`·`expected_keys` 대조), R-4(예외 종료), `.done` run 환경 변수 표 — 끝남(구현 7차). 봉인 전 2 대조 러너 `run_r2_compare.ps1`(구현 10·11차) |
| Y9-6 | `ml_inject_cm_bands.py` 옛 판 `364a7672…` 복원(선택) | 안 함(선택) |
| Y9-7 | r79 1키 건식 | 끝남(구현 6차, `pass`). 감사 M-3·M-4·M-6 반영 러너로 4단계 전에 한 번 더 |
| Y9-8 | 봉인 뒤 T9‴(11.2 상수) | 봉인 뒤 |
| Y9-9 | tools/verif `step_check.py --form step_ed9`(감사 M-2, 11.1 표의 허용 분류) | 끝남(구현 7차; `--no-clobber` 9차, `--require-steps` 11차) |

## 부록 A. 이어받는 정의
| 항목 | 출처 | 비고 |
|---|---|---|
| 판 8 제어기 구성 3.1~3.8 | 판 8 규칙 3절 | 그대로(3.2) |
| census 판정 집합·문면 | 판 8 5.1·5.2 | J7 닫힌 목록만 더함 |
| 단위·병합·층·U832 | 판 8 6.1~6.4 | 그대로 |
| G′ 원천·2차 별칭·해당 없음 | 판 8 7.1·7.3 | 키 재사용, 슬롯 키 (원천, 슬롯) |
| A/A 멈춤 규칙 | 판 8 7.4 | 짝 규칙만 바뀜 |
| 12a·12b·P-pred | 판 8 8절, 판 7 6.4, 정오 1-1·1-3·1-13·1-20 | 두 팔 C-m 켬, r79 배치 |
| J-P3 정의·두 경로 | 판 8 9절, 판 7 3.5·6.1·11절, 정오 1 [정의 E7-P2-1·2] | [정의 E9-P2-1~4] 더함 |
| 판 8 부록 A 전부 | 판 8 규칙 446~458행 | 그대로 |
| 판 8 13절 공개 항목 | 판 8 규칙 379~399행 | 13.2 14 |

## 부록 B. 예상 수 등록부(모든 수 문턱 행)
출처 종류: ① 같은 경로 건식 실행, ② 같은 경로 저장 자료 재계산, ③ 다른 경로 근사, ④ 모형. 결정적 동일성 관문은 같은 경로면 도달 확률 1이다. "같은 경로"는 봉인 뒤 실행 커밋 C9″ 기준이며, C9′ 측정값은 7.5.1 재현으로 C9″ 경로 값이 된다.

| 문턱·관문 | 세는 양 | 생성 경로 | 출처 | 예상(95 %) | 도달 확률 | 미달 때 |
|---|---|---|---|---|---|---|
| census 허용 수 6칸 0 | 칸별 실패 병합 단위 | C9″ `ed9_keys` 1043 vs V0 기준 | ④(판 8 5.3 이항) | 처리 팔 미실행이라 수 없음. 정지 예보 판 8 5.3 | 해당 없음(통과 문턱) | 실패면 S9-C 안 함 |
| census 판정 집합 388/460(184)/24/171 = 1043 | 키 줄 수 | `census_keys_ed8.json` `278b332f…` | ②(C9″ `--list` 1043) | 1043 | 1 | 다르면 P9-10 실패 |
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
| x1·x2 | 비교 줄 수/다름 | C9′ R3a·R3b ↔ C9″ R3a·R3b | ①(결정적, 재현) | 1463/0, 1463/0 | 1 | 봉인 전 멈춤(Q9-10 (가)) |
| x3 | 비교 줄 수/다름 | C9′ R3c ↔ C9″ R3c | ① | 59/0 × 3 | 1 | 같음 |
| x4 | `ho_k_selection` 대조(조건부 `run_commit` 제외) | T9′ R4 ↔ T9″ R4 | ① | identical(입력 job 1363, `run_commit` 15d3a4a4 → a756d5cc) | 1 | 같음 |
| P9-D1-1 | 비교 줄 수/다름 | R3a·R3c ↔ 저장 | ① | c1 1356/0, c4 100/0, c6 7·34·20/0 | 1 | 재인용 sha 불일치면 멈춤 |
| P9-D1-2·3 | 다름 = 허용, 허용 불변 0 | R3b·R3c | ① | c2 8/8·0, c5 0, c3 0(스캔 7줄·오류 0), c7 9/9·0 | 1 | – |
| c8·c9 | ③ ≡ ②, ② ≡ R3b 겹침 | R3c | ① | 59/0, 5/0 | 1 | 봉인 전 1(C9′): c8 다르면 ③만 버림. **봉인 전 2(C9″ 재현): c8·c9는 7.5.1 조건 1이라 다르면 봉인하지 않고 멈춤**(7.5.2 명령표 판독 2) |
| P9-S5(5단계 동일성) | 1463 run 해시·R4 값 | C9″ 재생 | ①(C9″ R3b·R4) | 모두 같음 | 1 | 구현 결함 멈춤 |
| P9-11 R4 재현 | `ho_k_selection` 대조 | T9‴ ↔ T9″ | ① | identical | 1 | 3단계 실패 |
| P9-D1-5 | 행별 C-m − D1′(≥ 0) | R2 기록 재생 | ② | 8행 통과, +100 과도 +14(+2.41 %p, [−0.74, 5.04]) | 확인값(재현 sha) | – |
| P9-D1-6 표지 3 %p | 구간별 손실 | R2 | ② | 등록값 ≤ 0.69 %p, 사건 기준 +100 k2 7.55 %p | – | 기록, 멈추지 않음 |
| P9-1 판정 쌍 | 대체 없는 VBN·VBN0 쌍 | C9″ `ed9_t8`(44, `--list` 확인) | ③(판 8 C8 22) | 22 이하[추정] | 모름 | 0이면 판정 불가 |
| P9-2 판정 행 | J-P3 판정 행 | C9″ `ed9_cases`(10, `--list` 확인) | ③(판 8 C8 10, 조건 줄 117) | 10 | 높음[추정] | 0이면 판정 불가 |
| P9-4 | 시험 수 | T9‴ | ①(T9″ `b59f5b90`: ed9 시험 3파일 109 통과, 전체 2208: 2175 통과·33 skip·실패 0, 구현 9차 4·5절; 앞 판 `340c3622` 2187·`f99d65a6` 2203) + ③(판 8 P8-4 9119) | ed9 3파일 109, 전체 2208/2175/33(T9‴는 상수만이라 같음) | 1 | 새 실패면 멈춤 |
| l1ref 줄 수·키 집합 | run별 줄 수 = 키 파일 줄 수, 키 집합 같음 | C9″ r79 `ed9_l1ref` | ③(판 8 167/167/102/102) + ①(구현 4차 r79 건식 키 167·102, 문제 0) | 167/167/102/102 | 1(키 파일 고정) | `setting_defect`(Q9-14) |
| r79 키 파일 대조(러너) | 키 파일 sha·줄 수 | runs 파일 `keys_sha256`·`expected_keys` | ②(14절 값) | 135 / 167 / 102 | 1 | 러너 종료 3 |
| 12a 키 | H6 키 수 | C9″ r79 `ed9_12a` | ②(판 8 12a 135키 파일, 14절 sha 기입) | 135 | 1 | 다르면 멈춤 |
| 12b P-pred | 허용 수(P-pred) | C9″ r79 `ed9_12b` | 판 7 6.4 그대로(④) | – | – | 판 8 8절 |
| 판 8 P8-5 15 / P8-8 5 / P8-15 20 | 같은 쌍 수 | C8 | 판 8 결과(14/23, 6/23, 21/23) | 승계 기록 | – | P8-5 제한 승계 |
- 설계 상수(수 문턱 아님, 등록부 대상 아님): `max_step_Pa` 100 bar, $\rho$ 0.5, 중앙값 기준 3, `CRAWLER_CONTACT_N` 1000 N(R2 기준 시각, 가정), 판 8 PSW·H3′·L-2 상수.

## 부록 C. 경로 2 금지 목록
경로 2 작성자는 아래를 열지 않는다(Read·Grep 건수 모드·Glob·스캔·import 모두). 아래를 품은 상위 폴더(`j_p3_cause`, `ed9_design`, `ed8_design`, `j9_runs`, worktree 루트, `~/.claude/runners`)는 검색 범위로 쓰지 않는다. 메인은 경로 2 시작 직전에 이 목록으로 `.claude/blind_paths.json`을 다시 채운다.
1. **판 8 4단계 판정서 6절 목록**(`stage4_judgement_ed8.md` 350~357행, 원문 그대로 이어받음)
2. **판 8 5단계 판정서 7절 목록**(`stage5_judgement_ed8.md` 343~358행, 원문 그대로 이어받음)
3. 판 8 종료 판정서 폴더 `ed8_design/ed8_closing/`, `ed8_design/audit_ed8_closing/`
4. 판 9 추가
   - `ed9_design/` 전체: 설계 입력·구현 보고(`d1_prerun/impl_report*.md`, 4~9차 포함, `impl_report_9.md` 6절 명령표 포함)·`d1_prerun/judge_smoke_320a1f64/`·`judge_smoke_2deb5fd7/`·`d1_prerun/scan_d1_step.json`·`d1_prerun/scripts/`(경로 1 정체성 도구 `compare_identity.py`·`compare_selection.py` 포함, `history/`)·`d1_prerun/phase3_checks/`~`phase9_checks/`(뒤에 생기는 `phase*_checks/` 포함)·감사 `audit_r3_prerun/`·`audit_c9c/`·R 실행 `r3_runs/`(R4 `r4_c79b009a/` 포함)·`r3_runs_c9c/`(C9″ R3 재현 첫 시도, 중단·보존)·`r3_runs_c9c_r2/`(재시도 판, C9″ R4 포함; 7.5.2)·`stats_register/`·`control_cm_switch/`·`control_r3_check/`·`control_rules_draft/`(판정 도구 줄 인용·R4 값)
   - 판 9 경로 1 판정 코드: worktree `.claude/worktrees/ed9-impl`·`ed9-c9`·`ed9-c9b`·`ed9-c9c`·`ed9-t9`·`ed9-t9b`·`ed9-t9d`·`ed9-t9e`·`ed9-t9f`·`ed9-t9g`·`ed9-diag`, T9‴ worktree(봉인 뒤 생김), 브랜치 `ed9-impl`·`ed9-diag`·원격 `ed9-impl-r7`·`ed9-impl-r8`·`ed9-impl-r9`, 태그 `ed9-t9-superseded-1f43a1f2`·`ed9-t9-superseded-340c3622`·`ed9-t9-superseded-fda4a990`·`ed9-t9-superseded-f99d65a6`, 커밋 `320a1f64`·`2d843a33`·`b3dd2e9a`·`9ec94e7a`·`86121e8f`·`2deb5fd7`·`8e0bce46`·`15d3a4a4`·`c79b009a`·`a756d5cc`·`1f43a1f2`·`340c3622`·`fda4a990`·`f99d65a6`·`b59f5b90`·T9‴의 판정 파일 blob(`jp3_ed8_judge.py`·`jp3_ed8_rules.py`·`jp3_ed8_gate_judge.py`·`jp3_tjr_judge_ed8.py`·`jp3_12b_judge_ed8.py`·`test_ed9_judge_tool.py`·`test_ed9_stage4_judges.py`·`test_ed9_12ab_judges.py`). 경로 2가 사례를 다시 돌릴 C9″ 새 worktree에서도 이 파일들은 열지 않는다(9.1)
   - **경로 1 러너 폴더**: `~/.claude/runners/outrigger-ed9-r3/`, `~/.claude/runners/outrigger-ed9-c9c/`(`step_ed9.ps1`, `runner_r3_c9c.ps1`, `runner_r3_c9c_r2.ps1`, `run_r2_compare.ps1`, `steps_r3_c9c.json`, `gen_steps_r3_c9c.py`, r79 단계 러너, runs 템플릿, `numba_cache`)와 그 사본, R3 러너 로그 폴더 `logs_c9c`·`logs_c9c_r2`(위치와 무관). 경로 2는 자기 러너를 쓴다(9.1)
   - tools/verif `step_check.py --form step_ed9`의 판 9 `.done` 판독 결과(메인 선행 확인 파일)
   - 판 9 단계 출력 가운데 경로 1 판정 출력과 A/A 결과: `j9_runs/a756d5cc/` 아래 `judge_*`, 5단계 재생 폴더(`s5_*_a1/`)·`.done`·정체성 점검, 4단계 `ed9_cases` 실행 출력(경로 2는 스스로 다시 돌림, Q9-4), 실행 출력 sha 목록·LOCAL_ONLY 목록·백업
   - 판 9 판정서·감사 폴더(생기는 대로), 이 규칙 문서 전문(9.1)
5. 규칙 9:335 범주 전부(경로 1 코드·출력·브랜치·blob, 감사가 인용한 경로 1 줄, 판정 전 점검·구현 보고 폴더, 실행 출력 sha 목록·백업, 러너 사본). 위 목록에 없더라도 이 범주에 들면 열지 않는다.
- census·G′·12a·12b 처리 줄(jsonl·T4h)은 경로 2 입력이다(9.1, 판 8 9절 읽기).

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
