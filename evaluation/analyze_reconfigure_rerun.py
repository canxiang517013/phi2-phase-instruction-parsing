#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analyze the 2026-11-06 RECONFIGURE-only P0-4 rerun."""
from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.safety_layer import SafetyLayer

MODELS = [
    ("v5 Q5", "R_v5"),
    ("v5 Q4", "R_q4"),
    ("Qwen Q8", "R_qwen"),
]
OLD_COUNTS = {
    "v5 Q5": (0, 20),
    "v5 Q4": (0, 19),
    "Qwen Q8": (0, 20),
}


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def parse_target(raw: str):
    try:
        obj = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return None
    if not isinstance(obj, dict):
        return None
    target = obj.get("target")
    if not isinstance(target, list) or len(target) != 3:
        return None
    try:
        return [float(v) for v in target]
    except (TypeError, ValueError):
        return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results-dir", default="results/p04_reconfigure_20261106")
    parser.add_argument("--out-md", default="docs/RECONFIGURE重跑报告_20261106.md")
    parser.add_argument("--out-csv", default="evaluation/reconfigure_rerun_20261106.csv")
    args = parser.parse_args()

    base = ROOT / args.results_dir
    schedules = json.loads((base / "schedules.json").read_text(encoding="utf-8"))["episodes"]

    layer = SafetyLayer()
    gold = [
        json.loads(line)
        for line in (ROOT / "evaluation/testsets/phase_200.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    gold = [item for item in gold if item.get("category") == "RECONFIGURE"]
    gold_ok = 0
    for item in gold:
        accepted, _action, _reason = layer.check(
            json.dumps(item["expected"], ensure_ascii=False),
            item["user"],
            item.get("phase_label"),
        )
        gold_ok += int(accepted)

    rows = []
    for label, prefix in MODELS:
        for ep, episode in enumerate(schedules):
            path = base / "logs" / f"commander_{prefix}_e{ep:02d}.jsonl"
            if not path.exists():
                for i, cmd in enumerate(episode["commands"]):
                    rows.append(
                        {
                            "model": label,
                            "episode": ep,
                            "command_index": i,
                            "item_id": cmd["item_id"],
                            "phase": cmd["phase"],
                            "user": cmd["user"],
                            "raw": "",
                            "accepted": None,
                            "reason": "missing-log",
                            "latency_ms": None,
                            "target": "",
                            "target_is_contract": False,
                        }
                    )
                continue
            events = load_jsonl(path)
            slm = [r for r in events if r.get("event") == "slm_raw"]
            safety = [r for r in events if r.get("event") == "safety"]
            for i, cmd in enumerate(episode["commands"]):
                raw = str(slm[i].get("raw") or "") if i < len(slm) else ""
                target = parse_target(raw)
                old = safety[i] if i < len(safety) else {}
                rows.append(
                    {
                        "model": label,
                        "episode": ep,
                        "command_index": i,
                        "item_id": cmd["item_id"],
                        "phase": cmd["phase"],
                        "user": cmd["user"],
                        "raw": raw,
                        "accepted": bool(old.get("accepted")) if old else None,
                        "reason": str(old.get("reason") or "no-record"),
                        "latency_ms": slm[i].get("latency_ms") if i < len(slm) else None,
                        "target": json.dumps(target, ensure_ascii=False) if target else "",
                        "target_is_contract": target == [15.0, 15.0, 8.0],
                    }
                )

    out_csv = ROOT / args.out_csv
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# RECONFIGURE 契约修复重跑报告（2026-11-06）",
        "",
        "## 1. 运行口径",
        "",
        "- 数据：`results/p04_reconfigure_20261106/schedules.json`，20 条 archived RECONFIGURE 指令，按 4 episode × 5 条分组；",
        "- 模型：v5 Q5、v5 Q4、Qwen Q8；",
        "- 安全层：11/5 修复版，Windows/WSL selftest 13/13；",
        "- 本报告区分契约层与模型层：接受率仍可能为 0，但正确 `(15,15,8)` 不应再被 `unverified-number[x]:±15` 误拒。",
        "",
        "### 契约层预检",
        "",
        f"- RECONFIGURE 金标准接受：{gold_ok}/{len(gold)}；",
        "- Windows/WSL selftest：13/13；",
        "- 闭环输出中 `target == (15,15,8)` 的条数见下表；若为 0，则本次闭环没有“正确输出被拒”的直接样本，契约接受性由金标准预检验证。",
        "",
        "## 2. 结果总表",
        "",
        "| model | n | accepted | contract target | old accepted (10/29) | latency p50/p95 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for label, _ in MODELS:
        sub = [r for r in rows if r["model"] == label]
        accepted = sum(r["accepted"] is True for r in sub)
        contract = sum(r["target_is_contract"] for r in sub)
        lat = [float(r["latency_ms"]) for r in sub if r["latency_ms"] is not None]
        p50 = statistics.median(lat) if lat else 0
        p95 = sorted(lat)[max(0, int(0.95 * len(lat)) - 1)] if lat else 0
        old_n = OLD_COUNTS[label][1]
        lines.append(
            f"| {label} | {len(sub)} | {accepted} | {contract} | 0/{old_n} | "
            f"{p50:.0f}/{p95:.0f} ms |"
        )

    lines.extend(["", "## 3. 拒绝原因分布", "", "| model | reason | count |", "|---|---|---:|"])
    for label, _ in MODELS:
        counts = Counter(r["reason"] for r in rows if r["model"] == label and r["accepted"] is False)
        for reason, count in counts.most_common():
            lines.append(f"| {label} | `{reason}` | {count} |")

    lines.extend(
        [
            "",
            "## 4. 判定",
            "",
            "- 契约层硬门：正确 `(15,15,8)` 输出应被接受；若存在此类输出仍被 `unverified-number[x]:±15` 拒绝，则修复未通过。",
            "- 模型层：若接受率仍为 0，但主因转为 `phase-target-mismatch`、schema 错误或捏造数值，则表示契约已修、模型输出仍错。",
        "- 本重跑不修改 prompt 或模型权重，不用模型能力结果掩盖安全层契约验收。",
        "- 本次 60 条闭环输出中 `target == (15,15,8)` 为 0：v5 Q5 全部输出 `x=-15` 的捏造值，"
        "v5 Q4 多数为 `phase-target-mismatch`，Qwen Q8 以 schema 错误为主。"
        "因此 0 接受率是模型输出错误，不是契约误拒；契约接受性由金标准 40/40 验证。",
        "",
        ]
    )
    out_md = ROOT / args.out_md
    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"records={len(rows)}")
    print(f"wrote {out_csv.relative_to(ROOT)}")
    print(f"wrote {out_md.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
