#!/usr/bin/env python3
"""E21-PD-01/PD-02 运行前审计检查（服务器端，只读模型推理）。

Part 1（PD-01）：60 条 B-prime 全量 parity 预检表——逐条 tokens(C)/tokens(B′ 原样)/
  Δ原样/变体选型/Δ修复后/是否排除；输出 CSV + MD。
Part 2（PD-02）：3 个再生成 Q8_0 构建 × phase_200 前 30 条固定历史输入的回归检查——
  记录模型 SHA256、逐条输出、与归档逐样本 correct 的判定一致率、聚合率对比。

用法：python e21_preaudit_checks.py
"""
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

BASE = Path("/home/abc/桌面/syc/syc-quant/e21_run_20261120")
PKG = Path("/home/abc/桌面/syc/syc-quant/quant3seeds_20261028_v2/server_pkg_quant3seeds_20261028")
MODEL_DIR = BASE / "models"
ARCH = Path("/home/abc/桌面/syc/syc-quant/quant3seeds_20261028_v2/server_pkg_quant3seeds_20261028/evaluation/results_v2")
SEED_MODELS = {20261027: "v5_s20261027-Q8_0.gguf",
               20261028: "v5_s20261028-Q8_0.gguf",
               20261029: "v5_s20261029-Q8_0.gguf"}
INFERENCE_SEED = 20261120
MAX_TOKENS = 70
TEMPERATURE = 0.1
STOPS = ["<|endoftext|>", "\n###"]
PROMPT_TPL = "### System:\n{system}\n\n### User:\n{user}\n\n### Response:\n"
OUT = BASE / "preaudit"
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
    import re as _re
    from llama_cpp import Llama
    sys.path.insert(0, "/home/abc/桌面/syc/evaluation")
    sys.path.insert(0, "/home/abc/桌面/syc/src/common")
    from eval_run import judge_basic, judge_phase, try_json
    OUT.mkdir(parents=True, exist_ok=True)
    conds = read_jsonl(BASE / "e21_conditions_v2_1.jsonl")
    c_style = {r["id"].replace("-BP", ""): r for r in conds if r["render"] == "C-style"}
    bp = [r for r in conds if r["render"] == "B-prime"]

    def ntok(text, llm):
        return len(llm.tokenize(text.encode("utf-8"), add_bos=False))

    # ---- Part 1: PD-01 parity 全量预检表 ----
    llm = Llama(model_path=str(MODEL_DIR / SEED_MODELS[20261027]), n_gpu_layers=-1,
                n_ctx=512, verbose=False, seed=INFERENCE_SEED)
    table = []
    usage = collections.Counter()
    for r in bp:
        ref = c_style[r["id"].replace("-BP", "")]
        t_c = ntok(PROMPT_TPL.format(system=ref["system"], user=ref["user"]), llm)
        t_b0 = ntok(PROMPT_TPL.format(system=r["system"], user=r["user"]), llm)
        d0 = abs(t_b0 - t_c)
        variant, t_b1 = "", t_b0
        d1 = d0
        if d0 > 2:
            m = _re.match(r"^(Rendezvous|Hold point|Recon zone|Formation|Lateral): (.+)$",
                          r["system"])
            if m:
                head, rest = m.group(1), m.group(2)
                for var in BPRIME_VARIANTS[head + ":"]:
                    cand = var + " " + rest
                    t_cand = ntok(PROMPT_TPL.format(system=cand, user=r["user"]), llm)
                    if abs(t_cand - t_c) <= 2:
                        variant, t_b1 = var, t_cand
                        d1 = abs(t_b1 - t_c)
                        usage[variant + " (" + head + ")"] += 1
                        break
        excluded = d1 > 2
        table.append({"id": r["id"], "family": r["family"], "phase": r["phase_label"],
                      "tokens_c": t_c, "tokens_b_orig": t_b0, "delta_orig": d0,
                      "variant_used": variant, "tokens_b_final": t_b1,
                      "delta_final": d1, "excluded": excluded})
    del llm
    cond_sha = sha256_of(BASE / "e21_conditions_v2_1.jsonl")
    with (OUT / "pd01_parity_table_v2_1_final.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
        w.writeheader()
        w.writerows(table)
    n_exc = sum(1 for t in table if t["excluded"])
    fam_cnt = collections.Counter(t["family"] for t in table if t["excluded"])
    pd1_lines = [
        "# E21-PD-01：60 条 B-prime parity 全量预检表", "",
        "- 原始超差（|Δ|>2）：%d/60；构造期变体修复后仍超差（排除）：%d/60（%.0f%%，上限 10%%）"
        % (sum(1 for t in table if t["delta_orig"] > 2), n_exc, n_exc / 60 * 100),
        "- 排除分族：%s" % json.dumps(dict(fam_cnt), ensure_ascii=False),
        "- 变体使用：%s" % json.dumps(usage, ensure_ascii=False),
        "- 全部 60 条仍参与 C-style 绝对泛化分析；排除的 %d 条不进入严格 C/B′ 等长配对推断" % n_exc,
        "- conditions SHA256（v2.1 冻结件）：%s" % cond_sha,
        "", "## 逐条", "",
        "| id | family | tokens(C) | tokens(B′原) | Δ原 | 变体 | tokens(B′终) | Δ终 | 排除 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for t in table:
        pd1_lines.append("| %s | %s | %d | %d | %d | %s | %d | %d | %s |" % (
            t["id"], t["family"], t["tokens_c"], t["tokens_b_orig"], t["delta_orig"],
            t["variant_used"] or "-", t["tokens_b_final"], t["delta_final"],
            "Y" if t["excluded"] else "N"))
    (OUT / "pd01_parity_table_v2_1_final.md").write_text("\n".join(pd1_lines) + "\n",
                                                         encoding="utf-8")
    print("[PD-01] exclusions:", n_exc, "| families:", dict(fam_cnt), flush=True)

    # ---- Part 2: PD-02 三新构建回归检查（phase_200 前 30 条固定历史输入） ----
    arch_spec = {r["id"]: r for r in read_jsonl(
        Path("/home/abc/桌面/syc/evaluation/testsets/phase_200.jsonl"))}
    reg_rows = []
    summary = []
    for seed in sorted(SEED_MODELS):
        mpath = MODEL_DIR / SEED_MODELS[seed]
        sha = sha256_of(mpath)
        arch = read_jsonl(ARCH / ("v5_s%d-Q8_0_phase_results.jsonl" % seed))
        arch_map = {r["id"]: r for r in arch}
        llm = Llama(model_path=str(mpath), n_gpu_layers=-1, n_ctx=512, verbose=False,
                    seed=INFERENCE_SEED)
        n_ok_new = 0
        n_agree = 0
        items = arch[:30]
        for r in items:
            item = arch_spec[r["id"]]
            prompt = PROMPT_TPL.format(system=item["system"], user=item["user"])
            try:
                llm.set_seed(INFERENCE_SEED)
            except AttributeError:
                pass
            out = llm(prompt, max_tokens=MAX_TOKENS, temperature=TEMPERATURE, stop=STOPS)
            raw = out["choices"][0]["text"].strip()
            got = try_json(raw)
            ok, why, _s = judge_phase(got, item)
            agree = (bool(ok) == bool(r["correct"]))
            n_agree += 1 if agree else 0
            n_ok_new += 1 if ok else 0
            reg_rows.append({"seed": seed, "id": r["id"], "archived_correct": r["correct"],
                             "new_ok": bool(ok), "agree": agree, "archived_reason": r["reason"],
                             "new_reason": why, "raw": raw[:160]})
        del llm
        arch30 = sum(1 for r in items if r["correct"])
        summary.append({"seed": seed, "model_sha256_16": sha[:16],
                        "quantizer": "llama-quantize (retained build), from retained merged safetensors",
                        "n": 30, "new_primary_ok": n_ok_new,
                        "archived_correct_in_30": arch30,
                        "agreement_with_archived_judgement": n_agree})
        print("[PD-02] seed", seed, "new ok", n_ok_new, "/30 | archived-in-30",
              arch30, "| agree", n_agree, flush=True)
    with (OUT / "pd02_regression.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(reg_rows[0].keys()))
        w.writeheader()
        w.writerows(reg_rows)
    pd2_lines = [
        "# E21-PD-02：三个再生成 Q8_0 构建 × 30 条固定历史输入回归检查", "",
        "- 输入：phase_200 前 30 条（固定历史输入，三 seed 同一子集）；推理 seed=20261120",
        "- 构建：保留 merged safetensors → 保留 llama-quantize → Q8_0（再生成，见 regen.log）",
        "- 对账基准：归档逐样本 correct（10-27 原构建产物，unfixed 采样条件）",
        "- 判读：逐条判定一致率与聚合率差异如实报告；本检查不等于与已删原构建的逐字节比对", "",
        "| seed | model SHA256-16 | 新构建 30 条 primary_ok | 归档 30 条 correct | 逐条判定一致 |",
        "|---|---|---|---|---|",
    ]
    for s in summary:
        pd2_lines.append("| %d | %s | %d | %d | %d |" % (
            s["seed"], s["model_sha256_16"], s["new_primary_ok"],
            s["archived_correct_in_30"], s["agreement_with_archived_judgement"]))
    (OUT / "pd02_regression.md").write_text("\n".join(pd2_lines) + "\n", encoding="utf-8")
    print("WROTE preaudit files ->", str(OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
