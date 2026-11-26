# Minimal Direction Pilot Summary

## Allocation (direction C)


## Communication robustness (direction B)

- delay10_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=15.00, unsafe_exec=15.00, fallback=0.00, steps=45.00
- delay20_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=25.00, unsafe_exec=25.00, fallback=0.00, steps=47.00
- fresh_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=7.00, unsafe_exec=7.00, fallback=0.00, steps=45.00
- loss10_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=10.90, unsafe_exec=10.90, fallback=0.00, steps=47.00
- loss20_s50_safe: capture=0.00, escape=3.00, collision=0.00, stale_ticks=18.20, unsafe_exec=0.00, fallback=18.20, steps=63.10

## Decision gates

- direction_C_go_signal: greedy/optimal/random allocation produces materially different capture or collision metrics and assignment switching is bounded
- direction_B_go_signal: delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; safe fallback reduces stale execution without excessive mission loss
- direction_A_go_signal: SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations with limited false rejection, indicating a viable safety benchmark and repair line
