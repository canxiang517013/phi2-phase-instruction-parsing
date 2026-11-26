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
