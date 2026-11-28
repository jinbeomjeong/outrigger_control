"""436.9 edition 8 judge rules (``jp3_remedy_spec_v8_rules.md``, sha256 35f9eba8...): the pure
counting rules of the census (5.2, 6.2 .. 6.4, 10) and of the held-out G' (7.3 .. 7.6).

No file is read here; the judge tool ``jp3_ed8_judge.py`` reads the lines, makes the per-unit
inputs and calls these functions. Every function takes plain mappings so the synthetic tests
(``05_tests/unit/test_ed8_judge_rules.py``) can feed them directly.

Census (spec 5.2, 6.2):

* A unit is (setting, row, phase) of one stage line; its verdict is "base pass and treatment
  fail" (6.1). A base failure is never counted (a record).
* Merging, once over the whole census: (a) the same treatment ``commands_sha256`` merges units
  across stages and settings; (b) the eps 0 and 0.001 units of the same (setting, row) merge
  whatever their hashes; (c) the merged unit belongs to the first stage in C-J, C-S, C-D, C-G
  order; (d) opportunity = a member's base passes, failure = a member's base passes and its
  treatment fails; (e) its layer is E when a member's V0 layer is E; (f) a line without a hash
  (an error line) is not merged and makes its stage not judgeable.
* Count cells: the stage owning the merged unit, except a C-D owned VBN failure is counted in
  the C-G cell (5.2). Every cell allows 0 failures. A layer with no opportunity is "해당 없음"
  (a record, never a status); a stage whose layers have no opportunity at all is not judgeable.

G' (spec 7.3 .. 7.5): the stage 5 order (first alias, layer counts, E merged into N below 16,
n_N below 200 not judgeable, A/A same layer within 3 tries, E A/A check before N, CP95 and
n_AA = 0 stops, Jeffreys predictive k_N, k_E = 1), the frozen ``ho_k_selection`` record and
the stage 8 judgement (second alias by hash before any count, k_N recomputed from the frozen
A/A values, "해당 없음" per layer, not judgeable when G' has no opportunity at all).

Status order (spec 10): failed > setting_defect > not_judgeable > pass.

Edition 9 implementation (436.9 판 9, not sealed; ``ed9_design/control_d1_rule/report.md``,
``ed9_design/stats_aa_j7/report.md``, edition 8 closing judgement 4.1):

* G' slot identity (closing 4.1, a judge defect of T8''''): a slot is (source, slot key), the
  string :func:`slot_id`; the rules read the ``slot`` field of a slot or unit as that identity
  and refuse a repeated one (:func:`stage5_selection`, :func:`heldout_judgement`).
* A/A pairing (stats 2.2): :data:`PAIRING_OWN_LAYER` is the edition 8 7.4 reading (the first
  of three candidates in the slot's own layer); :data:`PAIRING_BASE_LAYER` takes the first
  candidate of the slot's order and counts it in the slot's base V0(o) layer, no retry (a
  pre-treatment covariate; the candidate's own layer is a record).
* Record mode (stats "위임 필요 python"): :func:`aa_breakdown` counts x and n of the decided
  pairs per layer and per source, phase, shape and item group (a record, never a status).
"""
from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence

STAGES = ("C-J", "C-S", "C-D", "C-G")
"""Spec 6.2 (c): the stage order of a merged unit's owner."""
LAYER_E, LAYER_N = "E", "N"
LAYERS = (LAYER_E, LAYER_N)
NOT_APPLICABLE = "not_applicable"
"""Spec 5.2 / 7.3 "해당 없음": a layer without opportunity (a record, not a status)."""
STATUS_ORDER = ("failed", "setting_defect", "not_judgeable", "pass")
CENSUS_ALLOWED_FAILURES = 0
EPS_MERGE_PHASES = ("e0", "e0.001")
"""Spec 6.2 (b): the eps phases merged within one (setting, row)."""
COUNT_STAGES = ("C-J", "C-S", "C-G")
"""Spec 5.3 "6칸": the count cells are these three stages x two layers."""

# --- interpretations under review (2026-11-26 확인 필요 1 .. 3; one place each) ------------
D_OWNER_COUNT_CELL = "C-G"
"""확인 필요 3: a C-D owned merged unit (the VBN D lines against V0) counts its opportunity
and its failure in this cell (5.2 "단계 소유와 집계 칸이 다르다"); C-D itself is judged on its
lines (J-P3a, FAULT) by the judge tool."""
AA_MATCH_LAYERS = "original"
"""확인 필요 1 (a): the A/A "같은 층" test uses the slot's own stage 5 layer even when E is
merged into N afterwards (``"original"``); ``"merged"`` would match every candidate after a
merge (all N)."""
AA_SAME_HASH_TRIES_NEXT = False
"""확인 필요 1 (b): the first same-layer candidate whose hash equals the condition's is left
out of the A/A opportunities (a record) and the next candidate is not tried (False)."""
MDE_POWER = 0.80
"""확인 필요 2: MDE80 = the least rate p with P(Bin(n, p) > k) >= this power
(:func:`minimum_detectable_rate`)."""
# ------------------------------------------------------------------------------------------
N_MIN_E = 16
N_MIN_N = 200
AA_MAX_TRIES = 3
AA_E_STOP_FAILURES = 2
ALPHA = 0.025
CP_CONFIDENCE = 0.95
CP_STOP_UPPER = 0.025
K_E = 1
JEFFREYS_PRIOR = 0.5
SLOT_ID_SEPARATOR = "|"
""":func:`slot_id`: ``<source>|<slot key>`` (a source label holds no separator, so the id is
unique whenever (source, slot key) is)."""
PAIRING_OWN_LAYER = "own_layer_three_tries"
"""Edition 8 spec 7.4: the first of at most three candidates in the slot's own layer."""
PAIRING_BASE_LAYER = "base_layer_first"
"""Edition 9 design (stats 2.2): the first candidate, counted in the slot's base layer."""
PAIRINGS = (PAIRING_OWN_LAYER, PAIRING_BASE_LAYER)
BREAKDOWN_DIMENSIONS = ("source", "phase_condition", "phase_candidate", "shape", "item_group",
                        "item_group_exclusive")
""":func:`aa_breakdown`: the record keys a slot's ``record`` carries, then the decided
candidate's ``aa_groups`` (overlapping) and ``aa_group_exclusive`` (one per pair)."""
RECORD_DIMENSIONS = BREAKDOWN_DIMENSIONS[:4]


class RuleInputError(ValueError):
    """A unit input that the rules cannot read (a missing or malformed field)."""


# ------------------------------------------------------------------------------ status
def status_of(basis: Mapping[str, Sequence]) -> str:
    """Spec 10 order over the basis lists ``failures``, ``setting_defects``,
    ``not_judgeable`` (each must be present: a missing list is an input error, never empty)."""
    for name in ("failures", "setting_defects", "not_judgeable"):
        if name not in basis:
            raise RuleInputError(f"status basis without {name!r}")
    if basis["failures"]:
        return "failed"
    if basis["setting_defects"]:
        return "setting_defect"
    if basis["not_judgeable"]:
        return "not_judgeable"
    return "pass"


# ------------------------------------------------------------------------------ merging
UNIT_FIELDS = ("id", "stage", "setting", "row", "phase", "commands_sha256", "base_pass",
               "treatment_fail", "layer")
"""The fields of a census unit input (``commands_sha256`` None marks an error line)."""


def _checked_unit(unit: Mapping) -> Mapping:
    missing = [name for name in UNIT_FIELDS if name not in unit]
    if missing:
        raise RuleInputError(f"unit {unit.get('id')!r} without {missing}")
    if unit["stage"] not in STAGES:
        raise RuleInputError(f"unit {unit['id']!r}: stage {unit['stage']!r}")
    if unit["layer"] not in LAYERS:
        raise RuleInputError(f"unit {unit['id']!r}: layer {unit['layer']!r}")
    for name in ("base_pass", "treatment_fail"):
        if not isinstance(unit[name], bool):
            raise RuleInputError(f"unit {unit['id']!r}: {name} {unit[name]!r} is not a bool")
    return unit


class _UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))

    def find(self, index: int) -> int:
        while self.parent[index] != index:
            self.parent[index] = self.parent[self.parent[index]]
            index = self.parent[index]
        return index

    def union(self, first: int, second: int) -> None:
        root_first, root_second = self.find(first), self.find(second)
        if root_first != root_second:
            self.parent[max(root_first, root_second)] = min(root_first, root_second)


def merge_units(units: Iterable[Mapping]) -> dict:
    """Spec 6.2 (a) .. (f) over all census units at once.

    Returns:
        ``merged``: one entry per merged unit (``members``, ``owner_stage``, ``opportunity``,
        ``failure``, ``layer``, ``merged_by``), ``error_units``: the units without a hash
        (never merged), ``not_judgeable_stages``: the stages that hold an error unit.

    Raises:
        RuleInputError: A unit without one of :data:`UNIT_FIELDS` or with a bad value.
    """
    checked = [_checked_unit(unit) for unit in units]
    errors = [unit for unit in checked if unit["commands_sha256"] is None]
    hashed = [unit for unit in checked if unit["commands_sha256"] is not None]
    forest = _UnionFind(len(hashed))
    reasons: dict[int, set[str]] = defaultdict(set)
    by_hash: dict[str, int] = {}
    by_eps_pair: dict[tuple[str, str], int] = {}
    for index, unit in enumerate(hashed):
        first = by_hash.setdefault(unit["commands_sha256"], index)
        if first != index:
            forest.union(first, index)
            reasons[index].add("hash")
            reasons[first].add("hash")
        if unit["phase"] in EPS_MERGE_PHASES:
            pair = (unit["setting"], unit["row"])
            first = by_eps_pair.setdefault(pair, index)
            if first != index:
                forest.union(first, index)
                reasons[index].add("eps")
                reasons[first].add("eps")
    groups: dict[int, list[int]] = defaultdict(list)
    for index in range(len(hashed)):
        groups[forest.find(index)].append(index)
    merged = [_merged_entry([hashed[i] for i in members],
                            sorted(set().union(*(reasons[i] for i in members))))
              for _, members in sorted(groups.items())]
    return {"merged": merged, "error_units": [dict(unit) for unit in errors],
            "not_judgeable_stages": sorted({unit["stage"] for unit in errors},
                                           key=STAGES.index)}


def _merged_entry(members: list[Mapping], merged_by: list[str]) -> dict:
    owner = min((member["stage"] for member in members), key=STAGES.index)
    is_opportunity = any(member["base_pass"] for member in members)
    is_failure = any(member["base_pass"] and member["treatment_fail"] for member in members)
    layer = LAYER_E if any(member["layer"] == LAYER_E for member in members) else LAYER_N
    count_cell = D_OWNER_COUNT_CELL if owner == "C-D" else owner
    return {"members": [member["id"] for member in members], "owner_stage": owner,
            "opportunity": is_opportunity, "failure": is_failure, "layer": layer,
            "merged_by": merged_by, "count_cell": count_cell}


# ------------------------------------------------------------------------------ census cells
def census_cells(merge: Mapping) -> dict:
    """Spec 5.2 count cells (:data:`COUNT_STAGES` x layer) of a :func:`merge_units` result.

    A merged unit counts its opportunity and failure in its ``count_cell`` (the owner stage,
    C-G for a C-D owner). A cell without opportunity is :data:`NOT_APPLICABLE` (0 <= k, a
    record); a failure there cannot happen (a failure needs a passing base).

    Returns:
        ``cells``: ``{stage: {layer: {"opportunities", "failures", "state"}}}`` with state
        ``fail`` / ``pass`` / :data:`NOT_APPLICABLE`; ``stage_status``: per count stage
        ``failed`` / ``not_judgeable`` (no opportunity in either layer, or an error unit of a
        stage counted there) / ``pass``.
    """
    cells = {stage: {layer: {"opportunities": 0, "failures": 0} for layer in LAYERS}
             for stage in COUNT_STAGES}
    for unit in merge["merged"]:
        cell = cells[unit["count_cell"]][unit["layer"]]
        cell["opportunities"] += unit["opportunity"]
        cell["failures"] += unit["failure"]
    error_cells = {D_OWNER_COUNT_CELL if stage == "C-D" else stage
                   for stage in merge["not_judgeable_stages"]}
    stage_status = {}
    for stage in COUNT_STAGES:
        for cell in cells[stage].values():
            if cell["failures"] > CENSUS_ALLOWED_FAILURES:
                cell["state"] = "fail"
            elif cell["opportunities"] == 0:
                cell["state"] = NOT_APPLICABLE
            else:
                cell["state"] = "pass"
        stage_status[stage] = _stage_status(cells[stage], stage in error_cells)
    return {"cells": cells, "stage_status": stage_status}


def _stage_status(layers: Mapping, has_error_unit: bool) -> str:
    if any(cell["state"] == "fail" for cell in layers.values()):
        return "failed"
    if has_error_unit or all(cell["opportunities"] == 0 for cell in layers.values()):
        return "not_judgeable"
    return "pass"


def selection_used_cells(merge: Mapping, selection_unit_ids: Iterable[str]) -> dict:
    """Spec 5.2 / 13 13 record: opportunities and failures of the merged units with a member
    among the selection-used units, and of the others."""
    selected = set(selection_unit_ids)
    out = {"selection_used": {"opportunities": 0, "failures": 0},
           "other": {"opportunities": 0, "failures": 0}}
    for unit in merge["merged"]:
        cell = out["selection_used" if selected & set(unit["members"]) else "other"]
        cell["opportunities"] += unit["opportunity"]
        cell["failures"] += unit["failure"]
    return out


# ------------------------------------------------------------------------------ statistics
def _log_beta(first: float, second: float) -> float:
    return math.lgamma(first) + math.lgamma(second) - math.lgamma(first + second)


def beta_binomial_pmf(count: int, trials: int, alpha: float, beta: float) -> float:
    """P(X = count) of BetaBin(trials, alpha, beta)."""
    if not 0 <= count <= trials:
        return 0.0
    log_choose = (math.lgamma(trials + 1) - math.lgamma(count + 1)
                  - math.lgamma(trials - count + 1))
    return math.exp(log_choose + _log_beta(count + alpha, trials - count + beta)
                    - _log_beta(alpha, beta))


def jeffreys_predictive_k(n_units: int, x_aa: int, n_aa: int, alpha: float = ALPHA) -> int:
    """Spec 7.5: the least k with P(BetaBin(n, x_AA + 0.5, n_AA - x_AA + 0.5) > k) <= alpha.

    Raises:
        RuleInputError: n_AA = 0 (no A/A floor: the caller stops first), x_AA outside
            [0, n_AA] or a negative n.
    """
    if n_aa <= 0:
        raise RuleInputError("n_AA = 0: no A/A floor (spec 7.4 stops before k)")
    if not 0 <= x_aa <= n_aa or n_units < 0:
        raise RuleInputError(f"x_AA {x_aa}, n_AA {n_aa}, n {n_units}")
    first = x_aa + JEFFREYS_PRIOR
    second = n_aa - x_aa + JEFFREYS_PRIOR
    cumulative = 0.0
    for k in range(n_units + 1):
        cumulative += beta_binomial_pmf(k, n_units, first, second)
        if 1.0 - cumulative <= alpha:
            return k
    return n_units


def _binomial_cdf(count: int, trials: int, probability: float) -> float:
    total = 0.0
    for k in range(count + 1):
        log_term = (math.lgamma(trials + 1) - math.lgamma(k + 1) - math.lgamma(trials - k + 1))
        if probability in (0.0, 1.0):
            term = float((probability == 0.0 and k == 0)
                         or (probability == 1.0 and k == trials))
        else:
            term = math.exp(log_term + k * math.log(probability)
                            + (trials - k) * math.log1p(-probability))
        total += term
    return min(total, 1.0)


def clopper_pearson_upper(failures: int, trials: int,
                          confidence: float = CP_CONFIDENCE) -> float:
    """One-sided Clopper-Pearson upper bound (bisection on the binomial CDF).

    Raises:
        RuleInputError: No trials or failures outside [0, trials].
    """
    if trials <= 0 or not 0 <= failures <= trials:
        raise RuleInputError(f"Clopper-Pearson of {failures} / {trials}")
    if failures == trials:
        return 1.0
    tail = 1.0 - confidence
    low, high = 0.0, 1.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if _binomial_cdf(failures, trials, middle) > tail:
            low = middle
        else:
            high = middle
    return high


def _binomial_tail_above(count: int, trials: int, probability: float) -> float:
    return 1.0 - _binomial_cdf(count, trials, probability)


MDE80_DEFINITION = ("spec 7.5 MDE80: least p with P(Bin(n, p) > k) >= 0.8, independent units, "
                    "k the frozen layer k; published table used n_AA = n_N "
                    "(f4_checks.py:43-44)")
"""The definition (user decision 2026-11-26, stats T8 check Q1-a), recorded in
``ho_k_selection`` as ``mde80_definition``."""


def minimum_detectable_rate(n_units: int, k: int, power: float = MDE_POWER) -> float | None:
    """Spec 7.5 MDE80 (:data:`MDE80_DEFINITION`): the least failure rate p with
    P(Bin(n, p) > k) >= ``power`` (bisection), independent units, k the layer's k. The
    published 7.5 table used n_AA = n_N (stats ``f4_checks.py`` 43-44). None when n <= k
    (nothing detectable)."""
    if n_units <= k:
        return None
    low, high = 0.0, 1.0
    for _ in range(200):
        middle = 0.5 * (low + high)
        if _binomial_tail_above(k, n_units, middle) >= power:
            high = middle
        else:
            low = middle
    return high


# ------------------------------------------------------------------------------ G' stage 5
def slot_id(source: str, slot_key: str) -> str:
    """The identity of a G' slot (edition 8 closing 4.1): ``<source>|<slot key>``.

    Raises:
        RuleInputError: A source label holding :data:`SLOT_ID_SEPARATOR` or an empty one.
    """
    if not source or SLOT_ID_SEPARATOR in str(source):
        raise RuleInputError(f"slot source {source!r}")
    return f"{source}{SLOT_ID_SEPARATOR}{slot_key}"


def _refuse_repeated(ids: Iterable[str], what: str) -> None:
    seen: set[str] = set()
    repeated: set[str] = set()
    for item in ids:
        if item in seen:
            repeated.add(item)
        seen.add(item)
    if repeated:
        examples = sorted(repeated)[:2]
        raise RuleInputError(f"{len(repeated)} repeated {what} ids, e.g. {examples}")


SLOT_FIELDS = ("slot", "first_alias", "layer", "base_pass", "aa_candidates", "aa_order_length")
"""``slot``: the slot identity (:func:`slot_id`, unique over the input); ``aa_order_length``:
the number of A/A candidates of the slot in the sealed key file (``len(aa_order)``, or of its
same-shape order); the tries a slot needs are ``min(3, aa_order_length)``."""
CANDIDATE_FIELDS = ("layer", "hash_equal", "aa_fail")
"""A candidate's ``layer`` is the judge tool's own 6.3 reading of the candidate V0 line
(``reapproach_starts``), never a value the runner passed."""


def _checked_slot(slot: Mapping) -> Mapping:
    missing = [name for name in SLOT_FIELDS if name not in slot]
    if missing:
        raise RuleInputError(f"slot {slot.get('slot')!r} without {missing}")
    if slot["layer"] not in LAYERS or not isinstance(slot["base_pass"], bool):
        raise RuleInputError(f"slot {slot['slot']!r}: layer / base_pass")
    if not isinstance(slot["first_alias"], bool):
        raise RuleInputError(f"slot {slot['slot']!r}: first_alias {slot['first_alias']!r}")
    length = slot["aa_order_length"]
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        raise RuleInputError(f"slot {slot['slot']!r}: aa_order_length {length!r}")
    for candidate in slot["aa_candidates"][:AA_MAX_TRIES]:
        missing = [name for name in CANDIDATE_FIELDS if name not in candidate]
        if missing or candidate["layer"] not in LAYERS:
            raise RuleInputError(f"slot {slot['slot']!r}: A/A candidate {missing or 'layer'}")
    return slot


def aa_pair_base_layer(slot: Mapping) -> dict:
    """Edition 9 design (stats 2.2, :data:`PAIRING_BASE_LAYER`): the first candidate of the
    slot's order is its A/A pair, counted in the slot's base layer whatever the candidate's
    own layer (``candidate_layer``, a record); no retry.

    ``state``: ``pair`` (an opportunity), ``same_hash`` (excluded, a record, no next try),
    ``candidate_not_run`` (the candidate line is missing: never read as "no opportunity"),
    ``none_in_layer`` (the order is empty: no A/A candidate at all, a record).

    Raises:
        RuleInputError: The chosen pair has no boolean ``aa_fail``.
    """
    provided = list(slot["aa_candidates"][:1])
    ignored = max(0, len(slot["aa_candidates"]) - 1)
    if not provided:
        state = "none_in_layer" if slot["aa_order_length"] == 0 else "candidate_not_run"
        return {"state": state, "tries": 0, "crossed": [], "ignored_after": 0}
    candidate = provided[0]
    crossed = [1] if candidate["layer"] != slot["layer"] else []
    common = {"tries": 1, "crossed": crossed, "candidate_layer": candidate["layer"],
              "ignored_after": ignored}
    if candidate["hash_equal"] is True:
        return {"state": "same_hash", **common, "same_layer_after": False}
    if not isinstance(candidate["aa_fail"], bool):
        raise RuleInputError(f"slot {slot['slot']!r}: A/A pair 1 without aa_fail")
    return {"state": "pair", **common, "aa_fail": candidate["aa_fail"],
            "aa_groups": list(candidate.get("aa_groups") or []),
            "aa_group_exclusive": candidate.get("aa_group_exclusive")}


def required_tries(slot: Mapping) -> int:
    """Spec 7.4: a slot looks at most three candidates of its key file order."""
    return min(AA_MAX_TRIES, slot["aa_order_length"])


def aa_pair_of(slot: Mapping, *, any_layer: bool = False) -> dict:
    """Spec 7.4: the A/A pair of one slot - the first of at most three candidates (seed order)
    in the slot's own layer (every candidate when ``any_layer``: :data:`AA_MATCH_LAYERS`
    ``"merged"`` after a merge).

    ``state``: ``pair`` (an opportunity, ``aa_fail`` read), ``same_hash`` (excluded, a
    record; :data:`AA_SAME_HASH_TRIES_NEXT`), ``none_in_layer`` (no A/A opportunity, a
    record). Records: ``crossed`` (the tries of the other layer), ``ignored_after`` (candidates
    the runner ran beyond the decided try - never read) and, for ``same_hash``,
    ``same_layer_after`` (a later provided candidate of the same layer existed; key order only).

    Raises:
        RuleInputError: The chosen pair has no boolean ``aa_fail`` (a V0 line not run or not
            judged is never read as a pass), or fewer candidates than :func:`required_tries`
            were provided and every provided one crossed (a missing aa2 / aa3 line is never
            read as "no A/A opportunity"; stats Q2-c).
    """
    provided = list(slot["aa_candidates"][:AA_MAX_TRIES])
    crossed, same_hash = [], []
    for tries, candidate in enumerate(provided, start=1):
        if not any_layer and candidate["layer"] != slot["layer"]:
            crossed.append(tries)
            continue
        later = provided[tries:]
        if candidate["hash_equal"] is True:
            if AA_SAME_HASH_TRIES_NEXT:
                same_hash.append(tries)
                continue
            return {"state": "same_hash", "tries": tries, "crossed": crossed,
                    "ignored_after": len(later),
                    "same_layer_after": any(c["layer"] == slot["layer"] for c in later)}
        if not isinstance(candidate["aa_fail"], bool):
            raise RuleInputError(f"slot {slot['slot']!r}: A/A pair {tries} without aa_fail")
        return {"state": "pair", "tries": tries, "crossed": crossed,
                "aa_fail": candidate["aa_fail"], "ignored_after": len(later),
                **({"same_hash": same_hash} if same_hash else {}),
                **({"aa_groups": list(candidate["aa_groups"] or []),
                    "aa_group_exclusive": candidate.get("aa_group_exclusive")}
                   if "aa_groups" in candidate else {})}
    if same_hash:
        return {"state": "same_hash", "tries": same_hash[-1], "crossed": crossed,
                "same_hash": same_hash, "ignored_after": 0, "same_layer_after": False}
    if len(provided) < required_tries(slot):
        raise RuleInputError(f"slot {slot['slot']!r}: {len(provided)} A/A candidates provided, "
                             f"{required_tries(slot)} needed (all provided crossed)")
    return {"state": "none_in_layer", "tries": len(crossed), "crossed": crossed,
            "ignored_after": 0}


def aa_summary(slots: list[Mapping], pairs: Mapping[str, dict]) -> dict:
    """Stats Q2-d record: per slot layer the same-hash slots, those with a later same-layer
    candidate, the crossed tries and the slots without an A/A pair in their layer."""
    out = {layer: {"same_hash_slots": 0, "same_hash_with_same_layer_after": 0,
                   "crossed_tries": 0, "none_in_layer_slots": 0, "pairs": 0,
                   "candidate_not_run_slots": 0}
           for layer in LAYERS}
    for slot in slots:
        pair, counts = pairs[slot["slot"]], out[slot["layer"]]
        counts["crossed_tries"] += len(pair["crossed"])
        counts["pairs"] += pair["state"] == "pair"
        counts["none_in_layer_slots"] += pair["state"] == "none_in_layer"
        counts["candidate_not_run_slots"] += pair["state"] == "candidate_not_run"
        if pair["state"] == "same_hash":
            counts["same_hash_slots"] += 1
            counts["same_hash_with_same_layer_after"] += bool(pair.get("same_layer_after"))
    return out


def aa_breakdown(slots: Iterable[Mapping], pairs: Mapping[str, dict]) -> dict:
    """Record mode (stats "위임 필요 python"; never a status): per slot layer, the decided A/A
    pairs (state ``pair`` of a slot whose base passes) counted as ``n`` and their failures as
    ``x``, by each of :data:`BREAKDOWN_DIMENSIONS`.

    A slot's ``record`` gives ``source``, ``phase_condition``, ``phase_candidate`` and
    ``shape``; ``item_group`` counts a pair once in every group of its ``aa_groups`` (the
    groups of the decided candidate's failed and recorded items) and ``item_group_exclusive``
    once in its ``aa_group_exclusive`` (none: not counted), so their ``x`` are the pairs showing
    the group and their ``n`` the layer's pairs. A slot without a ``record`` is counted under
    ``"unknown"``.
    """
    out: dict[str, dict] = {layer: {"n": 0, "x": 0, **{name: {} for name in
                                                        BREAKDOWN_DIMENSIONS}}
                            for layer in LAYERS}
    for slot in slots:
        pair = pairs[slot["slot"]]
        if not slot["base_pass"] or pair["state"] != "pair":
            continue
        layer = out[slot["layer"]]
        layer["n"] += 1
        layer["x"] += pair["aa_fail"]
        record = slot.get("record") or {}
        for name in RECORD_DIMENSIONS:
            cell = layer[name].setdefault(str(record.get(name, "unknown")), {"n": 0, "x": 0})
            cell["n"] += 1
            cell["x"] += pair["aa_fail"]
        for group in pair.get("aa_groups") or []:
            layer["item_group"].setdefault(group, {"n": 0, "x": 0})["x"] += 1
        exclusive = pair.get("aa_group_exclusive")
        if exclusive is not None:
            layer["item_group_exclusive"].setdefault(exclusive, {"n": 0, "x": 0})["x"] += 1
    for layer in out.values():
        for name in ("item_group", "item_group_exclusive"):
            for cell in layer[name].values():
                cell["n"] = layer["n"]
    return out


def _layer_counts(slots: list[Mapping], pairs: Mapping[str, dict], merged: bool) -> dict:
    counts = {layer: {"n": 0, "x_aa": 0, "n_aa": 0} for layer in LAYERS}
    for slot in slots:
        layer = LAYER_N if merged else slot["layer"]
        counts[layer]["n"] += slot["base_pass"]
        pair = pairs[slot["slot"]]
        if slot["base_pass"] and pair["state"] == "pair":
            counts[layer]["n_aa"] += 1
            counts[layer]["x_aa"] += pair["aa_fail"]
    return counts


def _pair_of(slot: Mapping, pairing: str) -> dict:
    if pairing == PAIRING_BASE_LAYER:
        return aa_pair_base_layer(slot)
    return aa_pair_of(slot)


def stage5_selection(slots: Iterable[Mapping], *, pairing: str = PAIRING_OWN_LAYER) -> dict:
    """Spec 7.3 step order and 7.4 / 7.5 on the stage 5 V0 slots.

    A slot's A/A pair counts only when its condition V0 passes (a unit needs a passing base,
    6.1). Order: (1) drop the first aliases, count n_E, n_N; (2) n_E < 16 merges E into N;
    (3) n_N < 200 (after merging) is not judgeable; (4a) E not merged: A/A failures >= 2
    stop, n_AA,E = 0 merges E into N; (4b) N (merged values): n_AA,N = 0 stops, CP95 > 0.025
    stops; (5) k_N (Jeffreys predictive), k_E = 1. ``pairing`` (:data:`PAIRINGS`) chooses the
    A/A pair rule; with :data:`PAIRING_BASE_LAYER` a passing slot whose candidate was not run
    makes the selection not judgeable (after the counts, which stay a record).

    Returns:
        The ``ho_k_selection`` record: ``status`` (``frozen`` / ``stop`` / ``not_judgeable``),
        ``reasons``, ``merged`` and why, per layer ``n``, ``x_aa``, ``n_aa``, ``cp95``, ``k``,
        ``mde80``, the first aliases, the A/A pair records, ``slot_count`` (= the input
        slots) and the record mode ``aa_breakdown``.

    Raises:
        RuleInputError: A missing or malformed field, a repeated slot identity or an unknown
            ``pairing``.
    """
    if pairing not in PAIRINGS:
        raise RuleInputError(f"pairing {pairing!r}")
    checked = [_checked_slot(slot) for slot in slots]
    _refuse_repeated((slot["slot"] for slot in checked), "slot")
    aliases = [slot["slot"] for slot in checked if slot["first_alias"]]
    kept = [slot for slot in checked if not slot["first_alias"]]
    pairs = {slot["slot"]: _pair_of(slot, pairing) for slot in kept}
    before = _layer_counts(kept, pairs, merged=False)
    merged_why = "n_E < 16" if before[LAYER_E]["n"] < N_MIN_E else None
    record = {"first_aliases": aliases, "n_before_merge": {k: v["n"] for k, v in before.items()},
              "slot_layers": {slot["slot"]: slot["layer"] for slot in kept},
              "aa_pairs": pairs, "aa_summary": aa_summary(kept, pairs), "reasons": [],
              "mde80_definition": MDE80_DEFINITION, "pairing": pairing,
              "slot_count": len(checked), "aa_breakdown": aa_breakdown(kept, pairs)}
    counts = _layer_counts(kept, pairs, merged=merged_why is not None)
    not_run = [slot["slot"] for slot in kept
               if slot["base_pass"] and pairs[slot["slot"]]["state"] == "candidate_not_run"]
    if not_run:
        record["candidate_not_run"] = not_run
        return _selection(record, "not_judgeable", merged_why, counts,
                          [f"{len(not_run)} passing slots: the A/A candidate was not run"])
    if counts[LAYER_N]["n"] < N_MIN_N:
        return _selection(record, "not_judgeable", merged_why, counts,
                          [f"n_N {counts[LAYER_N]['n']} < {N_MIN_N}"])
    if merged_why is None:
        e_counts = counts[LAYER_E]
        if e_counts["x_aa"] >= AA_E_STOP_FAILURES:
            return _selection(record, "stop", merged_why, counts,
                              [f"E A/A failures {e_counts['x_aa']} >= {AA_E_STOP_FAILURES}"])
        if e_counts["n_aa"] == 0:
            merged_why = "n_AA,E = 0"
            counts = _layer_counts(kept, pairs, merged=True)
    if (merged_why is not None and AA_MATCH_LAYERS == "merged"
            and pairing == PAIRING_OWN_LAYER):
        pairs = {slot["slot"]: aa_pair_of(slot, any_layer=True) for slot in kept}
        record["aa_pairs"] = pairs
        record["aa_summary"] = aa_summary(kept, pairs)
        record["aa_breakdown"] = aa_breakdown(kept, pairs)
        counts = _layer_counts(kept, pairs, merged=True)
    n_counts = counts[LAYER_N]
    if n_counts["n_aa"] == 0:
        return _selection(record, "stop", merged_why, counts, ["n_AA,N = 0"])
    cp95 = clopper_pearson_upper(n_counts["x_aa"], n_counts["n_aa"])
    if cp95 > CP_STOP_UPPER:
        return _selection(record, "stop", merged_why, counts,
                          [f"N A/A CP95 {cp95:.6f} > {CP_STOP_UPPER}"])
    return _selection(record, "frozen", merged_why, counts, [])


def _selection(record: dict, status: str, merged_why: str | None, counts: Mapping,
               reasons: list[str]) -> dict:
    layers = {}
    for layer in ((LAYER_N,) if merged_why else LAYERS):
        values = dict(counts[layer])
        values["cp95"] = (clopper_pearson_upper(values["x_aa"], values["n_aa"])
                          if values["n_aa"] else None)
        values["k"] = _frozen_k(layer, values) if status == "frozen" else None
        values["mde80"] = (minimum_detectable_rate(values["n"], values["k"])
                           if values["k"] is not None else None)
        layers[layer] = values
    return {**record, "status": status, "reasons": reasons, "merged": merged_why is not None,
            "merged_why": merged_why, "layers": layers}


def _frozen_k(layer: str, values: Mapping) -> int:
    if layer == LAYER_E:
        return K_E
    return jeffreys_predictive_k(values["n"], values["x_aa"], values["n_aa"])


# ------------------------------------------------------------------------------ G' stage 8
HELDOUT_UNIT_FIELDS = ("id", "slot", "commands_sha256", "base_pass", "treatment_fail")


def heldout_judgement(units: Iterable[Mapping], selection: Mapping,
                      census_hashes: Iterable[str]) -> dict:
    """Spec 7.3 second alias, 7.5 recompute and 7.6 on the stage 8 VBN units.

    The slots of the stage 5 first aliases (``selection["first_aliases"]``) are left out
    first (a record; 7.3 "빼고 기록", audit B-2). The second alias is decided by hash alone
    before any count: a unit whose hash is a census
    treatment hash is an alias of a census unit (dropped, a record). The layer of a unit is
    its slot's stage 5 layer (N for all when E was merged). G' merging is 6.2 (a), (d), (e).
    k_N is recomputed with the frozen x_AA, n_AA and the new n_N; k_E stays 1. A layer with
    no opportunity after the second alias is "해당 없음" (judged, 0 opportunities); G' with no
    opportunity at all is not judgeable.

    A unit's ``slot`` is the slot identity of :func:`slot_id` (closing 4.1: the layer lookup,
    the first aliases and the merge row key all read it); ids and slots must be unique.

    Raises:
        RuleInputError: A missing field, a repeated unit id or slot, a slot not in the
            selection, or a selection that is not ``frozen``.
    """
    if selection.get("status") != "frozen":
        raise RuleInputError(f"ho_k_selection status {selection.get('status')!r}")
    if not isinstance(selection.get("first_aliases"), list):
        raise RuleInputError("ho_k_selection without the first_aliases list")
    units = list(units)
    _refuse_repeated((unit.get("id") for unit in units), "held-out unit")
    _refuse_repeated((unit.get("slot") for unit in units), "held-out slot")
    first_aliases = set(selection["first_aliases"])
    census = set(census_hashes)
    first_alias, second_alias, kept = [], [], []
    for unit in units:
        missing = [name for name in HELDOUT_UNIT_FIELDS if name not in unit]
        if missing or unit["commands_sha256"] is None:
            raise RuleInputError(f"held-out unit {unit.get('id')!r} without {missing or 'hash'}")
        if unit["slot"] in first_aliases:  # spec 7.3: left out at stage 5 (audit B-2)
            first_alias.append(unit["id"])
        elif unit["commands_sha256"] in census:
            second_alias.append(unit["id"])
        else:
            kept.append(unit)
    merged_units = merge_units([{**unit, "stage": "C-G", "setting": "VBN",
                                 "row": unit["slot"], "phase": "o",
                                 "layer": _unit_layer(unit, selection)} for unit in kept])
    layers = {}
    for layer, frozen in selection["layers"].items():
        members = [m for m in merged_units["merged"] if m["layer"] == layer]
        n_units = sum(m["opportunity"] for m in members)
        failures = sum(m["failure"] for m in members)
        k = (K_E if layer == LAYER_E
             else jeffreys_predictive_k(n_units, frozen["x_aa"], frozen["n_aa"]))
        state = NOT_APPLICABLE if n_units == 0 else ("fail" if failures > k else "pass")
        layers[layer] = {"n": n_units, "failures": failures, "k": k, "k_frozen": frozen["k"],
                         "mde80": minimum_detectable_rate(n_units, k),
                         "mde80_frozen": frozen.get("mde80"),
                         "x_aa": frozen["x_aa"], "n_aa": frozen["n_aa"], "state": state}
    total = sum(values["n"] for values in layers.values())
    if any(values["state"] == "fail" for values in layers.values()):
        status = "failed"
    elif total == 0:
        status = "not_judgeable"
    else:
        status = "pass"
    return {"status": status, "unit_count": len(units), "first_aliases_left_out": first_alias,
            "second_aliases": second_alias, "layers": layers,
            "merged_units": merged_units["merged"]}


def _unit_layer(unit: Mapping, selection: Mapping) -> str:
    if selection["merged"]:
        return LAYER_N
    layer = (selection.get("slot_layers") or {}).get(unit["slot"])
    if layer not in LAYERS:
        raise RuleInputError(f"held-out unit {unit['id']!r}: slot {unit['slot']!r} has no layer")
    return layer
