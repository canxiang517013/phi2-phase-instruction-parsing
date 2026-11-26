#!/usr/bin/env python3
"""E20 服务器版 runner（syc_phi2 / llama-cpp-python 0.3.36 / RTX 4090）。

与本地 run_e20.py 同一协议口径：seed=20261120、max_tokens=70、temp=0.1、同 stop、
同 prompt 模板、parity 门（B-prime vs C-replay |Δ|<=2 + 别名修复 + 10% 上限）。
先写冻结 run_config（含服务器端模型 SHA256）再生成；逐样本 JSONL 追加、断点续跑。
构建顺序 q8_0（主构建）→ q6_k；q8 先完成即先产出可分析的 320 条。
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

BASE = Path("/home/abc/桌面/syc/syc-quant/e20_models_20261119")
MODELS = {"q8_0": BASE / "phi2-v5-q8_0.gguf", "q6_k": BASE / "phi2-v5-q6_k.gguf"}
MODEL_SHA_EXPECT = {
    "q8_0": "bddccd6493cd7b6d11a9597e1364ed6d76f0d993de1dc41c2de8149f2dc6a4e0",
    "q6_k": "5c167f40ff942123f912df985c5be75ba278b2c2ac80ac1bbe6cbf86b1161090",
}
OUT_DIR = BASE / "results"
RESULTS = OUT_DIR / "e20_results.jsonl"
RUN_CONFIG = OUT_DIR / "run_config.json"
INFERENCE_SEED = 20261120
MAX_TOKENS = 70
TEMPERATURE = 0.1
STOPS = ["<|endoftext|>", "\n###"]
PROMPT_TPL = "### System:\n{system}\n\n### User:\n{user}\n\n### Response:\n"
CONDITION_ORDER = ["C-replay", "B-prime", "D-prime", "E-prime"]
PRIMARY_BUILD = "q8_0"


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    from llama_cpp import Llama
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from gen_e20_conditions import ALIAS

    smoke = 0
    if "--smoke" in sys.argv:
        smoke = int(sys.argv[sys.argv.index("--smoke") + 1])
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    conditions = []
    with (BASE / "e20_conditions.jsonl").open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                conditions.append(json.loads(line))
    by_cond = {c: [x for x in conditions if x["condition"] == c] for c in CONDITION_ORDER}
    cref = {x["base_case"]: x for x in by_cond["C-replay"]}

    server_sha = {b: sha256_of(MODELS[b]) for b in MODELS if MODELS[b].exists()}
    hash_ok = all(server_sha.get(b) == MODEL_SHA_EXPECT[b] for b in server_sha)
    config = {
        "protocol": "protocol_E20_ablation.md v3",
        "runtime_note": "迁移自本地 b10218-CPU 部分运行（119 条已隔离废弃）；"
                        "正式 640 条全部在本服务器运行时下产生",
        "frozen_at": "2026-11-19",
        "inference_seed": INFERENCE_SEED,
        "prompt_template": PROMPT_TPL,
        "sampling": {"max_tokens": MAX_TOKENS, "temperature": TEMPERATURE, "stop": STOPS},
        "runtime": {"lib": "llama-cpp-python 0.3.36 (syc_phi2)", "device": "RTX 4090",
                    "n_ctx": 512, "n_gpu_layers": -1},
        "primary_build": PRIMARY_BUILD,
        "models_server_sha256": server_sha,
        "server_sha_matches_f_drive": hash_ok,
        "conditions_sha256": sha256_of(BASE / "e20_conditions.jsonl"),
    }
    RUN_CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[config] frozen; server sha match:", hash_ok, flush=True)

    done = set()
    if RESULTS.exists():
        with RESULTS.open(encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    done.add((r["build"], r["id"]))
                except Exception:
                    continue

    for build in ("q8_0", "q6_k"):
        if build not in server_sha:
            print("[wait]", build, "model not uploaded yet; skip this round")
            continue
        todo = []
        for cond in CONDITION_ORDER:
            items = by_cond[cond]
            if smoke:
                items = items[:smoke]
            for it in items:
                if (build, it["id"]) not in done:
                    todo.append((cond, it))
        if not todo:
            print("[skip]", build, "all done", flush=True)
            continue
        print("[load]", build, "->", str(MODELS[build]), flush=True)
        llm = Llama(model_path=str(MODELS[build]), n_gpu_layers=-1, n_ctx=512, verbose=False,
                    seed=INFERENCE_SEED)
        seed_mode = "init"
        n_done = 0
        t_start = time.time()
        for cond, it in todo:
            prompt = PROMPT_TPL.format(system=it["system"], user=it["user"])
            ptoks = len(llm.tokenize(prompt.encode("utf-8"), add_bos=False))
            alias_note = ""
            if it["condition"] == "B-prime":
                ref = cref[it["base_case"]]
                ref_toks = len(llm.tokenize(PROMPT_TPL.format(
                    system=ref["system"], user=ref["user"]).encode("utf-8"), add_bos=False))
                delta = abs(ptoks - ref_toks)
                if delta > 2:
                    for key in ALIAS:
                        if it["system"].startswith(key):
                            for alt in ALIAS[key]:
                                it = dict(it, system=alt + it["system"][len(key):])
                                alias_note = key + " -> " + alt + " |delta|=%d" % delta
                                break
                    if alias_note:
                        prompt = PROMPT_TPL.format(system=it["system"], user=it["user"])
                        ptoks = len(llm.tokenize(prompt.encode("utf-8"), add_bos=False))
            try:
                llm.set_seed(INFERENCE_SEED)
                seed_mode = "set_seed"
            except AttributeError:
                pass
            t0 = time.time()
            out = llm(prompt, max_tokens=MAX_TOKENS, temperature=TEMPERATURE, stop=STOPS)
            rec = {"id": it["id"], "condition": it["condition"], "build": build,
                   "base_case": it["base_case"], "seed": INFERENCE_SEED,
                   "seed_mode": seed_mode, "prompt_tokens": ptoks, "alias": alias_note,
                   "latency_ms": round((time.time() - t0) * 1000, 1),
                   "raw": out["choices"][0]["text"].strip(),
                   "gen_tokens": (out.get("usage") or {}).get("completion_tokens")}
            with RESULTS.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n_done += 1
            if n_done % 20 == 0 or n_done == len(todo):
                rate = n_done / max(time.time() - t_start, 1) * 60
                print("  [%s/%s] %d/%d done | %.1f items/min" %
                      (build, cond, n_done, len(todo), rate), flush=True)
        del llm
        print("[done]", build, n_done, flush=True)
    print("ALL DONE ->", str(RESULTS), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
