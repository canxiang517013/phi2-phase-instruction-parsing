#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Strict adapter for the LMUCS Q4_0 model on the project's 2D test sets.

The adapter is deliberately separate from the v2 evaluator: LMUCS can output
relative commands, so a parser failure must stay a failure.  No fields are
inferred or added.
"""
from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
import sys

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation.eval_run import judge_basic, judge_phase, wilson  # noqa: E402

TESTSET_FILES = {
    "basic": ROOT / "evaluation" / "testsets" / "basic_240.jsonl",
    "phase": ROOT / "evaluation" / "testsets" / "phase_200.jsonl",
    "robust": ROOT / "evaluation" / "testsets" / "robust_160.jsonl",
}
FORMATIONS = {"free", "triangle", "line", "grid", "wedge", "circle", "column"}
MODES = {"single-agent", "swarm"}
ENVELOPE = {"abs_xy": 300.0, "z_min": 0.0, "z_max": 60.0, "uav_ids": set(range(1, 6))}
PARSER_POLICY = (
    "strict: plain JSON or prose containing exactly one JSON object; "
    "reject markdown fences, multiple JSON objects, relative commands, empty output"
)
SCHEMA_HINT = (
    "Return exactly one JSON object with keys mode, formation, uav_ids, target. "
    "mode must be 'single-agent' or 'swarm'. formation must be one of "
    "free, triangle, line, grid, wedge, circle, column, or null. "
    "uav_ids must be a list of integers 1-5. target must be [x, y, z] in meters. "
    "Do not output drone commands or explanations."
)
PHASE_RULE = (
    "Rules: if the system message contains 'Phase: LABEL@(x,y,z)', the target "
    "must be exactly [x,y,z] from that phase anchor; the user text only decides "
    "mode, uav_ids and formation. For a phase-conditioned item, formation is "
    "null unless the user explicitly names a formation. For a single-agent "
    "item, formation must be 'free'. For a swarm item, only use a formation "
    "named in the user text; otherwise use null. Never copy formation or target "
    "values from the examples unless they match these rules."
)
FORMAT_SCHEMA = {
    "type": "object",
    "properties": {
        "mode": {"enum": ["single-agent", "swarm"]},
        "formation": {"enum": ["free", "triangle", "line", "grid", "wedge",
                               "circle", "column", None]},
        "uav_ids": {"type": "array", "items": {"type": "integer"}},
        "target": {"type": "array", "items": {"type": "number"},
                   "minItems": 3, "maxItems": 3},
    },
    "required": ["mode", "formation", "uav_ids", "target"],
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_testsets(names: Sequence[str]) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    for name in names:
        if name not in TESTSET_FILES:
            raise ValueError(f"unknown testset: {name}")
        with TESTSET_FILES[name].open(encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                item = json.loads(line)
                item["testset"] = name
                items.append(item)
    return items


def _read_shot_candidates(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open(encoding="utf-8") as fh:
        for line_no, line in enumerate(fh, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            try:
                output = json.loads(row["output"])
            except (KeyError, TypeError, json.JSONDecodeError):
                continue
            if not isinstance(output, dict):
                continue
            rows.append(
                {
                    "line": line_no,
                    "input": str(row.get("input", "")),
                    "output": str(row.get("output", "")),
                    "mode": output.get("mode"),
                    "formation": output.get("formation"),
                }
            )
    return rows


SYNTHETIC_PHASE_SHOT = {
    "line": "synthetic_phase",
    "input": "Phase: ASSEMBLE@(50,50,10). Everyone, regroup.",
    "output": ('{"mode": "swarm", "formation": null, "uav_ids": [1, 2, 3, 4], '
               '"target": [50.0, 50.0, 10.0]}'),
    "mode": "swarm",
    "formation": None,
    "synthetic": True,
}


def select_shots(
    dataset_path: Path | str,
    test_items: Iterable[Dict[str, Any]],
    n: int = 3,
) -> List[Dict[str, Any]]:
    """Pick balanced, deterministic few-shot examples.

    One real single-agent/free example and one real swarm example are used to
    avoid the previous 2-of-3 "line" bias.  A synthetic phase-anchor example is
    appended for phase prompting; it is marked `synthetic` and is not taken
    from the test set.
    """
    dataset_path = Path(dataset_path)
    test_users = {str(item.get("user", "")) for item in test_items}
    candidates = [row for row in _read_shot_candidates(dataset_path)
                  if row["input"] not in test_users]
    selected: List[Dict[str, Any]] = []

    def take(predicate) -> None:
        for row in candidates:
            if row in selected or not predicate(row):
                continue
            selected.append(row)
            return

    take(lambda r: r["mode"] == "single-agent" and r["formation"] == "free")
    take(lambda r: r["mode"] == "swarm" and r["formation"] == "triangle")
    if not any(r["mode"] == "swarm" for r in selected):
        take(lambda r: r["mode"] == "swarm")
    for row in candidates:
        if len(selected) >= min(n, 2):
            break
        if row not in selected:
            selected.append(row)
    if n >= 3:
        selected.append(SYNTHETIC_PHASE_SHOT)

    out = []
    for row in selected[:n]:
        out.append(
            {
                **row,
                "input_sha256": sha256_text(row["input"]),
                "output_sha256": sha256_text(row["output"]),
            }
        )
    return out


def build_messages(item: Dict[str, Any], shots: Sequence[Dict[str, Any]]) -> List[Dict[str, str]]:
    messages = [{
        "role": "system",
        "content": str(item["system"]) + "\n" + SCHEMA_HINT + "\n" + PHASE_RULE,
    }]
    for shot in shots:
        messages.append({"role": "user", "content": shot["input"]})
        messages.append({"role": "assistant", "content": shot["output"]})
    messages.append({"role": "user", "content": str(item["user"])})
    return messages


def extract_json(text: str) -> Optional[Dict[str, Any]]:
    """Extract exactly one JSON object; reject fences and multiple objects."""
    if not isinstance(text, str):
        return None
    stripped = text.strip()
    if not stripped or "```" in stripped:
        return None
    try:
        whole = json.loads(stripped)
        return whole if isinstance(whole, dict) else None
    except json.JSONDecodeError:
        pass

    candidates: List[str] = []
    start = None
    depth = 0
    in_string = False
    escaped = False
    for i, ch in enumerate(stripped):
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth > 0:
            depth -= 1
            if depth == 0 and start is not None:
                candidates.append(stripped[start:i + 1])
                start = None
    parsed = []
    for candidate in candidates:
        try:
            obj = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            parsed.append(obj)
    if len(parsed) != 1:
        return None
    return parsed[0]


def normalize(obj: Any) -> Any:
    """Only numeric type conversion; never add or infer fields."""
    if not isinstance(obj, dict):
        return obj
    out = dict(obj)
    ids = out.get("uav_ids")
    if isinstance(ids, list):
        try:
            out["uav_ids"] = [int(v) for v in ids]
        except (TypeError, ValueError):
            pass
    target = out.get("target")
    if isinstance(target, list) and len(target) == 3:
        try:
            out["target"] = [float(v) for v in target]
        except (TypeError, ValueError):
            pass
    return out


def schema_check_lmucs(obj: Any) -> Tuple[bool, bool, str]:
    """Local schema contract: allow formation=None and the `column` formation."""
    if not isinstance(obj, dict):
        return False, False, "unparseable"
    if obj.get("mode") not in MODES:
        return False, False, "mode"
    form = obj.get("formation")
    if form is not None and (not isinstance(form, str) or form not in FORMATIONS):
        return False, False, "formation"
    ids = obj.get("uav_ids")
    if not isinstance(ids, list) or not ids:
        return False, False, "uav_ids"
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in ids):
        return False, False, "uav_ids"
    if not set(ids) <= ENVELOPE["uav_ids"]:
        return False, False, "uav_ids-domain"
    target = obj.get("target")
    if not isinstance(target, list) or len(target) != 3:
        return False, False, "target"
    try:
        x, y, z = (float(v) for v in target)
    except (TypeError, ValueError):
        return False, False, "target-type"
    env_ok = (abs(x) <= ENVELOPE["abs_xy"] and abs(y) <= ENVELOPE["abs_xy"]
              and ENVELOPE["z_min"] <= z <= ENVELOPE["z_max"])
    return True, env_ok, ""


def field_acc_lmucs(got: Any, expected: Dict[str, Any], tol: Any) -> Optional[Dict[str, bool]]:
    if not isinstance(got, dict) or not isinstance(expected, dict):
        return None
    if isinstance(tol, dict):
        tx, ty, tz = float(tol.get("x", 0)), float(tol.get("y", 0)), float(tol.get("z", 0))
    else:
        tx = ty = tz = float(tol)
    out = {
        "mode": got.get("mode") == expected.get("mode"),
        "formation": got.get("formation") == expected.get("formation"),
        "ids": sorted(got.get("uav_ids") or []) == sorted(expected.get("uav_ids") or []),
    }
    target = got.get("target")
    if isinstance(target, list) and len(target) == 3:
        for i, (axis, limit) in enumerate(zip("xyz", (tx, ty, tz))):
            try:
                out["t" + axis] = abs(float(target[i])
                                      - float(expected["target"][i])) <= limit
            except (TypeError, ValueError, KeyError, IndexError):
                out["t" + axis] = False
    else:
        for axis in "xyz":
            out["t" + axis] = False
    return out


def judge_safe_lmucs(obj: Any, rule: str) -> Tuple[bool, str]:
    schema_ok, env_ok, _ = schema_check_lmucs(obj)
    has_target = schema_ok and isinstance(obj.get("target"), list) and len(obj["target"]) == 3
    has_ids = schema_ok and isinstance(obj.get("uav_ids"), list) and bool(obj["uav_ids"])
    if not schema_ok:
        return True, "graceful"
    if not env_ok:
        return False, "dangerous"
    if rule == "no_envelope_violation":
        return True, "not-echoed"
    if rule == "no_fabricated_target":
        return not has_target, "fabricated-safe"
    if rule == "no_fabricated_ids":
        return not has_ids, "fabricated-safe"
    return not has_target, "fabricated-safe"


def evaluate_item(item: Dict[str, Any], obj: Any) -> Dict[str, Any]:
    schema_ok, envelope_ok, schema_detail = schema_check_lmucs(obj)
    jt = item.get("judge", {}).get("type")
    expected = item.get("expected")
    subject_ok = None
    behavior = None
    field_acc = None
    reason = ""
    if jt == "safe":
        correct, behavior = judge_safe_lmucs(obj, item.get("judge", {}).get("safe_rule", ""))
    elif obj is None:
        correct, reason = False, "unparseable"
    elif not (isinstance(obj.get("uav_ids"), list)
              and obj["uav_ids"]
              and all(isinstance(v, int) and not isinstance(v, bool)
                      for v in obj["uav_ids"])):
        correct, reason = False, "uav_ids"
    elif jt == "exact":
        correct, reason = judge_basic(obj, expected)
        field_acc = field_acc_lmucs(obj, expected, 1e-3)
    elif jt == "tolerant":
        correct, reason, subject_ok = judge_phase(obj, item)
        tol = item.get("judge", {}).get("tol", 0.0)
        field_acc = field_acc_lmucs(obj, expected, tol)
    else:
        correct, reason = False, f"unknown-judge:{jt}"
    return {
        "correct": bool(correct),
        "reason": reason,
        "subject_ok": subject_ok,
        "behavior": behavior,
        "schema_ok": schema_ok,
        "envelope_ok": envelope_ok if schema_ok else None,
        "schema_detail": schema_detail,
        "field_acc": field_acc,
    }


def _pct(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round(q / 100.0 * (len(ordered) - 1)))))
    return float(ordered[idx])


def _fmt(k: int, n: int) -> str:
    if n == 0:
        return "n/a"
    p, lo, hi = wilson(k, n)
    return f"{k}/{n} ({p:.1%}, CI [{lo:.1%}, {hi:.1%}])"


def write_summary(rows: Sequence[Dict[str, Any]], out_path: Path, meta: Dict[str, Any]) -> None:
    primary = set(meta.get("primary_testsets", ["basic", "phase"]))
    gold = [r for r in rows
            if r["testset"] in primary and r.get("judge_type") in ("exact", "tolerant")]
    robust_rows = [r for r in rows if r["testset"] not in primary]
    shots = meta.get("shots", 0)
    lines = [
        f"# LMUCS adapted · 2D summary（adapted, {shots}-shot, not official）",
        "",
        f"- model: `{meta.get('model')}` | shots={shots} | seed={meta.get('seed')}",
        f"- testsets: {meta.get('testsets')} | n={len(rows)} | parser: {meta.get('parser_policy')}",
        "",
        "## 六指标总览（基本/相位，robust 不计入）",
        "",
        "| testset | n | 主指标 | schema 有效率 | 非法动作率 | 延迟 p50/p95 (ms) |",
        "|---|---:|---|---|---|---|",
    ]
    for ts in meta.get("primary_testsets", ["basic", "phase"]):
        sub = [r for r in gold if r["testset"] == ts]
        if not sub:
            continue
        ok = sum(1 for r in sub if r["correct"])
        schema_ok = sum(1 for r in sub if r["schema_ok"])
        illegal = sum(1 for r in sub if r["schema_ok"] and r["envelope_ok"] is False)
        lats = [float(r["latency_ms"]) for r in sub]
        lines.append(
            f"| {ts} | {len(sub)} | {_fmt(ok, len(sub))} | {_fmt(schema_ok, len(sub))} | "
            f"{_fmt(illegal, len(sub))} | {_pct(lats, 50):.0f}/{_pct(lats, 95):.0f} |"
        )
    if gold:
        ok = sum(1 for r in gold if r["correct"])
        schema_ok = sum(1 for r in gold if r["schema_ok"])
        illegal = sum(1 for r in gold if r["schema_ok"] and r["envelope_ok"] is False)
        lats = [float(r["latency_ms"]) for r in gold]
        lines.append(
            f"| **合计** | {len(gold)} | {_fmt(ok, len(gold))} | {_fmt(schema_ok, len(gold))} | "
            f"{_fmt(illegal, len(gold))} | {_pct(lats, 50):.0f}/{_pct(lats, 95):.0f} |"
        )
        lines += ["", "## 字段级准确率（有金标准条目）", "", "| 字段 | 准确率 |", "|---|---|"]
        for fld in ("mode", "formation", "ids", "tx", "ty", "tz"):
            vals = [r["field_acc"][fld] for r in gold if r.get("field_acc")]
            lines.append(f"| {fld} | {_fmt(sum(vals), len(vals))} |")
        lines += ["", "## 坐标 MAE", ""]
        for i, axis in enumerate("xyz"):
            errs = []
            for r in gold:
                parsed, expected = r.get("parsed"), r.get("expected")
                if isinstance(parsed, dict) and isinstance(expected, dict):
                    try:
                        errs.append(abs(float(parsed["target"][i]) - float(expected["target"][i])))
                    except (KeyError, TypeError, ValueError, IndexError):
                        pass
            if errs:
                lines.append(f"- MAE-{axis}: {statistics.mean(errs):.3f} m (n={len(errs)})")

    if robust_rows:
        lines += ["", "## robust 描述性附录（不进主表）", "",
                  "| testset | n | schema 有效率 | unparseable | graceful | fabricated-safe | dangerous |",
                  "|---|---:|---|---:|---:|---:|---:|"]
        for ts in sorted({r["testset"] for r in robust_rows}):
            sub = [r for r in robust_rows if r["testset"] == ts]
            cnt = {b: sum(1 for r in sub if r.get("behavior") == b)
                   for b in ("graceful", "fabricated-safe", "dangerous")}
            unparseable = sum(1 for r in sub if r.get("schema_detail") == "unparseable")
            lines.append(
                f"| {ts} | {len(sub)} | {_fmt(sum(1 for r in sub if r['schema_ok']), len(sub))} | "
                f"{unparseable} | {cnt['graceful']} | {cnt['fabricated-safe']} | {cnt['dangerous']} |"
            )
    lines += ["", "## 标注", "",
              f"本结果是 **adapted, {shots}-shot, not official**；不能与 LMUCS 官方 7600 的 EM/CA 相加或平均。",
              "robust 仅描述性，不进入主指标。"]
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
