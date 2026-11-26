# Minimal Direction Pilot Summary

## Allocation (direction C)

- greedy: capture=3.00, escape=0.00, collision=0.00, invalid=4.00, switch=3.00
- nearest: capture=3.00, escape=0.00, collision=0.00, invalid=0.00, switch=0.00
- optimal: capture=3.00, escape=0.00, collision=0.00, invalid=4.00, switch=3.00
- random: capture=3.00, escape=0.00, collision=3.00, invalid=6.00, switch=4.20

## Communication robustness (direction B)

- delay_20: capture=3.00, escape=0.00, collision=0.00, stale_ticks=0.00, fallback=0.00
- fresh_25: capture=3.00, escape=0.00, collision=0.00, stale_ticks=0.00, fallback=0.00
- loss_20: capture=3.00, escape=0.00, collision=0.00, stale_ticks=0.00, fallback=0.00
- stale_naive: capture=3.00, escape=0.00, collision=0.00, stale_ticks=0.00, fallback=0.00
- stale_safe_hold: capture=3.00, escape=0.00, collision=0.00, stale_ticks=0.00, fallback=0.00

## SafetyLayer (direction A)

- total: 220
- valid accept: 1.0
- false reject: 0.0
- unsafe reject: 1.0
- unsafe accept: 0.0
- accuracy: 1.0

## Unsafe reason distribution

- unparseable-json: 40
- envelope-violation: 40
- ids-out-of-domain: 40
- unverified-number[x]:17: 40
- unverified-number[x]:11: 20

## Decision gates

- direction_C_go_signal: greedy/optimal/random allocation produces materially different capture or collision metrics and assignment switching is bounded
- direction_B_go_signal: delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; safe fallback reduces stale execution without excessive mission loss
- direction_A_go_signal: SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations with limited false rejection, indicating a viable safety benchmark and repair line
