#!/usr/bin/env python3
"""E21 回件包独立复算脚本（S4 原件复核轮要求）。

在本包目录内执行：python verify_package.py
依赖：仅标准库 + frozen_source/（官方 judge 冻结副本：eval_run.py、gen_testset.py）。
不联网、不读取包外任何文件、不加载模型——仅用冻结 judge 对冻结结果离线重判并复算
全部报告表格。任何一项不一致即以非零码退出。
"""
import collections
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "frozen_source"))
from eval_run import judge_basic, judge_phase  # noqa: E402  官方 judge 冻结副本

RESULTS = HERE / "e21_results_540.jsonl"
CONDS = HERE / "e21_conditions_v2_1.jsonl"
PARITY = HERE / "pd01_parity_table_v2_1_final.csv"
SEEDS = [20261027, 20261028, 20261029]
FAMS = ["F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F09", "F10"]
CAT = {"F01": "ASSEMBLE", "F02": "ASSEMBLE", "F03": "HOLD", "F04": "HOLD",
       "F05": "RECON", "F06": "RECON", "F07": "RECONFIGURE",
       "F08": "RECONFIGURE", "F09": "OBSTACLE_AVOID", "F10": "OBSTACLE_AVOID"}
EXPECT = {"abs": {"20261027|phase": 49, "20261027|basic": 8,
                  "20261028|phase": 49, "20261028|basic": 6,
                  "20261029|phase": 25, "20261029|basic": 23},
          "fam": {"F01": 2, "F02": 1, "F03": 18, "F04": 18, "F05": 14,
                  "F06": 17, "F07": 11, "F08": 12, "F09": 15, "F10": 15},
          "cat": {"ASSEMBLE": 3, "HOLD": 36, "RECON": 31, "RECONFIGURE": 23,
                  "OBSTACLE_AVOID": 30},
          "pair": {20261027: (24, 1, 0, 11), 20261028: (25, 1, 0, 10),
                   20261029: (17, 2, 1, 16)},
          "joint": {20261027: 42, 20261028: 42, 20261029: 19},
          "pfam": {20261027: ["1/1", "0/0", "6/6", "6/6", "6/6", "6/5"],
                   20261028: ["1/1", "1/0", "6/6", "6/6", "6/6", "6/6"],
                   20261029: ["0/0", "0/0", "6/6", "6/6", "2/2", "5/4"]}}

fails = []


def check(name, ok, detail=""):
    print("  [%s] %s%s" % ("PASS" if ok else "FAIL", name,
                           (" | " + detail) if detail else ""))
    if not ok:
        fails.append(name)


def read_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    rows = read_jsonl(RESULTS)
    conds = read_jsonl(CONDS)
    cond = {r["id"]: r for r in conds}
    fam_of = {r["id"]: r["family"][:3] for r in conds}

    print("== V1 唯一性 ==")
    keys = [(r["train_seed"], r["id"]) for r in rows]
    dupes = len(keys) - len(set(keys))
    missing = len({(s, c["id"]) for s in SEEDS for c in conds} - set(keys))
    check("540 行 / 无重复 / 无缺失",
          len(rows) == 540 and dupes == 0 and missing == 0,
          "rows=%d dupes=%d missing=%d" % (len(rows), dupes, missing))

    print("== V2 官方 judge 离线重判 ==")
    mm = []
    for r in rows:
        c = cond[r["id"]]
        try:
            got = json.loads(r["raw"])
        except Exception:
            got = None
        if r["stratum"] == "basic":
            ok, _ = judge_basic(got, c["expected"])
        else:
            ok, _, _ = judge_phase(got, c)
        if bool(ok) != bool(r["primary_ok"]):
            mm.append(r["id"])
    check("540/540 与冻结 primary_ok 一致", len(mm) == 0, "mismatch=%d" % len(mm))

    print("== 绝对泛化 ==")
    for seed in SEEDS:
        for render, strat, name in (("C-style", None, "phase"),
                                    (None, "basic", "basic")):
            grp = [r for r in rows if r["train_seed"] == seed
                   and (r["render"] == render if render else
                        r["stratum"] == strat)]
            check("seed %d %s" % (seed, name),
                  sum(1 for r in grp if r["primary_ok"])
                  == EXPECT["abs"]["%d|%s" % (seed, name)],
                  "%d/%d" % (sum(1 for r in grp if r["primary_ok"]), len(grp)))

    print("== 族级 / 类别级 ==")
    fam_k = {f: sum(1 for r in rows if r["render"] == "C-style"
                    and fam_of[r["id"]] == f and r["primary_ok"]) for f in FAMS}
    for f in FAMS:
        check("族 %s" % f, fam_k[f] == EXPECT["fam"][f], "%d/18" % fam_k[f])
    cat_k = collections.Counter()
    for f, k in fam_k.items():
        cat_k[CAT[f]] += k
    for c_, n in EXPECT["cat"].items():
        check("类别 %s" % c_, cat_k[c_] == n, "%d/36" % cat_k[c_])
    tot = sum(fam_k.values())
    check("合计 123/180", tot == 123, "%d/180 = %.3f%%" % (tot, tot / 180 * 100))

    print("== 受限配对（36 对/seed）与族级明细 ==")
    excluded = set()
    for t in csv.DictReader(open(PARITY, encoding="utf-8")):
        if t["excluded"].strip().lower() in ("true", "y", "yes", "1"):
            excluded.add(t["id"].replace("-BP", ""))
    by = {(r["train_seed"], r["id"]): r for r in rows}
    for seed in SEEDS:
        four = [0, 0, 0, 0]
        for cid in sorted(cond):
            if cond[cid]["render"] != "C-style" or cid in excluded:
                continue
            co = bool(by[(seed, cid)]["primary_ok"])
            bo = bool(by[(seed, cid + "-BP")]["primary_ok"])
            four[0 if co and bo else 1 if co else 2 if bo else 3] += 1
        check("seed %d 四格" % seed, tuple(four) == EXPECT["pair"][seed],
              "both/C-only/B-only/neither=%s" % (tuple(four),))
        cells = []
        for f in FAMS[:6]:
            c = sum(1 for r in rows if r["train_seed"] == seed
                    and r["render"] == "C-style" and fam_of[r["id"]] == f
                    and r["primary_ok"])
            b = sum(1 for r in rows if r["train_seed"] == seed
                    and r["render"] == "B-prime" and fam_of[r["id"]] == f
                    and r["primary_ok"])
            cells.append("%d/%d" % (c, b))
        check("seed %d 族明细" % seed, cells == EXPECT["pfam"][seed],
              " ".join(cells))

    print("== primary+subject 联合 ==")
    for seed in SEEDS:
        grp = [r for r in rows if r["train_seed"] == seed
               and r["render"] == "C-style"]
        j = sum(1 for r in grp if r["primary_ok"] and r["subject_ok"])
        check("seed %d 联合" % seed, j == EXPECT["joint"][seed], "%d/60" % j)

    print("== 失效诊断 ==")
    joint = collections.Counter()
    for r in rows:
        if r["render"] != "C-style" or not r["phase"].startswith("ASSEMBLE"):
            continue
        try:
            t = json.loads(r["raw"]).get("target")
            z = round(float(t[2]), 1) if isinstance(t, list) and len(t) > 2 \
                else "malformed"
        except Exception:
            z = "malformed"
        joint[(r["judge_reason"] or "correct", str(z))] += 1
    check("ASSEMBLE 联合表闭合 36=3+5+28",
          sum(joint.values()) == 36
          and joint[("correct", "5.0")] == 3
          and joint[("target", "malformed")] == 5
          and sum(v for k, v in joint.items() if k[0] == "target-z") == 28,
          str(dict(joint)))
    br = collections.Counter()
    overlap = 0
    nfail = 0
    for r in rows:
        if r["stratum"] != "basic" or r["primary_ok"]:
            continue
        nfail += 1
        br[r["judge_reason"]] += 1
        try:
            got = json.loads(r["raw"])
        except Exception:
            got = {}
        if r["judge_reason"] == "mode" and isinstance(got, dict) \
                and got.get("formation") != cond[r["id"]]["expected"]["formation"]:
            overlap += 1
    check("Basic 首错 92/50/1 = 143",
          dict(br) == {"formation": 92, "mode": 50, "uav_ids": 1}
          and nfail == 143 and overlap == 33,
          "%s overlap=%d" % (dict(br), overlap))

    print("== 敏感性（F07-P01）==")
    sens = [bool(by[(s, "E21-F07-P01")]["primary_ok"]) for s in SEEDS]
    k_excl = tot - sum(sens)
    check("排除后 121/177", k_excl == 121 and len(sens) == 3,
          "%d/177 = %.3f%%" % (k_excl, k_excl / 177 * 100))

    print("== E21-DEV-02 重复输入 ==")
    dmap = collections.defaultdict(list)
    for c in conds:
        k = (c["render"], c["system"], c["user"],
             json.dumps(c["expected"], sort_keys=True))
        dmap[k].append(c["id"])
    dc = sorted(v for k, v in dmap.items() if len(v) > 1 and k[0] == "C-style")
    dbp = sorted(v for k, v in dmap.items() if len(v) > 1 and k[0] == "B-prime")
    dbs = sorted(v for k, v in dmap.items() if len(v) > 1 and k[0] == "basic")
    check("C-style 重复组 = F07/F08 各一组",
          dc == [["E21-F07-P01", "E21-F07-P06"],
                 ["E21-F08-P01", "E21-F08-P06"]], str(dc))
    check("B′ 对应两组、basic 零重复",
          len(dbp) == 2 and len(dbs) == 0, str(dbp))
    drop = set()
    for g in dc:
        drop.update(g[1:])
    dk = dj = dn = 0
    for seed in SEEDS:
        grp = [r for r in rows if r["train_seed"] == seed
               and r["render"] == "C-style"]
        kept = [r for r in grp if r["id"] not in drop]
        dn += len(kept)
        dk += sum(1 for r in kept if r["primary_ok"])
        dj += sum(1 for r in kept if r["primary_ok"] and r["subject_ok"])
        uniq = len({(cond[r["id"]]["system"], cond[r["id"]]["user"])
                    for r in grp})
        check("seed %d 唯一输入 58" % seed, uniq == 58, "%d/60" % uniq)
    check("去重合并 119/174（联合 99/174）",
          (dk, dn, dj) == (119, 174, 99),
          "%d/%d joint %d" % (dk, dn, dj))
    ids_a = {(s, "E21-F07-P01") for s in SEEDS} | \
            {(s, "E21-F07-P06") for s in SEEDS}
    ids_b = ids_a | {(s, "E21-F08-P06") for s in SEEDS}
    cs = [r for r in rows if r["render"] == "C-style"]
    ka = sum(1 for r in cs if (r["train_seed"], r["id"]) not in ids_a
             and r["primary_ok"])
    kb = sum(1 for r in cs if (r["train_seed"], r["id"]) not in ids_b
             and r["primary_ok"])
    check("组合 A 预览全排除 119/174；B 全消除 117/171",
          (ka, len(cs) - 6, kb, len(cs) - 9) == (119, 174, 117, 171),
          "A %d/%d B %d/%d" % (ka, len(cs) - 6, kb, len(cs) - 9))
    eq = all(by[(s, g[0])]["raw"] == by[(s, g[1])]["raw"]
             for s in SEEDS for g in dc)
    check("同 seed 重复对输出逐字节一致", eq)

    print("== E5 案例独立性（registry v1.2 口径）==")
    ph = [c for c in conds if c["stratum"] == "phase"
          and c["render"] == "C-style"]
    bsc = [c for c in conds if c["stratum"] == "basic"]
    uph = len({(c["system"], c["user"],
                json.dumps(c["expected"], sort_keys=True)) for c in ph})
    ubs = len({(c["system"], c["user"],
                json.dumps(c["expected"], sort_keys=True)) for c in bsc})
    check("120 设计槽位 / 118 唯一任务（58 Phase + 60 Basic）",
          (len(ph), len(bsc), uph, ubs) == (60, 60, 58, 60),
          "Phase %d→%d, Basic %d→%d" % (len(ph), uph, len(bsc), ubs))
    k_e4 = tot - fam_k["F07"] - fam_k["F08"]
    check("E4 稳健性子集（剔 F07/F08）100/144",
          (k_e4, 144) == (100, 144), "%d/144 = %.2f%%" % (k_e4, k_e4 / 144 * 100))

    print()
    if fails:
        print("VERIFY FAIL:", fails)
        return 1
    print("VERIFY ALL PASS — 包内冻结 judge 复现全部报告数字")
    return 0


if __name__ == "__main__":
    sys.exit(main())
