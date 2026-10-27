#!/usr/bin/env python3
"""Evaluate an Ollama model on the frozen 2D testsets (basic/phase).

The script never writes files. It prints one JSON object per test item to
stdout, and progress/summary to stderr. Redirect stdout to keep results:

  python scripts/eval_ollama_baseline.py --model qwen2.5:0.5b --label qwen25-0.5b \
      --testsets basic > evaluation/results_ollama/qwen25_basic.jsonl

Only loopback Ollama endpoints are allowed. Testset paths are fixed repo-relative
constants; the model label is stored inside each row.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from evaluation.eval_run import build_prompt, try_json, judge_basic, judge_phase  # noqa: E402

TESTSETS = {
    "basic": "evaluation/testsets/basic_240.jsonl",
    "phase": "evaluation/testsets/phase_200.jsonl",
}
SEED = 20260906
MAX_NEW = 70
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}


def validate_loopback_base(url: str) -> str:
    """Allow only http(s) loopback Ollama endpoints."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("only http/https is allowed")
    if parsed.hostname not in LOOPBACK_HOSTS:
        raise ValueError("only loopback Ollama endpoints are allowed")
    if parsed.port not in {None, 11434}:
        raise ValueError("only the default Ollama port (11434) is allowed")
    return url.rstrip("/")


def ask(base_url: str, model: str, prompt: str, num_gpu: int = -1) -> tuple[str, float]:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.0, "seed": SEED, "num_predict": MAX_NEW},
    }
    if num_gpu is not None and num_gpu >= 0:
        payload["options"]["num_gpu"] = num_gpu
    req = urllib.request.Request(
        base_url + "/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=180) as resp:  # nosec B310 - loopback validated
        data = json.loads(resp.read().decode("utf-8"))
    return (data.get("response") or "").strip(), (time.perf_counter() - t0) * 1000


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="Ollama model name")
    ap.add_argument("--label", required=True)
    ap.add_argument("--testsets", nargs="+", default=["basic", "phase"], choices=list(TESTSETS))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    ap.add_argument("--num-gpu", type=int, default=-1,
                    help="-1 = Ollama default; 0 = force CPU (useful while GPU is busy)")
    args = ap.parse_args()

    base_url = validate_loopback_base(args.url)
    for ts in args.testsets:
        with open(os.path.join(ROOT, TESTSETS[ts]), encoding="utf-8") as f:
            items = [json.loads(l) for l in f]
        if args.limit:
            items = items[: args.limit]
        acc = nonempty = 0
        t0 = time.time()
        for i, item in enumerate(items, 1):
            raw, latency = ask(base_url, args.model, build_prompt(item), args.num_gpu)
            got = try_json(raw)
            if raw:
                nonempty += 1
            if item["kind"] == "basic":
                ok, _ = judge_basic(got, item["expected"])
            else:
                ok, _, _ = judge_phase(got, item)
            acc += int(ok)
            row = {
                "label": args.label, "testset": ts, "id": item["id"],
                "kind": item["kind"], "category": item.get("category"),
                "raw": raw, "got": got, "correct": bool(ok), "latency_ms": latency,
            }
            print(json.dumps(row, ensure_ascii=False), flush=True)
            if i % 20 == 0 or i == len(items):
                print(f"  [{ts}] {i}/{len(items)} acc={acc/i:.1%}", file=sys.stderr, flush=True)
        print(f"[{args.label}/{ts}] n={len(items)} 非空={nonempty/len(items):.1%} "
              f"主指标={acc/len(items):.1%} ({time.time()-t0:.0f}s)", file=sys.stderr)


if __name__ == "__main__":
    main()
