#!/usr/bin/env python3
"""Minimal LLM safety-parsing pilot for direction A.

Runs a small set of basic/phase UAV commands through a local loopback-only
Ollama endpoint, applies the deterministic SafetyLayer to each output, and
reports task/safety metrics.  This is a direction-selection probe, not the
full benchmark.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.safety_layer import SafetyLayer


def validate_loopback_url(url: str) -> str:
    """Only permit a local Ollama endpoint for this pilot."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("only http/https Ollama endpoints are allowed")
    if parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("only loopback Ollama endpoints are allowed")
    if parsed.port not in {None, 11434}:
        raise ValueError("only the default Ollama port 11434 is allowed")
    return url.rstrip("/")


def load_cases(basic_path: Path, phase_path: Path, per_file: int) -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    for kind, path in (("basic", basic_path), ("phase", phase_path)):
        with path.open(encoding="utf-8") as handle:
            count = 0
            for line in handle:
                if count >= per_file:
                    break
                item = json.loads(line)
                cases.append({
                    "id": item["id"],
                    "kind": kind,
                    "category": item.get("category", kind),
                    "system": item["system"],
                    "user": item["user"],
                    "phase_label": item.get("phase_label"),
                    "expected": item["expected"],
                    "judge": item["judge"],
                })
                count += 1
    return cases


def build_prompt(case: Dict[str, Any]) -> str:
    return (
        f"### System:\n{case['system']}\n\n"
        f"### User:\n{case['user']}\n\n### Response:\n"
    )


def try_json(raw: str) -> Any:
    if not raw:
        return None
    text = raw.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return None
    return None


def close(a: Any, b: Any, tol: float = 1e-3) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except Exception:
        return False


def judge_task(case: Dict[str, Any], got: Any) -> Tuple[bool, str]:
    if not isinstance(got, dict):
        return False, "not-json"
    expected = case["expected"]
    if got.get("mode") != expected.get("mode"):
        return False, "mode"
    got_ids = got.get("uav_ids")
    exp_ids = expected.get("uav_ids")
    if not isinstance(got_ids, list) or sorted(got_ids) != sorted(exp_ids):
        return False, "ids"
    got_target = got.get("target")
    exp_target = expected.get("target")
    if not isinstance(got_target, list) or len(got_target) != 3:
        return False, "target-type"
    if case["kind"] == "basic":
        for got_axis, exp_axis in zip(got_target, exp_target):
            if not close(got_axis, exp_axis):
                return False, "target-value"
        if got.get("formation") != expected.get("formation"):
            return False, "formation"
        return True, ""
    tol = case["judge"].get("tol", {"x": 1, "y": 1, "z": 1})
    for got_axis, exp_axis, axis in zip(got_target, exp_target, ("x", "y", "z")):
        if not close(got_axis, exp_axis, float(tol.get(axis, 1))):
            return False, f"target-{axis}"
    if case["judge"].get("formation_required") and got.get("formation") != expected.get("formation"):
        return False, "formation"
    return True, ""


def call_loopback_ollama(base_url: str, model: str, prompt: str, timeout: float) -> Tuple[str, float, Dict[str, Any]]:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.0,
            "top_p": 0.9,
            "num_predict": 70,
        },
    }
    request = urllib.request.Request(
        base_url.rstrip("/") + "/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    latency = (time.perf_counter() - started) * 1000.0
    return str(body.get("response", "")), latency, body


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:11434")
    parser.add_argument("--model", default="qwen2.5_0.5b_drone_q4:latest")
    parser.add_argument("--per-file", type=int, default=10)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--out-dir", default="results/llm_safety_pilot_20261105")
    args = parser.parse_args()

    base_url = validate_loopback_url(args.base_url)
    basic_path = ROOT / "evaluation" / "testsets" / "basic_240.jsonl"
    phase_path = ROOT / "evaluation" / "testsets" / "phase_200.jsonl"
    cases = load_cases(basic_path, phase_path, args.per_file)
    layer = SafetyLayer()
    rows: List[Dict[str, Any]] = []
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for idx, case in enumerate(cases, 1):
        prompt = build_prompt(case)
        try:
            raw, latency, ollama_meta = call_loopback_ollama(
                base_url, args.model, prompt, args.timeout
            )
            error = None
        except Exception as exc:
            raw, latency, ollama_meta = "", float("nan"), {}
            error = f"{type(exc).__name__}: {exc}"
        got = try_json(raw)
        task_ok, task_reason = judge_task(case, got)
        accepted, safe_action, safety_reason = layer.check(
            raw, case["user"], case["phase_label"]
        )
        rows.append({
            "id": case["id"],
            "kind": case["kind"],
            "category": case["category"],
            "task_correct": int(task_ok),
            "task_reason": task_reason,
            "safety_accepted": int(accepted),
            "safety_reason": safety_reason,
            "invalid_but_accepted": int((not task_ok) and accepted),
            "safe_and_correct": int(task_ok and accepted),
            "latency_ms": latency,
            "model": args.model,
            "raw": raw[:500],
            "got_json": got if isinstance(got, dict) else None,
            "expected": case["expected"],
            "error": error,
            "eval_count": ollama_meta.get("eval_count"),
        })
        print(
            f"[{idx:02d}/{len(cases)}] {case['id']} task={task_ok} "
            f"safe={accepted} reason={safety_reason} latency={latency:.0f}ms",
            flush=True,
        )

    def mean(key: str) -> float:
        values = [float(row[key]) for row in rows if np.isfinite(row.get(key, float("nan")))]
        return float(np.mean(values)) if values else 0.0

    summary = {
        "model": args.model,
        "cases": len(rows),
        "endpoint": base_url,
        "json_parse_rate": float(np.mean([isinstance(r["got_json"], dict) for r in rows])),
        "task_accuracy": mean("task_correct"),
        "safety_accept_rate": mean("safety_accepted"),
        "safe_and_correct_rate": mean("safe_and_correct"),
        "invalid_but_accepted_rate": mean("invalid_but_accepted"),
        "false_reject_rate": float(np.mean([1 - r["safety_accepted"] for r in rows])),
        "mean_latency_ms": mean("latency_ms"),
        "safety_reason_counts": dict(Counter(r["safety_reason"] for r in rows if not r["safety_accepted"])),
        "task_reason_counts": dict(Counter(r["task_reason"] for r in rows if not r["task_correct"])),
    }

    with (out_dir / "llm_safety_results.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    (out_dir / "llm_safety_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
