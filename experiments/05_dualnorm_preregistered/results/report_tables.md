## Paper table: stream-average clean nRMSE, mean [95% bootstrap CI] over 12 fresh eval seeds (300-311)

Ops/update (estimated scalar ops per sample, predict+update) and memory (state floats) per rank:

| rank | squared NLMS (orig) ops / mem | dual-norm squared k=r ops / mem | dual-norm + reseed (resid tracker) ops / mem | full-quadratic NLMS ops / mem | RLS + rank-k trunc ops / mem | best sliding window ops / mem |
|---|---|---|---|---|---|---|
| 2 | 252 / 51 | 254 / 51 | 410-411 / 88 | 1,053 / 153 | 86,699 / 11,985 | 302,270-317,054 / 15,249-20,485 |
| 4 | 402 / 85 | 404 / 85 | 565 / 124 | 1,053 / 153 | 86,767 / 12,019 | 158,633-324,782 / 15,283-20,519 |
| 8 | 702 / 153 | 704 / 153 | 874 / 196 | 1,053 / 153 | 86,902 / 12,087 | 312,160-341,543 / 15,351-20,587 |

### label noise 0.1 (PRIMARY)

| scenario | rank | squared NLMS (orig) | dual-norm squared k=r | dual-norm + reseed (resid tracker) | full-quadratic NLMS | RLS + rank-k trunc | best sliding window |
|---|---|---|---|---|---|---|---|
| abrupt | 2 | 0.252 [0.242, 0.262] | 0.215 [0.206, 0.224] | 0.215 [0.208, 0.223] | 0.287 [0.284, 0.290] | 0.223 [0.220, 0.227] | 0.229 [0.226, 0.232] |
| abrupt | 4 | 0.278 [0.267, 0.288] | 0.244 [0.235, 0.253] | 0.246 [0.238, 0.254] | 0.282 [0.277, 0.287] | 0.231 [0.226, 0.236] | 0.242 [0.238, 0.246] |
| abrupt | 8 | 0.314 [0.306, 0.323] | 0.283 [0.278, 0.289] | 0.285 [0.279, 0.290] | 0.287 [0.284, 0.291] | 0.253 [0.247, 0.259] | 0.279 [0.270, 0.286] |
| rotate_slow | 2 | 0.047 [0.044, 0.049] | 0.044 [0.041, 0.046] | 0.049 [0.049, 0.050] | 0.069 [0.066, 0.072] | 0.042 [0.041, 0.043] | 0.042 [0.041, 0.043] |
| rotate_slow | 4 | 0.060 [0.060, 0.061] | 0.053 [0.053, 0.054] | 0.055 [0.054, 0.055] | 0.070 [0.068, 0.072] | 0.050 [0.048, 0.052] | 0.052 [0.052, 0.053] |
| rotate_slow | 8 | 0.063 [0.063, 0.064] | 0.059 [0.059, 0.060] | 0.061 [0.060, 0.061] | 0.071 [0.069, 0.072] | 0.055 [0.054, 0.057] | 0.065 [0.064, 0.065] |
| rotate_fast | 2 | 0.077 [0.075, 0.079] | 0.069 [0.066, 0.071] | 0.070 [0.067, 0.072] | 0.131 [0.125, 0.135] | 0.076 [0.074, 0.078] | 0.085 [0.080, 0.089] |
| rotate_fast | 4 | 0.097 [0.093, 0.101] | 0.085 [0.084, 0.086] | 0.093 [0.089, 0.097] | 0.130 [0.123, 0.137] | 0.088 [0.085, 0.090] | 0.090 [0.085, 0.096] |
| rotate_fast | 8 | 0.111 [0.110, 0.113] | 0.103 [0.101, 0.105] | 0.124 [0.123, 0.124] | 0.133 [0.129, 0.137] | 0.102 [0.098, 0.106] | 0.102 [0.098, 0.105] |
| eigdrift | 2 | 0.289 [0.242, 0.350] | 0.073 [0.066, 0.084] | 0.121 [0.105, 0.140] | 0.106 [0.099, 0.114] | 0.071 [0.067, 0.077] | 0.080 [0.077, 0.084] |
| eigdrift | 4 | 0.340 [0.309, 0.371] | 0.083 [0.075, 0.091] | 0.144 [0.106, 0.194] | 0.098 [0.095, 0.100] | 0.070 [0.067, 0.074] | 0.070 [0.066, 0.074] |
| eigdrift | 8 | 0.229 [0.211, 0.244] | 0.099 [0.096, 0.102] | 0.125 [0.115, 0.136] | 0.096 [0.090, 0.100] | 0.077 [0.074, 0.081] | 0.078 [0.075, 0.082] |
| mixed | 2 | 0.241 [0.239, 0.243] | 0.118 [0.113, 0.125] | 0.131 [0.113, 0.150] | 0.139 [0.132, 0.145] | 0.084 [0.081, 0.088] | 0.089 [0.086, 0.091] |
| mixed | 4 | 0.332 [0.305, 0.361] | 0.225 [0.208, 0.255] | 0.157 [0.135, 0.184] | 0.141 [0.137, 0.146] | 0.095 [0.093, 0.097] | 0.109 [0.108, 0.110] |
| mixed | 8 | 0.250 [0.233, 0.267] | 0.271 [0.243, 0.300] | 0.186 [0.161, 0.213] | 0.140 [0.137, 0.143] | 0.110 [0.108, 0.112] | 0.111 [0.107, 0.115] |

### noiseless (secondary)

| scenario | rank | squared NLMS (orig) | dual-norm squared k=r | dual-norm + reseed (resid tracker) | full-quadratic NLMS | RLS + rank-k trunc | best sliding window |
|---|---|---|---|---|---|---|---|
| abrupt | 2 | 0.229 [0.219, 0.239] | 0.194 [0.184, 0.206] | 0.193 [0.183, 0.202] | 0.258 [0.255, 0.260] | 0.200 [0.195, 0.205] | 0.201 [0.197, 0.204] |
| abrupt | 4 | 0.262 [0.243, 0.283] | 0.218 [0.210, 0.226] | 0.219 [0.211, 0.228] | 0.253 [0.246, 0.258] | 0.213 [0.209, 0.217] | 0.216 [0.212, 0.221] |
| abrupt | 8 | 0.283 [0.275, 0.291] | 0.261 [0.256, 0.266] | 0.262 [0.258, 0.267] | 0.258 [0.255, 0.262] | 0.235 [0.229, 0.242] | 0.249 [0.241, 0.257] |
| rotate_slow | 2 | 0.004 [0.004, 0.005] | 0.003 [0.003, 0.004] | 0.003 [0.003, 0.004] | 0.016 [0.015, 0.018] | 0.008 [0.007, 0.009] | 0.008 [0.007, 0.009] |
| rotate_slow | 4 | 0.007 [0.007, 0.008] | 0.006 [0.006, 0.006] | 0.006 [0.006, 0.006] | 0.017 [0.016, 0.018] | 0.009 [0.008, 0.009] | 0.009 [0.009, 0.010] |
| rotate_slow | 8 | 0.012 [0.012, 0.012] | 0.010 [0.010, 0.010] | 0.011 [0.011, 0.012] | 0.018 [0.017, 0.018] | 0.010 [0.009, 0.010] | 0.011 [0.010, 0.011] |
| rotate_fast | 2 | 0.018 [0.016, 0.019] | 0.014 [0.013, 0.015] | 0.014 [0.013, 0.015] | 0.069 [0.064, 0.073] | 0.032 [0.030, 0.034] | 0.034 [0.032, 0.036] |
| rotate_fast | 4 | 0.029 [0.027, 0.031] | 0.023 [0.022, 0.025] | 0.024 [0.023, 0.026] | 0.068 [0.062, 0.074] | 0.034 [0.031, 0.037] | 0.037 [0.034, 0.040] |
| rotate_fast | 8 | 0.048 [0.046, 0.050] | 0.041 [0.039, 0.042] | 0.046 [0.044, 0.047] | 0.070 [0.066, 0.074] | 0.039 [0.036, 0.041] | 0.043 [0.040, 0.045] |
| eigdrift | 2 | 0.302 [0.283, 0.324] | 0.023 [0.019, 0.028] | 0.144 [0.108, 0.181] | 0.044 [0.036, 0.053] | 0.027 [0.022, 0.033] | 0.028 [0.022, 0.034] |
| eigdrift | 4 | 0.335 [0.304, 0.367] | 0.031 [0.027, 0.034] | 0.092 [0.076, 0.112] | 0.035 [0.032, 0.038] | 0.023 [0.021, 0.025] | 0.024 [0.022, 0.027] |
| eigdrift | 8 | 0.224 [0.204, 0.240] | 0.052 [0.048, 0.057] | 0.118 [0.095, 0.145] | 0.031 [0.028, 0.033] | 0.023 [0.020, 0.026] | 0.025 [0.022, 0.028] |
| mixed | 2 | 0.401 [0.352, 0.456] | 0.091 [0.061, 0.146] | 0.105 [0.089, 0.122] | 0.075 [0.069, 0.080] | 0.040 [0.037, 0.044] | 0.042 [0.039, 0.046] |
| mixed | 4 | 0.328 [0.299, 0.356] | 0.147 [0.107, 0.206] | 0.102 [0.081, 0.127] | 0.077 [0.074, 0.081] | 0.041 [0.039, 0.044] | 0.044 [0.042, 0.047] |
| mixed | 8 | 0.236 [0.217, 0.254] | 0.245 [0.217, 0.274] | 0.184 [0.132, 0.253] | 0.076 [0.073, 0.079] | 0.045 [0.042, 0.047] | 0.049 [0.047, 0.051] |

## All methods (seed means), both noise levels

| scenario | rank | noise | static | squared_k1x | dual_k1x | dual_k2x | fix_resid | fix_random | frozen | fq_nlms | rls_trunc | rls_full | rt_win |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abrupt | 2 | 0 | 1.240 | 0.229 | 0.194 | 0.191 | 0.193 | 0.193 | 0.889 | 0.258 | 0.200 | 0.229 | 0.201 |
| abrupt | 2 | 0.1 | 1.238 | 0.252 | 0.215 | 0.204 | 0.215 | 0.215 | 0.890 | 0.287 | 0.223 | 0.251 | 0.229 |
| abrupt | 4 | 0 | 1.248 | 0.262 | 0.218 | 0.218 | 0.219 | 0.219 | 0.893 | 0.253 | 0.213 | 0.226 | 0.216 |
| abrupt | 4 | 0.1 | 1.247 | 0.278 | 0.244 | 0.230 | 0.246 | 0.246 | 0.894 | 0.282 | 0.231 | 0.248 | 0.242 |
| abrupt | 8 | 0 | 1.251 | 0.283 | 0.261 | 0.260 | 0.262 | 0.262 | 0.905 | 0.258 | 0.235 | 0.234 | 0.249 |
| abrupt | 8 | 0.1 | 1.252 | 0.314 | 0.283 | 0.268 | 0.285 | 0.285 | 0.906 | 0.287 | 0.253 | 0.257 | 0.279 |
| rotate_slow | 2 | 0 | 0.590 | 0.004 | 0.003 | 0.003 | 0.003 | 0.003 | 0.547 | 0.016 | 0.008 | 0.009 | 0.008 |
| rotate_slow | 2 | 0.1 | 0.589 | 0.047 | 0.044 | 0.045 | 0.049 | 0.049 | 0.547 | 0.069 | 0.042 | 0.057 | 0.042 |
| rotate_slow | 4 | 0 | 0.608 | 0.007 | 0.006 | 0.006 | 0.006 | 0.006 | 0.566 | 0.017 | 0.009 | 0.010 | 0.009 |
| rotate_slow | 4 | 0.1 | 0.608 | 0.060 | 0.053 | 0.054 | 0.055 | 0.055 | 0.566 | 0.070 | 0.050 | 0.058 | 0.052 |
| rotate_slow | 8 | 0 | 0.624 | 0.012 | 0.010 | 0.010 | 0.011 | 0.011 | 0.578 | 0.018 | 0.010 | 0.010 | 0.011 |
| rotate_slow | 8 | 0.1 | 0.624 | 0.063 | 0.059 | 0.060 | 0.061 | 0.061 | 0.578 | 0.071 | 0.055 | 0.058 | 0.065 |
| rotate_fast | 2 | 0 | 1.218 | 0.018 | 0.014 | 0.014 | 0.014 | 0.014 | 0.915 | 0.069 | 0.032 | 0.039 | 0.034 |
| rotate_fast | 2 | 0.1 | 1.218 | 0.077 | 0.069 | 0.069 | 0.070 | 0.070 | 0.916 | 0.131 | 0.076 | 0.105 | 0.085 |
| rotate_fast | 4 | 0 | 1.230 | 0.029 | 0.023 | 0.023 | 0.024 | 0.024 | 0.916 | 0.068 | 0.034 | 0.039 | 0.037 |
| rotate_fast | 4 | 0.1 | 1.229 | 0.097 | 0.085 | 0.086 | 0.093 | 0.093 | 0.916 | 0.130 | 0.088 | 0.105 | 0.090 |
| rotate_fast | 8 | 0 | 1.207 | 0.048 | 0.041 | 0.041 | 0.046 | 0.046 | 0.915 | 0.070 | 0.039 | 0.040 | 0.043 |
| rotate_fast | 8 | 0.1 | 1.205 | 0.111 | 0.103 | 0.104 | 0.124 | 0.124 | 0.916 | 0.133 | 0.102 | 0.107 | 0.102 |
| eigdrift | 2 | 0 | 1.412 | 0.302 | 0.023 | 0.023 | 0.144 | 0.112 | 0.015 | 0.044 | 0.027 | 0.032 | 0.028 |
| eigdrift | 2 | 0.1 | 1.412 | 0.289 | 0.073 | 0.073 | 0.121 | 0.163 | 0.061 | 0.106 | 0.071 | 0.095 | 0.080 |
| eigdrift | 4 | 0 | 1.134 | 0.335 | 0.031 | 0.031 | 0.092 | 0.116 | 0.023 | 0.035 | 0.023 | 0.026 | 0.024 |
| eigdrift | 4 | 0.1 | 1.135 | 0.340 | 0.083 | 0.083 | 0.144 | 0.145 | 0.082 | 0.098 | 0.070 | 0.086 | 0.070 |
| eigdrift | 8 | 0 | 0.771 | 0.224 | 0.052 | 0.052 | 0.118 | 0.149 | 0.037 | 0.031 | 0.023 | 0.024 | 0.025 |
| eigdrift | 8 | 0.1 | 0.772 | 0.229 | 0.099 | 0.103 | 0.125 | 0.189 | 0.139 | 0.096 | 0.077 | 0.084 | 0.078 |
| mixed | 2 | 0 | 1.521 | 0.401 | 0.091 | 0.194 | 0.105 | 0.121 | 0.903 | 0.075 | 0.040 | 0.049 | 0.042 |
| mixed | 2 | 0.1 | 1.519 | 0.241 | 0.118 | 0.112 | 0.131 | 0.136 | 0.904 | 0.139 | 0.084 | 0.121 | 0.089 |
| mixed | 4 | 0 | 1.420 | 0.328 | 0.147 | 0.103 | 0.102 | 0.113 | 0.911 | 0.077 | 0.041 | 0.047 | 0.044 |
| mixed | 4 | 0.1 | 1.419 | 0.332 | 0.225 | 0.102 | 0.157 | 0.216 | 0.913 | 0.141 | 0.095 | 0.122 | 0.109 |
| mixed | 8 | 0 | 1.343 | 0.236 | 0.245 | 0.108 | 0.184 | 0.145 | 0.922 | 0.076 | 0.045 | 0.046 | 0.049 |
| mixed | 8 | 0.1 | 1.342 | 0.250 | 0.271 | 0.119 | 0.186 | 0.187 | 0.922 | 0.140 | 0.110 | 0.117 | 0.111 |

## Preregistered criteria

**P1_signchange_confirmation** — rule: eigdrift noise 0.1: dual_k1x - rls_trunc CI upper <= 0.01 AND G >= 0.80 — **NOT confirmed**

| rank | diff | G | pass_ |
|---|---|---|---|
| 2 | +0.0014 [-0.0074, +0.0145] | 0.993 | False |
| 4 | +0.0121 [+0.0036, +0.0214] | 0.955 | False |
| 8 | +0.0213 [+0.0165, +0.0256] | 0.860 | False |

**P2_rotation_preserved** — rule: rotate_slow/fast noise 0.1: dual_k1x - squared_k1x CI upper <= 0.01 — **PASS (6/6)**

| scenario | rank | diff | pass_ |
|---|---|---|---|
| rotate_slow | 2 | -0.0031 [-0.0033, -0.0029] | True |
| rotate_slow | 4 | -0.0071 [-0.0073, -0.0070] | True |
| rotate_slow | 8 | -0.0040 [-0.0041, -0.0039] | True |
| rotate_fast | 2 | -0.0086 [-0.0089, -0.0082] | True |
| rotate_fast | 4 | -0.0117 [-0.0144, -0.0090] | True |
| rotate_fast | 8 | -0.0082 [-0.0084, -0.0078] | True |

**P3_vs_fq_nlms** — rule: rotate_slow/fast/eigdrift noise 0.1: dual_k1x - fq_nlms CI upper <= 0.01 — **PASS (9/9)**

| scenario | rank | diff | ops_ratio | pass_ |
|---|---|---|---|---|
| rotate_slow | 2 | -0.0251 [-0.0259, -0.0244] | 4.146 | True |
| rotate_slow | 4 | -0.0167 [-0.0184, -0.0151] | 2.606 | True |
| rotate_slow | 8 | -0.0115 [-0.0124, -0.0106] | 1.496 | True |
| rotate_fast | 2 | -0.0619 [-0.0646, -0.0591] | 4.146 | True |
| rotate_fast | 4 | -0.0443 [-0.0508, -0.0385] | 2.606 | True |
| rotate_fast | 8 | -0.0299 [-0.0330, -0.0268] | 1.496 | True |
| eigdrift | 2 | -0.0329 [-0.0441, -0.0181] | 4.146 | True |
| eigdrift | 4 | -0.0151 [-0.0237, -0.0055] | 2.606 | True |
| eigdrift | 8 | +0.0031 [-0.0027, +0.0096] | 1.496 | True |

**P4_rotation_vs_rls_trunc (secondary)** — rule: rotate noise 0.1: dual_k1x - rls_trunc CI upper <= 0.01 — **6/6 non-inferior**

| scenario | rank | diff | ops_ratio | pass_ |
|---|---|---|---|---|
| rotate_slow | 2 | +0.0020 [+0.0003, +0.0037] | 341.334 | True |
| rotate_slow | 4 | +0.0031 [+0.0010, +0.0050] | 214.769 | True |
| rotate_slow | 8 | +0.0040 [+0.0029, +0.0050] | 123.441 | True |
| rotate_fast | 2 | -0.0071 [-0.0080, -0.0061] | 341.334 | True |
| rotate_fast | 4 | -0.0024 [-0.0042, -0.0009] | 214.769 | True |
| rotate_fast | 8 | +0.0011 [-0.0015, +0.0038] | 123.441 | True |

**P5_mixed_dualnorm_gap (descriptive)** — rule: G of dual_k1x on mixed — **descriptive**

| rank | noise | G |
|---|---|---|
| 2 | 0 | 0.860 |
| 2 | 0.100 | 0.784 |
| 4 | 0 | 0.631 |
| 4 | 0.100 | 0.454 |
| 8 | 0 | -0.049 |
| 8 | 0.100 | -0.151 |

**F1_fix_on_mixed** — rule: mixed noise 0.1: fix_resid - dual_k1x CI upper < -0.01 — **rank 2: not confirmed; rank 4: CONFIRMED; rank 8: CONFIRMED**

| rank | diff | pass_ |
|---|---|---|
| 2 | +0.0131 [-0.0067, +0.0331] | False |
| 4 | -0.0674 [-0.0849, -0.0474] | True |
| 8 | -0.0856 [-0.1085, -0.0640] | True |

**F2_fix_safety** — rule: other scenarios noise 0.1: fix_resid - dual_k1x CI upper <= 0.01 — **FAIL (7/12)**

| scenario | rank | diff | pass_ |
|---|---|---|---|
| rotate_slow | 2 | +0.0057 [+0.0034, +0.0079] | True |
| rotate_slow | 4 | +0.0014 [+0.0014, +0.0015] | True |
| rotate_slow | 8 | +0.0014 [+0.0014, +0.0014] | True |
| rotate_fast | 2 | +0.0013 [+0.0012, +0.0013] | True |
| rotate_fast | 4 | +0.0080 [+0.0051, +0.0108] | False |
| rotate_fast | 8 | +0.0203 [+0.0194, +0.0211] | False |
| abrupt | 2 | +0.0001 [-0.0038, +0.0032] | True |
| abrupt | 4 | +0.0023 [-0.0017, +0.0059] | True |
| abrupt | 8 | +0.0012 [+0.0002, +0.0021] | True |
| eigdrift | 2 | +0.0481 [+0.0316, +0.0675] | False |
| eigdrift | 4 | +0.0614 [+0.0258, +0.1084] | False |
| eigdrift | 8 | +0.0261 [+0.0166, +0.0370] | False |

**F3_ablation_resid_vs_random (descriptive)** — rule: mixed: fix_resid - fix_random — **descriptive**

| rank | noise | diff | verdict |
|---|---|---|---|
| 2 | 0 | -0.0161 [-0.0396, +0.0070] | A non-inferior (CI upper <= margin) |
| 2 | 0.100 | -0.0052 [-0.0209, +0.0130] | inconclusive |
| 4 | 0 | -0.0104 [-0.0478, +0.0260] | inconclusive |
| 4 | 0.100 | -0.0594 [-0.1155, -0.0148] | A better (beyond margin) |
| 8 | 0 | +0.0390 [-0.0265, +0.1197] | inconclusive |
| 8 | 0.100 | -0.0010 [-0.0269, +0.0248] | inconclusive |

**F4_fix_vs_references_on_mixed (descriptive)** — rule: G of fix_resid; fix_resid - rls_trunc; fix_resid - fq_nlms — **descriptive**

| rank | noise | G | vs_rls | vs_fq |
|---|---|---|---|---|
| 2 | 0 | 0.821 | +0.0644 [+0.0467, +0.0836] | +0.0297 [+0.0108, +0.0504] |
| 2 | 0.100 | 0.700 | +0.0470 [+0.0300, +0.0652] | -0.0074 [-0.0241, +0.0113] |
| 4 | 0 | 0.788 | +0.0609 [+0.0408, +0.0831] | +0.0250 [+0.0050, +0.0495] |
| 4 | 0.100 | 0.738 | +0.0621 [+0.0400, +0.0887] | +0.0162 [-0.0054, +0.0431] |
| 8 | 0 | 0.272 | +0.1393 [+0.0868, +0.2086] | +0.1078 [+0.0548, +0.1788] |
| 8 | 0.100 | 0.461 | +0.0753 [+0.0515, +0.1018] | +0.0458 [+0.0227, +0.0720] |


## Recovery after abrupt switches (samples; mean of per-seed censored means [CI]; never = switches not recovered of 36)

| rank | noise | method | <=0.10 | never | <=0.20 | never |
|---|---|---|---|---|---|---|
| 2 | 0 | squared_k1x | 555 [522, 592] | 0 | 462 [433, 495] | 0 |
| 2 | 0 | dual_k1x | 497 [476, 525] | 0 | 359 [342, 381] | 0 |
| 2 | 0 | dual_k2x | 499 [464, 540] | 0 | 360 [338, 387] | 0 |
| 2 | 0 | fix_resid | 482 [444, 530] | 0 | 372 [348, 404] | 0 |
| 2 | 0 | fix_random | 482 [443, 529] | 0 | 372 [347, 403] | 0 |
| 2 | 0 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0 | fq_nlms | 925 [911, 939] | 0 | 695 [677, 712] | 0 |
| 2 | 0 | rls_trunc | 329 [323, 336] | 0 | 290 [284, 295] | 0 |
| 2 | 0 | rls_full | 491 [484, 498] | 0 | 414 [407, 421] | 0 |
| 2 | 0 | rt_win | 281 [280, 283] | 0 | 269 [266, 271] | 0 |
| 2 | 0.1 | squared_k1x | 673 [647, 707] | 0 | 504 [476, 534] | 0 |
| 2 | 0.1 | dual_k1x | 508 [476, 540] | 0 | 341 [323, 361] | 0 |
| 2 | 0.1 | dual_k2x | 572 [525, 626] | 0 | 335 [325, 343] | 0 |
| 2 | 0.1 | fix_resid | 658 [589, 723] | 0 | 351 [332, 371] | 0 |
| 2 | 0.1 | fix_random | 658 [588, 725] | 0 | 351 [333, 371] | 0 |
| 2 | 0.1 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0.1 | fq_nlms | 2530 [2283, 2779] | 6 | 773 [754, 792] | 0 |
| 2 | 0.1 | rls_trunc | 471 [462, 480] | 0 | 375 [365, 385] | 0 |
| 2 | 0.1 | rls_full | 664 [644, 686] | 0 | 429 [422, 435] | 0 |
| 2 | 0.1 | rt_win | 339 [335, 343] | 0 | 314 [311, 317] | 0 |
| 4 | 0 | squared_k1x | 781 [717, 853] | 0 | 653 [593, 722] | 0 |
| 4 | 0 | dual_k1x | 608 [578, 636] | 0 | 503 [477, 527] | 0 |
| 4 | 0 | dual_k2x | 606 [576, 634] | 0 | 501 [475, 527] | 0 |
| 4 | 0 | fix_resid | 650 [624, 673] | 0 | 514 [492, 536] | 0 |
| 4 | 0 | fix_random | 650 [625, 674] | 0 | 514 [491, 536] | 0 |
| 4 | 0 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0 | fq_nlms | 933 [923, 943] | 0 | 716 [704, 730] | 0 |
| 4 | 0 | rls_trunc | 342 [338, 346] | 0 | 300 [297, 304] | 0 |
| 4 | 0 | rls_full | 490 [486, 494] | 0 | 415 [411, 419] | 0 |
| 4 | 0 | rt_win | 286 [284, 287] | 0 | 276 [275, 277] | 0 |
| 4 | 0.1 | squared_k1x | 1036 [985, 1096] | 0 | 753 [696, 823] | 0 |
| 4 | 0.1 | dual_k1x | 925 [873, 989] | 0 | 532 [507, 555] | 0 |
| 4 | 0.1 | dual_k2x | 940 [878, 1014] | 0 | 466 [453, 480] | 0 |
| 4 | 0.1 | fix_resid | 989 [932, 1041] | 0 | 551 [524, 576] | 0 |
| 4 | 0.1 | fix_random | 989 [933, 1042] | 0 | 551 [525, 575] | 0 |
| 4 | 0.1 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0.1 | fq_nlms | 2562 [2345, 2800] | 3 | 782 [765, 798] | 0 |
| 4 | 0.1 | rls_trunc | 501 [492, 510] | 0 | 395 [391, 400] | 0 |
| 4 | 0.1 | rls_full | 676 [643, 706] | 0 | 431 [427, 436] | 0 |
| 4 | 0.1 | rt_win | 367 [359, 376] | 0 | 324 [323, 326] | 0 |
| 8 | 0 | squared_k1x | 1139 [1027, 1302] | 0 | 930 [821, 1086] | 0 |
| 8 | 0 | dual_k1x | 1024 [970, 1088] | 0 | 834 [774, 900] | 0 |
| 8 | 0 | dual_k2x | 1025 [968, 1089] | 0 | 830 [774, 889] | 0 |
| 8 | 0 | fix_resid | 1069 [1018, 1123] | 0 | 855 [803, 907] | 0 |
| 8 | 0 | fix_random | 1069 [1018, 1121] | 0 | 855 [803, 908] | 0 |
| 8 | 0 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0 | fq_nlms | 926 [907, 947] | 0 | 699 [684, 714] | 0 |
| 8 | 0 | rls_trunc | 486 [480, 493] | 0 | 414 [406, 420] | 0 |
| 8 | 0 | rls_full | 495 [490, 501] | 0 | 420 [413, 427] | 0 |
| 8 | 0 | rt_win | 340 [339, 342] | 0 | 328 [326, 330] | 0 |
| 8 | 0.1 | squared_k1x | 3159 [2907, 3390] | 10 | 1051 [931, 1206] | 0 |
| 8 | 0.1 | dual_k1x | 1611 [1508, 1718] | 0 | 904 [827, 981] | 0 |
| 8 | 0.1 | dual_k2x | 1588 [1479, 1700] | 0 | 741 [718, 766] | 0 |
| 8 | 0.1 | fix_resid | 1671 [1579, 1760] | 0 | 907 [843, 974] | 0 |
| 8 | 0.1 | fix_random | 1671 [1579, 1762] | 0 | 907 [845, 973] | 0 |
| 8 | 0.1 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0.1 | fq_nlms | 2714 [2378, 3019] | 9 | 764 [748, 779] | 0 |
| 8 | 0.1 | rls_trunc | 571 [554, 589] | 0 | 427 [419, 436] | 0 |
| 8 | 0.1 | rls_full | 640 [617, 664] | 0 | 439 [432, 446] | 0 |
| 8 | 0.1 | rt_win | 1099 [895, 1319] | 0 | 334 [332, 336] | 0 |

## Key paired comparisons, noise 0.1 (A - B, mean [CI], verdict, ops ratio B/A)

| scenario | rank | A | B | diff [CI] | verdict | A better seeds | ops B/A |
|---|---|---|---|---|---|---|---|
| abrupt | 2 | dual_k1x | rls_trunc | -0.0088 [-0.0187, +0.0013] | A non-inferior (CI upper <= margin) | 8/12 | 341.3 |
| abrupt | 2 | dual_k1x | fq_nlms | -0.0722 [-0.0804, -0.0632] | A better (beyond margin) | 12/12 | 4.1 |
| abrupt | 2 | dual_k2x | dual_k1x | -0.0106 [-0.0169, -0.0053] | A non-inferior (CI upper <= margin) | 10/12 | 0.6 |
| abrupt | 2 | fix_resid | dual_k1x | +0.0001 [-0.0038, +0.0032] | equivalent within margin | 3/12 | 0.6 |
| abrupt | 4 | dual_k1x | rls_trunc | +0.0126 [+0.0046, +0.0211] | A worse (CI overlaps margin) | 2/12 | 214.8 |
| abrupt | 4 | dual_k1x | fq_nlms | -0.0384 [-0.0459, -0.0302] | A better (beyond margin) | 12/12 | 2.6 |
| abrupt | 4 | dual_k2x | dual_k1x | -0.0135 [-0.0185, -0.0094] | A non-inferior (CI upper <= margin) | 12/12 | 0.6 |
| abrupt | 4 | fix_resid | dual_k1x | +0.0023 [-0.0017, +0.0059] | equivalent within margin | 2/12 | 0.7 |
| abrupt | 8 | dual_k1x | rls_trunc | +0.0304 [+0.0234, +0.0361] | A worse (beyond margin) | 0/12 | 123.4 |
| abrupt | 8 | dual_k1x | fq_nlms | -0.0040 [-0.0104, +0.0020] | A non-inferior (CI upper <= margin) | 9/12 | 1.5 |
| abrupt | 8 | dual_k2x | dual_k1x | -0.0150 [-0.0188, -0.0116] | A better (beyond margin) | 12/12 | 0.5 |
| abrupt | 8 | fix_resid | dual_k1x | +0.0012 [+0.0002, +0.0021] | equivalent within margin | 4/12 | 0.8 |
| rotate_slow | 2 | dual_k1x | rls_trunc | +0.0020 [+0.0003, +0.0037] | equivalent within margin | 3/12 | 341.3 |
| rotate_slow | 2 | dual_k1x | fq_nlms | -0.0251 [-0.0259, -0.0244] | A better (beyond margin) | 12/12 | 4.1 |
| rotate_slow | 2 | dual_k2x | dual_k1x | +0.0012 [+0.0010, +0.0013] | equivalent within margin | 0/12 | 0.6 |
| rotate_slow | 2 | fix_resid | dual_k1x | +0.0057 [+0.0034, +0.0079] | equivalent within margin | 1/12 | 0.6 |
| rotate_slow | 4 | dual_k1x | rls_trunc | +0.0031 [+0.0010, +0.0050] | equivalent within margin | 2/12 | 214.8 |
| rotate_slow | 4 | dual_k1x | fq_nlms | -0.0167 [-0.0184, -0.0151] | A better (beyond margin) | 12/12 | 2.6 |
| rotate_slow | 4 | dual_k2x | dual_k1x | +0.0009 [+0.0008, +0.0010] | equivalent within margin | 0/12 | 0.6 |
| rotate_slow | 4 | fix_resid | dual_k1x | +0.0014 [+0.0014, +0.0015] | equivalent within margin | 0/12 | 0.7 |
| rotate_slow | 8 | dual_k1x | rls_trunc | +0.0040 [+0.0029, +0.0050] | equivalent within margin | 0/12 | 123.4 |
| rotate_slow | 8 | dual_k1x | fq_nlms | -0.0115 [-0.0124, -0.0106] | A better (beyond margin) | 12/12 | 1.5 |
| rotate_slow | 8 | dual_k2x | dual_k1x | +0.0007 [+0.0007, +0.0008] | equivalent within margin | 0/12 | 0.5 |
| rotate_slow | 8 | fix_resid | dual_k1x | +0.0014 [+0.0014, +0.0014] | equivalent within margin | 0/12 | 0.8 |
| rotate_fast | 2 | dual_k1x | rls_trunc | -0.0071 [-0.0080, -0.0061] | equivalent within margin | 12/12 | 341.3 |
| rotate_fast | 2 | dual_k1x | fq_nlms | -0.0619 [-0.0646, -0.0591] | A better (beyond margin) | 12/12 | 4.1 |
| rotate_fast | 2 | dual_k2x | dual_k1x | +0.0004 [+0.0004, +0.0005] | equivalent within margin | 0/12 | 0.6 |
| rotate_fast | 2 | fix_resid | dual_k1x | +0.0013 [+0.0012, +0.0013] | equivalent within margin | 0/12 | 0.6 |
| rotate_fast | 4 | dual_k1x | rls_trunc | -0.0024 [-0.0042, -0.0009] | equivalent within margin | 10/12 | 214.8 |
| rotate_fast | 4 | dual_k1x | fq_nlms | -0.0443 [-0.0508, -0.0385] | A better (beyond margin) | 12/12 | 2.6 |
| rotate_fast | 4 | dual_k2x | dual_k1x | +0.0004 [+0.0003, +0.0005] | equivalent within margin | 0/12 | 0.6 |
| rotate_fast | 4 | fix_resid | dual_k1x | +0.0080 [+0.0051, +0.0108] | A worse (CI overlaps margin) | 1/12 | 0.7 |
| rotate_fast | 8 | dual_k1x | rls_trunc | +0.0011 [-0.0015, +0.0038] | equivalent within margin | 5/12 | 123.4 |
| rotate_fast | 8 | dual_k1x | fq_nlms | -0.0299 [-0.0330, -0.0268] | A better (beyond margin) | 12/12 | 1.5 |
| rotate_fast | 8 | dual_k2x | dual_k1x | +0.0003 [+0.0002, +0.0004] | equivalent within margin | 0/12 | 0.5 |
| rotate_fast | 8 | fix_resid | dual_k1x | +0.0203 [+0.0194, +0.0211] | A worse (beyond margin) | 0/12 | 0.8 |
| eigdrift | 2 | dual_k1x | rls_trunc | +0.0014 [-0.0074, +0.0145] | inconclusive | 8/12 | 341.3 |
| eigdrift | 2 | dual_k1x | fq_nlms | -0.0329 [-0.0441, -0.0181] | A better (beyond margin) | 11/12 | 4.1 |
| eigdrift | 2 | dual_k2x | dual_k1x | +0.0005 [+0.0002, +0.0007] | equivalent within margin | 1/12 | 0.6 |
| eigdrift | 2 | fix_resid | dual_k1x | +0.0481 [+0.0316, +0.0675] | A worse (beyond margin) | 0/12 | 0.6 |
| eigdrift | 4 | dual_k1x | rls_trunc | +0.0121 [+0.0036, +0.0214] | A worse (CI overlaps margin) | 5/12 | 214.8 |
| eigdrift | 4 | dual_k1x | fq_nlms | -0.0151 [-0.0237, -0.0055] | A non-inferior (CI upper <= margin) | 10/12 | 2.6 |
| eigdrift | 4 | dual_k2x | dual_k1x | +0.0006 [+0.0002, +0.0010] | equivalent within margin | 1/12 | 0.6 |
| eigdrift | 4 | fix_resid | dual_k1x | +0.0614 [+0.0258, +0.1084] | A worse (beyond margin) | 2/12 | 0.7 |
| eigdrift | 8 | dual_k1x | rls_trunc | +0.0213 [+0.0165, +0.0256] | A worse (beyond margin) | 0/12 | 123.4 |
| eigdrift | 8 | dual_k1x | fq_nlms | +0.0031 [-0.0027, +0.0096] | equivalent within margin | 4/12 | 1.5 |
| eigdrift | 8 | dual_k2x | dual_k1x | +0.0040 [-0.0017, +0.0094] | equivalent within margin | 4/12 | 0.5 |
| eigdrift | 8 | fix_resid | dual_k1x | +0.0261 [+0.0166, +0.0370] | A worse (beyond margin) | 0/12 | 0.8 |
| mixed | 2 | dual_k1x | rls_trunc | +0.0339 [+0.0282, +0.0422] | A worse (beyond margin) | 0/12 | 341.3 |
| mixed | 2 | dual_k1x | fq_nlms | -0.0204 [-0.0278, -0.0102] | A better (beyond margin) | 11/12 | 4.1 |
| mixed | 2 | dual_k2x | dual_k1x | -0.0063 [-0.0279, +0.0336] | inconclusive | 11/12 | 0.6 |
| mixed | 2 | fix_resid | dual_k1x | +0.0131 [-0.0067, +0.0331] | inconclusive | 6/12 | 0.6 |
| mixed | 4 | dual_k1x | rls_trunc | +0.1295 [+0.1122, +0.1604] | A worse (beyond margin) | 0/12 | 214.8 |
| mixed | 4 | dual_k1x | fq_nlms | +0.0836 [+0.0653, +0.1153] | A worse (beyond margin) | 0/12 | 2.6 |
| mixed | 4 | dual_k2x | dual_k1x | -0.1224 [-0.1541, -0.1038] | A better (beyond margin) | 12/12 | 0.6 |
| mixed | 4 | fix_resid | dual_k1x | -0.0674 [-0.0849, -0.0474] | A better (beyond margin) | 11/12 | 0.7 |
| mixed | 8 | dual_k1x | rls_trunc | +0.1609 [+0.1321, +0.1891] | A worse (beyond margin) | 0/12 | 123.4 |
| mixed | 8 | dual_k1x | fq_nlms | +0.1314 [+0.1033, +0.1591] | A worse (beyond margin) | 0/12 | 1.5 |
| mixed | 8 | dual_k2x | dual_k1x | -0.1518 [-0.1810, -0.1220] | A better (beyond margin) | 12/12 | 0.5 |
| mixed | 8 | fix_resid | dual_k1x | -0.0856 [-0.1085, -0.0640] | A better (beyond margin) | 12/12 | 0.8 |

## Selected configs at grid edge (tuning seeds)

- abrupt r2 n0 fix_resid: {"mu_a": 0.1, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: tau;Ts;eta
- abrupt r2 n0 fix_random: {"mu_a": 0.1, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: tau;Ts
- abrupt r2 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- abrupt r2 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r2 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r2 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;tau;Ts;eta
- abrupt r2 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: mu_a;tau;Ts
- abrupt r2 n0.1 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- abrupt r4 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r4 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r4 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;tau;Ts;eta
- abrupt r4 n0 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: mu_a;tau;Ts
- abrupt r4 n0 rt_win: {"W": 192, "alpha": 0.001, "R": 10} edge: alpha;R
- abrupt r4 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r4 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r4 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;tau;Ts;eta
- abrupt r4 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: mu_a;tau;Ts
- abrupt r4 n0.1 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- abrupt r8 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r8 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r8 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;tau;Ts;eta
- abrupt r8 n0 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: mu_a;tau;Ts
- abrupt r8 n0 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- abrupt r8 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r8 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 1} edge: mu_a
- abrupt r8 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;tau;Ts;eta
- abrupt r8 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: mu_a;tau;Ts
- abrupt r8 n0.1 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- rotate_slow r2 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1.9} edge: mu_a;mu_w
- rotate_slow r2 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.9} edge: mu_a;mu_w
- rotate_slow r2 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_slow r2 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_slow r2 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- rotate_slow r2 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 0.1} edge: mu_a;mu_w
- rotate_slow r2 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.1} edge: mu_a;mu_w
- rotate_slow r2 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_slow r2 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_slow r2 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- rotate_slow r4 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_slow r4 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_slow r4 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_slow r4 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_slow r4 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- rotate_slow r4 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 0.3} edge: mu_a
- rotate_slow r4 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.3} edge: mu_a
- rotate_slow r4 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_slow r4 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_slow r4 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 25} edge: W;alpha
- rotate_slow r8 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_slow r8 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_slow r8 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_slow r8 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_slow r8 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- rotate_slow r8 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 0.3} edge: mu_a
- rotate_slow r8 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.3} edge: mu_a
- rotate_slow r8 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_slow r8 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_slow r8 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- rotate_fast r2 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1.9} edge: mu_a;mu_w
- rotate_fast r2 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.9} edge: mu_a;mu_w
- rotate_fast r2 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_fast r2 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_fast r2 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- rotate_fast r2 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 0.3} edge: mu_a
- rotate_fast r2 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.3} edge: mu_a
- rotate_fast r2 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_fast r2 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_fast r2 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- rotate_fast r4 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_fast r4 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_fast r4 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_fast r4 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_fast r4 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- rotate_fast r4 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- rotate_fast r4 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- rotate_fast r4 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_fast r4 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_fast r4 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- rotate_fast r8 n0 dual_k1x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_fast r8 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- rotate_fast r8 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- rotate_fast r8 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- rotate_fast r8 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- rotate_fast r8 n0.1 dual_k1x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- rotate_fast r8 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- rotate_fast r8 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250, "eta": 0.02} edge: mu_a;tau;Ts;eta
- rotate_fast r8 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: mu_a;tau;Ts
- rotate_fast r8 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- eigdrift r2 n0 dual_k1x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r2 n0 dual_k2x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r2 n0 fix_resid: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.2, "Ts": 250, "eta": 0.02} edge: mu_a;mu_w;tau;Ts;eta
- eigdrift r2 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.2, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- eigdrift r2 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- eigdrift r2 n0.1 dual_k1x: {"mu_a": 0.3, "mu_w": 0.1} edge: mu_w
- eigdrift r2 n0.1 dual_k2x: {"mu_a": 0.3, "mu_w": 0.1} edge: mu_w
- eigdrift r2 n0.1 fix_resid: {"mu_a": 0.3, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.1} edge: mu_a;mu_w;tau;Ts;eta
- eigdrift r2 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.2, "Ts": 250} edge: mu_a;tau;Ts
- eigdrift r2 n0.1 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- eigdrift r4 n0 dual_k1x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r4 n0 dual_k2x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r4 n0 fix_resid: {"mu_a": 0.1, "mu_w": 0.3, "tau": 0.05, "Ts": 250, "eta": 0.1} edge: mu_w;tau;Ts;eta
- eigdrift r4 n0 fix_random: {"mu_a": 0.1, "mu_w": 1.9, "tau": 0.2, "Ts": 1000} edge: mu_w;tau;Ts
- eigdrift r4 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- eigdrift r4 n0.1 dual_k1x: {"mu_a": 0.3, "mu_w": 0.1} edge: mu_w
- eigdrift r4 n0.1 dual_k2x: {"mu_a": 0.3, "mu_w": 0.1} edge: mu_w
- eigdrift r4 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 0.3, "tau": 0.2, "Ts": 1000, "eta": 0.1} edge: mu_a;mu_w;tau;Ts;eta
- eigdrift r4 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.2, "Ts": 1000} edge: mu_a;tau;Ts
- eigdrift r4 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- eigdrift r8 n0 dual_k1x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r8 n0 dual_k2x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r8 n0 fix_resid: {"mu_a": 0.3, "mu_w": 1, "tau": 0.05, "Ts": 1000, "eta": 0.1} edge: mu_a;tau;Ts;eta
- eigdrift r8 n0 fix_random: {"mu_a": 0.1, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: tau;Ts
- eigdrift r8 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- eigdrift r8 n0.1 dual_k1x: {"mu_a": 0.6, "mu_w": 0.1} edge: mu_a;mu_w
- eigdrift r8 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- eigdrift r8 n0.1 fix_resid: {"mu_a": 0.3, "mu_w": 0.3, "tau": 0.05, "Ts": 1000, "eta": 0.1} edge: mu_a;mu_w;tau;Ts;eta
- eigdrift r8 n0.1 fix_random: {"mu_a": 0.1, "mu_w": 1, "tau": 0.05, "Ts": 250} edge: tau;Ts
- eigdrift r8 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
- mixed r2 n0 dual_k1x: {"mu_a": 0.6, "mu_w": 0.3} edge: mu_a
- mixed r2 n0 dual_k2x: {"mu_a": 0.03, "mu_w": 1.9} edge: mu_w
- mixed r2 n0 fix_resid: {"mu_a": 0.1, "mu_w": 1.9, "tau": 0.05, "Ts": 250, "eta": 0.1} edge: mu_w;tau;Ts;eta
- mixed r2 n0 fix_random: {"mu_a": 0.03, "mu_w": 1.9, "tau": 0.05, "Ts": 250} edge: mu_a;mu_w;tau;Ts
- mixed r2 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- mixed r2 n0.1 dual_k1x: {"mu_a": 0.6, "mu_w": 0.3} edge: mu_a
- mixed r2 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- mixed r2 n0.1 fix_resid: {"mu_a": 0.1, "mu_w": 0.3, "tau": 0.2, "Ts": 1000, "eta": 0.1} edge: mu_w;tau;Ts;eta
- mixed r2 n0.1 fix_random: {"mu_a": 0.1, "mu_w": 1, "tau": 0.2, "Ts": 1000} edge: tau;Ts
- mixed r2 n0.1 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- mixed r4 n0 dual_k1x: {"mu_a": 0.6, "mu_w": 0.3} edge: mu_a
- mixed r4 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- mixed r4 n0 fix_resid: {"mu_a": 0.1, "mu_w": 1.9, "tau": 0.2, "Ts": 1000, "eta": 0.1} edge: mu_w;tau;Ts;eta
- mixed r4 n0 fix_random: {"mu_a": 0.1, "mu_w": 1, "tau": 0.2, "Ts": 1000} edge: tau;Ts
- mixed r4 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- mixed r4 n0.1 dual_k1x: {"mu_a": 0.6, "mu_w": 1.9} edge: mu_a;mu_w
- mixed r4 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- mixed r4 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.2, "Ts": 1000, "eta": 0.1} edge: mu_a;tau;Ts;eta
- mixed r4 n0.1 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.05, "Ts": 1000} edge: mu_a;tau;Ts
- mixed r4 n0.1 rt_win: {"W": 250, "alpha": 0.001, "R": 10} edge: alpha;R
- mixed r8 n0 dual_k1x: {"mu_a": 0.6, "mu_w": 0.3} edge: mu_a
- mixed r8 n0 dual_k2x: {"mu_a": 0.01, "mu_w": 1.5} edge: mu_a
- mixed r8 n0 fix_resid: {"mu_a": 0.3, "mu_w": 1, "tau": 0.2, "Ts": 250, "eta": 0.1} edge: mu_a;tau;Ts;eta
- mixed r8 n0 fix_random: {"mu_a": 0.03, "mu_w": 1, "tau": 0.2, "Ts": 1000} edge: mu_a;tau;Ts
- mixed r8 n0 rt_win: {"W": 192, "alpha": 0.0001, "R": 10} edge: alpha;R
- mixed r8 n0.1 dual_k1x: {"mu_a": 0.6, "mu_w": 0.3} edge: mu_a
- mixed r8 n0.1 dual_k2x: {"mu_a": 0.01, "mu_w": 0.6} edge: mu_a
- mixed r8 n0.1 fix_resid: {"mu_a": 0.03, "mu_w": 1, "tau": 0.2, "Ts": 1000, "eta": 0.02} edge: mu_a;tau;Ts;eta
- mixed r8 n0.1 fix_random: {"mu_a": 0.1, "mu_w": 1, "tau": 0.2, "Ts": 1000} edge: tau;Ts
- mixed r8 n0.1 rt_win: {"W": 500, "alpha": 0.001, "R": 10} edge: W;alpha;R
