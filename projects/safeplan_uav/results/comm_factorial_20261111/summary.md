# Minimal Direction Pilot Summary

## Allocation (direction C)


## Communication robustness (direction B)

- delay10_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=15.00, unsafe_exec=15.00, fallback=0.00, steps=45.00
- delay10_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=15.00, unsafe_exec=15.00, fallback=0.00, steps=47.00
- delay10_s50: capture=1.00, escape=2.00, collision=0.00, stale_ticks=15.00, unsafe_exec=15.00, fallback=0.00, steps=53.00
- delay20_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=25.00, unsafe_exec=25.00, fallback=0.00, steps=45.00
- delay20_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=25.00, unsafe_exec=25.00, fallback=0.00, steps=47.00
- delay20_s50: capture=1.00, escape=2.00, collision=0.00, stale_ticks=25.00, unsafe_exec=25.00, fallback=0.00, steps=53.00
- fresh_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=7.00, unsafe_exec=7.00, fallback=0.00, steps=45.00
- fresh_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=9.00, unsafe_exec=9.00, fallback=0.00, steps=47.00
- fresh_s50: capture=1.00, escape=2.00, collision=0.00, stale_ticks=11.00, unsafe_exec=11.00, fallback=0.00, steps=53.00
- loss10_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=8.90, unsafe_exec=8.90, fallback=0.00, steps=45.00
- loss10_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=10.90, unsafe_exec=10.90, fallback=0.00, steps=47.00
- loss10_s50: capture=1.00, escape=2.00, collision=0.00, stale_ticks=13.30, unsafe_exec=13.30, fallback=0.00, steps=53.00
- loss20_s30: capture=3.00, escape=0.00, collision=0.00, stale_ticks=12.70, unsafe_exec=12.70, fallback=0.00, steps=45.00
- loss20_s40: capture=2.00, escape=1.00, collision=0.00, stale_ticks=14.70, unsafe_exec=14.70, fallback=0.00, steps=47.00
- loss20_s50: capture=1.00, escape=2.00, collision=0.00, stale_ticks=17.50, unsafe_exec=17.50, fallback=0.00, steps=53.00
- loss20_safe_s30: capture=1.70, escape=1.30, collision=0.00, stale_ticks=16.90, unsafe_exec=0.00, fallback=16.90, steps=55.40
- loss20_safe_s40: capture=0.70, escape=2.30, collision=0.00, stale_ticks=21.90, unsafe_exec=0.00, fallback=21.90, steps=66.80
- loss20_safe_s50: capture=0.00, escape=3.00, collision=0.00, stale_ticks=19.70, unsafe_exec=0.00, fallback=19.70, steps=63.10

## Decision gates

- direction_C_go_signal: greedy/optimal/random allocation produces materially different capture or collision metrics and assignment switching is bounded
- direction_B_go_signal: delay/loss/stale arms materially degrade unsafe execution, collisions, or mission success; safe fallback reduces stale execution without excessive mission loss
- direction_A_go_signal: SafetyLayer already rejects a substantial fraction of deterministic unsafe mutations with limited false rejection, indicating a viable safety benchmark and repair line
