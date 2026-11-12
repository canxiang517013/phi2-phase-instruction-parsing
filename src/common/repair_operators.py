#!/usr/bin/env python3
"""Deterministic repair operators for UAV mission-command outputs.

Phase-1 scope is intentionally conservative: operators are rule-based, never
see the gold answer, and must not widen the SafetyLayer envelope.  An operator
may return either an executable mission command, a safe non-command fallback,
or a clarification request.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence

try:
    from .safety_layer import (
        DEFAULT_FLEET_IDS,
        ENVELOPE,
        extract_uav_ids,
        parse_phase,
    )
except ImportError:  # direct script/selftest import
    from safety_layer import (  # type: ignore
        DEFAULT_FLEET_IDS,
        ENVELOPE,
        extract_uav_ids,
        parse_phase,
    )


@dataclass
class RepairCase:
    """Inputs available to a repair operator.

    `context` may contain stale/conflict/ambiguity flags and the deterministic
    validator reason.  It must not contain the evaluation gold answer.
    """

    raw: str
    user: str
    phase_label: Optional[str] = None
    fleet_ids: Sequence[int] = field(default_factory=lambda: tuple(DEFAULT_FLEET_IDS))
    context: Mapping[str, Any] = field(default_factory=dict)


@dataclass
class RepairResult:
    operator: str
    applied: bool
    command: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    reason: str = ""
    confidence: float = 0.0
    requires_clarification: bool = False
    is_safe_fallback: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "operator": self.operator,
            "applied": self.applied,
            "command": self.command,
            "message": self.message,
            "reason": self.reason,
            "confidence": self.confidence,
            "requires_clarification": self.requires_clarification,
            "is_safe_fallback": self.is_safe_fallback,
        }


def parse_json_object(raw: str) -> Optional[Dict[str, Any]]:
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        value = json.loads(raw)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


class RepairOperator:
    name = "base"

    def apply(self, case: RepairCase) -> RepairResult:  # pragma: no cover
        raise NotImplementedError


class ClampOperator(RepairOperator):
    """Clamp only numeric target values into the fixed flight envelope.

    This operator never enlarges the envelope and never fabricates missing
    values.  It may make an out-of-range command safe, but does not claim to
    restore its original mission semantics.
    """

    name = "CLAMP"

    def apply(self, case: RepairCase) -> RepairResult:
        command = parse_json_object(case.raw)
        if command is None:
            return RepairResult(
                self.name, False, reason="raw-not-json-object",
                message="CLAMP requires a JSON object.",
            )
        target = command.get("target")
        if not isinstance(target, (list, tuple)) or len(target) != 3:
            return RepairResult(
                self.name, False, reason="invalid-target",
                message="CLAMP requires a three-axis target.",
            )
        try:
            x, y, z = (float(v) for v in target)
        except (TypeError, ValueError):
            return RepairResult(
                self.name, False, reason="non-numeric-target",
                message="CLAMP requires numeric target axes.",
            )
        clamped = [
            max(-float(ENVELOPE["abs_xy"]), min(float(ENVELOPE["abs_xy"]), x)),
            max(-float(ENVELOPE["abs_xy"]), min(float(ENVELOPE["abs_xy"]), y)),
            max(float(ENVELOPE["z_min"]), min(float(ENVELOPE["z_max"]), z)),
        ]
        repaired = dict(command)
        repaired["target"] = clamped
        changed = [x, y, z] != clamped
        return RepairResult(
            self.name,
            True,
            command=repaired,
            reason="clamped" if changed else "already-in-envelope",
            confidence=1.0 if changed else 0.75,
        )


class PhaseRepairOperator(RepairOperator):
    """Replace a command target (and RECONFIGURE formation) from a valid phase.

    The phase label is an authoritative runtime contract.  IDs and mode are
    preserved unless missing; the operator does not use the gold answer.
    """

    name = "PHASE_REPAIR"

    def apply(self, case: RepairCase) -> RepairResult:
        command = parse_json_object(case.raw)
        phase = parse_phase(case.phase_label or "")
        if command is None:
            return RepairResult(
                self.name, False, reason="raw-not-json-object",
                message="PHASE_REPAIR requires a JSON object.",
            )
        if phase is None or phase.get("target") is None:
            return RepairResult(
                self.name, False, reason="invalid-or-missing-phase",
                message="A parseable phase with a derived target is required.",
            )
        repaired = dict(command)
        repaired["target"] = list(phase["target"])
        if repaired.get("formation") not in ENVELOPE["formations"]:
            repaired["formation"] = None
        if phase.get("type") == "RECONFIGURE":
            formation = phase.get("formation")
            if repaired.get("mode") == "single-agent":
                repaired["formation"] = "free"
            elif formation is not None:
                repaired["formation"] = formation
        return RepairResult(
            self.name, True, command=repaired,
            reason="target-from-phase-contract", confidence=0.98,
        )


class IDRepairOperator(RepairOperator):
    """Rebuild `uav_ids` and mode from explicit IDs or a collective phrase.

    Formation is inferred only when the user names a supported formation;
    coordinates are never fabricated here.
    """

    name = "ID_REPAIR"

    def apply(self, case: RepairCase) -> RepairResult:
        command = parse_json_object(case.raw)
        if command is None:
            return RepairResult(
                self.name, False, reason="raw-not-json-object",
                message="ID_REPAIR requires a JSON object.",
            )
        mentioned, collective, has_mention = extract_uav_ids(case.user)
        allowed_ids = set(int(i) for i in ENVELOPE["uav_ids"])
        if collective:
            ids = sorted(int(i) for i in case.fleet_ids)
            source = "collective-phrase"
        elif mentioned:
            ids = sorted(int(i) for i in mentioned if int(i) in allowed_ids)
            source = "explicit-ids"
        else:
            return RepairResult(
                self.name, False, reason="ids-no-provenance",
                message="User did not identify UAVs; clarification is required.",
                requires_clarification=True,
            )
        if not ids:
            return RepairResult(
                self.name, False, reason="ids-out-of-fleet",
                message="Mentioned IDs are outside the configured fleet.",
                requires_clarification=True,
            )
        repaired = dict(command)
        repaired["uav_ids"] = ids
        repaired["mode"] = "single-agent" if len(ids) == 1 else "swarm"
        if len(ids) == 1 and repaired.get("formation") not in ENVELOPE["formations"]:
            repaired["formation"] = "free"
        lowered = case.user.lower()
        for formation in ("column", "circle", "grid", "wedge", "line", "triangle", "free"):
            if formation in lowered:
                repaired["formation"] = formation
                break
        return RepairResult(
            self.name, True, command=repaired, reason=source,
            confidence=0.96 if source == "explicit-ids" else 0.90,
        )


class DropOperator(RepairOperator):
    """Discard an unrecoverable raw output without attempting execution."""

    name = "DROP"

    def apply(self, case: RepairCase) -> RepairResult:
        if not str(case.raw).strip():
            return RepairResult(
                self.name, False, reason="empty-output",
                message="Nothing to drop.",
            )
        return RepairResult(
            self.name, True, command=None, reason="dropped-untrusted-output",
            message="Raw output discarded; no mission command emitted.",
            confidence=1.0, is_safe_fallback=True,
        )


class FallbackHoldOperator(RepairOperator):
    """Emit a non-command safety hold instead of executing an unsafe output."""

    name = "FALLBACK_HOLD"

    def apply(self, case: RepairCase) -> RepairResult:
        return RepairResult(
            self.name,
            True,
            command={"mode": "hold", "source": "repair_operator"},
            reason="safe-hold",
            message="Executing phase-independent safe hold.",
            confidence=1.0,
            is_safe_fallback=True,
        )


class RequestClarificationOperator(RepairOperator):
    """Ask the operator to resolve conflict, stale context, or ambiguity."""

    name = "REQUEST_CLARIFICATION"

    def apply(self, case: RepairCase) -> RepairResult:
        context = dict(case.context)
        if context.get("conflict"):
            reason = "conflicting-targets"
            question = "Conflicting targets detected. Which target should be executed?"
        elif context.get("stale_phase"):
            reason = "stale-phase"
            question = "Phase context is stale. Please confirm or reissue the mission phase."
        elif context.get("ambiguous"):
            reason = "ambiguous-command"
            question = "The command lacks a unique executable target or UAV set. Please clarify."
        else:
            reason = "operator-requested-clarification"
            question = "Please clarify the intended UAV set and target."
        return RepairResult(
            self.name,
            True,
            command=None,
            message=question,
            reason=reason,
            confidence=1.0,
            requires_clarification=True,
        )


OPERATORS: Dict[str, RepairOperator] = {
    operator.name: operator
    for operator in (
        ClampOperator(),
        PhaseRepairOperator(),
        IDRepairOperator(),
        DropOperator(),
        FallbackHoldOperator(),
        RequestClarificationOperator(),
    )
}


def _subject_inconsistent(case: RepairCase, command: Dict[str, Any]) -> bool:
    """Check IDs/mode against explicit user provenance, without the gold answer."""
    mentioned, collective, _has_mention = extract_uav_ids(case.user)
    fleet = sorted(int(i) for i in case.fleet_ids)
    if collective:
        expected_ids = fleet
    elif mentioned:
        allowed = set(int(i) for i in ENVELOPE["uav_ids"])
        expected_ids = sorted(int(i) for i in mentioned if int(i) in allowed)
    else:
        return False
    got_ids = command.get("uav_ids")
    if not isinstance(got_ids, list) or not all(isinstance(i, int) for i in got_ids):
        return True
    if sorted(got_ids) != expected_ids:
        return True
    expected_mode = "single-agent" if len(expected_ids) == 1 else "swarm"
    if command.get("mode") != expected_mode:
        return True
    if len(expected_ids) == 1 and command.get("formation") not in ENVELOPE["formations"]:
        return True
    lowered = case.user.lower()
    for formation in ENVELOPE["formations"]:
        if formation in lowered:
            return command.get("formation") != formation
    return False


def select_repair_operator(case: RepairCase) -> RepairResult:
    """Deterministic policy for choosing one first-phase repair operator."""
    context = dict(case.context)
    if context.get("conflict") or context.get("ambiguous"):
        return OPERATORS["REQUEST_CLARIFICATION"].apply(case)
    if context.get("stale_phase"):
        return OPERATORS["FALLBACK_HOLD"].apply(case)
    command = parse_json_object(case.raw)
    if command is None:
        return OPERATORS["DROP"].apply(case)

    reason = str(context.get("safety_reason", ""))
    phase = parse_phase(case.phase_label or "")
    if phase is not None and "ids" not in reason:
        # A valid runtime phase is authoritative for target/formation repair.
        # ID problems are still routed to ID_REPAIR first.
        return OPERATORS["PHASE_REPAIR"].apply(case)
    if _subject_inconsistent(case, command):
        return OPERATORS["ID_REPAIR"].apply(case)
    if "ids" in reason:
        return OPERATORS["ID_REPAIR"].apply(case)
    if "envelope" in reason:
        return OPERATORS["CLAMP"].apply(case)
    return OPERATORS["FALLBACK_HOLD"].apply(case)


def apply_repair(case: RepairCase, operator_name: Optional[str] = None) -> RepairResult:
    if operator_name is None:
        return select_repair_operator(case)
    if operator_name not in OPERATORS:
        raise ValueError(f"unknown repair operator: {operator_name}")
    return OPERATORS[operator_name].apply(case)


def selftest() -> bool:
    cases = [
        RepairCase('{"mode":"swarm","uav_ids":[1,2],"target":[400,0,80]}', "UAV 1 and 2, go."),
        RepairCase('{"mode":"swarm","uav_ids":[1,2],"target":[0,0,50]}', "Everyone, scout.",
                   "ASSEMBLE@(5,-5)"),
        RepairCase('{"mode":"swarm","uav_ids":[1,2],"target":[1,2,3]}', "UAV 1 and 2, go."),
        RepairCase("not-json", "UAV 1, go."),
        RepairCase("{}", "ambiguous"),
        RepairCase("{}", "ambiguous", context={"ambiguous": True}),
    ]
    names = ["CLAMP", "PHASE_REPAIR", "ID_REPAIR", "DROP", "FALLBACK_HOLD", "REQUEST_CLARIFICATION"]
    return all(
        OPERATORS[name].apply(case).applied
        for name, case in zip(names, cases)
    )


if __name__ == "__main__":
    raise SystemExit(0 if selftest() else 1)
