## Abstract

Small language models can translate operator requests into structured flight commands, but extended mission descriptions can disrupt task-tuned parsers. We evaluate a compact mission-phase interface for a 2.7-billion-parameter Phi-2 parser and an independent command validator in a multi-unmanned-aerial-vehicle software-in-the-loop setting. Across 80 matched mission cases, one 6-bit build matched the reference target and required formation on 0/80 cases with long prose, 10/80 with an approximately length-matched structured description, and 44/80 with a compact phase tag. An 8-bit build reproduced the ordering (0/80, 7/80, and 46/80). In a separate three-seed quantization study, the mean paired difference in phase-target matching between the mixed 4-bit and 8-bit builds was −0.17 ± 1.89 percentage points (sample standard deviation). Offline replay of identical outputs before and after a validator revision reduced accepted semantic errors from 25/160 to 13/160 on a robustness suite. In four-vehicle simulation, the 5-bit and 4-bit Phi-2 builds passed validation on 61/120 and 62/116 recorded commands, respectively. The 60 simulation episodes yielded zero complete-task successes. These results quantify where a compact phase interface helps and where validation, command interpretation and vehicle execution remain distinct sources of failure.

**Keywords** Unmanned aerial vehicles · Mission phase · Instruction parsing · Quantization · Command validation · Software-in-the-loop

# 1. Introduction

Natural-language interfaces for unmanned aerial vehicles (UAVs) can let an operator express a group maneuver without entering every parameter. A command parser still needs to distinguish actions licensed by the request from values present elsewhere in the mission context. The problem becomes more acute when a small edge model, adapted on short commands, must interpret a long state description. For example, a neutral request to continue an operation may need to resolve a target or formation from the current mission phase. Ambiguity can also leave a syntactically valid but semantically wrong action at the controller interface.

Ahmed et al. \[1\] fine-tuned Phi-2 with quantized low-rank adaptation (QLoRA) to generate structured formation commands, quantized it for local inference, and coupled it with distributed model predictive control. Wang et al. \[2\] combined lightweight models, low-rank adaptation and quantization for on-device UAV instruction parsing and executed a material-search task. Building on this class of interfaces, we study an upstream representation decision. We compare three encodings of the same mission case and follow the resulting commands through a separately measured validation and simulation pipeline.

This study makes three contributions. First, it quantifies the effect of changing the representation of mission state presented to a compact parser, using paired inputs and phase perturbations. Second, it separates inference precision from fine-tuning variation by pairing quantized builds within three training seeds and reporting build-level differences. Third, it measures what independent validation rejects and what it still admits, then distinguishes command admission from task completion in software-in-the-loop (SITL) simulation. The research questions are whether the compact representation improves reference matching on the same cases, how much the 4-bit versus 8-bit comparison varies across training seeds, and which errors survive validation or arise downstream.

# 2. Related work

## 2.1. Language interfaces and compact representations

Vemprala et al. \[3\] used a task-specific robotics API to provide an interface between language-model outputs and downstream execution. TypeFly employs MiniSpec, a compact planning language, and a runtime designed to reduce drone planning latency \[4\]. These examples distinguish machine-consumable outputs from unrestricted prose. Here the compact representation is supplied as input to a task-tuned parser. It carries phase-specific state selected upstream while leaving operator wording intact. The closest comparator, Ahmed et al. \[1\], already combines Phi-2, QLoRA, local quantization and a structured multi-UAV command vocabulary. Their evaluation included a before-and-after quantization comparison. Our comparison concerns paired changes to mission-context representation and component-level error attribution. An implementation comparison under identical mission inputs remains open.

## 2.2. Edge quantization and independent validation

QLoRA reduces the training memory required to adapt a pretrained model by backpropagating through frozen 4-bit weights into low-rank adapters \[5\]. After merging, inference quantization is a separate transformation with its own accuracy and footprint trade-offs \[6\]. LMUCS \[2\] demonstrates a compact model on embedded hardware and reports accuracy on a native task with different commands and targets. We use its adapted results descriptively and use within-adapter pairing as the main precision comparison.

Constrained decoding can narrow the language of valid output sequences, as illustrated by incremental parsing in PICARD \[7\]. In drone coordination, TACOS uses state-conditioned reasoning and a separate execution layer \[8\]. Evidence-carrying mission admission contracts explicitly link mission clauses to supporting evidence and check them before admission \[9\]. The present rule layer applies analogous separation to a four-field command. Its evidence is empirical and version-specific. The analysis asks which logically distinct checks change admission decisions on fixed model outputs and what semantic errors remain.

# 3. System

## 3.1. Mission-phase conditioning

The system has an upstream mission-state representation, a parser and a downstream validator. Let s denote mission state, u the operator utterance, and φ = g(s) the active phase tag. The tag consists of a vocabulary item and a phase-specific payload, such as a reference location or a desired formation. The benchmark covers assembly, holding, formation reconfiguration, obstacle avoidance and site observation phases. Assembly and holding can provide a position, while reconfiguration supplies a formation under the command contract. The upstream component supplies the tag as context. The parser reads (u, φ) and proposes a command with a mode, a formation, a set of vehicle identifiers and a target. Figure 1 shows the data flow. The paired experiments evaluate the downstream response to supplied tags. Upstream phase estimation accuracy is outside those measurements.

<img src="media/image1.png" style="width:6.15in;height:1.7757in" alt="Flow from mission state and operator utterance to simulated command admission." />

Fig. 1. Command-processing path evaluated in this study. The offline tests score the parser proposal and validator decision separately. The simulated controller consumes accepted commands. Phase and utterance context are also available to the validator.

## 3.2. Parser adaptation and inference builds

We used Phi-2 (2.7B parameters) with supervised QLoRA \[5\]. The v5 training set contains 330 command examples, including the 109 pairs in the initial archived distributed model predictive control corpus. The archived configuration uses NormalFloat4 base weights with double quantization, bfloat16 computation, and rank-8 adapters with scaling parameter 16 and dropout 0.05 on the query, key, value and dense projections. The nominal learning rate is 2 × 10⁻⁴ with cosine decay, a 5% warm-up ratio and a paged 8-bit AdamW optimizer. Training uses 400 optimizer steps, an effective batch size of eight and a maximum sequence length of 256. The server study used seeds 20261027, 20261028 and 20261029. Each adapter was merged before export to the GGUF inference format. The precision configurations were FP16, Q8_0, Q6_K, Q5_K_M and Q4_K_M. Q4_K_M and Q5_K_M denote mixed-precision GGUF formats.

## 3.3. Validator and link state

The validator applies deterministic checks after decoding. It verifies schema and types, checks permitted action values and the geometric envelope, and traces numerical and vehicle-identifier values back to the utterance or explicit phase-derived allowances. It then checks agreement between the candidate and phase-dependent semantics. Any failed check blocks handoff of that proposal. A generic envelope can admit an action aimed at the wrong entity or group when values happen to be traceable. We therefore count accepted semantic errors separately.

The phase-message interface maintains freshness and monotonic timestamps. The archived link pilot used a two-second freshness window and a three-second fallback threshold. An offline proxy exercised a clean link, fixed delay, packet loss, brief disconnection and stale replay. These cases check link-state transitions and do not characterize network robustness across missions. The main SITL study instead tests the path from operator input to command admission and simulated execution under the recorded schedules.

# 4. Evaluation design

## 4.1. Frozen suites and phase intervention

The test suite contains 240 direct commands (Basic), 200 phase-conditioned commands (Phase) and 160 stress cases (Robust). The 33 unique Phase utterance strings also occur in the v5 training input corpus. Twenty-one of the 200 Phase items also repeat the full system and user text. The suite therefore mixes exact prompt repeats with new context instances for familiar wording. No Basic utterance was an exact match to a v5 training input. A separate 240-input intervention set consists of 80 mission cases, each rendered with an extended prose description, a key–value description of comparable word count, or a compact phase tag. Within each triplet, the expected four-field output is identical. The key–value descriptions were 12.5–14.5% shorter than the paired prose descriptions by whitespace-delimited word count. Mean lengths were 71.4 words for prose, 61.8 for key–value state and 3.9 for the compact condition. The compact tag changes both length and how directly the target state is expressed. The three conditions therefore test the representation as a package. Additional stress cases substitute valid but mismatched tags or present invalid tags. A separate v6lc run adds 120 long-description examples, raises the training context limit to 512 and retains the same nominal step budget.

## 4.2. Measures and units of analysis

Basic exact matching requires identical mode and formation, matching sorted vehicle identifiers and componentwise target error at most 10⁻³. The primary Phase and intervention metric measures target agreement under phase-specific axis tolerances, plus formation agreement for reconfiguration. The evaluator records mode and vehicle-identifier agreement and schema validity separately. A secondary composite requires the primary metric, subject agreement and schema validity on the same output. Robust compares against the reference behavior specified for each stress item. Schema validity and validator admission are separate outcomes. We report Wilson 95% intervals for individual paired-format proportions, with exact two-sided McNemar tests on discordant pairs. Three contrasts per build were examined retrospectively. Across both builds the six exact p values remain below 0.05 after Holm adjustment, conditional on the archived builds and recorded samples. The archived format runs did not fix the inference sampling seed. We report their observed variation across input conditions without treating quantized builds as independent training replicates.

The inference precision matrix comprises 39 evaluation cells. For each of three training seeds, the four quantized formats were evaluated on all three frozen suites and FP16 on Phase only. The server used an NVIDIA RTX 4090, PyTorch 2.5.1 with CUDA 12.1, a locally built llama.cpp and CUDA-enabled llama-cpp-python 0.3.36. The evaluator used a 512-token inference context, a 70-token generation cap and temperature 0.1, with inference seed 20260906. Prompts were identical across formats for each suite. The matrix’s Robust prompt snapshot differs from the local replay suite in 30 of 160 utterance strings, with identifiers and expected outcomes unchanged. We report each experiment against its own version. We summarize cell scores across training seeds using the sample standard deviation. The paired Q4_K_M–Q8_0 comparison is reported within each seed on the same 200 Phase items. No equivalence criterion was defined. Because the two builds in a pair share a trained adapter, this comparison isolates the export-precision change within the recorded build pipeline.

## 4.3. Validation replay and flight simulation

To compare validator revisions, we replayed frozen v5 Q8_0 outputs through both versions. We also replayed gold commands to check contract coverage independently of generated accuracy. We recorded the number of correct and incorrect outputs admitted and used all 160 robustness items as the denominator for the semantic residual rate. A separate four-vehicle experiment used AirSim and PX4 SITL in one Blocks scene. Across three model configurations, each configuration received the same 20 schedules of six commands (360 planned observations). We report admission over logged commands and tally missing observations separately. The six commands in a schedule are clustered, so the admission percentages and latency quantiles are descriptive. The experiment also reports complete-task success under the archived controller criterion. A later focused replay and rerun probe whether a reconfiguration-contract revision resolves the observed failure mode.

# 5. Results

## 5.1. Compact phase conditioning improves case-level matching

Table 1 reports matched outcomes. In the Q6_K build, the compact phase representation improved matching over the prose version by 55.0 percentage points. It improved matching over the key–value version by 42.5 points (2 pairs favored key–value and 36 favored the compact tag, exact p = 5.40 × 10⁻⁹). The Q8_0 build gave directionally consistent results (2 versus 41 discordances for key–value and phase tag, p = 2.15 × 10⁻¹⁰). When we also required subject agreement and schema validity, counts were 0/80, 6/80 and 41/80 for Q6_K, and 0/80, 5/80 and 43/80 for Q8_0. The composite retains the same required-formation criterion. Eight phase-tag prompts duplicate v5 training prompts exactly. Excluding their entire triplets leaves 72 cases. The prose, key–value and phase-tag counts are then 0, 9 and 42 for Q6_K and 0, 6 and 44 for Q8_0. This sensitivity check addresses exact repetition while retaining the shared command templates. The long structured variant modestly improved matching, while the compact state cue produced the largest difference. The design leaves label semantics, explicitness and length jointly varied.

Table 1. Target and required-formation matching on 80 paired mission cases per build. Parentheses show Wilson 95% intervals in percent.

| **Build**     | **Extended prose** | **Key–value state** | **Compact phase tag** |
|---------------|:------------------:|:-------------------:|:---------------------:|
| Phi-2 v5 Q6_K |   0/80 (0.0–4.6)   |  10/80 (6.9–21.5)   |   44/80 (44.1–65.4)   |
| Phi-2 v5 Q8_0 |   0/80 (0.0–4.6)   |   7/80 (4.3–17.0)   |   46/80 (46.6–67.7)   |

In the legal tag-substitution cases, proposals followed the substituted phase in 21/30 Q6_K, 19/30 Q8_0 and 12/30 Q4_K_M cases. The invalid-tag cases produced a fabricated command, as classified by the archived evaluator, in 23/25, 24/25 and 25/25 cases, respectively. This response to substituted tags shows dependence on the phase input and explains why an independent admission check must evaluate the resulting command. Neither perturbation estimates how often an upstream phase estimator errs.

Adding long-description supervision in the single v6lc run increased prose matching from 0/80 to 46/80 (57.5%), and secondary composite matching reached 25/80 in the prose condition. Basic exact matching fell from 240/240 to 199/240. With v6lc, matching on the compact variant was 38/80, compared with 44/80 for v5 Q6_K. The trial changed both training examples and the context limit, and the two models were assessed in archived runs without a fixed inference seed. It documents a trade-off for one training recipe and motivates multi-seed replication with separately controlled data and context length.

## 5.2. Quantization variation across training seeds

On the 200 Phase items, Q8_0 matched the target and required formation on 186, 175 and 136 items over the three seeds. Q4_K_M matched 184, 172 and 140. The paired changes were −1.0, −1.5 and +2.0 percentage points, yielding −0.17 ± 1.89 percentage points (mean ± sample SD). The secondary composite yielded the same paired changes. Exact within-seed McNemar p values were 0.500, 0.453 and 0.388. The data show small changes in either direction under the recorded server procedure, with limited precision at the training-seed level. Q8_0 performance across those seeds spanned 25.0 percentage points. With only three paired differences, formal claims about equivalence and precision effects on other models remain unresolved. Figure 2 shows all five formats by seed, and Table 2 reports the corresponding aggregate benchmark results.

<img src="media/image2.png" style="width:6.15in;height:2.38204in" alt="Line chart of phase matching by export precision for three training seeds. Between-seed spreads exceed within-seed Q4 versus Q8 changes." />

Fig. 2. Target and required-formation matching across five inference formats and three training seeds. Lines connect builds exported from the same trained adapter. Scores are based on 200 items per point. Q8→Q4 deltas are −1.0, −1.5 and +2.0 percentage points for seeds 20261027, 20261028 and 20261029, respectively.

Table 2. Server benchmark scores across three training seeds (mean ± sample SD, %). FP16 was evaluated on Phase only. Phase scores measure target and required formation.

| **Inference format** |   **Basic**   |   **Phase**   |  **Robust**  |
|----------------------|:-------------:|:-------------:|:------------:|
| FP16                 |       —       | 83.83 ± 14.60 |      —       |
| Q8_0                 | 100.00 ± 0.00 | 82.83 ± 13.14 | 14.17 ± 1.44 |
| Q6_K                 | 99.86 ± 0.24  | 82.67 ± 11.86 | 14.17 ± 1.91 |
| Q5_K_M               | 99.31 ± 1.20  | 80.67 ± 12.01 | 13.33 ± 0.95 |
| Q4_K_M               | 99.44 ± 0.96  | 82.67 ± 11.37 | 13.75 ± 3.25 |

An earlier archived export exhibited a 16.5-point Q4–Q8 deficit on Phase. Re-export of the corresponding adapter gave a 6.0-point deficit, and the same ordering did not hold in every server seed. For one shared nominal training seed, the local and server Q8 builds scored 54.5% and 93.0%. Environment and library versions changed together, so the discrepancy cannot be allocated to any single component. These differences motivate preserving model hashes, conversion versions, realized training configurations and item-level outputs alongside scores.

An exploratory same-data Qwen2.5-0.5B comparison differed from Phi-2 in base model family and used one training seed. Its Q8 and Q4 Phase scores were 35.5% and 21.5%. In a separately adapted LMUCS test using three examples and schema-constrained output, Basic yielded 205/240 matches and Phase yielded 0/200. These results reflect the particular adaptation and evaluation interface, while the original LMUCS benchmark reports results on its own task \[2\]. A multi-seed, matched-budget comparison across model families would improve attribution of differences to model size and quantization.

## 5.3. Validator replay and simulated command admission

In the October 28 replay of frozen v5 Q8_0 outputs, the revised validator admitted all 440 gold commands from Basic and Phase. It also admitted 115/116 generated Phase outputs that passed the primary metric and 0/84 that failed it. On Robust, semantic residuals fell from 25/160 to 13/160 on the same predictions after the contract revision. Thirteen accepted errors remained, comprising nine unknown-phase cases and four long-context cases. These counts demonstrate the distinction between explicit rule compliance and full semantic correctness. The release with the replayed contract still admitted some commands containing unknown phase labels.

The offline phase-link pilot exercised all five scenarios. In the disconnection case the state machine entered fallback once. Stale replay produced 30 stale-message rejections under the tested injection schedule. These observations cover deterministic pilot scenarios. The pilot did not estimate rates over independent communication traces or vehicle missions.

Table 3. Command admission and latency in four-vehicle software-in-the-loop simulation. Admission uses observed commands. Complete task success is counted by episode.

| **Parser build** | **Admitted / logged (%)** | **Missing** | **Latency p50 / p95 (ms)** | **Complete tasks** |
|----|:--:|:--:|:--:|:--:|
| Phi-2 v5 Q5_K_M | 61/120 (50.8) | 0 | 613 / 781 | 0/20 |
| Phi-2 v5 re-export Q4_K_M | 62/116 (53.4) | 4 | 651 / 742 | 0/20 |
| Qwen2.5-0.5B Q8_0 | 23/119 (19.3) | 1 | 293 / 427 | 0/20 |

Table 3 shows that the pipeline processed 355 of 360 scheduled commands. The reported admission rates are for individual model artifacts running in the same scene, with the schedule as the grouping unit. An exploratory paired bootstrap resampled the 20 schedule IDs with replacement across configurations (100,000 replicates, seed 20261119, percentile intervals). For Q5 minus Q4, the admission difference was −2.62 percentage points (95% interval −10.76 to 5.00). Q5 minus Qwen was 31.51 points (24.63 to 39.17). Counting missing slots as non-admissions gave differences of −0.83 and 31.67 points, respectively. Some episode horizons differed, and overall task comparisons are descriptive. The controller’s complete-task criterion was unmet in all 60 episodes. The simulation demonstrates the command admission interface and exposes downstream execution limitations. The recorded response latencies characterize this simulation software stack and compute platform.

Reconfiguration isolates a further distinction. In the original runs, all three builds had zero accepted reconfiguration commands. An offline replay of the revised contract accepted 40/40 reference reconfiguration commands. A focused rerun after the revision yielded zero admissions among 20 reconfiguration opportunities for each build, with model outputs failing to match the expected target or command fields. Thus the oracle replay verifies removal of an interface inconsistency, while the rerecorded outputs show a persistent parser failure on this scenario.

# 6. Discussion

## 6.1. What the phase interface changes

With a compact tag, the parser sees an explicit state cue instead of reconstructing the state from a lengthy description. The structured variant’s modest improvement and the long-context adaptation trial are consistent with a role for input distribution and target explicitness. They cannot apportion the measured gain among the cue’s length, vocabulary, payload and alignment with training. A stronger mechanism test would match short phase and non-phase encodings by token count and payload, then vary phase correctness under the same trained parser. The present evidence supports the compact interface on the evaluated mission cases. Its utility will depend on the upstream phase generator and on the cost of stale or wrong context.

## 6.2. Separate parser accuracy, admission and execution

The Phase results show higher reference matching given explicit conditioning. The Robust and SITL results illustrate the consequences of incorrect context, remaining errors and control limitations. Command validation can enforce specific rules exactly for a specified input contract. Determining the intended entity and action can also require explicit semantic binding. In field use, the phase source, controller dynamics, freshness contract and independent verification all affect system behavior. The relatively low Robust scores and zero complete-task successes limit what the current setup can establish about flight performance and robustness.

A separate 3D formation study concerns phase-aware training-time policy updates, a distinct intervention from inference-time command conditioning. Five methods with ten seeds each achieved 100% success and zero recorded collisions in the final training window of the simplified simulator. In a follow-up ten-seed comparison, the phase-aware variant’s mean pairwise formation error was 1.249 m compared with 1.613 m for the baseline (paired change −0.364 m, Holm-adjusted p = 0.210). This ancillary finding identifies a saturated evaluation endpoint and limits extrapolation of the command-parsing results to learned formation control.

## 6.3. Generalizability and reproducibility

The benchmark uses generated templates and a fixed contract. The matched intervention set shares a reference mapping within each case, reducing between-case variation at the cost of testing a narrow family of prompts. The corpus-based replay audits a single parser artifact and specified rule versions. The matching utterances between the training corpus and the Phase suite limit claims about generalization to new operator phrasing. Build-to-build differences suggest a need to archive realized training environments. Independent template families, multi-seed comparator models, schedule-level inference and a controller test with independent initial conditions would address different uncertainty sources. The present study establishes a command-level result in software-in-the-loop simulation. Physical flight and comparisons of power, memory and latency on embedded devices remain outside the experiment.

# 7. Conclusion

A compact mission-phase representation improved target and required-formation matching over long prose and long structured state for two archived Phi-2 inference builds. Across three independently fine-tuned adapters, 4-bit versus 8-bit export caused small bidirectional changes on the Phase benchmark in the recorded server environment. Replaying a validator revision on fixed outputs reduced accepted semantic errors while leaving a measurable residual. In software-in-the-loop simulation, command admission and complete-task performance diverged. The results support evaluating context representation, export precision, validation and execution as separate components of a language-mediated UAV command interface.

# Data availability

The experiment archive contains frozen benchmark items, archived parser outputs for the format intervention, the server quantization matrix, validator replay records and software-in-the-loop command summaries. The retained GGUF weights and complete runtime environment vary by configuration. The corresponding artifacts are retained in the project archive.

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

OpenAI Codex was used to assist with organizing the archived evidence and drafting the manuscript. Author review and final confirmation are pending.

# References

\[1\] A. Ahmed, L. Wang, J. Kim, J. Jin, K. Cho, C. Kwon, D.J. Lee, LLM-guided distributed model predictive control for decentralized UAV formations, IEEE Access 14 (2026) 15226–15240. doi:10.1109/ACCESS.2025.3642325.

\[2\] P. Wang, Z. Shuai, K. Wang, Q. Li, L. Liu, F. Ye, J. Shuai, LMUCS: Lightweight LLM-driven UAV control system with multimodal perception for autonomous material search and localization, Aerosp. Sci. Technol. 177 (2026) 112949. doi:10.1016/j.ast.2026.112949.

\[3\] S.H. Vemprala, R. Bonatti, A. Bucker, A. Kapoor, ChatGPT for robotics: Design principles and model abilities, IEEE Access 12 (2024) 55682–55696. doi:10.1109/ACCESS.2024.3387941.

\[4\] G. Chen, X. Yu, N. Ling, L. Zhong, TypeFly: Low-latency drone planning with large language models, IEEE Trans. Mobile Comput. 24 (2025) 9068–9079. doi:10.1109/TMC.2025.3561282.

\[5\] T. Dettmers, A. Pagnoni, A. Holtzman, L. Zettlemoyer, QLoRA: Efficient finetuning of quantized LLMs, in: Advances in Neural Information Processing Systems 36, 2023, pp. 10088–10115. doi:10.52202/075280-0441.

\[6\] T. Dettmers, L. Zettlemoyer, The case for 4-bit precision: k-bit inference scaling laws, in: Proceedings of the 40th International Conference on Machine Learning, PMLR 202, 2023, pp. 7750–7774.

\[7\] T. Scholak, N. Schucher, D. Bahdanau, PICARD: Parsing incrementally for constrained auto-regressive decoding from language models, in: Proceedings of EMNLP, 2021, pp. 9895–9901. doi:10.18653/v1/2021.emnlp-main.779.

\[8\] A. Nazzari, F. Rubinacci, M. Lovera, TACOS: Task agnostic coordinator of a multi-drone system, Drones 10 (2026) 251. doi:10.3390/drones10040251.

\[9\] Z. Huang, G. Wei, G. Wang, X. Liu, H. Sun, X. Han, H. Yuan, Evidence-carrying mission admission contracts for natural-language UAV task submission, Drones 10 (2026) 708. doi:10.3390/drones10090708.
