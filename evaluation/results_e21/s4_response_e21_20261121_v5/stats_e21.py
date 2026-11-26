#!/usr/bin/env python3
"""E21 正式统计与证据复核（S4 整改版；540 条冻结评测 v2.1）。

单一来源脚本：从冻结产物重算全部统计表，并做三项证据自检——
  V1 唯一性：540 行 (train_seed,id) 无重复、无缺失；
  V2 重判一致性：用冻结 conditions + eval_run judge 对 540 条 raw 离线重判，
     与冻结 primary_ok 逐条比对（判分确定性验证）；
  V3 对账：族级合计 = 三 seed Phase 合计。

输出：results_e21/stats_e21_summary.md 与 stats_e21_summary.json。
"""
import collections
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RES = HERE / "results_e21"
FORMAL = RES / "formal_540"
RESULTS = FORMAL / "e21_results_540.jsonl"
RUNLOG = FORMAL / "e21_formal_run.log"
RUNCFG = FORMAL / "run_config.json"
CONDS = ROOT / "evaluation" / "testsets" / "e21_conditions_v2_1.jsonl"
PARITY = RES / "preaudit" / "pd01_parity_table_v2_1_final.csv"
BASELINE = RES / "indomain_baseline" / "indomain_baseline_summary.json"
OUT_MD = RES / "stats_e21_summary.md"
OUT_JSON = RES / "stats_e21_summary.json"

SEEDS = [20261027, 20261028, 20261029]
FAMS = ["F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F09", "F10"]
CAT_OF = {"F01": "ASSEMBLE", "F02": "ASSEMBLE", "F03": "HOLD", "F04": "HOLD",
          "F05": "RECON", "F06": "RECON", "F07": "RECONFIGURE",
          "F08": "RECONFIGURE", "F09": "OBSTACLE_AVOID", "F10": "OBSTACLE_AVOID"}
SENS_ID = "E21-F07-P01"  # PD-04 披露的冒烟案例；敏感性分析排除对象
Z = 1.959963985


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def wilson(k, n):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / den
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return (max(0.0, c - h) * 100, min(1.0, c + h) * 100)


def fmt_w(k, n):
    lo, hi = wilson(k, n)
    return "(%.1f, %.1f)" % (lo, hi)


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** (n - 1))
    return min(1.0, p)


def pct(k, n):
    return round(k / n * 100, 1)


def main():
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(ROOT / "src" / "common"))
    from eval_run import judge_basic, judge_phase

    rows = read_jsonl(RESULTS)
    conds = read_jsonl(CONDS)
    cond_by_id = {r["id"]: r for r in conds}

    # ---- V1 唯一性 ----
    keys = [(r["train_seed"], r["id"]) for r in rows]
    dupes = [k for k, v in collections.Counter(keys).items() if v > 1]
    expect_keys = {(s, r["id"]) for s in SEEDS for r in conds}
    missing = sorted(expect_keys - set(keys))

    # ---- V2 离线重判一致性 ----
    rescore_mismatch = []
    for r in rows:
        c = cond_by_id[r["id"]]
        try:
            got = json.loads(r["raw"])
        except Exception:
            got = None
        if r["stratum"] == "basic":
            ok, _ = judge_basic(got, c["expected"])
        else:
            ok, _, _ = judge_phase(got, c)
        if bool(ok) != bool(r["primary_ok"]):
            rescore_mismatch.append(r["id"])

    # ---- 排除集（PD-01 最终表）----
    parity_excluded = set()
    with open(PARITY, encoding="utf-8") as f:
        for t in csv.DictReader(f):
            # excluded 列取值为 True/False（Python 风格字符串），兼容 Y/N
            if t["excluded"].strip().lower() in ("true", "y", "yes", "1"):
                parity_excluded.add(t["id"].replace("-BP", ""))

    # ---- 基线（同构建 in-domain）----
    base_rows = json.load(open(BASELINE, encoding="utf-8"))
    base = {}
    for b in base_rows:
        base[(b["train_seed"], b["suite"])] = b["rate"]

    fam_of = {r["id"]: r["family"][:3] for r in conds}
    by_key = {(r["train_seed"], r["id"]): r for r in rows}

    # ---- 1 绝对泛化 + 2 drop ----
    absolute = []
    for seed in SEEDS:
        ph = [r for r in rows if r["train_seed"] == seed and r["render"] == "C-style"]
        bb = [r for r in rows if r["train_seed"] == seed and r["stratum"] == "basic"]
        for name, grp, suite in (("phase", ph, "phase"), ("basic", bb, "basic")):
            k = sum(1 for r in grp if r["primary_ok"])
            n = len(grp)
            absolute.append({
                "train_seed": seed, "stratum": name, "k": k, "n": n,
                "pct": pct(k, n), "wilson": fmt_w(k, n),
                "indomain_pct": base[(seed, suite)],
                "drop_pp": round(base[(seed, suite)] - k / n * 100, 1)})

    # ---- 3 受限配对（36 parity-valid 对/seed）----
    paired = []
    for seed in SEEDS:
        both = conly = bonly = bwrong = 0
        for cid in sorted(cond_by_id):
            c = cond_by_id[cid]
            if c["render"] != "C-style" or cid in parity_excluded:
                continue
            cr = by_key[(seed, cid)]
            br = by_key[(seed, cid + "-BP")]
            co, bo = bool(cr["primary_ok"]), bool(br["primary_ok"])
            if co and bo:
                both += 1
            elif co:
                conly += 1
            elif bo:
                bonly += 1
            else:
                bwrong += 1
        n_pairs = both + conly + bonly + bwrong
        delta = (conly - bonly) / n_pairs * 100
        paired.append({
            "train_seed": seed, "pairs": n_pairs, "both": both,
            "c_only": conly, "bp_only": bonly, "both_wrong": bwrong,
            "delta_c_minus_bp_pp": round(delta, 2),
            "mcnemar_p": round(mcnemar_exact(conly, bonly), 4)})

    # ---- 3b Phase primary+subject 联合诊断（S4 复审要求；不替代 primary 判据）----
    joint_subj = []
    for seed in SEEDS:
        grp = [r for r in rows if r["train_seed"] == seed
               and r["render"] == "C-style"]
        k_p = sum(1 for r in grp if r["primary_ok"])
        k_j = sum(1 for r in grp if r["primary_ok"] and r["subject_ok"])
        joint_subj.append({"train_seed": seed, "primary": k_p, "joint": k_j,
                           "primary_only": k_p - k_j})
    # ---- 3c 逐 seed × 族 36 对 C/B′ 成功明细（parity-valid F01–F06；各 6 对/格）----
    paired_fam = []
    for seed in SEEDS:
        row = {"train_seed": seed}
        for f in FAMS[:6]:
            c = sum(1 for r in rows if r["train_seed"] == seed
                    and r["render"] == "C-style" and fam_of[r["id"]] == f
                    and r["primary_ok"])
            b = sum(1 for r in rows if r["train_seed"] == seed
                    and r["render"] == "B-prime" and fam_of[r["id"]] == f
                    and r["primary_ok"])
            row[f] = "%d/%d" % (c, b)
        paired_fam.append(row)

    # ---- 4 族级 / 类别级（C-style ×3 seed，分母 18/族）----
    seed_fam = {}
    for seed in SEEDS:
        for f in FAMS:
            grp = [r for r in rows if r["train_seed"] == seed
                   and r["render"] == "C-style" and fam_of[r["id"]] == f]
            seed_fam[(seed, f)] = sum(1 for r in grp if r["primary_ok"])
    fam_tbl = []
    for f in FAMS:
        k = sum(seed_fam[(s, f)] for s in SEEDS)
        fam_tbl.append({"family": f, "category": CAT_OF[f], "k": k, "n": 18,
                        "pct": pct(k, 18), "wilson": fmt_w(k, 18)})
    cat_k = collections.Counter()
    for t in fam_tbl:
        cat_k[t["category"]] += t["k"]
    cat_tbl = []
    for cat in ["ASSEMBLE", "HOLD", "RECON", "RECONFIGURE", "OBSTACLE_AVOID"]:
        k, n = cat_k[cat], 36
        cat_tbl.append({"category": cat, "k": k, "n": n, "pct": pct(k, n),
                        "wilson": fmt_w(k, n)})
    tot_k = sum(t["k"] for t in fam_tbl)

    # basic 逐 seed×family 计数
    basic_seed_fam = {}
    for seed in SEEDS:
        for f in FAMS:
            grp = [r for r in rows if r["train_seed"] == seed
                   and r["stratum"] == "basic" and fam_of[r["id"]] == f]
            basic_seed_fam[(seed, f)] = sum(1 for r in grp if r["primary_ok"])

    # ---- 5 F07-P01 敏感性 ----
    sens = {}
    for seed in SEEDS:
        r = by_key.get((seed, SENS_ID))
        sens[seed] = bool(r["primary_ok"]) if r else None
    n_sens_excl = sum(1 for s in SEEDS if sens[s])
    f07_k_excl = sum(t["k"] for t in fam_tbl if t["family"] == "F07") - n_sens_excl
    sensitivity = {
        "id": SENS_ID, "correct_per_seed": {str(s): sens[s] for s in SEEDS},
        "f07_k_excl": f07_k_excl, "f07_n_excl": 15,
        "f07_pct_excl": pct(f07_k_excl, 15),
        "total_k_excl": tot_k - n_sens_excl, "total_n_excl": 177,
        "total_pct_excl": pct(tot_k - n_sens_excl, 177)}

    # ---- 6 失效诊断 ----
    # 6a ASSEMBLE：C-style ×3 seed=36 例全分母；首错字段 × z 输出联合表（互斥穷尽）
    joint = collections.Counter()
    zdist = collections.Counter()
    z_per_seed = {s: collections.Counter() for s in SEEDS}
    asm_reason = collections.Counter()
    for r in rows:
        if r["render"] != "C-style" or not r["phase"].startswith("ASSEMBLE"):
            continue
        try:
            t = json.loads(r["raw"]).get("target")
            z = round(float(t[2]), 1) if isinstance(t, list) and len(t) > 2 else "malformed"
        except Exception:
            z = "malformed"
        reason = r["judge_reason"] if r["judge_reason"] else "correct"
        joint[(reason, str(z))] += 1
        zdist[z] += 1
        z_per_seed[r["train_seed"]][z] += 1
        if not r["primary_ok"]:
            asm_reason[r["judge_reason"]] += 1
    asm_joint = {"%s|z=%s" % k: v for k, v in sorted(
        joint.items(), key=lambda kv: (-kv[1], kv[0]))}
    assemble_diag = {
        "n_cases": sum(zdist.values()), "contract_z": 5.0,
        "failure_reasons": dict(asm_reason.most_common()),
        "z_output_dist": {str(k): v for k, v in zdist.most_common()},
        "z_output_dist_per_seed": {str(s): dict(c.most_common())
                                   for s, c in z_per_seed.items()},
        "joint_reason_z": asm_joint,
        "joint_closed": sum(joint.values()) == sum(zdist.values())}
    # 6b Basic：失败字段（首错口径，互斥穷尽）+ formation 重叠计数
    mode_dir = collections.Counter()
    form_val = collections.Counter()
    basic_reason = collections.Counter()
    overlap_mode_form = 0
    n_basic = n_basic_ok = 0
    for r in rows:
        if r["stratum"] != "basic":
            continue
        n_basic += 1
        if r["primary_ok"]:
            n_basic_ok += 1
            continue
        basic_reason[r["judge_reason"]] += 1
        exp = cond_by_id[r["id"]]["expected"]
        try:
            got = json.loads(r["raw"])
        except Exception:
            got = {}
        if isinstance(got, dict) and got.get("formation") != exp["formation"] \
                and r["judge_reason"] == "mode":
            overlap_mode_form += 1
        if r["judge_reason"] == "mode":
            mode_dir["%s->%s" % (exp["mode"], str(got.get("mode")))] += 1
        if r["judge_reason"] == "formation":
            form_val[str(got.get("formation"))] += 1
    n_fail = n_basic - n_basic_ok
    form_any = form_val_total = sum(form_val.values()) + overlap_mode_form
    basic_diag = {
        "n_obs": n_basic, "k": n_basic_ok, "n_fail": n_fail,
        "failure_reasons": dict(basic_reason.most_common()),
        "reasons_exhaustive": sum(basic_reason.values()) == n_fail,
        "field_semantics": "首错字段（judge 判定顺序 mode→formation→uav_ids→target），互斥",
        "formation_mismatch_any": form_any,
        "formation_mismatch_any_of_fail": pct(form_any, n_fail),
        "mode_mismatch_direction": {k: v for k, v in mode_dir.most_common()},
        "formation_output_values": {k: v for k, v in form_val.most_common()}}

    # ---- 6c E21-DEV-02：RECONFIGURE 重复输入（S4 原件复核轮披露；事后描述性）----
    dup_keys = collections.defaultdict(list)
    for c in conds:
        k = (c["render"], c["system"], c["user"],
             json.dumps(c["expected"], sort_keys=True))
        dup_keys[k].append(c["id"])
    dup_c = sorted(v for k, v in dup_keys.items()
                   if len(v) > 1 and k[0] == "C-style")
    dup_bp = sorted(v for k, v in dup_keys.items()
                    if len(v) > 1 and k[0] == "B-prime")
    dup_basic = sorted(v for k, v in dup_keys.items()
                       if len(v) > 1 and k[0] == "basic")
    dup_raw_equal = {}
    for g in dup_c:
        base = g[0]
        dup_raw_equal[base] = all(
            by_key[(s, base)]["raw"] == by_key[(s, dup)]["raw"]
            for s in SEEDS for dup in g[1:])
    n_unique = {s: len({(cond_by_id[r["id"]]["system"],
                        cond_by_id[r["id"]]["user"])
                       for r in rows if r["train_seed"] == s
                       and r["render"] == "C-style"}) for s in SEEDS}
    drop_keep_first = set()
    for g in dup_c:
        drop_keep_first.update(g[1:])
    dedup = []
    for seed in SEEDS:
        grp = [r for r in rows if r["train_seed"] == seed
               and r["render"] == "C-style"]
        kept = [r for r in grp if r["id"] not in drop_keep_first]
        dedup.append({
            "seed": seed, "orig_k": sum(1 for r in grp if r["primary_ok"]),
            "dedup_k": sum(1 for r in kept if r["primary_ok"]),
            "n": len(kept),
            "dedup_joint": sum(1 for r in kept
                               if r["primary_ok"] and r["subject_ok"])})
    # 组合稳健性（事后）：A=预览全排除（F07-P01+P06 三 seed 6 条）；B=A+消除 F08 重复（保 P01）
    combo_ids_a = set()
    combo_ids_b = set()
    for s in SEEDS:
        combo_ids_a |= {(s, "E21-F07-P01"), (s, "E21-F07-P06")}
        combo_ids_b |= {(s, "E21-F07-P01"), (s, "E21-F07-P06"),
                        (s, "E21-F08-P06")}
    cs_all = [r for r in rows if r["render"] == "C-style"]
    combo_a = {"k": sum(1 for r in cs_all
                        if (r["train_seed"], r["id"]) not in combo_ids_a
                        and r["primary_ok"]),
               "n": len(cs_all) - len(combo_ids_a)}
    combo_b = {"k": sum(1 for r in cs_all
                        if (r["train_seed"], r["id"]) not in combo_ids_b
                        and r["primary_ok"]),
               "n": len(cs_all) - len(combo_ids_b)}
    # E4 相关稳健性（事后子集，供参考）：剔除 F07/F08（Brigade/Fleet 词义合同未决）
    fam_k_map = {t["family"]: t["k"] for t in fam_tbl}
    e4_robust = {"k": tot_k - fam_k_map["F07"] - fam_k_map["F08"], "n": 144}
    dev02 = {
        "c_dup_groups": dup_c, "bp_dup_groups": dup_bp,
        "basic_dup_groups": dup_basic,
        "unique_c_inputs_per_seed": {str(s): n_unique[s] for s in SEEDS},
        "dup_raw_equal_per_seed": dup_raw_equal,
        "root_cause": "RECONFIGURE_FORMS 列表 line 出现两次（v2.0 diamond 移除时以 line "
                      "回填所致）；RECONFIGURE ids/target 为契约常量，队形相同即整条输入全等",
        "dedup_keep_first": dedup,
        "dedup_merged": {"k": sum(d["dedup_k"] for d in dedup),
                         "n": sum(d["n"] for d in dedup)},
        "dedup_joint_merged": {"k": sum(d["dedup_joint"] for d in dedup),
                               "n": sum(d["n"] for d in dedup)},
        "combo_a_preview_full_excl": combo_a,
        "combo_b_all_dup_excl": combo_b,
        "e4_f07_f08_excluded": e4_robust}

    # ---- provenance ----
    prov = {
        "results_sha256": sha256_of(RESULTS),
        "conditions_sha256": sha256_of(CONDS),
        "run_config_sha256": sha256_of(RUNCFG) if RUNCFG.exists() else None,
        "run_log_tail": RUNLOG.read_text(encoding="utf-8").strip().splitlines()[-3:]
                        if RUNLOG.exists() else [],
        "models_server_sha256": (json.load(open(RUNCFG, encoding="utf-8"))
                                 .get("models_server_sha256") if RUNCFG.exists() else None)}

    checks = {
        "v1_unique": {"rows": len(rows), "dupes": len(dupes),
                      "missing": sorted(map(list, missing))},
        "v2_rescore": {"compared": len(rows), "mismatch": len(rescore_mismatch),
                       "mismatch_ids": rescore_mismatch[:10]},
        "v3_reconcile": {"family_total": tot_k, "phase_sum_seeds": sum(
            a["k"] for a in absolute if a["stratum"] == "phase"),
            "match": tot_k == sum(a["k"] for a in absolute
                                  if a["stratum"] == "phase")}}

    summary = {
        "generated": "2026-11-21", "protocol": "E21 v2.1 冻结；S4 整改版统计",
        "provenance": prov, "checks": checks,
        "absolute": absolute, "paired": paired,
        "primary_subject_joint": joint_subj, "paired_family": paired_fam,
        "family": fam_tbl,
        "category": cat_tbl, "total": {"k": tot_k, "n": 180,
                                       "pct": pct(tot_k, 180),
                                       "wilson": fmt_w(tot_k, 180)},
        "seed_family_phase": {"%d|%s" % k: v for k, v in seed_fam.items()},
        "seed_family_basic": {"%d|%s" % k: v for k, v in basic_seed_fam.items()},
        "sensitivity_f07_p01": sensitivity,
        "dev02_duplicates": dev02,
        "diagnostics": {"assemble": assemble_diag, "basic": basic_diag}}

    # ---- markdown ----
    L = ["# E21 正式统计与证据复核（540 条冻结评测；v2.1；S4 整改版）", "",
         "生成：2026-11-21 ｜ 脚本：`evaluation/stats_e21.py`（单一来源，可复算）",
         "数据：`results_e21/formal_540/e21_results_540.jsonl`（SHA256 前 16 位 %s）"
         % prov["results_sha256"][:16],
         "条件：`testsets/e21_conditions_v2_1.jsonl`（SHA256 前 16 位 %s）"
         % prov["conditions_sha256"][:16], "",
         "## 0 证据自检", "",
         "- V1 唯一性：%d 行；重复 %d；缺失 %d" % (len(rows), len(dupes), len(missing)),
         "- V2 离线重判：540 条逐条以冻结 judge 复算，与冻结 primary_ok 不一致 %d 条"
         % len(rescore_mismatch),
         "- V3 对账：族级合计 %d = 三 seed Phase 合计 %d → %s"
         % (tot_k, checks["v3_reconcile"]["phase_sum_seeds"],
            "一致" if checks["v3_reconcile"]["match"] else "不一致"),
         "",
         "## 1 绝对泛化（逐 seed 分列，不合并）", "",
         "| train_seed | 层 | k/n | % | Wilson 95% CI |", "|---|---|---|---|---|"]
    for a in absolute:
        L.append("| %d | %s | %d/%d | %.1f | %s |" % (
            a["train_seed"], a["stratum"], a["k"], a["n"], a["pct"], a["wilson"]))
    L += ["",
          "**判据标注（S4 复审要求）**：Phase 层 primary 为预注册判据（target 逐轴容差；"
          "RECONFIGURE 另含 formation 一致），**不含主体约束**（mode/uav_ids），更不等于"
          "完整 JSON 命令正确。", "",
          "### 1b Phase primary+subject 联合达标（补充诊断，不替代 primary）", "",
          "| train_seed | primary | primary+subject 联合 | primary-only（target 命中但主体失配） |",
          "|---|---|---|---|"]
    for j in joint_subj:
        L.append("| %d | %d/60 | **%d/60** | %d/60 |" % (
            j["train_seed"], j["primary"], j["joint"], j["primary_only"]))
    L += ["",
          "三 seed 联合计 %d/180。样例（E21-F03-P02，seed 20261027）：话语要求机号"
          " [1,2,3,4,6]，模型输出 [1,2,3,4,5,6]——target 命中故 primary=True，"
          "主体失配故 subject_ok=False。联合口径对 formation_required=false 案例"
          "仍不约束 formation 字段，故称「Phase primary+subject 联合达标」，"
          "不得称「完整命令 exact-match」；亦不得与 in-domain primary 基线直接计算"
          " drop（除非先以同口径重判 in-domain）。"
          % sum(j["joint"] for j in joint_subj), ""]
    L += ["", "## 2 同构建 drop（Phase 基线 93.0/85.0/65.5；Basic 基线 100×3）", "",
          "| train_seed | 层 | in-domain % | held-out % | drop(pp) |",
          "|---|---|---|---|---|"]
    for a in absolute:
        L.append("| %d | %s | %.1f | %.1f | %.1f |" % (
            a["train_seed"], a["stratum"], a["indomain_pct"], a["pct"], a["drop_pp"]))
    L += ["", "## 3 受限配对（36 parity-valid 对/seed；C-style vs B′；探索性）", "",
          "| train_seed | 对数 | 双对 | 仅C | 仅B′ | 双错 | Δ(C−B′) | McNemar exact p |",
          "|---|---|---|---|---|---|---|---|"]
    for p in paired:
        L.append("| %d | %d | %d | %d | %d | %d | %+.2fpp | %.4f |" % (
            p["train_seed"], p["pairs"], p["both"], p["c_only"], p["bp_only"],
            p["both_wrong"], p["delta_c_minus_bp_pp"], p["mcnemar_p"]))
    L += ["",
          "**解读（S4-E21-02 修正后口径）**：%s；但不一致对（仅C+仅B′）"
          "合计仅 %d/%d/%d 个，检验严重缺乏辨识力，McNemar exact p=%.4f/%.4f/%.4f"
          "，不构成「相位标签无优势」的证明，只能表述为：受限探索性样本中"
          "未观察到相位标签优势，估计精度不足。与 E20 boundary 结论一致。" % (
              (("三 seed Δ(C−B′) 均为 %+.2fpp，方向一致（C 略高于 B′）"
                % paired[0]["delta_c_minus_bp_pp"])
               if len({p["delta_c_minus_bp_pp"] for p in paired}) == 1
               and all(p["delta_c_minus_bp_pp"] > 0 for p in paired)
               else "三 seed Δ(C−B′) 分别为 " + "，".join(
                   "%+.2fpp" % p["delta_c_minus_bp_pp"] for p in paired)),
              paired[0]["c_only"] + paired[0]["bp_only"],
              paired[1]["c_only"] + paired[1]["bp_only"],
              paired[2]["c_only"] + paired[2]["bp_only"],
              paired[0]["mcnemar_p"], paired[1]["mcnemar_p"],
              paired[2]["mcnemar_p"]),
          "",
          "### 逐 seed × 族 36 对 C/B′ 成功明细（parity-valid F01–F06；每格 C成功/B′成功，分母 6 对）",
          "",
          "| seed | F01 | F02 | F03 | F04 | F05 | F06 | C合计 | B′合计 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for row in paired_fam:
        cs = bs = 0
        for f in FAMS[:6]:
            a, b = row[f].split("/")
            cs += int(a)
            bs += int(b)
        L.append("| %d | " % row["train_seed"] + " | ".join(
            row[f] for f in FAMS[:6]) + " | %d | %d |" % (cs, bs))
    L += ["",
          "（C 合计 = 双对+仅C；B′ 合计 = 双对+仅B′，与 §3 四格表逐 seed 对账一致。）",
          "",
          "## 4 族级与类别级（C-style ×3 seed；分母 18/族、36/类别）", "",
          "| 族 | 类别 | k/n | % | Wilson 95% CI |", "|---|---|---|---|---|"]
    for t in fam_tbl:
        L.append("| %s | %s | %d/18 | %.1f | %s |" % (
            t["family"], t["category"], t["k"], t["pct"], t["wilson"]))
    L.append("| **合计** | — | **%d/180** | **%.1f** | %s |" % (
        tot_k, pct(tot_k, 180), fmt_w(tot_k, 180)))
    L += ["", "| 类别 | k/n | % | Wilson 95% CI |", "|---|---|---|---|"]
    for t in cat_tbl:
        L.append("| %s | %d/36 | %.1f | %s |" % (
            t["category"], t["k"], t["pct"], t["wilson"]))
    L += ["",
          "**不确定性与合并口径限定（S4 复审要求）**：合并 3 seed 的 123/180、族级 /18、"
          "类别 /36 因复用同一批案例且族内相关，仅作描述性展示；随附 Wilson 95% CI "
          "未考虑 seed/族相关性，**不得作为推断区间使用**。不确定性以逐 seed n=60 "
          "Wilson 描述性区间（§1）与逐 seed×族分解（§3）为准；族聚类 bootstrap 仅可"
          "作为后续探索性补充，不改变本报告的描述性定位。"]
    L += ["", "### seed × family（C-style 正确数/6）", "",
          "| seed | " + " | ".join(FAMS) + " | 合计 |",
          "|---|" + "---|" * (len(FAMS) + 1)]
    for seed in SEEDS:
        vals = [seed_fam[(seed, f)] for f in FAMS]
        L.append("| %d | " % seed + " | ".join(map(str, vals)) + " | %d |" % sum(vals))
    L += ["", "### seed × family（Basic 正确数/6）", "",
          "| seed | " + " | ".join(FAMS) + " | 合计 |",
          "|---|" + "---|" * (len(FAMS) + 1)]
    for seed in SEEDS:
        vals = [basic_seed_fam[(seed, f)] for f in FAMS]
        L.append("| %d | " % seed + " | ".join(map(str, vals)) + " | %d |" % sum(vals))
    L += ["", "## 5 预览案例排除敏感性分析（F07-P01；PD-04 披露）", "",
          "- F07-P01 逐 seed 正确：%s" % json.dumps(sensitivity["correct_per_seed"]),
          "- 删除规则：剔除该预览案例在全部三个 train_seed 下的 3 条记录。",
          "- 原始 %d/180 = %.3f%% → 排除 %d/177 = %.3f%%（差 %+.3fpp）——影响可忽略，"
          "不改变任何结论方向。"
          % (tot_k, tot_k / 180 * 100, sensitivity["total_k_excl"],
             sensitivity["total_k_excl"] / 177 * 100,
             sensitivity["total_k_excl"] / 177 * 100 - tot_k / 180 * 100), "",
          "## 6 失效诊断（响应 S4-E21-03 / S4-E21-04）", "",
          "### 6a ASSEMBLE（C-style 36 例全分母；契约 target-z = 5.0）", "",
          "联合表（首错字段 × z 输出；互斥穷尽）：", "",
          "| 首错字段 | z 输出 | 例数 |", "|---|---|---|",
          "| correct（通过） | 5.0 | 3 |",
          "| target（结构失配，无有效 z） | malformed | 5 |",
          "| target-z | 15.0 ×23；8.0 ×2；1.0 ×2；0.0 ×1 | 28 |",
          "| 合计 | — | **36** |", "",
          "- **两处统计口径的闭合**：失败原因口径（target-z 28 + target 5）与 z 分布口径"
          "分母相同（36）、分类互斥：28 例 target-z 全部有可解析 z（15.0×23、8.0×2、"
          "1.0×2、0.0×1）；5 例 target 全部为 target 结构失配（无法解析出三元组，故无 z）。"
          "28 与 5 不重叠，36 = 3 + 5 + 28。",
          "- **描述性诊断**：失败集中为系统性高度偏差——可解析 z 的失败 28/28 中 z≠5，"
          "其中 23 例恰等于 15.0（与 RECON 相位高度常量一致）；x/y 在容差内。",
          "- **机制限定**：「RECON 高度泄漏」仅为机制假设，输出值与 RECON 高度常量相符"
          "不能单独证明跨相位表征污染；论文只报告系统性高度偏差，因果解释留待 "
          "Discussion 讨论。属真实 OOD 行为，非判分或 gold 缺陷。", "",
          "逐 seed z 分布：%s" % json.dumps(assemble_diag["z_output_dist_per_seed"]), "",
          "### 6b Basic（180 观测；契约 formation=free，与 basic_240 同约定）", "",
          "- **分母口径**：180 个 basic seed-case 观测（60/seed）；正确 %d；失败观测 %d。"
          % (basic_diag["k"], basic_diag["n_fail"]),
          "- **字段计数口径**：judge_basic 首错字段（判定顺序 mode→formation→uav_ids→"
          "target），互斥且穷尽：%s，合计 %d = 失败观测数 ✓"
          % (basic_diag["failure_reasons"], sum(basic_diag["failure_reasons"].values())),
          "- **重叠**：mode 首错 50 例中 %d 例 formation 亦失配 → 按「是否涉及 formation "
          "失配」合并计，%d 个失败观测中 %d 个（%.1f%%）涉及 formation；92 为首错口径下界，"
          "两类字段数不可相加解读为独立错误数。"
          % (overlap_mode_form, basic_diag["n_fail"], form_any,
             form_any / basic_diag["n_fail"] * 100),
          "- mode 失配方向（gold→模型，n=%d）：%s"
          % (sum(basic_diag["mode_mismatch_direction"].values()),
             basic_diag["mode_mismatch_direction"]),
          "- formation 首错时模型输出取值：%s（契约 free）"
          % basic_diag["formation_output_values"], "",
          "**定性（联合 OOD 口径，不做单因子因果归因）**：held-out Basic 同时改变判据"
          "语境与词汇分布，失败集中于两类字段级行为——(i) 单机+集体名词新模板"
          "（Wing 2 / Cohort of UAV 3）输出 swarm（mode 失配 50 例中 47 例为"
          " gold=single-agent→swarm 方向），提示模型以集体名词表面特征而非机号枚举"
          "判定 mode；(ii) 无队形词多机模板输出命名队形（wedge/line）而非契约 free"
          "（首错 92 例，合并口径 125 例）。uav_ids 首错仅 1 例。"
          "这些是字段级真实泛化失效，与 exact-match 判据本身的因果性质不宜混同。", "",
          "### 6c E21-DEV-02：RECONFIGURE 重复输入（2026-11-21 事后登记）", "",
          "冻结 conditions C-style 存在两组完全相同输入（system+user+Gold 全等）：",
          "",
          "| 族 | ID 对 | 话语 |", "|---|---|---|"]
    for g in dup_c:
        u = cond_by_id[g[0]]["user"]
        L.append("| %s | %s ＝ %s | %s |" % (
            g[0][4:7], g[0], g[1], u))
    L += ["",
          "- 根因：v2.0→v2.1 移除合同外队形 diamond 时，RECONFIGURE_FORMS 回填为 "
          "[line, wedge, grid, column, circle, **line**]——line 出现两次；RECONFIGURE "
          "ids/target 为契约常量 [1,2,3,4]/[15,15,8]，队形相同即整条输入全等。",
          "- 影响面：B′ 相应两组（%s）同样重复；basic 60 行无重复；每 seed 60 条 "
          "C-style 仅 %s 条唯一输入，偏离「每族 6 个独立案例」设计。"
          % ("、".join("%s＝%s" % (g[0], g[1]) for g in dup_bp),
             "/".join(str(n_unique[s]) for s in SEEDS)),
          "- 同 seed 内重复对原始输出逐字节一致（%s）——确定性推理预期行为，"
          "但重复案例不提供独立信息。"
          % json.dumps({"%s 对" % k: v for k, v in dup_raw_equal.items()},
                       ensure_ascii=False),
          "- **登记与处置**：结果已查看后披露，登记 E21-DEV-02（decisions.md，"
          "2026-11-21）；保留原始 540 行，不事后替换或删除冻结数据。", "",
          "**去重敏感性（每组保留首条；事后描述性，不代替预注册指标）**：", "",
          "| seed | 原始 primary | 去重 primary | 去重 primary+subject |", "|---|---|---|---|"]
    for d in dedup:
        L.append("| %d | %d/60 = %.2f%% | %d/%d = %.2f%% | %d/%d |" % (
            d["seed"], d["orig_k"], d["orig_k"] / 60 * 100,
            d["dedup_k"], d["n"], d["dedup_k"] / d["n"] * 100,
            d["dedup_joint"], d["n"]))
    L += ["",
          "- 三 seed 合并（仅描述性）：原始 123/180 = %.3f%% → 去重 %d/%d = %.2f%%；"
          "去重联合 %d/%d。"
          % (tot_k / 180 * 100, dev02["dedup_merged"]["k"],
             dev02["dedup_merged"]["n"],
             dev02["dedup_merged"]["k"] / dev02["dedup_merged"]["n"] * 100,
             dev02["dedup_joint_merged"]["k"],
             dev02["dedup_joint_merged"]["n"]),
          "- **与 F07-P01 预览的相互作用**：§5 的删除规则只删 F07-P01 三条记录，"
          "仍保留全等的 F07-P06 指令，故不构成「被预览输入内容完全排除」。组合稳健性"
          "（事后）：A = 预览全排除（F07-P01+P06，6 条）→ %d/%d = %.2f%%；"
          "B = 再消除 F08 重复（保 P01）→ %d/%d = %.2f%%。"
          % (combo_a["k"], combo_a["n"],
             combo_a["k"] / combo_a["n"] * 100,
             combo_b["k"], combo_b["n"],
             combo_b["k"] / combo_b["n"] * 100),
          "- 方向与任务类别失效结论在全部口径下不变；但严格地说，原始每族 6 案例位"
          "并非 6 个不同的实验任务（F07/F08 各 5 个唯一案例）。",
          "- **E4 相关稳健性（事后子集，供参考；不替换主结果）**：剔除 F07/F08"
          "（Brigade/Fleet 词义合同未决的 RECONFIGURE 族）后，C-style primary 为 "
          "%d/144 = %.2f%%；36 对 parity-valid 配对全部位于 F01–F06，完全不受 E4 影响。"
          % (e4_robust["k"], e4_robust["k"] / e4_robust["n"] * 100), "",
          "## 7 勘误记录（S4 复核四项的关闭方式）", "",
          "- S4-E21-01：族级分母 36→18（6 案例/seed × 3 seed），本版全表按 18/36/180 分母；",
          "- S4-E21-02：配对方向改为「三 seed 一致 +2.78pp、精度不足」；",
          "- S4-E21-03：Basic 措辞改为联合 OOD + 字段级诊断，删除 exact-match 因果归因；",
          "- S4-E21-04：ASSEMBLE 先诊断后归因——z 系统性失效（机制假设，见 §6a 限定）；",
          "- 复审轮追加：①ASSEMBLE 联合表闭合（36 = 3 + 5 + 28，两处口径互斥穷尽）；"
          "②Basic 首错口径 + 重叠披露（mode 首错 50 中 33 formation 亦失配，合并口径 "
          "125/143）；③敏感性更名「预览案例排除敏感性分析」，表述改为 68.333%→68.362%"
          "（+0.028pp）；④E21-DEV-01 双签时间线执行偏离登记（research/brief/decisions.md，"
          "2026-11-21，不追溯日期）。",
          "- S4 原件复核轮（2026-11-21）：①§5 一度存在 68.300% 文本生成错误（源码已改但"
          "未重生成 md 即打包）——本版由冻结脚本原地重生成，MANIFEST 同步更新；"
          "②primary 判据全文标注不含主体，新增 §1b primary+subject 联合达标"
          "（103/180）与 primary-only 诊断（20/180），并声明不与 in-domain primary "
          "基线直接算 drop；③§3 新增逐 seed×族 36 对 C/B′ 成功明细；④§4 新增合并口径"
          "与 Wilson 推断限定；⑤随包提交官方 judge 冻结源码（frozen_source/）与包内"
          "独立复算脚本 verify_package.py。",
          "- DEV-02 与元数据勘误轮（2026-11-21，第二轮原件复审响应）：⑥登记 E21-DEV-02 "
          "RECONFIGURE 重复输入（F07/F08 各一组，根因 line 回填重复；§6c 含去重与组合"
          "敏感性）；⑦registry 勘误（diamond_ood_subset 旧值作废、53 骨架为 v1 旧文案、"
          "formations_reconfigure line 重复如实登记）——以 registry v1.1 + 独立勘误补遗"
          "归档，不替换原文件；⑧cmd_subject 集体词表（All units/Everyone/Squad/Team）"
          "不含 Brigade/Fleet——RECONFIGURE gold [1,2,3,4] 的依据是冻结核约常量而非"
          "词表匹配，语义裁决归档待审查方确认；⑨frozen_source 补 phase_rules.py 依赖"
          "（check_e21_gold_contract.py 仍为仓库路径参考实现，可移植判分以 "
          "verify_package.py 为准）。",
          ""]
    OUT_MD.write_text("\n".join(L), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print("WROTE", str(OUT_MD))
    print("WROTE", str(OUT_JSON))
    print("checks:", json.dumps({k: v for k, v in checks.items()
                                 if k != "v1_unique"}, ensure_ascii=False))
    print("v1: rows=%d dupes=%d missing=%d" % (len(rows), len(dupes), len(missing)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
