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
