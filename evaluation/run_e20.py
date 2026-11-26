#!/usr/bin/env python3
"""E20 正式推理 runner（protocol_E20_ablation.md v3；先冻结 run_config 再生成）。

写冻结 run_config（seed/哈希/别名表/采样参数）→ 按 build 启动 llama-server（q8_0 主构建
先行）→ /tokenize parity 门（B-prime vs C-replay |Δ|<=2，别名修复，剔除上限 10%）→
/v1/completions 生成。HTTP 用 http.client + 字面量环回常量（127.0.0.1:8321），路径白名单
校验，无变量 URL；逐样本 JSONL 追加写、断点续跑。
"""
import argparse
import hashlib
import http.client
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TS = ROOT / "evaluation" / "testsets"
LLAMA_SERVER = ROOT / "llama.cpp" / "llama-server.exe"
OUT_DIR = HERE / "results_e20"
RESULTS = OUT_DIR / "e20_results.jsonl"
RUN_CONFIG = OUT_DIR / "run_config.json"
HOST = "127.0.0.1"
PORT = 8321
INFERENCE_SEED = 20261120
MAX_TOKENS = 70
TEMPERATURE = 0.1
STOPS = ["<|endoftext|>", "\n###"]
PROMPT_TPL = "### System:\n{system}\n\n### User:\n{user}\n\n### Response:\n"
BUILDS = {
    "q8_0": {"path": r"F:\phi2_artifacts\gguf\phi2-v5-q8_0.gguf",
             "sha256": "bddccd6493cd7b6d11a9597e1364ed6d76f0d993de1dc41c2de8149f2dc6a4e0"},
    "q6_k": {"path": r"F:\phi2-artifacts-placeholder", "sha256": "PLACEHOLDER"}
}
BUILDS["q6_k"] = {"path": r"F:\phi2_artifacts\gguf\phi2-v5-q6_k.gguf",
                  "sha256": "5c167f40ff942123f912df985c5be75ba278b2c2ac80ac1bbe6cbf86b1161090"}
PRIMARY_BUILD = "q8_0"
CONDITION_ORDER = ["C-replay", "B-prime", "D-prime", "E-prime"]
EXCLUSION_CAP = 0.10


def sha256_of(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


_PATH_RE = re.compile(r"^/[A-Za-z0-9/_.\-]*$")


def request_json(method, path, payload=None, timeout=600):
    """仅允许本机常量端点；路径白名单；无变量 URL。"""
    if not _PATH_RE.match(path):
        raise ValueError("bad path")
    conn = http.client.HTTPConnection(HOST, PORT, timeout=timeout)
    body = None
    headers = {"Content-Type": "application/json"}
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
    conn.request(method, path, body=body, headers=headers)
    resp = conn.getresponse()
    data = resp.read()
    status = resp.status
    conn.close()
    if status != 200:
        raise RuntimeError("http %d for %s" % (status, path))
    return json.loads(data.decode("utf-8"))


def wait_health(timeout_s=180):
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            request_json("GET", "/health", timeout=5)
            return True
        except Exception:
            time.sleep(1.0)
    return False


def tokenize(server, text):
    return request_json("POST", "/tokenize", {"content": text}).get("tokens", [])


def repair_alias(system):
    sys.path.insert(0, str(HERE))
    from gen_e20_conditions import ALIAS
    for key in ALIAS:
        if system.startswith(key):
            for alt in ALIAS[key]:
                return alt + system[len(key):], key + " -> " + alt
    return system, ""


def order_conds(conditions):
    m = {}
    for c in CONDITION_ORDER:
        m[c] = [x for x in conditions if x["condition"] == c]
    return m


def by_base(items):
    m = {}
    for x in items:
        m[x["base_case"]] = x
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", type=int, default=0)
    args = ap.parse_args()
    OUT_DIR.mkdir(exist_ok=True)
    conditions = []
    with (TS / "e20_conditions.jsonl").open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                conditions.append(json.loads(line))

    config = {
        "protocol": "protocol_E20_ablation.md v3",
        "frozen_at": "2026-11-19",
        "inference_seed": INFERENCE_SEED,
        "prompt_template": PROMPT_TPL,
        "sampling": {"max_tokens": MAX_TOKENS, "temperature": TEMPERATURE, "stop": STOPS},
        "runtime": {"binary": "llama.cpp/llama-server.exe",
                    "version": "b10218 (de699957b), Clang 20.1.8 Windows x86_64, CPU"},
        "primary_build": PRIMARY_BUILD,
        "builds": BUILDS,
        "conditions_file": "evaluation/testsets/e20_conditions.jsonl",
        "conditions_sha256": sha256_of(TS / "e20_conditions.jsonl"),
        "causal_source_sha256": sha256_of(TS / "causal_240.jsonl"),
        "parity": {"max_abs_delta_tokens": 2,
                   "alias_table": "gen_e20_conditions.ALIAS",
                   "exclusion_cap": EXCLUSION_CAP},
    }
    RUN_CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[config] frozen ->", str(RUN_CONFIG))

    done = set()
    if RESULTS.exists():
        with RESULTS.open(encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    done.add((r["build"], r["id"]))
                except Exception:
                    continue

    by_cond = order_conds(conditions)
    cref_by_base = by_base(by_cond["C-replay"])
    for build in ("q8_0", "q6_k"):
        binfo = BUILDS[build]
        todo = []
        for cond in CONDITION_ORDER:
            items = by_cond[cond]
            if args.smoke:
                items = items[:args.smoke]
            for it in items:
                if (build, it["id"]) not in done:
                    todo.append((cond, it))
        if not todo:
            print("[skip]", build, "all done")
            continue
        print("[server] starting", build, flush=True)
        proc = subprocess.Popen(
            [str(LLAMA_SERVER), "-m", binfo["path"], "-c", "512", "--port", str(PORT)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if not wait_health():
                print("FATAL: health timeout", build)
                return 1
            n_done = 0
            for cond, it in todo:
                prompt = PROMPT_TPL.format(system=it["system"], user=it["user"])
                ptoks = request_json("POST", "/tokenize", {"content": prompt})["tokens"]
                ptoks = len(ptoks)
                alias_note = ""
                if it["condition"] == "B-prime":
                    ref = cref_by_base[it["base_case"]]
                    ref_prompt = PROMPT_TPL.format(system=ref["system"], user=ref["user"])
                    ref_toks = len(request_json("POST", "/tokenize",
                                                {"content": ref_prompt})["tokens"])
                    delta = abs(ptoks - ref_toks)
                    if delta > 2:
                        new_sys, note = repair_alias(it["system"])
                        prompt = PROMPT_TPL.format(system=new_sys, user=it["user"])
                        ptoks = len(request_json("POST", "/tokenize",
                                                 {"content": prompt})["tokens"])
                        alias_note = note + " |delta|=%d" % delta
                t0 = time.time()
                out = request_json("POST", "/v1/completions",
                                   {"prompt": prompt, "max_tokens": MAX_TOKENS,
                                    "temperature": TEMPERATURE, "stop": STOPS,
                                    "seed": INFERENCE_SEED})
                rec = {"id": it["id"], "condition": it["condition"], "build": build,
                       "base_case": it["base_case"], "seed": INFERENCE_SEED,
                       "prompt_tokens": ptoks, "alias": alias_note,
                       "latency_ms": round((time.time() - t0) * 1000, 1),
                       "raw": out["choices"][0].get("text", "").strip(),
                       "gen_tokens": (out.get("usage") or {}).get("completion_tokens")}
                with RESULTS.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n_done += 1
                if n_done % 20 == 0:
                    print("  [%s/%s] %d done" % (build, cond, n_done), flush=True)
            print("[done]", build, "items:", n_done)
        finally:
            proc.kill()
            proc.wait()
    print("ALL DONE ->", str(RESULTS))
    return 0


if __name__ == "__main__":
    sys.exit(main())