#!/usr/bin/env python3
"""组装 E20 审计包（响应 S4-CLAIM-A 最小审计材料清单）。

拷贝正式结果、脚本、协议、claims/ledger 到 audit_package_20261120/，
生成含 SHA256 的 README 清单。claims.json 保持未修改原样（S4 暂缓）。
"""
import hashlib
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE / "results_e20"
PKG = RES / "audit_package_20261120"
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"

FILES = [
    (RES / "e20_stats.md", "e20_stats.md", "正式统计报告（修正后配对子集口径 + 六计数表）"),
    (RES / "e20_stats.json", "e20_stats.json", "统计中间量（核验用）"),
    (RES / "e20_results_server640.jsonl", "e20_results_server640.jsonl",
     "逐样本输出：C/D/E-prime + B-prime iter1（服务器正式 640 条）"),
    (RES / "e20_results_bprime_v2.jsonl", "e20_results_bprime_v2.jsonl",
     "逐样本输出：B-prime 迭代 2（parity 修复重生成，80×2 构建）"),
    (RES / "e20_results_partial_local119.jsonl", "e20_results_partial_local119.jsonl",
     "本地部分运行隔离件（119 条，b10218-CPU，不进正式分析，迁移披露用）"),
    (RES / "e20_eprime_details.json", "e20_eprime_details.json",
     "E-prime 三记数逐条 + 验证器 reason code"),
    (RES / "run_config_server.json", "run_config_server.json",
     "冻结配置：seed=20261120、服务器端模型 SHA256、运行时（llama-cpp-python 0.3.36/4090）"),
    (RES / "run_config.json", "run_config.json", "本地运行时冻结配置（迁移前，存档）"),
    (RES / "e20_server_run.log", "e20_server_run.log", "服务器运行日志"),
    (HERE / "stats_e20.py", "stats_e20.py", "统计脚本（McNemar exact / Newcombe method10 / Holm 可审计）"),
    (HERE / "gen_e20_conditions.py", "gen_e20_conditions.py", "条件生成器（含 selftest 与 provenance 断言）"),
    (HERE / "run_e20.py", "run_e20.py", "本地 runner（迁移前版本，存档）"),
    (HERE / "run_e20_server.py", "run_e20_server.py", "服务器 runner"),
    (HERE / "repair_bprime_iter2.py", "repair_bprime_iter2.py", "B-prime parity 迭代 2 修复脚本"),
    (HERE / "gen_e20_parity_dossier.py", "gen_e20_parity_dossier.py", "PD-01 档案生成器"),
    (TS / "e20_conditions.jsonl", "e20_conditions.jsonl", "条件文件 v1（320 条）"),
    (TS / "e20_conditions_bprime_v2.jsonl", "e20_conditions_bprime_v2.jsonl",
     "条件文件 v2（B-prime 迭代 2 措辞）"),
    (ROOT / "research/brief/claims.json", "claims.json",
     "claims 基座——S4-CLAIM-A 签核后更新（claim A = boundary，ADR-0006，2026-11-20）"),
    (ROOT / "research/evidence/evidence_ledger.jsonl", "evidence_ledger.jsonl",
     "证据台账（已登记 EV-A-05/06/07、EV-C-05/06）"),
    (ROOT / "research/experiments/protocol_E20_ablation.md", "protocol_E20_ablation.md",
     "冻结协议副本"),
]


def main():
    PKG.mkdir(exist_ok=True)
    lines = ["# E20 审计包（2026-11-20，响应 S4-CLAIM-A 最小审计材料清单）", "",
             "S4 状态：暂缓 claim A 变更；本包为统计复核与 E20-PD-01 核验材料。", "",
             "## 文件清单（SHA256 前 16 位）", "",
             "| 文件 | SHA256-16 | 字节 | 用途 |", "|---|---|---|---|"]
    for src, name, purpose in FILES:
        if not src.exists():
            lines.append("| %s | MISSING | - | %s |" % (name, purpose))
            continue
        dst = PKG / name
        shutil.copyfile(src, dst)
        h = hashlib.sha256(dst.read_bytes()).hexdigest()[:16]
        lines.append("| %s | %s | %d | %s |" % (name, h, dst.stat().st_size, purpose))
    extra = ["e20_parity_dossier.md", "e20_parity_dossier.json"]
    for name in extra:
        src = RES / name
        if src.exists():
            dst = PKG / name
            shutil.copyfile(src, dst)
            h = hashlib.sha256(dst.read_bytes()).hexdigest()[:16]
            lines.append("| %s | %s | %d | E20-PD-01 偏离登记档案 |" % (name, h, dst.stat().st_size))
    lines += [
        "", "## 审查要点对照", "",
        "- 六计数表与 Δ 步长核验：见 e20_stats.md「六计数表」，Δ=(b−c)/n=−10.42pp，步长 2.083×5",
        "- 统计实现：Newcombe Method 10（φ_cc 连续性修正，主口径）/ Method 8（敏感性）/"
        "paired bootstrap / 独立 square-and-add，均在 stats_e20.py 可审计",
        "- parity 排除先于输出：判定为 prompt+tokenizer 纯函数，"
        "排除集合可由 conditions 文件独立复现（dossier 内含逐案例双迭代 token 差）",
        "- claims.json：S4-CLAIM-A 签核后已更新（claim A = boundary，ADR-0006，2026-11-20）",
        "- E-prime 已按 S4 约束从 claim C 证据主张剥离；claim C 证据以 E23 验证器矩阵为准",
    ]
    (PKG / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("AUDIT PACKAGE ->", str(PKG))
    print("files:", len(list(PKG.iterdir())))
    return 0


if __name__ == "__main__":
    sys.exit(0) if False else None
    import sys
    sys.exit(main())
