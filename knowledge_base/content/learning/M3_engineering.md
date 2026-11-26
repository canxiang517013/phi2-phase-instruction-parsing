# M3 工程手册：AirSim / PX4 / ROS2 / GGUF

> 目标：能从零把“云端相位 → 端侧 SLM → 安全层 → PX4/AirSim”跑起来，并知道每个错误先查哪里。

## 1. 环境分层

| 层 | 位置 | 作用 |
|---|---|---|
| Windows | AirSim Blocks (UE4)、QGC、llama_cpp.server | 物理/渲染、地面站、SLM 推理 |
| WSL2 | Ubuntu 22.04、ROS2 Humble、PX4 SITL、`~/px4_ws` | 多机 PX4 实例、DDS、ROS 节点 |
| 网络 | Windows 主机 IP `172.21.112.1` | WSL 访问 AirSim/LLM 的地址 |

关键：AirSim 的 `settings.json` 里 `LocalHostIp`、`ControlIp=remote`、`TcpPort` 必须与 PX4 实例一一对应。

## 2. 4 机 AirSim 场景

`Documents/AirSim/settings.json`：

| 机体 | X/Y | TCP | ControlLocal/Remote |
|---|---|---|---|
| Red_1 | 0/0 | 4560 | 14540/14580 |
| Red_2 | 0/5 | 4561 | 14541/14581 |
| Red_3 | 0/-5 | 4562 | 14542/14582 |
| Blue_1 | 60/60 | 4563 | 14543/14583 |

- `ClockType: SteppableClock` + `LockStep: true`：AirSim 等所有 PX4 步进；**PX4 数量必须与 settings 里的机数一致**，否则会卡住。
- 6 机 3v3 配置备份：`settings_6uav_3v3_20261022.json.bak`。
- 进入 Play 后，`41451` RPC 才监听；用 `airsim.MultirotorClient(ip=172.21.112.1)` 验证 `listVehicles()`。

## 3. PX4 SITL 多机

```bash
# WSL 内（示意；实际脚本见 launch/launch_4uav_p04_closed.sh）
cd ~/PX4-Autopilot/build/px4_sitl_default
for i in 0 1 2 3; do
  PX4_SIM_HOST_ADDR=172.21.112.1 PX4_SYS_AUTOSTART=10016 bin/px4 -i $i &
  sleep 12
done
```

- `-i 0` 用 `/fmu`；`-i 1..3` 用 `/px4_1/fmu`…`/px4_3/fmu`。
- 每个实例通过 TCP 连 AirSim 对应 `TcpPort`；连不上时看 `/tmp/px4_$i.log` 的 `simulator`/`mavlink` 行。
- 话题验证：`ros2 topic list | grep '^/fmu/'`，四机正常约 96 个话题。

## 4. ROS2 节点链路

```
/cloud/situation → phase_gen → /cloud/phase (Header) + /cloud/heartbeat (Header)
  → mission_commander (PhaseLink + SafetyLayer + SLM)
  → /mission/primitive (String JSON)
  → mappo_formation / mappo_policy_node
  → PX4 Offboard
```

- `mission_commander` 的 `nl_topic=/nl_input`、`phase_topic=/cloud/phase`、`heartbeat_topic=/cloud/heartbeat`。
- PhaseLink：TTL 2s、3s 退化、重放拒收；`Header.stamp` 必须是当前 ROS 时间。
- SafetyLayer：schema → 包络 → 分轴数值溯源 → ID 溯源 → 相位一致；拒绝即不发原语（保持上一目标/悬停）。

## 5. SLM 服务（GGUF）

```bash
# Windows，llama_cpp.server（OpenAI 兼容 /v1/completions）
python -m llama_cpp.server --model phi2-phased-v5-q5_k_m.gguf \
  --model_alias phi2-phased-v5-q5_k_m.gguf --host 0.0.0.0 --port 8080 \
  --n_ctx 512 --n_gpu_layers -1
```

- 从 WSL 测试：`curl http://172.21.112.1:8080/v1/completions -d '{"model":"...","prompt":"..."}'`。
- 模型切换：v5 Q5 → v5 Q4 → Qwen Q8；每次重启 server，`--model_alias` 与 `PHI2_MODEL` 一致。
- 常见坑：`--host 127.0.0.1` 时 WSL 访问不到；端口 8080 被旧进程占用；模型路径相对 cwd。

## 6. 一键闭环

```bash
# WSL，仓库根
PHI2_MODEL=phi2-phased-v5-q5_k_m.gguf \
  bash launch/launch_4uav_p04_closed.sh
# 单集实验（推荐）
PREFIX=A_v5 START=0 END=19 PHI2_MODEL=... bash scripts/p04_run_A_batch.sh
```

启动顺序：AirSim Play → llama server → launch（PX4 ×4 → DDS → phase_gen → commander → MAPPO）。
脚本会自动清理旧 PX4/节点；`EPISODE_TICKS` 可控制上限。

## 7. 排障顺序

| 现象 | 先查 |
|---|---|
| `41451` 拒绝 | AirSim 是否 Play；防火墙；是否连错 IP |
| PX4 话题少 | `settings.json` 机数/TcpPort；`/tmp/px4_$i.log`；DDS Agent 是否起 |
| commander 不调模型 | `phi2_base_url` 是否 `172.21.112.1:8080/v1`；模型 alias；`/tmp/p04_commander.log` |
| 安全层全拒 | 看 `reason`：schema/包络/溯源/相位；对照 `phase_rules.py` |
| MAPPO 不结束 | `episode_ticks`；链路 heartbeat 是否持续；leader 是否到达 |
| 任务成功率 0 | 执行器 gap（avg 57m）；先看 leader 是否到达，再看编队 |

## 8. 本项目的“已知坑”

1. `launch/deploy_to_wsl.sh` 已失效（引用 9 个已移走文件）；用 `scripts/deploy_formation_to_wsl.sh`。
2. `scripts/`/`launch/` 有 20+ 处硬编码 `/mnt/d/2026-2027/Phi-2 QLoRA`；迁移时改 `PROJECT_ROOT`。
3. WSL 与 Windows 的 `127.0.0.1` 不是同一个地址；跨系统用 `172.21.112.1`。
4. AirSim 的 `listVehicles()` 顺序不保证与 settings 顺序一致；PX4 按 TcpPort 连接，不按名字。
5. QGC 可能自动连接 14550，与 settings 的 ControlPortLocal 不冲突；不需要 QGC 也能跑 headless。
