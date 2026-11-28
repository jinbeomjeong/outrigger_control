"""I-H identity sample of the v5 paper A-type rerun (``imua_identity_sample``, P-7 part 2).

The population counts of the rules (868 / 2,228 / 968 lines, 22 / 18 / 4 cells) from the
tracked key files, a sample with one line per cell plus six, one eps per D-1 key, the same
sample for the same seed, and the CLI end to end from another folder (an existing ``--out`` is
refused).
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COUPLED = ROOT / "04_scripts" / "04_hydraulic" / "coupled"
if str(COUPLED) not in sys.path:
    sys.path.insert(0, str(COUPLED))

import imua_identity_sample as ih  # noqa: E402


@pytest.fixture(scope="module")
def lines() -> list[dict]:
    return ih.population(ROOT)


def test_population_matches_the_rules(lines) -> None:
    counts = Counter(line["bundle"] for line in lines)
    assert counts == ih.EXPECTED_LINES
    assert len({line["cell"] for line in lines}) == ih.N_CELL_LINES


def test_sample_covers_every_cell_once_plus_six(lines) -> None:
    sample = ih.select(lines)
    assert len(sample) == 50
    cells = Counter(line["cell"] for line in sample)
    assert set(cells) == {line["cell"] for line in lines}
    assert sum(cells.values()) - len(cells) == ih.N_RANDOM_LINES
    d1_keys = Counter((line["cell"], line["key"]) for line in sample if line["bundle"] == "D-1")
    assert max(d1_keys.values()) == 1  # one eps per D-1 key
    assert ih.select(lines) == sample  # the seed fixes it
    assert ih.select(lines, seed=1) != sample


def test_population_refuses_other_counts(lines, monkeypatch) -> None:
    monkeypatch.setitem(ih.EXPECTED_LINES, "U-6", 967)
    with pytest.raises(ih.InputError, match="U-6"):
        ih.population(ROOT)


def test_cli_end_to_end_from_another_folder(tmp_path) -> None:
    out = tmp_path / "ih.json"
    command = [sys.executable, "-I", "-B", str(COUPLED / "imua_identity_sample.py"),
               "--out", str(out), "--data-root", str(ROOT)]
    done = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True,
                          encoding="utf-8", timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    document = json.loads(out.read_text(encoding="utf-8"))
    assert document["sample_lines"] == 50 and document["population_lines"] == 4064
    assert document["sample_sha256"] == ih.canonical_sha256(document["sample"])
    again = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True,
                           encoding="utf-8", timeout=600)
    assert again.returncode == 2  # never overwritten
