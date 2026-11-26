#!/usr/bin/env python3
"""S8-MERGE-GO：组装 S8_merged_draft_v2.md（独立整合稿；v1 DOCX 保留不动）。

拼接映射（v1 = _extract_v1/v1_fulltext.md，sections/ = 修订片段）：
  Title/Abstract/Keywords ← 01（标题 ADR-0007 定稿）
  1  Introduction          ← 02（含 v1 文献定位段合并，保留 [1][2] 引用）
  2  Related work          ← v1 原文
  3  System                ← v1 原文（Fig. 1）
  4  Evaluation design     ← v1 4.1–4.3 + 03（4.4 Controlled ablation）
  5  Results               ← 04(5.1) + v1 5.2(→5.2) + v1 5.3(→5.3) + 04(E′→5.4)
                            + 04(E21→5.5)；表号按出现顺序重排（E20 表→Table 2，
                            量化矩阵→Table 3，SITL→Table 4）
  6  Discussion            ← 05(6.1/6.2) + 05(6.3 E21 新) + v1 6.3(→6.4，补一句 E21 衔接)
  7  Limitations           ← 06（八项）
  8  Conclusion            ← 06
  Data availability        ← v1 + E21 产物句；AI declaration、References ← v1 原文
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEC = HERE / "sections"
V1 = (HERE / "_extract_v1" / "v1_fulltext.md").read_text(encoding="utf-8")


def v1_block(start_marker, end_marker):
    """取 v1 中 start_marker（含）到 end_marker（不含）的文本。"""
    i = V1.index(start_marker)
    j = V1.index(end_marker) if end_marker else len(V1)
    return V1[i:j].rstrip() + "\n"


def sec_between(fname, start, end=None):
    """从修订片段文件中取 start 标题（含）到 end 标题（不含）。"""
    t = (SEC / fname).read_text(encoding="utf-8")
    i = t.index(start)
    j = t.index(end) if end else len(t)
    return t[i:j].rstrip() + "\n"


def main():
    out = []
    # ---- 标题/摘要/关键词（01；摘要插入 E21 一句）----
    t01 = (SEC / "01_title_abstract.md").read_text(encoding="utf-8")
    title = re.search(r"\*\*Mission-state[^*]+\*\*", t01).group(0).strip("*")
    abstract = sec_between("01_title_abstract.md", "## 2. Revised Abstract",
                           "**Keywords:")
    e21_sent = ("A held-out evaluation across ten novel command families showed "
                "strongly category-dependent generalization — ranging from "
                "near-ceiling performance in some categories to severe degradation "
                "in others (3/36 in one category, driven by a systematic altitude "
                "bias) — and provided no evidence of an independent phase-tag "
                "benefit on novel phrasing.\n")
    abstract = abstract.replace("These results motivate evaluating",
                                e21_sent + "\nThese results motivate evaluating")
    keywords = re.search(r"\*\*Keywords:\*\*.+", t01).group(0)
    out += [title + "\n",
            "## Abstract\n", abstract.replace("## 2. Revised Abstract", "").strip() + "\n",
            keywords + "\n"]

    # ---- 1 Introduction（02 + v1 文献定位段 + 工程意义句，保 [1][2]）----
    intro = (SEC / "02_introduction.md").read_text(encoding="utf-8")
    eng = ("For operators of small multi-UAV systems, the practical question is "
           "not whether a language model can produce plausible commands, but which "
           "parts of the language-to-command pipeline can be trusted, at what "
           "computational cost, and with what independently verified guarantees.")
    intro = intro.replace(
        "behave when passed through independent validation and simulated execution.",
        "behave when passed through independent validation and simulated execution. "
        + eng)
    lit = v1_block("Ahmed et al.", "This study makes three contributions.")
    intro_merged = intro.replace(
        "The study makes three contributions.",
        lit.strip() + "\n\nThe study makes three contributions.")
    out += ["# 1. Introduction\n", intro_merged.split("\n", 1)[1].strip() + "\n"]

    # ---- 2 Related work（六组重构；[10]–[28] 新文献，[1]–[9] 沿用 v1）----
    out += [RELWORK]

    # ---- 3 System ----
    out += [v1_block("# 3. System", "# 4. Evaluation design")]

    # ---- 4 Evaluation design + 4.4（03）----
    out += [v1_block("# 4. Evaluation design", "# 5. Results")]
    sec03 = (SEC / "03_section4_controlled_ablation.md").read_text(encoding="utf-8")
    sec03 = sec03.split("\n", 1)[1].strip().replace("### 4.X.", "### 4.4.")
    out += [sec03 + "\n"]

    # ---- 5 Results（表号按出现顺序 1/2/3：E20=1；量化 2、SITL 3 沿用 v1 原号）----
    r51 = sec_between("04_results_51_52.md", "### 5.1.", "### 5.2.")
    r51 = r51.replace("### 5.1. Representation effects and controlled phase-vocabulary ablation",
                      "## 5.1. Representation effects and controlled phase-vocabulary ablation")
    r51 = r51.replace("Table 4", "Table 1")
    r51 = r51.replace("The paired difference was:",
                      "The paired outcomes are shown in Table 1. The paired difference was:")
    v52 = v1_block("## 5.2. Quantization variation", "## 5.3. Validator replay")
    v53 = v1_block("## 5.3. Validator replay", "# 6. Discussion")
    r54 = sec_between("04_results_51_52.md", "### 5.2. Descriptive phase-sensitivity probe",
                      "### 5.3.")
    r54 = r54.replace("### 5.2.", "## 5.4.")
    r55 = sec_between("04_results_51_52.md", "### 5.3. Held-out generalization")
    r55 = r55.replace("### 5.3.", "## 5.5.")
    out += ["# 5. Results\n", r51, v52, v53, r54, r55]

    # ---- 6 Discussion ----
    d61 = sec_between("05_discussion.md", "### 6.1.", "### 6.2.")
    d61 = d61.replace("### 6.1.", "## 6.1.")
    d62 = sec_between("05_discussion.md", "### 6.2.", "### 6.3.")
    d62 = d62.replace("### 6.2.", "## 6.2.")
    # v1 6.2 末段（3D 饱和研究，Claim D 载体）保留在合并稿 6.2
    p3d_i = V1.index("A separate 3D formation study")
    p3d_j = V1.index("## 6.3. Generalizability")
    p3d = V1[p3d_i:p3d_j].rstrip() + "\n"
    d62 = d62.rstrip() + "\n\n" + p3d
    d63 = sec_between("05_discussion.md", "### 6.3.")
    d63 = d63.replace("### 6.3.", "## 6.3.")
    v64 = v1_block("## 6.3. Generalizability", "# 7. Conclusion")
    v64 = v64.replace("## 6.3. Generalizability and reproducibility",
                      "## 6.4. Generalizability and reproducibility")
    v64 = v64.replace("The matching utterances between the training corpus and the "
                      "Phase suite limit claims about generalization to new operator "
                      "phrasing.",
                      "The matching utterances between the training corpus and the "
                      "Phase suite limit claims about generalization to new operator "
                      "phrasing; a held-out evaluation of ten novel command families "
                      "(Section 5.5) partially addresses this gap and reports strongly "
                      "category-dependent results.")
    out += ["# 6. Discussion\n", d61, d62, d63, v64]

    # ---- 7 Limitations + 8 Conclusion（06）----
    t06 = (SEC / "06_limitations_conclusion.md").read_text(encoding="utf-8")
    lim = t06.split("## Revised Limitations", 1)[1].split("## Revised Conclusion", 1)[0]
    con = t06.split("## Revised Conclusion", 1)[1].strip()
    out += ["# 7. Limitations\n", lim.strip() + "\n", "# 8. Conclusion\n", con + "\n"]

    # ---- Data availability（v1 + E21 句）/ AI declaration / References ----
    out += [v1_block("# Data availability", "# Declaration of generative AI")]
    out[-1] = out[-1].rstrip() + (
        "\nHeld-out evaluation conditions, frozen item-level outputs, scoring and "
        "verification code, and audit packages for the ten-command-family evaluation "
        "are likewise retained in the project archive.\n\n")
    out += [v1_block("# Declaration of generative AI", "# References")]
    out += [refs_section()]

    dst = HERE / "S8_merged_draft_v2.md"
    dst.write_text("\n".join(out), encoding="utf-8")
    n = len(dst.read_text(encoding="utf-8").splitlines())
    print("WROTE", dst.name, "| lines:", n)
    return 0


def _fmt_crossref(entry):
    """Crossref 条目 → Elsevier 风格参考文献行。"""
    aus = "; ".join(
        a.get("family", "") + " " + " ".join(
            w[0] + "." for w in a.get("given", "").replace("-", " ").split()[:3])
        for a in entry.get("author", []))
    yr = entry.get("published", {}).get("date-parts", [[""]])[0][0]
    vol = entry.get("volume", "")
    page = entry.get("page", "")
    venue = (entry.get("container-title") or [""])[0]
    abbrev = {"Aerospace Science and Technology": "Aerosp. Sci. Technol.",
              "Statistics in Medicine": "Stat. Med.",
              "Psychometrika": "Psychometrika",
              "Journal of the American Statistical Association":
                  "J. Am. Stat. Assoc.",
              "Guidance, Navigation and Control": "Guid. Navig. Control",
              "IEEE Open Journal of Intelligent Transportation Systems":
                  "IEEE Open J. Intell. Transp. Syst."}.get(venue, venue)
    return ("%s, %s, %s %s (%s) %s. doi:%s." % (
        aus, entry["title"][0], abbrev, vol, yr, page, entry["DOI"]))


def refs_section():
    """[1]–[9] 沿用 v1；[10]–[25] 由 Crossref 核验数据生成；[26]–[28] 方法学经典。"""
    lines = ["# References\n"]
    v1refs = v1_block("# References", None)
    body = v1refs.split("# References", 1)[1]
    m = re.search(r"(\\\[9\\\][^\n]+)", body)
    lines.append(body[:m.end()].replace("\\[", "[").replace("\\]", "]") + "\n")
    cr = json.loads((HERE.parent.parent / "crossref_batch.json").read_text(encoding="utf-8"))
    by_doi = {it["DOI"].lower(): it for it in cr["message"]["items"]}

    def c(doi):
        return _fmt_crossref(by_doi[doi.lower()])

    new = [
        c("10.1016/j.ast.2025.111259"),   # 10 AST01 RB-LLM
        c("10.1016/j.ast.2026.114077"),   # 11 AST11 hyper-heuristic
        ("S. Zhang, et al., MultiUAV-Plat: An LLM-oriented platform, benchmark and "
         "framework for multi-UAV intelligence, arXiv preprint arXiv:2606.31073 "
         "(2026)."),
        c("10.1142/S2737480725500347"),   # 13 MUTP-LLM
        c("10.18653/v1/2026.findings-acl.1720"),  # 14 Ro-SLM
        c("10.1109/OJITS.2026.3713296"),  # 15 alpha3-Bench
        ("S. Yin, et al., SafeAgentBench: A benchmark for safe task planning of "
         "embodied LLM agents, arXiv preprint arXiv:2412.13178 (2024)."),
        c("10.1016/j.ast.2025.111539"),   # 17 AST02 benchmarking
        c("10.1016/j.ast.2026.113802"),   # 18 AST03 controller-guided MARL
        c("10.1016/j.ast.2025.110791"),   # 19 AST06 resilience replanning
        c("10.1016/j.ast.2026.113107"),   # 20 AST08 OAPO
        c("10.1016/j.ast.2025.110897"),   # 21 AST10 bearing-based formation
        c("10.1016/j.ast.2026.113986"),   # 22 AST04 hierarchical planning
        c("10.1016/j.ast.2026.111760"),   # 23 AST05 async task allocation
        c("10.1016/j.ast.2026.112130"),   # 24 AST07 target fencing
        c("10.1016/j.ast.2024.109146"),   # 25 AST09 auction assignment
        ("E.B. Wilson, Probable inference, the law of succession, and statistical "
         "inference, J. Am. Stat. Assoc. 22 (1927) 209–212. "
         "doi:10.1080/01621459.1927.10502953."),
        ("Q. McNemar, Note on the sampling error of the difference between "
         "correlated proportions or percentages, Psychometrika 12 (1947) 153–157. "
         "doi:10.1007/BF02295996."),
        ("R.G. Newcombe, Interval estimation for the difference between independent "
         "proportions: comparison of eleven methods, Stat. Med. 17 (1998) 873–890. "
         "doi:10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I."),
    ]
    for i, r in enumerate(new, start=10):
        lines.append("[%d] %s\n" % (i, r))
    return "\n".join(lines)


RELWORK = """# 2. Related work

## 2.1. Language interfaces for UAV control

Several lines of work translate operator language into UAV tasks. Ahmed et al. [1] fine-tuned Phi-2 with QLoRA, quantized the model for local inference, and coupled it with distributed model predictive control for decentralized formations. LMUCS [2] demonstrated a lightweight LLM command system on embedded hardware for material search. Vemprala et al. [3] defined a task-specific robotics API through which language-model outputs drive execution, and TypeFly [4] introduced the compact MiniSpec planning language to reduce drone planning latency. Within the aerospace literature, RB-LLM Control [10] placed a rule-based LLM decision layer above LQR control, and LLM-driven hyper-heuristic optimization [11] used LLMs to configure offline swarm optimization. Platform-level efforts provide benchmarks and runtime support for multi-UAV LLM planning [12,13]. These interfaces establish that language-to-task mapping and latency-compact planning languages are feasible. What they do not isolate is how the representation of mission state — with the payload held fixed — changes the behavior of a task-tuned parser, or how parser accuracy relates to downstream admission. The present study makes that representation decision the object of paired experiments and follows the resulting commands through separately measured validation and simulation.

## 2.2. Structured output and constrained decoding

Constrained decoding can restrict model output to syntactically valid sequences, as demonstrated by PICARD's incremental parsing [7], and schema-constrained decoding has been used in adapted UAV command evaluations [2]. These techniques solve output legality: the emitted text is parseable and type-correct. Legality, however, is not semantic correctness — a schema-valid command can still name the wrong action, entities, or target. The present study therefore treats schema validity as a separate outcome, scores semantic correctness against a frozen four-field contract, and counts accepted semantic errors after deterministic validation (Section 5.3) rather than equating parseable output with correct commands.

## 2.3. Quantization and edge deployment

QLoRA [5] makes adapter-based adaptation of a frozen 4-bit base model practical, and scaling analysis examines when 4-bit inference is preferable to 8-bit [6]. Onboard small language models for robot task planning have recently been demonstrated with explicit deployment and latency budgets [14]. Together these results establish the feasibility of small quantized models at the edge. What remains weakly characterized is the reliability of quantization comparisons themselves: single-artifact deficits can be misattributed to precision, and build-level differences are rarely paired within training seeds. This study pairs Q4_K_M and Q8_0 builds within each of three independently trained seeds, reports artifact- and environment-level provenance for the discrepancies observed, and defines no equivalence criterion.

## 2.4. Runtime validation and action admission

TACOS couples state-conditioned reasoning with a separate execution layer for multi-drone systems [8], and evidence-carrying mission admission contracts check supporting evidence before a mission clause is admitted [9]. Safety-oriented benchmarks for embodied language agents provide hazard taxonomies and dual-perspective scoring of execution and semantic safety [15,16]. These works establish generation–admission separation as a design principle and provide benchmark taxonomies for agent safety. They do not, however, audit whether a specific validator's residual semantic errors persist across contract revisions on frozen outputs, nor whether admitted commands translate into completed tasks. The present study replays identical outputs before and after a validator revision, replays gold commands to measure contract coverage independently of generated accuracy, and reports admission and complete-task success as separate outcomes.

## 2.5. Multi-UAV coordination, simulation, and verification

A substantial aerospace literature addresses multi-UAV coordination and its verification: benchmarking of centralized, decentralized, and hybrid control strategies [17]; controller-guided multi-agent reinforcement learning for cooperative guidance [18]; distributed resilience-oriented task replanning [19]; online policy optimization under multiple mission constraints [20]; and bearing-based fault-tolerant formation control of fixed-wing swarms [21]. Related AST work addresses hierarchical cooperative planning [22], communication-aware asynchronous task allocation [23], self-organizing target fencing [24], and large-scale auction-based target assignment [25]. These studies advance control, planning, and allocation performance under simulation, and some validate with hardware-in-the-loop components. The layer this literature generally does not evaluate is the language-to-command interface upstream of such controllers: how parsing failure modes are distributed across task categories, and where an independent admission check sits between a language model and vehicle execution. The present study does not advance formation control or planning algorithms; it quantifies a quantized language-model command interface, its mission-state representation, and its validation boundary, with admission and complete-task success reported separately and zero complete-task successes disclosed.

## 2.6. Statistical methodology for paired evaluations

For paired binary outcomes, the Wilson score interval [26] and the exact McNemar test [27] are standard tools, and Newcombe's hybrid methods provide confidence intervals for paired and independent proportion differences [28]. Applied to single-seed comparisons, these tools are straightforward. Multi-seed evaluations that reuse the same case set across seeds introduce dependence between aggregated observations, and family-level clustering can distort pooled intervals. This study therefore reports per-seed paired analyses with exact McNemar tests, uses Newcombe's paired Method 10 only for the preregistered confirmatory contrast of the controlled ablation, and labels all cross-seed aggregates as descriptive statistics without pooled inference.
"""


if __name__ == "__main__":
    import sys
    sys.exit(main())
