# 03 — §4 新小节：Controlled mission-state representation ablation（S8 修订稿 v1）

### 4.X. Controlled mission-state representation ablation

To distinguish the contribution of phase-specific vocabulary from that of compact and explicit state presentation, an additional controlled ablation (E20) was conducted using 80 matched mission cases.

The phase-tag condition (C-replay) reproduced the archived phase-tag prompts using a fixed inference seed and identical model artifacts. The neutral state condition (B′) preserved the corresponding payload fields and their ordering while replacing phase-specific labels with neutral state descriptions. Tokenizer parity was evaluated on the complete model input, with a maximum permitted difference of two tokens.

A synonym-tag condition (D′) examined sensitivity to alternative phase labels. A counterfactual condition (E′) replaced the original phase payload with a different value within the permitted phase domain and was treated exclusively as a descriptive phase-sensitivity probe.

The confirmatory analysis was restricted to the Q8_0 build and comprised two preregistered comparisons, C-replay versus B′ and C-replay versus D′, with Holm adjustment across the two-comparison family. The minimum practically meaningful advantage was specified as 10 percentage points. Newcombe paired confidence intervals and exact McNemar tests were used for the confirmatory comparisons.

Tokenizer parity could not be achieved for 32 cases, comprising 16 OBSTACLE_AVOID and 16 RECONFIGURE cases, even after one preregistered redesign of the neutral-state wording. These cases were excluded from the confirmatory paired analysis and retained for descriptive reporting. Consequently, the confirmatory inference applies only to ASSEMBLE, HOLD, and RECON cases.
