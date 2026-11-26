# src/nodes/：ROS 2 节点（部署层）

> 状态：现行说明（2026-11-26）。这些节点只能在 WSL2 的 ROS 2 Humble + PX4 + AirSim 环境里运行，在 Windows 上无法直接测试。

## 四组节点

| 目录 | 节点 | 作用 |
|---|---|---|
| `cloud/` | `phase_generator.py` | 云端相位规划器：根据态势切换相位 |
| | `phase_generator_adv.py`、`phase_generator_3v3.py` | 分队对抗与 3v3 的相位生成器 |
| | `heartbeat_node.py` | 心跳 |
| `edge/` | `nl_command_node.py` | 端侧指令节点：自然语言 → SLM → 安全层 → PX4 Offboard（P0-4 双机闭环） |
| | `mission_commander_node.py` | 任务指挥节点：边缘 SLM，不直接连接 PX4 |
| | `mappo_policy_node.py` | 2D MAPPO 编队策略 → PX4 的桥接节点 |
| | `mappo_bridge_math.py` | 桥接数学，纯 numpy；训练与部署共用的控制数学在 `src/common/control_math_3d.py` |
| | `p04_link.py` | 心跳与相位双通道链路状态机 |
| `referee/` | `referee_node.py`、`referee_3v3.py` | 对抗裁判：判胜负、生成交战态势 |
| `tools/` | `fault_proxy.py` | 云到边相位信道的故障注入代理 |
| | `phase_consistency.py` | 规则引擎与云端 LLM 的相位推断一致性评测（离线） |

拓扑是 cloud、edge、referee 三层。Red、Blue、Referee 之间的边界条款见 `docs/engineering/02_命名与目录规范.md` §7 与 `docs/engineering/03_目标架构_3v3对抗.md`。

## 部署在哪里

**ROS 2 包的定义不在本仓库里。** `uav_adversarial` 的 `setup.py` 与 `package.xml` 只存在于 WSL 工作空间，靠 `scripts/deploy_formation_to_wsl.sh` 就地打补丁加入口点。启动脚本在 `launch/`。

## 注意

- 多个脚本写死了另一台机器的 ROS 2 工作空间路径 `/home/chuanyu/px4_ws`，以及仓库的 WSL 路径 `/mnt/d/2026-2027/Phi-2 QLoRA`。
- 云端节点与 AirSim 配置里写死了内网 IP。
- `launch/launch_1uav.sh` 与 `launch/deploy_to_wsl.sh` 仍在用旧包名 `nl_command`，并调用已不存在的 `phase_fault_proxy.py`（现在是 `src/nodes/tools/fault_proxy.py`）。
- API 密钥一律通过环境变量读取（`DEEPSEEK_API_KEY`、`GLM_API_KEY`、`CLOUD_LLM_API_KEY`），代码里没有硬编码的密钥。
