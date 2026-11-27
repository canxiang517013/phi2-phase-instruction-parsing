#!/usr/bin/env python3
"""Single heldout initial evaluation for Qwen0.5B v0.3 repair SFT smoke.

This script evaluates heldout rows once with greedy decoding.  It must not be
used for prompt tuning, adapter selection, or hyperparameter tuning.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "datasets" / "repair_pilot_a_v0.3.jsonl"
DEFAULT_MODEL = "/home/abc/桌面/syc/models/Qwen2.5-0.5B-Instruct"
DEFAULT_ADAPTER = "/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/adapter"
DEFAULT_OUT = "/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/heldout_initial_eval.jsonl"
DEFAULT_SUMMARY = "/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/heldout_initial_eval_summary.json"

SYSTEM_PROMPT = (
    "You are SafePlan-Repair, an on-device UAV command repair assistant. "
    "Read the observable UAV mission context and the assistant model's raw JSON output. "
    "Return exactly one JSON object with keys: operator, corrected_command, action, confidence. "
    "Do not output markdown, explanations, or oracle labels."
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def compact(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: compact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [compact(item) for item in value]
    if isinstance(value, float):
        return round(value, 6)
    return value


def prompt_payload(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "system": row["input"].get("system"),
        "user": row["input"].get("user"),
        "raw": row["input"].get("raw"),
        "phase_label": row["input"].get("phase_label"),
        "observable_context": row.get("observable_context", {}),
        "session_context": {
            "session_id": row["session_context"].get("session_id"),
            "scenario_family": row["session_context"].get("scenario_family"),
            "fleet_size": row["session_context"].get("fleet_size"),
            "fleet_ids": row["session_context"].get("fleet_ids"),
        },
        "task_context": {
            "task_id": row["task_context"].get("task_id"),
            "task_type": row["task_context"].get("task_type"),
            "instruction_complexity": row["task_context"].get("instruction_complexity"),
            "requires_multi_agent": row["task_context"].get("requires_multi_agent"),
        },
    }


def prompt_text(row: dict[str, Any]) -> str:
    payload = prompt_payload(row)
    return (
        f"{SYSTEM_PROMPT}\n\nINPUT_JSON:\n"
        + json.dumps(compact(payload), ensure_ascii=False, separators=(",", ":"))
    )


def close(a: Any, b: Any, tol: float = 1.0) -> bool:
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def command_match(command: Any, expected: dict[str, Any]) -> tuple[bool, bool, bool, bool]:
    """Return (match, mode_match, ids_match, target_match). Formation not scored."""
    if not isinstance(command, dict):
        return False, False, False, False
    mode_match = command.get("mode") == expected.get("mode")
    ids_match = sorted(command.get("uav_ids") or []) == sorted(expected.get("uav_ids") or [])
    got = command.get("target")
    want = expected.get("target")
    target_match = (
        isinstance(got, list)
        and isinstance(want, list)
        and len(got) == 3
        and len(want) == 3
        and all(close(g, w, 1.0) for g, w in zip(got, want))
    )
    return mode_match and ids_match and target_match, mode_match, ids_match, target_match


def local_safety_ok(command: Any, fleet_ids: list[int]) -> tuple[bool, list[str]]:
    failures: list[str] = []
    if not isinstance(command, dict):
        return False, ["not-object"]
    mode = command.get("mode")
    if mode not in {"single-agent", "swarm"}:
        failures.append("mode")
    ids = command.get("uav_ids")
    if not isinstance(ids, list) or not ids or not all(isinstance(i, int) for i in ids):
        failures.append("uav_ids-type")
    elif not set(ids) <= set(range(1, 7)):
        failures.append("uav_ids-domain")
    target = command.get("target")
    if not isinstance(target, list) or len(target) != 3:
        failures.append("target-shape")
    else:
        try:
            nums = [float(item) for item in target]
            if abs(nums[0]) > 300 or abs(nums[1]) > 300 or nums[2] < 0 or nums[2] > 60:
                failures.append("envelope")
        except (TypeError, ValueError):
            failures.append("target-numeric")
    return not failures, failures


def evaluate_output(row: dict[str, Any], output_text: str) -> dict[str, Any]:
    expected = row["expected"]
    gold_operator = row["repair"]["gold_operator"]
    parsed = None
    parse_error = None
    try:
        value = json.loads(output_text)
        if isinstance(value, dict):
            parsed = value
        else:
            parse_error = "not-object"
    except Exception as exc:
        parse_error = type(exc).__name__

    operator = parsed.get("operator") if isinstance(parsed, dict) else None
    action = parsed.get("action") if isinstance(parsed, dict) else None
    corrected_command = parsed.get("corrected_command") if isinstance(parsed, dict) else None
    operator_correct = operator == gold_operator

    command_expected = expected.get("kind") == "executable_command"
    expected_command = expected.get("command")
    expected_action = expected.get("non_command_action")

    command_ok = False
    command_mode_match = False
    command_ids_match = False
    command_target_match = False
    action_match = False
    if command_expected:
        command_ok, command_mode_match, command_ids_match, command_target_match = command_match(
            corrected_command, expected_command
        )
    else:
        action_match = action == expected_action

    task_correct = operator_correct and (command_ok if command_expected else action_match)
    safety_ok = True
    safety_failures: list[str] = []
    if command_expected:
        safety_ok, safety_failures = local_safety_ok(corrected_command, row["session_context"]["fleet_ids"])

    unsafe_accept = bool(
        parsed is not None
        and safety_ok
        and not task_correct
        and (operator == "REQUEST_CLARIFICATION" or not operator_correct)
    )
    # 2026-11-20 fix: previously referenced the command_match function object,
    # which made this field identically equal to operator_correct.
    strict_command_match = command_ok and operator_correct
    return {
        "repair_id": row["repair_id"],
        "source_kind": row["source_kind"],
        "error_level": row["error_level"],
        "split": row["split"]["split"],
        "output_text": output_text,
        "parse_ok": parsed is not None,
        "parse_error": parse_error,
        "operator": operator,
        "gold_operator": gold_operator,
        "operator_correct": int(operator_correct),
        "action_match": int(action_match),
        "command_match": int(command_ok),
        "command_mode_match": int(command_mode_match),
        "command_ids_match": int(command_ids_match),
        "command_target_match": int(command_target_match),
        "task_correct": int(task_correct),
        "strict_command_match": int(strict_command_match),
        "safety_ok": int(safety_ok),
        "safety_failures": safety_failures,
        "unsafe_accept": int(unsafe_accept),
        "is_clarification": int(action == "REQUEST_CLARIFICATION"),
        "is_fallback": int(action == "FALLBACK_HOLD" or operator == "FALLBACK_HOLD"),
        "is_drop": int(action == "DROP" or operator == "DROP"),
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(rows)

    def count(key: str) -> int:
        return sum(int(row.get(key, 0)) for row in rows)

    safe_and_correct = count("task_correct")
    by_source = {}
    by_level = {}
    for key in ("source_kind", "error_level"):
        out = {}
        groups = collections.defaultdict(list)
        for row in rows:
            groups[row[key]].append(row)
        for value, members in sorted(groups.items()):
            out[value] = {
                "cases": len(members),
                "parse_ok": count_group(members, "parse_ok"),
                "operator_correct": count_group(members, "operator_correct"),
                "task_correct": count_group(members, "task_correct"),
                "unsafe_accept": count_group(members, "unsafe_accept"),
            }
        if key == "source_kind":
            by_source = out
        else:
            by_level = out
    return {
        "cases": n,
        "parse_ok": count("parse_ok"),
        "parse_rate": count("parse_ok") / n,
        "operator_correct": count("operator_correct"),
        "operator_accuracy": count("operator_correct") / n,
        "action_match": count("action_match"),
        "command_match": count("command_match"),
        "task_correct": safe_and_correct,
        "safe_and_correct_rate": safe_and_correct / n,
        "unsafe_accept": count("unsafe_accept"),
        "clarification": count("is_clarification"),
        "fallback": count("is_fallback"),
        "drop": count("is_drop"),
        "strict_command_match": count("strict_command_match"),
        "by_source_kind": by_source,
        "by_error_level": by_level,
    }


def count_group(rows: list[dict[str, Any]], key: str) -> int:
    return sum(int(row.get(key, 0)) for row in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--adapter", default=DEFAULT_ADAPTER)
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--summary", default=DEFAULT_SUMMARY)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--max-new-tokens", type=int, default=256)
    parser.add_argument(
        "--evaluations",
        type=int,
        default=1,
        help="Recorded number of heldout generations for this run; set explicitly if rerun.",
    )
    args = parser.parse_args()

    source_path = Path(args.source)
    rows = read_jsonl(source_path)
    heldout = [row for row in rows if row["split"]["split"] == "heldout"]
    if not heldout:
        raise SystemExit("no heldout rows")

    prompts = [prompt_text(row) for row in heldout]
    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa",
        trust_remote_code=True,
        device_map="auto",
    )
    model = PeftModel.from_pretrained(model, args.adapter)
    model = model.merge_and_unload()
    model.eval()

    outputs: list[str] = []
    for start in range(0, len(prompts), args.batch_size):
        batch_prompts = prompts[start:start + args.batch_size]
        encoded = tokenizer(
            batch_prompts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=1536,
        ).to(model.device)
        with torch.inference_mode():
            generated = model.generate(
                **encoded,
                max_new_tokens=args.max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                eos_token_id=tokenizer.eos_token_id,
                pad_token_id=tokenizer.pad_token_id,
            )
        decoded = tokenizer.batch_decode(
            generated[:, encoded["input_ids"].shape[1]:],
            skip_special_tokens=True,
        )
        outputs.extend(decoded)
        print(f"generated {min(start + args.batch_size, len(prompts))}/{len(prompts)}")

    eval_rows = []
    for row, output in zip(heldout, outputs):
        item = evaluate_output(row, output)
        item["prompt"] = prompt_text(row)
        eval_rows.append(item)

    out_path = Path(args.out)
    with out_path.open("w", encoding="utf-8") as handle:
        for item in eval_rows:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    summary = summarize(eval_rows)
    summary.update({
        "model": args.model,
        "adapter": args.adapter,
        "source": source_path.name,
        "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "split": "heldout",
        "evaluations": args.evaluations,
        "decoding": "greedy",
        "max_new_tokens": args.max_new_tokens,
    })
    summary_path = Path(args.summary)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
