# 판 9(436.9) 규칙 S9-R 봉인 커밋 직전 감사 (verif-protocol-auditor, 2026-11-29)

## 감사 요약
- **본 결과**: 판정 결과 값은 열지 않았다. 두 R3 Root 아래는 해시와 건수만 다뤘다.
  - r2 `SHA256SUMS`는 `baseline_check sums`로 185항목 해시를 대조했다(건수만 출력).
  - R4 `ho_k_selection.json`은 sha만 쟀다.
  - `git ls-files` 건수: r2 untracked 186, 첫 Root untracked 7, 둘 다 ignored 0. 파일 이름은 출력하지 않았다.
  - 크기 메타데이터 조회는 자동 모드 분류기가 거부해서 하지 못했다.
  - 세션 transcript(main과 subagent 76개)에서는 도구 호출의 `path`·명령 앞부분만 뽑았다.
- **대상**
  - 봉인본 `06_analysis\02_control\j_p3_cause\jp3_remedy_spec_v9_rules.md` `0bc7a3bc…`: LF, BOM 없음, `-text`, 추적 안 됨, `.sha256` 아직 없음
  - 바탕 초안 2 `521c0514…`(그대로)
  - decision_log `2601757f…`
  - 생성 스크립트 `ed9_design\seal_prep\`(SUMS 3항목 일치)
- **판정: 차단 0 / 실행 전 수정 1 / 기록 7**
  - O 목록 누락(M6-1)을 봉인본에 더한 뒤 봉인 커밋해도 된다.
  - 더하면 봉인본 sha가 바뀐다. T9‴ 상수는 그 최종 sha로 만든다.

## 발견 사항 (심각도순)

### [실행 전 수정][T] M6-1. O 목록(O9-1~O9-41)에 빠진 행위가 있다
- **근거**: 세션 `c52f3f13` transcript에서 2026-11-28 13:00 KST(판 8 종료 13:18) 뒤의 호출을 즉석 스크립트로 뽑았다. 하나는 블라인드 상위 폴더를 `path`로 쓴 Grep·Glob이고, 다른 하나는 Bash 파이프다. 블라인드 목록은 임시로 j9_runs, 두 R3 Root, judge_smoke 둘, `scan_d1_step.json`을 두고 `transcript_scope --with-main`을 돌렸다. 각 에이전트 id는 첫 지시 줄로 작업과 맞췄다.
- **있는 것(확인)**
  - O9-12: control `aeb1747f`, 11-28 05:27Z, Glob `path` = `j_p3_cause`, 패턴 `ed9_design/**/*`
  - O9-37: control `a92ebff0`, 11-29 00:23Z, Grep `path` = `j_p3_cause`, 초안·`report_2.md` glob
  - O9-41: python `a41f0b82`, 11-29 01:12Z, Grep `path` = `j_p3_cause`, glob `ed8_design/**/*.{ps1,md,json}`
  - O9-13·O9-16·O9-28: 같은 python 에이전트의 Glob과 파이프 `git worktree list --porcelain | grep -A2 "ed9-"`
  - O9-22: 메인 Bash 파이프는 11-28 00:25Z가 마지막이다. 그 뒤로는 0건이라, 판 9 기간의 메인 파이프는 없다. 문면과 같다.
- **빠진 것**
  1. **verif 감사 자신**
     - (가) `audit_c9c`(`a584b023`, 11-28 16:43Z): Bash 파이프 2회. 내용은 `git show 340c3622:…/jp3_ed8_judge.py | sed -n '1640,…p'`, `… | sed -n '1660,1720p'`다. 경로 1 코드이고 결과 자료가 아니다. O9-33은 리디렉션 1회만 적었다.
     - (나) 재감사 2~5(`ae2c1604`, 이 감사자가 SendMessage로 이어진 구간): Glob `path` = `j_p3_cause` 2회. 11-29 00:21Z 패턴은 `jp3_remedy_spec_v9_rules_draft2*`, 00:46Z 패턴은 `history/jp3_remedy_spec_v9_rules_draft2_*`다. 결과는 초안·history 파일 이름뿐이었다.
     - (나)에 더해 11-28 17:43Z Glob `path` = 저장소 루트, 패턴 `06_analysis/02_control/j_p3_cause/prelaunch_j9/**/l1_keys*`가 있다.
     - 재감사 2~5에는 O 행이 없다.
  2. **hydraulics 설계 입력**(`a8c6b6ab`, O9-24 작성자, 11-28 05:30Z): Bash 파이프 `ls "…/j_p3_cause/" | head -50`. 블라인드 상위 폴더 첫 단의 이름 목록이 보였다(`j9_runs` 이름 포함). O9-24에는 없다.
  3. **integrity-checker 커밋 전 점검** 넷(판 9 문서 커밋들): 모두 Bash 파이프다.
     - `a0c2310d`(11-28 05:52Z): `git ls-files --others --ignored --exclude-standard -- …/ed8_design | head -5`. 판 8 판정 폴더의 무시 파일 이름 최대 5개가 보였다. `… -- …/ed9_design | wc -l`도 있다.
     - `ad63bb06`: `git diff -U0 HEAD -- 00_docs/decision_log.md … | head -150`
     - `a349149c`: decision_log grep 파이프, `git ls-files --others … | head -3`, `git status --short -- …/ed9_design/d1_prerun …`. `d1_prerun` 파일 이름이 보였다.
     - `a9025db6`: `git diff -U0 00_docs/decision_log.md | grep …`
     - O 목록에 integrity-checker 행이 없다.
- **판단**
  - 판정 결과 값이 드러난 호출은 찾지 못했다. 1(가)는 코드, 1(나)는 초안 이름, 2는 폴더 이름, 3은 이름·문서 줄이다.
  - 하지만 "같은 path 위반 세 번(O9-12·37·41)"은 실제로 다섯 번이다(1(나) 둘 포함). 파이프 공개도 빠졌다.
  - 봉인본에 고정된 O 목록은 뒤에 더할 수 없다. 판정서로 옮겨야 한다.
- **권장 조치**
  - 메인 또는 control(봉인본 작성자): O9-42~O9-45(위 1~3, 3은 하나로 묶어도 됨)를 13.0에 더하고, 머리말 "O9-1~O9-41"을 고친다.
  - 그 뒤 봉인본 sha를 다시 재고, `.sha256`과 T9‴ 상수를 그 값으로 만든다.

### [기록][S] R6-1. 봉인 대조
- **역치환 검증**: 봉인본 7.5.1(326~339행, 14줄)에서 두 값을 자리표시로 되돌리면 절 sha `442e6957`이 된다(즉석 스크립트로 다시 쟀다). 지시의 `rule_anchor` match와 같다.
- **초안 2의 자리표시 수**: `S9R_T9PP_COMMIT` 12, `S9R_COMPARE_SELECTION_SHA256` 5, `S9R_RUNNER_R2_SHA256` 2. 봉인본 개정표 문장과 같다.
- **봉인본에 남은 자리**: `<S9C_*>` 9종(11곳), `<T9‴>` 2곳으로, 봉인 뒤 채울 자리뿐이다.
- **`placeholder_scan --pattern-set both --skip-inline-code`(정의대로 봉인 명세 md)**: 종료 0, unfilled 0.
  - `--skip-inline-code` 없이 돌리면 unfilled 25가 나온다. `<Root>`·`<leg>`·`<기준선 R4>` 같은 설명용 꼴이다. 허용 12는 S9C·T9‴다.
- **`seal_check --revs none --sums d1_prerun·seal_prep·local_inputs --rev HEAD --check-tracked`**: 종료 1
  - `seal_missing` 1: `.sha256`이 아직 없다.
  - `cited_untracked` 72: 커밋 전이다.
  - **`cited_ignored` 0**
- **`git check-attr text`**: `text: unset`(`-text`)이다. 대상은 봉인본, 앞으로 만들 `jp3_remedy_spec_v9_rules.md.sha256`, `local_inputs.SHA256SUMS`, `seal_prep`, r2 SUMS, `runners_r2`, H6.
  - decision_log만 `unspecified`이고 `core.autocrlf` = true다.
  - 봉인본이 decision_log를 "봉인 커밋의 blob"으로 인용하므로 영향은 없다. 다만 작업 트리 바이트 sha는 blob과 다를 수 있다.
- **`git check-ignore -v`**(봉인본, `.sha256`, `seal_prep`, `runners_r2`·`runners_r79`, `audit_c9c\report_5.md`, `audit_preseal\report.md`): 걸린 것 없음(종료 1)

### [기록][R] R6-2. 14절 값 ↔ 실제 파일(즉석 스크립트로 다시 잼)
- 모두 같다.
  - T9″ 커밋 `b59f5b90…`
  - `compare_selection` `3bf7225d…`
  - r2 러너 `b74b3ce4…`(원본·사본)
  - 대조 러너 `865edfa1…`(원본·사본)
  - `status_check` `6b163135…`, 기대 표 `84018b0b…`
  - `compare_identity` `ad1324b5…`, `step_ed9.ps1` `41ab1f9d…`(원본·사본)
  - H6 `ea0ab94c…`, l1 키 `9f815533…`·`eea8ed0d…`
  - r79 러너·템플릿 7개: 원본 = 사본, 봉인본 문자열 안에 그대로 있음
  - 구현 9~12차, 재감사 4 `670eb297…`·5 `244d4601…`, 초안 2 `521c0514…`, stats 등록부 `411e7b14…`
  - r2 SUMS `ceb936de…`(185줄), R4 `0b427a9a…`(r2 SUMS 안의 R4 줄과도 같음)
- `baseline_check sums`
  - r2 SUMS: 185 mismatch·missing·unlisted 0, `cited_ignored` 0
  - `seal_prep`: 3 일치
  - `local_inputs.SHA256SUMS`: H6 1항목 일치. unlisted 148은 같은 폴더의 다른 파일이다.
  - `d1_prerun\SHA256SUMS`: 147 mismatch 0, unlisted 1(`local_inputs.SHA256SUMS`). 봉인 직전에 다시 쓸 판이다.
- `write-sums --dry-run`: `would_cite_ignored`는 d1_prerun·r2·seal_prep·audit_c9c 모두 0이다(d1_prerun은 +1 = local_inputs).

### [기록][C] R6-3. stats 등록 ↔ 봉인본 7.5
- 봉인본 299행부터 12줄의 인용 블록이 `stats_register\report.md` 184행부터 12줄과 **글자 그대로 같다**(줄 비교).
- k 문면은 같은 뜻으로 여러 곳에 있다: 0절 95행, 2절 137행, 7.5 302·312·313행, Q9-7, 부록 B 727행. 모두 $k_N$은 214~331 → 3·≤ 213 → 2, $k_E$는 1 고정이다.

### [기록][I] R6-4. T9‴ 대상 상수와 봉인 sha
- 상수는 사실상 **하나**다. `ED9_SPEC_SHA256`(T9″ `b59f5b90` `jp3_ed8_judge.py` 281행)만 봉인본 파일 sha256 64자로 바꾸면 된다. `ED9_RULE_DOCUMENT` = `jp3_remedy_spec_v9_rules.md`는 봉인본 이름과 같아서 바꾸지 않는다.
- 봉인본은 자기 sha를 본문에 적지 않는다. `.sha256`을 따른다. 그래서 자기 참조 문제가 없다. 대신 **봉인본에 한 바이트라도 더하면(M6-1 포함) 그 뒤 sha로 T9‴를 만들어야 한다.**
- 12b `decide`는 `--spec` 파일 sha를 이 상수와 대조한다(`jp3_12b_judge_ed7.py:119·124·160`). 봉인본은 `-text`·LF라 커밋 blob = 작업 트리 바이트다.

### [기록][R] R6-5. 참조 경로(`ref_check --rev HEAD --rev b59f5b90`, 블라인드 5종과 `.claude` 제외)
- 결과: 201 참조 중 resolved 111, other_rev 15, untracked 40, missing 35
- other_rev 15는 판정 코드·시험이다. **master에는 판 9 판정 코드가 없고** `b59f5b90`에만 있다.
- missing 35는 다음뿐이다. 진짜 없는 입력은 없다.
  - 앞으로 만들 `.sha256`
  - 약칭 `_2.md`·`_3.md` 등(구현 보고 번호)
  - 결과 루트 안 상대 경로(`cmp/x4.json` 등, 제외 범위)
  - 저장소 밖 러너·도구(`~/.claude\…`)
  - scratch 경로, 글롭·실행 때 생길 이름
- `b59f5b90`을 가리키는 것은 브랜치 `ed9-impl`·원격 `ed9-impl-r9`뿐이고 태그가 없다(`git tag --points-at` 빈 출력).
  - → 봉인 커밋 때 태그를 걸어 고정하기를 권한다. 예: `ed9-t9pp-b59f5b90`. C9″ `a756d5cc`는 그 부모로 닿는다.

### [기록][S] R6-6. 로컬 입력과 보존
- **H6**: 추적 안 됨, 무시 규칙 밖(`git check-ignore` 걸리지 않음). `local_inputs.SHA256SUMS`와 저장소 밖 백업 `~\.claude\backups\outrigger-ed9\local_inputs_20261129\h6_dg3_v4on.json`(`ea0ab94c` 같음)으로 고정된다.
  - 백업은 평탄 꼴이고 `MANIFEST.sha256`이 없다. 메인 규칙(저장소 기준 상대 경로 그대로, MANIFEST)과 다르다.
  - 무시 규칙 밖이라 `git add .` 같은 일괄 추가로 커밋에 섞일 수 있다. 봉인 커밋 때 명시적으로 빼거나 `.git/info/exclude`에 두기를 권한다.
- **첫 Root `r3_runs_c9c\`**: untracked 7, ignored 0이다. 7.5.2는 "보존"이라고만 했다. 커밋할지 로컬 전용 목록에 둘지 정해야 한다.
- **r2 Root**: untracked 186. 원격 한도(10**8 B) 검사는 하지 못했다(메타데이터 조회 거부). → 메인 권고.

### [기록][I] R6-7. 블라인드 목록이 비어 있다
- `.claude\blind_paths.json`의 `blind`가 `[]`다. 판 8 4단계 뒤에 비운 그대로다.
- 재감사 3 B3-1 권장 4(두 R3 Root 추가)는 반영되지 않았다.
- 판 9 감사·구현은 지시문으로만 블라인드를 지켰다. 그래서 위 M6-1 같은 상위 폴더 검색을 훅이 막지 못했다.
- 부록 C는 "경로 2 시작 직전에 다시 채운다"고 한다. 봉인 뒤 경로 1 단계(4~10)와 경로 2 시작 전에 채우기를 권한다.

## 확인 필요
1. 첫 Root `r3_runs_c9c\`(7파일)를 커밋할지, 로컬 전용 목록으로만 둘지(R6-6)
2. integrity-checker의 커밋 전 점검 행위를 판 9 O 목록 범위에 넣을지(M6-1 3). 권장은 넣는 것이다.

## 위임 필요
- **control-expert 또는 메인(봉인본 작성자)**: M6-1 O 행 추가와 머리말 범위 갱신. 봉인본만 고치고 초안 2는 그대로 둔다. 7.5.1은 건드리지 않는다.

## 메인 세션 권고
- M6-1 반영 뒤 봉인본 sha를 잰다. 그다음 차례대로 한다.
  1. `.sha256`(`-text`, LF)
  2. `d1_prerun\SHA256SUMS` 다시 쓰기(+ `local_inputs.SHA256SUMS`, `write-sums --recursive --force`)
  3. `audit_preseal\` SUMS를 마지막에(`--mkdir`로 만든 폴더)
  4. 봉인 커밋
  5. `b59f5b90` 태그
  6. T9‴(상수 하나)
- 커밋 전에 `tools\integrity\large_outputs.py <r2 Root>`(건식)로 원격 한도를 본다.
- 커밋 뒤 `seal_check <봉인본> --sums … --rev <봉인 커밋> --check-tracked`가 종료 0인지 본다. 그때는 `seal_missing`·`cited_untracked` 0이어야 한다.
- `.claude\blind_paths.json`을 판 9 결과 루트(두 R3 Root, `j9_runs\a756d5cc`)로 채운다.

## 검사하지 못한 것
- r2 Root 파일 크기(조회 거부)
- `baseline_check identity`(R3 실행 정체성 블록): r2 `.done` 내용을 열지 않았다. 대조 러너의 step_check 단계(`--require-steps`, 종료 0)와 decision_log 기록에 기댄다.
- 다른 세션의 transcript(판 9 일부가 다른 세션에서 돌았다면 빠졌다). 이 세션의 subagent 76개와 main만 봤다.

## 실행한 검증
- 인터프리터: python-dev `python.exe -I -B`(`MKL_THREADING_LAYER=TBB`). 시험 실행 없음, 프로젝트 import 없음.
- `source_guard snapshot`/`verify`: 입력 7개
- verif 도구
  - `seal_check`
  - `baseline_check sums`: 4목록
  - `baseline_check write-sums --dry-run`: 4폴더, 쓰지 않음
  - `ref_check`: 두 번
  - `placeholder_scan`: 두 꼴
  - `transcript_scope --with-main`: 임시 블라인드 목록, `--since 2026-11-28`. 결과는 `bash_pipe` 35건(main 6건은 모두 판 8 기간)이다.
- 즉석 스크립트(scratch, 지움)
  - `chk.py`: 14절 sha, 역치환, 자리표시
  - `quote.py`: stats 인용 대조
  - `agents.py`·`calls.py`: transcript에서 에이전트 작업과 상위 폴더 검색·파이프 명령 앞부분
  - `python -c` 한 줄 셋
- git 조회
  - `diff --no-index`(초안 2 ↔ 봉인본)
  - `log`, `check-attr`, `check-ignore`
  - `ls-files` 건수(PowerShell `@(...).Count`, 이름 비출력)
  - `tag --points-at`, `branch --contains`
- **내 규칙 위반·사고**
  - PowerShell 한 줄에서 `$s`와 `$S`를 함께 써 변수가 겹쳤다. `transcript_scope`가 종료 2로 아무것도 하지 않았고, 다시 돌렸다.
  - 또 이 감사 이전 구간(재감사 2~5)의 상위 폴더 Glob 3회가 위 M6-1 1(나)에 있다.
- 만든 뒤 지운 파일: scratch `verif-ed9seal\`(guard, 임시 블라인드 목록, 스크립트), `verif-ed9seal-out\`(scope·ref 보고)
- 메모리: `audit_pitfalls.md` 2026-11-29 항목에 (g)를 덧붙였다(Edit). 내용은 봉인 전 O 목록 점검 방법(감사자 자신의 앞 구간·integrity 점검 누락, glob을 좁힌 상위 폴더 검색)과 PowerShell `$s`/`$S`다.
- 원본 불변: 확인 — 원본 쓰기 0회, 원본 디렉터리 쓰기 0건 (sha jp3_remedy_spec_v9_rules.md 0bc7a3bc…, jp3_remedy_spec_v9_rules_draft2.md 521c0514…, decision_log.md 2601757f…, SHA256SUMS a15ab907…, local_inputs.SHA256SUMS bbca5444…, SHA256SUMS ceb936de…, report.md 411e7b14…, 디렉터리 목록 동일, ~$ 임시 파일 없음) · 경고: 형제 항목 수정 시각만 변경 1건(ed9_design)
- 사용한 스킬: 없음
