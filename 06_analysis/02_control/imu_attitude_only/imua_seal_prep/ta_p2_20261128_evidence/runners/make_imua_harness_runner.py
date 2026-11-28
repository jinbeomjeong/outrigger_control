"""A-type harness judgement runner, path 2 (r11 3.5 (a)-(d)) = the J-2 path 2 draft with these changes only:

(a) --tag-mode imua on the judging steps (harness, u3) and the A-type inputs of RA (--imua-ra, --imua-expected),
(b) inputs = the 2.1 A-type result folders (run_<RA7>, v5_rerun/imua_<RA7>) and the manifest made by imua-manifest,
(c) only the [정의 A-4] steps are called: seal, imua_manifest, harness, d1 (H-1 / H-2 records), u3,
(d) output folder v5paper_imua/judge_<TA7>/harness_path2.
Functions are replaced whole; the rest of the J-2 text stays. A unified diff against the J-2 draft is written.
"""

import difflib
import re
import sys
from pathlib import Path

NEW_VARS = r"""$RA = '<RA_FULL>'
$RA7 = $RA.Substring(0, [Math]::Min(7, $RA.Length))
$Ir = "$Repo\06_analysis\02_control\verif_matrix\v5paper_imua\run_$RA7"
$Ia = "$Repo\06_analysis\02_control\v5_rerun\imua_$RA7"
$Expected = "$Repo\06_analysis\02_control\verif_matrix\v5paper_imua\imua_expected_imu_sensor.json"
$ImuaArgs = @('--tag-mode', 'imua', '--imua-ra', $RA, '--imua-expected', $Expected)
"""

EXPECTED_RC = """$ExpectedRc = [ordered]@{
    seal          = @(0)
    imua_manifest = @(0)
    harness       = @(0, 1, 2)   # S-2 / S-15 / A-4 stops are findings; S-1 and HEAD are checked apart
    d1            = @(0, 1)      # 2 = G-2 input missing, seal mismatch or S-12 (p2_d1 / wrapper)
    u3            = @(0, 1, 2)   # 2 includes S-2 of [정의 A-2]
}
$HeadCheckedSteps = @('harness', 'u3')
"""

FUNCTIONS = {
    "Test-PlaceholderHashes": r"""function Test-PlaceholderHashes {
    foreach ($pair in @(@('M4', $M4), @('R4', $R4), @('RA', $RA))) {
        if ($pair[1] -notmatch '^[0-9a-f]{40}$') { Add-GateProblem "$($pair[0]) is not a 40-hex commit: $($pair[1])" }
    }
}""",
    "Copy-Manifest": r"""function Copy-Manifest {
    # imua: the manifest is written by the imua-manifest step (step 1b) from the 2.1 folders of RA
}""",
    "Get-RequiredInputs": r"""function Get-RequiredInputs {
    # r11 2.1: H-1 1 + H-3 18 + H-4 4 A-type result files of RA and the sealed expected imu_sensor file
    $u3 = foreach ($name in $U3Names) { "$Ia\u3_${name}_V0.json"; "$Ia\u3_${name}_VB.json" }
    return [ordered]@{ result_files = @(@("$Ir\h1_d1.jsonl") + $u3 + ($U6Files | ForEach-Object { "$Ia\$_" }));
        expected = @($Expected) }
}""",
    "Test-RequiredInputs": r"""function Test-RequiredInputs {
    $inputs = Get-RequiredInputs
    $expectedCounts = @{ result_files = 23; expected = 1 }
    foreach ($group in $inputs.Keys) {
        $files = @($inputs[$group])
        if ($files.Count -ne $expectedCounts[$group]) { Add-GateProblem "$group lists $($files.Count) files, $($expectedCounts[$group]) expected" }
        foreach ($file in $files) {
            if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { Add-GateProblem "$group missing: $file" }
        }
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
    # not called under imua (g3 / H-11 is outside [정의 A-4]; the identity gate is I-H, 3.5)
}""",
    "Invoke-Steps": r"""function Invoke-Steps {
    Invoke-Step 'seal' "$Out\seal.json" @("$P2\p2_4368.py", '--out', "$Out\seal.json", 'seal')
    Assert-StepOutput 'seal' "$Out\seal.json"

    Invoke-Step 'imua_manifest' "$Out\manifest.json" (@("$P2\p2_4368.py", '--out', "$Out\manifest.json", '--data-root', $Repo) + $ImuaArgs + @('imua-manifest'))
    Assert-StepOutput 'imua_manifest' "$Out\manifest.json"

    Invoke-Step 'harness' "$Out\harness.json" (@("$P2\p2_4368.py", '--out', "$Out\harness.json", '--data-root', $Repo) + $ImuaArgs + @('harness',
        '--manifest', "$Out\manifest.json", '--expect-head', $M4, '--allowed-src-changes', $AllowedSrc))
    Assert-StepOutput 'harness' "$Out\harness.json"
    Assert-HarnessInputs

    Invoke-Step 'd1' "$Out\d1.json" @("$P2\p2_x16.py", 'd1', '--expect-head', $M4, '--allowed-src-changes', $AllowedSrc, '--', '--h1', "$Ir\h1_d1.jsonl", '--out', "$Out\d1.json")
    Assert-D1HeadCheck
    Assert-StepOutput 'd1' "$Out\d1.json"

    $u3Arguments = foreach ($name in $U3Names) { '--u3'; "V0=$Ia\u3_${name}_V0.json"; '--u3'; "VB=$Ia\u3_${name}_VB.json" }
    Invoke-Step 'u3' "$Out\u3.json" (@("$P2\p2_u3.py", '--out', "$Out\u3.json", '--data-root', $Repo, '--tag-mode', 'imua',
            '--imua-expected', $Expected) + $u3Arguments + @(
            '--u6', "ALL=$Ia\u6_b5_main_VB.json", '--u6', "ALL=$Ia\u6_b5_wide_VB.json",
            '--u6', "IND_LAS=$Ia\u6_b5_main_VB_IND_LAS.json", '--u6', "IND_LAS=$Ia\u6_b5_wide_VB_IND_LAS.json",
            '--h1', "$Ir\h1_d1.jsonl", '--expect-head', $M4, '--allowed-src-changes', $AllowedSrc))
    Assert-StepOutput 'u3' "$Out\u3.json"
    Assert-U3Counts
}""",
}

LINE_EDITS = [
    ("$AllowedSrc = ", None),   # marker: NEW_VARS go after the $AllowedSrc line
    ("$Out = \"$Repo\\$Base\\judge_j2_$($M4.Substring(0, 7))\\harness_path2\"\n",
     "$Out = \"$Repo\\06_analysis\\02_control\\verif_matrix\\v5paper_imua\\judge_$($M4.Substring(0, 7))\\harness_path2\"\n"),
    ("Write-Output \"path 2 done:", "Write-Output \"path 2 imua done:"),
]


def replace_function(text: str, name: str, new: str) -> str:
    pattern = re.compile(r"^function " + re.escape(name) + r"\b.*?^\}\n", re.S | re.M)
    found = pattern.findall(text)
    if len(found) != 1:
        raise SystemExit(f"function {name}: {len(found)} matches")
    return pattern.sub(lambda _m: new + "\n", text)


def main() -> None:
    j2 = Path(sys.argv[1])
    out = Path(sys.argv[2])
    raw = j2.read_bytes()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8").replace("\r\n", "\n")
    base = text
    lines = text.split("\n")
    idx = [i for i, ln in enumerate(lines) if ln.startswith("$AllowedSrc = ")]
    assert len(idx) == 1
    lines.insert(idx[0] + 1, NEW_VARS.rstrip("\n"))
    text = "\n".join(lines)
    m = re.compile(r"^\$ExpectedRc = \[ordered\]@\{.*?^\}\n\$HeadCheckedSteps = @\(.*?\)\n", re.S | re.M)
    assert len(m.findall(text)) == 1
    text = m.sub(lambda _m: EXPECTED_RC, text)
    for name, body in FUNCTIONS.items():
        text = replace_function(text, name, body)
    for old, new in LINE_EDITS[1:]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    out.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    diff = difflib.unified_diff(base.splitlines(keepends=True), text.splitlines(keepends=True),
                                fromfile=j2.name, tofile=out.name)
    out.with_suffix(".diff.txt").write_text("".join(diff), encoding="utf-8", newline="\n")
    print("written", out.name)


if __name__ == "__main__":
    main()
