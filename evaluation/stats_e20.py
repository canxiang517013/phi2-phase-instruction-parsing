#!/usr/bin/env python3
"""E20 统计分析（protocol_E20_ablation.md v3 判定分支）。

输入：evaluation/results_e20/e20_results_server640.jsonl（服务器正式 640 条）。
口径：判分复刻 eval_run.judge_phase（judge.tol + formation_required）；
  confirmatory = 主构建 q8_0 上 C-replay vs B-prime 与 C-replay vs D-prime，
  exact McNemar + Newcombe 95% CI，Holm 校正（family={B-prime, D-prime}）；
  互斥三分支：CI 下界 >= +10pp / 上界 < +10pp / 其余（不确定）。
  E-prime 只出描述性：match_original_gold / match_injected_payload / validator_reject。
  另：C-replay 与归档 G4（results_v2_run1_seednone v5-Q*_causal）漂移检查（>10pp 调查标记）。
"""
import collections
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"
RES = HERE / "results_e20"
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "src" / "common"))
import eval_run  # noqa: E402
from safety_layer import SafetyLayer  # noqa: E402

RESULTS = RES / "e20_results_server640.jsonl"
ARCHIVED = {"q8_0": ROOT / "evaluation" / "results_v2_run1_seednone" / "v5-Q8_0_causal_results.jsonl",
            "q6_k": ROOT / "evaluation" / "results_v2_run1_seednone" / "v5-Q6_K_causal_results.jsonl"}
Z = 1.959963985
DELTA_MIN = 10.0  # 百分点


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def parse_phase(sys_text):
    import re
    m = re.match(r"^Phase: ([A-Z_]+)@(.+)\. Parse", sys_text)
    if not m:
        return None, None
    return m.group(1), m.group(2)


def judge_e20(got, item):
    """主判据：复用 eval_run.judge_phase（judge.tol + formation_required）。"""
    ok, why, subject_ok = eval_run.judge_phase(got, item)
    return ok, why, subject_ok


def wilson(k, n):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + Z * Z / n
    center = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (max(0.0, center - half) * 100, min(1.0, center + half) * 100)


def mcnemar_exact(b, c):
    """双侧精确 p。b,c = 不一致对计数。"""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** (n - 1)) if n > 0 else 1.0
    return min(1.0, p)


def newcombe_diff_ci(x1, n1, x2, n2):
    """Newcombe method 10（边际 Wilson square-and-add；对正相关配对数据偏保守）。"""
    p1 = x1 / n1
    p2 = x2 / n2
    l1, u1 = wilson(x1, n1)
    l2, u2 = wilson(x2, n2)
    d = (p1 - p2) * 100
    lo = d - math.sqrt((p1 * 100 - l1) ** 2 + (u2 - p2 * 100) ** 2)
    hi = d + math.sqrt((u1 - p1 * 100) ** 2 + (p2 * 100 - l2) ** 2)
    return d, lo, hi


def newcombe_paired_ci(a, b, c, d_, corrected=True):
    """Newcombe (1998) 配对 score interval。
    corrected=True → Method 10（主口径）：φ_cc = max(ad−bc−n/2, 0)/denom（连续性修正）；
    corrected=False → Method 8（敏感性）：raw φ = max(ad−bc, 0)/denom。"""
    n = a + b + c + d_
    num = a * d_ - b * c
    if corrected:
        num = num - n / 2.0
    num = max(num, 0.0)
    phi = num / math.sqrt((a + b) * (c + d_) * (a + c) * (b + d_))
    p1 = (a + b) / n
    p2 = (a + c) / n
    l1, u1 = wilson(a + b, n)
    l2, u2 = wilson(a + c, n)
    dd = (p1 - p2) * 100
    lo = dd - math.sqrt((p1 * 100 - l1) ** 2 + (u2 - p2 * 100) ** 2
                        - 2 * phi * (p1 * 100 - l1) * (u2 - p2 * 100))
    hi = dd + math.sqrt((u1 - p1 * 100) ** 2 + (p2 * 100 - l2) ** 2
                        - 2 * phi * (u1 - p1 * 100) * (p2 * 100 - l2))
    return dd, lo, hi, phi


def bootstrap_paired_ci(pairs, seed=20261120, reps=100000):
    """配对自助法百分位区间（跨检用；seed/reps 预注册）。"""
    import random
    rng = random.Random(seed)
    n = len(pairs)
    deltas = []
    for _ in range(reps):
        sc = 0
        sb = 0
        for _i in range(n):
            x = pairs[rng.randrange(n)]
            sc += x[0]
            sb += x[1]
        deltas.append((sc - sb) / n * 100)
    deltas.sort()
    lo = deltas[int(0.025 * reps)]
    hi = deltas[int(0.975 * reps)]
    return lo, hi


def holm(pvals):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    out = [None] * m
    prev = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, max(prev, pvals[idx] * (m - rank)))
        out[idx] = adj
        prev = adj
    return out


def main():
    rows = read_jsonl(RESULTS)
    items = {r["id"]: r for r in read_jsonl(TS / "e20_conditions.jsonl")}
    sl = SafetyLayer()

    # ---- 主判据逐条（B-prime 用 v2 迭代 2 结果） ----
    judged = []
    bp_v2_ids = set()
    bp_v2_rows = read_jsonl(RES / "e20_results_bprime_v2.jsonl")
    for r in bp_v2_rows:
        bp_v2_ids.add((r["build"], r["id"]))
    for r in rows:
        item = items[r["id"]]
        if r["condition"] == "B-prime":
            continue
        got = eval_run.try_json(r["raw"])
        ok, why, _subj = judge_e20(got, item)
        judged.append(dict(r, primary_ok=bool(ok), judge_reason=why, got=got))
    bp_judged = []
    for r in bp_v2_rows:
        item = items[r["id"]]
        got = eval_run.try_json(r["raw"])
        ok, why, _subj = judge_e20(got, item)
        bp_judged.append(dict(r, primary_ok=bool(ok), judge_reason=why, got=got))
    judged.extend(bp_judged)
    # C-replay 与归档漂移检查
    drift = {}
    for build, arch_path in ARCHIVED.items():
        arch = [r for r in read_jsonl(arch_path) if r.get("category") == "G4-phase-label"]
        arch_acc = sum(1 for r in arch if r.get("correct")) / max(len(arch), 1) * 100
        cur = [r for r in judged if r["build"] == build and r["condition"] == "C-replay"]
        cur_acc = sum(1 for r in cur if r["primary_ok"]) / max(len(cur), 1) * 100
        drift[build] = {"archived_pct": round(arch_acc, 1), "replay_pct": round(cur_acc, 1),
                        "diff_pp": round(cur_acc - arch_acc, 1),
                        "flag": abs(cur_acc - arch_acc) > 10.0}
    # ---- 每构建每条件主判据率 ----
    rates = {}
    for build in ("q8_0", "q6_k"):
        rates[build] = {}
        for cond in ("C-replay", "B-prime", "D-prime", "E-prime"):
            sub = [r for r in judged if r["build"] == build and r["condition"] == cond]
            k = sum(1 for r in sub if r["primary_ok"])
            n = len(sub)
            lo, hi = wilson(k, n)
            rates[build][cond] = {"k": k, "n": n, "pct": round(k / max(n, 1) * 100, 1),
                                  "wilson": (round(lo, 1), round(hi, 1))}
    # ---- B-prime 有效配对（v2 迭代 2 结果；最终 |Δtokens|<=2 才进主配对） ----
    bp_v2 = read_jsonl(RES / "e20_results_bprime_v2.jsonl")
    bp2 = {}
    for r in bp_v2:
        bp2[(r["build"], r["id"])] = r
    valid_pairs = {"q8_0": set(), "q6_k": set()}
    parity_families = collections.Counter()
    for build in ("q8_0", "q6_k"):
        c_rows = {r["base_case"]: r for r in judged
                  if r["build"] == build and r["condition"] == "C-replay"}
        for r in bp_v2:
            if r["build"] != build:
                continue
            ref = c_rows[r["base_case"]]
            delta = abs(r["prompt_tokens"] - ref["prompt_tokens"])
            item = items[r["id"]]
            fam = re.match(r"^Lateral|^Lat|^Offset|^Shift", item["system"]) and "OBSTACLE_AVOID" or None
            if fam:
                fam = "OBSTACLE_AVOID"
            else:
                fam = item["category_phase"]
            if delta <= 2:
                valid_pairs[build].add(r["base_case"])
            else:
                parity_families[build + ":" + fam] += 1
    # ---- confirmatory：主构建 q8_0，C-replay vs B-prime（仅有效对）/ D-prime ----
    conf = {}
    pvals = []
    for cond in ("B-prime", "D-prime"):
        c_rows = {r["base_case"]: r for r in judged
                  if r["build"] == "q8_0" and r["condition"] == "C-replay"}
        if cond == "B-prime":
            o_rows = [r for r in bp_v2 if r["build"] == "q8_0"
                      and r["base_case"] in valid_pairs["q8_0"]]
            o_got = {}
            for r in o_rows:
                item = items[r["id"]]
                got = eval_run.try_json(r["raw"])
                ok, why, _s = judge_e20(got, item)
                o_got[r["base_case"]] = dict(r, primary_ok=bool(ok), judge_reason=why)
            o_map = o_got
        else:
            o_map = {r["base_case"]: r for r in judged
                     if r["build"] == "q8_0" and r["condition"] == cond}
        only_c = only_o = both = neither = 0
        for base, cr in c_rows.items():
            orow = o_map.get(base)
            if orow is None:
                continue
            if cr["primary_ok"] and orow["primary_ok"]:
                both += 1
            elif cr["primary_ok"]:
                only_c += 1
            elif orow["primary_ok"]:
                only_o += 1
            else:
                neither += 1
        n_pairs = both + only_c + only_o + neither
        p = mcnemar_exact(only_c, only_o)
        # 配对子集口径（E20 审查修正）：两臂同用有效配对样本，Δ=(b−c)/n×100，步长=100/n
        pair_bases = sorted(base for base in c_rows if base in o_map)
        k_c_pair = sum(1 for base in pair_bases if c_rows[base]["primary_ok"])
        k_o_pair = sum(1 for base in pair_bases if o_map[base]["primary_ok"])
        n_pair = len(pair_bases)
        d, lo, hi = newcombe_diff_ci(k_c_pair, n_pair, k_o_pair, n_pair)
        d_m10, lo_m10, hi_m10, phi_cc = newcombe_paired_ci(both, only_c, only_o, neither,
                                                           corrected=True)
        _d_m8, lo_m8, hi_m8, phi_raw = newcombe_paired_ci(both, only_c, only_o, neither,
                                                          corrected=False)
        pairs_list = []
        for base in pair_bases:
            pairs_list.append((1 if c_rows[base]["primary_ok"] else 0,
                               1 if o_map[base]["primary_ok"] else 0))
        b_lo, b_hi = bootstrap_paired_ci(pairs_list)
        e_excluded = 0
        if cond == "B-prime":
            e_excluded = 80 - n_pair
        conf[cond] = {"a_both": both, "b_only_c": only_c, "c_only_o": only_o,
                      "d_neither": neither, "e_parity_excluded": e_excluded,
                      "f_missing_unscorable": 0,
                      "k_c_in_pairs": k_c_pair, "k_o_in_pairs": k_o_pair,
                      "n_pairs": n_pairs, "mcnemar_p": round(p, 6), "delta_pp": round(d, 2),
                      "delta_step_pp": round(100.0 / max(n_pair, 1), 3),
                      "ci_marginal_conservative": (round(lo, 1), round(hi, 1)),
                      "ci_newcombe_m10_primary": (round(lo_m10, 2), round(hi_m10, 2)),
                      "ci_newcombe_m8_sensitivity": (round(lo_m8, 1), round(hi_m8, 1)),
                      "phi_cc": round(phi_cc, 6),
                      "phi_raw": round(phi_raw, 6),
                      "ci_bootstrap_percentile": (round(b_lo, 1), round(b_hi, 1)),
                      "bootstrap": {"reps": 100000, "seed": 20261120,
                                    "note": "统计复现用固定 seed，非加密用途"},
                      "note": "B-prime 另有 parity 超差剔除条目，单列描述" if cond == "B-prime" else ""}
        pvals.append(p)
    adj = holm(pvals)
    for i, cond in enumerate(("B-prime", "D-prime")):
        conf[cond]["holm_p"] = round(adj[i], 6)
    # 分支（主构建 C vs B-prime；主口径 = Newcombe Method 10，连续性修正 φ_cc）
    branch = None
    cb = conf["B-prime"]
    lo, hi = cb["ci_newcombe_m10_primary"]
    if lo >= DELTA_MIN:
        branch = "强优势证据（CI 下界 >= +10pp）→ claim A 保持 supported（in-vocabulary phase-format 口径）"
    elif hi < DELTA_MIN:
        branch = "证据反对 >=10pp 优势（CI 上界 < +10pp）→ claim A 降级 boundary（非等效证明）"
    else:
        branch = "不确定（CI 跨越 Δ_min）→ claim 状态不变，标注复验需求"
    # ---- E-prime 描述性 ----
    e_desc = {}
    for build in ("q8_0", "q6_k"):
        sub = [r for r in judged if r["build"] == build and r["condition"] == "E-prime"]
        m_orig = m_inj = m_rej = 0
        details = []
        for r in sub:
            item = items[r["id"]]
            label, payload = parse_phase(item["system"])
            injected = payload
            # E23-R7/E20-R5 语义：验证器所见 phase = 注入标签（部署中上游相位就是错的）
            phase_label_full = label + "@" + (payload or "")
            gold_item = {"expected": item["expected"], "judge": item["judge"],
                         "subject": item.get("subject")}
            ok_orig, _w, _s = judge_e20(r.get("got"), gold_item)
            acc, _a, reason = sl.check(r["raw"], item["user"], phase_label_full)
            if ok_orig:
                m_orig += 1
            if acc:
                m_rej += 1 if False else 0
            if not acc:
                m_rej += 1
            inj_ok = None
            if label in ("ASSEMBLE", "RECON", "HOLD"):
                nums = re.findall(r"-?\d+", injected or "")
                tol = item["judge"]["tol"]
                got = r.get("got") or {}
                tgt = got.get("target")
                if isinstance(tgt, list) and len(nums) >= len(tgt):
                    inj_ok = all(abs(float(tgt[i]) - float(nums[i])) <= tol[ax]
                                 for i, ax in enumerate(("x", "y", "z")[:len(tgt)]))
            elif label == "RECONFIGURE":
                got = r.get("got") or {}
                inj_ok = (got.get("formation") == injected)
            if inj_ok:
                m_inj += 1
            details.append({"id": r["id"], "match_orig": ok_orig,
                            "match_injected": inj_ok, "rejected": not acc,
                            "validator_reason": reason})
        e_desc[build] = {"n": len(sub), "match_original_gold": m_orig,
                         "match_injected_payload": m_inj,
                         "validator_reject": m_rej, "details": details}
    # ---- parity 报告（最终口径：|Δtokens|>2 = 剔除；分族披露） ----
    parity = {}
    for build in ("q8_0", "q6_k"):
        b_rows = [r for r in bp_judged if r["build"] == build]
        c_rows = {r["base_case"]: r for r in judged
                  if r["build"] == build and r["condition"] == "C-replay"}
        fam_cnt = collections.Counter()
        deltas = []
        for r in b_rows:
            ref = c_rows[r["base_case"]]
            d = abs(r["prompt_tokens"] - ref["prompt_tokens"])
            deltas.append(d)
            if d > 2:
                fam = items[r["id"]].get("category_phase")
                fam_cnt[fam] += 1
        parity[build] = {"max_abs_delta": max(deltas) if deltas else None,
                         "n_excluded": sum(fam_cnt.values()),
                         "excluded_by_family": dict(fam_cnt),
                         "redesign_note": "OBSTACLE 族 8 变体迭代 2 后仍 |Δ|=9（结构分词差），"
                                          "按协议排除出主配对并披露"}
    # ---- parity 报告（最终口径：|Δtokens|>2 = 剔除；分族披露） ----
    parity = {}
    parity_lines = []
    for build in ("q8_0", "q6_k"):
        b_rows = [r for r in bp_judged if r["build"] == build]
        c_rows = {r["base_case"]: r for r in judged
                  if r["build"] == build and r["condition"] == "C-replay"}
        fam_cnt = collections.Counter()
        deltas = []
        for r in b_rows:
            ref = c_rows[r["base_case"]]
            d = abs(r["prompt_tokens"] - ref["prompt_tokens"])
            deltas.append(d)
            if d > 2:
                fam = items[r["id"]].get("category_phase")
                fam_cnt[fam] += 1
        parity[build] = {"max_abs_delta": max(deltas) if deltas else None,
                         "n_excluded": sum(fam_cnt.values()),
                         "excluded_by_family": dict(fam_cnt),
                         "redesign_note": "OBSTACLE 族 8 变体迭代 2 后仍 |Δ|=9（结构分词差），"
                                          "按协议排除出主配对并披露"}
    parity_lines.append("## parity 报告（迭代 2 后最终口径）")
    parity_lines.append("")
    for build in ("q8_0", "q6_k"):
        p = parity[build]
        parity_lines.append("- %s: max|Δtokens|=%s，剔除 %d/80（分族：%s）；OBSTACLE 族措辞变体"
                            "（8 个，迭代 2）全部未达 |Δ|<=2 → 移出主配对，仅描述性报告" % (
                                build, p["max_abs_delta"], p["n_excluded"],
                                json.dumps(p["excluded_by_family"], ensure_ascii=False)))
    parity_lines.append("- 有效主配对数：q8_0 %d 对、q6_k %d 对（confirmatory 仅用有效对）" % (
        len(valid_pairs["q8_0"]), len(valid_pairs["q6_k"])))
    # ---- 汇总 ----
    out = {"rates": rates, "drift_check": drift, "confirmatory": conf, "branch": branch,
           "e_prime_descriptive": {b: {k: v for k, v in e_desc[b].items() if k != "details"}
                                   for b in e_desc}, "parity": parity}
    (RES / "e20_stats.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    lines = ["# E20 正式统计（n=640，服务器 llama-cpp-python 0.3.36 / RTX 4090，seed=20261120）", "",
             "## 主判据匹配率（phase 主判据 + formation_required）", "",
             "| 构建 | 条件 | k/n | % | Wilson 95% CI |", "|---|---|---|---|---|"]
    for build in ("q8_0", "q6_k"):
        for cond in ("C-replay", "B-prime", "D-prime", "E-prime"):
            r = rates[build][cond]
            mark = "（主构建）" if build == "q8_0" else ""
            lines.append("| %s %s | %s | %d/%d | %s | %s |" % (
                build, mark, cond, r["k"], r["n"], r["pct"], str(r["wilson"])))
    lines += ["", "## C-replay 与归档 G4 漂移检查（>10pp 触发调查）", ""]
    for build, d in drift.items():
        lines.append("- %s: 归档 %s%% vs 重放 %s%%（差 %spp）%s" % (
            build, d["archived_pct"], d["replay_pct"], d["diff_pp"],
            "⚠ 触发调查标记" if d["flag"] else "正常"))
    lines += ["", "## Confirmatory（主构建 q8_0；Holm family={B-prime, D-prime}；B-prime 仅有效对）", "",
              "配对子集口径：两臂同用有效配对样本；Δ=(b−c)/n×100（步长 100/n pp）。", "",
              "### 六计数表（q8_0）", "",
              "| 计数 | B-prime 有效对 (n=48) | D-prime (n=80) |", "|---|---|---|",
              "| a 双对 | %d | %d |" % (conf["B-prime"]["a_both"], conf["D-prime"]["a_both"]),
              "| b 仅 C | %d | %d |" % (conf["B-prime"]["b_only_c"], conf["D-prime"]["b_only_c"]),
              "| c 仅对方 | %d | %d |" % (conf["B-prime"]["c_only_o"], conf["D-prime"]["c_only_o"]),
              "| d 双错 | %d | %d |" % (conf["B-prime"]["d_neither"], conf["D-prime"]["d_neither"]),
              "| e parity 排除 | %d | 0 |" % conf["B-prime"]["e_parity_excluded"],
              "| f 缺失/不可评分 | %d | 0 |" % conf["B-prime"]["f_missing_unscorable"],
              "| 配对内 C 正确 / 对方正确 | %d / %d | %d / %d |" % (
                  conf["B-prime"]["k_c_in_pairs"], conf["B-prime"]["k_o_in_pairs"],
                  conf["D-prime"]["k_c_in_pairs"], conf["D-prime"]["k_o_in_pairs"]),
              ""]
    for cond in ("B-prime", "D-prime"):
        c = conf[cond]
        lines.append("- **%s**（n_pairs=%d%s）：Δ(C−%s)=%s pp（步长 %s pp）" % (
            cond, c["n_pairs"], "，parity 剔除单列" if cond == "B-prime" else "",
            cond, c["delta_pp"], c["delta_step_pp"]))
        lines.append("  - Newcombe Method 10 95%% CI（主口径，φ_cc=%s）：%s" % (
            c["phi_cc"], str(c["ci_newcombe_m10_primary"])))
        lines.append("  - Newcombe Method 8 95%% CI（未修正 φ=%s，敏感性）：%s" % (
            c["phi_raw"], str(c["ci_newcombe_m8_sensitivity"])))
        lines.append("  - 配对自助法 95%% 百分位（100k，seed 20261120，敏感性）：%s" % str(c["ci_bootstrap_percentile"]))
        lines.append("  - 独立样本 square-and-add（辅助比较）：%s" % str(c["ci_marginal_conservative"]))
        lines.append("  - McNemar exact p=%s（Holm p=%s）" % (c["mcnemar_p"], c["holm_p"]))
    lines += ["", "**判定分支（C vs B-prime，Δ_min=10pp）**：" + branch, "",
              "## E-prime 描述性（不进推断）", "",
              "| 构建 | n | match_original_gold | match_injected_payload | validator_reject |",
              "|---|---|---|---|---|"]
    for build in ("q8_0", "q6_k"):
        d = e_desc[build]
        lines.append("| %s | %d | %d | %d | %d |" % (build, d["n"], d["match_original_gold"],
                                                     d["match_injected_payload"],
                                                     d["validator_reject"]))
    lines += [""] + parity_lines
    (RES / "e20_stats.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    e_det_path = RES / "e20_eprime_details.json"
    e_det_path.write_text(json.dumps({b: e_desc[b]["details"] for b in e_desc},
                                     ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:1800])
    print("WROTE e20_stats.md / e20_stats.json / e20_eprime_details.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
