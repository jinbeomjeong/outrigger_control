[← verif README](../README.md)

## step_check.py — 실행 단계 완료 기록 (I축, 2026-11-28, T18)

```powershell
# 판 8 5단계 꼴: 세 단계가 모두 실행 커밋 56849248에서 깨끗하게 끝났나(종료 0)
& $py -I -B "$tools\step_check.py" "<runs>\ho_v0.done" "<runs>\ho_aa2.done" "<runs>\ho_aa3.done" `
    --expect-commit 56849248 --require-steps ho_v0,ho_aa2,ho_aa3 --max-previous 0
# runs 폴더의 모든 .done(글롭), 03_src 트리까지
& $py -I -B "$tools\step_check.py" "<runs>\*.done" --expect-commit 56849248 --expect-src-tree ed797e8e6bb239cad6bd80a24fba3504ab4df92b
```

run_steps 러너(`common_ed8.ps1`의 `Complete-Step`)는 단계가 깨끗하게 끝나면 같은 기록을 `<runs>\<step>.done`과 `<folder>\step_record.json`에 두 번 쓴다. 멈춘 단계는 둘 다 쓰지 않는다. 이 도구는 그 JSON만 읽는다. 판 8에서 판정 도구를 import해 점검하려던 방식은 자동 모드 분류기에 막혔다.

| 분류 | 심각도 | 내용 |
|---|---|---|
| `done_missing` / `done_unreadable` | error | 이름으로 준 `.done`이 없음(끝나지 않았거나 멈춤) / JSON 객체로 읽히지 않음 |
| `step_name_mismatch` | error | `step` ≠ `.done` 파일 줄기 |
| `exit_code_absent` / `exit_code_nonzero` | error | `exit_code` 없음 / 정수 0이 아님(`"0"`·`false`도) |
| `commit_invalid` / `commit_mismatch` | error | `commit`이 40자리 hex가 아님 / `--expect-commit`(7~40자 접두)로 시작하지 않음 |
| `identity_absent` | error | `codes.identity_start`·`identity_end` 없음 |
| `identity_head_mismatch` | error | 그 `head` ≠ `commit` |
| `identity_not_clean` | error | `is_clean`이 `true`가 아님(`null` = git 실패 포함) |
| `src_tree_invalid` / `src_tree_changed` / `src_tree_mismatch` | error | `src_tree`가 40 hex 아님 / 시작·끝 다름 / `--expect-src-tree`와 다름 |
| `folder_absent` / `folder_missing` | error | `folder` 키 없음 / 폴더 없음 |
| `folder_outside_runs_root` / `folder_name_mismatch` | error | `.done` 폴더 밖 / 이름이 `<step>_a<N>`이 아님 |
| `step_record_missing` / `record_bytes_differ` | error | `step_record.json` 없음 / `.done`과 바이트가 다름 |
| `previous_attempts_invalid` / `previous_attempts_exceeded` | error | 목록이 아님 / `--max-previous` 초과 |
| `previous_attempts` | info | 이전 시도 수(재시작 기록) |
| `time_order` / `time_unreadable` | warning | `started` ≤ `identity_start.time` ≤ `identity_end.time` ≤ `done`이 아님 / 시각을 읽지 못함 |
| `step_done_missing` | error | `--require-steps`의 단계에 `.done`이 없음 |

- **`--form step_ed9`**(2026-11-29, 판 9 감사 `audit_c9c` M-2): `~/.claude/runners/outrigger-ed9-c9c`의 `step_ed9.ps1`·`common_r79_ed9.ps1`(r79 단계)가 쓰는 `.done` 꼴이다.
  - 이 러너들은 `step_record.json`·`src_tree`·`previous_attempts`를 쓰지 않는다. 그래서 이 꼴에서는 `step_record_missing`, 키가 없는 `src_tree_invalid`, 키가 없는 `previous_attempts_invalid`를 발견으로 내지 않는다. 값이 있는데 틀리면 그대로 발견이다.
  - `identity_start`를 `started`보다 먼저 잡는다. 그래서 시각 순서는 `identity_start.time` ≤ `started` ≤ `identity_end.time` ≤ `done`이다.
  - 나머지 분류는 그대로다(기본 꼴 `runsteps`는 바뀌지 않음).
  - 예: `& $py -I -B "$tools\step_check.py" "<r3_runs_c9c>\r3a_off_a756d5cc\*.done" --form step_ed9 --expect-commit a756d5cc0d3656bc3fde6eabe9a33903310dcecb`
- 출력: 단계별 `step`, `commit`, `exit_code`, `folder`(이름), `src_tree`, `previous_attempts`(수), `record_same_bytes`, `done_sha256`. `codes`의 다른 값(명령·입력 경로)은 내지 않는다. 끝줄 `steps`, `steps_ok`(info 말고 발견 없는 단계 수), `expect_commit`, `form`.
- 종료 코드: 0 모두 맞음, 1 발견, 2 입력 오류(`--form`이 `runsteps`·`step_ed9` 밖, `--expect-commit`이 7~40 hex가 아님, `--expect-src-tree`가 40 hex 아님, 맞는 파일 없는 글롭, 폴더를 줌, `--out`이 runs 폴더 안), 3 버그.
- 실데이터(읽기만, 2026-11-28): 위 첫 명령 → 종료 0(세 단계 `exit_code 0`·commit `56849248371b`·src_tree `ed797e8e6bb2`·폴더 `ho_*_a1`·이전 시도 0·기록 바이트 같음). `<runs>\*.done` 12개 `--expect-commit 41e107e9` → `commit_mismatch` 12(종료 1). 입력 6개 SHA 전후 같음.

