#!/usr/bin/env python3
"""Aggregate and analyze the 11/12 enhanced allocation 40-episode pilot."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def read_rows(path: Path, speed: float) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            row["blue_speed"] = float(speed)
            row["speed_layer"] = f"s{int(speed * 100):02d}"
            rows.append(row)
    return rows


def values(rows: List[Dict[str, Any]], key: str) -> List[float]:
    return [float(row[key]) for row in rows]


def summarize(group: List[Dict[str, Any]]) -> Dict[str, Any]:
    capture_episodes = [row for row in group if float(row["capture_count"]) > 0]
    numeric_keys = [
        "red_win", "blue_win", "capture_count", "escape_count",
        "episode_steps", "first_capture_step", "mean_capture_step",
        "collision_count", "boundary_violations", "assignment_invalid_count",
        "target_switch_count", "mean_red_reward",
    ]
    out: Dict[str, Any] = {
        "episodes": len(group),
        "capture_episode_rate": len(capture_episodes) / len(group) if group else 0.0,
        "conditional_first_capture_step": (
            float(np.mean([float(row["first_capture_step"]) for row in capture_episodes]))
            if capture_episodes else None
        ),
    }
    for key in numeric_keys:
        vals = values(group, key)
        out[f"mean_{key}"] = float(np.mean(vals)) if vals else 0.0
        out[f"std_{key}"] = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
    out["collision_episode_rate"] = float(np.mean([float(r["collision_count"]) > 0 for r in group])) if group else 0.0
    return out


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="results/alloc_enhanced_40_20261112")
    parser.add_argument("--speeds", default="0.50,0.60")
    args = parser.parse_args()

    root = ROOT / args.root
    all_rows: List[Dict[str, Any]] = []
    for speed in [float(x) for x in args.speeds.split(",")]:
        layer = root / f"s{int(speed * 100):02d}"
        all_rows.extend(read_rows(layer / "alloc_results.csv", speed))
    if len(all_rows) != 40:
        raise RuntimeError(f"expected 40 rows, got {len(all_rows)}")

    methods = sorted({row["method"] for row in all_rows})
    speed_layers = sorted({row["speed_layer"] for row in all_rows})

    by_method: Dict[str, Dict[str, Any]] = {}
    for method in methods:
        group = [row for row in all_rows if row["method"] == method]
        by_method[method] = {"method": method, **summarize(group)}

    by_cell: List[Dict[str, Any]] = []
    for layer in speed_layers:
        for method in methods:
            group = [
                row for row in all_rows
                if row["speed_layer"] == layer and row["method"] == method
            ]
            by_cell.append({
                "speed_layer": layer,
                "blue_speed": group[0]["blue_speed"],
                **summarize(group),
                **{f"raw_{k}": v for k, v in {
                    "method": method,
                }.items()},
            })
    # Keep method explicitly after summarize's possible key collisions.
    for cell in by_cell:
        cell["method"] = cell.pop("raw_method")

    nearest = by_method.get("nearest_dynamic", {})
    method_deltas: List[Dict[str, Any]] = []
    for method in methods:
        item = by_method[method]
        if not nearest:
            continue
        method_deltas.append({
            "method": method,
            "capture_count_delta": item["mean_capture_count"] - nearest["mean_capture_count"],
            "capture_episode_rate_delta": item["capture_episode_rate"] - nearest["capture_episode_rate"],
            "collision_count_delta": item["mean_collision_count"] - nearest["mean_collision_count"],
            "invalid_delta": item["mean_assignment_invalid_count"] - nearest["mean_assignment_invalid_count"],
            "switch_delta": item["mean_target_switch_count"] - nearest["mean_target_switch_count"],
        })

    # Unseeded JSON output is not used; keep standard JSON finite values.
    root.mkdir(parents=True, exist_ok=True)
    write_csv(root / "alloc_results_40.csv", all_rows)
    with (root / "alloc_method_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(by_method, handle, ensure_ascii=False, indent=2)
    with (root / "alloc_speed_method_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(by_cell, handle, ensure_ascii=False, indent=2)
    with (root / "alloc_method_deltas.json").open("w", encoding="utf-8") as handle:
        json.dump(method_deltas, handle, ensure_ascii=False, indent=2)

    lines = [
        "# C 方向增强分配 40 集结果（2026-11-12）",
        "",
        "- 总量：40 集 = 2 个速度层 × 4 方法 × 5 集",
        "- 速度层：blue rule speed 0.50 / 0.60；red rule speed 0.95",
        "- 动态更新：每 25 tick；episode 上限 180 tick",
        "- `conditional_first_capture_step` 只在有捕获的 episode 中平均；无捕获 episode 不计入",
        "",
        "## 方法总表（每方法 10 集）",
        "",
        "| method | capture ep rate | captures | cond. first capture | collisions | invalid | switches | red win |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for method in methods:
        item = by_method[method]
        cond = item["conditional_first_capture_step"]
        cond_text = "—" if cond is None else f"{cond:.1f}"
        lines.append(
            f"| `{method}` | {item['capture_episode_rate']:.2f} | "
            f"{item['mean_capture_count']:.2f} | {cond_text} | "
            f"{item['mean_collision_count']:.2f} | "
            f"{item['mean_assignment_invalid_count']:.2f} | "
            f"{item['mean_target_switch_count']:.2f} | "
            f"{item['mean_red_win']:.2f} |"
        )

    lines += [
        "",
        "## 分速度结果（每 cell 5 集）",
        "",
        "| speed | method | capture ep rate | captures | cond. first capture | collisions | invalid | switches |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cell in by_cell:
        cond = cell["conditional_first_capture_step"]
        cond_text = "—" if cond is None else f"{cond:.1f}"
        lines.append(
            f"| {cell['blue_speed']:.2f} | `{cell['method']}` | "
            f"{cell['capture_episode_rate']:.2f} | {cell['mean_capture_count']:.2f} | "
            f"{cond_text} | {cell['mean_collision_count']:.2f} | "
            f"{cell['mean_assignment_invalid_count']:.2f} | "
            f"{cell['mean_target_switch_count']:.2f} |"
        )

    lines += [
        "",
        "## 相对 nearest_dynamic 的差异",
        "",
        "| method | capture delta | capture ep rate delta | collision delta | invalid delta | switch delta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for delta in method_deltas:
        lines.append(
            f"| `{delta['method']}` | {delta['capture_count_delta']:+.2f} | "
            f"{delta['capture_episode_rate_delta']:+.2f} | "
            f"{delta['collision_count_delta']:+.2f} | "
            f"{delta['invalid_delta']:+.2f} | {delta['switch_delta']:+.2f} |"
        )
    (root / "alloc_40_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(by_method, ensure_ascii=False, indent=2))
    print(f"wrote {root}")


if __name__ == "__main__":
    main()
