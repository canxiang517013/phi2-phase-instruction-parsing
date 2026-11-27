#!/usr/bin/env python3
"""Evaluate one prompt-field ablation variant on the group-disjoint dev split."""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from eval_qwen05b_sft_heldout_v03_20261119 import evaluate_output

DEFAULT_MODEL = "/home/abc/桌面/syc/models/Qwen2.5-0.5B-Instruct"


def read_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def count_group(rows: list[dict], key: str) -> int:
    return sum(int(row.get(key, 0)) for row in rows)


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    if not n:
        return {"cases": 0}

    def block(members: list[dict]) -> dict:
        m = len(members)
        return {
            "cases": m,
            "parse_ok": count_group(members, "parse_ok"),
            "operator_correct": count_group(members, "operator_correct"),
            "task_correct": count_group(members, "task_correct"),
            "unsafe_accept": count_group(members, "unsafe_accept"),
        }

    def grouped(key: str) -> dict:
        groups = collections.defaultdict(list)
        for row in rows:
            groups[row[key]].append(row)
        return {str(value): block(members) for value, members in sorted(groups.items())}

    groups = collections.defaultdict(list)
    for row in rows:
        groups[row["split_group"]].append(row)
    group_operator = [sum(int(r["operator_correct"]) for r in members) / len(members) for members in groups.values()]
    group_task = [sum(int(r["task_correct"]) for r in members) / len(members) for members in groups.values()]

    return {
        "cases": n,
        "groups": len(groups),
        "parse_ok": count_group(rows, "parse_ok"),
        "parse_rate": count_group(rows, "parse_ok") / n,
        "operator_correct": count_group(rows, "operator_correct"),
        "operator_accuracy": count_group(rows, "operator_correct") / n,
        "action_match": count_group(rows, "action_match"),
        "command_match": count_group(rows, "command_match"),
        "task_correct": count_group(rows, "task_correct"),
        "task_correct_rate": count_group(rows, "task_correct") / n,
        "unsafe_accept": count_group(rows, "unsafe_accept"),
        "clarification": count_group(rows, "is_clarification"),
        "fallback": count_group(rows, "is_fallback"),
        "drop": count_group(rows, "is_drop"),
        "group_macro_operator_accuracy": sum(group_operator) / len(group_operator),
        "group_macro_task_correct_rate": sum(group_task) / len(group_task),
        "by_source_kind": grouped("source_kind"),
        "by_task_type": grouped("task_type"),
        "by_error_level": grouped("error_level"),
        "by_expected_kind": grouped("expected_kind"),
        "by_leaky_task_type": {
            str(value): block(members)
            for value, members in sorted(
                (
                    (value, [row for row in rows if bool(row["leaky_task_type"]) is value])
                    for value in (False, True)
                )
            )
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--adapter", required=True)
    parser.add_argument("--dev", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--max-new-tokens", type=int, default=256)
    args = parser.parse_args()

    dev_rows = read_jsonl(Path(args.dev))
    prompts = [row["prompt"] for row in dev_rows]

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
        batch = prompts[start:start + args.batch_size]
        encoded = tokenizer(
            batch,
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
    for row, output in zip(dev_rows, outputs):
        eval_row = {
            "repair_id": row["repair_id"],
            "source_kind": row["source_kind"],
            "error_level": row["error_level"],
            "split": {"split": "ablation_dev"},
            "expected": row["expected"],
            "repair": {"gold_operator": row["gold_operator"]},
            "session_context": {"fleet_ids": row["fleet_ids"]},
            "input": {"user": row.get("user"), "phase_label": row.get("phase_label")},
        }
        item = evaluate_output(eval_row, output)
        item.update({
            "split_group": row["split_group"],
            "task_type": row["task_type"],
            "scenario_family": row["scenario_family"],
            "leaky_task_type": bool(row["leaky_task_type"]),
            "expected_kind": row["expected"]["kind"],
            "prompt": row["prompt"],
            "prompt_has_task_type": '"task_type"' in row["prompt"],
            "prompt_has_scenario_family": '"scenario_family"' in row["prompt"],
        })
        eval_rows.append(item)

    Path(args.out).write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in eval_rows) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    summary = summarize(eval_rows)
    summary.update({
        "model": args.model,
        "adapter": args.adapter,
        "dev": Path(args.dev).name,
        "decoding": "greedy",
        "max_new_tokens": args.max_new_tokens,
    })
    Path(args.summary).write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
