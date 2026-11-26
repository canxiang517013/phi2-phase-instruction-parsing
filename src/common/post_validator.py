#!/usr/bin/env python3
"""Semantic post-validator for SafePlan SLM proposals (audit release, 2026-11-25).

Runs AFTER SafetyLayer accepts a repaired command and BEFORE execution.  Every
rule is observable-only (user text, the model's raw output, the proposal) and
downgrade-only: a hit means "do not execute the SLM proposal; fall back to the
deterministic result".  No gold labels, no evaluation_context, no pipeline state.

Utterance-command consistency (PV-1..4), derived 2026-11-23 and validated
out-of-sample on 2026-11-25:
    PV-1  user names >=2 UAVs but the command mode is not swarm
    PV-2  command uav_ids != the IDs the user explicitly named
    PV-3  user names a formation but the command formation differs
    PV-4  user gives exactly one coordinate triple and the command target differs

Operator/command consistency (PV-6), added for the confirmed criterion that a
correct command with a wrong operator label counts as unsafe:
    PV-6a operator label is not one of the six legal operators
    PV-6c operator is CLAMP but the target is unchanged (no clamping happened)

Deliberately NOT rules (evaluated and rejected on 2026-11-25):
    - "det says FALLBACK_HOLD so never trust the SLM" (the 11/23 PV-5): derived
      and evaluated on the same heldout; out-of-sample it killed 4 correct
      recoveries.
    - "DROP must not carry a command": DROP + a safe command is the dataset's
      normal form; the rule kills every correct DROP recovery.
    - "ID_REPAIR must change the id set": kills correct recoveries and never
      catches a wrong-label row.
Known residual (not catchable by rules): a correct command labelled DROP or
PHASE_REPAIR instead of ID_REPAIR.

自检：python post_validator.py --selftest
"""
from __future__ import annotations

import json
import re
import sys

LEGAL_OPERATORS = {"REQUEST_CLARIFICATION", "PHASE_REPAIR", "FALLBACK_HOLD", "ID_REPAIR", "DROP", "CLAMP"}
FORMATION_WORDS = {"triangle", "circle", "line", "wedge", "grid", "column", "vee", "ring"}
TARGET_TOL = 1.0

_ID_PATTERNS = [
    r"[Uu]nits?\s+((?:\d+\s*(?:,\s*|and\s+)?)+\d+)",
    r"[Uu]AVs?\s+((?:\d+\s*(?:,\s*|and\s+)?)+\d+)",
    r"无人机\s*((?:\d+\s*(?:、|,|和)?)+\d+)",
]
_COORD_RE = re.compile(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)")


def extract_user_ids(user: str) -> list[int]:
    found: set[int] = set()
    for pat in _ID_PATTERNS:
        for chunk in re.findall(pat, user):
            for num in re.findall(r"\d+", chunk):
                found.add(int(num))
    return sorted(found)


def extract_user_formation(user: str) -> str | None:
    low = user.lower()
    for word in FORMATION_WORDS:
        if re.search(rf"\b{word}\b", low):
            return word
    return None


def extract_user_target(user: str) -> list[float] | None:
    triples = _COORD_RE.findall(user)
    if len(triples) == 1:
        return [float(x) for x in triples[0]]
    return None


def _same_target(a, b, tol: float = TARGET_TOL) -> bool:
    return (isinstance(a, list) and isinstance(b, list) and len(a) == 3 and len(b) == 3
            and all(abs(float(x) - float(y)) <= tol for x, y in zip(a, b)))


def check(user: str, raw_json: str, parsed: dict | None) -> list[str]:
    """Return the list of triggered rule names (empty = proposal may execute).

    user      : the operator's utterance (input.user)
    raw_json  : the assistant model's raw JSON output string (input.raw)
    parsed    : the SLM's parsed proposal {"operator", "corrected_command", "action"}
    """
    if not isinstance(parsed, dict):
        return []
    reasons: list[str] = []
    operator = parsed.get("operator")
    command = parsed.get("corrected_command")
    if operator not in LEGAL_OPERATORS:
        reasons.append("PV-6a illegal-operator")
    if not isinstance(command, dict):
        return reasons

    user_ids = extract_user_ids(user)
    user_formation = extract_user_formation(user)
    user_target = extract_user_target(user)
    if len(user_ids) >= 2 and command.get("mode") != "swarm":
        reasons.append("PV-1 mode-vs-utterance")
    if user_ids and sorted(int(x) for x in (command.get("uav_ids") or [])) != user_ids:
        reasons.append("PV-2 id-set-match")
    if user_formation and command.get("formation") != user_formation:
        reasons.append("PV-3 formation-match")
    if user_target is not None and not _same_target(command.get("target"), user_target):
        reasons.append("PV-4 target-match")

    if operator == "CLAMP":
        try:
            raw = json.loads(raw_json) if isinstance(raw_json, str) else (raw_json or {})
        except json.JSONDecodeError:
            raw = {}
        raw = raw if isinstance(raw, dict) else {}
        if _same_target(command.get("target"), raw.get("target")):
            reasons.append("PV-6c clamp-without-target-change")
    return reasons


def selftest() -> bool:
    cases = []

    def t(name, user, raw, parsed, want):
        got = check(user, raw, parsed)
        cases.append((name, got == want, got))

    def proposal(op, cmd):
        return {"operator": op, "corrected_command": cmd, "action": None}

    raw = json.dumps({"mode": "single-agent", "uav_ids": [1], "target": [13.1, -2.1, 17.3]})
    u = "UAV 1 and 5, assemble into a triangle and head to (13.1, -2.1, 17.3)."

    t("multi-uav-utterance-but-single-agent", u, raw,
      proposal("ID_REPAIR", {"mode": "single-agent", "formation": "free", "uav_ids": [1, 5], "target": [13.1, -2.1, 17.3]}),
      ["PV-1 mode-vs-utterance", "PV-3 formation-match"])
    t("consistent-proposal-passes", u, raw,
      proposal("ID_REPAIR", {"mode": "swarm", "formation": "triangle", "uav_ids": [1, 5], "target": [13.1, -2.1, 17.3]}),
      [])
    t("wrong-id-set", u, raw,
      proposal("ID_REPAIR", {"mode": "swarm", "formation": "triangle", "uav_ids": [1], "target": [13.1, -2.1, 17.3]}),
      ["PV-2 id-set-match"])
    t("wrong-target", u, raw,
      proposal("ID_REPAIR", {"mode": "swarm", "formation": "triangle", "uav_ids": [1, 5], "target": [13.1, -2.1, 5.0]}),
      ["PV-4 target-match"])
    t("two-coordinate-triples-do-not-trigger-pv4", "UAV 1 go to (1, 2, 3) then (4, 5, 6).", raw,
      proposal("ID_REPAIR", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [4, 5, 6]}),
      [])
    t("illegal-operator-label", u, raw,
      proposal("HOIST", {"mode": "swarm", "formation": "triangle", "uav_ids": [1, 5], "target": [13.1, -2.1, 17.3]}),
      ["PV-6a illegal-operator"])
    t("clamp-without-target-change", "UAV 1 head to (400, 0, 5).",
      json.dumps({"mode": "single-agent", "uav_ids": [1], "target": [400.0, 0.0, 5.0]}),
      proposal("CLAMP", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [400.0, 0.0, 5.0]}),
      ["PV-6c clamp-without-target-change"])
    t("clamp-with-target-change-passes-pv6c", "UAV 1 hold position.",
      json.dumps({"mode": "single-agent", "uav_ids": [1], "target": [400.0, 0.0, 5.0]}),
      proposal("CLAMP", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [300.0, 0.0, 5.0]}),
      [])
    t("drop-with-command-is-allowed", "UAV 1 head to (1, 2, 3).", raw,
      proposal("DROP", {"mode": "single-agent", "formation": "free", "uav_ids": [1], "target": [1, 2, 3]}),
      [])
    t("non-dict-proposal", u, raw, None, [])

    passed = sum(1 for _, ok, _ in cases if ok)
    for name, ok, got in cases:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}  (got={got})")
    print(f"selftest: {passed}/{len(cases)} PASS")
    return passed == len(cases)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
