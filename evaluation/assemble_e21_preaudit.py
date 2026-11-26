#!/usr/bin/env python3
"""组装 E21 运行前审计包（响应：近重复审查 / E21-PD-01 偏离审批 / 族层级统一 / E21-PD-02 回归）。"""
import hashlib
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results_e21"
PKG = RES / "e21_preaudit_20261120"
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"
PROTO = ROOT / "research" / "experiments" / "protocol_E21_holdout_families.md"

FILES = [
    (HERE / "e21_neardup_audit.md", "e21_neardup_audit.md",
     "近重复双人审查表：每族 2 条 held-out vs 训练最近邻 + 双人签注行（待两位真实审查人签注；"
     "复核方意见可作为 AI 辅助独立复核另行记录）"),
    (HERE / "e21_family_registry.json", "e21_family_registry.json",
     "10 macro family + hierarchy 四层定义 + 覆盖矩阵：F01/F02→ASSEMBLE、F03/F04→HOLD、"
     "F05/F06→RECON、F07/F08→RECONFIGURE、F09/F10→OBSTACLE_AVOID"),
    (RES / "preaudit" / "pd01_parity_table.md", "pd01_parity_table.md",
     "E21-PD-01：60 条全量 parity 预检（tokens(C)/tokens(B′原)/Δ原/变体选型/Δ终/排除）"),
    (RES / "preaudit" / "pd01_parity_table.csv", "pd01_parity_table.csv", "同上 CSV"),
    (RES / "preaudit" / "pd02_regression.md", "pd02_regression.md",
     "E21-PD-02：3 再生成 Q8_0 × 30 条固定历史输入回归（逐条判定一致 30/29/29）"),
    (RES / "preaudit" / "pd02_regression.csv", "pd02_regression.csv", "同上 CSV"),
    (RES / "preaudit" / "pd01_parity_table_v2_1_final.md", "pd01_parity_table_v2_1_final.md",
     "E21-PD-01 最终版：v2.1 冻结 prompt 全量 60 行 parity 预检（含 conditions SHA256）"),
    (RES / "preaudit" / "pd01_parity_table_v2_1_final.csv", "pd01_parity_table_v2_1_final.csv",
     "同上 CSV"),
    (RES / "preaudit" / "pd01_parity_table_v1_errata.md", "pd01_parity_table_v1_errata.md",
     "v1 旧表（勘误历史保留；与最终表 60 行逐行一致）"),
    (HERE / "results_e21" / "e21_gold_contract_check.md", "e21_gold_contract_check.md",
     "v2.1 Gold 合同自动断言报告（540 断言 0 错误；B1/B2/R1/R2/R3/P1/X1/X2）"),
    (HERE / "results_e21" / "e21_gold_contract_detail.csv", "e21_gold_contract_detail.csv",
     "逐案例断言明细（check/case_id/ok）"),
    (TS / "e21_conditions_v2_1.jsonl", "e21_conditions_v2_1.jsonl",
     "v2.1 冻结条件文件（180 行；RECONFIGURE 契约集体 [1,2,3,4]；basic formation=free）"),
    (HERE / "check_e21_gold_contract.py", "check_e21_gold_contract.py",
     "Gold 检查器源码（可审计实现）"),
    (HERE / "gen_e21_holdout.py", "gen_e21_holdout.py", "v2.1 生成器源码"),
    (RES / "indomain_baseline" / "indomain_baseline_summary.md",
     "indomain_baseline_summary.md",
     "PD-02 附加要求：三再生成构建 × phase_200/basic_240 同构建基线（drop 基线臂）"),
    (RES / "indomain_baseline" / "indomain_baseline_summary.json",
     "indomain_baseline_summary.json", "同上 JSON"),
    (RES / "indomain_baseline" / "run_config_indomain.json", "run_config_indomain.json",
     "基线冻结配置（模型 SHA256/套件哈希/推理参数）"),
    (PROTO, "protocol_E21_holdout_families.md", "协议 v3 状态同步副本"),
]


def main():
    PKG.mkdir(parents=True, exist_ok=True)
    lines = [
        "# E21 运行前审计包（2026-11-20）",
        "",
        "响应三项门禁：近重复审查材料 / E21-PD-01 偏离审批 / 族层级统一；含 E21-PD-02 回归检查。",
        "",
        "## 文件清单（SHA256 前 16 位）", "",
        "| 文件 | SHA256-16 | 字节 | 用途 |", "|---|---|---|---|",
    ]
    for src, name, purpose in FILES:
        if not src.exists():
            lines.append("| %s | MISSING | - | %s |" % (name, purpose))
            continue
        dst = PKG / name
        shutil.copyfile(src, dst)
        h = hashlib.sha256(dst.read_bytes()).hexdigest()
        lines.append("| %s | %s | %d | %s |" % (name, h, dst.stat().st_size, purpose))
    pd1 = read_summary(PKG / "pd01_parity_table_v2_1_final.md")
    lines += [
        "", "## 关键数字（最终冻结口径，v2.1）", "",
        "- B-prime 总数 60；原始超差（|Δ|>2）**24/60**；构造期变体修复后仍超差"
        "（排除）**24/60 = 40%**（上限 10%，不追溯改写）；排除分族：F07 6 + F08 6"
        "（RECONFIGURE）+ F09 6 + F10 6（OBSTACLE_AVOID）",
        "- parity-valid B′ 配对 = **36 对**（最终 v2.1 全量预检确定），覆盖 F01–F06 "
        "六个 macro family（ASSEMBLE/HOLD/RECON 三类相位，各 12 对）",
        "- 全部 60 条 phase 案例仍参与 C-style 绝对泛化分析；24 条排除行仅描述性",
        "- 族层级四层表见 registry.hierarchy；**36 对 C/B′ 始终限定为受限探索性比较**"
        "（E21-PD-01），不因批准偏离处置而恢复确认性地位",
        "", "## PD-04 披露（2026-11-20）", "",
        "- diamond 覆盖偏离：预注册 diamond 队形经核验在冻结命令合同枚举之外，"
        "正式评测前移除——数据集仅评合同内队形；此为已登记覆盖偏离，非模型行为证据",
        "- 第二次版本修复：v2.0→v2.1（gold 契约修正）超出原 v1→v2 单次修复路径，"
        "已作为有限 S5 偏离登记",
        "- F07-P01 预览披露：正式评测前执行了 F07-P01 单例端到端冒烟并查看 "
        "primary_ok=True；未用于选择模型/调整提示/修改 gold/改变数据集；"
        "F07-P01 保留于完整评测，最终报告含排除该案例的敏感性结果",
        "", "## 审查方裁决请求", "",
        "1. 近重复逐案例判定（通过 / 需修改 / 不通过）——30 组实际存在组",
        "2. E21-PD-01 放行边界确认：36 对 C/B′ 始终限定为受限探索性比较",
        "3. 族层级四层表确认",
    ]
    (PKG / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("AUDIT PACKAGE ->", str(PKG))
    print("files:", len(list(PKG.iterdir())))


def read_summary(p):
    return p.read_text(encoding="utf-8")


if __name__ == "__main__":
    main()
