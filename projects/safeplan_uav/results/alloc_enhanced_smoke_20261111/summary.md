# Minimal Direction Pilot Summary

## Allocation (direction C)

- greedy: capture=0.00, escape=3.00, collision=0.00, invalid=3.00, switch=0.00, first_capture_step=0.00
- nearest_dynamic: capture=0.00, escape=3.00, collision=0.00, invalid=3.00, switch=0.00, first_capture_step=0.00
- optimal: capture=0.00, escape=3.00, collision=0.00, invalid=3.00, switch=0.00, first_capture_step=0.00
- random: capture=0.00, escape=3.00, collision=1.00, invalid=3.00, switch=2.00, first_capture_step=0.00

## Decision gates

- direction_C_go_signal: greedy/optimal/random allocation produces materially different capture or collision metrics and assignment switching is bounded
- direction_B_go_signal: delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; safe fallback reduces stale execution without excessive mission loss
- direction_A_go_signal: SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations with limited false rejection, indicating a viable safety benchmark and repair line
