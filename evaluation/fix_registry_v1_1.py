#!/usr/bin/env python3
"""生成 e21_family_registry v1.1（勘误版；原 v2.1 文件保留不动，仅另存新版本）。

勘误三处（响应 2026-11-21 S4 第二轮原件审计第 3 节）：
  E1 diamond_ood_subset 旧值（每族 2 例共 4 例）作废——v2.1 冻结条件零 diamond（PD-04 移除）
  E2 hierarchy.normalized_skeleton=80 为 v2.1 实测；note 中「53 骨架」标注为 v1 旧文案
  E3 formations_reconfigure line 出现两次——如实登记为 E21-DEV-02 根因
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "e21_family_registry.json"
DST = HERE / "e21_family_registry_v1_1.json"


def main():
    d = json.loads(SRC.read_text(encoding="utf-8"))
    d["version"] = ("e21_v2.1-registry-v1.1（2026-11-21 勘误版；勘误以本文件 "
                    "errata_v1_1 节与 e21_registry_errata_dev02.md 为准）")
    d["supersedes"] = "e21_v2.1 registry（哈希见 s4_response_e21_20261121(v1) MANIFEST；" \
                      "原文件保留不动）"
    h = d["hierarchy"]
    h["normalized_skeleton"] = ("归一化用户文本骨架（v2.1 冻结 held-out 内 80 种；"
                                "v1 文案 53 为旧值，见 note）——隔离检查单元")
    h["note"] = ("一个 macro family 含多个 skeleton 变体；v1 旧值 53 骨架仅作历史参照，"
                 "现值 80；不得把骨架数声称为独立模板族数")
    cov = d["coverage"]
    cov["diamond_ood_subset"] = ("作废（v1 文案）：v2.1 冻结条件零 diamond——合同外队形"
                                 "已于正式评测前移除（PD-04 G-D 披露）；本字段旧值"
                                 "「每族 2 例、共 4 例」与冻结条件矛盾，不得引用")
    cov["formations_reconfigure"] = {
        "list": ["line", "wedge", "grid", "column", "circle", "line"],
        "errata": "第 6 位与第 1 位均为 line——v2.1 移除 diamond 时以 line 回填所致；"
                  "RECONFIGURE ids/target 为契约常量，队形相同即整条输入全等，"
                  "构成 E21-DEV-02 重复输入（F07-P01=P06、F08-P01=P06）；"
                  "去重与组合敏感性见 stats_e21_summary.md §6c"}
    cov["reconfigure_collective_vocabulary"] = (
        "F07「Brigade」、F08「Fleet」为 held-out 新集体词；RECONFIGURE gold "
        "[1,2,3,4] 依据冻结核约常量（PD-04 G-A，同 phase_200 集体约定），"
        "并非 gen_testset.cmd_subject 词表匹配——cmd_subject 显式前缀仅 "
        "All units/Everyone/Squad/Team；词义合同可追溯性待审查方语义裁决")
    d["errata_v1_1"] = [
        "E1 diamond_ood_subset 旧值作废（冻结条件零 diamond）",
        "E2 skeleton 数 80（现值）/53（v1 旧文案）已分别标注",
        "E3 formations_reconfigure line 重复 = E21-DEV-02 根因，如实登记",
        "E4 Brigade/Fleet 集体词义裁决待审查方确认（见上）",
    ]
    # ---- E5（2026-11-21 第二轮 v2 复核）：案例独立性文字同步 ----
    d["version"] = ("e21_v2.1-registry-v1.2（2026-11-21 勘误版；E1–E5 见 errata_v1_2 节"
                    "与 e21_registry_errata_e5_20261121.md）")
    d["hierarchy"]["case"] = (
        "120 个设计案例槽位（design case slots），其中 118 个唯一 user/gold 任务"
        "（Phase 60 槽位→58 唯一，DEV-02 重复；Basic 60 槽位→60 唯一）；"
        "60 Phase 案例双渲染 + 60 Basic = 每 seed 180 条渲染行，三 seed 共 540 条"
        "推理观测——槽位数不得写成独立任务数")
    d["errata_v1_2"] = d["errata_v1_1"] + [
        "E5 hierarchy.case「120 个独立任务案例」改为「120 设计槽位；118 唯一任务"
        "（58 Phase + 60 Basic）；每 seed 180 渲染行；三 seed 540 推理记录」",
    ]
    DST = HERE / "e21_family_registry_v1_2.json"
    DST.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n",
                   encoding="utf-8")
    print("WROTE", DST.name)
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
