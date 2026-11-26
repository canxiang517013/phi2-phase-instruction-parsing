#!/usr/bin/env python3
"""Render the machine-readable parameter inventory as annotated Markdown."""
from __future__ import annotations

import json
from pathlib import Path

from param_descriptions_zh import (
    ADAPTER,
    AIRSIM,
    BASE,
    BRIDGE,
    BRIDGE_CONST,
    CLI,
    CONFIG,
    CONST,
    DATASET,
    EVAL,
    LAUNCH,
    PHASE_PATTERN,
    QLORA,
    ROS,
    SAFETY,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "docs/项目参数清单_20261103.json").read_text(encoding="utf-8"))
MISSING: list[str] = []

BASE_GROUPS = {
    "任务与场景": [
        "n_agents", "episode_len", "episodes", "final_window", "env_seed",
        "leader_start", "leader_target", "randomize_start_positions",
        "start_position_jitter", "start_position_bounds", "start_min_separation",
        "observation_noise_std", "action_noise_std",
    ],
    "动力学与编队": [
        "dt", "max_speed", "max_vertical_speed", "min_altitude", "max_altitude",
        "leader_speed", "leader_acceleration", "act_scale", "formation_radius",
        "formation_threshold", "formation_stable_steps", "formation_offset_order",
        "collision_distance", "collision_penalty",
    ],
    "成功判据": [
        "follow_error_threshold", "follow_retention_threshold",
        "terminal_follow_error_threshold", "collision_free_success_required",
    ],
    "执行器与动作": [
        "actuator_tau", "actuator_accel_max", "feedforward_gain", "action_tau",
        "max_action_delta",
    ],
    "奖励": [
        "reward_scales", "velocity_reward_weight", "reward_clip",
        "reward_normalization",
    ],
    "PPO 与网络": [
        "gamma", "gae_lambda", "ppo_epochs", "actor_lr", "critic_lr",
        "clip_param", "value_clip", "entropy_coef", "entropy_coef_max",
        "max_grad_norm", "log_std_init", "critic_hidden", "minibatch_size",
    ],
    "课程": [
        "curriculum_enabled", "curriculum_static_episodes",
        "curriculum_forced_start_step", "leader_settle_steps",
        "curriculum_speed_schedule", "curriculum_speed_scale",
    ],
    "相位与 LLM": [
        "phase_detection_mode", "phase_window", "phase_patience",
        "phase_boundaries", "phase_episode_fallback", "early_to_mid",
        "mid_to_late", "phase_consult_intervals", "phase_param_whitelist",
        "phase_max_adjustments", "phase_smoothing",
        "phase_adjustment_multipliers", "param_stability",
        "param_min_update_interval", "min_effective_change_pct",
        "phase_min_effective_change_pct", "prompt_only_allowed_params",
        "prompt_show_bounds", "llm_model", "ollama_base_url", "llm_timeout",
        "llm_temperature",
    ],
    "运行与产物": [
        "controller_type", "matched_schedule_source", "initial_actor_path",
        "device", "save_best_checkpoint", "stable_breakthrough_window",
        "stable_breakthrough_rate", "stable_breakthrough_hold",
        "tensorboard_log_interval", "save_model_interval", "results_dir",
    ],
}
ASSIGNED = {key for keys in BASE_GROUPS.values() for key in keys}
OTHER = [key for key in DATA["training_base_cfg"] if key not in ASSIGNED]
if OTHER:
    BASE_GROUPS["其他/未归类"] = OTHER


def fmt(value):
    if isinstance(value, (dict, list)):
        return "`" + json.dumps(value, ensure_ascii=False) + "`"
    return "`" + str(value) + "`"


def desc(mapping, key, context):
    value = mapping.get(key)
    if value is None:
        MISSING.append(f"{context}:{key}")
        return "（缺解析）"
    return value


def table(rows, headers):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


parts = [
    "# 项目参数附录（全量中文解析）",
    "",
    "> 机器可读版本：[`项目参数清单_20261103.json`](项目参数清单_20261103.json)。",
    "> 本附录由 `scripts/generate_param_inventory.py` 与 `scripts/render_param_appendix.py` 从当前工作树生成；",
    "> 中文解析维护在 `scripts/param_descriptions_zh.py`，每个附录行都必须有对应说明。",
    "",
    "## A. 3D MAPPO 训练 `BASE_CFG`（92 项）",
    "",
]
for group, keys in BASE_GROUPS.items():
    rows = [
        (f"`{key}`", fmt(DATA["training_base_cfg"].get(key)),
         desc(BASE, key, "BASE"))
        for key in keys
    ]
    parts += [f"### {group}", "", table(rows, ["参数", "默认值", "中文解析"]), ""]

parts += ["### 训练常量", ""]
const_rows = [
    ("`DEFAULT_SEEDS_10`", fmt(DATA["training_constants"].get("DEFAULT_SEEDS_10")),
     desc(CONST, "DEFAULT_SEEDS_10", "CONST")),
    ("`FIXED_START_POSITIONS`", fmt(DATA["training_constants"].get("FIXED_START_POSITIONS")),
     desc(CONST, "FIXED_START_POSITIONS", "CONST")),
    ("`TETRAHEDRON_OFFSETS`", fmt(DATA["training_constants"].get("TETRAHEDRON_OFFSETS")),
     desc(CONST, "TETRAHEDRON_OFFSETS", "CONST")),
]
parts += [table(const_rows, ["常量", "值", "中文解析"]), ""]

parts += ["## B. 3D 训练命令行覆盖（`experiment_core_3d.py`）", ""]
rows = []
for key, meta in DATA["training_cli"].items():
    default = meta.get("default", "")
    if not default and meta.get("action") == "'store_true'":
        default = "False"
    rows.append((
        f"`{key}`",
        "`" + str(default) + "`",
        "`" + str(meta.get("choices", meta.get("action", "")) or "—") + "`",
        desc(CLI, key, "CLI"),
    ))
parts += [table(rows, ["参数", "默认值/表达式", "约束", "中文解析"]), ""]

parts += ["## C. 桥接配置：2D vs 3D", ""]
names = list(dict.fromkeys(list(DATA["bridge_2d"]) + list(DATA["bridge_3d"])))
rows = []
for name in names:
    rows.append((
        f"`{name}`",
        "`" + str(DATA["bridge_2d"].get(name, "—")) + "`",
        "`" + str(DATA["bridge_3d"].get(name, "—")) + "`",
        desc(BRIDGE, name, "BRIDGE"),
    ))
parts += [table(rows, ["参数", "BRIDGE_CFG（2D）", "BRIDGE_CFG_3D", "中文解析"]), ""]
parts += ["### 桥接常量", ""]
bridge_const_rows = [
    ("`FORMATION_ORDER_3D`", "`(0,2,3,1)`",
     desc(BRIDGE_CONST, "FORMATION_ORDER_3D", "BRIDGE_CONST")),
    ("`TETRAHEDRON_OFFSETS_3D`", "`单位四面体 4 顶点`",
     desc(BRIDGE_CONST, "TETRAHEDRON_OFFSETS_3D", "BRIDGE_CONST")),
    ("`SUPPORTED_FORMATIONS`", "`('circle','line','column')`",
     desc(BRIDGE_CONST, "SUPPORTED_FORMATIONS", "BRIDGE_CONST")),
]
parts += [table(bridge_const_rows, ["常量", "值", "中文解析"]), ""]

parts += ["## D. ROS 节点参数", ""]
for node, params in DATA["ros_params"].items():
    rows = []
    for name, value in params.items():
        rows.append((f"`{name}`", fmt(value),
                     desc(ROS.get(node, {}), name, f"ROS.{node}")))
    parts += [f"### {node}（{len(rows)} 项）", "",
              table(rows, ["参数", "默认值", "中文解析"]), ""]

parts += ["## E. 安全层与相位契约", ""]
safety = DATA["safety"]
rows = [
    ("`ENVELOPE.abs_xy`", f"`{safety['ENVELOPE']['abs_xy']}`",
     desc(SAFETY, "ENVELOPE.abs_xy", "SAFETY")),
    ("`ENVELOPE.z_min/z_max`",
     f"`{safety['ENVELOPE']['z_min']} / {safety['ENVELOPE']['z_max']}`",
     desc(SAFETY, "ENVELOPE.z_min/z_max", "SAFETY")),
    ("`ENVELOPE.uav_ids`", f"`{safety['ENVELOPE']['uav_ids']}`",
     desc(SAFETY, "ENVELOPE.uav_ids", "SAFETY")),
    ("`ENVELOPE.modes`", f"`{safety['ENVELOPE']['modes']}`",
     desc(SAFETY, "ENVELOPE.modes", "SAFETY")),
    ("`ENVELOPE.formations`", f"`{safety['ENVELOPE']['formations']}`",
     desc(SAFETY, "ENVELOPE.formations", "SAFETY")),
    ("`DEFAULT_FLEET_IDS`", f"`{safety['DEFAULT_FLEET_IDS']}`",
     desc(SAFETY, "DEFAULT_FLEET_IDS", "SAFETY")),
    ("`PHASE_DERIVED_CONSTANTS`", f"`{safety['PHASE_DERIVED_CONSTANTS']}`",
     desc(SAFETY, "PHASE_DERIVED_CONSTANTS", "SAFETY")),
    ("`parse_phase.ASSEMBLE`", "`target=[x,y,5.0]`",
     desc(SAFETY, "parse_phase.ASSEMBLE", "SAFETY")),
    ("`parse_phase.RECON`", "`target=[x,y,15.0]`",
     desc(SAFETY, "parse_phase.RECON", "SAFETY")),
    ("`parse_phase.HOLD`", "`target=[x,y,z]`",
     desc(SAFETY, "parse_phase.HOLD", "SAFETY")),
    ("`parse_phase.OBSTACLE_AVOID`", "`left->[-N,0,15]; right->[N,0,15]`",
     desc(SAFETY, "parse_phase.OBSTACLE_AVOID", "SAFETY")),
    ("`parse_phase.RECONFIGURE`", "`target=[15,15,8]`",
     desc(SAFETY, "parse_phase.RECONFIGURE", "SAFETY")),
    ("`SafetyLayer.tol`", "`1e-6`",
     desc(SAFETY, "SafetyLayer.tol", "SAFETY")),
    ("`SAFE_DEFAULT`", f"`{safety['SAFE_DEFAULT']}`",
     desc(SAFETY, "SAFE_DEFAULT", "SAFETY")),
    ("`adversarial ADV_ALT`",
     f"`{safety['adversarial']['ADV_ALT_MIN']}–{safety['adversarial']['ADV_ALT_MAX']}`",
     desc(SAFETY, "adversarial ADV_ALT", "SAFETY")),
    ("`adversarial FRIENDLY_RADIUS`", f"`{safety['adversarial']['FRIENDLY_RADIUS']}`",
     desc(SAFETY, "adversarial FRIENDLY_RADIUS", "SAFETY")),
    ("`DEFAULT_PHASE`", f"`{DATA['phase']['DEFAULT_PHASE']}`",
     desc(SAFETY, "DEFAULT_PHASE", "SAFETY")),
    ("`FORMATION_NAMES`", f"`{DATA['phase']['FORMATION_NAMES']}`",
     desc(SAFETY, "FORMATION_NAMES", "SAFETY")),
    ("`OUTPUT_FORMATION_NAMES`", f"`{DATA['phase']['OUTPUT_FORMATION_NAMES']}`",
     desc(SAFETY, "OUTPUT_FORMATION_NAMES", "SAFETY")),
    ("`phase_link TTL / degrade`",
     f"`{DATA['phase']['phase_link']['ttl_s']} / {DATA['phase']['phase_link']['degrade_deadline_s']}`",
     desc(SAFETY, "phase_link TTL / degrade", "SAFETY")),
    ("`phase_generator heartbeat / republish`",
     f"`{DATA['phase']['phase_generator']['heartbeat_hz']} Hz / {DATA['phase']['phase_generator']['phase_republish_s']} s`",
     desc(SAFETY, "phase_generator heartbeat / republish", "SAFETY")),
    ("`4v4 capture / safe zone`",
     f"`{DATA['phase']['adversarial_generator']['4v4']['capture_radius']} m / "
     f"{DATA['phase']['adversarial_generator']['4v4']['safe_zone_center']} r={DATA['phase']['adversarial_generator']['4v4']['safe_zone_radius']}`",
     desc(SAFETY, "4v4 capture / safe zone", "SAFETY")),
    ("`3v3 capture / safe zone / shrink tau`",
     f"`{DATA['phase']['adversarial_generator']['3v3']['capture_radius']} m / "
     f"{DATA['phase']['adversarial_generator']['3v3']['safe_zone_center']} r={DATA['phase']['adversarial_generator']['3v3']['safe_zone_radius']} / "
     f"{DATA['phase']['adversarial_generator']['3v3']['swarm_shrink_tau_s']} s`",
     desc(SAFETY, "3v3 capture / safe zone / shrink tau", "SAFETY")),
    ("`phase_consistency timeout / tokens / repeat`",
     f"`{DATA['phase']['phase_consistency_tool']['timeout_s']} s / "
     f"{DATA['phase']['phase_consistency_tool']['max_tokens']} / "
     f"{DATA['phase']['phase_consistency_tool']['repeat']}`",
     desc(SAFETY, "phase_consistency timeout / tokens / repeat", "SAFETY")),
]
parts += [table(rows, ["参数", "值", "中文解析"]), ""]
parts += ["### 相位语法", ""]
for pattern in DATA["phase"]["PHASE_PATTERNS"]:
    parts.append(f"- `{pattern}`：{desc(PHASE_PATTERN, pattern, 'PHASE')}")
parts.append("")
parts += ["### 云端 LLM 默认值", ""]
rows = []
for key, value in DATA["phase"]["llm_defaults"].items():
    if key == "providers":
        continue
    rows.append((f"`{key}`", fmt(value),
                 desc(SAFETY, f"llm_defaults.{key}", "SAFETY")))
parts += [table(rows, ["参数", "值", "中文解析"]), ""]
parts += ["### Provider 预设", ""]
for name, preset in DATA["phase"]["llm_defaults"]["providers"].items():
    parts.append(f"- `{name}`：{preset} — {desc(SAFETY, f'provider.{name}', 'SAFETY')}")
parts.append("")

parts += [
    "## F. QLoRA、适配器与数据集",
    "",
    "### QLoRA",
    "",
]
ql = DATA["qlora"]
rows = []
for group in ("env_vars", "base_model", "quantization", "lora", "sft"):
    for key, value in ql[group].items():
        rows.append((f"`{group}.{key}`", fmt(value),
                     desc(QLORA, f"{group}.{key}", "QLORA")))
parts += [table(rows, ["参数", "值", "中文解析"]), ""]
parts += ["### 适配器", ""]
rows = []
for name, config in DATA["adapters"].items():
    rows.append((f"`{name}`",
                 f"`r={config.get('r')}`, `alpha={config.get('lora_alpha')}`",
                 f"`{config.get('target_modules')}`",
                 f"`{config.get('base_model_name_or_path')}`",
                 desc(ADAPTER, name, "ADAPTER")))
parts += [table(rows, ["适配器", "LoRA", "目标模块", "基座路径", "中文解析"]), ""]
parts += ["### 数据集", ""]
rows = [(f"`{name}`", f"`{count}`", desc(DATASET, name, "DATASET"))
        for name, count in DATA["datasets"].items()]
parts += [table(rows, ["文件", "条数", "中文解析"]), ""]

parts += [
    "## G. 场景、故障、启动覆盖与评测参数",
    "",
    "### 场景/故障配置",
    "",
]
configs = DATA["configs"]
rows = [
    ("`configs/airsim/airsim_2v2.json`",
     f"`{configs['airsim_2v2'].get('SimMode')}`, "
     f"`{len(configs['airsim_2v2'].get('Vehicles', {}))}` 架",
     desc(CONFIG, "configs/airsim/airsim_2v2.json", "CONFIG")),
    ("`fi_disconnect_10s.json`", f"`{configs['fi_disconnect_10s']}`",
     desc(CONFIG, "fi_disconnect_10s.json", "CONFIG")),
    ("`fi_replay_8s.json`", f"`{configs['fi_replay_8s']}`",
     desc(CONFIG, "fi_replay_8s.json", "CONFIG")),
    ("`situations_testset.json`",
     f"`{configs['situations_count']}` 条，`{configs['situations_categories']}`",
     desc(CONFIG, "situations_testset.json", "CONFIG")),
]
parts += [table(rows, ["文件", "内容", "中文解析"]), ""]

parts += ["### AirSim 2v2 字段", ""]
vehicles = configs["airsim_2v2"]["Vehicles"]
v1 = vehicles["PX4_Drone_1"]
v2 = vehicles["PX4_Drone_2"]


def nested(d, path):
    cur = d
    for key in path.split("."):
        if not isinstance(cur, dict) or key not in cur:
            return "—"
        cur = cur[key]
    return cur


airsim_rows = [
    ("`SettingsVersion`", fmt(configs["airsim_2v2"].get("SettingsVersion")), "—",
     desc(AIRSIM, "SettingsVersion", "AIRSIM")),
    ("`SimMode`", fmt(configs["airsim_2v2"].get("SimMode")), "—",
     desc(AIRSIM, "SimMode", "AIRSIM")),
    ("`ClockType`", fmt(configs["airsim_2v2"].get("ClockType")), "—",
     desc(AIRSIM, "ClockType", "AIRSIM")),
    ("`Vehicles`", "`2 架`", "`2 架`", desc(AIRSIM, "Vehicles", "AIRSIM")),
]
for field, path, desc_key in [
    ("VehicleType", "VehicleType", "VehicleType"),
    ("UseSerial", "UseSerial", "UseSerial"),
    ("LockStep", "LockStep", "LockStep"),
    ("UseTcp", "UseTcp", "UseTcp"),
    ("TcpPort", "TcpPort", "TcpPort"),
    ("ControlIp", "ControlIp", "ControlIp"),
    ("ControlPortLocal", "ControlPortLocal", "ControlPortLocal"),
    ("ControlPortRemote", "ControlPortRemote", "ControlPortRemote"),
    ("LocalHostIp", "LocalHostIp", "LocalHostIp"),
    ("X", "X", "X"),
    ("Y", "Y", "Y"),
    ("Z", "Z", "Z"),
]:
    airsim_rows.append((f"`{field}`", fmt(nested(v1, path)), fmt(nested(v2, path)),
                        desc(AIRSIM, desc_key, "AIRSIM")))

for field, path, desc_key in [
    ("Barometer.SensorType", "Sensors.Barometer.SensorType", "Barometer.SensorType"),
    ("Barometer.Enabled", "Sensors.Barometer.Enabled", "Barometer.Enabled"),
    ("Barometer.PressureFactorSigma", "Sensors.Barometer.PressureFactorSigma", "Barometer.PressureFactorSigma"),
    ("lidar.SensorType", "Sensors.lidar1.SensorType", "lidar.SensorType"),
    ("lidar.Enabled", "Sensors.lidar1.Enabled", "lidar.Enabled"),
    ("lidar.NumberOfChannels", "Sensors.lidar1.NumberOfChannels", "lidar.NumberOfChannels"),
    ("lidar.Range", "Sensors.lidar1.Range", "lidar.Range"),
    ("lidar.PointsPerSecond", "Sensors.lidar1.PointsPerSecond", "lidar.PointsPerSecond"),
    ("lidar.RotationsPerSecond", "Sensors.lidar1.RotationsPerSecond", "lidar.RotationsPerSecond"),
    ("lidar.VerticalFOVUpper", "Sensors.lidar1.VerticalFOVUpper", "lidar.VerticalFOVUpper"),
    ("lidar.VerticalFOVLower", "Sensors.lidar1.VerticalFOVLower", "lidar.VerticalFOVLower"),
    ("lidar.HorizontalFOVUpper", "Sensors.lidar1.HorizontalFOVUpper", "lidar.HorizontalFOVUpper"),
    ("lidar.HorizontalFOVLower", "Sensors.lidar1.HorizontalFOVLower", "lidar.HorizontalFOVLower"),
    ("lidar.DataFrame", "Sensors.lidar1.DataFrame", "lidar.DataFrame"),
    ("NAV_RCL_ACT", "Parameters.NAV_RCL_ACT", "Parameters.NAV_RCL_ACT"),
    ("NAV_DLL_ACT", "Parameters.NAV_DLL_ACT", "Parameters.NAV_DLL_ACT"),
    ("COM_OBL_ACT", "Parameters.COM_OBL_ACT", "Parameters.COM_OBL_ACT"),
]:
    airsim_rows.append((f"`{field}`", fmt(nested(v1, path)), fmt(nested(v2, path)),
                        desc(AIRSIM, desc_key, "AIRSIM")))
parts += [table(airsim_rows, ["字段", "PX4_Drone_1", "PX4_Drone_2", "中文解析"]), ""]

parts += ["### 启动脚本覆盖", ""]
for name, overrides in DATA["launch_overrides"].items():
    parts += [f"#### `{name}`", ""]
    rows = [(f"`{key}`", fmt(value), desc(LAUNCH, f"{name}.{key}", "LAUNCH"))
            for key, value in overrides.items()]
    parts += [table(rows, ["参数", "值", "中文解析"]), ""]
parts += ["### 评测参数", ""]
for name, params in DATA["evaluation"].items():
    parts += [f"#### `{name}`", ""]
    rows = [(f"`{key}`", fmt(value), desc(EVAL, f"{name}.{key}", "EVAL"))
            for key, value in params.items()]
    parts += [table(rows, ["参数", "值", "中文解析"]), ""]

if MISSING:
    unique = sorted(set(MISSING))
    parts += ["## 未覆盖的解析（生成器自检）", ""]
    parts += [f"- `{item}`" for item in unique]
    parts += [""]

output = ROOT / "docs/项目参数附录_20261103.md"
output.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {output}, {len(parts)} lines")
print("unclassified BASE_CFG:", OTHER)
print("missing descriptions:", len(set(MISSING)))
for item in sorted(set(MISSING)):
    print("  MISSING", item)
