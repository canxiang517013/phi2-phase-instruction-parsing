# 01 — Title / Abstract / Keywords（S8 修订稿 v1）

> 来源：writer-reviewer S8 修订稿（2026-11-20）。
> **标题已定稿（2026-11-20，作者确认，ADR-0007 补充）**：采用下述新标题；不再含
> "Phase-conditioned" 与 "edge"，与 claim A boundary 口径一致。

## 1. Title（final）

**Mission-state representation and command validation for quantized language-model UAV interfaces in multi-UAV simulation**

## 2. Revised Abstract

Natural-language interfaces can translate operator requests into structured unmanned aerial vehicle (UAV) commands, but parser performance depends on how mission state is represented, and command admission does not guarantee task completion. This study evaluates a 2.7-billion-parameter Phi-2 parser, an independent command validator, and a four-UAV software-in-the-loop (SITL) pipeline. In an archived 80-case representation intervention, compact phase-tag prompts achieved 44/80 and 46/80 target-and-required-formation matches for Q6_K and Q8_0, respectively, compared with 0/80 for extended prose and 10/80 and 7/80 for structured key–value descriptions. Because input length, explicitness, and vocabulary varied together, this comparison does not isolate an independent phase-specific effect.

A subsequent fixed-seed controlled ablation compared phase-tag prompts with a neutral task-state representation. Among 48 tokenizer-parity-valid Q8_0 pairs from the ASSEMBLE, HOLD, and RECON task families, phase-tag prompts achieved 32/48 matches (66.7%), compared with 37/48 (77.1%) for neutral state prompts. The paired difference was −10.42 percentage points (Newcombe Method 10, 95% CI: −22.82 to +2.23 percentage points; exact McNemar p = 0.180; Holm-adjusted p = 0.359). The result did not establish the preregistered minimum advantage of 10 percentage points for phase-specific tags. Thirty-two of the 80 cases, belonging to OBSTACLE_AVOID and RECONFIGURE, were excluded from confirmatory pairing because tokenizer parity remained unattainable after the preregistered redesign.

Across three training seeds, the mean paired Q4_K_M–Q8_0 difference in phase matching was −0.17 ± 1.89 percentage points. Offline replay of frozen outputs reduced accepted semantic errors from 25/160 to 13/160. In four-vehicle SITL simulation, all 60 episodes failed to meet the complete-task success criterion. These results motivate evaluating mission-state representation, semantic validation, and vehicle execution as separate components of language-mediated UAV interfaces. They do not establish an independent performance advantage of phase-specific vocabulary or demonstrate flight readiness.

**Keywords:** Unmanned aerial vehicles; Mission-state representation; Natural-language command parsing; Quantization; Command validation; Software-in-the-loop simulation

## 数字对账

46/80、44/80、10/80、7/80、0/80（归档干预，docs/01 §4.2/E3）；48 对、32/48、37/48、−10.42pp、
(−22.82,+2.23)、p=0.1797、Holm 0.3594、32 排除（e20_stats.md Confirmatory/parity）；−0.17±1.89（E2）；
25→13/160（E4 重放）；0/60（E6）。全部与 docs/01 §10 及 e20_stats.md 一致。
