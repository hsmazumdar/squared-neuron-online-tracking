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
| 0 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.03e-08 [9.92e-09, 1.07e-08]; seeds<=target 1.00 |
| 0 | 1 | linear | UNREACHABLE (best mean test 0.986 at size 0) |
| 0 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.26e-09 [4.96e-09, 5.55e-09]; seeds<=target 1.00 |
| 0 | 1 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.0661 [0.0581, 0.0742]; seeds<=target 0.00 |
| 0 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.27e-07 [4.64e-07, 5.9e-07]; seeds<=target 1.00 |
| 0 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.22e-08 [1.17e-08, 1.27e-08]; seeds<=target 1.00 |
| 0 | 8 | linear | UNREACHABLE (best mean test 1.02 at size 0) |
| 0 | 8 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 7.51e-09 [7.36e-09, 7.67e-09]; seeds<=target 1.00 |
| 0 | 8 | relu | UNREACHABLE (best mean test 0.24 at size 64) |
| 0 | 8 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0023 [0.00226, 0.00234]; seeds<=target 1.00 |
| 0.1 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0286 [0.0263, 0.0309]; seeds<=target 1.00 |
| 0.1 | 1 | linear | UNREACHABLE (best mean test 0.986 at size 0) |
| 0.1 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0115 [0.0103, 0.0126]; seeds<=target 1.00 |
| 0.1 | 1 | relu | UNREACHABLE (best mean test 0.0903 at size 16) |
| 0.1 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0133 [0.0124, 0.0141]; seeds<=target 1.00 |
| 0.1 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0289 [0.0272, 0.0306]; seeds<=target 1.00 |
| 0.1 | 8 | linear | UNREACHABLE (best mean test 1.02 at size 0) |
| 0.1 | 8 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0292 [0.0272, 0.0312]; seeds<=target 1.00 |
| 0.1 | 8 | relu | UNREACHABLE (best mean test 0.246 at size 64) |
| 0.1 | 8 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0267 [0.0258, 0.0277]; seeds<=target 1.00 |

## C. Smallest validation-chosen model reaching test-error target nRMSE <= 0.1

| noise | rank | method | model |
|---|---|---|---|
| 0 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.03e-08 [9.92e-09, 1.07e-08]; seeds<=target 1.00 |
| 0 | 1 | linear | UNREACHABLE (best mean test 0.986 at size 0) |
| 0 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.26e-09 [4.96e-09, 5.55e-09]; seeds<=target 1.00 |
| 0 | 1 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.0661 [0.0581, 0.0742]; seeds<=target 1.00 |
| 0 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.27e-07 [4.64e-07, 5.9e-07]; seeds<=target 1.00 |
| 0 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.22e-08 [1.17e-08, 1.27e-08]; seeds<=target 1.00 |
| 0 | 8 | linear | UNREACHABLE (best mean test 1.02 at size 0) |
| 0 | 8 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 7.51e-09 [7.36e-09, 7.67e-09]; seeds<=target 1.00 |
| 0 | 8 | relu | UNREACHABLE (best mean test 0.24 at size 64) |
| 0 | 8 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0023 [0.00226, 0.00234]; seeds<=target 1.00 |
| 0.1 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0286 [0.0263, 0.0309]; seeds<=target 1.00 |
| 0.1 | 1 | linear | UNREACHABLE (best mean test 0.986 at size 0) |
| 0.1 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0115 [0.0103, 0.0126]; seeds<=target 1.00 |
| 0.1 | 1 | relu | size 16: 289 params; ops mul 272 / add 272 / sq 0 / relu 16; test 0.0903 [0.0809, 0.0998]; seeds<=target 1.00 |
| 0.1 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0133 [0.0124, 0.0141]; seeds<=target 1.00 |
| 0.1 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0289 [0.0272, 0.0306]; seeds<=target 1.00 |
| 0.1 | 8 | linear | UNREACHABLE (best mean test 1.02 at size 0) |
| 0.1 | 8 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0292 [0.0272, 0.0312]; seeds<=target 1.00 |
| 0.1 | 8 | relu | UNREACHABLE (best mean test 0.246 at size 64) |
| 0.1 | 8 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0267 [0.0258, 0.0277]; seeds<=target 1.00 |

## C. Smallest validation-chosen model reaching test-error target nRMSE <= 0.2

| noise | rank | method | model |
|---|---|---|---|
| 0 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.03e-08 [9.92e-09, 1.07e-08]; seeds<=target 1.00 |
| 0 | 1 | linear | UNREACHABLE (best mean test 0.986 at size 0) |
| 0 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.26e-09 [4.96e-09, 5.55e-09]; seeds<=target 1.00 |
| 0 | 1 | relu | size 2: 37 params; ops mul 34 / add 34 / sq 0 / relu 2; test 0.208 [0.2, 0.215]; seeds<=target 0.00 |
| 0 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 5.27e-07 [4.64e-07, 5.9e-07]; seeds<=target 1.00 |
| 0 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 1.22e-08 [1.17e-08, 1.27e-08]; seeds<=target 1.00 |
| 0 | 8 | linear | UNREACHABLE (best mean test 1.02 at size 0) |
| 0 | 8 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 7.51e-09 [7.36e-09, 7.67e-09]; seeds<=target 1.00 |
| 0 | 8 | relu | UNREACHABLE (best mean test 0.24 at size 64) |
| 0 | 8 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0023 [0.00226, 0.00234]; seeds<=target 1.00 |
| 0.1 | 1 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0286 [0.0263, 0.0309]; seeds<=target 1.00 |
| 0.1 | 1 | linear | UNREACHABLE (best mean test 0.986 at size 0) |
| 0.1 | 1 | ranktrunc | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0115 [0.0103, 0.0126]; seeds<=target 1.00 |
| 0.1 | 1 | relu | size 2: 37 params; ops mul 34 / add 34 / sq 0 / relu 2; test 0.184 [0.181, 0.186]; seeds<=target 1.00 |
| 0.1 | 1 | squared | size 1: 34 params; ops mul 33 / add 32 / sq 1 / relu 0; test 0.0133 [0.0124, 0.0141]; seeds<=target 1.00 |
| 0.1 | 8 | fullquad | size 0: 153 params; ops mul 272 / add 152 / sq 16 / relu 0; test 0.0289 [0.0272, 0.0306]; seeds<=target 1.00 |
| 0.1 | 8 | linear | UNREACHABLE (best mean test 1.02 at size 0) |
| 0.1 | 8 | ranktrunc | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0292 [0.0272, 0.0312]; seeds<=target 1.00 |
| 0.1 | 8 | relu | UNREACHABLE (best mean test 0.246 at size 64) |
| 0.1 | 8 | squared | size 16: 289 params; ops mul 288 / add 272 / sq 16 / relu 0; test 0.0267 [0.0258, 0.0277]; seeds<=target 1.00 |

## D. Squared net vs rank-truncated quadratic ridge, same k (identical deployed params/ops)
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 5.27e-07 | 5.26e-09 | 5.22e-07 | 4.58e-07 | 5.85e-07 | 0 | 2 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 5.02e-07 | 5.23e-09 | 4.97e-07 | 4.05e-07 | 5.89e-07 | 0 | 2 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.912 | 0.9 | 0.0118 | 0.00467 | 0.0189 | 0 | 2 | ranktrunc better |
| 0 | 8 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.89 | 0.872 | 0.0182 | 0.00491 | 0.0314 | 0 | 2 | ranktrunc better |
| 0.1 | 1 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.0133 | 0.0115 | 0.00183 | -0.000155 | 0.00381 | 1 | 2 | tie (CI includes 0) |
| 0.1 | 1 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.0126 | 0.0112 | 0.00137 | -0.000142 | 0.00288 | 1 | 2 | tie (CI includes 0) |
| 0.1 | 8 | test_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.917 | 0.901 | 0.0159 | 0.00675 | 0.025 | 0 | 2 | ranktrunc better |
| 0.1 | 8 | shift_nrmse | squared1 | ranktrunc1 | 34 | 34 | 0.897 | 0.872 | 0.0254 | 0.00813 | 0.0427 | 0 | 2 | ranktrunc better |
| 0 | 1 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.000108 | 5.4e-09 | 0.000108 | 2.16e-06 | 0.000214 | 0 | 2 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 9.67e-05 | 5.43e-09 | 9.67e-05 | 1.99e-06 | 0.000191 | 0 | 2 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.553 | 0.532 | 0.0214 | 0.0102 | 0.0327 | 0 | 2 | ranktrunc better |
| 0 | 8 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.527 | 0.516 | 0.0113 | 0.00758 | 0.015 | 0 | 2 | ranktrunc better |
| 0.1 | 1 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.0132 | 0.0231 | -0.00987 | -0.0116 | -0.00815 | 2 | 2 | statistically different but within tie margin |
| 0.1 | 1 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.0129 | 0.0221 | -0.00922 | -0.0107 | -0.00771 | 2 | 2 | statistically different but within tie margin |
| 0.1 | 8 | test_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.555 | 0.532 | 0.0226 | 0.00705 | 0.0382 | 0 | 2 | ranktrunc better |
| 0.1 | 8 | shift_nrmse | squared4 | ranktrunc4 | 85 | 85 | 0.533 | 0.517 | 0.0161 | 0.00839 | 0.0237 | 0 | 2 | ranktrunc better |
| 0 | 1 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.00306 | 5.65e-09 | 0.00306 | 0.00306 | 0.00306 | 0 | 2 | statistically different but within tie margin |
| 0 | 1 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.00301 | 5.68e-09 | 0.00301 | 0.00286 | 0.00315 | 0 | 2 | statistically different but within tie margin |
| 0 | 8 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0023 | 7.51e-09 | 0.0023 | 0.00226 | 0.00234 | 0 | 2 | statistically different but within tie margin |
| 0 | 8 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.00229 | 7.41e-09 | 0.00229 | 0.00228 | 0.00229 | 0 | 2 | statistically different but within tie margin |
| 0.1 | 1 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0216 | 0.0286 | -0.00701 | -0.00921 | -0.0048 | 2 | 2 | statistically different but within tie margin |
| 0.1 | 1 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.02 | 0.0277 | -0.00769 | -0.00923 | -0.00615 | 2 | 2 | statistically different but within tie margin |
| 0.1 | 8 | test_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.0267 | 0.0292 | -0.00243 | -0.00349 | -0.00138 | 2 | 2 | statistically different but within tie margin |
| 0.1 | 8 | shift_nrmse | squared16 | ranktrunc16 | 289 | 289 | 0.026 | 0.0285 | -0.00253 | -0.00369 | -0.00137 | 2 | 2 | statistically different but within tie margin |

## E. Squared net vs ReLU MLP at nearest parameter count
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | test_nrmse | squared1 | relu2 | 34 | 37 | 5.27e-07 | 0.208 | -0.208 | -0.215 | -0.2 | 2 | 2 | squared better |
| 0 | 1 | shift_nrmse | squared1 | relu2 | 34 | 37 | 5.02e-07 | 0.184 | -0.184 | -0.194 | -0.174 | 2 | 2 | squared better |
| 0 | 8 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.912 | 0.928 | -0.0163 | -0.019 | -0.0135 | 2 | 2 | squared better |
| 0 | 8 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.89 | 0.906 | -0.0159 | -0.0164 | -0.0155 | 2 | 2 | squared better |
| 0.1 | 1 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.0133 | 0.184 | -0.17 | -0.172 | -0.169 | 2 | 2 | squared better |
| 0.1 | 1 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.0126 | 0.17 | -0.157 | -0.163 | -0.151 | 2 | 2 | squared better |
| 0.1 | 8 | test_nrmse | squared1 | relu2 | 34 | 37 | 0.917 | 0.927 | -0.0103 | -0.0365 | 0.0159 | 1 | 2 | tie (CI includes 0) |
| 0.1 | 8 | shift_nrmse | squared1 | relu2 | 34 | 37 | 0.897 | 0.913 | -0.0158 | -0.0394 | 0.00787 | 1 | 2 | tie (CI includes 0) |
| 0 | 1 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.00306 | 0.0661 | -0.0631 | -0.0711 | -0.055 | 2 | 2 | squared better |
| 0 | 1 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.00301 | 0.0503 | -0.0473 | -0.0498 | -0.0447 | 2 | 2 | squared better |
| 0 | 8 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0023 | 0.31 | -0.308 | -0.31 | -0.305 | 2 | 2 | squared better |
| 0 | 8 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.00229 | 0.276 | -0.273 | -0.276 | -0.271 | 2 | 2 | squared better |
| 0.1 | 1 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0216 | 0.0903 | -0.0687 | -0.0827 | -0.0548 | 2 | 2 | squared better |
| 0.1 | 1 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.02 | 0.0833 | -0.0633 | -0.0777 | -0.049 | 2 | 2 | squared better |
| 0.1 | 8 | test_nrmse | squared16 | relu16 | 289 | 289 | 0.0267 | 0.305 | -0.278 | -0.284 | -0.272 | 2 | 2 | squared better |
| 0.1 | 8 | shift_nrmse | squared16 | relu16 | 289 | 289 | 0.026 | 0.282 | -0.256 | -0.259 | -0.253 | 2 | 2 | squared better |

## F. Squared net vs largest ReLU MLP (h=256)
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## G. Squared k=8 vs full quadratic ridge (both 153 params)
Paired over seeds; diff = A - B in nRMSE (negative = A better); 95% bootstrap CI; tie margin 0.01.

| noise | rank | metric | A | B | params_A | params_B | mean_A | mean_B | mean_diff_A_minus_B | ci_lo | ci_hi | n_A_better | n_pairs | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## H. Interaction-subspace recovery on noiseless data
captured = ||orth(span w)^T U_true||_F^2 / r (1 = true subspace inside span of learned directions); angle = largest principal angle between top-r eigvecs of learned Q and U_true (only k>=r); relQ = ||Q_hat-Q||_F/||Q||_F.

| rank | method | size | true_subspace_captured_by_span_w_mean | true_subspace_captured_by_span_w_max | max_principal_angle_deg_mean | max_principal_angle_deg_max | rel_Q_frobenius_error_mean | rel_Q_frobenius_error_max |
|---|---|---|---|---|---|---|---|---|
| 1 | fullquad | 0 | nan | nan | 6.34e-08 | 8.27e-08 | 1.05e-08 | 1.07e-08 |
| 1 | ranktrunc | 1 | 1 | 1 | 6.34e-08 | 8.27e-08 | 5.39e-09 | 5.58e-09 |
| 1 | ranktrunc | 4 | 1 | 1 | 6.34e-08 | 8.27e-08 | 5.53e-09 | 5.71e-09 |
| 1 | ranktrunc | 16 | 1 | 1 | 6.34e-08 | 8.27e-08 | 5.79e-09 | 6.02e-09 |
| 1 | squared | 1 | 1 | 1 | 1.73e-05 | 1.82e-05 | 4.86e-07 | 5.43e-07 |
| 1 | squared | 4 | 1 | 1 | 0.00133 | 0.00263 | 0.000103 | 0.000203 |
| 1 | squared | 16 | 1 | 1 | 0.0138 | 0.0144 | 0.0032 | 0.00326 |
| 8 | fullquad | 0 | nan | nan | 2.34e-07 | 2.57e-07 | 1.18e-08 | 1.21e-08 |
| 8 | ranktrunc | 1 | 0.125 | 0.125 | nan | nan | 0.877 | 0.894 |
| 8 | ranktrunc | 4 | 0.5 | 0.5 | nan | nan | 0.518 | 0.579 |
| 8 | ranktrunc | 16 | 1 | 1 | 2.34e-07 | 2.57e-07 | 7.22e-09 | 7.26e-09 |
| 8 | squared | 1 | 0.125 | 0.125 | nan | nan | 0.891 | 0.92 |
| 8 | squared | 4 | 0.498 | 0.499 | nan | nan | 0.537 | 0.608 |
| 8 | squared | 16 | 1 | 1 | 0.0504 | 0.057 | 0.00229 | 0.00232 |
