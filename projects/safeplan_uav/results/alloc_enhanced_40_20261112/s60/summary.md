# Minimal Direction Pilot Summary

## Allocation (direction C)

- greedy: capture=1.00, escape=2.00, collision=0.00, invalid=3.00, switch=0.00, first_capture_step=48.00
- nearest_dynamic: capture=1.00, escape=2.00, collision=0.00, invalid=4.00, switch=2.00, first_capture_step=55.00
- optimal: capture=1.00, escape=2.00, collision=0.00, invalid=4.00, switch=3.00, first_capture_step=58.00
- random: capture=0.20, escape=2.80, collision=8.20, invalid=6.00, switch=3.80, first_capture_step=11.60

## Decision gates

- direction_C_go_signal: greedy/optimal/random allocation produces materially different capture or collision metrics and assignment switching is bounded
- direction_B_go_signal: delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; safe fallback reduces stale execution without excessive mission loss
- direction_A_go_signal: SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations with limited false rejection, indicating a viable safety benchmark and repair line
