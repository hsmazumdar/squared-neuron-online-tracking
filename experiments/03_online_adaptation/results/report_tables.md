## Average prequential nRMSE (mean over 12 eval seeds; n_ok/12 if <12) | ops/sample | state floats


### noise 0

| scenario | rank | static | squared_k1x | squared_k2x | relu | rt_win_R100 | rt_win_R1000 | rls_trunc | rls_full |
|---|---|---|---|---|---|---|---|---|---|
| abrupt | 2 | 1.269 | 0.237 | 0.230 | 0.848 | 0.261 | 0.634 | 0.205 | 0.235 |
| abrupt | 4 | 1.244 | 0.262 | 0.260 | 0.880 | 0.270 | 0.625 | 0.218 | 0.233 |
| abrupt | 8 | 1.261 | 0.286 | 0.284 | 0.838 | 0.289 | 0.630 | 0.236 | 0.234 |
| rotate_slow | 2 | 0.595 | 0.004 | 0.004 | 0.372 | 0.013 | 0.048 | 0.008 | 0.009 |
| rotate_slow | 4 | 0.602 | 0.007 | 0.007 | 0.411 | 0.013 | 0.048 | 0.008 | 0.010 |
| rotate_slow | 8 | 0.616 | 0.012 | 0.012 | 0.499 | 0.014 | 0.050 | 0.009 | 0.010 |
| rotate_fast | 2 | 1.229 | 0.017 | 0.017 | 0.470 | 0.052 | 0.193 | 0.032 | 0.038 |
| rotate_fast | 4 | 1.229 | 0.029 | 0.029 | 0.547 | 0.055 | 0.198 | 0.034 | 0.039 |
| rotate_fast | 8 | 1.191 | 0.047 | 0.047 | 0.607 | 0.056 | 0.194 | 0.037 | 0.038 |
| eigdrift | 2 | 1.343 | 0.357 | 0.105 | 0.451 | 0.040 | 0.142 | 0.024 | 0.029 |
| eigdrift | 4 | 1.160 | 0.380 | 0.104 | 0.528 | 0.036 | 0.131 | 0.023 | 0.026 |
| eigdrift | 8 | 0.779 | 0.234 | 0.120 | 0.533 | 0.032 | 0.109 | 0.021 | 0.022 |

### noise 0.1

| scenario | rank | static | squared_k1x | squared_k2x | relu | rt_win_R100 | rt_win_R1000 | rls_trunc | rls_full |
|---|---|---|---|---|---|---|---|---|---|
| abrupt | 2 | 1.269 | 0.264 | 0.231 | 0.848 | 0.271 | 0.635 | 0.225 | 0.255 |
| abrupt | 4 | 1.242 | 0.275 | 0.258 | 0.874 | 0.287 | 0.626 | 0.236 | 0.253 |
| abrupt | 8 | 1.260 | 0.320 | 0.296 | 0.826 | 0.314 | 0.632 | 0.253 | 0.256 |
| rotate_slow | 2 | 0.595 | 0.047 | 0.048 | 0.391 | 0.043 | 0.067 | 0.042 | 0.057 |
| rotate_slow | 4 | 0.602 | 0.060 | 0.060 | 0.413 | 0.049 | 0.074 | 0.049 | 0.057 |
| rotate_slow | 8 | 0.617 | 0.063 | 0.064 | 0.485 | 0.055 | 0.083 | 0.054 | 0.058 |
| rotate_fast | 2 | 1.228 | 0.076 | 0.077 | 0.533 | 0.090 | 0.206 | 0.075 | 0.104 |
| rotate_fast | 4 | 1.227 | 0.099 | 0.099 | 0.553 | 0.102 | 0.220 | 0.089 | 0.106 |
| rotate_fast | 8 | 1.191 | 0.110 | 0.110 | 0.606 | 0.109 | 0.229 | 0.099 | 0.104 |
| eigdrift | 2 | 1.342 | 0.452 | 0.245 | 0.476 | 0.077 | 0.160 | 0.070 | 0.091 |
| eigdrift | 4 | 1.159 | 0.384 | 0.110 | 0.534 | 0.077 | 0.159 | 0.071 | 0.086 |
| eigdrift | 8 | 0.778 | 0.240 | 0.111 | 0.532 | 0.080 | 0.140 | 0.074 | 0.081 |

### per-sample cost (ops = adds+mults+squarings+divs+ReLU cmps; amortised refit/truncation) and state memory (floats)

| rank | method | adds | mults | squarings | divs | relu | ops_total | state_floats | strategy | deployed params |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | static | 48 | 50 | 2 | 0.0 | 0 | 100 | 51 | predict only | 51 |
| 2 | squared_k1x | 121 | 108 | 22 | 1.0 | 0 | 252 | 51 | NLMS | 51 |
| 2 | squared_k2x | 191 | 182 | 28 | 1.0 | 0 | 402 | 85 | NLMS | 85 |
| 2 | relu | 131 | 110 | 22 | 1.0 | 3 | 267 | 55 | NLMS | 55 |
| 2 | rt_win_R100 | 36819 | 36664 | 39 | 1.7 | 0.0 | 73524 | 16235 | incremental | 51 |
| 2 | rt_win_R1000 | 4348 | 4295 | 6 | 0.2 | 0.0 | 8650 | 4301 | recompute | 51 |
| 2 | rls_trunc | 37237 | 49443 | 18 | 1.0 | 0.0 | 86699 | 11985 | RLS+trunc | 51 |
| 2 | rls_full | 35496 | 47702 | 16 | 1.0 | 0 | 83215 | 11934 | RLS | 153 |
| 4 | static | 80 | 84 | 4 | 0.0 | 0 | 168 | 85 | predict only | 85 |
| 4 | squared_k1x | 191 | 182 | 28 | 1.0 | 0 | 402 | 85 | NLMS | 85 |
| 4 | squared_k2x | 331 | 330 | 40 | 1.0 | 0 | 702 | 153 | NLMS | 153 |
| 4 | relu | 205 | 182 | 26 | 1.0 | 5 | 419 | 91 | NLMS | 91 |
| 4 | rt_win_R100 | 37046 | 36889 | 46 | 1.7 | 0.0 | 73983 | 16269 | incremental | 85 |
| 4 | rt_win_R1000 | 4400 | 4348 | 9 | 0.2 | 0.0 | 8757 | 4335 | recompute | 85 |
| 4 | rls_trunc | 37268 | 49477 | 20 | 1.0 | 0.0 | 86767 | 12019 | RLS+trunc | 85 |
| 4 | rls_full | 35496 | 47702 | 16 | 1.0 | 0 | 83215 | 11934 | RLS | 153 |
| 8 | static | 144 | 152 | 8 | 0.0 | 0 | 304 | 153 | predict only | 153 |
| 8 | squared_k1x | 331 | 330 | 40 | 1.0 | 0 | 702 | 153 | NLMS | 153 |
| 8 | squared_k2x | 611 | 626 | 64 | 1.0 | 0 | 1302 | 289 | NLMS | 289 |
| 8 | relu | 316 | 290 | 32 | 1.0 | 8 | 647 | 145 | NLMS | 145 |
| 8 | rt_win_R100 | 37536 | 37373 | 60 | 1.8 | 0.0 | 74971 | 16337 | incremental | 153 |
| 8 | rt_win_R1000 | 4506 | 4457 | 14 | 0.2 | 0.0 | 8978 | 4403 | recompute | 153 |
| 8 | rls_trunc | 37332 | 49545 | 24 | 1.0 | 0.0 | 86902 | 12087 | RLS+trunc | 153 |
| 8 | rls_full | 35496 | 47702 | 16 | 1.0 | 0 | 83215 | 11934 | RLS | 153 |

(window methods: cost depends on selected W; row shows abrupt/noise 0 selection; all selections in summary.csv)


## Recovery after abrupt switches (mean over seeds of per-seed mean over 3 switches, never censored at 4000; 95% bootstrap CI; never = switches not recovered /36)

| rank | noise | threshold | static | squared_k1x | squared_k2x | relu | rt_win_R100 | rt_win_R1000 | rls_trunc | rls_full |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 0.1 | 4000 [4000,4000] n36 | 598 [561,639] n0 | 527 [484,592] n0 | 4000 [4000,4000] n36 | 395 [394,396] n0 | 1098 [1098,1099] n0 | 329 [325,334] n0 | 353 [349,358] n0 |
| 2 | 0 | 0.2 | 4000 [4000,4000] n36 | 503 [468,541] n0 | 437 [394,500] n0 | 4000 [4000,4000] n36 | 380 [375,383] n0 | 1096 [1096,1097] n0 | 286 [279,291] n0 | 314 [309,319] n0 |
| 2 | 0.1 | 0.1 | 4000 [4000,4000] n36 | 752 [702,801] n0 | 705 [671,734] n0 | 4000 [4000,4000] n36 | 397 [396,397] n0 | 1098 [1098,1099] n0 | 392 [378,407] n0 | 674 [638,715] n0 |
| 2 | 0.1 | 0.2 | 4000 [4000,4000] n36 | 575 [525,631] n0 | 445 [424,465] n0 | 4000 [4000,4000] n36 | 382 [378,385] n0 | 1096 [1096,1097] n0 | 295 [289,301] n0 | 429 [421,437] n0 |
| 4 | 0 | 0.1 | 4000 [4000,4000] n36 | 864 [815,924] n0 | 849 [812,886] n0 | 4000 [4000,4000] n36 | 397 [396,397] n0 | 1099 [1099,1099] n0 | 340 [337,344] n0 | 353 [350,356] n0 |
| 4 | 0 | 0.2 | 4000 [4000,4000] n36 | 707 [667,759] n0 | 693 [666,722] n0 | 4000 [4000,4000] n36 | 388 [385,390] n0 | 1097 [1096,1098] n0 | 298 [294,303] n0 | 314 [311,318] n0 |
| 4 | 0.1 | 0.1 | 4000 [4000,4000] n36 | 1005 [955,1053] n0 | 960 [929,989] n0 | 4000 [4000,4000] n36 | 414 [403,430] n0 | 1099 [1099,1100] n0 | 499 [494,503] n0 | 699 [651,756] n0 |
| 4 | 0.1 | 0.2 | 4000 [4000,4000] n36 | 732 [694,772] n0 | 634 [620,650] n0 | 4000 [4000,4000] n36 | 391 [388,393] n0 | 1097 [1096,1098] n0 | 388 [380,396] n0 | 430 [425,436] n0 |
| 8 | 0 | 0.1 | 4000 [4000,4000] n36 | 1141 [1098,1194] n0 | 1121 [1080,1169] n0 | 4000 [4000,4000] n36 | 397 [397,398] n0 | 1099 [1099,1099] n0 | 481 [475,486] n0 | 487 [481,493] n0 |
| 8 | 0 | 0.2 | 4000 [4000,4000] n36 | 941 [903,987] n0 | 925 [887,971] n0 | 4000 [4000,4000] n36 | 392 [391,394] n0 | 1097 [1096,1098] n0 | 406 [401,412] n0 | 414 [408,419] n0 |
| 8 | 0.1 | 0.1 | 4000 [4000,4000] n36 | 1732 [1621,1845] n0 | 3336 [3082,3595] n18 | 4000 [4000,4000] n36 | 796 [673,954] n0 | 1099 [1099,1099] n0 | 567 [551,583] n0 | 674 [640,709] n0 |
| 8 | 0.1 | 0.2 | 4000 [4000,4000] n36 | 1236 [1163,1325] n0 | 861 [844,877] n0 | 4000 [4000,4000] n36 | 395 [393,396] n0 | 1097 [1096,1098] n0 | 422 [417,429] n0 | 435 [430,440] n0 |

## Paired comparisons, squared k=r minus other, avg nRMSE (95% bootstrap CI), margin 0.01

| other | scenario | rank | noise | squared | other | diff [CI] | verdict | ops ratio other/sq | mem ratio |
|---|---|---|---|---|---|---|---|---|---|
| rt_win_R100 | abrupt | 2 | 0 | 0.237 | 0.261 | -0.024 [-0.040,-0.007] | squared better (within/overlapping margin) | 292 | 318 |
| rt_win_R100 | abrupt | 2 | 0.1 | 0.264 | 0.271 | -0.007 [-0.025,+0.014] | inconclusive | 292 | 318 |
| rt_win_R100 | abrupt | 4 | 0 | 0.262 | 0.270 | -0.008 [-0.018,+0.003] | inconclusive | 184 | 191 |
| rt_win_R100 | abrupt | 4 | 0.1 | 0.275 | 0.287 | -0.011 [-0.020,-0.003] | squared better (within/overlapping margin) | 184 | 191 |
| rt_win_R100 | abrupt | 8 | 0 | 0.286 | 0.289 | -0.003 [-0.013,+0.005] | inconclusive | 107 | 107 |
| rt_win_R100 | abrupt | 8 | 0.1 | 0.320 | 0.314 | +0.006 [-0.004,+0.016] | inconclusive | 107 | 107 |
| rt_win_R100 | rotate_slow | 2 | 0 | 0.004 | 0.013 | -0.009 [-0.010,-0.008] | equivalent within margin | 292 | 318 |
| rt_win_R100 | rotate_slow | 2 | 0.1 | 0.047 | 0.043 | +0.004 [+0.002,+0.005] | equivalent within margin | 297 | 402 |
| rt_win_R100 | rotate_slow | 4 | 0 | 0.007 | 0.013 | -0.006 [-0.007,-0.006] | equivalent within margin | 184 | 191 |
| rt_win_R100 | rotate_slow | 4 | 0.1 | 0.060 | 0.049 | +0.010 [+0.009,+0.011] | squared worse (within/overlapping margin) | 196 | 341 |
| rt_win_R100 | rotate_slow | 8 | 0 | 0.012 | 0.014 | -0.002 [-0.003,-0.002] | equivalent within margin | 107 | 107 |
| rt_win_R100 | rotate_slow | 8 | 0.1 | 0.063 | 0.055 | +0.008 [+0.007,+0.009] | equivalent within margin | 117 | 190 |
| rt_win_R100 | rotate_fast | 2 | 0 | 0.017 | 0.052 | -0.035 [-0.038,-0.032] | squared better (beyond margin) | 292 | 318 |
| rt_win_R100 | rotate_fast | 2 | 0.1 | 0.076 | 0.090 | -0.013 [-0.015,-0.012] | squared better (beyond margin) | 292 | 318 |
| rt_win_R100 | rotate_fast | 4 | 0 | 0.029 | 0.055 | -0.026 [-0.030,-0.023] | squared better (beyond margin) | 184 | 191 |
| rt_win_R100 | rotate_fast | 4 | 0.1 | 0.099 | 0.102 | -0.003 [-0.010,+0.003] | equivalent within margin | 188 | 241 |
| rt_win_R100 | rotate_fast | 8 | 0 | 0.047 | 0.056 | -0.009 [-0.011,-0.007] | squared better (within/overlapping margin) | 107 | 107 |
| rt_win_R100 | rotate_fast | 8 | 0.1 | 0.110 | 0.109 | +0.001 [-0.002,+0.004] | equivalent within margin | 110 | 135 |
| rt_win_R100 | eigdrift | 2 | 0 | 0.357 | 0.040 | +0.318 [+0.264,+0.386] | squared worse (beyond margin) | 292 | 318 |
| rt_win_R100 | eigdrift | 2 | 0.1 | 0.452 | 0.077 | +0.375 [+0.307,+0.444] | squared worse (beyond margin) | 297 | 402 |
| rt_win_R100 | eigdrift | 4 | 0 | 0.380 | 0.036 | +0.343 [+0.303,+0.383] | squared worse (beyond margin) | 184 | 191 |
| rt_win_R100 | eigdrift | 4 | 0.1 | 0.384 | 0.077 | +0.307 [+0.267,+0.347] | squared worse (beyond margin) | 188 | 241 |
| rt_win_R100 | eigdrift | 8 | 0 | 0.234 | 0.032 | +0.203 [+0.184,+0.221] | squared worse (beyond margin) | 107 | 107 |
| rt_win_R100 | eigdrift | 8 | 0.1 | 0.240 | 0.080 | +0.160 [+0.142,+0.180] | squared worse (beyond margin) | 110 | 135 |
| rt_win_R1000 | abrupt | 2 | 0 | 0.237 | 0.634 | -0.397 [-0.415,-0.377] | squared better (beyond margin) | 34 | 84 |
| rt_win_R1000 | abrupt | 2 | 0.1 | 0.264 | 0.635 | -0.371 [-0.391,-0.349] | squared better (beyond margin) | 107 | 334 |
| rt_win_R1000 | abrupt | 4 | 0 | 0.262 | 0.625 | -0.363 [-0.378,-0.348] | squared better (beyond margin) | 22 | 51 |
| rt_win_R1000 | abrupt | 4 | 0.1 | 0.275 | 0.626 | -0.351 [-0.364,-0.338] | squared better (beyond margin) | 68 | 201 |
| rt_win_R1000 | abrupt | 8 | 0 | 0.286 | 0.630 | -0.345 [-0.357,-0.334] | squared better (beyond margin) | 13 | 29 |
| rt_win_R1000 | abrupt | 8 | 0.1 | 0.320 | 0.632 | -0.311 [-0.324,-0.301] | squared better (beyond margin) | 39 | 112 |
| rt_win_R1000 | rotate_slow | 2 | 0 | 0.004 | 0.048 | -0.043 [-0.049,-0.038] | squared better (beyond margin) | 34 | 84 |
| rt_win_R1000 | rotate_slow | 2 | 0.1 | 0.047 | 0.067 | -0.020 [-0.023,-0.017] | squared better (beyond margin) | 59 | 168 |
| rt_win_R1000 | rotate_slow | 4 | 0 | 0.007 | 0.048 | -0.041 [-0.042,-0.040] | squared better (beyond margin) | 22 | 51 |
| rt_win_R1000 | rotate_slow | 4 | 0.1 | 0.060 | 0.074 | -0.014 [-0.015,-0.013] | squared better (beyond margin) | 37 | 101 |
| rt_win_R1000 | rotate_slow | 8 | 0 | 0.012 | 0.050 | -0.038 [-0.040,-0.035] | squared better (beyond margin) | 13 | 29 |
| rt_win_R1000 | rotate_slow | 8 | 0.1 | 0.063 | 0.083 | -0.020 [-0.023,-0.017] | squared better (beyond margin) | 39 | 112 |
| rt_win_R1000 | rotate_fast | 2 | 0 | 0.017 | 0.193 | -0.176 [-0.189,-0.163] | squared better (beyond margin) | 34 | 84 |
| rt_win_R1000 | rotate_fast | 2 | 0.1 | 0.076 | 0.206 | -0.130 [-0.141,-0.120] | squared better (beyond margin) | 34 | 84 |
| rt_win_R1000 | rotate_fast | 4 | 0 | 0.029 | 0.198 | -0.169 [-0.185,-0.154] | squared better (beyond margin) | 22 | 51 |
| rt_win_R1000 | rotate_fast | 4 | 0.1 | 0.099 | 0.220 | -0.121 [-0.137,-0.108] | squared better (beyond margin) | 22 | 51 |
| rt_win_R1000 | rotate_fast | 8 | 0 | 0.047 | 0.194 | -0.147 [-0.158,-0.138] | squared better (beyond margin) | 13 | 29 |
| rt_win_R1000 | rotate_fast | 8 | 0.1 | 0.110 | 0.229 | -0.120 [-0.129,-0.111] | squared better (beyond margin) | 13 | 29 |
| rt_win_R1000 | eigdrift | 2 | 0 | 0.357 | 0.142 | +0.215 [+0.148,+0.292] | squared worse (beyond margin) | 34 | 84 |
| rt_win_R1000 | eigdrift | 2 | 0.1 | 0.452 | 0.160 | +0.292 [+0.212,+0.372] | squared worse (beyond margin) | 34 | 84 |
| rt_win_R1000 | eigdrift | 4 | 0 | 0.380 | 0.131 | +0.249 [+0.212,+0.284] | squared worse (beyond margin) | 22 | 51 |
| rt_win_R1000 | eigdrift | 4 | 0.1 | 0.384 | 0.159 | +0.225 [+0.189,+0.261] | squared worse (beyond margin) | 37 | 101 |
| rt_win_R1000 | eigdrift | 8 | 0 | 0.234 | 0.109 | +0.125 [+0.107,+0.144] | squared worse (beyond margin) | 13 | 29 |
| rt_win_R1000 | eigdrift | 8 | 0.1 | 0.240 | 0.140 | +0.100 [+0.081,+0.119] | squared worse (beyond margin) | 22 | 57 |
| rls_trunc | abrupt | 2 | 0 | 0.237 | 0.205 | +0.032 [+0.017,+0.050] | squared worse (beyond margin) | 344 | 235 |
| rls_trunc | abrupt | 2 | 0.1 | 0.264 | 0.225 | +0.039 [+0.021,+0.059] | squared worse (beyond margin) | 344 | 235 |
| rls_trunc | abrupt | 4 | 0 | 0.262 | 0.218 | +0.044 [+0.032,+0.057] | squared worse (beyond margin) | 216 | 141 |
| rls_trunc | abrupt | 4 | 0.1 | 0.275 | 0.236 | +0.039 [+0.029,+0.048] | squared worse (beyond margin) | 216 | 141 |
| rls_trunc | abrupt | 8 | 0 | 0.286 | 0.236 | +0.050 [+0.043,+0.056] | squared worse (beyond margin) | 124 | 79 |
| rls_trunc | abrupt | 8 | 0.1 | 0.320 | 0.253 | +0.067 [+0.062,+0.072] | squared worse (beyond margin) | 124 | 79 |
| rls_trunc | rotate_slow | 2 | 0 | 0.004 | 0.008 | -0.003 [-0.004,-0.003] | equivalent within margin | 344 | 235 |
| rls_trunc | rotate_slow | 2 | 0.1 | 0.047 | 0.042 | +0.005 [+0.003,+0.007] | equivalent within margin | 344 | 235 |
| rls_trunc | rotate_slow | 4 | 0 | 0.007 | 0.008 | -0.001 [-0.001,-0.001] | equivalent within margin | 216 | 141 |
| rls_trunc | rotate_slow | 4 | 0.1 | 0.060 | 0.049 | +0.011 [+0.010,+0.012] | squared worse (within/overlapping margin) | 216 | 141 |
| rls_trunc | rotate_slow | 8 | 0 | 0.012 | 0.009 | +0.002 [+0.002,+0.003] | equivalent within margin | 124 | 79 |
| rls_trunc | rotate_slow | 8 | 0.1 | 0.063 | 0.054 | +0.009 [+0.007,+0.010] | squared worse (within/overlapping margin) | 124 | 79 |
| rls_trunc | rotate_fast | 2 | 0 | 0.017 | 0.032 | -0.014 [-0.016,-0.013] | squared better (beyond margin) | 344 | 235 |
| rls_trunc | rotate_fast | 2 | 0.1 | 0.076 | 0.075 | +0.001 [+0.000,+0.002] | equivalent within margin | 344 | 235 |
| rls_trunc | rotate_fast | 4 | 0 | 0.029 | 0.034 | -0.005 [-0.008,-0.004] | equivalent within margin | 216 | 141 |
| rls_trunc | rotate_fast | 4 | 0.1 | 0.099 | 0.089 | +0.010 [+0.008,+0.012] | squared worse (within/overlapping margin) | 216 | 141 |
| rls_trunc | rotate_fast | 8 | 0 | 0.047 | 0.037 | +0.010 [+0.008,+0.011] | squared worse (within/overlapping margin) | 124 | 79 |
| rls_trunc | rotate_fast | 8 | 0.1 | 0.110 | 0.099 | +0.011 [+0.009,+0.013] | squared worse (within/overlapping margin) | 124 | 79 |
| rls_trunc | eigdrift | 2 | 0 | 0.357 | 0.024 | +0.333 [+0.280,+0.401] | squared worse (beyond margin) | 344 | 235 |
| rls_trunc | eigdrift | 2 | 0.1 | 0.452 | 0.070 | +0.382 [+0.321,+0.445] | squared worse (beyond margin) | 344 | 235 |
| rls_trunc | eigdrift | 4 | 0 | 0.380 | 0.023 | +0.356 [+0.314,+0.397] | squared worse (beyond margin) | 216 | 141 |
| rls_trunc | eigdrift | 4 | 0.1 | 0.384 | 0.071 | +0.313 [+0.270,+0.353] | squared worse (beyond margin) | 216 | 141 |
| rls_trunc | eigdrift | 8 | 0 | 0.234 | 0.021 | +0.213 [+0.195,+0.232] | squared worse (beyond margin) | 124 | 79 |
| rls_trunc | eigdrift | 8 | 0.1 | 0.240 | 0.074 | +0.166 [+0.147,+0.185] | squared worse (beyond margin) | 124 | 79 |
| rls_full | abrupt | 2 | 0 | 0.237 | 0.235 | +0.002 [-0.014,+0.020] | inconclusive | 330 | 234 |
| rls_full | abrupt | 2 | 0.1 | 0.264 | 0.255 | +0.008 [-0.010,+0.029] | inconclusive | 330 | 234 |
| rls_full | abrupt | 4 | 0 | 0.262 | 0.233 | +0.029 [+0.018,+0.040] | squared worse (beyond margin) | 207 | 140 |
| rls_full | abrupt | 4 | 0.1 | 0.275 | 0.253 | +0.022 [+0.013,+0.030] | squared worse (beyond margin) | 207 | 140 |
| rls_full | abrupt | 8 | 0 | 0.286 | 0.234 | +0.051 [+0.046,+0.057] | squared worse (beyond margin) | 119 | 78 |
| rls_full | abrupt | 8 | 0.1 | 0.320 | 0.256 | +0.064 [+0.059,+0.070] | squared worse (beyond margin) | 119 | 78 |
| rls_full | rotate_slow | 2 | 0 | 0.004 | 0.009 | -0.005 [-0.006,-0.004] | equivalent within margin | 330 | 234 |
| rls_full | rotate_slow | 2 | 0.1 | 0.047 | 0.057 | -0.010 [-0.011,-0.009] | squared better (within/overlapping margin) | 330 | 234 |
| rls_full | rotate_slow | 4 | 0 | 0.007 | 0.010 | -0.002 [-0.003,-0.002] | equivalent within margin | 207 | 140 |
| rls_full | rotate_slow | 4 | 0.1 | 0.060 | 0.057 | +0.003 [+0.002,+0.004] | equivalent within margin | 207 | 140 |
| rls_full | rotate_slow | 8 | 0 | 0.012 | 0.010 | +0.002 [+0.002,+0.002] | equivalent within margin | 119 | 78 |
| rls_full | rotate_slow | 8 | 0.1 | 0.063 | 0.058 | +0.005 [+0.004,+0.007] | equivalent within margin | 119 | 78 |
| rls_full | rotate_fast | 2 | 0 | 0.017 | 0.038 | -0.021 [-0.023,-0.019] | squared better (beyond margin) | 330 | 234 |
| rls_full | rotate_fast | 2 | 0.1 | 0.076 | 0.104 | -0.028 [-0.030,-0.025] | squared better (beyond margin) | 330 | 234 |
| rls_full | rotate_fast | 4 | 0 | 0.029 | 0.039 | -0.010 [-0.013,-0.008] | squared better (within/overlapping margin) | 207 | 140 |
| rls_full | rotate_fast | 4 | 0.1 | 0.099 | 0.106 | -0.007 [-0.012,-0.002] | squared better (within/overlapping margin) | 207 | 140 |
| rls_full | rotate_fast | 8 | 0 | 0.047 | 0.038 | +0.008 [+0.007,+0.010] | equivalent within margin | 119 | 78 |
| rls_full | rotate_fast | 8 | 0.1 | 0.110 | 0.104 | +0.006 [+0.003,+0.008] | equivalent within margin | 119 | 78 |
| rls_full | eigdrift | 2 | 0 | 0.357 | 0.029 | +0.328 [+0.276,+0.396] | squared worse (beyond margin) | 330 | 234 |
| rls_full | eigdrift | 2 | 0.1 | 0.452 | 0.091 | +0.361 [+0.297,+0.427] | squared worse (beyond margin) | 330 | 234 |
| rls_full | eigdrift | 4 | 0 | 0.380 | 0.026 | +0.353 [+0.312,+0.393] | squared worse (beyond margin) | 207 | 140 |
| rls_full | eigdrift | 4 | 0.1 | 0.384 | 0.086 | +0.298 [+0.255,+0.339] | squared worse (beyond margin) | 207 | 140 |
| rls_full | eigdrift | 8 | 0 | 0.234 | 0.022 | +0.212 [+0.194,+0.231] | squared worse (beyond margin) | 119 | 78 |
| rls_full | eigdrift | 8 | 0.1 | 0.240 | 0.081 | +0.159 [+0.140,+0.178] | squared worse (beyond margin) | 119 | 78 |

## Selected hyperparameters (tuning seeds 1000, 1001)

| scenario | rank | noise | squared_k1x | squared_k2x | relu | rt_win_R100 | rt_win_R1000 | rls_trunc | rls_full |
|---|---|---|---|---|---|---|---|---|---|
| abrupt | 2 | 0 | {mu: 0.6} | {mu: 1} | {mu: 0.6} | {W: 250, alpha: 0.001} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.98} | {lambda: 0.98} |
| abrupt | 2 | 0.1 | {mu: 0.6} | {mu: 0.6} | {mu: 0.6} | {W: 250, alpha: 0.001} (edge) | {W: 1000, alpha: 0.001} | {lambda: 0.98} | {lambda: 0.99} |
| abrupt | 4 | 0 | {mu: 0.6} | {mu: 0.6} | {mu: 0.3} | {W: 250, alpha: 0.001} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.98} | {lambda: 0.98} |
| abrupt | 4 | 0.1 | {mu: 0.6} | {mu: 0.6} | {mu: 0.6} | {W: 250, alpha: 0.001} (edge) | {W: 1000, alpha: 0.001} | {lambda: 0.99} | {lambda: 0.99} |
| abrupt | 8 | 0 | {mu: 1} | {mu: 1} | {mu: 0.3} | {W: 250, alpha: 0.001} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.99} | {lambda: 0.99} |
| abrupt | 8 | 0.1 | {mu: 0.6} | {mu: 1} | {mu: 0.3} | {W: 250, alpha: 0.001} (edge) | {W: 1000, alpha: 0.001} | {lambda: 0.99} | {lambda: 0.99} |
| rotate_slow | 2 | 0 | {mu: 1.5} (edge) | {mu: 1.5} (edge) | {mu: 0.3} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| rotate_slow | 2 | 0.1 | {mu: 0.1} | {mu: 0.1} | {mu: 0.3} | {W: 500, alpha: 0.001} | {W: 500, alpha: 0.001} | {lambda: 0.995} | {lambda: 0.998} |
| rotate_slow | 4 | 0 | {mu: 1.5} (edge) | {mu: 1.5} (edge) | {mu: 0.3} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 1e-06} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| rotate_slow | 4 | 0.1 | {mu: 0.3} | {mu: 0.3} | {mu: 0.3} | {W: 1000, alpha: 0.001} | {W: 500, alpha: 0.001} | {lambda: 0.998} | {lambda: 0.998} |
| rotate_slow | 8 | 0 | {mu: 1.5} (edge) | {mu: 1.5} (edge) | {mu: 0.3} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 1e-06} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| rotate_slow | 8 | 0.1 | {mu: 0.3} | {mu: 0.3} | {mu: 0.3} | {W: 1000, alpha: 0.001} | {W: 1000, alpha: 0.001} | {lambda: 0.998} | {lambda: 0.998} |
| rotate_fast | 2 | 0 | {mu: 1.5} (edge) | {mu: 1.5} (edge) | {mu: 0.6} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| rotate_fast | 2 | 0.1 | {mu: 0.3} | {mu: 0.3} | {mu: 0.6} | {W: 250, alpha: 0.001} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.99} | {lambda: 0.995} |
| rotate_fast | 4 | 0 | {mu: 1.5} (edge) | {mu: 1.5} (edge) | {mu: 0.6} | {W: 250, alpha: 0.001} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| rotate_fast | 4 | 0.1 | {mu: 0.6} | {mu: 0.6} | {mu: 0.6} | {W: 500, alpha: 0.001} | {W: 250, alpha: 0.001} (edge) | {lambda: 0.99} | {lambda: 0.995} |
| rotate_fast | 8 | 0 | {mu: 1.5} (edge) | {mu: 1.5} (edge) | {mu: 0.6} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| rotate_fast | 8 | 0.1 | {mu: 0.6} | {mu: 0.6} | {mu: 0.6} | {W: 500, alpha: 0.001} | {W: 250, alpha: 0.001} (edge) | {lambda: 0.995} | {lambda: 0.995} |
| eigdrift | 2 | 0 | {mu: 1.5} (edge) | {mu: 1} | {mu: 0.3} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| eigdrift | 2 | 0.1 | {mu: 1} | {mu: 0.3} | {mu: 0.3} | {W: 500, alpha: 0.001} | {W: 250, alpha: 0.001} (edge) | {lambda: 0.99} | {lambda: 0.995} |
| eigdrift | 4 | 0 | {mu: 0.1} | {mu: 1} | {mu: 0.3} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 1e-06} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| eigdrift | 4 | 0.1 | {mu: 0.1} | {mu: 0.3} | {mu: 0.3} | {W: 500, alpha: 0.001} | {W: 500, alpha: 0.001} | {lambda: 0.995} | {lambda: 0.995} |
| eigdrift | 8 | 0 | {mu: 0.3} | {mu: 1} | {mu: 0.3} | {W: 250, alpha: 1e-06} (edge) | {W: 250, alpha: 0.001} (edge) | {lambda: 0.97} | {lambda: 0.97} |
| eigdrift | 8 | 0.1 | {mu: 0.3} | {mu: 0.6} | {mu: 0.3} | {W: 500, alpha: 0.001} | {W: 500, alpha: 0.001} | {lambda: 0.995} | {lambda: 0.995} |
