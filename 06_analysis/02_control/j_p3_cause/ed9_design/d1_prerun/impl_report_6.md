# 판 9(436.9) 구현 6차 보고: r79 l1ref 1키 건식 실행 (python-expert, 2026-11-29)

- **결론**: 끝까지 통과했다. ed9 l1ref 러너가 C9″에서 돌고, 그 `.done`과 출력을 T9″의 `l1ref --rule-set ed9 --design-reading`이 받아들였다. 12a 래퍼(`jp3_tjr_judge_ed8.py --rule-set ed9`)의 입력 검사도 같은 출력으로 통과했다. 거부해야 할 세 경우는 모두 거부됐다.
- **성격**: 건식 확인이다. 판정이 아니고 봉인 전이다(사용자 승인 2026-11-29).
- **출력 공개 범위**: 값은 찍지 않았고, 상태·사유·정체성 필드(태그, `d1_settings`, 사이드카, commit)만 남겼다.

## 1. 실행
- **입력**(`phase6_checks\make_dry_runs.py`)
  - `l1_keys_12b.txt`와 `l1_keys_d3c6c57e.json`에서 각각 첫 키 하나(job 정의)를 뽑았다.
  - runs 파일에는 L1 run 네 개를 두었다. 판정이 네 run을 모두 요구하기 때문이다.
    - L1_VBN0 0x0100
    - L1_VBN 0x0200
    - L1a_VBN0 0x0400
    - L1a_VBN 0x0800
  - 각 run은 1키, 1 worker, 코어 하나다.
- **코어 확인**: 먼저 `cpu-scheduler/status.py`를 봤다. 고정된 tenant도 유효 예약도 없었다.
- **명령**: `pwsh -NoProfile -File ~/.claude/runners/outrigger-ed9-c9c/step_r79_ed9.ps1 -Step l1ref -Root <scratch>\r79dry -RunsFile <scratch>\inputs\runs_l1ref_dry.json -Commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb -Worktree …\ed9-c9c`
- **결과**: 종료 0(`DONE l1ref`), 92초. `.done` sha 앞자리는 `cc28bf1b`다(파일은 scratch와 함께 지웠다).
- **정체성 요약**(`phase6_checks\dry_summary.json`)
  - `.done`: exit_code 0, commit C9″, 시작·끝 HEAD C9″·clean true, batch `ed9_l1ref`, d1_median true
  - run 넷 모두: exit 0, 줄 1, 오류 줄 0, T4h 1, 사이드카 `{batch: ed9_l1ref, d1_median: true}`, `d1_settings` 켬
  - 태그:

    | run | 태그 |
    |---|---|
    | L1_VBN0·L1a_VBN0 | `final_C4G2_LAS_K1_LSB_CM_ED8` |
    | L1_VBN·L1a_VBN | `final_C4G2_P3X_LAS_K1_LSB_CM_ED8` |

  - 실행 뒤 `ed9-c9c`·`ed9-t9d`의 `status --porcelain --ignored`는 둘 다 0줄이다(잠긴 worktree에 쓰기 없음).

## 2. 판정 도구 (T9″ `340c3622`, `ed9-t9d`, dynamics-dev `-I -B`, 출력은 scratch)
| 명령 | 기대 | 결과 |
|---|---|---|
| `jp3_ed8_judge.py l1ref --rows <4 run> --step-done l1ref.done --rule-set ed9 --design-reading` | pass | **pass**(종료 0). setting_defects·not_judgeable 0, 판정 HEAD 340c3622 |
| 같은 입력, 기본(ed8) 판독 | setting_defect(C8 아님) | setting_defect(종료 2): 단계 기록 commit·끝 정체성이 C8이 아님 |
| `jp3_tjr_judge_ed8.py l1-hash-record --bundle VBN --vbj-l1 L1a_VBN --vbj0-l1 L1a_VBN0 --step-done … --rule-set ed9 --design-reading`(12a 경로) | pass | **pass**(종료 0), 결함 0 |
| 같은 명령, `--design-reading` 없음 | setting_defect(spec 자리표시) | setting_defect(종료 2): `spec_sha256 '<ED9_SPEC_SHA256>' is not a sealed sha256 …` |
| 같은 명령, ed8 판독 | setting_defect | setting_defect(종료 2): 단계 기록 commit이 C8 아님 |
| `jp3_tjr_judge_ed8.py dg3-judge --setting VBN --dg3 L1_VBN.json --l1-reference L1a_VBN.json … --rule-set ed9 --design-reading`(배치가 틀린 입력) | setting_defect(사이드카 배치) | setting_defect(종료 2): `L1_VBN.d1_switch.json: batch 'ed9_l1ref', d1_median True`. `--l1-reference`는 통과 |

- 12b(`jp3_12b_judge_ed8.py`)는 돌리지 않았다. 입력(12b_plan, VBKN0 블록)이 없고, ed9 `decide`는 봉인 전에는 늘 setting_defect이기 때문이다(5차 보고 1절).

## 3. 남긴 것과 지운 것
- `…\ed9_design\d1_prerun\phase6_checks\`

  | 파일 | sha256 |
  |---|---|
  | `make_dry_runs.py` | `12e741af…` |
  | `dry_summary.py` | `3783deb1…` |
  | `dry_summary.json` | `11f4c8d9…` |
  | `runs_l1ref_dry.json` | `63528076…` |
  | `one_key_12b.txt` | `2f60f1d7…` |
  | `one_key_12a.txt` | `9de14e0c…` |

  - `runs_l1ref_dry.json`의 `keys_file`은 지워진 scratch 경로를 가리킨다(기록용).
- **지운 것**: 내 scratch 하위 폴더 `python-ed9impl\` 전체. r79 출력, T4h, `.done`, 판정 보고 6개, 로그가 들어 있었다.
- **남은 것**: 러너 numba 캐시 `~/.claude/runners/outrigger-ed9-c9c/numba_cache/a756d5cc/`. 러너가 정한 위치이고 다음 실행에서 다시 쓴다.

## 4. 발견
- 결함은 없었다.
- **기록**: 러너가 네 run을 함께 띄우므로, 1 worker 건식에서도 코어 4개를 쓴다(run마다 하나). 판 8 l1ref는 run마다 4 worker × P 사분면이었다.

## 위임 필요
- **compute-scheduler-expert**: 봉인 뒤 l1ref·dg3·12b 단계의 실제 배치. 판 8 기준은 run마다 worker 4, 마스크 사분면이다.

## 공개(실제 행위)
- **Read**: 없음. 지시문과 자기 출력의 요약 줄만 봤다.
- **스크립트가 읽은 것**
  - 키 파일 두 개의 첫 키
  - 이번 r79 출력의 정체성 필드(태그, `d1_settings`, 사이드카, meta `git_head`, 줄·오류 수)
  - 판정 보고의 상태·사유
- **실행**
  - r79 4 run(각 1키·1 worker, 코어 8~11)
  - 판정 6회
  - `status.py`, `git worktree list`
- **열지 않은 것**: `j9_runs`, `judge_smoke_*`, `scan_d1_step.json` 값, P8-2 경로 2 자료
- **프로세스**: 종료한 것 없음
- **Bash**: 쓰지 않았다(파이프·heredoc 없음).

사용한 스킬: 없음
