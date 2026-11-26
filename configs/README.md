# configs/：平台级配置

> 状态：现行说明（2026-11-26）。

| 文件 | 用途 |
|---|---|
| `manifest_external_assets.json` | **外部资产声明**：哪些 MANIFEST 条目有意不入库（adapter、`.pth`、TensorBoard、结果压缩包）。验证器在 `--manifest-mode repository` 下据此放行 |
| `game_3v3.json`、`game_3v3_randomized.json` | 3v3 博弈环境的配置，后者是随机化版本（已退役的负对照） |
| `airsim/airsim_2v2.json` | AirSim 2v2 仿真配置，内含写死的内网 IP |
| `fault_injection/` | 相位链路的故障注入场景：断连 10 秒、重放 8 秒 |
| `scenarios/situations_testset.json` | 态势测试集 |

`docs/engineering/02_命名与目录规范.md` 规划的 `robots/`、`formations/` 两个子目录在服务器上建了空骨架，仓库里没有内容。

新增带清单的实验目录且含不入库文件时，在 `manifest_external_assets.json` 里登记，模式语法见 `docs/platform/03_数据与结果存储规范.md` §4。
