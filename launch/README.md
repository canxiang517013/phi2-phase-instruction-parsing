# launch/：仿真启动与 WSL 部署脚本

> 状态：现行说明（2026-11-26）。只能在 WSL2（Ubuntu 22.04、ROS 2 Humble、PX4、AirSim）里运行。

| 脚本 | 作用 |
|---|---|
| `deploy_to_wsl.sh` | 把仓库部署到 WSL 的 ROS 2 工作空间 |
| `launch_1uav.sh` | 单机 |
| `launch_4uav_formation.sh`、`launch_4uav_formation_3d.sh` | 四机编队（2D、3D 策略） |
| `launch_4uav_p04_closed.sh` | P0-4 闭环（双机） |
| `launch_4uav_adversarial.sh`、`launch_6uav_adversarial.sh` | 四机、六机对抗 |

## 注意

- 写死了另一台机器的 ROS 2 工作空间路径 `/home/chuanyu/px4_ws` 与本仓库的 WSL 路径 `/mnt/d/2026-2027/Phi-2 QLoRA`。换机器要改。
- `launch_1uav.sh` 与 `deploy_to_wsl.sh` 仍用旧包名 `nl_command`，并调用已不存在的 `phase_fault_proxy.py`（现在是 `src/nodes/tools/fault_proxy.py`）。
- ROS 2 包 `uav_adversarial` 的定义文件不在仓库里，靠 `scripts/deploy_formation_to_wsl.sh` 生成。
- 节点说明见 [`src/nodes/README.md`](../src/nodes/README.md)。
