#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the official LMUCS Qwen2.5-0.5B Q4_0 model on our 2D test sets.

Outputs are explicitly adapted (3-shot, not official).  The default run is
basic + phase; `--include-robust` appends the 160 robust items as a
descriptive-only appendix.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.evaluation.lmucs_adapter import (  # noqa: E402
    FORMAT_SCHEMA,
    PARSER_POLICY,
    SCHEMA_HINT,
    build_messages,
    evaluate_item,
    extract_json,
    load_testsets,
    normalize,
    select_shots,
    sha256_text,
    write_summary,
)


def validate_loopback(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("only http/https is allowed")
    if parsed.hostname not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("only loopback Ollama endpoints are allowed")
    if parsed.port not in {None, 11434}:
        raise ValueError("only the default Ollama port (11434) is allowed")
    return url.rstrip("/")


def _request(url: str, payload: Dict[str, Any], timeout: float = 180.0) -> Dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # nosec B310 - loopback
        return json.loads(resp.read().decode("utf-8"))


def list_models(base_url: str) -> List[str]:
    with urllib.request.urlopen(base_url + "/api/tags", timeout=30) as resp:  # nosec B310
        data = json.loads(resp.read().decode("utf-8"))
    return [str(m.get("name", "")) for m in data.get("models", [])]


def model_digest(base_url: str, model: str) -> str | None:
    with urllib.request.urlopen(base_url + "/api/tags", timeout=30) as resp:  # nosec B310
        data = json.loads(resp.read().decode("utf-8"))
    for entry in data.get("models", []):
        if str(entry.get("name", "")) == model:
            return entry.get("digest")
    return None


def file_sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ask_chat(
    base_url: str,
    model: str,
    messages: Sequence[Dict[str, str]],
    seed: int,
    temperature: float,
    num_predict: int,
) -> Tuple[str, float, Dict[str, Any]]:
    payload = {
        "model": model,
        "messages": list(messages),
        "stream": False,
        "format": FORMAT_SCHEMA,
        "options": {
            "temperature": float(temperature),
            "seed": int(seed),
            "num_predict": int(num_predict),
            "top_p": 0.9,
        },
    }
    t0 = time.perf_counter()
    data = _request(base_url + "/api/chat", payload)
    latency_ms = (time.perf_counter() - t0) * 1000.0
    message = data.get("message") or {}
    content = message.get("content") or ""
    meta = {
        k: data.get(k)
        for k in ("model", "created_at", "done", "total_duration", "eval_count",
                  "prompt_eval_count")
    }
    return str(content), latency_ms, meta


def git_state() -> Dict[str, Any]:
    try:
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
            stderr=subprocess.DEVNULL).strip()
        dirty = bool(subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT, text=True,
            stderr=subprocess.DEVNULL).strip())
        return {"commit": commit, "dirty": dirty}
    except Exception:
        return {"commit": None, "dirty": None}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen2.5_0.5b_drone_q4:latest")
    parser.add_argument("--testsets", nargs="+", default=["basic", "phase"],
                        choices=["basic", "phase", "robust"])
    parser.add_argument("--shots", type=int, default=3, choices=[0, 3])
    parser.add_argument("--limit", type=int, default=0,
                        help="Per-testset item limit (0 = all); use 10 for a 20-item smoke")
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--url", default="http://127.0.0.1:11434")
    parser.add_argument("--seed", type=int, default=20261103)
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--num-predict", type=int, default=96)
    parser.add_argument("--dataset", default=str(ROOT / "datasets" / "dataset_phased_v5.jsonl"))
    parser.add_argument("--include-robust", action="store_true")
    parser.add_argument("--skip-preflight", action="store_true")
    args = parser.parse_args()

    base_url = validate_loopback(args.url)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    testsets = list(args.testsets)
    if args.include_robust and "robust" not in testsets:
        testsets.append("robust")
    primary = [t for t in testsets if t != "robust"]
    items = load_testsets(testsets)
    if args.limit > 0:
        items = [x for t in testsets
                 for x in [i for i in items if i["testset"] == t][: args.limit]]

    shots: List[Dict[str, Any]] = []
    if args.shots:
        shots = select_shots(args.dataset, items, args.shots)
        if len(shots) < args.shots:
            print(f"WARNING: only {len(shots)} non-overlapping shots found; "
                  f"running with {len(shots)}", file=sys.stderr)

    if not args.skip_preflight:
        models = list_models(base_url)
        if args.model not in models:
            raise SystemExit(
                f"model {args.model!r} not found in /api/tags; available: {models[:10]}"
            )
        ask_chat(base_url, args.model, [{"role": "user", "content": "Return {}"}],
                 args.seed, args.temperature, 8)

    modelfile = ROOT / "external" / "LMUCS" / "model" / "qwen2_5-0_5b_drone_q4" / "Modelfile_q4"
    meta = {
        "label": "lmucs_adapted",
        "model": args.model,
        "model_digest": model_digest(base_url, args.model),
        "modelfile": str(modelfile.relative_to(ROOT)),
        "template_hash": file_sha256(modelfile),
        "url": base_url,
        "testsets": testsets,
        "primary_testsets": primary,
        "n_items": len(items),
        "shots": len(shots),
        "shot_records": shots,
        "seed": args.seed,
        "temperature": args.temperature,
        "num_predict": args.num_predict,
        "top_p": 0.9,
        "parser_policy": PARSER_POLICY,
        "schema_hint": SCHEMA_HINT,
        "decoding": "ollama_format_json_schema",
        "format_schema_hash": sha256_text(
            json.dumps(FORMAT_SCHEMA, ensure_ascii=False, sort_keys=True)),
        "created_at": dt.datetime.now().isoformat(timespec="seconds"),
        "git": git_state(),
    }
    (out_dir / "run_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    rows: List[Dict[str, Any]] = []
    out_jsonl = out_dir / "results.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as fh:
        for idx, item in enumerate(items, 1):
            messages = build_messages(item, shots)
            raw, latency_ms, call_meta = ask_chat(
                base_url, args.model, messages, args.seed,
                args.temperature, args.num_predict)
            parsed = normalize(extract_json(raw))
            judged = evaluate_item(item, parsed)
            row = {
                "id": item["id"],
                "testset": item["testset"],
                "kind": item.get("kind"),
                "category": item.get("category"),
                "split": item.get("split"),
                "judge_type": item.get("judge", {}).get("type"),
                "correct": judged["correct"],
                "reason": judged["reason"],
                "subject_ok": judged["subject_ok"],
                "behavior": judged["behavior"],
                "schema_ok": judged["schema_ok"],
                "envelope_ok": judged["envelope_ok"],
                "schema_detail": judged["schema_detail"],
                "field_acc": judged["field_acc"],
                "latency_ms": round(latency_ms, 1),
                "user": item.get("user"),
                "expected": item.get("expected"),
                "got": raw,
                "raw": raw,
                "parsed": parsed,
                "model": args.model,
                "prompt_hash": sha256_text(json.dumps(messages, ensure_ascii=False,
                                                       sort_keys=True)),
                "shot_ids": [f"{Path(args.dataset).name}:{s['line']}" for s in shots],
                "ollama": call_meta,
            }
            rows.append(row)
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            if idx % 10 == 0 or idx == len(items):
                print(f"[{idx}/{len(items)}] {item['testset']} {item['id']} "
                      f"correct={judged['correct']} schema={judged['schema_ok']}",
                      file=sys.stderr)

    write_summary(rows, out_dir / "summary.md", meta)
    print(f"wrote {out_jsonl}")
    print(f"wrote {out_dir / 'summary.md'}")


if __name__ == "__main__":
    main()
