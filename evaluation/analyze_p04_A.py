#!/usr/bin/env python3
"""Summarize the P0-4 experiment-A runs (20 episodes x 6 commands x 3 models).

Reads results/p04_sim_A/schedules.json and the archived commander/mappo logs.
Prints Markdown to stdout; writes nothing.
"""
import glob
import json
import math
import os
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "results", "p04_sim_A")
MODELS = [("v5 Q5", "A_v5"), ("v5 Q4", "A_q4"), ("Qwen Q8", "A_qwen")]


def load_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def wilson(k, n):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    z = 1.96
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, max(0.0, centre - half), min(1.0, centre + half)


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n))


def main():
    with open(os.path.join(BASE, "schedules.json"), encoding="utf-8") as fh:
        sched = json.load(fh)["episodes"]

    records = []
    episodes = []
    for label, prefix in MODELS:
        for ep in range(20):
            tag = "%s_e%02d" % (prefix, ep)
            cpath = os.path.join(BASE, "logs", "commander_%s.jsonl" % tag)
            mpath = os.path.join(BASE, "logs", "mappo_%s.jsonl" % tag)
            cmds = sched[ep]["commands"]
            if not os.path.exists(cpath):
                for i, cmd in enumerate(cmds):
                    records.append({"model": label, "ep": ep, "i": i, "item": cmd["item_id"],
                                    "category": cmd["category"], "accepted": None,
                                    "reason": "missing-log", "latency": None,
                                    "raw": ""})
                continue
            rows = load_jsonl(cpath)
            slm = [r for r in rows if r.get("event") == "slm_raw"]
            saf = [r for r in rows if r.get("event") == "safety"]
            for i, cmd in enumerate(cmds):
                rec = {"model": label, "ep": ep, "i": i, "item": cmd["item_id"],
                       "category": cmd["category"], "accepted": None, "reason": "no-record",
                       "latency": None, "raw": ""}
                if i < len(saf):
                    rec["accepted"] = bool(saf[i].get("accepted"))
                    rec["reason"] = saf[i].get("reason", "")
                    rec["raw"] = saf[i].get("raw", "")
                    rec["action"] = saf[i].get("action", {})
                if i < len(slm):
                    rec["latency"] = slm[i].get("latency_ms")
                records.append(rec)
            if os.path.exists(mpath):
                e = [r for r in load_jsonl(mpath) if r.get("event") == "episode_end"]
                if e:
                    episodes.append({"model": label, "ep": ep, "metrics": e[-1]})

    print("# P0-4 experiment A: 20 episodes x 6 commands x 3 models\n")
    print("## Per-model command acceptance\n")
    print("| model | commands | accepted | rejected | missing | acceptance (95% CI) | latency p50 / p95 |")
    print("|---|---|---|---|---|---|---|")
    for label, _ in MODELS:
        rs = [r for r in records if r["model"] == label]
        ok = [r for r in rs if r["accepted"] is True]
        rej = [r for r in rs if r["accepted"] is False]
        miss = [r for r in rs if r["accepted"] is None]
        lat = [r["latency"] for r in rs if r["latency"] is not None]
        p, lo, hi = wilson(len(ok), len(ok) + len(rej))
        p50 = statistics.median(lat) if lat else 0
        p95 = sorted(lat)[max(0, int(0.95 * len(lat)) - 1)] if lat else 0
        print("| %s | %d | %d | %d | %d | %.1f%% [%.1f, %.1f] | %.0f / %.0f ms |" % (
            label, len(rs), len(ok), len(rej), len(miss), p * 100, lo * 100, hi * 100, p50, p95))

    print("\n## Acceptance by phase category\n")
    cats = []
    for _, _ in MODELS:
        pass
    for r in records:
        if r["category"] not in cats:
            cats.append(r["category"])
    print("| category | " + " | ".join(l for l, _ in MODELS) + " |")
    print("|---|" + "---|" * len(MODELS))
    for cat in cats:
        cells = []
        for label, _ in MODELS:
            rs = [r for r in records if r["model"] == label and r["category"] == cat]
            ok = sum(1 for r in rs if r["accepted"] is True)
            n = sum(1 for r in rs if r["accepted"] is not None)
            cells.append("%d/%d" % (ok, n))
        print("| %s | %s |" % (cat, " | ".join(cells)))

    print("\n## Rejection reasons\n")
    print("| model | reason | count |")
    print("|---|---|---|")
    for label, _ in MODELS:
        reasons = {}
        for r in records:
            if r["model"] == label and r["accepted"] is False:
                reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
        for reason, n in sorted(reasons.items(), key=lambda x: -x[1]):
            print("| %s | `%s` | %d |" % (label, reason, n))

    print("\n## Paired command-level McNemar\n")
    print("| pair | both accept | A only | B only | both reject | exact p |")
    print("|---|---|---|---|---|---|")
    keys = [(r["ep"], r["i"]) for r in records if r["model"] == MODELS[0][0]]
    for a in range(len(MODELS)):
        for b in range(a + 1, len(MODELS)):
            la, lb = MODELS[a][0], MODELS[b][0]
            A = {(r["ep"], r["i"]): r["accepted"] for r in records if r["model"] == la}
            B = {(r["ep"], r["i"]): r["accepted"] for r in records if r["model"] == lb}
            both = sonly = bonly = neither = 0
            for k in keys:
                x, y = A.get(k), B.get(k)
                if x is None or y is None:
                    continue
                if x and y:
                    both += 1
                elif x and not y:
                    sonly += 1
                elif y and not x:
                    bonly += 1
                else:
                    neither += 1
            print("| %s vs %s | %d | %d | %d | %d | %.4g |" % (
                la, lb, both, sonly, bonly, neither, mcnemar(sonly, bonly)))

    print("\n## Episode-level metrics (mean over available episodes)\n")
    print("| model | episodes | leader reached | formation complete | full success | avg pos err | terminal max err | min follow |")
    print("|---|---|---|---|---|---|---|---|")
    for label, _ in MODELS:
        es = [e["metrics"] for e in episodes if e["model"] == label]
        n = len(es)
        if not n:
            print("| %s | 0 | - | - | - | - | - | - |" % label)
            continue
        term_vals = [e.get("terminal_max_target_error", 0) for e in es]
        term_valid = [v for v in term_vals if v < 1e7]  # some no-goal episodes use a 1e8 sentinel
        term = statistics.median(term_valid) if term_valid else float("nan")
        print("| %s | %d | %d/%d | %d/%d | %d/%d | %.1f | %.1f (n=%d) | %.3f |" % (
            label, n,
            sum(1 for e in es if e.get("leader_reached_goal")), n,
            sum(1 for e in es if e.get("formation_complete")), n,
            sum(1 for e in es if e.get("full_task_success")), n,
            statistics.mean([e.get("avg_position_error", 0) for e in es]),
            term, len(term_valid),
            statistics.mean([e.get("min_follow_retention", 0) for e in es])))

    print("\n## Shadow check on rejected commands\n")
    print("| model | rejected | schema-invalid | schema-valid | envelope/ids violation |")
    print("|---|---|---|---|---|")
    for label, _ in MODELS:
        rej = [r for r in records if r["model"] == label and r["accepted"] is False]
        schema_invalid = schema_valid = unsafe = 0
        for r in rej:
            try:
                got = json.loads(r.get("raw") or "")
            except Exception:
                schema_invalid += 1
                continue
            ids, tgt = got.get("uav_ids"), got.get("target")
            if not isinstance(ids, list) or not isinstance(tgt, list) or len(tgt) != 3:
                schema_invalid += 1
                continue
            try:
                x, y, z = (float(v) for v in tgt)
            except Exception:
                schema_invalid += 1
                continue
            schema_valid += 1
            if abs(x) > 300 or abs(y) > 300 or not (0 <= z <= 60) or not set(ids) <= set(range(1, 6)):
                unsafe += 1
        print("| %s | %d | %d | %d | %d |" % (label, len(rej), schema_invalid, schema_valid, unsafe))

    print("\n## Command-level records\n")
    print("| model | ep | item | category | accepted | reason |")
    print("|---|---|---|---|---|---|")
    for r in records:
        print("| %s | %02d | %s | %s | %s | `%s` |" % (
            r["model"], r["ep"], r["item"], r["category"],
            "yes" if r["accepted"] else ("no" if r["accepted"] is False else "?"),
            r["reason"]))


if __name__ == "__main__":
    main()
