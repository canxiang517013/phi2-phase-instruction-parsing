#!/usr/bin/env python3
"""E21 in-domain 基线可比性校准（E21-PD-02 附加要求，2026-11-20 裁定）。

用三个再生成 Q8_0 构建、冻结推理配置，重评既有 phase_200（200）+ basic_240（240）。
产出：逐样本 JSONL（seed×suite）+ 汇总 md。此为 drop 计算的同构建基线；
旧 E2 分数（186/175/136 等）仅作历史参照、分列报告，不与本基线混用。
不得依据本基线结果修改 held-out 数据。
"""
import hashlib
import json
import sys
import time
from pathlib import Path

BASE = Path("/home/abc/桌面/syc/syc-quant/e21_run_20261120")
MODEL_DIR = BASE / "models"
TS_SERVER = Path("/home/abc/桌面/syc/evaluation/testsets")
SEED_MODELS = {20261027: "v5_s20261027-Q8_0.gguf",
               20261028: "v5_s20261028-Q8_0.gguf",
               20261029: "v5_s20261029-Q8_0.gguf"}
INFERENCE_SEED = 20261120
MAX_TOKENS = 70
TEMPERATURE = 0.1
STOPS = ["<|endoftext|>", "\n###"]
PROMPT_TPL = "### System:\n{system}\n\n### User:\n{user}\n\n### Response:\n"
OUT = BASE / "indomain_baseline"


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(p):
    rows = []
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main():
    from llama_cpp import Llama
    sys.path.insert(0, "/home/abc/桌面/syc/evaluation")
    sys.path.insert(0, "/home/abc/桌面/syc/src/common")
    from eval_run import judge_basic, judge_phase, try_json
    OUT.mkdir(parents=True, exist_ok=True)
    suites = {"phase": read_jsonl(TS_SERVER / "phase_200.jsonl"),
              "basic": read_jsonl(TS_SERVER / "basic_240.jsonl")}
    suite_files = {"phase": "phase_200.jsonl", "basic": "basic_240.jsonl"}

    model_sha = {str(s): sha256_of(MODEL_DIR / f) for s, f in SEED_MODELS.items()}
    config = {"purpose": "E21-PD-02 in-domain baseline recalibration（同构建基线；"
                         "旧 E2 分数为历史参照分列）",
              "frozen_at": "2026-11-20", "inference_seed": INFERENCE_SEED,
              "prompt_template": PROMPT_TPL,
              "sampling": {"max_tokens": MAX_TOKENS, "temperature": TEMPERATURE,
                           "stop": STOPS},
              "runtime": {"lib": "llama-cpp-python 0.3.36 (syc_phi2)",
                          "device": "RTX 4090", "n_ctx": 512, "n_gpu_layers": -1},
              "models_server_sha256": model_sha,
              "suites": {k: {"n": len(v), "sha256": sha256_of(TS_SERVER / suite_files[k])}
                         for k, v in suites.items()},
              "seeds": sorted(SEED_MODELS)}
    (OUT / "run_config_indomain.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[config] frozen", flush=True)

    summary_lines = ["# E21 in-domain 基线（三个再生成 Q8_0 构建 × phase_200/basic_240）", "",
                     "- 推理：seed=20261120、max_tokens=70、temp=0.1、同 stop、n_ctx=512、"
                     "llama-cpp-python 0.3.36 / 4090（与 held-out 正式评测同配置）",
                     "- 用途：drop = Acc(in-domain, 同构建) − Acc(held-out, 同构建) 的基线臂；"
                     "旧 E2 分数为历史参照、分列", "",
                     "| train_seed | suite | n | primary/exact 正确 | % |", "|---|---|---|---|---|"]
    summary_data = []
    for seed in sorted(SEED_MODELS):
        print("[load] seed", seed, flush=True)
        llm = Llama(model_path=str(MODEL_DIR / SEED_MODELS[seed]), n_gpu_layers=-1,
                    n_ctx=512, verbose=False, seed=INFERENCE_SEED)
        for suite, items in suites.items():
            res_path = OUT / ("indomain_%d_%s_results.jsonl" % (seed, suite))
            n_ok = 0
            n = 0
            t0 = time.time()
            for item in items:
                prompt = PROMPT_TPL.format(system=item["system"], user=item["user"])
                try:
                    llm.set_seed(INFERENCE_SEED)
                except AttributeError:
                    pass
                out = llm(prompt, max_tokens=MAX_TOKENS, temperature=TEMPERATURE,
                          stop=STOPS)
                raw = out["choices"][0]["text"].strip()
                got = try_json(raw)
                if suite == "basic":
                    ok, why = judge_basic(got, item["expected"])
                    subj = None
                else:
                    ok, why, subj = judge_phase(got, item)
                n += 1
                n_ok += 1 if ok else 0
                rec = {"train_seed": seed, "suite": suite, "id": item["id"],
                       "category": item.get("category"), "correct": bool(ok),
                       "judge_reason": why, "subject_ok": subj,
                       "latency_ms": round((time.time() - t1 if (t1 := time.perf_counter())
                                            else 0), 1),
                       "raw": raw[:160]}
                with res_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            rate = n_ok / max(n, 1) * 100
            mins = (time.time() - t0) / 60
            summary_lines.append("| %d | %s | %d | %d | %.1f |" % (seed, suite, n, n_ok, rate))
            summary_data.append({"train_seed": seed, "suite": suite, "n": n,
                                 "correct": n_ok, "rate": round(rate, 2),
                                 "minutes": round(mins, 1)})
            print("  [%d/%s] %d/%d = %.1f%% (%.1f min)" % (seed, suite, n_ok, n, rate, mins),
                  flush=True)
        del llm
    summary_lines += ["", "## 与旧 E2 历史参照（分列，不混用）", "",
                      "- 旧 E2（已删原构建，unfixed 采样）：phase Q8_0 三 seed 186/175/136 (200)",
                      "- 本基线（再生成构建，fixed seed）：见上表——差异含构建再生成与采样条件两重因素，"
                      "解释时如实分列"]
    (OUT / "indomain_baseline_summary.md").write_text("\n".join(summary_lines) + "\n",
                                                      encoding="utf-8")
    (OUT / "indomain_baseline_summary.json").write_text(
        json.dumps(summary_data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ALL DONE ->", str(OUT), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
