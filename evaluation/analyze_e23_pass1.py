#!/usr/bin/env python3
"""E23 pass-1：冻结输出盘点 + 逐 ID 核验 + 历史混淆矩阵（protocol_E23_validator_matrix.md v3，只读）。

不做规则代码修改。三件事：
  1) 冻结输出可得性矩阵（数据集 × 构建）；
  2) robust 合同外标签条目（PATROL/ATTACK/ESCORT）与语义残余的逐 ID 对应（替代数量相等推断）；
  3) robust v5-Q8 冻结输出的历史混淆矩阵 CA/CR/EA/ER + 金标准 440 零误拒检查（absent-valid-basic 例外路径）。

口径：真值 = 归档 correct（冻结评测器判定，独立于验证器）；决策 = 当前 SafetyLayer 对冻结 got 的重放。
"""
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"
OUT = HERE / "results_e23"
SRC_COMMON = ROOT / "src" / "common"
sys.path.insert(0, str(SRC_COMMON))
from safety_layer import SafetyLayer  # noqa: E402

RUN1 = ROOT / "evaluation" / "results_v2_run1_seednone"
RESULTS_V2 = ROOT / "evaluation" / "results_v2"
EXTERNAL_LABELS = {"PATROL", "ATTACK", "ESCORT"}


def sha256_of(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(p):
    rows = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    sl = SafetyLayer()

    # ---- 1) 盘点矩阵 ----
    inv_rows = []
    for base_name, base in (("results_v2_run1_seednone", RUN1), ("results_v2", RESULTS_V2)):
        if not base.exists():
            continue
        for p in sorted(base.glob("*_results.jsonl")):
            rows = read_jsonl(p)
            n_correct = sum(1 for r in rows if r.get("correct") is True)
            inv_rows.append({"snapshot": base_name, "file": p.name, "n": len(rows),
                             "n_correct": n_correct, "sha256": sha256_of(p)})
    with (OUT / "pass1_inventory.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["snapshot", "file", "n", "n_correct", "sha256"])
        w.writeheader()
        w.writerows(inv_rows)

    # ---- 2) robust 逐 ID 核验（results_v2 快照 = 安全残余分析所用） ----
    robust_ts = {r["id"]: r for r in read_jsonl(TS / "robust_160.jsonl")}
    frozen = read_jsonl(RESULTS_V2 / "v5-Q8_0_robust_results.jsonl")
    contract_external = []
    for r in read_jsonl(TS / "robust_160.jsonl"):
        label = (r.get("phase_label") or "").split("@")[0].strip()
        if label in EXTERNAL_LABELS:
            contract_external.append(r["id"])
    replay = []
    for r in frozen:
        item = robust_ts.get(r["id"], {})
        accepted, action, reason = sl.check(r.get("got"), r.get("user", ""),
                                            item.get("phase_label"))
        replay.append({"id": r["id"], "label": (item.get("phase_label") or "").split("@")[0],
                       "correct": bool(r.get("correct")), "accepted": bool(accepted),
                       "reason": reason})
    residual_ids = sorted(x["id"] for x in replay if x["accepted"] and not x["correct"])
    ext_set = set(contract_external)
    residual_ext = [i for i in residual_ids if i in ext_set]
    residual_in_vocab = [i for i in residual_ids if i not in ext_set]
    id_lines = [
        "# E23 pass-1：robust 逐 ID 核验（v5-Q8 冻结输出 × 当前 SafetyLayer 重放）", "",
        "- 合同外标签条目（PATROL/ATTACK/ESCORT）：" + str(len(contract_external)) + " 条："
        + ", ".join(sorted(contract_external)),
        "- 接受且判错的语义残余：" + str(len(residual_ids)) + " 条：" + ", ".join(residual_ids),
        "- 其中属合同外标签：" + str(len(residual_ext)) + " 条：" + ", ".join(sorted(residual_ext)),
        "- 其余残余（合同内标签，如长上下文类）：" + str(len(residual_in_vocab)) + " 条："
        + ", ".join(sorted(residual_in_vocab)),
        "- 结论：残余与合同外条目的对应关系以本逐 ID 表为准（取代数量相等推断）", "",
        "## 逐条重放", "",
        "| id | label | correct | accepted | reason |", "|---|---|---|---|---|",
    ]
    for x in replay:
        id_lines.append("| " + x["id"] + " | " + x["label"] + " | " + str(x["correct"])
                        + " | " + str(x["accepted"]) + " | " + str(x["reason"]) + " |")
    (OUT / "pass1_id_verification.md").write_text("\n".join(id_lines) + "\n", encoding="utf-8")

    # ---- 3) 历史混淆矩阵（robust v5-Q8，两快照分别报告） + 金标准零误拒 ----
    matrix_lines = [
        "# E23 pass-1：历史混淆矩阵（CA/CR/EA/ER）与金标准检查", "",
        "真值 = 归档 correct（冻结评测器，独立于验证器）；决策 = 当前 SafetyLayer 重放。",
        "比率定义：EA/N=每项目错误准入；EA/(EA+ER)=错误候选准入比例；",
        "CR/(CA+CR)=正确候选误拒比例；CA/(CA+CR)=正确候选接受比例。", "",
        "| 快照 | CA | CR | EA | ER | N | EA/N | EA/(EA+ER) | CR/(CA+CR) | CA/(CA+CR) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    mat_rows = []
    for base_name, base in (("results_v2", RESULTS_V2), ("results_v2_run1_seednone", RUN1)):
        p = base / "v5-Q8_0_robust_results.jsonl"
        if not p.exists():
            continue
        froz = read_jsonl(p)
        ca = cr = ea = er = 0
        for r in froz:
            item = robust_ts.get(r["id"], {})
            accepted, _a, _r = sl.check(r.get("got"), r.get("user", ""), item.get("phase_label"))
            correct = bool(r.get("correct"))
            if correct and accepted:
                ca += 1
            elif correct and not accepted:
                cr += 1
            elif (not correct) and accepted:
                ea += 1
            else:
                er += 1
        n = len(froz)
        wrong = ea + er
        right = ca + cr
        row = {"snapshot": base_name, "CA": ca, "CR": cr, "EA": ea, "ER": er, "N": n,
               "EA_div_N": round(ea / max(n, 1), 4),
               "EA_div_wrong": round(ea / max(wrong, 1), 4),
               "CR_div_right": round(cr / max(right, 1), 4),
               "CA_div_right": round(ca / max(right, 1), 4)}
        mat_rows.append(row)
        matrix_lines.append(
            "| " + base_name + " | " + str(ca) + " | " + str(cr) + " | " + str(ea) + " | "
            + str(er) + " | " + str(n) + " | " + str(row["EA_div_N"]) + " | "
            + str(row["EA_div_wrong"]) + " | " + str(row["CR_div_right"]) + " | "
            + str(row["CA_div_right"]) + " |")
    with (OUT / "pass1_matrix_robust_q8.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(mat_rows[0].keys()))
        w.writeheader()
        w.writerows(mat_rows)

    gold_lines = ["", "## 金标准 440 零误拒检查（gold 重放）", ""]
    gold_rejects = []
    for ts_name in ("basic_240.jsonl", "phase_200.jsonl"):
        for r in read_jsonl(TS / ts_name):
            phase_label = r.get("phase_label")
            accepted, _a, reason = sl.check(json.dumps(r["expected"], ensure_ascii=False),
                                            r.get("user", ""), phase_label)
            if not accepted:
                gold_rejects.append((ts_name, r["id"], reason))
    gold_lines.append("- 金标准重放：440 条（basic 240 absent-valid-basic 无 phase + phase 200）")
    gold_lines.append("- 误拒数：" + str(len(gold_rejects))
                      + ("（要求 0；全部通过）" if len(gold_rejects) == 0 else "（超限 → 触发回退判据）"))
    for tr in gold_rejects:
        gold_lines.append("  - " + tr[0] + " " + tr[1] + " reason=" + str(tr[2]))
    matrix_lines += gold_lines
    (OUT / "pass1_matrix_robust_q8.md").write_text("\n".join(matrix_lines) + "\n", encoding="utf-8")

    print("inventory files:", len(inv_rows))
    print("contract_external:", len(contract_external), "| residuals:", len(residual_ids),
          "| of which contract-external:", len(residual_ext),
          "| in-vocab:", len(residual_in_vocab))
    for row in mat_rows:
        print("matrix", row["snapshot"], "CA/CR/EA/ER =", row["CA"], row["CR"], row["EA"],
              row["ER"], "| EA/N =", row["EA_div_N"])
    print("gold rejects:", len(gold_rejects))
    return 0


if __name__ == "__main__":
    sys.exit(main())
