#!/usr/bin/env python3
"""E21 服务器 runner（syc_phi2 / llama-cpp-python 0.3.36 / RTX 4090）。

3 seeds × Q8_0 × 180 行 = 540 条；seed=20261120 逐条复置；B-prime parity 门
（与同族 C-style 配对，|Δtokens|≤2，超差计数并按 10% 上限判定）；
行内判分复用 eval_run.judge_phase/judge_basic；逐样本 JSONL 追加、断点续跑。

用法：
  python run_e21_server.py --smoke 3      # 冒烟（seed 20261027 前 3 行）
  python run_e21_server.py                # 正式 540 条
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

BASE = Path("/home/abc/桌面/syc/syc-quant/e21_run_20261120")
MODEL_DIR = BASE / "models"
SEED_MODELS = {20261027: "v5_s20261027-Q8_0.gguf",
               20261028: "v5_s20261028-Q8_0.gguf",
               20261029: "v5_s20261029-Q8_0.gguf"}
RESULTS = BASE / "results" / "e21_results.jsonl"
RUN_CONFIG = BASE / "run_config.json"
INFERENCE_SEED = 20261120
MAX_TOKENS = 70
TEMPERATURE = 0.1
STOPS = ["<|endoftext|>", "\n###"]
PROMPT_TPL = "### System:\n{system}\n\n### User:\n{user}\n\n### Response:\n"
PARITY_MAX = 2
EXCLUSION_CAP = 0.10


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


BPRIME_VARIANTS = {
    "Rendezvous:": ["Rendezvous:", "Rendezvous pt:", "Rendezvous at:", "Goal:",
                    "Rendezvous point:", "Rdvz:"],
    "Hold point:": ["Hold point:", "Hold:", "Hold pt:", "Station:", "Stationing:",
                    "Hold position:"],
    "Recon zone:": ["Recon zone:", "Recon:", "Zone:", "Recon area:", "Survey zone:",
                    "Recon zone pt:"],
    "Formation:": ["Formation:", "Form:", "Fm:", "Formation set:", "Formation target:",
                   "Arrangement:"],
    "Lateral:": ["Lateral:", "Lat:", "Lateral offset:", "Offset:", "Shift:",
                 "Lateral: move", "Lateral clearance:"],
}


def prepass_repair(conds, tokenize_fn):
    """生成前预检：对 B-prime 行计算与 C-style 的 token 差，超差者按变体表修复。
    返回 (final_systems{key}, exclusions[list], variant_usage Counter)。"""
    c_style = {r["id"].replace("-BP", ""): r for r in conds if r["render"] == "C-style"}
    finals = {}
    exclusions = []
    usage = {}
    import re as _re
    for r in conds:
        if r["render"] != "B-prime":
            continue
        key = (r["id"],)
        ref = c_style[r["id"].replace("-BP", "")]
        ref_toks = tokenize_fn(PROMPT_TPL.format(system=ref["system"], user=ref["user"]))
        prompt = PROMPT_TPL.format(system=r["system"], user=r["user"])
        cur = tokenize_fn(prompt)
        delta = abs(cur - ref_toks)
        if delta <= PARITY_MAX:
            finals[r["id"]] = r["system"]
            continue
        m = _re.match(r"^(Rendezvous|Hold point|Recon zone|Formation|Lateral): (.+)$",
                      r["system"])
        fixed = False
        if m:
            head, rest = m.group(1), m.group(2)
            for var in BPRIME_VARIANTS[head + ":"]:
                cand_sys = var + " " + rest
                cand_toks = tokenize_fn(PROMPT_TPL.format(system=cand_sys,
                                                          user=r["user"]))
                if abs(cand_toks - ref_toks) <= PARITY_MAX:
                    finals[r["id"]] = cand_sys
                    usage[var + " (" + head + ")"] = usage.get(
                        var + " (" + head + ")", 0) + 1
                    fixed = True
                    break
        if not fixed:
            finals[r["id"]] = r["system"]
            exclusions.append({"id": r["id"], "family": r["family"], "delta": delta})
    return finals, exclusions, usage


def main():
    from llama_cpp import Llama
    sys.path.insert(0, "/home/abc/桌面/syc/evaluation")
    sys.path.insert(0, "/home/abc/桌面/syc/src/common")
    from eval_run import judge_basic, judge_phase, try_json

    smoke = 0
    if "--smoke" in sys.argv:
        smoke = int(sys.argv[sys.argv.index("--smoke") + 1])
    (BASE / "results").mkdir(parents=True, exist_ok=True)
    conds = [json.loads(l) for l in (BASE / "e21_conditions_v2_1.jsonl")
             .open(encoding="utf-8") if l.strip()]
    c_style = {r["id"].replace("-BP", ""): r for r in conds if r["render"] == "C-style"}

    model_sha = {str(s): sha256_of(MODEL_DIR / f) for s, f in SEED_MODELS.items() if (MODEL_DIR / f).exists()}
    config = {
        "protocol": "protocol_E21_holdout_families.md v3",
        "frozen_at": "2026-11-20",
        "inference_seed": INFERENCE_SEED,
        "prompt_template": PROMPT_TPL,
        "sampling": {"max_tokens": MAX_TOKENS, "temperature": TEMPERATURE, "stop": STOPS},
        "runtime": {"lib": "llama-cpp-python 0.3.36 (syc_phi2)", "device": "RTX 4090",
                    "n_ctx": 512, "n_gpu_layers": -1},
        "models_server_sha256": model_sha,
        "model_provenance": "Q8_0 于 2026-11-20 从保留的 merged safetensors 再生成"
                            "（11-19 服务器清理删除原 GGUF；llama-quantize 同构建）；"
                            "regen 日志 models/../regen.log",
        "conditions_file": "e21_conditions_v2_1.jsonl",
        "conditions_sha256": sha256_of(BASE / "e21_conditions_v2_1.jsonl"),
        "parity": {"max_abs_delta_tokens": PARITY_MAX, "exclusion_cap": EXCLUSION_CAP},
        "seeds": sorted(SEED_MODELS),
    }
    # ---- B-prime parity 预检 + 构造期修复（协议允许的一次措辞重设计） ----
    llm_pp = Llama(model_path=str(MODEL_DIR / SEED_MODELS[20261027]), n_gpu_layers=-1,
                   n_ctx=512, verbose=False, seed=INFERENCE_SEED)
    finals, excl_list, usage = prepass_repair(
        conds, lambda t: len(llm_pp.tokenize(t.encode("utf-8"), add_bos=False)))
    del llm_pp
    config["parity"]["exclusions"] = excl_list
    config["parity"]["exclusion_count"] = len(excl_list)
    config["parity"]["exclusion_cap_count"] = int(
        len([r for r in conds if r["render"] == "B-prime"]) * EXCLUSION_CAP)
    config["parity"]["variant_usage"] = usage
    RUN_CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[config] frozen; models found:", sorted(model_sha),
          "| B-prime parity exclusions:", len(excl_list),
          "| variants used:", usage, flush=True)

    done = set()
    if RESULTS.exists():
        for line in RESULTS.open(encoding="utf-8"):
            try:
                r = json.loads(line)
                done.add((r["train_seed"], r["id"]))
            except Exception:
                pass

    excl_total = 0
    bprime_total = 0
    for seed in sorted(SEED_MODELS):
        if str(seed) not in model_sha:
            print("[wait]", seed, "model missing; skip")
            continue
        todo = [r for r in conds if (seed, r["id"]) not in done]
        if smoke:
            todo = todo[:smoke]
        if not todo:
            print("[skip]", seed, "all done", flush=True)
            continue
        print("[load] seed", seed, "->", SEED_MODELS[seed], flush=True)
        llm = Llama(model_path=str(MODEL_DIR / SEED_MODELS[seed]), n_gpu_layers=-1,
                    n_ctx=512, verbose=False, seed=INFERENCE_SEED)
        n = 0
        t0 = time.time()
        for r in todo:
            sys_final = finals.get(r["id"], r["system"]) if r["render"] == "B-prime" \
                else r["system"]
            prompt = PROMPT_TPL.format(system=sys_final, user=r["user"])
            ptoks = len(llm.tokenize(prompt.encode("utf-8"), add_bos=False))
            parity_note = ""
            is_bp = r["render"] == "B-prime"
            if is_bp:
                bprime_total += 1
                ref = c_style[r["id"].replace("-BP", "")]
                ref_toks = len(llm.tokenize(PROMPT_TPL.format(
                    system=ref["system"], user=ref["user"]).encode("utf-8"),
                    add_bos=False))
                delta = abs(ptoks - ref_toks)
                if delta > PARITY_MAX:
                    excl_total += 1
                    parity_note = "parity-excluded |delta|=%d" % delta
            try:
                llm.set_seed(INFERENCE_SEED)
            except AttributeError:
                pass
            t1 = time.time()
            out = llm(prompt, max_tokens=MAX_TOKENS, temperature=TEMPERATURE, stop=STOPS)
            raw = out["choices"][0]["text"].strip()
            got = try_json(raw)
            if r["stratum"] == "basic":
                ok, why = judge_basic(got, r["expected"])
                subj = None
            else:
                ok, why, subj = judge_phase(got, r)
            rec = {"id": r["id"], "train_seed": seed, "family": r["family"],
                   "stratum": r["stratum"], "render": r["render"],
                   "phase": r.get("phase_label", ""),
                   "seed": INFERENCE_SEED, "prompt_tokens": ptoks,
                   "parity": parity_note, "primary_ok": bool(ok), "judge_reason": why,
                   "subject_ok": subj, "schema_valid": got is not None,
                   "latency_ms": round((time.time() - t1) * 1000, 1),
                   "raw": raw[:200]}
            with RESULTS.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
            if n % 30 == 0 or n == len(todo):
                rate = n / max(time.time() - t0, 1) * 60
                print("  [%d] %d/%d | %.0f items/min" % (seed, n, len(todo), rate),
                      flush=True)
        del llm
        print("[done]", seed, n, flush=True)
    print("parity: B-prime total %d, excluded %d (cap %d)" % (
        bprime_total, excl_total, int(bprime_total * EXCLUSION_CAP)), flush=True)
    print("ALL DONE ->", str(RESULTS), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
