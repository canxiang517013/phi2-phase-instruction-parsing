# RECONFIGURE shadow replay (2026-11-06)

Input: archived 2026-10-29 P0-4 commander logs; no model or simulator was called.

| model | n | old accepted | new accepted | contract target |
|---|---:|---:|---:|---:|
| v5 Q5 | 20 | 0 | 0 | 0 |
| v5 Q4 | 19 | 0 | 0 | 0 |
| Qwen Q8 | 20 | 0 | 0 | 0 |

## Old rejection reasons

| model | reason | count |
|---|---|---:|
| v5 Q5 | `unverified-number[x]:-15` | 19 |
| v5 Q5 | `unverified-number[x]:15` | 1 |
| v5 Q4 | `unverified-number[x]:15` | 12 |
| v5 Q4 | `unverified-number[x]:-5` | 4 |
| v5 Q4 | `unverified-number[x]:-15` | 2 |
| v5 Q4 | `target-invalid` | 1 |
| Qwen Q8 | `unverified-number[x]:15` | 6 |
| Qwen Q8 | `target-invalid` | 4 |
| Qwen Q8 | `mode-invalid` | 4 |
| Qwen Q8 | `ids-invalid` | 2 |
| Qwen Q8 | `unverified-number[x]:15.5` | 1 |
| Qwen Q8 | `unverified-number[x]:4.5` | 1 |
| Qwen Q8 | `unverified-number[x]:3.5` | 1 |
| Qwen Q8 | `formation-invalid` | 1 |

## New rejection reasons

| model | reason | count |
|---|---|---:|
| v5 Q5 | `unverified-number[x]:-15` | 19 |
| v5 Q5 | `phase-target-mismatch` | 1 |
| v5 Q4 | `phase-target-mismatch` | 9 |
| v5 Q4 | `unverified-number[x]:-5` | 4 |
| v5 Q4 | `unverified-number[x]:-15` | 2 |
| v5 Q4 | `unverified-number[y]:5` | 2 |
| v5 Q4 | `phase-formation-mismatch` | 1 |
| v5 Q4 | `target-invalid` | 1 |
| Qwen Q8 | `target-invalid` | 4 |
| Qwen Q8 | `mode-invalid` | 4 |
| Qwen Q8 | `unverified-number[y]:20` | 3 |
| Qwen Q8 | `ids-invalid` | 2 |
| Qwen Q8 | `unverified-number[y]:5` | 2 |
| Qwen Q8 | `unverified-number[x]:15.5` | 1 |
| Qwen Q8 | `unverified-number[y]:16` | 1 |
| Qwen Q8 | `unverified-number[x]:4.5` | 1 |
| Qwen Q8 | `unverified-number[x]:3.5` | 1 |
| Qwen Q8 | `formation-invalid` | 1 |

## Interpretation

The contract fix must make correct `(15,15,8)` outputs acceptable. These archived
model outputs may still be rejected for model-level errors such as
`phase-target-mismatch`, schema failures, or fabricated numbers; that is not a
SafetyLayer contract failure.
