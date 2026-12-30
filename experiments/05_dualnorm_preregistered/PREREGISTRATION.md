# Exp05 PREREGISTRATION — dual-normalised squared NLMS confirmation + stalled-unit re-seeding fix

Written: 2026-12-30 00:17:07 IST (2026-12-29 18:47:07 UTC), BEFORE any evaluation-seed stream was generated or run.
At the time of writing, the only runs made were a smoke test on seeds 3000 (a tuning seed) and 9001 (a seed used nowhere else) with reduced grids, used only to check that the code runs (results/smoke, smoke.log). No design, grid or criterion below was changed after it.
Frozen files: config.json, oadapt5.py, oadapt5_base.py (byte copy of exp04 oadapt4.py). sha256 sums are recorded in PREREGISTRATION.sha256 at this time.

## Why
Exp04 found post hoc (on its evaluation seeds 200–211) that giving the squared network's coefficients a_j their own NLMS normaliser (exp04 "two-rate" at P=1; here **dual-normalised squared NLMS**, dual_k1x) closes 86–106% of the eigenvalue sign-change gap to truncated RLS at about the original cost (254/404/704 vs 252/402/702 estimated ops per sample at ranks 2/4/8), but only 50–79% of the mixed rotation+sign-change gap at ranks 2–4 and none at rank 8. Exp05 confirms or refutes this on fresh seeds and tests one preregistered fix.

## Data (unchanged exp04 generator, base_seed 20261230)
d=16, burn-in 2000, prequential stream 16000, ranks 2/4/8, label noise 0 and 0.1 (scored against clean targets, clean sd 1), scenarios rotate_slow (5°/1000), rotate_fast (20°/1000), abrupt (switch every 4000), eigdrift (λ1 sign flip over 8000 samples), mixed (rotate_fast rotation + eigdrift schedule).
- **Evaluation seeds: 300–311 (12, paired across methods; fresh, never used before).**
- **Tuning seeds: 3000–3002 (3).** Smoke seed 9001.
- 5 scenarios × 3 ranks × 2 noise × 15 seeds = 450 streams.

## Methods (fixed; exact definitions in config.json → methods / fix)
1. dual_k1x — dual-normalised squared NLMS, k=r: a,v,c step mu_a·e/(1+‖x‖²+Σp_j⁴); W step every sample mu_w·e·s_j·xᵀ/(1+‖x‖²+Σp_j⁴+‖x‖²Σs_j²), s_j=2a_j p_j.
2. dual_k2x — same, k=2r.
3. squared_k1x — original squared NLMS (joint normaliser).
4. frozen — frozen projections, coefficient NLMS only.
5. fq_nlms — full-quadratic NLMS (153 features).
6. rls_trunc — full-quadratic RLS + rank-k truncation every 10 samples (rls_full reported but not primary).
7. rt_win — best sliding-window rank-truncated ridge, W ∈ {32,64,128,192,250,500}, alpha ∈ {1e-4,1e-3}, refit interval R ∈ {10,25,50,100,250} with R ≤ W (tuned jointly).
8. static — burn-in fit, never updated.
9. **fix_resid (primary fix)** — dual_k1x + stalled-unit re-seeding. Every 16 samples r_j=|a_j|‖w_j‖²; a unit with r_j < τ·max_i r_i accumulates a stall counter (reset when not stalled); at counter ≥ Ts the unit is re-seeded: w_j ← u·sqrt(mean_i r_i), a_j ← s·2τ, where (u,s) is the stronger side of a two-sided streaming Oja residual tracker (u₊/u₋ estimate the top/bottom eigenvector of E[e xxᵀ] = 2ΔQ + tr(ΔQ)I; strengths g₊, g₋ are EMAs of ±e(u·x)², with the trace offset removed by an EMA of e‖x‖²/(d+2)). Tracker cost O(d) per sample, counted.
10. **fix_random (secondary fix, ablation)** — same stall rule, re-seed to a random unit direction with a_j ← −sign(a_j)·2τ. No tracker.
Costs are the exp03/04 estimated scalar op counts (adds, mults, squarings, divisions, ReLU/comparisons separately; comparisons of the stall rule are counted in the relu_cmp column) per sample for predict+update, refits amortised; memory = persistent state floats. Not hardware measurements.

## Hyperparameter protocol
Grids are in config.json → grids. For each (scenario, rank, noise, method) the config with the lowest mean prequential MSE against OBSERVED labels over tuning seeds 3000–3002 is selected; diverged configs excluded. Grid-edge selections are flagged. Evaluation seeds are never used for selection. Grids for dual-norm were extended (mu_a down to 0.01, mu_w up to 1.9) because exp04 selected grid edges; this was decided from exp04 results only.
Fix grids: mu_a {0.03,0.1,0.3} × mu_w {0.3,1,1.9} × τ {0.05,0.2} × Ts {250,1000} × η {0.02,0.1} (resid; 72) and without η (random; 36). β=0.01, check/renorm every 16 samples.

## Endpoints and statistics
Primary endpoint: stream-average prequential clean nRMSE (sqrt of mean squared error vs clean target over the 16000 stream samples) per eval seed. Paired difference Δ = A − B over the 12 eval seeds; 95% percentile bootstrap CI of the mean (10000 resamples, seed 7). **Equivalence margin 0.01 nRMSE.**
Verdicts: non-inferior if CI upper ≤ +0.01; equivalent if CI ⊂ [−0.01, +0.01]; better beyond margin if CI upper < −0.01; worse beyond margin if CI lower > +0.01.
Gap closure G = (squared_k1x − X)/(squared_k1x − rls_trunc) using seed means (only where the gap > 0.01).
Secondary: noiseless condition, recovery time after abrupt switches (first trailing-100-sample clean nRMSE ≤ 0.10 / ≤ 0.20, censored at 4000), mean and final-quarter max principal angle, ops/update, memory, re-seed counts. No multiplicity correction; all CIs are descriptive 95%.
**The noisy condition (0.1) is primary; noiseless is secondary.**

## Decision criteria (evaluated mechanically by analyze5.py)
- **P1 Sign-change confirmation (primary).** eigdrift, noise 0.1, each rank 2/4/8: dual_k1x vs rls_trunc non-inferior (Δ CI upper ≤ 0.01) AND G ≥ 0.80. Confirmed if all three ranks pass; partially confirmed if ranks 2 and 4 pass.
- **P2 Rotation preserved.** rotate_slow and rotate_fast, noise 0.1, ranks 2/4/8 (6 cells): dual_k1x vs squared_k1x non-inferior. Pass if 6/6.
- **P3 Cheaper than the lightweight baseline at matched error.** rotate_slow, rotate_fast, eigdrift, noise 0.1, ranks 2/4/8 (9 cells): dual_k1x vs fq_nlms non-inferior, op ratio fq_nlms/dual_k1x reported. Pass if 9/9.
- **P4 (secondary) vs truncated RLS under rotation.** 6 noisy rotation cells: dual_k1x vs rls_trunc non-inferior count, with op ratio.
- **P5 (descriptive) mixed drift replication.** G of dual_k1x on mixed, ranks 2/4/8, both noises (exp04: 0.79/0.73, 0.63/0.50, 0.07/−0.03).
- **F1 Fix on mixed drift (primary for the fix).** mixed, noise 0.1, each rank: fix_resid − dual_k1x better beyond margin (CI upper < −0.01). Reported per rank; the fix is "confirmed at rank r" only where it passes.
- **F2 Fix safety.** rotate_slow, rotate_fast, abrupt, eigdrift, noise 0.1, ranks 2/4/8 (12 cells): fix_resid vs dual_k1x non-inferior. Pass if 12/12.
- **F3 (descriptive) ablation** fix_resid vs fix_random on mixed; **F4 (descriptive)** G of fix_resid on mixed and fix_resid vs rls_trunc / fq_nlms on mixed.
Any failed run is reported; no criterion, grid or method is changed after evaluation-seed results are seen. Any deviation will be listed in REPORT.md.
