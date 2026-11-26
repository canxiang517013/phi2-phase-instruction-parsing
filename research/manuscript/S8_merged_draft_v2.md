Mission-state representation and command validation for quantized language-model UAV interfaces in multi-UAV simulation

## Abstract

Natural-language interfaces can translate operator requests into structured unmanned aerial vehicle (UAV) commands, but parser performance depends on how mission state is represented, and command admission does not guarantee task completion. This study evaluates a 2.7-billion-parameter Phi-2 parser, an independent command validator, and a four-UAV software-in-the-loop (SITL) pipeline. In an archived 80-case representation intervention, compact phase-tag prompts achieved 44/80 and 46/80 target-and-required-formation matches for Q6_K and Q8_0, respectively, compared with 0/80 for extended prose and 10/80 and 7/80 for structured key–value descriptions. Because input length, explicitness, and vocabulary varied together, this comparison does not isolate an independent phase-specific effect.

A subsequent fixed-seed controlled ablation compared phase-tag prompts with a neutral task-state representation. Among 48 tokenizer-parity-valid Q8_0 pairs from the ASSEMBLE, HOLD, and RECON task families, phase-tag prompts achieved 32/48 matches (66.7%), compared with 37/48 (77.1%) for neutral state prompts. The paired difference was −10.42 percentage points (Newcombe Method 10, 95% CI: −22.82 to +2.23 percentage points; exact McNemar p = 0.180; Holm-adjusted p = 0.359). The result did not establish the preregistered minimum advantage of 10 percentage points for phase-specific tags. Thirty-two of the 80 cases, belonging to OBSTACLE_AVOID and RECONFIGURE, were excluded from confirmatory pairing because tokenizer parity remained unattainable after the preregistered redesign.

Across three training seeds, the mean paired Q4_K_M–Q8_0 difference in phase matching was −0.17 ± 1.89 percentage points. Offline replay of frozen outputs reduced accepted semantic errors from 25/160 to 13/160. In four-vehicle SITL simulation, all 60 episodes failed to meet the complete-task success criterion. A held-out evaluation across ten novel command families showed strongly category-dependent generalization — ranging from near-ceiling performance in some categories to severe degradation in others (3/36 in one category, driven by a systematic altitude bias) — and provided no evidence of an independent phase-tag benefit on novel phrasing.

These results motivate evaluating mission-state representation, semantic validation, and vehicle execution as separate components of language-mediated UAV interfaces. They do not establish an independent performance advantage of phase-specific vocabulary or demonstrate flight readiness.

**Keywords:** Unmanned aerial vehicles; Mission-state representation; Natural-language command parsing; Quantization; Command validation; Software-in-the-loop simulation

# 1. Introduction

This study investigates how mission-state representations influence structured command generation and how the resulting commands behave when passed through independent validation and simulated execution. For operators of small multi-UAV systems, the practical question is not whether a language model can produce plausible commands, but which parts of the language-to-command pipeline can be trusted, at what computational cost, and with what independently verified guarantees.

Three research questions guide the investigation:

- **RQ1:** How do alternative mission-state representations affect command matching, and does phase-specific vocabulary provide a practically meaningful advantage over a token-parity-valid neutral state representation?
- **RQ2:** How does inference quantization affect phase-conditioned command matching across independently trained adapters?
- **RQ3:** Which semantic errors remain after independent validation, and how does command admission relate to complete-task performance in multi-UAV simulation?

Ahmed et al. \[1\] fine-tuned Phi-2 with quantized low-rank adaptation (QLoRA) to generate structured formation commands, quantized it for local inference, and coupled it with distributed model predictive control. Wang et al. \[2\] combined lightweight models, low-rank adaptation and quantization for on-device UAV instruction parsing and executed a material-search task. Building on this class of interfaces, we study an upstream representation decision. We compare three encodings of the same mission case and follow the resulting commands through a separately measured validation and simulation pipeline.

The study makes three contributions.

First, it provides a paired evaluation of mission-state representations and a controlled ablation of phase-specific vocabulary. The results distinguish the observed performance of compact and explicit task-state inputs from the additional benefit attributable specifically to phase labels.

Second, it quantifies inference-precision variation within independently trained Phi-2 adapters, separating export-quantization changes from training-seed variation.

Third, it evaluates a layered command-processing interface comprising structured parsing, deterministic validation, and multi-UAV software-in-the-loop execution. By reporting validation residuals and complete-task outcomes separately, the study characterizes the limitations of command-level acceptance as an indicator of system-level performance.

# 2. Related work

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

### 4.4. Controlled mission-state representation ablation

To distinguish the contribution of phase-specific vocabulary from that of compact and explicit state presentation, an additional controlled ablation (E20) was conducted using 80 matched mission cases.

The phase-tag condition (C-replay) reproduced the archived phase-tag prompts using a fixed inference seed and identical model artifacts. The neutral state condition (B′) preserved the corresponding payload fields and their ordering while replacing phase-specific labels with neutral state descriptions. Tokenizer parity was evaluated on the complete model input, with a maximum permitted difference of two tokens.

A synonym-tag condition (D′) examined sensitivity to alternative phase labels. A counterfactual condition (E′) replaced the original phase payload with a different value within the permitted phase domain and was treated exclusively as a descriptive phase-sensitivity probe.

The confirmatory analysis was restricted to the Q8_0 build and comprised two preregistered comparisons, C-replay versus B′ and C-replay versus D′, with Holm adjustment across the two-comparison family. The minimum practically meaningful advantage was specified as 10 percentage points. Newcombe paired confidence intervals and exact McNemar tests were used for the confirmatory comparisons.

Tokenizer parity could not be achieved for 32 cases, comprising 16 OBSTACLE_AVOID and 16 RECONFIGURE cases, even after one preregistered redesign of the neutral-state wording. These cases were excluded from the confirmatory paired analysis and retained for descriptive reporting. Consequently, the confirmatory inference applies only to ASSEMBLE, HOLD, and RECON cases.

# 5. Results

## 5.1. Representation effects and controlled phase-vocabulary ablation

The archived representation intervention showed higher observed target-and-required-formation matching under compact phase-tag prompts than under extended prose and structured key–value descriptions.

For Q6_K, matching counts were 0/80, 10/80, and 44/80 for extended prose, key–value state, and compact phase tags, respectively. For Q8_0, the corresponding counts were 0/80, 7/80, and 46/80.

However, these conditions jointly varied input length, explicitness, and vocabulary. Therefore, the archived comparison cannot independently attribute the observed differences to phase-specific semantics.

The E20 controlled ablation addressed this limitation by comparing phase-tag prompts with token-parity-valid neutral state prompts.

For Q8_0, the C-replay aggregate matching rate was 46/80 (57.5%). Within the 48 tokenizer-parity-valid pairs, the matching rates were 32/48 (66.7%) for C-replay and 37/48 (77.1%) for B′.

**Table 1. Paired outcomes for the Q8_0 controlled comparison between phase-tag prompts (C-replay) and neutral state prompts (B′).**

| Paired outcome                 | Count |
| ------------------------------ | ----- |
| Both conditions correct        | 30    |
| C-replay correct, B′ incorrect | 2     |
| C-replay incorrect, B′ correct | 7     |
| Both conditions incorrect      | 9     |
| Total valid pairs              | 48    |

The paired outcomes are shown in Table 1. The paired difference was:

Δ(C-replay − B′) = −10.42 percentage points.

The 95% confidence interval calculated using Newcombe's paired Method 10 was −22.82 to +2.23 percentage points. The exact two-sided McNemar test yielded p = 0.1797, with a Holm-adjusted p-value of 0.3594.

The upper confidence limit was below the preregistered minimum advantage of +10 percentage points. Thus, the preregistered criterion for evidence against a practically meaningful phase-specific advantage was met.

This result does not demonstrate statistical equivalence between the two representations. Rather, it indicates that the experiment did not establish the specified minimum advantage for phase-specific vocabulary.

The confirmatory comparison was limited to three task families. The 32 excluded cases from OBSTACLE_AVOID and RECONFIGURE were retained for descriptive reporting but were not used to support confirmatory claims.

The Q6_K build was treated as a repeated validation rather than an independent confirmatory training replicate. Its aggregate results were reported separately.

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

## 5.4. Descriptive phase-sensitivity probe

The E′ counterfactual condition was designed to examine whether model outputs responded to changes in the supplied phase payload.

The probe yielded zero matches to the original reference target among 80 cases. Sixteen outputs matched the injected payload, while the validator accepted 42 outputs.

These counts are descriptive only. For neutral operator instructions, the original target may not be inferable after replacing the phase payload. Therefore, following the injected payload cannot automatically be classified as a semantic error, and the validator acceptance count does not establish flight safety or task correctness.

The E′ results are consequently excluded from confirmatory accuracy comparisons and from safety claims.

## 5.5. Held-out generalization across command families

A held-out evaluation examined generalization to ten macro command families spanning all five task categories, constructed from template structures and vocabulary absent from the training data. The frozen condition set contained 120 design slots comprising 118 unique tasks (58 phase cases and 60 basic cases). After dual rendering of the phase cases, each of three regenerated Q8_0 models was evaluated on 180 conditions, yielding 540 frozen inference records under a fixed inference seed.

Under the preregistered phase-primary criterion, which checks target coordinates within category-specific tolerances (and formation for RECONFIGURE) but does not constrain the command subject, the models answered 49/60, 49/60, and 25/60 phase cases correctly; the cross-seed aggregate was 123/180 (68.3%), reported as a descriptive statistic. Adding the subject constraint (mode and UAV enumeration) yielded a joint primary-plus-subject criterion with 42/60, 42/60, and 19/60 correct (aggregate 103/180, 57.2%). This joint criterion does not constitute complete-command exact matching, because formation remains unconstrained for non-RECONFIGURE cases.

Basic-layer exact matching degraded sharply: 8/60, 6/60, and 23/60 (aggregate 37/180, 20.6%), against in-domain rates of 100% for all three seeds.

Failure was strongly category-dependent. HOLD was answered in 36/36 cases, RECON in 31/36, OBSTACLE_AVOID in 30/36, RECONFIGURE in 23/36, and ASSEMBLE in only 3/36 (8.3%). Field-level diagnostics showed that 28 of the 33 ASSEMBLE failures were target-z errors in which x and y remained within tolerance; 23 of these outputs used exactly z = 15.0, the RECON altitude constant, instead of the ASSEMBLE contract value of 5.0. These counts are descriptive; they indicate a systematic altitude bias but do not by themselves establish cross-phase representational contamination.

Basic-layer failures were dominated by two field-level behaviors. Formation accounted for 92 of 143 first-error observations: on multi-UAV templates without a formation word, the model emitted named formations (wedge in 70 cases, line in 22) where the contract specifies "free". Mode accounted for 50 observations, of which 47 were single-UAV commands headed by collective nouns ("Wing 2", "Cohort of UAV 3") answered with swarm, indicating reliance on the collective noun as a surface cue rather than on the UAV enumeration. UAV enumeration was the first error in only one case.

Within the 36 token-parity-valid pairs per seed, restricted to families F01–F06, the paired difference C − B′ was +1/36 (+2.78 percentage points) in all three seeds, with exact two-sided McNemar p = 1.0. This analysis is exploratory. It provides no evidence of an independent phase-tag benefit on held-out templates; the number of discordant pairs (1, 1, and 3) is too small to establish the absence of such a benefit.

Several post hoc sensitivity analyses were reported as descriptive robustness checks. Retaining one case from each duplicated RECONFIGURE pair (two identical input pairs were disclosed after the frozen evaluation) yielded 119/174 (68.39%); fully excluding both identifiers of the previewed F07 input also yielded 119/174; and excluding the two families whose collective vocabulary depends on a post hoc semantic adjudication (F07/F08) yielded 100/144 (69.44%). None of these alter the direction of the category-level findings.

The evaluation was admitted through a post hoc authorization process: the dataset revision and single-case preview were approved after disclosure, the absence of a pre-run dual sign-off record was permitted after the fact, and the collective-vocabulary interpretation for two families was adjudicated post hoc. Accordingly, all E21 results are reported as descriptive and exploratory evidence rather than confirmatory results.

# 6. Discussion

## 6.1. Compact and explicit mission-state representation versus phase-specific vocabulary

The archived representation intervention showed that compact phase-tag prompts were associated with higher target-matching rates than extended prose and structured key–value descriptions. However, those conditions simultaneously changed input length, vocabulary, explicitness, and the alignment between input structure and the training distribution. The original comparison therefore evaluated a representation package rather than an isolated phase-vocabulary mechanism.

The controlled E20 ablation provides a more specific assessment. In the 48 tokenizer-parity-valid Q8_0 pairs, the neutral state representation achieved 77.1% matching, compared with 66.7% for the phase-tag representation. The paired difference was −10.42 percentage points, with a Newcombe paired 95% confidence interval of −22.82 to +2.23 percentage points.

The confidence interval excluded the preregistered minimum advantage of 10 percentage points. Accordingly, the present evidence does not establish an independent performance benefit attributable to phase-specific vocabulary over the tested neutral state representation.

This finding does not establish equivalence between the two representations. Nor does it imply that phase information is unnecessary. Rather, it suggests that the observed matching performance may depend more strongly on the compactness and explicit presentation of task-relevant payload information than on the specific vocabulary used to label the mission phase.

The scope of this conclusion is restricted to the three task families included in the confirmatory analysis. OBSTACLE_AVOID and RECONFIGURE were excluded because the tokenizer-parity requirement could not be satisfied after the preregistered redesign. Whether the same relationship holds for these task families remains unresolved.

An additional limitation is that the upstream mission-state generator was not evaluated. The parser's response to a supplied phase tag does not establish that the upstream component can estimate the correct phase or maintain a valid state under delayed or erroneous observations.

The engineering implication is therefore not that phase-specific vocabulary is universally beneficial, but that mission-state interfaces should expose task-relevant information in a compact and explicit form, while independently verifying its provenance, freshness, and consistency before command admission.

## 6.2. Separate parser accuracy, admission, and execution

The results reinforce the distinction between three stages of a language-mediated UAV interface: command generation, semantic admission, and vehicle execution.

The archived validator replay reduced accepted semantic errors from 25/160 to 13/160 on the same frozen robustness outputs. Nevertheless, residual errors remained after the contract revision.

In the four-vehicle SITL experiment, all 60 episodes failed to satisfy the complete-task success criterion, despite measurable command admission. This discrepancy demonstrates that command-level acceptance is not a sufficient measure of successful multi-UAV execution.

The observed results should therefore be interpreted within the tested simulation environment and controller configuration. They do not establish reliable flight execution or physical safety.

A separate 3D formation study concerns phase-aware training-time policy updates, a distinct intervention from inference-time command conditioning. Five methods with ten seeds each achieved 100% success and zero recorded collisions in the final training window of the simplified simulator. In a follow-up ten-seed comparison, the phase-aware variant’s mean pairwise formation error was 1.249 m compared with 1.613 m for the baseline (paired change −0.364 m, Holm-adjusted p = 0.210). This ancillary finding identifies a saturated evaluation endpoint and limits extrapolation of the command-parsing results to learned formation control.

## 6.3. Category-dependent generalization failure

The held-out evaluation indicates that parser generalization across command phrasing is strongly category-dependent rather than uniform. Aggregate held-out accuracy concealed a split between near-ceiling categories (HOLD 36/36, RECON 31/36, OBSTACLE_AVOID 30/36) and severe degradation (ASSEMBLE 3/36). The ASSEMBLE failures were concentrated in a single field: the altitude coordinate. The model produced the RECON altitude constant (z = 15.0) in 23 of 28 parsable failures instead of the ASSEMBLE contract value of 5.0, while horizontal coordinates remained within tolerance. This pattern is reported as a systematic altitude bias; whether it reflects cross-phase contamination of the internal state prior is a hypothesis that the present data cannot confirm.

The basic-layer failures reveal a complementary failure mode at the subject field. When single-UAV commands were headed by held-out collective nouns, the model returned the swarm mode in 47 of 50 mode errors, apparently keying on the collective noun as a surface form rather than parsing the UAV enumeration. Conversely, on multi-UAV templates without a formation word, it produced named formations instead of the contract value "free". Together, these behaviors suggest that, outside the training distribution, the model's field-level outputs are governed partly by lexical and structural cues of the template rather than by the compositional semantics of the instruction.

Two interface-design implications follow. First, validation of language-mediated command interfaces cannot rely on in-domain aggregate accuracy; field-level, category-resolved evaluation is required, because a single category (here, ASSEMBLE) can fail almost completely while others remain at ceiling. Second, gold-value contracts must keep their semantic authority traceable: where held-out vocabulary exceeds the explicitly supported lexicon, contract values rest on task-context conventions rather than demonstrated lexical parsing, and this dependence should be disclosed rather than absorbed into reported accuracy.

The exploratory paired comparison extends the E20 conclusion qualitatively to novel templates. The phase-tag representation was nominally ahead of the neutral-state representation by the same small margin (+2.78 percentage points) in all three seeds, but with almost no discordant pairs, the estimate carries no evidential weight. No independent benefit of phase-specific vocabulary was observed on held-out phrasing, and the experiment was far too imprecise to establish one.

Together, the controlled ablation and the held-out comparison jointly bound the claim. Neither experiment establishes an independent performance benefit of phase-specific vocabulary, and neither demonstrates equivalence between the two representations; what they jointly support is that the observed matching performance of this interface rests primarily on compact, explicit task-state presentation and contract-bound targets, with category-specific failure as the dominant held-out behavior.

## 6.4. Generalizability and reproducibility

The benchmark uses generated templates and a fixed contract. The matched intervention set shares a reference mapping within each case, reducing between-case variation at the cost of testing a narrow family of prompts. The corpus-based replay audits a single parser artifact and specified rule versions. The matching utterances between the training corpus and the Phase suite limit claims about generalization to new operator phrasing; a held-out evaluation of ten novel command families (Section 5.5) partially addresses this gap and reports strongly category-dependent results. Build-to-build differences suggest a need to archive realized training environments. Independent template families, multi-seed comparator models, schedule-level inference and a controller test with independent initial conditions would address different uncertainty sources. The present study establishes a command-level result in software-in-the-loop simulation. Physical flight and comparisons of power, memory and latency on embedded devices remain outside the experiment.

# 7. Limitations

Several limitations define the scope of the findings.

First, the confirmatory E20 comparison included only 48 tokenizer-parity-valid pairs from three task families. The remaining 32 cases, comprising OBSTACLE_AVOID and RECONFIGURE, were excluded after the preregistered tokenizer-parity redesign failed. Consequently, the confirmatory conclusion cannot be generalized to the complete five-family benchmark.

Second, the controlled comparison did not establish equivalence between phase-tag and neutral-state representations. The confidence interval rules out the preregistered minimum advantage under the evaluated conditions, but smaller effects remain possible.

Third, the evaluation used a single model family and a fixed command contract. Generalization to other model architectures, independently generated mission templates, and unseen operator language requires further evaluation.

Fourth, the upstream phase-estimation component was not independently evaluated. The present results concern parser responses to supplied state information rather than the reliability of mission-state estimation itself.

Fifth, the SITL evaluation used one simulation scene and yielded zero complete-task successes across 60 episodes. Physical flight experiments, independent environmental conditions, and broader controller validation remain necessary before making claims about operational deployment.

Finally, inference-performance measurements were obtained using the recorded server environment. They do not constitute embedded-platform or onboard deployment validation.

Seventh, the held-out evaluation (E21) used a single generator's template families, and its frozen condition set contained only 118 unique tasks after two duplicated RECONFIGURE input pairs were disclosed; deduplication and family-exclusion sensitivities were reported, but the per-family sample sizes (18 observations aggregated across seeds, or 15 after exclusions) bound the precision of all family-level statements. All cross-seed aggregates are descriptive statistics and were not treated as independent observations.

Eighth, several process authorizations for E21 occurred after the evaluation rather than before it: the dataset revision and a single-case preview were approved after disclosure, the absence of a pre-run dual sign-off record was permitted after the fact with retrospective attestations retained, and the collective-vocabulary interpretation for two families was adjudicated post hoc. These facts are disclosed in full. They do not change any frozen data or reported number, but they bound the evidential status of E21 to descriptive and exploratory research evidence rather than confirmatory results, and the same caution applies to any reuse of these numbers.

# 8. Conclusion

This study evaluated mission-state representation, inference quantization, independent command validation, and simulated execution in a language-mediated multi-UAV command interface.

The archived representation comparison showed higher observed matching under compact phase-tag prompts than under extended prose and structured key–value descriptions. However, a subsequent controlled ablation did not establish the preregistered minimum advantage of phase-specific vocabulary over a tokenizer-parity-valid neutral state representation. The resulting evidence supports a more cautious interpretation: compact and explicit task-state presentation is a relevant interface design choice, whereas an independent performance benefit from phase-specific vocabulary remains unestablished.

The three-seed quantization comparison showed small bidirectional differences between Q4_K_M and Q8_0 under the recorded inference procedure. Independent validator replay reduced accepted semantic errors but did not eliminate them. In SITL simulation, command admission remained distinct from complete-task success, with no successful episodes under the tested controller criterion. A held-out evaluation across ten command families further showed that generalization degrades in a strongly category-dependent manner — with near-ceiling performance in some categories and severe field-level failure in others (most notably a systematic altitude bias in ASSEMBLE) — and provided no evidence of an independent benefit from phase-specific vocabulary on novel phrasing.

Taken together, the findings support treating mission-state representation, semantic validation, and vehicle execution as separate components of language-mediated UAV interfaces. Further evaluation across independent template families, additional model architectures, and physical flight environments is required to establish broader applicability.

# Data availability

The experiment archive contains frozen benchmark items, archived parser outputs for the format intervention, the server quantization matrix, validator replay records and software-in-the-loop command summaries. The retained GGUF weights and complete runtime environment vary by configuration. The corresponding artifacts are retained in the project archive.
Held-out evaluation conditions, frozen item-level outputs, scoring and verification code, and audit packages for the ten-command-family evaluation are likewise retained in the project archive.


# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

OpenAI Codex was used to assist with organizing the archived evidence and drafting the manuscript. Author review and final confirmation are pending.

# References



[1] A. Ahmed, L. Wang, J. Kim, J. Jin, K. Cho, C. Kwon, D.J. Lee, LLM-guided distributed model predictive control for decentralized UAV formations, IEEE Access 14 (2026) 15226–15240. doi:10.1109/ACCESS.2025.3642325.

[2] P. Wang, Z. Shuai, K. Wang, Q. Li, L. Liu, F. Ye, J. Shuai, LMUCS: Lightweight LLM-driven UAV control system with multimodal perception for autonomous material search and localization, Aerosp. Sci. Technol. 177 (2026) 112949. doi:10.1016/j.ast.2026.112949.

[3] S.H. Vemprala, R. Bonatti, A. Bucker, A. Kapoor, ChatGPT for robotics: Design principles and model abilities, IEEE Access 12 (2024) 55682–55696. doi:10.1109/ACCESS.2024.3387941.

[4] G. Chen, X. Yu, N. Ling, L. Zhong, TypeFly: Low-latency drone planning with large language models, IEEE Trans. Mobile Comput. 24 (2025) 9068–9079. doi:10.1109/TMC.2025.3561282.

[5] T. Dettmers, A. Pagnoni, A. Holtzman, L. Zettlemoyer, QLoRA: Efficient finetuning of quantized LLMs, in: Advances in Neural Information Processing Systems 36, 2023, pp. 10088–10115. doi:10.52202/075280-0441.

[6] T. Dettmers, L. Zettlemoyer, The case for 4-bit precision: k-bit inference scaling laws, in: Proceedings of the 40th International Conference on Machine Learning, PMLR 202, 2023, pp. 7750–7774.

[7] T. Scholak, N. Schucher, D. Bahdanau, PICARD: Parsing incrementally for constrained auto-regressive decoding from language models, in: Proceedings of EMNLP, 2021, pp. 9895–9901. doi:10.18653/v1/2021.emnlp-main.779.

[8] A. Nazzari, F. Rubinacci, M. Lovera, TACOS: Task agnostic coordinator of a multi-drone system, Drones 10 (2026) 251. doi:10.3390/drones10040251.

[9] Z. Huang, G. Wei, G. Wang, X. Liu, H. Sun, X. Han, H. Yuan, Evidence-carrying mission admission contracts for natural-language UAV task submission, Drones 10 (2026) 708. doi:10.3390/drones10090708.

[10] Aghaee F.; Shaker H. R., RB-LLM Control: An intelligent control framework with rule-based large language model decision-making, Aerosp. Sci. Technol. 168 (2026) 111259. doi:10.1016/j.ast.2025.111259.

[11] Zeng S.; Hu Z.; Lin Q.; Zhou Q., LLM-driven hyper-heuristic optimization for integrated internal-external trajectory design, Aerosp. Sci. Technol. 180 (2027) 114077. doi:10.1016/j.ast.2026.114077.

[12] S. Zhang, et al., MultiUAV-Plat: An LLM-oriented platform, benchmark and framework for multi-UAV intelligence, arXiv preprint arXiv:2606.31073 (2026).

[13] Yu H.; Wang C.; Niu Y.; Wu L., MUTP-LLM: Empowering Multi-UAV Task Planning with Large Language Models, Guid. Navig. Control 05 (2025) 477-489. doi:10.1142/s2737480725500347.

[14] Wang W.; Li Y.; Jiao L.; Yuan J., Ro-SLM: Onboard Small Language Models for Robot Task Planning and Operation Code Generation, Findings of the Association for Computational Linguistics: ACL 2026  (2026) 34436-34460. doi:10.18653/v1/2026.findings-acl.1720.

[15] Ferrag M. A.; Lakas A.; Debbah M., <i>α</i>
                    <sup>3</sup>
                    -Bench: A Unified Benchmark of Safety, Robustness, and Efficiency for LLM-Based UAV Agents Over 6G Networks, IEEE Open J. Intell. Transp. Syst. 7 (2026) 1851-1874. doi:10.1109/ojits.2026.3713296.

[16] S. Yin, et al., SafeAgentBench: A benchmark for safe task planning of embodied LLM agents, arXiv preprint arXiv:2412.13178 (2024).

[17] Ali M. A.; Maqsood A.; Athar U.; Ali S., Benchmarking control strategies for UAV swarms: Centralized, decentralized, or federated reinforcement learning, Aerosp. Sci. Technol. 170 (2026) 111539. doi:10.1016/j.ast.2025.111539.

[18] Oh J.; Choi S., Controller-guided multi-agent reinforcement learning for cooperative guidance and control of multi-UAV systems, Aerosp. Sci. Technol. 180 (2027) 113802. doi:10.1016/j.ast.2026.113802.

[19] Sheng Z.; Yang H.; Song P.; Yang S.; Wang J., Towards resilience optimization: Distributed task replanning of multi-UAV system under complex terrain, individual destruction and constrained communication, Aerosp. Sci. Technol. 168 (2026) 110791. doi:10.1016/j.ast.2025.110791.

[20] Zhang B.; Wu L.; Zhuang X.; Zhu Y., OAPO: Online augmented policy optimization for multi-constrained UAV swarm radar countermeasures, Aerosp. Sci. Technol. 178 (2026) 113107. doi:10.1016/j.ast.2026.113107.

[21] Li S.; Wang S.; Zhang Y.; Wang X.; Zhang Y.; Wu W.; Chen R.; Mu R., Distributed bearing-based fault-tolerant formation control of fixed-wing UAV swarm with prescribed performance, Aerosp. Sci. Technol. 168 (2026) 110897. doi:10.1016/j.ast.2025.110897.

[22] Li Y.; Zhang P.; Wang Z.; Wang Y.; Li Z.; Liu J.; Han H., Research on cooperative planning for multi-UAV formation based on hierarchical decoupled reinforcement learning, Aerosp. Sci. Technol. 180 (2027) 113986. doi:10.1016/j.ast.2026.113986.

[23] Xiong Z.; Xi Y.; Cao Y.; Li C.; Li R.; Li J., Task allocation with communication coordination in UAV swarms via asynchronous multi-Objective policy optimization, Aerosp. Sci. Technol. 174 (2026) 111760. doi:10.1016/j.ast.2026.111760.

[24] Jiang S.; Chi P.; Yang L.; Liu Y.; Zhao J.; Wang Y., Self-organizing distributed target fencing of UAV swarm for an uncooperative target, Aerosp. Sci. Technol. 176 (2026) 112130. doi:10.1016/j.ast.2026.112130.

[25] Wang G.; Wang F.; Wang J.; Li M.; Gai L.; Xu D., Collaborative target assignment problem for large-scale UAV swarm based on two-stage greedy auction algorithm, Aerosp. Sci. Technol. 149 (2024) 109146. doi:10.1016/j.ast.2024.109146.

[26] E.B. Wilson, Probable inference, the law of succession, and statistical inference, J. Am. Stat. Assoc. 22 (1927) 209–212. doi:10.1080/01621459.1927.10502953.

[27] Q. McNemar, Note on the sampling error of the difference between correlated proportions or percentages, Psychometrika 12 (1947) 153–157. doi:10.1007/BF02295996.

[28] R.G. Newcombe, Interval estimation for the difference between independent proportions: comparison of eleven methods, Stat. Med. 17 (1998) 873–890. doi:10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I.
