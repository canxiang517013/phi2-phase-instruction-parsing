#!/usr/bin/env python3
"""E21 判分等价检查（协议要求：归档输出经当前 harness 重判，须逐条一致）。

取归档 v5-Q8_0 的 phase 前 30 条 + basic 前 30 条输出，用当前判分实现重判，
与归档 correct 字段逐条比对（判分是确定性的，30/30 一致才算通过）。
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src" / "common"))
import eval_run  # noqa: E402

ARCH = HERE / "results_v2_run1_seednone"
TS = ROOT / "evaluation" / "testsets"


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    spec = {}
    for name in ("phase_200.jsonl", "basic_240.jsonl"):
        for r in read_jsonl(TS / name):
            spec[r["id"]] = r
    mism = 0
    total = 0
    report = []
    for suite, judge_name in (("phase", "judge_phase"), ("basic", "judge_basic")):
        src = ARCH / ("v5-Q8_0_%s_results.jsonl" % suite)
        rows = read_jsonl(src)[:30]
        for r in rows:
            item = spec[r["id"]]
            got = eval_run.try_json(r.get("got"))
            if item["judge"]["type"] == "exact":
                ok, _why = eval_run.judge_basic(got, item["expected"])
                subj = None
            else:
                ok, _why, subj = eval_run.judge_phase(got, item)
            total += 1
            same = (bool(ok) == bool(r["correct"]))
            if not same:
                mism += 1
                report.append("MISMATCH %s: archived=%s rejudge=%s" % (
                    r["id"], r["correct"], ok))
    lines = ["# E21 判分等价检查（归档输出重判）", "",
             "- 样本：v5-Q8_0 phase 前 30 条 + basic 前 30 条（归档 results_v2_run1_seednone）",
             "- 实现：eval_run.judge_phase / judge_basic（当前 harness）",
             "- 结果：%d/%d 逐条一致；不一致 %d 条" % (total - mism, total, mism)]
    lines += ["- " + m for m in report]
    out = HERE / "e21_judge_equivalence.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if mism == 0 and total == 60 else 1


if __name__ == "__main__":
    sys.exit(main())
