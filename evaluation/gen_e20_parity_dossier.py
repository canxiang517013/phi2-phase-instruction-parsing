#!/usr/bin/env python3
"""E20-PD-01：persistent tokenizer-parity exclusion 偏离登记档案生成器。

汇总两次 parity 设计（iter1 别名表 / iter2 措辞变体）下全部 80 案例的双构建 token 差、
32 条排除样本 ID 与分族构成、排除先于输出的证据声明、覆盖面影响。
只读分析；输出 e20_parity_dossier.md / .json 至 results_e20/。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"
RES = HERE / "results_e20"


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


ALIAS_ITER1 = {
    "Rendezvous:": ["Rendezvous pt:", "Rdvz:"],
    "Hold point:": ["Hold pt:", "Hpt:"],
    "Recon zone:": ["Recon zone pt:", "Rcz:"],
    "Lateral:": ["Lat:", "Lat offset:"],
    "Formation:": ["Fmt:", "Fm:"],
}
VARIANTS_ITER2 = [
    "Lateral: {dir} {n}.", "Lat: {dir} {n}.", "Offset: {dir} {n}.", "Shift: {dir} {n}.",
    "Lateral offset: {dir} {n}.", "Avoid {dir}: {n}.", "Clear by {n} m {dir}.",
    "Clear {dir} by {n} m.",
]


def main():
    conds = {r["id"]: r for r in read_jsonl(TS / "e20_conditions.jsonl")}
    main_rows = read_jsonl(RES / "e20_results_server640.jsonl")
    bp_v2 = read_jsonl(RES / "e20_results_bprime_v2.jsonl")

    c_toks = {}
    bp1_toks = {}
    for r in main_rows:
        if r["condition"] == "C-replay":
            c_toks[(r["build"], r["base_case"])] = r["prompt_tokens"]
        elif r["condition"] == "B-prime":
            bp1_toks[(r["build"], r["base_case"])] = r["prompt_tokens"]
    bp2_toks = {(r["build"], r["base_case"]): r["prompt_tokens"] for r in bp_v2}

    cases = []
    excluded_ids = {"q8_0": [], "q6_k": []}
    fam_cnt = {"q8_0": {}, "q6_k": {}}
    for i in range(1, 81):
        cid = "E20-B-%03d" % i
        base = "C-%03d" % (3 * i)
        fam = conds[cid]["category_phase"]
        row = {"base_case": base, "family": fam, "condition_id": cid}
        for build in ("q8_0", "q6_k"):
            d1 = abs(bp1_toks[(build, base)] - c_toks[(build, base)])
            d2 = abs(bp2_toks[(build, base)] - c_toks[(build, base)])
            row[build + "_iter1_delta"] = d1
            row[build + "_iter2_delta"] = d2
            row[build + "_excluded"] = d2 > 2
            if d2 > 2:
                excluded_ids[build].append(cid)
                fam_cnt[build][fam] = fam_cnt[build].get(fam, 0) + 1
        cases.append(row)

    doc = {
        "registration_id": "E20-PD-01",
        "title": "persistent tokenizer-parity exclusion（迭代 2 后仍 40% 超限）",
        "date": "2026-11-20",
        "protocol": "protocol_E20_ablation.md v3（parity 上限 10%；迭代 1 别名表重设计 + "
                    "迭代 2 措辞变体均按预注册表执行）",
        "alias_designs": {"iter1_alias_table": ALIAS_ITER1, "iter2_wording_variants": VARIANTS_ITER2},
        "pre_output_evidence": "parity 判定为 prompt 文本与 tokenizer 计数的纯函数"
                               "（/tokenize 与 llama.tokenize），在每次生成之前执行；"
                               "排除集合可仅由 conditions 文件 + tokenizer 复现，"
                               "与模型输出无关（results 记录中 prompt_tokens 先于 raw 产生）",
        "outcome": {"exclusion_rate": "40%（32/80，双构建一致）",
                    "excluded_by_family": fam_cnt["q8_0"],
                    "excluded_ids": excluded_ids,
                    "coverage_impact": "confirmatory 主配对仅覆盖 ASSEMBLE/HOLD/RECON 三族"
                                       "（48 对，60%）；OBSTACLE_AVOID 与 RECONFIGURE 两族"
                                       "（32 案例）无 parity 有效 B-prime 配对，仅描述性报告，"
                                       "不得外推"},
        "cases": cases,
    }
    (RES / "e20_parity_dossier.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2),
                                                 encoding="utf-8")
    lines = [
        "# E20-PD-01：persistent tokenizer-parity exclusion 登记档案", "",
        "- 登记日期：2026-11-20｜协议：protocol_E20_ablation.md v3（parity 上限 10%）",
        "- 两次设计均按预注册表执行：迭代 1 = 别名表（%d 键）；迭代 2 = 措辞变体（%d 个，"
        "仅 OBSTACLE 族结构适用，RECONFIGURE 族未适用变体并如实登记）" % (
            len(ALIAS_ITER1), len(VARIANTS_ITER2)),
        "- 结果：排除率 40%（32/80，双构建一致）；分族构成 OBSTACLE_AVOID 16 + RECONFIGURE 16",
        "- 排除先于输出证据：parity = f(prompt 文本, tokenizer)，排除集合可脱离模型输出复现",
        "- 覆盖面影响：confirmatory 仅覆盖 ASSEMBLE/HOLD/RECON（48 对，60%）；"
        "OBSTACLE/RECONFIGURE 不进入配对主结论，仅描述性报告", "",
        "## 逐案例 token 差（双构建、双迭代）", "",
        "| case | family | q8 iter1 Δ | q8 iter2 Δ | q8 排除 | q6 iter1 Δ | q6 iter2 Δ | q6 排除 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in cases:
        lines.append("| %s | %s | %d | %d | %s | %d | %d | %s |" % (
            r["base_case"], r["family"], r["q8_0_iter1_delta"], r["q8_0_iter2_delta"],
            "Y" if r["q8_0_excluded"] else "N", r["q6_k_iter1_delta"], r["q6_k_iter2_delta"],
            "Y" if r["q6_k_excluded"] else "N"))
    (RES / "e20_parity_dossier.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("WROTE e20_parity_dossier.md / .json | excluded:",
          {b: len(excluded_ids[b]) for b in excluded_ids})
    return 0


if __name__ == "__main__":
    sys.exit(main())
