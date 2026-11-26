# RECONFIGURE 契约修复与 WSL 部署验证（2026-11-05）

## 1. 修复内容

修复范围：

- `src/common/safety_layer.py`
- `src/common/phase_rules.py`

核心变化：

1. `parse_phase("RECONFIGURE@<formation>")` 返回契约目标：

```python
{"type": "RECONFIGURE", "target": [15.0, 15.0, 8.0], "formation": "<formation>"}
```

2. `x=15`、`y=15`、`z=8` 进入相位派生允许集，正确输出不再被
   `unverified-number[x]:±15` 误拒。
3. RECONFIGURE 的输出目标必须等于 `(15,15,8)`；否则拒绝原因为
   `phase-target-mismatch`。
4. RECONFIGURE 下：
   - multi/collective 输出的 formation 必须等于相位 formation；
   - single-agent 允许 `formation="free"`。
5. formation 词表统一，包含 `column`。
6. ID 溯源补齐：显式 ID / range / 集合词来源可验证。

修复 diff：

```text
evaluation/reconfigure_contract_fix_20261105.patch
```

## 2. Windows 侧验证

### 2.1 selftest

| 模块 | 结果 |
|---|---|
| `src/common/safety_layer.py --selftest` | **13/13 PASS，0 FAIL** |
| `src/common/phase_rules.py --selftest` | 全部通过（12 合法 + 14 非法 + 5 类型 + 6 规则） |
| `src/common/phase_link.py --selftest` | 全部通过 |
| `src/common/safety_adversarial.py --selftest` | 全部通过 |

新增关键用例：

- RECONFIGURE 多机正确输出 → accept；
- RECONFIGURE 单机 `free` 正确输出 → accept。

### 2.2 金标准重放

用测试集金标准构造模型输出，并通过 `SafetyLayer.check` 重放：

| 测试集 | n | 接受 | 拒绝 |
|---|---:|---:|---:|
| basic_240 | 240 | **240** | 0 |
| phase_200 | 200 | **200** | 0 |
| 其中 RECONFIGURE | 40 | **40** | 0 |

结论：契约层已修复；金标准正确输出不再出现
`unverified-number[x]:±15` 误拒。

## 3. WSL 部署

### 3.1 部署前备份

备份目录：

```text
results/wsl_deploy_backup_20261105/
```

内容：

- `wsl_common_before.tar.gz`：部署前 WSL 侧 `safety_layer.py`、`phase_rules.py`
- `SHA256SUMS.before`
- `check_p04_deploy.log`
- `wsl_safety_selftest.log`
- `SHA256SUMS.windows`
- `SHA256SUMS.wsl`

部署前哈希：

```text
efba5eca1745f86e80e5c0140b90523535ff2a727ddc4175e81c7de781a784b8  safety_layer.py
b94d2cbe99687d5bbf06ec4f469f169eb8c57846631e835fcdef742a0ee0465a  phase_rules.py
```

### 3.2 部署过程

执行：

```bash
wsl -d Ubuntu-22.04 -- python3 /mnt/d/2026-2027/Phi-2\ QLoRA/create_wsl_package.py
```

部署日志显示以下文件已复制：

- `src/common/phase_rules.py`
- `src/common/phase_link.py`
- `src/common/safety_layer.py`
- `src/common/safety_adversarial.py`
- edge/cloud/referee/tools 相关节点

### 3.3 部署脚本必要修复

首次 `colcon build` 失败：

```text
CMake Error: ... does not appear to contain CMakeLists.txt
```

原因是 `create_wsl_package.py` 生成的 `package.xml` 未声明
`ament_python` build type，且包根目录缺 `uav_adversarial/__init__.py`。

已在 `create_wsl_package.py` 中修复：

1. `package.xml` 增加：

```xml
<export>
  <build_type>ament_python</build_type>
</export>
```

2. 创建包根 `uav_adversarial/__init__.py`。

注意：`create_wsl_package.py` 被 `.gitignore` 忽略，因此上述部署脚本修复
不在 `reconfigure_contract_fix_20261105.patch` 中；本节为其审计记录。

修复后构建结果：

```text
Starting >>> uav_adversarial
Finished <<< uav_adversarial
Summary: 1 package finished
```

### 3.4 部署后验证

`scripts/check_p04_deploy.sh` 输出：

- 入口点可见：
  - `uav_adversarial mappo_formation`
  - `uav_adversarial mission_commander`
- `p04_link/mapper/commander import OK`
- phase link 状态机：接受/退化/恢复 OK；
- formation offsets：circle/line/column OK；
- safety selftest 关键 RECONFIGURE 用例通过。

另跑完整 WSL safety selftest：

```text
PASS_COUNT=13
FAIL_COUNT=0
```

契约检查：

```python
parse_phase("RECONFIGURE@grid")
# {'type': 'RECONFIGURE', 'target': [15.0, 15.0, 8.0], 'formation': 'grid'}
```

部署后 Windows/WSL 哈希一致：

```text
19f58b1b119b375f8f3b2c072ce873c06b7a91f760839fb8b0deae78da31b45c  safety_layer.py
1cbe8f65cf9fe96f55ae9b56a86670c6975ca9f775c67acc707a649916e06503  phase_rules.py
```

## 4. 对 11/6 重跑的预期

契约层修复后：

- **正确输出 `(15,15,8)` 会被接受**；
- 若模型仍输出 `(15,15,15)`、`(15,15,5)` 等，将被
  `phase-target-mismatch` 拒绝；
- 因此 11/6 的重跑可能仍为 0 接受率，但拒绝原因应从
  “契约误拒”变为“模型目标错误”。

验收应分两层：

1. **契约层硬门**：金标准 40/40 接受；正确输出不再出现
   `unverified-number[x]:±15`；
2. **模型层结果**：如实报告接受率与拒绝原因分布；
   若仍为 0，不得写成修复失败，应写“契约已修，模型仍输出错误目标”。

## 5. 未做

- 未跑 19–20 条 RECONFIGURE 闭环重跑（11/6）；
- 未提交 git；
- 未修改模型 prompt / 权重。
