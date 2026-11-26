#!/usr/bin/env python3
"""E22a：SITL 失败链路逐命令状态机归因（protocol_E22_sitl_failure_chain.md v3.1，只读日志分析）。

状态机：S0 缺失 → S1 生成(slm_raw) → S2 候选判分（先于读判决）→ S3 验证决策(safety)
→ S4 下发(primitive source=mission_commander) → S5 执行终态(mappo applied/reject + episode_end)。

互斥九终态：M/G/IR/IA/CR/CD/CE/CS/U（口径见协议 v3.1）。
判分：mode 精确、uav_ids 集合相等、formation 精确（None 安全）、target 逐轴容差 ±1.0。
所有路径用 pathlib 常量构造，无运行时路径参数。
"""
import argparse
import collections
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOGS = ROOT / "results" / "p04_sim_A" / "logs"
SCHEDULES = ROOT / "results" / "p04_sim_A" / "schedules.json"
OUT_DIR = HERE

CONFIGS = {"v5": "Phi-2 v5 Q5_K_M", "q4": "Phi-2 v5ctrl Q4_K_M", "qwen": "Qwen2.5-0.5B Q8_0"}
TOL = 1.0
EPISODES = 20


def parse_json_loose(text):
    if text is None:
        return None, "no-output"
    try:
        obj = json.loads(text)
    except Exception:
        return None, "unparseable-json"
    if not isinstance(obj, dict):
        return None, "not-an-object"
    return obj, None


PHASE_SPEC = {}
BASIC_SPEC = {}


def load_specs():
    with (ROOT / "evaluation" / "testsets" / "phase_200.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            PHASE_SPEC[r["id"]] = r
    with (ROOT / "evaluation" / "testsets" / "basic_240.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            BASIC_SPEC[r["id"]] = r


def judge_item(got, gold):
    """按冻结 judge 复刻（eval_run.py judge_phase / judge_basic）：
    P-*：主判 = target 逐轴容差（judge.tol）+（formation_required 时）formation；
         mode/ids 为次级 subject，仅记 subject-mismatch 不影响主判。
    B-*：mode/formation 精确、ids 排序相等、target |diff|<=1e-3。
    返回 (primary_ok, target_ok, reasons)。target_ok 为 G2 口径。"""
    item_id = gold["item_id"]
    expected = gold["expected"]
    reasons = []
    if not isinstance(got, dict):
        return False, False, ["no-candidate" if got is None else "unparseable"]
    if item_id.startswith("B-"):
        ok = True
        if got.get("mode") != expected["mode"]:
            ok = False
            reasons.append("mode")
        if got.get("formation") != expected["formation"]:
            ok = False
            reasons.append("formation")
        if sorted(got.get("uav_ids") or []) != sorted(expected["uav_ids"]):
            ok = False
            reasons.append("uav_ids")
        tgt = got.get("target")
        target_ok = True
        if not isinstance(tgt, list) or len(tgt) != 3:
            ok = False
            target_ok = False
            reasons.append("target")
        else:
            for a, b in zip(tgt, expected["target"]):
                try:
                    if abs(float(a) - float(b)) > 1e-3:
                        ok = False
                        target_ok = False
                        reasons.append("target")
                except (TypeError, ValueError):
                    ok = False
                    target_ok = False
                    reasons.append("target")
        return ok, target_ok, reasons
    spec_item = PHASE_SPEC.get(item_id)
    if spec_item is None:
        return False, False, ["spec-missing"]
    spec = spec_item["judge"]
    subj = spec_item.get("subject") or {}
    subject_ok = (got.get("mode") == subj.get("mode") and
                  sorted(got.get("uav_ids") or []) == sorted(subj.get("uav_ids", [])))
    if not subject_ok:
        reasons.append("subject-mismatch")
    tgt = got.get("target")
    target_ok = True
    if not isinstance(tgt, list) or len(tgt) != 3:
        return False, False, reasons + ["target"]
    tol = spec["tol"]
    for i, axis in enumerate(("x", "y", "z")):
        try:
            if abs(float(tgt[i]) - float(expected["target"][i])) > tol[axis]:
                target_ok = False
                reasons.append("target-" + axis)
        except (TypeError, ValueError):
            target_ok = False
            reasons.append("target-type")
    primary_ok = True
    for r in reasons:
        if r.startswith("target"):
            primary_ok = False
            break
    if spec.get("formation_required") and got.get("formation") != expected["formation"]:
        primary_ok = False
        reasons.append("formation")
    return primary_ok, target_ok, reasons


def classify(*, logged, has_output, raw_ok, cand_ok, target_ok, accepted,
             dispatched, applied, exec_evidence):
    """互斥九终态。exec_evidence 属于 {None, completed, not_completed, undeterminable}。"""
    if not logged:
        return "M"
    if not has_output or not raw_ok:
        return "G"
    if cand_ok and accepted:
        if not dispatched:
            return "CD"
        if exec_evidence == "completed":
            return "CS"
        if exec_evidence == "not_completed":
            return "CE-nc"
        return "CE-ud"
    if cand_ok and not accepted:
        return "CR"
    if (not cand_ok) and accepted:
        return "IA"
    if (not cand_ok) and not accepted:
        return "IR"
    return "U"


def selftest():
    cases = [
        (dict(logged=False, has_output=False, raw_ok=False, cand_ok=False, target_ok=False,
              accepted=False, dispatched=False, applied=False, exec_evidence=None), "M"),
        (dict(logged=True, has_output=False, raw_ok=False, cand_ok=False, target_ok=False,
              accepted=False, dispatched=False, applied=False, exec_evidence=None), "G"),
        (dict(logged=True, has_output=True, raw_ok=False, cand_ok=False, target_ok=False,
              accepted=False, dispatched=False, applied=False, exec_evidence=None), "G"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=False, target_ok=False,
              accepted=False, dispatched=False, applied=False, exec_evidence=None), "IR"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=False, target_ok=False,
              accepted=True, dispatched=True, applied=True, exec_evidence=None), "IA"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=True, target_ok=True,
              accepted=False, dispatched=False, applied=False, exec_evidence=None), "CR"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=True, target_ok=True,
              accepted=True, dispatched=False, applied=False, exec_evidence=None), "CD"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=True, target_ok=True,
              accepted=True, dispatched=True, applied=True, exec_evidence="undeterminable"), "CE-ud"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=True, target_ok=True,
              accepted=True, dispatched=True, applied=True, exec_evidence="not_completed"), "CE-nc"),
        (dict(logged=True, has_output=True, raw_ok=True, cand_ok=True, target_ok=True,
              accepted=True, dispatched=True, applied=True, exec_evidence="completed"), "CS"),
    ]
    ok = True
    for i in range(len(cases)):
        kw, want = cases[i]
        got = classify(**kw)
        tag = "PASS" if got == want else "FAIL"
        if got != want:
            ok = False
        print(tag, "case%02d" % i, "want=" + want, "got=" + str(got))
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def load_commands_for_episode(cfg, ep):
    """commander 日志 → 按序命令记录（nl_input → slm_raw → safety → mission_commander 下发）。"""
    path = LOGS / ("commander_A_" + cfg + "_e%02d.jsonl" % ep)
    if not path.exists():
        return []
    recs = []
    cur = None
    with path.open(encoding="utf-8") as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            ev = r.get("event")
            if ev == "nl_input":
                if cur is not None:
                    recs.append(cur)
                cur = {"nl": r.get("text"), "raw": None, "prompt_phase": None,
                       "safety": None, "dispatched": False, "dispatch_payload": None,
                       "slm_latency": None}
            elif ev == "slm_raw" and cur is not None:
                cur["raw"] = r.get("raw")
                cur["prompt_phase"] = r.get("prompt_phase")
                cur["slm_latency"] = r.get("latency_ms")
            elif ev == "safety" and cur is not None:
                cur["safety"] = r
            elif ev == "primitive" and cur is not None:
                is_dispatch = (r.get("source") == "mission_commander") or (
                    bool(r.get("nl")) and r.get("nl") == cur.get("nl"))
                if is_dispatch:
                    cur["dispatched"] = True
                    cur["dispatch_payload"] = {k: r.get(k) for k in
                                               ("type", "target", "formation", "uav_ids", "phase")}
                    recs.append(cur)
                    cur = None
    if cur is not None:
        recs.append(cur)
    return recs


def mappo_evidence(cfg, ep, nl_text):
    """返回 (applied, exec_evidence, facts, note)。日志无逐命令到达事件 → applied 即 CE-ud。"""
    path = LOGS / ("mappo_A_" + cfg + "_e%02d.jsonl" % ep)
    applied = False
    reject_reason = None
    facts = {}
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                ev = r.get("event")
                if ev == "primitive_applied" and nl_text and r.get("nl") == nl_text:
                    applied = True
                elif ev == "primitive_reject" and nl_text and r.get("nl") == nl_text:
                    reject_reason = r.get("reason")
                elif ev == "episode_end":
                    facts = {k: r.get(k) for k in (
                        "formation_complete", "full_task_success", "leader_reached_goal",
                        "terminal_max_target_error", "avg_position_error",
                        "min_follow_retention")}
    exec_evidence = None
    note = "no downstream evidence"
    if applied:
        exec_evidence = "undeterminable"
        note = "applied; per-command completion not observable"
    elif reject_reason is not None:
        exec_evidence = "not_completed"
        note = "downstream rejected: " + str(reject_reason)
    return applied, exec_evidence, facts, note


EMPTY_ROW = {
    "config": "", "config_tag": "", "episode": -1, "position": -1, "item_id": "",
    "category": "", "match_how": "", "terminal": "", "candidate_full_ok": "",
    "target_ok": "", "validator_accepted": "", "validator_reason": "",
    "fallback_returned": "", "dispatched": "", "downstream_applied": "",
    "judge_reasons": "", "parse_error": "", "exec_note": "", "slm_latency_ms": "",
    "prompt_phase": "", "raw": "", "gold_user": "",
}


def make_row(**kw):
    row = dict(EMPTY_ROW)
    row.update(kw)
    return row


def main():
    sched = json.loads(SCHEDULES.read_text(encoding="utf-8"))
    episodes = sched["episodes"]
    load_specs()
    rows = []
    ep_rows = []
    undet_sources = collections.Counter()
    for cfg in CONFIGS:
        for ep in range(EPISODES):
            gold_list = episodes[ep]["commands"]
            recs = load_commands_for_episode(cfg, ep)
            used = set()
            matched = []
            for rec in recs:
                gi = None
                for i in range(len(gold_list)):
                    if i not in used and gold_list[i]["user"] == rec.get("nl"):
                        gi = i
                        break
                if gi is None:
                    for i in range(len(gold_list)):
                        if i not in used:
                            gi = i
                            break
                    how = "order-fallback"
                else:
                    how = "text"
                used.add(gi)
                matched.append((rec, gold_list[gi], gi, how))
            missing_pos = [i for i in range(len(gold_list)) if i not in used]
            for rec, g, gi, how in matched:
                got, parse_err = parse_json_loose(rec.get("raw"))
                safety = rec.get("safety")
                cand_ok, target_ok, judge_reasons = judge_item(got, g)
                accepted = bool(safety is not None and safety.get("accepted"))
                reason_code = safety.get("reason") if safety is not None else None
                fallback_returned = bool(
                    safety is not None and not accepted and
                    ((safety.get("action") or {}).get("source") == "safety_layer"))
                applied, exec_evidence, _facts, note = mappo_evidence(cfg, ep, rec.get("nl"))
                terminal = classify(logged=True, has_output=rec.get("raw") is not None,
                                    raw_ok=(got is not None), cand_ok=cand_ok,
                                    target_ok=target_ok, accepted=accepted,
                                    dispatched=rec["dispatched"], applied=applied,
                                    exec_evidence=exec_evidence)
                if safety is None:
                    terminal = "U"
                    undet_sources["U:missing-safety-event"] += 1
                elif terminal == "CE-ud":
                    undet_sources["CE-ud:" + note] += 1
                rows.append(make_row(
                    config=CONFIGS[cfg], config_tag=cfg, episode=ep, position=gi,
                    item_id=g["item_id"], category=g["category"], match_how=how,
                    terminal=terminal, candidate_full_ok=cand_ok, target_ok=target_ok,
                    validator_accepted=accepted, validator_reason=reason_code,
                    fallback_returned=fallback_returned, dispatched=rec["dispatched"],
                    downstream_applied=applied, judge_reasons=";".join(judge_reasons),
                    parse_error=parse_err or "", exec_note=note,
                    slm_latency_ms=rec.get("slm_latency"),
                    prompt_phase=rec.get("prompt_phase"), raw=rec.get("raw"),
                    gold_user=g["user"]))
            for mi in missing_pos:
                g = gold_list[mi]
                rows.append(make_row(
                    config=CONFIGS[cfg], config_tag=cfg, episode=ep, position=mi,
                    item_id=g["item_id"], category=g["category"], match_how="missing",
                    terminal="M", exec_note="no nl_input logged",
                    prompt_phase=g["phase"], gold_user=g["user"]))
            _, _, facts, _ = mappo_evidence(cfg, ep, "__episode__")
            ep_rows.append({"config": CONFIGS[cfg], "config_tag": cfg, "episode": ep,
                            "logged_commands": len(recs),
                            "missing_positions": len(missing_pos),
                            "formation_complete": facts.get("formation_complete"),
                            "full_task_success": facts.get("full_task_success"),
                            "leader_reached_goal": facts.get("leader_reached_goal"),
                            "terminal_max_target_error": facts.get("terminal_max_target_error"),
                            "avg_position_error": facts.get("avg_position_error"),
                            "min_follow_retention": facts.get("min_follow_retention")})

    out1 = OUT_DIR / "e22a_per_command.csv"
    with out1.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    out2 = OUT_DIR / "e22a_episode_outcomes.csv"
    with out2.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(ep_rows[0].keys()))
        w.writeheader()
        w.writerows(ep_rows)

    term_by_cfg = collections.defaultdict(collections.Counter)
    tf_by_cfg = collections.defaultdict(int)
    denom_by_cfg = collections.Counter()
    reason_by_cfg = collections.defaultdict(collections.Counter)
    for r in rows:
        tag = r["config_tag"]
        term_by_cfg[tag][r["terminal"]] += 1
        denom_by_cfg[tag] += 1
        if r["terminal"] != "M":
            rc_all = r.get("validator_reason") or ""
            for rc in rc_all.split(";"):
                if rc and rc != "ok":
                    reason_by_cfg[tag][rc] += 1
        if r["target_ok"] is False:
            tf_by_cfg[tag] += 1
    phi2_denom = denom_by_cfg["v5"] + denom_by_cfg["q4"]
    phi2_tf = tf_by_cfg["v5"] + tf_by_cfg["q4"]

    terms = ["M", "G", "IR", "IA", "CR", "CD", "CE-nc", "CE-ud", "CS", "U"]
    lines = [
        "# E22a 失败链路状态机归因（正式，只读日志分析）", "",
        "- 协议：protocol_E22_sitl_failure_chain.md v3.1；判分 = phase_200/basic_240 冻结 judge 复刻",
        "  （ASSEMBLE/HOLD ±1/1/1；RECON/OBSTACLE ±5/5/1；RECONFIGURE ±2/2/1 + formation_required；basic 全等 1e-3）；S2 判分先于读判决",
        "- 终态口径见协议；IA 明细含是否实际下发；CE-ud 逐条注明证据缺口", "",
        "## 终态分布", "",
        "| 配置 | " + " | ".join(terms) + " | 已记录 |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for cfg in CONFIGS:
        c = term_by_cfg[cfg]
        cells = []
        for t in terms:
            cells.append(str(c.get(t, 0)))
        lines.append("| " + CONFIGS[cfg] + " | " + " | ".join(cells) + " | "
                     + str(denom_by_cfg[cfg]) + " |")
    lines += [
        "", "## G2 口径：target-following failure（金标准复核，目标分量超差）", "",
        "| 层 | 分母（已记录位） | 计数 | 比例 |", "|---|---|---|---|",
        "| Phi-2 Q5 | " + str(denom_by_cfg["v5"]) + " | " + str(tf_by_cfg["v5"]) + " | "
        + format(tf_by_cfg["v5"] / max(denom_by_cfg["v5"], 1), ".1%") + " |",
        "| Phi-2 Q4 | " + str(denom_by_cfg["q4"]) + " | " + str(tf_by_cfg["q4"]) + " | "
        + format(tf_by_cfg["q4"] / max(denom_by_cfg["q4"], 1), ".1%") + " |",
        "| 合并 Phi-2 | " + str(phi2_denom) + " | " + str(phi2_tf) + " | "
        + format(phi2_tf / max(phi2_denom, 1), ".1%") + " |",
        "| Qwen 对照 | " + str(denom_by_cfg["qwen"]) + " | " + str(tf_by_cfg["qwen"]) + " | "
        + format(tf_by_cfg["qwen"] / max(denom_by_cfg["qwen"], 1), ".1%") + " |",
        "", "## 高频 reason code（多标签）", "",
    ]
    for cfg in CONFIGS:
        top = reason_by_cfg[cfg].most_common(8)
        parts = []
        for k, v in top:
            parts.append(k + "×" + str(v))
        lines.append("- " + CONFIGS[cfg] + ": " + ", ".join(parts))
    lines += ["", "## 与归档对账（p04_sim_A_results.md）", "",
              "| 配置 | 本归因接受（CE-ud+IA） | 归档接受 | 本归因拒绝（IR+CR） | 归档拒绝 | G（不可解析） | M（缺失） |",
              "|---|---|---|---|---|---|---|"]
    archived_accept = {"v5": 61, "q4": 62, "qwen": 23}
    archived_reject = {"v5": 59, "q4": 54, "qwen": 96}
    for cfg in CONFIGS:
        c = term_by_cfg[cfg]
        acc = c.get("CE-ud", 0) + c.get("IA", 0) + c.get("CS", 0) + c.get("CD", 0)
        rej = c.get("IR", 0) + c.get("CR", 0)
        lines.append("| " + CONFIGS[cfg] + " | " + str(acc) + " | " + str(archived_accept[cfg])
                     + " | " + str(rej) + " | " + str(archived_reject[cfg])
                     + " | " + str(c.get("G", 0)) + " | " + str(c.get("M", 0)) + " |")
    lines += ["", "## 不可判定来源（CE-ud / U）", ""]
    if len(undet_sources) == 0:
        lines.append("- 无")
    for k in sorted(undet_sources, key=undet_sources.get, reverse=True):
        lines.append("- " + k + ": " + str(undet_sources[k]))
    lines += ["", "## IA（漏放）明细", ""]
    ia_rows = [r for r in rows if r["terminal"] == "IA"]
    if len(ia_rows) == 0:
        lines.append("- 无")
    for r in ia_rows:
        lines.append("- " + r["config_tag"] + " e%02d" % r["episode"] + " #" + str(r["position"])
                     + " " + r["item_id"] + " dispatched=" + str(r["dispatched"])
                     + " applied=" + str(r["downstream_applied"])
                     + " judge_reasons=" + r["judge_reasons"])
    text = "\n".join(lines) + "\n"
    (OUT_DIR / "e22a_failure_attribution.md").write_text(text, encoding="utf-8")
    print("rows =", len(rows), "| episodes =", len(ep_rows))
    for cfg in CONFIGS:
        print(CONFIGS[cfg], dict(term_by_cfg[cfg]))
    print("G2 target-following: Q5", tf_by_cfg["v5"], "/", denom_by_cfg["v5"],
          "| Q4", tf_by_cfg["q4"], "/", denom_by_cfg["q4"],
          "| Phi-2 merged", phi2_tf, "/", phi2_denom,
          "| Qwen", tf_by_cfg["qwen"], "/", denom_by_cfg["qwen"])
    print("WROTE e22a_per_command.csv / e22a_episode_outcomes.csv / e22a_failure_attribution.md")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        sys.exit(selftest())
    sys.exit(main())
