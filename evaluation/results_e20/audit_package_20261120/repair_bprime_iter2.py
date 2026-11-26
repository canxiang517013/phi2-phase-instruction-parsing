#!/usr/bin/env python3
"""E20 B-prime parity 迭代 2（协议允许的一次重设计）：OBSTACLE 族措辞变体构造期选型。

对 |Δtokens|>2 的 B-prime 条目，按预注册变体表逐个尝试（与 C-replay 同模型 tokenizer），
选第一个 |Δ|<=2 的措辞；输出 e20_conditions_bprime_v2.jsonl 与修复报告；随后重生成
B-prime 全部条目（两构建）到 e20_results_bprime_v2.jsonl（断点续跑）。原 iter1 产物保留。
"""
import json
import sys
from pathlib import Path

BASE = Path("/home/abc/桌面/syc/syc-quant/e20_models_20261119")
V1_RESULTS = BASE / "results" / "e20_results.jsonl"
V2_RESULTS = BASE / "results" / "e20_results_bprime_v2.jsonl"
V2_COND = BASE / "e20_conditions_bprime_v2.jsonl"
INFERENCE_SEED = 20261120
MAX_TOKENS = 70
TEMPERATURE = 0.1
STOPS = ["<|endoftext|>", "\n###"]
PROMPT_TPL = "### System:\n{system}\n\n### User:\n{user}\n\n### Response:\n"

VARIANTS = [
    "Lateral: {dir} {n}.",
    "Lat: {dir} {n}.",
    "Offset: {dir} {n}.",
    "Shift: {dir} {n}.",
    "Lateral offset: {dir} {n}.",
    "Avoid {dir}: {n}.",
    "Clear by {n} m {dir}.",
    "Clear {dir} by {n} m.",
]


def main():
    from llama_cpp import Llama
    conds = [json.loads(l) for l in (BASE / "e20_conditions.jsonl").open(encoding="utf-8")
             if l.strip()]
    bprime = [c for c in conds if c["condition"] == "B-prime"]
    cref = {c["base_case"]: c for c in conds if c["condition"] == "C-replay"}

    llm = Llama(model_path=str(BASE / "phi2-v5-q8_0.gguf"), n_gpu_layers=-1, n_ctx=512,
                verbose=False, seed=INFERENCE_SEED)

    def ntok(text):
        return len(llm.tokenize(text.encode("utf-8"), add_bos=False))

    v2_conds = []
    repair_log = []
    for it in bprime:
        ref = cref[it["base_case"]]
        ref_toks = ntok(PROMPT_TPL.format(system=ref["system"], user=it["user"]))
        prompt = PROMPT_TPL.format(system=it["system"], user=it["user"])
        cur = ntok(prompt)
        new_system = it["system"]
        alias = it.get("alias", "")
        if abs(cur - ref_toks) > 2:
            m = None
            import re
            m = re.match(r"^Lateral: (\w+) (\d+)\.$", it["system"])
            if m is None:
                m = re.match(r"^Lat: (\w+) (\d+)\.$", it["system"])
            if m is None:
                m = re.match(r"^Offset: (\w+) (\d+)\.$", it["system"])
            if m is None:
                m = re.match(r"^Shift: (\w+) (\d+)\.$", it["system"])
            fixed = False
            if m is not None:
                d, n = m.group(1), int(m.group(2))
                for var in VARIANTS:
                    cand_sys = var.format(dir=d, n=n) + " " + (
                        it["system"].split(". ", 1)[1] if ". " in it["system"] else "")
                    cand_prompt = PROMPT_TPL.format(system=cand_sys, user=it["user"])
                    cand_toks = ntok(cand_prompt)
                    if abs(cand_toks - ref_toks) <= 2:
                        new_system = cand_sys
                        alias = "iter2 variant: " + var + " |delta|=%d" % abs(cand_toks - ref_toks)
                        fixed = True
                        break
            if not fixed:
                alias = (alias + " | UNFIXED |delta|=%d" % abs(cur - ref_toks)).strip()
        v2_conds.append(dict(it, system=new_system, alias=alias,
                             token_counts={"final": None}))
        repair_log.append({"id": it["id"], "alias": alias})
    with V2_COND.open("w", encoding="utf-8") as f:
        for r in v2_conds:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    done = set()
    if V2_RESULTS.exists():
        for line in V2_RESULTS.open(encoding="utf-8"):
            try:
                r = json.loads(line)
                done.add((r["build"], r["id"]))
            except Exception:
                pass
    for build in ("q8_0", "q6_k"):
        if build == "q6_k":
            del llm
            llm = Llama(model_path=str(BASE / "phi2-v5-q6_k.gguf"), n_gpu_layers=-1,
                        n_ctx=512, verbose=False, seed=INFERENCE_SEED)
        n = 0
        for it in v2_conds:
            if (build, it["id"]) in done:
                continue
            llm.set_seed(INFERENCE_SEED)
            prompt = PROMPT_TPL.format(system=it["system"], user=it["user"])
            ptoks = ntok(prompt)
            t0 = __import__("time").time()
            out = llm(prompt, max_tokens=MAX_TOKENS, temperature=TEMPERATURE, stop=STOPS)
            rec = {"id": it["id"], "condition": "B-prime", "build": build,
                   "base_case": it["base_case"], "seed": INFERENCE_SEED,
                   "seed_mode": "set_seed", "prompt_tokens": ptoks,
                   "alias": it.get("alias", ""),
                   "latency_ms": round((__import__("time").time() - t0) * 1000, 1),
                   "raw": out["choices"][0]["text"].strip(),
                   "gen_tokens": (out.get("usage") or {}).get("completion_tokens")}
            with V2_RESULTS.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
        print("[gen]", build, "new:", n, flush=True)
    over = 0
    for it in v2_conds:
        pass
    print("REPAIR DONE ->", str(V2_COND))
    print("RESULTS ->", str(V2_RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
