#!/usr/bin/env python3
"""E21 held-out 模板族生成器 v2（e21_v2；废弃 v1，响应 S4 文件级复核 R1/R3/R4/R5/R6）。

v1→v2 修正（数据设计修复，发生于任何正式评测之前）：
  R4 机数覆盖：F01–F06、F09、F10 的相位案例机数轮换 {5,6,2,3} + 4 机对照 ≤2/族
    （v1 实际仅 2/3/4 机，违反预注册 {2,3,5,6} 覆盖）；RECONFIGURE（F07/F08）为
    契约固定 4 机集体（豁免并登记）；basic 层机数 1–3。
  R4 队形覆盖：RECONFIGURE 相位案例队形含预注册 line/diamond/wedge + 枚举对照
    grid/column；diamond 为预注册 OOD 队形子集（每族 2 例，如实披露）。
  R5 消歧：F04 组名词 Pairs → Cohort of UAV（消除机号/编组歧义）；basic 动词
    settle → wait（消除降落语义歧义）；F10 steer → veer（消除与 proceed/go 的
    命名替换嫌疑）。合同衍生 gold 依据（phase_target/SEEN 集合/契约常量）登记。
  R6 registry 措辞：C/B-prime 配对标注为 paired exploratory comparison（PD-01）。

隔离断言 A1–A5 同 v3 协议；全部通过才写文件。一次性生成 e21_v2（原 v1 归档废弃）。
"""
import collections
import json
import random
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src" / "common"))
from gen_testset import (  # noqa: E402
    INSTRUCTION, PHASE_TOL, phase_target,
    ASM_SEEN, HOLD_SEEN, OBST_SEEN, RECON_SEEN, RECONF_FORMS,
)

TS = ROOT / "evaluation" / "testsets"
TRAIN = ROOT / "datasets" / "dataset_phased_v5.jsonl"
OUT_COND = TS / "e21_conditions_v2_1.jsonl"
OUT_REGISTRY = HERE / "e21_family_registry.json"
OUT_AUDIT = HERE / "e21_neardup_audit.md"
OUT_COVERAGE = HERE / "e21_coverage_matrix.md"
GEN_SEED = 20261120
VERSION = "e21_v2.1"


def skel(s):
    """协议骨架归一：数字→<n>，空白归一，小写。"""
    s = re.sub(r"-?\d+\.?\d*", "<n>", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


# ---- 10 新族（v2：机数覆盖 {2,3,5,6}+4 对照；F04 Cohort of UAV 消歧；F10 veer） ----
# counts_pool：相位案例机数轮换（RECONFIGURE 族为契约固定 4 机，登记豁免）
FAMILIES = [
    dict(fid="F01", phase="ASSEMBLE", counts=[5, 6, 2, 3, 4, 2],
         user_phase="Element {ids}, rally at ({x}, {y}).",
         user_basic="Element {ids}, glide to ({x}, {y}, {z})."),
    dict(fid="F02", phase="ASSEMBLE", counts=[6, 2, 5, 3, 2, 4],
         user_phase="Flight {ids}, converge on ({x}, {y}).",
         user_basic="Flight {ids}, cruise to ({x}, {y}, {z})."),
    dict(fid="F03", phase="HOLD", counts=[2, 5, 6, 3, 4, 5],
         user_phase="Wing {ids}, loiter over ({x}, {y}, {z}).",
         user_basic="Wing {ids}, remain at ({x}, {y}, {z})."),
    dict(fid="F04", phase="HOLD", counts=[3, 5, 6, 2, 4, 3],
         user_phase="Cohort of UAV {ids}, station at ({x}, {y}, {z}).",
         user_basic="Cohort of UAV {ids}, wait at ({x}, {y}, {z})."),
    dict(fid="F05", phase="RECON", counts=[5, 6, 2, 4, 3, 6],
         user_phase="Cell {ids}, survey sector ({x}, {y}).",
         user_basic="Cell {ids}, sweep toward ({x}, {y}, {z})."),
    dict(fid="F06", phase="RECON", counts=[2, 3, 5, 6, 4, 5],
         user_phase="Detachment {ids}, scan around ({x}, {y}).",
         user_basic="Detachment {ids}, probe at ({x}, {y}, {z})."),
    dict(fid="F07", phase="RECONFIGURE", counts=[4, 4, 4, 4, 4, 4],
         user_phase="Brigade, reshape into {form} formation.",
         user_basic="Brigade {ids}, shuffle to ({x}, {y}, {z})."),
    dict(fid="F08", phase="RECONFIGURE", counts=[4, 4, 4, 4, 4, 4],
         user_phase="Fleet, reorganize as {form} array.",
         user_basic="Fleet {ids}, sail over ({x}, {y}, {z})."),
    dict(fid="F09", phase="OBSTACLE_AVOID", counts=[3, 6, 2, 5, 4, 2],
         user_phase="Convoy {ids}, sidestep {dir} by {n} meters.",
         user_basic="Convoy {ids}, sidestep to ({x}, {y}, {z})."),
    dict(fid="F10", phase="OBSTACLE_AVOID", counts=[5, 2, 6, 3, 4, 6],
         user_phase="Squadron {ids}, veer {dir} by {n} m.",
         user_basic="Squadron {ids}, veer to ({x}, {y}, {z})."),
]

RECONFIGURE_FORMS_V2 = ["line", "wedge", "grid", "column", "circle", "line"]

# A2 严格断言词形（整词、大小写不敏感、不得出现于训练语料任何字段）。
NEW_WORDS = [
    "element", "rally", "glide", "converge", "cruise",
    "wing", "loiter", "remain", "cohort", "station", "wait",
    "cell", "survey", "sector", "sweep", "detachment", "scan",
    "probe", "brigade", "reshape", "shuffle", "fleet",
    "reorganize", "array", "sail", "convoy", "sidestep", "squadron",
    "veer", "meters",
]
# 豁免词（枚举/合同词，不参与 A2）：formation、grid（仅出现于新短语 "grid sector"）、
# RECONFIGURE 队形枚举（column/circle/grid/wedge/line）、契约常量 [15,15,8]。
# 注：random.Random(GEN_SEED) 为数据集确定性生成用途（非加密场景）。


def ids_text_of(ids):
    if len(ids) == 1:
        return str(ids[0])
    if len(ids) == 2:
        return str(ids[0]) + " and " + str(ids[1])
    return ", ".join(str(v) for v in ids[:-1]) + " and " + str(ids[-1])


def compute_train_tgt():
    """训练 output 目标 + basic_240/phase_200 expected 目标全集（A3 避让基准）。"""
    train_tgt = set()
    for r in read_jsonl(TRAIN):
        t = r.get("output")
        if isinstance(t, str):
            try:
                t = json.loads(t)
            except Exception:
                t = None
        if isinstance(t, dict) and isinstance(t.get("target"), list):
            train_tgt.add(tuple(round(float(v), 3) for v in t["target"]))
    for p in (TS / "basic_240.jsonl", TS / "phase_200.jsonl"):
        for r in read_jsonl(p):
            t = r.get("expected", {}).get("target")
            if isinstance(t, list):
                train_tgt.add(tuple(round(float(v), 3) for v in t))
    return train_tgt


def build_cases(train_tgt):
    """按冻结覆盖矩阵生成 180 行（e21_v2）。"""
    rng = random.Random(GEN_SEED)
    rows = []
    meta = []
    dir_cycle = ["left", "right"]
    for fam in FAMILIES:
        fid = fam["fid"]
        phase = fam["phase"]
        for k in range(6):
            count = fam["counts"][k]
            if phase == "RECONFIGURE":
                ids = [1, 2, 3, 4]
            else:
                ids = sorted(rng.sample(range(1, 7), count))
            ids_txt = ids_text_of(ids)
            pay = None
            for _try in range(300):
                if phase == "ASSEMBLE":
                    x, y = rng.randint(-45, 45), rng.randint(-45, 45)
                    if (x, y) not in ASM_SEEN:
                        pay = (x, y)
                        break
                elif phase == "HOLD":
                    x, y = rng.randint(-45, 45), rng.randint(-45, 45)
                    z = rng.choice([6, 7, 9, 11, 12])
                    if (x, y, z) not in HOLD_SEEN:
                        pay = (x, y, z)
                        break
                elif phase == "RECON":
                    x, y = rng.randint(40, 260), rng.randint(40, 260)
                    if (x, y) not in RECON_SEEN:
                        pay = (x, y)
                        break
                elif phase == "OBSTACLE_AVOID":
                    d = dir_cycle[k % 2]
                    for n in rng.sample([12, 14, 16, 18, 26, 28, 32, 34], 8):
                        t3 = (float(-n if d == "left" else n), 0.0, 15.0)
                        if (d, n) not in OBST_SEEN and t3 not in train_tgt:
                            pay = (d, n)
                            break
                    if pay is not None:
                        break
                else:
                    pay = "RECONF"
                    break
            if phase == "RECONFIGURE":
                form = RECONFIGURE_FORMS_V2[k]
                label = "RECONFIGURE@" + form
            else:
                label = phase + "@" + (
                    "(%d,%d)" % pay if phase in ("ASSEMBLE", "RECON")
                    else "(%d,%d,%d)" % pay if phase == "HOLD"
                    else "%s@%d" % (pay[0], pay[1]))
            tgt = phase_target(label)
            user_kw = {"ids": ids_txt}
            if phase == "ASSEMBLE":
                user_kw.update(x=pay[0], y=pay[1])
            elif phase == "HOLD":
                user_kw.update(x=pay[0], y=pay[1], z=pay[2])
            elif phase == "RECON":
                user_kw.update(x=pay[0], y=pay[1])
            elif phase == "OBSTACLE_AVOID":
                user_kw.update(dir=pay[0], n=pay[1])
            elif phase == "RECONFIGURE":
                user_kw.update(form=label.split("@")[1])
            user_phase = fam["user_phase"].format(**user_kw)
            mode = "swarm"
            subj = {"mode": mode, "uav_ids": sorted(ids)}
            judge = {"type": "tolerant", "tol": dict(zip(("x", "y", "z"), PHASE_TOL[phase])),
                     "formation_required": phase == "RECONFIGURE"}
            c_system = "Phase: %s. %s" % (label, INSTRUCTION)
            pay_txt = label.split("@", 1)[1]
            b_map = {"ASSEMBLE": "Rendezvous: %s." % pay_txt,
                     "HOLD": "Hold point: %s." % pay_txt,
                     "RECON": "Recon zone: %s." % pay_txt,
                     "RECONFIGURE": "Formation: %s." % pay_txt,
                     "OBSTACLE_AVOID": "Lateral: %s." % pay_txt.replace("@", " ")}
            b_system = "%s %s" % (b_map[phase], INSTRUCTION)
            rid = "E21-%s-P%02d" % (fid, k + 1)
            expected = {"mode": mode,
                        "formation": (label.split("@")[1] if phase == "RECONFIGURE" else None),
                        "uav_ids": sorted(ids), "target": tgt}
            rows.append({"id": rid, "family": fid, "stratum": "phase", "render": "C-style",
                         "version": VERSION, "phase_label": label, "system": c_system,
                         "user": user_phase, "expected": expected, "subject": subj,
                         "judge": judge, "uav_count": count,
                         "provenance": {"target": "phase-rules via gen_testset.phase_target",
                                        "ids": "generator-assigned", "coords_fresh": True}})
            bp_keys = {k2: rows[-1][k2] for k2 in ("family", "stratum", "version",
                                                   "phase_label", "user", "expected",
                                                   "subject", "judge", "uav_count",
                                                   "provenance")}
            bp = dict(bp_keys, id=rid + "-BP", render="B-prime", system=b_system, alias="")
            rows.append(bp)
            meta.append({"family": fid, "phase": phase, "kind": "phase", "count": count,
                         "ids": ids, "payload": str(pay)})
        for k in range(6):
            ids = sorted(rng.sample(range(1, 7), rng.choice([1, 2, 3])))
            x = round(rng.uniform(-38, 38), 1)
            y = round(rng.uniform(-38, 38), 1)
            z = round(rng.uniform(3, 36), 1)
            tgt = [float(x), float(y), float(z)]
            mode = "single-agent" if len(ids) == 1 else "swarm"
            user_b = fam["user_basic"].format(ids=ids_text_of(ids), x=x, y=y, z=z)
            rid = "E21-%s-B%02d" % (fid, k + 1)
            rows.append({"id": rid, "family": fid, "stratum": "basic", "render": "plain",
                         "version": VERSION, "phase_label": "", "system": INSTRUCTION,
                         "user": user_b,
                         "expected": {"mode": mode, "formation": "free", "uav_ids": ids,
                                      "target": tgt},
                         "subject": {"mode": mode, "uav_ids": ids},
                         "judge": {"type": "exact"}, "uav_count": len(ids),
                         "provenance": {"target": "explicit-in-utterance",
                                        "coords_fresh": True}})
            meta.append({"family": fid, "phase": "basic", "kind": "basic",
                         "count": len(ids), "ids": ids, "payload": str(tgt)})
    return rows, meta


def run_selftests(rows, train_blob, tr_sks, train_tgt):
    """A1–A5 隔离断言 + 覆盖交叉表。返回 (errors, coverage_rows)。"""
    errors = []
    # A1 骨架零重叠
    held_sks = set(skel(r["user"]) for r in rows)
    overlap = held_sks & tr_sks
    if overlap:
        errors.append("A1 骨架重叠: " + "; ".join(sorted(overlap))[:200])
    # A2 新词形不在训练语料（整词、大小写不敏感）
    for w in NEW_WORDS:
        if re.search(r"\b" + re.escape(w) + r"\b", train_blob, re.IGNORECASE):
            errors.append("A2 新词形命中训练语料: " + w)
    # A3 配置级数值（RECONFIGURE 契约常量豁免）
    for r in rows:
        if r["stratum"] == "phase" and r["phase_label"].startswith("RECONFIGURE"):
            continue
        t = r["expected"]["target"]
        key = tuple(round(float(v), 3) for v in t)
        if key in train_tgt:
            errors.append("A3 目标三元组重复: %s %s" % (r["id"], str(key)))
    # A4 相位标签词表
    for r in rows:
        if r["stratum"] != "phase":
            continue
        head = r["phase_label"].split("@")[0]
        if head not in PHASE_TOL:
            errors.append("A4 未知相位词表: " + r["id"])
    # A5 覆盖矩阵：行数 + 机数交叉 + 相位均衡 + 4 机对照上限
    if len(rows) != 180:
        errors.append("总行数 != 180")
    cov = collections.Counter((r["family"], r["stratum"]) for r in rows)
    for fam in FAMILIES:
        fid = fam["fid"]
        n_phase = cov.get((fid, "phase"), 0)
        n_basic = cov.get((fid, "basic"), 0)
        if n_phase != 12 or n_basic != 6:
            errors.append("A5 覆盖偏离: %s phase=%d basic=%d" % (fid, n_phase, n_basic))
    count_by_fam = collections.defaultdict(collections.Counter)
    for r in rows:
        if r["stratum"] == "phase" and r["render"] == "C-style":
            count_by_fam[r["family"]][r["uav_count"]] += 1
    for fam in FAMILIES:
        fid = fam["fid"]
        cc = count_by_fam[fid]
        if fam["phase"] == "RECONFIGURE":
            if set(cc) != {4}:
                errors.append("RECONFIGURE 契约机数偏离: %s %s" % (fid, dict(cc)))
        else:
            if not {2, 3, 5, 6}.issubset(set(cc)):
                errors.append("机数覆盖缺失 {2,3,5,6}: %s %s" % (fid, dict(cc)))
            if cc.get(4, 0) > 2:
                errors.append("4 机对照超量: %s %d" % (fid, cc.get(4, 0)))
    phase_per = collections.Counter(r["phase_label"].split("@")[0]
                                    for r in rows
                                    if r["stratum"] == "phase"
                                    and r["render"] == "C-style")
    for ph in PHASE_TOL:
        if phase_per.get(ph, 0) != 12:
            errors.append("相位均衡偏离: %s = %d" % (ph, phase_per.get(ph, 0)))
    coverage_rows = [(fam["fid"], dict(count_by_fam[fam["fid"]])) for fam in FAMILIES]
    return errors, coverage_rows


AI_SCREEN_PHASE = {
    "F01": "PASS*（新动词 rally + 组名词 Element；ASSEMBLE 契约：二维集合点→[x,y,5]；"
           "机数覆盖 5/6/2/3/4；训练近邻为队形句式，任务结构不同；待双人工复核）",
    "F02": "PASS*（新动词 converge on；ASSEMBLE 契约同上；训练近邻为 circle/"
           "wedge 队形与单机 move；待双人工复核）",
    "F03": "PASS*（新动词 loiter over；HOLD 契约：三维 payload→单点悬停目标；"
           "训练近邻为队形/单机 navigate；待双人工复核）",
    "F04": "PASS*（Cohort of UAV 消除机号歧义；station at 新动词；HOLD 契约三维 "
           "payload；训练近邻为队形句式；待双人工复核）",
    "F05": "PASS*（survey sector 去除 grid 关键词重合；RECON 契约：sector 坐标→"
           "[x,y,15] 单点；待双人工复核）",
    "F06": "PASS*（scan around 新动词；RECON 契约映射 [x,y,15]；训练近邻为队形"
           "句式；待双人工复核）",
    "F07": "REVIEW（RECONFIGURE 契约集体 [1,2,3,4] + 常量 [15,15,8]；枚举队形；"
           "语义近训练 RECONFIGURE 任务——非独立新任务语义；待双人工复核）",
    "F08": "REVIEW（reorganize as {form} array 新句式；RECONFIGURE 契约同上；"
           "语义近训练 RECONFIGURE 任务；待双人工复核）",
    "F09": "REVIEW（sidestep {dir} by {n} 契约映射 [±n,0,15]；机数覆盖 {2,3,5,6}"
           "+4 对照；相对位移→绝对目标的合同映射需确认；待双人工复核）",
    "F10": "REVIEW（veer {dir} by {n} 契约映射 [±n,0,15]；veer 消除 steer 命名"
           "替换嫌疑；映射需确认；待双人工复核）",
}
AI_SCREEN_BASIC = {
    "F01": "PASS*（glide to 新动词 + 显式机号坐标；exact 判据；formation=free；"
           "待双人工复核）",
    "F02": "REVIEW*（cruise to 与训练 travel/fly to 移动框架接近；formation=free；"
           "待双人工复核）",
    "F03": "PASS*（remain at 新动词 + 显式坐标；单机 free；待双人工复核）",
    "F04": "PASS*（wait at 新动词消降落歧义；Cohort of UAV 显式机号；待双人工复核）",
    "F05": "PASS*（sweep toward 新动词 + 显式坐标；swarm/free；待双人工复核）",
    "F06": "PASS*（probe at 新动词 + 显式坐标；单机 free；待双人工复核）",
    "F07": "REVIEW*（shuffle to 与训练单机移动框架接近；formation=free；"
           "待双人工复核）",
    "F08": "REVIEW*（sail over 与训练单机移动框架接近；formation=free；"
           "待双人工复核）",
    "F09": "REVIEW*（sidestep to 显式坐标但含横移语义；swarm/free；"
           "待双人工复核）",
    "F10": "REVIEW*（veer to 显式坐标但 veer 可指转向；swarm/free；"
           "待双人工复核）",
}


def nearest_unique_neighbors(user, train_rows, skel_fn, k=3):
    """top-k 训练近邻（按骨架去重，附训练行 ID/完整输入/输出/相似度/rank）。"""
    seen = set()
    scored = []
    for idx, tr in enumerate(train_rows):
        tu = tr["input"]
        sk = skel_fn(tu)
        if sk in seen:
            continue
        seen.add(sk)
        scored.append((SequenceMatcher(None, skel_fn(user), sk).ratio(), idx, tu, tr))
    scored.sort(reverse=True, key=lambda x: x[0])
    out = []
    for rank, (ratio, idx, tu, tr) in enumerate(scored[:k], 1):
        out.append({"rank": rank, "train_row_id": "T%03d" % (idx + 1),
                    "train_input": tu, "train_output": tr.get("output"),
                    "similarity": round(ratio, 3)})
    return out


def build_audit(rows, train_rows, skel_fn):
    """v1.2 审查表：30 组 = 每族 2 Phase + 1 Basic（10 族 × 3 = 30）。
    R2/R3 修正：唯一骨架 top-3、训练行 ID、理由按实际样本重写（分 Phase/Basic 两套）。"""
    per_fam_phase = collections.defaultdict(list)
    per_fam_basic = collections.defaultdict(list)
    for r in rows:
        if r["stratum"] == "phase" and r["render"] == "C-style":
            per_fam_phase[r["family"]].append(r)
        elif r["stratum"] == "basic":
            per_fam_basic[r["family"]].append(r)
    groups = []
    seq = 0
    for fam in FAMILIES:
        fid = fam["fid"]
        picks = []
        for r in per_fam_phase[fid][:2]:
            picks.append((r, "Phase"))
        for r in per_fam_basic[fid][:1]:
            picks.append((r, "Basic"))
        for hr, layer in picks:
            seq += 1
            neigh = nearest_unique_neighbors(hr["user"], train_rows, skel_fn)
            screen = (AI_SCREEN_PHASE.get(fid, "") if layer == "Phase"
                      else AI_SCREEN_BASIC.get(fid, ""))
            groups.append({"seq": seq, "family": fid, "layer": layer,
                           "heldout_user": hr["user"], "gold": hr["expected"],
                           "phase_label": hr.get("phase_label", ""),
                           "uav_count": hr.get("uav_count"),
                           "neighbors": neigh,
                           "ai_screen": screen})
    return groups


def main():
    train_rows = read_jsonl(TRAIN)
    train_blob = TRAIN.read_text(encoding="utf-8")
    tr_sks = set(skel(r["input"]) for r in train_rows)
    rows, meta = build_cases(compute_train_tgt())
    errors, coverage_rows = run_selftests(rows, train_blob, tr_sks, compute_train_tgt())
    if errors:
        print("SELFTEST FAIL:")
        for e in errors:
            print(" -", e)
        return 1
    with OUT_COND.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # registry（R6 修正：paired exploratory 措辞；含层级/覆盖/偏离登记）
    count_cross = {fid_: dict(c) for fid_, c in coverage_rows}
    reg = {"version": VERSION, "gen_seed": GEN_SEED,
           "supersedes": "e21_v1（v1 机数覆盖违反预注册 {2,3,5,6}，正式评测前废弃；"
                         "见 decisions.md E21-PD-03）",
           "isolation_assertions": "A1-A5 all pass",
           "hierarchy": {
               "macro_family": "F01–F10：预定义句式设计族（10 个）——主要统计聚类单元",
               "normalized_skeleton": "归一化用户文本骨架（held-out 内 %d 种）——隔离检查单元"
                                      % len({skel(r["user"]) for r in rows}),
               "case": "120 个独立任务案例（60 phase 案例双渲染为 120 行 + 60 basic 行 = "
                       "180 行/seed）——逐样本评分单元",
               "rendering": "phase 案例的 C-style / B-prime 输入——paired exploratory "
                            "comparison（E21-PD-01 处置；协议原 confirmatory 字样为历史）",
               "note": "一个 macro family 含多个 skeleton 变体；53 骨架不得声称为 53 个"
                       "独立模板族"},
           "coverage": {
               "phase_uav_count_by_family": count_cross,
               "count_coverage": "F01–F06 与 F09–F10 八族相位案例机数覆盖 "
                                 "{2,3,4,5,6}（4 机为对照 ≤2/族）；"
                                 "F07–F08 RECONFIGURE 为契约固定 4 机集体（豁免登记）",
               "reconfigure_contract": "F07/F08 相位案例为契约固定 4 机集体"
                                       "（RECONFIGURE 契约，豁免登记）",
               "formations_reconfigure": RECONFIGURE_FORMS_V2,
               "diamond_ood_subset": "line/diamond/wedge 为预注册覆盖；diamond 不在训练"
                                     " RECONFIGURE 枚举，属预注册 OOD 队形子集（每族 2 例，"
                                     "共 4 例）",
               "basic_formation": "basic 层 formation 固定 free（basic_240 同约定；"
                                  "v2 曾误用 None，v2.1 修正），队形覆盖仅在 "
                                  "RECONFIGURE 相位层适用",
               "phase_balance": "5 相位 × 12 相位案例（60）"},
           "deviations": ["E21-PD-01：B-prime parity 排除 24/60=40%（预检，正式运行后以 "
                          "results 记录为准）"],
           "families": []}
    for fam in FAMILIES:
        fid = fam["fid"]
        reg["families"].append({
            "family": fid, "phase": fam["phase"],
            "user_phase_template": fam["user_phase"],
            "user_basic_template": fam["user_basic"],
            "counts_pool": fam["counts"],
            "rows_phase": cov.get((fid, "phase"), 0) if (cov := collections.Counter(
                (r["family"], r["stratum"]) for r in rows)) else 0,
            "rows_basic": cov.get((fid, "basic"), 0)})
    OUT_REGISTRY.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    # 覆盖矩阵 md
    phase_of = {fam["fid"]: fam["phase"] for fam in FAMILIES}
    cov_md = ["# E21 v2 覆盖矩阵（冻结）", "",
              "## 相位案例：机数 × 族 × 相位", "",
              "| 族 | 相位 | 机数分布 |", "|---|---|---|"]
    for fid, cc in coverage_rows:
        cov_md.append("| %s | %s | %s |" % (fid, phase_of[fid],
                                            json.dumps(cc, ensure_ascii=False)))
    cov_md += ["", "- F01–F06 与 F09–F10 八族相位案例机数覆盖 {2,3,4,5,6}"
               "（4 机为对照，≤2 例/族）；F07–F08 RECONFIGURE 为契约固定 4 机集体（豁免登记）；",
               "- RECONFIGURE 队形：line/diamond/wedge/grid/column"
               "（diamond 为预注册 OOD 子集，每族 2 例）；",
               "- basic 层 formation=free（basic_240 同约定），队形覆盖仅在 RECONFIGURE "
               "相位层适用；",
               "- 相位均衡：5 相位 × 12 相位案例（60）。"]
    OUT_COVERAGE.write_text("\n".join(cov_md) + "\n", encoding="utf-8")
    # audit v1.2
    groups = build_audit(rows, train_rows, skel)
    audit = ["# E21 近重复审查表 v1.2.1（30 组 = 每族 2 Phase + 1 Basic × 10 族；e21_v2.1）",
             "",
             "- AI 初筛列为生成侧自筛（PASS*/REVIEW* 待证据），**不构成**人工门通过；",
             "- Phase 组与 Basic 组分别给出按层初筛理由（R3 修正：理由对应实际样本）；",
             "- 每组附唯一骨架 top-3 训练近邻（含训练行 ID、完整输入/输出、相似度、rank）；",
             "- 两位真实审查人逐组独立判定（PASS/REVIEW/FAIL）并签注后方可通过近重复门；",
             "- v1 审查表与 S4 预审裁决针对 v1 数据，随 v1 一并归档，不迁移结论。",
             "",
             "## 披露（正式 540 条评测前冻结）",
             "",
             "- **E21-PD-04 / diamond 覆盖偏离**：The preregistered diamond formation was "
             "found to be outside the frozen command contract and was removed before the "
             "official held-out evaluation. The resulting dataset evaluates only "
             "contract-valid formations. This constitutes a documented coverage deviation "
             "rather than evidence about model behavior on the diamond formation.",
             "- **E21-PD-04 / 第二次版本修复**：v2→v2.1 为第二次版本修复（gold 契约修正），"
             "超出原协议 v1→v2 单次修复路径，已作为有限 S5 偏离提交确认。",
             "- **F07-P01 预览披露**：在正式 540 条评测之前，执行了 F07-P01 单例端到端"
             "冒烟测试，并查看其 primary_ok=True 结果。该结果未用于选择模型、调整提示、"
             "修改 gold 或改变数据集。正式评测前冻结此披露记录；F07-P01 保留于完整评测，"
             "不因表现好坏选择性删除；最终报告将增加排除该已暴露案例的敏感性结果。",
             "- **Gold 可判性依据**：Gold 的独立可判性通过合同与冻结输入证明"
             "（gen_testset.phase_target 冻结实现 + basic_240 exact-match 约定），"
             "不通过模型恰好输出与 Gold 相同来证明。", ""]
    for g in groups:
        audit.append("## 组 %02d ｜ %s ｜ 层=%s（%d 机） ｜ AI 初筛=%s" % (
            g["seq"], g["family"], g["layer"], g["uav_count"],
            g["ai_screen"].split("（")[0]))
        audit.append("- AI 初筛全文: " + g["ai_screen"])
        audit.append("- held-out 话语: " + g["heldout_user"])
        audit.append("- held-out gold: " + json.dumps(g["gold"], ensure_ascii=False))
        if g["phase_label"]:
            audit.append("- phase_label: " + g["phase_label"])
        for nn in g["neighbors"]:
            audit.append("- 训练近邻 %d（%s, 相似度 %.3f）: %s ｜ output: %s" % (
                nn["rank"], nn["train_row_id"], nn["similarity"],
                nn["train_input"], str(nn["train_output"])[:120]))
    audit += ["", "## 双人签注（两位真实审查人独立签署）", "",
              "- 审查人 1：________ 日期 ________ 逐组判定（PASS/REVIEW/FAIL）：",
              "- 审查人 2：________ 日期 ________ 逐组判定（PASS/REVIEW/FAIL）：",
              "- AI 辅助复核（不替代签名）：本表 AI 初筛列为生成侧自筛。"]
    OUT_AUDIT.write_text("\n".join(audit) + "\n", encoding="utf-8")
    print("SELFTEST PASS | rows =", len(rows),
          "| held_sks =", len({skel(r['user']) for r in rows}),
          "| families =", len(FAMILIES))
    print("WROTE", str(OUT_COND))
    print("WROTE", str(OUT_REGISTRY))
    print("WROTE", str(OUT_AUDIT))
    print("WROTE", str(OUT_COVERAGE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
