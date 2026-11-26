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
