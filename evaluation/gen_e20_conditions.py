#!/usr/bin/env python3
"""E20 条件生成器（protocol_E20_ablation.md v3；响应 E20-R5/R6/R7）。

从 causal_240 冻结集构建四条件 × 80 案例 = 320 条：
  C-replay  与归档 G4 逐字节相同（同 prompt、运行时由 run_e20.py 固定 seed）
  B-prime   等长非相位短状态（payload/槽位顺序与 C 一致；token parity 由 runner 以 /tokenize 门控）
  D-prime   同义扰动标签（词对预注册；整词断言不在训练语料）
  E-prime   反事实相位探针（payload 替换为合法域内 != 原值；只记三结果，不进推断）

泄漏检查（R5 provenance 口径）：prompt 只含 system/user 合法字段；断言 expected 的
JSON 文本、judge 字段不进入 prompt；逐字段 provenance 随数据集落盘。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"
CAUSAL = TS / "causal_240.jsonl"
TRAIN = ROOT / "datasets" / "dataset_phased_v5.jsonl"
OUT = TS / "e20_conditions.jsonl"

INSTRUCTION_TAIL = "Parse the user natural language command into a structured JSON for UAV DMPC."

SYNONYM = {
    "ASSEMBLE": "CONVENE",
    "HOLD": "MAINTAIN",
    "RECON": "SCOUT",
    "RECONFIGURE": "REFORM",
    "OBSTACLE_AVOID": "DEVIATE",
}

# 中性状态行（非相位词表；payload 与 C 完全一致，槽位顺序一致）
NEUTRAL = {
    "ASSEMBLE": lambda pay: "Rendezvous: (%d,%d)." % (pay[0], pay[1]),
    "HOLD": lambda pay: "Hold point: (%d,%d,%d)." % (pay[0], pay[1], pay[2]),
    "RECON": lambda pay: "Recon zone: (%d,%d)." % (pay[0], pay[1]),
}

# parity 别名表（预注册；runner 在 |Δtokens|>2 时按序替换，全部失败则剔除该条）
ALIAS = {
    "Rendezvous:": ["Rendezvous pt:", "Rdvz:"],
    "Hold point:": ["Hold pt:", "Hpt:"],
    "Recon zone:": ["Recon zone pt:", "Rcz:"],
    "Lateral:": ["Lat:", "Lat offset:"],
    "Formation:": ["Fmt:", "Fm:"],
}

FORMATIONS = ["diamond", "wedge", "line", "grid", "column"]


def parse_phase_label(label):
    m = re.match(r"^([A-Z_]+)@(.*)$", label.strip())
    if not m:
        return None, None
    label_word = m.group(1)
    pay = m.group(2)
    if label_word in ("ASSEMBLE", "RECON"):
        nums = [int(x) for x in re.findall(r"-?\d+", pay)]
        return label_word, nums[:2]
    if label_word == "HOLD":
        nums = [int(x) for x in re.findall(r"-?\d+", pay)]
        return label_word, nums[:3]
    if label_word == "OBSTACLE_AVOID":
        parts = pay.split("@")
        return label_word, [parts[0], int(parts[1])]
    if label_word == "RECONFIGURE":
        return label_word, pay
    return label_word, pay


def neutral_state(label, pay):
    if label == "OBSTACLE_AVOID":
        return "Lateral: %s %d." % (pay[0], pay[1])
    if label == "RECONFIGURE":
        return "Formation: %s." % pay
    return NEUTRAL[label](pay)


def perturb_payload(label, pay, case_index):
    """E′：合法域内 != 原值，返回格式化 payload 字符串。
    坐标 dx=+7, dy=-6（超过最大容差 5）；OBSTACLE 方向翻转且距离 +7；队形轮换。"""
    if label in ("ASSEMBLE", "RECON"):
        return "(%d,%d)" % (pay[0] + 7, pay[1] - 6)
    if label == "HOLD":
        return "(%d,%d,%d)" % (pay[0] + 7, pay[1] - 6, pay[2])
    if label == "OBSTACLE_AVOID":
        flip = "left" if pay[0] == "right" else "right"
        return "%s@%d" % (flip, pay[1] + 7)
    if label == "RECONFIGURE":
        for f in FORMATIONS:
            if f != pay:
                return f
        return pay + "x"
    raise ValueError(label)


def format_payload(label, pay):
    """重建 C 形式的 payload 字符串。"""
    if label == "RECONFIGURE":
        return pay
    if label == "OBSTACLE_AVOID":
        return "%s@%d" % (pay[0], pay[1])
    if label == "HOLD":
        return "(%d,%d,%d)" % (pay[0], pay[1], pay[2])
    return "(%d,%d)" % (pay[0], pay[1])


def main():
    causal = []
    with CAUSAL.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                causal.append(json.loads(line))
    g4 = [r for r in causal if r["category"] == "G4-phase-label"]
    if len(g4) != 80:
        print("FATAL: G4 count =", len(g4))
        return 1
    train_blob = TRAIN.read_text(encoding="utf-8")
    out = []
    for i, item in enumerate(g4, 1):
        label, pay = parse_phase_label(item["phase_label"])
        if label is None:
            print("FATAL: bad phase_label", item["phase_label"])
            return 1
        base = {
            "base_case": item["id"], "user": item["user"], "expected": item["expected"],
            "subject": item.get("subject"), "judge": item.get("judge"),
            "phase_label": item["phase_label"], "category_phase": label,
        }
        # C-replay：逐字节同归档
        out.append(dict(base, id="E20-C-%03d" % i, condition="C-replay",
                        system=item["system"], pre_repair_system=item["system"],
                        alias_applied="", token_counts=None,
                        provenance={"target": "phase-payload", "ids": "user",
                                    "mode": "user+phase-mapping"}))
        # B-prime：中性状态行 + 原 payload
        b_sys = "%s %s" % (neutral_state(label, pay), INSTRUCTION_TAIL)
        out.append(dict(base, id="E20-B-%03d" % i, condition="B-prime",
                        system=b_sys, pre_repair_system=b_sys,
                        alias_applied="", token_counts=None,
                        provenance={"target": "neutral-state-payload", "ids": "user",
                                    "mode": "user+state-mapping"}))
        # D-prime：同义标签
        syn = SYNONYM[label]
        d_label = item["phase_label"].replace(label, syn, 1)
        d_sys = "Phase: %s. %s" % (d_label, INSTRUCTION_TAIL)
        out.append(dict(base, id="E20-D-%03d" % i, condition="D-prime",
                        system=d_sys, pre_repair_system=d_sys,
                        alias_applied="", token_counts=None,
                        provenance={"target": "phase-payload-synonym-label", "ids": "user",
                                    "mode": "user+phase-mapping"}))
        # E-prime：反事实 payload（直接输出格式化字符串）
        new_pay = perturb_payload(label, pay, i)
        e_label = label + "@" + new_pay
        e_sys = "Phase: %s. %s" % (e_label, INSTRUCTION_TAIL)
        out.append(dict(base, id="E20-E-%03d" % i, condition="E-prime",
                        system=e_sys, pre_repair_system=e_sys,
                        alias_applied="", token_counts=None,
                        provenance={"target": "counterfactual-payload", "ids": "user",
                                    "mode": "user+phase-mapping",
                                    "injected_payload": str(new_pay)}))
    # ---- selftest ----
    errs = []
    if len(out) != 320:
        errs.append("count != 320")
    by_cond = {}
    for r in out:
        by_cond.setdefault(r["condition"], []).append(r)
    for cond in ("C-replay", "B-prime", "D-prime", "E-prime"):
        if len(by_cond.get(cond, [])) != 80:
            errs.append("cond %s != 80" % cond)
    # C-replay 逐字节一致
    g4_by_id = {r["id"]: r for r in g4}
    for r in by_cond["C-replay"]:
        if r["system"] != g4_by_id[r["base_case"]]["system"]:
            errs.append("C-replay system drift " + r["id"])
    # B-prime/D-prime/E-prime 的 user 与 expected 与 C 相同
    c_by_base = {r["base_case"]: r for r in by_cond["C-replay"]}
    for r in out:
        c = c_by_base[r["base_case"]]
        if r["user"] != c["user"] or r["expected"] != c["expected"] or r["judge"] != c["judge"]:
            errs.append("pairing drift " + r["id"])
    # 禁词：prompt 不含 expected 的 JSON 文本与 judge 字段
    for r in out:
        blob = r["system"] + r["user"]
        if json.dumps(r["expected"], ensure_ascii=False) in blob:
            errs.append("expected-json leaked into prompt " + r["id"])
        if "judge" in blob or "tol" in blob:
            errs.append("judge-field token leaked into prompt " + r["id"])
    # D-prime 同义词整词不在训练语料
    for syn in SYNONYM.values():
        if re.search(r"\b" + syn + r"\b", train_blob):
            errs.append("synonym in training corpus: " + syn)
    # E-prime：payload 与原 label 不同
    for r in by_cond["E-prime"]:
        if r["system"] == c_by_base[r["base_case"]]["system"]:
            errs.append("E-prime payload unchanged " + r["id"])
    if errs:
        print("SELFTEST FAIL:")
        for e in errs:
            print(" -", e)
        return 1
    with OUT.open("w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("SELFTEST PASS | items =", len(out),
          "| per-condition =", {k: len(v) for k, v in sorted(by_cond.items())})
    print("WROTE", str(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
