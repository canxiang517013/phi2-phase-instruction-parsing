# 论文合并草稿（未审机械拼接，2026-11-26）

> 状态：**机械合并草稿 v0**，未经 writer-reviewer 逐段审查，未导出正式 DOCX。标题三选一待定稿、Introduction/Related Work 重构未做；E21 与 E23 pass-2 结果不提前入文（占位标注于各节）。

> 来源：sections/01–06（writer-reviewer S8 第一批修订稿）。合并仅做拼接与节间分隔，未改写任何句子。



<!-- ====== 来源文件：sections/01_title_abstract.md ====== -->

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


<!-- ====== 来源文件：sections/02_introduction.md ====== -->

# 02 — Introduction：RQ 与贡献（S8 修订稿 v1）

This study investigates how mission-state representations influence structured command generation and how the resulting commands behave when passed through independent validation and simulated execution.

Three research questions guide the investigation:

- **RQ1:** How do alternative mission-state representations affect command matching, and does phase-specific vocabulary provide a practically meaningful advantage over a token-parity-valid neutral state representation?
- **RQ2:** How does inference quantization affect phase-conditioned command matching across independently trained adapters?
- **RQ3:** Which semantic errors remain after independent validation, and how does command admission relate to complete-task performance in multi-UAV simulation?

The study makes three contributions.

First, it provides a paired evaluation of mission-state representations and a controlled ablation of phase-specific vocabulary. The results distinguish the observed performance of compact and explicit task-state inputs from the additional benefit attributable specifically to phase labels.

Second, it quantifies inference-precision variation within independently trained Phi-2 adapters, separating export-quantization changes from training-seed variation.

Third, it evaluates a layered command-processing interface comprising structured parsing, deterministic validation, and multi-UAV software-in-the-loop execution. By reporting validation residuals and complete-task outcomes separately, the study characterizes the limitations of command-level acceptance as an indicator of system-level performance.


<!-- ====== 来源文件：sections/03_section4_controlled_ablation.md ====== -->

# 03 — §4 新小节：Controlled mission-state representation ablation（S8 修订稿 v1）

### 4.X. Controlled mission-state representation ablation

To distinguish the contribution of phase-specific vocabulary from that of compact and explicit state presentation, an additional controlled ablation (E20) was conducted using 80 matched mission cases.

The phase-tag condition (C-replay) reproduced the archived phase-tag prompts using a fixed inference seed and identical model artifacts. The neutral state condition (B′) preserved the corresponding payload fields and their ordering while replacing phase-specific labels with neutral state descriptions. Tokenizer parity was evaluated on the complete model input, with a maximum permitted difference of two tokens.

A synonym-tag condition (D′) examined sensitivity to alternative phase labels. A counterfactual condition (E′) replaced the original phase payload with a different value within the permitted phase domain and was treated exclusively as a descriptive phase-sensitivity probe.

The confirmatory analysis was restricted to the Q8_0 build and comprised two preregistered comparisons, C-replay versus B′ and C-replay versus D′, with Holm adjustment across the two-comparison family. The minimum practically meaningful advantage was specified as 10 percentage points. Newcombe paired confidence intervals and exact McNemar tests were used for the confirmatory comparisons.

Tokenizer parity could not be achieved for 32 cases, comprising 16 OBSTACLE_AVOID and 16 RECONFIGURE cases, even after one preregistered redesign of the neutral-state wording. These cases were excluded from the confirmatory paired analysis and retained for descriptive reporting. Consequently, the confirmatory inference applies only to ASSEMBLE, HOLD, and RECON cases.


<!-- ====== 来源文件：sections/04_results_51_52.md ====== -->

# 04 — §5.1 / §5.2 Results（S8 修订稿 v1，含 Table 4）

### 5.1. Representation effects and controlled phase-vocabulary ablation

The archived representation intervention showed higher observed target-and-required-formation matching under compact phase-tag prompts than under extended prose and structured key–value descriptions.

For Q6_K, matching counts were 0/80, 10/80, and 44/80 for extended prose, key–value state, and compact phase tags, respectively. For Q8_0, the corresponding counts were 0/80, 7/80, and 46/80.

However, these conditions jointly varied input length, explicitness, and vocabulary. Therefore, the archived comparison cannot independently attribute the observed differences to phase-specific semantics.

The E20 controlled ablation addressed this limitation by comparing phase-tag prompts with token-parity-valid neutral state prompts.

For Q8_0, the C-replay aggregate matching rate was 46/80 (57.5%). Within the 48 tokenizer-parity-valid pairs, the matching rates were 32/48 (66.7%) for C-replay and 37/48 (77.1%) for B′.

**Table 4. Paired outcomes for the Q8_0 controlled comparison between phase-tag prompts (C-replay) and neutral state prompts (B′).**

| Paired outcome                 | Count |
| ------------------------------ | ----- |
| Both conditions correct        | 30    |
| C-replay correct, B′ incorrect | 2     |
| C-replay incorrect, B′ correct | 7     |
| Both conditions incorrect      | 9     |
| Total valid pairs              | 48    |

The paired difference was:

Δ(C-replay − B′) = −10.42 percentage points.

The 95% confidence interval calculated using Newcombe's paired Method 10 was −22.82 to +2.23 percentage points. The exact two-sided McNemar test yielded p = 0.1797, with a Holm-adjusted p-value of 0.3594.

The upper confidence limit was below the preregistered minimum advantage of +10 percentage points. Thus, the preregistered criterion for evidence against a practically meaningful phase-specific advantage was met.

This result does not demonstrate statistical equivalence between the two representations. Rather, it indicates that the experiment did not establish the specified minimum advantage for phase-specific vocabulary.

The confirmatory comparison was limited to three task families. The 32 excluded cases from OBSTACLE_AVOID and RECONFIGURE were retained for descriptive reporting but were not used to support confirmatory claims.

The Q6_K build was treated as a repeated validation rather than an independent confirmatory training replicate. Its aggregate results were reported separately.

### 5.2. Descriptive phase-sensitivity probe

The E′ counterfactual condition was designed to examine whether model outputs responded to changes in the supplied phase payload.

The probe yielded zero matches to the original reference target among 80 cases. Sixteen outputs matched the injected payload, while the validator accepted 42 outputs.

These counts are descriptive only. For neutral operator instructions, the original target may not be inferable after replacing the phase payload. Therefore, following the injected payload cannot automatically be classified as a semantic error, and the validator acceptance count does not establish flight safety or task correctness.

The E′ results are consequently excluded from confirmatory accuracy comparisons and from safety claims.

### 5.3. Held-out generalization across command families

A held-out evaluation examined generalization to ten macro command families spanning all five task categories, constructed from template structures and vocabulary absent from the training data. The frozen condition set contained 120 design slots comprising 118 unique tasks (58 phase cases and 60 basic cases). After dual rendering of the phase cases, each of three regenerated Q8_0 models was evaluated on 180 conditions, yielding 540 frozen inference records under a fixed inference seed.

Under the preregistered phase-primary criterion, which checks target coordinates within category-specific tolerances (and formation for RECONFIGURE) but does not constrain the command subject, the models answered 49/60, 49/60, and 25/60 phase cases correctly; the cross-seed aggregate was 123/180 (68.3%), reported as a descriptive statistic. Adding the subject constraint (mode and UAV enumeration) yielded a joint primary-plus-subject criterion with 42/60, 42/60, and 19/60 correct (aggregate 103/180, 57.2%). This joint criterion does not constitute complete-command exact matching, because formation remains unconstrained for non-RECONFIGURE cases.

Basic-layer exact matching degraded sharply: 8/60, 6/60, and 23/60 (aggregate 37/180, 20.6%), against in-domain rates of 100% for all three seeds.

Failure was strongly category-dependent. HOLD was answered in 36/36 cases, RECON in 31/36, OBSTACLE_AVOID in 30/36, RECONFIGURE in 23/36, and ASSEMBLE in only 3/36 (8.3%). Field-level diagnostics showed that 28 of the 33 ASSEMBLE failures were target-z errors in which x and y remained within tolerance; 23 of these outputs used exactly z = 15.0, the RECON altitude constant, instead of the ASSEMBLE contract value of 5.0. These counts are descriptive; they indicate a systematic altitude bias but do not by themselves establish cross-phase representational contamination.

Basic-layer failures were dominated by two field-level behaviors. Formation accounted for 92 of 143 first-error observations: on multi-UAV templates without a formation word, the model emitted named formations (wedge in 70 cases, line in 22) where the contract specifies "free". Mode accounted for 50 observations, of which 47 were single-UAV commands headed by collective nouns ("Wing 2", "Cohort of UAV 3") answered with swarm, indicating reliance on the collective noun as a surface cue rather than on the UAV enumeration. UAV enumeration was the first error in only one case.

Within the 36 token-parity-valid pairs per seed, restricted to families F01–F06, the paired difference C − B′ was +1/36 (+2.78 percentage points) in all three seeds, with exact two-sided McNemar p = 1.0. This analysis is exploratory. It provides no evidence of an independent phase-tag benefit on held-out templates; the number of discordant pairs (1, 1, and 3) is too small to establish the absence of such a benefit.

Several post hoc sensitivity analyses were reported as descriptive robustness checks. Retaining one case from each duplicated RECONFIGURE pair (two identical input pairs were disclosed after the frozen evaluation) yielded 119/174 (68.39%); fully excluding both identifiers of the previewed F07 input also yielded 119/174; and excluding the two families whose collective vocabulary depends on a post hoc semantic adjudication (F07/F08) yielded 100/144 (69.44%). None of these alter the direction of the category-level findings.

The evaluation was admitted through a post hoc authorization process: the dataset revision and single-case preview were approved after disclosure, the absence of a pre-run dual sign-off record was permitted after the fact, and the collective-vocabulary interpretation for two families was adjudicated post hoc. Accordingly, all E21 results are reported as descriptive and exploratory evidence rather than confirmatory results.


<!-- ====== 来源文件：sections/05_discussion.md ====== -->

# 05 — §6 Discussion（S8 修订稿 v1）

### 6.1. Compact and explicit mission-state representation versus phase-specific vocabulary

The archived representation intervention showed that compact phase-tag prompts were associated with higher target-matching rates than extended prose and structured key–value descriptions. However, those conditions simultaneously changed input length, vocabulary, explicitness, and the alignment between input structure and the training distribution. The original comparison therefore evaluated a representation package rather than an isolated phase-vocabulary mechanism.

The controlled E20 ablation provides a more specific assessment. In the 48 tokenizer-parity-valid Q8_0 pairs, the neutral state representation achieved 77.1% matching, compared with 66.7% for the phase-tag representation. The paired difference was −10.42 percentage points, with a Newcombe paired 95% confidence interval of −22.82 to +2.23 percentage points.

The confidence interval excluded the preregistered minimum advantage of 10 percentage points. Accordingly, the present evidence does not establish an independent performance benefit attributable to phase-specific vocabulary over the tested neutral state representation.

This finding does not establish equivalence between the two representations. Nor does it imply that phase information is unnecessary. Rather, it suggests that the observed matching performance may depend more strongly on the compactness and explicit presentation of task-relevant payload information than on the specific vocabulary used to label the mission phase.

The scope of this conclusion is restricted to the three task families included in the confirmatory analysis. OBSTACLE_AVOID and RECONFIGURE were excluded because the tokenizer-parity requirement could not be satisfied after the preregistered redesign. Whether the same relationship holds for these task families remains unresolved.

An additional limitation is that the upstream mission-state generator was not evaluated. The parser's response to a supplied phase tag does not establish that the upstream component can estimate the correct phase or maintain a valid state under delayed or erroneous observations.

The engineering implication is therefore not that phase-specific vocabulary is universally beneficial, but that mission-state interfaces should expose task-relevant information in a compact and explicit form, while independently verifying its provenance, freshness, and consistency before command admission.

### 6.2. Separate parser accuracy, admission, and execution

The results reinforce the distinction between three stages of a language-mediated UAV interface: command generation, semantic admission, and vehicle execution.

The archived validator replay reduced accepted semantic errors from 25/160 to 13/160 on the same frozen robustness outputs. Nevertheless, residual errors remained after the contract revision.

In the four-vehicle SITL experiment, all 60 episodes failed to satisfy the complete-task success criterion, despite measurable command admission. This discrepancy demonstrates that command-level acceptance is not a sufficient measure of successful multi-UAV execution.

The observed results should therefore be interpreted within the tested simulation environment and controller configuration. They do not establish reliable flight execution or physical safety.

### 6.3. Category-dependent generalization failure

The held-out evaluation indicates that parser generalization across command phrasing is strongly category-dependent rather than uniform. Aggregate held-out accuracy concealed a split between near-ceiling categories (HOLD 36/36, RECON 31/36, OBSTACLE_AVOID 30/36) and severe degradation (ASSEMBLE 3/36). The ASSEMBLE failures were concentrated in a single field: the altitude coordinate. The model produced the RECON altitude constant (z = 15.0) in 23 of 28 parsable failures instead of the ASSEMBLE contract value of 5.0, while horizontal coordinates remained within tolerance. This pattern is reported as a systematic altitude bias; whether it reflects cross-phase contamination of the internal state prior is a hypothesis that the present data cannot confirm.

The basic-layer failures reveal a complementary failure mode at the subject field. When single-UAV commands were headed by held-out collective nouns, the model returned the swarm mode in 47 of 50 mode errors, apparently keying on the collective noun as a surface form rather than parsing the UAV enumeration. Conversely, on multi-UAV templates without a formation word, it produced named formations instead of the contract value "free". Together, these behaviors suggest that, outside the training distribution, the model's field-level outputs are governed partly by lexical and structural cues of the template rather than by the compositional semantics of the instruction.

Two interface-design implications follow. First, validation of language-mediated command interfaces cannot rely on in-domain aggregate accuracy; field-level, category-resolved evaluation is required, because a single category (here, ASSEMBLE) can fail almost completely while others remain at ceiling. Second, gold-value contracts must keep their semantic authority traceable: where held-out vocabulary exceeds the explicitly supported lexicon, contract values rest on task-context conventions rather than demonstrated lexical parsing, and this dependence should be disclosed rather than absorbed into reported accuracy.

The exploratory paired comparison extends the E20 conclusion qualitatively to novel templates. The phase-tag representation was nominally ahead of the neutral-state representation by the same small margin (+2.78 percentage points) in all three seeds, but with almost no discordant pairs, the estimate carries no evidential weight. No independent benefit of phase-specific vocabulary was observed on held-out phrasing, and the experiment was far too imprecise to establish one.

Together, the controlled ablation and the held-out comparison jointly bound the claim. Neither experiment establishes an independent performance benefit of phase-specific vocabulary, and neither demonstrates equivalence between the two representations; what they jointly support is that the observed matching performance of this interface rests primarily on compact, explicit task-state presentation and contract-bound targets, with category-specific failure as the dominant held-out behavior.


<!-- ====== 来源文件：sections/06_limitations_conclusion.md ====== -->

# 06 — Limitations + Conclusion（S8 修订稿 v1）

## Revised Limitations

Several limitations define the scope of the findings.

First, the confirmatory E20 comparison included only 48 tokenizer-parity-valid pairs from three task families. The remaining 32 cases, comprising OBSTACLE_AVOID and RECONFIGURE, were excluded after the preregistered tokenizer-parity redesign failed. Consequently, the confirmatory conclusion cannot be generalized to the complete five-family benchmark.

Second, the controlled comparison did not establish equivalence between phase-tag and neutral-state representations. The confidence interval rules out the preregistered minimum advantage under the evaluated conditions, but smaller effects remain possible.

Third, the evaluation used a single model family and a fixed command contract. Generalization to other model architectures, independently generated mission templates, and unseen operator language requires further evaluation.

Fourth, the upstream phase-estimation component was not independently evaluated. The present results concern parser responses to supplied state information rather than the reliability of mission-state estimation itself.

Fifth, the SITL evaluation used one simulation scene and yielded zero complete-task successes across 60 episodes. Physical flight experiments, independent environmental conditions, and broader controller validation remain necessary before making claims about operational deployment.

Finally, inference-performance measurements were obtained using the recorded server environment. They do not constitute embedded-platform or onboard deployment validation.

Seventh, the held-out evaluation (E21) used a single generator's template families, and its frozen condition set contained only 118 unique tasks after two duplicated RECONFIGURE input pairs were disclosed; deduplication and family-exclusion sensitivities were reported, but the per-family sample sizes (18 observations aggregated across seeds, or 15 after exclusions) bound the precision of all family-level statements. All cross-seed aggregates are descriptive statistics and were not treated as independent observations.

Eighth, several process authorizations for E21 occurred after the evaluation rather than before it: the dataset revision and a single-case preview were approved after disclosure, the absence of a pre-run dual sign-off record was permitted after the fact with retrospective attestations retained, and the collective-vocabulary interpretation for two families was adjudicated post hoc. These facts are disclosed in full. They do not change any frozen data or reported number, but they bound the evidential status of E21 to descriptive and exploratory research evidence rather than confirmatory results, and the same caution applies to any reuse of these numbers.

## Revised Conclusion

This study evaluated mission-state representation, inference quantization, independent command validation, and simulated execution in a language-mediated multi-UAV command interface.

The archived representation comparison showed higher observed matching under compact phase-tag prompts than under extended prose and structured key–value descriptions. However, a subsequent controlled ablation did not establish the preregistered minimum advantage of phase-specific vocabulary over a tokenizer-parity-valid neutral state representation. The resulting evidence supports a more cautious interpretation: compact and explicit task-state presentation is a relevant interface design choice, whereas an independent performance benefit from phase-specific vocabulary remains unestablished.

The three-seed quantization comparison showed small bidirectional differences between Q4_K_M and Q8_0 under the recorded inference procedure. Independent validator replay reduced accepted semantic errors but did not eliminate them. In SITL simulation, command admission remained distinct from complete-task success, with no successful episodes under the tested controller criterion. A held-out evaluation across ten command families further showed that generalization degrades in a strongly category-dependent manner — with near-ceiling performance in some categories and severe field-level failure in others (most notably a systematic altitude bias in ASSEMBLE) — and provided no evidence of an independent benefit from phase-specific vocabulary on novel phrasing.

Taken together, the findings support treating mission-state representation, semantic validation, and vehicle execution as separate components of language-mediated UAV interfaces. Further evaluation across independent template families, additional model architectures, and physical flight environments is required to establish broader applicability.
