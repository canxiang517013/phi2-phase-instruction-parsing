#!/usr/bin/env python3
"""split_leakage_audit - 数据集切分泄漏的硬断言

冻结的 v0.3 / v0.4 生成器只断言四类 exact 泄漏为零（exact user、exact (user, raw)、
split_group、session），模板级重叠是事后人工发现的（v0.3 有 6 个模板跨 split，
v0.4 有 8 个，且 v0.4 的 heldout 全部落在训练见过的模板上）。本模块补上这一项，
供新生成器在切分之后直接调用 assert_split_disjoint。冻结的生成器与数据集不改动。

字段口径与冻结生成器一致：
  - 划分：row["split"]["split"] ∈ {"train", "heldout"}
  - 分组：row["split"]["split_group"]；会话：row["session_context"]["session_id"]
  - 模板：row["provenance"]["template_id"]（缺失即报错，不做猜测）
  - 用户话语：row["input"]["user"]（去全部空白并小写后比较，比 v0.3 的归一化更严）

用法：
  python split_leakage_audit.py datasets/xxx.jsonl [--max-template-overlap N]
  退出码非零表示断言失败。
自检：python split_leakage_audit.py --selftest
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

EXACT_KEYS = ("exact_user_overlap", "exact_user_raw_overlap", "split_group_overlap", "session_overlap")


class SplitLeakageError(AssertionError):
    """A split violates the leakage policy."""


def norm_text(value: Any) -> str:
    return re.sub(r"\s+", "", str(value)).lower()


def _field(row: dict[str, Any], *path: str) -> Any:
    node: Any = row
    for key in path:
        if not isinstance(node, dict):
            return None
        node = node.get(key)
    return node


def _split(row: dict[str, Any]) -> str:
    split = _field(row, "split", "split")
    if split not in {"train", "heldout"}:
        raise ValueError(f"{row.get('repair_id')}: split is {split!r}, expected 'train' or 'heldout'")
    return split


def leakage_report(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Count every leakage class between train and heldout.  Rows are not modified."""
    train, held = [], []
    for row in rows:
        (train if _split(row) == "train" else held).append(row)

    def users(part):
        return {norm_text(_field(r, "input", "user")) for r in part}

    def pairs(part):
        return {(norm_text(_field(r, "input", "user")), json.dumps(_field(r, "input", "raw"), ensure_ascii=False))
                for r in part}

    def groups(part):
        return {_field(r, "split", "split_group") for r in part}

    def sessions(part):
        return {_field(r, "session_context", "session_id") for r in part}

    per_template: dict[str, Counter] = {}
    for split, part in (("train", train), ("heldout", held)):
        for r in part:
            template = _field(r, "provenance", "template_id")
            if not template:
                raise ValueError(f"{r.get('repair_id')}: missing provenance.template_id; template leakage cannot be audited")
            per_template.setdefault(template, Counter())[split] += 1
    overlap_ids = sorted(t for t, c in per_template.items() if c["train"] and c["heldout"])
    held_templates = sorted(t for t, c in per_template.items() if c["heldout"])
    return {
        "rows": {"train": len(train), "heldout": len(held)},
        "exact_user_overlap": len(users(train) & users(held)),
        "exact_user_raw_overlap": len(pairs(train) & pairs(held)),
        "split_group_overlap": len(groups(train) & groups(held)),
        "session_overlap": len(sessions(train) & sessions(held)),
        "template_overlap": len(overlap_ids),
        "template_overlap_ids": overlap_ids,
        "rows_on_overlapping_templates": {
            split: sum(per_template[t][split] for t in overlap_ids) for split in ("train", "heldout")},
        "heldout_template_count": len(held_templates),
        "heldout_rows_on_unseen_templates": sum(
            per_template[t]["heldout"] for t in held_templates if not per_template[t]["train"]),
    }


def violations(report: dict[str, Any], max_template_overlap: int = 0) -> list[str]:
    """Human-readable list of violated policies; empty means the split is acceptable."""
    problems = [f"{key}={report[key]}" for key in EXACT_KEYS if report[key]]
    if report["template_overlap"] > max_template_overlap:
        problems.append(
            f"template_overlap={report['template_overlap']} (allowed {max_template_overlap}): "
            f"{report['template_overlap_ids']}")
    return problems


def assert_split_disjoint(rows: Iterable[dict[str, Any]], *, max_template_overlap: int = 0,
                          name: str = "dataset") -> dict[str, Any]:
    """Raise SplitLeakageError unless exact leakage is zero and at most
    `max_template_overlap` templates appear on both sides.  Returns the report."""
    report = leakage_report(rows)
    problems = violations(report, max_template_overlap)
    if problems:
        raise SplitLeakageError(f"{name}: split leakage: " + "; ".join(problems))
    return report


def selftest() -> bool:
    def row(rid, split, template, user, raw, group=None, session=None):
        return {"repair_id": rid, "split": {"split": split, "split_group": group or f"g-{rid}"},
                "session_context": {"session_id": session or f"s-{rid}"},
                "provenance": {"template_id": template}, "input": {"user": user, "raw": raw}}

    base = [row("t1", "train", "A", "UAV 1 go to (1, 2, 3)", "{a}"),
            row("t2", "train", "B", "UAV 2 go to (4, 5, 6)", "{b}"),
            row("h1", "heldout", "C", "UAV 3 go to (7, 8, 9)", "{c}")]
    template_leak = [base[0], base[1], {**base[2], "provenance": {"template_id": "A"}}]

    def caught(fn, exc=SplitLeakageError) -> bool:
        try:
            fn()
            return False
        except exc:
            return True

    results = [
        ("disjoint split passes", not caught(lambda: assert_split_disjoint(base))),
        ("template overlap is caught", caught(lambda: assert_split_disjoint(template_leak))),
        ("explicit allowance passes", not caught(lambda: assert_split_disjoint(template_leak, max_template_overlap=1))),
        ("exact user overlap is caught", caught(lambda: assert_split_disjoint(
            [base[0], base[1], {**base[2], "input": {"user": "UAV 1 go to (1, 2, 3)", "raw": "{z}"}}]))),
        ("split_group overlap is caught", caught(lambda: assert_split_disjoint(
            [base[0], base[1], {**base[2], "split": {"split": "heldout", "split_group": "g-t1"}}]))),
        ("session overlap is caught", caught(lambda: assert_split_disjoint(
            [base[0], base[1], {**base[2], "session_context": {"session_id": "s-t1"}}]))),
        ("unassigned row is rejected", caught(
            lambda: assert_split_disjoint(base + [row("x", "validate", "A", "u", "r")]), ValueError)),
        ("missing template id is rejected", caught(
            lambda: assert_split_disjoint([base[0], {**base[2], "provenance": {}}]), ValueError)),
    ]
    for name, ok in results:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    print(f"selftest: {sum(ok for _, ok in results)}/{len(results)} PASS")
    return all(ok for _, ok in results)


def main() -> int:
    parser = argparse.ArgumentParser(description="Hard split-leakage assertion for one or more dataset files.")
    parser.add_argument("dataset", nargs="*", help="JSONL dataset files with split labels")
    parser.add_argument("--max-template-overlap", type=int, default=0)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        return 0 if selftest() else 1
    if not args.dataset:
        parser.print_help()
        return 2
    failed = False
    for path in args.dataset:
        with Path(path).open(encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
        report = leakage_report(rows)
        problems = violations(report, args.max_template_overlap)
        print(json.dumps({"dataset": path, **report}, ensure_ascii=False))
        if problems:
            failed = True
            print(f"FAIL {path}: " + "; ".join(problems))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
