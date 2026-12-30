## A. Exact identity check (fixed weights w1=(1,1), w2=(1,-1), a=(+1/4,-1/4), v=0, c=0)

| n | input_range | max_abs_err | max_rel_err | n_mixed_sign | n_same_sign | passed |
|---|---|---|---|---|---|---|
| 100007 | Uniform(-10,10)^2 plus sign-edge cases and (1e3,-1e3) | 2.84e-14 | 3.44e-15 | 50072 | 49932 | True |

## B. Learned product fit (target x1*x2, trained from 2048 examples, 9 candidates/seed chosen on validation)

| d | k | seeds | test_nrmse_mean | test_nrmse_max | shift_nrmse_max | rel_Q_err_mean | rel_Q_err_max | nonfinite_candidates |
|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 12 | 0.706 | 0.777 | 0.624 | 0.708 | 0.71 | 0 |
| 2 | 2 | 12 | 3.15e-08 | 6.21e-08 | 4.17e-08 | 2.82e-08 | 6.03e-08 | 0 |
| 16 | 2 | 12 | 9.41e-08 | 1.11e-07 | 1.04e-07 | 9.05e-08 | 1.04e-07 | 0 |

(d=16 means 14 distractor inputs; k=1 is a negative control: one squared unit cannot represent an indefinite product.)


## C. Smallest validation-chosen model reaching test-error target nRMSE <= 0.05

| noise | rank | method | model |
|---|---|---|---|
| 0 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.05e-08 [9.92e-09, 1.11e-08]; seeds<=target 1.00 |
| 0 | 1 | linear | UNREACHABLE (best mean test 0.983 at size 0) |
| 0 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.44e-09 [5.14e-09, 5.74e-09]; seeds<=target 1.00 |
| 0 | 1 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.036 [0.032, 0.0401]; seeds<=target 0.92 |
| 0 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 6.61e-08 [6.11e-08, 7.1e-08]; seeds<=target 1.00 |
| 0 | 2 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.15e-08 [1.08e-08, 1.21e-08]; seeds<=target 1.00 |
| 0 | 2 | linear | UNREACHABLE (best mean test 1 at size 0) |
| 0 | 2 | ranktrunc | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 6.19e-09 [5.86e-09, 6.49e-09]; seeds<=target 1.00 |
| 0 | 2 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.0473 [0.0427, 0.0531]; seeds<=target 0.67 |
| 0 | 2 | squared | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 6.37e-08 [5.82e-08, 6.94e-08]; seeds<=target 1.00 |
| 0 | 4 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.17e-08 [1.12e-08, 1.22e-08]; seeds<=target 1.00 |
| 0 | 4 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0 | 4 | ranktrunc | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 6.67e-09 [6.35e-09, 7.01e-09]; seeds<=target 1.00 |
| 0 | 4 | relu | UNREACHABLE (best mean test 0.128 at size 256) |
| 0 | 4 | squared | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 6.36e-08 [5.9e-08, 6.85e-08]; seeds<=target 1.00 |
| 0 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.17e-08 [1.13e-08, 1.21e-08]; seeds<=target 1.00 |
| 0 | 8 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0 | 8 | ranktrunc | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 7.07e-09 [6.85e-09, 7.29e-09]; seeds<=target 1.00 |
| 0 | 8 | relu | UNREACHABLE (best mean test 0.166 at size 256) |
| 0 | 8 | squared | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0163 [6.19e-08, 0.0488]; seeds<=target 0.92 |
| 0 | 16 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.11e-08 [1.07e-08, 1.15e-08]; seeds<=target 1.00 |
| 0 | 16 | linear | UNREACHABLE (best mean test 0.994 at size 0) |
| 0 | 16 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 7.01e-09 [6.78e-09, 7.23e-09]; seeds<=target 1.00 |
| 0 | 16 | relu | UNREACHABLE (best mean test 0.195 at size 256) |
| 0 | 16 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 6.83e-08 [6.55e-08, 7.11e-08]; seeds<=target 1.00 |
| 0.1 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0294 [0.0284, 0.0306]; seeds<=target 1.00 |
| 0.1 | 1 | linear | UNREACHABLE (best mean test 0.983 at size 0) |
| 0.1 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0128 [0.0118, 0.0138]; seeds<=target 1.00 |
| 0.1 | 1 | relu | UNREACHABLE (best mean test 0.0685 at size 8) |
| 0.1 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0125 [0.011, 0.0143]; seeds<=target 1.00 |
| 0.1 | 2 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0276 [0.0265, 0.0288]; seeds<=target 1.00 |
| 0.1 | 2 | linear | UNREACHABLE (best mean test 1 at size 0) |
| 0.1 | 2 | ranktrunc | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 0.0152 [0.0144, 0.0159]; seeds<=target 1.00 |
| 0.1 | 2 | relu | UNREACHABLE (best mean test 0.0845 at size 16) |
| 0.1 | 2 | squared | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 0.0153 [0.0146, 0.0161]; seeds<=target 1.00 |
| 0.1 | 4 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0294 [0.0285, 0.0304]; seeds<=target 1.00 |
| 0.1 | 4 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0.1 | 4 | ranktrunc | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 0.0208 [0.0198, 0.0219]; seeds<=target 1.00 |
| 0.1 | 4 | relu | UNREACHABLE (best mean test 0.153 at size 256) |
| 0.1 | 4 | squared | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 0.0204 [0.0195, 0.0213]; seeds<=target 1.00 |
| 0.1 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0293 [0.0285, 0.0302]; seeds<=target 1.00 |
| 0.1 | 8 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0.1 | 8 | ranktrunc | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0253 [0.0247, 0.0259]; seeds<=target 1.00 |
| 0.1 | 8 | relu | UNREACHABLE (best mean test 0.186 at size 256) |
| 0.1 | 8 | squared | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0254 [0.0249, 0.026]; seeds<=target 1.00 |
| 0.1 | 16 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0286 [0.0277, 0.0294]; seeds<=target 1.00 |
| 0.1 | 16 | linear | UNREACHABLE (best mean test 0.994 at size 0) |
| 0.1 | 16 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0285 [0.0277, 0.0293]; seeds<=target 1.00 |
| 0.1 | 16 | relu | UNREACHABLE (best mean test 0.206 at size 256) |
| 0.1 | 16 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0371 [0.0284, 0.0536]; seeds<=target 0.92 |

## C. Smallest validation-chosen model reaching test-error target nRMSE <= 0.1

| noise | rank | method | model |
|---|---|---|---|
| 0 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.05e-08 [9.92e-09, 1.11e-08]; seeds<=target 1.00 |
| 0 | 1 | linear | UNREACHABLE (best mean test 0.983 at size 0) |
| 0 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.44e-09 [5.14e-09, 5.74e-09]; seeds<=target 1.00 |
| 0 | 1 | relu | size 5: 91 params; ops mul 85 / add 85 / sq 0 / relu 5; test 0.0772 [0.0737, 0.0807]; seeds<=target 1.00 |
| 0 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 6.61e-08 [6.11e-08, 7.1e-08]; seeds<=target 1.00 |
| 0 | 2 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.15e-08 [1.08e-08, 1.21e-08]; seeds<=target 1.00 |
| 0 | 2 | linear | UNREACHABLE (best mean test 1 at size 0) |
| 0 | 2 | ranktrunc | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 6.19e-09 [5.86e-09, 6.49e-09]; seeds<=target 1.00 |
| 0 | 2 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.0473 [0.0427, 0.0531]; seeds<=target 1.00 |
| 0 | 2 | squared | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 6.37e-08 [5.82e-08, 6.94e-08]; seeds<=target 1.00 |
| 0 | 4 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.17e-08 [1.12e-08, 1.22e-08]; seeds<=target 1.00 |
| 0 | 4 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0 | 4 | ranktrunc | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 6.67e-09 [6.35e-09, 7.01e-09]; seeds<=target 1.00 |
| 0 | 4 | relu | UNREACHABLE (best mean test 0.128 at size 256) |
| 0 | 4 | squared | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 6.36e-08 [5.9e-08, 6.85e-08]; seeds<=target 1.00 |
| 0 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.17e-08 [1.13e-08, 1.21e-08]; seeds<=target 1.00 |
| 0 | 8 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0 | 8 | ranktrunc | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 7.07e-09 [6.85e-09, 7.29e-09]; seeds<=target 1.00 |
| 0 | 8 | relu | UNREACHABLE (best mean test 0.166 at size 256) |
| 0 | 8 | squared | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0163 [6.19e-08, 0.0488]; seeds<=target 0.92 |
| 0 | 16 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.11e-08 [1.07e-08, 1.15e-08]; seeds<=target 1.00 |
| 0 | 16 | linear | UNREACHABLE (best mean test 0.994 at size 0) |
| 0 | 16 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 7.01e-09 [6.78e-09, 7.23e-09]; seeds<=target 1.00 |
| 0 | 16 | relu | UNREACHABLE (best mean test 0.195 at size 256) |
| 0 | 16 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 6.83e-08 [6.55e-08, 7.11e-08]; seeds<=target 1.00 |
| 0.1 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0294 [0.0284, 0.0306]; seeds<=target 1.00 |
| 0.1 | 1 | linear | UNREACHABLE (best mean test 0.983 at size 0) |
| 0.1 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0128 [0.0118, 0.0138]; seeds<=target 1.00 |
| 0.1 | 1 | relu | size 5: 91 params; ops mul 85 / add 85 / sq 0 / relu 5; test 0.088 [0.0788, 0.0992]; seeds<=target 0.83 |
| 0.1 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0125 [0.011, 0.0143]; seeds<=target 1.00 |
| 0.1 | 2 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0276 [0.0265, 0.0288]; seeds<=target 1.00 |
| 0.1 | 2 | linear | UNREACHABLE (best mean test 1 at size 0) |
| 0.1 | 2 | ranktrunc | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 0.0152 [0.0144, 0.0159]; seeds<=target 1.00 |
| 0.1 | 2 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.0845 [0.082, 0.0875]; seeds<=target 1.00 |
| 0.1 | 2 | squared | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 0.0153 [0.0146, 0.0161]; seeds<=target 1.00 |
| 0.1 | 4 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0294 [0.0285, 0.0304]; seeds<=target 1.00 |
| 0.1 | 4 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0.1 | 4 | ranktrunc | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 0.0208 [0.0198, 0.0219]; seeds<=target 1.00 |
| 0.1 | 4 | relu | UNREACHABLE (best mean test 0.153 at size 256) |
| 0.1 | 4 | squared | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 0.0204 [0.0195, 0.0213]; seeds<=target 1.00 |
| 0.1 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0293 [0.0285, 0.0302]; seeds<=target 1.00 |
| 0.1 | 8 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0.1 | 8 | ranktrunc | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0253 [0.0247, 0.0259]; seeds<=target 1.00 |
| 0.1 | 8 | relu | UNREACHABLE (best mean test 0.186 at size 256) |
| 0.1 | 8 | squared | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0254 [0.0249, 0.026]; seeds<=target 1.00 |
| 0.1 | 16 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0286 [0.0277, 0.0294]; seeds<=target 1.00 |
| 0.1 | 16 | linear | UNREACHABLE (best mean test 0.994 at size 0) |
| 0.1 | 16 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0285 [0.0277, 0.0293]; seeds<=target 1.00 |
| 0.1 | 16 | relu | UNREACHABLE (best mean test 0.206 at size 256) |
| 0.1 | 16 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0371 [0.0284, 0.0536]; seeds<=target 0.92 |

## C. Smallest validation-chosen model reaching test-error target nRMSE <= 0.2

| noise | rank | method | model |
|---|---|---|---|
| 0 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.05e-08 [9.92e-09, 1.11e-08]; seeds<=target 1.00 |
| 0 | 1 | linear | UNREACHABLE (best mean test 0.983 at size 0) |
| 0 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.44e-09 [5.14e-09, 5.74e-09]; seeds<=target 1.00 |
| 0 | 1 | relu | size 3: 55 params; ops mul 51 / add 51 / sq 0 / relu 3; test 0.163 [0.15, 0.175]; seeds<=target 0.92 |
| 0 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 6.61e-08 [6.11e-08, 7.1e-08]; seeds<=target 1.00 |
| 0 | 2 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.15e-08 [1.08e-08, 1.21e-08]; seeds<=target 1.00 |
| 0 | 2 | linear | UNREACHABLE (best mean test 1 at size 0) |
| 0 | 2 | ranktrunc | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 6.19e-09 [5.86e-09, 6.49e-09]; seeds<=target 1.00 |
| 0 | 2 | relu | size 5: 91 params; ops mul 85 / add 85 / sq 0 / relu 5; test 0.176 [0.166, 0.188]; seeds<=target 0.83 |
| 0 | 2 | squared | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 6.37e-08 [5.82e-08, 6.94e-08]; seeds<=target 1.00 |
| 0 | 4 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.17e-08 [1.12e-08, 1.22e-08]; seeds<=target 1.00 |
| 0 | 4 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0 | 4 | ranktrunc | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 6.67e-09 [6.35e-09, 7.01e-09]; seeds<=target 1.00 |
| 0 | 4 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.137 [0.129, 0.145]; seeds<=target 1.00 |
| 0 | 4 | squared | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 6.36e-08 [5.9e-08, 6.85e-08]; seeds<=target 1.00 |
| 0 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.17e-08 [1.13e-08, 1.21e-08]; seeds<=target 1.00 |
| 0 | 8 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0 | 8 | ranktrunc | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 7.07e-09 [6.85e-09, 7.29e-09]; seeds<=target 1.00 |
| 0 | 8 | relu | size 256: 4609 params; ops mul 4352 / add 4352 / sq 0 / relu 256; test 0.166 [0.161, 0.172]; seeds<=target 1.00 |
| 0 | 8 | squared | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0163 [6.19e-08, 0.0488]; seeds<=target 1.00 |
| 0 | 16 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.11e-08 [1.07e-08, 1.15e-08]; seeds<=target 1.00 |
| 0 | 16 | linear | UNREACHABLE (best mean test 0.994 at size 0) |
| 0 | 16 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 7.01e-09 [6.78e-09, 7.23e-09]; seeds<=target 1.00 |
| 0 | 16 | relu | size 256: 4609 params; ops mul 4352 / add 4352 / sq 0 / relu 256; test 0.195 [0.191, 0.199]; seeds<=target 0.67 |
| 0 | 16 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 6.83e-08 [6.55e-08, 7.11e-08]; seeds<=target 1.00 |
| 0.1 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0294 [0.0284, 0.0306]; seeds<=target 1.00 |
| 0.1 | 1 | linear | UNREACHABLE (best mean test 0.983 at size 0) |
| 0.1 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0128 [0.0118, 0.0138]; seeds<=target 1.00 |
| 0.1 | 1 | relu | size 3: 55 params; ops mul 51 / add 51 / sq 0 / relu 3; test 0.155 [0.142, 0.17]; seeds<=target 0.92 |
| 0.1 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0125 [0.011, 0.0143]; seeds<=target 1.00 |
| 0.1 | 2 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0276 [0.0265, 0.0288]; seeds<=target 1.00 |
| 0.1 | 2 | linear | UNREACHABLE (best mean test 1 at size 0) |
| 0.1 | 2 | ranktrunc | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 0.0152 [0.0144, 0.0159]; seeds<=target 1.00 |
| 0.1 | 2 | relu | size 5: 91 params; ops mul 85 / add 85 / sq 0 / relu 5; test 0.166 [0.161, 0.173]; seeds<=target 1.00 |
| 0.1 | 2 | squared | size 2: 51 params; ops mul 50 / add 48 / sq 2 / relu 0; test 0.0153 [0.0146, 0.0161]; seeds<=target 1.00 |
| 0.1 | 4 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0294 [0.0285, 0.0304]; seeds<=target 1.00 |
| 0.1 | 4 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0.1 | 4 | ranktrunc | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 0.0208 [0.0198, 0.0219]; seeds<=target 1.00 |
| 0.1 | 4 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.163 [0.155, 0.171]; seeds<=target 1.00 |
| 0.1 | 4 | squared | size 4: 85 params; ops mul 84 / add 80 / sq 4 / relu 0; test 0.0204 [0.0195, 0.0213]; seeds<=target 1.00 |
| 0.1 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0293 [0.0285, 0.0302]; seeds<=target 1.00 |
| 0.1 | 8 | linear | UNREACHABLE (best mean test 1.01 at size 0) |
| 0.1 | 8 | ranktrunc | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0253 [0.0247, 0.0259]; seeds<=target 1.00 |
| 0.1 | 8 | relu | size 256: 4609 params; ops mul 4352 / add 4352 / sq 0 / relu 256; test 0.186 [0.182, 0.191]; seeds<=target 1.00 |
| 0.1 | 8 | squared | size 8: 153 params; ops mul 152 / add 144 / sq 8 / relu 0; test 0.0254 [0.0249, 0.026]; seeds<=target 1.00 |
| 0.1 | 16 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0286 [0.0277, 0.0294]; seeds<=target 1.00 |
| 0.1 | 16 | linear | UNREACHABLE (best mean test 0.994 at size 0) |
| 0.1 | 16 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0285 [0.0277, 0.0293]; seeds<=target 1.00 |
| 0.1 | 16 | relu | size 256: 4609 params; ops mul 4352 / add 4352 / sq 0 / relu 256; test 0.206 [0.203, 0.208]; seeds<=target 0.17 |
| 0.1 | 16 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0371 [0.0284, 0.0536]; seeds<=target 1.00 |

## D. Squared net vs rank-truncated quadratic ridge, same k (identical deployed params/ops)
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 6.61e-08 | 5.44e-09 | 6.06e-08 | 5.58e-08 | 6.56e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 6.44e-08 | 5.27e-09 | 5.91e-08 | 5.47e-08 | 6.34e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.636 | 0.626 | 0.0095 | 0.00162 | 0.0243 | 1 | 12 | statistically different but within tie margin |
| 0 | 2 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.61 | 0.605 | 0.00456 | 0.00149 | 0.00959 | 1 | 12 | statistically different but within tie margin |
| 0 | 4 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.776 | 0.769 | 0.00649 | 0.00429 | 0.00884 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.739 | 0.732 | 0.00653 | 0.000867 | 0.0133 | 2 | 12 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.907 | 0.9 | 0.00744 | 0.002 | 0.0131 | 2 | 12 | statistically different but within tie margin |
| 0 | 8 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.874 | 0.865 | 0.00903 | 0.00551 | 0.0127 | 1 | 12 | statistically different but within tie margin |
| 0 | 16 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.943 | 0.935 | 0.00798 | 0.00324 | 0.0126 | 2 | 12 | statistically different but within tie margin |
| 0 | 16 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.916 | 0.907 | 0.0085 | -0.000794 | 0.017 | 2 | 12 | tie (CI includes 0) |
| 0.1 | 1 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.0125 | 0.0128 | -0.000334 | -0.00138 | 0.00116 | 11 | 12 | tie (CI includes 0) |
| 0.1 | 1 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.0122 | 0.0126 | -0.000365 | -0.00132 | 0.000983 | 11 | 12 | tie (CI includes 0) |
| 0.1 | 2 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.636 | 0.626 | 0.0099 | 0.0024 | 0.0241 | 0 | 12 | statistically different but within tie margin |
| 0.1 | 2 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.61 | 0.605 | 0.00457 | 0.00181 | 0.00864 | 1 | 12 | statistically different but within tie margin |
| 0.1 | 4 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.777 | 0.769 | 0.00744 | 0.00356 | 0.0126 | 0 | 12 | statistically different but within tie margin |
| 0.1 | 4 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.742 | 0.732 | 0.0103 | 0.00259 | 0.0189 | 1 | 12 | ranktrunc better |
| 0.1 | 8 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.907 | 0.899 | 0.00811 | 0.0041 | 0.0128 | 1 | 12 | statistically different but within tie margin |
| 0.1 | 8 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.875 | 0.865 | 0.0101 | 0.00308 | 0.0188 | 1 | 12 | ranktrunc better |
| 0.1 | 16 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.941 | 0.936 | 0.00528 | 0.000168 | 0.00981 | 2 | 12 | statistically different but within tie margin |
| 0.1 | 16 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.916 | 0.907 | 0.0083 | 0.00364 | 0.0131 | 3 | 12 | statistically different but within tie margin |
| 0 | 1 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 5.78e-08 | 5.5e-09 | 5.23e-08 | 4.52e-08 | 6.05e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 5.61e-08 | 5.36e-09 | 5.08e-08 | 4.34e-08 | 5.89e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 6.37e-08 | 6.19e-09 | 5.75e-08 | 5.21e-08 | 6.32e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 6.26e-08 | 6.13e-09 | 5.65e-08 | 5.14e-08 | 6.18e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.545 | 0.541 | 0.00459 | 0.00189 | 0.00714 | 2 | 12 | statistically different but within tie margin |
| 0 | 4 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.514 | 0.509 | 0.00509 | 0.0012 | 0.00864 | 1 | 12 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.789 | 0.777 | 0.0114 | 0.00791 | 0.0155 | 0 | 12 | ranktrunc better |
| 0 | 8 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.76 | 0.746 | 0.0135 | 0.00773 | 0.0197 | 1 | 12 | ranktrunc better |
| 0 | 16 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.887 | 0.874 | 0.0131 | 0.0083 | 0.0173 | 1 | 12 | ranktrunc better |
| 0 | 16 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.86 | 0.848 | 0.0115 | 0.00586 | 0.0172 | 1 | 12 | ranktrunc better |
| 0.1 | 1 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.0136 | 0.0176 | -0.00404 | -0.0052 | -0.00286 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 1 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.0134 | 0.0172 | -0.00383 | -0.00489 | -0.00276 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.0153 | 0.0152 | 0.000151 | -0.000404 | 0.000709 | 6 | 12 | tie (CI includes 0) |
| 0.1 | 2 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.0149 | 0.0148 | 0.000143 | -0.000388 | 0.000659 | 5 | 12 | tie (CI includes 0) |
| 0.1 | 4 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.547 | 0.541 | 0.00613 | 0.00282 | 0.00955 | 2 | 12 | statistically different but within tie margin |
| 0.1 | 4 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.518 | 0.509 | 0.00911 | 0.00172 | 0.019 | 1 | 12 | statistically different but within tie margin |
| 0.1 | 8 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.79 | 0.777 | 0.0131 | 0.00851 | 0.0178 | 0 | 12 | ranktrunc better |
| 0.1 | 8 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.765 | 0.747 | 0.0179 | 0.012 | 0.0246 | 0 | 12 | ranktrunc better |
| 0.1 | 16 | test_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.889 | 0.874 | 0.0147 | 0.00892 | 0.0206 | 1 | 12 | ranktrunc better |
| 0.1 | 16 | shift_nrmse | squared2 | ranktrunc2 | 51 | 51 | 0.862 | 0.847 | 0.0146 | 0.0062 | 0.0228 | 2 | 12 | ranktrunc better |
| 0 | 1 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 6.32e-08 | 5.58e-09 | 5.77e-08 | 4.84e-08 | 6.67e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 6.05e-08 | 5.46e-09 | 5.5e-08 | 4.67e-08 | 6.27e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 7.07e-08 | 6.32e-09 | 6.43e-08 | 5.23e-08 | 7.94e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 6.71e-08 | 6.28e-09 | 6.08e-08 | 5.05e-08 | 7.3e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 6.36e-08 | 6.67e-09 | 5.69e-08 | 5.25e-08 | 6.19e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 6.08e-08 | 6.51e-09 | 5.42e-08 | 5.03e-08 | 5.86e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.551 | 0.537 | 0.0133 | 0.0102 | 0.0175 | 0 | 12 | ranktrunc better |
| 0 | 8 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.531 | 0.516 | 0.015 | 0.00953 | 0.0236 | 0 | 12 | ranktrunc better |
| 0 | 16 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.784 | 0.75 | 0.0337 | 0.0258 | 0.0421 | 0 | 12 | ranktrunc better |
| 0 | 16 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.754 | 0.724 | 0.0297 | 0.0191 | 0.0412 | 1 | 12 | ranktrunc better |
| 0.1 | 1 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.0142 | 0.0232 | -0.00894 | -0.00986 | -0.00797 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 1 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.014 | 0.0226 | -0.00854 | -0.00956 | -0.00755 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.0164 | 0.021 | -0.00464 | -0.00575 | -0.00342 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.016 | 0.0204 | -0.0044 | -0.00541 | -0.00333 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.0204 | 0.0208 | -0.000429 | -0.00102 | 0.000182 | 10 | 12 | tie (CI includes 0) |
| 0.1 | 4 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.0201 | 0.0204 | -0.000312 | -0.00082 | 0.000202 | 9 | 12 | tie (CI includes 0) |
| 0.1 | 8 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.55 | 0.538 | 0.0117 | 0.00863 | 0.0151 | 0 | 12 | ranktrunc better |
| 0.1 | 8 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.533 | 0.517 | 0.0163 | 0.00991 | 0.0272 | 0 | 12 | ranktrunc better |
| 0.1 | 16 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.781 | 0.752 | 0.0289 | 0.0237 | 0.0336 | 0 | 12 | ranktrunc better |
| 0.1 | 16 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.755 | 0.725 | 0.0296 | 0.0209 | 0.0379 | 1 | 12 | ranktrunc better |
| 0 | 1 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 9.59e-08 | 5.71e-09 | 9.02e-08 | 5.71e-08 | 1.42e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 8.91e-08 | 5.6e-09 | 8.35e-08 | 5.38e-08 | 1.28e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 8.07e-08 | 6.48e-09 | 7.42e-08 | 5.4e-08 | 1.01e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 7.75e-08 | 6.46e-09 | 7.1e-08 | 5.15e-08 | 9.76e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 1.14e-07 | 6.86e-09 | 1.07e-07 | 6.41e-08 | 1.65e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 1.09e-07 | 6.73e-09 | 1.02e-07 | 6.14e-08 | 1.54e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0163 | 7.07e-09 | 0.0163 | 5.5e-08 | 0.0488 | 0 | 12 | ranktrunc better |
| 0 | 8 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0155 | 6.98e-09 | 0.0155 | 5.39e-08 | 0.0464 | 0 | 12 | ranktrunc better |
| 0 | 16 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.555 | 0.521 | 0.0338 | 0.0269 | 0.041 | 0 | 12 | ranktrunc better |
| 0 | 16 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.529 | 0.5 | 0.0291 | 0.0175 | 0.0432 | 0 | 12 | ranktrunc better |
| 0.1 | 1 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0171 | 0.0278 | -0.0106 | -0.0128 | -0.00824 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0169 | 0.027 | -0.0101 | -0.0121 | -0.00795 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0182 | 0.0259 | -0.00771 | -0.00851 | -0.00693 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0176 | 0.0251 | -0.00747 | -0.00809 | -0.00682 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0223 | 0.0274 | -0.00505 | -0.00588 | -0.00435 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0219 | 0.0265 | -0.00467 | -0.00538 | -0.00402 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 8 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0254 | 0.0253 | 0.000106 | -0.00021 | 0.000486 | 7 | 12 | tie (CI includes 0) |
| 0.1 | 8 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.0249 | 0.0249 | 3.03e-05 | -0.000259 | 0.000367 | 7 | 12 | tie (CI includes 0) |
| 0.1 | 16 | test_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.556 | 0.522 | 0.0335 | 0.0263 | 0.0415 | 0 | 12 | ranktrunc better |
| 0.1 | 16 | shift_nrmse | squared8 | ranktrunc8 | 153 | 153 | 0.53 | 0.501 | 0.0288 | 0.0192 | 0.0401 | 0 | 12 | ranktrunc better |
| 0 | 1 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 1.62e-05 | 5.82e-09 | 1.62e-05 | 2.45e-06 | 3.5e-05 | 0 | 12 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 1.47e-05 | 5.67e-09 | 1.47e-05 | 2.08e-06 | 3.17e-05 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 2.4e-05 | 6.56e-09 | 2.4e-05 | 6.97e-07 | 5.75e-05 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 2.34e-05 | 6.54e-09 | 2.34e-05 | 6.6e-07 | 5.63e-05 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 2.78e-05 | 6.95e-09 | 2.78e-05 | 1.13e-05 | 4.51e-05 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 2.71e-05 | 6.82e-09 | 2.71e-05 | 1.1e-05 | 4.41e-05 | 0 | 12 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 4.33e-07 | 7.2e-09 | 4.26e-07 | 1.51e-07 | 7.69e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 8 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 4.2e-07 | 7.1e-09 | 4.13e-07 | 1.45e-07 | 7.51e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 16 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 6.83e-08 | 7.01e-09 | 6.13e-08 | 5.85e-08 | 6.42e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 16 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 6.62e-08 | 7.01e-09 | 5.92e-08 | 5.64e-08 | 6.21e-08 | 0 | 12 | statistically different but within tie margin |
| 0.1 | 1 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0209 | 0.0294 | -0.00852 | -0.0099 | -0.00715 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 1 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0201 | 0.0286 | -0.00844 | -0.00972 | -0.00722 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0214 | 0.0276 | -0.00617 | -0.00702 | -0.00534 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0209 | 0.0268 | -0.00581 | -0.00672 | -0.00497 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0254 | 0.0293 | -0.00397 | -0.00472 | -0.00323 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0247 | 0.0285 | -0.00375 | -0.00456 | -0.00295 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 8 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0279 | 0.0293 | -0.00145 | -0.00245 | -0.000311 | 9 | 12 | statistically different but within tie margin |
| 0.1 | 8 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0271 | 0.0287 | -0.00164 | -0.00252 | -0.000658 | 11 | 12 | statistically different but within tie margin |
| 0.1 | 16 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0371 | 0.0285 | 0.00859 | 4.14e-05 | 0.0254 | 4 | 12 | statistically different but within tie margin |
| 0.1 | 16 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0364 | 0.0276 | 0.00873 | 6.56e-06 | 0.0258 | 5 | 12 | statistically different but within tie margin |

## E. Squared net vs ReLU MLP at nearest parameter count
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | test_nrmse | squared1 | relu2 | 34 | 37 | 6.61e-08 | 0.226 | -0.226 | -0.273 | -0.183 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared1 | relu2 | 34 | 37 | 6.44e-08 | 0.208 | -0.208 | -0.25 | -0.169 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.636 | 0.664 | -0.0285 | -0.042 | -0.0142 | 11 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.61 | 0.641 | -0.0313 | -0.0488 | -0.0176 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.776 | 0.793 | -0.0169 | -0.0256 | -0.0105 | 11 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.739 | 0.755 | -0.016 | -0.0287 | -0.00475 | 10 | 12 | squared better |
| 0 | 8 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.907 | 0.912 | -0.00498 | -0.0135 | 0.00253 | 7 | 12 | tie (CI includes 0) |
| 0 | 8 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.874 | 0.881 | -0.00702 | -0.0123 | -0.00199 | 10 | 12 | statistically different but within tie margin |
| 0 | 16 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.943 | 0.952 | -0.0086 | -0.0128 | -0.00464 | 10 | 12 | statistically different but within tie margin |
| 0 | 16 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.916 | 0.926 | -0.00979 | -0.014 | -0.00552 | 11 | 12 | statistically different but within tie margin |
| 0.1 | 1 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.0125 | 0.238 | -0.226 | -0.277 | -0.179 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.0122 | 0.221 | -0.209 | -0.254 | -0.167 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.636 | 0.695 | -0.0591 | -0.114 | -0.0157 | 10 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.61 | 0.671 | -0.0612 | -0.11 | -0.023 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.777 | 0.793 | -0.0163 | -0.0268 | -0.00769 | 11 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.742 | 0.756 | -0.0139 | -0.0295 | -0.00112 | 10 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.907 | 0.909 | -0.00157 | -0.00715 | 0.0047 | 9 | 12 | tie (CI includes 0) |
| 0.1 | 8 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.875 | 0.878 | -0.00331 | -0.00958 | 0.00274 | 9 | 12 | tie (CI includes 0) |
| 0.1 | 16 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.941 | 0.952 | -0.0111 | -0.0157 | -0.00684 | 12 | 12 | squared better |
| 0.1 | 16 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.916 | 0.925 | -0.00899 | -0.0152 | -0.00351 | 9 | 12 | statistically different but within tie margin |
| 0 | 1 | test_nrmse | squared2 | relu3 | 51 | 55 | 5.78e-08 | 0.163 | -0.163 | -0.175 | -0.151 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared2 | relu3 | 51 | 55 | 5.61e-08 | 0.151 | -0.151 | -0.161 | -0.141 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared2 | relu3 | 51 | 55 | 6.37e-08 | 0.343 | -0.343 | -0.358 | -0.326 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared2 | relu3 | 51 | 55 | 6.26e-08 | 0.318 | -0.318 | -0.331 | -0.301 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.545 | 0.636 | -0.0906 | -0.108 | -0.0756 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.514 | 0.603 | -0.0895 | -0.115 | -0.0715 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.789 | 0.829 | -0.0401 | -0.0496 | -0.0311 | 12 | 12 | squared better |
| 0 | 8 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.76 | 0.797 | -0.0376 | -0.0496 | -0.0262 | 11 | 12 | squared better |
| 0 | 16 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.887 | 0.915 | -0.0279 | -0.0363 | -0.0196 | 12 | 12 | squared better |
| 0 | 16 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.86 | 0.884 | -0.0245 | -0.0322 | -0.0169 | 12 | 12 | squared better |
| 0.1 | 1 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.0136 | 0.155 | -0.141 | -0.156 | -0.128 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.0134 | 0.142 | -0.128 | -0.138 | -0.12 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.0153 | 0.353 | -0.338 | -0.354 | -0.319 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.0149 | 0.323 | -0.308 | -0.324 | -0.29 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.547 | 0.627 | -0.0801 | -0.0912 | -0.0687 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.518 | 0.593 | -0.075 | -0.0864 | -0.0644 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.79 | 0.845 | -0.0544 | -0.0653 | -0.0451 | 12 | 12 | squared better |
| 0.1 | 8 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.765 | 0.81 | -0.0449 | -0.0601 | -0.0336 | 12 | 12 | squared better |
| 0.1 | 16 | test_nrmse | squared2 | relu3 | 51 | 55 | 0.889 | 0.916 | -0.0278 | -0.0345 | -0.0213 | 12 | 12 | squared better |
| 0.1 | 16 | shift_nrmse | squared2 | relu3 | 51 | 55 | 0.862 | 0.882 | -0.0201 | -0.0283 | -0.0122 | 11 | 12 | squared better |
| 0 | 1 | test_nrmse | squared4 | relu5 | 85 | 91 | 6.32e-08 | 0.0772 | -0.0772 | -0.0807 | -0.0737 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared4 | relu5 | 85 | 91 | 6.05e-08 | 0.0711 | -0.0711 | -0.075 | -0.0669 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared4 | relu5 | 85 | 91 | 7.07e-08 | 0.176 | -0.176 | -0.188 | -0.166 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared4 | relu5 | 85 | 91 | 6.71e-08 | 0.159 | -0.159 | -0.167 | -0.151 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared4 | relu5 | 85 | 91 | 6.36e-08 | 0.366 | -0.366 | -0.377 | -0.357 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared4 | relu5 | 85 | 91 | 6.08e-08 | 0.33 | -0.33 | -0.336 | -0.324 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.551 | 0.648 | -0.0978 | -0.105 | -0.0903 | 12 | 12 | squared better |
| 0 | 8 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.531 | 0.621 | -0.0898 | -0.0958 | -0.0832 | 12 | 12 | squared better |
| 0 | 16 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.784 | 0.83 | -0.0458 | -0.0542 | -0.037 | 12 | 12 | squared better |
| 0 | 16 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.754 | 0.805 | -0.0511 | -0.0616 | -0.0409 | 12 | 12 | squared better |
| 0.1 | 1 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.0142 | 0.088 | -0.0737 | -0.0849 | -0.0647 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.014 | 0.0797 | -0.0657 | -0.0759 | -0.0574 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.0164 | 0.166 | -0.15 | -0.157 | -0.145 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.016 | 0.154 | -0.138 | -0.142 | -0.134 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.0204 | 0.369 | -0.349 | -0.358 | -0.341 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.0201 | 0.331 | -0.311 | -0.319 | -0.302 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.55 | 0.655 | -0.105 | -0.114 | -0.0948 | 12 | 12 | squared better |
| 0.1 | 8 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.533 | 0.628 | -0.0948 | -0.104 | -0.0856 | 12 | 12 | squared better |
| 0.1 | 16 | test_nrmse | squared4 | relu5 | 85 | 91 | 0.781 | 0.836 | -0.0546 | -0.0642 | -0.0465 | 12 | 12 | squared better |
| 0.1 | 16 | shift_nrmse | squared4 | relu5 | 85 | 91 | 0.755 | 0.809 | -0.0546 | -0.0655 | -0.0454 | 12 | 12 | squared better |
| 0 | 1 | test_nrmse | squared8 | relu8 | 153 | 145 | 9.59e-08 | 0.0565 | -0.0565 | -0.0623 | -0.0512 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared8 | relu8 | 153 | 145 | 8.91e-08 | 0.0495 | -0.0495 | -0.0536 | -0.0455 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared8 | relu8 | 153 | 145 | 8.07e-08 | 0.104 | -0.104 | -0.111 | -0.0981 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared8 | relu8 | 153 | 145 | 7.75e-08 | 0.0934 | -0.0934 | -0.1 | -0.0867 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared8 | relu8 | 153 | 145 | 1.14e-07 | 0.23 | -0.23 | -0.247 | -0.213 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared8 | relu8 | 153 | 145 | 1.09e-07 | 0.207 | -0.207 | -0.22 | -0.192 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.0163 | 0.447 | -0.431 | -0.458 | -0.389 | 12 | 12 | squared better |
| 0 | 8 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.0155 | 0.413 | -0.398 | -0.424 | -0.357 | 12 | 12 | squared better |
| 0 | 16 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.555 | 0.701 | -0.146 | -0.158 | -0.134 | 12 | 12 | squared better |
| 0 | 16 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.529 | 0.675 | -0.145 | -0.162 | -0.129 | 12 | 12 | squared better |
| 0.1 | 1 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.0171 | 0.0685 | -0.0513 | -0.0588 | -0.0442 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.0169 | 0.0618 | -0.0449 | -0.0513 | -0.0395 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.0182 | 0.111 | -0.0932 | -0.0989 | -0.0878 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.0176 | 0.101 | -0.0829 | -0.0883 | -0.077 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.0223 | 0.245 | -0.222 | -0.238 | -0.209 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.0219 | 0.22 | -0.198 | -0.212 | -0.185 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.0254 | 0.446 | -0.421 | -0.433 | -0.41 | 12 | 12 | squared better |
| 0.1 | 8 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.0249 | 0.415 | -0.39 | -0.403 | -0.377 | 12 | 12 | squared better |
| 0.1 | 16 | test_nrmse | squared8 | relu8 | 153 | 145 | 0.556 | 0.715 | -0.159 | -0.17 | -0.149 | 12 | 12 | squared better |
| 0.1 | 16 | shift_nrmse | squared8 | relu8 | 153 | 145 | 0.53 | 0.679 | -0.149 | -0.16 | -0.137 | 12 | 12 | squared better |
| 0 | 1 | test_nrmse | squared16 | relu16 | 289 | 289 | 1.62e-05 | 0.036 | -0.0359 | -0.0401 | -0.0319 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared16 | relu16 | 289 | 289 | 1.47e-05 | 0.03 | -0.03 | -0.033 | -0.0271 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared16 | relu16 | 289 | 289 | 2.4e-05 | 0.0473 | -0.0473 | -0.0531 | -0.0427 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared16 | relu16 | 289 | 289 | 2.34e-05 | 0.04 | -0.04 | -0.0431 | -0.0372 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared16 | relu16 | 289 | 289 | 2.78e-05 | 0.137 | -0.137 | -0.145 | -0.129 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared16 | relu16 | 289 | 289 | 2.71e-05 | 0.119 | -0.119 | -0.125 | -0.113 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared16 | relu16 | 289 | 289 | 4.33e-07 | 0.298 | -0.298 | -0.304 | -0.29 | 12 | 12 | squared better |
| 0 | 8 | shift_nrmse | squared16 | relu16 | 289 | 289 | 4.2e-07 | 0.269 | -0.269 | -0.274 | -0.264 | 12 | 12 | squared better |
| 0 | 16 | test_nrmse | squared16 | relu16 | 289 | 289 | 6.83e-08 | 0.417 | -0.417 | -0.424 | -0.41 | 12 | 12 | squared better |
| 0 | 16 | shift_nrmse | squared16 | relu16 | 289 | 289 | 6.62e-08 | 0.389 | -0.389 | -0.397 | -0.382 | 12 | 12 | squared better |
| 0.1 | 1 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0209 | 0.07 | -0.0492 | -0.0529 | -0.0454 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.0201 | 0.0637 | -0.0435 | -0.0461 | -0.0408 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0214 | 0.0845 | -0.0631 | -0.0661 | -0.0605 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.0209 | 0.0781 | -0.0571 | -0.0605 | -0.054 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0254 | 0.163 | -0.137 | -0.145 | -0.13 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.0247 | 0.145 | -0.12 | -0.125 | -0.116 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0279 | 0.299 | -0.272 | -0.279 | -0.265 | 12 | 12 | squared better |
| 0.1 | 8 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.0271 | 0.27 | -0.243 | -0.247 | -0.238 | 12 | 12 | squared better |
| 0.1 | 16 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0371 | 0.419 | -0.382 | -0.4 | -0.358 | 12 | 12 | squared better |
| 0.1 | 16 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.0364 | 0.395 | -0.358 | -0.377 | -0.333 | 12 | 12 | squared better |

## F. Squared net vs largest ReLU MLP (h=256)
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | test_nrmse | squared1 | relu256 | 34 | 4609 | 6.61e-08 | 0.0697 | -0.0697 | -0.076 | -0.0638 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 6.44e-08 | 0.0608 | -0.0608 | -0.0663 | -0.0557 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.636 | 0.0958 | 0.54 | 0.483 | 0.591 | 0 | 12 | relu better |
| 0 | 2 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.61 | 0.081 | 0.529 | 0.479 | 0.573 | 0 | 12 | relu better |
| 0 | 4 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.776 | 0.128 | 0.648 | 0.617 | 0.674 | 0 | 12 | relu better |
| 0 | 4 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.739 | 0.102 | 0.637 | 0.608 | 0.663 | 0 | 12 | relu better |
| 0 | 8 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.907 | 0.166 | 0.741 | 0.728 | 0.754 | 0 | 12 | relu better |
| 0 | 8 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.874 | 0.136 | 0.738 | 0.721 | 0.752 | 0 | 12 | relu better |
| 0 | 16 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.943 | 0.195 | 0.748 | 0.738 | 0.758 | 0 | 12 | relu better |
| 0 | 16 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.916 | 0.161 | 0.755 | 0.745 | 0.765 | 0 | 12 | relu better |
| 0.1 | 1 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.0125 | 0.105 | -0.0921 | -0.098 | -0.0862 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.0122 | 0.0922 | -0.0799 | -0.084 | -0.0762 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.636 | 0.123 | 0.513 | 0.459 | 0.564 | 0 | 12 | relu better |
| 0.1 | 2 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.61 | 0.106 | 0.504 | 0.452 | 0.547 | 0 | 12 | relu better |
| 0.1 | 4 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.777 | 0.153 | 0.624 | 0.592 | 0.652 | 0 | 12 | relu better |
| 0.1 | 4 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.742 | 0.129 | 0.613 | 0.58 | 0.642 | 0 | 12 | relu better |
| 0.1 | 8 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.907 | 0.186 | 0.721 | 0.706 | 0.737 | 0 | 12 | relu better |
| 0.1 | 8 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.875 | 0.159 | 0.716 | 0.699 | 0.733 | 0 | 12 | relu better |
| 0.1 | 16 | test_nrmse | squared1 | relu256 | 34 | 4609 | 0.941 | 0.206 | 0.735 | 0.724 | 0.745 | 0 | 12 | relu better |
| 0.1 | 16 | shift_nrmse | squared1 | relu256 | 34 | 4609 | 0.916 | 0.167 | 0.749 | 0.736 | 0.759 | 0 | 12 | relu better |
| 0 | 1 | test_nrmse | squared2 | relu256 | 51 | 4609 | 5.78e-08 | 0.0697 | -0.0697 | -0.0761 | -0.0637 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 5.61e-08 | 0.0608 | -0.0608 | -0.0661 | -0.0557 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared2 | relu256 | 51 | 4609 | 6.37e-08 | 0.0958 | -0.0958 | -0.0991 | -0.0925 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 6.26e-08 | 0.081 | -0.081 | -0.0838 | -0.0783 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.545 | 0.128 | 0.417 | 0.385 | 0.45 | 0 | 12 | relu better |
| 0 | 4 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.514 | 0.102 | 0.412 | 0.381 | 0.445 | 0 | 12 | relu better |
| 0 | 8 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.789 | 0.166 | 0.623 | 0.603 | 0.644 | 0 | 12 | relu better |
| 0 | 8 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.76 | 0.136 | 0.624 | 0.603 | 0.644 | 0 | 12 | relu better |
| 0 | 16 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.887 | 0.195 | 0.691 | 0.677 | 0.704 | 0 | 12 | relu better |
| 0 | 16 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.86 | 0.161 | 0.699 | 0.685 | 0.71 | 0 | 12 | relu better |
| 0.1 | 1 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.0136 | 0.105 | -0.091 | -0.0969 | -0.0849 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.0134 | 0.0922 | -0.0788 | -0.0825 | -0.075 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.0153 | 0.123 | -0.108 | -0.112 | -0.104 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.0149 | 0.106 | -0.0913 | -0.0951 | -0.0879 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.547 | 0.153 | 0.394 | 0.361 | 0.427 | 0 | 12 | relu better |
| 0.1 | 4 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.518 | 0.129 | 0.39 | 0.354 | 0.43 | 0 | 12 | relu better |
| 0.1 | 8 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.79 | 0.186 | 0.604 | 0.583 | 0.625 | 0 | 12 | relu better |
| 0.1 | 8 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.765 | 0.159 | 0.606 | 0.587 | 0.625 | 0 | 12 | relu better |
| 0.1 | 16 | test_nrmse | squared2 | relu256 | 51 | 4609 | 0.889 | 0.206 | 0.683 | 0.667 | 0.697 | 0 | 12 | relu better |
| 0.1 | 16 | shift_nrmse | squared2 | relu256 | 51 | 4609 | 0.862 | 0.167 | 0.695 | 0.68 | 0.709 | 0 | 12 | relu better |
| 0 | 1 | test_nrmse | squared4 | relu256 | 85 | 4609 | 6.32e-08 | 0.0697 | -0.0697 | -0.0763 | -0.0636 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 6.05e-08 | 0.0608 | -0.0608 | -0.0662 | -0.0557 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared4 | relu256 | 85 | 4609 | 7.07e-08 | 0.0958 | -0.0958 | -0.0991 | -0.0925 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 6.71e-08 | 0.081 | -0.081 | -0.0838 | -0.0783 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared4 | relu256 | 85 | 4609 | 6.36e-08 | 0.128 | -0.128 | -0.137 | -0.121 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 6.08e-08 | 0.102 | -0.102 | -0.107 | -0.0972 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.551 | 0.166 | 0.385 | 0.357 | 0.413 | 0 | 12 | relu better |
| 0 | 8 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.531 | 0.136 | 0.395 | 0.369 | 0.422 | 0 | 12 | relu better |
| 0 | 16 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.784 | 0.195 | 0.589 | 0.571 | 0.605 | 0 | 12 | relu better |
| 0 | 16 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.754 | 0.161 | 0.592 | 0.574 | 0.61 | 0 | 12 | relu better |
| 0.1 | 1 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.0142 | 0.105 | -0.0903 | -0.0962 | -0.0843 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.014 | 0.0922 | -0.0782 | -0.0819 | -0.0745 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.0164 | 0.123 | -0.107 | -0.111 | -0.103 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.016 | 0.106 | -0.0902 | -0.0939 | -0.0871 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.0204 | 0.153 | -0.133 | -0.14 | -0.128 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.0201 | 0.129 | -0.109 | -0.112 | -0.105 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.55 | 0.186 | 0.363 | 0.332 | 0.395 | 0 | 12 | relu better |
| 0.1 | 8 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.533 | 0.159 | 0.374 | 0.344 | 0.403 | 0 | 12 | relu better |
| 0.1 | 16 | test_nrmse | squared4 | relu256 | 85 | 4609 | 0.781 | 0.206 | 0.576 | 0.557 | 0.594 | 0 | 12 | relu better |
| 0.1 | 16 | shift_nrmse | squared4 | relu256 | 85 | 4609 | 0.755 | 0.167 | 0.588 | 0.57 | 0.605 | 0 | 12 | relu better |
| 0 | 1 | test_nrmse | squared8 | relu256 | 153 | 4609 | 9.59e-08 | 0.0697 | -0.0697 | -0.0762 | -0.0636 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 8.91e-08 | 0.0608 | -0.0608 | -0.0661 | -0.0556 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared8 | relu256 | 153 | 4609 | 8.07e-08 | 0.0958 | -0.0958 | -0.0991 | -0.0925 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 7.75e-08 | 0.081 | -0.081 | -0.0838 | -0.0784 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared8 | relu256 | 153 | 4609 | 1.14e-07 | 0.128 | -0.128 | -0.137 | -0.121 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 1.09e-07 | 0.102 | -0.102 | -0.107 | -0.0971 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.0163 | 0.166 | -0.149 | -0.167 | -0.119 | 11 | 12 | squared better |
| 0 | 8 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.0155 | 0.136 | -0.121 | -0.137 | -0.0916 | 11 | 12 | squared better |
| 0 | 16 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.555 | 0.195 | 0.36 | 0.335 | 0.383 | 0 | 12 | relu better |
| 0 | 16 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.529 | 0.161 | 0.368 | 0.343 | 0.394 | 0 | 12 | relu better |
| 0.1 | 1 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.0171 | 0.105 | -0.0874 | -0.0938 | -0.081 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.0169 | 0.0922 | -0.0753 | -0.0795 | -0.071 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.0182 | 0.123 | -0.105 | -0.109 | -0.101 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.0176 | 0.106 | -0.0886 | -0.0921 | -0.0851 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.0223 | 0.153 | -0.131 | -0.138 | -0.126 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.0219 | 0.129 | -0.107 | -0.11 | -0.103 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.0254 | 0.186 | -0.161 | -0.165 | -0.157 | 12 | 12 | squared better |
| 0.1 | 8 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.0249 | 0.159 | -0.134 | -0.137 | -0.131 | 12 | 12 | squared better |
| 0.1 | 16 | test_nrmse | squared8 | relu256 | 153 | 4609 | 0.556 | 0.206 | 0.35 | 0.325 | 0.374 | 0 | 12 | relu better |
| 0.1 | 16 | shift_nrmse | squared8 | relu256 | 153 | 4609 | 0.53 | 0.167 | 0.363 | 0.338 | 0.389 | 0 | 12 | relu better |
| 0 | 1 | test_nrmse | squared16 | relu256 | 289 | 4609 | 1.62e-05 | 0.0697 | -0.0697 | -0.0759 | -0.0637 | 12 | 12 | squared better |
| 0 | 1 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 1.47e-05 | 0.0608 | -0.0607 | -0.0661 | -0.0556 | 12 | 12 | squared better |
| 0 | 2 | test_nrmse | squared16 | relu256 | 289 | 4609 | 2.4e-05 | 0.0958 | -0.0958 | -0.0991 | -0.0924 | 12 | 12 | squared better |
| 0 | 2 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 2.34e-05 | 0.081 | -0.0809 | -0.0838 | -0.0783 | 12 | 12 | squared better |
| 0 | 4 | test_nrmse | squared16 | relu256 | 289 | 4609 | 2.78e-05 | 0.128 | -0.128 | -0.137 | -0.121 | 12 | 12 | squared better |
| 0 | 4 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 2.71e-05 | 0.102 | -0.102 | -0.107 | -0.097 | 12 | 12 | squared better |
| 0 | 8 | test_nrmse | squared16 | relu256 | 289 | 4609 | 4.33e-07 | 0.166 | -0.166 | -0.172 | -0.161 | 12 | 12 | squared better |
| 0 | 8 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 4.2e-07 | 0.136 | -0.136 | -0.141 | -0.132 | 12 | 12 | squared better |
| 0 | 16 | test_nrmse | squared16 | relu256 | 289 | 4609 | 6.83e-08 | 0.195 | -0.195 | -0.199 | -0.191 | 12 | 12 | squared better |
| 0 | 16 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 6.62e-08 | 0.161 | -0.161 | -0.164 | -0.158 | 12 | 12 | squared better |
| 0.1 | 1 | test_nrmse | squared16 | relu256 | 289 | 4609 | 0.0209 | 0.105 | -0.0837 | -0.0901 | -0.0773 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 0.0201 | 0.0922 | -0.072 | -0.0761 | -0.068 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared16 | relu256 | 289 | 4609 | 0.0214 | 0.123 | -0.102 | -0.106 | -0.0974 | 12 | 12 | squared better |
| 0.1 | 2 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 0.0209 | 0.106 | -0.0853 | -0.0893 | -0.0817 | 12 | 12 | squared better |
| 0.1 | 4 | test_nrmse | squared16 | relu256 | 289 | 4609 | 0.0254 | 0.153 | -0.128 | -0.135 | -0.123 | 12 | 12 | squared better |
| 0.1 | 4 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 0.0247 | 0.129 | -0.104 | -0.108 | -0.1 | 12 | 12 | squared better |
| 0.1 | 8 | test_nrmse | squared16 | relu256 | 289 | 4609 | 0.0279 | 0.186 | -0.158 | -0.163 | -0.154 | 12 | 12 | squared better |
| 0.1 | 8 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 0.0271 | 0.159 | -0.132 | -0.135 | -0.128 | 12 | 12 | squared better |
| 0.1 | 16 | test_nrmse | squared16 | relu256 | 289 | 4609 | 0.0371 | 0.206 | -0.168 | -0.179 | -0.151 | 12 | 12 | squared better |
| 0.1 | 16 | shift_nrmse | squared16 | relu256 | 289 | 4609 | 0.0364 | 0.167 | -0.13 | -0.143 | -0.11 | 12 | 12 | squared better |

## G. Squared k=8 vs full quadratic ridge (both 153 params)
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 9.59e-08 | 1.05e-08 | 8.54e-08 | 5.2e-08 | 1.36e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 8.91e-08 | 1.04e-08 | 7.87e-08 | 4.91e-08 | 1.23e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 8.07e-08 | 1.15e-08 | 6.92e-08 | 4.87e-08 | 9.57e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 2 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 7.75e-08 | 1.14e-08 | 6.61e-08 | 4.63e-08 | 9.32e-08 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 1.14e-07 | 1.17e-08 | 1.02e-07 | 5.91e-08 | 1.59e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 4 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 1.09e-07 | 1.15e-08 | 9.71e-08 | 5.66e-08 | 1.5e-07 | 0 | 12 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0163 | 1.17e-08 | 0.0163 | 5.02e-08 | 0.0488 | 0 | 12 | fullquad better |
| 0 | 8 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0155 | 1.15e-08 | 0.0155 | 4.94e-08 | 0.0464 | 0 | 12 | fullquad better |
| 0 | 16 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.555 | 1.11e-08 | 0.555 | 0.529 | 0.58 | 0 | 12 | fullquad better |
| 0 | 16 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.529 | 1.11e-08 | 0.529 | 0.502 | 0.555 | 0 | 12 | fullquad better |
| 0.1 | 1 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0171 | 0.0294 | -0.0123 | -0.0144 | -0.00988 | 12 | 12 | squared better |
| 0.1 | 1 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0169 | 0.0286 | -0.0117 | -0.0138 | -0.00952 | 12 | 12 | squared better |
| 0.1 | 2 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0182 | 0.0276 | -0.00941 | -0.0102 | -0.00862 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 2 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0176 | 0.0268 | -0.00914 | -0.01 | -0.00826 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0223 | 0.0294 | -0.00707 | -0.00795 | -0.00625 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 4 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0219 | 0.0286 | -0.0067 | -0.0075 | -0.0059 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 8 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0254 | 0.0293 | -0.00394 | -0.00467 | -0.00312 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 8 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.0249 | 0.0288 | -0.00385 | -0.00461 | -0.00305 | 12 | 12 | statistically different but within tie margin |
| 0.1 | 16 | test_nrmse | squared8 | fullquad0 | 153 | 153 | 0.556 | 0.0286 | 0.527 | 0.5 | 0.553 | 0 | 12 | fullquad better |
| 0.1 | 16 | shift_nrmse | squared8 | fullquad0 | 153 | 153 | 0.53 | 0.0277 | 0.502 | 0.475 | 0.53 | 0 | 12 | fullquad better |

## H. Interaction-subspace recovery on noiseless data
captured = ||orth(span w)^T U_true||_F^2 / r (1 = true subspace inside span of learned directions); angle = largest principal angle between top-r eigvecs of learned Q and U_true (only k>=r); relQ = ||Q_hat-Q||_F/||Q||_F.

| rank | method | size | true_subspace_captured_by_span_w_mean | true_subspace_captured_by_span_w_max | max_principal_angle_deg_mean | max_principal_angle_deg_max | rel_Q_frobenius_error_mean | rel_Q_frobenius_error_max |
|---|---|---|---|---|---|---|---|---|
| 1 | fullquad | 0 | nan | nan | 7.24e-08 | 8.65e-08 | 1.06e-08 | 1.17e-08 |
| 1 | ranktrunc | 1 | 1 | 1 | 7.24e-08 | 8.65e-08 | 5.51e-09 | 6.12e-09 |
| 1 | ranktrunc | 2 | 1 | 1 | 7.24e-08 | 8.65e-08 | 5.56e-09 | 6.22e-09 |
| 1 | ranktrunc | 4 | 1 | 1 | 7.24e-08 | 8.65e-08 | 5.64e-09 | 6.29e-09 |
| 1 | ranktrunc | 8 | 1 | 1 | 7.24e-08 | 8.65e-08 | 5.78e-09 | 6.41e-09 |
| 1 | ranktrunc | 16 | 1 | 1 | 7.24e-08 | 8.65e-08 | 5.88e-09 | 6.51e-09 |
| 1 | squared | 1 | 1 | 1 | 1.87e-06 | 2.45e-06 | 5.48e-08 | 6.37e-08 |
| 1 | squared | 2 | 1 | 1 | 1.78e-06 | 3.01e-06 | 4.66e-08 | 7.98e-08 |
| 1 | squared | 4 | 1 | 1 | 1.71e-06 | 2.28e-06 | 5.54e-08 | 8.68e-08 |
| 1 | squared | 8 | 1 | 1 | 1.92e-06 | 6.5e-06 | 9.14e-08 | 3.48e-07 |
| 1 | squared | 16 | 1 | 1 | 6.76e-05 | 0.000456 | 1.62e-05 | 0.0001 |
| 2 | fullquad | 0 | nan | nan | 1.19e-07 | 1.47e-07 | 1.14e-08 | 1.25e-08 |
| 2 | ranktrunc | 1 | 0.5 | 0.5 | nan | nan | 0.626 | 0.707 |
| 2 | ranktrunc | 2 | 1 | 1 | 1.19e-07 | 1.47e-07 | 6.16e-09 | 6.55e-09 |
| 2 | ranktrunc | 4 | 1 | 1 | 1.19e-07 | 1.47e-07 | 6.29e-09 | 6.68e-09 |
| 2 | ranktrunc | 8 | 1 | 1 | 1.19e-07 | 1.47e-07 | 6.45e-09 | 6.91e-09 |
| 2 | ranktrunc | 16 | 1 | 1 | 1.19e-07 | 1.47e-07 | 6.52e-09 | 6.98e-09 |
| 2 | squared | 1 | 0.499 | 0.5 | nan | nan | 0.636 | 0.753 |
| 2 | squared | 2 | 1 | 1 | 2.29e-06 | 3.95e-06 | 5.4e-08 | 8.21e-08 |
| 2 | squared | 4 | 1 | 1 | 2.2e-06 | 2.94e-06 | 6.36e-08 | 1.24e-07 |
| 2 | squared | 8 | 1 | 1 | 2.17e-06 | 2.64e-06 | 7.45e-08 | 2.06e-07 |
| 2 | squared | 16 | 1 | 1 | 0.000132 | 0.000773 | 2.36e-05 | 0.000149 |
| 4 | fullquad | 0 | nan | nan | 1.9e-07 | 2.56e-07 | 1.15e-08 | 1.22e-08 |
| 4 | ranktrunc | 1 | 0.25 | 0.25 | nan | nan | 0.758 | 0.816 |
| 4 | ranktrunc | 2 | 0.5 | 0.5 | nan | nan | 0.529 | 0.636 |
| 4 | ranktrunc | 4 | 1 | 1 | 1.9e-07 | 2.56e-07 | 6.53e-09 | 7.31e-09 |
| 4 | ranktrunc | 8 | 1 | 1 | 1.9e-07 | 2.56e-07 | 6.73e-09 | 7.51e-09 |
| 4 | ranktrunc | 16 | 1 | 1 | 1.9e-07 | 2.56e-07 | 6.81e-09 | 7.62e-09 |
| 4 | squared | 1 | 0.249 | 0.25 | nan | nan | 0.763 | 0.82 |
| 4 | squared | 2 | 0.498 | 0.499 | nan | nan | 0.536 | 0.642 |
| 4 | squared | 4 | 1 | 1 | 3.17e-06 | 3.76e-06 | 5.56e-08 | 7.02e-08 |
| 4 | squared | 8 | 1 | 1 | 3.59e-06 | 7.43e-06 | 1.09e-07 | 3.73e-07 |
| 4 | squared | 16 | 1 | 1 | 0.000358 | 0.00106 | 2.86e-05 | 8.45e-05 |
| 8 | fullquad | 0 | nan | nan | 2.29e-07 | 2.93e-07 | 1.15e-08 | 1.21e-08 |
| 8 | ranktrunc | 1 | 0.125 | 0.125 | nan | nan | 0.885 | 0.907 |
| 8 | ranktrunc | 2 | 0.25 | 0.25 | nan | nan | 0.767 | 0.811 |
| 8 | ranktrunc | 4 | 0.5 | 0.5 | nan | nan | 0.531 | 0.588 |
| 8 | ranktrunc | 8 | 1 | 1 | 2.29e-07 | 2.93e-07 | 6.94e-09 | 7.36e-09 |
| 8 | ranktrunc | 16 | 1 | 1 | 2.29e-07 | 2.93e-07 | 7.06e-09 | 7.51e-09 |
| 8 | squared | 1 | 0.124 | 0.125 | nan | nan | 0.897 | 0.93 |
| 8 | squared | 2 | 0.248 | 0.249 | nan | nan | 0.781 | 0.835 |
| 8 | squared | 4 | 0.498 | 0.499 | nan | nan | 0.544 | 0.616 |
| 8 | squared | 8 | 0.99 | 1 | 7.29 | 87.5 | 0.0156 | 0.188 |
| 8 | squared | 16 | 1 | 1 | 1.13e-05 | 3.26e-05 | 4.32e-07 | 1.89e-06 |
| 16 | fullquad | 0 | nan | nan | 6.07e-14 | 8.23e-14 | 1.11e-08 | 1.19e-08 |
| 16 | ranktrunc | 1 | 0.0625 | 0.0625 | nan | nan | 0.939 | 0.949 |
| 16 | ranktrunc | 2 | 0.125 | 0.125 | nan | nan | 0.875 | 0.891 |
| 16 | ranktrunc | 4 | 0.25 | 0.25 | nan | nan | 0.753 | 0.783 |
| 16 | ranktrunc | 8 | 0.5 | 0.5 | nan | nan | 0.52 | 0.589 |
| 16 | ranktrunc | 16 | 1 | 1 | 6.46e-14 | 9.1e-14 | 7.05e-09 | 7.49e-09 |
| 16 | squared | 1 | 0.0625 | 0.0625 | nan | nan | 0.946 | 0.958 |
| 16 | squared | 2 | 0.125 | 0.125 | nan | nan | 0.891 | 0.912 |
| 16 | squared | 4 | 0.25 | 0.25 | nan | nan | 0.785 | 0.824 |
| 16 | squared | 8 | 0.5 | 0.5 | nan | nan | 0.553 | 0.623 |
| 16 | squared | 16 | 1 | 1 | 5.75e-14 | 8.08e-14 | 6.15e-08 | 6.83e-08 |
