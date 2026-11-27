#!/usr/bin/env python3
"""Qwen2.5-0.5B-Instruct LoRA SFT smoke for SafePlan-UAV v0.3.

Train split only.  Dataset rows use prompt/completion so TRL can apply
completion-only loss.  This is an 100-step smoke run, not convergence.
"""
from __future__ import annotations

import argparse
import json
import os
import random
from pathlib import Path

import dataclasses
import numpy as np
import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="/home/abc/桌面/syc/models/Qwen2.5-0.5B-Instruct")
    parser.add_argument(
        "--data",
        default="/home/abc/桌面/syc/datasets/qwen05b_repair_sft_train_v03_20261119.jsonl",
    )
    parser.add_argument("--output", default="/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/run")
    parser.add_argument("--adapter", default="/home/abc/桌面/syc/syc_qwen_sft_v03_20261119/adapter")
    parser.add_argument("--max-steps", type=int, default=100)
    parser.add_argument("--per-device-batch-size", type=int, default=4)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=4)
    parser.add_argument("--learning-rate", type=float, default=2e-4)
    parser.add_argument("--max-length", type=int, default=768)
    parser.add_argument("--seed", type=int, default=20261119)
    args = parser.parse_args()

    set_seed(args.seed)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True

    output_dir = Path(args.output)
    adapter_dir = Path(args.adapter)
    output_dir.mkdir(parents=True, exist_ok=True)
    adapter_dir.mkdir(parents=True, exist_ok=True)

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa",
        trust_remote_code=True,
    )
    model.config.use_cache = False

    dataset = load_dataset("json", data_files={"train": args.data})["train"]
    dataset = dataset.remove_columns([
        name for name in dataset.column_names if name not in {"prompt", "completion"}
    ])
    print(f"[sft] trainable rows={len(dataset)}")

    peft_config = LoraConfig(
        task_type="CAUSAL_LM",
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
        ],
    )

    config = SFTConfig(
        output_dir=str(output_dir),
        seed=args.seed,
        data_seed=args.seed,
        per_device_train_batch_size=args.per_device_batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        max_steps=args.max_steps,
        learning_rate=args.learning_rate,
        lr_scheduler_type="cosine",
        warmup_ratio=0.05,
        max_grad_norm=0.3,
        bf16=True,
        logging_steps=5,
        save_steps=50,
        save_total_limit=2,
        report_to=[],
        remove_unused_columns=False,
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        dataset_text_field=None,
        max_length=args.max_length,
        packing=False,
        truncation_mode="keep_start",
        completion_only_loss=True,
        eos_token=tokenizer.eos_token,
        pad_token=tokenizer.pad_token,
        dataset_num_proc=2,
        dataloader_num_workers=2,
        save_safetensors=True,
        disable_tqdm=False,
    )

    trainer = SFTTrainer(
        model=model,
        args=config,
        train_dataset=dataset,
        processing_class=tokenizer,
        peft_config=peft_config,
    )

    config_json = {
        "base_model": args.model,
        "dataset": args.data,
        "split": "train",
        "heldout_used": False,
        "seed": args.seed,
        "max_steps": args.max_steps,
        "per_device_train_batch_size": args.per_device_batch_size,
        "gradient_accumulation_steps": args.gradient_accumulation_steps,
        "effective_batch_size": args.per_device_batch_size * args.gradient_accumulation_steps,
        "learning_rate": args.learning_rate,
        "max_length": args.max_length,
        "completion_only_loss": True,
        "peft": {
            "r": peft_config.r,
            "lora_alpha": peft_config.lora_alpha,
            "lora_dropout": peft_config.lora_dropout,
            "target_modules": sorted(peft_config.target_modules),
        },
    }
    (output_dir / "training_config.json").write_text(
        json.dumps(config_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    trainer.train()
    trainer.save_model(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    trainer_state = dataclasses.asdict(trainer.state)
    trainer_state["log_history"] = trainer.state.log_history
    (output_dir / "trainer_state.json").write_text(
        json.dumps(trainer_state, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    print(json.dumps({
        "adapter": str(adapter_dir),
        "output": str(output_dir),
        "max_steps": args.max_steps,
        "train_rows": len(dataset),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
