# Minimal Direction Pilot Summary

## Allocation (direction C)

- greedy: capture=1.00, escape=2.00, collision=0.00, invalid=3.00, switch=0.00, first_capture_step=44.00
- nearest_dynamic: capture=1.00, escape=2.00, collision=0.00, invalid=4.00, switch=2.00, first_capture_step=52.00
- optimal: capture=1.00, escape=2.00, collision=0.00, invalid=4.00, switch=3.00, first_capture_step=53.00
- random: capture=1.00, escape=2.00, collision=7.40, invalid=6.00, switch=3.80, first_capture_step=51.40

## Decision gates

- direction_C_go_signal: greedy/optimal/random allocation produces materially different capture or collision metrics and assignment switching is bounded
- direction_B_go_signal: delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; safe fallback reduces stale execution without excessive mission loss
- direction_A_go_signal: SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations with limited false rejection, indicating a viable safety benchmark and repair line
