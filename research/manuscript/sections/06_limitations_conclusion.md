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
