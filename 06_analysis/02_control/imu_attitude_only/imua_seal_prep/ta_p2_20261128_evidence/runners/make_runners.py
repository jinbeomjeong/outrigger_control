"""Write the path 2 J-2 and J-2c runner drafts by exact line replacements of their base runners (r11 3.2 / 3.4).

Every replacement must match its expected count; the drafts and unified diffs against the bases go to the
evidence folder. Nothing is run.
"""

import difflib
import hashlib
import sys
from pathlib import Path

TA_WT = r"C:\workspace\outrigger_control\.claude\worktrees\imua-ta"
ALLOWED = r"C:\workspace\outrigger_control\06_analysis\02_control\verif_matrix\v5paper_imua\allowed_src_changes.txt"

J2_EDITS = [
    # 3.2 change 1: expected HEAD / compared commits T26' -> TA
    ("$M4 = '74c27846cbfab498bd59340d1eaec344f1596b0b'\n", "$M4 = '<TA_FULL>'\n", 1),
    ("$R4 = '74c27846cbfab498bd59340d1eaec344f1596b0b'\n", "$R4 = '<TA_FULL>'\n", 1),
    # 3.2 change 2: worktree -> TA worktree
    ("$WT = 'C:\\workspace\\outrigger_control\\.claude\\worktrees\\rev26-t26b'\n", f"$WT = '{TA_WT}'\n", 1),
    # 3.2 change 3 / 5: the allowed list file (main checkout, sealed with the TA record)
    ("$R2 = 'b9f5707d7f3f7a26230b25f4edbc1fec587ca612'\n",
     "$R2 = 'b9f5707d7f3f7a26230b25f4edbc1fec587ca612'\n"
     f"$AllowedSrc = '{ALLOWED}'\n", 1),
    # 3.2 change 3: Test-CheckoutState 03_src check = the list
    ("    $changed = @(git diff --name-only \"$R2..$M4\" -- 03_src 02_params)\n"
     "    if ($LASTEXITCODE -ne 0 -or $changed.Count -ne 0) {\n"
     "        Add-GateProblem \"b9f5707..M4 -- 03_src 02_params not empty (git exit $LASTEXITCODE): $($changed -join '; ')\"\n"
     "    }\n",
     "    $changed = @(git diff --name-only \"$R2..$M4\" -- 03_src 02_params)\n"
     "    $gitRc = $LASTEXITCODE\n"
     "    $allowedRaw = if (Test-Path -LiteralPath $AllowedSrc -PathType Leaf) { [IO.File]::ReadAllBytes($AllowedSrc) } else { $null }\n"
     "    $allowed = if ($null -ne $allowedRaw -and $allowedRaw -notcontains 13 -and $allowedRaw.Length -gt 0 -and $allowedRaw[-1] -eq 10) {\n"
     "        @([Text.Encoding]::UTF8.GetString($allowedRaw).TrimEnd(\"`n\").Split(\"`n\")) } else { $null }\n"
     "    if ($gitRc -ne 0 -or $null -eq $allowed -or\n"
     "            (@($changed | Sort-Object -CaseSensitive) -join \"`n\") -ne (@($allowed | Sort-Object -CaseSensitive) -join \"`n\")) {\n"
     "        Add-GateProblem \"b9f5707..M4 -- 03_src 02_params is not the allowed_src_changes.txt list (git exit $gitRc): $($changed -join '; ')\"\n"
     "    }\n", 1),
    # 3.2 change 4: $AllowListPath2 -> TA blob values (filled by fill_runner.py from git cat-file at TA)
    ("    \"$BaseGit/path2/README.md\"           = 'cf854f1afedb587c60f7ed6cd38a9aadc67d4165cc5f8e12b0a993f04dddef0c'\n",
     "    \"$BaseGit/path2/README.md\"           = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/p2_4368.py\"          = '4c89a3758983083b768a30ffef13990e5030212d9765df0d086a05d254a687d2'\n",
     "    \"$BaseGit/path2/p2_4368.py\"          = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/p2_u3.py\"            = 'd9f9280b55535cb6aedbca499532f1a3752b41503a7a15d9104aa2674460f0ff'\n",
     "    \"$BaseGit/path2/p2_u3.py\"            = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/p2_v5j.py\"           = 'b815771dcaee69f5b474a7a6328f7699631d4c69309a973314a0ba3eaf06ecb8'\n",
     "    \"$BaseGit/path2/p2_v5j.py\"           = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/p2_x16.py\"           = '4bd6b19ba308d10f9c894de820ebee6f202e67bc36bff176220b88ea08b21d03'\n",
     "    \"$BaseGit/path2/p2_x16.py\"           = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/test_p2_4368.py\"     = 'a965ab75f3b41059609ff0f5637463002f9312cea79cc55df24e5392cdd9c855'\n",
     "    \"$BaseGit/path2/test_p2_4368.py\"     = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/test_p2_u3.py\"       = '98d9d7f255dbc6c09b26a9f2659c01be11adbaf63624946ebd3adfe662b7d9a7'\n",
     "    \"$BaseGit/path2/test_p2_u3.py\"       = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/test_p2_v5j.py\"      = '017d432730bc6e52d11fc116cd29692f1af3b38b4d098b53f80edb7a061f9092'\n",
     "    \"$BaseGit/path2/test_p2_v5j.py\"      = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2/test_p2_x16.py\"      = 'c7efdefd7e7c6633823d6283d72086623055c6c73acafc40307b64b695f890d8'\n",
     "    \"$BaseGit/path2/test_p2_x16.py\"      = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2_v5c/README.md\"       = 'b5952a9acac1472a69cf10a1ef93ea124e340f91d0259677250f43b21a8a5daf'\n",
     "    \"$BaseGit/path2_v5c/README.md\"       = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2_v5c/p2v5c_common.py\" = 'f15e75a4433a572f3a9ac5b34df71460a19bac6cbad422522dd2ff1abb8cb232'\n",
     "    \"$BaseGit/path2_v5c/p2v5c_common.py\" = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2_v5c/p2v5c_grid.py\"   = '0d9c6d0f661f9334c7b259eb83b661c45161b901c31cbea7699f09b6350abc44'\n",
     "    \"$BaseGit/path2_v5c/p2v5c_grid.py\"   = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2_v5c/p2v5c_noise.py\"  = '48fe9cb1b43d9fea02043f58381697fe60009fb8cfd52490b7fb6cff4aecf687'\n",
     "    \"$BaseGit/path2_v5c/p2v5c_noise.py\"  = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2_v5c/p2v5c_stage1.py\" = '6b5a10841d6a61efd89173cfb7351616c31946490fe36c9a448d0e41c7fcad34'\n",
     "    \"$BaseGit/path2_v5c/p2v5c_stage1.py\" = '<TA_BLOB>'\n", 1),
    ("    \"$BaseGit/path2_v5c/test_p2v5c.py\"   = '65537a8e3864213ae3f457a20273268e81ea6c240b1ba41b3e7b3eeff9e31cd6'\n",
     "    \"$BaseGit/path2_v5c/test_p2v5c.py\"   = '<TA_BLOB>'\n", 1),
    # 3.2 change 5: --allowed-src-changes on every step that takes --expect-head (11 calls + d1 wrapper)
    ("'--expect-head', $M4", "'--expect-head', $M4, '--allowed-src-changes', $AllowedSrc", 12),
    # 3.2 change 6: output folder
    ("$Out = \"$Repo\\$Base\\judge_rev26_$($M4.Substring(0, 7))\\harness_path2\"\n",
     "$Out = \"$Repo\\$Base\\judge_j2_$($M4.Substring(0, 7))\\harness_path2\"\n", 1),
]

J2C_EDITS = [
    # 3.4: expected HEAD / compared commit -> TA (placeholders stop the script when left)
    ("$R3F_SHORT = '8a0c843'\n", "$R3F_SHORT = '<TA7>'\n", 1),
    ("$R3F_FULL = '8a0c8432d23c9db0916bf6f9cb9139466bd32551'\n", "$R3F_FULL = '<TA_FULL>'\n", 1),
    # 3.4: tool location -> TA worktree (inputs stay on the main checkout $repo)
    ("$repo = 'C:\\workspace\\outrigger_control'\n",
     "$repo = 'C:\\workspace\\outrigger_control'\n"
     f"$WT = '{TA_WT}'\n"
     f"$AllowedSrc = '{ALLOWED}'\n", 1),
    ("$OUT = \"$vm\\judge_$R3F_SHORT\\chrono_path2\"\n", "$OUT = \"$vm\\judge_j2c_$R3F_SHORT\\chrono_path2\"\n", 1),
    ("$pc = \"$vm\\path2_chrono\"\n", "$pc = \"$WT\\06_analysis\\02_control\\verif_matrix\\v5_resume_4368\\path2_chrono\"\n", 1),
    ("$t = \"$vm\\path2\\p2_4368.py\"\n", "$t = \"$WT\\06_analysis\\02_control\\verif_matrix\\v5_resume_4368\\path2\\p2_4368.py\"\n", 1),
    ("$k10 = Join-Path $PSScriptRoot 'k10_compare_r3f.py'\n", "$k10 = \"$vm\\judge_8a0c843\\chrono_path2\\k10_compare_r3f.py\"\n", 1),
    # original judge (CD-2 (2)) from the tool checkout
    ("  Push-Location $repo\n  try { $out = & $chrono_py -I -B @a 2>&1; $rc = $LASTEXITCODE } finally { Pop-Location }\n",
     "  Push-Location $WT\n  try { $out = & $chrono_py -I -B @a 2>&1; $rc = $LASTEXITCODE } finally { Pop-Location }\n", 1),
    ("    Run-Judge \"03b_verify_S8C_$leaf\" @(\"$repo\\04_scripts\\02_chrono\\run_S8C.py\", 'judge', '--batch', $d, '--out', \"$S8C\\$leaf\\verify_S8C.json\") | Out-Null\n",
     "    Run-Judge \"03b_verify_S8C_$leaf\" @(\"$WT\\04_scripts\\02_chrono\\run_S8C.py\", 'judge', '--batch', $d, '--out', \"$S8C\\$leaf\\verify_S8C.json\") | Out-Null\n", 1),
    # HEAD check on the TA worktree
    ("\"R3f HEAD $(git -C $repo rev-parse HEAD) (expected $R3F_FULL)\" | Tee-Object -FilePath $log -Append\n"
     "if ((git -C $repo rev-parse HEAD).Trim() -ne $R3F_FULL) { 'S-12: checkout is not R3f' | Tee-Object -FilePath $log -Append; exit 2 }\n",
     "\"TA HEAD $(git -C $WT rev-parse HEAD) (expected $R3F_FULL)\" | Tee-Object -FilePath $log -Append\n"
     "if ((git -C $WT rev-parse HEAD).Trim() -ne $R3F_FULL) { 'S-12: checkout is not TA' | Tee-Object -FilePath $log -Append; exit 2 }\n", 1),
    # path 2 03_src gate (0b): the 03_src part of the diff against R2 = the allowed list; other judge paths still stop
    ("$jdiff = @(git -C $repo diff --name-only $R2 -- @JUDGE_CODE)\n",
     "$jall = @(git -C $WT diff --name-only $R2 -- @JUDGE_CODE)\n"
     "$jsrc = @($jall | Where-Object { $_ -like '03_src/*' } | Sort-Object -CaseSensitive)\n"
     "$allowedSrcList = @(if (Test-Path -LiteralPath $AllowedSrc -PathType Leaf) { Get-Content -LiteralPath $AllowedSrc -Encoding utf8 | Where-Object { $_ -like '03_src/*' } | Sort-Object -CaseSensitive })\n"
     "$jdiff = @($jall | Where-Object { $_ -notlike '03_src/*' })\n"
     "if (($jsrc -join \"`n\") -ne ($allowedSrcList -join \"`n\")) { $jdiff += '03_src differs from allowed_src_changes.txt' }\n", 1),
    ("checkout $(git -C $repo rev-parse HEAD)\" |\n", "checkout $(git -C $WT rev-parse HEAD)\" |\n", 1),
    ("  \"  judge file $f sha256 $((Get-FileHash -Algorithm SHA256 (Join-Path $repo $f)).Hash.ToLower())\"",
     "  \"  judge file $f sha256 $((Get-FileHash -Algorithm SHA256 (Join-Path $WT $f)).Hash.ToLower())\"", 1),
    # t45 replay output rebuilt at TA (not reused); CD-2 (1) gets the allowed list
    ("    if ($k -eq 'C-5') { $a += @('--aux', \"t45=$R3C\\t45\\t45_path2.json\") }\n",
     "    if ($k -eq 'C-5') { $a += @('--aux', \"t45=$OUT\\t45\\t45_path2.json\") }\n"
     "    if ($CD2_BUNDLES -contains $k) { $a += @('--allowed-src-changes', $AllowedSrc) }\n", 1),
    ("  # 4. judge per bundle; C-5 uses the R3c t45 replay output read-only (rev24 R24-3 / rev25 R25-3 reuse: not rebuilt)\n",
     "  # 3c. J-2c: T4-0 / T4 / T5 gate + regression + replay rebuilt at TA (r11 3.4: the replay tool changed)\n"
     "  Run '03c_p2_t45' (@(\"$pc\\p2_t45.py\", $WT, \"$repo\\07_results\", \"$OUT\\t45\") + $c5l2b) | Out-Null\n"
     "  # 4. judge per bundle\n", 1),
    ("$psc = \"$s9\\batch_V5-RESUME-K1-C2_20261114_230123\\D1PSC_J1_B_top_Fs4_FL_cslow\"\n",
     "$psc = \"$s9\\batch_V5-RESUME-K1-C2_20261114_230123\\D1PSC_J1_B_top_Fs4_FL_cslow\"\n"
     "# C-5 L2b row folders (24) of the R3c path 2 runner (judge_f9bc3c7\\chrono_path2\\run_path2_r3c.ps1 lines 40-65)\n"
     "$c5l2b = @(\n" + "".join(f"  \"$s8\\{x}\",\n" for x in (
         r"v5s3_V0_E_G4_Fs4_20261114_113721\E_G4_Fs4", r"v5s3_LS1_E_RE1bF_Fs8_20261114_113721\E_RE1bF_Fs8",
         r"v5s3_LS4_E_RE1bF_Fs8_20261114_113721\E_RE1bF_Fs8", r"v5s3_VB_E_RE1bF_Fs8_20261114_114534\E_RE1bF_Fs8",
         r"v5s3_VB_E_RE1bF_Fs0_20261114_115500\E_RE1bF_Fs0",
         r"v5s3_VB_G1R_FS24_FL_top_o050_Fs0_20261114_115454\G1R_FS24_FL_top_o050_Fs0",
         r"v5s3_VB_E_G4_Fs4_20261114_120247\E_G4_Fs4", r"v5s3_VB_E_G4_Fs4_ph0.05_20261114_120955\E_G4_Fs4_ph0.05",
         r"v5s3_VB_E_G4_Fs8_20261114_121015\E_G4_Fs8", r"v5s3_LS1_E_G4_Fs8_20261114_121535\E_G4_Fs8",
         r"v5s3_VB_K8_top_fdown3.5_Fs8_20261114_122308\K8_top_fdown3.5_Fs8", r"v5s3_LS4_E_G4_Fs8_20261114_122243\E_G4_Fs8",
         r"v5s3_VB_S_top_fdown3.5_wika_Fs8_20261114_122828\S_top_fdown3.5_wika_Fs8",
         r"v5s3_V0_G1R_FS24_FL_top_o050_Fs0_20261114_123356\G1R_FS24_FL_top_o050_Fs0",
         r"v5s3_VB_K0V_top_fdown3.5_Fs0_20261114_123500\K0V_top_fdown3.5_Fs0",
         r"v5s3_VB_K0_top_fdown3.2_Fs0_20261114_123917\K0_top_fdown3.2_Fs0",
         r"v5s3_LS1_K0V_top_fup3.5_Fs0_20261114_124459\K0V_top_fup3.5_Fs0",
         r"v5s3_VB_K8_top_rpB_Fs8_20261114_124415\K8_top_rpB_Fs8", r"v5s3_VB_K0_top_fup3.2_Fs0_20261114_124917\K0_top_fup3.2_Fs0",
         r"v5s3_VB_K0V_top_fup3.5_Fs0_20261114_125334\K0V_top_fup3.5_Fs0",
         r"v5s3_VB_K0V_top_roll5.5_Fs0_20261114_125406\K0V_top_roll5.5_Fs0",
         r"v5s3_LS4_K0V_top_fup3.5_Fs0_20261114_125746\K0V_top_fup3.5_Fs0",
         r"v5s3_VB_K0_top_rpBop_Fs0_20261114_130208\K0_top_rpBop_Fs0",
         r"v5s3_V0_E_G4_Fs4_ph0.05_20261114_130232\E_G4_Fs4_ph0.05")).rstrip(",\n") + "\n)\n", 1),
    ("Copy-Item -LiteralPath $PSCommandPath \"$OUT\\run_path2_r3f.ps1\"\n", "Copy-Item -LiteralPath $PSCommandPath \"$OUT\\run_path2_j2c.ps1\"\n", 1),
    ("$log = \"$OUT\\run_path2_r3f.log\"\n", "$log = \"$OUT\\run_path2_j2c.log\"\n", 1),
    ("Where-Object { $_.Name -notin @('run_path2_r3f.log', 'outputs.sha256') }", "Where-Object { $_.Name -notin @('run_path2_j2c.log', 'outputs.sha256') }", 1),
]


def apply(text: str, edits: list) -> str:
    for old, new, count in edits:
        got = text.count(old)
        if got != count:
            raise SystemExit(f"{got} matches (want {count}) for {old[:80]!r}")
        text = text.replace(old, new)
    return text


def write_pair(base_path: Path, edits: list, out_path: Path) -> None:
    raw = base_path.read_bytes()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8").replace("\r\n", "\n")
    new = apply(text, edits)
    data = (new.replace("\n", "\r\n") if crlf else new).encode("utf-8")
    out_path.write_bytes(data)
    diff = difflib.unified_diff(text.splitlines(keepends=True), new.splitlines(keepends=True),
                                fromfile=str(base_path), tofile=out_path.name)
    out_path.with_suffix(".diff.txt").write_text("".join(diff), encoding="utf-8", newline="\n")
    print(out_path.name, "base", hashlib.sha256(raw).hexdigest()[:12], "draft", hashlib.sha256(data).hexdigest()[:12])


def main() -> None:
    vm = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    write_pair(vm / "rev26_run2" / "run_judgement_path2_rev26b.ps1", J2_EDITS, out / "run_j2_path2.ps1")
    write_pair(vm / "judge_8a0c843" / "chrono_path2" / "run_path2_r3f.ps1", J2C_EDITS, out / "run_j2c_path2.ps1")


if __name__ == "__main__":
    main()
