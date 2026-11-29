# 판 9 봉인 준비 소작업: 12a dg3 H6 키 파일 확정 (2026-11-29)

## 결론
- 12a dg3의 키 파일은 **`C:\workspace\outrigger_control\06_analysis\03_hydraulic\coupled\v5\resume_k1\h6_dg3_v4on.json`**이다. 판 8 12a 러너가 `--keys-file`로 쓴 파일과 같다. 판 8이 다른 키 파일을 따로 만든 흔적은 없다.
- 이 파일을 `runs_dg3.template.json` 두 행(`dg3_VBN`·`dg3_VBN0`)의 `keys_file`·`keys_sha256`에 채웠다. `step_r79_ed9.ps1`이 쓰는 `Assert-RunsFile`을 run 없이 돌려 통과를 확인했다.

## 근거 (코드·러너, 결과 폴더는 열지 않음)
- **판 8 러너**: `prelaunch_j9\run_steps_ed8\step9_dg3_ed8.ps1:19`
  - `las_t3_dg3.py … run $Out --levels L2,L3 --keys-file $H6Keys`
  - `common_ed8.ps1:144`: `$H6Keys = Get-FixedPath 'H6_SHA256'`
  - `common_ed8.ps1:43`은 `run_steps\common.ps1`을 dot-source한다.
  - `run_steps\common.ps1:29·83-84·105`가 `H6_SHA256`을 `$ResumeK1\h6_dg3_v4on.json`(sha `ea0ab94c…`)으로 풀고, `$ResumeK1`은 메인 checkout의 `06_analysis\03_hydraulic\coupled\v5\resume_k1`이다.
  - 판 5 `run_steps_ed5\step6_dg3.ps1:18·47`도 같은 `$H6`를 쓴다.
- **생산자가 읽는 꼴**: `r79_L3L4_final.read_keys_file`은 `.json`이면 `results[].key`를 파일 순서대로 읽는다(반복 키·빈 목록이면 종료). 러너 `Get-KeyCount`도 같은 규칙으로 센다.
- **파일 사실**(값은 보지 않고 건수만 셌다)
  - `Get-FileHash`: `EA0AB94C81E58EEB83AB2B6A63494A56C16BCD4165A62DE47EBA5EFD03F23C89`. `jp3_fixed_inputs.H6_SHA256`과 같다.
  - `results` 135개, 서로 다른 키 135개
- **git**
  - `ls-files --error-unmatch`: 추적 안 됨
  - `check-ignore -v --no-index`: 종료 1이므로 **무시 규칙에 걸리지 않는다**.
  - 그러니 `git add`하면 들어가는 미추적 파일이다. 로컬 전용 목록에 둘지, 백업할지는 메인이 정한다.

## 변경
- 수정 전 사본: `C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\history\runs_dg3.template_759d709c.json`
  - `Hash : 759D709C9760CD0EABFA75F269AA6E66A9AD968E8ACB1B8C35D68DB1113D984D`
- 새 템플릿 `C:\Users\jinbeom\.claude\runners\outrigger-ed9-c9c\runs_dg3.template.json`
  - 두 행의 `keys_file`을 위 절대 경로로, `keys_sha256`을 64자로 채웠다.
  - `expected_keys` 135, label·mask·workers는 그대로 두었다.
  - 새 sha(`Get-FileHash` 출력 줄 그대로): `Hash : 70F8E83DEDFDC8AEFA2A409FD8C0CBDAF69FEE28989DB010C1776E8CD6F5D2EC`

## 건식 확인 (run 없음)
scratch 스크립트로 `common_r79_ed9.ps1`을 dot-source하고 `Assert-RunsFile`만 불렀다.

| 입력 | 결과 |
|---|---|
| 새 템플릿 | `assert ok: 2 runs (dg3_VBN, dg3_VBN0)`, 종료 0 |
| sha를 0으로 바꾼 사본(대조군) | `STOP (3): run dg3_VBN: keys file sha256 … is not the stated 000…`, 종료 3 |
| `placeholder_scan --pattern-set both`(새 템플릿) | `unfilled: 0`, 종료 0 |

scratch는 지웠다.

## 공개
- **Read·Grep**: `runs_dg3.template.json`, `common_r79_ed9.ps1` 1-89행, `ed9-impl` worktree의 `prelaunch_j9\run_steps*` ps1(Grep 줄과 `common.ps1` 20-31행), `r79_L3L4_final.read_keys_file`, 판 9 초안 2·`impl_report_4` Grep 줄, `.claude\blind_paths.json`(목록 비어 있음)
- **내 transcript jsonl Grep**: 판 8 러너 경로를 찾으려고 했다.
- **규칙에 어긋난 검색 1회**: `j_p3_cause`(j9_runs를 품은 상위 폴더)를 path로, glob `ed8_design/**/*.{ps1,md,json}`을 붙여 Grep `step9_dg3`를 돌렸다. 결과는 0건이라 파일 이름도 나오지 않았다. 그 뒤로는 하위 경로를 직접 지정했다.
- **결과 폴더**: `ed9_design\r3_runs*`·j9_runs는 열지 않았다.
