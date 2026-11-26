#!/usr/bin/env python3
"""Generate a machine-readable inventory of current project parameters.

Scope: runtime/training/deployment parameters that affect behavior. One-off
analysis CLI flags and log fields are intentionally excluded.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def literal_or_expr(node):
    try:
        return ast.literal_eval(node)
    except Exception:
        return {"expr": ast.unparse(node)}


def call_keywords(path: Path, name: str) -> dict:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == name for t in targets):
                if isinstance(node.value, ast.Call):
                    return {
                        kw.arg: literal_or_expr(kw.value)
                        for kw in node.value.keywords
                        if kw.arg
                    }
    return {}


def module_constants(path: Path, names: set[str]) -> dict:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = {}
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name) and target.id in names:
                    out[target.id] = literal_or_expr(node.value)
    return out


def ros_params(path: Path) -> dict:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = {}
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "declare_parameter"
            and len(node.args) >= 2
        ):
            try:
                name = ast.literal_eval(node.args[0])
                default = ast.literal_eval(node.args[1])
            except Exception:
                continue
            out[str(name)] = default
    return out


def cli_params(path: Path) -> dict:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = {}
    for node in ast.walk(tree):
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "add_argument"
        ):
            continue
        opts = []
        for arg in node.args:
            try:
                opts.append(ast.literal_eval(arg))
            except Exception:
                pass
        if not opts:
            continue
        key = next(
            (opt for opt in opts if isinstance(opt, str) and opt.startswith("--")),
            str(opts[0]),
        )
        out[key] = {
            kw.arg: ast.unparse(kw.value)
            for kw in node.keywords
            if kw.arg in {"default", "type", "choices", "action", "nargs"}
        }
    return out


def read_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main() -> None:
    base = call_keywords(ROOT / "src/training/experiment_core_3d.py", "BASE_CFG")
    bridge2d = call_keywords(ROOT / "src/nodes/edge/mappo_bridge_math.py", "BRIDGE_CFG")
    bridge3d = call_keywords(ROOT / "src/nodes/edge/mappo_bridge_math.py", "BRIDGE_CFG_3D")
    constants = module_constants(
        ROOT / "src/training/experiment_core_3d.py",
        {"DEFAULT_SEEDS_10", "FIXED_START_POSITIONS", "TETRAHEDRON_OFFSETS"},
    )

    safety = {
        "ENVELOPE": {
            "abs_xy": 300.0,
            "z_min": 0.0,
            "z_max": 60.0,
            "uav_ids": [1, 2, 3, 4, 5],
            "modes": ["single-agent", "swarm"],
            "formations": [
                "column", "circle", "grid", "wedge", "line", "free", "triangle"
            ],
        },
        "PHASE_DERIVED_CONSTANTS": {"x": [], "y": [0.0], "z": [5.0, 15.0]},
        "DEFAULT_FLEET_IDS": [1, 2, 3, 4],
        "SAFE_DEFAULT": {"mode": "hold", "source": "safety_layer"},
        "adversarial": {
            "ADV_ALT_MIN": 1.0,
            "ADV_ALT_MAX": 40.0,
            "FRIENDLY_RADIUS": 5.0,
        },
        "parse_phase_contract": {
            "ASSEMBLE": "target=[x,y,5.0]",
            "RECON": "target=[x,y,15.0]",
            "HOLD": "target=[x,y,z]",
            "OBSTACLE_AVOID": "left->[-N,0,15]; right->[N,0,15]",
            "RECONFIGURE": "target=[15,15,8]; formation=rest",
        },
    }
    phase = {
        "DEFAULT_PHASE": "HOLD@(0,0,5)",
        "FORMATION_NAMES": ["column", "circle", "grid", "wedge", "line"],
        "OUTPUT_FORMATION_NAMES": [
            "column", "circle", "grid", "wedge", "line", "free", "triangle"
        ],
        "PHASE_PATTERNS": [
            "ASSEMBLE@(x,y)", "HOLD@(x,y,z)",
            "RECONFIGURE@<column|circle|grid|wedge|line>",
            "OBSTACLE_AVOID@left|right@N", "RECON@(x,y)",
            "PURSUE@(x,y)", "INTERCEPT@(x,y,z)", "EVADE@(x,y)",
            "DEFEND_ZONE@(x,y,z)", "RETREAT@(x,y)", "ENCIRCLE@(x,y,z)",
            "SWARM_PURSUE@(x,y,z)", "SCATTER_EVADE@(x,y,z)",
            "ESCORT@(x,y,z)", "INTERCEPT_V@(x,y,z)",
        ],
        "phase_link": {"ttl_s": 2.0, "degrade_deadline_s": 3.0},
        "phase_consistency_tool": {
            "timeout_s": 30.0,
            "max_tokens": 64,
            "temperature": 0.0,
            "repeat": 1,
        },
        "phase_generator": {
            "heartbeat_hz": 1.0,
            "phase_republish_s": 5.0,
            "worker_queue_timeout_s": 0.5,
        },
        "adversarial_generator": {
            "4v4": {
                "capture_radius": 15.0,
                "safe_zone_center": [80.0, 80.0],
                "safe_zone_radius": 15.0,
                "teams": {"red": [0, 1], "blue": [2, 3]},
            },
            "3v3": {
                "n_drones": 6,
                "capture_radius": 15.0,
                "safe_zone_center": [85.0, 85.0],
                "safe_zone_radius": 12.0,
                "swarm_shrink_tau_s": 60.0,
                "teams": {"red": [0, 1, 2], "blue": [3, 4, 5]},
            },
        },
        "llm_defaults": {
            "llm_provider": "rule",
            "llm_timeout": 20.0,
            "llm_max_tokens": 64,
            "llm_temperature": 0.0,
            "llm_fallback_rule": True,
            "stats_file": "~/cloud_llm_stats.jsonl",
            "providers": {
                "deepseek": {
                    "base_url": "https://api.deepseek.com/v1",
                    "model": "deepseek-chat",
                    "key_env": "DEEPSEEK_API_KEY",
                },
                "glm": {
                    "base_url": "https://open.bigmodel.cn/api/paas/v4",
                    "model": "glm-4-flash",
                    "key_env": "GLM_API_KEY",
                },
                "local": {
                    "base_url": "http://172.21.112.1:8080/v1",
                    "model": "phi2-phased-v5-q5_k_m.gguf",
                    "key_env": None,
                },
            },
        },
    }
    qlora = {
        "env_vars": {
            "PHI2_QWEN": "1 switches base to Qwen2.5-0.5B-Instruct",
            "PHI2_DATA": "dataset_phased_v5.jsonl",
            "PHI2_VER": "v5",
            "PHI2_SMOKE": "0 (full run when unset)",
            "PHI2_SEED": "unset by default",
        },
        "base_model": {
            "phi2": "models/phi-2",
            "qwen": "models/Qwen2.5-0.5B-Instruct",
        },
        "quantization": {
            "load_in_4bit": True,
            "bnb_4bit_quant_type": "nf4",
            "bnb_4bit_compute_dtype": "bfloat16",
            "bnb_4bit_use_double_quant": True,
        },
        "lora": {
            "r": 8,
            "lora_alpha": 16,
            "lora_dropout": 0.05,
            "bias": "none",
            "task_type": "CAUSAL_LM",
            "phi2_targets": ["q_proj", "k_proj", "v_proj", "dense"],
            "qwen_targets": ["q_proj", "k_proj", "v_proj", "o_proj"],
        },
        "sft": {
            "per_device_train_batch_size": 1,
            "gradient_accumulation_steps": 8,
            "optim": "paged_adamw_8bit",
            "learning_rate": 2e-4,
            "lr_scheduler_type": "cosine",
            "warmup_ratio": 0.05,
            "max_grad_norm": 0.3,
            "max_steps": 400,
            "bf16": True,
            "save_steps": 50,
            "save_total_limit": 2,
            "logging_steps": 5,
            "gradient_checkpointing": True,
            "max_length_v5": 256,
            "max_length_v6lc": 512,
            "packing": False,
            "dataloader_num_workers": 0,
            "report_to": "none",
        },
    }

    adapters = {}
    for directory in sorted((ROOT / "adapters").iterdir()):
        config_path = directory / "adapter_config.json"
        if not config_path.exists():
            continue
        raw = json.loads(config_path.read_text(encoding="utf-8"))
        adapters[directory.name] = {
            key: raw.get(key)
            for key in (
                "r", "lora_alpha", "lora_dropout", "bias", "task_type",
                "target_modules", "base_model_name_or_path", "peft_version",
            )
        }

    situations = read_json("configs/scenarios/situations_testset.json")
    categories = {}
    for item in situations:
        category = item.get("category", "unknown")
        categories[category] = categories.get(category, 0) + 1
    configs = {
        "airsim_2v2": read_json("configs/airsim/airsim_2v2.json"),
        "fi_disconnect_10s": read_json("configs/fault_injection/fi_disconnect_10s.json"),
        "fi_replay_8s": read_json("configs/fault_injection/fi_replay_8s.json"),
        "situations_count": len(situations),
        "situations_categories": categories,
    }

    datasets = {}
    for path in sorted((ROOT / "datasets").glob("*.jsonl")):
        with path.open(encoding="utf-8") as handle:
            datasets[path.name] = sum(1 for _ in handle)

    ros = {
        name: ros_params(ROOT / path)
        for name, path in {
            "mappo_policy_node": "src/nodes/edge/mappo_policy_node.py",
            "mission_commander_node": "src/nodes/edge/mission_commander_node.py",
            "nl_command_node": "src/nodes/edge/nl_command_node.py",
            "cloud_phase_generator": "src/nodes/cloud/phase_generator.py",
        }.items()
    }
    ros["cloud_phase_generator"]["llm_provider"] = "rule (env CLOUD_LLM_PROVIDER)"
    ros["cloud_phase_generator"]["stats_file"] = "~/cloud_llm_stats.jsonl"

    launch = {
        "launch_4uav_formation_3d": {
            "policy_dim": 3,
            "altitude": 10.0,
            "episode_ticks": 900,
            "leader_force_move_step": 850,
            "actor": "mappo_3d_seed21_actor_best.npz",
            "feedforward_gain": "default 0.0",
            "action_tau": "default 0.0",
            "max_action_delta": "default 0.0",
        },
        "launch_4uav_p04_closed": {
            "policy_dim": 2,
            "altitude": 30.0,
            "episode_ticks": 1500,
            "leader_force_move_step": "default 150",
            "actor": "mappo_2d_seed555_actor.npz",
            "require_phase_link": True,
        },
        "launch_4uav_formation": {
            "policy_dim": 2,
            "altitude": 30.0,
            "episode_ticks": "default 0 -> cfg 500",
            "leader_force_move_step": "default 150",
            "actor": "mappo_2d_seed555_actor.npz",
        },
        "p04_reconfigure": {"episode_ticks": 700},
    }

    evaluation = {
        "eval_run": {
            "MAX_TOKENS": 70,
            "TEMPERATURE": 0.1,
            "testsets": {
                "basic": "basic_240.jsonl",
                "phase": "phase_200.jsonl",
            },
            "judge_basic": "exact; target tol=1e-3",
            "judge_phase": "axis tolerance; RECONFIGURE formation check",
        },
        "lmucs_adapted": {
            "shots": 3,
            "seed": 20261103,
            "temperature": 0.0,
            "num_predict": 96,
            "top_p": 0.9,
            "timeout_s": 180,
            "format_schema": True,
            "include_robust": False,
        },
        "phase_aware_3d_llm": {
            "model": "deepseek-r1:14b",
            "base_url": "http://localhost:11434",
            "timeout_s": 120,
            "temperature": 0.0,
            "top_p": 0.9,
            "num_predict": 1000,
        },
    }

    out = {
        "meta": {
            "generated_from": "current working tree",
            "date": "2026-11-03",
            "note": (
                "Core runtime/training/deployment parameters. One-off analysis "
                "CLI flags and log fields are excluded."
            ),
        },
        "training_base_cfg": base,
        "training_cli": cli_params(ROOT / "src/training/experiment_core_3d.py"),
        "training_constants": constants,
        "bridge_2d": bridge2d,
        "bridge_3d": bridge3d,
        "ros_params": ros,
        "safety": safety,
        "phase": phase,
        "qlora": qlora,
        "adapters": adapters,
        "configs": configs,
        "datasets": datasets,
        "launch_overrides": launch,
        "evaluation": evaluation,
    }
    output = ROOT / "docs/项目参数清单_20261103.json"
    output.write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    print(f"wrote {output}")
    print(f"BASE_CFG={len(base)} bridge2d={len(bridge2d)} bridge3d={len(bridge3d)}")
    print("ros=", {key: len(value) for key, value in ros.items()})
    print(f"adapters={len(adapters)} datasets={len(datasets)}")


if __name__ == "__main__":
    main()
