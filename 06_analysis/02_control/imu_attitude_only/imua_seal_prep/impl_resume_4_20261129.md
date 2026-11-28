# 논문 v5 A형 IMU 구현 재개 4 보고 (python-expert, 2026-11-29)

`imua_expected_sensor.py`의 블록 비교를 [정의 A-2] "JSON 값 같음"으로 고쳐 H_I 후보 커밋 `e23a37d9`를 만들었다. 후보 기대 파일을 다시 만들어 비교했고 블록 값은 바뀌지 않았다.

- 근거 규칙: `verif_matrix/v5paper_imua_rules_draft_r14.md` 1.1절(120·132행), 3절 P-7 (d), [정의 A-2](472~475행), 사용자 결정 Q-U18.
- 범위: `imua_expected_sensor.py`와 그 시험만 고쳤다. TA ta-p1·ta-p2는 열지 않았다.
- 사용한 스킬: 없음

## 1. 커밋 (H_I 후보)

- 커밋: `e23a37d9d4afb2d61a39a69dfe02822070aa0484`
  - 브랜치 `v5-imua`, 부모 `7931f2d8`, master 미병합.
  - 커밋 뒤 `git status --porcelain`은 비어 있다. worktree가 깨끗하다.
- `git diff --name-only 7931f2d8 e23a37d9`:
  ```
  04_scripts/04_hydraulic/coupled/imua_expected_sensor.py
  05_tests/unit/test_imua_expected_sensor.py
  ```
- 두 파일 모두 CRLF다. LF만 있는 줄 0을 확인했다.

## 2. 바꾼 것

- **새 함수 `json_values_equal(left, right)`**: [정의 A-2] 그대로다. 파이썬 `==`로 값을 비교하지 않는다.
  - JSON 형이 같아야 한다.
  - 참거짓은 참거짓끼리만 같다(`true` ≠ `1`, `false` ≠ `0`).
  - null은 null과만 같다.
  - 수는 수끼리 수치로 비교한다(`1` = `1.0`).
  - 문자열은 문자열끼리 그대로 비교한다(`"1"` ≠ `1`).
  - 객체는 키 집합이 같고 키마다 값이 같아야 한다(순서 무관).
  - 배열은 길이가 같고 자리마다 값이 같아야 한다(순서 유지).
  - JSON 값이 아닌 형이 들어오면 `TypeError`다.
- **`blocks_equal`**: 두 블록을 JSON으로 왕복시킨 값에 `json_values_equal`을 적용한다.
- **`chrono_block`의 키별 비교**(`raw_imu` 외 키가 같은지)도 같은 함수로 바꿨다. 전에는 `!=`였다. 키가 한쪽에만 있으면 다름이다.
- 모듈 docstring에 [A-2]와 Q-U18을 적었다.
- **동작 변경**: `true`와 `1`처럼 형만 다른 값을 이제 "다름"으로 본다. 기대 파일을 쓰는 동작과 칸 값은 같다(아래 4절).

## 3. 시험 (`test_imua_expected_sensor.py`, dynamics-dev)

- 결과: **17 통과, 0 실패, skip 0**(`impl_resume_4_evidence/junit_expected_sensor.xml`).
- 더한 시험
  - [A-2] 표 11쌍을 양방향으로 확인했다. 쌍: `true`/`1`, `false`/`0`, `1`/`1.0`, `0.08`/`0.08`, `null`/`false`, `"1"`/`1`, 배열 수 형 섞임, 배열 순서, 객체 키 순서, 키 추가, 중첩 `[true]`/`[1]`.
  - 음성: 블록 안 `true`와 `1`은 다르고, `1`과 `1.0`은 같다.
  - 음성: `chrono_c2` 키 검사에서 `sensor.internal_filter_hz` 1.0을 `true`로 바꾸면 `BlockMismatch`(키 `sensor`)가 난다.
- ruff(`--no-cache`) 위반 0. codespell은 `ABL`(제어기 이름) 오탐 1건뿐이다.

## 4. 후보 기대 파일 다시 만들기와 비교

- 새 후보: `impl_resume_4_evidence/imua_expected_imu_sensor.candidate_e23a37d9.json`
  - 인터프리터는 dynamics-dev `python.exe -I -B`다(수정 12 결정).
  - checkout 기록: HEAD `e23a37d9`, `is_clean` **true**, 스크립트 LF sha `bab29d43…`.
- 이전 후보 `impl_resume_2_evidence/imua_expected_imu_sensor.candidate_32ed04fc.json`(python-dev, `is_clean` false)과 비교했다(`compare_candidates.out.txt`).

| 칸 | [A-2] 같음 | 정준 텍스트 같음 |
|---|---|---|
| `harness_c2` | 같음 | 같음 |
| `harness_ind` | 같음 | 같음 |
| `chrono_c2` | 같음 (둘 다 null) | 같음 |
| `chrono_c2_status` | 같음 ("pending C-1") | 같음 |
| `setting` | 같음 | 같음 |

- 블록 값은 바뀌지 않았다. 달라진 것은 `checkout` 기록(HEAD, `is_clean`, 스크립트 sha)뿐이다.
- `chrono_c2`는 이번에도 채우지 않았다. C-1 기록(G-d 등)의 `result.json`을 `--chrono-result`로 주면 채워진다. 봉인용 파일은 RA checkout에서 만든다.

## 5. 근거

- 폴더: `C:\workspace\outrigger_control\06_analysis\02_control\imu_attitude_only\imua_seal_prep\impl_resume_4_evidence\`
  - `imua_expected_imu_sensor.candidate_e23a37d9.json`
  - `compare_candidates.py`, `compare_candidates.out.txt`
  - `junit_expected_sensor.xml`
  - `SHA256SUMS`(`--top-only`, 4항목, sha `3af38755…`)
- 공개
  - 연 파일: r14 규칙 Grep 결과(파일 지정), `imua_expected_sensor.py`, 그 시험 파일, 이전 후보 JSON.
  - git: worktree의 `log`·`status`·`diff --name-only`.
  - 규칙 위반 없음. Bash 파이프, heredoc, `python -`는 쓰지 않았다. 종료한 프로세스 없음.
