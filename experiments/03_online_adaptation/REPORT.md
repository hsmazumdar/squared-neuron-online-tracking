# Exp03 — Online adaptation on drifting low-rank quadratic targets: squared-input network vs rank-truncated quadratic ridge

Run on the Linux box (8 cores, 7 workers) on 29 Dec 2026. Box clock is UTC; times are given in IST. The smoke test ran at 22:30 IST and the main sweep from 22:31 to 22:47 IST (976.9 s wall, 6,787 task CPU-s). The grid-extension pass ran 22:49–22:52 IST (162.0 s). Every number below comes from `results/*.csv`, and the full auto-generated tables are appended at the end and in `results/report_tables.md`.

## Question
On streams whose low-rank quadratic interaction drifts, can the squared network y = c + vᵀx + Σ a_j (w_jᵀx)², updated one sample at a time (O(k·d) ops and memory), track the target as well as rank-truncated quadratic ridge alternatives at much lower per-update cost?

## What ran
- **Data.** d = 16, x ~ N(0, I). The target is y_t = x_tᵀ Q_t x_t + ε with true rank r ∈ {2, 4, 8}. Q has ceil(r/2) positive and floor(r/2) negative eigenvalues, eigenvalue magnitudes in [0.5, 1.5], and Haar-random eigenvectors. Clean variance is normalised analytically to 1 at every sample (Var = 2‖Q‖_F²). Label noise is 0 or 0.1 × clean sd. All error is scored against clean targets. Every stream has a 2,000-sample stationary burn-in followed by 16,000 prequential samples (predict, then update).
- **Drift scenarios.**
  - (a) **abrupt**: Q is replaced by a fresh random rank-r Q every 4,000 samples, giving 3 switches.
  - (b) **rotate_slow** and **rotate_fast**: the eigenvector basis rotates continuously as U_{t+1} = expm(θG) U_t. G is a random skew-symmetric generator whose fastest plane rotation is 5 or 20 degrees per 1,000 samples.
  - (c) **eigdrift**: the subspace is fixed. λ₁ goes from +λ₁ to −λ₁ along a cosine over 8,000 samples (a sign flip). The other eigenvalues vary by ±50% sinusoidally, and variance is renormalised.
- **Methods.** Burn-in data is the same for all methods.
  - **static**: the burn-in rank-truncated ridge fit, never updated.
  - **squared_k1x** (k = r) and **squared_k2x** (k = 2r): warm-started by factorising the burn-in rank-truncated fit (w_j = √|b_j| u_j, a_j = sign b_j). All of c, v, a and W are updated by normalised-LMS SGD.
  - **relu**: one-hidden-layer MLP with parameters matched to squared k = r (h = 3, 5, 8 → 55, 91, 145 parameters). The burn-in fit uses Adam; online updates use NLMS.
  - **rt_win_R100** and **rt_win_R1000**: rank-truncated quadratic ridge on a sliding window W, refit every 100 or 1,000 samples, using the exp02 procedure (full symmetric-quadratic ridge, keep the top-k |eig| components, refit the coefficients plus linear term and intercept).
  - **rls_full**: RLS with forgetting factor λ on 153 full-quadratic features, warm-started from the burn-in ridge.
  - **rls_trunc**: the same RLS, but predicting from its Q truncated to the top-k |eig| components every 10 samples. The intercept is increased by the sum of the dropped eigenvalues; there is no refit.
- **Tuning.** Hyperparameters were selected per (scenario, rank, noise, method) on separate tuning seeds 1000 and 1001, never on evaluation seeds. The criterion is prequential MSE against the observed (noisy) labels. The final budgets are:
  - squared: NLMS μ ∈ {0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 0.6, 1.0, 1.5} (9 configs);
  - relu: μ from the first 8 of those values (8 configs);
  - RLS: λ ∈ {0.95, 0.97, 0.98, 0.99, 0.995, 0.998, 0.999, 0.9995, 0.9998, 0.9999} (10 configs);
  - window: W ∈ {250, 500, 1000, 2000, 4000} × α ∈ {1e-6, 1e-3} (10 configs).
  The selected values are in `results/selected_hparams.csv`.
- **Evaluation.** 12 paired evaluation seeds (0–11) use identical streams for all methods. The full design was 4 scenarios × 3 ranks × 2 noise levels × (12 + 2) seeds = 336 streams, with 8 methods and up to 10 configs each.
- **Metrics.**
  - Average prequential nRMSE over the 16,000 stream samples.
  - Rolling nRMSE in 50-sample blocks.
  - Recovery after each switch: the first trailing 100-sample, fully post-switch window with nRMSE ≤ 0.10 or ≤ 0.20. A switch that never recovers is censored at 4,000 and counted.
  - Per-update ops: adds, mults, squarings, divisions and ReLU comparisons counted separately; refit and truncation costs are amortised. Eigendecomposition is estimated at 9d³ and Cholesky at p³/3.
  - State memory in floats. For windowed ridge, the cheaper of recompute and incremental sufficient statistics is used.
  - Largest principal angle between the learned top-r quadratic subspace and the true U_t, sampled every 100 samples.
  - Paired 95% bootstrap CIs over seeds (10,000 resamples). The predeclared tie margin is 0.01 nRMSE.

## Runs completed / failed
- Main sweep 336/336 and extension pass 336/336, with no errors in either. 2,304 per-seed rows (12 seeds × 24 conditions × 8 methods).
- **No selected configuration diverged.** Six non-selected configurations diverged, all RLS with λ = 0.95 (5 on evaluation seeds, 1 on a tuning seed); they are listed in `results/diverged_configs.csv`.

## Deviations from the brief
1. Optional squared k = 2r was included, and the untruncated full-quadratic RLS is reported as asked.
2. Target variance is normalised analytically rather than on a training sample as in exp02. The two are equivalent in expectation.
3. RLS truncation does not refit coefficients. It adds the dropped eigenvalue mass to the intercept and runs every 10 samples (amortised cost counted).
4. **Grid extension.** In the main sweep, noiseless selections hit the grid edges (μ = 1, λ = 0.98, W = 500 everywhere). I therefore ran a second pass on the same streams with μ = 1.5, λ ∈ {0.95, 0.97} and W = 250, and merged it as extra configurations. Selection still uses tuning seeds only. The ReLU grid was not extended because it was not at an edge.
   - Two edges remain. Noiseless squared selects μ = 1.5 in the rotation scenarios, near the NLMS stability limit of about 2. The window methods select W = 250 in most conditions. Windows much below 250 are of limited value for 152 quadratic features, but faster window methods could exist.
   - RLS is no longer at an edge.
5. The ReLU warm start is gradient-trained, while the squared and rank-truncated methods share an exact factorised warm start.
6. Op counts are estimates, not measurements. No FPGA or hardware measurement was made.

## Headline verdict
**There is no uniform adaptation advantage.** The squared network updated by NLMS:
- **Wins under continuous subspace rotation.** Here it matches or beats the rank-truncated methods at roughly 100–340× fewer ops and 80–400× less state memory.
  - Noiseless: squared nRMSE is 0.004–0.047, against 0.013–0.056 for windowed ridge (refit every 100) and 0.008–0.037 for RLS-trunc. With fast rotation at ranks 2 and 4 it beats both beyond the margin. At rank 8 it ties windowed ridge and trails RLS-trunc by +0.010.
  - With label noise it is slightly worse than RLS-trunc and the windowed ridge: by +0.001 to +0.011 against RLS-trunc, and up to +0.010 against the window, within or overlapping the margin. Against windowed ridge with fast rotation it is −0.013 at rank 2 and ties at ranks 4 and 8.
- **Ties windowed ridge but loses to RLS-trunc after abrupt switches.** Its average nRMSE is equivalent to or better than windowed ridge refit every 100 samples: differences from −0.024 to +0.006, all CIs inside ±0.04. But it **recovers 2–4× more slowly**. For example, mean samples to nRMSE ≤ 0.10 are 598 / 864 / 1,141 for squared versus 395 / 397 / 397 for windowed ridge at ranks 2 / 4 / 8 (noiseless), and 1,732 versus 796 at rank 8 with noise. It is worse than RLS-trunc beyond the margin by +0.032 to +0.067, and the gap grows with rank. The squared network beats windowed ridge refit every 1,000 samples, the ReLU MLP and the static fit everywhere.
- **Breaks down under eigenvalue drift with a sign flip.** Squared k = r reaches nRMSE 0.23–0.45, against 0.02–0.08 for the rank-truncated methods. Its learned subspace drifts away: mean max principal angle is 54° at ranks 4 and 8, noiseless. A unit whose coefficient a_j passes through zero loses its direction, because the gradient for w_j is proportional to a_j. Doubling the width to k = 2r reduces the error to 0.10–0.25, but it is still worse than the rank-truncated methods beyond the margin.
- **Pareto position.** Per-update ops are 252, 402 and 702 for the squared network at ranks 2, 4 and 8, compared with about 74k–75k for windowed ridge refit every 100, 8.6k–9.0k for windowed ridge refit every 1,000, and 87k for RLS-trunc. The squared network is therefore always the cheapest adaptive point and sits on the error-versus-ops Pareto front in every condition. RLS-trunc or the 100-sample window remain the low-error end for abrupt and eigenvalue drift.

**Implication for the paper.** The defensible claim is narrow: cheap O(k·d) tracking of slowly or continuously rotating low-rank interactions. It is not a general adaptation advantage. Abrupt switches (slower recovery) and sign-changing eigenvalues (the a_j zero-crossing failure) should be reported as limitations. A possible fix, such as re-initialising or splitting dead units, would need a fresh-seed run before it can be claimed.

**Note.** After abrupt switches, 0 of 36 switches went unrecovered for every adaptive method except one case: squared k = 2r at rank 8 with label noise never got back to nRMSE ≤ 0.10 in 18 of 36 switches (censored mean 3,336 samples). The static fit and the ReLU MLP never recovered in any of the 36 switches, at either threshold.

## Subspace tracking (noiseless, mean max principal angle in degrees; `results/summary.csv`)
| scenario | squared k=r | rank-truncated ridge, window, refit every 100 | RLS-trunc | static |
|---|---|---|---|---|
| rotate_slow | 0.18 / 0.37 / 0.66 (r = 2 / 4 / 8) | 0.42 / 0.52 / 0.60 | 0.33 / 0.42 / 0.53 | 24–28 |
| rotate_fast | 0.73 / 1.50 / 2.60 | 1.71 / 2.06 / 2.39 | 1.32 / 1.71 / 2.08 | 64–68 |
| abrupt | 5.2 / 8.1 / 10.9 | 3.5 / 4.2 / 4.7 | 3.0 / 3.4 / 5.0 | 63 |
| eigdrift | 13.3 / 54.5 / 54.5 (k = 2r: 5.1 / 6.5 / 10.3) | 1.4 / 1.6 / 1.8 | 1.3 / 1.7 / 1.8 | 1–9 |

## Most informative plots
- `results/plots/rolling_nrmse_around_switches_noise0.png` (and `_noise0.1`)
- `results/plots/pareto_error_vs_ops_noise0.png` (and `_noise0.1`)
- `results/plots/subspace_angle_over_time_noise0.png`
- `results/plots/recovery_time_bars.png` and `results/plots/rolling_nrmse_all_scenarios_noise*.png`

## Files
| file | contents |
|---|---|
| `oadapt.py` | streams, methods, cost model, sweep (`--smoke`, `--ext`) |
| `analyze.py` | selection, CSVs, bootstrap, plots |
| `make_zip.py` | builds the shareable ZIP |
| `config.json` | settings |
| `package_versions.txt` | package versions |
| `sweep.log`, `sweep_ext.log`, `smoke.log` | run logs |
| `results/per_seed.csv` | per-seed results |
| `results/summary.csv` | per-condition summaries |
| `results/paired_comparisons.csv` | paired squared-vs-other comparisons (nRMSE and recovery) |
| `results/recovery_abrupt.csv` | recovery times after abrupt switches |
| `results/selected_hparams.csv` | selected hyperparameters |
| `results/diverged_configs.csv` | diverged configurations |
| `results/decision_inputs.json` | inputs to the decision rule |
| `results/plots/` | all figures |

Raw per-task JSON and NPZ files are in `results/raw` and `results/raw_ext` on the box and are not included in the ZIP.

---
# Auto-generated tables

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
