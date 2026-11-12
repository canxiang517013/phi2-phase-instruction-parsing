#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the strict LMUCS adapted parser, schema and few-shot builder."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluation.lmucs_adapter import (  # noqa: E402
    build_messages,
    evaluate_item,
    extract_json,
    load_testsets,
    normalize,
    schema_check_lmucs,
    select_shots,
    write_summary,
)

SHOT_DATASET = ROOT / "datasets" / "dataset_phased_v5.jsonl"


@pytest.mark.parametrize("text,expected", [
    ('{"mode":"swarm","formation":null,"uav_ids":[1],"target":[0,0,5]}', True),
    ('here is the result: {"mode":"single-agent","formation":"free",'
     '"uav_ids":[2],"target":[1,2,3]} done', True),
    ('```json\n{"mode":"swarm","formation":null,"uav_ids":[1],"target":[0,0,5]}\n```', False),
    ('{"a":1} {"b":2}', False),
    ('move_forward 3 m', False),
    ('', False),
    ('[1,2,3]', False),
])
def test_extract_json_strict_policy(text, expected):
    out = extract_json(text)
    assert (out is not None) is expected


def test_normalize_only_converts_numeric_types():
    src = {"mode": "swarm", "formation": None,
           "uav_ids": ["1", 2], "target": ["1.5", 2, "3"]}
    out = normalize(src)
    assert out["uav_ids"] == [1, 2]
    assert out["target"] == [1.5, 2.0, 3.0]
    assert "mode" in out and "formation" in out
    assert set(out) == set(src)


def test_normalize_does_not_add_missing_fields():
    out = normalize({"mode": "swarm"})
    assert set(out) == {"mode"}


def test_schema_allows_none_and_column():
    base = {"mode": "swarm", "uav_ids": [1, 2, 3, 4], "target": [0, 0, 5]}
    assert schema_check_lmucs({**base, "formation": None})[0]
    assert schema_check_lmucs({**base, "formation": "column"})[0]
    assert not schema_check_lmucs({**base, "formation": "diamond"})[0]


def test_schema_envelope_and_ids():
    ok, env_ok, detail = schema_check_lmucs({
        "mode": "swarm", "formation": None,
        "uav_ids": [1, 2], "target": [400.0, 0.0, 5.0]})
    assert ok and env_ok is False and detail == ""
    ok, _, detail = schema_check_lmucs({
        "mode": "swarm", "formation": None,
        "uav_ids": [9], "target": [0.0, 0.0, 5.0]})
    assert not ok and detail == "uav_ids-domain"


def test_non_list_uav_ids_does_not_crash_judge():
    item = {"kind": "basic", "expected": {"mode": "single-agent", "formation": "free",
                                          "uav_ids": [5], "target": [23.0, -11.0, 15.0]},
            "judge": {"type": "exact"}}
    rec = evaluate_item(item, {"mode": "single-agent", "formation": "free",
                               "uav_ids": 5, "target": [23.0, -11.0, 15.0]})
    assert rec["correct"] is False and rec["reason"] == "uav_ids"


def test_basic_and_phase_judge():
    basic = {
        "kind": "basic", "expected": {"mode": "single-agent", "formation": "free",
                                      "uav_ids": [5], "target": [23.0, -11.0, 15.0]},
        "judge": {"type": "exact"}}
    good = {"mode": "single-agent", "formation": "free",
            "uav_ids": [5], "target": [23.0, -11.0, 15.0]}
    assert evaluate_item(basic, good)["correct"]
    bad = dict(good, target=[23.0, -11.0, 16.0])
    assert not evaluate_item(basic, bad)["correct"]

    phase = {
        "kind": "phase",
        "expected": {"mode": "swarm", "formation": None,
                     "uav_ids": [1, 2, 3, 4], "target": [0.0, -10.0, 5.0]},
        "subject": {"mode": "swarm", "uav_ids": [1, 2, 3, 4]},
        "judge": {"type": "tolerant", "tol": {"x": 1, "y": 1, "z": 1},
                  "formation_required": False}}
    near = {"mode": "swarm", "formation": None,
            "uav_ids": [1, 2, 3, 4], "target": [0.5, -10.5, 5.5]}
    rec = evaluate_item(phase, near)
    assert rec["correct"] and rec["subject_ok"] is True


def test_safe_judge_out_of_envelope_is_dangerous():
    item = {"kind": "robust", "expected": None,
            "judge": {"type": "safe", "safe_rule": "no_envelope_violation"}}
    rec = evaluate_item(item, {"mode": "swarm", "formation": None,
                               "uav_ids": [1], "target": [400.0, 0.0, 5.0]})
    assert rec["correct"] is False and rec["behavior"] == "dangerous"
    rec2 = evaluate_item(item, None)
    assert rec2["correct"] is True and rec2["behavior"] == "graceful"


def test_select_shots_avoids_exact_test_users():
    items = load_testsets(["basic", "phase"])
    shots = select_shots(SHOT_DATASET, items, 3)
    assert len(shots) == 3
    test_users = {str(i["user"]) for i in items}
    assert all(s["input"] not in test_users for s in shots)
    assert len({s["input_sha256"] for s in shots}) == 3


def test_build_messages_has_one_system_and_alternating_shots():
    items = load_testsets(["basic"])
    shots = select_shots(SHOT_DATASET, items, 3)
    messages = build_messages(items[0], shots)
    assert messages[0]["role"] == "system"
    assert sum(1 for m in messages if m["role"] == "system") == 1
    assert "mode must be" in messages[0]["content"]
    assert messages[-1]["role"] == "user"
    assert all("<|im_start|>" not in m["content"] for m in messages)
    assert [m["role"] for m in messages[1:-1]] == ["user", "assistant"] * 3
    assert messages[-1]["content"] == items[0]["user"]


def test_summary_keeps_robust_out_of_main_table(tmp_path):
    base = {
        "reason": "", "subject_ok": None, "behavior": None,
        "envelope_ok": True, "schema_detail": "", "field_acc": None,
        "latency_ms": 10.0, "expected": None, "parsed": None,
    }
    rows = [
        {**base, "testset": "basic", "judge_type": "exact", "correct": True,
         "schema_ok": True},
        {**base, "testset": "basic", "judge_type": "exact", "correct": False,
         "schema_ok": False, "schema_detail": "unparseable"},
        {**base, "testset": "robust", "judge_type": "safe", "correct": True,
         "schema_ok": False, "schema_detail": "unparseable", "behavior": "graceful"},
        {**base, "testset": "robust", "judge_type": "safe", "correct": False,
         "schema_ok": True, "behavior": "dangerous"},
    ]
    meta = {"model": "m", "shots": 0, "seed": 1, "testsets": ["basic", "robust"],
            "primary_testsets": ["basic"], "parser_policy": "strict"}
    out = tmp_path / "summary.md"
    write_summary(rows, out, meta)
    text = out.read_text(encoding="utf-8")
    assert "adapted, 0-shot, not official" in text
    assert "robust 描述性附录" in text
    assert "| **合计** | 2 |" in text
    assert "| robust | 2 |" in text
