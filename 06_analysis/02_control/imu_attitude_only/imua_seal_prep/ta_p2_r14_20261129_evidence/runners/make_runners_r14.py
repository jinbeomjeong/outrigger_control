"""r14 path 2 runner drafts (P2A r14): exact edits on the r11 drafts, then the A-type harness runner from the new
J-2 draft. Each edit must match its expected count. Unified diffs are written against the r11 draft and against the
original base runner (rev26b / R3f). Nothing is run.

usage: make_runners_r14.py <r11 runners dir> <rev26b base> <R3f base> <out dir>
"""

import difflib
import hashlib
import re
import sys
from pathlib import Path

MAIN = r"C:\workspace\outrigger_control"
VP = MAIN + r"\06_analysis\02_control\verif_matrix\v5paper_imua"
G3_OWN = MAIN + r"\06_analysis\02_control\verif_matrix\v5_resume_4368\judge_932f1fb\harness_path2\g3.json"

SHA_LINE = ("    if ($null -eq $allowedRaw -or ([BitConverter]::ToString([Security.Cryptography.SHA256]::HashData($allowedRaw))"
            " -replace '-', '').ToLowerInvariant() -ne $AllowedSrcSha256) {\n"
            "        Add-GateProblem \"allowed_src_changes.txt sha256 is not the sealed $AllowedSrcSha256 ([정의 A-6])\"\n"
            "    }\n")

J2_EDITS = [
    (f"$AllowedSrc = '{VP}\\allowed_src_changes.txt'\n",
     f"$AllowedSrc = '{VP}\\allowed_src_changes.txt'\n$AllowedSrcSha256 = '<ALLOWED_SHA>'\n", 1),
    ("function Test-PlaceholderHashes {\n",
     "function Test-PlaceholderHashes {\n"
     "    if ($AllowedSrcSha256 -notmatch '^[0-9a-f]{64}$') { Add-GateProblem \"AllowedSrcSha256 is not 64-hex: $AllowedSrcSha256\" }\n",
     1),
    ("        @([Text.Encoding]::UTF8.GetString($allowedRaw).TrimEnd(\"`n\").Split(\"`n\")) } else { $null }\n",
     "        @([Text.Encoding]::UTF8.GetString($allowedRaw).TrimEnd(\"`n\").Split(\"`n\")) } else { $null }\n" + SHA_LINE, 1),
]

J2C_EDITS = [
    (f"$AllowedSrc = '{VP}\\allowed_src_changes.txt'\n",
     f"$AllowedSrc = '{VP}\\allowed_src_changes.txt'\n$AllowedSrcSha256 = '<ALLOWED_SHA>'\n"
     f"$T45Prov = '{VP}\\t45_provenance.json'\n$T45ProvSha256 = '<T45_PROV_SHA>'\n"
     "if ($AllowedSrcSha256 -like '<*' -or $T45ProvSha256 -like '<*') { Write-Error 'sealed sha placeholders not replaced'; exit 2 }\n",
     1),
    # [정의 A-10]: the CD-2 (1) TA replacement before the original runner judge is the path 2 tool's code-check
    ("$jall = @(git -C $WT diff --name-only $R2 -- @JUDGE_CODE)\n"
     "$jsrc = @($jall | Where-Object { $_ -like '03_src/*' } | Sort-Object -CaseSensitive)\n"
     "$allowedSrcList = @(if (Test-Path -LiteralPath $AllowedSrc -PathType Leaf) { Get-Content -LiteralPath $AllowedSrc -Encoding utf8 | Where-Object { $_ -like '03_src/*' } | Sort-Object -CaseSensitive })\n"
     "$jdiff = @($jall | Where-Object { $_ -notlike '03_src/*' })\n"
     "if (($jsrc -join \"`n\") -ne ($allowedSrcList -join \"`n\")) { $jdiff += '03_src differs from allowed_src_changes.txt' }\n",
     "$ccRc = Run '00_p2_chrono_code_check_A10' @(\"$pc\\p2_chrono.py\", 'code-check', '--repo', $WT, '--allowed-src-changes', $AllowedSrc,\n"
     "  '--allowed-src-changes-sha256', $AllowedSrcSha256, '--t45-provenance', $T45Prov, '--t45-provenance-sha256', $T45ProvSha256,\n"
     "  '--out', \"$OUT\\code_check_A10.json\")\n"
     "$jdiff = @(if ($ccRc -ne 0) { \"[정의 A-10] code-check exit $ccRc (code_check_A10.json)\" })\n", 1),
    ("\"[$((Get-Date).ToString('s'))] CD-2 (1) judge code diff vs $R2 : ",
     "\"[$((Get-Date).ToString('s'))] [정의 A-10] (CD-2 (1) TA replacement) vs $R2 : ", 1),
    # [정의 A-9]: the t45 step gets t45_provenance.json and its sha
    ("  Run '03c_p2_t45' (@(\"$pc\\p2_t45.py\", $WT, \"$repo\\07_results\", \"$OUT\\t45\") + $c5l2b) | Out-Null\n",
     "  Run '03c_p2_t45' (@(\"$pc\\p2_t45.py\", $WT, \"$repo\\07_results\", \"$OUT\\t45\") + $c5l2b + @('--t45-provenance', $T45Prov,\n"
     "      '--t45-provenance-sha256', $T45ProvSha256)) | Out-Null\n", 1),
    # [정의 A-10] in the CD-2 bundles (the judge output block cd2_judge_provenance) with the sealed inputs
    ("    if ($CD2_BUNDLES -contains $k) { $a += @('--allowed-src-changes', $AllowedSrc) }\n",
     "    if ($CD2_BUNDLES -contains $k) { $a += @('--allowed-src-changes', $AllowedSrc, '--allowed-src-changes-sha256', $AllowedSrcSha256,\n"
     "      '--t45-provenance', $T45Prov, '--t45-provenance-sha256', $T45ProvSha256) }\n", 1),
]

NEW_VARS = f"""$RA = '<RA_FULL>'
$RA7 = $RA.Substring(0, [Math]::Min(7, $RA.Length))
$Ir = "$Repo\\06_analysis\\02_control\\verif_matrix\\v5paper_imua\\run_$RA7"
$Ia = "$Repo\\06_analysis\\02_control\\v5_rerun\\imua_$RA7"
$Expected = "$Repo\\06_analysis\\02_control\\verif_matrix\\v5paper_imua\\imua_expected_imu_sensor.json"
$ExpectedSha256 = '<EXPECTED_SHA>'
$OwnG3 = '{G3_OWN}'   # [정의 A-13]: this path's 436.8 R4 H-11 G-3 output (R2)
$ImuaArgs = @('--tag-mode', 'imua', '--imua-ra', $RA, '--imua-expected', $Expected, '--imua-expected-sha256', $ExpectedSha256)
$AllowArgs = @('--allowed-src-changes', $AllowedSrc, '--allowed-src-changes-sha256', $AllowedSrcSha256)
"""

EXPECTED_RC = """$ExpectedRc = [ordered]@{
    seal          = @(0)
    imua_manifest = @(0)
    harness       = @(0, 1, 2)   # S-2 / S-15 / A-4 stops are findings; S-1 and HEAD are checked apart
    anchors       = @(0)         # [정의 A-12] (가): "해당 없음(A형)"
    d1            = @(0, 1)      # 2 = G-2 input missing, seal mismatch, S-12 or a sealed sha mismatch
    u3            = @(0, 1, 2)   # 2 includes S-2 of [정의 A-2] and S-11 of [정의 A-6]
}
$HeadCheckedSteps = @('harness', 'anchors', 'u3')
"""

FUNCTIONS = {
    "Test-PlaceholderHashes": r"""function Test-PlaceholderHashes {
    if ($AllowedSrcSha256 -notmatch '^[0-9a-f]{64}$') { Add-GateProblem "AllowedSrcSha256 is not 64-hex: $AllowedSrcSha256" }
    if ($ExpectedSha256 -notmatch '^[0-9a-f]{64}$') { Add-GateProblem "ExpectedSha256 is not 64-hex: $ExpectedSha256" }
    foreach ($pair in @(@('M4', $M4), @('R4', $R4), @('RA', $RA))) {
        if ($pair[1] -notmatch '^[0-9a-f]{40}$') { Add-GateProblem "$($pair[0]) is not a 40-hex commit: $($pair[1])" }
    }
}""",
    "Copy-Manifest": r"""function Copy-Manifest {
    # imua: the manifest is written by the imua-manifest step from the 2.1 folders of RA
}""",
    "Get-RequiredInputs": r"""function Get-RequiredInputs {
    # r11 2.1: H-1 1 + H-3 18 + H-4 4 A-type result files of RA; sealed expected file; [정의 A-13] own G-3 output
    $u3 = foreach ($name in $U3Names) { "$Ia\u3_${name}_V0.json"; "$Ia\u3_${name}_VB.json" }
    return [ordered]@{ result_files = @(@("$Ir\h1_d1.jsonl") + $u3 + ($U6Files | ForEach-Object { "$Ia\$_" }));
        expected = @($Expected); own_g3 = @($OwnG3) }
}""",
    "Test-RequiredInputs": r"""function Test-RequiredInputs {
    $inputs = Get-RequiredInputs
    $expectedCounts = @{ result_files = 23; expected = 1; own_g3 = 1 }
    foreach ($group in $inputs.Keys) {
        $files = @($inputs[$group])
        if ($files.Count -ne $expectedCounts[$group]) { Add-GateProblem "$group lists $($files.Count) files, $($expectedCounts[$group]) expected" }
        foreach ($file in $files) {
            if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { Add-GateProblem "$group missing: $file" }
        }
    }
    if ((Test-Path -LiteralPath $Expected -PathType Leaf) -and (Get-Sha256 $Expected) -ne $ExpectedSha256) {
        Add-GateProblem "expected imu_sensor file sha256 is not the sealed $ExpectedSha256 ([정의 A-6])"
    }
    if (Test-Path -LiteralPath $OwnG3 -PathType Leaf) {
        Copy-Item -LiteralPath $OwnG3 -Destination "$Out\g3_436.8_R4_own.json"
        Add-Content -LiteralPath "$Log\rc.tsv" "OWN_G3`t-`t0`t-`t$(Get-Sha256 $OwnG3)`t-"
    }
}""",
    "Assert-HarnessInputs": r"""function Assert-HarnessInputs {
    # [정의 A-4]: the three bundles are there and the A-type input check ran on 23 files without stops
    $doc = Read-JsonFile "$Out\harness.json"
    $bundles = Get-JsonValue $doc 'bundles'
    foreach ($bundle in 'H-1', 'H-3', 'H-4') {
        if ($null -eq (Get-JsonValue $bundles $bundle)) { throw "imua: bundle $bundle missing in harness.json" }
        if ((Get-JsonValue $bundles $bundle, 'missing_from_manifest') -eq $true) { throw "imua: bundle $bundle input missing" }
    }
    if ((Get-JsonValue $doc 'r4_input_check', 'expected_files') -ne 23) { throw 'imua: r4_input_check.expected_files is not 23' }
    if (@(Get-JsonValue $doc 'r4_input_check', 'stops').Where({ $null -ne $_ }).Count -gt 0) { throw 'imua: r4_input_check has stops' }
}""",
    "Assert-G3True": r"""function Assert-G3True {
    # [정의 A-13]: G-3 of A-type H-3 / H-4 = this path's 436.8 R4 H-11 G-3 output (copied at the start gate)
    if ((Get-JsonValue (Read-JsonFile "$Out\g3_436.8_R4_own.json") 'G-3') -ne $true) { throw 'own 436.8 G-3 is not true: H-3 / H-4 not judged' }
}""",
    "Invoke-Steps": r"""function Invoke-Steps {
    Invoke-Step 'seal' "$Out\seal.json" @("$P2\p2_4368.py", '--out', "$Out\seal.json", 'seal')
    Assert-StepOutput 'seal' "$Out\seal.json"

    Invoke-Step 'imua_manifest' "$Out\manifest.json" (@("$P2\p2_4368.py", '--out', "$Out\manifest.json", '--data-root', $Repo) + $ImuaArgs + @('imua-manifest'))
    Assert-StepOutput 'imua_manifest' "$Out\manifest.json"

    Invoke-Step 'harness' "$Out\harness.json" (@("$P2\p2_4368.py", '--out', "$Out\harness.json", '--data-root', $Repo) + $ImuaArgs + @('harness',
        '--manifest', "$Out\manifest.json", '--expect-head', $M4) + $AllowArgs)
    Assert-StepOutput 'harness' "$Out\harness.json"
    Assert-HarnessInputs

    # [정의 A-12] (가): the 436.8 bit anchors do not apply to A-type lines; the tool writes "해당 없음(A형)"
    Invoke-Step 'anchors' "$Out\anchors.json" (@("$P2\p2_4368.py", '--out', "$Out\anchors.json", '--data-root', $Repo) + $ImuaArgs + @('anchors',
        '--expect-head', $M4) + $AllowArgs)
    Assert-StepOutput 'anchors' "$Out\anchors.json"

    Assert-G3True

    Invoke-Step 'd1' "$Out\d1.json" (@("$P2\p2_x16.py", 'd1', '--expect-head', $M4) + $AllowArgs + @('--', '--h1', "$Ir\h1_d1.jsonl", '--out', "$Out\d1.json"))
    Assert-D1HeadCheck
    Assert-StepOutput 'd1' "$Out\d1.json"

    $u3Arguments = foreach ($name in $U3Names) { '--u3'; "V0=$Ia\u3_${name}_V0.json"; '--u3'; "VB=$Ia\u3_${name}_VB.json" }
    Invoke-Step 'u3' "$Out\u3.json" (@("$P2\p2_u3.py", '--out', "$Out\u3.json", '--data-root', $Repo, '--tag-mode', 'imua',
            '--imua-expected', $Expected, '--imua-expected-sha256', $ExpectedSha256) + $u3Arguments + @(
            '--u6', "ALL=$Ia\u6_b5_main_VB.json", '--u6', "ALL=$Ia\u6_b5_wide_VB.json",
            '--u6', "IND_LAS=$Ia\u6_b5_main_VB_IND_LAS.json", '--u6', "IND_LAS=$Ia\u6_b5_wide_VB_IND_LAS.json",
            '--h1', "$Ir\h1_d1.jsonl", '--expect-head', $M4) + $AllowArgs)
    Assert-StepOutput 'u3' "$Out\u3.json"
    Assert-U3Counts
}""",
}


def apply(text, edits):
    for old, new, count in edits:
        got = text.count(old)
        if got != count:
            raise SystemExit(f"{got} matches (want {count}) for {old[:90]!r}")
        text = text.replace(old, new)
    return text


def replace_function(text, name, new):
    pattern = re.compile(r"^function " + re.escape(name) + r"\b.*?^\}\n", re.S | re.M)
    if len(pattern.findall(text)) != 1:
        raise SystemExit(f"function {name}: not one match")
    return pattern.sub(lambda _m: new + "\n", text)


def read(p):
    raw = Path(p).read_bytes()
    return raw.decode("utf-8").replace("\r\n", "\n"), b"\r\n" in raw


def write(path, text, crlf, bases):
    data = (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")
    path.write_bytes(data)
    for label, (btext, bname) in bases.items():
        diff = difflib.unified_diff(btext.splitlines(keepends=True), text.splitlines(keepends=True),
                                    fromfile=bname, tofile=path.name)
        path.with_name(path.stem + f".diff_vs_{label}.txt").write_text("".join(diff), encoding="utf-8", newline="\n")
    print(path.name, hashlib.sha256(data).hexdigest()[:12])


def imua_harness(j2_text):
    text = j2_text
    lines = text.split("\n")
    idx = [i for i, ln in enumerate(lines) if ln.startswith("$AllowedSrcSha256 = ")]
    assert len(idx) == 1
    lines.insert(idx[0] + 1, NEW_VARS.rstrip("\n"))
    text = "\n".join(lines)
    m = re.compile(r"^\$ExpectedRc = \[ordered\]@\{.*?^\}\n\$HeadCheckedSteps = @\(.*?\)\n", re.S | re.M)
    assert len(m.findall(text)) == 1
    text = m.sub(lambda _m: EXPECTED_RC, text)
    for name, body in FUNCTIONS.items():
        text = replace_function(text, name, body)
    for old, new in (("$Out = \"$Repo\\$Base\\judge_j2_$($M4.Substring(0, 7))\\harness_path2\"\n",
                      "$Out = \"$Repo\\06_analysis\\02_control\\verif_matrix\\v5paper_imua\\judge_$($M4.Substring(0, 7))\\harness_path2\"\n"),
                     ("Write-Output \"path 2 done:", "Write-Output \"path 2 imua done:")):
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def main():
    r11, base_j2, base_j2c, out = (Path(x) for x in sys.argv[1:5])
    out.mkdir(parents=True, exist_ok=True)
    j2_r11, crlf = read(r11 / "run_j2_path2.ps1")
    j2c_r11, crlf_c = read(r11 / "run_j2c_path2.ps1")
    b_j2, _ = read(base_j2)
    b_j2c, _ = read(base_j2c)
    j2 = apply(j2_r11, J2_EDITS)
    write(out / "run_j2_path2.ps1", j2, crlf, {"r11": (j2_r11, "r11/run_j2_path2.ps1"), "base": (b_j2, base_j2.name)})
    j2c = apply(j2c_r11, J2C_EDITS)
    write(out / "run_j2c_path2.ps1", j2c, crlf_c, {"r11": (j2c_r11, "r11/run_j2c_path2.ps1"),
                                                    "base": (b_j2c, base_j2c.name)})
    h = imua_harness(j2)
    write(out / "run_imua_harness_path2.ps1", h, crlf, {"j2": (j2, "run_j2_path2.ps1")})


if __name__ == "__main__":
    main()
