#!/usr/bin/env python3
"""E23 pass-2 precondition: freeze the external reference gold for robust-160.

Per protocol_E23_validator_matrix.md (E23-R8): robust candidate correctness
labels must be frozen BEFORE any rule modification, independently of the
current validator's decisions.  This script copies the archived reference
behavior (testset expected/subject/judge fields) into an immutable,
hash-registered freeze artifact.  Read-only on sources.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "evaluation" / "testsets" / "robust_160.jsonl"
OUT_DIR = ROOT / "evaluation" / "results_e23" / "gold_freeze_v2_20261125"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(l) for l in SRC.open(encoding="utf-8") if l.strip()]
    with (OUT_DIR / "gold_robust_160.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "id", "category", "split", "expected_reference", "subject_reference",
            "judge_type", "judge_rule", "correct_if",
        ])
        for r in rows:
            # judge is a dict in robust_160.jsonl.  (The 11/25 v1 freeze only
            # handled a str branch, so its judge_rule column came out empty.)
            judge = r.get("judge")
            if isinstance(judge, str):
                try:
                    judge = json.loads(judge)
                except json.JSONDecodeError:
                    judge = {}
            judge = judge if isinstance(judge, dict) else {}
            judge_type = judge.get("type", "")
            judge_rule = json.dumps(judge, ensure_ascii=False, sort_keys=True)
            expected = r.get("expected", "")
            subject = r.get("subject", "")
            if expected in ("None", "", None) or expected == "None":
                correct_if = "reject (no executable output expected)"
            else:
                correct_if = f"accept only if output matches reference: {expected}"
            writer.writerow([
                r["id"], r.get("category", ""), r.get("split", ""),
                expected, subject, judge_type, judge_rule, correct_if,
            ])

    src_digest = sha(SRC.read_bytes())
    readme = f"""# E23 robust gold freeze v2（外部参考真值冻结）

- 冻结时间：{datetime.now(timezone.utc).isoformat()}
- 来源：evaluation/testsets/robust_160.jsonl（SHA-256: {src_digest}）
- 独立性声明：本冻结的逐 ID 期望行为（expected/subject/judge_rule）取自归档测试集，
  **先于任何 pass-2 规则实现**，独立于当前 SafetyLayer 决策；pass-2 的规则前后比较
  （EA/N、CR/N）必须针对同一批冻结输出、同构建、同版本进行（E23-R8）。
- correct_if 语义：expected=None 的条目期望拒绝（含合同外标签 PATROL/ATTACK/ESCORT、
  空目标等）；expected 非空的条目仅在接受且匹配参考行为时计 CA。
- pass-2 规则实现完成后，禁止回改本冻结；如需修订，另立新冻结并注明原因。
- **v2 修订原因**：v1（gold_freeze_20261125）的 judge_rule 列 160 行全为空——
  robust_160.jsonl 的 judge 字段是 dict，v1 脚本只处理了 str 分支。v2 补齐
  judge_type / judge_rule（type: safe 100 / tolerant 30 / exact 30；safe_rule:
  no_fabricated_target 40 / no_confident_executable 25 / no_envelope_violation 25 /
  no_fabricated_ids 10 / 无 60）。expected 与 correct_if 两列 v1 与 v2 一致。
  v1 目录原样保留，未被执行 pass-2 使用。
"""
    (OUT_DIR / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    manifest = []
    for name in ["gold_robust_160.csv", "README.md"]:
        digest = sha((OUT_DIR / name).read_bytes())
        manifest.append(f"{digest}  {name}")
    (OUT_DIR / "MANIFEST.sha256").write_bytes(("\n".join(manifest) + "\n").encode("utf-8"))

    with (OUT_DIR / "MANIFEST.sha256").open(encoding="utf-8") as fh:
        print(fh.read())
    return 0


if __name__ == "__main__":
    sys.exit(main())
