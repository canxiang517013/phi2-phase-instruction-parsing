#!/usr/bin/env python3
"""组装 E21 S4 整改回件包（2026-11-21）。

内容：540 结果原件 + 运行日志 + 冻结 run_config + conditions + 可审计统计脚本
与输出 + README（S4 四项整改关闭说明）+ MANIFEST.sha256。
"""
import hashlib
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_COMMON = HERE.parent / "src" / "common"
RES = HERE / "results_e21"
PKG = RES / "s4_response_e21_20261121_v6"
SRC = {
    "e21_results_540.jsonl": RES / "formal_540" / "e21_results_540.jsonl",
    "e21_formal_run.log": RES / "formal_540" / "e21_formal_run.log",
    "run_config.json": RES / "formal_540" / "run_config.json",
    "e21_conditions_v2_1.jsonl": HERE / "testsets" / "e21_conditions_v2_1.jsonl",
    "stats_e21.py": HERE / "stats_e21.py",
    "stats_e21_summary.md": RES / "stats_e21_summary.md",
    "stats_e21_summary.json": RES / "stats_e21_summary.json",
    "e21_gold_contract_check.md": RES / "e21_gold_contract_check.md",
    "e21_gold_contract_detail.csv": RES / "e21_gold_contract_detail.csv",
    "pd01_parity_table_v2_1_final.csv": RES / "preaudit" / "pd01_parity_table_v2_1_final.csv",
    "pd01_parity_table_v2_1_final.md": RES / "preaudit" / "pd01_parity_table_v2_1_final.md",
    "indomain_baseline_summary.json": RES / "indomain_baseline" / "indomain_baseline_summary.json",
    "audit_e21_signoff_timeline.md": RES / "audit_e21_signoff_timeline.md",
    # S4 原件复核轮追加：官方 judge 冻结源码 + 包内独立复算 + v1.2.1 人工复核资料
    "frozen_source/eval_run.py": HERE / "eval_run.py",
    "frozen_source/gen_testset.py": HERE / "gen_testset.py",
    "frozen_source/check_e21_gold_contract.py": HERE / "check_e21_gold_contract.py",
    "verify_package.py": HERE / "verify_package.py",
    "e21_neardup_audit.md": HERE / "e21_neardup_audit.md",
    "e21_family_registry.json": HERE / "e21_family_registry.json",
    # DEV-02 勘误轮追加：registry v1.1 + 独立勘误补遗 + phase_rules 依赖
    "e21_family_registry_v1_1.json": HERE / "e21_family_registry_v1_1.json",
    "e21_registry_errata_dev02.md": HERE / "e21_registry_errata_dev02.md",
    # v3 追加：E5 勘误（registry v1.2）、双签时间线修订版、E4 合同注记
    "e21_family_registry_v1_2.json": HERE / "e21_family_registry_v1_2.json",
    "e21_registry_errata_e5_20261121.md": HERE / "e21_registry_errata_e5_20261121.md",
    "audit_e21_signoff_timeline_v2.md": HERE / "audit_e21_signoff_timeline_v2.md",
    "e4_collective_vocabulary_contract_note.md": HERE / "e4_collective_vocabulary_contract_note.md",
    "readme_errata_dualsig_20261121.md": HERE / "readme_errata_dualsig_20261121.md",
    # v5 追加：E4 裁决转录版 + 双签路径 2 attestation 文书 ×2
    "e4_semantic_adjudication_record_signed.md": HERE / "e4_semantic_adjudication_record_signed.md",
    "attestation_reviewer1_20261121.md": HERE / "attestation_reviewer1_20261121.md",
    "attestation_reviewer2_20261121.md": HERE / "attestation_reviewer2_20261121.md",
    "signing_confirmation_20261121.md": HERE / "signing_confirmation_20261121.md",
    "frozen_source/phase_rules.py": ROOT_COMMON / "phase_rules.py",
}


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    PKG.mkdir(parents=True, exist_ok=True)
    lines = [
        "# E21 S4 整改回件包 v6（2026-11-21；签署完成回执轮——S4 剩余门禁关闭申请）", "",
        "本包为 v5（s4_response_e21_20261121_v5，32 文件，VERIFY ALL PASS）的"
        "**完整超集**；v1–v5 保留不动。v6 新增：签署完成回执"
        "（signing_confirmation_20261121.md）——作者确认 ①E4 语义裁决记录已由"
        "有权裁决人（作者）签署（纸质原件留存；数字化版 SHA256-16 d12c274cfc1593a8）；"
        "②两份 retrospective attestation 已由审查人 1/2 以真实当前日期 2026-11-21 "
        "签署（d241359148a0e4df / 452a311b9fb3ec62；签署件留存，身份项目内部可核对、"
        "脱敏登记）。纸质原件与数字化版如有出入以原件为准。",
        "",
        "**门禁申请状态**：E4 词义裁决、双签留档两项在档案层面关闭；S4 八项门禁"
        "全部处置完毕。提请审查方核验本包并签发 S4-E21-RESULT-PASS（程序性职权在"
        "审查方）。DEV-01「运行前无可审核签注记录」的事实登记永久保留，不因签署"
        "完成而改写。", "",
        "## 安全扫描说明（frozen_source/eval_run.py 三处路径拼接标记）", "",
        "静态扫描在 frozen_source/eval_run.py 第 204/207/285 行标记「路径穿越风险」"
        "（`--label` CLI 参数拼入 `os.path.join(RESULTS_DIR, ...)` 写路径）。"
        "经核验判定为**本包语境下的误报**，依据：①被标记代码位于 `run_model()`/"
        "`write_summary()`，属 CLI 专有路径——包内 `verify_package.py` 仅导入"
        "`judge_basic`/`judge_phase` 两个纯函数（无模型加载、无文件写入），被标记"
        "代码在包内不可达；②所谓穿越需操作者本人向自己运行的 CLI 传入恶意 "
        "`--label`，不存在攻击者可控的读取/外传面；③该文件为**冻结溯源副本**，"
        "与仓库 `evaluation/eval_run.py` 逐字节一致（SHA256 经本包 MANIFEST 与"
        "审查方 v2/v3 轮人工审计确认），修改副本将破坏已核验的溯源链。若未来对"
        "仓库主线 eval_run.py 做 CLI 加固（label 白名单/路径规范化），应另立版本"
        "并重新登记哈希，不在本冻结包内就地修改。", "",
        "响应 S4 统计与证据复核四项意见（S4-E21-01/02/03/04）与原始证据清单。",
        "全部统计由 `stats_e21.py` 从冻结产物单一来源重算；三项自检全绿：",
        "- V1 唯一性：540 行 (train_seed,id) 无重复、无缺失；",
        "- V2 重判一致性：540 条 raw 以冻结 judge 离线复算，与冻结 primary_ok 一致 540/540；",
        "- V3 对账：族级合计 123 = 三 seed Phase 合计 123。", "",
        "## S4 四项整改关闭方式", "",
        "- **S4-E21-01（族级分母）**：全表改按 18/族（6 案例/seed × 3 seed）、36/类别、"
        "180 总分母；族级数值与复核方给出表格逐格一致（F01 2/18 … F10 15/18，合计 123/180=68.3%）；",
        "- **S4-E21-02（配对方向）**：三 seed Δ(C−B′) 均为 +2.78pp 方向一致；不一致对仅"
        " 1/1/3 个，p=1.0×3，表述改为「受限探索性样本中未观察到相位标签优势，估计精度不足」；",
        "- **S4-E21-03（Basic 措辞）**：删除「exact-match 合同不可泛化」因果归因，改为联合 OOD"
        " 口径 + 字段级诊断（mode 失配 single-agent→swarm 47 例，集体名词表面特征；formation"
        " 输出 wedge/line 92 例而非契约 free；uav_ids 仅 1 例）；",
        "- **S4-E21-04（ASSEMBLE）**：先诊断后归因——36 例全分母联合表闭合（correct 3 + "
        "target 结构失配 5 + target-z 28，两处口径互斥穷尽，36=3+5+28）；target-z 中 23 例"
        " z=15.0（与 RECON 高度常量一致）。「RECON 高度泄漏」仅为机制假设，论文只报告"
        "系统性高度偏差，因果解释留待 Discussion。", "",
        "## 复审轮追加关闭（2026-11-21）", "",
        "- **联合分母闭合**：见 stats_e21_summary.md §6a 联合表；",
        "- **Basic 分母与重叠**：首错字段口径（mode→formation→uav_ids→target 判定顺序）"
        "互斥穷尽 143；mode 首错 50（single-agent→swarm 47 + 反向 3）中 33 例 formation "
        "亦失配；合并口径 125/143（87.4%）涉及 formation，92 为首错下界；",
        "- **敏感性措辞**：更名「预览案例排除敏感性分析」，68.333%→68.362%（+0.028pp），"
        "删除规则=剔除 F07-P01 在三 train_seed 下的 3 条记录；",
        "- **E21-DEV-01 双签时间线偏离**：文件审计确认 v1.2.1 审查表签注行为空白模板"
        "（无签名无日期、git 无历史），归档电子包无可核验双签证据；正式运行"
        "（2026-11-20）前门禁未关闭，登记为执行偏离（decisions.md，2026-11-21，"
        "不追溯）。作者其后补充陈述线下双签已完成、未电子化留存——本节早期版本的"
        "「双签从未发生」措辞已由 audit_e21_signoff_timeline_v2.md 正式取代"
        "（另见 readme_errata_dualsig_20261121.md）；申请事后有效性审查。", "",
        "## 附加核验", "",
        "- **判分确定性**：540 条 raw 以冻结 judge 离线复判，与冻结判分一致 540/540"
        "（运行中途曾以两种 gold 构造复判 basic 180 行亦逐条一致）；",
        "- **模型 SHA256**：见 run_config.json（三再生成 Q8_0，全 64 位哈希）。", "",
        "## 文件清单（SHA256 前 16 位）", "",
        "| 文件 | SHA256-16 | 字节 |", "|---|---|---|",
    ]
    for name, src in SRC.items():
        dst = PKG / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        lines.append("| %s | %s | %d |" % (
            name, sha256_of(dst)[:16], dst.stat().st_size))
    n_manifest = len(SRC) + 1  # + README（MANIFEST 不在自哈希清单中）
    lines += ["",
              "包内共 %d 个普通文件（上表 %d 项列于 MANIFEST.sha256，MANIFEST 自身"
              "不在自哈希清单中）+ 1 个目录项（frozen_source/）。"
              % (n_manifest + 1, n_manifest),
              "",
              "## S4 原件复核轮整改映射（2026-11-21，响应 S4-STAT-RECALC PASS 后的 HOLD 项）",
              "",
              "- **官方 judge 源码缺口**：frozen_source/ 内含 eval_run.py、gen_testset.py、"
              "check_e21_gold_contract.py 冻结副本（与本仓库对应文件逐字节一致，哈希见上表）；"
              "verify_package.py 仅依赖包内文件，在包目录执行 `python verify_package.py` "
              "即用官方 judge 复现 V1/V2/V3 与全部报告表格（本轮已在包内实跑通过）；",
              "- **68.300 文本错误**：根因是源码修复后未重生成 md 即打包——本包 "
              "stats_e21_summary.md 由冻结脚本原地重生成（§5 现为 68.333%），MANIFEST 同步；",
              "- **主判据标注**：§1 增判据标注 + §1b primary+subject 联合达标"
              "（42/42/19，合计 103/180；primary-only 7/7/6=20/180），声明不得称"
              "「完整命令 exact-match」、不与 in-domain primary 基线直接算 drop；",
              "- **合并口径限定**：§4 声明合并表仅描述性、Wilson CI 不作推断区间，"
              "补充逐 seed×族 36 对 C/B′ 成功明细（§3，与复核方独立重算逐格一致）；",
              "- **v1.2.1 人工复核资料**：e21_neardup_audit.md（30 组，签注行待两位真实"
              "审查人签署）+ e21_family_registry.json 随包提交；PD-04 正式独立裁决与 "
              "DEV-01 事后判定请求审查方签发（本方不代签、不追溯日期）。", "",
              "## v2 新增（DEV-02 勘误轮，2026-11-21）", "",
              "- **E21-DEV-02 登记**：RECONFIGURE 两组完全重复输入（F07-P01=P06、"
              "F08-P01=P06，B′ 同；basic 零重复；每 seed 唯一输入 58/60）——根因 "
              "formations_reconfigure line 回填重复；decisions.md 已登记（结果查看后"
              "披露、不追溯、保留原始 540 行）；",
              "- **去重敏感性**（stats §6c，事后描述性）：保首条 47/58、47/58、25/58，"
              "合并 119/174=68.39%，去重联合 99/174；组合稳健性：预览全排除"
              "（F07-P01+P06）119/174，再消除 F08 重复 117/171=68.42%——§5 的 "
              "F07-P01 删除规则不构成被预览输入内容完全排除，已加相互作用说明；",
              "- **Registry 勘误**：e21_family_registry_v1_1.json（diamond_ood_subset "
              "旧值作废、skeleton 80/53 并存已标注、formations line 重复如实登记）+ "
              "e21_registry_errata_dev02.md 独立补遗；原 registry 与 v1 哈希证据不动；",
              "- **cmd_subject 词义裁决请求**：Brigade/Fleet 不在 cmd_subject 集体前缀"
              "（All units/Everyone/Squad/Team）；RECONFIGURE gold [1,2,3,4] 依据冻结核约"
              "常量（PD-04 G-A）；词义合同可追溯性请求审查方语义裁决；",
              "- **源码链**：frozen_source/ 补 phase_rules.py（导入链完整）；"
              "check_e21_gold_contract.py 声明为仓库参考实现（路径仓库相对），"
              "ZIP 内可移植判分以 verify_package.py 为准（本包内实跑 VERIFY ALL PASS，"
              "含 DEV-02 全部新增检查）。", "",
              "## v3 新增（E5/E4/双签表述修订轮，2026-11-21）", "",
              "- **E5 案例独立性勘误**：registry v1.2（e21_family_registry_v1_2.json，"
              "supersedes v1.1）+ e21_registry_errata_e5_20261121.md——「120 个独立任务"
              "案例」改为「120 设计槽位；118 唯一任务（58 Phase + 60 Basic）；每 seed "
              "180 渲染行；三 seed 540 推理记录」；verify_package.py 增自动检查；",
              "- **双签时间线修订**：audit_e21_signoff_timeline_v2.md——撤回 v1「双签"
              "从未发生」表述，改为「截至归档电子包无可核验双签证据；据作者补充陈述，"
              "真人双签已在线下完成，实际时间与逐组记录待核验」；原文件与哈希保留；"
              "补证三路径（原件数字化 / retrospective attestation 以真实当前日期 / "
              "如实归档交独立裁定）已列明，待作者执行；DEV-01 偏离本身不变，不追认"
              "运行前签署；",
              "- **E4 合同注记**：e4_collective_vocabulary_contract_note.md——"
              "RECONFIGURE 集体词版本化合同来源（契约常量 PD-04 G-A + phase_200 "
              "集体约定先例 + cmd_subject 显式前缀清单逐条溯源）；解释范围约束立即生效；"
              "Brigade/Fleet 词汇层效力待审查方语义裁决；",
              "- **论文证据边界（审查方拟议口径，本方采纳为工作约束）**：Phase primary "
              "123/180（描述性，ASSEMBLE 3/36）；Basic 37/180；primary+subject 联合 "
              "103/180（不称完整命令 exact-match）；36 对配对仅受限探索性（C−B′ 均 "
              "+1/36，不证零效应/等效）；三 seed 不合并为独立自由度，合并率与 Wilson "
              "CI 仅描述；报告 F07-P01 预览、DEV-01/02、diamond 覆盖偏离与集体词合同"
              "不确定性；不宣称任务/飞行安全；正式程序性决议前不写入 AST §5.1 与 "
              "claim ledger。",
              "",
              "## v4 新增（v3 技术验收后的文字勘误轮，2026-11-21）", "",
              "- **README 勘误**：v3 README 第 23 行历史表述「双签从未发生」已由 "
              "audit_e21_signoff_timeline_v2.md 取代；独立短勘误 "
              "readme_errata_dualsig_20261121.md 归档；本 README 对应行改为中性表述；"
              "历史包与哈希不倒填；",
              "- **E4 稳健性子集**（审查方提供口径，stats §6c + verify 自动检查）："
              "剔除 F07/F08（Brigade/Fleet 词义合同未决族）后 C-style primary "
              "100/144 = 69.44%——事后子集，不替换 123/180 主结果；36 对配对全部在 "
              "F01–F06，完全不受 E4 影响；",
              "- **门禁状态确认**：S4-STAT-RECALC PASS、S4-E21-TECHNICAL-EVIDENCE "
              "PASS（含 E5，E4 按合同假设限定）；S4-E21-RESULT 维持 HOLD——待 E4 "
              "语义裁决、双签实证留存（原件影像或两份真实日期 retrospective "
              "attestation）、DEV-01 有权人员事后裁定、PD-04 有权批准文件；冻结 540 条"
              "不重跑、不替换；后续论文无论批准与否均须报告全部限定口径，Claim A 不升格，"
              "无飞行安全主张。",
              ""]
    lines += ["", "## 待审查方裁决", "",
              "1. v3 包核验（哈希链 v1→v2→v3 超集关系；verify_package.py 含 E5 检查）；",
              "2. E5 registry v1.2 勘误是否关闭该补遗项；",
              "3. E4 Brigade/Fleet 语义裁决（版本化扩展规则或独立裁定）；",
              "4. 双签补证材料（原件数字化或 retrospective attestation）的接收与 DEV-01 "
              "事后裁定；PD-04 正式有权签发文件；",
              "5. 关闭并签发 S4-E21-RESULT 后按计划：正式 540 结果在限定口径下写入 "
              "docs/01 §11 + ledger EV-A-08+ → S8 §5.1 按 boundary 口径改写"
              "（本执行方不自行改 claim/正文）。",
              ""]
    (PKG / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (PKG / "MANIFEST.sha256").open("w", encoding="utf-8", newline="\n") as f:
        for name in sorted(list(SRC.keys()) + ["README.md"]):
            f.write("%s  %s\n" % (sha256_of(PKG / name), name))
    print("PACKAGE ->", str(PKG))
    for p in sorted(PKG.iterdir()):
        print(" ", p.name)
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
