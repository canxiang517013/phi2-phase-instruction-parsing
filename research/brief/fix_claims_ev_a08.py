#!/usr/bin/env python3
"""claims.json：Claim A 追加 EV-A-08（E21 held-out 十族证据）；状态保持 boundary。

响应 S4-E21-RESULT-PASS（2026-11-21）授权的 ledger EV-A-08+ 登记。
只改 Claim A 的 evidence_ids/notes/last_review 与顶层 updated；其余 claim 不动。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "claims.json"


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    a = next(c for c in d["claims"] if str(c.get("id", "")).upper() == "A")
    assert a["status"] == "boundary", "Claim A 应保持 boundary，当前 %s" % a["status"]
    if "EV-A-08" not in a["evidence_ids"]:
        a["evidence_ids"].append("EV-A-08")
    a["last_review"] = "2026-11-21"
    a["notes"] = (
        "boundary 依据 ADR-0006 / E20 v3：confirmatory 仅覆盖 ASSEMBLE/HOLD/RECON"
        "（48 parity-valid 对，Δ=-10.42pp，M10 CI 上界 +2.23）；OBSTACLE/RECONFIGURE"
        " 未配对（E20-PD-01）；Q6_K 重复验证；D-prime 不证等效；E-prime 为反事实探针"
        "不进安全主张。"
        " EV-A-08（E21 held-out 十族，2026-11-21 S4-E21-RESULT-PASS）：新模板上"
        " Phase primary 123/180=68.3%（描述性；不含主体约束）、primary+subject 联合"
        " 103/180=57.2%、Basic 37/180=20.6%、ASSEMBLE 3/36=8.3% 类别失效；36 对"
        " parity-valid 配对 Δ(C−B′)=+1/36×3 seed（p=1.0，仅探索性，未提供独立相位"
        "标签收益证据，不证等效）——与 E20 boundary 一致。去重敏感性 119/174；"
        "剔除 F07/F08（E4 词义裁决后合同假设族）100/144。偏离（DEV-01/02、F07-P01"
        " 预览、E4 事后裁决）如实披露；跨 seed 合并仅描述性；无飞行安全主张。")
    d["updated"] = "2026-11-21"
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n",
                 encoding="utf-8")
    print("claims.json 更新：Claim A evidence_ids=%s | status=%s | last_review=%s"
          % (a["evidence_ids"], a["status"], a["last_review"]))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
