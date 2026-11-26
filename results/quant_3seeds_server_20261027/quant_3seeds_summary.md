# 3-seed quantization summary 
| tier | testset | n seeds | accuracy mean | sample std |
|---|---|---|---|---|
| FP16 | basic | 0 | — (FP16 只跑 phase) | — (FP16 只跑 phase) |
| FP16 | phase | 3 | 0.838 | 0.146 |
| FP16 | robust | 0 | — (FP16 只跑 phase) | — (FP16 只跑 phase) |
| Q8_0 | basic | 3 | 1.000 | 0.000 |
| Q8_0 | phase | 3 | 0.828 | 0.131 |
| Q8_0 | robust | 3 | 0.142 | 0.014 |
| Q6_K | basic | 3 | 0.999 | 0.002 |
| Q6_K | phase | 3 | 0.827 | 0.119 |
| Q6_K | robust | 3 | 0.142 | 0.019 |
| Q5_K_M | basic | 3 | 0.993 | 0.012 |
| Q5_K_M | phase | 3 | 0.807 | 0.120 |
| Q5_K_M | robust | 3 | 0.133 | 0.010 |
| Q4_K_M | basic | 3 | 0.994 | 0.010 |
| Q4_K_M | phase | 3 | 0.827 | 0.114 |
| Q4_K_M | robust | 3 | 0.137 | 0.032 |

## Q4 vs Q8 McNemar (phase, paired by item id)

| seed | Q8 acc | Q4 acc | b (Q8 right/Q4 wrong) | c (Q8 wrong/Q4 right) | exact p |
|---|---|---|---|---|---|
| 20261027 | 0.930 | 0.920 | 2 | 0 | 0.5 |
| 20261028 | 0.875 | 0.860 | 5 | 2 | 0.4531 |
| 20261029 | 0.680 | 0.700 | 4 | 8 | 0.3877 |
