# Exp04: fresh-seed confirmation of online tracking + two-rate squared-input model

Directory: /workspace/snn_online_v4 (exp03 /workspace/snn_online_adaptation_v3, exp02 /workspace/snn_squared_neuron_v2 and /workspace/snn_exp were only read, never modified). All numbers below come from the files in results/ (summary.csv, paired_comparisons.csv, recovery_abrupt.csv, tworate_tradeoff.csv, gap_closure.csv, rank8_outlier/outlier_summary.json).

## What ran
- Streams: the exp03 generator (d=16, burn-in 2000, stream 16000, switch every 4000, rotation 5 and 20 deg/1000, eigdrift with lambda_1 sign flip over 8000 samples), base_seed unchanged. Scenarios: abrupt, rotate_slow, rotate_fast, eigdrift, plus the NEW **mixed** scenario (the rotate_fast rotation and the eigdrift sign-change schedule at the same time). Ranks 2, 4, 8; label noise 0 and 0.1 (clean nRMSE scored).
- Seeds: **fresh** eval seeds 200-211 (12 paired), separate tuning seeds 2000-2002 (3). Hyperparameters were selected only on the tuning seeds, by prequential MSE on observed labels.
- Methods: static, ReLU MLP, squared k=r and k=2r NLMS (exp03), RLS full and RLS + rank-k truncation (lambda grid 0.95-0.9995), sliding-window rank-truncated ridge (W in {32,64,128,192,250,500} x alpha {1e-3,0.1} x refit R in {10,25,50,100,250} with R<=W, i.e. 46 configs; reported as the overall best window and best per R), **full-quadratic NLMS** (153 features, mu 0.01-1.9), **two-rate squared** (main: a,v,c NLMS every sample with their own normaliser; W single-sample NLMS step every P samples; P in {1,4,16,64,256} x mu_a x mu_w = 125 configs), **two-rate with accumulated W gradient** (block mean, and the supplementary block-sum pass), and the **frozen-projection** control (W fixed at the burn-in fit; a,v,c adapt). Exact definitions are in config.json -> methods.
- Runs: smoke test 20/20 ok (smoke.log). Main sweep 450/450 tasks ok, 0 errors, 1746.6 s (29.1 min, 8 workers, sweep.log). Block-sum supplementary pass 450/450 ok, 112.7 s (sweep_accsum.log). Rank-8 outlier study 1758 s (niced, concurrent). Three individual configs diverged (rls_full lambda=0.95 on 3 eval streams); none was a selected config (diverged_configs.csv). No eval row of any selected method diverged.
- Cost model: exp03 convention (estimated scalar adds / mults / squarings / divisions / ReLU comparisons per sample for predict + update, amortised refits; memory = persistent state floats). Window cost = cheaper of recompute vs incremental sufficient statistics. These are estimates, not hardware measurements.

## Headline verdicts
**Part 1 (confirmation).** On fresh seeds the exp03 picture holds. Under continuous rotation, squared k=r NLMS is equivalent within the 0.01 margin, or better, compared with truncated RLS in 7 of 12 rotation conditions (ranks 2, 4, 8 x 2 speeds x 2 noise). It is slightly worse with the CI overlapping the margin (+0.009 to +0.011) in the other 5, all at rank 4 or 8, or with noise. Against the best sliding window it is equivalent or better in 11 of 12. It uses 124-344x fewer ops than truncated RLS and 445-1258x fewer than the best window (which always chose R=10). Against full-quadratic NLMS, the squared network is better under rotation (better beyond the margin in 8 of 12 conditions, better within the margin in 2, equivalent in 2) at 1.5x (rank 8) to 4.2x (rank 2) fewer ops. The squared network still fails under eigenvalue sign change, with or without rotation: rank 2 noisy eigdrift 0.454 vs truncated RLS 0.089 and fq-NLMS 0.118. It also recovers more slowly after abrupt switches.

**Part 2 (two-rate).** (a) The two-rate model preserves rotation tracking only at **P=1**. It is equivalent within 0.01 of squared NLMS in all 12 rotation conditions. With single-step W updates every P>=4 samples it is worse beyond the margin in 11 of 12 conditions at P=4, and in all 12 at P=16, 64 and 256. So **lowering the W update rate buys no usable arithmetic saving under rotation**. The amortised saving is only 254->196 ops at rank 2 and 704->480 at rank 8 for P=4. The accumulated-gradient variants keep accuracy to larger P, but accumulation itself costs O(kd) per sample, so they save no arithmetic (269 vs 252 ops at rank 2). (b) It **closes the pure sign-change gap**. In eigdrift, the two-rate model closes 96-106% of the gap to truncated RLS at ranks 2 and 4, 95% at rank 8 noiseless and 86% at rank 8 noisy. It beats fq-NLMS at rank 2 (0.017 vs 0.057 noiseless). The selected P there is 256 or 1, and P barely matters (eigdrift rank 2 noiseless: 0.017-0.018 for every P). The mechanism is the **separate normaliser for the coefficients a_j**: in joint NLMS the a-step is divided by 1+|x|^2+sum p^4+|x|^2 sum s_j^2, which shrinks it, so a_j cannot cross zero fast enough. Lower W frequency is not what helps. (c) In the **mixed** scenario it closes only part of the gap: 79% / 73% (rank 2, noise 0 / 0.1), 63% / 50% (rank 4), and 7% / -3% (rank 8, i.e. none). Truncated RLS, windows and fq-NLMS stay clearly better there.

**Frozen projections.** Under pure eigenvalue drift, adapting only a, v, c is sufficient at ranks 2 and 4 (rank 2: 0.016 noiseless and 0.067 noisy, better than truncated RLS 0.034 / 0.089 beyond the margin, at 177 vs 86,699 ops). At rank 8 it is equivalent noiseless (0.035 vs RLS-trunc 0.025, +0.009 [CI overlaps margin]) but fails on some noisy seeds (0.169 [0.116, 0.238]). As expected, it fails completely whenever the directions move (rotations, abrupt switches, mixed: 0.57-0.93).

**Squared vs full-quadratic NLMS (the cheap hardware baseline).** At matched error the squared/two-rate models win under rotation at 1.5-4.2x fewer ops. In eigdrift the two-rate or frozen model matches fq-NLMS (rank 8) or beats it (ranks 2 and 4) at 1.5-6x fewer ops. Under abrupt switches the two-rate model beats fq-NLMS at rank 2 and is slightly worse at rank 8. In the mixed scenario fq-NLMS wins clearly at rank 8 (0.073 vs 0.219 noiseless) and the comparison is inconclusive at rank 2.

## Interpretation for the paper
The defensible claim strengthens slightly. A squared-input tracker with separately normalised signed coefficients (the "two-rate" model at P=1, about 1% more ops than original squared NLMS) tracks continuous rotation as well as the original, and handles eigenvalue sign changes as well as truncated RLS at ranks 2-4. It costs 2-3 orders of magnitude fewer ops than RLS or window refits, and 1.5-4x fewer than full-quadratic NLMS. The **useful change is the decoupled coefficient normalisation, not a lower projection-update rate**; the P sweep shows the projection vectors must update every sample when directions rotate. Remaining limitations are the simultaneous rotation + sign change at rank >= 4, recovery after abrupt switches (slower than RLS and windows, faster than fq-NLMS at rank 2), and full-quadratic baselines still winning at rank 8 for mixed drift. Per the decision rule ("preserves rotation tracking and closes a meaningful part of the sign-change gap"), the answer is yes for pure sign change at P=1 and partially for mixed drift at rank 2. A hardware build should therefore implement the P=1 two-rate (separate normaliser) model and full-quadratic NLMS, not a large-P variant.

## Rank-8 offline outlier (exp02, seed 7, noiseless, k=8; exp02 recorded values unchanged)
- exp02 row (results/per_seed.csv in snn_squared_neuron_v2): test nRMSE 0.195, val 0.180, max principal angle 87.5 deg, learned signs 3 positive / 5 negative a_j. All 9 exp02 candidates had val MSE >= 0.032 (stuck).
- Diagnosis: the true Q for seed 7 has 4 positive and 4 negative eigenvalues. With k = r = 8 the network can only represent Q if its sign split (inertia) of a_j matches 4/4. A unit whose a_j would have to change sign must pass through a_j = 0, where its w_j gradient vanishes (the same mechanism as the online sign-flip failure). Re-running the exact exp02 recipe on seed 7 with 8 new init seeds (72 candidates): 54% of candidates succeed (test nRMSE < 1e-6). **39 of 41 candidates ending with 4 positive a_j succeeded, and 0 of 31 ending with any other split did.** Stuck candidates sit at distinct plateaus (0.194, about 0.33, 0.504) with principal angles around 90 deg. The initial sign split only weakly predicts the outcome (signs can still change early in training).
- Reproduction: the exact exp02 initial weights cannot be regenerated, because exp02 seeded each fit with Python hash() of a tuple containing a string, which is salted per process. The failure is reproduced statistically. With the observed 54% per-candidate success, all 9 candidates failing has probability 0.0009 if independent. The other 11 rank-8 seeds show a 28-61% candidate success rate, and seed 10 had one 9-candidate call in which every candidate failed. Seed 7 is therefore an unlucky draw of a generic failure mode, not a special target.
- Fixes: **more restarts** (6 independent candidates give >= 99% chance of a success at 54%; in the re-runs every 9-candidate call on seed 7 selected a successful model, 8 of 8), and a **spectral initialisation** (w_j = sqrt|lambda_j| u_j, a_j = sign lambda_j from the top-8 eigenpairs of the full-quadratic ridge Q-hat): 18 of 18 candidates succeeded. Validation MSE separates stuck from good fits perfectly (stuck >= 0.0326, good <= 5e-13), so restarts with validation selection are safe.
- Files: results/rank8_outlier/outlier_raw.json, outlier_candidates.csv, outlier_summary.json, results/outlier_rank8.log.

## Deviations
- Ran on the Linux box (bash), Python 3.13.5, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2. The outlier study used /workspace/venv_r1 (torch 2.14.1+cpu, numpy 2.5.4), whereas exp02 used torch 2.16.0. The exact exp02 init is not reproducible (salted hash, above).
- Window alpha grid {1e-3, 0.1} instead of exp03's {1e-6, 1e-3}, for the runtime budget and because W < 152 is under-determined. exp03's R=100/R=1000 window variants are replaced by the R grid. The window fit uses prefix-sum sufficient statistics, verified against the exp03 fit_rt to a maximum prediction difference of 8.2e-12 (verify_window.log).
- Grid edges: the best window always chose **R=10** (the smallest refit interval) and alpha=1e-3 (lowest), so windows could get slightly better with R<10, at even higher cost (>300k ops/update). Its W was interior (192 or 250) in noiseless runs and 500 (the largest) in several noisy runs. The two-rate model often chose mu_a=0.1 (lowest). See selected_hparams.csv, at_grid_edge.
- The block-mean accumulated variant confounds update frequency with step size (effective rate mu_w/P). A block-sum variant was therefore added as a supplementary pass after the main sweep was launched (config.json grids_accsum; main grids unchanged; same streams and tuning rule).
- ReLU burn-in seed is now a deterministic function of the task (exp03 used the salted hash()).
- Runtime: smoke 43 s; main sweep 29.1 min; supplementary 1.9 min; analysis about 1 min.

## Files
oadapt4.py (sweep), analyze4.py, report_extra.py, outlier_rank8.py, outlier_summary.py, verify_window.py, make_zip.py, config.json, package_versions.txt; results/per_seed.csv, summary.csv, paired_comparisons.csv, recovery_abrupt.csv, selected_hparams.csv, tworate_tradeoff.csv, gap_closure.csv, matched_error_vs_fq_nlms.csv, diverged_configs.csv; plots: pareto_error_vs_ops_noise{0,0.1}.png, rolling_nrmse_switch_signflip_noise{0,0.1}.png, tworate_error_vs_P.png. Raw per-task JSON and curves are in results/raw and results/raw_accsum (not zipped; 900 files).

# Tables

## nRMSE, ops and memory, ranks 2 and 8 (rank 4 in summary.csv)

### Rank 2, noise 0: mean clean nRMSE [95% bootstrap CI] over 12 eval seeds; ops/update (adds/mults/squarings/divs/ReLU cmp); state floats

| method | abrupt | rotate_slow | rotate_fast | eigdrift | mixed | ops/update (a/m/s/d/r) | memory | 
|---|---|---|---|---|---|---|---|
| static burn-in fit | 1.242 [1.224, 1.260] | 0.607 [0.555, 0.658] | 1.224 [1.205, 1.245] | 1.553 [1.405, 1.702] | 1.460 [1.399, 1.520] | 100 (48/50/2/0.00/0) | 51 |
| ReLU MLP (NLMS) | 0.833 [0.802, 0.866] | 0.369 [0.341, 0.395] | 0.465 [0.434, 0.489] | 0.543 [0.456, 0.635] | 0.504 [0.425, 0.599] | 267 (131/110/22/1.00/3) | 55 |
| squared k=r NLMS | 0.236 [0.223, 0.249] | 0.005 [0.004, 0.005] | 0.017 [0.017, 0.018] | 0.409 [0.371, 0.448] | 0.389 [0.320, 0.475] | 252 (121/108/22/1.00/0) | 51 |
| squared k=2r NLMS | 0.230 [0.218, 0.241] | 0.005 [0.004, 0.005] | 0.017 [0.017, 0.018] | 0.180 [0.131, 0.231] | 0.090 [0.081, 0.099] | 402 (191/182/28/1.00/0) | 85 |
| two-rate squared (best P) | 0.200 [0.193, 0.207] | 0.004 [0.003, 0.004] | 0.015 [0.014, 0.015] | 0.017 [0.014, 0.020] | 0.115 [0.059, 0.215] | 254 (121/109/22/2.00/0) (rotate_fast cfg; varies by scenario) | 51 |
| two-rate, accumulated W grad (block mean) | 0.258 [0.246, 0.269] | 0.010 [0.010, 0.011] | 0.040 [0.039, 0.042] | 0.016 [0.014, 0.019] | 0.126 [0.073, 0.205] | 269 (129/116/22/2.00/0) (rotate_fast cfg; varies by scenario) | 83 |
| two-rate, accumulated W grad (block sum) | 0.200 [0.189, 0.212] | 0.005 [0.004, 0.005] | 0.018 [0.017, 0.019] | 0.016 [0.014, 0.019] | 0.111 [0.070, 0.184] | 269 (129/116/22/2.00/0) (rotate_fast cfg; varies by scenario) | 83 |
| frozen-projection (a,v,c adapt) | 0.885 [0.881, 0.889] | 0.566 [0.525, 0.605] | 0.914 [0.906, 0.922] | 0.016 [0.014, 0.019] | 0.929 [0.918, 0.939] | 177 (87/69/20/1.00/0) | 51 |
| full-quadratic NLMS | 0.260 [0.255, 0.266] | 0.017 [0.015, 0.018] | 0.065 [0.063, 0.068] | 0.057 [0.046, 0.066] | 0.082 [0.076, 0.089] | 1053 (459/425/168/1.00/0) | 153 |
| RLS full-quad + rank-k trunc | 0.206 [0.199, 0.214] | 0.008 [0.007, 0.009] | 0.031 [0.029, 0.032] | 0.034 [0.028, 0.041] | 0.041 [0.037, 0.045] | 86699 (37237/49443/18/1.00/0) | 11985 |
| RLS full quadratic | 0.233 [0.228, 0.239] | 0.010 [0.009, 0.011] | 0.037 [0.036, 0.039] | 0.041 [0.033, 0.048] | 0.050 [0.045, 0.055] | 83215 (35496/47702/16/1.00/0) | 11934 |
| best sliding-window rank-trunc ridge | 0.209 [0.201, 0.217] | 0.010 [0.010, 0.011] | 0.033 [0.032, 0.034] | 0.036 [0.030, 0.043] | 0.044 [0.040, 0.048] | 302270 (151469/150712/72/17.20/0) (rotate_fast cfg; varies by scenario) | 15249 |

### Rank 2, noise 0.1: mean clean nRMSE [95% bootstrap CI] over 12 eval seeds; ops/update (adds/mults/squarings/divs/ReLU cmp); state floats

| method | abrupt | rotate_slow | rotate_fast | eigdrift | mixed | ops/update (a/m/s/d/r) | memory | 
|---|---|---|---|---|---|---|---|
| static burn-in fit | 1.241 [1.224, 1.260] | 0.606 [0.554, 0.657] | 1.222 [1.204, 1.244] | 1.553 [1.403, 1.700] | 1.459 [1.397, 1.519] | 100 (48/50/2/0.00/0) | 51 |
| ReLU MLP (NLMS) | 0.801 [0.775, 0.834] | 0.366 [0.338, 0.395] | 0.460 [0.423, 0.492] | 0.466 [0.411, 0.532] | 0.498 [0.430, 0.579] | 267 (131/110/22/1.00/3) | 55 |
| squared k=r NLMS | 0.255 [0.242, 0.269] | 0.047 [0.045, 0.049] | 0.076 [0.074, 0.077] | 0.454 [0.392, 0.535] | 0.334 [0.244, 0.491] | 252 (121/108/22/1.00/0) | 51 |
| squared k=2r NLMS | 0.234 [0.227, 0.241] | 0.048 [0.046, 0.050] | 0.076 [0.074, 0.078] | 0.233 [0.231, 0.234] | 0.151 [0.105, 0.240] | 402 (191/182/28/1.00/0) | 85 |
| two-rate squared (best P) | 0.234 [0.226, 0.241] | 0.051 [0.048, 0.053] | 0.073 [0.071, 0.075] | 0.067 [0.063, 0.072] | 0.152 [0.118, 0.218] | 254 (121/109/22/2.00/0) (rotate_fast cfg; varies by scenario) | 51 |
| two-rate, accumulated W grad (block mean) | 0.264 [0.253, 0.277] | 0.047 [0.046, 0.049] | 0.072 [0.070, 0.073] | 0.066 [0.061, 0.070] | 0.157 [0.120, 0.224] | 269 (129/116/22/2.00/0) (rotate_fast cfg; varies by scenario) | 83 |
| two-rate, accumulated W grad (block sum) | 0.221 [0.213, 0.229] | 0.051 [0.048, 0.053] | 0.073 [0.071, 0.075] | 0.066 [0.061, 0.071] | 0.152 [0.118, 0.218] | 269 (129/116/22/2.00/0) (rotate_fast cfg; varies by scenario) | 83 |
| frozen-projection (a,v,c adapt) | 0.886 [0.882, 0.890] | 0.566 [0.525, 0.605] | 0.914 [0.906, 0.922] | 0.067 [0.062, 0.072] | 0.929 [0.919, 0.939] | 177 (87/69/20/1.00/0) | 51 |
| full-quadratic NLMS | 0.289 [0.284, 0.294] | 0.069 [0.066, 0.072] | 0.127 [0.124, 0.130] | 0.118 [0.108, 0.126] | 0.153 [0.150, 0.157] | 1053 (459/425/168/1.00/0) | 153 |
| RLS full-quad + rank-k trunc | 0.227 [0.221, 0.234] | 0.042 [0.041, 0.043] | 0.074 [0.073, 0.075] | 0.089 [0.076, 0.101] | 0.086 [0.082, 0.090] | 86699 (37237/49443/18/1.00/0) | 11985 |
| RLS full quadratic | 0.255 [0.250, 0.260] | 0.057 [0.054, 0.060] | 0.102 [0.100, 0.105] | 0.108 [0.097, 0.118] | 0.124 [0.121, 0.128] | 83215 (35496/47702/16/1.00/0) | 11934 |
| best sliding-window rank-trunc ridge | 0.233 [0.227, 0.240] | 0.042 [0.041, 0.043] | 0.081 [0.078, 0.083] | 0.088 [0.075, 0.100] | 0.089 [0.087, 0.093] | 317054 (159384/157519/134/17.20/0) (rotate_fast cfg; varies by scenario) | 20485 |

### Rank 8, noise 0: mean clean nRMSE [95% bootstrap CI] over 12 eval seeds; ops/update (adds/mults/squarings/divs/ReLU cmp); state floats

| method | abrupt | rotate_slow | rotate_fast | eigdrift | mixed | ops/update (a/m/s/d/r) | memory | 
|---|---|---|---|---|---|---|---|
| static burn-in fit | 1.228 [1.216, 1.240] | 0.607 [0.570, 0.643] | 1.250 [1.222, 1.271] | 0.839 [0.775, 0.902] | 1.294 [1.248, 1.345] | 304 (144/152/8/0.00/0) | 153 |
| ReLU MLP (NLMS) | 0.816 [0.791, 0.847] | 0.495 [0.480, 0.513] | 0.624 [0.594, 0.652] | 0.542 [0.518, 0.566] | 0.628 [0.605, 0.652] | 647 (316/290/32/1.00/8) | 145 |
| squared k=r NLMS | 0.283 [0.274, 0.295] | 0.012 [0.011, 0.012] | 0.049 [0.047, 0.051] | 0.225 [0.216, 0.234] | 0.233 [0.214, 0.251] | 702 (331/330/40/1.00/0) | 153 |
| squared k=2r NLMS | 0.282 [0.273, 0.292] | 0.012 [0.011, 0.012] | 0.049 [0.047, 0.051] | 0.121 [0.114, 0.128] | 0.118 [0.113, 0.124] | 1302 (611/626/64/1.00/0) | 289 |
| two-rate squared (best P) | 0.271 [0.262, 0.280] | 0.011 [0.010, 0.011] | 0.045 [0.043, 0.047] | 0.035 [0.032, 0.038] | 0.219 [0.199, 0.240] | 704 (331/331/40/2.00/0) (rotate_fast cfg; varies by scenario) | 153 |
| two-rate, accumulated W grad (block mean) | 0.356 [0.346, 0.368] | 0.027 [0.025, 0.028] | 0.109 [0.105, 0.114] | 0.034 [0.032, 0.037] | 0.226 [0.207, 0.246] | 767 (363/362/40/2.00/0) (rotate_fast cfg; varies by scenario) | 281 |
| two-rate, accumulated W grad (block sum) | 0.272 [0.265, 0.279] | 0.012 [0.012, 0.013] | 0.052 [0.050, 0.054] | 0.034 [0.032, 0.038] | 0.238 [0.219, 0.257] | 767 (363/362/40/2.00/0) (rotate_fast cfg; varies by scenario) | 281 |
| frozen-projection (a,v,c adapt) | 0.897 [0.892, 0.901] | 0.567 [0.538, 0.594] | 0.922 [0.910, 0.933] | 0.035 [0.032, 0.038] | 0.912 [0.902, 0.921] | 405 (195/177/32/1.00/0) | 153 |
| full-quadratic NLMS | 0.258 [0.252, 0.264] | 0.017 [0.016, 0.018] | 0.071 [0.067, 0.075] | 0.032 [0.030, 0.033] | 0.073 [0.070, 0.076] | 1053 (459/425/168/1.00/0) | 153 |
| RLS full-quad + rank-k trunc | 0.233 [0.223, 0.241] | 0.009 [0.009, 0.010] | 0.039 [0.036, 0.041] | 0.025 [0.023, 0.027] | 0.042 [0.040, 0.045] | 86902 (37332/49545/24/1.00/0) | 12087 |
| RLS full quadratic | 0.235 [0.226, 0.242] | 0.010 [0.009, 0.010] | 0.040 [0.038, 0.043] | 0.026 [0.024, 0.028] | 0.044 [0.042, 0.046] | 83215 (35496/47702/16/1.00/0) | 11934 |
| best sliding-window rank-trunc ridge | 0.245 [0.237, 0.254] | 0.012 [0.011, 0.013] | 0.044 [0.042, 0.047] | 0.030 [0.028, 0.033] | 0.048 [0.046, 0.050] | 312160 (156407/155541/194/17.80/0) (rotate_fast cfg; varies by scenario) | 15351 |

### Rank 8, noise 0.1: mean clean nRMSE [95% bootstrap CI] over 12 eval seeds; ops/update (adds/mults/squarings/divs/ReLU cmp); state floats

| method | abrupt | rotate_slow | rotate_fast | eigdrift | mixed | ops/update (a/m/s/d/r) | memory | 
|---|---|---|---|---|---|---|---|
| static burn-in fit | 1.227 [1.215, 1.240] | 0.608 [0.571, 0.644] | 1.250 [1.221, 1.271] | 0.838 [0.775, 0.901] | 1.293 [1.248, 1.344] | 304 (144/152/8/0.00/0) | 153 |
| ReLU MLP (NLMS) | 0.805 [0.786, 0.823] | 0.502 [0.483, 0.520] | 0.621 [0.588, 0.657] | 0.536 [0.508, 0.570] | 0.623 [0.586, 0.668] | 647 (316/290/32/1.00/8) | 145 |
| squared k=r NLMS | 0.314 [0.308, 0.323] | 0.063 [0.062, 0.064] | 0.112 [0.111, 0.115] | 0.232 [0.223, 0.243] | 0.239 [0.221, 0.257] | 702 (331/330/40/1.00/0) | 153 |
| squared k=2r NLMS | 0.294 [0.288, 0.300] | 0.064 [0.063, 0.065] | 0.113 [0.111, 0.115] | 0.111 [0.108, 0.114] | 0.125 [0.122, 0.128] | 1302 (611/626/64/1.00/0) | 289 |
| two-rate squared (best P) | 0.294 [0.287, 0.303] | 0.066 [0.065, 0.067] | 0.111 [0.109, 0.113] | 0.102 [0.095, 0.112] | 0.242 [0.224, 0.261] | 704 (331/331/40/2.00/0) (rotate_fast cfg; varies by scenario) | 153 |
| two-rate, accumulated W grad (block mean) | 0.362 [0.353, 0.371] | 0.065 [0.064, 0.066] | 0.126 [0.123, 0.131] | 0.102 [0.094, 0.112] | 0.234 [0.216, 0.253] | 767 (363/362/40/2.00/0) (rotate_fast cfg; varies by scenario) | 281 |
| two-rate, accumulated W grad (block sum) | 0.297 [0.291, 0.303] | 0.066 [0.065, 0.067] | 0.132 [0.131, 0.134] | 0.102 [0.095, 0.112] | 0.243 [0.224, 0.261] | 767 (363/362/40/2.00/0) (rotate_fast cfg; varies by scenario) | 281 |
| frozen-projection (a,v,c adapt) | 0.897 [0.892, 0.902] | 0.567 [0.539, 0.595] | 0.923 [0.911, 0.934] | 0.169 [0.116, 0.238] | 0.915 [0.906, 0.923] | 405 (195/177/32/1.00/0) | 153 |
| full-quadratic NLMS | 0.287 [0.282, 0.292] | 0.070 [0.067, 0.072] | 0.134 [0.129, 0.138] | 0.094 [0.093, 0.095] | 0.136 [0.132, 0.139] | 1053 (459/425/168/1.00/0) | 153 |
| RLS full-quad + rank-k trunc | 0.248 [0.242, 0.255] | 0.054 [0.052, 0.056] | 0.102 [0.098, 0.106] | 0.080 [0.077, 0.083] | 0.109 [0.105, 0.113] | 86902 (37332/49545/24/1.00/0) | 12087 |
| RLS full quadratic | 0.253 [0.247, 0.258] | 0.057 [0.055, 0.059] | 0.108 [0.104, 0.111] | 0.086 [0.083, 0.089] | 0.113 [0.110, 0.117] | 83215 (35496/47702/16/1.00/0) | 11934 |
| best sliding-window rank-trunc ridge | 0.275 [0.267, 0.282] | 0.064 [0.064, 0.065] | 0.102 [0.098, 0.105] | 0.080 [0.077, 0.083] | 0.107 [0.104, 0.111] | 341543 (171623/169462/440/17.80/0) (rotate_fast cfg; varies by scenario) | 20587 |

## Recovery after abrupt switches (36 switches = 12 seeds x 3; mean samples to trailing-100 clean nRMSE <= threshold, censored at 4000; [95% bootstrap CI over seeds]; never = switches not recovered)

| rank | noise | method | <=0.10 | never | <=0.20 | never |
|---|---|---|---|---|---|---|
| 2 | 0 | static | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0 | squared_k1x | 566 [525, 617] | 0 | 481 [436, 536] | 0 |
| 2 | 0 | squared_k2x | 540 [518, 564] | 0 | 449 [430, 468] | 0 |
| 2 | 0 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0 | fq_nlms | 934 [913, 954] | 0 | 696 [680, 712] | 0 |
| 2 | 0 | relu | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0 | rls_full | 495 [490, 499] | 0 | 415 [408, 422] | 0 |
| 2 | 0 | rls_trunc | 329 [323, 334] | 0 | 288 [282, 294] | 0 |
| 2 | 0 | tworate | 463 [443, 484] | 0 | 346 [329, 364] | 0 |
| 2 | 0 | tworate_accsum | 472 [439, 503] | 0 | 370 [346, 394] | 0 |
| 2 | 0 | rt_win | 282 [280, 285] | 0 | 271 [268, 274] | 0 |
| 2 | 0.1 | static | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0.1 | squared_k1x | 692 [651, 746] | 0 | 513 [474, 562] | 0 |
| 2 | 0.1 | squared_k2x | 668 [635, 700] | 0 | 439 [419, 460] | 0 |
| 2 | 0.1 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0.1 | fq_nlms | 2574 [2264, 2881] | 10 | 783 [766, 802] | 0 |
| 2 | 0.1 | relu | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 2 | 0.1 | rls_full | 678 [657, 699] | 0 | 435 [427, 442] | 0 |
| 2 | 0.1 | rls_trunc | 397 [382, 417] | 0 | 295 [287, 303] | 0 |
| 2 | 0.1 | tworate | 1050 [904, 1228] | 1 | 399 [377, 421] | 0 |
| 2 | 0.1 | tworate_accsum | 633 [599, 665] | 0 | 397 [370, 421] | 0 |
| 2 | 0.1 | rt_win | 339 [337, 341] | 0 | 315 [311, 319] | 0 |
| 4 | 0 | static | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0 | squared_k1x | 861 [798, 926] | 0 | 714 [652, 780] | 0 |
| 4 | 0 | squared_k2x | 732 [695, 771] | 0 | 600 [568, 635] | 0 |
| 4 | 0 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0 | fq_nlms | 928 [914, 941] | 0 | 711 [699, 723] | 0 |
| 4 | 0 | relu | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0 | rls_full | 490 [485, 495] | 0 | 412 [409, 416] | 0 |
| 4 | 0 | rls_trunc | 340 [335, 344] | 0 | 298 [294, 303] | 0 |
| 4 | 0 | tworate | 685 [650, 721] | 0 | 560 [534, 587] | 0 |
| 4 | 0 | tworate_accsum | 699 [664, 733] | 0 | 563 [532, 594] | 0 |
| 4 | 0 | rt_win | 286 [285, 288] | 0 | 276 [274, 278] | 0 |
| 4 | 0.1 | static | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0.1 | squared_k1x | 1013 [956, 1070] | 0 | 757 [707, 809] | 0 |
| 4 | 0.1 | squared_k2x | 917 [880, 953] | 0 | 625 [602, 650] | 0 |
| 4 | 0.1 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0.1 | fq_nlms | 2606 [2330, 2854] | 6 | 771 [764, 778] | 0 |
| 4 | 0.1 | relu | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 4 | 0.1 | rls_full | 683 [644, 724] | 0 | 433 [426, 440] | 0 |
| 4 | 0.1 | rls_trunc | 499 [492, 507] | 0 | 395 [388, 401] | 0 |
| 4 | 0.1 | tworate | 1006 [930, 1084] | 0 | 604 [568, 641] | 0 |
| 4 | 0.1 | tworate_accsum | 989 [924, 1058] | 0 | 604 [577, 635] | 0 |
| 4 | 0.1 | rt_win | 356 [348, 367] | 0 | 326 [324, 328] | 0 |
| 8 | 0 | static | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0 | squared_k1x | 1152 [1094, 1226] | 0 | 949 [897, 1015] | 0 |
| 8 | 0 | squared_k2x | 1142 [1089, 1208] | 0 | 939 [893, 991] | 0 |
| 8 | 0 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0 | fq_nlms | 922 [906, 937] | 0 | 706 [694, 717] | 0 |
| 8 | 0 | relu | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0 | rls_full | 354 [351, 357] | 0 | 315 [310, 319] | 0 |
| 8 | 0 | rls_trunc | 351 [347, 355] | 0 | 311 [307, 314] | 0 |
| 8 | 0 | tworate | 1144 [1095, 1210] | 0 | 937 [883, 998] | 0 |
| 8 | 0 | tworate_accsum | 1121 [1080, 1165] | 0 | 917 [887, 949] | 0 |
| 8 | 0 | rt_win | 340 [338, 341] | 0 | 329 [326, 331] | 0 |
| 8 | 0.1 | static | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0.1 | squared_k1x | 1678 [1584, 1781] | 0 | 1226 [1150, 1317] | 0 |
| 8 | 0.1 | squared_k2x | 1400 [1368, 1438] | 0 | 965 [942, 984] | 0 |
| 8 | 0.1 | frozen | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0.1 | fq_nlms | 2633 [2309, 2977] | 7 | 766 [752, 777] | 0 |
| 8 | 0.1 | relu | 4000 [4000, 4000] | 36 | 4000 [4000, 4000] | 36 |
| 8 | 0.1 | rls_full | 711 [674, 754] | 0 | 432 [426, 438] | 0 |
| 8 | 0.1 | rls_trunc | 572 [556, 587] | 0 | 424 [418, 430] | 0 |
| 8 | 0.1 | tworate | 1729 [1631, 1824] | 0 | 980 [946, 1019] | 0 |
| 8 | 0.1 | tworate_accsum | 1946 [1797, 2105] | 1 | 966 [944, 986] | 0 |
| 8 | 0.1 | rt_win | 1215 [1027, 1419] | 0 | 333 [330, 335] | 0 |

## Key paired comparisons (A - B in mean clean nRMSE, negative = A better; 95% paired bootstrap CI; margin 0.01; ops ratio = B ops / A ops)

| A | B | scenario | rank | noise | diff [CI] | verdict | A better (of 12) | ops B/A |
|---|---|---|---|---|---|---|---|---|
| squared_k1x | rls_trunc | abrupt | 2 | 0 | +0.030 [+0.018, +0.043] | A worse (beyond margin) | 1 | 344.0 |
| squared_k1x | rls_trunc | abrupt | 2 | 0.1 | +0.028 [+0.016, +0.041] | A worse (beyond margin) | 1 | 344.0 |
| squared_k1x | rls_trunc | abrupt | 4 | 0 | +0.041 [+0.032, +0.051] | A worse (beyond margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | abrupt | 4 | 0.1 | +0.040 [+0.032, +0.048] | A worse (beyond margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | abrupt | 8 | 0 | +0.051 [+0.043, +0.059] | A worse (beyond margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | abrupt | 8 | 0.1 | +0.066 [+0.059, +0.072] | A worse (beyond margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | rotate_slow | 2 | 0 | -0.003 [-0.004, -0.003] | equivalent within margin | 12 | 344.0 |
| squared_k1x | rls_trunc | rotate_slow | 2 | 0.1 | +0.005 [+0.004, +0.007] | equivalent within margin | 1 | 344.0 |
| squared_k1x | rls_trunc | rotate_slow | 4 | 0 | -0.001 [-0.001, -0.001] | equivalent within margin | 12 | 215.8 |
| squared_k1x | rls_trunc | rotate_slow | 4 | 0.1 | +0.010 [+0.009, +0.011] | A worse (CI overlaps margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | rotate_slow | 8 | 0 | +0.003 [+0.002, +0.003] | equivalent within margin | 0 | 123.8 |
| squared_k1x | rls_trunc | rotate_slow | 8 | 0.1 | +0.009 [+0.008, +0.011] | A worse (CI overlaps margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | rotate_fast | 2 | 0 | -0.013 [-0.014, -0.012] | A better (beyond margin) | 12 | 344.0 |
| squared_k1x | rls_trunc | rotate_fast | 2 | 0.1 | +0.002 [+0.000, +0.003] | equivalent within margin | 2 | 344.0 |
| squared_k1x | rls_trunc | rotate_fast | 4 | 0 | -0.005 [-0.006, -0.004] | equivalent within margin | 12 | 215.8 |
| squared_k1x | rls_trunc | rotate_fast | 4 | 0.1 | +0.009 [+0.008, +0.011] | A worse (CI overlaps margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | rotate_fast | 8 | 0 | +0.011 [+0.009, +0.012] | A worse (CI overlaps margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | rotate_fast | 8 | 0.1 | +0.010 [+0.008, +0.013] | A worse (CI overlaps margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | eigdrift | 2 | 0 | +0.374 [+0.333, +0.418] | A worse (beyond margin) | 0 | 344.0 |
| squared_k1x | rls_trunc | eigdrift | 2 | 0.1 | +0.365 [+0.299, +0.446] | A worse (beyond margin) | 0 | 344.0 |
| squared_k1x | rls_trunc | eigdrift | 4 | 0 | +0.332 [+0.301, +0.363] | A worse (beyond margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | eigdrift | 4 | 0.1 | +0.293 [+0.260, +0.325] | A worse (beyond margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | eigdrift | 8 | 0 | +0.200 [+0.190, +0.210] | A worse (beyond margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | eigdrift | 8 | 0.1 | +0.153 [+0.142, +0.164] | A worse (beyond margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | mixed | 2 | 0 | +0.348 [+0.275, +0.434] | A worse (beyond margin) | 0 | 344.0 |
| squared_k1x | rls_trunc | mixed | 2 | 0.1 | +0.249 [+0.156, +0.405] | A worse (beyond margin) | 0 | 344.0 |
| squared_k1x | rls_trunc | mixed | 4 | 0 | +0.301 [+0.274, +0.333] | A worse (beyond margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | mixed | 4 | 0.1 | +0.251 [+0.224, +0.282] | A worse (beyond margin) | 0 | 215.8 |
| squared_k1x | rls_trunc | mixed | 8 | 0 | +0.190 [+0.172, +0.209] | A worse (beyond margin) | 0 | 123.8 |
| squared_k1x | rls_trunc | mixed | 8 | 0.1 | +0.130 [+0.112, +0.148] | A worse (beyond margin) | 0 | 123.8 |
| squared_k1x | rt_win | abrupt | 2 | 0 | +0.027 [+0.015, +0.041] | A worse (beyond margin) | 1 | 1199.5 |
| squared_k1x | rt_win | abrupt | 2 | 0.1 | +0.022 [+0.011, +0.035] | A worse (beyond margin) | 1 | 1210.5 |
| squared_k1x | rt_win | abrupt | 4 | 0 | +0.039 [+0.028, +0.051] | A worse (beyond margin) | 0 | 759.6 |
| squared_k1x | rt_win | abrupt | 4 | 0.1 | +0.028 [+0.019, +0.037] | A worse (beyond margin) | 0 | 768.7 |
| squared_k1x | rt_win | abrupt | 8 | 0 | +0.038 [+0.031, +0.045] | A worse (beyond margin) | 0 | 452.6 |
| squared_k1x | rt_win | abrupt | 8 | 0.1 | +0.040 [+0.034, +0.045] | A worse (beyond margin) | 0 | 452.6 |
| squared_k1x | rt_win | rotate_slow | 2 | 0 | -0.006 [-0.006, -0.005] | equivalent within margin | 12 | 1210.5 |
| squared_k1x | rt_win | rotate_slow | 2 | 0.1 | +0.005 [+0.004, +0.007] | equivalent within margin | 1 | 1258.2 |
| squared_k1x | rt_win | rotate_slow | 4 | 0 | -0.004 [-0.004, -0.003] | equivalent within margin | 12 | 768.7 |
| squared_k1x | rt_win | rotate_slow | 4 | 0.1 | +0.008 [+0.007, +0.008] | equivalent within margin | 0 | 807.9 |
| squared_k1x | rt_win | rotate_slow | 8 | 0 | -0.000 [-0.001, +0.000] | equivalent within margin | 7 | 452.6 |
| squared_k1x | rt_win | rotate_slow | 8 | 0.1 | -0.001 [-0.002, -0.000] | equivalent within margin | 10 | 486.5 |
| squared_k1x | rt_win | rotate_fast | 2 | 0 | -0.016 [-0.017, -0.015] | A better (beyond margin) | 12 | 1199.5 |
| squared_k1x | rt_win | rotate_fast | 2 | 0.1 | -0.005 [-0.007, -0.004] | equivalent within margin | 11 | 1258.2 |
| squared_k1x | rt_win | rotate_fast | 4 | 0 | -0.008 [-0.009, -0.007] | equivalent within margin | 12 | 759.6 |
| squared_k1x | rt_win | rotate_fast | 4 | 0.1 | +0.007 [+0.006, +0.009] | equivalent within margin | 0 | 807.9 |
| squared_k1x | rt_win | rotate_fast | 8 | 0 | +0.005 [+0.004, +0.006] | equivalent within margin | 0 | 444.7 |
| squared_k1x | rt_win | rotate_fast | 8 | 0.1 | +0.011 [+0.008, +0.013] | A worse (CI overlaps margin) | 0 | 486.5 |
| squared_k1x | rt_win | eigdrift | 2 | 0 | +0.372 [+0.330, +0.416] | A worse (beyond margin) | 0 | 1199.5 |
| squared_k1x | rt_win | eigdrift | 2 | 0.1 | +0.366 [+0.300, +0.447] | A worse (beyond margin) | 0 | 1258.2 |
| squared_k1x | rt_win | eigdrift | 4 | 0 | +0.329 [+0.298, +0.359] | A worse (beyond margin) | 0 | 759.6 |
| squared_k1x | rt_win | eigdrift | 4 | 0.1 | +0.293 [+0.260, +0.324] | A worse (beyond margin) | 0 | 807.9 |
| squared_k1x | rt_win | eigdrift | 8 | 0 | +0.195 [+0.185, +0.205] | A worse (beyond margin) | 0 | 452.6 |
| squared_k1x | rt_win | eigdrift | 8 | 0.1 | +0.152 [+0.142, +0.163] | A worse (beyond margin) | 0 | 486.5 |
| squared_k1x | rt_win | mixed | 2 | 0 | +0.345 [+0.274, +0.431] | A worse (beyond margin) | 0 | 1199.5 |
| squared_k1x | rt_win | mixed | 2 | 0.1 | +0.245 [+0.153, +0.389] | A worse (beyond margin) | 0 | 1210.5 |
| squared_k1x | rt_win | mixed | 4 | 0 | +0.298 [+0.270, +0.329] | A worse (beyond margin) | 0 | 759.6 |
| squared_k1x | rt_win | mixed | 4 | 0.1 | +0.241 [+0.212, +0.273] | A worse (beyond margin) | 0 | 807.9 |
| squared_k1x | rt_win | mixed | 8 | 0 | +0.185 [+0.167, +0.203] | A worse (beyond margin) | 0 | 444.7 |
| squared_k1x | rt_win | mixed | 8 | 0.1 | +0.131 [+0.113, +0.149] | A worse (beyond margin) | 0 | 486.5 |
| squared_k1x | fq_nlms | abrupt | 2 | 0 | -0.024 [-0.038, -0.011] | A better (beyond margin) | 10 | 4.2 |
| squared_k1x | fq_nlms | abrupt | 2 | 0.1 | -0.034 [-0.047, -0.020] | A better (beyond margin) | 11 | 4.2 |
| squared_k1x | fq_nlms | abrupt | 4 | 0 | +0.005 [-0.005, +0.016] | inconclusive | 5 | 2.6 |
| squared_k1x | fq_nlms | abrupt | 4 | 0.1 | -0.007 [-0.015, +0.002] | inconclusive | 9 | 2.6 |
| squared_k1x | fq_nlms | abrupt | 8 | 0 | +0.025 [+0.018, +0.033] | A worse (beyond margin) | 0 | 1.5 |
| squared_k1x | fq_nlms | abrupt | 8 | 0.1 | +0.028 [+0.022, +0.033] | A worse (beyond margin) | 0 | 1.5 |
| squared_k1x | fq_nlms | rotate_slow | 2 | 0 | -0.012 [-0.013, -0.011] | A better (beyond margin) | 12 | 4.2 |
| squared_k1x | fq_nlms | rotate_slow | 2 | 0.1 | -0.022 [-0.023, -0.021] | A better (beyond margin) | 12 | 4.2 |
| squared_k1x | fq_nlms | rotate_slow | 4 | 0 | -0.010 [-0.010, -0.009] | A better (CI overlaps margin) | 12 | 2.6 |
| squared_k1x | fq_nlms | rotate_slow | 4 | 0.1 | -0.010 [-0.011, -0.009] | A better (CI overlaps margin) | 12 | 2.6 |
| squared_k1x | fq_nlms | rotate_slow | 8 | 0 | -0.005 [-0.006, -0.004] | equivalent within margin | 12 | 1.5 |
| squared_k1x | fq_nlms | rotate_slow | 8 | 0.1 | -0.006 [-0.008, -0.005] | equivalent within margin | 12 | 1.5 |
| squared_k1x | fq_nlms | rotate_fast | 2 | 0 | -0.048 [-0.050, -0.046] | A better (beyond margin) | 12 | 4.2 |
| squared_k1x | fq_nlms | rotate_fast | 2 | 0.1 | -0.051 [-0.053, -0.050] | A better (beyond margin) | 12 | 4.2 |
| squared_k1x | fq_nlms | rotate_fast | 4 | 0 | -0.038 [-0.041, -0.035] | A better (beyond margin) | 12 | 2.6 |
| squared_k1x | fq_nlms | rotate_fast | 4 | 0.1 | -0.032 [-0.034, -0.030] | A better (beyond margin) | 12 | 2.6 |
| squared_k1x | fq_nlms | rotate_fast | 8 | 0 | -0.022 [-0.024, -0.019] | A better (beyond margin) | 12 | 1.5 |
| squared_k1x | fq_nlms | rotate_fast | 8 | 0.1 | -0.021 [-0.024, -0.018] | A better (beyond margin) | 12 | 1.5 |
| squared_k1x | fq_nlms | eigdrift | 2 | 0 | +0.352 [+0.309, +0.396] | A worse (beyond margin) | 0 | 4.2 |
| squared_k1x | fq_nlms | eigdrift | 2 | 0.1 | +0.336 [+0.272, +0.417] | A worse (beyond margin) | 0 | 4.2 |
| squared_k1x | fq_nlms | eigdrift | 4 | 0 | +0.320 [+0.290, +0.350] | A worse (beyond margin) | 0 | 2.6 |
| squared_k1x | fq_nlms | eigdrift | 4 | 0.1 | +0.265 [+0.232, +0.296] | A worse (beyond margin) | 0 | 2.6 |
| squared_k1x | fq_nlms | eigdrift | 8 | 0 | +0.193 [+0.185, +0.202] | A worse (beyond margin) | 0 | 1.5 |
| squared_k1x | fq_nlms | eigdrift | 8 | 0.1 | +0.138 [+0.129, +0.148] | A worse (beyond margin) | 0 | 1.5 |
| squared_k1x | fq_nlms | mixed | 2 | 0 | +0.307 [+0.235, +0.395] | A worse (beyond margin) | 0 | 4.2 |
| squared_k1x | fq_nlms | mixed | 2 | 0.1 | +0.181 [+0.089, +0.328] | A worse (beyond margin) | 0 | 4.2 |
| squared_k1x | fq_nlms | mixed | 4 | 0 | +0.265 [+0.236, +0.296] | A worse (beyond margin) | 0 | 2.6 |
| squared_k1x | fq_nlms | mixed | 4 | 0.1 | +0.204 [+0.175, +0.235] | A worse (beyond margin) | 0 | 2.6 |
| squared_k1x | fq_nlms | mixed | 8 | 0 | +0.160 [+0.141, +0.178] | A worse (beyond margin) | 0 | 1.5 |
| squared_k1x | fq_nlms | mixed | 8 | 0.1 | +0.103 [+0.085, +0.121] | A worse (beyond margin) | 0 | 1.5 |
| tworate | squared_k1x | abrupt | 2 | 0 | -0.036 [-0.050, -0.023] | A better (beyond margin) | 11 | 1.0 |
| tworate | squared_k1x | abrupt | 2 | 0.1 | -0.021 [-0.034, -0.010] | A better (CI overlaps margin) | 10 | 1.0 |
| tworate | squared_k1x | abrupt | 4 | 0 | -0.034 [-0.043, -0.027] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | abrupt | 4 | 0.1 | -0.025 [-0.035, -0.016] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | abrupt | 8 | 0 | -0.013 [-0.016, -0.010] | A better (CI overlaps margin) | 12 | 1.0 |
| tworate | squared_k1x | abrupt | 8 | 0.1 | -0.020 [-0.024, -0.016] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | rotate_slow | 2 | 0 | -0.001 [-0.001, -0.001] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_slow | 2 | 0.1 | +0.004 [+0.003, +0.004] | equivalent within margin | 0 | 1.0 |
| tworate | squared_k1x | rotate_slow | 4 | 0 | -0.001 [-0.001, -0.001] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_slow | 4 | 0.1 | -0.000 [-0.001, -0.000] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_slow | 8 | 0 | -0.001 [-0.001, -0.001] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_slow | 8 | 0.1 | +0.002 [+0.002, +0.002] | equivalent within margin | 0 | 1.0 |
| tworate | squared_k1x | rotate_fast | 2 | 0 | -0.003 [-0.003, -0.003] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_fast | 2 | 0.1 | -0.003 [-0.003, -0.003] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_fast | 4 | 0 | -0.004 [-0.004, -0.004] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_fast | 4 | 0.1 | -0.006 [-0.008, -0.003] | equivalent within margin | 11 | 1.0 |
| tworate | squared_k1x | rotate_fast | 8 | 0 | -0.005 [-0.005, -0.004] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | rotate_fast | 8 | 0.1 | -0.001 [-0.002, -0.001] | equivalent within margin | 12 | 1.0 |
| tworate | squared_k1x | eigdrift | 2 | 0 | -0.392 [-0.433, -0.353] | A better (beyond margin) | 12 | 1.4 |
| tworate | squared_k1x | eigdrift | 2 | 0.1 | -0.387 [-0.470, -0.322] | A better (beyond margin) | 12 | 1.4 |
| tworate | squared_k1x | eigdrift | 4 | 0 | -0.333 [-0.363, -0.302] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | eigdrift | 4 | 0.1 | -0.280 [-0.313, -0.249] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | eigdrift | 8 | 0 | -0.190 [-0.201, -0.179] | A better (beyond margin) | 12 | 1.7 |
| tworate | squared_k1x | eigdrift | 8 | 0.1 | -0.130 [-0.143, -0.118] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | mixed | 2 | 0 | -0.274 [-0.392, -0.138] | A better (beyond margin) | 11 | 1.0 |
| tworate | squared_k1x | mixed | 2 | 0.1 | -0.182 [-0.273, -0.124] | A better (beyond margin) | 12 | 1.0 |
| tworate | squared_k1x | mixed | 4 | 0 | -0.191 [-0.234, -0.141] | A better (beyond margin) | 11 | 1.0 |
| tworate | squared_k1x | mixed | 4 | 0.1 | -0.125 [-0.172, -0.067] | A better (beyond margin) | 11 | 1.0 |
| tworate | squared_k1x | mixed | 8 | 0 | -0.014 [-0.019, -0.007] | A better (CI overlaps margin) | 10 | 1.0 |
| tworate | squared_k1x | mixed | 8 | 0.1 | +0.004 [+0.003, +0.005] | equivalent within margin | 0 | 1.0 |
| tworate | rls_trunc | abrupt | 2 | 0 | -0.007 [-0.013, -0.000] | A better (CI overlaps margin) | 9 | 341.3 |
| tworate | rls_trunc | abrupt | 2 | 0.1 | +0.006 [-0.000, +0.012] | inconclusive | 4 | 341.3 |
| tworate | rls_trunc | abrupt | 4 | 0 | +0.007 [+0.001, +0.012] | A worse (CI overlaps margin) | 4 | 214.8 |
| tworate | rls_trunc | abrupt | 4 | 0.1 | +0.015 [+0.009, +0.020] | A worse (CI overlaps margin) | 1 | 214.8 |
| tworate | rls_trunc | abrupt | 8 | 0 | +0.038 [+0.030, +0.046] | A worse (beyond margin) | 0 | 123.4 |
| tworate | rls_trunc | abrupt | 8 | 0.1 | +0.046 [+0.040, +0.052] | A worse (beyond margin) | 0 | 123.4 |
| tworate | rls_trunc | rotate_slow | 2 | 0 | -0.004 [-0.005, -0.004] | equivalent within margin | 12 | 341.3 |
| tworate | rls_trunc | rotate_slow | 2 | 0.1 | +0.009 [+0.007, +0.011] | A worse (CI overlaps margin) | 0 | 341.3 |
| tworate | rls_trunc | rotate_slow | 4 | 0 | -0.002 [-0.002, -0.002] | equivalent within margin | 12 | 214.8 |
| tworate | rls_trunc | rotate_slow | 4 | 0.1 | +0.009 [+0.008, +0.011] | A worse (CI overlaps margin) | 0 | 214.8 |
| tworate | rls_trunc | rotate_slow | 8 | 0 | +0.002 [+0.001, +0.002] | equivalent within margin | 0 | 123.4 |
| tworate | rls_trunc | rotate_slow | 8 | 0.1 | +0.012 [+0.010, +0.013] | A worse (beyond margin) | 0 | 123.4 |
| tworate | rls_trunc | rotate_fast | 2 | 0 | -0.016 [-0.017, -0.015] | A better (beyond margin) | 12 | 341.3 |
| tworate | rls_trunc | rotate_fast | 2 | 0.1 | -0.001 [-0.003, -0.000] | equivalent within margin | 8 | 341.3 |
| tworate | rls_trunc | rotate_fast | 4 | 0 | -0.009 [-0.010, -0.008] | equivalent within margin | 12 | 214.8 |
| tworate | rls_trunc | rotate_fast | 4 | 0.1 | +0.004 [+0.003, +0.005] | equivalent within margin | 0 | 214.8 |
| tworate | rls_trunc | rotate_fast | 8 | 0 | +0.006 [+0.005, +0.007] | equivalent within margin | 0 | 123.4 |
| tworate | rls_trunc | rotate_fast | 8 | 0.1 | +0.009 [+0.006, +0.011] | A worse (CI overlaps margin) | 0 | 123.4 |
| tworate | rls_trunc | eigdrift | 2 | 0 | -0.018 [-0.023, -0.013] | A better (beyond margin) | 12 | 489.0 |
| tworate | rls_trunc | eigdrift | 2 | 0.1 | -0.022 [-0.031, -0.012] | A better (beyond margin) | 11 | 489.0 |
| tworate | rls_trunc | eigdrift | 4 | 0 | -0.000 [-0.002, +0.002] | equivalent within margin | 7 | 214.8 |
| tworate | rls_trunc | eigdrift | 4 | 0.1 | +0.013 [+0.006, +0.020] | A worse (CI overlaps margin) | 2 | 214.8 |
| tworate | rls_trunc | eigdrift | 8 | 0 | +0.010 [+0.007, +0.012] | A worse (CI overlaps margin) | 1 | 214.0 |
| tworate | rls_trunc | eigdrift | 8 | 0.1 | +0.022 [+0.014, +0.033] | A worse (beyond margin) | 0 | 123.4 |
| tworate | rls_trunc | mixed | 2 | 0 | +0.074 [+0.016, +0.176] | A worse (beyond margin) | 0 | 341.3 |
| tworate | rls_trunc | mixed | 2 | 0.1 | +0.067 [+0.030, +0.135] | A worse (beyond margin) | 0 | 341.3 |
| tworate | rls_trunc | mixed | 4 | 0 | +0.111 [+0.087, +0.143] | A worse (beyond margin) | 0 | 214.8 |
| tworate | rls_trunc | mixed | 4 | 0.1 | +0.126 [+0.101, +0.167] | A worse (beyond margin) | 0 | 214.8 |
| tworate | rls_trunc | mixed | 8 | 0 | +0.177 [+0.157, +0.197] | A worse (beyond margin) | 0 | 123.4 |
| tworate | rls_trunc | mixed | 8 | 0.1 | +0.134 [+0.116, +0.152] | A worse (beyond margin) | 0 | 123.4 |
| tworate | rt_win | abrupt | 2 | 0 | -0.009 [-0.017, -0.002] | A better (CI overlaps margin) | 10 | 1190.0 |
| tworate | rt_win | abrupt | 2 | 0.1 | +0.001 [-0.006, +0.008] | equivalent within margin | 6 | 1201.0 |
| tworate | rt_win | abrupt | 4 | 0 | +0.005 [-0.002, +0.011] | inconclusive | 4 | 755.9 |
| tworate | rt_win | abrupt | 4 | 0.1 | +0.003 [-0.002, +0.008] | equivalent within margin | 4 | 764.9 |
| tworate | rt_win | abrupt | 8 | 0 | +0.025 [+0.018, +0.032] | A worse (beyond margin) | 0 | 451.3 |
| tworate | rt_win | abrupt | 8 | 0.1 | +0.019 [+0.014, +0.025] | A worse (beyond margin) | 1 | 451.3 |
| tworate | rt_win | rotate_slow | 2 | 0 | -0.007 [-0.007, -0.006] | equivalent within margin | 12 | 1201.0 |
| tworate | rt_win | rotate_slow | 2 | 0.1 | +0.009 [+0.007, +0.011] | A worse (CI overlaps margin) | 0 | 1248.2 |
| tworate | rt_win | rotate_slow | 4 | 0 | -0.005 [-0.005, -0.004] | equivalent within margin | 12 | 764.9 |
| tworate | rt_win | rotate_slow | 4 | 0.1 | +0.007 [+0.007, +0.008] | equivalent within margin | 0 | 803.9 |
| tworate | rt_win | rotate_slow | 8 | 0 | -0.001 [-0.002, -0.001] | equivalent within margin | 11 | 451.3 |
| tworate | rt_win | rotate_slow | 8 | 0.1 | +0.001 [+0.000, +0.002] | equivalent within margin | 2 | 485.1 |
| tworate | rt_win | rotate_fast | 2 | 0 | -0.019 [-0.020, -0.018] | A better (beyond margin) | 12 | 1190.0 |
| tworate | rt_win | rotate_fast | 2 | 0.1 | -0.008 [-0.010, -0.007] | equivalent within margin | 12 | 1248.2 |
| tworate | rt_win | rotate_fast | 4 | 0 | -0.013 [-0.014, -0.011] | A better (beyond margin) | 12 | 755.9 |
| tworate | rt_win | rotate_fast | 4 | 0.1 | +0.002 [-0.001, +0.005] | equivalent within margin | 5 | 803.9 |
| tworate | rt_win | rotate_fast | 8 | 0 | +0.000 [-0.001, +0.002] | equivalent within margin | 6 | 443.4 |
| tworate | rt_win | rotate_fast | 8 | 0.1 | +0.009 [+0.007, +0.012] | A worse (CI overlaps margin) | 0 | 485.1 |
| tworate | rt_win | eigdrift | 2 | 0 | -0.020 [-0.025, -0.015] | A better (beyond margin) | 12 | 1704.8 |
| tworate | rt_win | eigdrift | 2 | 0.1 | -0.021 [-0.031, -0.011] | A better (beyond margin) | 10 | 1788.2 |
| tworate | rt_win | eigdrift | 4 | 0 | -0.004 [-0.006, -0.001] | equivalent within margin | 9 | 755.9 |
| tworate | rt_win | eigdrift | 4 | 0.1 | +0.013 [+0.005, +0.020] | A worse (CI overlaps margin) | 2 | 803.9 |
| tworate | rt_win | eigdrift | 8 | 0 | +0.005 [+0.002, +0.008] | equivalent within margin | 2 | 782.2 |
| tworate | rt_win | eigdrift | 8 | 0.1 | +0.022 [+0.014, +0.032] | A worse (beyond margin) | 0 | 485.1 |
| tworate | rt_win | mixed | 2 | 0 | +0.072 [+0.014, +0.173] | A worse (beyond margin) | 0 | 1190.0 |
| tworate | rt_win | mixed | 2 | 0.1 | +0.063 [+0.028, +0.130] | A worse (beyond margin) | 0 | 1201.0 |
| tworate | rt_win | mixed | 4 | 0 | +0.107 [+0.084, +0.140] | A worse (beyond margin) | 0 | 755.9 |
| tworate | rt_win | mixed | 4 | 0.1 | +0.116 [+0.091, +0.158] | A worse (beyond margin) | 0 | 803.9 |
| tworate | rt_win | mixed | 8 | 0 | +0.171 [+0.151, +0.192] | A worse (beyond margin) | 0 | 443.4 |
| tworate | rt_win | mixed | 8 | 0.1 | +0.135 [+0.117, +0.153] | A worse (beyond margin) | 0 | 485.1 |
| tworate | fq_nlms | abrupt | 2 | 0 | -0.061 [-0.066, -0.055] | A better (beyond margin) | 12 | 4.1 |
| tworate | fq_nlms | abrupt | 2 | 0.1 | -0.055 [-0.062, -0.048] | A better (beyond margin) | 12 | 4.1 |
| tworate | fq_nlms | abrupt | 4 | 0 | -0.029 [-0.036, -0.023] | A better (beyond margin) | 12 | 2.6 |
| tworate | fq_nlms | abrupt | 4 | 0.1 | -0.032 [-0.036, -0.027] | A better (beyond margin) | 12 | 2.6 |
| tworate | fq_nlms | abrupt | 8 | 0 | +0.013 [+0.006, +0.019] | A worse (CI overlaps margin) | 1 | 1.5 |
| tworate | fq_nlms | abrupt | 8 | 0.1 | +0.007 [+0.003, +0.012] | A worse (CI overlaps margin) | 3 | 1.5 |
| tworate | fq_nlms | rotate_slow | 2 | 0 | -0.013 [-0.014, -0.012] | A better (beyond margin) | 12 | 4.1 |
| tworate | fq_nlms | rotate_slow | 2 | 0.1 | -0.018 [-0.019, -0.018] | A better (beyond margin) | 12 | 4.1 |
| tworate | fq_nlms | rotate_slow | 4 | 0 | -0.011 [-0.011, -0.010] | A better (beyond margin) | 12 | 2.6 |
| tworate | fq_nlms | rotate_slow | 4 | 0.1 | -0.010 [-0.011, -0.009] | A better (CI overlaps margin) | 12 | 2.6 |
| tworate | fq_nlms | rotate_slow | 8 | 0 | -0.006 [-0.007, -0.005] | equivalent within margin | 12 | 1.5 |
| tworate | fq_nlms | rotate_slow | 8 | 0.1 | -0.004 [-0.005, -0.002] | equivalent within margin | 11 | 1.5 |
| tworate | fq_nlms | rotate_fast | 2 | 0 | -0.051 [-0.053, -0.049] | A better (beyond margin) | 12 | 4.1 |
| tworate | fq_nlms | rotate_fast | 2 | 0.1 | -0.054 [-0.056, -0.052] | A better (beyond margin) | 12 | 4.1 |
| tworate | fq_nlms | rotate_fast | 4 | 0 | -0.042 [-0.045, -0.039] | A better (beyond margin) | 12 | 2.6 |
| tworate | fq_nlms | rotate_fast | 4 | 0.1 | -0.037 [-0.041, -0.034] | A better (beyond margin) | 12 | 2.6 |
| tworate | fq_nlms | rotate_fast | 8 | 0 | -0.026 [-0.029, -0.023] | A better (beyond margin) | 12 | 1.5 |
| tworate | fq_nlms | rotate_fast | 8 | 0.1 | -0.023 [-0.026, -0.019] | A better (beyond margin) | 12 | 1.5 |
| tworate | fq_nlms | eigdrift | 2 | 0 | -0.040 [-0.048, -0.032] | A better (beyond margin) | 12 | 5.9 |
| tworate | fq_nlms | eigdrift | 2 | 0.1 | -0.051 [-0.057, -0.044] | A better (beyond margin) | 12 | 5.9 |
| tworate | fq_nlms | eigdrift | 4 | 0 | -0.012 [-0.016, -0.008] | A better (CI overlaps margin) | 12 | 2.6 |
| tworate | fq_nlms | eigdrift | 4 | 0.1 | -0.016 [-0.023, -0.008] | A better (CI overlaps margin) | 9 | 2.6 |
| tworate | fq_nlms | eigdrift | 8 | 0 | +0.003 [+0.000, +0.006] | equivalent within margin | 3 | 2.6 |
| tworate | fq_nlms | eigdrift | 8 | 0.1 | +0.008 [+0.001, +0.017] | A worse (CI overlaps margin) | 4 | 1.5 |
| tworate | fq_nlms | mixed | 2 | 0 | +0.033 [-0.024, +0.136] | inconclusive | 8 | 4.1 |
| tworate | fq_nlms | mixed | 2 | 0.1 | -0.001 [-0.036, +0.067] | inconclusive | 11 | 4.1 |
| tworate | fq_nlms | mixed | 4 | 0 | +0.074 [+0.052, +0.106] | A worse (beyond margin) | 0 | 2.6 |
| tworate | fq_nlms | mixed | 4 | 0.1 | +0.079 [+0.054, +0.118] | A worse (beyond margin) | 0 | 2.6 |
| tworate | fq_nlms | mixed | 8 | 0 | +0.146 [+0.125, +0.167] | A worse (beyond margin) | 0 | 1.5 |
| tworate | fq_nlms | mixed | 8 | 0.1 | +0.106 [+0.087, +0.125] | A worse (beyond margin) | 0 | 1.5 |
| frozen | tworate | abrupt | 2 | 0 | +0.686 [+0.680, +0.692] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | abrupt | 2 | 0.1 | +0.652 [+0.646, +0.659] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | abrupt | 4 | 0 | +0.663 [+0.655, +0.671] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | abrupt | 4 | 0.1 | +0.637 [+0.629, +0.645] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | abrupt | 8 | 0 | +0.626 [+0.619, +0.634] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | abrupt | 8 | 0.1 | +0.603 [+0.596, +0.609] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | rotate_slow | 2 | 0 | +0.562 [+0.521, +0.601] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | rotate_slow | 2 | 0.1 | +0.515 [+0.476, +0.552] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | rotate_slow | 4 | 0 | +0.567 [+0.551, +0.583] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | rotate_slow | 4 | 0.1 | +0.515 [+0.499, +0.531] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | rotate_slow | 8 | 0 | +0.556 [+0.528, +0.583] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | rotate_slow | 8 | 0.1 | +0.502 [+0.474, +0.529] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | rotate_fast | 2 | 0 | +0.899 [+0.892, +0.907] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | rotate_fast | 2 | 0.1 | +0.841 [+0.835, +0.848] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | rotate_fast | 4 | 0 | +0.893 [+0.885, +0.901] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | rotate_fast | 4 | 0.1 | +0.827 [+0.818, +0.835] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | rotate_fast | 8 | 0 | +0.878 [+0.866, +0.888] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | rotate_fast | 8 | 0.1 | +0.812 [+0.801, +0.822] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | eigdrift | 2 | 0 | -0.000 [-0.000, -0.000] | equivalent within margin | 12 | 1.0 |
| frozen | tworate | eigdrift | 2 | 0.1 | -0.000 [-0.001, -0.000] | equivalent within margin | 9 | 1.0 |
| frozen | tworate | eigdrift | 4 | 0 | -0.001 [-0.002, -0.001] | equivalent within margin | 10 | 1.6 |
| frozen | tworate | eigdrift | 4 | 0.1 | -0.007 [-0.011, -0.002] | A better (CI overlaps margin) | 10 | 1.6 |
| frozen | tworate | eigdrift | 8 | 0 | -0.000 [-0.000, -0.000] | equivalent within margin | 12 | 1.0 |
| frozen | tworate | eigdrift | 8 | 0.1 | +0.067 [+0.021, +0.127] | A worse (beyond margin) | 1 | 1.7 |
| frozen | tworate | mixed | 2 | 0 | +0.813 [+0.706, +0.874] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | mixed | 2 | 0.1 | +0.777 [+0.703, +0.818] | A worse (beyond margin) | 0 | 1.4 |
| frozen | tworate | mixed | 4 | 0 | +0.768 [+0.737, +0.790] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | mixed | 4 | 0.1 | +0.701 [+0.662, +0.726] | A worse (beyond margin) | 0 | 1.6 |
| frozen | tworate | mixed | 8 | 0 | +0.693 [+0.669, +0.717] | A worse (beyond margin) | 0 | 1.7 |
| frozen | tworate | mixed | 8 | 0.1 | +0.673 [+0.651, +0.695] | A worse (beyond margin) | 0 | 1.7 |
| frozen | rls_trunc | abrupt | 2 | 0 | +0.679 [+0.672, +0.686] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | abrupt | 2 | 0.1 | +0.658 [+0.652, +0.664] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | abrupt | 4 | 0 | +0.670 [+0.662, +0.678] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | abrupt | 4 | 0.1 | +0.651 [+0.644, +0.658] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | abrupt | 8 | 0 | +0.664 [+0.656, +0.673] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | abrupt | 8 | 0.1 | +0.649 [+0.642, +0.655] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | rotate_slow | 2 | 0 | +0.558 [+0.518, +0.596] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | rotate_slow | 2 | 0.1 | +0.524 [+0.483, +0.562] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | rotate_slow | 4 | 0 | +0.565 [+0.549, +0.581] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | rotate_slow | 4 | 0.1 | +0.525 [+0.510, +0.539] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | rotate_slow | 8 | 0 | +0.557 [+0.530, +0.584] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | rotate_slow | 8 | 0.1 | +0.513 [+0.487, +0.538] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | rotate_fast | 2 | 0 | +0.883 [+0.876, +0.890] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | rotate_fast | 2 | 0.1 | +0.840 [+0.833, +0.847] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | rotate_fast | 4 | 0 | +0.884 [+0.877, +0.891] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | rotate_fast | 4 | 0.1 | +0.831 [+0.823, +0.838] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | rotate_fast | 8 | 0 | +0.884 [+0.873, +0.893] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | rotate_fast | 8 | 0.1 | +0.821 [+0.811, +0.829] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | eigdrift | 2 | 0 | -0.018 [-0.023, -0.013] | A better (beyond margin) | 12 | 489.8 |
| frozen | rls_trunc | eigdrift | 2 | 0.1 | -0.022 [-0.032, -0.012] | A better (beyond margin) | 11 | 489.8 |
| frozen | rls_trunc | eigdrift | 4 | 0 | -0.002 [-0.004, +0.000] | equivalent within margin | 8 | 343.0 |
| frozen | rls_trunc | eigdrift | 4 | 0.1 | +0.006 [+0.002, +0.010] | A worse (CI overlaps margin) | 3 | 343.0 |
| frozen | rls_trunc | eigdrift | 8 | 0 | +0.009 [+0.007, +0.012] | A worse (CI overlaps margin) | 1 | 214.6 |
| frozen | rls_trunc | eigdrift | 8 | 0.1 | +0.089 [+0.036, +0.160] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | mixed | 2 | 0 | +0.887 [+0.879, +0.896] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | mixed | 2 | 0.1 | +0.843 [+0.835, +0.852] | A worse (beyond margin) | 0 | 489.8 |
| frozen | rls_trunc | mixed | 4 | 0 | +0.879 [+0.874, +0.885] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | mixed | 4 | 0.1 | +0.827 [+0.822, +0.833] | A worse (beyond margin) | 0 | 343.0 |
| frozen | rls_trunc | mixed | 8 | 0 | +0.870 [+0.861, +0.878] | A worse (beyond margin) | 0 | 214.6 |
| frozen | rls_trunc | mixed | 8 | 0.1 | +0.807 [+0.799, +0.814] | A worse (beyond margin) | 0 | 214.6 |
| frozen | fq_nlms | abrupt | 2 | 0 | +0.625 [+0.619, +0.631] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | abrupt | 2 | 0.1 | +0.597 [+0.591, +0.602] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | abrupt | 4 | 0 | +0.634 [+0.628, +0.639] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | abrupt | 4 | 0.1 | +0.605 [+0.599, +0.611] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | abrupt | 8 | 0 | +0.639 [+0.634, +0.645] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | abrupt | 8 | 0.1 | +0.610 [+0.605, +0.616] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | rotate_slow | 2 | 0 | +0.549 [+0.510, +0.587] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | rotate_slow | 2 | 0.1 | +0.497 [+0.459, +0.533] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | rotate_slow | 4 | 0 | +0.556 [+0.541, +0.571] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | rotate_slow | 4 | 0.1 | +0.505 [+0.490, +0.520] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | rotate_slow | 8 | 0 | +0.550 [+0.523, +0.576] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | rotate_slow | 8 | 0.1 | +0.498 [+0.472, +0.524] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | rotate_fast | 2 | 0 | +0.848 [+0.842, +0.855] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | rotate_fast | 2 | 0.1 | +0.787 [+0.781, +0.793] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | rotate_fast | 4 | 0 | +0.851 [+0.845, +0.857] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | rotate_fast | 4 | 0.1 | +0.789 [+0.783, +0.795] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | rotate_fast | 8 | 0 | +0.852 [+0.842, +0.859] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | rotate_fast | 8 | 0.1 | +0.790 [+0.780, +0.798] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | eigdrift | 2 | 0 | -0.040 [-0.048, -0.032] | A better (beyond margin) | 12 | 5.9 |
| frozen | fq_nlms | eigdrift | 2 | 0.1 | -0.051 [-0.057, -0.044] | A better (beyond margin) | 12 | 5.9 |
| frozen | fq_nlms | eigdrift | 4 | 0 | -0.014 [-0.017, -0.010] | A better (beyond margin) | 12 | 4.2 |
| frozen | fq_nlms | eigdrift | 4 | 0.1 | -0.022 [-0.026, -0.018] | A better (beyond margin) | 12 | 4.2 |
| frozen | fq_nlms | eigdrift | 8 | 0 | +0.003 [+0.000, +0.006] | equivalent within margin | 3 | 2.6 |
| frozen | fq_nlms | eigdrift | 8 | 0.1 | +0.075 [+0.022, +0.143] | A worse (beyond margin) | 1 | 2.6 |
| frozen | fq_nlms | mixed | 2 | 0 | +0.847 [+0.839, +0.855] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | mixed | 2 | 0.1 | +0.776 [+0.767, +0.785] | A worse (beyond margin) | 0 | 5.9 |
| frozen | fq_nlms | mixed | 4 | 0 | +0.842 [+0.837, +0.848] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | mixed | 4 | 0.1 | +0.780 [+0.775, +0.785] | A worse (beyond margin) | 0 | 4.2 |
| frozen | fq_nlms | mixed | 8 | 0 | +0.839 [+0.831, +0.846] | A worse (beyond margin) | 0 | 2.6 |
| frozen | fq_nlms | mixed | 8 | 0.1 | +0.779 [+0.773, +0.785] | A worse (beyond margin) | 0 | 2.6 |

## Two-rate trade-off vs P (mean clean nRMSE; ops/update amortised). Single-step = main variant; * = paired CI upper bound within +0.01 of squared NLMS

| scenario | rank | noise | variant | P=1 | P=4 | P=16 | P=64 | P=256 | squared NLMS | fq-NLMS | frozen |
|---|---|---|---|---|---|---|---|---|---|---|---|
| abrupt | 2 | 0 | single-step (main) | 0.200 (254)* | 0.452 (196) | 0.751 (182) | 0.864 (178) | 0.885 (177) | 0.236 (252) | 0.260 | 0.885 |
| abrupt | 2 | 0 | accumulated block-sum | - | 0.200 (269) | 0.223 (257) | 0.307 (254) | 0.512 (253) | 0.236 (252) | 0.260 | 0.885 |
| abrupt | 2 | 0 | accumulated block-mean | - | 0.258 (269) | 0.479 (257) | 0.793 (254) | 0.879 (253) | 0.236 (252) | 0.260 | 0.885 |
| abrupt | 2 | 0.1 | single-step (main) | 0.234 (254)* | 0.479 (196) | 0.758 (182) | 0.866 (178) | 0.885 (177) | 0.255 (252) | 0.289 | 0.886 |
| abrupt | 2 | 0.1 | accumulated block-sum | - | 0.221 (269) | 0.242 (257) | 0.314 (254) | 0.555 (253) | 0.255 (252) | 0.289 | 0.886 |
| abrupt | 2 | 0.1 | accumulated block-mean | - | 0.264 (269) | 0.478 (257) | 0.794 (254) | 0.879 (253) | 0.255 (252) | 0.289 | 0.886 |
| abrupt | 4 | 0 | single-step (main) | 0.230 (404)* | 0.519 (291) | 0.797 (262) | 0.872 (255) | 0.886 (254) | 0.264 (402) | 0.259 | 0.893 |
| abrupt | 4 | 0 | accumulated block-sum | - | 0.233 (435) | 0.256 (411) | 0.364 (405) | 0.520 (404) | 0.264 (402) | 0.259 | 0.893 |
| abrupt | 4 | 0 | accumulated block-mean | - | 0.303 (435) | 0.559 (411) | 0.828 (405) | 0.886 (404) | 0.264 (402) | 0.259 | 0.893 |
| abrupt | 4 | 0.1 | single-step (main) | 0.256 (404)* | 0.539 (291) | 0.790 (262) | 0.871 (255) | 0.886 (254) | 0.281 (402) | 0.288 | 0.893 |
| abrupt | 4 | 0.1 | accumulated block-sum | - | 0.261 (435) | 0.280 (411) | 0.367 (405) | 0.605 (404) | 0.281 (402) | 0.288 | 0.893 |
| abrupt | 4 | 0.1 | accumulated block-mean | - | 0.310 (435) | 0.560 (411) | 0.828 (405) | 0.886 (404) | 0.281 (402) | 0.288 | 0.893 |
| abrupt | 8 | 0 | single-step (main) | 0.271 (704)* | 0.540 (480) | 0.791 (424) | 0.867 (410) | 0.890 (406) | 0.283 (702) | 0.258 | 0.897 |
| abrupt | 8 | 0 | accumulated block-sum | - | 0.272 (767) | 0.290 (719) | 0.408 (707) | 0.525 (704) | 0.283 (702) | 0.258 | 0.897 |
| abrupt | 8 | 0 | accumulated block-mean | - | 0.356 (767) | 0.605 (719) | 0.822 (707) | 0.886 (704) | 0.283 (702) | 0.258 | 0.897 |
| abrupt | 8 | 0.1 | single-step (main) | 0.294 (704)* | 0.559 (480) | 0.797 (424) | 0.870 (410) | 0.891 (406) | 0.314 (702) | 0.287 | 0.897 |
| abrupt | 8 | 0.1 | accumulated block-sum | - | 0.297 (767) | 0.318 (719) | 0.412 (707) | 0.532 (704) | 0.314 (702) | 0.287 | 0.897 |
| abrupt | 8 | 0.1 | accumulated block-mean | - | 0.362 (767) | 0.607 (719) | 0.823 (707) | 0.886 (704) | 0.314 (702) | 0.287 | 0.897 |
| rotate_slow | 2 | 0 | single-step (main) | 0.004 (254)* | 0.015 (196) | 0.055 (182) | 0.189 (178) | 0.406 (177) | 0.005 (252) | 0.017 | 0.566 |
| rotate_slow | 2 | 0 | accumulated block-sum | - | 0.005 (269) | 0.005 (257) | 0.013 (254) | 0.025 (253) | 0.005 (252) | 0.017 | 0.566 |
| rotate_slow | 2 | 0 | accumulated block-mean | - | 0.010 (269) | 0.039 (257) | 0.139 (254) | 0.356 (253) | 0.005 (252) | 0.017 | 0.566 |
| rotate_slow | 2 | 0.1 | single-step (main) | 0.051 (254)* | 0.072 (196) | 0.122 (182) | 0.232 (178) | 0.409 (177) | 0.047 (252) | 0.069 | 0.566 |
| rotate_slow | 2 | 0.1 | accumulated block-sum | - | 0.051 (269) | 0.051 (257) | 0.051 (254) | 0.053 (253) | 0.047 (252) | 0.069 | 0.566 |
| rotate_slow | 2 | 0.1 | accumulated block-mean | - | 0.047 (269) | 0.052 (257) | 0.141 (254) | 0.356 (253) | 0.047 (252) | 0.069 | 0.566 |
| rotate_slow | 4 | 0 | single-step (main) | 0.006 (404)* | 0.025 (291) | 0.094 (262) | 0.261 (255) | 0.468 (254) | 0.008 (402) | 0.017 | 0.573 |
| rotate_slow | 4 | 0 | accumulated block-sum | - | 0.008 (435) | 0.008 (411) | 0.021 (405) | 0.025 (404) | 0.008 (402) | 0.017 | 0.573 |
| rotate_slow | 4 | 0 | accumulated block-mean | - | 0.017 (435) | 0.061 (411) | 0.203 (405) | 0.422 (404) | 0.008 (402) | 0.017 | 0.573 |
| rotate_slow | 4 | 0.1 | single-step (main) | 0.060 (404)* | 0.091 (291) | 0.157 (262) | 0.301 (255) | 0.476 (254) | 0.060 (402) | 0.070 | 0.575 |
| rotate_slow | 4 | 0.1 | accumulated block-sum | - | 0.060 (435) | 0.060 (411) | 0.064 (405) | 0.070 (404) | 0.060 (402) | 0.070 | 0.575 |
| rotate_slow | 4 | 0.1 | accumulated block-mean | - | 0.058 (435) | 0.071 (411) | 0.204 (405) | 0.423 (404) | 0.060 (402) | 0.070 | 0.575 |
| rotate_slow | 8 | 0 | single-step (main) | 0.011 (704)* | 0.043 (480) | 0.144 (424) | 0.347 (410) | 0.494 (406) | 0.012 (702) | 0.017 | 0.567 |
| rotate_slow | 8 | 0 | accumulated block-sum | - | 0.012 (767) | 0.013 (719) | 0.033 (707) | 0.037 (704) | 0.012 (702) | 0.017 | 0.567 |
| rotate_slow | 8 | 0 | accumulated block-mean | - | 0.027 (767) | 0.092 (719) | 0.269 (707) | 0.460 (704) | 0.012 (702) | 0.017 | 0.567 |
| rotate_slow | 8 | 0.1 | single-step (main) | 0.066 (704)* | 0.106 (480) | 0.196 (424) | 0.367 (410) | 0.500 (406) | 0.063 (702) | 0.070 | 0.567 |
| rotate_slow | 8 | 0.1 | accumulated block-sum | - | 0.066 (767) | 0.066 (719) | 0.069 (707) | 0.092 (704) | 0.063 (702) | 0.070 | 0.567 |
| rotate_slow | 8 | 0.1 | accumulated block-mean | - | 0.065 (767) | 0.100 (719) | 0.271 (707) | 0.461 (704) | 0.063 (702) | 0.070 | 0.567 |
| rotate_fast | 2 | 0 | single-step (main) | 0.015 (254)* | 0.057 (196) | 0.224 (182) | 0.698 (178) | 0.892 (177) | 0.017 (252) | 0.065 | 0.914 |
| rotate_fast | 2 | 0 | accumulated block-sum | - | 0.018 (269) | 0.019 (257) | 0.051 (254) | 0.081 (253) | 0.017 (252) | 0.065 | 0.914 |
| rotate_fast | 2 | 0 | accumulated block-mean | - | 0.040 (269) | 0.148 (257) | 0.493 (254) | 0.862 (253) | 0.017 (252) | 0.065 | 0.914 |
| rotate_fast | 2 | 0.1 | single-step (main) | 0.073 (254)* | 0.126 (196) | 0.261 (182) | 0.706 (178) | 0.893 (177) | 0.076 (252) | 0.127 | 0.914 |
| rotate_fast | 2 | 0.1 | accumulated block-sum | - | 0.073 (269) | 0.074 (257) | 0.078 (254) | 0.135 (253) | 0.076 (252) | 0.127 | 0.914 |
| rotate_fast | 2 | 0.1 | accumulated block-mean | - | 0.072 (269) | 0.152 (257) | 0.493 (254) | 0.862 (253) | 0.076 (252) | 0.127 | 0.914 |
| rotate_fast | 4 | 0 | single-step (main) | 0.025 (404)* | 0.100 (291) | 0.365 (262) | 0.796 (255) | 0.900 (254) | 0.029 (402) | 0.067 | 0.918 |
| rotate_fast | 4 | 0 | accumulated block-sum | - | 0.030 (435) | 0.032 (411) | 0.082 (405) | 0.100 (404) | 0.029 (402) | 0.067 | 0.918 |
| rotate_fast | 4 | 0 | accumulated block-mean | - | 0.066 (435) | 0.233 (411) | 0.649 (405) | 0.886 (404) | 0.029 (402) | 0.067 | 0.918 |
| rotate_fast | 4 | 0.1 | single-step (main) | 0.092 (404)* | 0.162 (291) | 0.391 (262) | 0.801 (255) | 0.903 (254) | 0.097 (402) | 0.129 | 0.918 |
| rotate_fast | 4 | 0.1 | accumulated block-sum | - | 0.098 (435) | 0.099 (411) | 0.102 (405) | 0.136 (404) | 0.097 (402) | 0.129 | 0.918 |
| rotate_fast | 4 | 0.1 | accumulated block-mean | - | 0.091 (435) | 0.235 (411) | 0.649 (405) | 0.886 (404) | 0.097 (402) | 0.129 | 0.918 |
| rotate_fast | 8 | 0 | single-step (main) | 0.045 (704)* | 0.174 (480) | 0.556 (424) | 0.842 (410) | 0.906 (406) | 0.049 (702) | 0.071 | 0.922 |
| rotate_fast | 8 | 0 | accumulated block-sum | - | 0.052 (767) | 0.054 (719) | 0.127 (707) | 0.153 (704) | 0.049 (702) | 0.071 | 0.922 |
| rotate_fast | 8 | 0 | accumulated block-mean | - | 0.109 (767) | 0.356 (719) | 0.739 (707) | 0.890 (704) | 0.049 (702) | 0.071 | 0.922 |
| rotate_fast | 8 | 0.1 | single-step (main) | 0.111 (704)* | 0.232 (480) | 0.574 (424) | 0.855 (410) | 0.907 (406) | 0.112 (702) | 0.134 | 0.923 |
| rotate_fast | 8 | 0.1 | accumulated block-sum | - | 0.132 (767) | 0.141 (719) | 0.147 (707) | 0.175 (704) | 0.112 (702) | 0.134 | 0.923 |
| rotate_fast | 8 | 0.1 | accumulated block-mean | - | 0.126 (767) | 0.358 (719) | 0.741 (707) | 0.891 (704) | 0.112 (702) | 0.134 | 0.923 |
| eigdrift | 2 | 0 | single-step (main) | 0.017 (254)* | 0.017 (196)* | 0.018 (182)* | 0.017 (178)* | 0.017 (177)* | 0.409 (252) | 0.057 | 0.016 |
| eigdrift | 2 | 0 | accumulated block-sum | - | 0.016 (269) | 0.016 (257) | 0.016 (254) | 0.016 (253) | 0.409 (252) | 0.057 | 0.016 |
| eigdrift | 2 | 0 | accumulated block-mean | - | 0.016 (269) | 0.016 (257) | 0.016 (254) | 0.016 (253) | 0.409 (252) | 0.057 | 0.016 |
| eigdrift | 2 | 0.1 | single-step (main) | 0.071 (254)* | 0.069 (196)* | 0.069 (182)* | 0.068 (178)* | 0.067 (177)* | 0.454 (252) | 0.118 | 0.067 |
| eigdrift | 2 | 0.1 | accumulated block-sum | - | 0.066 (269) | 0.066 (257) | 0.066 (254) | 0.066 (253) | 0.454 (252) | 0.118 | 0.067 |
| eigdrift | 2 | 0.1 | accumulated block-mean | - | 0.065 (269) | 0.065 (257) | 0.066 (254) | 0.066 (253) | 0.454 (252) | 0.118 | 0.067 |
| eigdrift | 4 | 0 | single-step (main) | 0.021 (404)* | 0.021 (291)* | 0.020 (262)* | 0.020 (255)* | 0.019 (254)* | 0.353 (402) | 0.033 | 0.019 |
| eigdrift | 4 | 0 | accumulated block-sum | - | 0.021 (435) | 0.021 (411) | 0.021 (405) | 0.021 (404) | 0.353 (402) | 0.033 | 0.019 |
| eigdrift | 4 | 0 | accumulated block-mean | - | 0.021 (435) | 0.021 (411) | 0.019 (405) | 0.019 (404) | 0.353 (402) | 0.033 | 0.019 |
| eigdrift | 4 | 0.1 | single-step (main) | 0.080 (404)* | 0.074 (291)* | 0.075 (262)* | 0.081 (255)* | 0.074 (254)* | 0.360 (402) | 0.096 | 0.073 |
| eigdrift | 4 | 0.1 | accumulated block-sum | - | 0.070 (435) | 0.070 (411) | 0.070 (405) | 0.070 (404) | 0.360 (402) | 0.096 | 0.073 |
| eigdrift | 4 | 0.1 | accumulated block-mean | - | 0.070 (435) | 0.071 (411) | 0.070 (405) | 0.071 (404) | 0.360 (402) | 0.096 | 0.073 |
| eigdrift | 8 | 0 | single-step (main) | 0.036 (704)* | 0.037 (480)* | 0.036 (424)* | 0.035 (410)* | 0.035 (406)* | 0.225 (702) | 0.032 | 0.035 |
| eigdrift | 8 | 0 | accumulated block-sum | - | 0.034 (767) | 0.034 (719) | 0.034 (707) | 0.034 (704) | 0.225 (702) | 0.032 | 0.035 |
| eigdrift | 8 | 0 | accumulated block-mean | - | 0.034 (767) | 0.034 (719) | 0.034 (707) | 0.034 (704) | 0.225 (702) | 0.032 | 0.035 |
| eigdrift | 8 | 0.1 | single-step (main) | 0.102 (704)* | 0.121 (480)* | 0.139 (424)* | 0.164 (410)* | 0.168 (406)* | 0.232 (702) | 0.094 | 0.169 |
| eigdrift | 8 | 0.1 | accumulated block-sum | - | 0.102 (767) | 0.102 (719) | 0.102 (707) | 0.103 (704) | 0.232 (702) | 0.094 | 0.169 |
| eigdrift | 8 | 0.1 | accumulated block-mean | - | 0.102 (767) | 0.102 (719) | 0.117 (707) | 0.149 (704) | 0.232 (702) | 0.094 | 0.169 |
| mixed | 2 | 0 | single-step (main) | 0.115 (254)* | 0.115 (196)* | 0.308 (182)* | 0.738 (178) | 0.899 (177) | 0.389 (252) | 0.082 | 0.929 |
| mixed | 2 | 0 | accumulated block-sum | - | 0.111 (269) | 0.111 (257) | 0.113 (254) | 0.184 (253) | 0.389 (252) | 0.082 | 0.929 |
| mixed | 2 | 0 | accumulated block-mean | - | 0.126 (269) | 0.182 (257) | 0.548 (254) | 0.883 (253) | 0.389 (252) | 0.082 | 0.929 |
| mixed | 2 | 0.1 | single-step (main) | 0.152 (254)* | 0.174 (196)* | 0.334 (182) | 0.744 (178) | 0.900 (177) | 0.334 (252) | 0.153 | 0.929 |
| mixed | 2 | 0.1 | accumulated block-sum | - | 0.152 (269) | 0.153 (257) | 0.156 (254) | 0.215 (253) | 0.334 (252) | 0.153 | 0.929 |
| mixed | 2 | 0.1 | accumulated block-mean | - | 0.157 (269) | 0.191 (257) | 0.549 (254) | 0.883 (253) | 0.334 (252) | 0.153 | 0.929 |
| mixed | 4 | 0 | single-step (main) | 0.154 (404)* | 0.209 (291)* | 0.485 (262) | 0.803 (255) | 0.897 (254) | 0.344 (402) | 0.080 | 0.922 |
| mixed | 4 | 0 | accumulated block-sum | - | 0.154 (435) | 0.153 (411) | 0.156 (405) | 0.187 (404) | 0.344 (402) | 0.080 | 0.922 |
| mixed | 4 | 0 | accumulated block-mean | - | 0.163 (435) | 0.299 (411) | 0.676 (405) | 0.886 (404) | 0.344 (402) | 0.080 | 0.922 |
| mixed | 4 | 0.1 | single-step (main) | 0.223 (404)* | 0.282 (291)* | 0.531 (262) | 0.808 (255) | 0.899 (254) | 0.348 (402) | 0.144 | 0.924 |
| mixed | 4 | 0.1 | accumulated block-sum | - | 0.222 (435) | 0.222 (411) | 0.193 (405) | 0.231 (404) | 0.348 (402) | 0.144 | 0.924 |
| mixed | 4 | 0.1 | accumulated block-mean | - | 0.192 (435) | 0.304 (411) | 0.682 (405) | 0.889 (404) | 0.348 (402) | 0.144 | 0.924 |
| mixed | 8 | 0 | single-step (main) | 0.219 (704)* | 0.314 (480) | 0.571 (424) | 0.833 (410) | 0.894 (406) | 0.233 (702) | 0.073 | 0.912 |
| mixed | 8 | 0 | accumulated block-sum | - | 0.238 (767) | 0.239 (719) | 0.240 (707) | 0.270 (704) | 0.233 (702) | 0.073 | 0.912 |
| mixed | 8 | 0 | accumulated block-mean | - | 0.226 (767) | 0.388 (719) | 0.711 (707) | 0.866 (704) | 0.233 (702) | 0.073 | 0.912 |
| mixed | 8 | 0.1 | single-step (main) | 0.242 (704)* | 0.329 (480) | 0.586 (424) | 0.836 (410) | 0.897 (406) | 0.239 (702) | 0.136 | 0.915 |
| mixed | 8 | 0.1 | accumulated block-sum | - | 0.243 (767) | 0.243 (719) | 0.246 (707) | 0.283 (704) | 0.239 (702) | 0.136 | 0.915 |
| mixed | 8 | 0.1 | accumulated block-mean | - | 0.234 (767) | 0.390 (719) | 0.712 (707) | 0.870 (704) | 0.239 (702) | 0.136 | 0.915 |

## Sign-change gap closure (fraction of the squared-NLMS minus reference gap closed; only where gap > 0.01)

| scenario | rank | noise | sq NLMS | two-rate (sel. P) | frozen | sq k=2r | fq-NLMS | RLS trunc | best window | closed vs RLS trunc | closed vs fq-NLMS | frozen closed vs RLS trunc |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| eigdrift | 2 | 0 | 0.409 | 0.017 (P=256) | 0.016 | 0.180 | 0.057 | 0.034 | 0.036 | 1.05 | 1.11 | 1.05 |
| eigdrift | 2 | 0.1 | 0.454 | 0.067 (P=256) | 0.067 | 0.233 | 0.118 | 0.089 | 0.088 | 1.06 | 1.15 | 1.06 |
| eigdrift | 4 | 0 | 0.353 | 0.021 (P=1) | 0.019 | 0.099 | 0.033 | 0.021 | 0.024 | 1.00 | 1.04 | 1.00 |
| eigdrift | 4 | 0.1 | 0.360 | 0.080 (P=1) | 0.073 | 0.105 | 0.096 | 0.067 | 0.067 | 0.96 | 1.06 | 0.98 |
| eigdrift | 8 | 0 | 0.225 | 0.035 (P=256) | 0.035 | 0.121 | 0.032 | 0.025 | 0.030 | 0.95 | 0.98 | 0.95 |
| eigdrift | 8 | 0.1 | 0.232 | 0.102 (P=1) | 0.169 | 0.111 | 0.094 | 0.080 | 0.080 | 0.86 | 0.94 | 0.41 |
| mixed | 2 | 0 | 0.389 | 0.115 (P=1) | 0.929 | 0.090 | 0.082 | 0.041 | 0.044 | 0.79 | 0.89 | -1.55 |
| mixed | 2 | 0.1 | 0.334 | 0.152 (P=1) | 0.929 | 0.151 | 0.153 | 0.086 | 0.089 | 0.73 | 1.00 | -2.39 |
| mixed | 4 | 0 | 0.344 | 0.154 (P=1) | 0.922 | 0.105 | 0.080 | 0.043 | 0.047 | 0.63 | 0.72 | -1.92 |
| mixed | 4 | 0.1 | 0.348 | 0.223 (P=1) | 0.924 | 0.115 | 0.144 | 0.096 | 0.107 | 0.50 | 0.61 | -2.29 |
| mixed | 8 | 0 | 0.233 | 0.219 (P=1) | 0.912 | 0.118 | 0.073 | 0.042 | 0.048 | 0.07 | 0.09 | -3.57 |
| mixed | 8 | 0.1 | 0.239 | 0.242 (P=1) | 0.915 | 0.125 | 0.136 | 0.109 | 0.107 | -0.03 | -0.04 | -5.20 |

## Rank-8 outlier re-runs (exp02 recipe; candidate = one of 9 Adam runs per call; success = test nRMSE < 0.01)

| run | candidates | candidate success rate | calls whose val-selected model succeeded | success by final #positive a_j |
|---|---|---|---|---|
| seed7_random | 72 | 0.54 | 1.00 (8 calls) | {'2': '0/2', '3': '0/15', '4': '39/41', '5': '0/13', '6': '0/1'} |
| seed7_spectral | 18 | 1.00 | 1.00 (2 calls) | {'4': '18/18'} |
| seed0_random | 18 | 0.50 | 1.00 (2 calls) | {'3': '0/4', '4': '9/9', '5': '0/5'} |
| seed1_random | 18 | 0.56 | 1.00 (2 calls) | {'3': '0/6', '4': '10/10', '5': '0/1', '6': '0/1'} |
| seed2_random | 18 | 0.44 | 1.00 (2 calls) | {'2': '0/1', '3': '0/3', '4': '8/8', '5': '0/5', '6': '0/1'} |
| seed3_random | 18 | 0.56 | 1.00 (2 calls) | {'3': '0/2', '4': '10/10', '5': '0/6'} |
| seed4_random | 18 | 0.50 | 1.00 (2 calls) | {'2': '0/2', '3': '0/4', '4': '9/9', '5': '0/3'} |
| seed5_random | 18 | 0.39 | 1.00 (2 calls) | {'2': '0/1', '3': '0/4', '4': '7/7', '5': '0/6'} |
| seed6_random | 18 | 0.61 | 1.00 (2 calls) | {'3': '0/4', '4': '11/11', '5': '0/3'} |
| seed8_random | 18 | 0.33 | 1.00 (2 calls) | {'3': '0/7', '4': '6/6', '5': '0/4', '6': '0/1'} |
| seed9_random | 18 | 0.50 | 1.00 (2 calls) | {'3': '0/5', '4': '9/9', '5': '0/4'} |
| seed10_random | 18 | 0.28 | 0.50 (2 calls) | {'3': '0/6', '4': '5/5', '5': '0/6', '6': '0/1'} |
| seed11_random | 18 | 0.56 | 1.00 (2 calls) | {'3': '0/4', '4': '10/10', '5': '0/3', '6': '0/1'} |
