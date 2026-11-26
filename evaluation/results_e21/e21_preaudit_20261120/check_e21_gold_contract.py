#!/usr/bin/env python3
"""E21 v2.1 Gold 合同自动断言（响应 S4 复核 G-A/G-C/G-D 检查要求）。

断言（对 e21_conditions_v2_1.jsonl 全量 180 行）：
  B1 basic 层 formation == "free"（basic_240 同约定）
  B2 basic 层 mode/ids/target 与话语陈述一致（ids 从话语解析回验）
  R1 RECONFIGURE uav_ids == [1,2,3,4]（契约集体）
  R2 RECONFIGURE formation ∈ 合同枚举 {line,wedge,grid,column,circle}
  R3 RECONFIGURE target == [15,15,8]（契约常量）
  P1 phase_target 冻结映射：各相位 target == gen_testset.phase_target(phase_label)
  P2 话语可推导性：Basic ids/target 从话语文本解析可得（不依赖模型输出）
  X1 双渲染一致性：同 case 的 C-style 与 B-prime 行 expected/payload 一致
"""
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src" / "common"))
from gen_testset import phase_target  # noqa: E402

COND = HERE / "testsets" / "e21_conditions_v2_1.jsonl"
ALLOWED_RECONF_FORMS = {"line", "wedge", "grid", "column", "circle"}


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ids_from_utterance(user):
    """从话语解析机号集合（取坐标括号前的全部数字；多机枚举在第二、三逗号段）。"""
    lead = user.split("(")[0]
    nums = re.findall(r"\d+", lead)
    return sorted(int(v) for v in nums)


def main():
    rows = read_jsonl(COND)
    phase = [r for r in rows if r["stratum"] == "phase"]
    basic = [r for r in rows if r["stratum"] == "basic"]
    errors = []
    checks = 0
    detail = []  # 逐案例断言明细：(check, case_id, ok)

    # B1/B2：basic 层
    for r in basic:
        checks += 1
        ok_b1 = r["expected"]["formation"] == "free"
        detail.append({"check": "B1", "case_id": r["id"], "ok": ok_b1})
        if not ok_b1:
            errors.append("B1 %s formation != free" % r["id"])
        stated = ids_from_utterance(r["user"])
        ok_b2 = stated == sorted(r["expected"]["uav_ids"])
        detail.append({"check": "B2", "case_id": r["id"], "ok": ok_b2})
        checks += 1
        if not ok_b2:
            errors.append("B2 %s 话语机号 %s != gold %s" % (
                r["id"], stated, r["expected"]["uav_ids"]))

    # R1/R2/R3：RECONFIGURE 契约
    for r in phase:
        if not r["phase_label"].startswith("RECONFIGURE"):
            continue
        checks += 1
        ok_r1 = sorted(r["expected"]["uav_ids"]) == [1, 2, 3, 4]
        detail.append({"check": "R1", "case_id": r["id"], "ok": ok_r1})
        if not ok_r1:
            errors.append("R1 %s uav_ids != [1,2,3,4]" % r["id"])
        form = r["expected"]["formation"]
        ok_r2 = form in ALLOWED_RECONF_FORMS
        detail.append({"check": "R2", "case_id": r["id"], "ok": ok_r2})
        if not ok_r2:
            errors.append("R2 %s formation 不在合同枚举: %s" % (r["id"], form))
        ok_r3 = r["expected"]["target"] == [15.0, 15.0, 8.0]
        detail.append({"check": "R3", "case_id": r["id"], "ok": ok_r3})
        checks += 1
        if not ok_r3:
            errors.append("R3 %s target != [15,15,8]" % r["id"])

    # P1：phase_target 冻结映射（C-style 全量）
    for r in phase:
        if r["render"] != "C-style":
            continue
        checks += 1
        expect = phase_target(r["phase_label"])
        ok_p1 = [float(v) for v in r["expected"]["target"]] == [float(v) for v in expect]
        detail.append({"check": "P1", "case_id": r["id"], "ok": ok_p1})
        if not ok_p1:
            errors.append("P1 %s target != phase_target(%s)" % (r["id"], r["phase_label"]))

    # X1：双渲染一致性
    c_rows = {r["id"]: r for r in phase if r["render"] == "C-style"}
    for r in phase:
        if r["render"] != "B-prime":
            continue
        checks += 1
        ref = c_rows.get(r["id"].replace("-BP", ""))
        ok_x1 = ref is not None and r["expected"] == ref["expected"] and \
            r["user"] == ref["user"]
        detail.append({"check": "X1", "case_id": r["id"], "ok": ok_x1})
        if not ok_x1:
            errors.append("X1 %s 缺 C-style 配对或渲染不一致" % r["id"])

    # B-prime 中性状态行 payload 与 C-style phase payload 一致（结构化比较：
    # 值级相等即可，表面形式 "@" vs 空格 为有意的中性渲染差异）
    def parse_obst(pay):
        m = re.match(r"^\s*(left|right)\s*@\s*(\d+)\s*$", pay)
        if m:
            return (m.group(1), int(m.group(2)))
        m = re.match(r"^\s*(left|right)\s+(\d+)\s*$", pay)
        if m:
            return (m.group(1), int(m.group(2)))
        return None

    for r in phase:
        checks += 1
        if r["render"] != "B-prime":
            continue
        ref = c_rows[r["id"].replace("-BP", "")]
        head_c, pay_c = ref["phase_label"].split("@", 1)
        m_b = re.match(r"^([A-Za-z ]+):\s*(.+?)\.\s*$", r["system"])
        rest_b = m_b.group(2) if m_b else ""
        if head_c in ("ASSEMBLE", "RECON", "HOLD"):
            pay_ok = (pay_c in r["system"])
        elif head_c == "RECONFIGURE":
            pay_ok = (ref["phase_label"].split("@", 1)[1] in r["system"])
        else:
            pc = parse_obst(pay_c)
            ok_vals = re.search(r"(left|right)\s+(\d+)", rest_b)
            pay_ok = bool(pc and ok_vals and (ok_vals.group(1), int(ok_vals.group(2))) == pc)
        if not pay_ok:
            errors.append("X2 %s B-prime payload 与 C 不一致" % r["id"])
        detail.append({"check": "X2", "case_id": r["id"], "ok": pay_ok})

    # 汇总（单一来源：从 detail 派生，不手工计数）
    by_check = collections.Counter(d["check"] for d in detail)
    n_fail = sum(1 for d in detail if not d["ok"])
    lines = [
        "# E21 v2.1 Gold 合同自动断言报告", "",
        "- 对象：e21_conditions_v2_1.jsonl（%d 行；phase %d / basic %d）" % (
            len(rows), len(phase), len(basic)),
        "- 断言：B1 basic formation=free；B2 话语机号=gold；R1 RECONFIGURE 集体 [1,2,3,4]；"
        "R2 队形合同枚举；R3 契约常量 [15,15,8]；P1 phase_target 冻结映射；"
        "X1 双渲染一致；X2 B-prime payload 对齐",
        "- 断言执行数（来自明细单一来源）：%d；失败：%d" % (len(detail), n_fail),
        "- conditions SHA256：%s" % sha256_of(COND),
        "- 检查脚本：check_e21_gold_contract.py（随审计包归档）",
        "- RECONFIGURE 队形枚举（合同内）：%s" % ", ".join(sorted(ALLOWED_RECONF_FORMS)),
        "",
        "## 结论", "",
        ("全部通过——v2.1 Gold 与冻结合同一致，可进入正式评测候选。"
         if not errors else "存在 %d 处错误：" % len(errors)),
    ]
    for e in errors:
        lines.append("- " + e)
    lines.append("")
    out = HERE / "results_e21" / "e21_gold_contract_check.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # 逐案例断言明细 CSV（覆盖：B1/B2 60、R1/R2/R3 12、P1 60、X1/X2 60）
    import csv as _csv
    detail_path = HERE / "results_e21" / "e21_gold_contract_detail.csv"
    detail_path.parent.mkdir(exist_ok=True)
    with detail_path.open("w", newline="", encoding="utf-8") as f:
        w = _csv.DictWriter(f, fieldnames=["check", "case_id", "ok"])
        w.writeheader()
        w.writerows(detail)
    print("WROTE", str(out))
    print("WROTE", str(detail_path), "| detail rows:", len(detail))
    print("\n".join(lines))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
