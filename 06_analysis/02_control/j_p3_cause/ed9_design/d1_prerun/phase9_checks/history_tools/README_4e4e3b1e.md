# verif 도구 모음
소유: python-expert(구현) / 사용: verif-protocol-auditor, 메인 세션

사전 등록(봉인)한 판정 규칙대로 실행·판정했는지 **읽기 전용으로** 감사하는 CLI 스크립트 모음이다.
읽기 전용 에이전트 `verif-protocol-auditor`의 "2단계: 감사 여섯 축" 중 S·E·R·I·C·T축 반복 검사(재생 대조 재집계, 반올림 저장의 문턱 경계 포함)를 즉석 스크립트 없이 하도록 만들었다. R축(규칙↔도구 대조)의 도구는 둘이다: 명세가 가리킨 참조 경로는 `ref_check`, 판정 도구의 식별 키는 `gate_scan`의 레코드 필드 키(`dict_keyed_by_record_field`, JSON `record_key_fields`) + `record_check identity --unique`. 묶음·후보·건수·문턱·판정 등급 같은 규칙↔도구 **값** 대조는 규칙 원문을 읽어야 하므로 수동이다(2026-11-28, 전에는 "R축 도구 없음"이라 적고 `ref_check`를 I축으로 적었다).

**모든 분류는 휴리스틱이다.** 도구가 낸 발견은 "이 줄을 읽어라"는 표시이고, 결함인지 아닌지의 확정 판정은 에이전트가 코드·규칙 원문을 읽고 내린다.

| 스크립트 | 하는 일 | 정의 축 |
|---|---|---|
| [`seal_check.py`](docs/seal_check.md) | 규칙 원판·개정판(`_rev<N>` 숫자 순)의 원시·LF 정규화 SHA-256 ↔ `.sha256`(`<stem>.sha256`, 없으면 `<name>.sha256` = `spec.md.sha256`) 첫 토큰, CRLF·BOM·끝 줄바꿈, `.gitattributes` 줄바꿈 보호(`-text` 또는 `eol=lf`, git check-attr 우선), `--code`의 64hex 상수·파일 이름 고정과 빠진 판, 인용 파일(판·봉인·`--hash-files`·`--sums` 목록과 그 항목)의 git 추적·무시 규칙(2026-11-17), `--quoted` 미해결을 전체·짧은 접두(8~12자)로 나눠 세고 `--min-hex-len N`으로 짧은 미해결을 info로(2026-11-25). **한계(2026-11-28)**: `--quoted`는 인용을 앞자리 접두로만 해석하므로 앞 8자는 맞고 끝자리가 틀린 `앞…끝` 축약 오기를 통과시킨다 — 보고서 sha 인용의 앞·끝 대조는 `../integrity/sha_cite_check.py` | S |
| [`gate_scan.py`](docs/gate_scan.md) | `ast`로 빈 선택이 통과로 끝날 수 있는 관문: 태그 단일 비교, 가드 없는 `all(...)`, `"pass": not x`, `min(default=)`·`or 0`, 경고 뒤 계속 진행, 필터 선택의 합계·any·all로 분기하고 else/기본이 pass인데 그 선택의 0건 처리가 없음(`empty_selection_sum_pass`, 2026-11-17), 키가 없을 때 조회 기본값(`x.get(k, 0)`·`x.get(k) or [0]`)으로 통과하는 판정(`missing_key_default_pass`, 2026-11-20), 레코드·행 값을 기준 폴더 없이 경로로 여는 코드(`Path(row["f"])`·`np.load(rec.get("p"))`, `row_value_path_no_base`, 2026-11-21), 레코드 필드를 사전·집합 키로 쓰는 곳(`{x["f"]: … for x in …}`·`d[x["f"]]`·`d.get(x["f"])`·`set(x["f"] for …)`·`{"id": x["f"]}`, 필드·파일·행 표, `dict_keyed_by_record_field` info, 2026-11-28), 좋은 패턴(건수 대조·태그 집합) | E·R(레코드 필드 키) |
| [`baseline_check.py sums`](docs/baseline_check.md) | `SHA256SUMS` 목록: 항목 ↔ 실제 해시(줄바꿈만 다름 표시), 목록 밖 파일, CRLF 줄(떼고 읽되 보고)·BOM·중복·형식 오류·빈 목록, 목록과 항목의 git 추적(색인 또는 `--rev` 커밋)·무시 규칙(2026-11-17). 항목 경로 기준 `--base sums-dir`(기본)·`repo-root`, 항목이 모두 없으면 다른 기준 힌트 `sums_base_hint`(2026-11-21). 폴더를 주면 그 안의 `SHA256SUMS`(2026-11-25) | I |
| [`baseline_check.py write-sums`](docs/baseline_check.md) | 폴더 파일의 `SHA256SUMS`를 **쓴다**: `<sha256>  <name>` LF·BOM 없음·이름 순·`/` 이름·자기 자신 제외, `--recursive`·`--exclude`. 같은 내용이면 그대로(0), 다르면 항목 차이 보고·안 씀(2), `--force` 때만 덮어씀, `--dry-run`(2026-11-24). 하위 폴더(캐시 폴더 말고)가 있으면 `--recursive`나 `--top-only`를 꼭 줘야 하고, 없으면 안 쓰고 빠질 폴더 이름·파일 수를 내고 종료 1(`refused_subfolders`, `--dry-run`도 같음, 2026-11-28). `--plan <json>`: 폴더·방식·`force`·순서를 담은 계획을 먼저 모두 검사하고 차례로 쓰며 폴더마다 `sums` 검증, `last: true`(감사 폴더)는 맨 뒤, 하나라도 실패하면 뒤 폴더는 `not_run`(2026-11-28, T20) | I |
| [`baseline_check.py identity`](docs/baseline_check.md) | 기준선 폴더의 `*identity*.json` 안 모든 `"git"` 블록을 본다(2026-11-17). 볼 것: `head` ↔ `--expect-commit`(없으면 모두 같은지), `is_clean`, 선택으로 기준 커밋이 고친 파일의 mtime이 커밋 뒤·실행 전인지. 빈 head, 전체 커밋이 아닌 head, git 실패 표지는 error다(2026-11-21) | I |
| [`baseline_check.py blobs`](docs/baseline_check.md) | 여러 파일의 커밋별 blob을 `git cat-file --batch-check` 프로세스 하나로 대조(`--rev` 둘 이상): `same`·`differs`·`missing`·`absent`·`not_a_file`, 파일 내용은 읽지 않음(2026-11-28, 판 8 반복문 `git rev-parse` Suspended 대체) | I |
| [`ref_check.py`](docs/ref_check.md) | 명세 md의 백틱 경로·파일 이름을 `--rev`(기본 HEAD) 트리에서 찾는다(루트·문서 폴더·경로 꼬리·이름·폴더·글롭). 없으면 이름 줄기가 비슷한 추적 파일 후보, 작업 트리에만 있으면 따로 표시(2026-11-17). 작업 트리 판별은 색인 + 미추적·무시 안 된 파일 전체에서 같은 순서로 찾는다(새 미추적 폴더 안 맨 이름, 2026-11-24). `--exclude`(접두·글롭, 반복)로 블라인드 폴더를 열거·stat·읽기 전에 빼고 출력(후보·건수)에도 남기지 않는다(2026-11-25). `--base-dir`(표의 기준 폴더로 `../` 풀기), `--rev` 여러 개(다른 브랜치에만 있는 코드 = `ref_other_rev`), `커밋:경로` 인용을 git 객체로 확인·blob sha256(2026-11-26) | R(참조 경로) |
| [`junit_skips.py`](docs/junit_skips.md) | JUnit XML(pytest `--junitxml`)의 건너뛴 시험과 사유, `--critical` 패턴에 걸리는 건너뜀 = 미실행, 그 패턴의 시험이 아예 없음, 실패·오류, 시험 0개(2026-11-17), 예상 실패(xfail, warning)·strict XPASS(error)를 건너뜀과 따로 셈(2026-11-20) | E |
| [`junit_compare.py`](docs/junit_compare.md) | JUnit XML 두 개 비교: 상태가 바뀐 시험(`A -> B` 전이별 수)·한쪽에만 있는 시험·상태별 수, `--filter`(classname 정규식)·`--strip-prefix`(두 실행의 루트가 달라도 키를 맞춤), 바뀐 시험 파일만 다시 돌리는 pytest 명령 출력(실행 안 함). 이름과 상태만(2026-11-28, 판 8 즉석 스크립트 2개 대체) | E |
| [`record_check.py identity`](docs/record_check.md) | 결과 레코드의 필수 정체성 필드, 균일해야 할 필드(태그·설정·커밋)의 고유값, 건수, 허용 태그, 첫·끝 키 차이, json 파일 메타, npz 키. `--unique`·`--expect-distinct`로 판정 reference의 키 유일성·서로 다른 키 수 자기 대조(2026-11-28). `--list-key lines`로 json dict 안 목록을 레코드로 읽고, `--hide-keys`로 겹친 키를 `#n`으로만 표시(2026-11-28) | I·R(`--unique`) |
| [`record_check.py recount`](docs/record_check.md) | `--where`로 고른 레코드의 건수·값별 건수·min/max/mean 독립 재집계와 판정서 값 대조. 빈 선택은 오류 | C |
| [`step_check.py`](docs/step_check.md) | 실행 단계 `<runs>\<step>.done`·`<folder>\step_record.json`을 기대 커밋과 대조: `exit_code` 0(정수), `commit`, `codes.identity_start`·`identity_end`의 head·`is_clean`·`src_tree`(두 끝 같음, `--expect-src-tree`), `folder`가 runs 안 `<step>_a<N>`이고 `step_record.json`이 `.done`과 바이트 같음, `previous_attempts`(목록·`--max-previous`), 시각 순서, `--require-steps`. `--form step_ed9`(2026-11-29): 판 9 `step_ed9.ps1`·`common_r79_ed9.ps1` `.done` 꼴(`step_record.json`·`src_tree`·`previous_attempts` 없음 허용, `identity_start` ≤ `started` 순서). JSON만 읽고 판정·러너 코드를 import하지 않는다(2026-11-28, T18) | I |
| [`keyfile_census.py`](docs/keyfile_census.md) | 봉인 키 json의 배치 구성식(`--batch v0=v0_pair.job+aa_order[0]`)별 job 수·설정 이름 분포·서로 다른 job 수·배치 안 반복·배치 사이 같은 job·job 안 실행 키(`mask`·`t4h_dir`), `--expect`·`--allowed-settings`. job 값은 내지 않는다(2026-11-28, T19 b) | I |
| [`output_count.py`](docs/output_count.md) | 판정 직후: 판정 출력 json의 지정 키(`slot_layers`·`aa_pairs`)의 항목 수 ↔ 키 파일 레코드 수(`--keys --list-key`), 센 단위 수(`--sum n_before_merge`)가 레코드·항목 수를 넘지 않는지, `--diagnose`로 기준의 서로 다른 값 수. 수만 출력(2026-11-28, 판 8 5단계 291 ↔ 339) | C |
| [`replay_recount.py`](docs/replay_recount.md) | 재생 jsonl(여러 부분 합침)을 저장 원본 jsonl과 키로 이어 (a) 선택 규칙(`r4+N` 등) 일치, (b) 재생 해시 ↔ 저장 해시 사본 ↔ 원본 해시, (c) 판별 조건 줄 수(`k1.would_block_any` 등) 재집계 | I·C |
| [`timeline.py`](docs/timeline.md) | 규칙·개정판 봉인 시각(`.sha256`·git 첫 커밋·머리 날짜) ↔ 결과 최초 시각(레코드·csv 열 시각 필드·git·mtime, 근거 표시). 결과 jsonl·json·npz·csv·md·txt, `--repo` 기준 경로·글롭 | T |
| [`judgement_checklist.py`](docs/judgement_checklist.md) | 규칙 원판·덧붙임 판의 "판정서에 적을 것"·"판정서에 적는다/싣는다/보인다/공개한다"·공개·사후 관찰 지시와 `[참고] 사전 예측 P-n` 줄(대조 의무)을 항목으로 뽑아, 항목마다 핵심 토큰(해시 접두·항목 기호·수치·시각·코드·따옴표 구절, 예측은 P-n + 맞음·틀림)이 판정서에 있는지 대조(found/missing/ambiguous, 근거 `path:line`). 토큰 없는 지시는 바로 앞 목록의 토큰을 빌린다(2026-11-16). 판정 뒤에 쓴다 | 판정서 |
| [`ps1_lint.py`](docs/ps1_lint.md) | PowerShell 실행 스크립트 정적 검사(실행하지 않음, PowerShell AST, 없으면 정규식): 앞서 대입한 변수를 대소문자만 다른 이름으로 `foreach`·대입에서 다시 씀(`$Grid` ← `foreach ($grid …)`), `Tee-Object` + 값 `return` 함수(뒤 단계 `Out-Host`·`Out-Null`·`$null =`이면 잡힘, 2026-11-24), 남은 자리표시(`*_FULL_HASH`·`{NAME}`·`<NAME>`), `-NoExit`(2026-11-16). `--allow`는 `placeholder_scan`과 같은 뜻(`NAME`·`<NAME>`·`{NAME}`)이고 허용 자리만 남으면 종료 0(`placeholder_allowed` info, 2026-11-22) | E·I |
| [`handoff_leak.py`](docs/handoff_leak.md) | 넘김 파일에서 이름 사전 JSON(파일·줄기·상수·하위 명령·폴더·브랜치)의 이름을 단어 경계·최소 길이로 찾아 파일별 누설 줄을 내고, 선택으로 표지 사이 블록(`<!-- 라벨 시작 -->`~`끝 -->`)의 원시 바이트 sha256을 파일끼리·기대값과 대조(2026-11-16). `build-names`는 사전을 만든다(아래 `handoff_names.py`, 2026-11-24). 누설 이름이 공유 문서 옆 같은 줄기 명세·정오에도 있으면 `also_in_sibling_specs`·`name_in_sibling_spec` 경고, `--shared`·`--shared-siblings`(2026-11-26) | 두 경로 독립 |
| [`handoff_names.py`](docs/handoff_leak.md) | 넘김 전 이름 사전 생성(**쓴다**): `--py`(전체)·`--py-added --diff BASE HEAD`(더해진 줄만) .py를 `ast`로 읽어 함수·클래스·모듈 상수(튜플 대입 포함)·식별자형 문자열·argparse 하위 명령·파일 이름/줄기, `--merge` 옛 사전·`--extra`, `--shared` 넘김에 이미 있는 이름과 짧은 이름 제외, 메타는 dict `meta`(2026-11-24). 남긴 이름이 공유 문서 옆 명세·정오에 있으면 `meta.also_in_sibling_specs`·경고 줄, `--shared-siblings`면 그 문서도 공유로(2026-11-26) | 두 경로 독립 |
| [`blind_guard.py`](docs/blind_guard.md) | **Claude Code PreToolUse 훅**: 프로젝트 `.claude\blind_paths.json`의 블라인드 경로(worktree 사본 포함)를 Read·Grep·Glob 대상으로 쓰거나, 그 상위 폴더(저장소·worktree 루트 포함)를 허용 확장자로 좁히지 않고 Grep·Glob 범위로 쓰거나, Bash·PowerShell 명령에 블라인드 경로 조각·상위 폴더 넓은 목록(`git ls-files`·`rg`·`grep -r`·`Get-ChildItem -Recurse` 등)이 있으면 종료 2로 막는다. 제외 인자 안의 경로는 통과. 훅 자체 오류는 경고만·종료 0(2026-11-26) | 블라인드 |
| [`transcript_scope.py`](docs/transcript_scope.md) | Claude 세션 transcript(subagent `agent-*.jsonl`)의 도구 호출을 블라인드 목록(`blind_paths.json`)과 대조: 블라인드 경로를 연 Read, 블라인드 경로·그 상위 폴더·worktree 루트를 범위로 쓴 Grep·Glob, 상위 폴더를 훑는 셸 목록(비재귀 포함, 한 명령 안 리터럴 변수 `$r = "…"` 풀어 읽음), Bash 파이프·`run_in_background`. 에이전트·시각·도구·범위 표, `--watch`로 코드 폴더 전체 검색도 참고로(2026-11-26). 훅 차단 사건(지금 목록과 무관)과 Bash 파이프를 메인·서브에이전트로 나눠 세고(시각·행위자·명령 앞 80자), `--with-main`으로 `<세션>.jsonl`도 읽음(2026-11-28). `--summary-by-agent`: 에이전트·구간(처음 지시, SendMessage로 이어진 구간마다)별 첫·끝 호출 시각, 도구별 호출 수, `--category NAME=REGEX` 범주(판정 출력·jsonl·스텝 로그·판정 도구 import 등)별 건수와 입력에서 맞은 낱말, Write·Edit 대상. 도구 결과는 읽지 않는다(2026-11-28, T19 a) | 블라인드 |
| [`rule_anchor.py`](docs/rule_anchor.md) | transcript에서 규칙 표지(`P8-14`)가 든 문장(문단)이 처음 나온 시각 ↔ 원자료 폴더 첫 mtime, 그 뒤 다른 문구의 낱말 단위 차이. 규칙 문장이 원자료보다 늦으면 종료 1(2026-11-26) | T |
| [`worktree_locks.py`](docs/worktree_locks.md) | `git worktree list --porcelain`의 `locked <사유>`에서 7자 이상 hex 토큰을 뽑아, 그 worktree HEAD의 접두가 하나도 없으면 `lock_reason_stale`(git 메타만, 2026-11-26) | I |
| [`pair_recount.py`](docs/pair_recount.md) | 판정 줄·기준 줄을 설정 파일의 키(행·위상)로 짝지어 항목별 관문 단위 새 실패·기준선 짝 제외 관문 단위·항목 절대·항목 상대(새)·기준선·판정 불가를 세고, 판정 json의 값·집합과 대조(차이 집합). 키 없음은 판정 불가(통과 아님)(2026-11-24) | C |
| [`setting_coverage.py`](docs/setting_coverage.md) | 이번 판 설정 목록(`--settings-from run_v5.py:ED8_SETTINGS`, 정적 평가 또는 `--settings`)과 판정 경로 모듈(+ `--follow-imports N`)을 `ast`로만 읽어(import·실행 없음) (a) 여러 판을 모으는 설정 튜플·집합·리스트·dict 키에 이전 판 이름은 있고 이번 판 대응 이름(`--map` 또는 한 글자 차이)이 없는 곳(파일·줄·변수), (b) 이번 판 설정마다 든 컬렉션과 역할(`--role 이름=변수정규식`), (c) 어디에도 없거나 역할이 없거나 두 역할에 겹친 설정. `모듈.NAME = …` 패치와 `from x import NAME` 복사 이름도 본다(2026-11-28, 판 8 D-1) | E |
| [`log_errors.py`](docs/log_errors.md) | 러너 로그 폴더의 단계 로그(`**/*.log`)에서 `errors N`(N > 0)을 찾는다. 단계별 마지막·최대 N, 같은 이름 `.done`의 `exit=` 함께 표시(2026-11-11) | E·I |
| [`placeholder_scan.py`](docs/placeholder_scan.md) | json·md 글롭에서 채워지지 않은 `{NAME}` 자리표시(기본 `\{[A-Z][A-Z0-9_]*\}`, 숫자 포함)를 찾는다. json은 그 문자열의 JSON 경로도 표시, `--allow`로 템플릿 자리(info) 지정(2026-11-11). `--pattern-set angle|both`로 `<name>` 자리(`<prelaunch>`·`<judge_sha256 of P-1a>`·`<실행 커밋>`)도 찾고, md 코드 밖의 배치용 HTML(`<br>` 등)과 자동 링크는 건너뛴다(2026-11-21). md 산문의 `$…$` 수식(`$N_{B}$`)은 기본으로 건너뛰고(`--scan-math`로 끔), `--skip-inline-code`면 백틱 안(사건 틀 `<leg>`)도 건너뛴다(2026-11-24). 이름에 붙은 `<…>`(`VBM<key>`, 앞 글자가 ASCII 영숫자)는 기본으로 건너뛴다(`attached`, `--scan-attached`로 끔, 2026-11-25) | I |
| [`key_presence.py`](docs/key_presence.md) | jsonl 줄·json `results[]`(또는 `--list-key`) 행마다 필수 키(점 경로)가 있는지만 센다: 키별 있음·없음·null/전체 행, `--where`로 행 거르기. `--npz-dir`·`--array`이면 폴더의 `.npz`마다 판정이 읽을 배열이 있는지(zip 항목 이름만, 빈 폴더 → 2). **값은 읽어 쓰지 않는다(판정 결과 블라인드)**(2026-11-21). `--absent-key error`: 있으면 안 되는 키가 있는 줄 수(`forbidden_key_present`, null도 있음, 2026-11-28, T19 c) | I |
| [`threshold_boundary.py`](docs/threshold_boundary.md) | 점수를 반올림해 저장한 결과 CSV에서 문턱 경계 행(\|표기값 − 문턱\| ≤ ½ulp, 자릿수는 지정 또는 파일별 추정)을 세고, 판정 단위(`--group-by` 열·`@file`)별 통과 수를 표기값 기준·모호 제외·모호 포함으로 낸다(2026-11-15) | C |
| [`missing_scan.py`](docs/missing_scan.md) | 판정 출력 JSON 폴더에서 판정 불가·계산 불가로 표시된 행(실행 쪽 행·키를 못 찾은 입력 결측 등)의 **이름만** 뽑는다. 키(`missing_inputs`)·사유 정규식·수치 조건(`runner_rows_found == 0`) 규칙을 인자로, 프로젝트 프리셋 `v5-resume-4368`(436.8 rev23 R23-3). 등급·수치는 싣지 않는다(2026-11-15) | E |
| [`worktree_tests.py`](docs/worktree_tests.md) | worktree 시험 파일을 scratch에 복사해 `__file__`은 원본 경로로 고정하고 저장 자료 경로(`07_results` 등)만 메인 checkout으로 바꿔, worktree 코드로 pytest를 돌린다. 결과(JUnit, skip = warning), `--probe-module`이 worktree에서 import됐는지(xdist 작업자마다), 원본 불변을 보고하고 복사본을 지운다. **verif에서 유일하게 코드를 실행하는 도구**(2026-11-22). `--out`(또는 `--progress`)을 주면 실행 중 진행 파일 `progress.json`(결과 값 없음, 2026-11-25). Hypothesis DB는 실행 폴더로, 실행 전후 worktree `git status --porcelain --ignored` 줄 수(늘면 warning), `--remove-new-pycache`(2026-11-28) | E |
| [`run_index.py`](docs/run_index.md) | 실행 결과 색인(**쓴다**: `build --out` 새 jsonl 하나). `build`: 메인 checkout과 `--include-worktrees`의 모든 worktree에서 `07_results`(`--subdir`)의 `result.json`·`batch.json` 메타데이터만(케이스·제어기 태그·커밋·mass_scale·경사 입력, 결과 값 없음, `--exclude`로 블라인드 폴더를 열기 전에 뺌) + 경로·checkout·git 추적/무시·수정 시각. `find`: 토큰(케이스·batch 폴더 낱말)·제어기·날짜로 찾기. `orphans`: provenance·meta JSON이 가리키는 경로가 worktree·git 무시 경로에만 있거나 없으면 목록·종료 1(2026-11-24) | I |
| `smoke.py` | 의존성 버전 + 도구(seal_check·gate_scan·record_check 2종·timeline·replay_recount·log_errors·placeholder_scan·threshold_boundary·missing_scan·ps1_lint(정규식 파서)·handoff_leak·baseline_check 2종·ref_check(`--no-git`)·junit_skips) 1회 실행 + gate_scan 키 기본값 표본·junit_skips xfail 표본(이 둘은 분류가 요약에 있는지도 본다, 2026-11-20) + placeholder_scan `--pattern-set angle`·key_presence 2회(모두 있음·키 없음)·baseline_check sums `--base repo-root`와 기본 기준 힌트·gate_scan 기준 폴더 없는 레코드 경로(분류 확인 포함, 2026-11-21), worktree_tests(2026-11-22), setting_coverage 모음 튜플 표본(분류 `previous_without_current`)·baseline_check write-sums 하위 폴더 선택 없음(`action: refused_subfolders`, 2026-11-28), junit_compare(바뀐 시험 2)·record_check `--unique`(`key_duplicate`)·baseline_check blobs(git 픽스처, `blob_differs`; git이 없으면 건너뜀)(2026-11-28), record_check `--list-key`(`key_duplicate`, 레코드 3·키 2)·gate_scan 레코드 필드 키(`dict_keyed_by_record_field`, info라 종료 0)·output_count(`item_count_mismatch`, 항목 2 ↔ 레코드 3)(2026-11-28, T14·T15), step_check(단계 1·`steps_ok` 1)·keyfile_census(배치 2, 서로 다른 job 6)·key_presence `--absent-key`(`forbidden_key_present`)·transcript_scope `--summary-by-agent`(구간 2·이어진 에이전트 1)·write-sums `--plan`(폴더 2 작성·검증 2)(2026-11-28, T18~T20), `blind_guard --selftest`(사례 전부 통과·`failed` 비어 있음)·handoff_names(소스 1·이름 5, 사전은 smoke 임시 폴더에 씀)·judgement_checklist(항목 1 found)·pair_recount(짝 1, `value_match`)·rule_anchor(`rule_before_raw`)·run_index build·find(git 픽스처의 미추적 `07_results` 케이스 1, 색인은 임시 폴더)·worktree_locks(HEAD 접두로 잠근 worktree 1·`stale` 0)(2026-11-28, 감사 2_verif_stats; run_index 둘과 worktree_locks는 git이 없으면 건너뜀), JSON 한 개 출력(마지막 키 `"status"`). 모든 실행은 임시 폴더(smoke 폴더와 selftest 자신의 `blind_guard_*`)에만 쓰고 끝에 지운다 | — |

공용 모듈: `_cli.py`(종료 코드·출력 규약, `tools/paper/_cli.py`에서 복사(2026-11-08, docstring 표기. 그때 integrity 판도 paper와 본문이 같았다)하고 끝줄 JSON 첫 키 `status`를 더했다. integrity가 2026-11-28 이 `status`를 들여와 지금 가장 가까운 것은 integrity 판(5줄, paper와는 27줄)),
`_findings.py`(심각도·발견 사항·보고서 쓰기, integrity에서 복사. 2026-11-28 두 폴더가 `--fail-on` help 수정을 따로 넣어 그 주석과 docstring이 달라 지금 integrity와 10줄, 고치기 전 integrity 판과 같은 terramechanics와 9줄 다르다),
`_files.py`(파일 수집·바이트 사실·`--out` 위치 검사. 이 폴더 원본 — terramechanics 판이 여기서 `--out` 위치 검사 부분만 떼어 갔다), `_git.py`(읽기 전용 git 조회), `_no_git.py`(공통 인자 `--no-git`: `add_no_git_argument`·`require_git`, verif 전용, 2026-11-28), `_rules.py`(판 수집·`.sha256` 파싱·해시),
`_records.py`(jsonl·json·npz 로더, 점 경로 `a.b.c`, `--sample`), `_directives.py`(규칙 문서의 판정서 지시·토큰 추출, `judgement_checklist`용),
`_ps1_facts.py`(PowerShell 스크립트 사실: AST 실행기와 정규식 대체 추출기, `ps1_lint`용), `_ps1_ast.ps1`(pwsh가 실행하는 AST 추출 도우미, 읽기만 하고 JSON을 stdout에 쓴다),
`_selection_flow.py`(함수 범위의 선택·집계·0건 처리·판정 분기, `gate_scan`의 `empty_selection_sum_pass`용), `_absence_flow.py`(키가 모두 없을 때의 추상 평가와 판정 방향, `gate_scan`의 `missing_key_default_pass`용, 2026-11-20), `_sums.py`(`SHA256SUMS` 파서: GNU·`*`·BSD 형식, CRLF 줄 수), `_tracking.py`(인용 파일의 git 추적·무시 규칙과 `cited_*` 발견, `seal_check`·`baseline_check`용) — 2026-11-17. `_row_paths.py`(레코드 값이 기준 폴더 없이 경로로 열리는 곳, `gate_scan`의 `row_value_path_no_base`용, 2026-11-21). `_hashrefs.py`(봉인 파일 밖 해시 참조: 코드 상수 `--const`와 문서 인용 해시 `--quoted` 해석, `seal_check`용). `_slots.py`(자리 이름: `MASK`·`{MASK}`·`<MASK>` → `MASK`, `placeholder_scan`·`ps1_lint`의 `--allow` 공용, 2026-11-22). `_source_rebase.py`(복사한 시험 소스의 `__file__` 고정·데이터 경로 감싸기, 바이트 위치 편집이라 줄 번호 유지), `_wt_probe.py`(`worktree_tests`가 실행 폴더에 복사해 `-p _wt_probe`로 싣는 pytest 플러그인: `rebase_data`·probe 기록, 표준 라이브러리만) — 2026-11-22. `_sums_write.py`(`write-sums`의 목록 만들기·기존 목록 차이·새 파일 쓰기/임시 파일 교체), `_pair_model.py`(`pair_recount`의 설정·짝·관문 셈), `_run_records.py`(`run_index`의 checkout 걷기·`--exclude`·스키마별 메타데이터 추출) — 2026-11-24. `_exclude.py`(`ref_check --exclude`의 접두·글롭 규칙(문자열 비교만, 디스크를 보지 않음)과 제외 폴더를 열기 전에 자르는 글롭 걷기, `_files.expand_file_patterns`의 선택 인자) — 2026-11-25. `_sibling_specs.py`(공유 문서의 이름 줄기·같은 폴더 명세·정오 찾기, 단어 경계 이름 대조, `handoff_leak`·`handoff_names`용), `_blind_rules.py`(블라인드 목록 읽기·경로 정규화·경로 관계(안·상위·무관), 디스크를 보지 않음), `_blind_shell.py`(명령 문자열 낱말 나누기·블라인드 조각·넓은 목록 판별), `_blind_selftest.py`(`blind_guard --selftest`와 pytest가 함께 쓰는 사례 표) — 2026-11-26. `_transcripts.py`(Claude transcript 읽기: `user`·`assistant` 기록만, 도구 호출은 id로 한 번, 결과의 `is_error`·훅 차단 표지, 에이전트 `agentType`(`.meta.json`), 기간·에이전트 거르기, `transcript_scope`·`rule_anchor`용) — 2026-11-26. `_static_names.py`(모듈을 import하지 않고 `ast`로 읽어 최상위 상수의 정적 값 — 문자열 튜플·dict 키·컴프리헨션·f-string·`*`/`**`·`from x import`·`alias.NAME` — 을 구함, `setting_coverage`용) — 2026-11-28. `_blobs.py`(`baseline_check blobs`의 경로 정리·`<rev>:<path>` 명세·상태; git 호출은 `_git.GitQueries.batch_check`), `_wt_status.py`(`worktree_tests`의 실행 전후 `git status --porcelain --ignored -z` 비교·새 `__pycache__` 정리) — 2026-11-28. `_record_keys.py`(레코드 필드를 사전·집합 키로 쓰는 곳, `gate_scan`의 `dict_keyed_by_record_field`용; 레코드 값 판별은 `_row_paths.RowPathAnalysis`를 그대로 씀) — 2026-11-28. `_scope_summary.py`(`transcript_scope --summary-by-agent`의 범주 규칙·호출 입력 글자·에이전트·구간 묶기; 구간은 `_transcripts.read_segments`(`promptId`)) — 2026-11-28. 같은 날 `_blind_rules.entry_from_text`·`logical_paths`, `_blind_shell.command_values`·`wrapped_command`를 공개 이름으로 바꿨다(동작 같음, `transcript_scope`가 함께 쓴다).

## 환경

- 인터프리터: `C:\ProgramData\miniforge3\envs\python-dev\python.exe` (Python 3.13). **항상 `-I -B`로 실행**하고, PATH의 `python`과 `conda run`은 쓰지 않는다.
- 의존성: 표준 라이브러리 + numpy 2.5.3(npz 헤더 읽기에만, 없으면 npz를 건너뛰고 `npz_keys` info로 남김). numpy 선형대수를 쓰지 않지만 python-dev 관례대로 `MKL_THREADING_LAYER=TBB`를 붙여도 된다.
- git: 선택. 조회 명령만 부른다(`GIT_OPTIONAL_LOCKS=0`, 표준 입력은 빈 파이프 — `check-ignore --stdin`과 `cat-file --batch-check`만 경로·명세를 표준 입력으로 넘긴다): `rev-parse`, `check-attr -z`, `ls-files`(`--eol`, 추적 여부; `-z --cached --others --exclude-standard`, 2026-11-24), `ls-tree -r --name-only`(`--rev` 커밋 트리), `check-ignore -v -z --no-index --stdin`, `log`(`-1 --format=%cI` 시각, `-1 --format=%P` 부모 커밋), `diff-tree --name-only`(첫 부모와 두 트리 비교, 2026-11-23), `diff -U0 --no-color`(`handoff_names --py-added`의 더해진 줄, 2026-11-24), `hash-object`(`-w` 없음: 객체를 쓰지 않는다), `config --get`, `worktree list --porcelain`(`run_index`, 2026-11-24; `worktree_locks`, 2026-11-26), `cat-file -t`·`cat-file blob`(`ref_check`의 `커밋:경로` 인용, 2026-11-26), `cat-file --batch-check`(`baseline_check blobs`, 명세 전부를 git 프로세스 하나에, 2026-11-28), `status --porcelain --ignored -z`(`worktree_tests`의 실행 전후 worktree 상태, `_wt_status.py`, 2026-11-28). `transcript_scope`·`rule_anchor`는 git을 부르지 않는다. `blind_guard`는 git을 부르지 않는다. `--no-git`이면 git 자식 프로세스를 하나도 띄우지 않는다(git이 있어야 하는 일은 종료 2, 위 `공통 규약`; `worktree_tests`의 pytest와 `ps1_lint`의 pwsh는 git이 아니라 그대로 띄운다). 쓰는 git 명령은 `smoke.py`의 픽스처 만들기뿐이다(자기 임시 폴더 안에서 `init`·`add`·`commit`·`worktree add`·`worktree lock`).
- PowerShell(`ps1_lint`만, 선택): PATH의 `pwsh`(7.x, 2026-11-16 확인: Store판 `WindowsApps\…\pwsh.exe`), 없으면 `powershell`(5.1), 또는 `--pwsh PATH`. `pwsh -NoProfile -NonInteractive -ExecutionPolicy Bypass -File _ps1_ast.ps1 <파일…>`로 **한 번** 띄운다(`Bypass`는 그 자식 프로세스에만 적용, 시스템 정책은 바꾸지 않는다). 대상 스크립트는 `Parser::ParseInput`으로 구문만 읽고 실행하지 않는다. 4파일 약 0.7 s.
- `-I`는 스크립트 폴더를 `sys.path`에 넣지 않으므로 각 CLI가 첫머리에서 자기 폴더를 넣는다. stdout/stderr는 UTF-8로 재설정한다.

```powershell
$py = "C:\ProgramData\miniforge3\envs\python-dev\python.exe"
$tools = "C:\Users\jinbeom\.claude\tools\verif"
$scratch = "<scratchpad>\verif"
```

## 공통 규약

- **입력 파일은 절대 쓰지 않는다.** `--out`이 입력 파일과 같거나 **입력 파일의 폴더(또는 입력으로 준 폴더) 안**이면 종료 코드 2로 거부한다. `--out`은 scratchpad에만 둔다. 거부 메시지는 대안(입력이 없는 폴더 — scratchpad 하위 폴더나 새 형제 폴더 `<근거>\<이름>_leak\` — 에 쓰고 필요하면 옮긴다)을 함께 적는다(2026-11-24).
- 보고서 말고 산출물을 쓰는 도구는 셋이다(2026-11-24, `worktree_tests`의 scratch 복사본은 따로): `baseline_check.py write-sums`(지정 폴더의 목록 파일 하나), `handoff_names.py`(`--out` 새 사전 파일 하나), `run_index.py build`(`--out` 색인 jsonl 하나, `--root` 밖에만). 모두 기존 파일을 말없이 바꾸지 않는다(`write-sums`·`run_index build`는 `--force`가 있을 때만, `handoff_names`는 덮어쓰기 없음).
- `SHA256SUMS`를 쓰는 도구는 둘이고 코드가 따로 있다(합치지 않음, 2026-11-28 사용자 결정): verif `baseline_check.py write-sums`(`_sums_write.py`)와 monitor `handback_save.py --sums`(자체 구현). 줄 꼴(`<sha256>  <이름>` LF, BOM 없음, 이름 순, 목록 자신 제외)은 같지만 두 가지가 다르다.

  | | `baseline_check.py write-sums` | `handback_save.py --sums` |
  |---|---|---|
  | `--exclude`로 뺀 파일 | 목록에 없다(옵션을 줄 때마다 뺀다) | 옛 목록의 제외를 **보존하지 않는다** — 다시 쓰면서 그 파일이 들어간다(끝줄 `added`로 확인) |
  | 목록 꼴(재귀 여부) | 옛 목록을 보지 않는다. `--recursive`·`--top-only`로 정하고, 캐시 아닌 하위 폴더가 있는데 둘 다 없으면 안 쓴다(`refused_subfolders`, 종료 1) | 옛 목록이 하위 폴더 파일(`a/b`)을 적었으면 **옛 꼴을 따라** 재귀로 쓴다. 옛 목록이 최상위만이고 하위 폴더가 있으면 둘 중 하나를 요구한다(종료 2) |
  | 다른 목록이 있을 때 | 차이만 보고하고 안 쓴다(종료 2), `--force` 때만 교체 | `--force`처럼 교체한다(`replaced`) |

  `--exclude`로 만든 근거 목록 폴더에 hand-back을 저장할 때는 `handback_save --sums` 대신 저장 뒤 `write-sums <폴더> --exclude … --force`(같은 옵션)로 다시 쓰고 `sums <폴더>`로 검증한다. 자세한 동작은 [`docs/baseline_check.md`](docs/baseline_check.md)와 monitor README의 `--sums` 절.
- **`--no-git`은 모든 도구가 받는다**(2026-11-28, `_no_git.py`). 감사 명령은 여러 도구에 같은 인자를 붙이는데, 받지 않는 도구는 일을 시작하기 전에 종료 2(`unrecognized arguments`)로 끝났다(log_errors에서 발견, `--help` 전수 조사로 27개 파서가 더 있었다). 하위 명령이 있는 도구(`baseline_check`·`record_check`·`run_index`)는 하위 명령 앞·뒤 어디에 줘도 된다. 동작은 셋으로 나뉜다.
  - git을 부르지 않는 도구·하위 명령: 받기만 하고 아무 일도 하지 않는다(help 문구 "accepted for the shared verif contract; this tool never starts git"). gate_scan·handoff_leak·judgement_checklist·junit_compare·junit_skips·key_presence·keyfile_census·log_errors·missing_scan·output_count·pair_recount·placeholder_scan·ps1_lint·replay_recount·record_check·rule_anchor·setting_coverage·step_check·threshold_boundary·transcript_scope, `baseline_check write-sums`, `run_index find`.
  - git을 쓰지만 없어도 되는 곳: git 자식 프로세스를 띄우지 않는다. seal_check·timeline·ref_check·`baseline_check sums`·`identity`(예전부터), `run_index build`(메인 checkout만, `tracked`·`gitignored` `null`, 머리 줄 `git` = `--no-git`), `handoff_names --py`, `worktree_tests`(실행 전후 `git status` 비교를 건너뛰고 info `worktree_status_unknown`).
  - git이 있어야 하는 일: 종료 2(`… needs git (drop --no-git)`, 조용히 통과하지 않는다). `baseline_check blobs`, `worktree_locks`, `run_index orphans`(종료 0 = "모든 참조가 추적됨"이라 git 없이는 판단할 수 없다), `run_index build --include-worktrees`, `handoff_names --py-added`, `worktree_tests --remove-new-pycache`.
  - 계약 밖: `smoke.py`(인자를 받지 않는 시험 실행기)와 `blind_guard.py`(stdin을 읽는 훅, 수동 모드 `--explain`·`--selftest`만). `test_no_git_contract.py`가 모든 공개 스크립트의 파서·하위 명령 파서에 `--no-git`이 있는지 보고, 이 둘에 파서가 생기면 실패한다.
- `--out` 없이 실행하면 전체 보고서를 stdout에 출력한다. `--out`을 주면 UTF-8 파일로 쓰고 stdout에는 경로만 출력한다.
- `--format md|json`(기본 md, 한국어 표제·영어 JSON 키). stdout **마지막 줄은 항상 JSON 한 줄**이고 첫 키가 `status`다(`ok`·`findings`·`input_error`·`internal_error`, 종료 코드 0·1·2·3과 같은 뜻, 2026-11-08 추가). 이어서 `ok`, `exit_code`, `tool`, `command`, `error`, `warning`, `info`, `categories`, 도구별 건수. 입력 오류·내부 오류 때는 `status`, `ok`, `exit_code`, `error`(메시지)만 있다.
- 한글·공백 경로, CRLF/LF, UTF-8 BOM 입력을 받는다(UTF-8 → cp949 → 대체 문자 순으로 해독).
- 폴더 입력(`--code`, `gate_scan`)은 `*.py`를 재귀로 찾는다(`_files.collect_python_files`). 준 폴더 기준 상대 경로의 조각(대소문자 무시) 중 하나가 `SKIPPED_DIR_NAMES`(`__pycache__`, `.git`, `.venv`, `venv`, `node_modules`, `.mypy_cache`)이면 건너뛴다. `.claude\worktrees`는 이 목록에 없고, 이어진 두 조각이 `.claude`·`worktrees`인 경로를 `_is_inside_worktrees`가 따로 골라 건너뛴다(그래서 준 폴더가 이미 worktree 안이면 그 아래는 건너뛰지 않는다).

### 종료 코드

| 코드 | 의미 |
|---|---|
| 0 | `--fail-on` 수준 이상의 발견 없음 |
| 1 | 발견 있음. 기본 `--fail-on warning`(error·warning이면 1). `--fail-on error`면 error만. `--help`의 "(default: …)"는 도구가 `set_defaults`로 바꾼 실제 기본값을 따라간다(2026-11-28) |
| 2 | 입력 오류: 경로 없음, 지원하지 않는 형식, 잘못된 인자·정규식·`--expect` 라벨, `--out` 위치 |
| 3 | 내부 오류(버그) — traceback은 stderr |

info는 종료 코드에 영향을 주지 않는다.

### 발견 사항 JSON

`findings[]`: `severity`(`error`/`warning`/`info`), `category`, `file`(절대 경로), `line`(1부터, 0은 파일 전체), `message`, `target`(판 이름·필드·`module:function` 등). `gate_scan`은 `function`, `source`(그 줄 코드 앞부분)를 더한다.

## 도구별 문서

도구별 사용법·분류표·JSON 키·실데이터 확인은 `docs\<도구>.md`에 있다(2026-11-28, README가 Read 한도 256 KB를 넘어 나눴다. 내용은 줄이거나 바꾸지 않고 옮겼다). 위 표의 스크립트 이름도 같은 문서로 이어진다.

| 문서 | 다루는 도구 | 축 |
|---|---|---|
| [`docs/seal_check.md`](docs/seal_check.md) | `seal_check.py` | S |
| [`docs/gate_scan.md`](docs/gate_scan.md) | `gate_scan.py` | E·R |
| [`docs/record_check.md`](docs/record_check.md) | `record_check.py identity`·`recount` | I·R·C |
| [`docs/output_count.md`](docs/output_count.md) | `output_count.py` | C |
| [`docs/step_check.md`](docs/step_check.md) | `step_check.py` | I |
| [`docs/keyfile_census.md`](docs/keyfile_census.md) | `keyfile_census.py` | I |
| [`docs/replay_recount.md`](docs/replay_recount.md) | `replay_recount.py` | I·C |
| [`docs/timeline.md`](docs/timeline.md) | `timeline.py` | T |
| [`docs/log_errors.md`](docs/log_errors.md) | `log_errors.py` | E·I |
| [`docs/placeholder_scan.md`](docs/placeholder_scan.md) | `placeholder_scan.py` | I |
| [`docs/key_presence.md`](docs/key_presence.md) | `key_presence.py` | I |
| [`docs/threshold_boundary.md`](docs/threshold_boundary.md) | `threshold_boundary.py` | C |
| [`docs/judgement_checklist.md`](docs/judgement_checklist.md) | `judgement_checklist.py` | 판정서 |
| [`docs/missing_scan.md`](docs/missing_scan.md) | `missing_scan.py` | E |
| [`docs/ps1_lint.md`](docs/ps1_lint.md) | `ps1_lint.py` | E·I |
| [`docs/handoff_leak.md`](docs/handoff_leak.md) | `handoff_leak.py`, `handoff_names.py`(절 "이름 사전 만들기") | 두 경로 독립 |
| [`docs/baseline_check.md`](docs/baseline_check.md) | `baseline_check.py sums`·`identity`·`write-sums`(`--plan`)·`blobs` | I |
| [`docs/ref_check.md`](docs/ref_check.md) | `ref_check.py` | R |
| [`docs/junit_skips.md`](docs/junit_skips.md) | `junit_skips.py` | E |
| [`docs/junit_compare.md`](docs/junit_compare.md) | `junit_compare.py` | E |
| [`docs/worktree_tests.md`](docs/worktree_tests.md) | `worktree_tests.py`(도구 sha 표 포함) | E |
| [`docs/pair_recount.md`](docs/pair_recount.md) | `pair_recount.py` | C |
| [`docs/run_index.md`](docs/run_index.md) | `run_index.py` | I |
| [`docs/worktree_locks.md`](docs/worktree_locks.md) | `worktree_locks.py` | I |
| [`docs/blind_guard.md`](docs/blind_guard.md) | `blind_guard.py`(settings.json 등록 조각 포함) | 블라인드 |
| [`docs/transcript_scope.md`](docs/transcript_scope.md) | `transcript_scope.py` | 블라인드 |
| [`docs/rule_anchor.md`](docs/rule_anchor.md) | `rule_anchor.py` | T |
| [`docs/setting_coverage.md`](docs/setting_coverage.md) | `setting_coverage.py` | E |
| [`docs/known_limits.md`](docs/known_limits.md) | 알려진 한계(모든 도구) | — |
| [`CHANGELOG.md`](CHANGELOG.md) | 날짜별 시험 수·추가 시험 기록 | — |

## 테스트

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
& $py -B -m pytest "$tools\tests" -q -p no:cacheprovider
& $py -I -B "$tools\smoke.py"
```

마지막 실행(2026-11-29, `step_check --form step_ed9` 뒤, python-dev Python 3.13, pytest 9.1.1, 직렬): 시험 641개 중 638 passed, 1 skipped(`test_junit_skips.py` J4a `junit_wt.xml` 없음, 예전부터), 2 deselected(`j9_runs` 실데이터를 읽는 `test_step_check.py::test_real_stage5_done_files`·`test_output_count.py::test_real_stage5_output_291_items_for_339_slots` — 판 9 작업 중 `j9_runs` 열람 금지 지시 때문에 뺐다), 약 181 s. `smoke.py`는 이번에 돌리지 않았다(마지막 46실행 `status: ok`, 2026-11-28). 날짜별 기록은 [`CHANGELOG.md`](CHANGELOG.md).

시험 파일과 대상 도구(공용 도우미 `conftest.py`: CLI 실행기·파일 쓰기·트리 해시·git 픽스처, `_transcript_fixtures.py`: 합성 transcript 기록):

| 시험 파일 | 대상 |
|---|---|
| `test_seal_check.py`, `test_seal_check_refs.py`, `test_seal_check_tracking.py` | `seal_check.py`(봉인 해시·줄바꿈·판 순서·코드 고정 / `--repo` 글롭·git 사실·`--const`·`--quoted` / `.md.sha256`·인용 파일 추적) |
| `test_gate_scan.py`, `test_gate_scan_selection.py`, `test_gate_scan_absence.py`, `test_gate_scan_row_paths.py`, `test_gate_scan_record_keys.py` | `gate_scan.py`(기본 꼴 / `empty_selection_sum_pass` / `missing_key_default_pass` / `row_value_path_no_base` / `dict_keyed_by_record_field`) |
| `test_record_check.py` | `record_check.py identity`(정체성 필드)·`recount`(독립 재집계) |
| `test_record_unique.py` | `record_check.py identity --unique`·`--expect-distinct`·`--list-key`·`--hide-keys` |
| `test_output_count.py` | `output_count.py` |
| `test_step_check.py` | `step_check.py` |
| `test_keyfile_census.py` | `keyfile_census.py` |
| `test_replay_recount.py` | `replay_recount.py` |
| `test_timeline.py` | `timeline.py`(규칙·개정판 시각 ↔ 결과 시각) |
| `test_log_errors.py` | `log_errors.py` |
| `test_placeholder_scan.py` | `placeholder_scan.py` |
| `test_key_presence.py`, `test_key_presence_absent.py`, `test_key_presence_loader.py` | `key_presence.py`(필수 키·npz 배열 / `--absent-key` / `_records.load_records`로 바꾼 행 읽기가 예전 읽기와 같음, 2026-11-28) |
| `test_threshold_boundary.py` | `threshold_boundary.py` |
| `test_judgement_checklist.py` | `judgement_checklist.py` |
| `test_missing_scan.py` | `missing_scan.py` |
| `test_ps1_lint.py` | `ps1_lint.py`(AST·정규식 두 파서) |
| `test_handoff_leak.py`, `test_handoff_names.py`, `test_handoff_siblings.py` | `handoff_leak.py`·`handoff_names.py`(누설·블록 sha / 사전 만들기 / 공유 문서 옆 명세) |
| `test_baseline_check.py`, `test_write_sums.py`, `test_write_sums_plan.py`, `test_baseline_blobs.py` | `baseline_check.py`(`sums`·`identity` / `write-sums` / `write-sums --plan` / `blobs`) |
| `test_ref_check.py` | `ref_check.py` |
| `test_junit_skips.py` | `junit_skips.py` |
| `test_junit_compare.py` | `junit_compare.py` |
| `test_worktree_tests.py`, `test_worktree_status.py` | `worktree_tests.py`(복사·경로 바꾸기·probe / 실행 전후 `git status`, `_wt_status.py`) |
| `test_pair_recount.py` | `pair_recount.py` |
| `test_run_index.py` | `run_index.py`(`build`·`find`·`orphans`) |
| `test_worktree_locks.py` | `worktree_locks.py` |
| `test_blind_guard.py` | `blind_guard.py`(`_blind_selftest.py` 사례 표 포함) |
| `test_transcript_scope.py`, `test_transcript_scope_events.py`, `test_transcript_scope_summary.py` | `transcript_scope.py`(블라인드 판정 / 훅 차단·Bash 파이프·`--with-main` / `--summary-by-agent`) |
| `test_rule_anchor.py` | `rule_anchor.py` |
| `test_setting_coverage.py` | `setting_coverage.py` |
| `test_fail_on_help.py` | `_findings.add_report_arguments`(모든 CLI의 `--fail-on` 도움말): `--help`의 "(default: …)"가 `set_defaults`로 바꾼 실제 기본값을 따라가는지(2026-11-28) |
| `test_no_git_contract.py` | `_no_git.py`(모든 CLI의 `--no-git`): 공개 스크립트마다 파서·하위 명령 파서에 있음(계약 밖 둘은 파서 없음), 하위 명령 앞·뒤, git이 필요한 일 6곳의 종료 2, `handoff_names --py`·`run_index build`의 git 없는 실행(2026-11-28) |

smoke에 없는 도구는 없다(2026-11-28부터 공개 스크립트 30개 중 `smoke.py`를 뺀 29개가 모두 smoke에서 한 번 이상 돈다).

## 알려진 한계

[`docs/known_limits.md`](docs/known_limits.md)로 옮겼다(2026-11-28, 내용 그대로).
